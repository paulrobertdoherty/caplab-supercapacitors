"""Exhaustively rank symmetric pouch designs. Python 3.10+, standard library only."""

import argparse
import csv
import json
from collections import Counter
from itertools import product
from pathlib import Path

from model import Profile, stack, unit, validate

ROOT = Path(__file__).resolve().parent


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(
            {k: round(x, 8) if isinstance(x, float) else x for k, x in row.items()}
            for row in rows
        )


def inputs(directory):
    cfg = json.loads((directory / "search.json").read_text(encoding="utf-8"))
    profiles = [Profile.parse(row) for row in read_csv(directory / "materials.csv")]
    raw = read_csv(directory / "electrolytes.csv")
    liquids = {
        r["id"]: dict(
            name=r["name"],
            density_g_ml=float(r["density_g_ml"]),
            molarity=float(r["molarity"]),
        )
        for r in raw
    }
    if len(liquids) != len(raw) or len({p.id for p in profiles}) != len(profiles):
        raise ValueError("Duplicate material or liquid ID")
    if not profiles or any(p.electrolyte not in liquids for p in profiles):
        raise ValueError("Missing material or electrolyte")
    validate(cfg, liquids)
    return cfg, profiles, liquids


def loadings(p, step):
    points = {p.max_mg_cm2, p.loading_mg_cm2} - {0}
    points.update(
        round(1 + i * step, 8) for i in range(int((p.max_mg_cm2 - 1) / step) + 1)
    )
    return sorted(points)


def sweep(cfg, profiles, liquids):
    """Preserve the best geometry at every loading, then reduce to each profile."""
    by_loading, winners, counts = [], [], []
    g = cfg["gaps"]
    gaps = range(g["min"], g["max"] + 1, g["step"])
    for scenario, case in cfg["scenarios"].items():
        count = Counter(feasible=0, coating=0, envelope=0)
        foils = [f for f in cfg["foil_um"] if f >= case["foil_min"]]
        seps = [s for s in cfg["separators"] if s["um"] >= case["sep_min"]]
        bests = []
        for p in profiles:
            series = []
            for loading in loadings(p, cfg["loading_step_mg_cm2"]):
                best = None
                for foil, sep in product(foils, seps):
                    u = unit(p, liquids[p.electrolyte], cfg, case, loading, foil, sep)
                    for n, faces in product(gaps, cfg["faces_per_inner_foil"]):
                        candidate = stack(p, cfg, case, u, n, faces)
                        if isinstance(candidate, str):
                            count[candidate] += 1
                            continue
                        count["feasible"] += 1
                        if best is None or score(candidate) > score(best):
                            best = candidate
                if best:
                    series.append(dict(scenario=scenario, **best))
            by_loading.extend(series)
            if series:
                bests.append(max(series, key=score))
        if not bests:
            raise ValueError(f"No feasible geometry in {scenario}")
        winners.extend(sorted(bests, key=score, reverse=True))
        counts.append(dict(scenario=scenario, evaluated=sum(count.values()), **count))
    return winners, by_loading, counts


def score(row):
    return row["Wh_kg"], row["Wh"]


def run(directory, out):
    cfg, profiles, liquids = inputs(directory)
    winners, series, counts = sweep(cfg, profiles, liquids)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "rankings.csv", winners)
    fields = (
        "scenario",
        "id",
        "matched",
        "loading_mg_cm2",
        "Wh_kg",
        "gaps",
        "foil_um",
        "separator",
    )
    write_csv(out / "loadings.csv", [{k: r[k] for k in fields} for r in series])
    matched_rows = [r for r in series if r["matched"]]
    if matched_rows:
        write_csv(
            out / "reported.csv",
            sorted(matched_rows, key=lambda r: (r["scenario"], -r["Wh_kg"])),
        )
    else:
        (out / "reported.csv").unlink(missing_ok=True)
    write_csv(out / "counts.csv", counts)
    # File-URL compatible dataset for the offline browser. Keep full precision in memory.
    data = dict(
        config=cfg,
        materials={p.id: vars(p) for p in profiles},
        liquids=liquids,
        benchmarks=read_csv(directory / "benchmarks.csv"),
        counts=counts,
        rankings=read_csv(out / "rankings.csv"),
        reported=read_csv(out / "reported.csv") if matched_rows else [],
        curves=[
            [r["scenario"], r["id"], r["loading_mg_cm2"], round(r["Wh_kg"], 4)]
            for r in series
        ],
    )
    (out / "study.js").write_text(
        "window.study = "
        + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        + ";\n",
        encoding="utf-8",
    )
    for c in counts:
        subset = [w for w in winners if w["scenario"] == c["scenario"]]
        matched = [r for r in series if r["scenario"] == c["scenario"] and r["matched"]]
        print(f"{c['scenario']:12} {c['feasible']:>7,}/{c['evaluated']:>7,} feasible")
        for label, row in [
            ("all", subset[0]),
            ("reported loading", max(matched, key=score, default=None)),
        ]:
            if row:
                print(
                    f"  {label:18} {row['id']:10} {row['Wh_kg']:6.2f} Wh/kg, "
                    f"{row['Wh']:.2f} Wh, {row['mass_g']:.1f} g"
                )
    print(
        f"Total: {sum(c['evaluated'] for c in counts):,} scenario evaluations, "
        f"{sum(c['feasible'] for c in counts):,} feasible."
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=ROOT / "data")
    cli.add_argument("--out", type=Path, default=ROOT / "results")
    args = cli.parse_args()
    run(args.data, args.out)

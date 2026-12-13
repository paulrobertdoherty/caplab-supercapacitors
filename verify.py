"""Check the discrete results by solving the continuous loading problem independently."""

import math
from bisect import bisect_right
from collections import Counter
from itertools import product
from pathlib import Path

from model import FARADAY
from search import ROOT, inputs, loadings, read_csv, write_csv


def solve(cfg, case, p, liquid, upper=None):
    # Work per cm² in mg and µL. x is active mg/cm² on ONE face.
    # For a fixed stack, dry mass, void volume and ion demand are affine in x.
    # Each possible fill creates one linear envelope bound. Take their intersection.
    density = liquid["density_g_ml"]
    area = cfg["footprint_cm2"]
    solid = 0.5 + (1 / p.active_fraction - 1) / 1.8
    volume = 1 / p.active_g_ml if p.active_g_ml else solid + 1.35 * p.pore_ml_g + 0.175
    max_film = cfg["max_film_um"] / (10 * volume)
    ion = 2000 * p.cell_F_g * p.volts * case["ions"] / (FARADAY * liquid["molarity"])
    dose = 2 * p.fill_ml_g if case["keep_fill"] else 0
    overhead = 1000 * case["hardware"] * (cfg["package_g"] + cfg["tabs_g"]) / area
    active_energy = min(p.cell_F_g * p.volts**2 / 7.2, p.energy_cap_Wh_kg or math.inf)
    active_energy *= case["retention"] * case["voltage"] ** 2
    g = cfg["gaps"]
    grid = loadings(p, cfg["loading_step_mg_cm2"])
    nfilm = bisect_right(grid, max_film + 1e-10)
    tallies = Counter()
    best = {}
    for sep, foil in product(cfg["separators"], cfg["foil_um"]):
        if sep["um"] < case["sep_min"] or foil < case["foil_min"]:
            continue
        pores = 0.1 * sep["um"] * cfg["separator_area_ratio"] * sep["porosity"]
        dry_sep = (
            0.1
            * sep["um"]
            * cfg["separator_area_ratio"]
            * (1 - sep["porosity"])
            * sep["solid_g_ml"]
        )
        fills = [
            (2 * (volume - solid) * case["wet"], pores * case["wet"]),
            (ion, 0),
            (dose, 0),
        ]
        for n, faces in product(
            range(g["min"], g["max"] + 1, g["step"]), cfg["faces_per_inner_foil"]
        ):
            foils = n + 1 if faces == 2 else 2 * n
            fixed = (
                overhead + foils * foil * 0.27 * cfg["foil_area_ratio"] + n * dry_sep
            )
            allowance = (
                (1000 * cfg["max_core_mm"] - foil * foils) / n - sep["um"] + 10 * pores
            )
            x = min(
                upper or p.max_mg_cm2,
                max_film,
                min((allowance - 10 * b) / (20 * solid + 10 * a) for a, b in fills),
            )
            feasible = bisect_right(grid, x + 1e-10)
            tallies.update(
                dict(
                    evaluated=len(grid),
                    feasible=feasible,
                    coating=len(grid) - nfilm,
                    envelope=nfilm - feasible,
                )
            )
            if x < 1 - 1e-10:
                continue
            for name, loading in [
                ("continuous", x),
                ("grid", grid[feasible - 1] if feasible else 0),
            ]:
                if not loading:
                    continue
                wet = max(a * loading + b for a, b in fills)
                active = 2 * loading * n
                score = (
                    active_energy
                    * active
                    / (fixed + active / p.active_fraction + density * wet * n)
                )
                if name not in best or score > best[name][0]:
                    best[name] = (score, loading, n)
    return best, tallies


def verify(directory: Path = ROOT / "data", result: Path = ROOT / "results"):
    cfg, profiles, liquids = inputs(directory)
    reported = {
        (r["scenario"], r["id"]): float(r["Wh_kg"])
        for r in read_csv(result / "rankings.csv")
    }
    counts = {r["scenario"]: r for r in read_csv(result / "counts.csv")}
    rows = []
    relaxed = []
    for name, case in cfg["scenarios"].items():
        total = Counter()
        for p in profiles:
            best, n = solve(cfg, case, p, liquids[p.electrolyte])
            total.update(n)
            if "grid" not in best:
                continue
            value = reported.pop((name, p.id))
            peak, loading, gaps = best["continuous"]
            if abs(value - best["grid"][0]) > 1e-7 or value > peak + 1e-7:
                raise ArithmeticError((name, p.id, value, best))
            if p.id in {"HGF", "M-IL", "YP80-G"}:
                # Remove the profile loading limit, keeping the thickness bound.
                uncapped, _ = solve(
                    cfg, case, p, liquids[p.electrolyte], upper=math.inf
                )
                top, load, n_gaps = uncapped["continuous"]
                relaxed.append(
                    dict(
                        scenario=name,
                        id=p.id,
                        continuous_Wh_kg=peak,
                        relaxed_Wh_kg=top,
                        loading_mg_cm2=load,
                        gaps=n_gaps,
                    )
                )
            rows.append(
                dict(
                    scenario=name,
                    id=p.id,
                    grid_Wh_kg=value,
                    continuous_Wh_kg=peak,
                    gap_pct=100 * max(0, 1 - best["grid"][0] / peak),
                    loading_mg_cm2=loading,
                    gaps=gaps,
                )
            )
        if any(int(counts[name][key]) != v for key, v in total.items()):
            raise ArithmeticError((name, total, counts[name]))
    if reported:
        raise ArithmeticError(reported)
    write_csv(result / "continuous.csv", rows)
    if relaxed:
        write_csv(result / "relaxed.csv", relaxed)
    else:
        (result / "relaxed.csv").unlink(missing_ok=True)
    print(f"Verified all {len(rows)} profile maxima and {len(counts)} sets of counts.")
    print(f"Largest discretization gap: {max(r['gap_pct'] for r in rows):.4f}%")


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=ROOT / "data")
    cli.add_argument("--out", type=Path, default=ROOT / "results")
    args = cli.parse_args()
    verify(args.data, args.out)

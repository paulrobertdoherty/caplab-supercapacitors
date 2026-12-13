"""Static multilayer dielectric capacitor screen, with experimental endpoints kept paired."""

import argparse
import csv
import json
import math
from dataclasses import dataclass, replace
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EPS0 = 8.8541878128e-12  # F/m
GRAPHENE_NM = 0.335
GRAPHENE_G_M2 = 0.000763


def positive(*xs):
    if any(not math.isfinite(x) or x <= 0 for x in xs):
        raise ValueError("Expected a positive finite dimension or property")


@dataclass(frozen=True)
class Film:
    id: str
    material: str
    T_K: float
    nm: float
    g_cm3: float
    MV_m: float
    k: float
    J_cm3: float
    basis: str
    source: str

    def __post_init__(self):
        positive(self.T_K, self.nm, self.g_cm3, self.MV_m)
        if self.basis in ("linear", "liquid", "exception"):
            positive(self.k)
            if self.J_cm3 != 0:
                raise ValueError("Do not combine a measured energy with linear k")
        elif self.basis in ("discharge", "integral"):
            positive(self.J_cm3)
            if self.k != 0:
                raise ValueError("Use the endpoint energy for nonlinear films")
        else:
            raise ValueError(self.basis)

    @property
    def volts(self):
        return self.MV_m * self.nm * 1e-3

    @property
    def endpoint(self):
        return self.J_cm3 or 0.5 * EPS0 * self.k * self.MV_m**2 * 1e6

    @property
    def material_Wh_kg(self):
        return self.endpoint / (3.6 * self.g_cm3)

    def energy(self, fraction, exponent=2):
        """J/cm³ in the dielectric. Only measured endpoints or specified proxies."""
        if not 0 < fraction <= 1:
            raise ValueError("Field fraction outside (0,1]")
        if self.id == "BHO12":
            # Preserve the additional measured 0.6 point. Interpolate in E².
            x = fraction**2
            if x <= 0.36:
                return 56 * x / 0.36
            return 56 + (self.endpoint - 56) * (x - 0.36) / 0.64
        power = exponent if self.basis == "discharge" else 2
        return self.endpoint * fraction**power


@dataclass(frozen=True)
class Plate:
    name: str
    nm: float
    g_m2: float
    quantum_F_m2: float = 0.0

    @property
    def paired(self):
        return self.quantum_F_m2 > 0

    def voltage_ratio(self, p):
        # Two separate graphene sheets per gap. Only credit energy in the film.
        c_area = 2 * p.endpoint * 1e6 * p.nm * 1e-9 / p.volts**2
        return 1 / (1 + 2 * c_area / self.quantum_F_m2) if self.paired else 1.0


def plates(p, cfg):
    if p.basis == "liquid":
        for um in cfg["steel_um"]:
            yield Plate(f"Steel {um} µm", um * 1000, um * 8)
        return
    for nm in cfg["aluminum_nm"]:
        yield Plate(f"Al {nm} nm", nm, nm * 0.0027)
    for count in cfg["graphene_layers"]:
        yield Plate(
            f"Graphene ×{count}",
            GRAPHENE_NM * count,
            GRAPHENE_G_M2 * count,
            count * cfg["graphene_uF_cm2_per_layer"] * 0.01,
        )


def inputs(directory=ROOT):
    cfg = json.loads((directory / "grid.json").read_text(encoding="utf-8"))
    positive(
        cfg["area_cm2"],
        cfg["package_g"],
        cfg["tabs_g"],
        cfg["core_mm"],
        cfg["graphene_uF_cm2_per_layer"],
    )
    if not 0 < cfg["overlap"] <= 1 or not cfg["cases"]:
        raise ValueError("Empty cases or invalid overlap")
    for key in ("aluminum_nm", "steel_um", "graphene_layers"):
        if not cfg[key] or len(set(cfg[key])) != len(cfg[key]):
            raise ValueError(key)
        positive(*cfg[key])
    if any(type(x) is not int for x in cfg["graphene_layers"]):
        raise ValueError("Non-integer graphene count")
    for case in cfg["cases"].values():
        positive(
            case.get("max_V", 1),
            case.get("polymer_exponent", 2),
            case.get("weibull", 1),
        )
        if (
            not 0 < case["fraction"] < 1
            or type(case["layers"]) is not int
            or case["layers"] < 1
            or not 0 <= case["cooling_g"] < math.inf
        ):
            raise ValueError("Invalid scenario")
    with (directory / "films.csv").open(encoding="utf-8", newline="") as f:
        films = [
            Film(
                **{
                    k: (
                        float(v or 0)
                        if k in ("T_K", "nm", "g_cm3", "MV_m", "k", "J_cm3")
                        else v
                    )
                    for k, v in row.items()
                }
            )
            for row in csv.DictReader(f)
        ]
    if not films or len({p.id for p in films}) != len(films):
        raise ValueError("Missing or duplicate film")
    return cfg, films


def layer_limit(cfg, case, p, plate):
    # Shared metal has one extra end plate. Graphene uses two faces per gap.
    extra = 0 if plate.paired else plate.nm
    pitch = p.nm + plate.nm * (2 if plate.paired else 1)
    return min(case["layers"], math.floor((cfg["core_mm"] * 1e6 - extra) / pitch))


def search_plate(cfg, case, p, plate):
    """Increment N from one through every geometry that fits for this electrode."""
    nmax = layer_limit(cfg, case, p, plate)
    if nmax <= 0:
        return None
    area = cfg["area_cm2"]
    overlap = area * cfg["overlap"]
    cooling = case["cooling_g"] if p.T_K < 100 else 0.0
    hardware = cfg["package_g"] + cfg["tabs_g"] + cooling
    plate_g = area * 1e-4 * plate.g_m2
    film_g = area * p.nm * 1e-7 * p.g_cm3
    active_cm3 = overlap * p.nm * 1e-7
    terminal = min(p.volts * case["fraction"], case.get("max_V", math.inf))
    share = plate.voltage_ratio(p)
    fixed = hardware + (0 if plate.paired else plate_g)
    slope = film_g + (2 if plate.paired else 1) * plate_g
    beta = case.get("weibull")
    best = -1
    for n in range(1, nmax + 1):
        derating = max(1.0, n * overlap) ** (-1 / beta) if beta else 1.0
        v = terminal * derating
        ratio = v * share / p.volts
        j_cc = p.energy(ratio, case.get("polymer_exponent", 2))
        wh = j_cc * active_cm3 * n / 3600
        specific = 1000 * wh / (fixed + n * slope)
        if specific > best:
            best = specific
            optimum = n, v, ratio, j_cc, wh
    n, v, ratio, j_cc, wh = optimum
    count = 2 * n if plate.paired else n + 1
    total = n * film_g + count * plate_g + hardware
    return dict(
        id=p.id,
        basis=p.basis,
        T_K=p.T_K,
        Wh_kg=best,
        Wh=wh,
        cell_Wh_kg=1000 * wh / (total - cooling),
        mass_g=total,
        dielectric_g=n * film_g,
        electrodes_g=count * plate_g,
        package_g=cfg["package_g"],
        tabs_g=cfg["tabs_g"],
        cooling_g=cooling,
        electrode=plate.name,
        plates=count,
        gaps=n,
        film_nm=p.nm,
        core_mm=(p.nm * n + plate.nm * count) / 1e6,
        active_m2=n * overlap / 1e4,
        terminal_V=v,
        field_MV_m=p.MV_m * ratio,
        field_fraction=ratio,
        modeled_J_cm3=j_cc,
        endpoint_J_cm3=p.endpoint,
        material_endpoint_Wh_kg=p.material_Wh_kg,
        feasible=nmax,
    )


def sweep(cfg, films):
    winners, all_plates, counts = [], [], []
    for label, case in cfg["cases"].items():
        area_count = attempted = 0
        for p in films:
            choices = []
            for plate in plates(p, cfg):
                attempted += case["layers"]
                r = search_plate(cfg, case, p, plate)
                if r:
                    area_count += r["feasible"]
                    choices.append(dict(scenario=label, **r))
            if choices:
                winners.append(max(choices, key=lambda x: x["Wh_kg"]))
                all_plates.extend(choices)
        counts.append(
            dict(
                scenario=label,
                evaluated=area_count,
                excluded_height=attempted - area_count,
            )
        )
    return winners, all_plates, counts


def rounded(rows):
    return [
        {k: round(v, 11) if isinstance(v, float) else v for k, v in row.items()}
        for row in rows
    ]


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rounded(rows))


def sensitivities(cfg, films, winners):
    # Re-optimize illustrative polymer thickness and graphene quantum capacitance.
    # Only use the reference electrical case, never change a measured thickness.
    rows = []
    for p in films:
        settings = []
        if p.source == "polymers" or p.id in {"PP77", "PP298"}:
            settings.extend(
                ("assumed_nm", d, replace(p, nm=d), cfg)
                for d in [1000, 2000, 5000, 10000, 15000]
            )
        if p.basis != "liquid":
            settings.extend(
                ("quantum_uF_cm2", q, p, dict(cfg, graphene_uF_cm2_per_layer=q))
                for q in [1, 2, 3, 5]
            )
        for key, value, trial, conf in settings:
            trials = [
                search_plate(conf, cfg["cases"]["reference"], trial, plate)
                for plate in plates(trial, conf)
            ]
            fit = [r for r in trials if r]
            if fit:
                best = max(fit, key=lambda r: r["Wh_kg"])
                rows.append(
                    dict(
                        id=p.id,
                        variable=key,
                        value=value,
                        Wh_kg=best["Wh_kg"],
                        electrode=best["electrode"],
                        gaps=best["gaps"],
                        terminal_V=best["terminal_V"],
                    )
                )
    # Added cooling mass at which a fixed cold design ties its warm comparison.
    reference = {r["id"]: r for r in winners if r["scenario"] == "reference"}
    crossover = []
    for cold, warm in [("PP77", "PP298"), ("ST77", "ST295")]:
        if cold in reference and warm in reference:
            c, w = reference[cold], reference[warm]
            mass = c["mass_g"] - c["cooling_g"]
            crossover.append(
                dict(
                    cold=cold,
                    warm=warm,
                    cell_g=mass,
                    tie_cooling_g=1000 * c["Wh"] / w["Wh_kg"] - mass,
                )
            )
    return rows, crossover


def run(directory=ROOT, out=ROOT / "results"):
    cfg, films = inputs(directory)
    winners, all_plates, counts = sweep(cfg, films)
    if not winners:
        raise ValueError("No configurations fit")
    out.mkdir(exist_ok=True, parents=True)
    write(out / "counts.csv", counts)
    write(out / "rankings.csv", winners)
    write(out / "electrodes.csv", all_plates)
    sensitivity, cooling = (
        sensitivities(cfg, films, winners) if "reference" in cfg["cases"] else ([], [])
    )
    for name, extra in [("sensitivity", sensitivity), ("cooling", cooling)]:
        path = out / (name + ".csv")
        if extra:
            write(path, extra)
        else:
            path.unlink(missing_ok=True)
    # Keep one representative of each electrode family for the offline view.
    display = []
    for r in winners:
        choices = [
            s
            for s in all_plates
            if s["id"] == r["id"] and s["scenario"] == r["scenario"]
        ]
        row = dict(r)
        for prefix, key in [
            ("Al ", "metal"),
            ("Steel ", "metal"),
            ("Graphene ", "graphene"),
        ]:
            family = [s for s in choices if s["electrode"].startswith(prefix)]
            if family:
                alt = max(family, key=lambda x: x["Wh_kg"])
                row[key] = alt["Wh_kg"]
                row[key + "_name"] = alt["electrode"]
        display.append(row)
    data = dict(
        films={p.id: vars(p) for p in films},
        grid=cfg,
        rows=rounded(display),
        counts=counts,
    )
    (out / "study.js").write_text(
        "window.films = "
        + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        + ";\n",
        encoding="utf-8",
    )
    print(
        f"{len(films)} profiles, {sum(r['evaluated'] for r in counts):,} fitting stacks"
    )
    for label in cfg["cases"]:
        subset = [
            r for r in winners if r["scenario"] == label and r["basis"] != "exception"
        ]
        top = sorted(subset, key=lambda x: x["Wh_kg"], reverse=True)[:3]
        print(label, ", ".join(f"{r['id']} {r['Wh_kg']:.4g}" for r in top))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=ROOT)
    cli.add_argument("--out", type=Path, default=ROOT / "results")
    args = cli.parse_args()
    run(args.data, args.out)

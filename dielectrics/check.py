"""Check every plate optimum using SI units and an analytic layer-count bound."""

import argparse
import csv
import math
from pathlib import Path

if __package__:
    from .study import ROOT, EPS0, inputs, plates, write
else:
    from study import ROOT, EPS0, inputs, plates, write


def analytic(p, plate, cfg, case, relax=False):
    area = cfg["area_cm2"] * 1e-4
    active = area * cfg["overlap"]
    d, t = p.nm * 1e-9, plate.nm * 1e-9
    paired = bool(plate.quantum_F_m2)
    offset = 0 if paired else 1
    count = (cfg["core_mm"] * 1e-3 - offset * t) / (d + (2 - offset) * t)
    maximum = math.floor(count + 1e-9)
    if not relax:
        maximum = min(case["layers"], maximum)
    if maximum < 1:
        return None
    cooler = case["cooling_g"] if p.T_K < 100 else 0
    plate_kg = area * plate.g_m2 / 1000
    a = (cfg["package_g"] + cfg["tabs_g"] + cooler) / 1000 + offset * plate_kg
    b = area * d * p.g_cm3 * 1000 + (2 - offset) * plate_kg
    # For a per-gap energy proportional to n^-q, optimize n^(1-q)/(a + b n).
    # Besides endpoints test the kinks from area scaling and BHO interpolation.
    beta = case.get("weibull")
    choices = {1, maximum}
    v0 = p.MV_m * 1e6 * d
    v = min(v0 * case["fraction"], case.get("max_V", math.inf))
    c = EPS0 * p.k * active / d if p.k else 2 * p.J_cm3 * 1e6 * d * active / v0**2
    if paired:
        c_series = 1 / (1 / c + 2 / (active * plate.quantum_F_m2))
        v *= c_series / c
    if beta:
        power = (
            case.get("polymer_exponent", 2)
            if p.basis == "discharge" and p.id != "BHO12"
            else 2
        )
        q = power / beta
        kink = 1 / (active * 1e4)
        bounds = [kink, (1 - q) * a / (q * b)]
        if p.id == "BHO12" and v / v0 > 0.6:
            # Above 60%, U = B + A*n^-q. The derivative changes sign at most once.
            switch = kink * (v / (v0 * 0.6)) ** beta
            factor = (p.J_cm3 - 56) / 0.64
            A = factor * (v / v0) ** 2 * kink**q
            B = 56 - factor * 0.36
            low, high = max(1, kink), min(switch, maximum)
            for _ in range(80):
                mid = (low + high) / 2
                if B * a * mid**q + A * ((1 - q) * a - q * b * mid) > 0:
                    low = mid
                else:
                    high = mid
            bounds.extend([switch, high])
        for x in bounds:
            choices.update(
                n for n in [math.floor(x), math.ceil(x)] if 1 <= n <= maximum
            )

    def evaluate(n):
        drop = v / max(1, active * n * 1e4) ** (1 / beta) if beta else v
        if p.id == "BHO12":
            x = (drop / v0) ** 2
            u = 56 * x / 0.36 if x <= 0.36 else 56 + (x - 0.36) * (p.J_cm3 - 56) / 0.64
            joules = u * 1e6 * d * active * n
        elif p.basis == "discharge":
            joules = (
                p.J_cm3
                * 1e6
                * d
                * active
                * n
                * (drop / v0) ** case.get("polymer_exponent", 2)
            )
        else:
            joules = n * c * drop**2 / 2
        return joules / 3600 / (a + b * n), n

    return max(evaluate(n) for n in choices), maximum


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check(directory=ROOT, out=ROOT / "results"):
    cfg, films = inputs(directory)
    saved = read(out / "electrodes.csv")
    scores = {(s["scenario"], s["id"], s["electrode"]): s for s in saved}
    rankings = {(s["scenario"], s["id"]): s for s in read(out / "rankings.csv")}
    counts = {s["scenario"]: int(s["evaluated"]) for s in read(out / "counts.csv")}
    relaxed = []
    for label, case in cfg["cases"].items():
        total = 0
        for p in films:
            best = []
            uncapped = []
            for plate in plates(p, cfg):
                result = analytic(p, plate, cfg, case)
                if not result:
                    continue
                (whkg, n), maximum = result
                total += maximum
                row = scores.pop((label, p.id, plate.name))
                if (
                    n != int(row["gaps"])
                    or maximum != int(row["feasible"])
                    or abs(whkg - float(row["Wh_kg"])) > 1e-10
                ):
                    raise ArithmeticError((label, p.id, plate.name, result, row))
                best.append((whkg, plate.name))
                if label == "reference":
                    (value, num), _ = analytic(p, plate, cfg, case, relax=True)
                    uncapped.append((value, num, plate.name))
            if best:
                top = rankings.pop((label, p.id))
                if abs(max(best)[0] - float(top["Wh_kg"])) > 1e-10:
                    raise ArithmeticError(top)
            if uncapped:
                value, num, electrode = max(uncapped)
                relaxed.append(
                    dict(
                        id=p.id,
                        basis=p.basis,
                        reference_Wh_kg=max(best)[0],
                        filled_Wh_kg=value,
                        gaps=num,
                        electrode=electrode,
                        material_endpoint_Wh_kg=p.material_Wh_kg,
                    )
                )
        if total != counts.pop(label):
            raise ArithmeticError(label)
    if scores or rankings or counts:
        raise ArithmeticError("Unexpected rows")
    if relaxed:
        write(out / "height_only.csv", relaxed)
    else:
        (out / "height_only.csv").unlink(missing_ok=True)
    print(
        f"Verified {len(saved)} electrode optima, profile maxima and fitting stack counts."
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=ROOT)
    cli.add_argument("--out", type=Path, default=ROOT / "results")
    args = cli.parse_args()
    check(args.data, args.out)

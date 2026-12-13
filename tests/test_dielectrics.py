import csv
import json
import math
import tempfile
from dataclasses import replace
from pathlib import Path
from unittest import TestCase

from dielectrics import check, study


class Dielectrics(TestCase):
    def setUp(self):
        self.cfg, films = study.inputs()
        self.films = {p.id: p for p in films}
        self.ref = self.cfg["cases"]["reference"]

    def best(self, symbol, scenario="reference", electrode=0):
        p = self.films[symbol]
        plate = list(study.plates(p, self.cfg))[electrode]
        return study.search_plate(self.cfg, self.cfg["cases"][scenario], p, plate)

    def test_energy_units_and_electrode_count(self):
        row = self.best("A59")
        c = study.EPS0 * 10.3 * 0.009 * 1000 / 59e-9
        self.assertAlmostEqual(row["Wh"], 0.5 * c * (0.6 * 41) ** 2 / 3600, places=10)
        self.assertAlmostEqual(row["dielectric_g"], 1.888)
        self.assertAlmostEqual(row["electrodes_g"], 0.54054)
        self.assertEqual(row["plates"], 1001)
        self.assertEqual(row["gaps"], 1000)

    def test_graphene_voltage_division(self):
        p = self.films["A59"]
        plate = list(study.plates(p, self.cfg))[4]
        row = self.best("A59", electrode=4)
        ratio = 1 / (1 + 2 * study.EPS0 * 10.3 / (59e-9 * 0.03))
        self.assertAlmostEqual(plate.voltage_ratio(p), ratio)
        self.assertAlmostEqual(row["Wh"] / self.best("A59")["Wh"], ratio**2)
        self.assertEqual(row["plates"], 2000)
        self.assertAlmostEqual(row["electrodes_g"], 0.01526)

    def test_endpoint_only_once(self):
        self.assertEqual(self.films["BHO12"].energy(0.6), 56)
        self.assertEqual(self.films["BHO12"].energy(1), 155)
        self.assertAlmostEqual(self.films["CNO"].energy(0.6), 35.9 * 0.36)
        self.assertAlmostEqual(self.films["ST77"].material_Wh_kg, 0.26605, places=5)
        self.assertAlmostEqual(self.films["HE2"].material_Wh_kg, 0.02717, places=5)

    def test_helium_and_refrigeration(self):
        ref = self.best("HE2")
        shared = self.best("HE2", "shared")
        self.assertEqual(ref["gaps"], 21)
        self.assertAlmostEqual(ref["core_mm"], 9.79)
        self.assertAlmostEqual(ref["mass_g"] - shared["mass_g"], 100)
        self.assertEqual(ref["Wh"], shared["Wh"])
        self.assertAlmostEqual(ref["cell_Wh_kg"], shared["Wh_kg"])
        self.assertEqual(self.best("D150")["cooling_g"], 0)

    def test_area_tradeoff_and_limits(self):
        r = self.best("CNO", "area")
        self.assertTrue(1 < r["gaps"] < r["feasible"])
        self.assertAlmostEqual(self.best("CNO", "limited")["terminal_V"], 100)
        self.assertAlmostEqual(
            self.best("CNO", "limited")["Wh"] / self.best("CNO")["Wh"],
            (100 / 2559) ** 2,
        )

    def test_invalid_inputs(self):
        for update in (dict(nm=-1), dict(MV_m=math.inf), dict(k=0), dict(J_cm3=20)):
            with self.assertRaises(ValueError):
                replace(self.films["D150"], **update)
        with self.assertRaises(ValueError):
            replace(self.films["CNO"], k=12)
        with self.assertRaises(ValueError):
            self.films["CNO"].energy(1.05)

    def test_publication(self):
        folder = study.ROOT / "results"
        with (folder / "rankings.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            mass = sum(
                float(row[key])
                for key in (
                    "dielectric_g",
                    "electrodes_g",
                    "package_g",
                    "tabs_g",
                    "cooling_g",
                )
            )
            self.assertAlmostEqual(float(row["mass_g"]), mass)
            self.assertLessEqual(float(row["core_mm"]), self.cfg["core_mm"])
            self.assertLess(float(row["Wh_kg"]), float(row["material_endpoint_Wh_kg"]))
        js = (folder / "study.js").read_text(encoding="utf-8")
        data = json.loads(js.removeprefix("window.films = ").strip().removesuffix(";"))
        self.assertEqual(data["grid"], self.cfg)
        self.assertEqual(len(data["rows"]), len(rows))
        for src, shown in zip(rows, data["rows"]):
            self.assertEqual(float(src["Wh_kg"]), shown["Wh_kg"])

    def test_analytic_solution(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            for name in ("electrodes", "counts", "rankings"):
                path = study.ROOT / "results" / f"{name}.csv"
                (dest / path.name).write_bytes(path.read_bytes())
            check.check(out=dest)
            self.assertEqual(
                (dest / "height_only.csv").read_bytes(),
                (study.ROOT / "results" / "height_only.csv").read_bytes(),
            )

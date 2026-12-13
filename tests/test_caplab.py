import json
from dataclasses import replace
from math import isclose
from unittest import TestCase

from model import FARADAY, Profile, stack, unit, validate
from search import ROOT, inputs, loadings, read_csv, sweep
from verify import solve


class Study(TestCase):
    def setUp(self):
        self.cfg, profiles, self.liquids = inputs(ROOT / "data")
        self.ps = {p.id: p for p in profiles}
        self.ref = self.cfg["scenarios"]["reference"]

    def coupon(self, symbol, case=None, load=None):
        p = self.ps[symbol]
        return unit(
            p,
            self.liquids[p.electrolyte],
            self.cfg,
            case or self.ref,
            load or p.max_mg_cm2,
            15,
            self.cfg["separators"][1],
        )

    def test_cell_normalization(self):
        # 262 F/g per electrode, each 1 g. Two in series give 131 F over 2 g.
        p = self.ps["HGF"]
        u = self.coupon("HGF")
        self.assertAlmostEqual(p.cell_F_g * u["active_g"], 131)
        self.assertAlmostEqual(p.active_Wh_kg, 0.5 * 131 * 3.5**2 / 3.6 / 2)
        self.assertAlmostEqual(p.active_Wh_kg * 0.020, 2.24, delta=0.02)  # mWh, 1 cm²
        self.assertAlmostEqual(p.active_Wh_kg * 0.37, 41.6, delta=0.5)

    def test_pouch_cross_checks(self):
        self.assertAlmostEqual(self.ps["AC"].active_Wh_kg * 0.35, 7.8, delta=0.2)
        self.assertAlmostEqual(515 * 3.4**2 / (7.2 * 75.07), 11.02, delta=0.02)
        self.assertAlmostEqual(4.9 / (3.6 * 5.116), 0.26605, places=5)

    def test_graphene_mass_and_energy(self):
        p = self.ps["M-IL"]
        # 15 cm² coated on each side of one gap, 128 µm total dry stack.
        mass = 2 * 15 * 0.0061
        self.assertAlmostEqual(p.fill_ml_g * mass, 0.320)
        self.assertAlmostEqual(p.active_Wh_kg * mass, 99.5 * 15 * 128e-4)
        self.assertLess(p.active_Wh_kg, p.cell_F_g * 16 / 7.2)

    def test_constraints(self):
        for material, limit in [
            ("HGF", "ions"),
            ("M-IL", "injection"),
            ("YP80-G", "wetting"),
        ]:
            u = self.coupon(material)
            self.assertEqual(u["fill_limit"], limit)
            self.assertGreaterEqual(u["wet_ratio"], 1.10 - 1e-12)
            self.assertGreaterEqual(u["ion_ratio"], 2 - 1e-12)
        wet = self.coupon("M-IL")
        lean = self.coupon("M-IL", self.cfg["scenarios"]["lean"])
        self.assertAlmostEqual(
            wet["wet_um"] - lean["wet_um"], (wet["fill_ml"] - lean["fill_ml"]) * 100
        )
        self.assertAlmostEqual(
            self.coupon("HGF")["fill_ml"], 2 * 131 * 3.5 / FARADAY / 2.47727273 * 1000
        )

    def test_stack_accounting(self):
        p = self.ps["HGF"]
        u = self.coupon("HGF")
        double, single = (stack(p, self.cfg, self.ref, u, 12, f) for f in [2, 1])
        self.assertEqual(double["foils"], 13)
        self.assertEqual(single["foils"], 24)
        self.assertEqual(double["Wh"], single["Wh"])
        self.assertGreater(double["Wh_kg"], single["Wh_kg"])
        self.assertAlmostEqual(single["mass_g"] - double["mass_g"], 11 * u["foil_g"])
        self.assertEqual(stack(p, self.cfg, self.ref, u, 20, 2), "envelope")
        self.assertEqual(
            stack(p, dict(self.cfg, max_film_um=140), self.ref, u, 1, 1), "coating"
        )

    def test_derating_keeps_fill(self):
        case = dict(self.ref, voltage=0.9, retention=0.8)
        a, b = (
            stack(self.ps["HGF"], self.cfg, c, self.coupon("HGF", c), 10, 2)
            for c in [self.ref, case]
        )
        self.assertEqual(a["mass_g"], b["mass_g"])
        self.assertAlmostEqual(b["Wh_kg"] / a["Wh_kg"], 0.8 * 0.9**2)

    def test_input_rejection(self):
        for update in [
            dict(active_fraction=0),
            dict(volts=float("nan")),
            dict(active_g_ml=3),
            dict(pore_ml_g=0.3),
        ]:
            with self.assertRaises(ValueError):
                Profile.parse(vars(replace(self.ps["AC"], **update)))
        for update in [
            dict(ions=0.8),
            dict(wet=0),
            dict(voltage=1.1),
            dict(retention=2),
        ]:
            with self.assertRaises(ValueError):
                validate(
                    dict(self.cfg, scenarios={"bad": dict(self.ref, **update)}),
                    self.liquids,
                )
        with self.assertRaises(ValueError):
            self.coupon("HGF", load=11)

    def test_tiny_grid(self):
        p = self.ps["M-IL"]
        self.assertIn(6.1, loadings(p, 0.5))
        cfg = dict(
            self.cfg,
            scenarios={"test": self.ref},
            foil_um=[15],
            separators=self.cfg["separators"][1:2],
            loading_step_mg_cm2=2,
            gaps={"min": 1, "max": 36, "step": 1},
        )
        a = sweep(cfg, [p], self.liquids)
        self.assertEqual(a, sweep(cfg, [p], self.liquids))
        best, counts = solve(cfg, self.ref, p, self.liquids[p.electrolyte])
        self.assertEqual(a[2][0], dict(scenario="test", **counts))
        self.assertAlmostEqual(best["grid"][0], a[0][0]["Wh_kg"])

    def test_all_finalists(self):
        data = ROOT / "results"
        checked = read_csv(data / "rankings.csv")
        self.assertEqual(len(checked), len(self.ps) * len(self.cfg["scenarios"]))
        for r in checked + read_csv(data / "reported.csv"):
            p = self.ps[r["id"]]
            case = self.cfg["scenarios"][r["scenario"]]
            sep = next(s for s in self.cfg["separators"] if s["name"] == r["separator"])
            u = unit(
                p,
                self.liquids[p.electrolyte],
                self.cfg,
                case,
                float(r["loading_mg_cm2"]),
                float(r["foil_um"]),
                sep,
            )
            replay = stack(p, self.cfg, case, u, int(r["gaps"]), int(r["faces"]))
            for k, v in replay.items():
                if isinstance(v, float):
                    self.assertTrue(isclose(v, float(r[k]), abs_tol=1e-7), k)
                else:
                    self.assertEqual(str(v), r[k])
            self.assertAlmostEqual(
                1000 * replay["Wh"] / replay["mass_g"], replay["Wh_kg"]
            )
        js = (data / "study.js").read_text(encoding="utf-8")
        dataset = json.loads(
            js.removeprefix("window.study = ").strip().removesuffix(";")
        )
        self.assertEqual(checked, dataset["rankings"])
        self.assertEqual(dataset["config"], self.cfg)

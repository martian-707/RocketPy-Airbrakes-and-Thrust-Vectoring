"""Physical limits, numerical regressions and data portability."""
import csv
from copy import deepcopy
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from rocketpy import Environment

from lab707 import bench, coast, report, study


class TestCoast(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = coast.sweep()["cases"]

    def test_common_start_and_apex(self):
        c = coast.DEFAULT
        for case in self.cases:
            points, summary = case["points"], case["summary"]
            self.assertEqual(points[0]["rise_m"], 0.0)
            self.assertEqual(points[0]["time_s"], 0.0)
            self.assertEqual(points[0]["vertical_speed_m_s"], c.speed_m_s)
            self.assertLess(abs(points[-1]["vertical_speed_m_s"]), 1e-4)
            self.assertAlmostEqual(summary["rise_m"], max(p["rise_m"] for p in points), places=6)
            self.assertAlmostEqual(summary["time_s"], points[-1]["time_s"], places=8)
            self.assertLess(summary["rise_m"], c.speed_m_s**2 / (2 * c.gravity_m_s2))

    def test_constant_density_bounds(self):
        # With fixed density and quadratic drag, direct integration gives
        # h = log(1 + k*v0^2/g)/(2k), k = rho*Cd*A/(2m).
        # Still air thins slightly along the coast. Freezing density at each
        # endpoint gives two bounds on the variable-density result.
        c = coast.DEFAULT
        env = Environment(gravity=c.gravity_m_s2, elevation=0.0)

        def reference(height, cd):
            rho = float(env.density(height))
            k = rho * cd * c.area_m2 / (2.0 * c.mass_kg)
            return math.log1p(k * c.speed_m_s**2 / c.gravity_m_s2) / (2.0 * k)

        for case in self.cases:
            s = case["summary"]
            lower = reference(c.start_height_m, s["combined_cd"])
            upper = reference(c.start_height_m + s["rise_m"], s["combined_cd"])
            self.assertLess(lower, upper)
            self.assertTrue(lower - 1e-6 <= s["rise_m"] <= upper + 1e-6)

    def test_order_and_reference(self):
        s = [case["summary"] for case in self.cases]
        self.assertEqual([row["fixed_pct"] for row in s], [0, 25, 50, 75, 100])
        self.assertEqual(s[0]["reduction_pct"], 0.0)
        for a, b in zip(s, s[1:]):
            self.assertGreater(a["rise_m"], b["rise_m"])
            self.assertGreater(a["time_s"], b["time_s"])
            self.assertLess(a["drag_work_J"], b["drag_work_J"])
            self.assertAlmostEqual(b["reduction_pct"], 100 * (1 - b["rise_m"] / s[0]["rise_m"]))

    def test_energy_over_entire_trace(self):
        c = coast.DEFAULT
        initial = 0.5 * c.mass_kg * c.speed_m_s**2
        for case in self.cases:
            previous_work = 0.0
            for p in case["points"]:
                self.assertGreaterEqual(p["drag_work_J"], previous_work)
                previous_work = p["drag_work_J"]
                accounted = p["kinetic_J"] + p["potential_gain_J"] + p["drag_work_J"]
                self.assertLess(abs(initial - accounted) / initial, 0.0005)

    def test_step_convergence(self):
        for case in self.cases:
            self.assertLess(case["summary"]["refinement_delta_m"], 1e-5)

    def test_invalid_inputs(self):
        for level in (-1, 0.5, 101):
            with self.assertRaises(ValueError):
                coast.coast(level)
        for step in (0, -1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                coast.coast(0, max_step_s=step)


class TestStaticStand(unittest.TestCase):
    def test_zero_and_thirty(self):
        v0, v30 = bench.projection(0), bench.projection(30)
        self.assertEqual((v0["horizontal"], v0["axial"]), (0.0, 1.0))
        self.assertAlmostEqual(v30["horizontal"], 0.5)
        self.assertAlmostEqual(v30["axial"], math.sqrt(3) / 2)

    def test_norm_symmetry_and_direction(self):
        rows = bench.sweep()
        self.assertEqual(len(rows), 91)
        for a, b in zip(rows, reversed(rows)):
            self.assertAlmostEqual(a["horizontal"], -b["horizontal"])
            self.assertAlmostEqual(a["axial"], b["axial"])
            self.assertAlmostEqual(a["magnitude"], 1.0)
            self.assertAlmostEqual(
                math.degrees(math.atan2(a["horizontal"], a["axial"])), a["angle_deg"]
            )

    def test_reject_angle_outside_table(self):
        for a in (-46, 45.5, 14.5, 90):
            with self.assertRaises(ValueError):
                bench.projection(a)


class TestExport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = study.calculate()

    def test_reject_missing_samples_and_failed_checks(self):
        broken = deepcopy(self.data)
        broken["coast"]["cases"][0]["points"].pop()
        with self.assertRaises(ValueError):
            study.check(broken)
        broken = deepcopy(self.data)
        broken["coast"]["cases"][0]["summary"]["refinement_delta_m"] = 0.05
        with self.assertRaises(ArithmeticError):
            study.check(broken)
        broken = deepcopy(self.data)
        broken["bench"][0]["magnitude"] = math.nan
        with self.assertRaises(ValueError):
            study.check(broken)

    def test_offline_html_contains_exact_data(self):
        html = report.render(self.data)
        self.assertNotIn(report.MARKER, html)
        self.assertNotIn("<script src=", html)
        start = '<script id="raw" type="application/json">'
        embedded = html.split(start, 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(embedded), self.data)

    def test_export_roundtrip(self):
        with TemporaryDirectory() as folder:
            out = Path(folder) / "a path with spaces"
            html = report.export(self.data, out)
            self.assertEqual(html.read_text(encoding="utf-8"), report.render(self.data))
            tables = report.tables(self.data)
            self.assertEqual(len(tables), 4)
            for name, rows in tables.items():
                with (out / name).open(newline="", encoding="utf-8") as f:
                    actual = list(csv.DictReader(f))
                self.assertEqual(actual, [{k: str(v) for k, v in row.items()} for row in rows])

    def test_failed_run_preserves_previous_export(self):
        with TemporaryDirectory() as folder:
            html = report.export(self.data, folder)
            before = html.read_bytes()
            broken = deepcopy(self.data)
            broken["bench"].pop()
            with self.assertRaises(ValueError):
                report.export(broken, folder)
            self.assertEqual(html.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()

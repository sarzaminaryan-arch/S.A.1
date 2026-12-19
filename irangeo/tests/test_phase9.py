"""Regression tests for v2 Phase 9 (UNESCO 2026, Iran world honors, seasonal demand, finder)."""

from __future__ import annotations

import json
import unittest

from irangeo.scripts import build_phase9, monitor


class Phase9Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.csvs, cls.payload, cls.php = build_phase9.build_all()

    def test_four_provincial_csvs_complete(self) -> None:
        self.assertEqual(len(self.csvs), 4)
        for name, body in self.csvs.items():
            lines = body.strip().splitlines()
            self.assertEqual(len(lines), 32, f"{name} must have header + 31 provinces")

    def test_standalone_wh_sums_to_22(self) -> None:
        rows = self.payload["province_honors"]
        self.assertEqual(sum(r["wh_standalone"] for r in rows), 22)
        self.assertEqual(sum(r["caravanserais"] for r in rows), 54)
        self.assertEqual(sum(r["gardens"] for r in rows), 9)
        self.assertEqual(sum(r["qanats"] for r in rows), 11)
        self.assertEqual(sum(r["geoparks"] for r in rows), 3)
        self.assertEqual(sum(r["creative_cities"] for r in rows), 6)
        self.assertEqual(sum(r["btv_recognized"] for r in rows), 6)
        self.assertEqual(sum(r["btv_upgrade"] for r in rows), 1)
        self.assertEqual(sum(r["biosphere"] for r in rows), 14)

    def test_btv_2026_distinguishes_qaleh_bala_and_moeil(self) -> None:
        by_name = {v["name_fa"]: v for v in self.payload["btv_villages"]}
        self.assertEqual(by_name["قلعه‌بالا"]["tier"], "recognized")
        self.assertEqual(by_name["موئیل"]["tier"], "upgrade")

    def test_global_top10_and_neighbors(self) -> None:
        top10 = self.payload["global_unesco"]["top10"]
        self.assertEqual(len(top10), 10)
        self.assertEqual(top10[0]["iso2"], "IT")
        self.assertEqual(top10[0]["total"], 62)
        self.assertEqual(top10[-1]["iso2"], "IR")
        self.assertEqual(top10[-1]["total"], 30)
        self.assertEqual(self.payload["global_unesco"]["land_neighbors_sum"], 49)

    def test_finder_covers_all_483_counties(self) -> None:
        items = self.payload["finder_items"]
        self.assertEqual(len(items), 483)
        by_slug = {x["s"]: x for x in items}
        self.assertEqual(by_slug["tehran-city"]["dt"], 0)
        with_dt = sum(1 for item in by_slug.values() if item.get("dt") is not None)
        self.assertGreaterEqual(with_dt, 478, f"Expected >=478 counties with dt, got {with_dt}")
        self.assertTrue(700 <= by_slug["mashhad"]["dt"] <= 780)
        self.assertTrue(640 <= by_slug["shiraz"]["dt"] <= 720)
        self.assertTrue(310 <= by_slug["isfahan-city"]["dt"] <= 370)
        self.assertIn("wh", by_slug["qazvin-city"]["h"].split(","))
        self.assertIn("cc", by_slug["kashan"]["h"].split(","))
        self.assertIn("gp", by_slug["qeshm"]["h"].split(","))
        self.assertIn("btv", by_slug["osku"]["h"].split(","))

    def test_monitor_promotes_global_top10(self) -> None:
        rep = monitor.build_report()
        self.assertTrue(rep["ok"], f"Monitor warnings: {rep['warnings']}")
        self.assertEqual(rep["live_metrics_count"], 43)
        self.assertEqual(rep["evolution"]["global_top10"], "live_unesco_2026_48com")

    def test_json_artifact_in_sync(self) -> None:
        on_disk = json.loads(build_phase9.TOURISM_JSON_OUT.read_text(encoding="utf-8"))
        self.assertEqual(on_disk["schema"], "sa-rankings-tourism/1")
        self.assertEqual(len(on_disk["wh_dossiers"]), 30)


if __name__ == "__main__":
    unittest.main()

"""Unit tests for Phase 8 (v2.50.16): native geo metrics, SCI 1395 households & CI locks."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from irangeo.registry import (
    COUNTY_COUNT,
    NATIONAL_HOUSEHOLDS_1395,
    NATIONAL_POPULATION_1395,
    GeoRegistry,
)
from irangeo.scripts import build_phase8, validate

REPO_ROOT = Path(__file__).resolve().parents[2]
THEME_DATA = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "data"


class Phase8Tests(unittest.TestCase):
    def test_haversine_sanity(self) -> None:
        self.assertAlmostEqual(build_phase8.haversine_km(35.6892, 51.3890, 35.6892, 51.3890), 0.0)
        # Tehran -> Mashhad is ~740 km straight-line.
        d = build_phase8.haversine_km(35.6892, 51.3890, 36.2981, 59.6057)
        self.assertGreater(d, 700.0)
        self.assertLess(d, 780.0)

    def test_province_profiles_locked_totals(self) -> None:
        pdata = json.loads((THEME_DATA / "province-profiles.json").read_text(encoding="utf-8"))
        provs = pdata["provinces"]
        self.assertEqual(len(provs), 31)
        self.assertEqual(
            sum(int(v["stats"]["household_count"]) for v in provs.values()),
            NATIONAL_HOUSEHOLDS_1395,
        )
        self.assertEqual(
            sum(int(v["stats"]["population"]) for v in provs.values()),
            NATIONAL_POPULATION_1395,
        )
        self.assertEqual(
            sum(int(v["stats"]["county_count"]) for v in provs.values()),
            COUNTY_COUNT,
        )
        self.assertEqual(provs["tehran"]["stats"]["household_count"], 4_288_563)
        self.assertEqual(provs["zanjan"]["stats"]["population"], 1_057_461)

    def test_build_phase8_check_and_validate(self) -> None:
        self.assertEqual(build_phase8.main(["--check"]), 0)
        reg = GeoRegistry.load()
        self.assertEqual(validate.validate_registry(reg), [])

    def test_household_size_national_ratio(self) -> None:
        jpath = REPO_ROOT / "irangeo" / "data" / "out" / "household_size_1395_province.json"
        out = json.loads(jpath.read_text(encoding="utf-8"))
        ranked = [r for r in out["rows"] if r["flag"] is None]
        self.assertEqual(len(ranked), 31)
        # Gilan has the smallest household size (~2.97), Sistan-Baluchestan the largest (~3.94).
        by_slug = {r["slug"]: r["value"] for r in ranked}
        self.assertAlmostEqual(by_slug["gilan"], 2530696 / 851382, places=4)
        self.assertAlmostEqual(by_slug["sistan-baluchestan"], 2775014 / 704888, places=4)


if __name__ == "__main__":
    unittest.main()

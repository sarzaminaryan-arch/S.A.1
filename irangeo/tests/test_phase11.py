"""Regression tests for Phase 11-a elevation (DEM) and climate (NASA POWER)."""

from __future__ import annotations

import json
import unittest

from irangeo.registry import GeoRegistry
from irangeo.scripts import build_phase11, monitor
from irangeo.specs import SPECS_DIR, load_spec


class TestPhase11(unittest.TestCase):
    def test_raw_csvs_in_sync(self) -> None:
        self.assertEqual(build_phase11.main(["--check"]), 0)

    def test_elevation_covers_all_483_counties_and_31_provinces(self) -> None:
        reg = GeoRegistry.load()
        new_slugs = {c.slug for c in reg.counties if c.is_new}
        self.assertEqual(len(new_slugs), 54)

        county_out = json.loads(
            (build_phase11.OUT_DIR / "elevation_m_county.json").read_text(encoding="utf-8")
        )
        ranked = [r for r in county_out["rows"] if r.get("flag") is None]
        self.assertEqual(len(ranked), 483)
        self.assertEqual(county_out["summary"]["coverage_ratio"], 1.0)
        by_slug = {r["slug"]: r for r in ranked}
        self.assertTrue(new_slugs.issubset(by_slug.keys()))
        # Sanity extremes & 4 newly supplemented coordinates.
        self.assertEqual(by_slug["fereydunshahr"]["rank_country"], 1)
        self.assertEqual(by_slug["fereydunshahr"]["value"], 2547.0)
        self.assertEqual(by_slug["torkaman"]["value"], -23.0)
        self.assertEqual(by_slug["gomishan"]["value"], -23.0)
        self.assertEqual(by_slug["khomam"]["value"], -16.0)
        self.assertEqual(by_slug["farrokhshahr"]["value"], 2107.0)
        self.assertEqual(by_slug["meymeh-vazvan"]["value"], 2005.0)
        self.assertEqual(by_slug["torkamanchay"]["value"], 1621.0)
        self.assertEqual(by_slug["bam-and-safiabad"]["value"], 1233.0)
        self.assertEqual(by_slug["tehran-city"]["value"], 1173.0)
        self.assertEqual(by_slug["rasht"]["value"], 4.0)

        prov_out = json.loads(
            (build_phase11.OUT_DIR / "elevation_m_province.json").read_text(encoding="utf-8")
        )
        p_by_slug = {r["slug"]: r for r in prov_out["rows"] if r.get("flag") is None}
        self.assertEqual(len(p_by_slug), 31)
        self.assertEqual(p_by_slug["chaharmahal-bakhtiari"]["rank_country"], 1)
        self.assertEqual(p_by_slug["chaharmahal-bakhtiari"]["value"], 2070.0)
        self.assertEqual(p_by_slug["gilan"]["rank_country"], 31)
        self.assertEqual(p_by_slug["gilan"]["value"], 4.0)

    def test_climate_specs_are_grade_b_and_31_of_31(self) -> None:
        for key in build_phase11.CLIMATE_KEYS:
            spec = load_spec(SPECS_DIR / f"{key}.yaml")
            self.assertEqual(spec.group, "climate")
            self.assertEqual(spec.default_confidence, "B")
            self.assertEqual(spec.palette, "sequential")
            self.assertEqual(spec.levels, ("province",))
            self.assertTrue(spec.notes_fa, msg=f"{key} must disclose gridded caveat")

            payload = json.loads(
                (build_phase11.OUT_DIR / f"{key}_province.json").read_text(encoding="utf-8")
            )
            ranked = [r for r in payload["rows"] if r.get("flag") is None]
            self.assertEqual(len(ranked), 31, msg=key)
            self.assertTrue(all(r["confidence"] == "B" for r in ranked), msg=key)

        precip = json.loads(
            (build_phase11.OUT_DIR / "annual_precip_mm_province.json").read_text(encoding="utf-8")
        )
        p_by_slug = {r["slug"]: r for r in precip["rows"]}
        self.assertEqual(p_by_slug["gilan"]["rank_country"], 1)
        self.assertAlmostEqual(p_by_slug["gilan"]["value"], 1019.0, places=1)
        self.assertEqual(p_by_slug["yazd"]["rank_country"], 31)

        solar = json.loads(
            (build_phase11.OUT_DIR / "annual_solar_kwh_m2_province.json").read_text(
                encoding="utf-8"
            )
        )
        s_by_slug = {r["slug"]: r for r in solar["rows"]}
        self.assertEqual(s_by_slug["sistan-baluchestan"]["rank_country"], 1)
        self.assertAlmostEqual(s_by_slug["sistan-baluchestan"]["value"], 6.004, places=3)

        cold = json.loads(
            (build_phase11.OUT_DIR / "coldest_month_temp_c_province.json").read_text(
                encoding="utf-8"
            )
        )
        c_by_slug = {r["slug"]: r for r in cold["rows"]}
        self.assertEqual(c_by_slug["alborz"]["rank_country"], 1)
        self.assertAlmostEqual(c_by_slug["alborz"]["value"], -6.23, places=2)
        self.assertEqual(c_by_slug["hormozgan"]["rank_country"], 31)

        rep = monitor.build_report()
        self.assertTrue(rep["ok"], rep["warnings"])
        self.assertEqual(rep["live_metrics_count"], 44)


if __name__ == "__main__":
    unittest.main()

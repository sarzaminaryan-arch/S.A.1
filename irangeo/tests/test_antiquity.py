"""Acceptance checks for the fourth ranking dimension: «اصالت / دیرینگی تاریخی».

Verifies the published artifacts against the owner's validation list (گام ۸):
scores in [0,100], county/province record counts, oldest-city consistency,
method=min rank continuity, history coverage ≥ 80%, and the shared 0..100
normalization used by the site's other dimensions.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from ..registry import GeoRegistry
from ..specs import SPECS_DIR, load_spec

OUT_DIR = Path(__file__).resolve().parents[1] / "data" / "out"

VALID_BASES = {100, 85, 70, 50, 30, 10, 5, 3}
CONF_FACTOR = {"high": 1.00, "medium": 0.85, "low": 0.60, None: 0.50}


def _load(name: str):
    return json.loads((OUT_DIR / name).read_text(encoding="utf-8"))


class TestAntiquityArtifacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.spec = load_spec(SPECS_DIR / "antiquity.yaml")
        cls.cities_doc = _load("antiquity_cities.json")
        cls.cities = cls.cities_doc["records"]
        cls.meta = _load("antiquity_meta.json")
        cls.county_json = _load("antiquity_county.json")
        cls.province_json = _load("antiquity_province.json")
        cls.county_detail = _load("antiquity_county_detail.json")
        cls.province_detail = _load("antiquity_province_detail.json")
        cls.reg = GeoRegistry.load()

    def test_spec_declares_site_normalization(self) -> None:
        """The dimension rides the site's shared 0..100 composite convention."""
        self.assertEqual(self.spec.normalization, "target")
        self.assertEqual(self.spec.target_value, 100)
        self.assertEqual(self.spec.direction, "desc")
        self.assertEqual(self.spec.group, "heritage")
        self.assertEqual(tuple(self.spec.levels), ("county", "province"))
        self.assertTrue(self.spec.precise)
        self.assertLessEqual(self.spec.min_coverage, self.meta["date_coverage"])

    def test_city_scores_within_0_100_and_formula_exact(self) -> None:
        for city in self.cities:
            score = float(city["antiquity_score"])
            self.assertGreaterEqual(score, 0.0, city["city"])
            self.assertLessEqual(score, 100.0, city["city"])
            self.assertIn(city["base_score"], VALID_BASES, city["city"])
            factor = CONF_FACTOR[city["date_confidence"]]
            self.assertEqual(city["confidence_factor"], factor, city["city"])
            bonus = 5 if city["is_important_city"] else 0
            expected = min(100.0, city["base_score"] * factor + bonus)
            self.assertAlmostEqual(score, expected, places=6, msg=city["city"])

    def test_county_records_and_formula(self) -> None:
        """One record per registry county; value = 0.65·max + 0.20·avg3 + 0.15·ratio."""
        self.assertEqual(len(self.county_detail), len(self.reg.counties))
        self.assertEqual(self.county_json["summary"]["n_universe"], len(self.reg.counties))
        by_county: dict[str, list[dict]] = {}
        for city in self.cities:
            if city.get("county_geo_id"):
                by_county.setdefault(city["county_geo_id"], []).append(city)
        for gid, detail in self.county_detail.items():
            members = by_county.get(gid, [])
            if not members:
                self.assertIsNone(detail["county_antiquity"], gid)
                continue
            scores = sorted((c["antiquity_score"] for c in members), reverse=True)
            top3 = scores[:3]
            ancient = sum(1 for s in scores if s >= 70)
            expected = round(
                0.65 * scores[0]
                + 0.20 * (sum(top3) / len(top3))
                + 0.15 * (100.0 * ancient / len(scores)),
                2,
            )
            self.assertAlmostEqual(detail["county_antiquity"], expected, places=6, msg=gid)
            oldest = sorted(members, key=lambda c: (-c["antiquity_score"], c["city"]))[0]
            self.assertEqual(detail["oldest_city"], oldest["city"], gid)
            self.assertEqual(detail["oldest_city_score"], oldest["antiquity_score"], gid)
            self.assertGreaterEqual(detail["county_antiquity"], 0.0)
            self.assertLessEqual(detail["county_antiquity"], 100.0)

    def test_province_records_count_and_formula(self) -> None:
        """31 province records; value = 0.60·max + 0.25·avg3 + 0.15·ratio(counties≥60)."""
        self.assertEqual(len(self.province_detail), 31)
        self.assertEqual(self.province_json["summary"]["n_universe"], 31)
        county_by_prov: dict[str, list[dict]] = {}
        for gid, detail in self.county_detail.items():
            entity = self.reg.by_geo_id(gid)
            assert entity is not None
            county_by_prov.setdefault(entity.province_geo_id or "", []).append(detail)
        for prov in self.reg.provinces:
            detail = self.province_detail[prov.geo_id]
            members = [
                d
                for d in county_by_prov.get(prov.geo_id, [])
                if d["county_antiquity"] is not None
            ]
            total = sum(1 for c in self.reg.counties if c.province_geo_id == prov.geo_id)
            if not members:
                self.assertIsNone(detail["province_antiquity"], prov.geo_id)
                continue
            values = sorted((d["county_antiquity"] for d in members), reverse=True)
            top3 = values[:3]
            ancient = sum(1 for v in values if v >= 60)
            expected = round(
                0.60 * values[0]
                + 0.25 * (sum(top3) / len(top3))
                + 0.15 * (100.0 * ancient / total),
                2,
            )
            self.assertAlmostEqual(
                detail["province_antiquity"], expected, places=6, msg=prov.geo_id
            )
            oldest = max(members, key=lambda d: (d["oldest_city_score"], d["county"]))
            self.assertEqual(detail["oldest_city_in_province"], oldest["oldest_city"], prov.geo_id)
            self.assertEqual(detail["oldest_city_score"], oldest["oldest_city_score"], prov.geo_id)
            self.assertLessEqual(detail["province_antiquity"], 100.0)

    def test_oldest_city_score_matches_city_table(self) -> None:
        """Every detail row's oldest_city_score exists in the unified city table."""
        city_scores = {c["city"]: c["antiquity_score"] for c in self.cities}
        for gid, detail in self.county_detail.items():
            if detail["oldest_city"] is None:
                continue
            self.assertIn(detail["oldest_city"], city_scores, gid)
            self.assertEqual(detail["oldest_city_score"], city_scores[detail["oldest_city"]], gid)
        for gid, detail in self.province_detail.items():
            if detail["oldest_city_in_province"] is None:
                continue
            self.assertIn(detail["oldest_city_in_province"], city_scores, gid)
            oldest_in_prov = detail["oldest_city_in_province"]
            self.assertEqual(detail["oldest_city_score"], city_scores[oldest_in_prov], gid)

    def test_ranks_are_method_min_consistent(self) -> None:
        """`method=min`: rank = (rows with a strictly better value) + 1; ties share."""
        for payload in (self.county_json, self.province_json):
            rows = [r for r in payload["rows"] if r["flag"] is None]
            self.assertTrue(rows, payload["level"])
            self.assertEqual(payload["method"], "target")
            self.assertEqual(payload["metric"]["direction"], "desc")
            values = [float(r["value"]) for r in rows]
            for row in rows:
                value = float(row["value"])
                rank = int(row["rank_country"])
                self.assertGreaterEqual(value, 0.0, payload["level"])
                self.assertLessEqual(value, 100.0, payload["level"])
                self.assertAlmostEqual(value, float(row["score"]), places=9, msg=payload["level"])
                expected = 1 + sum(1 for other in values if other > value)
                self.assertEqual(rank, expected, f"{payload['level']}: {value}")
            ordered = sorted(rows, key=lambda r: int(r["rank_country"]))
            prev_value = None
            prev_rank = None
            for row in ordered:
                value = float(row["value"])
                rank = int(row["rank_country"])
                if prev_value is not None:
                    self.assertLessEqual(value, prev_value, payload["level"])
                    self.assertEqual(value == prev_value, rank == prev_rank, payload["level"])
                prev_value, prev_rank = value, rank
            self.assertEqual(min(int(r["rank_country"]) for r in rows), 1, payload["level"])

    def test_history_coverage_at_least_80_percent(self) -> None:
        """گام ۸: ≥80% of the unified city table must carry a usable date."""
        self.assertGreaterEqual(self.meta["date_coverage"], 0.80)
        self.assertEqual(self.meta["city_count"], len(self.cities))
        self.assertGreaterEqual(len(self.cities), 130)

    def test_national_value_injected_per_level(self) -> None:
        for payload in (self.county_json, self.province_json):
            national = payload.get("national_value")
            self.assertIsNotNone(national, payload["level"])
            self.assertGreaterEqual(float(national), 0.0)
            self.assertLessEqual(float(national), 100.0)

    def test_meta_top10_match_ranked_rows(self) -> None:
        for level, key in (("county", "top10_counties"), ("province", "top10_provinces")):
            payload = self.county_json if level == "county" else self.province_json
            rows = [r for r in payload["rows"] if r["flag"] is None]
            rows.sort(key=lambda r: (int(r["rank_country"]), str(r["slug"])))
            expected = [
                {"rank": int(r["rank_country"]), "name": r["name_fa"], "value": float(r["value"])}
                for r in rows[:10]
            ]
            self.assertEqual(self.meta[key], expected, level)
            universe = len(self.reg.counties) if level == "county" else len(self.reg.provinces)
            self.assertEqual(self.meta[f"{level}_universe"], universe)


if __name__ == "__main__":
    unittest.main()

"""Tests for the Census 1405 ingestion & validation harness (v2 Phase 10 prep)."""

from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from irangeo.registry import CENSUS_1395_COUNTY_COUNT, PROVINCE_COUNT, GeoRegistry
from irangeo.scripts import ingest_census_1405 as mod


class TestCensus1405Harness(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.reg = GeoRegistry.load()

    def test_templates_cover_all_provinces_and_counties(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            paths = mod.write_templates(Path(tmp), reg=self.reg)
            names = sorted(p.name for p in paths)
            self.assertEqual(
                names,
                [
                    "households_1405_province.template.csv",
                    "population_1405_county.template.csv",
                    "population_1405_province.template.csv",
                ],
            )
            with (Path(tmp) / "population_1405_province.template.csv").open(
                encoding="utf-8-sig"
            ) as fh:
                prov_rows = list(csv.DictReader(fh))
            self.assertEqual(len(prov_rows), PROVINCE_COUNT)
            self.assertTrue(all(r["raw_value"] == "" for r in prov_rows))

            with (Path(tmp) / "population_1405_county.template.csv").open(
                encoding="utf-8-sig"
            ) as fh:
                county_rows = list(csv.DictReader(fh))
            self.assertEqual(len(county_rows), len(self.reg.counties))
            new_count = sum(1 for r in county_rows if r["is_new_county"] == "1")
            self.assertEqual(new_count, len(self.reg.counties) - CENSUS_1395_COUNTY_COUNT)

    def test_validate_and_apply_province_population_with_rank_swap(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            csv_path = tmp_path / "pop_prov.csv"
            # Build synthetic +12% growth with Persian digits on Tehran & swap two neighbors.
            rows = []
            for p in self.reg.provinces:
                base = int(p.population_1395)
                val = int(round(base * 1.12))
                if p.slug == "fars":
                    # Make Fars slightly surpass Isfahan to verify rank_delta signs.
                    val = int(round(5_120_850 * 1.12)) + 50_000
                raw_str = f"{val:,}"
                if p.slug == "tehran":
                    raw_str = raw_str.replace(",", "٬").translate(
                        str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
                    )
                rows.append((p.geo_id, p.slug, raw_str))

            with csv_path.open("w", encoding="utf-8-sig", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["geo_id", "slug", "raw_value"])
                w.writerows(rows)

            report = mod.validate_csv(csv_path, "province", "population", reg=self.reg)
            self.assertTrue(report.ok, report.errors)
            self.assertEqual(report.rows_valid, PROVINCE_COUNT)
            self.assertEqual(len(report.rank_deltas), PROVINCE_COUNT)

            by_slug = {d["slug"]: d for d in report.rank_deltas}
            self.assertEqual(by_slug["fars"]["rank_delta"], 1)
            self.assertEqual(by_slug["isfahan"]["rank_delta"], -1)
            self.assertEqual(by_slug["tehran"]["rank_1405"], 1)
            self.assertEqual(by_slug["fars"]["methodology_break"], mod.METHODOLOGY_BREAK)

            raw_out, delta_out = mod.apply_report(
                report, raw_dir=tmp_path / "raw", out_dir=tmp_path / "out"
            )
            self.assertTrue(raw_out.is_file())
            self.assertTrue(delta_out.is_file())
            delta_json = json.loads(delta_out.read_text(encoding="utf-8"))
            self.assertEqual(delta_json["comparable_count"], PROVINCE_COUNT)
            self.assertEqual(delta_json["methodology_break"], mod.METHODOLOGY_BREAK)

    def test_rejects_missing_duplicate_and_out_of_range(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "bad.csv"
            p0 = self.reg.provinces[0]
            with csv_path.open("w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["geo_id", "slug", "raw_value"])
                w.writerow([p0.geo_id, p0.slug, "1000"])
                w.writerow([p0.geo_id, p0.slug, "2000"])  # duplicate
                w.writerow(["IR-99", "nowhere", "500"])  # unknown
            report = mod.validate_csv(csv_path, "province", "population", reg=self.reg)
            self.assertFalse(report.ok)
            self.assertGreaterEqual(len(report.errors), 3)
            with self.assertRaises(RuntimeError):
                mod.apply_report(report, raw_dir=Path(tmp), out_dir=Path(tmp))

    def test_no_unverified_1405_census_files_committed(self) -> None:
        for name in ("population_1405_province.csv", "households_1405_province.csv"):
            self.assertFalse((mod.RAW_DIR / name).exists(), f"Unexpected premature file: {name}")

    def test_all_metrics_templates_and_split_map_template(self) -> None:
        self.assertEqual(len(mod.VALID_METRICS), 8)
        with tempfile.TemporaryDirectory() as tmp:
            paths = mod.write_templates(Path(tmp), reg=self.reg, all_metrics=True)
            # 8 metrics x 2 levels + 1 split_counties template = 17 files.
            self.assertEqual(len(paths), 17)
            split_tpl = Path(tmp) / "split_counties_1395_to_1405.template.csv"
            with split_tpl.open(encoding="utf-8-sig") as fh:
                srows = list(csv.DictReader(fh))
            self.assertEqual(len(srows), 54)
            verified = [r for r in srows if r["status"] == "verified_registry"]
            self.assertEqual(len(verified), 2)
            self.assertEqual({r["child_slug"] for r in verified}, {"meymeh-vazvan", "samalqan"})

    def test_rate_metric_ascending_rank_delta_and_derived_metrics(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            csv_path = tmp_path / "unemp.csv"
            base = mod._load_baseline_1395(self.reg, "province", "unemployment_rate")
            self.assertEqual(len(base), PROVINCE_COUNT)
            with csv_path.open("w", encoding="utf-8-sig", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["geo_id", "raw_value"])
                for p in self.reg.provinces:
                    # Make Sistan-Baluchestan drop sharply to 2.0% (must become rank #1 in asc!).
                    val = 2.0 if p.slug == "sistan-baluchestan" else float(base[p.geo_id])
                    raw_s = "۲٫۰٪" if p.slug == "sistan-baluchestan" else f"{val:.1f}"
                    w.writerow([p.geo_id, raw_s])

            report = mod.validate_csv(csv_path, "province", "unemployment_rate", reg=self.reg)
            self.assertTrue(report.ok, report.errors)
            sb = next(d for d in report.rank_deltas if d["slug"] == "sistan-baluchestan")
            self.assertEqual(sb["rank_1405"], 1)
            self.assertGreater(sb["rank_delta"], 0)

            # Derived metrics from synthetic +10% population & 3.0 people/household.
            pop_map = {p.geo_id: int(round(p.population_1395 * 1.10)) for p in self.reg.provinces}
            hh_map = {gid: max(1, pop // 3) for gid, pop in pop_map.items()}
            derived = mod.compute_derived_metrics(pop_map, households_1405=hh_map, reg=self.reg)
            self.assertAlmostEqual(sum(derived["population_share"].values()), 100.0, delta=0.3)
            self.assertEqual(len(derived["household_size"]), PROVINCE_COUNT)
            self.assertEqual(len(derived["population_density"]), PROVINCE_COUNT)
            self.assertEqual(len(derived["population_growth_1395_1405"]), PROVINCE_COUNT)

    def test_reconcile_split_counties_uses_verified_covers_slugs_without_guessing(self) -> None:
        split_map, errs = mod.load_split_map(self.reg)
        self.assertEqual(errs, [])
        self.assertEqual(len(split_map), 2)
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "counties.csv"
            with csv_path.open("w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["geo_id", "raw_value"])
                for c in self.reg.counties:
                    if c.in_census_1395 and not c.is_new:
                        w.writerow([c.geo_id, str(int(c.population_1395))])
                    elif c.slug == "meymeh-vazvan":
                        w.writerow([c.geo_id, "25000"])
                    else:
                        w.writerow([c.geo_id, "10000"])

            report = mod.validate_csv(
                csv_path, "county", "population", reconcile_splits=True, reg=self.reg
            )
            self.assertTrue(report.ok, report.errors)
            self.assertEqual(report.boundary_adjusted_count, 2)
            # 52 unmapped new counties must produce an explicit warning (never guessed).
            self.assertTrue(any("52 post-1395 counties" in w for w in report.warnings))
            parent = next(d for d in report.rank_deltas if d["slug"] == "shahin-shahr-meymeh")
            self.assertTrue(parent["boundary_adjusted"])
            self.assertEqual(parent["merged_children"], ["meymeh-vazvan"])
            self.assertEqual(parent["value_1405"], parent["raw_value_1405"] + 25000)


if __name__ == "__main__":
    unittest.main()

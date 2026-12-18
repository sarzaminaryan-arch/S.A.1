"""Tests for the Labour Force Survey (LFS) ingestion & parity CLI (v2 Phase 10)."""

from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from irangeo.registry import PROVINCE_COUNT, GeoRegistry
from irangeo.scripts import ingest_lfs as mod
from irangeo.scripts.export_php import _parse_exported_php


class TestIngestLfs(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.reg = GeoRegistry.load()

    def test_live_repo_lfs_parity_passes(self) -> None:
        errors = mod.check_parity(reg=self.reg)
        self.assertEqual(errors, [], f"Live LFS parity errors: {errors}")

    def test_template_has_31_provinces_in_sci_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tpl = mod.write_template(Path(tmp) / "lfs.template.csv", reg=self.reg)
            with tpl.open("r", encoding="utf-8-sig") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), PROVINCE_COUNT)
            self.assertEqual([r["slug"] for r in rows], list(mod.PHP_PROVINCE_ORDER))
            self.assertTrue(all(r["raw_value"] == "" for r in rows))

    def test_parse_rate_and_ci_fa(self) -> None:
        self.assertEqual(mod.parse_rate_strict("۷٫۸٪"), 7.8)
        self.assertEqual(mod.parse_rate_strict("11.6%"), 11.6)
        self.assertEqual(mod.parse_rate_strict("٣/٨"), 3.8)
        self.assertIsNone(mod.parse_rate_strict("105"))
        self.assertIsNone(mod.parse_rate_strict("-1.2"))
        self.assertIsNone(mod.parse_rate_strict(""))
        self.assertEqual(mod.parse_ci_fa("۷٫۰ تا ۷٫۷"), (7.0, 7.7))
        self.assertEqual(mod.parse_ci_fa("7.4 to 8.2"), (7.4, 8.2))

    def test_validate_apply_and_roundtrip_parity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            csv_in = tmp_path / "cand.csv"
            with csv_in.open("w", encoding="utf-8-sig", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["geo_id", "slug", "raw_value"])
                for idx, slug in enumerate(mod.PHP_PROVINCE_ORDER):
                    prov = next(p for p in self.reg.provinces if p.slug == slug)
                    val = round(4.0 + (idx * 0.25), 1)
                    raw_s = mod.to_fa_num(val) if idx == 0 else f"{val:.1f}"
                    w.writerow([prov.geo_id, prov.slug, raw_s])

            meta = mod.LfsReleaseMeta(
                period_key="1405_q2",
                period_fa="تابستان ۱۴۰۵",
                data_year=1405,
                national=7.8,
                ci_low=7.4,
                ci_high=8.2,
                source_date="۱۴۰۵/۰۹/۱۱",
                source_url="https://www.amar.org.ir/Portals/0/Articles/nirooyekar05-02.pdf",
                confidence="A",
                prev_period_fa="تابستان ۱۴۰۴",
                prev_national=7.4,
            )
            report = mod.validate_lfs_csv(csv_in, meta, reg=self.reg)
            self.assertTrue(report.ok, report.errors)

            written = mod.apply_lfs_report(
                report,
                raw_dir=tmp_path / "raw",
                spec_path=tmp_path / "specs" / "lfs_unemployment.yaml",
                php_path=tmp_path / "data" / "rankings-lfs.php",
                out_dir=tmp_path / "out",
                reg=self.reg,
            )
            self.assertTrue(all(p.is_file() for p in written.values()))

            # Round-trip parity check against the staged artifacts must pass cleanly.
            parity = mod.check_parity(
                raw_dir=tmp_path / "raw",
                spec_path=written["spec"],
                php_path=written["php"],
                json_path=written["json"],
                reg=self.reg,
            )
            self.assertEqual(parity, [], f"Round-trip parity failed: {parity}")

            # Verify PHP metadata carries previous period & confidence.
            php_data = _parse_exported_php(written["php"].read_text(encoding="utf-8"))
            self.assertEqual(php_data["meta"]["lfs_period"], "تابستان ۱۴۰۵")
            self.assertEqual(php_data["meta"]["lfs_confidence"], "A")
            self.assertEqual(php_data["meta"]["lfs_prev_period"], "تابستان ۱۴۰۴")
            self.assertEqual(php_data["meta"]["lfs_prev_national"], 7.4)

            # Verify ascending ranking (rank 1 = lowest unemployment rate).
            ranked = json.loads(written["json"].read_text(encoding="utf-8"))
            top = min(ranked["rows"], key=lambda r: r["rank_country"])
            self.assertEqual(top["slug"], mod.PHP_PROVINCE_ORDER[0])
            self.assertEqual(top["rank_country"], 1)

    def test_rejects_bad_ci_missing_row_and_national_out_of_range(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_in = Path(tmp) / "bad.csv"
            p0 = self.reg.provinces[0]
            with csv_in.open("w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["geo_id", "raw_value"])
                w.writerow([p0.geo_id, "7.0"])
                w.writerow([p0.geo_id, "8.0"])

            meta = mod.LfsReleaseMeta(
                period_key="bad-key",
                period_fa="",
                data_year=1405,
                national=9.5,
                ci_low=7.0,
                ci_high=8.0,
                source_date="",
                source_url="ftp://invalid",
                confidence="Z",
            )
            report = mod.validate_lfs_csv(csv_in, meta, reg=self.reg)
            self.assertFalse(report.ok)
            self.assertGreaterEqual(len(report.errors), 6)
            with self.assertRaises(RuntimeError):
                mod.apply_lfs_report(report, raw_dir=Path(tmp))


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Unit tests for tools/ops/gsc_wave_index_audit.py."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gsc_wave_index_audit as gwa


class GscWaveIndexAuditTests(unittest.TestCase):
    def test_load_published_60_urls_w01_to_w06(self):
        items = gwa.load_published_wave_urls(waves=["w01", "w02", "w03", "w04", "w05", "w06"])
        self.assertEqual(len(items), 60)
        urls = {x["url"] for x in items}
        self.assertIn("https://sarzaminaryan.ir/city/tehran/", urls)
        self.assertIn("https://sarzaminaryan.ir/city/isfahan-city/", urls)
        self.assertIn("https://sarzaminaryan.ir/city/bushehr-county/", urls)
        self.assertIn("https://sarzaminaryan.ir/city/saveh/", urls)

    def test_audit_handles_zip_csv_and_inspection_json(self):
        wave_items = gwa.load_published_wave_urls(waves=["w01"])[:4]
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            # 1) Coverage ZIP with Metadata.csv + Table.csv (for item 0 = NOT_INDEXED)
            zpath = tmp / "Coverage-Drilldown.zip"
            with zipfile.ZipFile(zpath, "w") as zf:
                zf.writestr("Metadata.csv", "Property,Value\nIssue,Crawled - currently not indexed\n")
                zf.writestr("Table.csv", f"URL,Last crawled\n{wave_items[0]['url']},2026-12-03\n")

            # 2) Performance Pages.csv (for item 1 = INDEXED_PERF)
            cpath = tmp / "Pages.csv"
            cpath.write_text(
                f"Top pages,Clicks,Impressions,CTR,Position\n{wave_items[1]['url']},12,340,3.5%,6.2\n",
                encoding="utf-8",
            )

            # 3) URL Inspection API JSON (for item 2 = INDEXED)
            jpath = tmp / "inspect.json"
            jpath.write_text(
                json.dumps(
                    {
                        "results": [
                            {
                                "url": wave_items[2]["url"],
                                "inspectionResult": {
                                    "indexStatusResult": {
                                        "verdict": "PASS",
                                        "coverageState": "Submitted and indexed",
                                        "lastCrawlTime": "2026-12-03T10:15:00Z",
                                        "googleCanonical": wave_items[2]["url"],
                                    }
                                },
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )

            report = gwa.audit_urls_against_exports(wave_items, [zpath, cpath, jpath])
            self.assertEqual(report["total_urls"], 4)
            self.assertEqual(report["status_counts"]["NOT_INDEXED"], 1)
            self.assertEqual(report["status_counts"]["INDEXED_PERF"], 1)
            self.assertEqual(report["status_counts"]["INDEXED"], 1)
            self.assertEqual(report["status_counts"]["NOT_IN_EXPORT"], 1)
            md = gwa.render_markdown_report(report)
            self.assertIn("Submitted and indexed", md)
            self.assertIn("Crawled - currently not indexed", md)


if __name__ == "__main__":
    unittest.main()

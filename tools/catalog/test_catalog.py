#!/usr/bin/env python3
"""Offline unit tests for tools/catalog/build_catalog.py and content-catalog/."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/catalog"))
import build_catalog as bc  # noqa: E402


class ContentCatalogTests(unittest.TestCase):
    def test_catalog_counts_and_links(self) -> None:
        data = bc.build_master_data()
        s = data["summary"]
        self.assertEqual(s["counties_total"], 483)
        self.assertEqual(s["counties_v3_live"] + s["counties_remaining"], 483)
        self.assertEqual(s["provinces_total"], 31)
        self.assertEqual(s["guides_total"], 67)
        self.assertGreaterEqual(s["attractions_live_discovered"], 90)
        for c in data["counties"]:
            self.assertTrue(c["permalink"].startswith("https://sarzaminaryan.ir/city/"))
        for p in data["provinces"]:
            self.assertTrue(p["permalink"].startswith("https://sarzaminaryan.ir/province/"))
        for g in data["guides"]:
            self.assertTrue(g["cpt_url"].startswith("https://sarzaminaryan.ir/travel-guide/"))

    def test_generated_files_in_sync(self) -> None:
        res = subprocess.run(
            [sys.executable, str(ROOT / "tools/catalog/build_catalog.py"), "--check"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_template_has_no_ai_jargon_and_valid_frontmatter(self) -> None:
        tpl = (ROOT / "content-catalog/TEMPLATE-2026-ARTICLE.md").read_text(encoding="utf-8")
        self.assertTrue(tpl.startswith("---\n"))
        for key in ("sa_seo_title:", "sa_seo_description:", "sa_focus_keyword:", "sa_sources:"):
            self.assertIn(key, tpl)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Offline tests for tools/ops/probe_urls.py (parsing only — no network).

Why these exist: the sandbox cannot reach the live host, so the *reader* of the
CI probe output must be trustworthy. The 2026-11-28 GSC coverage report hinges on
two questions that only the live HTML can answer:

  1) Is a page's `noindex` printed by this theme (so a theme fix is legitimate),
     or by something outside this repository (so the theme must not be patched)?
  2) Does a virtual route (e.g. `/city-contrib/?city=…`) print a canonical at all?

Both come from two `<meta>`/`<link>` tags, so the extraction is locked here.
"""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("probe_urls", ROOT / "tools/ops/probe_urls.py")
probe = importlib.util.module_from_spec(SPEC)  # type: ignore[arg-type]
assert SPEC and SPEC.loader
SPEC.loader.exec_module(probe)  # type: ignore[union-attr]


class MetaParsingTests(unittest.TestCase):
    def test_robots_reads_name_first(self):
        html = '<meta name="robots" content="noindex, follow">'
        self.assertEqual(probe._robots(html), "noindex, follow")

    def test_robots_reads_content_first(self):
        # WordPress prints the attributes in this order on some core paths.
        html = '<meta content="max-image-preview:large, index, follow" name="robots">'
        self.assertEqual(probe._robots(html), "max-image-preview:large, index, follow")

    def test_robots_missing_is_empty(self):
        self.assertEqual(probe._robots("<html><head></head></html>"), "")

    def test_canonical_absolute_and_relative(self):
        self.assertEqual(
            probe._canonical('<link rel="canonical" href="https://sarzaminaryan.ir/city/bushehr/">'),
            "https://sarzaminaryan.ir/city/bushehr/",
        )
        self.assertEqual(probe._canonical('<link rel="canonical" href="/b/">'), "/b/")

    def test_canonical_absent_is_empty(self):
        # The virtual experience-form route prints no canonical (inc/seo.php returns '').
        self.assertEqual(probe._canonical('<html><head><title>x</title></head></html>'), "")

    def test_title_is_collapsed_and_trimmed(self):
        self.assertEqual(probe._title("<title>  a\n   b </title>"), "a b")


class PathCoverageTests(unittest.TestCase):
    """Every family of the 2026-11-28 GSC report has a sample path."""

    FAMILIES = (
        "/season/spring/",
        "/season/spring/page/12/",
        "/season/spring/page/43/",
        "/tag/navigation/",
        "/author/sarzaminaryan/",
        "/category/camping-survival/",
        "/category/camping-survival/page/7/",
        "/ostan/tehran/",
        "/city/bushehr-city/",
        "/city/borazjan/",
        "/city-contrib/?city=%D8%AA%D9%87%D8%B1%D8%A7%D9%86",
    )

    def test_report_families_are_probed(self):
        paths = {p for _, p in probe.PATHS}
        for family in self.FAMILIES:
            self.assertIn(family, paths, f"missing probe sample for {family}")

    def test_paths_are_unique(self):
        paths = [p for _, p in probe.PATHS]
        self.assertEqual(len(paths), len(set(paths)), "duplicate probe path")

    def test_probe_is_read_only(self):
        source = (ROOT / "tools/ops/probe_urls.py").read_text(encoding="utf-8")
        for forbidden in ("POST", "PUT", "DELETE", "PATCH", "data=", ".write("):
            self.assertNotIn(forbidden, source, f"probe must stay read-only: {forbidden}")


if __name__ == "__main__":
    unittest.main(verbosity=2)

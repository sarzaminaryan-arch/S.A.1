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

    def test_annotations_fit_the_github_limit(self):
        """GitHub keeps only 10 annotations per step — the whole table must fit.

        2026-11-28: chunk=3 gave 16 lines and my newest 16 paths were dropped
        silently, so the robots/canonical evidence for /author/, /ostan/,
        /city/bushehr-city/ and /city-contrib/?city never reached the run.
        """
        import math

        lines = math.ceil(len(probe.PATHS) / probe.ANNOTATION_CHUNK)
        self.assertLessEqual(
            lines,
            probe.ANNOTATION_MAX_LINES,
            f"{len(probe.PATHS)} paths / {probe.ANNOTATION_CHUNK} per annotation = {lines} lines",
        )
        self.assertLessEqual(probe.ANNOTATION_MAX_LINES, 10, "GitHub's per-step cap is 10 annotations")

    def test_annotation_lines_carry_robots_and_canonical(self):
        """The reader that replaces missing logs must not lose the two tags."""
        source = (ROOT / "tools/ops/probe_urls.py").read_text(encoding="utf-8")
        self.assertIn("[robots:", source)
        self.assertIn("[canon:", source)

    def test_marks_prove_content_not_just_status(self):
        """A 200 with an empty listing must be distinguishable from a real one."""
        html = '<article class="x"></article><article></article><p>موردی برای نمایش نیست</p>'
        found = probe.marks(html, "/category/camping-survival/")
        self.assertIn("کارت فهرست: 2", found)
        self.assertIn("پیام «موردی نیست»: 1", found)

    def test_marks_read_the_coordinate_and_the_neighbour(self):
        """The two defects the owner sees first: the «29,2700°» separator and a Latin slug."""
        html = '<span>29.27° N, 51.2189° E</span><a>شهرستان دشتستان</a>'
        self.assertIn("مختصات چاپ‌شده: 29.27° N, 51.2189° E", probe.marks(html, "/city/dashtestan/"))
        self.assertIn("رقم فارسی در مختصات: 0", probe.marks(html, "/city/dashtestan/"))
        # «۱۶ شهرستان» در متن نباید هشدار بدهد؛ فقط مختصاتِ فارسی‌رقم باید.
        noise = '<p>راهنمای ۱۶ شهرستان</p><span>29.27° N, 51.2189° E</span>'
        self.assertIn("رقم فارسی در مختصات: 0", probe.marks(noise, "/city/dashtestan/"))
        broken = '<span>۲۹,۲۷۰۰° N, ۵۱,۲۱۸۹° E</span>'
        self.assertIn("رقم فارسی در مختصات: 2", probe.marks(broken, "/city/dashtestan/"))
        neighbour = probe.marks('<a href="/city/borazjan/">شهرستان دشتستان</a>', "/city/bushehr/")
        self.assertIn("نامک لاتین همسایه (borazjan): 1", neighbour)
        self.assertIn("نام فارسی دشتستان: 1", neighbour)

    def test_marks_ignore_the_query_string(self):
        """`?city=تهران` must not hide the marks of `/city-contrib/`."""
        self.assertEqual("/city-contrib/", probe._path_of("https://x.ir/city-contrib/?city=a"))
        self.assertEqual([], probe.marks("<article></article>", "/city-contrib/"), "no marks are declared for that path")

    def test_cache_header_is_reported(self):
        """A stale 404 from a page cache must be visible, not guessed."""
        class H:
            def get(self, key):
                return "hit" if key == "x-litespeed-cache" else None
        self.assertIn("x-litespeed-cache=hit", probe.cache_note(H()))
        self.assertEqual("", probe.cache_note(None))

    def test_probe_is_read_only(self):
        source = (ROOT / "tools/ops/probe_urls.py").read_text(encoding="utf-8")
        for forbidden in ("POST", "PUT", "DELETE", "PATCH", "data=", ".write("):
            self.assertNotIn(forbidden, source, f"probe must stay read-only: {forbidden}")


if __name__ == "__main__":
    unittest.main(verbosity=2)

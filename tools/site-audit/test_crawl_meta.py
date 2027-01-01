#!/usr/bin/env python3
"""Guard for the crawl metadata parser (PIT-42).

چرا: در خزش ۲۰۲۶-۱۲-۳۰ عنوان صفحهٔ نخست به‌جای سربرگ، از یک `<title>` نمودار
(«۳۱. البرز: ۱۱٫۶٪») پر شد، چون پارسر هر `<title>` بعدی را روی مقدار قبلی
می‌نوشت. این تست همان رگرسیون را با HTML کوچک می‌سنجد.
"""
from __future__ import annotations

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from crawl_site import MetaParser  # noqa: E402


def parse(html: str) -> MetaParser:
    parser = MetaParser()
    parser.feed(html)
    parser.close()
    return parser


class TitleCaptureTest(unittest.TestCase):
    def test_head_title_wins_over_chart_titles(self) -> None:
        html = (
            "<html><head><title>سرزمین آریان | رتبه‌بندی</title></head>"
            "<body><div><title>۳۱. البرز: ۱۱٫۶٪</title></div>"
            "<svg><title>۱. خراسان جنوبی: ۳٫۸٪</title></svg></body></html>"
        )
        self.assertEqual(parse(html).title, "سرزمین آریان | رتبه‌بندی")

    def test_title_outside_head_is_ignored(self) -> None:
        html = "<html><head></head><body><title>نشتی</title></body></html>"
        self.assertEqual(parse(html).title, "")

    def test_svg_titles_never_leak(self) -> None:
        html = "<html><head><title>برند</title></head><body><svg><title>نمودار</title></svg></body></html>"
        self.assertEqual(parse(html).title, "برند")

    def test_robots_and_h1_still_parse(self) -> None:
        html = (
            "<html><head><title>ت</title>"
            '<meta name="robots" content="noindex, follow"></head>'
            "<body><h1>عنوان اصلی</h1></body></html>"
        )
        parser = parse(html)
        self.assertEqual(parser.robots_meta, "noindex, follow")
        self.assertEqual(parser.headings[1], ["عنوان اصلی"])


if __name__ == "__main__":
    unittest.main()

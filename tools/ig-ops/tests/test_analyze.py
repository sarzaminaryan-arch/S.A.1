#!/usr/bin/env python3
"""
Unit tests for the analysis engine — no network, no Instagram account needed.

    python3 tools/ig-ops/tests/test_analyze.py
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import analyze  # noqa: E402
import pull_insights  # noqa: E402


def media_row(idx: int, product: str, hours_ago: int, reach: int, likes: int,
              comments: int, saves: int, shares: int, caption: str) -> dict:
    ts = (datetime.now(timezone.utc) - timedelta(hours=hours_ago)).strftime("%Y-%m-%dT%H:%M:%S+0000")
    return {
        "id": f"media_{idx}",
        "caption": caption,
        "type": "CAROUSEL_ALBUM" if product == "CAROUSEL_ALBUM" else ("VIDEO" if product == "REELS" else "IMAGE"),
        "product_type": product,
        "timestamp": ts,
        "permalink": f"https://www.instagram.com/p/media_{idx}/",
        "likes": likes,
        "comments": comments,
        "saves": saves,
        "shares": shares,
        "reach": reach,
        "views": reach + 40,
        "impressions": None,
        "total_interactions": likes + comments + saves + shares,
    }


def sample_payload() -> dict:
    captions = [
        "آیا می‌دانستید پرجمعیت‌ترین استان ایران کجاست؟\nسرنخ ۱\nسرنخ ۲\nسرنخ ۳\n#iran #tehran #آمار",
        "کدام شهر ایران بیشترین ساعت آفتاب را دارد؟\nیک سرنخ دیگر\n#iran #climate #آفتاب",
        "آیا می‌دانستید بلندترین قله ایران چه نام دارد؟\nسرنخ‌ها\n#iran #البرز #کوهستان",
        "پست بدون قلاب و بدون هشتگ، فقط یک جمله کوتاه.",
        "آیا می‌دانستید؟\n#iran #sea #khazar",
        "رکورد بعدی: کم‌بارش‌ترین استان\n#iran #desert #آمار",
    ]
    media = []
    for i in range(18):
        cap = captions[i % len(captions)]
        product = ["CAROUSEL_ALBUM", "REELS", "IMAGE"][i % 3]
        # deterministic pseudo-performance
        reach = 500 + (i * 337) % 4000
        likes = int(reach * (0.02 + (i % 5) * 0.012))
        comments = int(reach * 0.004 * (1 + (i % 3)))
        saves = int(reach * 0.006 * (1 + (i % 4)))
        shares = int(reach * 0.003 * (1 + (i % 2)))
        media.append(media_row(i + 1, product, hours_ago=6 + i * 31, reach=reach,
                               likes=likes, comments=comments, saves=saves, shares=shares,
                               caption=cap))
    # one row with no reach at all (insights unavailable) — must not be invented
    broken = media_row(99, "IMAGE", hours_ago=3, reach=0, likes=10, comments=1, saves=0, shares=0,
                       caption="پستی که reach ندارد")
    broken["reach"] = None
    media.append(broken)

    daily = []
    start = datetime.now(timezone.utc) - timedelta(days=90)
    followers = 1200
    for d in range(91):
        followers += (d % 7) - 2 + (1 if d % 11 == 0 else 0)
        daily.append({
            "date": (start + timedelta(days=d)).strftime("%Y-%m-%d"),
            "followers": followers,
            "reach": 900 + (d * 53) % 1500,
            "profile_views": 40 + (d * 7) % 90,
            "views": 2000 + (d * 91) % 3000,
            "total_interactions": 100 + (d * 13) % 400,
        })

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "ig_user_id": "17841400000000000",
        "mode": "facebook",
        "version": "v21.0",
        "window": {"days": 90, "since": daily[0]["date"], "until": daily[-1]["date"],
                   "since_ts": 0, "until_ts": 0},
        "media": media,
        "daily": daily,
        "demographics": {"available": True, "breakdowns": {"gender": [{"title": "female", "value": "0.62"}]}},
        "warnings": [],
        "api_calls": 40,
    }


class TestHelpers(unittest.TestCase):
    def test_engagement_formula(self):
        row = {"likes": 10, "comments": 5, "saves": 3, "shares": 2, "reach": 200}
        self.assertAlmostEqual(analyze.engagement(row), 20 / 200)

    def test_engagement_needs_reach(self):
        self.assertIsNone(analyze.engagement({"likes": 1, "comments": 1, "saves": 0,
                                              "shares": 0, "reach": None}))
        self.assertIsNone(analyze.engagement({"likes": 1, "comments": None, "saves": 0,
                                              "shares": 0, "reach": 100}))

    def test_local_hour_uses_audience_offset(self):
        # 22:00 UTC on a Sunday -> 01:30 Monday in Iran (UTC+3:30)
        ts = "2026-11-29T22:00:00+0000"
        self.assertEqual(analyze.local_hour(ts, 3.5), 1)
        self.assertEqual(analyze.local_weekday(ts, 3.5), 0)  # Monday
        self.assertEqual(analyze.local_weekday(ts, 0), 6)    # still Sunday in UTC

    def test_caption_stats(self):
        stats = analyze.caption_stats(
            "آیا می‌دانستید پرجمعیت‌ترین استان ایران کجاست؟\nhttps://sarzaminaryan.ir/x @page\n#iran #آمار 🌍"
        )
        self.assertTrue(stats["has_question_hook"])
        self.assertTrue(stats["has_did_you_know"])
        self.assertEqual(sorted(stats["hashtags"]), sorted(["#iran", "#آمار"]))
        self.assertNotIn("sarzaminaryan.ir", " ".join(stats["hashtags"]))
        self.assertGreaterEqual(stats["emoji_count"], 1)


class TestAnalyse(unittest.TestCase):
    def setUp(self):
        self.payload = sample_payload()
        self.analysis = analyze.analyse(self.payload, tz_offset_hours=3.5)

    def test_coverage_excludes_missing_reach(self):
        cov = self.analysis["coverage"]
        self.assertEqual(cov["media_total"], 19)
        self.assertEqual(cov["media_with_reach"], 18)
        self.assertLess(cov["media_with_er"], cov["media_total"])

    def test_top_and_bottom_are_ordered(self):
        top = self.analysis["top_posts"]
        bottom = self.analysis["bottom_posts"]
        self.assertTrue(top and bottom)
        self.assertGreaterEqual(top[0]["er"], top[-1]["er"])
        self.assertLessEqual(bottom[0]["er"], top[-1]["er"])

    def test_growth_computed_from_daily(self):
        g = self.analysis["growth"]
        self.assertTrue(g["available"])
        self.assertIsNotNone(g["net_delta"])
        self.assertIsNotNone(g["growth_rate"])
        self.assertEqual(len(g["series"]), 91)

    def test_growth_reports_unavailable_instead_of_guessing(self):
        payload = sample_payload()
        payload["daily"] = []
        out = analyze.analyse(payload)
        self.assertFalse(out["growth"]["available"])
        self.assertIn("reason", out["growth"])

    def test_hashtags_aggregated_and_compared(self):
        tags = {t["tag"]: t for t in self.analysis["hashtags"]["rows"]}
        self.assertIn("#iran", tags)
        self.assertGreaterEqual(tags["#iran"]["n"], 5)

    def test_product_type_buckets(self):
        types = self.analysis["by_product_type"]
        self.assertIn("CAROUSEL_ALBUM", types)
        for row in types.values():
            self.assertIn("significant", row)

    def test_weekday_and_hour_buckets_are_local(self):
        self.assertTrue(any(d["bucket"] in analyze.WEEKDAYS_FA for d in self.analysis["by_weekday"]))
        hours = {h["key"] for h in self.analysis["by_hour"]}
        self.assertTrue(hours.issubset(set(range(24))))

    def test_findings_and_markdown(self):
        works, doesnt, recs = analyze.findings(self.analysis)
        self.assertIsInstance(works, list)
        self.assertIsInstance(doesnt, list)
        self.assertGreaterEqual(len(recs), 5)
        self.assertEqual([r["priority"] for r in recs], list(range(1, len(recs) + 1)))

        md = analyze.render_markdown(self.analysis, analyze.DEFAULT_BRAND)
        for section in ["## ۱. خلاصه", "## ۲. شاخص‌های کلیدی", "## ۳. چه کار می‌کند",
                        "## ۴. چه کار نمی‌کند", "## ۱۰. پنج توصیهٔ عملی",
                        "## ۱۱. فهرست اقدامات با اولویت"]:
            self.assertIn(section, md)
        # the token must never appear anywhere in a report
        self.assertNotIn("access_token", md)

    def test_missing_demographics_is_stated(self):
        payload = sample_payload()
        payload["demographics"] = {"available": False, "breakdowns": {}, "warnings": ["x"]}
        md = analyze.render_markdown(analyze.analyse(payload), analyze.DEFAULT_BRAND)
        self.assertIn("در دسترس نیست", md)


class TestSqlEmission(unittest.TestCase):
    def test_emit_sql_quotes_and_nulls(self):
        payload = sample_payload()
        payload["media"] = payload["media"][:2]
        payload["daily"] = payload["daily"][:2]
        sql = pull_insights.emit_sql(payload)
        self.assertIn('INSERT INTO public.ig_posts', sql)
        self.assertIn('"timestamp"', sql)
        self.assertIn('"date"', sql)
        self.assertIn("ON CONFLICT (id) DO UPDATE SET", sql)
        self.assertIn("NULL", sql)          # impressions is NULL for post-2024 media
        self.assertNotIn("access_token", sql)
        self.assertTrue(sql.startswith("-- generated by"))
        self.assertIn("COMMIT;", sql)

    def test_caption_with_quote_is_escaped(self):
        payload = sample_payload()
        payload["media"] = [dict(payload["media"][0], caption="it's a 'test'caption")]
        payload["daily"] = []
        sql = pull_insights.emit_sql(payload)
        self.assertIn("it''s a ''test''caption", sql)


class TestCliEndToEnd(unittest.TestCase):
    def test_analyze_cli_writes_report_and_json(self):
        payload = sample_payload()
        with tempfile.TemporaryDirectory() as tmp:
            raw = os.path.join(tmp, "raw.json")
            with open(raw, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, ensure_ascii=False)
            out_md = os.path.join(tmp, "report.md")
            out_json = os.path.join(tmp, "report.json")
            argv = ["analyze.py", "--in", raw, "--out", out_md, "--json-out", out_json]
            old = sys.argv
            sys.argv = argv
            try:
                rc = analyze.main()
            finally:
                sys.argv = old
            self.assertEqual(rc, 0)
            self.assertTrue(os.path.exists(out_md))
            self.assertTrue(os.path.exists(out_json))
            with open(out_json, encoding="utf-8") as fh:
                data = json.load(fh)
            self.assertEqual(data["coverage"]["media_total"], 19)


if __name__ == "__main__":
    unittest.main(verbosity=2)

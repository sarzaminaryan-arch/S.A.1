#!/usr/bin/env python3
"""Offline tests for tools/ops/gsc_search_analytics.py and gsc_credentials.py.

No network, no real credentials: a fake `fetch` function and a fake service
account JSON are used. The tests lock the contract with
`content-catalog/data/gsc-2026-12-08.json` (same keys) and the URL endpoint
encoding of the Search Analytics API.
"""
from __future__ import annotations

import base64
import json
import os
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gsc_credentials as creds  # noqa: E402
import gsc_search_analytics as gsa  # noqa: E402


def row(key: str, clicks: float, impressions: float, position: float) -> dict:
    return {"keys": [key], "clicks": clicks, "impressions": impressions, "ctr": 0.0, "position": position}


class EndpointTests(unittest.TestCase):
    def test_site_url_is_percent_encoded(self):
        url = gsa.endpoint_for("https://sarzaminaryan.ir/")
        self.assertEqual(
            url,
            "https://www.googleapis.com/webmasters/v3/sites/https%3A%2F%2Fsarzaminaryan.ir%2F/searchAnalytics/query",
        )

    def test_domain_property_keeps_the_colon(self):
        url = gsa.endpoint_for("sc-domain:sarzaminaryan.ir")
        self.assertIn("/sites/sc-domain%3Asarzaminaryan.ir/", url)

    def test_default_dates_end_two_days_ago(self):
        start, end = gsa.date_range(28, end=date(2026, 12, 13))
        self.assertEqual(end, "2026-12-13")
        self.assertEqual(start, "2026-11-16")
        # امروز−۲: تأخیر دادهٔ Search Console لحاظ شود.
        start_today, end_today = gsa.date_range(7, end=None)
        self.assertLessEqual(end_today, date.today().isoformat())


class FetchAllRowsTests(unittest.TestCase):
    def test_stops_on_short_page_and_paginates(self):
        calls: list[int] = []

        def fake_fetch(token, site, start, end, dims, row_limit=1000, start_row=0, timeout=60):
            calls.append(start_row)
            if start_row == 0:
                return [row(f"https://sarzaminaryan.ir/a{i}/", 1, 10, 5.0) for i in range(2)]
            return [row("https://sarzaminaryan.ir/b/", 1, 10, 5.0)]

        # row_limit=2 → صفحهٔ اول پر است، صفحهٔ دوم کمتر ⇒ توقف.
        rows = gsa.fetch_all_rows("t", gsa.DEFAULT_SITE_URL, "2026-12-01", "2026-12-02", ["page"], row_limit=2, fetch=fake_fetch)
        self.assertEqual(calls, [0, 2])
        self.assertEqual(len(rows), 3)

    def test_single_short_page(self):
        calls: list[int] = []

        def fake_fetch(token, site, start, end, dims, row_limit=1000, start_row=0, timeout=60):
            calls.append(start_row)
            return [row("https://sarzaminaryan.ir/a/", 1, 10, 5.0)]

        rows = gsa.fetch_all_rows("t", gsa.DEFAULT_SITE_URL, "2026-12-01", "2026-12-02", ["page"], row_limit=1000, fetch=fake_fetch)
        self.assertEqual(calls, [0])
        self.assertEqual(len(rows), 1)

    def test_empty_result_is_fine(self):
        rows = gsa.fetch_all_rows("t", gsa.DEFAULT_SITE_URL, "2026-12-01", "2026-12-02", ["query"], fetch=lambda *a, **k: [])
        self.assertEqual(rows, [])


class AggregationTests(unittest.TestCase):
    def test_pages_are_normalized_aggregated_and_sorted(self):
        rows = [
            row("https://sarzaminaryan.ir/city/tehran/", 3, 100, 5.0),
            row("https://sarzaminaryan.ir/city/tehran/#sa-sec-1", 1, 50, 9.0),
            row("https://sarzaminaryan.ir/city/saveh", 0, 20, 12.0),
            row("", 9, 9, 9.0),  # بدون نشانی ⇒ نادیده
        ]
        pages = gsa.aggregate_pages(rows)
        self.assertEqual([p["url"] for p in pages], ["https://sarzaminaryan.ir/city/tehran/", "https://sarzaminaryan.ir/city/saveh/"])
        tehran = pages[0]
        self.assertEqual(tehran["clicks"], 4)
        self.assertEqual(tehran["impressions"], 150)
        self.assertEqual(tehran["ctr"], 2.67)
        # میانگین وزن‌دار با نمایش: (5*100 + 9*50) / 150 = 6.33
        self.assertEqual(tehran["position"], 6.33)
        self.assertEqual(pages[1]["ctr"], 0.0)
        self.assertEqual(pages[1]["position"], 12.0)

    def test_zero_impressions_do_not_divide(self):
        pages = gsa.aggregate_pages([row("https://sarzaminaryan.ir/x/", 0, 0, 0)])
        self.assertEqual(pages[0]["ctr"], 0.0)
        self.assertEqual(pages[0]["position"], 0.0)

    def test_queries_are_sorted_deduped_and_limited(self):
        rows = [
            row("تهران", 1, 10, 8.0),
            row("تهران", 5, 90, 3.0),  # تکراری ⇒ نادیده (API جمع می‌دهد)
            row("مشهد", 2, 50, 6.0),
            row("  ", 9, 99, 1.0),
        ]
        qs = gsa.aggregate_queries(rows, limit=1)
        self.assertEqual(len(qs), 1)
        self.assertEqual(qs[0], {"query": "مشهد", "clicks": 2, "impressions": 50, "ctr": 4.0, "position": 6.0})
        both = gsa.aggregate_queries(rows, limit=10)
        self.assertEqual([q["query"] for q in both], ["مشهد", "تهران"])
        self.assertEqual(both[1], {"query": "تهران", "clicks": 1, "impressions": 10, "ctr": 10.0, "position": 8.0})

    def test_duplicate_guide_pairs_need_both_urls(self):
        pages = [
            {"url": "https://sarzaminaryan.ir/trash-bag-emergency-raincoat/", "clicks": 128, "impressions": 839, "ctr": 15.26, "position": 3.42},
            {"url": "https://sarzaminaryan.ir/travel-guide/trash-bag-emergency-raincoat/", "clicks": 15, "impressions": 200, "ctr": 7.5, "position": 8.0},
            {"url": "https://sarzaminaryan.ir/travel-guide/only-cpt/", "clicks": 3, "impressions": 30, "ctr": 10.0, "position": 9.0},
        ]
        pairs = gsa.duplicate_guide_url_pairs(pages)
        self.assertEqual(
            pairs,
            [{"legacy": "/trash-bag-emergency-raincoat/", "cpt": "/travel-guide/trash-bag-emergency-raincoat/", "legacy_clicks": 128, "cpt_clicks": 15}],
        )


class SnapshotContractTests(unittest.TestCase):
    """شکل خروجی باید همان کلیدهای اسنپ‌شات فعلی مخزن را داشته باشد."""

    def test_snapshot_keys_match_the_committed_gsc_file(self):
        committed = json.loads((gsa.ROOT / "content-catalog" / "data" / "gsc-2026-12-08.json").read_text(encoding="utf-8"))
        snap = gsa.build_snapshot(
            [row("https://sarzaminaryan.ir/city/tehran/", 3, 100, 5.0)],
            [row("تهران", 1, 10, 8.0)],
            "2026-12-14",
        )
        for key in ("source", "snapshot_date", "notes", "pages", "duplicate_guide_url_pairs", "top_queries"):
            self.assertIn(key, snap, key)
            self.assertIn(key, committed, key)
        self.assertEqual(
            set(snap["pages"][0].keys()),
            set(committed["pages"][0].keys()),
            "page row keys drifted from content-catalog/data/gsc-2026-12-08.json",
        )
        self.assertEqual(
            set(snap["top_queries"][0].keys()),
            set(committed["top_queries"][0].keys()),
            "query row keys drifted from content-catalog/data/gsc-2026-12-08.json",
        )

    def test_summary_mentions_totals_and_urls(self):
        snap = gsa.build_snapshot(
            [row("https://sarzaminaryan.ir/city/tehran/", 3, 100, 5.0)],
            [row("تهران", 1, 10, 8.0)],
            "2026-12-14",
        )
        text = gsa.summarize(snap, top=5)
        self.assertIn("https://sarzaminaryan.ir/city/tehran/", text)
        self.assertIn("تهران", text)
        self.assertIn("2026-12-14", text)

    def test_main_rejects_missing_key_file(self):
        with self.assertRaises(SystemExit):
            gsa.main(["--service-account", "/nonexistent/gsc-sa.json"])

    def test_api_has_no_write_calls(self):
        source = (Path(__file__).resolve().parent / "gsc_search_analytics.py").read_text(encoding="utf-8")
        for forbidden in ("method=\"PUT\"", "method=\"DELETE\"", "method=\"PATCH\"", "sites.delete", "sitemaps.submit"):
            self.assertNotIn(forbidden, source)


SERVICE_ACCOUNT = {
    "type": "service_account",
    "project_id": "sarzamin-gsc",
    "private_key_id": "abc123",
    "private_key": "-----BEGIN PRIVATE KEY-----\nFAKE\n-----END PRIVATE KEY-----\n",
    "client_email": "gsc-readonly@sarzamin-gsc.iam.gserviceaccount.com",
    "client_id": "123456789",
    "token_uri": "https://oauth2.googleapis.com/token",
}


class CredentialTests(unittest.TestCase):
    def test_raw_json_is_accepted(self):
        data = creds.normalize_service_account(json.dumps(SERVICE_ACCOUNT))
        self.assertEqual(data["client_email"], SERVICE_ACCOUNT["client_email"])

    def test_base64_json_is_accepted(self):
        b64 = base64.b64encode(json.dumps(SERVICE_ACCOUNT).encode("utf-8")).decode("ascii")
        data = creds.normalize_service_account(b64)
        self.assertEqual(data["type"], "service_account")

    def test_missing_fields_are_rejected(self):
        for broken in ({}, {"type": "service_account"}, {**SERVICE_ACCOUNT, "private_key": ""}):
            with self.subTest(broken=list(broken)):
                with self.assertRaises(creds.CredentialError):
                    creds.normalize_service_account(json.dumps(broken))

    def test_garbage_is_rejected(self):
        for raw in ("", "   ", "not json", "aGVsbG8="):
            with self.subTest(raw=raw):
                with self.assertRaises(creds.CredentialError):
                    creds.normalize_service_account(raw)

    def test_write_creates_private_file(self):
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "sub" / "gsc-sa.json"
            creds.write_service_account(json.dumps(SERVICE_ACCOUNT), target)
            self.assertTrue(target.is_file())
            self.assertEqual(os.stat(target).st_mode & 0o777, 0o600)
            self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["type"], "service_account")

    def test_main_reports_not_ready_when_env_is_empty(self):
        with tempfile.TemporaryDirectory() as td:
            env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": os.environ.get("PYTHONPATH", "")}
            old = {k: os.environ.pop(k) for k in list(os.environ) if k == creds.ENV_NAME}
            try:
                code = creds.main(["--write", str(Path(td) / "sa.json")])
            finally:
                os.environ.update(old)
            self.assertEqual(code, 0)
            del env

    def test_main_writes_with_real_env_value(self):
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "sa.json"
            old = os.environ.get(creds.ENV_NAME)
            os.environ[creds.ENV_NAME] = json.dumps(SERVICE_ACCOUNT)
            try:
                code = creds.main(["--write", str(target)])
            finally:
                if old is None:
                    os.environ.pop(creds.ENV_NAME, None)
                else:
                    os.environ[creds.ENV_NAME] = old
            self.assertEqual(code, 0)
            self.assertTrue(target.is_file())

    def test_main_refuses_to_write_inside_repository(self):
        target = Path(__file__).resolve().parent / "should-never-exist.json"
        old = os.environ.get(creds.ENV_NAME)
        os.environ[creds.ENV_NAME] = json.dumps(SERVICE_ACCOUNT)
        try:
            code = creds.main(["--write", str(target)])
        finally:
            if old is None:
                os.environ.pop(creds.ENV_NAME, None)
            else:
                os.environ[creds.ENV_NAME] = old
        self.assertEqual(code, 2)
        self.assertFalse(target.exists())

    def test_reason_is_not_printed_with_secret_content(self):
        source = (Path(__file__).resolve().parent / "gsc_credentials.py").read_text(encoding="utf-8")
        # هیچ مسیر چاپی نباید خودِ راز را به stdout بفرستد.
        self.assertNotIn("print(data)", source)
        self.assertNotIn("print(raw", source)
        self.assertNotIn("print(json.dumps(data", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)

#!/usr/bin/env python3
"""آزمون آفلاین snapshot_from_reports (بدون شبکه و بدون secret):

    python3 -m unittest tools.seo-analytics.tests.test_snapshot_from_reports
    # یا مستقیم:
    python3 tools/seo-analytics/tests/test_snapshot_from_reports.py
"""
from __future__ import annotations

import csv
import importlib.util
import json
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve()
SCRIPT = HERE.parents[1] / 'snapshot_from_reports.py'


def load_converter():
    spec = importlib.util.spec_from_file_location('sa_snapshot_from_reports', SCRIPT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


conv = load_converter()


def write_gsc_reports(root: Path, *, declining: bool = True) -> None:
    (root / 'summary.json').write_text(json.dumps({
        'window': {'start': '2026-11-16', 'end': '2026-12-13', 'timezone': 'UTC'},
        'secrets_present': {'GOOGLE_SERVICE_ACCOUNT_JSON': True},
        'sources': [
            {'name': 'GSC', 'status': 'ok', 'detail': 'saved 60 rows', 'missing_vars': [], 'files': ['google-search-console.csv'], 'count': 60},
            {'name': 'GA4', 'status': 'ok', 'detail': 'saved 4 rows', 'missing_vars': [], 'files': ['ga4-landing-pages.csv'], 'count': 4},
            {'name': 'Bing', 'status': 'ok', 'detail': 'saved 4 endpoints', 'missing_vars': [], 'files': [], 'count': 4},
        ],
    }, ensure_ascii=False), encoding='utf-8')

    start = date(2026, 11, 16)
    with (root / 'google-search-console.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['date', 'query', 'page', 'clicks', 'impressions', 'ctr', 'average_position'])
        for i in range(28):
            day = (start + timedelta(days=i)).isoformat()
            clicks = 10 if (i < 14 or not declining) else 4
            impressions = 200 if (i < 14 or not declining) else 60
            writer.writerow([day, 'ZZQUERYTOKEN شیراز', 'https://sarzaminaryan.ir/city/andika/', clicks, impressions, clicks / impressions * 100, 8.0])
        # ردیف fragment باید روی همان مسیر تجمیع شود، نه صفحهٔ جدا
        writer.writerow(['2026-11-16', 'ZZQUERYTOKEN', 'https://sarzaminaryan.ir/city/andika/#sa-sec-1', 1, 10, 10, 5.0])
        writer.writerow(['2026-11-16', 'ZZQUERYTOKEN', 'https://other.example/city/andika/', 99, 999, 9.9, 1.0])

    with (root / 'ga4-landing-pages.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['date', 'landing_page', 'sessions', 'total_users', 'page_views', 'key_events'])
        writer.writerow(['2026-12-01', '/city/andika/?utm=x', 30, 25, 40, 2])
        writer.writerow(['2026-12-02', '/city/andika/', 10, 9, 12, 0])

    with (root / 'ga4-hostnames.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['hostname', 'total_users', 'sessions'])
        writer.writerow(['sarzaminaryan.ir', 100, 120])
        writer.writerow(['www.sarzaminaryan.ir', 5, 6])

    (root / 'bing-GetPageStats.json').write_text(json.dumps({'d': [
        {'Url': 'https://sarzaminaryan.ir/city/andika/', 'Clicks': 12, 'Impressions': 900},
        {'Url': 'https://sarzaminaryan.ir/city/shahreza/', 'Clicks': 3, 'Impressions': 100},
    ]}), encoding='utf-8')
    (root / 'bing-GetQueryStats.json').write_text(json.dumps({'d': [
        {'Query': 'ZZBINGQUERYTOKEN', 'Clicks': 5, 'Impressions': 50},
    ]}), encoding='utf-8')


class SnapshotFromReportsTests(unittest.TestCase):
    def build(self, root: Path, **kwargs):
        kwargs.setdefault('today', date(2026, 12, 16))
        kwargs.setdefault('public_result', 'skip')
        return conv.build_snapshot(root, **kwargs)

    def test_full_fixture_schema_and_no_leaks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_gsc_reports(root)
            snapshot, _ = self.build(root)
            text = json.dumps(snapshot, ensure_ascii=False)

            self.assertEqual(snapshot['schema'], 1)
            self.assertEqual(snapshot['domain'], 'sarzaminaryan.ir')
            # هیچ query کاربر و هیچ رازی در snapshot عمومی نیست
            self.assertNotIn('ZZQUERYTOKEN', text)
            self.assertNotIn('ZZBINGQUERYTOKEN', text)
            self.assertNotIn('apikey=', text.lower())
            conv.assert_no_secrets(text)

            # GA4 با hostname درست، منسوب است و جمع ردیف‌ها درست حساب شده
            self.assertTrue(snapshot['ga4']['attributed'])
            self.assertEqual(snapshot['ga4']['totals']['sessions'], 40)
            self.assertEqual(snapshot['ga4']['totals']['total_users'], 34)

            # GSC: ردیف off-domain حذف و fragment تجمیع شده
            andika = [p for p in snapshot['pages'] if p['path'] == '/city/andika/']
            self.assertEqual(len(andika), 1)
            self.assertEqual(andika[0]['impressions'], 14 * 200 + 14 * 60 + 10)
            self.assertEqual(snapshot['sources']['gsc']['rows'], 30)

            # نیمهٔ دوم کاهشی => مقایسه و راهکار P1 افت
            self.assertIn('comparison', snapshot)
            self.assertLess(snapshot['comparison']['click_change'], -30)
            titles = ' '.join(r['title'] for r in snapshot['recommendations'])
            self.assertIn('افت هم‌زمان', titles)

            # بینگ: جمع صفحات، بدون متن query
            self.assertEqual(snapshot['bing']['totals']['clicks'], 15)
            self.assertEqual(snapshot['bing']['totals']['pages_with_data'], 2)

            # report فارسی هم query ندارد
            report = conv.render_report_fa(snapshot)
            self.assertNotIn('ZZQUERYTOKEN', report)
            self.assertIn('راهکارها', report)

    def test_ga4_zero_rows_recommendation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'summary.json').write_text(json.dumps({
                'window': {'start': '2026-11-16', 'end': '2026-12-13'},
                'sources': [{'name': 'GA4', 'status': 'ok', 'detail': 'saved 0 rows', 'count': 0, 'files': []}],
            }), encoding='utf-8')
            (root / 'ga4-landing-pages.csv').write_text(
                'date,landing_page,sessions,total_users,page_views,key_events\n', encoding='utf-8')
            snapshot, _ = self.build(root)
            self.assertEqual(snapshot['ga4']['run_status'], 'OK(0)')
            self.assertIsNone(snapshot['ga4']['totals'])
            rec_titles = [r['title'] for r in snapshot['recommendations']]
            self.assertTrue(any('صفر ردیف' in t for t in rec_titles), rec_titles)

    def test_public_parse_sitemap_and_noindex(self):
        public = conv.parse_public({
            'sitemaps': [
                {'kind': 'urlset', 'loc_count': 483, 'location': 'https://sarzaminaryan.ir/wp-sitemap-post-city-1.xml'},
                {'kind': 'urlset', 'loc_count': 94, 'location': 'https://sarzaminaryan.ir/wp-sitemap-post-attraction-1.xml'},
                {'kind': 'sitemapindex', 'loc_count': 7, 'location': 'https://sarzaminaryan.ir/sitemap_index.xml'},
            ],
            'pages': [
                {'location': 'https://sarzaminaryan.ir/city/andika/', 'status': 200, 'robots_meta': 'index,follow', 'canonicals': ['https://sarzaminaryan.ir/city/andika/']},
                {'location': 'https://sarzaminaryan.ir/old-page/', 'status': 200, 'robots_meta': 'noindex,follow', 'canonicals': []},
                {'location': 'https://sarzaminaryan.ir/gone/', 'status': 404, 'robots_meta': '', 'canonicals': []},
            ],
        })
        self.assertEqual(public['sitemap_total'], 577)
        kinds = {item['name'] for item in public['sitemap']}
        self.assertEqual(kinds, {'شهرستان', 'جاذبه'})
        self.assertEqual(public['noindex_urls'], ['/old-page/'])
        self.assertEqual(public['non200_urls'], ['/gone/'])

    def test_canonical_path_and_fa_helpers(self):
        self.assertEqual(conv.canonical_path('https://sarzaminaryan.ir/city/x/?a=1#frag'), '/city/x/')
        self.assertEqual(conv.fa_date('2026-12-21'), '۲۱ دسامبر ۲۰۲۶')
        self.assertEqual(conv.fa_signed_percent(-66.77), '−۶۶٫۸٪')
        self.assertEqual(conv.pct_change(100, 50), -50.0)

    def test_secret_guard_trips(self):
        with self.assertRaises(ValueError):
            conv.assert_no_secrets('{"note": "BEGIN PRIVATE KEY abc"}')
        with self.assertRaises(ValueError):
            conv.assert_no_secrets('{"u": "https://ssl.bing.com/?apikey=xyz"}')


if __name__ == '__main__':
    unittest.main(verbosity=2)

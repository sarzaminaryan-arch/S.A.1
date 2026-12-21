#!/usr/bin/env python3
"""آزمون‌های آفلاین (فقط کتابخانهٔ استاندارد) برای `scripts/collect.py`.

بررسی می‌کند که:
  - نبودِ یا نامعتبر بودن `GOOGLE_SERVICE_ACCOUNT_JSON` مانع اجرای Bing نشود؛
  - در همهٔ حالت‌ها فایل‌های `*-ERROR.txt`، `summary.json` و `summary.md` ساخته شوند؛
  - کلید سرویس‌اکانت به هر دو شکل JSON خام و base64 پذیرفته و اعتبارسنجی شود؛
  - هیچ رازی (از جمله `apikey` در URL خطای Bing یا `private_key`) در خروجی/فایل‌ها نشت نکند؛
  - صفحه‌بندی GSC/GA4، بازآزمایی Bing، خطای جزئی endpoint و کد خروج درست باشند.
"""
from __future__ import annotations

import base64
import csv
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'collect.py'


def load_collect():
    spec = importlib.util.spec_from_file_location('sa_collect', SCRIPT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules['sa_collect'] = mod
    spec.loader.exec_module(mod)
    return mod


collect = load_collect()


SAMPLE_SA = {
    'type': 'service_account',
    'project_id': 'demo-proj',
    'client_email': 'reader@demo-proj.iam.gserviceaccount.com',
    'private_key': '-----BEGIN PRIVATE KEY-----\nTOP_SECRET_KEY_VALUE\n-----END PRIVATE KEY-----\n',
    'token_uri': 'https://oauth2.googleapis.com/token',
}


class _FakeExec:
    def __init__(self, fn):
        self._fn = fn

    def execute(self, num_retries=0):
        return self._fn(num_retries)


class _FakeResponse:
    def __init__(self, status_code=200, payload=None, json_error=False):
        self.status_code = status_code
        self.ok = 200 <= status_code < 300
        self._payload = payload
        self._json_error = json_error

    def json(self):
        if self._json_error:
            raise ValueError('bad json')
        return self._payload


class CollectTests(unittest.TestCase):
    def test_report_dates_28_day_window(self):
        start, end = collect.report_dates(date(2026, 12, 16))
        self.assertEqual((start, end), ('2026-11-16', '2026-12-13'))

    def test_parse_service_account_raw_and_base64(self):
        raw = json.dumps(SAMPLE_SA)
        self.assertEqual(collect.parse_service_account_json(raw)['client_email'], SAMPLE_SA['client_email'])
        b64 = base64.b64encode(raw.encode('utf-8')).decode('ascii')
        self.assertEqual(collect.parse_service_account_json(b64)['project_id'], 'demo-proj')

    def test_parse_service_account_rejects_bad_inputs_without_echoing_secret(self):
        for bad in ('', 'not-json-not-base64!!!SECRET999', '[]', '{"type":"user"}', '{"type":"service_account"}'):
            with self.assertRaises(collect.ConfigError) as ctx:
                collect.parse_service_account_json(bad)
            self.assertNotIn('SECRET999', str(ctx.exception))

    def test_normalize_ga4_property_id(self):
        self.assertEqual(collect.normalize_ga4_property_id('123456789'), '123456789')
        self.assertEqual(collect.normalize_ga4_property_id('properties/987654321'), '987654321')
        for bad in ('', 'abc', 'properties/abc'):
            with self.assertRaises(collect.ConfigError):
                collect.normalize_ga4_property_id(bad)

    def test_oauth_trio_is_alternative_google_auth(self):
        oauth_env = {
            'GOOGLE_OAUTH_CLIENT_ID': 'dummy.apps.googleusercontent.com',
            'GOOGLE_OAUTH_CLIENT_SECRET': 'DUMMY_SECRET_VALUE',
            'GOOGLE_OAUTH_REFRESH_TOKEN': 'DUMMY_REFRESH_VALUE',
        }
        info = collect.parse_oauth_client_info(oauth_env)
        self.assertEqual(info['type'], 'authorized_user')
        self.assertEqual(info['client_id'], oauth_env['GOOGLE_OAUTH_CLIENT_ID'])
        self.assertEqual(collect.google_auth_missing(oauth_env), [])
        self.assertEqual(
            collect.google_auth_missing({'GOOGLE_SERVICE_ACCOUNT_JSON': '{}'}), []
        )
        partial = {'GOOGLE_OAUTH_CLIENT_ID': oauth_env['GOOGLE_OAUTH_CLIENT_ID']}
        missing = collect.google_auth_missing(partial)
        self.assertIn('GOOGLE_SERVICE_ACCOUNT_JSON', missing)
        self.assertIn('GOOGLE_OAUTH_CLIENT_SECRET', missing)
        self.assertIn('GOOGLE_OAUTH_REFRESH_TOKEN', missing)
        with self.assertRaises(collect.ConfigError) as ctx:
            collect.parse_oauth_client_info(partial)
        self.assertNotIn('DUMMY_SECRET_VALUE', str(ctx.exception))

    def test_oauth_auth_runs_google_sources_without_service_account(self):
        class FakeGSC:
            def searchanalytics(self):
                return self

            def query(self, siteUrl, body):
                return _FakeExec(lambda retries: {'rows': []})

        class FakeGA4:
            def properties(self):
                return self

            def runReport(self, property, body):
                return _FakeExec(lambda retries: {'rows': [], 'rowCount': 0})

        def factory(name, version, creds):
            return FakeGSC() if name == 'searchconsole' else FakeGA4()

        def oauth_creds(env):
            self.assertEqual(env.get('GOOGLE_SERVICE_ACCOUNT_JSON', ''), '')
            self.assertTrue(env.get('GOOGLE_OAUTH_REFRESH_TOKEN'))
            return object()

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'reports'
            env = {
                'GOOGLE_OAUTH_CLIENT_ID': 'dummy.apps.googleusercontent.com',
                'GOOGLE_OAUTH_CLIENT_SECRET': 'DUMMY_SECRET_VALUE',
                'GOOGLE_OAUTH_REFRESH_TOKEN': 'DUMMY_REFRESH_VALUE',
                'GSC_SITE_URL': 'sc-domain:sarzaminaryan.ir',
                'GA4_PROPERTY_ID': '123456',
            }
            with redirect_stdout(io.StringIO()):
                rc = collect.run(
                    env=env,
                    out_dir=out,
                    creds_factory=oauth_creds,
                    service_factory=factory,
                )
            self.assertEqual(rc, 0)
            summary = json.loads((out / 'summary.json').read_text(encoding='utf-8'))
            by_name = {s['name']: s['status'] for s in summary['sources']}
            self.assertEqual(by_name['GSC'], 'ok')
            self.assertEqual(by_name['GA4'], 'ok')
            self.assertFalse(
                summary['secrets_present']['GOOGLE_SERVICE_ACCOUNT_JSON']
            )
            self.assertTrue(summary['secrets_present']['GOOGLE_OAUTH_REFRESH_TOKEN'])

    def test_all_secrets_missing_writes_summary_and_exits_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'reports'
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = collect.run(env={'GITHUB_ACTIONS': 'true'}, out_dir=out, today=date(2026, 12, 16))
            self.assertEqual(rc, 1)
            for fname in ('gsc-ERROR.txt', 'ga4-ERROR.txt', 'bing-ERROR.txt', 'summary.json', 'summary.md'):
                self.assertTrue((out / fname).is_file(), fname)
            summary = json.loads((out / 'summary.json').read_text(encoding='utf-8'))
            self.assertEqual([s['status'] for s in summary['sources']], ['missing_config'] * 3)
            self.assertIn('GOOGLE_SERVICE_ACCOUNT_JSON', (out / 'gsc-ERROR.txt').read_text(encoding='utf-8'))
            self.assertIn('::warning title=GSC skipped::', buf.getvalue())
            self.assertIn('::error title=No analytics sources configured::', buf.getvalue())

    def test_missing_google_secret_still_runs_bing(self):
        def fake_get(url, params, timeout):
            return _FakeResponse(200, {'d': [{'endpoint': url.rsplit('/', 1)[-1]}]})

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'reports'
            env = {
                'GOOGLE_SERVICE_ACCOUNT_JSON': '',  # GitHub Actions sets unset secrets to empty string
                'BING_SITE_URL': 'https://sarzaminaryan.ir/',
                'BING_API_KEY': 'BING_SECRET_XYZ',
            }
            with redirect_stdout(io.StringIO()):
                rc = collect.run(env=env, out_dir=out, bing_get_fn=fake_get, sleep_fn=lambda _: None)
                rc_strict = collect.run(env=env, out_dir=out, strict=True, bing_get_fn=fake_get, sleep_fn=lambda _: None)
            self.assertEqual(rc, 0)
            self.assertEqual(rc_strict, 1)
            for ep in collect.BING_ENDPOINTS:
                self.assertTrue((out / f'bing-{ep}.json').is_file())
            self.assertTrue((out / 'gsc-ERROR.txt').is_file())
            self.assertTrue((out / 'ga4-ERROR.txt').is_file())
            self.assertFalse((out / 'bing-ERROR.txt').exists())

    def test_invalid_google_json_does_not_block_bing_and_exits_1(self):
        calls = {'creds': 0}

        def bad_creds(env):
            calls['creds'] += 1
            return collect.parse_service_account_json(env['GOOGLE_SERVICE_ACCOUNT_JSON'])

        def fake_get(url, params, timeout):
            return _FakeResponse(200, {'d': []})

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'reports'
            env = {
                'GOOGLE_SERVICE_ACCOUNT_JSON': '{broken PRIVATE_LEAK_123',
                'GSC_SITE_URL': 'sc-domain:sarzaminaryan.ir',
                'GA4_PROPERTY_ID': '123456',
                'BING_SITE_URL': 'https://sarzaminaryan.ir/',
                'BING_API_KEY': 'BING_SECRET_XYZ',
            }
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = collect.run(
                    env=env,
                    out_dir=out,
                    creds_factory=bad_creds,
                    bing_get_fn=fake_get,
                    sleep_fn=lambda _: None,
                )
            self.assertEqual(rc, 1)
            self.assertEqual(calls['creds'], 1)  # parsed once and cached for both GSC and GA4
            summary = json.loads((out / 'summary.json').read_text(encoding='utf-8'))
            by_name = {s['name']: s['status'] for s in summary['sources']}
            self.assertEqual(by_name, {'GSC': 'failed', 'GA4': 'failed', 'Bing': 'ok'})
            all_text = buf.getvalue() + ''.join(p.read_text(encoding='utf-8') for p in out.iterdir())
            self.assertNotIn('PRIVATE_LEAK_123', all_text)
            self.assertNotIn('BING_SECRET_XYZ', all_text)

    def test_bing_redacts_apikey_on_exception_and_retries_503(self):
        attempts = {'GetRankAndTrafficStats': 0}

        def fake_get(url, params, timeout):
            ep = url.rsplit('/', 1)[-1]
            if ep == 'GetRankAndTrafficStats':
                attempts[ep] += 1
                if attempts[ep] == 1:
                    return _FakeResponse(503)
                return _FakeResponse(200, {'d': [{'Clicks': 10}]})
            if ep == 'GetCrawlStats':
                raise ConnectionError(f'failed GET {url}?apikey={params["apikey"]}')
            return _FakeResponse(200, {'d': []})

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'reports'
            env = {
                'BING_SITE_URL': 'https://sarzaminaryan.ir/',
                'BING_API_KEY': 'SUPER_SECRET_BING_999',
            }
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = collect.run(env=env, out_dir=out, bing_get_fn=fake_get, sleep_fn=lambda _: None)
            self.assertEqual(rc, 1)
            self.assertEqual(attempts['GetRankAndTrafficStats'], 2)
            # Three succeeding endpoints are still written despite GetCrawlStats failing.
            self.assertTrue((out / 'bing-GetRankAndTrafficStats.json').is_file())
            self.assertTrue((out / 'bing-GetQueryStats.json').is_file())
            self.assertTrue((out / 'bing-GetPageStats.json').is_file())
            err_text = (out / 'bing-ERROR.txt').read_text(encoding='utf-8')
            self.assertIn('saved 3/4 endpoints', err_text)
            self.assertIn('GetCrawlStats: ConnectionError', err_text)
            all_text = buf.getvalue() + ''.join(p.read_text(encoding='utf-8') for p in out.iterdir())
            self.assertNotIn('SUPER_SECRET_BING_999', all_text)

    def test_gsc_and_ga4_success_and_http_error_summary(self):
        class FakeGSC:
            def searchanalytics(self):
                return self

            def query(self, siteUrl, body):
                return _FakeExec(
                    lambda retries: {
                        'rows': [
                            {'keys': ['2026-12-01', 'شیراز', 'https://sarzaminaryan.ir/city/shiraz/'],
                             'clicks': 5, 'impressions': 100, 'ctr': 0.05, 'position': 4.2}
                        ]
                    }
                )

        class FakeGA4Error(Exception):
            def __init__(self):
                super().__init__('raw error body SENSITIVE_TOKEN_777')
                self.resp = SimpleNamespace(status=403)
                self.content = json.dumps({'error': {'errors': [{'reason': 'forbidden'}]}}).encode()

        class FakeGA4:
            def properties(self):
                return self

            def runReport(self, property, body):
                return _FakeExec(lambda retries: (_ for _ in ()).throw(FakeGA4Error()))

        def factory(name, version, creds):
            return FakeGSC() if name == 'searchconsole' else FakeGA4()

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'reports'
            env = {
                'GOOGLE_SERVICE_ACCOUNT_JSON': json.dumps(SAMPLE_SA),
                'GSC_SITE_URL': 'sc-domain:sarzaminaryan.ir',
                'GA4_PROPERTY_ID': 'properties/123456',
            }
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = collect.run(
                    env=env,
                    out_dir=out,
                    creds_factory=lambda _: object(),
                    service_factory=factory,
                )
            self.assertEqual(rc, 1)
            with (out / 'google-search-console.csv').open(encoding='utf-8-sig', newline='') as f:
                rows = list(csv.reader(f))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[1][1], 'شیراز')
            ga4_err = (out / 'ga4-ERROR.txt').read_text(encoding='utf-8')
            self.assertIn('HTTP 403 (forbidden)', ga4_err)
            all_text = buf.getvalue() + ''.join(p.read_text(encoding='utf-8') for p in out.iterdir())
            self.assertNotIn('SENSITIVE_TOKEN_777', all_text)
            self.assertNotIn('TOP_SECRET_KEY_VALUE', all_text)

    def test_ga4_pagination(self):
        pages = [
            {'rows': [{'dimensionValues': [{'value': '2026-12-01'}, {'value': '/a/'}],
                       'metricValues': [{'value': '1'}, {'value': '1'}, {'value': '2'}, {'value': '0'}]}],
             'rowCount': 2},
            {'rows': [{'dimensionValues': [{'value': '2026-12-02'}, {'value': '/b/'}],
                       'metricValues': [{'value': '3'}, {'value': '2'}, {'value': '4'}, {'value': '1'}]}],
             'rowCount': 2},
        ]
        seen_offsets = []

        class FakeGA4:
            def properties(self):
                return self

            def runReport(self, property, body):
                if body.get('dimensions') == [{'name': 'hostName'}]:
                    return _FakeExec(lambda retries: {
                        'rows': [{'dimensionValues': [{'value': 'sarzaminaryan.ir'}],
                                  'metricValues': [{'value': '42'}, {'value': '50'}]}],
                        'rowCount': 1,
                    })
                seen_offsets.append(body['offset'])
                return _FakeExec(lambda retries: pages[len(seen_offsets) - 1])

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'reports'
            with redirect_stdout(io.StringIO()):
                res = collect.collect_ga4(
                    object(),
                    '2026-11-16',
                    '2026-12-13',
                    env={'GA4_PROPERTY_ID': '123'},
                    out_dir=out,
                    service_factory=lambda *_: FakeGA4(),
                )
            self.assertEqual(res.count, 2)
            self.assertEqual(seen_offsets, ['0', '1'])
            hostnames = (out / 'ga4-hostnames.csv').read_text(encoding='utf-8-sig')
            self.assertIn('sarzaminaryan.ir', hostnames)


if __name__ == '__main__':
    unittest.main()

"""جمع‌آوری زمان‌بندی‌شدهٔ گزارش‌های GSC، GA4 و Bing Webmaster (فقط‌خواندنی).

این اسکریپت طوری طراحی شده که شکست یا نبودِ رازهای یک منبع (مثلاً Google)
مانع اجرای منبع دیگر (مثلاً Bing) نشود و هرگز مقدار رازها یا نشانی حاوی
`apikey` را در خروجی، خطا یا فایل‌های پوشهٔ `reports/` چاپ نکند.

کاربرد:
    python3 scripts/collect.py [--strict]
"""
from __future__ import annotations

import argparse
import base64
import binascii
import csv
import json
import os
import re
import socket
import sys
import time
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

OUT = Path('reports')
GOOGLE_SCOPES = (
    'https://www.googleapis.com/auth/webmasters.readonly',
    'https://www.googleapis.com/auth/analytics.readonly',
)
REQUIRED_SA_FIELDS = ('type', 'client_email', 'private_key', 'token_uri')
# روش جایگزین احراز هویت گوگل (مثلاً Secretهای از قبل تنظیم‌شده در مخزن
# site-reporting): هر سه مقدار باید با هم باشند؛ در غیر این صورت Service
# Account تنها روش پشتیبانی‌شده است.
GOOGLE_OAUTH_VARS = (
    'GOOGLE_OAUTH_CLIENT_ID',
    'GOOGLE_OAUTH_CLIENT_SECRET',
    'GOOGLE_OAUTH_REFRESH_TOKEN',
)
BING_BASE = 'https://ssl.bing.com/webmaster/api.svc/json/'
BING_ENDPOINTS = (
    'GetRankAndTrafficStats',
    'GetQueryStats',
    'GetPageStats',
    'GetCrawlStats',
)
RETRYABLE_HTTP_STATUSES = frozenset({429, 500, 502, 503, 504})
DEFAULT_TIMEOUT = 45
GOOGLE_SOCKET_TIMEOUT = 60
GOOGLE_NUM_RETRIES = 3
BING_MAX_ATTEMPTS = 3
_SAFE_REASON_RE = re.compile(r'^[A-Za-z0-9_.-]{1,64}$')
_DIGITS_RE = re.compile(r'^[0-9]+$')


class ConfigError(ValueError):
    """خطای پیکربندی با پیام امن و فاقد هرگونه مقدار راز."""


class SourceFailure(RuntimeError):
    """خطای اجرای یک منبع با پیام امن (فقط نام/کد وضعیت، بدون مقدار راز)."""


@dataclass
class SourceResult:
    name: str
    status: str  # 'ok' | 'missing_config' | 'failed'
    detail: str
    missing_vars: list[str]
    files: list[str]
    count: int = 0


def report_dates(today: date | None = None) -> tuple[str, str]:
    """بازهٔ ۲۸روزهٔ فراگیر منتهی به ۳ روز پیش (بر پایهٔ تاریخ UTC)."""
    base = today if today is not None else datetime.now(timezone.utc).date()
    end = base - timedelta(days=3)
    start = end - timedelta(days=27)
    return start.isoformat(), end.isoformat()


def write_csv(path: Path, headers: list[str], rows: list[list[Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def _env_value(env: Mapping[str, str], name: str) -> str:
    return (env.get(name) or '').strip()


def _missing_env(env: Mapping[str, str], names: tuple[str, ...]) -> list[str]:
    return [name for name in names if not _env_value(env, name)]


def parse_service_account_json(raw: str) -> dict[str, Any]:
    """کلید سرویس‌اکانت Google (JSON خام یا base64) را بدون چاپ مقدار اعتبارسنجی می‌کند."""
    text = (raw or '').lstrip('\ufeff').strip()
    if not text:
        raise ConfigError('GOOGLE_SERVICE_ACCOUNT_JSON is empty')
    if not text.startswith('{'):
        try:
            text = base64.b64decode(text, validate=False).decode('utf-8').strip()
        except (binascii.Error, UnicodeDecodeError, ValueError) as exc:
            raise ConfigError(
                'GOOGLE_SERVICE_ACCOUNT_JSON is neither valid JSON nor valid base64'
            ) from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ConfigError('GOOGLE_SERVICE_ACCOUNT_JSON is not valid JSON') from exc
    if not isinstance(data, dict):
        raise ConfigError('GOOGLE_SERVICE_ACCOUNT_JSON must be a JSON object')
    if data.get('type') != 'service_account':
        raise ConfigError('GOOGLE_SERVICE_ACCOUNT_JSON field "type" must be "service_account"')
    for field in REQUIRED_SA_FIELDS:
        val = data.get(field)
        if not isinstance(val, str) or not val.strip():
            raise ConfigError(f'GOOGLE_SERVICE_ACCOUNT_JSON missing required field "{field}"')
    return data


def parse_oauth_client_info(env: Mapping[str, str]) -> dict[str, str]:
    """سه Secret مربوط به OAuth را بدون چاپ مقدار به info تبدیل می‌کند."""
    info: dict[str, str] = {}
    for name in GOOGLE_OAUTH_VARS:
        value = _env_value(env, name)
        if not value:
            raise ConfigError(f'{name} is missing')
        info[name.removeprefix('GOOGLE_OAUTH_').lower()] = value
    info['type'] = 'authorized_user'
    return info


def google_auth_missing(env: Mapping[str, str]) -> list[str]:
    """نام Secretهایی که برای احراز هویت گوگل هنوز لازم است (خالی یعنی کامل).

    اگر JSON سرویس‌اکانت باشد یا هر سه Secret مربوط به OAuth کامل باشند،
    احراز هویت کامل است. در غیر این صورت نام همهٔ گزینه‌های ممکن برگردانده
    می‌شود تا پیام خطا راه تنظیم را روشن بگوید.
    """
    if _env_value(env, 'GOOGLE_SERVICE_ACCOUNT_JSON'):
        return []
    missing_oauth = _missing_env(env, GOOGLE_OAUTH_VARS)
    if not missing_oauth:
        return []
    return ['GOOGLE_SERVICE_ACCOUNT_JSON', *missing_oauth]


def normalize_ga4_property_id(raw: str) -> str:
    value = (raw or '').strip()
    if value.startswith('properties/'):
        value = value[len('properties/') :].strip()
    if not value or not _DIGITS_RE.match(value):
        raise ConfigError('GA4_PROPERTY_ID must be a numeric property ID (e.g. 123456789)')
    return value


def google_credentials(env: Mapping[str, str] | None = None):
    source_env = os.environ if env is None else env
    raw = _env_value(source_env, 'GOOGLE_SERVICE_ACCOUNT_JSON')
    if raw:
        info = parse_service_account_json(raw)
        from google.oauth2 import service_account

        try:
            return service_account.Credentials.from_service_account_info(info, scopes=list(GOOGLE_SCOPES))
        except Exception as exc:
            raise ConfigError(f'GOOGLE_SERVICE_ACCOUNT_JSON rejected ({type(exc).__name__})') from exc

    # روش جایگزین: OAuth کاربر (Client ID/Secret/Refresh Token) — همان چیزی که
    # مخزن site-reporting استفاده می‌کند. Service Account اگر موجود باشد اولویت دارد.
    if _missing_env(source_env, GOOGLE_OAUTH_VARS):
        raise ConfigError(
            'neither GOOGLE_SERVICE_ACCOUNT_JSON nor the complete GOOGLE_OAUTH_* trio is configured'
        )
    oauth_info = parse_oauth_client_info(source_env)
    from google.oauth2.credentials import Credentials

    try:
        return Credentials.from_authorized_user_info(oauth_info, scopes=list(GOOGLE_SCOPES))
    except Exception as exc:
        raise ConfigError(f'GOOGLE_OAUTH credentials rejected ({type(exc).__name__})') from exc


def safe_error_detail(exc: Exception) -> str:
    """توضیح کوتاه و امن خطا بدون افشای رازها، کلیدها یا متن خام پاسخ/نشانی."""
    if isinstance(exc, (ConfigError, SourceFailure)):
        return str(exc)

    resp = getattr(exc, 'resp', None)
    status = getattr(resp, 'status', None)
    if isinstance(status, int):
        reason = _extract_google_reason(exc)
        if reason:
            return f'HTTP {status} ({reason})'
        return f'HTTP {status}'

    return type(exc).__name__


def _extract_google_reason(exc: Exception) -> str | None:
    content = getattr(exc, 'content', None)
    if not content:
        return None
    try:
        text = content.decode('utf-8', errors='replace') if isinstance(content, bytes) else str(content)
        payload = json.loads(text)
    except (ValueError, TypeError):
        return None
    err = payload.get('error') if isinstance(payload, dict) else None
    if not isinstance(err, dict):
        return None
    errors = err.get('errors')
    if isinstance(errors, list) and errors and isinstance(errors[0], dict):
        reason = errors[0].get('reason')
        if isinstance(reason, str) and _SAFE_REASON_RE.match(reason):
            return reason
    status_str = err.get('status')
    if isinstance(status_str, str) and _SAFE_REASON_RE.match(status_str):
        return status_str
    return None


def _build_google_service(name: str, version: str, creds: Any) -> Any:
    from googleapiclient.discovery import build

    return build(name, version, credentials=creds, cache_discovery=False)


def collect_gsc(
    creds: Any,
    start_date: str,
    end_date: str,
    *,
    env: Mapping[str, str] | None = None,
    out_dir: Path = OUT,
    service_factory: Callable[[str, str, Any], Any] = _build_google_service,
) -> SourceResult:
    source_env = os.environ if env is None else env
    site = _env_value(source_env, 'GSC_SITE_URL')
    if not site:
        raise ConfigError('GSC_SITE_URL is missing')

    api = service_factory('searchconsole', 'v1', creds)
    rows: list[list[Any]] = []
    start_row = 0
    while True:
        result = api.searchanalytics().query(
            siteUrl=site,
            body={
                'startDate': start_date,
                'endDate': end_date,
                'dimensions': ['date', 'query', 'page'],
                'rowLimit': 25000,
                'startRow': start_row,
            },
        ).execute(num_retries=GOOGLE_NUM_RETRIES)
        batch = result.get('rows', []) or []
        for item in batch:
            keys = list(item.get('keys', []))
            rows.append(
                keys
                + [
                    item.get('clicks', 0),
                    item.get('impressions', 0),
                    item.get('ctr', 0),
                    item.get('position', 0),
                ]
            )
        if len(batch) < 25000:
            break
        start_row += len(batch)

    filename = 'google-search-console.csv'
    write_csv(
        out_dir / filename,
        ['date', 'query', 'page', 'clicks', 'impressions', 'ctr', 'average_position'],
        rows,
    )
    print(f'GSC: saved {len(rows)} rows')
    return SourceResult(
        name='GSC',
        status='ok',
        detail=f'saved {len(rows)} rows',
        missing_vars=[],
        files=[filename],
        count=len(rows),
    )


def collect_ga4(
    creds: Any,
    start_date: str,
    end_date: str,
    *,
    env: Mapping[str, str] | None = None,
    out_dir: Path = OUT,
    service_factory: Callable[[str, str, Any], Any] = _build_google_service,
) -> SourceResult:
    source_env = os.environ if env is None else env
    property_id = normalize_ga4_property_id(_env_value(source_env, 'GA4_PROPERTY_ID'))

    api = service_factory('analyticsdata', 'v1beta', creds)
    rows: list[list[Any]] = []
    offset = 0
    while True:
        response = api.properties().runReport(
            property=f'properties/{property_id}',
            body={
                'dateRanges': [{'startDate': start_date, 'endDate': end_date}],
                'dimensions': [
                    {'name': 'date'},
                    {'name': 'landingPagePlusQueryString'},
                ],
                'metrics': [
                    {'name': 'sessions'},
                    {'name': 'totalUsers'},
                    {'name': 'screenPageViews'},
                    {'name': 'keyEvents'},
                ],
                'limit': '100000',
                'offset': str(offset),
            },
        ).execute(num_retries=GOOGLE_NUM_RETRIES)
        batch = response.get('rows', []) or []
        for item in batch:
            dimensions = [v.get('value', '') for v in item.get('dimensionValues', [])]
            metrics = [v.get('value', '') for v in item.get('metricValues', [])]
            rows.append(dimensions + metrics)
        row_count = int(response.get('rowCount') or len(rows))
        offset += len(batch)
        if not batch or offset >= row_count:
            break

    filename = 'ga4-landing-pages.csv'
    write_csv(
        out_dir / filename,
        ['date', 'landing_page', 'sessions', 'total_users', 'page_views', 'key_events'],
        rows,
    )
    print(f'GA4: saved {len(rows)} rows')

    # گزارش hostname جداگانه (بدون بُعد تاریخ) برای تأیید انتساب property:
    # بدون آن معلوم نیست داده مال همین دامنه است یا property اشتباه.
    # شکست این گزارش فرعی، گزارش اصلی landing page را خراب نمی‌کند.
    try:
        hostname_response = api.properties().runReport(
            property=f'properties/{property_id}',
            body={
                'dateRanges': [{'startDate': start_date, 'endDate': end_date}],
                'dimensions': [{'name': 'hostName'}],
                'metrics': [{'name': 'totalUsers'}, {'name': 'sessions'}],
                'limit': '100',
            },
        ).execute(num_retries=GOOGLE_NUM_RETRIES)
        hostname_rows: list[list[Any]] = []
        for item in hostname_response.get('rows', []) or []:
            dimensions = [v.get('value', '') for v in item.get('dimensionValues', [])]
            metrics = [v.get('value', '') for v in item.get('metricValues', [])]
            hostname_rows.append(dimensions + metrics)
        write_csv(
            out_dir / 'ga4-hostnames.csv',
            ['hostname', 'total_users', 'sessions'],
            hostname_rows,
        )
        print(f'GA4 hostnames: saved {len(hostname_rows)} rows')
    except Exception as exc:  # فقط نوع/کد وضعیت امن؛ بدنهٔ خطا هرگز چاپ نمی‌شود
        print(f'GA4 hostnames: FAILED ({safe_error_detail(exc)})')
    return SourceResult(
        name='GA4',
        status='ok',
        detail=f'saved {len(rows)} rows',
        missing_vars=[],
        files=[filename],
        count=len(rows),
    )


def _fetch_with_retry(
    get_fn: Callable[..., Any],
    url: str,
    params: dict[str, str],
    endpoint: str,
    sleep_fn: Callable[[float], None],
) -> Any:
    last_error = 'unknown error'
    for attempt in range(1, BING_MAX_ATTEMPTS + 1):
        try:
            response = get_fn(url, params=params, timeout=DEFAULT_TIMEOUT)
        except Exception as exc:
            # پیام خام RequestException ممکن است نشانی کامل با `apikey=...` را داشته باشد.
            last_error = f'{endpoint}: {type(exc).__name__}'
            if attempt < BING_MAX_ATTEMPTS:
                sleep_fn(float(attempt))
                continue
            raise SourceFailure(last_error) from None

        if response.ok:
            return response

        status_code = getattr(response, 'status_code', None)
        last_error = f'{endpoint}: HTTP {status_code}'
        if status_code in RETRYABLE_HTTP_STATUSES and attempt < BING_MAX_ATTEMPTS:
            sleep_fn(float(attempt))
            continue
        raise SourceFailure(last_error)

    raise SourceFailure(last_error)


def collect_bing(
    start_date: str,
    end_date: str,
    *,
    env: Mapping[str, str] | None = None,
    out_dir: Path = OUT,
    get_fn: Callable[..., Any] | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> SourceResult:
    del start_date, end_date  # Bing API endpointها بازهٔ پیش‌فرض خود را برمی‌گردانند.
    source_env = os.environ if env is None else env
    site = _env_value(source_env, 'BING_SITE_URL')
    key = _env_value(source_env, 'BING_API_KEY')
    if not site or not key:
        missing = [n for n, v in (('BING_SITE_URL', site), ('BING_API_KEY', key)) if not v]
        raise ConfigError(f"missing required env var(s): {', '.join(missing)}")

    session = None
    if get_fn is None:
        import requests

        session = requests.Session()
        http_get = session.get
    else:
        http_get = get_fn

    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []
    errors: list[str] = []
    try:
        for endpoint in BING_ENDPOINTS:
            try:
                response = _fetch_with_retry(
                    http_get,
                    BING_BASE + endpoint,
                    {'siteUrl': site, 'apikey': key},
                    endpoint,
                    sleep_fn,
                )
                try:
                    payload = response.json()
                except ValueError:
                    errors.append(f'{endpoint}: invalid JSON response')
                    continue
                if isinstance(payload, dict) and payload.get('ErrorCode') is not None:
                    code = payload.get('ErrorCode')
                    code_str = str(code) if isinstance(code, (int, str)) and _SAFE_REASON_RE.match(str(code)) else 'unknown'
                    errors.append(f'{endpoint}: API ErrorCode {code_str}')
                    continue
                filename = f'bing-{endpoint}.json'
                (out_dir / filename).write_text(
                    json.dumps(payload, ensure_ascii=False, indent=2),
                    encoding='utf-8',
                )
                saved.append(filename)
                print(f'Bing: saved {endpoint}')
            except SourceFailure as exc:
                errors.append(str(exc))
    finally:
        if session is not None:
            session.close()

    if errors:
        detail = '; '.join(errors)
        if saved:
            detail = f'saved {len(saved)}/{len(BING_ENDPOINTS)} endpoints; failed: {detail}'
        raise SourceFailure(detail)

    return SourceResult(
        name='Bing',
        status='ok',
        detail=f'saved {len(saved)} endpoints',
        missing_vars=[],
        files=saved,
        count=len(saved),
    )


def _write_error_file(out_dir: Path, name: str, result: SourceResult) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    lines = [f'Source: {name}', f'Status: {result.status}', f'Detail: {result.detail}']
    if result.missing_vars:
        lines.append(f"Missing secrets/env: {', '.join(result.missing_vars)}")
        lines.append('Configure them in GitHub: Settings -> Secrets and variables -> Actions.')
    (out_dir / f'{name.lower()}-ERROR.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def _render_summary_markdown(
    start_date: str,
    end_date: str,
    secret_presence: dict[str, bool],
    results: list[SourceResult],
) -> str:
    status_label = {
        'ok': '✅ OK',
        'missing_config': '⚠️ Missing secrets',
        'failed': '❌ Failed',
    }
    lines = [
        '## Analytics & Search Collection Summary',
        '',
        f'- **Window (UTC):** `{start_date}` → `{end_date}`',
        f'- **Generated (UTC):** `{datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")}`',
        '',
        '### Sources',
        '',
        '| Source | Status | Detail | Files |',
        '|---|---|---|---|',
    ]
    for res in results:
        files_text = ', '.join(f'`{f}`' for f in res.files) if res.files else '—'
        lines.append(f'| {res.name} | {status_label.get(res.status, res.status)} | {res.detail} | {files_text} |')

    lines += [
        '',
        '### Configured Secrets (presence only, no values)',
        '',
        '| Secret | Configured |',
        '|---|---|',
    ]
    for key, present in secret_presence.items():
        lines.append(f'| `{key}` | {"Yes" if present else "No"} |')
    lines.append('')
    lines.append('See `docs/ops/ANALYTICS-COLLECT-SETUP.md` for setup instructions.')
    lines.append('')
    return '\n'.join(lines)


def _emit_annotation(level: str, title: str, message: str, env: Mapping[str, str]) -> None:
    if env.get('GITHUB_ACTIONS'):
        clean = message.replace('\r', ' ').replace('\n', ' ')
        print(f'::{level} title={title}::{clean}')


def run(
    *,
    env: Mapping[str, str] | None = None,
    out_dir: Path = OUT,
    strict: bool = False,
    today: date | None = None,
    creds_factory: Callable[[Mapping[str, str]], Any] = google_credentials,
    service_factory: Callable[[str, str, Any], Any] = _build_google_service,
    bing_get_fn: Callable[..., Any] | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> int:
    source_env = os.environ if env is None else env
    out_dir.mkdir(parents=True, exist_ok=True)
    start_date, end_date = report_dates(today)
    print(f'Report window (UTC): {start_date} to {end_date}')

    secret_names = (
        'GOOGLE_SERVICE_ACCOUNT_JSON',
        *GOOGLE_OAUTH_VARS,
        'GSC_SITE_URL',
        'GA4_PROPERTY_ID',
        'BING_SITE_URL',
        'BING_API_KEY',
    )
    secret_presence = {name: bool(_env_value(source_env, name)) for name in secret_names}
    print(
        'Secrets present: '
        + ', '.join(f'{k}={"yes" if v else "no"}' for k, v in secret_presence.items())
    )

    cached_creds: dict[str, Any] = {'loaded': False, 'creds': None, 'error': None}

    def get_google_creds() -> Any:
        if not cached_creds['loaded']:
            cached_creds['loaded'] = True
            try:
                cached_creds['creds'] = creds_factory(source_env)
            except Exception as exc:
                cached_creds['error'] = safe_error_detail(exc)
        if cached_creds['error'] is not None:
            raise ConfigError(cached_creds['error'])
        return cached_creds['creds']

    # احراز هویت گوگل می‌تواند Service Account باشد یا هر سه Secret مربوط به
    # OAuth؛ کمبود هر منبع جدا از دیگری محاسبه می‌شود.
    auth_missing = google_auth_missing(source_env)
    missing_by_source: dict[str, list[str]] = {
        'GSC': [*auth_missing, *_missing_env(source_env, ('GSC_SITE_URL',))],
        'GA4': [*auth_missing, *_missing_env(source_env, ('GA4_PROPERTY_ID',))],
        'Bing': _missing_env(source_env, ('BING_SITE_URL', 'BING_API_KEY')),
    }

    specs: list[tuple[str, Callable[[], SourceResult]]] = [
        (
            'GSC',
            lambda: collect_gsc(
                get_google_creds(),
                start_date,
                end_date,
                env=source_env,
                out_dir=out_dir,
                service_factory=service_factory,
            ),
        ),
        (
            'GA4',
            lambda: collect_ga4(
                get_google_creds(),
                start_date,
                end_date,
                env=source_env,
                out_dir=out_dir,
                service_factory=service_factory,
            ),
        ),
        (
            'Bing',
            lambda: collect_bing(
                start_date,
                end_date,
                env=source_env,
                out_dir=out_dir,
                get_fn=bing_get_fn,
                sleep_fn=sleep_fn,
            ),
        ),
    ]

    results: list[SourceResult] = []
    try:
        for name, task in specs:
            missing = missing_by_source[name]
            if missing:
                if auth_missing and name in ('GSC', 'GA4'):
                    detail = (
                        'missing Google auth (set GOOGLE_SERVICE_ACCOUNT_JSON or the '
                        'complete GOOGLE_OAUTH_* trio in this repository)'
                    )
                    other_missing = [m for m in missing if m not in auth_missing]
                    if other_missing:
                        detail += f"; missing env var(s): {', '.join(other_missing)}"
                else:
                    detail = f"missing env var(s): {', '.join(missing)}"
                res = SourceResult(
                    name=name,
                    status='missing_config',
                    detail=detail,
                    missing_vars=missing,
                    files=[],
                )
                print(f'{name}: SKIPPED ({res.detail})')
                _emit_annotation('warning', f'{name} skipped', res.detail, source_env)
                _write_error_file(out_dir, name, res)
                results.append(res)
                continue

            try:
                res = task()
                results.append(res)
            except Exception as exc:
                detail = safe_error_detail(exc)
                res = SourceResult(
                    name=name,
                    status='failed',
                    detail=detail,
                    missing_vars=[],
                    files=[],
                )
                print(f'{name}: FAILED ({detail})')
                _emit_annotation('error', f'{name} failed', detail, source_env)
                _write_error_file(out_dir, name, res)
                results.append(res)
    finally:
        summary_data = {
            'window': {'start': start_date, 'end': end_date, 'timezone': 'UTC'},
            'secrets_present': secret_presence,
            'sources': [
                {
                    'name': r.name,
                    'status': r.status,
                    'detail': r.detail,
                    'missing_vars': r.missing_vars,
                    'files': r.files,
                    'count': r.count,
                }
                for r in results
            ],
        }
        (out_dir / 'summary.json').write_text(
            json.dumps(summary_data, ensure_ascii=False, indent=2) + '\n',
            encoding='utf-8',
        )
        (out_dir / 'summary.md').write_text(
            _render_summary_markdown(start_date, end_date, secret_presence, results),
            encoding='utf-8',
        )

    any_failed = any(r.status == 'failed' for r in results)
    any_missing = any(r.status == 'missing_config' for r in results)
    any_ok = any(r.status == 'ok' for r in results)

    if any_failed:
        return 1
    if not any_ok:
        msg = 'No analytics source is configured; set the required repository secrets.'
        print(msg)
        _emit_annotation('error', 'No analytics sources configured', msg, source_env)
        return 1
    if strict and any_missing:
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Collect GSC, GA4, and Bing Webmaster reports.')
    parser.add_argument(
        '--strict',
        action='store_true',
        default=_env_value(os.environ, 'COLLECT_STRICT').lower() in ('1', 'true', 'yes'),
        help='Exit non-zero if any source is missing required secrets.',
    )
    args = parser.parse_args(argv)
    socket.setdefaulttimeout(GOOGLE_SOCKET_TIMEOUT)
    return run(strict=args.strict)


if __name__ == '__main__':
    sys.exit(main())

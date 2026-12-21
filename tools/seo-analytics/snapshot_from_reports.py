#!/usr/bin/env python3
"""تبدیل خروجی scripts/collect.py به snapshot تجمیعی افزونهٔ گزارش رشد.

ورودی: پوشهٔ reports/ شامل google-search-console.csv، ga4-landing-pages.csv،
ga4-hostnames.csv (در صورت وجود)، bing-*.json و summary.json ــ همان
خروجی‌های collect.py. خروجی: snapshot.json با اسکیمای ۱ (سازگار با
wp-content/plugins/sarzamin-growth-dashboard) + گزارش فارسی markdown.

اصول امنیتی (همان سیاست افزونهٔ ۱٫۰٫۰، سخت‌گیرانه‌تر):
- عبارت‌های جست‌وجوی کاربران (query) هرگز وارد snapshot نمی‌شوند؛
  فقط شمار ردیف/جمع‌ها می‌مانند.
- هیچ credential/client_email/apikey در خروجی نیست؛ در پایان assertions
  نشت روی متن نهایی اجرا می‌شود و در صورت یافتن، نوشتن متوقف می‌شود.
- جمع ردیف‌های GA4 «کاربر یکتا» نیست (بُعددار است) و صریحاً برچسب می‌خورد.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

DOMAIN = 'sarzaminaryan.ir'
SCHEMA = 1
GENERATOR = 'snapshot_from_reports-1.0'

FA_MONTHS = ['ژانویه', 'فوریه', 'مارس', 'آوریل', 'مه', 'ژوئن',
             'ژوئیه', 'اوت', 'سپتامبر', 'اکتبر', 'نوامبر', 'دسامبر']
FA_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')


def fa_digits(text) -> str:
    return str(text).translate(FA_DIGITS)


def fa_num(value, digits: int = 0) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return '۰'
    formatted = f'{number:,.{digits}f}'
    formatted = formatted.replace(',', '٬').replace('.', '٫')
    return fa_digits(formatted)


def fa_signed_percent(value) -> str:
    sign = '+' if value > 0 else ('−' if value < 0 else '')
    return sign + fa_num(abs(float(value)), 1) + '٪'


def fa_date(value) -> str:
    """2026-12-21 -> ۲۱ دسامبر ۲۰۲۶ (ماه میلادی فارسی‌نویس)."""
    if isinstance(value, str):
        try:
            value = date.fromisoformat(value[:10])
        except ValueError:
            return fa_digits(value)
    return f'{fa_digits(value.day)} {FA_MONTHS[value.month - 1]} {fa_digits(value.year)}'


def pct_change(before: float, after: float) -> float:
    if not before:
        return 0.0
    return (after - before) / before * 100.0


def _num(value, default=0.0) -> float:
    try:
        return float(str(value).replace(',', ''))
    except (TypeError, ValueError):
        return default


def canonical_path(raw: str) -> str:
    """URL کامل یا مسیر -> مسیر تمیز (بدون query/fragment)."""
    text = (raw or '').strip()
    if '://' in text:
        path = urlsplit(text).path
    else:
        path = text.split('?')[0].split('#')[0]
    if not path.startswith('/'):
        path = '/' + path
    return path


def host_of(raw: str) -> str:
    text = (raw or '').strip()
    if '://' in text:
        return (urlsplit(text).hostname or '').lower()
    return ''


def on_domain(raw: str) -> bool:
    text = (raw or '').strip()
    if '://' not in text:
        return True  # مسیر نسبی مثل /city/x/
    host = host_of(text)
    return host == DOMAIN or host == 'www.' + DOMAIN


def read_rows(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def load_summary(reports: Path) -> dict:
    path = reports / 'summary.json'
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def source_status(summary: dict, name: str) -> dict:
    for item in summary.get('sources') or []:
        if isinstance(item, dict) and item.get('name') == name:
            return item
    return {}


def safe_detail(text: str, limit: int = 140) -> str:
    """جزئیات collect.py از پیش امن‌سازی شده‌اند؛ باز هم هر نشانی مشکوک حذف می‌شود."""
    cleaned = str(text or '')
    for marker in ('apikey=', 'private_key', 'client_email'):
        if marker in cleaned.lower():
            cleaned = cleaned.lower().replace(marker, '***')
    return cleaned[:limit]


# ---------------------------------------------------------------- GSC

def parse_gsc(reports: Path, summary: dict) -> dict | None:
    path = reports / 'google-search-console.csv'
    rows = read_rows(path)
    if not rows:
        return None
    pages: dict[str, dict] = {}
    daily: dict[str, dict] = defaultdict(lambda: {'clicks': 0.0, 'impressions': 0.0, 'pos_weighted': 0.0})
    skipped = 0
    for row in rows:
        page_raw = row.get('page') or ''
        if not on_domain(page_raw):
            skipped += 1
            continue
        path_key = canonical_path(page_raw)
        clicks = _num(row.get('clicks'))
        impressions = _num(row.get('impressions'))
        position = _num(row.get('average_position'))
        day = (row.get('date') or '').strip()
        bucket = pages.setdefault(path_key, {'clicks': 0.0, 'impressions': 0.0, 'pos_weighted': 0.0})
        bucket['clicks'] += clicks
        bucket['impressions'] += impressions
        bucket['pos_weighted'] += position * impressions
        if day:
            daily[day]['clicks'] += clicks
            daily[day]['impressions'] += impressions
            daily[day]['pos_weighted'] += position * impressions

    total_clicks = sum(p['clicks'] for p in pages.values())
    total_impr = sum(p['impressions'] for p in pages.values())
    weighted_pos = (sum(p['pos_weighted'] for p in pages.values()) / total_impr) if total_impr else 0.0

    top_pages = []
    for path_key, metrics in sorted(pages.items(), key=lambda kv: kv[1]['impressions'], reverse=True)[:25]:
        impr = metrics['impressions']
        top_pages.append({
            'path': path_key,
            'clicks': int(round(metrics['clicks'])),
            'impressions': int(round(impr)),
            'ctr': round(metrics['clicks'] / impr * 100, 2) if impr else 0.0,
            'position': round(metrics['pos_weighted'] / impr, 2) if impr else 0.0,
        })

    return {
        'status': (source_status(summary, 'GSC').get('status') or 'ok'),
        'rows': len(rows),
        'skipped_offdomain': skipped,
        'totals': {
            'clicks': int(round(total_clicks)),
            'impressions': int(round(total_impr)),
            'ctr': round(total_clicks / total_impr * 100, 3) if total_impr else 0.0,
            'position': round(weighted_pos, 2),
        },
        'pages': top_pages,
        'daily': [
            {'date': d, 'clicks': int(round(v['clicks'])),
             'impressions': int(round(v['impressions'])),
             'position': round(v['pos_weighted'] / v['impressions'], 2) if v['impressions'] else 0.0}
            for d, v in sorted(daily.items())
        ],
    }


def window_halves(daily: list[dict]) -> dict | None:
    """نیمهٔ اول در برابر نیمهٔ دوم بازه (بدون هم‌پوشانی)."""
    if len(daily) < 4:
        return None
    mid = len(daily) // 2
    first, second = daily[:mid], daily[mid:]

    def agg(items):
        clicks = sum(i['clicks'] for i in items)
        impr = sum(i['impressions'] for i in items)
        pos = (sum((i.get('position') or 0) * i['impressions'] for i in items) / impr) if impr else 0.0
        return clicks, impr, round(pos, 2)

    c1, i1, p1 = agg(first)
    c2, i2, p2 = agg(second)
    return {
        'before': {'start': first[0]['date'], 'end': first[-1]['date'], 'clicks': c1, 'impressions': i1, 'position': p1},
        'after': {'start': second[0]['date'], 'end': second[-1]['date'], 'clicks': c2, 'impressions': i2, 'position': p2},
        'click_change': round(pct_change(c1, c2), 2),
        'impression_change': round(pct_change(i1, i2), 2),
    }


def recovery_window(daily: list[dict]) -> dict | None:
    if len(daily) < 12:
        return None
    prev6, last6 = daily[-12:-6], daily[-6:]

    def agg(items):
        clicks = sum(i['clicks'] for i in items)
        impr = sum(i['impressions'] for i in items)
        pos = (sum((i.get('position') or 0) * i['impressions'] for i in items) / impr) if impr else 0.0
        return clicks, impr, round(pos, 2)

    c1, i1, p1 = agg(prev6)
    c2, i2, p2 = agg(last6)
    return {
        'before': {'start': prev6[0]['date'], 'end': prev6[-1]['date'], 'clicks': c1, 'impressions': i1, 'position': p1},
        'after': {'start': last6[0]['date'], 'end': last6[-1]['date'], 'clicks': c2, 'impressions': i2, 'position': p2},
        'click_change': round(pct_change(c1, c2), 2),
        'impression_change': round(pct_change(i1, i2), 2),
    }


# ---------------------------------------------------------------- GA4

def parse_ga4(reports: Path, summary: dict) -> dict:
    status = source_status(summary, 'GA4').get('status') or ''
    rows = read_rows(reports / 'ga4-landing-pages.csv')
    host_rows = read_rows(reports / 'ga4-hostnames.csv')

    host_top = None
    attributed = False
    if host_rows:
        def _host_users(r):
            return _num(r.get('total_users'))
        best = max(host_rows, key=_host_users)
        host_top = (best.get('hostname') or '').strip() or None
        if host_top:
            normalized = host_top.lower()
            if normalized.startswith('www.'):
                normalized = normalized[4:]
            attributed = normalized == DOMAIN

    if not rows:
        result_status = 'ok_zero_rows' if status == 'ok' else (status or 'no_data')
        return {
            'status': result_status,
            'rows': 0,
            'totals': None,
            'hostname_top': host_top,
            'attributed': attributed,
            'top_landing_paths': [],
        }

    totals = {'sessions': 0, 'total_users': 0, 'page_views': 0, 'key_events': 0}
    landing: Counter = Counter()
    for row in rows:
        sessions = int(round(_num(row.get('sessions'))))
        totals['sessions'] += sessions
        totals['total_users'] += int(round(_num(row.get('total_users'))))
        totals['page_views'] += int(round(_num(row.get('page_views') or row.get('screen_page_views'))))
        totals['key_events'] += int(round(_num(row.get('key_events'))))
        landing[canonical_path(row.get('landing_page') or '')] += sessions

    return {
        'status': status or 'ok',
        'rows': len(rows),
        'totals': totals,
        'hostname_top': host_top,
        'attributed': attributed,
        'top_landing_paths': [p for p, _ in landing.most_common(10)],
    }


# ---------------------------------------------------------------- Bing

def _bing_records(payload) -> list[dict]:
    if isinstance(payload, dict):
        for key in ('d', 'results', 'value'):
            if isinstance(payload.get(key), list):
                return [r for r in payload[key] if isinstance(r, dict)]
        return [payload]
    if isinstance(payload, list):
        return [r for r in payload if isinstance(r, dict)]
    return []


def _field(record: dict, *names: str):
    lowered = {str(k).lower(): v for k, v in record.items()}
    for name in names:
        if name in lowered:
            return lowered[name]
    return None


def parse_bing(reports: Path, summary: dict) -> dict:
    status = source_status(summary, 'Bing').get('status') or ''
    endpoints: dict[str, str] = {}
    page_totals = {'clicks': 0, 'impressions': 0, 'pages_with_data': 0}
    top_pages: list[dict] = []
    query_stats = {'rows': 0, 'clicks': 0, 'impressions': 0}
    traffic_stats = {'rows': 0, 'clicks': 0, 'impressions': 0}
    crawl_rows = 0

    for path in sorted(reports.glob('bing-*.json')):
        endpoint = path.stem.removeprefix('bing-')
        try:
            payload = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            endpoints[endpoint] = 'invalid_json'
            continue
        records = _bing_records(payload)
        endpoints[endpoint] = 'ok'
        if endpoint == 'GetPageStats':
            collected = []
            for record in records:
                url = _field(record, 'url', 'pageurl', 'page')
                if not url or not on_domain(str(url)):
                    continue
                clicks = int(round(_num(_field(record, 'clicks'))))
                impr = int(round(_num(_field(record, 'impressions', 'impression'))))
                page_totals['clicks'] += clicks
                page_totals['impressions'] += impr
                page_totals['pages_with_data'] += 1
                collected.append({'path': canonical_path(str(url)), 'clicks': clicks, 'impressions': impr})
            top_pages = sorted(collected, key=lambda r: r['impressions'], reverse=True)[:15]
        elif endpoint == 'GetQueryStats':
            # متن query هرگز ذخیره نمی‌شود؛ فقط جمع‌های عددی.
            query_stats['rows'] = len(records)
            query_stats['clicks'] = sum(int(round(_num(_field(r, 'clicks')))) for r in records)
            query_stats['impressions'] = sum(int(round(_num(_field(r, 'impressions', 'impression')))) for r in records)
        elif endpoint == 'GetRankAndTrafficStats':
            traffic_stats['rows'] = len(records)
            traffic_stats['clicks'] = sum(int(round(_num(_field(r, 'clicks')))) for r in records)
            traffic_stats['impressions'] = sum(int(round(_num(_field(r, 'impressions', 'impression')))) for r in records)
        elif endpoint == 'GetCrawlStats':
            crawl_rows = len(records)

    has_data = page_totals['pages_with_data'] > 0 or bool(top_pages)
    if has_data:
        final_status = 'ok' if status in ('ok', '') else 'partial'
    else:
        final_status = status or 'no_data'

    return {
        'status': final_status,
        'totals': page_totals if has_data else None,
        'top_pages': top_pages,
        'query_stats': query_stats,
        'traffic_stats': traffic_stats,
        'crawl_rows': crawl_rows,
        'endpoints': endpoints,
    }


# ---------------------------------------------------------------- Public audit

SITEMAP_KIND_FA = (
    (('attraction-type', 'attraction_type', 'type'), 'نوع جاذبه'),
    (('city',), 'شهرستان'),
    (('province',), 'استان'),
    (('guide',), 'راهنما'),
    (('attraction',), 'جاذبه'),
    (('categor',), 'دسته'),
    (('page',), 'صفحه'),
    (('post',), 'نوشته'),
)


def _sitemap_kind(location: str) -> str:
    name = Path(urlsplit(location).path).name.lower()
    for tokens, label in SITEMAP_KIND_FA:
        if any(token in name for token in tokens):
            return label
    return Path(name).stem or 'سایر'


def parse_public(result: dict | None) -> dict | None:
    if not result:
        return None
    composition: Counter = Counter()
    for item in result.get('sitemaps') or []:
        if item.get('kind') != 'urlset':
            continue
        try:
            count = int(item.get('loc_count') or 0)
        except (TypeError, ValueError):
            count = 0
        if count:
            composition[_sitemap_kind(str(item.get('location') or ''))] += count

    noindex_urls: list[str] = []
    non200_urls: list[str] = []
    canonical_mismatch: list[str] = []
    pages = result.get('pages') or []
    for page in pages:
        url = str(page.get('location') or page.get('url') or '')
        if not url:
            continue
        path = canonical_path(url)
        robots = str(page.get('robots_meta') or '').lower()
        if 'noindex' in robots:
            noindex_urls.append(path)
        if page.get('status') not in (None, 200) and path != '/robots.txt':
            non200_urls.append(path)
        canonicals = page.get('canonicals') or []
        if canonicals and isinstance(canonicals, (list, tuple)):
            first = str(canonicals[0])
            if first and canonical_path(first) != path:
                canonical_mismatch.append(path)

    return {
        'status': 'ok',
        'checked': len(pages),
        'sitemap': [{'name': k, 'count': v} for k, v in composition.most_common()],
        'sitemap_total': sum(composition.values()),
        'noindex_urls': list(dict.fromkeys(noindex_urls)),
        'non200_urls': list(dict.fromkeys(non200_urls)),
        'canonical_mismatch_urls': list(dict.fromkeys(canonical_mismatch)),
    }


def run_public_audit() -> dict | None:
    try:
        import public_audit  # هم‌پوشه: tools/seo-analytics/public_audit.py
    except Exception:
        return None
    try:
        return parse_public(public_audit.audit(limit=60, budget=110))
    except Exception:
        return None


# ---------------------------------------------------------------- Name map

def load_name_map(path: Path | None) -> dict[str, dict[str, str]]:
    """نگاشت slug فارسی از master-catalog مخزن (اختیاری؛ فقدانش خطا نیست)."""
    sections: dict[str, dict[str, str]] = defaultdict(dict)
    if path is None or not path.is_file():
        return dict(sections)
    try:
        catalog = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return dict(sections)

    def add(section, items, name_keys):
        for item in items or []:
            if not isinstance(item, dict):
                continue
            slug = item.get('slug')
            if not slug:
                continue
            for key in name_keys:
                value = item.get(key)
                if value:
                    sections[section][slug] = str(value)
                    break

    if isinstance(catalog, dict):
        add('city', catalog.get('counties'), ('name', 'title'))
        add('province', catalog.get('provinces'), ('title', 'name'))
        add('guide', catalog.get('guides'), ('title', 'name'))
        add('', catalog.get('guides'), ('title', 'name'))
        add('attraction', catalog.get('live_attractions'), ('title', 'name'))
    return dict(sections)


def page_display_name(path: str, name_map: dict) -> str:
    parts = [p for p in path.split('/') if p]
    if not parts:
        return path
    if len(parts) >= 2 and parts[0] in name_map and parts[1] in name_map[parts[0]]:
        return name_map[parts[0]][parts[1]]
    if len(parts) == 1 and parts[0] in name_map.get('', {}):
        return name_map[''][parts[0]]
    return parts[-1]


# ---------------------------------------------------------------- Analysis

def analyze(*, gsc: dict | None, ga4: dict, bing: dict, public: dict | None,
            halves: dict | None, previous_pages: dict[str, dict] | None) -> list[dict]:
    recs: list[dict] = []

    def add(level, title, text, evidence=None, urls=None):
        # شاهد فقط مسیرهای داخلی و عدد است (بدون query/راز).
        clean_urls = [u for u in (urls or []) if isinstance(u, str) and u.startswith('/')][:10]
        recs.append({'level': level, 'title': title, 'text': text,
                     'evidence': evidence or {}, 'urls': clean_urls})

    # GA4: صفر ردیف / انتساب hostname
    if ga4.get('status') == 'ok_zero_rows':
        add('P1', 'تشخیص GA4 با صفر ردیف و تأیید انتساب',
            'گزارش GA4 اجرا شده ولی صفر ردیف برگردانده است؛ این صفر بودن بازدید نیست. شناسهٔ property و hostname برتر را با پنل GA4 تطبیق دهید و layout فایل hostname را در اجرای بعدی بررسی کنید.',
            {'وضعیت GA4': ga4.get('status'), 'hostname برتر': ga4.get('hostname_top') or 'ناموجود'})
    elif ga4.get('totals') and not ga4.get('attributed'):
        if ga4.get('hostname_top'):
            add('P1', 'hostname برتر GA4 با دامنهٔ سایت نمی‌خواند',
                'بالاترین hostname در دادهٔ GA4 این دامنه نیست؛ احتمالاً property انتخابی مال سایت دیگری است یا Data Stream اشتباه است. تا رفع این مورد، اعداد GA4 را مبنای تصمیم نگیرید.',
                {'hostname برتر': ga4.get('hostname_top')})
        else:
            add('P1', 'انتساب GA4 هنوز با hostname تأیید نشده است',
                'گزارش hostname در این اجرا موجود نبود؛ بدون آن انتساب property قطعی نیست. اجرای بعدی collector فایل ga4-hostnames.csv را می‌سازد.',
                {'وضعیت GA4': ga4.get('status')})

    # روند نیمهٔ بازه
    if halves:
        cc = halves['click_change']
        ic = halves['impression_change']
        ev = {
            'تغییر کلیک': fa_signed_percent(cc),
            'تغییر نمایش': fa_signed_percent(ic),
            'بازهٔ اول': f"{halves['before']['start']} تا {halves['before']['end']}",
            'بازهٔ دوم': f"{halves['after']['start']} تا {halves['after']['end']}",
        }
        if cc <= -30 and ic <= -30:
            add('P1', 'افت هم‌زمان کلیک و نمایش در نیمهٔ دوم بازه',
                'افت هم‌زمان هر دو سنجه بیشتر با تغییر پوشش/فیلتر داده یا حذف گروهی صفحات از نتایج می‌خواند تا افت CTR. قبل از هر فرض جریمه، تغییر property/فیلتر، ایندکس و sitemap را در همان تاریخ‌ها بررسی کنید.',
                ev)
        elif cc <= -30:
            add('P1', 'افت کلیک با نمایش تقریباً ثابت',
                'نمایش ثابت مانده ولی کلیک افت کرده است؛ نیت SERP، عنوان/توضیح و جایگاه موبایل صفحات برتر را با query×page بررسی کنید.',
                ev)
        elif cc >= 30 and ic > 0:
            add('P2', 'روند مثبت نیمهٔ دوم بازه — پایش، نه نتیجه‌گیری',
                'رشد دو هفتهٔ دوم نسبت به نیمهٔ اول دیده می‌شود؛ برای تثبیت آن یک دورهٔ کامل دیگر با همان روش صبر کنید و تغییر زودهنگام اعمال نکنید.',
                ev)

    # CTR پایین / فاصله تا صفحهٔ اول
    pages = (gsc or {}).get('pages') or []
    low_ctr = [p for p in pages if p['impressions'] >= 1000 and p['ctr'] < 1.0]
    if low_ctr:
        top = max(low_ctr, key=lambda p: p['impressions'])
        level = 'P1' if top['impressions'] >= 3000 else 'P2'
        add(level, 'CTR پایین در صفحات پرنمایش',
            'صفحات زیر نمایش بالا و CTR زیر یک درصد دارند. عنوان/توضیح/نیت موبایل و تطابق intent را بازبینی کنید؛ نمایش زیاد به‌تنهایی متناسب نبودن عنوان را ثابت نمی‌کند.',
            {'پرنمایش‌ترین': top['path'], 'نمایش': fa_num(top['impressions']), 'CTR': fa_num(top['ctr'], 2) + '٪'},
            [p['path'] for p in low_ctr[:5]])

    striking = [p for p in pages if 4 <= p['position'] <= 10.5 and p['impressions'] >= 500 and p['ctr'] < 2.0]
    if striking:
        add('P2', 'فاصلهٔ کم تا صفحهٔ اول در چند صفحه',
            'صفحات رتبهٔ ۴ تا ۱۰ با نمایش کافی، نامزد بازبینی عمق/ intent/لینک داخلی‌اند؛ یک تغییر کم‌ریسک در هر خوشه و سنجش قبل/بعد انجام دهید، نه تغییر گروهی.',
            {'تعداد صفحه': fa_num(len(striking))},
            [p['path'] for p in striking[:5]])

    # نمونهٔ عمومی sitemap
    if public:
        if public.get('noindex_urls'):
            add('P1', 'نمونهٔ noindex در صفحات داخل sitemap',
                'در نمونه‌برداری عمومی، URLهایی از sitemap با meta noindex دیده شدند. قصد index هر URL را جداگانه بررسی کنید؛ حذف سراسری یا تغییر گروهی امن نیست.',
                {'نمونهٔ بررسی‌شده': fa_num(public.get('checked', 0)),
                 'noindex در نمونه': fa_num(len(public['noindex_urls']))},
                public['noindex_urls'][:10])
        if public.get('non200_urls'):
            add('P2', 'پاسخ غیر ۲۰۰ در نمونهٔ sitemap',
                'برخی URLهای sitemap در نمونهٔ زنده پاسخ غیر ۲۰۰ دادند؛ وضعیت امروز هرکدام (ریدایرکت عمدی/404 واقعی) را پیش از هر اقدامی جدا کنید.',
                {'نمونهٔ بررسی‌شده': fa_num(public.get('checked', 0)),
                 'غیر ۲۰۰ در نمونه': fa_num(len(public['non200_urls']))},
                public['non200_urls'][:10])
        if public.get('canonical_mismatch_urls'):
            add('P2', 'canonical متفاوت از URL در نمونه',
                'در نمونهٔ عمومی چند صفحه canonical دیگری غیر از URL خودشان اعلام می‌کنند؛ فقط همان URLها را بررسی کنید و به کل سایت تعمیم ندهید.',
                {'تعداد در نمونه': fa_num(len(public['canonical_mismatch_urls']))},
                public['canonical_mismatch_urls'][:5])

    # افت صفحه نسبت به snapshot قبلی
    if previous_pages and pages:
        dropped = []
        for page in pages:
            prev = previous_pages.get(page['path'])
            if not prev:
                continue
            prev_clicks = prev.get('clicks') or 0
            if prev_clicks >= 20 and page['clicks'] <= prev_clicks * 0.5 and page['impressions'] >= 300:
                dropped.append((page, prev_clicks))
        if dropped:
            example, prev_clicks = dropped[0]
            add('P1', 'افت شدید کلیک صفحه نسبت به snapshot قبلی',
                'این صفحات بین دو snapshot دست‌کم نصف کلیک شده‌اند؛ وضعیت ایندکس زنده و تغییرهای همان بازه را برای هر URL جدا بررسی کنید.',
                {'نمونه': example['path'], 'کلیک قبلی': fa_num(prev_clicks), 'کلیک فعلی': fa_num(example['clicks'])},
                [p['path'] for p, _ in dropped[:5]])

    order = {'P1': 0, 'P2': 1}
    recs.sort(key=lambda r: order.get(r['level'], 2))
    return recs


ROADMAP = [
    {'days': '۱–۷', 'title': 'تثبیت داده و اندازه‌گیری',
     'text': 'بازبینی snapshot هفتگی؛ تأیید انتساب GA4 با hostname؛ نمونه‌برداری read-only از URLهای noindex و ریدایرکت.'},
    {'days': '۸–۱۴', 'title': 'بررسی صفحات و موبایل',
     'text': 'query×page و SERP موبایل برای صفحات پرنمایش کم-CTR؛ تطبیق sitemap با صفحات زنده؛ بررسی محتوای صفحات فاصله‌دار تا صفحهٔ اول.'},
    {'days': '۱۵–۲۱', 'title': 'تصمیم مالک و طراحی آزمون',
     'text': 'انتخاب حداکثر یک تغییر کم‌ریسک در هر خوشه با معیار قبل/بعد؛ ارائهٔ preview پیش از اجرا.'},
    {'days': '۲۲–۳۰', 'title': 'گزارش نهایی و پایش',
     'text': 'ثبت تصمیم‌ها و مقایسه با baseline؛ هیچ نتیجهٔ رتبه یا ترافیکی در ۳۰ روز تضمین نمی‌شود.'},
]


def build_snapshot(reports: Path, *, previous: dict | None = None, name_map: dict | None = None,
                   today: date | None = None, now: datetime | None = None,
                   public_result: dict | None | str = 'auto') -> tuple[dict, dict | None]:
    today = today or datetime.now(timezone.utc).date()
    now = now or datetime.now(timezone.utc)
    summary = load_summary(reports)
    window = summary.get('window') or {}
    win_start = window.get('start') or (today - timedelta(days=30)).isoformat()
    win_end = window.get('end') or (today - timedelta(days=3)).isoformat()

    gsc = parse_gsc(reports, summary)
    ga4 = parse_ga4(reports, summary)
    bing = parse_bing(reports, summary)
    if public_result == 'auto':
        public = run_public_audit()
    elif public_result == 'skip':
        public = None
    else:
        public = parse_public(public_result or {}) if public_result else None

    halves = window_halves(gsc['daily']) if gsc else None
    recovery = recovery_window(gsc['daily']) if gsc else None

    previous_pages = None
    if previous:
        raw_pages = previous.get('pages') or previous.get('city_pages') or []
        previous_pages = {p.get('path'): p for p in raw_pages if isinstance(p, dict) and p.get('path')}

    recommendations = analyze(gsc=gsc, ga4=ga4, bing=bing, public=public,
                              halves=halves, previous_pages=previous_pages)

    pages = []
    for item in (gsc or {}).get('pages') or []:
        pages.append({
            'name': page_display_name(item['path'], name_map or {}),
            'path': item['path'],
            'clicks': item['clicks'],
            'impressions': item['impressions'],
            'ctr': item['ctr'],
            'position': item['position'],
        })

    snapshot: dict = {
        'schema': SCHEMA,
        'domain': DOMAIN,
        'generator': GENERATOR,
        'generated_at': now.isoformat(),
        'title': 'گزارش تصویری رشد و عملکرد سرزمین آریان',
        'snapshot_label': 'گزارش خودکار گیت‌هاب · فقط‌خواندنی',
        'report_date': fa_date(today),
        'gsc_period': f'{fa_date(win_start)} تا {fa_date(win_end)}',
        'coverage_note': (
            'روند GSC از API رسمی در بازهٔ ۲۸روزهٔ منتهی به ۳ روز پیش (UTC) است. '
            'بخش دستگاه/کشور در collector فعلی نیست و تا افزودن آن نمایش داده نمی‌شود؛ '
            'جمع ردیف‌های GA4 کاربر یکتای دقیق نیست.'
        ),
        'sources': {
            'gsc': {'status': (gsc or {}).get('status') or source_status(summary, 'GSC').get('status') or 'no_data',
                    'rows': (gsc or {}).get('rows', 0)},
            'ga4': {'status': ga4['status'], 'attributed': ga4['attributed']},
            'bing': {'status': bing['status']},
            'public': {'status': (public or {}).get('status', 'skipped')},
        },
        'safety': (
            'گزارش فقط خواندنی است. هیچ تغییر سایت، محتوا، redirect، noindex، اتصال بیرونی یا '
            'scope OAuth در این snapshot اجرا نشده است. عبارت‌های جست‌وجوی کاربران و هیچ credential '
            'در این فایل نیست و وجود ندارد.'
        ),
        'sources_text': (
            f'منابع: API رسمی GSC/GA4/Bing در بازهٔ {win_start} تا {win_end} (UTC) از ورک‌فلوی گیت‌هاب '
            f'+ ممیزی عمومی sitemap در {fa_date(today)}. داده‌ها مکمل‌اند و جمع‌پذیر نیستند؛ '
            'جمع ردیف‌های GA4 برآورد breakdown است، نه کاربر یکتای دقیق.'
        ),
        'recommendations': recommendations,
        'priorities': [{'level': r['level'], 'title': r['title'], 'text': r['text']} for r in recommendations[:4]],
        'roadmap': ROADMAP,
        'roadmap_period': '',
        'pages_title': 'صفحات برتر بر پایهٔ نمایش در ۲۸ روز اخیر',
        'pages_note': f'بازهٔ {fa_date(win_start)} تا {fa_date(win_end)}؛ این‌ها سرنخ برای بررسی نیت و CTR هستند، نه تأیید ویرایش عنوان یا محتوا.',
        'pages': pages,
    }
    # نام قدیمی کلید برای سازگاری با snapshotهای قبلی نمایشی
    snapshot['city_pages'] = pages

    if previous and previous.get('generated_at'):
        snapshot['previous_generated_at'] = previous['generated_at']

    if gsc:
        totals = gsc['totals']
        change = halves['click_change'] if halves else 0.0
        snapshot['summary'] = [
            {'label': 'کلیک از جست‌وجوی وب', 'value': totals['clicks'],
             'display': fa_num(totals['clicks']), 'note': 'در بازهٔ ۲۸روزه · GSC', 'tone': 'teal'},
            {'label': 'نمایش در جست‌وجو', 'value': totals['impressions'],
             'display': fa_num(totals['impressions']), 'note': 'در همان بازه · GSC', 'tone': 'blue'},
            {'label': 'CTR محاسبه‌شده', 'value': totals['ctr'],
             'display': fa_num(totals['ctr'], 3) + '٪', 'note': 'کلیک تقسیم بر نمایش', 'tone': 'violet'},
            {'label': 'تغییر کلیک نیمهٔ دوم نسبت به نیمهٔ اول', 'value': change,
             'display': fa_signed_percent(change), 'note': 'دو نیمهٔ برابر همین بازه', 'tone': 'red' if change < 0 else 'teal'},
        ]
    else:
        detail = safe_detail(source_status(summary, 'GSC').get('detail') or 'no data file')
        snapshot['summary'] = [
            {'label': 'دادهٔ GSC در این اجرا نیست', 'value': 0, 'display': '—',
             'note': detail, 'tone': 'red'},
        ]

    if halves:
        before, after = halves['before'], halves['after']
        def _label(a, b):
            return f"{fa_date(a)} تا {fa_date(b)}"
        snapshot['comparison'] = {
            'title': 'نیمهٔ اول در برابر نیمهٔ دوم بازهٔ ۲۸روزه',
            'description': 'مقایسهٔ دو نیمهٔ برابر و بدون هم‌پوشانی همین بازه؛ این نمودار علت تغییر یا جریمهٔ گوگل را اثبات نمی‌کند.',
            'before': {'label': _label(before['start'], before['end']), 'clicks': before['clicks'],
                       'impressions': before['impressions'],
                       'ctr': round(before['clicks'] / before['impressions'] * 100, 3) if before['impressions'] else 0,
                       'position': before.get('position', 0)},
            'after': {'label': _label(after['start'], after['end']), 'clicks': after['clicks'],
                      'impressions': after['impressions'],
                      'ctr': round(after['clicks'] / after['impressions'] * 100, 3) if after['impressions'] else 0,
                      'position': after.get('position', 0)},
            'click_change': halves['click_change'],
            'impression_change': halves['impression_change'],
            'rank_change': round(after.get('position', 0) - before.get('position', 0), 2),
        }

    if recovery:
        snapshot['recovery'] = {
            'title': 'تغییر شش‌روز اخیر نسبت به شش‌روز قبل از آن',
            'period': f"{fa_date(recovery['before']['start'])} تا {fa_date(recovery['after']['end'])}",
            'clicks_before': recovery['before']['clicks'],
            'clicks_after': recovery['after']['clicks'],
            'click_change': recovery['click_change'],
            'impressions_before': recovery['before']['impressions'],
            'impressions_after': recovery['after']['impressions'],
            'impression_change': recovery['impression_change'],
            'position_before': recovery['before'].get('position', 0),
            'position_after': recovery['after'].get('position', 0),
            'note': 'مقایسهٔ شش‌روزه نشانهٔ کوتاه‌مدت است، نه اثبات تغییر پایدار.',
        }

    indexing_items: list[dict] = []
    if public:
        if public['noindex_urls']:
            indexing_items.append({
                'label': 'noindex در نمونهٔ صفحات sitemap', 'count': len(public['noindex_urls']),
                'date': f'نمونه‌برداری عمومی · {fa_date(today)}', 'state': 'نیازمند نمونه‌برداری',
                'note': 'نمونهٔ محدود عمومی است، نه گزارش Page Indexing گوگل؛ قصد index هر URL باید جداگانه بررسی شود.',
            })
        if public['non200_urls']:
            indexing_items.append({
                'label': 'پاسخ غیر ۲۰۰ در نمونهٔ sitemap', 'count': len(public['non200_urls']),
                'date': f'نمونه‌برداری عمومی · {fa_date(today)}', 'state': 'وضعیت زنده در نمونه',
                'note': 'برای اعلام خطای جاری هر URL، status امروز همان URL لازم است.',
            })
        snapshot['sitemap'] = public['sitemap']
        snapshot['sitemap_total'] = public['sitemap_total']
        snapshot['sitemap_note'] = (
            f"شمار URLهای فایل‌های sitemap در بررسی عمومی {fa_date(today)}؛ "
            'وجود در sitemap مدرک ایندکس‌شدن نیست.'
        )
        if public['canonical_mismatch_urls']:
            snapshot['canonical_note'] = (
                f"در نمونهٔ عمومی {fa_num(len(public['canonical_mismatch_urls']))} صفحه canonical متفاوتی "
                'از URL خودشان اعلام می‌کنند؛ فقط همان URLها را بررسی کنید.'
            )
    snapshot['indexing'] = indexing_items

    ga4_section: dict = {
        'run_status': 'OK' if ga4.get('totals') else ('OK(0)' if ga4.get('status') == 'ok_zero_rows' else ga4.get('status', '').upper()),
        'attributed': ga4.get('attributed', False),
        'hostname_top': ga4.get('hostname_top'),
        'totals': ga4.get('totals'),
        'top_landing_paths': ga4.get('top_landing_paths') or [],
    }
    if ga4.get('status') == 'ok_zero_rows':
        ga4_section['meaning'] = (
            'درخواست API موفق شد، اما گزارش بُعددار صفر ردیف برگرداند؛ این به معنی صفر بودن فعالیت سایت نیست.'
        )
        ga4_section['run_window'] = f"{fa_date(win_start)} تا {fa_date(win_end)}"
        ga4_section['next_step'] = 'شناسهٔ property و hostname را در پنل مالک تأیید کنید و اجرای بعدی را بررسی کنید؛ scopeها تغییر نکنند.'
    elif ga4.get('totals') and not ga4.get('attributed'):
        ga4_section['next_step'] = 'hostname و شناسهٔ property را با GA4 تطبیق دهید؛ تا آن زمان انتساب قطعی فرض نشود.'
    snapshot['ga4'] = ga4_section

    bing_section: dict = {
        'status': bing['status'],
        'totals': bing['totals'],
        'top_pages': bing['top_pages'],
        'note': (
            'جمع‌ها از GetPageStats بینگ است (جمع صفحات، نه لزوماً کل دقیق سایت)؛ '
            'متن عبارت‌های بینگ در snapshot ذخیره نمی‌شود.'
            if bing['totals'] else
            'در این اجرا دادهٔ نمایشی بینگ موجود نیست؛ وضعیت هر endpoint در اجرای گیت‌هاب ثبت شده است.'
        ),
    }
    snapshot['bing'] = bing_section

    gsc_detail = (gsc or {}).get('status', source_status(summary, 'GSC').get('status') or 'no_data')
    snapshot['collector'] = {
        'run': f'اجرای خودکار گیت‌هاب · {fa_date(today)}',
        'gsc': f"{gsc_detail} · {(gsc or {}).get('rows', 0)} ردیف API",
        'bing': f"{bing['status']} · {len(bing['endpoints'])} endpoint",
        'artifact': 'خروجی خام هر اجرا در Artifact همان ورک‌فلوی گیت‌هاب است؛ این snapshot فقط تجمیع بدون عبارت جست‌وجو است.',
    }

    return snapshot, public


def assert_no_secrets(serialized: str) -> None:
    lowered = serialized.lower()
    for marker in ('begin private key', 'client_email', 'apikey=', 'private_key'):
        if marker in lowered:
            raise ValueError(f'secret-shaped content detected ({marker}); refusing to write snapshot')


def render_report_fa(snapshot: dict) -> str:
    lines = [
        f"# گزارش رشد — {snapshot.get('report_date')}",
        '',
        f"- بازهٔ GSC: {snapshot.get('gsc_period')}",
        f"- تولید داده: {snapshot.get('generated_at')}",
        f"- منبع‌ها: GSC={snapshot['sources']['gsc']['status']} · GA4={snapshot['sources']['ga4']['status']} "
        f"(attributed={snapshot['sources']['ga4'].get('attributed')}) · Bing={snapshot['sources']['bing']['status']} "
        f"· Public={snapshot['sources']['public']['status']}",
        '',
        '| شاخص | مقدار |',
        '|---|---|',
    ]
    for item in snapshot.get('summary') or []:
        lines.append(f"| {item.get('label')} | {item.get('display')} |")
    lines += ['', '## صفحات برتر بر پایهٔ نمایش', '', '| صفحه | کلیک | نمایش | CTR | رتبه |', '|---|---|---|---|---|']
    for page in snapshot.get('pages') or []:
        lines.append(f"| `{page['path']}` | {page['clicks']} | {page['impressions']} | {page['ctr']}٪ | {page['position']} |")
    lines += ['', '## راهکارها', '']
    for rec in snapshot.get('recommendations') or []:
        lines.append(f"- **[{rec['level']}] {rec['title']}** — {rec['text']}")
        if rec.get('urls'):
            lines.append('  - URLها: ' + '، '.join(f"`{u}`" for u in rec['urls']))
    lines += ['', snapshot.get('sources_text') or '', '', snapshot.get('safety') or '', '']
    return '\n'.join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Build growth snapshot from collect.py reports.')
    parser.add_argument('--reports', default='reports')
    parser.add_argument('--out', required=True)
    parser.add_argument('--report-fa', default='')
    parser.add_argument('--previous', default='')
    parser.add_argument('--name-map', default='')
    parser.add_argument('--skip-public', action='store_true')
    args = parser.parse_args(argv)

    reports = Path(args.reports)
    previous = None
    if args.previous and Path(args.previous).is_file():
        try:
            previous = json.loads(Path(args.previous).read_text(encoding='utf-8'))
        except (OSError, ValueError):
            previous = None
    if isinstance(previous, dict) and previous.get('schema') != SCHEMA:
        previous = None

    snapshot, _public = build_snapshot(
        reports,
        previous=previous,
        name_map=load_name_map(Path(args.name_map) if args.name_map else None),
        public_result='skip' if args.skip_public else 'auto',
    )

    serialized = json.dumps(snapshot, ensure_ascii=False, indent=1) + '\n'
    assert_no_secrets(serialized)

    ok_sources = [k for k, v in snapshot['sources'].items() if v.get('status') == 'ok']
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(serialized, encoding='utf-8')
    if args.report_fa:
        Path(args.report_fa).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report_fa).write_text(render_report_fa(snapshot), encoding='utf-8')

    print(f"snapshot: {out_path} pages={len(snapshot.get('pages') or [])} "
          f"recommendations={len(snapshot.get('recommendations') or [])} ok_sources={','.join(ok_sources) or '-'}")
    if not ok_sources and not (snapshot['sources']['ga4']['status'] == 'ok_zero_rows'):
        print('snapshot_from_reports: no source returned ok; snapshot is still written for diagnosis.')
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
"""سنجش ساختار همهٔ صفحه‌های شهرستان روی خروجی زنده (کدام تمپلیت؟ چه ایرادی؟).

ورودی: خروجی افزونهٔ `sa-live-article-audit` (JSON) که مالک از پوشهٔ Drive می‌دهد.
خروجی: JSON هر صفحه (خانوادهٔ قالب + ایرادها) + جدول خلاصهٔ مارک‌داون.

خانواده‌ها (از رجیستری `replace_src/template.py` و سند
`docs/live-site/county-selected-template.md` — تنها تمپلیت؛ خانواده‌های v2/v3 فقط برای
طبقه‌بندی صفحه‌های قدیمیِ پیش از آن‌اند):
  v3        — خانوادهٔ قدیمی: نشانگرهای sa:sec شش بخش اجباری + `modern`/`food`
  v2        — شش‌بخشی (تا ۲۸ آبان ۱۴۰۵): intro/map/history/people/economy/stay (± notables)
  legacy-m  — ده‌بخشی پیش از 2.22.86 با نشانگر (climate/sights/tips در بدنه)
  L1        — بدون نشانگر، بدنهٔ ۱۴تیتری («معرفی شهرستان»، «مشخصات کلی»، «حقایق جالب»…)
  L2        — بدون نشانگر، بدنهٔ ۹تیتری («اطلاعات کلیدی»، «لینک‌سازی داخلی پیشنهادی»…)
  other     — بدون نشانگر و بیرون از دو الگوی بالا

این ابزار فقط می‌خواند؛ هیچ چیزی روی سایت نمی‌نویسد.

Usage:
    python3 tools/wp-agent/template_census.py google_drive/live-articles-*.json \
        [--out /tmp/census.json] [--md /tmp/census.md]
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'wp-agent' / 'replace_src'))
try:
    import theme_sources  # type: ignore
    FORBIDDEN = set(theme_sources.FORBIDDEN)
except Exception:  # pragma: no cover - fallback if theme not present
    FORBIDDEN = {'wikipedia.org', 'wikidata.org', 'wikimedia.org'}
MAP_HOSTS = {'google.com', 'maps.google.com', 'goo.gl', 'maps.app.goo.gl'}

REQUIRED = ('intro', 'map', 'history', 'people', 'economy', 'stay')
V3_NEW = ('modern', 'food')
LEGACY_MARKED = ('climate', 'sights', 'tips')
REMOVED_MARKED = ('card', 'request')

# الگوی تیتر هر بخش — همان `pattern` رجیستری template.py
SECTION_PATTERNS = {
    'intro': r'؛|معرفی شهرستان',
    'map': r'کجاست|نقشه|موقعیت جغرافیایی|موقعیت روی نقشه|همسایه|لوکیشن|جغرافیا',
    'history': r'تاریخ|پیشینه|تاریخچه|وجه تسمیه|نام‌شناسی|میراث',
    'people': r'مردم|زبان|فرهنگ|گویش',
    'economy': r'اقتصاد|معیشت|کشاورزی|صنایع|صنعت|کارِ مردم|داده‌های اقتصادی|مشاغل|محصولات',
    'stay': r'راه رسیدن|جای ماندن|چطور برسیم|راه و ارتباط|راهنمای سفر|مسیرها|نکات ایمنی|برنامه سفر|دسترسی',
}
RETIRED_HEADINGS = (
    'معرفی شهرستان', 'مشخصات کلی', 'تقسیمات کشوری', 'حقایق جالب', 'نقشه و لوکیشن',
    'مشاهیر شهرستان', 'آب و هوا', 'آب‌وهوا و بهترین زمان سفر', 'جاذبه‌های گردشگری',
    'اطلاعات کلیدی', 'لینک‌سازی داخلی پیشنهادی', 'مسیر داخلی پیشنهادی',
    'پیوندهای داخلی پیشنهادی', 'شناسنامهٔ کوتاه', 'از مردک', 'یک درخواست داریم',
    'چند نکتهٔ کوچک',
)
REQUEST_BLOCK = 'یک درخواست داریم'
PLACEHOLDERS = (
    'تطبیق با مرکز آمار لازم است', 'پس از بازبینی نقشه', 'نیازمند بررسی', 'نامشخص',
    'منبع پایهٔ شهرستان', 'تأیید نشده', 'در حال تکمیل', 'به‌زودی', 'placeholder',
    'TODO', '[منبع', 'منبع؟', 'بازبینی شود', 'تقریبی و نیازمند', 'برآوردی و', 'ثبت نشده',
)
V3_TITLE_PATTERNS = (r'راهنمای سفر به', r'تاریخچه، پیشینه و میراث تاریخی', r'موقعیت، جغرافیا و همسایه‌ها',
                     r'مردم، زبان، فرهنگ و هنرهای بومی', r'اقتصاد، مشاغل و محصولات شاخص')
EXPERIENCE_KEYS: set[str] = set()
_exp = ROOT / 'wp-content' / 'themes' / 'sarzaminaryan-child' / 'data' / 'county-experiences.php'
if _exp.exists():
    EXPERIENCE_KEYS = set(re.findall(r"^\s*'([a-z0-9-]+)'\s*=>\s*array\(", _exp.read_text(encoding='utf-8'), re.M))
MILADI_RE = re.compile(
    r'(?<![\u0600-\u06FFA-Za-z])(?:ژانویه|فوریه|مارس|آوریل|ژوئن|ژوئیه|اوت|سپتامبر|اکتبر|نوامبر|دسامبر)(?![\u0600-\u06FFA-Za-z])'
    r'|(?<![\d۰-۹])(?:19|20)[۰-۹]{2}(?![\d۰-۹])|(?<![\w/])(?:19|20)\d{2}(?![\w/])')
FA_DIGITS = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')
HTML_COMMENT = re.compile(r'<!--.*?-->', re.S)
TAG = re.compile(r'<[^>]+>')
LETTERS = re.compile(r'[^\W\d_]+', re.U)


def strip_html(html: str) -> str:
    text = HTML_COMMENT.sub(' ', html or '')
    text = TAG.sub(' ', text)
    return text.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"')


def gate_words(html: str) -> int:
    """شبیه‌سازی sa_city_word_count(): strip tags → \\p{L}+."""
    return len(LETTERS.findall(strip_html(html)))


def markers(content: str) -> list[str]:
    seen: list[str] = []
    for m in re.findall(r'<!--\s*/?sa:sec:([a-z_]+)\s*-->', content or ''):
        if m not in seen:
            seen.append(m)
    return seen


def host_of(url: str) -> str:
    m = re.match(r'https?://([^/\s|]+)', (url or '').strip())
    return m.group(1).lower().removeprefix('www.') if m else ''


def forbidden_host(h: str) -> bool:
    return h in MAP_HOSTS or any(h == d or h.endswith('.' + d) for d in FORBIDDEN)


def sources_lines(raw) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, list):
        return [str(x) for x in raw]
    return [ln for ln in re.split(r'\n|(?<=\d)\.\s', str(raw)) if ln.strip()]


def sources_stats(raw) -> dict:
    lines = sources_lines(raw)
    urls = []
    for ln in lines:
        m = re.search(r'https?://\S+', ln)
        if m:
            urls.append(m.group(0))
    ok = [u for u in urls if not forbidden_host(host_of(u))]
    wiki = [u for u in urls if 'wikipedia.org' in host_of(u)]
    gmaps = [u for u in urls if host_of(u) in MAP_HOSTS]
    return {'lines': len(lines), 'rendered': len(ok),
            'rendered_domains': len({host_of(u) for u in ok}),
            'wiki': len(wiki), 'gmaps': len(gmaps)}


def parse_coord(raw) -> float | None:
    if raw is None or str(raw).strip() == '':
        return None
    s = str(raw).translate(FA_DIGITS).replace('٫', '.').replace('٬', '').replace('°', '')
    m = re.search(r'(-?\d+(?:\.\d+)?)', s)
    if not m:
        return None
    v = float(m.group(1))
    if re.search(r'جنوبی|غربی|[SWsw]', s) and v > 0:
        v = -v
    return v


def coords_ok(meta: dict) -> bool:
    lat = parse_coord(meta.get('lat', meta.get('sa_city_latitude')))
    lng = parse_coord(meta.get('lng', meta.get('sa_city_longitude')))
    return lat is not None and lng is not None and 25 <= lat <= 40 and 44 <= lng <= 63.8


def sameas_ok(raw) -> bool:
    s = json.dumps(raw, ensure_ascii=False) if not isinstance(raw, str) else raw
    if 'wikipedia.org' not in s:
        return True  # no wiki claim → nothing broken to flag
    return '/wiki/_' not in s and '/wiki/%_' not in s


def faq_count(rec) -> int:
    f = rec.get('faq')
    if isinstance(f, list):
        return len([x for x in f if isinstance(x, dict) and x.get('q') and x.get('a')])
    raw = (rec.get('meta') or {}).get('sa_faq')
    try:
        j = json.loads(raw) if isinstance(raw, str) else raw
        return len([x for x in (j or []) if isinstance(x, dict) and x.get('q')])
    except Exception:
        return 0


def places_proxy(rec) -> int:
    meta = rec.get('meta') or {}
    n = 0
    for k, v in meta.items():
        if k.startswith('sa_cty_poi_') and v:
            n += max(1, len([x for x in re.split(r'\n| \| |\|', str(v)) if x.strip()]))
    if meta.get('extra_places'):
        n += len([x for x in str(meta['extra_places']).split('\n') if x.strip()])
    rel = rec.get('relations') or {}
    if isinstance(rel, dict):
        n += len(rel.get('attractions') or []) if isinstance(rel.get('attractions'), list) else 0
    return n


def dup_word(text: str) -> bool:
    return bool(re.search(r'(\S+ \S+) \1(?=[\s.,،؛:!؟»)\]]|$)', text))


def classify(content: str, h2: list[str]) -> tuple[str, dict]:
    mk = markers(content)
    notes: dict = {}
    if mk:
        has_new = any(x in mk for x in V3_NEW)
        missing = [r for r in REQUIRED if r not in mk]
        if any(x in mk for x in LEGACY_MARKED):
            fam = 'legacy-m'
        elif has_new:
            fam = 'v3'
        elif set(mk) <= set(REQUIRED + ('notables',)):
            fam = 'v2'
        else:
            fam = 'irregular'
        notes['missing_required'] = missing
        notes['removed_marked'] = [x for x in mk if x in REMOVED_MARKED]
        order = [x for x in mk if x in REQUIRED]
        notes['order_ok'] = order == list(REQUIRED)
        return fam, notes

    joined = ' | '.join(h2)
    l1 = any(k in joined for k in ('مشخصات کلی', 'حقایق جالب', 'نقشه و لوکیشن', 'مشاهیر شهرستان')) or \
        ('معرفی شهرستان' in h2)
    l2 = any(k in joined for k in ('اطلاعات کلیدی', 'لینک‌سازی داخلی پیشنهادی',
                                   'جغرافیا، دسترسی و بهترین زمان سفر', 'پیوندهای داخلی پیشنهادی'))
    if l1 and not l2:
        fam = 'L1'
    elif l2 and not l1:
        fam = 'L2'
    elif l1 and l2:
        fam = 'L1+L2'
    else:
        fam = 'other'
    if h2 and re.match(r'^شهرستان .+؛', h2[0]) and len(h2) > 1 and h2[1] == 'معرفی شهرستان':
        notes['dup_intro'] = True
    if any('در سال‌های اخیر' in x for x in h2):
        notes['modern_appended'] = True
    return fam, notes


def census(rec: dict) -> dict:
    content = rec.get('content') or ''
    meta = rec.get('meta') or {}
    h2 = [h['text'].strip() for h in (rec.get('headings') or []) if h.get('level') == 2]
    fam, notes = classify(content, h2)
    text = strip_html(content)
    words = gate_words(content)
    src = sources_stats(meta.get('sa_sources'))
    faq_n = faq_count(rec)
    faq_text = ' '.join((x.get('a', '') + ' ' + x.get('q', '')) for x in (rec.get('faq') or []) if isinstance(x, dict))

    # بخش‌های اجباریِ قابل‌تشخیص از روی تیترها (برای صفحه‌های بی‌نشانگر)
    found = set()
    for t in h2:
        for sid, pat in SECTION_PATTERNS.items():
            if re.search(pat, t):
                found.add(sid)
    missing_by_heading = [r for r in REQUIRED if r not in found]
    if not notes.get('missing_required'):
        notes['missing_required'] = missing_by_heading if fam.startswith('L') or fam == 'other' else []

    retired = [t for t in h2 if any(t.startswith(k) or k in t for k in RETIRED_HEADINGS)]
    placeholders = [p for p in PLACEHOLDERS if p in text]
    miladi = bool(MILADI_RE.search(text))
    per_section = words / max(1, len(h2))

    defects = OrderedDict()
    defects['no_markers'] = not markers(content)
    defects['retired_headings'] = retired
    defects['request_block'] = any(REQUEST_BLOCK in t for t in h2)
    defects['missing_required'] = notes.get('missing_required') or []
    defects['dup_intro'] = bool(notes.get('dup_intro'))
    defects['modern_appended'] = bool(notes.get('modern_appended'))
    defects['order_ok'] = notes.get('order_ok')
    defects['sources_rendered_0'] = src['rendered'] == 0
    defects['sources_wiki_only'] = src['rendered'] == 0 and src['wiki'] > 0
    defects['sources_gmaps_only'] = src['rendered'] == 0 and src['gmaps'] > 0 and src['wiki'] == 0
    defects['sources_lt2_domains'] = src['rendered_domains'] < 2
    defects['no_coords'] = not coords_ok(meta)
    defects['sameas_broken'] = not sameas_ok(meta.get('sa_schema_sameas'))
    defects['h1_in_body'] = any(h.get('level') == 1 for h in (rec.get('headings') or []))
    defects['code_fence'] = '```' in content
    defects['tables'] = bool(re.search(r'<table|wp:table|^\s*\|.*\|\s*$', content, re.M))
    defects['placeholders'] = placeholders
    defects['miladi_in_text'] = miladi
    defects['banned_bayad'] = 'باید' in text
    defects['dup_word'] = dup_word(text) or dup_word(faq_text)
    defects['faq_lt3'] = faq_n < 3
    defects['faq_n'] = faq_n
    defects['thin_700'] = words < 700
    defects['thin_300'] = words < 300
    defects['shallow_sections'] = bool(h2) and per_section < 80
    defects['words_per_h2'] = round(per_section)
    defects['places_proxy_0'] = places_proxy(rec) == 0
    defects['title_dup'] = bool(re.search(r'(شهرستان \S+)شهرستان', rec.get('title', '')))
    # تیترِ خالی: تیتری که بلافاصله تیتر دیگری پس از آن می‌آید (بدون متن)
    hs = [(int(m.group(1)), m.end(), m.start()) for m in re.finditer(r'<h([1-6])[^>]*>', content)]
    nxt = [(int(m.group(1)), m.start()) for m in re.finditer(r'</h([1-6])>', content)]
    defects['empty_headings'] = sum(
        1 for i, (lv, _e, _st) in enumerate(hs)
        if i + 1 < len(hs) and not TAG.sub('', HTML_COMMENT.sub('', content[nxt[i][1]:hs[i + 1][2]])).strip()
        and (hs[i + 1][0] <= lv or lv == 1))
    defects['block_content'] = 'wp:paragraph' in content or 'wp:heading' in content
    defects['experience_block'] = bool(meta.get('road_quality')) or rec.get('slug') in EXPERIENCE_KEYS
    defects['titles_v3'] = sum(bool(re.search(pt, ' | '.join(h2))) for pt in V3_TITLE_PATTERNS)
    defects['no_experience_block'] = not defects['experience_block']
    defects['latin_digits'] = len(re.findall(r'(?<![/\w>=":])\d{2,}', TAG.sub(' ', HTML_COMMENT.sub(' ', content)))) > 3

    prov = ((rec.get('terms') or {}).get('province_tax') or {})
    prov_name = list(prov.values())[0] if isinstance(prov, dict) and prov else (rec.get('relations') or {}).get('province_title', '')
    sel = selected_filter(rec)
    return {
        'slug': rec.get('slug'), 'title': rec.get('title'), 'wp_id': rec.get('wp_id'),
        'selected': sel,
        'province': prov_name, 'family': fam, 'markers': markers(content),
        'h2': h2, 'h2_n': len(h2), 'words_gate': words, 'words_audit': rec.get('word_count'),
        'words_per_h2': round(per_section), 'date_published': rec.get('date_published'),
        'date_modified': rec.get('date_modified'), 'sources': src, 'faq_n': faq_n,
        'defects': defects,
    }


# -- فیلتر «تمپلیت منتخب» — تعریفِ واحد از selected_template_filter.py ---------------
# از ۲ آذر ۱۴۰۵ قواعدِ تمپلیت منتخب (هفت بخش اجباری شامل `modern`، کف واژه، منابع ۲–۳)
# فقط در یک جاست: tools/wp-agent/selected_template_filter.py. این‌جا همان ثابت‌ها خوانده
# می‌شوند تا سرشماری و فیلتر هرگز از هم دور نشوند.
try:
    import selected_template_filter as _stf  # noqa: E402
    SEL_REQUIRED = tuple(_stf.REQUIRED)
    SEL_WORD_MIN = dict(_stf.WORD_MIN)
    SEL_TOTAL_MIN = int(_stf.TOTAL_MIN)
    SEL_SOURCES_MIN, SEL_SOURCES_MAX = int(_stf.SOURCES_MIN), int(_stf.SOURCES_MAX)
except Exception:  # pragma: no cover - fallback keeps the census runnable standalone
    SEL_REQUIRED = REQUIRED + ('modern',)
    SEL_WORD_MIN = dict(WORD_MIN)
    SEL_TOTAL_MIN = 1250
    SEL_SOURCES_MIN, SEL_SOURCES_MAX = 2, 3
# تیترهای ثابت رجیستری. intro = «{name}؛ {tagline}».
SELECTED_TITLES = {
    'map': 'شهرستان {n} کجاست؟ موقعیت، جغرافیا و همسایه‌ها',
    'history': 'تاریخچه، پیشینه و میراث تاریخی {n}',
    'people': 'مردم، زبان، فرهنگ و هنرهای بومی',
    'economy': 'اقتصاد، مشاغل و محصولات شاخص {n}',
    'stay': 'راهنمای سفر به {n}؛ مسیرها، اقامت و نکات ایمنی',
    'modern': '{n} امروز؛ زیرساخت، تحولات و چهرهٔ معاصر',
    'food': 'غذاها و سوغات {n}',
    'notables': 'آنچه در {n} می‌بینید و تجربه می‌کنید',
}
# کف واژهٔ هر بخش؛ modern آزاد است (دستور مالک ۲ آذر ۱۴۰۵)، food نرم.
WORD_MIN = {'intro': 150, 'map': 200, 'history': 240, 'people': 200, 'economy': 200, 'stay': 260}
WORD_MIN_OPTIONAL = {'food': 120}
RETIRED_MARKERS = ('climate', 'sights', 'tips', 'card', 'request')
MARK_RE = re.compile(r'<!--\s*(/?)sa:sec:([a-z_]+)\s*-->')


def marked_sections(content: str) -> tuple[list[tuple[str, str | None, int, bool]], list[str]]:
    """[(id, h2_text, words, closed)] به ترتیب سند + H2های بیرون از نشانگرها."""
    toks = [(m.group(2), m.group(1) == '/', m.start(), m.end()) for m in MARK_RE.finditer(content or '')]
    h2s = [(m.start(), re.sub(r'<[^>]+>', '', m.group(1)).strip())
           for m in re.finditer(r'<h2[^>]*>(.*?)</h2>', content or '', re.S)]
    out: list[tuple[str, str | None, int, bool]] = []
    covered: list[tuple[int, int]] = []
    for i, (sid, is_close, _st, en) in enumerate(toks):
        if is_close:
            continue
        j = next((k for k in range(i + 1, len(toks)) if toks[k][0] == sid and toks[k][1]), None)
        if j is None:
            out.append((sid, None, 0, False))
            continue
        body = content[en:toks[j][2]]
        h2in = [t for (p, t) in h2s if en <= p < toks[j][2]]
        out.append((sid, h2in[0] if h2in else None, gate_words(body), True))
        covered.append((en, toks[j][2]))
    outside = [t for (p, t) in h2s if not any(a <= p < b for a, b in covered)]
    return out, outside


def selected_title_ok(sid: str, h2: str | None, name: str) -> bool:
    if not h2:
        return False
    h2 = re.sub(r'\s+', ' ', h2)
    if sid == 'intro':
        return h2.startswith(name + '؛') or h2.startswith('شهرستان ' + name + '؛')
    return h2 == SELECTED_TITLES[sid].format(n=name)


def selected_filter(rec: dict) -> dict:
    """تمپلیت منتخب (نسخهٔ ۲): هفت بخش اجباریِ نشانگی‌دار به ترتیب (با `modern`) + اختیاری‌ها.

    status: pass | minor | rebuild. rebuild = ساختار غلط (بدون نشانگر / بخش اجباری غایب /
    نشانگر بازنشسته یا بسته‌نشده) → بازنویسی کامل. minor = ایراد بخش‌به‌بخش/متایی
    (تیتر، کف واژه، sameAs، منابع، مختصات، FAQ، زبان). تعریفِ قواعد:
    docs/live-site/county-selected-template.md §۸ (= selected_template_filter.py).
    """
    content = rec.get('content') or ''
    meta = rec.get('meta') or {}
    name = (rec.get('title') or '').replace('شهرستان ', '').strip()
    secs, outside = marked_sections(content)
    ids = [s[0] for s in secs]
    if not ids:
        return {'status': 'rebuild', 'reasons': ['no_markers'], 'minor': {}}
    reasons = [f'retired_marker:{m}' for m in RETIRED_MARKERS if m in ids]
    missing = [x for x in SEL_REQUIRED if x not in ids]
    if missing:
        reasons.append('missing:' + ','.join(missing))
    if not all(s[3] for s in secs):
        reasons.append('unclosed_marker')
    if reasons:
        return {'status': 'rebuild', 'reasons': reasons, 'minor': {}}
    minor: dict = {}
    order = [x for x in ids if x in SEL_REQUIRED]
    if order != list(SEL_REQUIRED):
        minor['order'] = order
    bad = [s[0] for s in secs if s[0] in SELECTED_TITLES and not selected_title_ok(s[0], s[1], name)]
    intro_ok = any(s[0] == 'intro' and selected_title_ok('intro', s[1], name) for s in secs)
    if bad or not intro_ok:
        minor['titles'] = bad + ([] if intro_ok else ['intro'])
    if outside:
        minor['extra_h2'] = outside[:3]
    low = [(s[0], s[2]) for s in secs if s[0] in SEL_WORD_MIN and s[2] < SEL_WORD_MIN[s[0]]]
    if low:
        minor['section_below_min'] = low
    total = sum(s[2] for s in secs if s[0] in SEL_WORD_MIN)
    if total < SEL_TOTAL_MIN:
        minor['total_below_min'] = total
    if any(s[0] == 'modern' and s[2] < 20 for s in secs):
        minor['modern_stub'] = 1
    low_opt = [(s[0], s[2]) for s in secs if s[0] in WORD_MIN_OPTIONAL and s[2] < WORD_MIN_OPTIONAL[s[0]]]
    text = strip_html(content)
    ph = [p for p in PLACEHOLDERS if p in text]
    if ph:
        minor['placeholders'] = ph
    if 'باید' in text:
        minor['bayad'] = text.count('باید')
    if dup_word(text):
        minor['dup_word'] = 1
    if any(h.get('level') == 1 for h in (rec.get('headings') or [])):
        minor['h1_body'] = 1
    if '```' in content:
        minor['code_fence'] = 1
    if re.search(r'<table|wp:table', content):
        minor['tables'] = 1
    st = sources_stats(meta.get('sa_sources'))
    if st['rendered_domains'] < SEL_SOURCES_MIN:
        minor['sources'] = st['rendered_domains']
    if st.get('rendered', 0) > SEL_SOURCES_MAX:
        minor['sources_over_max'] = st.get('rendered')
    if faq_count(rec) < 3:
        minor['faq'] = faq_count(rec)
    if not coords_ok(meta):
        minor['coords'] = 1
    if not sameas_ok(meta.get('sa_schema_sameas')):
        minor['sameas'] = 1
    optional = [x for x in ids if x not in SEL_REQUIRED]
    return {'status': 'minor' if minor else 'pass', 'reasons': [], 'minor': minor,
            'optional': optional, 'optional_below_min': low_opt,
            'section_words': {s[0]: s[2] for s in secs}}


FAMILY_LABEL = OrderedDict([
    ('v3', 'v3 — تمپلیت اصلی (هفت‌بخشی + modern/food)'),
    ('v2', 'v2 — شش‌بخشی (تا ۲۸ آبان)'),
    ('legacy-m', 'قدیمیِ نشانگردار — ده‌بخشی پیش از 2.22.86'),
    ('L1', 'قدیمی L1 — بدون نشانگر، ۱۴تیتری («معرفی شهرستان/مشخصات کلی/حقایق جالب»)'),
    ('L2', 'قدیمی L2 — بدون نشانگر، ۹تیتری («اطلاعات کلیدی/لینک‌سازی داخلی پیشنهادی»)'),
    ('L1+L2', 'قدیمی مخلوط L1+L2'),
    ('irregular', 'نشانگردار نامنظم'),
    ('other', 'بدون نشانگر، بیرون از الگوها'),
])
DEFECT_LABEL = OrderedDict([
    ('no_markers', 'بدون نشانگر sa:sec'),
    ('retired_headings', 'تیتر بازنشسته'),
    ('request_block', 'بلوک «از مردم عزیز…»'),
    ('missing_required', 'بخش اجباری غایب'),
    ('dup_intro', 'اینتروی دوبل (تیتر شعار + معرفی شهرستان)'),
    ('sources_rendered_0', 'منبع رندرشده = ۰'),
    ('sources_wiki_only', 'منبع فقط ویکی‌پدیا'),
    ('sources_gmaps_only', 'منبع فقط گوگل‌مپ'),
    ('sources_lt2_domains', 'کمتر از دو دامنهٔ مستقل'),
    ('no_coords', 'مختصات نامعتبر/ندارد'),
    ('sameas_broken', 'sameAs خراب'),
    ('h1_in_body', 'H1 در بدنه'),
    ('code_fence', '``` جا‌مانده'),
    ('tables', 'جدول در بدنه'),
    ('placeholders', 'جای‌نگهدار/«لازم است»'),
    ('miladi_in_text', 'تاریخ میلادی در متن'),
    ('banned_bayad', 'واژهٔ «باید»'),
    ('dup_word', 'تکرار واژه («قرار دارد قرار دارد»)'),
    ('faq_lt3', 'FAQ کمتر از ۳'),
    ('thin_700', 'زیر گیت ۷۰۰ واژه'),
    ('thin_300', 'زیر ۳۰۰ واژه (thin_text)'),
    ('shallow_sections', 'کمتر از ۸۰ واژه برای هر H2'),
    ('places_proxy_0', 'جای دیدنی = ۰ (تقریبی)'),
    ('title_dup', 'تیتر دوبل («شهرستان Xشهرستان X»)'),
    ('empty_headings', 'تیتر خالی (بدون متن زیر آن)'),
    ('block_content', 'محتوای بلوکی (گوتنبرگ) در برابر HTML خام'),
    ('experience_block', 'بلوک «تجربهٔ مسافرها» دارد'),
    ('no_experience_block', 'بلوک «تجربهٔ مسافرها» ندارد'),
])


def has(d: dict, key: str) -> bool:
    v = d.get(key)
    if isinstance(v, (list, tuple, str)):
        return bool(v)
    return bool(v)


def summarize(rows: list[dict]) -> dict:
    fams = Counter(r['family'] for r in rows)
    out: dict = {'total': len(rows), 'families': {}}
    sel = {'status': Counter(r['selected']['status'] for r in rows), 'minor': Counter(), 'by_family': {}}
    for r in rows:
        for k in r['selected']['minor']:
            sel['minor'][k] += 1
        fam_ = r['family']
        sel['by_family'].setdefault(fam_, Counter())[r['selected']['status']] += 1
    sel['status'] = dict(sel['status']); sel['minor'] = dict(sel['minor'])
    sel['by_family'] = {k: dict(v) for k, v in sel['by_family'].items()}
    out['selected'] = sel
    for fam in list(FAMILY_LABEL) + [f for f in fams if f not in FAMILY_LABEL]:
        sub = [r for r in rows if r['family'] == fam]
        if not sub:
            continue
        w = sorted(r['words_gate'] for r in sub)
        defects = {k: sum(1 for r in sub if has(r['defects'], k)) for k in DEFECT_LABEL}
        retired = Counter()
        missing = Counter()
        ph = Counter()
        for r in sub:
            for t in r['defects']['retired_headings']:
                retired[t.split('،')[0][:40]] += 1
            for m in r['defects']['missing_required']:
                missing[m] += 1
            for p in r['defects']['placeholders']:
                ph[p] += 1
        out['families'][fam] = {
            'n': len(sub), 'share': round(100 * len(sub) / len(rows), 1),
            'words_median': int(statistics.median(w)), 'words_min': w[0], 'words_max': w[-1],
            'h2_median': int(statistics.median([r['h2_n'] for r in sub])),
            'under_700': defects['thin_700'], 'under_300': defects['thin_300'],
            'defects': defects,
            'retired_top': retired.most_common(8), 'missing_top': missing.most_common(),
            'placeholder_top': ph.most_common(8),
            'published_min': min((r['date_published'] or '') for r in sub)[:10],
            'published_max': max((r['date_published'] or '') for r in sub)[:10],
            'modified_min': min((r['date_modified'] or '') for r in sub)[:10],
            'modified_max': max((r['date_modified'] or '') for r in sub)[:10],
        }
    return out


def fa(n: int | float) -> str:
    return f'{n:,}'.replace(',', '٬').translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))


def to_markdown(summary: dict, rows: list[dict], generated_at: str) -> str:
    L: list[str] = []
    L.append(f'<!-- generated by tools/wp-agent/template_census.py from export {generated_at} -->')
    L.append('## ۱. خانوادهٔ قالب\n')
    L.append('| خانواده | صفحه | سهم | واژه (میانه) | واژه (کم–زیاد) | H2 (میانه) | زیر ۷۰۰ | زیر ۳۰۰ |')
    L.append('|---|---:|---:|---:|---|---:|---:|---:|')
    for fam, s in summary['families'].items():
        L.append(f"| {FAMILY_LABEL.get(fam, fam)} | {fa(s['n'])} | {fa(s['share'])}٪ | {fa(s['words_median'])} | "
                 f"{fa(s['words_min'])}–{fa(s['words_max'])} | {fa(s['h2_median'])} | {fa(s['under_700'])} | {fa(s['under_300'])} |")
    L.append('')
    L.append('## ۲. ماتریس ایراد به تفکیک خانواده (شمار صفحه)\n')
    fams = list(summary['families'])
    L.append('| ایراد | ' + ' | '.join(fams) + ' |')
    L.append('|---|' + '---:|' * len(fams))
    for key, label in DEFECT_LABEL.items():
        L.append(f'| {label} | ' + ' | '.join(fa(summary['families'][f]['defects'][key]) for f in fams) + ' |')
    L.append('')
    L.append('## ۳. تیترهای بازنشستهٔ رایج (۱۰ خانوادهٔ اول)\n')
    for fam, s in summary['families'].items():
        if s['retired_top']:
            L.append(f"**{fam}:** " + '، '.join(f'{k} ({fa(v)})' for k, v in s['retired_top']))
            L.append('')
    L.append('## ۴. بخش‌های اجباریِ غایب (از روی تیترها)\n')
    for fam, s in summary['families'].items():
        if s['missing_top']:
            L.append(f"**{fam}:** " + '، '.join(f'{k} ({fa(v)})' for k, v in s['missing_top']))
            L.append('')
    L.append('## ۵. فیلتر «تمپلیت منتخب» (هفت بخش اجباری نشانگی‌دار شامل `modern` + اختیاری‌ها — تعریف: `county-selected-template.md` §۸)\n')
    sel = summary.get('selected', {})
    st = sel.get('status', {})
    L.append(f"- عبور کامل: **{fa(st.get('pass', 0))}** · ایراد کوچک (رفع بخش‌به‌بخش): **{fa(st.get('minor', 0))}** · باید از فیلتر عبور کند (ساخت کامل): **{fa(st.get('rebuild', 0))}**")
    L.append('- ایرادهای کوچک (شمار صفحه): ' + '، '.join(f"{k} {fa(v)}" for k, v in sorted(sel.get('minor', {}).items(), key=lambda kv: -kv[1])))
    L.append('- به تفکیک خانواده: ' + '؛ '.join(f"{f}: " + '/'.join(f"{k} {fa(v)}" for k, v in sorted(c.items())) for f, c in sel.get('by_family', {}).items()))
    L.append('')
    return '\n'.join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('export', help='path to live-articles-*.json from sa-live-article-audit')
    ap.add_argument('--out', help='write per-page JSON here')
    ap.add_argument('--md', help='write markdown summary here')
    args = ap.parse_args(argv)
    data = json.loads(Path(args.export).read_text(encoding='utf-8'))
    city = [r for r in data['records'] if r.get('post_type') == 'city']
    rows = [census(r) for r in city]
    summary = summarize(rows)
    summary['generated_at'] = data.get('generated_at')
    summary['export'] = args.export
    if args.out:
        Path(args.out).write_text(json.dumps({'summary': summary, 'rows': rows}, ensure_ascii=False, indent=1), encoding='utf-8')
    md = to_markdown(summary, rows, data.get('generated_at', ''))
    if args.md:
        Path(args.md).write_text(md + '\n', encoding='utf-8')
    print(md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

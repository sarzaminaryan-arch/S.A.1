#!/usr/bin/env python3
"""فیلتر رباتیک «تمپلیت منتخب شهرستان» — همهٔ منطق‌ها پیش از انتشار، با محل خطا.

تنها دروازهٔ انتشار صفحهٔ شهرستان. هر چیزی که تمپلیت منتخب سخت‌گرفته را روی
یک صفحهٔ ساخته‌شده (outbox: `<slug>-<id>.html` + `.meta.json`) یا روی صفحهٔ زنده
(خروجی افزونهٔ `sa-live-article-audit`) می‌سنجد، **محل هر خطا** (بخش، شمارهٔ
پاراگراف، تکهٔ متن) را گزارش می‌کند و با کد خروج ۱ صفحه را «برای اصلاح برمی‌گرداند».

سخت (FAIL):
  ساختار   شش نشانگر اجباری، یک جفت سالم، به ترتیب؛ بدون نشانگر بازنشسته/حذف‌شده
  تیترها   مو‌به‌مو رجیستری (فقط نام جای‌گذاری می‌شود)؛ H2 بیرون از نشانگر ممنوع؛ H1 در بدنه ممنوع
  بخش پژوهش  `modern` باید باشد (مگر با `--no-modern-reason`)؛ واژهٔ آن آزاد است
  کف واژه  شش بخش اجباری ≥ کف سند (modern/food/notables آزاد یا نرم)
  زبان     fa_lint (املا، نیم‌فاصله، عربی، میلادی، «باید»، واژهٔ ممنوع، لاتین بی‌جا)
  جای‌نگهدار یادداشت تحریریه/«نیازمند بررسی»/«نامشخص»/TODO
  تکرار    جملهٔ تکراری در همان صفحه؛ تکرار با صفحه‌های دیگر (شینگل ۸واژه‌ای، وقتی `--corpus` داده شود)
  عدد ریز  هیچ `<sup>`/پانویس/لینک بیرونی در بدنه (منابع فقط در انتها؛ پیوند درونی مجاز)
  پیوند درونی  دست‌کم یک پیوند به /province/<استان>/ در بدنه؛ پیوند به هر جاذبهٔ منتشرشدهٔ همان شهرستان
            (فهرست جاذبه‌ها از خروجی زنده/رجیستری؛ وقتی `--live/--corpus` داده نشود از رجیستری مخزن)
  جدول/```  هیچ جدولی، هیچ نوار `|`، هیچ ``` 
  منابع    ۲ یا ۳ خط؛ هر خط عنوانِ صفحه (نه نام سایت) + نشانی؛ ≥۲ دامنه؛ ویکی ≤۱؛ بدون دامنهٔ ممنوع
  متا      lat/lng در بازهٔ ایران؛ sa_faq ≥ ۳؛ sameAs درست؛ اسلاگ = اسلاگ زندهٔ همان شهرستان؛ کلیدهای سئو
نرم (NOTE، رد نمی‌کند): بخش اختیاری زیر کف؛ بیش از سه منبع؛ طول متا تایتل/توضیحات؛ نبود رکورد تجربهٔ مسافر.

Usage:
    # صفحهٔ ساخته‌شده در outbox (پیش از انتشار)
    python3 tools/wp-agent/selected_template_filter.py --html outbox/<batch>/<slug>-<id>.html \
        [--meta outbox/<batch>/<slug>-<id>.meta.json] [--corpus google_drive/live-articles-*.json]
    # کل یک پوشهٔ outbox
    python3 tools/wp-agent/selected_template_filter.py --outbox tools/wp-agent/outbox/<batch> --corpus <export.json>
    # یک صفحهٔ زنده از خروجی ممیزی
    python3 tools/wp-agent/selected_template_filter.py --live <export.json> --slug <slug>
    # همهٔ صفحه‌های زنده (سرشماری؛ خروجی خلاصه)
    python3 tools/wp-agent/selected_template_filter.py --live <export.json> --all
    # گزارش JSON
    ... --json /tmp/filter-report.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

import semantic_value as SV  # معیار مستقل ارزش محتوا (کنار کنترل‌های واژگانی؛ جایگزین آن‌ها نیست)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'wp-agent'))
sys.path.insert(0, str(ROOT / 'tools' / 'wp-agent' / 'replace_src'))
try:
    import fa_lint  # type: ignore
    import check_template as ct  # type: ignore
    import theme_sources as ts  # type: ignore
    FORBIDDEN = set(ts.FORBIDDEN)
except Exception as exc:  # pragma: no cover
    print(f'filter: cannot import replace_src guards: {exc}', file=sys.stderr)
    raise

# -- کمکی‌های کوچک (پیش‌تر از template_census می‌آمد؛ این‌جا محلی شد تا سرشماری بتواند
#    همین ماژول را وارد کند بدون ایمپورتِ دورانی) ---------------------------------------
LETTERS = re.compile(r'[^\W\d_]+', re.U)
_FA = str.maketrans('۰۱۲۳۴۵۶۷۸۹٫٬°', '0123456789.. ')


def coords_ok(meta: dict) -> bool:
    lat = parse_coord(meta.get('lat', meta.get('sa_city_latitude')))
    lng = parse_coord(meta.get('lng', meta.get('sa_city_longitude')))
    return lat is not None and lng is not None and 25 <= lat <= 40 and 44 <= lng <= 63.8


def sameas_ok(raw) -> bool:
    s = json.dumps(raw, ensure_ascii=False) if not isinstance(raw, str) else raw
    if 'wikipedia.org' not in s:
        return True  # no wiki claim → nothing broken to flag
    return '/wiki/_' not in s and '/wiki/%_' not in s


def parse_coord(raw) -> float | None:
    if raw is None or str(raw).strip() == '':
        return None
    s = str(raw).translate(_FA)
    m = re.search(r'(-?\d+(?:\.\d+)?)', s)
    if not m:
        return None
    v = float(m.group(1))
    if re.search(r'جنوبی|غربی|[SWsw]', s) and v > 0:
        v = -v
    return v

# -- تمپلیت منتخب (آینهٔ docs/live-site/county-selected-template.md) -------------------
REQUIRED = ('intro', 'map', 'history', 'people', 'economy', 'stay')
OPTIONAL = ('modern', 'food', 'notables')
RETIRED_MARKERS = ('climate', 'sights', 'tips', 'card', 'request')
TITLES = {
    'map': 'شهرستان {n} کجاست؟ موقعیت، جغرافیا و همسایه‌ها',
    'history': 'تاریخچه، پیشینه و میراث تاریخی {n}',
    'people': 'مردم، زبان، فرهنگ و هنرهای بومی',
    'economy': 'اقتصاد، مشاغل و محصولات شاخص {n}',
    'stay': 'راهنمای سفر به {n}؛ مسیرها، اقامت و نکات ایمنی',
    'modern': '{n} امروز؛ زیرساخت، تحولات و چهرهٔ معاصر',
    'food': 'غذاها و سوغات {n}',
    'notables': 'آنچه در {n} می‌بینید و تجربه می‌کنید',
}
WORD_MIN = {'intro': 150, 'map': 200, 'history': 240, 'people': 200, 'economy': 200, 'stay': 260}
WORD_MIN_OPTIONAL = {'food': 120}          # modern: آزاد (نرم)
TOTAL_MIN = 1250
RETIRED_HEADINGS = ('معرفی شهرستان', 'مشخصات کلی', 'تقسیمات کشوری', 'حقایق جالب', 'نقشه و لوکیشن',
                    'مشاهیر شهرستان', 'آب و هوا', 'آب‌وهوا و بهترین زمان سفر', 'جاذبه‌های گردشگری',
                    'اطلاعات کلیدی', 'لینک‌سازی داخلی پیشنهادی', 'مسیر داخلی پیشنهادی',
                    'پیوندهای داخلی پیشنهادی', 'شناسنامهٔ کوتاه', 'یک درخواست داریم', 'چند نکتهٔ کوچک',
                    'امتیازهای ویژهٔ این سرزمین را نخست ببینید', 'در این مقاله')
# واژه‌های ممنوع (دستور مالک ۲۰۲۶-۱۱-۲۳: هیچ «باید»؛ بقیه = فهرست قدیمی check_template)
BANNED = ('باید', 'راستش', 'به‌زودی', 'در حال ساخت', 'کلنگ', 'اسرائیل', 'اسراییل',
          'منبع معتبر', 'فاقد منبع', 'بدون منبع', 'تأیید نمی‌شود', 'تایید نمی‌شود',
          'بررسی بیشتر', 'بازبینی', 'منبعی یافت')
PLACEHOLDERS = ('تطبیق با مرکز آمار لازم است', 'پس از بازبینی نقشه', 'نیازمند بررسی', 'نامشخص',
                'منبع پایهٔ شهرستان', 'تأیید نشده', 'در حال تکمیل', 'به‌زودی', 'placeholder', 'TODO',
                '[منبع', 'منبع؟', 'بازبینی شود', 'تقریبی و نیازمند', 'برآوردی و', 'ثبت نشده',
                'یادداشت اصلاحی', 'جمع‌بندی اصلاحی', 'دادهٔ پایهٔ شهرستان', 'لازم است')
SOURCES_MIN, SOURCES_MAX = 2, 3
MAP_HOSTS = {'google.com', 'maps.google.com', 'goo.gl', 'maps.app.goo.gl'}
SHINGLE = 8

MARK_RE = re.compile(r'<!--\s*(/?)sa:sec:([a-z_]+)\s*-->')
P_RE = re.compile(r'<p\b[^>]*>(.*?)</p>', re.S | re.I)
H_RE = re.compile(r'<h([1-6])\b[^>]*>(.*?)</h\1>', re.S | re.I)
SUP_RE = re.compile(r'<sup\b|class=["\'][^"\']*sa-cite|data-sa-cite|\[\s*[۰-۹0-9]{1,2}\s*\]', re.I)
HOME_HOST = 'sarzaminyan.ir'
# پیوند بیرونی = مطلق و غیرهم‌میزبان (پیوند درونیِ هم‌میزبان/نسبی عدد ریز نیست)
URL_IN_TEXT = re.compile(r'<a\b[^>]*href=["\']https?://(?!(?:www\.)?' + re.escape(HOME_HOST) + r'(?=[/?#"\']|$))', re.I)
# پیوند درونی به استان/شهرستان/جاذبهٔ هم‌میزبان (مطلق یا نسبی)
INTERNAL_LINK = re.compile(r'<a\b[^>]*href=["\'](?:https?://(?:www\.)?' + re.escape(HOME_HOST) + r')?/(province|city|attraction)/([a-z0-9-]+)/?(?:[#?][^"\']*)?["\']', re.I)
REGISTRY_JSON = ROOT / 'docs/live-site/registry/live-articles.json'
FA_DIGITS = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')


def fa(n) -> str:
    return f'{n:,}'.replace(',', '٬').translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))


def plain(html: str) -> str:
    t = re.sub(r'<!--.*?-->', ' ', html or '', flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = t.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"')
    return re.sub(r'\s+', ' ', t).strip()


def plain_lint(html: str) -> str:
    """متنِ پاراگراف برای سنجش زبان: برچسب‌ها بی‌فاصله برداشته می‌شوند.

    `plain()` هر برچسب را با یک فاصله جای می‌گذارد (درست برای شمارش واژه)،
    اما در سنجش زبان همین کار «پردیس</a>،» را به «پردیس ،» تبدیل می‌کند و
    خطای فاصله پیش از نشانه می‌سازد که در صفحه وجود ندارد.
    """
    t = re.sub(r'<!--.*?-->', '', html or '', flags=re.S)
    t = re.sub(r'<[^>]+>', '', t)
    t = t.replace('&nbsp;', ' ').replace('&amp;', '&')
    return re.sub(r'[ \t]+', ' ', t).strip()


def words(text: str) -> int:
    return len(LETTERS.findall(text))


def norm(s: str) -> str:
    s = plain(s).replace('\u200c', ' ')
    s = re.sub(r'[«»"\'\(\)\[\]،؛:.!?٪٪…—–\-]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip().lower()


def shingles(s: str, n: int = SHINGLE) -> set[str]:
    w = norm(s).split()
    return {' '.join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))} if len(w) >= n else set()


def sentences(s: str) -> list[str]:
    return [x.strip() for x in re.split(r'(?<=[.!?؟])\s+', plain(s)) if words(x) >= 6]


class Finding:
    def __init__(self, level: str, check: str, where: str, detail: str, snippet: str = ''):
        self.level, self.check, self.where, self.detail, self.snippet = level, check, where, detail, snippet

    def line(self) -> str:
        s = f'[{self.level}] {self.check}'
        if self.where:
            s += f' · محل: {self.where}'
        s += f' · {self.detail}'
        if self.snippet:
            s += f' · «{self.snippet[:90]}»'
        return s

    def to_dict(self) -> dict:
        return {'level': self.level, 'check': self.check, 'where': self.where, 'detail': self.detail, 'snippet': self.snippet[:160]}


class Page:
    """یک صفحه: html بدنه + متا + نام شهرستان + اسلاگ؛ بخش‌ها و پاراگراف‌ها را می‌شکافد."""

    def __init__(self, slug: str, name: str, html: str, meta: dict, faq: list | None = None,
                 html_path: Path | None = None, meta_path: Path | None = None):
        self.slug, self.name, self.html, self.meta = slug, name, html or '', meta or {}
        self.faq = faq
        self.html_path, self.meta_path = html_path, meta_path
        self.relations: dict = {}  # استان/شهرستانِ والد از رجیستری (برای پیوند درونی)
        self.sections: list[tuple[str, str | None, str, list[str]]] = []  # (id, h2, body_html, paragraphs)
        self.outside: list[str] = []
        self.h1s: list[str] = []
        self._split()

    def _split(self) -> None:
        toks = [(m.group(2), m.group(1) == '/', m.start(), m.end()) for m in MARK_RE.finditer(self.html)]
        h_all = [(int(m.group(1)), m.start(), plain(m.group(2))) for m in H_RE.finditer(self.html)]
        self.h1s = [t for (lv, _p, t) in h_all if lv == 1]
        covered: list[tuple[int, int]] = []
        for i, (sid, is_close, _st, en) in enumerate(toks):
            if is_close:
                continue
            j = next((k for k in range(i + 1, len(toks)) if toks[k][0] == sid and toks[k][1]), None)
            body = self.html[en:toks[j][2]] if j is not None else ''
            h2in = [t for (lv, p, t) in h_all if lv == 2 and en <= p and (j is None or p < toks[j][2])]
            paras = [plain(x) for x in P_RE.findall(body)]
            self.sections.append((sid, h2in[0] if h2in else None, body,
                                  [p for p in (plain_lint(x) for x in P_RE.findall(body)) if p]))
            if j is not None:
                covered.append((en, toks[j][2]))
        self.outside = [t for (lv, p, t) in h_all if lv == 2 and not any(a <= p < b for a, b in covered)]

    def ids(self) -> list[str]:
        return [s[0] for s in self.sections]

    def paragraphs(self):
        """(section_id, ¶n, text) برای همهٔ پاراگراف‌های همهٔ بخش‌ها."""
        for sid, _h2, _body, paras in self.sections:
            for n, p in enumerate(paras, 1):
                yield sid, n, p

    def text(self) -> str:
        return plain(self.html)


def host_of(url: str) -> str:
    m = re.match(r'https?://([^/\s|]+)', (url or '').strip())
    return m.group(1).lower().removeprefix('www.') if m else ''


def forbidden(h: str) -> bool:
    return h in MAP_HOSTS or any(h == d or h.endswith('.' + d) for d in FORBIDDEN)


def parse_sources(raw) -> list[dict]:
    if raw is None:
        return []
    text = '\n'.join(str(x) for x in raw) if isinstance(raw, list) else str(raw)
    public = re.split(r'^\s*-{3,}.*$', text, flags=re.M)[0]
    out = []
    for line in public.splitlines():
        line = line.strip()
        if not line:
            continue
        cols = [c.strip() for c in line.split('|')]
        m = re.search(r'https?://\S+', line)
        url = m.group(0).rstrip('.,;') if m else ''
        title = re.sub(r'^[0-9۰-۹]+[.)\-–—]\s+', '', cols[0]).strip()
        if url and url in title:
            title = title.replace(url, '').strip()
        out.append({'title': title, 'org': cols[1] if len(cols) > 1 else '', 'url': url,
                    'date': cols[3] if len(cols) > 3 else (cols[2] if len(cols) > 2 else '')})
    return out


def faq_items(page: Page) -> list[dict]:
    if page.faq is not None:
        return [x for x in page.faq if isinstance(x, dict) and x.get('q') and x.get('a')]
    raw = page.meta.get('sa_faq')
    try:
        j = json.loads(raw) if isinstance(raw, str) else raw
        return [x for x in (j or []) if isinstance(x, dict) and x.get('q') and x.get('a')]
    except Exception:
        return []


# -- بررسی‌ها -------------------------------------------------------------------------
def check_structure(page: Page, findings: list[Finding]) -> None:
    ids = page.ids()
    if not ids:
        findings.append(Finding('FAIL', 'ساختار', 'کل صفحه', 'هیچ نشانگر sa:sec نیست — صفحه باید کامل با تمپلیت منتخب ساخته شود'))
        return
    for m in RETIRED_MARKERS:
        if m in ids:
            findings.append(Finding('FAIL', 'ساختار', f'بخش {m}', 'نشانگر بخش بازنشسته/حذف‌شده'))
    missing = [r for r in REQUIRED if r not in ids]
    if missing:
        findings.append(Finding('FAIL', 'ساختار', 'بدنه', 'بخش اجباری غایب: ' + '، '.join(missing)))
    for sid, _h2, _body, _p in page.sections:
        if page.html.count(f'<!-- sa:sec:{sid} -->') != 1 or page.html.count(f'<!-- /sa:sec:{sid} -->') != 1:
            findings.append(Finding('FAIL', 'ساختار', f'بخش {sid}', 'نشانگر باز/بسته یک جفت سالم نیست'))
    order = [x for x in ids if x in REQUIRED]
    if order != list(REQUIRED) and not missing:
        findings.append(Finding('FAIL', 'ساختار', 'بدنه', 'ترتیب بخش‌ها غلط: ' + ' ← '.join(order)))
    opt_pos = [ids.index(x) for x in ids if x in OPTIONAL]
    if opt_pos and 'stay' in ids and min(opt_pos) < ids.index('stay'):
        findings.append(Finding('FAIL', 'ساختار', 'بدنه', 'بخش اختیاری پیش از stay آمده'))
    if page.h1s:
        findings.append(Finding('FAIL', 'ساختار', 'بدنه ¶اول', f'{len(page.h1s)} تیتر H1 در بدنه (قالب خودش H1 می‌سازد)', page.h1s[0]))
    if page.outside:
        findings.append(Finding('FAIL', 'ساختار', 'بیرون از نشانگرها', 'H2 بیرون از بخش‌ها: ' + ' | '.join(page.outside[:3])))


def check_titles(page: Page, findings: list[Finding]) -> None:
    n = page.name
    for sid, h2, _body, _p in page.sections:
        if sid not in TITLES and sid != 'intro':
            continue
        h = re.sub(r'\s+', ' ', h2 or '')
        if sid == 'intro':
            ok = h.startswith(n + '؛') or h.startswith('شهرستان ' + n + '؛')
            exp = f'{n}؛ {{توصیف کوتاه}}'
        else:
            exp = TITLES[sid].format(n=n)
            ok = h == exp
        if not ok:
            findings.append(Finding('FAIL', 'تیتر', f'بخش {sid} · H2', f'تیتر باید مو‌به‌مو «{exp}» باشد', h))
    for lv_text in page.outside:
        if any(k in lv_text for k in RETIRED_HEADINGS):
            findings.append(Finding('FAIL', 'تیتر', 'بیرون از نشانگرها', 'تیتر بازنشستهٔ دوران قدیمی', lv_text))


def check_modern(page: Page, findings: list[Finding], no_modern_reason: str) -> None:
    if 'modern' not in page.ids():
        if no_modern_reason:
            findings.append(Finding('NOTE', 'بخش پژوهش', 'modern', f'بدون بخش modern با دلیل ثبت‌شده: {no_modern_reason}'))
        else:
            findings.append(Finding('FAIL', 'بخش پژوهش', 'modern',
                                    'بخش «{نام} امروز؛ زیرساخت، تحولات و چهرهٔ معاصر» غایب است — قلب ارزش افزوده؛ '
                                    'با پژوهش منابع محلی/استانی، تغییرات شهری، رفاهی، کمبودها، هشدارها، هتل/اسکان/بیمارستان/اورژانس بنویس (واژه آزاد)؛ '
                                    'اگر واقعاً داده نیست، --no-modern-reason "..." بده'))


def check_words(page: Page, findings: list[Finding]) -> None:
    got = {}
    for sid, _h2, body, _p in page.sections:
        w = words(plain(body))
        got[sid] = w
        if sid in WORD_MIN and w < WORD_MIN[sid]:
            findings.append(Finding('FAIL', 'کف واژه', f'بخش {sid}', f'{fa(w)} واژه؛ کف {fa(WORD_MIN[sid])} — پاراگراف مستند در همان بخش اضافه کن'))
        elif sid in WORD_MIN_OPTIONAL and w and w < WORD_MIN_OPTIONAL[sid]:
            findings.append(Finding('NOTE', 'کف واژه', f'بخش {sid}', f'{fa(w)} واژه؛ کف نرم {fa(WORD_MIN_OPTIONAL[sid])}'))
        elif sid == 'modern':
            findings.append(Finding('NOTE', 'کف واژه', 'بخش modern', f'{fa(w)} واژه (آزاد)'))
    total = sum(got.get(k, 0) for k in REQUIRED)
    if total and total < TOTAL_MIN:
        findings.append(Finding('FAIL', 'کف واژه', 'بدنهٔ اجباری', f'{fa(total)} واژه؛ کف {fa(TOTAL_MIN)}'))


def check_language(page: Page, findings: list[Finding]) -> None:
    for sid, n, p in page.paragraphs():
        where = f'بخش {sid} ¶{n}'
        for msg in fa_lint.scan(p, where=where, spacing=True):
            detail = msg[len(where):].lstrip(': ') if msg.startswith(where) else msg
            findings.append(Finding('FAIL', 'زبان', where, detail, p[:90]))
        for ph in PLACEHOLDERS:
            if ph in p:
                findings.append(Finding('FAIL', 'جای‌نگهدار', f'بخش {sid} ¶{n}', f'عبارت تحریریهٔ ممنوع «{ph}» — حذف یا با واقعیت مستند جایگزین کن', p[:90]))
        for bad in BANNED:
            if bad in p:
                findings.append(Finding('FAIL', 'زبان', f'بخش {sid} ¶{n}', f'واژهٔ ممنوع «{bad}» (دستور مالک)', p[:90]))
    for sid, _h2, body, _p in page.sections:
        if SUP_RE.search(body):
            m = SUP_RE.search(body)
            findings.append(Finding('FAIL', 'عدد ریز', f'بخش {sid}', 'پانویس/نشانگر عددی/شمارهٔ منبع در بدنه — منابع فقط در انتها (sa_sources)', body[max(0, m.start() - 40):m.start() + 40].replace('\n', ' ')))
        body_nosup = re.sub(r'<sup\b[^>]*>.*?</sup>', '', body, flags=re.S)
        for a in URL_IN_TEXT.finditer(body_nosup):
            findings.append(Finding('FAIL', 'عدد ریز', f'بخش {sid}', 'لینک بیرونی در بدنه — قالب آن را به پانویس عددی تبدیل می‌کند؛ نشانی را به sa_sources ببر', a.group(0)[:100]))
        if '```' in body:
            findings.append(Finding('FAIL', ' markdown جا‌مانده', f'بخش {sid}', 'علامت ``` در محتوا'))
        for tb in ct.check_tables(body) if hasattr(ct, 'check_tables') else []:
            findings.append(Finding('FAIL', 'جدول', f'بخش {sid}', tb))
    if page.outside or not page.ids():
        for msg in fa_lint.scan(page.html, where='بدنه', spacing=True):
            findings.append(Finding('FAIL', 'زبان', 'بدنه', msg[2:].lstrip(': ') if msg.startswith('بدنه') else msg))


def check_duplicates(page: Page, findings: list[Finding], corpus: dict | None, corpus_slugs: set[str]) -> None:
    seen: dict[str, tuple[str, int]] = {}
    for sid, n, p in page.paragraphs():
        for s in sentences(p):
            key = norm(s)
            if key in seen and seen[key][0] != sid:
                findings.append(Finding('FAIL', 'تکرار', f'بخش {sid} ¶{n}', f'همین جمله در بخش {seen[key][0]} ¶{seen[key][1]} هم آمده — هر واقعیت یک بار', s))
            elif key in seen:
                findings.append(Finding('FAIL', 'تکرار', f'بخش {sid} ¶{n}', f'جمله در پاراگراف {seen[key][1]} همان بخش تکرار شده', s))
            else:
                seen[key] = (sid, n)
    for msg in fa_lint.scan_duplicates(page.text(), where='بدنه'):
        findings.append(Finding('FAIL', 'تکرار', 'بدنه', msg))
    if corpus:
        for sid, n, p in page.paragraphs():
            hits: Counter = Counter()
            for sh in shingles(p):
                for other in corpus.get(sh, ()):
                    if other != page.slug and other not in corpus_slugs:
                        hits[other] += 1
            for other, c in hits.most_common(3):
                if c >= 2:
                    findings.append(Finding('FAIL', 'تکرار', f'بخش {sid} ¶{n}', f'{fa(c)} عبارت ۸واژه‌ای مشترک با صفحهٔ «{other}» — متن یونیک نیست؛ بازنویسی کن', p[:90]))


def check_sources(page: Page, findings: list[Finding]) -> None:
    srcs = parse_sources(page.meta.get('sa_sources'))
    if not srcs:
        findings.append(Finding('FAIL', 'منابع', 'sa_sources', 'هیچ خط منبعی نیست — ۲ یا ۳ منبع دقیق لازم است'))
        return
    rendered = [s for s in srcs if s['url'] and not forbidden(host_of(s['url']))]
    if len(rendered) < SOURCES_MIN:
        findings.append(Finding('FAIL', 'منابع', 'sa_sources', f'فقط {fa(len(rendered))} منبع رندرشده (کف {fa(SOURCES_MIN)})؛ بقیه ویکی/گوگل‌مپ/دامنهٔ ممنوع‌اند'))
    if len(rendered) > SOURCES_MAX:
        findings.append(Finding('NOTE', 'منابع', 'sa_sources', f'{fa(len(rendered))} منبع — مالک ۲ تا ۳ کافی می‌داند'))
    domains = {host_of(s['url']) for s in rendered}
    if rendered and len(domains) < 2:
        findings.append(Finding('FAIL', 'منابع', 'sa_sources', 'کمتر از دو دامنهٔ مستقل'))
    wiki = [s for s in srcs if 'wikipedia.org' in host_of(s['url'])]
    if len(wiki) > 1:
        findings.append(Finding('FAIL', 'منابع', 'sa_sources', f'{fa(len(wiki))} خط ویکی‌پدیا (حداکثر ۱)'))
    for i, s in enumerate(srcs, 1):
        if not s['url']:
            findings.append(Finding('FAIL', 'منابع', f'خط {fa(i)}', 'نشانی ندارد'))
        if forbidden(host_of(s['url'])):
            findings.append(Finding('FAIL', 'منابع', f'خط {fa(i)}', f'دامنهٔ ممنوع قالب: {host_of(s["url"])}'))
        elif urlsplit(s['url']).path in ('', '/') and not forbidden(host_of(s['url'])):
            findings.append(Finding('FAIL', 'منابع', f'خط {fa(i)}', 'نشانی فقط دامنه است — نشانیِ دقیقِ همان صفحه‌ای که از آن برداشت شده را بده', s['url']))
        t = s['title']
        if not t or t == s['url'] or re.fullmatch(r'[a-z0-9.\-]+\.[a-z]{2,}', t, re.I) or host_of(s['url']) and host_of(s['url']) in t.lower() and len(t) < 40:
            findings.append(Finding('FAIL', 'منابع', f'خط {fa(i)}', 'عنوان باید «اسم همان صفحه‌ای باشد که از آن برداشت شده» باشد، نه نام سایت یا دامنه', t or '(خالی)'))
        if len(t) < 12:
            findings.append(Finding('FAIL', 'منابع', f'خط {fa(i)}', 'عنوان صفحه خیلی کوتاه است (بازدیدکننده باید بفهمد چه صفحه‌ای است)', t))


def check_meta(page: Page, findings: list[Finding], live_slugs: set[str] | None) -> None:
    meta = page.meta
    if not coords_ok(meta):
        findings.append(Finding('FAIL', 'متا', 'lat/lng', 'مختصات ندارد یا بیرون بازهٔ ایران است (lat ۲۵–۴۰، lng ۴۴–۶۳٫۸)'))
    faq = faq_items(page)
    if len(faq) < 3:
        findings.append(Finding('FAIL', 'متا', 'sa_faq', f'فقط {fa(len(faq))} پرسش معتبر (کف ۳، هدف ۵–۷)'))
    for x in faq:
        for b in ct.FAQ_BANNED:
            if b in x.get('a', '') or b in x.get('q', ''):
                findings.append(Finding('FAIL', 'متا', 'sa_faq', f'عبارت ممنوع «{b}» در پرسش «{x.get("q", "")[:40]}»'))
    if not sameas_ok(meta.get('sa_schema_sameas')):
        findings.append(Finding('FAIL', 'متا', 'sa_schema_sameas', 'نشانی sameAs خراب (/wiki/_)'))
    for k in ('sa_seo_title', 'sa_seo_description', 'sa_focus_keyword'):
        if not meta.get(k):
            findings.append(Finding('FAIL', 'متا', k, 'کلید سئو خالی است'))
    st, sd = str(meta.get('sa_seo_title', '')), str(meta.get('sa_seo_description', ''))
    if st.startswith('شهر ') or page.name.startswith('شهر '):
        findings.append(Finding('FAIL', 'متا', 'sa_seo_title', 'استفاده از پیشوند «شهر » ممنوع است — هر پرونده در نوع محتوای city باید معرفی «شهرستان» باشد (جلوگیری از دوگانگی شهر/شهرستان)'))
    if st and len(st) > 60:
        findings.append(Finding('NOTE', 'متا', 'sa_seo_title', f'{fa(len(st))} نویسه (هدف ≤ ۶۰)'))
    if sd and not (140 <= len(sd) <= 155):
        findings.append(Finding('NOTE', 'متا', 'sa_seo_description', f'{fa(len(sd))} نویسه (هدف ۱۴۰–۱۵۵)'))
    if page.slug.endswith('-county'):
        findings.append(Finding('FAIL', 'اسلاگ', page.slug, 'پسوند -county روی نامک زندهٔ شهرستان ممنوع است — از نامک تمیز بدون -county در فهرست ۴۸۳ شهرستان استفاده کن'))
    elif live_slugs is not None and page.slug not in live_slugs:
        findings.append(Finding('FAIL', 'اسلاگ', page.slug, 'اسلاگ در فهرست کانونی ۴۸۳ شهرستان (county-waves.json) نیست — ساختن صفحهٔ دوم یا نامک غیرکانونی ممنوع است'))
    for msg in fa_lint.scan_meta(meta, where=''):
        findings.append(Finding('FAIL', 'زبان', 'meta', msg))


def check_legacy_guard(page: Page, findings: list[Finding]) -> None:
    """نگهبان‌های قدیمیِ مسیر outbox (check_template.py): هم‌پوشانی با جعبه‌های قالب، متا، ویکی."""
    if not page.html_path:
        return
    for msg in ct.check_html(page.html_path):
        if 'only' in msg and 'words' in msg:
            continue  # کف ۹۰۰ قدیمی؛ کف تمپلیت منتخب در check_words سنجیده می‌شود
        findings.append(Finding('FAIL', 'نگهبان قالب', 'بدنه', msg))
    if page.meta_path and page.meta_path.exists():
        for msg in ct.check_meta(page.meta_path):
            findings.append(Finding('FAIL', 'نگهبان متا', 'meta', msg))
        for msg in ct.check_overlap(page.html_path, page.meta_path):
            findings.append(Finding('FAIL', 'هم‌پوشانی با قالب', 'بدنه', msg))


def _raw_sections(page: Page) -> list[tuple[str, list[str]]]:
    """پاراگراف‌های خام (با پیوند) هر بخش؛ معیار ارزش به وجود پیوند نیاز دارد."""
    return [(sid, P_RE.findall(body)) for sid, _h2, body, _p in page.sections]


def value_units(page: Page) -> list[tuple[str, int, str]]:
    return SV.page_units(_raw_sections(page))


def build_value_index(pages: list[Page]) -> dict:
    """ایندکس بین‌شهرستانی از همهٔ صفحه‌های داده‌شده (هر اسلاگ یک‌بار)."""
    per = {}
    for pg in pages:
        if pg.slug not in per:
            per[pg.slug] = value_units(pg)
    return SV.cross_index(per)


def check_value(page: Page, findings: list[Finding], value_index: dict | None) -> None:
    """معیار مستقل «ارزش محتوا و یکتایی معنایی» (§۸٫۱) — FAIL/NOTE؛ شینگل‌ها دست نمی‌خورند."""
    units = value_units(page)
    stay = [s for sid, _n, s in units if sid == 'stay']
    health = [s for sid, _n, s in units if sid in ('stay', 'modern')]
    for level, check, where, detail, snippet in SV.evaluate(page.slug, units, value_index,
                                                           stay_units=stay, health_units=health):
        findings.append(Finding(level, check, where, detail, plain(snippet)[:160]))


def run(page: Page, *, no_modern_reason: str = '', corpus: dict | None = None, live_slugs: set[str] | None = None,
        links: dict | None = None, value_index: dict | None = None) -> list[Finding]:
    findings: list[Finding] = []
    check_legacy_guard(page, findings)
    check_structure(page, findings)
    check_titles(page, findings)
    check_modern(page, findings, no_modern_reason)
    check_words(page, findings)
    check_language(page, findings)
    check_duplicates(page, findings, corpus, set())
    check_sources(page, findings)
    check_meta(page, findings, live_slugs)
    check_internal_links(page, findings, links if links is not None else load_links_index())
    check_value(page, findings, value_index)
    return findings


# -- منابع ورودی ----------------------------------------------------------------------
def name_from(meta: dict, html: str, slug: str) -> str:
    for k in ('sa_county_name', 'name', 'county_name'):
        if meta.get(k):
            return str(meta[k]).replace('شهرستان ', '').strip()
    m = re.match(r'^شهرستان\s+(.+?)[؛،:]', str(meta.get('sa_seo_title', '')))
    if m:
        return m.group(1).strip()
    h2 = re.search(r'<h2[^>]*>\s*(?:شهرستان\s+)?(.+?)؛', html or '')
    if h2:
        return plain(h2.group(1)).strip()
    return slug


def load_links_export(export: Path) -> dict[str, dict]:
    """همهٔ رکوردهای خروجی ممیزی (شهرستان و جاذبه) برای فهرست پیوند درونی."""
    try:
        return {r['slug']: r for r in json.loads(export.read_text(encoding='utf-8')).get('records', []) if r.get('slug')}
    except Exception:
        return {}


def load_live(export: Path) -> dict[str, dict]:
    data = json.loads(export.read_text(encoding='utf-8'))
    return {r['slug']: r for r in data['records'] if r.get('post_type') == 'city'}


def page_from_live(rec: dict) -> Page:
    name = (rec.get('title') or '').replace('شهرستان ', '').strip()
    page = Page(rec['slug'], name, rec.get('content') or '', rec.get('meta') or {}, rec.get('faq'))
    page.relations = rec.get('relations') or {}
    return page


def page_from_files(html_path: Path, meta_path: Path | None) -> Page:
    html = html_path.read_text(encoding='utf-8')
    meta = json.loads(meta_path.read_text(encoding='utf-8')) if meta_path and meta_path.exists() else {}
    slug = str(meta.get('sa_city_slug') or meta.get('slug') or re.sub(r'-\d+$', '', html_path.stem))
    return Page(slug, name_from(meta, html, slug), html, meta, html_path=html_path, meta_path=meta_path)


def build_corpus(records: dict[str, dict]) -> dict[str, set[str]]:
    idx: dict[str, set[str]] = defaultdict(set)
    for slug, rec in records.items():
        for sh in shingles(plain(rec.get('content') or '')):
            idx[sh].add(slug)
    return idx


def county_slugs() -> set[str]:
    """فهرست دقیق ۴۸۳ نامک کانونی زنده از county-waves.json (پیش‌فرض سفت‌وسخت ضدتکرار)."""
    waves_path = ROOT / 'tools' / 'wp-agent' / 'data' / 'county-waves.json'
    if waves_path.is_file():
        try:
            data = json.loads(waves_path.read_text(encoding='utf-8'))
            slugs = {c['slug'] for w in data.get('waves', []) for c in w.get('counties', [])}
            if len(slugs) == 483:
                return slugs
        except Exception:
            pass
    try:
        return {s for s in ct.county_slugs() if not s.endswith('-county')}
    except Exception:
        return set()


# -- پیوند درونی: استان ← شهرستان ← جاذبه و برعکس (دستور مالک ۲ آذر ۱۴۰۵) -----------------
def _norm(n: str) -> str:
    n = (n or '').replace('ي', 'ی').replace('ى', 'ی').replace('ك', 'ک').replace('\u200c', '').replace(' ', '')
    return n.strip()


def registry_county_provinces() -> dict[str, str]:
    """slug شهرستان → slug استان از رجیستری مخزن (رکوردهای type city)."""
    try:
        data = json.loads(REGISTRY_JSON.read_text(encoding='utf-8'))
    except Exception:
        return {}
    out: dict[str, str] = {}
    for r in data.get('records', []):
        if r.get('post_type') == 'city' and r.get('slug'):
            prov = (r.get('relations') or {}).get('province') or ''
            if prov:
                out[r['slug']] = prov
    return out


def province_of(slug: str, index: dict | None = None) -> str:
    """استانِ یک شهرستان: خروجی زنده/رجیستری، وگرنه data/counties.php (با پسوندهای -city/-county)."""
    idx = index if index is not None else {}
    prov = (idx.get('province') or {}).get(slug)
    if prov:
        return prov
    for cand in (slug, f'{slug}-city', f'{slug}-county'):
        prov = (idx.get('province') or {}).get(cand)
        if prov:
            return prov
        prov = _province_from_counties_php(cand)
        if prov:
            return prov
    return ''


def _province_from_counties_php(slug: str) -> str:
    path = ROOT / 'wp-content/themes/sarzaminaryan-child/data/counties.php'
    try:
        txt = path.read_text(encoding='utf-8')
    except Exception:
        return ''
    m = re.search(r"\(\s*'slug'\s*=>\s*'" + re.escape(slug) + r"',[^\n]*", txt)
    if not m:
        return ''
    pm = re.search(r"'province'\s*=>\s*'([a-z0-9-]+)'", m.group(0))
    return pm.group(1) if pm else ''


def load_links_index(export: dict[str, dict] | None = None) -> dict:
    """{\"province\": {county_slug: province_slug}, \"attractions\": {county_slug: [attraction_slug, …]}}.

    مبنای فهرست: خروجی زنده/`--corpus` وقتی داده شود؛ وگرنه رجیستری مخزن. رکوردهای جاذبه با
    `relations.city` روی شهرستانِ والد می‌نشینند.
    """
    records: dict[str, dict] = export if export is not None else {}
    source = 'export' if records else 'registry'
    if not records:
        try:
            data = json.loads(REGISTRY_JSON.read_text(encoding='utf-8'))
            records = {r['slug']: r for r in data.get('records', []) if r.get('slug')}
        except Exception:
            records = {}
    provinces: dict[str, str] = {}
    attractions: dict[str, list[str]] = defaultdict(list)
    for slug, r in records.items():
        rel = r.get('relations') or {}
        pt = r.get('post_type')
        if pt == 'city':
            if rel.get('province'):
                provinces[slug] = rel['province']
        elif pt == 'attraction':
            city = rel.get('city') or ''
            if city:
                attractions[city].append(slug)
    if not provinces:
        provinces = registry_county_provinces()
    return {'province': provinces, 'attractions': dict(attractions), 'source': source}


def check_internal_links(page: Page, findings: list[Finding], links: dict | None) -> None:
    """استان ← شهرستان ← جاذبه: در متنِ شهرستان دست‌کم یک پیوند به استان و پیوند به جاذبه‌های منتشرشده."""
    if links is None:
        return
    if links.get('source') == 'registry':
        findings.append(Finding('NOTE', 'پیوند درونی', 'بدنه',
                                'فهرست جاذبه‌ها از رجیستری مخزن (۲۰۲۶-۱۱-۱۱، ۳۹ جاذبه) خوانده شد؛ سایت اکنون جاذبه‌های بیشتری دارد — '
                                'تازه‌ترین خروجی زنده را با --live/--corpus بده تا فهرست کامل باشد'))
    body = page.html or ''
    found = [(m.group(1).lower(), m.group(2).lower()) for m in INTERNAL_LINK.finditer(body)]
    provinces_linked = {s for (kind, s) in found if kind == 'province'}
    attractions_linked = {s for (kind, s) in found if kind == 'attraction'}
    cities_linked = [s for (kind, s) in found if kind == 'city' if s != page.slug]
    prov = (page.relations or {}).get('province') or province_of(page.slug, links)
    if not prov:
        findings.append(Finding('NOTE', 'پیوند درونی', 'بدنه', 'استانِ این شهرستان در فهرست‌ها پیدا نشد؛ پیوند استان را دستی بازبینی کن'))
    elif prov not in provinces_linked:
        findings.append(Finding('FAIL', 'پیوند درونی', 'بدنه',
                                f'پیوندی به صفحهٔ استان نیست — یک پیوند به /province/{prov}/ در بخش intro یا map بده (متنِ پیوند = نام استان)'))
    published = [a for a in (links.get('attractions') or {}).get(page.slug, []) if a not in attractions_linked]
    if published:
        findings.append(Finding('FAIL', 'پیوند درونی', 'بدنه',
                                f'شهرستان {fa(len(published))} جاذبهٔ منتشرشده دارد ({published[0]}…) ولی بدنه به هیچ‌کدام پیوند نمی‌دهد — در notables یا stay با نامِ جاذبه پیوند بده'))
    if not found:
        findings.append(Finding('NOTE', 'پیوند درونی', 'بدنه', 'هیچ پیوند درونی در بدنه نیست — دست‌کم پیوند استان لازم است'))
    elif len(cities_linked) > 3:
        findings.append(Finding('NOTE', 'پیوند درونی', 'بدنه', f'{fa(len(cities_linked))} پیوند به شهرستان‌های دیگر — بیش از ۳ مورد لازم نیست'))


def report_markdown(label: str, page: Page, findings: list[Finding]) -> str:
    fails = [f for f in findings if f.level == 'FAIL']
    notes = [f for f in findings if f.level == 'NOTE']
    L = [f'## {label} — {"PASS" if not fails else "FAIL (" + fa(len(fails)) + ")"}',
         f'- اسلاگ `{page.slug}` · نام «{page.name}» · بخش‌ها: {"، ".join(page.ids()) or "—"} · واژهٔ بدنه: {fa(words(page.text()))}']
    if fails:
        L.append(f'\n### برگردانده شد برای اصلاح — {fa(len(fails))} خطا')
        for f in fails:
            L.append('- ' + f.line())
    if notes:
        L.append(f'\n### نکته‌ها (رد نمی‌کند) — {fa(len(notes))}')
        for f in notes:
            L.append('- ' + f.line())
    L.append('')
    return '\n'.join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--html'); ap.add_argument('--meta'); ap.add_argument('--outbox')
    ap.add_argument('--live'); ap.add_argument('--slug'); ap.add_argument('--all', action='store_true')
    ap.add_argument('--corpus', help='export JSON for cross-page duplicate detection')
    ap.add_argument('--no-modern-reason', default='')
    ap.add_argument('--json', help='write findings as JSON')
    args = ap.parse_args(argv)

    live = load_live(Path(args.live)) if args.live else None
    links_export = load_links_export(Path(args.live)) if args.live else (load_links_export(Path(args.corpus)) if args.corpus else None)
    links = load_links_index(links_export)
    corpus_src = live
    corpus = build_corpus(corpus_src) if corpus_src else None
    slugs = county_slugs() or (set(live) if live else None)

    pages: list[tuple[str, Page]] = []
    if args.outbox:
        for html in sorted(Path(args.outbox).glob('*.html')):
            meta = html.with_suffix('.meta.json')
            pages.append((html.name, page_from_files(html, meta if meta.exists() else None)))
    elif args.html:
        pages.append((Path(args.html).name, page_from_files(Path(args.html), Path(args.meta) if args.meta else None)))
    elif args.live and args.slug:
        pages.append((args.slug, page_from_live(live[args.slug])))
    elif args.live and args.all:
        pages.append(('*ALL*', None))  # type: ignore[arg-type]
    else:
        ap.error('one of --html/--outbox/--live is required')

    value_index = build_value_index([pg for _lbl, pg in pages if pg is not None]) if len(pages) > 1 else None

    out: list[str] = []
    total_fail = 0
    json_out: list[dict] = []
    if args.all and live:
        summary = Counter()
        checks = Counter()
        md: list[str] = []
        all_value_index = build_value_index([page_from_live(r) for r in live.values()])
        for slug, rec in sorted(live.items()):
            page = page_from_live(rec)
            f = run(page, corpus=corpus, live_slugs=slugs, links=links, value_index=all_value_index)
            status = 'PASS' if not any(x.level == 'FAIL' for x in f) else 'FAIL'
            summary[status] += 1
            for x in f:
                if x.level == 'FAIL':
                    checks[x.check] += 1
            md.append(report_markdown(f'زنده: {slug}', page, f))
            json_out.append({'slug': slug, 'status': status, 'findings': [x.to_dict() for x in f]})
        out.append('# فیلتر تمپلیت منتخب — همهٔ صفحه‌های زنده')
        out.append(f'- عبور: **{fa(summary["PASS"])}** · برگردانده شد برای اصلاح: **{fa(summary["FAIL"])}**')
        out.append('- خطاها به تفکیک بررسی (شمار یافته): ' + '، '.join(f'{k} {fa(v)}' for k, v in checks.most_common()))
        out.append('')
        out.extend(md)
        total_fail = summary['FAIL']
    else:
        for label, page in pages:
            f = run(page, no_modern_reason=args.no_modern_reason, corpus=corpus, live_slugs=slugs, value_index=value_index)
            fails = [x for x in f if x.level == 'FAIL']
            total_fail += 1 if fails else 0
            out.append(report_markdown(label, page, f))
            json_out.append({'slug': page.slug, 'status': 'PASS' if not fails else 'FAIL', 'findings': [x.to_dict() for x in f]})

    text = '\n'.join(out)
    print(text)
    if args.json:
        Path(args.json).write_text(json.dumps(json_out, ensure_ascii=False, indent=1), encoding='utf-8')
    return 1 if total_fail else 0


if __name__ == '__main__':
    raise SystemExit(main())

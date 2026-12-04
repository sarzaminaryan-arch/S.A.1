#!/usr/bin/env python3
"""صفٔ بازنویسی شهرستان‌ها — موج‌های بیست‌عددی برای ادامهٔ صف (دستور مالک ۱۴ آذر ۱۴۰۵).

«موج‌ها را بیست‌عددی کن، هر بار ۲۰ مقاله را تمپلیت منتخب می‌کنی... و ترجیحاً ۹۲ موردی
که گفتی و فاز ۲ هستند، توی پنج موج تمام بشوند.»

قاعدهٔ اسلاگ (تصمیم مالک ۳ آذر ۱۴۰۵):
  - شناسهٔ اصلی (کلید صف، نام ZIP، manifest، لینک دانلود) = اسلاگِ زنده (`post_name` از خروجی زنده).
  - `registry_slug` = اسلاگ رجیستری قالب (`data/counties.php`)؛ هرگز تغییر نمی‌کند و فقط همراه می‌آید.
  - تطبیق خروجی زنده ↔ `counties.php` با نام نرمال‌شده انجام می‌شود؛ در نبود خروجی زنده،
    `registry_slug` به‌عنوان پیش‌فرض و NOTE «اسلاگ زنده تأیید نشده» ثبت می‌شود.

وضعیت کنونی صف (`sa-county-waves/1.2`):
  - `w01`–`w18` (۱۸۰ شهرستان، ده‌تایی تحویل‌شده) + `w19` (۱۵ شهرستان: ۱۰ شهر `w19` + ۵ شهر پایانی فاز ۱
    از بستهٔ `noindex-13`، جمعاً ۱۹۵ شهرستان تحویل‌شده روی سایت زنده).
  - `w20`–`w34` (۲۸۸ شهرستان باقی‌مانده در موج‌های بیست‌عددی: `w20`–`w23` شامل تمام ۷۱ شهرستان باقی‌مانده از سطل
    GSC `Discovered – currently not indexed` و ۹ شهرستان باقی‌ماندهٔ `second-100`؛ `w24` شامل ۲۰ شهرستان پرجمعیت بعدی؛
    `w25`–`w34` بقیه بر اساس جمعیت ۱۳۹۵ و تازه‌تأسیس‌ها؛ آخرین موج `w34` شامل ۸ شهرستان).

اجرای دوباره (بازتولید جدول Markdown از JSON): python3 tools/wp-agent/county_waves.py
بازسازی کامل از سرشماری (فقط در نیاز خاص): python3 tools/wp-agent/county_waves.py --rebuild-from-census
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
THEME_DATA = ROOT / 'wp-content/themes/sarzaminaryan-child/data'
CENSUS = ROOT / 'tools/wp-agent/data/county-population-1395.csv'
WAVES_JSON = ROOT / 'tools/wp-agent/data/county-waves.json'
WAVES_MD = ROOT / 'docs/live-site/county-rewrite-waves.md'
ZIPS_ROOT = ROOT / 'tools/wp-agent/outbox/zips'
WAVE_SIZE = 20

# نام‌هایی که در سرشماری ۱۳۹۵ جور دیگری نوشته شده‌اند (نام رجیستری → نام سرشماری، در همان استان).
ALIASES = {
    'نایین': 'نائین',
    'ماهشهر': 'بندر ماهشهر',
    'لنگه': 'بندر لنگه',
    'علی‌آباد کتول': 'علی‌آباد',
    'گز': 'بندر گز',
    'انزلی': 'بندر انزلی',
    'شاهین‌شهر': 'شاهین‌شهر و میمه',
    # دو شهرستان از یک ردیف سرشماری؛ عدد فقط برای ترتیب است و برای هر دو به کار می‌رود.
    'مانه': 'مانه و سملقان',
    'سملقان': 'مانه و سملقان',
}

# نام‌های رجیستری که در عنوان پست زنده با پیشوند/پسوند یا نام مرکز آمده‌اند (فقط برای تطبیق نام زنده).
LIVE_NAME_ALIASES = {
    'کوثر': 'کوثر (گیوی)',
    'بوئین و میاندشت': 'بوئین میاندشت',
    'شاهین‌شهر': 'شاهین‌شهر و میمه',
    'نایین': 'نائین',
    'ماهشهر': 'بندر ماهشهر',
    'لنگه': 'بندر لنگه',
    'گز': 'بندر گز',
    'انزلی': 'بندر انزلی',
    'تنگستان': 'اهرم',
    'دشتی': 'خورموج',
}

# جدول مستند ~۱۰ مرکز استان که در رجیستری با پسوند -city/-county ثبت شده‌اند.
DUAL_SLUG_NOTES = (
    ('تهران', 'تهران', 'tehran', 'tehran-city', 'tehran-city'),
    ('اهواز', 'خوزستان', 'ahvaz', 'ahvaz-city', 'ahvaz'),
    ('قم', 'قم', 'qom', 'qom-city', 'qom-city'),
    ('اردبیل', 'اردبیل', 'ardabil', 'ardabil-city', 'ardabil'),
    ('قزوین', 'قزوین', 'qazvin', 'qazvin-city', 'qazvin-city'),
    ('زنجان', 'زنجان', 'zanjan', 'zanjan-city', 'zanjan'),
    ('ایلام', 'ایلام', 'ilam', 'ilam-city', 'ilam-city'),
    ('سمنان', 'سمنان', 'semnan', 'semnan-city', 'semnan-city'),
    ('اصفهان', 'اصفهان', 'isfahan-city', 'isfahan-city', 'isfahan-city'),
    ('بوشهر', 'بوشهر', 'bushehr', 'bushehr-county', 'bushehr (ID=201، تنها صفحهٔ کانونی شهرستان؛ bushehr-county با ۳۰۱ به آن می‌رود)'),
)


def norm(s: str) -> str:
    s = (s or '').replace('ي', 'ی').replace('ك', 'ک').replace('ى', 'ی')
    return re.sub(r'[\s\u200c\u200f]', '', s)


def norm_county_title(s: str) -> str:
    s = re.sub(r'^(?:شهرستان|بندر|شهر)\s+', '', (s or '').strip())
    return norm(s)


def fa(n: int) -> str:
    return str(n).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))


def parse_php_array(path: Path, fields: list[str]) -> list[dict]:
    src = path.read_text(encoding='utf-8')
    out = []
    pat = r"array\(\s*" + r"\s*,\s*".join(r"'%s'\s*=>\s*'([^']*)'" % f for f in fields) + r"\s*,"
    for m in re.finditer(pat, src):
        out.append(dict(zip(fields, [x.replace('\\u200c', '\u200c') for x in m.groups()])))
    return out


def load_registry() -> tuple[list[dict], list[dict]]:
    counties = parse_php_array(THEME_DATA / 'counties.php', ['slug', 'name', 'province'])
    provinces = parse_php_array(THEME_DATA / 'provinces.php', ['slug', 'name', 'en', 'center'])
    return counties, provinces


def load_population() -> dict[tuple[str, str], int]:
    pop: dict[tuple[str, str], int] = {}
    with CENSUS.open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            pop[(norm(r['province']), norm(r['county']))] = int(r['population'])
    return pop


def latest_live_export(explicit: str | None = None) -> Path | None:
    if explicit:
        p = Path(explicit)
        return p if p.is_file() else None
    gd = ROOT / 'google_drive'
    if not gd.is_dir():
        return None
    files = sorted(gd.glob('live-articles-*.json'))
    return files[-1] if files else None


def load_live_index(export_path: Path | None) -> dict:
    """شاخص شهرهای زنده برای تطبیق با نام نرمال‌شده: {(prov_slug, norm_title): slug} و {norm_title: slug}."""
    if not export_path or not export_path.is_file():
        return {'by_prov_name': {}, 'by_name': {}, 'by_sa_slug': {}, 'slugs': set(), 'source': None}
    data = json.loads(export_path.read_text(encoding='utf-8'))
    by_prov_name: dict[tuple[str, str], list[str]] = {}
    by_name: dict[str, list[str]] = {}
    by_sa_slug: dict[str, str] = {}
    slugs: set[str] = set()
    for r in data.get('records', []):
        if r.get('post_type') != 'city' or not r.get('slug'):
            continue
        slug = r['slug']
        slugs.add(slug)
        prov = (r.get('relations') or {}).get('province') or ''
        title = r.get('title') or ''
        # اگر در یک استان هم «شهر بوشهر» هست و هم «شهرستان بوشهر»، فقط پستِ شهرستان را برای شهرستان برمی‌گزینیم.
        is_city_only = title.strip().startswith('شهر ') and not title.strip().startswith('شهرستان ')
        for cand_name in {norm(re.sub(r'^شهرستان\s+', '', title.strip())), norm_county_title(title)}:
            if cand_name:
                if not (is_city_only and (prov, cand_name) in by_prov_name):
                    by_prov_name.setdefault((prov, cand_name), []).append(slug)
                by_name.setdefault(cand_name, []).append(slug)
        sa_slug = (r.get('meta') or {}).get('sa_city_slug')
        if sa_slug:
            by_sa_slug[str(sa_slug)] = slug
    return {
        'by_prov_name': by_prov_name,
        'by_name': by_name,
        'by_sa_slug': by_sa_slug,
        'slugs': slugs,
        'source': export_path.name,
    }


def resolve_live_slug(c: dict, live_idx: dict) -> tuple[str, bool]:
    """تطبیق خروجی زنده ↔ counties.php با نام نرمال‌شده (هرگز فقط با اسلاگ خام)."""
    reg_slug = c['slug']
    if not live_idx.get('source'):
        return reg_slug, False
    prov = c['province']
    names = [norm_county_title(c['name']), norm(c['name'])]
    if c['name'] in LIVE_NAME_ALIASES:
        alias = LIVE_NAME_ALIASES[c['name']]
        names.extend([norm_county_title(alias), norm(alias)])
    for n in names:
        hits = live_idx['by_prov_name'].get((prov, n)) or []
        if len(hits) == 1:
            return hits[0], True
        if len(hits) > 1 and reg_slug in hits:
            return reg_slug, True
    for n in names:
        hits = live_idx['by_name'].get(n) or []
        if len(hits) == 1:
            return hits[0], True
    if reg_slug in live_idx['by_sa_slug']:
        return live_idx['by_sa_slug'][reg_slug], True
    if reg_slug in live_idx['slugs']:
        return reg_slug, True
    return reg_slug, False


def build(live_path: Path | None = None) -> dict:
    counties, provinces = load_registry()
    pop = load_population()
    live_idx = load_live_index(live_path)
    prov_by_slug = {p['slug']: p for p in provinces}
    centers: dict[str, str] = {p['slug']: norm(p['center']) for p in provinces}

    rows = []
    for c in counties:
        p = prov_by_slug.get(c['province'], {'name': c['province']})
        pkey = norm(p['name'])
        key = norm(c['name'])
        census_name = ALIASES.get(c['name'])
        population = pop.get((pkey, key))
        shared = False
        if population is None and census_name:
            population = pop.get((pkey, norm(census_name)))
            shared = census_name in ('مانه و سملقان',)
        is_center = centers.get(c['province']) == key or (c['province'], key) in {('bushehr', 'بوشهر')}
        live_slug, live_verified = resolve_live_slug(c, live_idx)
        rows.append({
            'slug': live_slug,
            'registry_slug': c['slug'],
            'live_slug_verified': live_verified,
            'name': c['name'],
            'province': p['name'],
            'province_slug': c['province'],
            'population_1395': population,
            'population_shared': shared,
            'center': is_center,
        })

    tier_a = sorted([r for r in rows if r['center']], key=lambda r: -(r['population_1395'] or 0))
    rest = [r for r in rows if not r['center']]
    tier_b = sorted([r for r in rest if r['population_1395']], key=lambda r: -r['population_1395'])
    tier_c = sorted([r for r in rest if not r['population_1395']], key=lambda r: (r['province'], r['name']))
    ordered = tier_a + tier_b + tier_c
    for i, r in enumerate(ordered, 1):
        r['rank'] = i

    waves = []
    for i in range(0, len(ordered), WAVE_SIZE):
        chunk = ordered[i:i + WAVE_SIZE]
        waves.append({'id': f'w{i // WAVE_SIZE + 1:02d}', 'counties': chunk})

    delivered = delivered_slugs()
    done = sum(1 for r in ordered if r['slug'] in delivered)
    out = {
        'schema': 'sa-county-waves/1.1',
        'generated': date.today().isoformat(),
        'live_export': live_idx.get('source'),
        'rule': 'الف) ۳۱ مرکز استان به ترتیب جمعیت ۱۳۹۵ · ب) بقیه به ترتیب جمعیت ۱۳۹۵ · ج) تازه‌تأسیس‌ها (بدون ردیف سطح شهرستان در ۱۳۹۵) به ترتیب استان/نام؛ هر ۱۰ = یک موج',
        'sources': ['wp-content/themes/sarzaminaryan-child/data/counties.php', 'wp-content/themes/sarzaminaryan-child/data/provinces.php', 'tools/wp-agent/data/county-population-1395.csv (مرکز آمار ایران، سرشماری ۱۳۹۵)'],
        'total': len(ordered),
        'delivered': done,
        'remaining': len(ordered) - done,
        'wave_size': WAVE_SIZE,
        'waves': waves,
    }
    if not live_idx.get('source'):
        out['note'] = 'اسلاگ زنده تأیید نشده (خروجی زنده در دسترس نبود؛ از registry_slug استفاده شد)'
    return out


def delivered_slugs(data: dict | None = None) -> set[str]:
    out: set[str] = set()
    if data:
        for w in data.get('waves', []):
            for c in w.get('counties', []):
                if c.get('delivered'):
                    out.add(c['slug'])
    if ZIPS_ROOT.is_dir():
        for z in ZIPS_ROOT.glob('*/*.zip'):
            out.add(z.stem)
    return out


def release_tag(wave_id: str) -> str:
    return f'county-wave-{wave_id}'


def zip_url(wave_id: str, slug: str) -> str:
    return f'https://github.com/{REPO}/releases/download/{release_tag(wave_id)}/{slug}.zip'


REPO = 'sarzaminaryan-arch/S.A.1'


def render_md(data: dict) -> str:
    delivered = delivered_slugs(data)
    n = data['total']
    done = sum(1 for w in data['waves'] for c in w['counties'] if c['slug'] in delivered)
    L = []
    L.append('# صفٔ بازنویسی شهرستان‌ها — موج‌های بیست‌عددی (اولویت‌بندی‌شده برای GSC و جمعیت)')
    L.append('')
    L.append(f'> **به‌روزرسانی:** {data["generated"]} · **انجام‌شده {fa(done)} از {fa(n)} · مانده {fa(n - done)}** · '
             f'{fa(len(data["waves"]))} موج (`w01`–`w20` تحویل‌شده: {fa(done)} شهر · `w21`–`w34` موج‌های بیست‌عددی پیشِ رو: {fa(n - done)} شهر، آخرین موج ۸ تا).')
    if data.get('note'):
        L.append(f'> **توجه:** {data["note"]}.')
    L.append('')
    L.append('**ترتیب (دستور مالک ۱۴ آذر ۱۴۰۵):** ' + data['rule'] + '.')
    L.append('')
    L.append('**معیار:** جمعیت رسمی سرشماری ۱۳۹۵ (مرکز آمار؛ فقط برای ترتیب، نه برای متن مقاله). ')
    L.append('✅ = مقاله با تمپلیت منتخب بازنویسی شده، فیلتر رباتیک PASS گرفته و منتشر/تحویل شده است؛ ⬜ = مانده. '
             'هر موج با گردش‌کار `County wave release` یک Release گیت‌هاب می‌گیرد (`county-wave-<موج>`) با ۲۰ ZIP + `REPORT.md`.')
    L.append('')
    L.append('**قاعدهٔ اسلاگ (تصمیم مالک ۳ آذر ۱۴۰۵):** شناسهٔ اصلی = **اسلاگِ زنده** (`post_name` در سایت زنده؛ کلید صف، نام ZIP، manifest و لینک دانلود). '
             '`registry_slug` (`data/counties.php`) دست نمی‌خورد و فقط همراه می‌آید؛ تطبیق خروجی زنده و رجیستری با نام نرمال‌شده انجام می‌شود.')
    L.append('')
    L.append('**نام شهرستان در مقاله:** دقیقاً عنوانِ همان شهرستان در تازه‌ترین خروجی زنده (با همان نیم‌فاصله). '
             'بررسی ۳ آذر ۱۴۰۵: نام‌های این جدول با عنوان زنده فقط در ۶ مورد نیم‌فاصله/فاصله فرق دارند '
             '(فریدونشهر، باغملک، ماهنشان، فریدونکنار، قلعه‌گنج، شاهین‌شهر ← «شاهین‌شهر و میمه»)؛ '
             'فایل `data/counties.php` عوض نمی‌شود (کلید لینک خودکار «ترین‌ها» است).')
    L.append('')
    L.append('**قانون پیوند داخلی (هر مقاله):** یک پیوند به صفحهٔ استان و برای هر جاذبهٔ منتشرشدهٔ همان شهرستان یک پیوند در بدنه؛ '
             'قالب خودش کارت استان، همسایه‌ها، جاذبه‌های شهرستان و فهرست شهرستان‌های هم‌استان را رندر می‌کند و در صفحهٔ جاذبه به شهرستان و استان برمی‌گردد.')
    L.append('')
    L.append('## نگاشت ۱۰ مرکز استان با دو اسلاگ (زنده ↔ رجیستری)')
    L.append('')
    L.append('| شهرستان | استان | اسلاگ زنده (`slug` / `post_name`) | اسلاگ رجیستری (`registry_slug` در `counties.php`) | متای `sa_city_slug` روی سایت زنده |')
    L.append('|---|---|---|---|---|')
    for cname, prov, live_s, reg_s, sa_s in DUAL_SLUG_NOTES:
        L.append(f'| {cname} | {prov} | `{live_s}` | `{reg_s}` | `{sa_s}` |')
    L.append('')
    for w in data['waves']:
        ranks = [c['rank'] for c in w['counties']]
        got = sum(1 for c in w['counties'] if c['slug'] in delivered)
        L.append(f"## موج {fa(int(w['id'][1:]))} (`{w['id']}`) — {fa(len(w['counties']))} شهرستان (رتبه‌های جمعیت {fa(min(ranks))}–{fa(max(ranks))}) · ✅ {fa(got)}/{fa(len(w['counties']))}")
        L.append('')
        L.append('| ✅ | رتبه | شهرستان | اسلاگ | استان | جمعیت ۱۳۹۵ | مرکز استان | ZIP |')
        L.append('|---|---:|---|---|---|---:|:---:|---|')
        for c in w['counties']:
            ok = c['slug'] in delivered
            pop = fa(c['population_1395']) if c['population_1395'] else '—'
            if c['population_shared']:
                pop += ' (مشترک)'
            reg = c.get('registry_slug') or c['slug']
            slug_cell = f"`{c['slug']}`" if reg == c['slug'] else f"`{c['slug']}` · رجیستری: `{reg}`"
            has_zip = (ZIPS_ROOT / w['id'] / f"{c['slug']}.zip").is_file()
            link = f"[{c['slug']}.zip]({zip_url(w['id'], c['slug'])})" if has_zip else ('منتشرشده (مسیر A)' if ok else '—')
            L.append(f"| {'✅' if ok else '⬜'} | {fa(c['rank'])} | {c['name']} | {slug_cell} | {c['province']} | {pop} | {'★' if c['center'] else ''} | {link} |")
        L.append('')
    L.append('---')
    L.append('')
    L.append('بازتولید: `python3 tools/wp-agent/county_waves.py` · گزارش یک موج: `python3 tools/wp-agent/wave_report.py --wave w20` · '
             'انتشار: Actions → «County wave release» → `wave=w20`.')
    L.append('')
    return '\n'.join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--live', help='مسیر خروجی زندهٔ سایت (google_drive/live-articles-*.json)')
    ap.add_argument('--rebuild-from-census', action='store_true', help='بازسازی کامل JSON از سرشماری خام (ترتیب سفارشی موج‌ها را بازنویسی می‌کند)')
    args = ap.parse_args(argv)
    if args.rebuild_from_census or not WAVES_JSON.is_file():
        live_path = latest_live_export(args.live)
        data = build(live_path)
        WAVES_JSON.parent.mkdir(parents=True, exist_ok=True)
        WAVES_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    else:
        data = json.loads(WAVES_JSON.read_text(encoding='utf-8'))
    WAVES_MD.write_text(render_md(data), encoding='utf-8')
    note = f' · NOTE: {data["note"]}' if data.get('note') else ''
    print(f'{data["total"]} counties · {len(data["waves"])} waves · delivered {data["delivered"]} · remaining {data["remaining"]}{note} → {WAVES_JSON.relative_to(ROOT)}, {WAVES_MD.relative_to(ROOT)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

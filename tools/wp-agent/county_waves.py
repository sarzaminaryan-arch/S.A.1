#!/usr/bin/env python3
"""صفٔ بازنویسی شهرستان‌ها به «موج‌های ده‌تایی» — از شهرهای بزرگ و معروف به پایین (دستور مالک ۲ آذر ۱۴۰۵).

«بازنویسی را از شهرهای بزرگ و معروف به پایین لیست کن، و هر بار یک موج ده‌تایی را اصلاح کن
و لینک دانلود گیت‌هاب ده‌تا را با هم بفرست؛ در گزارش تیک مقالات را بزن و هر بار تعداد
انجام‌شده و مانده را بگو.»

ترتیب (شفاف و بازتولیدشدنی):
  ردهٔ الف) ۳۱ مرکز استان (شهرهای «معروف») به ترتیب جمعیت رسمی ۱۳۹۵؛
  ردهٔ ب) بقیهٔ شهرستان‌ها به ترتیب جمعیت رسمی ۱۳۹۵ (سرشماری مرکز آمار، تجمیع سطح شهرستان)؛
  ردهٔ ج) شهرستان‌های تازه‌تأسیس که در سرشماری ۱۳۹۵ ردیف سطح شهرستان ندارند (بدون عدد)، به ترتیب استان و نام.
هر ۱۰ شهرستان = یک موج (w01 … w49).

منابع داده:
  wp-content/themes/sarzaminaryan-child/data/counties.php   — فهرست ۴۸۳ شهرستان (اسلاگ، نام، استان)
  wp-content/themes/sarzaminaryan-child/data/provinces.php   — ۳۱ استان + مرکز استان
  tools/wp-agent/data/county-population-1395.csv             — جمعیت ۱۳۹۵ سطح شهرستان (مرکز آمار؛ تجمیع از
                                                              جدول جنسی/گروه سنی سرشماری ۱۳۹۵). فقط برای ترتیب است،
                                                              نه برای متن مقاله (متن همیشه از منبع خوانده‌شده می‌آید).

خروجی:
  tools/wp-agent/data/county-waves.json         — فهرست ماشینی (موج → شهرستان‌ها، رتبه، جمعیت، مرکز‌استان؟)
  docs/live-site/county-rewrite-waves.md        — سند فارسی با تیک وضعیت هر شهرستان (✅ = ZIP آمادهٔ ورود در
                                                  tools/wp-agent/outbox/zips/<wave>/<slug>.zip وجود دارد) و
                                                  شمار انجام‌شده/مانده در بالا.

اجرای دوباره (بی‌خطر): python3 tools/wp-agent/county_waves.py
"""
from __future__ import annotations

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
WAVE_SIZE = 10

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


def norm(s: str) -> str:
    s = s.replace('ي', 'ی').replace('ك', 'ک').replace('ى', 'ی')
    return re.sub(r'[\s\u200c\u200f]', '', s)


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


def build() -> dict:
    counties, provinces = load_registry()
    pop = load_population()
    prov_by_slug = {p['slug']: p for p in provinces}
    centers: dict[str, str] = {}
    for p in provinces:
        centers[p['slug']] = norm(p['center'])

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
        rows.append({
            'slug': c['slug'],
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
    return {
        'schema': 'sa-county-waves/1.0',
        'generated': date.today().isoformat(),
        'rule': 'الف) ۳۱ مرکز استان به ترتیب جمعیت ۱۳۹۵ · ب) بقیه به ترتیب جمعیت ۱۳۹۵ · ج) تازه‌تأسیس‌ها (بدون ردیف سطح شهرستان در ۱۳۹۵) به ترتیب استان/نام؛ هر ۱۰ = یک موج',
        'sources': ['wp-content/themes/sarzaminaryan-child/data/counties.php', 'wp-content/themes/sarzaminaryan-child/data/provinces.php', 'tools/wp-agent/data/county-population-1395.csv (مرکز آمار ایران، سرشماری ۱۳۹۵)'],
        'total': len(ordered),
        'delivered': done,
        'remaining': len(ordered) - done,
        'wave_size': WAVE_SIZE,
        'waves': waves,
    }


def delivered_slugs() -> set[str]:
    out: set[str] = set()
    if not ZIPS_ROOT.is_dir():
        return out
    for z in ZIPS_ROOT.glob('*/*.zip'):
        out.add(z.stem)
    return out


def release_tag(wave_id: str) -> str:
    return f'county-wave-{wave_id}'


def zip_url(wave_id: str, slug: str) -> str:
    return f'https://github.com/sarzaminyan-arch/S.A.1/releases/download/{release_tag(wave_id)}/{slug}.zip'


def render_md(data: dict) -> str:
    delivered = delivered_slugs()
    n = data['total']
    done = data['delivered']
    L = []
    L.append('# صفٔ بازنویسی شهرستان‌ها — موج‌های ده‌تایی، از بزرگ و معروف به پایین')
    L.append('')
    L.append(f'> **به‌روزرسانی:** {data["generated"]} · **انجام‌شده {fa(done)} از {fa(n)} · مانده {fa(n - done)}** · '
             f'{fa(len(data["waves"]))} موج ده‌تایی (آخرین موج {fa(n - (len(data["waves"]) - 1) * WAVE_SIZE)} تا).')
    L.append('')
    L.append('**ترتیب (دستور مالک ۲ آذر ۱۴۰۵):** ' + data['rule'] + '.')
    L.append('')
    L.append('**معیار:** جمعیت رسمی سرشماری ۱۳۹۵ (مرکز آمار؛ فقط برای ترتیب، نه برای متن مقاله). ')
    L.append('✅ = مقاله با تمپلیت منتخب بازنویسی شده، فیلتر رباتیک PASS گرفته و ZIP آمادهٔ ورود در '
             '`tools/wp-agent/outbox/zips/<موج>/<slug>.zip` هست؛ ⬜ = مانده. '
             'هر موج با گردش‌کار `County wave release` یک Release گیت‌هاب می‌گیرد (`county-wave-<موج>`) با ۱۰ ZIP + `REPORT.md`.')
    L.append('')
    L.append('**نام شهرستان در مقاله:** دقیقاً عنوانِ همان شهرستان در تازه‌ترین خروجی زنده (با همان نیم‌فاصله). '
             'بررسی ۳ آذر ۱۴۰۵: نام‌های این جدول با عنوان زنده فقط در ۶ مورد نیم‌فاصله/فاصله فرق دارند '
             '(فریدونشهر، باغملک، ماهنشان، فریدونکنار، قلعه‌گنج، شاهین‌شهر ← «شاهین‌شهر و میمه»)؛ '
             'فایل `data/counties.php` عوض نمی‌شود (کلید لینک خودکار «ترین‌ها» است).')
    L.append('')
    L.append('**قانون پیوند داخلی (هر مقاله):** یک پیوند به صفحهٔ استان و برای هر جاذبهٔ منتشرشدهٔ همان شهرستان یک پیوند در بدنه؛ '
             'قالب خودش کارت استان، همسایه‌ها، جاذبه‌های شهرستان و فهرست شهرستان‌های هم‌استان را رندر می‌کند و در صفحهٔ جاذبه به شهرستان و استان برمی‌گردد.')
    L.append('')
    for w in data['waves']:
        first, last = w['counties'][0]['rank'], w['counties'][-1]['rank']
        got = sum(1 for c in w['counties'] if c['slug'] in delivered)
        L.append(f"## موج {fa(int(w['id'][1:]))} (`{w['id']}`) — رتبه‌های {fa(first)}–{fa(last)} · ✅ {fa(got)}/{fa(len(w['counties']))}")
        L.append('')
        L.append('| ✅ | رتبه | شهرستان | اسلاگ | استان | جمعیت ۱۳۹۵ | مرکز استان | ZIP |')
        L.append('|---|---:|---|---|---|---:|:---:|---|')
        for c in w['counties']:
            ok = c['slug'] in delivered
            pop = fa(c['population_1395']) if c['population_1395'] else '—'
            if c['population_shared']:
                pop += ' (مشترک)'
            link = f"[{c['slug']}.zip]({zip_url(w['id'], c['slug'])})" if ok else '—'
            L.append(f"| {'✅' if ok else '⬜'} | {fa(c['rank'])} | {c['name']} | `{c['slug']}` | {c['province']} | {pop} | {'★' if c['center'] else ''} | {link} |")
        L.append('')
    L.append('---')
    L.append('')
    L.append('بازتولید: `python3 tools/wp-agent/county_waves.py` · گزارش یک موج: `python3 tools/wp-agent/wave_report.py --wave w01` · '
             'انتشار: Actions → «County wave release» → `wave=w01`.')
    L.append('')
    return '\n'.join(L)


def main() -> int:
    data = build()
    WAVES_JSON.parent.mkdir(parents=True, exist_ok=True)
    WAVES_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    WAVES_MD.write_text(render_md(data), encoding='utf-8')
    print(f'{data["total"]} counties · {len(data["waves"])} waves · delivered {data["delivered"]} · remaining {data["remaining"]} → {WAVES_JSON.relative_to(ROOT)}, {WAVES_MD.relative_to(ROOT)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

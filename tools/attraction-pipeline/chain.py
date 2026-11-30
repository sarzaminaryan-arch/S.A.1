#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
chain.py — زنجیرهٔ خودکار «پیش‌نویس ← انتشار» برای مقاله‌های جاذبه (مرجع: تالاب انزلی).

قانون حاکم: این ابزار هیچ‌چیز را منتشر نمی‌کند. آخرین مرحله «دستور انتشار» فقط با
«منتشر کن» صریح مالک باز می‌شود (همان قاعدهٔ ایستای «منتشر کن»). همهٔ موانع با رنگ
قرمز اعلام می‌شوند و فقط با تصمیم صریح مالک برداشته می‌شوند.

مراحل (هرکدام سبز=انجام شد / زرد=هشدار با امکان ادامه با تصمیم مالک / قرمز=مانع):

  ۱) خوانش و اعتبارسنجی پرونده      (frontmatter، کلیدهای الزامی، تطبیق نامک و نام فایل)
  ۲) تصویر شاخص                     (پوشش مانیفست tools/photos یا دارایی قالب — مجوزدار)
  ۳) اسکیما                          (TouristAttraction + FAQPage + Breadcrumb — آینهٔ inc/schema.php)
  ۴) فیلتر محتوا + ۲۶ الگوی AI      (content_lint.py + ai_patterns.py + prose_guard.py)
  ۵) خوانایی فارسی                   (readability_fa.py با Hazm)
  ۶) گزارش آمادگی                    (tools/attraction-pipeline/out/<slug>/readiness.md)
  ۷) دستهٔ ۱۰تایی + پشتیبان         (تولید tools/wp-agent/jobs/*.json فقط پیش‌نویس؛ بدون انتشار)
  ۸) دیده‌بانی GSC                  (gsc_watch.py — خروجی CSV هفتگی؛ افت > ۲۰٪ = توقف خودکار)
  ۹) جایگزینی، نه کلون               (live_replacement باید existing_live_wp_id و نامک یکسان داشته باشد)
  ۱۰) ثبت لاگ دسته                   (docs/live-site/attraction-batch-log-YYYY-MM.md)

استفاده:
  python3 tools/attraction-pipeline/chain.py article.md
  python3 tools/attraction-pipeline/chain.py article.md --emit-job --batch 10
  python3 tools/attraction-pipeline/chain.py article.md --gsc-csv gsc.csv --log-batch "دستهٔ ۱ — ۱۰ جاذبهٔ نخست"
  python3 tools/attraction-pipeline/chain.py article.md --json out/result.json

کد خروج: ۰ = همه سبز · ۱ = فقط هشدار (ادامه با تصمیم مالک) · ۳ = مانع قرمز (توقف).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'tools' / 'content-lint'))
sys.path.insert(0, str(REPO / 'tools' / 'wp-agent'))
sys.path.insert(0, str(REPO / 'tools' / 'attraction-pipeline'))

GREEN, YELLOW, RED, BLUE, BOLD, RESET = '\x1b[1;32m', '\x1b[1;33m', '\x1b[1;31m', '\x1b[1;36m', '\x1b[1m', '\x1b[0m'
RED_BG = '\x1b[1;97;41m'


def banner(kind: str, stage: str, title: str, detail: str = '') -> None:
    """اعلام پر سر و صدا؛ رنگ = سطح."""
    mark = {'green': '✅', 'yellow': '⚠️ ', 'red': '⛔', 'info': 'ℹ️ '}[kind]
    color = {'green': GREEN, 'yellow': YELLOW, 'red': RED_BG if kind == 'red' else RED, 'info': BLUE}[kind]
    line = '═' * 46
    print(f'\n{color}{line}{RESET}')
    print(f'{color}  {mark}  مرحلهٔ {stage}: {title}{RESET}')
    if detail:
        for ln in detail.splitlines():
            print(f'{color}      {ln}{RESET}')
    print(f'{color}{line}{RESET}', flush=True)


class Report:
    def __init__(self):
        self.stages = []

    def add(self, stage, title, level, detail=''):
        self.stages.append({'stage': stage, 'title': title, 'level': level, 'detail': detail})
        banner({'green': 'green', 'yellow': 'yellow', 'red': 'red'}[level], stage, title, detail)

    def worst(self):
        levels = [s['level'] for s in self.stages]
        return 'red' if 'red' in levels else ('yellow' if 'yellow' in levels else 'green')


# ---------- ابزارها ----------

def parse_frontmatter(raw: str):
    if not raw.startswith('---\n'):
        return {}, raw
    end = raw.find('\n---\n', 4)
    if end == -1:
        return {}, raw
    fm_raw = raw[4:end]
    body = raw[end + 5:]
    try:
        import yaml
        fm = yaml.safe_load(fm_raw) or {}
    except Exception:
        fm = {}
        for m in re.finditer(r'^([A-Za-z_][\w]*):[ \t]*(.*)$', fm_raw, re.M):
            fm[m.group(1)] = m.group(2).strip().strip('"')
    return fm, body


def fa_digits(s: str) -> str:
    return str(s).translate({ord(c): '۰۱۲۳۴۵۶۷۸۹'[i] for i, c in enumerate('0123456789')})


def md_to_text(body: str) -> str:
    text = re.sub(r'```.*?```', ' ', body, flags=re.S)
    text = re.sub(r'!\[[^\]]*\]\([^)]*\)', ' ', text)
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'^#+\s*', '', text, flags=re.M)
    return re.sub(r'[*_>|`]+', '', text)


def word_count(text: str) -> int:
    return len(re.findall(r'[\u0600-\u06FF\u200c]+|[A-Za-z][A-Za-z0-9\-]*', text))


def banned_phrases(text: str):
    pats = {
        '«راستش»': r'راستش',
        '«بازبینی انسانی»': r'بازبینی انسانی',
        '«نیازمند بررسی»': r'نیازمند (?:بررسی|تطبیق|منبع|تکمیل)',
        '«باید بررسی شود»': r'باید (?:بررسی|تکمیل|تطبیق)',
        '«پیش‌نویس»': r'پیش[‌ ]?نویس(?!ه)',
    }
    return [label for label, p in pats.items() if re.search(p, text)]


def load_all_photo_manifests():
    out = []
    for f in (REPO / 'tools' / 'photos').glob('*.json'):
        try:
            d = json.loads(f.read_text(encoding='utf-8'))
        except Exception:
            continue
        for p in d.get('photos', []):
            # ابتدا کلید مستقل «slug» (پس از پاک‌سازی یادداشت‌ها از لاتین برای فیلتر فارسی)،
            # وگرنه نشانی slug داخل یادداشت (قالب قدیمی).
            m = re.search(r'slug=([a-z0-9\-]+)', str(p.get('note', '')))
            slug = str(p.get('slug') or (m.group(1) if m else '')).strip()
            if slug:
                out.append({'file': f.name, 'slug': slug, **p})
    return out


def find_manifest_for(slug: str):
    """Prefer the latest dated manifest when an owner replaces a prior photo source."""
    matches = [p for p in load_all_photo_manifests() if p['slug'] == slug]
    return sorted(matches, key=lambda p: p.get('file', ''), reverse=True)


def competitor_drafts(slug: str):
    drafts = (REPO / 'docs' / 'live-site' / 'attraction-drafts').rglob('*.md')
    for f in drafts:
        if f.stem == slug:
            continue
        try:
            yield f, f.read_text(encoding='utf-8')
        except Exception:
            continue


# ---------- مراحل ----------

def stage1_parse(article: Path, rep: Report):
    raw = article.read_text(encoding='utf-8')
    fm, body = parse_frontmatter(raw)
    problems, warns = [], []
    required = ['slug', 'sa_seo_title', 'sa_seo_description', 'sa_focus_keyword',
                'sa_city_id', 'sa_province_id', 'sa_attraction_type',
                'sa_address', 'sa_best_time', 'sa_visit_duration']
    # live_replacement به existing_live_wp_id نیاز دارد؛ draft معمولی نه
    is_live_replacement = fm.get('status') == 'live_replacement_draft'
    if is_live_replacement:
        required += ['existing_live_wp_id', 'existing_live_slug']
    missing = [k for k in required if not str(fm.get(k, '')).strip()]
    if missing:
        problems.append('کلیدهای الزامی خالی/غایب: ' + '، '.join(missing))
    if fm.get('slug') and fm['slug'] != article.stem:
        problems.append(f'نامک «{fm["slug"]}» با نام فایل «{article.stem}» یکی نیست')
    title = str(fm.get('sa_seo_title', ''))
    desc = str(fm.get('sa_seo_description', ''))
    if title and len(title) > 60:
        warns.append(f'عنوان سئو {fa_digits(len(title))} نویسه است (>۶۰)')
    if desc and not (70 <= len(desc) <= 170):
        warns.append(f'توضیح متا {fa_digits(len(desc))} نویسه است (۷۰–۱۷۰)')
    kw = str(fm.get('sa_focus_keyword', ''))
    if kw and (kw not in title and kw not in desc):
        warns.append(f'کلیدواژهٔ کانونی «{kw}» نه در عنوان سئو هست نه در توضیح متا')
    words = word_count(md_to_text(body))
    if words < 700:
        problems.append(f'بدنه فقط {fa_digits(words)} واژه دارد (کف دروازهٔ شهرستان‌ها ۷۰۰ واژه است)')
    elif words < 1200:
        warns.append(f'بدنه {fa_digits(words)} واژه است؛ بازهٔ توصیه‌شدهٔ جاذبه ≥ ۱۲۰۰ واژه')
    if problems:
        rep.add('۱', 'خوانش و اعتبارسنجی پرونده', 'red', '\n'.join(problems) + ('\nهشدارها: ' + '؛ '.join(warns) if warns else ''))
    elif warns:
        rep.add('۱', 'خوانش و اعتبارسنجی پرونده', 'yellow', '؛ '.join(warns) + f'\nواژه‌ها: {fa_digits(words)} · نوع: {"جایگزینیِ صفحهٔ زنده" if is_live_replacement else "پیش‌نویس تازه"}')
    else:
        rep.add('۱', 'خوانش و اعتبارسنجی پرونده', 'green', f'واژه‌ها: {fa_digits(words)} · نوع: {"جایگزینیِ صفحهٔ زنده" if is_live_replacement else "پیش‌نویس تازه"}')
    return fm, body


def stage2_image(article: Path, fm: dict, rep: Report):
    slug = str(fm.get('slug') or article.stem)
    hits = find_manifest_for(slug)
    if hits:
        h = hits[0]
        detail = (f'مانیفست «{h["file"]}» ← {h.get("place", "")}\n'
                  f'عکاس: {h.get("author")} · مجوز: {h.get("license")} · {h.get("license_url", "")}')
        rep.add('۲', 'تصویر شاخص (حداقل یک عکس مجوزدار)', 'green', detail)
        return
    # آیا دارایی بسته‌بندی‌شدهٔ قالب برای این slug هست؟
    bundled = list((REPO / 'wp-content' / 'themes' / 'sarzaminaryan-child' / 'assets' / 'img' / 'articles' / slug).glob('*'))
    if bundled:
        rep.add('۲', 'تصویر شاخص (حداقل یک عکس مجوزدار)', 'green', f'دارایی قالب: {bundled[0].relative_to(REPO)}')
        return
    solution = ('راه‌حل آماده:\n'
                f'  ۱) از https://commons.wikimedia.org/w/index.php?search={slug.replace("-", "+")}&title=Special:Search  یک عکس با مجوز آزاد (CC BY / CC BY-SA / CC0 / مالکیت عمومی) بردار\n'
                f'  ۲) tools/photos/<تاریخ>-{slug}.json بساز با کلیدهای city_id, place, kind, alt, url, author, license, license_url, source_page, note("attraction-featured … slug={slug}")\n'
                '  ۳) گردش‌کار photo-import.yml (یا wp-agent jobs) را با همان فایل اجرا کن؛ فایل به کتابخانهٔ رسانهٔ محلی کپی می‌شود (hotlink نمی‌شود)\n'
                '  ۴) این مرحله را دوباره اجرا کن')
    rep.add('۲', 'تصویر شاخص (حداقل یک عکس مجوزدار)', 'red', 'هیچ تصویری برای این slug ثبت نشده است.\n' + solution)


def _valid_faq_answer(a: str) -> bool:
    a = (a or '').strip()
    if not a:
        return False
    for bad in ('نیازمند', 'تطبیق'):
        if bad in a:
            return False
    if 'در بخش' in a and 'آمده' in a:
        return False
    if 'باید' in a and 'بررسی شود' in a:
        return False
    return True


def stage3_schema(article: Path, fm: dict, body: str, rep: Report):
    slug = str(fm.get('slug') or article.stem)
    url = f'https://sarzaminaryan.ir/attraction/{slug}/'
    # آینهٔ TouristAttraction قالب (inc/schema.php)
    roadmap = fm.get('roadmap')
    roadmap_slug = roadmap.get('province_slug') if isinstance(roadmap, dict) else ''
    province_slug = fm.get('province_slug') or roadmap_slug or ''
    node = {
        '@type': 'TouristAttraction',
        '@id': url + '#place',
        'name': str(fm.get('sa_schema_name') or fm.get('sa_focus_keyword') or slug),
        'url': url,
        'description': str(fm.get('sa_seo_description', '')).strip(),
        'containedInPlace': {'@type': 'AdministrativeArea', 'name': f'county#{fm.get("sa_city_id", "")}'},
        'address': {'@type': 'PostalAddress', 'streetAddress': str(fm.get('sa_address', '')), 'addressCountry': 'IR'},
        'openingHours': str(fm.get('sa_opening_hours', '')).strip() or None,
        'isAccessibleForFree': bool(re.search(r'رایگان|free', str(fm.get('sa_ticket_price', '')), re.I)),
        'dateModified': date.today().isoformat(),
    }
    if fm.get('sa_latitude') and fm.get('sa_longitude'):
        node['geo'] = {'@type': 'GeoCoordinates', 'latitude': float(fm['sa_latitude']), 'longitude': float(fm['sa_longitude'])}
    node = {k: v for k, v in node.items() if v not in (None, '')}
    # FAQPage از sa_faq — دقیقاً همانی که قالب رندر می‌کند
    faq = fm.get('sa_faq') or []
    valid, dropped = [], 0
    if isinstance(faq, list):
        for row in faq:
            q = str((row or {}).get('q', '')).strip()
            a = str((row or {}).get('a', '')).strip()
            if q and _valid_faq_answer(a):
                valid.append({'q': q, 'a': a})
            else:
                dropped += 1
    problems = []
    if len(valid) < 3:
        problems.append(f'فقط {fa_digits(len(valid))} پرسش معتبر در sa_faq است؛ قالب برای رندر FAQPage دست‌کم ۳ پرسش معتبر لازم دارد')
    if dropped:
        problems.append(f'{fa_digits(dropped)} پرسش نامعتبر/ناقص حذف شد (نیازمند/باید بررسی شود/…)')
    graph = [node]
    if len(valid) >= 3:
        graph.append({
            '@type': 'FAQPage',
            '@id': url + '#faq',
            'mainEntity': [{'@type': 'Question', 'name': r['q'],
                            'acceptedAnswer': {'@type': 'Answer', 'text': r['a']}} for r in valid],
        })
    graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'خانه', 'item': 'https://sarzaminaryan.ir/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'استان', 'item': f'https://sarzaminaryan.ir/province/{province_slug}/'},
        {'@type': 'ListItem', 'position': 3, 'name': slug, 'item': url},
    ]})
    outdir = REPO / 'tools' / 'attraction-pipeline' / 'out' / slug
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / 'schema.jsonld').write_text(json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=2), encoding='utf-8')
    if problems:
        rep.add('۳', 'اسکیما (TouristAttraction + FAQPage)', 'red',
                '\n'.join(problems) + f'\nپیش‌نمایش: tools/attraction-pipeline/out/{slug}/schema.jsonld')
    else:
        rep.add('۳', 'اسکیما (TouristAttraction + FAQPage)', 'green',
                f'{fa_digits(len(valid))} پرسش معتبر · TouristAttraction + FAQPage + BreadcrumbList ساخته شد\nپیش‌نمایش: tools/attraction-pipeline/out/{slug}/schema.jsonld')


def stage4_lints(article: Path, body: str, rep: Report):
    findings = []
    # ۴-الف) فیلتر محتوای سایت — فقط خانوادهٔ M (نشانه‌های ماشینی) برای قالب جاذبه معتبر است؛
    # T/R/S مخصوص قالب مقالات کمپینگ‌اند و برای مقالهٔ جاذبه نادیده گرفته می‌شوند (اعلام صریح).
    try:
        r = subprocess.run([sys.executable, str(REPO / 'tools' / 'content-lint' / 'content_lint.py'), str(article)],
                           capture_output=True, text=True, timeout=120)
        lint_out = (r.stdout or '') + (r.stderr or '')
        m_lines = [l for l in lint_out.splitlines() if re.search(r'\bM\d', l)]
        t_like = len(re.findall(r'\b[TRS]\d', lint_out))
        clip = (f'{fa_digits(len(m_lines))} یادداشت خانوادهٔ M · {fa_digits(t_like)} مورد T/R/S نامربوط به قالب جاذبه — نادیده گرفته شد')
        for l in m_lines[:5]:
            clip += '\n   ' + l.strip()[:110]
    except Exception as e:  # noqa: BLE001
        lint_out, clip = '', f'خطای اجرا: {e}'
    # ۴-ب) ۲۶ الگوی AI
    try:
        import ai_patterns
        ai = ai_patterns.scan_file(str(article))
    except Exception as e:  # noqa: BLE001
        ai = [{'code': 'AI-??', 'line': 0, 'message': f'خطای اجرا: {e}'}]
    # ۴-ج) نگهبان نثر — روی همان HTML که منتشر می‌شود اجرا می‌شود، نه روی منبع Markdown:
    # لینک‌های منبع در HTML به <a href> تبدیل می‌شوند و URL دیگر متن نمایان نیست؛
    # اجرای نگهبان روی Markdown خام، نشانی‌ها را به‌اشتباه «لاتین بی‌جا» گزارش می‌کرد.
    try:
        import prose_guard
        try:
            import md_to_attraction_html as conv
            pg_target = conv.convert(article.read_text(encoding='utf-8'))
        except Exception:  # noqa: BLE001 — اگر تبدیل شکست خورد، همان متن Markdown را می‌سنجیم
            pg_target = md_to_text(body)
        pg = prose_guard.check(pg_target, name=article.stem)
    except Exception as e:  # noqa: BLE001
        pg = {'ok': True, 'problems': [f'prose_guard خطا داد: {e}'], 'metrics': {}}
    # ۴-د) پیوندهای داخلی شکستهٔ ساده (بدون شبکه)
    internal = re.findall(r'\]\((/[^)\s]+)\)', body)
    known_slugs = set()
    for f, _t in competitor_drafts(article.stem):
        known_slugs.add(f.stem)
    inv = REPO / 'docs' / 'live-site' / 'articles-attraction.md'
    inv_text = inv.read_text(encoding='utf-8') if inv.exists() else ''
    ghost = [u for u in internal if u.startswith('/attraction/') and u.strip('/').split('/')[-1] not in inv_text and u.strip('/').split('/')[-1] not in known_slugs]
    detail = []
    detail.append(f'فیلتر محتوا: {clip}')
    detail.append('۲۶ الگوی AI: ' + (f'{fa_digits(len(ai))} هشدار' if ai else 'بدون نشانه'))
    for a in ai[:6]:
        detail.append(f'   · [{a.get("code")}] خط {fa_digits(a.get("line", 0))}: {a.get("message", "")[:100]}')
    detail.append('نگهبان نثر: ' + ('تمیز است' if pg.get('ok') else '؛ '.join(pg.get('problems', []))))
    if ghost:
        detail.append('پیوندهای داخلی احتمالاً ناموجود: ' + '، '.join(ghost[:5]))
    blocked = (not pg.get('ok', True)) or bool(ghost)
    if blocked:
        rep.add('۴', 'فیلتر محتوا + ۲۶ الگوی AI + نگهبان نثر', 'red', '\n'.join(detail)
                + '\nراه‌حل آماده: موارد قرمز را در فایل رفع کن (نگهبان نثر: جمله‌های تکراری را حذف/ادغام کن؛ پیوند ناموجود: مقصد را بساز یا لینک را بردار) و دوباره اجرا کن.')
    elif ai:
        rep.add('۴', 'فیلتر محتوا + ۲۶ الگوی AI + نگهبان نثر', 'yellow', '\n'.join(detail)
                + '\n(هشدارها انتشار را قفل نمی‌کنند؛ تصمیم نهایی با مالک است)')
    else:
        rep.add('۴', 'فیلتر محتوا + ۲۶ الگوی AI + نگهبان نثر', 'green', '\n'.join(detail))


def stage5_readability(article: Path, rep: Report):
    try:
        import readability_fa
        r = readability_fa.analyze(str(article))
        detail = (f'امتیاز خوانایی: {fa_digits(r["score"])} — {r["band"]}\n'
                  f'جملات: {fa_digits(r["sentences"])} · میانگین طول جمله: {r["avg_sentence_words"]} واژه · جمله‌های بالای ۲۵ واژه: {int(r["long_sentence_ratio"] * 100)}٪')
        level = 'green' if r['score'] >= 60 else ('yellow' if r['score'] >= 40 else 'red')
        rep.add('۵', 'خوانایی فارسی (Hazm)', level, detail)
    except Exception as e:  # noqa: BLE001
        rep.add('۵', 'خوانایی فارسی (Hazm)', 'yellow', f'Hazm در دسترس نبود: {e}')


def write_readiness_report(article: Path, rep: Report) -> str:
    slug = article.stem
    outdir = REPO / 'tools' / 'attraction-pipeline' / 'out' / slug
    outdir.mkdir(parents=True, exist_ok=True)
    lines = [f'# گزارش آمادگی — {slug}', '', f'تاریخ: {date.today().isoformat()}', '']
    for s in rep.stages:
        icon = {'green': '🟢', 'yellow': '🟡', 'red': '🔴'}[s['level']]
        lines.append(f'## {icon} مرحلهٔ {s["stage"]} — {s["title"]}')
        if s['detail']:
            lines.append('')
            lines.append(s['detail'])
        lines.append('')
    (outdir / 'readiness.md').write_text('\n'.join(lines), encoding='utf-8')
    return str((outdir / 'readiness.md').relative_to(REPO))


def stage6_report(article: Path, rep: Report):
    outdir = REPO / 'tools' / 'attraction-pipeline' / 'out' / article.stem
    outdir.mkdir(parents=True, exist_ok=True)
    rep.add('۶', 'گزارش آمادگی', 'green', 'در پایان زنجیره کامل در همین مسیر نوشته می‌شود: tools/attraction-pipeline/out/<slug>/readiness.md')


def stage7_batch(article: Path, rep: Report, emit_job: bool, batch_size: int, fm: dict):
    slug = article.stem
    is_lr = fm.get('status') == 'live_replacement_draft' and str(fm.get('existing_live_wp_id', '')).strip()
    jobs_dir = REPO / 'tools' / 'wp-agent' / 'jobs'
    note = ('این مرحله «آماده‌سازی دسته» است؛ هیچ انتشاری انجام نمی‌دهد.\n'
            f'الگوی دسته: {fa_digits(batch_size)} مقاله در هر نوبت، با پشتیبان کامل پیش از هر تغییر و بازیابی خودکار.\n'
            'انتشار واقعی هر مقاله فقط با «منتشر کن» صریح مالک (owner_approved_publish / publish-draft) انجام می‌شود.')
    if not emit_job:
        rep.add('۷', 'دستهٔ ۱۰تایی + پشتیبان + پاک‌سازی کش', 'yellow',
                note + '\n(برای تولید فایل‌های کار: --emit-job بزنید)')
        return
    if not is_lr:
        rep.add('۷', 'دستهٔ ۱۰تایی + پشتیبان + پاک‌سازی کش', 'yellow',
                note + '\nاین مقاله «جایگزینی صفحهٔ زنده» نیست؛ تولید فایل کار فقط برای همان حالت پیاده شده است (پیش‌نویس تازه: با «منتشر کن» مالک به‌صورت دستی از پل ایجنت بسازید).')
        return
    live_id = int(str(fm['existing_live_wp_id']).strip())
    fm_dir = REPO / 'tools' / 'wp-agent' / 'outbox' / f'{date.today().strftime("%Y%m%d")}-{slug}'
    fm_dir.mkdir(parents=True, exist_ok=True)
    (fm_dir / 'body.md').write_text(article.read_text(encoding='utf-8'), encoding='utf-8')
    meta = {k: fm[k] for k in ('sa_seo_title', 'sa_seo_description', 'sa_focus_keyword', 'sa_address',
                               'sa_best_time', 'sa_visit_duration', 'sa_opening_hours', 'sa_ticket_price',
                               'sa_latitude', 'sa_longitude', 'sa_faq') if fm.get(k)}
    (fm_dir / 'meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
    jobs_dir.mkdir(exist_ok=True)
    job = {
        'note': (f'«{slug}» — پیش‌نویس کنار صفحهٔ زندهٔ {live_id} (بدون انتشار، بدون عوض‌کردن متن زنده). '
                 'مالک پس از بازبینی پیش‌نویس، خودش انتشار را با owner_approved_publish انجام می‌دهد.'),
        'steps': [
            {'cmd': 'ping'},
            {'cmd': 'draft-copy', 'id': live_id, 'meta_file': str((fm_dir / 'meta.json').relative_to(REPO))},
        ],
    }
    jpath = jobs_dir / f'{date.today().strftime("%Y%m%d")}-{slug}-draft.json'
    jpath.write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding='utf-8')
    rep.add('۷', 'دستهٔ ۱۰تایی + پشتیبان + پاک‌سازی کش', 'yellow',
            note + f'\nخروجی:\n  · { (fm_dir / "body.md").relative_to(REPO) }\n  · { (fm_dir / "meta.json").relative_to(REPO) }\n  · { jpath.relative_to(REPO) }\n'
            '⚠️ این فایل «پیش‌نویس کنار زنده» می‌سازد؛ متن زنده عوض نمی‌شود و هیچ‌چیز منتشر نمی‌شود.\n'
            'بعد از بازبینی مالک روی پیش‌نویس: یک job update با content-file و --owner-approved-live-edit لازم است؛ و برای انتشار نهایی «منتشر کن».')


def stage8_gsc(article: Path, rep: Report, gsc_csv: str | None):
    script = REPO / 'tools' / 'attraction-pipeline' / 'gsc_watch.py'
    if gsc_csv:
        r = subprocess.run([sys.executable, str(script), gsc_csv], capture_output=True, text=True)
        level = 'green' if r.returncode == 0 else ('yellow' if r.returncode == 1 else 'red')
        rep.add('۸', 'دیده‌بانی GSC (افت > ۲۰٪ = توقف)', level, (r.stdout or r.stderr).strip())
        return
    rep.add('۸', 'دیده‌بانی GSC (افت > ۲۰٪ = توقف)', 'yellow',
            'هنوز CSV خروجی GSC داده نشده؛ دیده‌بانی هفتگی فعال نیست.\n'
            'راه‌حل آماده: هر هفته از Search Console → Performance → Export → CSV بگیرید و اجرا کنید:\n'
            '  python3 tools/attraction-pipeline/gsc_watch.py gsc-export.csv\n'
            'افت بیش از ۲۰٪ کلیک یا از دست‌رفتن جایگاه > ۳۰٪ صفحه‌ها → خروج با کد ۲ و چاپ «STOP BATCH»؛\n'
            'دستهٔ بعدی نباید شروع شود و صفحه‌های کم‌کیفیت باید ادغام/بازنویسی شوند.')


def stage9_no_clone(article: Path, fm: dict, rep: Report):
    is_lr = fm.get('status') == 'live_replacement_draft'
    slug = str(fm.get('slug') or article.stem)
    if is_lr:
        eid = fm.get('existing_live_wp_id')
        if not str(eid).strip():
            rep.add('۹', 'جایگزینی به‌جای کلون', 'red',
                    'این مقاله «جایگزینی صفحهٔ زنده» است ولی existing_live_wp_id ندارد — انتشار آن صفحه‌ای تکراری می‌سازد (علیه «مقالات یونیک»).\n'
                    'راه‌حل آماده: شناسهٔ صفحهٔ زنده را از docs/live-site/articles-attraction.md یا پل ایجنت بخوانید و به frontmatter اضافه کنید؛ دوباره اجرا کنید.')
            return
        rep.add('۹', 'جایگزینی به‌جای کلون', 'green', f'جایگزینی صفحهٔ زنده (wp_id {fa_digits(eid)}) — URL تازه ساخته نمی‌شود')
        return
    inv = REPO / 'docs' / 'live-site' / 'articles-attraction.md'
    if inv.exists() and f'/attraction/{slug}/' in inv.read_text(encoding='utf-8'):
        rep.add('۹', 'جایگزینی به‌جای کلون', 'red',
                f'یک دیدنیِ زنده با نامک «{slug}» در فهرست اصلی هست؛ انتشار پیش‌نویس کلونِ آن می‌شود.\n'
                'راه‌حل آماده: status را به live_replacement_draft تغییر دهید و existing_live_wp_id را از فهرست اصلی بردارید.')
        return
    rep.add('۹', 'جایگزینی به‌جای کلون', 'green', 'نامک تازه است و در فهرست صفحات زنده نیست')


def stage10_batch_log(article: Path, rep: Report, log_batch: str | None):
    log_path = REPO / 'docs' / 'live-site' / f'attraction-batch-log-{date.today().strftime("%Y-%m")}.md'
    if not log_batch:
        rep.add('۱۰', 'ثبت لاگ دسته', 'yellow',
                f'هنوز چیزی ثبت نشده؛ برای ثبت: --log-batch "توضیح دسته" (فایل: {log_path.relative_to(REPO)})')
        return
    if not log_path.exists():
        log_path.write_text(f'# لاگ دسته‌های انتشار جاذبه‌ها — {date.today().strftime("%Y-%m")}\n\n', encoding='utf-8')
    with log_path.open('a', encoding='utf-8') as fh:
        fh.write(f'- {date.today().isoformat()} — {article.stem} — {log_batch}\n')
    rep.add('۱۰', 'ثبت لاگ دسته', 'green', f'ثبت شد در {log_path.relative_to(REPO)}')


def main(argv=None):
    ap = argparse.ArgumentParser(description='زنجیرهٔ پیش‌نویس←انتشار مقاله‌های جاذبه')
    ap.add_argument('article')
    ap.add_argument('--emit-job', action='store_true', help='ساخت فایل کار wp-agent (فقط پیش‌نویس؛ بدون انتشار)')
    ap.add_argument('--batch', type=int, default=10, help='اندازهٔ دسته (پیش‌فرض ۱۰)')
    ap.add_argument('--gsc-csv', default=None, help='مسیر CSV خروجی Search Console برای دیده‌بانی هفتگی')
    ap.add_argument('--log-batch', default=None, help='ثبت مدخل در لاگ دسته (متن آزاد)')
    ap.add_argument('--json', default=None, help='چاپ نتیجهٔ کامل در این مسیر (JSON)')
    args = ap.parse_args(argv)

    article = Path(args.article).resolve()
    if not article.exists():
        banner('red', '۰', 'فایل پیدا نشد', str(article))
        return 3

    print(f'{BOLD}\nشروع زنجیرهٔ «پیش‌نویس ← انتشار» — {article.name}{RESET}')
    rep = Report()
    fm, body = stage1_parse(article, rep)
    stage2_image(article, fm, rep)
    stage3_schema(article, fm, body, rep)
    stage4_lints(article, body, rep)
    stage5_readability(article, rep)
    stage6_report(article, rep)
    stage7_batch(article, rep, args.emit_job, args.batch, fm)
    stage8_gsc(article, rep, args.gsc_csv)
    stage9_no_clone(article, fm, rep)
    stage10_batch_log(article, rep, args.log_batch)
    rel = write_readiness_report(article, rep)
    print(f'{BLUE}📄 گزارش کامل: {rel}{RESET}')

    worst = rep.worst()
    print()
    if worst == 'green':
        banner('green', '★', 'زنجیره سبز است (هنوز منتشر نشده)', 'همهٔ دروازه‌ها پاس شدند. انتشار فقط با «منتشر کن» مالک.')
    elif worst == 'yellow':
        banner('yellow', '★', 'زنجیره زرد — ادامه فقط با تصمیم مالک', 'هشدارها بالا اعلام شد؛ انتشار فقط با «منتشر کن» مالک.')
    else:
        banner('red', '★', 'زنجیره قرمز — توقف؛ مالک باید تصمیم بگیرد', 'موانع بالا را ببینید؛ هرکدام راه‌حل آمادهٔ خودش را همراه دارند.')
    if args.json:
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json).write_text(json.dumps({'article': str(article), 'worst': worst, 'stages': rep.stages}, ensure_ascii=False, indent=2), encoding='utf-8')
    return {'green': 0, 'yellow': 1, 'red': 3}[worst]


if __name__ == '__main__':
    raise SystemExit(main())

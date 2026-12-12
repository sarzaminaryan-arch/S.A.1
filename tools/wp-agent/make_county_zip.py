#!/usr/bin/env python3
"""سازندهٔ ZIP آمادهٔ ورود — یک ZIP برای هر شهرستان (تمپلیت منتخب شهرستان).

دستور مالک (۲ آذر ۱۴۰۵): «ایجنت هر مقاله را به‌صورت یک ZIP آمادهٔ ورود تحویل بدهد؛
در پیشخوان «سرزمین آریان → ورود مقالات شهرستان (ZIP)» مستقیم وارد شود (انتشار یا
پیش‌نویس، تکی یا گروهی).»

هر ZIP:
    article.json      — اسلاگ (همان اسلاگ قبلی)، عنوان، نام، چکیده، متاها، منابع،
                        پرسش‌ها، سئو، نتیجهٔ فیلتر رباتیک (filter.passed)
    content.html      — بدنه با نشانگرهای `<!-- sa:sec:id -->`
    filter-report.md  — گزارش فیلتر (برای خواندن؛ پیشخوان فقط article.json را می‌سنجد)

فیلتر رباتیک (`selected_template_filter.py`) پیش از ساخت ZIP اجرا می‌شود؛ اگر صفحه
رد شود، ZIP ساخته نمی‌شود (مگر با `--force`، که `filter.passed=false` را در JSON
می‌نویسد و پیشخوان هم آن را برمی‌گرداند).

Usage:
    # از فایل‌های outbox
    python3 tools/wp-agent/make_county_zip.py --html tools/wp-agent/outbox/<batch>/<slug>-<id>.html \\
        [--corpus google_drive/live-articles-*.json] --out tools/wp-agent/outbox/zips
    # کل یک پوشهٔ outbox (گروهی)
    python3 tools/wp-agent/make_county_zip.py --outbox tools/wp-agent/outbox/<batch> --corpus <export.json>
    # از صفحهٔ زنده (خروجی ممیزی)
    python3 tools/wp-agent/make_county_zip.py --live <export.json> --slug ahvaz
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'wp-agent'))
sys.path.insert(0, str(ROOT / 'tools' / 'wp-agent' / 'replace_src'))
import selected_template_filter as f  # noqa: E402

SCHEMA = 'sa-county-article/1.0'
SEO_KEYS = {'sa_seo_title': 'title', 'sa_seo_description': 'description', 'sa_focus_keyword': 'keyword',
            'sa_og_title': 'og_title', 'sa_og_description': 'og_description'}
# کلیدهایی که به مقاله منتقل نمی‌شوند (ساختاری قالب؛ پیشخوان هم نمی‌پذیرد)
SKIP_META = {'sa_city_slug', 'sa_province_id', 'sa_schema_contained_in', 'sa_city_id', '_thumbnail_id'}


WAVES_JSON = ROOT / 'tools' / 'wp-agent' / 'data' / 'county-waves.json'


def registry_slug_for(slug: str) -> str:
    """رجیستریِ همراه برای یک اسلاگ زنده از روی county-waves.json (یا همان اسلاگ)."""
    try:
        waves = json.loads(WAVES_JSON.read_text(encoding='utf-8')).get('waves', [])
        for w in waves:
            for c in w.get('counties', []):
                if c.get('slug') == slug or c.get('registry_slug') == slug:
                    return str(c.get('registry_slug') or slug)
    except Exception:
        pass
    return slug


def sources_of(raw) -> list[dict]:
    return [{k: s[k] for k in ('title', 'org', 'url', 'date')} for s in f.parse_sources(raw)]


def article_from_page(page: f.Page, title: str | None, excerpt: str | None, status: str | None,
                      findings: list[f.Finding], report: str) -> tuple[dict, str]:
    meta: dict[str, str] = {}
    seo: dict[str, str] = {}
    sources: list[dict] = []
    faq: list[dict] = f.faq_items(page)
    for k, v in page.meta.items():
        if k in SKIP_META or k.startswith('_') or not isinstance(v, str):
            continue
        if k == 'sa_faq':
            continue
        if k == 'sa_sources':
            sources = sources_of(v)
            continue
        if k in SEO_KEYS:
            seo[SEO_KEYS[k]] = v
            continue
        meta[k] = v
    # مختصات: پیشخوان lat/lng یا sa_city_latitude/longitude را می‌پذیرد
    lat = meta.get('lat') or meta.get('sa_city_latitude')
    lng = meta.get('lng') or meta.get('sa_city_longitude')
    if lat and lng:
        meta['lat'], meta['lng'] = lat, lng
    article = {
        'schema': SCHEMA,
        'slug': page.slug,
        'registry_slug': registry_slug_for(page.slug),
        'post_type': 'city',
        'name': page.name,
        'generated_at': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'generator': 'tools/wp-agent/make_county_zip.py + selected_template_filter.py',
    }
    if title:
        article['title'] = title
    if excerpt:
        article['excerpt'] = excerpt
    if status:
        article['status'] = status
    article['meta'] = meta
    if seo:
        article['seo'] = seo
    if sources:
        article['sources'] = sources
    if faq:
        article['faq'] = [{'q': x.get('q', ''), 'a': x.get('a', '')} for x in faq]
    fails = [x for x in findings if x.level == 'FAIL']
    article['filter'] = {
        'tool': 'tools/wp-agent/selected_template_filter.py',
        'passed': not fails,
        'fail_count': len(fails),
        'note_count': len(findings) - len(fails),
        'sections': page.ids(),
        'words': f.words(page.text()),
        'findings': [x.to_dict() for x in findings],
    }
    return article, report


def write_zip(out_dir: Path, page: f.Page, article: dict, report: str,
              embed: bool = False) -> Path:
    """Write one article per ZIP.

    `embed=True` writes a single `article.json` that carries the body in
    `content_html` (the theme importer reads it, see county-import.php:183).
    Owner report 2026-12-12: the dashboard add-on lists EVERY file inside the
    archive, so `content.html` and `filter-report.md` showed up as two extra
    "new draft" rows — the single-file form removes that ambiguity.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f'{page.slug}.zip'
    tmp = out_dir / f'{page.slug}.zip.part'
    if embed:
        article = dict(article)
        article['content_html'] = page.html
    with zipfile.ZipFile(tmp, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('article.json', json.dumps(article, ensure_ascii=False, indent=1))
        if not embed:
            z.writestr('content.html', page.html)
            z.writestr('filter-report.md', report)
    tmp.replace(path)
    return path


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--html'); ap.add_argument('--meta'); ap.add_argument('--outbox')
    ap.add_argument('--live'); ap.add_argument('--slug')
    ap.add_argument('--corpus', help='export JSON for cross-page duplicate detection (default: --live)')
    ap.add_argument('--out', default=str(ROOT / 'tools' / 'wp-agent' / 'outbox' / 'zips'))
    ap.add_argument('--status', choices=('publish', 'draft'), default=None, help='pre-selected status in article.json (dashboard choice wins)')
    ap.add_argument('--embed', action='store_true',
                    help='ZIP تك‌فايل: بدنه داخل article.json (content_html) تا افزونهٔ پیشخوان فایل اضافه نبیند')
    ap.add_argument('--force', action='store_true', help='write the ZIP even when the filter fails (filter.passed=false)')
    ap.add_argument('--no-modern-reason', default='')
    args = ap.parse_args(argv)

    live = f.load_live(Path(args.live)) if args.live else None
    corpus_src = f.load_live(Path(args.corpus)) if args.corpus else live
    corpus = f.build_corpus(corpus_src) if corpus_src else None
    slugs = f.county_slugs() | (set(live) if live else set())
    slugs = slugs or None
    out_dir = Path(args.out)

    pages: list[tuple[str, f.Page, str | None, str | None]] = []
    if args.outbox:
        for html in sorted(Path(args.outbox).glob('*.html')):
            meta = html.with_suffix('.meta.json')
            page = f.page_from_files(html, meta if meta.exists() else None)
            pages.append((html.name, page, None, None))
    elif args.html:
        page = f.page_from_files(Path(args.html), Path(args.meta) if args.meta else None)
        pages.append((Path(args.html).name, page, None, None))
    elif args.live and args.slug:
        rec = live[args.slug]
        pages.append((args.slug, f.page_from_live(rec), rec.get('title'), rec.get('excerpt')))
    else:
        ap.error('one of --html/--outbox/--live+--slug is required')

    made = refused = 0
    for label, page, title, excerpt in pages:
        if title is None and not page.html_path:
            title = f'شهرستان {page.name}'
        findings = f.run(page, no_modern_reason=args.no_modern_reason, corpus=corpus, live_slugs=slugs)
        report = f.report_markdown(label, page, findings)
        article, _ = article_from_page(page, title, excerpt, args.status, findings, report)
        fails = [x for x in findings if x.level == 'FAIL']
        if fails and not args.force:
            refused += 1
            print(report)
            print(f'--> ZIP ساخته نشد: «{page.slug}» {f.fa(len(fails))} خطا دارد؛ اول اصلاح کن.')
            continue
        path = write_zip(out_dir, page, article, report, embed=args.embed)
        made += 1
        print(f'{path} · اسلاگ {page.slug} · فیلتر: {"PASS" if not fails else "FAIL (force)"} · {f.fa(article["filter"]["words"])} واژه')
    print(f'\nZIP ساخته‌شده: {f.fa(made)} · برگردانده‌شده: {f.fa(refused)}')
    return 1 if (refused or not made) else 0


if __name__ == '__main__':
    raise SystemExit(main())

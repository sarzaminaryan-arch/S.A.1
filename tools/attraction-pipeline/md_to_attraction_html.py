#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
md_to_attraction_html.py — تبدیل «نمونهٔ مرجع انزلی» به HTML خانهٔ قالب (بلوک‌های گوتنبرگ).

خروجی در سبک مقالات منتشرشدهٔ تهران است:
  <!-- sa:att:* --> نشانگرهای بخش (تفسیرهای بی‌ضرر)
  <!-- wp:heading --><h2 class="wp-block-heading">…</h2><!-- /wp:heading -->
  <!-- wp:paragraph --><p>…</p><!-- /wp:paragraph -->
  <!-- wp:list --><ul class="wp-block-list"><!-- wp:list-item --><li>…</li><!-- /wp:list-item --></ul><!-- /wp:list -->
  بخش «پرسش‌های پرتکرار» با همان مارک‌آپِ آکاردئون sa-faq-accordions مقالات منتشرشده
  (دقیقاً همانی که از sa_faq متا ساخته می‌شود — همگامی متن و اسکیما).

استفاده:
  python3 md_to_attraction_html.py article.md [--out outbox/body.html] [--faq-json '[{"q":"…","a":"…"}]']
"""
import argparse
import html
import json
import re
import sys

H2_MARKERS = {
    'چکیدهٔ پاسخ سریع': 'lead',
    'چرا تالاب': 'why',
    'پهنه‌های تالاب': 'areas',
    'بهترین زمان بازدید': 'season',
    'چه می‌بینیم': 'things',
    'نکات ایمنی': 'safety',
    'لباس مناسب': 'essentials',
    'فرهنگ بومی': 'culture',
    'برنامهٔ پیشنهادی': 'itinerary',
    'جاذبه‌های نزدیک': 'nearby',
    'شناسنامهٔ سریع': 'id',
    'پرنده‌نگری': 'birding',
    'اکوسیستم': 'ecosystem',
    'امکانات، کمبودها': 'field-notes',
    'جمع‌بندی': 'summary',
    'یک نکتهٔ آخر': 'planner',
    'منابع و مراجع': 'sources',
}

def inline(text: str) -> str:
    """**پررنگ** و [پیوند](نشانی) — با escape کامل متن."""
    parts = []
    i = 0
    tokens = re.split(r'(\*\*[^*]+\*\*|\[[^\]]+\]\([^)\s]+\))', text)
    for tok in tokens:
        if not tok:
            continue
        m = re.match(r'^\*\*([^*]+)\*\*$', tok)
        if m:
            parts.append('<strong>' + html.escape(m.group(1)) + '</strong>')
            continue
        m = re.match(r'^\[([^\]]+)\]\(([^)\s]+)\)$', tok)
        if m:
            href = m.group(2)
            parts.append(f'<a href="{html.escape(href, quote=True)}">{html.escape(m.group(1))}</a>')
            continue
        parts.append(html.escape(tok))
    return ''.join(parts)


def paragraph(text: str) -> str:
    return f'<!-- wp:paragraph --><p>{inline(text.strip())}</p><!-- /wp:paragraph -->\n\n'


def heading(text: str) -> str:
    return f'<!-- wp:heading --><h2 class="wp-block-heading">{inline(text.strip())}</h2><!-- /wp:heading -->\n\n'


def list_block(items):
    lis = ''.join(f'<!-- wp:list-item --><li>{inline(i)}</li><!-- /wp:list-item -->' for i in items)
    return f'<!-- wp:list --><ul class="wp-block-list">{lis}</ul><!-- /wp:list -->\n\n'


def faq_accordion(faq):
    rows = []
    for i, row in enumerate(faq):
        q = html.escape(str(row.get('q', '')).strip())
        a = html.escape(str(row.get('a', '')).strip())
        open_attr = ' open' if i == 0 else ''
        rows.append(
            f'<details class="sa-faq-item group bg-canvas rounded-2xl border border-line p-4"{open_attr}>'
            f'<summary class="sa-faq-item__summary cursor-pointer list-none flex items-center justify-between gap-3 text-sm font-bold text-ink">'
            f'<span>{q}</span><span class="sa-faq-item__icon" aria-hidden="true">▾</span></summary>'
            f'<p class="sa-faq-item__body text-xs sm:text-sm text-slate-600">{a}</p></details>'
        )
    return (
        '<!-- wp:html -->\n'
        '<div class="sa-faq-accordions sa-autolink-off space-y-3">\n'
        + '\n'.join(rows)
        + '\n</div>\n<!-- /wp:html -->\n\n'
    )


def marker_for(title: str):
    for key, marker in H2_MARKERS.items():
        if title.startswith(key) or key in title:
            return marker
    return None


def convert(md_text: str, faq=None) -> str:
    # حذف frontmatter
    if md_text.startswith('---\n'):
        end = md_text.find('\n---\n', 4)
        md_text = md_text[end + 5:] if end != -1 else md_text
    lines = md_text.splitlines()
    out = []
    current_list = []
    current_marker = None
    section_open = False

    def flush_list():
        nonlocal current_list
        if current_list:
            out.append(list_block(current_list))
            current_list = []

    def close_section():
        nonlocal section_open
        if section_open:
            out.append('<!-- /sa:att:%s -->\n\n' % current_marker)
            section_open = False

    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            flush_list()
            continue
        if line.startswith('# '):  # H1 جابه template
            continue
        m = re.match(r'^##\s+(.*)$', line)
        if m:
            flush_list()
            close_section()
            title = m.group(1).strip()
            marker = marker_for(title) or 'section'
            current_marker = marker
            out.append(f'<!-- sa:att:{marker} -->\n\n')
            section_open = True
            out.append(heading(title))
            continue
        m = re.match(r'^###\s+(.*)$', line)
        if m:
            flush_list()
            out.append(f'<!-- wp:heading --><h3 class="wp-block-heading">{inline(m.group(1).strip())}</h3><!-- /wp:heading -->\n\n')
            continue
        m = re.match(r'^\s*[-*]\s+(.*)$', line)
        if m:
            current_list.append(m.group(1).strip())
            continue
        flush_list()
        out.append(paragraph(line))
    flush_list()
    close_section()
    body = ''.join(out)
    # بلوک FAQ آکاردئونی پایانی (دقیقاً هم‌شکل sa_faq)
    if faq:
        body += '<!-- sa:att:faq -->\n\n'
        body += heading('پرسش‌های پرتکرار بازدید')
        body += faq_accordion(faq)
        body += '<!-- /sa:att:faq -->\n\n'
    return body


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('article')
    ap.add_argument('--out', default=None)
    ap.add_argument('--faq-json', default=None, help='لیست [{"q","a"}] — اگر ندهی از frontmatter همان مقاله خوانده می‌شود')
    args = ap.parse_args(argv)
    raw = open(args.article, encoding='utf-8').read()
    faq = None
    if args.faq_json:
        faq = json.loads(args.faq_json)
    else:
        try:
            import yaml
            m = re.match(r'^---\n(.*?)\n---\n', raw, re.S)
            fm = yaml.safe_load(m.group(1)) if m else {}
            faq = fm.get('sa_faq')
        except Exception:
            faq = None
    html_out = convert(raw, faq)
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as fh:
            fh.write(html_out)
        print('written:', args.out)
    else:
        print(html_out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

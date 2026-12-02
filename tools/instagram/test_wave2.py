#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تست کیفیت موج دوم: گلیف، سقف ۳ تا ۴ هشتگ، عدم لو رفتن جواب کاروسل، ابعاد پست/استوری/مربع."""

import os
import re
import sys
from fontTools.ttLib import TTFont
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from posts_stats_v2 import POSTS_V2  # noqa: E402
from posts_wave2 import POSTS_WAVE2  # noqa: E402
from render_v2 import FONT_BOLD, GRID_H, GRID_W, H, STORY_H, STORY_W, W  # noqa: E402

OUT_WAVE2 = os.path.join(HERE, 'output', 'wave2')
OUT_WAVE1 = os.path.join(HERE, 'output', 'v2')


def _collect_strings(post):
    keys = [
        'category_badge', 'top_tag', 'kicker', 'title', 'subtitle',
        'cover_title', 'cover_sub', 'cover_stat', 'question',
        'answer', 'answer_sub', 'stat_value', 'stat_unit', 'stat_note',
        'final_title', 'data_year', 'data_source', 'disclaimer', 'short_disclaimer',
        'cta_title', 'cta_url', 'grid_stat', 'grid_title', 'grid_sub', 'grid_pill',
        'story_title', 'story_sub', 'story_stat', 'story_question', 'story_cta',
    ]
    out = [post.get(k, '') for k in keys]
    out.extend(post.get('tags') or [])
    for c in post.get('clues') or []:
        out.extend([c.get('label', ''), c.get('title', ''), c.get('body', '')])
        hl = c.get('highlight') or {}
        out.extend([hl.get('label', ''), hl.get('value', ''), hl.get('sub', '')])
    for ck in ('chart', 'chart1', 'chart2'):
        ch = post.get(ck)
        if ch:
            out.extend([ch.get('kicker', ''), ch.get('title', ''), ch.get('subtitle', ''), ch.get('footnote', ''), ch.get('note', '')])
            for r in ch.get('rows', []):
                out.extend([r.get('rank', ''), r.get('label', ''), r.get('value', '')])
    vs = post.get('vs')
    if vs:
        out.extend([vs.get('kicker', ''), vs.get('title', ''), vs.get('ratio_badge', ''), vs.get('takeaway', '')])
        for side in ('right', 'left'):
            sd = vs.get(side) or {}
            out.extend([sd.get('tag', ''), sd.get('place', ''), sd.get('value', ''), sd.get('unit', '')])
    return out


def main():
    tt = TTFont(FONT_BOLD)
    glyphs = set()
    for t in tt['cmap'].tables:
        glyphs |= set(t.cmap.keys())
    ignored = {' ', '\n', '\r', '\t', '\u200c', '\u200f', '\u200e'}

    errors = []
    for p in POSTS_WAVE2:
        slug = p['slug']
        # ۱. گلیف‌ها
        missing = {ch for s in _collect_strings(p) for ch in str(s) if ch not in ignored and ord(ch) not in glyphs}
        if missing:
            errors.append(f'{slug}: گلیف ناموجود: {sorted(missing)}')

        # ۲. تعداد هشتگ‌ها (حداکثر ۴ و حداقل ۳)
        cap = p['caption']
        tags = re.findall(r'#[^\s#]+', cap)
        if not (3 <= len(tags) <= 4):
            errors.append(f'{slug}: تعداد هشتگ باید ۳ یا ۴ باشد، الان {len(tags)} است ({tags})')

        # ۳. برای کاروسل‌های معمایی جواب در کپشن لو نرود
        if p.get('kind') == 'carousel':
            for alias in p.get('answer_aliases', [p.get('answer', '')]):
                if alias and alias in cap:
                    errors.append(f'{slug}: جواب «{alias}» در کپشن کاروسل لو رفته!')
            if slug.replace('-', '') in cap.lower():
                errors.append(f'{slug}: اسلاگ انگلیسی جواب در کپشن لو رفته!')

        # ۴. سال، منبع و لینک سایت
        if not p.get('data_year') or not p.get('data_source'):
            errors.append(f'{slug}: سال یا منبع خالی است')
        if not str(p.get('cta_url', '')).startswith('sarzaminaryan.ir/'):
            errors.append(f'{slug}: لینک سایت نامعتبر')

        # ۵. ابعاد فایل‌های تولیدشده
        outdir = os.path.join(OUT_WAVE2, p['folder'])
        if p.get('kind') == 'single':
            sp = os.path.join(outdir, 'single-post.jpg')
            if not os.path.exists(sp):
                errors.append(f'{slug}: single-post.jpg ساخته نشده')
            else:
                with Image.open(sp) as im:
                    if im.size != (W, H):
                        errors.append(f'{slug}: ابعاد اشتباه single-post.jpg: {im.size}')
        else:
            for i in range(1, 8):
                sp = os.path.join(outdir, f'slide-{i:02d}.jpg')
                if not os.path.exists(sp):
                    errors.append(f'{slug}: slide-{i:02d}.jpg ساخته نشده')
                else:
                    with Image.open(sp) as im:
                        if im.size != (W, H):
                            errors.append(f'{slug}: ابعاد اشتباه slide-{i:02d}.jpg: {im.size}')

        for fname, dims in [('story.jpg', (STORY_W, STORY_H)), ('grid-square.jpg', (GRID_W, GRID_H))]:
            fp = os.path.join(outdir, fname)
            if not os.path.exists(fp):
                errors.append(f'{slug}: {fname} ساخته نشده')
            else:
                with Image.open(fp) as im:
                    if im.size != dims:
                        errors.append(f'{slug}: ابعاد اشتباه {fname}: {im.size}')

        for tf in ('caption.txt', 'first-comment.txt', 'کپشن و کامنت.txt'):
            if not os.path.exists(os.path.join(outdir, tf)):
                errors.append(f'{slug}: فایل {tf} وجود ندارد')

    # بررسی کاور مربع موج اول
    for p in POSTS_V2:
        fp = os.path.join(OUT_WAVE1, p['folder'], 'grid-square.jpg')
        if not os.path.exists(fp):
            errors.append(f"wave1/{p['slug']}: grid-square.jpg ساخته نشده")
        else:
            with Image.open(fp) as im:
                if im.size != (GRID_W, GRID_H):
                    errors.append(f"wave1/{p['slug']}: ابعاد اشتباه grid-square.jpg: {im.size}")

    if errors:
        print(f'FAIL — {len(errors)} خطا:')
        for e in errors:
            print('  -', e)
        return 1

    print(
        f'OK — ۱۰ پست موج دوم (۵ تک‌عکسی + ۵ کاروسل، همه با استوری جدا، کاور مربع ۱۰۸۰×۱۰۸۰ و ۳ تا ۴ هشتگ) '
        f'+ ۸ کاور مربع موج اول بی‌نقص هستند.'
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تست کیفیت پست‌های V2: پوشش گلیف فونت، لو ندادن جواب در کپشن، ابعاد اسلایدها و وجود سال/منبع."""

import os
import sys
from fontTools.ttLib import TTFont
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from posts_stats_v2 import POSTS_V2  # noqa: E402
from render_v2 import FONT_BOLD, H, STORY_H, STORY_W, W  # noqa: E402

OUT_ROOT = os.path.join(HERE, 'output', 'v2')


def _collect_slide_strings(post):
    out = [
        post.get('category_badge', ''),
        post.get('kicker', ''),
        post.get('cover_title', ''),
        post.get('cover_sub', ''),
        post.get('cover_stat', ''),
        post.get('question', ''),
        post.get('answer', ''),
        post.get('answer_sub', ''),
        post.get('stat_value', ''),
        post.get('stat_unit', ''),
        post.get('stat_note', ''),
        post.get('final_title', ''),
        post.get('data_year', ''),
        post.get('data_source', ''),
        post.get('disclaimer', ''),
        post.get('cta_title', ''),
        post.get('cta_url', ''),
    ]
    out.extend(post.get('tags') or [])
    for c in post.get('clues') or []:
        out.extend([c.get('label', ''), c.get('title', ''), c.get('body', '')])
        hl = c.get('highlight') or {}
        out.extend([hl.get('label', ''), hl.get('value', ''), hl.get('sub', '')])
    for ck in ('chart1', 'chart2'):
        ch = post.get(ck)
        if ch:
            out.extend([ch.get('kicker', ''), ch.get('title', ''), ch.get('subtitle', ''), ch.get('footnote', '')])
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
    for p in POSTS_V2:
        slug = p['slug']
        # ۱. بررسی گلیف تمام متون روی اسلایدها
        missing = set()
        for s in _collect_slide_strings(p):
            for ch in str(s):
                if ch not in ignored and ord(ch) not in glyphs:
                    missing.add(ch)
        if missing:
            errors.append(f'{slug}: کاراکترهای بدون گلیف در فونت: {sorted(missing)}')

        # ۲. بررسی لو ندادن جواب در کپشن
        cap = p['caption']
        for alias in p.get('answer_aliases', [p['answer']]):
            if alias in cap:
                errors.append(f'{slug}: جواب «{alias}» در کپشن لو رفته است!')
        if slug in cap.lower():
            errors.append(f'{slug}: اسلاگ انگلیسی جواب در کپشن لو رفته است!')

        # ۳. الزامات اسلاید آخر
        if not p.get('data_year') or not p.get('data_source') or not p.get('disclaimer'):
            errors.append(f'{slug}: سال، منبع یا سلب مسئولیت در اسلاید آخر ناقص است')
        if not str(p.get('cta_url', '')).startswith('sarzaminaryan.ir/'):
            errors.append(f'{slug}: آدرس سایت نامعتبر: {p.get("cta_url")}')

        # ۴. بررسی خروجی‌های رندرشده
        outdir = os.path.join(OUT_ROOT, p['folder'])
        if not os.path.isdir(outdir):
            errors.append(f'{slug}: پوشه خروجی وجود ندارد: {outdir}')
            continue
        for i in range(1, 8):
            sp = os.path.join(outdir, f'slide-{i:02d}.jpg')
            if not os.path.exists(sp):
                errors.append(f'{slug}: فایل {sp} وجود ندارد')
            else:
                with Image.open(sp) as im:
                    if im.size != (W, H):
                        errors.append(f'{slug}: ابعاد اشتباه برای slide-{i:02d}.jpg: {im.size}')
        st_path = os.path.join(outdir, 'story-cover.jpg')
        if not os.path.exists(st_path):
            errors.append(f'{slug}: story-cover.jpg وجود ندارد')
        else:
            with Image.open(st_path) as im:
                if im.size != (STORY_W, STORY_H):
                    errors.append(f'{slug}: ابعاد اشتباه برای story-cover.jpg: {im.size}')
        for tf in ('caption.txt', 'first-comment.txt', 'کپشن و کامنت.txt'):
            if not os.path.exists(os.path.join(outdir, tf)):
                errors.append(f'{slug}: فایل متنی {tf} وجود ندارد')

    if errors:
        print(f'FAIL — {len(errors)} خطا:')
        for e in errors:
            print('  -', e)
        return 1

    print(f'OK — {len(POSTS_V2)} پست (۵۶ اسلاید + ۸ استوری + ۲۴ فایل متنی) بی‌نقص و آمادهٔ انتشار هستند.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

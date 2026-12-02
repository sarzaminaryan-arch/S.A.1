#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ساخت خروجی آمادهٔ انتشار برای ۱۰ پست موج دوم (۵ تک‌عکسی + ۵ کاروسل) + کاور مربع برای موج اول.

اجرا:
  .venv/bin/python tools/instagram/build_wave2.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from posts_stats_v2 import POSTS_V2  # noqa: E402
from posts_wave2 import POSTS_WAVE2  # noqa: E402
from render_v2 import render_post_bundle, render_square_grid  # noqa: E402

OUT_WAVE2 = os.path.join(HERE, 'output', 'wave2')
OUT_WAVE1 = os.path.join(HERE, 'output', 'v2')


def write_texts(post, outdir):
    cap = post['caption'].strip() + '\n'
    fc = post['first_comment'].strip() + '\n'
    kind_fa = 'تک‌عکسی (۱۰۸۰×۱۳۵۰)' if post.get('kind') == 'single' else 'کاروسل ۷ اسلایدی (۱۰۸۰×۱۳۵۰)'
    with open(os.path.join(outdir, 'caption.txt'), 'w', encoding='utf-8') as fh:
        fh.write(cap)
    with open(os.path.join(outdir, 'first-comment.txt'), 'w', encoding='utf-8') as fh:
        fh.write(fc)
    combined = (
        f"پست: {post['folder']}\n"
        f"فرمت: {kind_fa} + استوری (story.jpg) + کاور مربع فرم صفحه (grid-square.jpg)\n"
        f"سال و دوره آمار: {post['data_year']}\n"
        f"منبع: {post['data_source']}\n"
        f"لینک سایت: https://{post['cta_url']}\n\n"
        "══════════════════════════════════════\n"
        "کپشن استاندارد (حداکثر ۳ تا ۴ هشتگ)\n"
        "══════════════════════════════════════\n\n"
        f"{cap}\n"
        "══════════════════════════════════════\n"
        "کامنت اول (بلافاصله پس از انتشار پست)\n"
        "══════════════════════════════════════\n\n"
        f"{fc}"
    )
    with open(os.path.join(outdir, 'کپشن و کامنت.txt'), 'w', encoding='utf-8') as fh:
        fh.write(combined)


def main():
    os.makedirs(OUT_WAVE2, exist_ok=True)
    for post in POSTS_WAVE2:
        outdir = os.path.join(OUT_WAVE2, post['folder'])
        n = render_post_bundle(post, outdir, bg_path=post.get('bg'))
        write_texts(post, outdir)
        # حذف story-cover.jpg اضافی در کاروسل‌های موج دوم تا نام‌گذاری یکدست (story.jpg) باشد
        dup_story = os.path.join(outdir, 'story-cover.jpg')
        if os.path.exists(dup_story):
            os.remove(dup_story)
        kind = 'SINGLE  ' if post.get('kind') == 'single' else f'CAR({n}) '
        print(f"BUILT {kind} {post['slug']:13s} + story + grid-square | {post['folder']}")

    # ساخت تصویر مربع فرم صفحه (grid-square.jpg) برای ۸ پست موج اول نیز
    for post in POSTS_V2:
        outdir = os.path.join(OUT_WAVE1, post['folder'])
        os.makedirs(outdir, exist_ok=True)
        render_square_grid(post, post.get('bg'), os.path.join(outdir, 'grid-square.jpg'))
        print(f"GRID-SQ wave1 {post['slug']:13s} -> grid-square.jpg")


if __name__ == '__main__':
    main()

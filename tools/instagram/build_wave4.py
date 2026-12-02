#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ساخت خروجی آمادهٔ انتشار برای ۷ پست موج چهارم (تکمیل پوشش ۱۰۰٪ ۳۱ استان ایران).

استفاده از رندر شیشه‌ای واقعی (True Liquid Glassmorphism) در `render_v2.py`.

اجرا:
  .venv/bin/python tools/instagram/build_wave4.py
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from posts_wave4 import POSTS_WAVE4  # noqa: E402
from render_v2 import render_post_bundle  # noqa: E402

OUT_WAVE4 = os.path.join(HERE, 'output', 'wave4')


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
    os.makedirs(OUT_WAVE4, exist_ok=True)
    manifest = []
    for post in POSTS_WAVE4:
        outdir = os.path.join(OUT_WAVE4, post['folder'])
        n = render_post_bundle(post, outdir, bg_path=post.get('bg'))
        write_texts(post, outdir)
        dup_story = os.path.join(outdir, 'story-cover.jpg')
        if os.path.exists(dup_story):
            os.remove(dup_story)
        kind = 'SINGLE  ' if post.get('kind') == 'single' else f'CAR({n}) '
        print(f"BUILT {kind} {post['slug']:13s} + story + grid-square | {post['folder']}")
        manifest.append(dict(
            slug=post['slug'],
            kind=post['kind'],
            folder=post['folder'],
            cta_url=post['cta_url'],
        ))

    with open(os.path.join(OUT_WAVE4, 'manifest.json'), 'w', encoding='utf-8') as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
    print(f"\nDONE -> {len(manifest)} Wave 4 bundles in {OUT_WAVE4}")


if __name__ == '__main__':
    main()

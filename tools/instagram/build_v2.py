#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ساخت خروجی آمادهٔ انتشار برای ۸ پست جدید کاروسل (نسخه V2).

اجرا:
  .venv/bin/python tools/instagram/build_v2.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from posts_stats_v2 import POSTS_V2  # noqa: E402
from render_v2 import render_carousel  # noqa: E402

OUT_ROOT = os.path.join(HERE, 'output', 'v2')


def write_texts(post, outdir):
    cap = post['caption'].strip() + '\n'
    fc = post['first_comment'].strip() + '\n'
    with open(os.path.join(outdir, 'caption.txt'), 'w', encoding='utf-8') as fh:
        fh.write(cap)
    with open(os.path.join(outdir, 'first-comment.txt'), 'w', encoding='utf-8') as fh:
        fh.write(fc)
    combined = (
        f"پست: {post['folder']}\n"
        f"سال و دوره آمار: {post['data_year']}\n"
        f"منبع: {post['data_source']}\n"
        f"لینک سایت: https://{post['cta_url']}\n\n"
        "══════════════════════════════════════\n"
        "کپشن (برای کپی در اینستاگرام)\n"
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
    os.makedirs(OUT_ROOT, exist_ok=True)
    for post in POSTS_V2:
        outdir = os.path.join(OUT_ROOT, post['folder'])
        n = render_carousel(post, outdir, bg_path=post.get('bg'))
        write_texts(post, outdir)
        print(f"BUILT {post['slug']:12s} -> {n} slides + story + texts | {post['folder']}")


if __name__ == '__main__':
    main()

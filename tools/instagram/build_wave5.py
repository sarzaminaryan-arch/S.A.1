#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ساخت کامل موج ۵ — امنیت، تصادفات جاده‌ای، ترافیک شهری و بلایای طبیعی.

استفاده:
    .venv/bin/python tools/instagram/build_wave5.py            # همهٔ ۱۰ پست
    .venv/bin/python tools/instagram/build_wave5.py s03 s07    # فقط چند اسلاگ

خروجی برای هر پست در tools/instagram/output/wave5_light/<پوشه>:
    post.jpg   — تصویر پست اینستاگرام ۱۰۸۰×۱۳۵۰
    story.jpg  — تصویر استوری ۱۰۸۰×۱۹۲۰
    کپشن.txt   — کپشن آمادهٔ انتشار + کامنت اول + یادداشت منبع داخلی
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bank_wave5_security import POSTS_W5
from render_wave5_light import render_post_bundle

OUT_ROOT = 'tools/instagram/output/wave5_light'


def main(argv):
    wanted = {a.strip() for a in argv if a.strip()}
    posts = [p for p in POSTS_W5 if not wanted or p['slug'] in wanted]
    if not posts:
        print('هیچ اسلاگ شناخته‌شده‌ای پیدا نشد:', ', '.join(sorted(wanted)))
        return 1

    for i, post in enumerate(posts):
        res = render_post_bundle(post, OUT_ROOT, variant=POSTS_W5.index(post))
        size_kb = os.path.getsize(res['post']) // 1024
        print(f"✓ {post['folder']}  ({size_kb} KB)  →  {res['post']}")
    print(f'\n{len(posts)} پست کامل ساخته شد: post.jpg + story.jpg + کپشن.txt')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))

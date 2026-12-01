#!/usr/bin/env python3
"""نگهبان کیفیت اسلایدها: هر نویسهٔ متن اسلاید باید در قلم مربوطه گلیف داشته باشد.

اجرا: python3 tools/instagram/test_slides.py
اگر نویسه‌ای گلیف نداشته باشد، روی تصویر مربع خالی (توفو) می‌افتد — همان باگ رایج.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fontTools.ttLib import TTFont  # noqa: E402

import posts_data  # noqa: E402
import render_posts  # noqa: E402

SKIP_KEYS = {
    'caption',        # متن اینستاگرام است، روی تصویر نمی‌رود
    'first_comment',  # متن اینستاگرام است، روی تصویر نمی‌رود
    'records_offset', # عدد داخلی
    'records_exclude',
    'cta_url',      # لاتین است و با قلم Bold رسم می‌شود
    'style',        # مقدار داخلی navy/cream
    'folder',       # نام پوشه
    'kicker',       # «حدس بزن این کدام شهر است؟» — قلم Bold
}


def coverage(path):
    f = TTFont(path)
    chars = set()
    for table in f['cmap'].tables:
        chars |= set(table.cmap.keys())
    return chars


def slide_strings(post):
    for key, value in post.items():
        if key in SKIP_KEYS:
            continue
        if isinstance(value, str):
            yield f'{key}', value
        elif isinstance(value, dict):
            for k, v in value.items():
                yield f'{key}.{k}', str(v)
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    for k, v in item.items():
                        yield f'{key}.{k}', str(v)


def main():
    bold = coverage(render_posts.FONT_BOLD)
    body = coverage(render_posts.FONT_BODY)
    problems = []
    for index, post in enumerate(posts_data.POSTS, 1):
        for where, text in slide_strings(post):
            for ch in text:
                if ch.isspace():
                    continue
                if ord(ch) not in bold:
                    problems.append((post['folder'], where, ch, hex(ord(ch)), 'Bold'))
                if ord(ch) not in body:
                    problems.append((post['folder'], where, ch, hex(ord(ch)), 'Yekan'))
    # آدرس و شمارهٔ اسلاید روی تصویر لاتین‌اند
    for ch in 'sarzaminaryan.ir':
        if ord(ch) not in bold:
            problems.append(('footer', 'sarzaminaryan.ir', ch, hex(ord(ch)), 'Bold'))
    for ch in '0123456789 /':
        if ord(ch) not in bold:
            problems.append(('counter', 'idx / total', ch, hex(ord(ch)), 'Bold'))

    # اندازهٔ خروجی‌ها هم باید استاندارد باشد
    from PIL import Image
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output')
    if os.path.isdir(base):
        for name in sorted(os.listdir(base)):
            folder = os.path.join(base, name)
            if not os.path.isdir(folder):
                continue
            for slide in range(1, 8):
                path = os.path.join(folder, f'slide-{slide:02d}.jpg')
                if os.path.exists(path) and Image.open(path).size != (1080, 1350):
                    problems.append((name, f'slide-{slide:02d}', 'اندازه', Image.open(path).size, 'باید ۱۰۸۰×۱۳۵۰ باشد'))
            story = os.path.join(folder, 'story-cover.jpg')
            if os.path.exists(story) and Image.open(story).size != (1080, 1920):
                problems.append((name, 'story-cover', 'اندازه', Image.open(story).size, 'باید ۱۰۸۰×۱۹۲۰ باشد'))

    # پاسخ نباید در کپشن باشد؛ فقط در اسلاید پنجم و کامنت اول
    import captions
    for post in posts_data.POSTS:
        text = captions.caption(post)
        answer = post['answer']
        names = {answer} | {w for w in answer.split() if len(w) > 2}
        names |= {str(x) for x in post.get('answer_aliases') or []}
        for name in names:
            if name and name in text:
                problems.append((post['folder'], 'caption', name, '—', 'پاسخ در کپشن لو رفته'))
        if not post.get('first_comment'):
            problems.append((post['folder'], 'first_comment', '—', '—', 'کامنت اول خالی است'))

    if problems:
        print(f'FAIL — {len(problems)} نویسهٔ بدون گلیف:')
        for row in problems:
            print('  ', ' | '.join(str(x) for x in row))
        return 1
    print(f"OK — {len(posts_data.POSTS)} پست: گلیف‌ها کامل، کپشن‌ها بی‌پاسخ، کامنت اول موجود.")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
"""ساخت کامل بستهٔ اینستاگرام: ۶ پست × ۷ اسلاید + استوری + فایل کپشن.

اجرا:  python3 tools/instagram/build.py
خروجی: tools/instagram/output/<نام پست>/
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
os.chdir(REPO)

import posts_data  # noqa: E402
import render_posts  # noqa: E402
import render_story  # noqa: E402


def main():
    for post in posts_data.POSTS:
        out = os.path.join('tools/instagram/output', post['folder'])
        count = render_posts.render_post(post, out)
        with open(os.path.join(out, 'caption.txt'), 'w', encoding='utf-8') as handle:
            handle.write(post['caption'].rstrip() + '\n')
        render_story.make_story(post, os.path.join(out, 'story-cover.jpg'))
        print(f"{post['folder']}: {count} اسلاید + استوری + کپشن")
    print('آماده است.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

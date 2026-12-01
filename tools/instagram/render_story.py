#!/usr/bin/env python3
"""کاور استوری ۱۰۸۰×۱۹۲۰ — همان زبان بصری کاروسل: گرید محو، بولد، کلمات کلیدی نارنجی، لوگو."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_posts as R
from posts_data import POSTS
from PIL import Image, ImageDraw

W, H = 1080, 1920
SAFE_TOP = 300


def make_story(post, out_path):
    dark = post.get('style', 'navy') != 'cream'
    base = R.NAVY if dark else R.CREAM
    img = R.grid_bg(base, seed=99, dark=dark, size=(W, H))
    d = ImageDraw.Draw(img)
    fg = R.WHITE if dark else R.NAVY
    sub = R.SUB_DARK if dark else R.SUB_LIGHT

    # کیکر نارنجی
    d.text((W - 64, SAFE_TOP), R.fa(post['kicker']), font=R.font(38), fill=R.ORANGE, anchor='ra')
    d.rectangle([W - 232, SAFE_TOP + 62, W - 64, SAFE_TOP + 69], fill=R.ORANGE)

    y = SAFE_TOP + 170
    y = R.draw_paragraph(d, W - 64, y, post['cover_title'], fg, start=98, min_size=58,
                         spacing=20, max_lines=4, dark=dark)
    y += 30
    y = R.draw_paragraph(d, W - 64, y, post['cover_sub'], sub, start=48, min_size=32,
                         spacing=16, max_lines=3, dark=dark)

    # باکس سؤال
    y += 80
    d.rounded_rectangle([64, y, W - 64, y + 210], radius=34, fill=R.ORANGE if dark else R.NAVY)
    d.text((W - 108, y + 44), R.fa('سؤال امروز'), font=R.font(42), fill=R.WHITE, anchor='ra')
    d.text((W - 108, y + 112), R.fa(post['question']), font=R.font(56), fill=R.WHITE, anchor='ra')

    # دعوت به سوایپ
    by = H - 500
    d.rounded_rectangle([W // 2 - 330, by, W // 2 + 330, by + 116], radius=58,
                        fill=R.ORANGE)
    d.text((W // 2, by + 30), R.fa('برای پاسخ استوری را بالا بزن'), font=R.font(40),
           fill=R.WHITE, anchor='ma')
    d.text((W // 2, by + 158), R.fa('حدس تو چیست؟ در کامنت بنویس'), font=R.font(42),
           fill=sub, anchor='ma')

    # لوگو پایین، وسط‌چین
    logo = Image.open(R.LOGO_LIGHT if dark else R.LOGO_DARK).convert('RGBA')
    width = 300
    logo = logo.resize((width, int(logo.height * width / logo.width)), Image.LANCZOS)
    img.paste(logo, ((W - logo.width) // 2, H - logo.height - 90), logo)
    img.save(out_path, quality=92)
    return out_path


if __name__ == '__main__':
    for p in POSTS:
        folder = os.path.join('tools/instagram/output', p['folder'])
        os.makedirs(folder, exist_ok=True)
        print(make_story(p, os.path.join(folder, 'story-cover.jpg')))

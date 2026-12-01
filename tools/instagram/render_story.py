#!/usr/bin/env python3
"""نسخهٔ استوری ۱۰۸۰×۱۹۲۰ برای هر پست — گرید سرمه‌ای، بدون متن‌های هم‌پوشان."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_posts as R
from posts_data import POSTS
from PIL import Image, ImageDraw

W, H = 1080, 1920
SAFE_TOP, SAFE_BOTTOM = 260, 1960


def make_story(post, out_path):
    navy = post.get('style', 'navy') != 'cream'
    R.W, R.H = W, H  # اندازهٔ استوری برای grid_bg
    base = R.NAVY if navy else R.CREAM
    img = R.grid_bg(base, seed=99, light=navy)
    d = ImageDraw.Draw(img)
    fg = R.WHITE if navy else R.NAVY
    sub = (200, 210, 225) if navy else R.GREY

    # کیکر
    d.text((W - 70, SAFE_TOP), R.fa(post['kicker']), font=R.font(38), fill=R.RED, anchor='ra')
    d.rectangle([W - 250, SAFE_TOP + 64, W - 70, SAFE_TOP + 72], fill=R.RED)

    # تیتر
    y = SAFE_TOP + 190
    y = R.draw_rtl(d, (W - 70, y), post['cover_title'], R.font(96), fg, max_chars=16)
    y += 40
    y = R.draw_rtl(d, (W - 70, y), post['cover_sub'], R.font(46, bold=False), sub, max_chars=30)

    # باکس سؤال
    y += 90
    box_h = 200
    d.rounded_rectangle([70, y, W - 70, y + box_h], radius=32, fill=R.RED if navy else R.NAVY)
    d.text((W - 112, y + 44), R.fa('سؤال امروز'), font=R.font(42), fill=R.WHITE, anchor='ra')
    d.text((W - 112, y + 108), R.fa(post['question']), font=R.font(54), fill=R.WHITE, anchor='ra')

    # دعوت به سوایپ — بالای نوار پایین
    y = H - 470
    d.rounded_rectangle([W // 2 - 320, y, W // 2 + 320, y + 112], radius=56, fill=R.RED)
    d.text((W // 2, y + 26), R.fa('برای پاسخ، استوری را بالا بزن'), font=R.font(40), fill=R.WHITE, anchor='ma')
    d.text((W // 2, y + 152), R.fa('حدس تو چیست؟ در کامنت بنویس'), font=R.font(44, bold=False), fill=sub, anchor='ma')

    # برند
    d.text((W // 2, H - 120), R.fa('سرزمین آریاییان'), font=R.font(40), fill=fg, anchor='ma')
    d.text((W // 2, H - 62), 'sarzaminaryan.ir', font=R.font(32), fill=sub, anchor='ma')
    img.save(out_path, quality=92)
    return out_path


if __name__ == '__main__':
    for p in POSTS:
        d = os.path.join('tools/instagram/output', p['folder'])
        os.makedirs(d, exist_ok=True)
        print(make_story(p, os.path.join(d, 'story-cover.jpg')))

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""موتور موج ۵ — اینفوگرافیک‌های «روشن» مینیمال با شیشهٔ براق و تیترهای بزرگ.

تفاوت‌های کلیدی با سری سه‌بعدی تیره (render_infographic_3d.py):
- پس‌زمینهٔ روشن (کاغذ استودیویی گرم) با هالهٔ رنگی بسیار لطیف، پرتوهای نور و بافت ریز
- شیشهٔ شیرِ روشن (Light Liquid Glass): محوشدگی پس‌زمینه + پردهٔ سفید گرادیانی +
  بازتاب سقفی، برق مورب، لبهٔ سفید دوگانه و سایهٔ رنگی نرم
- تیترهای بسیار بزرگ و بولد (تا ۹۶ پیکسل) با فاصلهٔ سطر فشرده برای ضربهٔ بصری
- اعداد قهرمان با انعکاس شیشه‌ای زیر عدد (بازتاب کف براق)
- متن‌های توضیحی کوتاه؛ جزئیات کامل در کپشن
- لوگوی تیرهٔ سرزمین آریان + کپسول sarzaminaryan.ir در پایین
- خروجی هر پست: post.jpg (۱۰۸۰×۱۳۵۰) + story.jpg (۱۰۸۰×۱۹۲۰) + کپشن.txt
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from render_infographic_3d import fa, font, text_size, to_fa  # noqa: E402  (بازاستفاده از موتور فارسی‌نویسی تأییدشده)

W, H = 1080, 1350
STORY_W, STORY_H = 1080, 1920

FONT_BOLD = 'wp-content/themes/sarzaminaryan-child/assets/fonts/og/Vazirmatn-Bold.ttf'
LOGO_DARK = 'wp-content/themes/sarzaminaryan-child/assets/img/logo-dark-1200.webp'

PAPER_TOP = (252, 251, 249)
INK = (22, 30, 48)
INK_SOFT = (86, 98, 118)
INK_FAINT = (132, 143, 160)
WHITE = (255, 255, 255)

# پالت‌های روشن: accent برای عدد و نوار، wash برای هالهٔ پس‌زمینه
PALETTES = {
    'crimson': dict(accent=(186, 48, 38), deep=(148, 32, 26), wash=(250, 224, 218), mid=(224, 120, 104)),
    'amber': dict(accent=(196, 106, 20), deep=(154, 78, 12), wash=(253, 236, 213), mid=(232, 168, 82)),
    'emerald': dict(accent=(12, 116, 98), deep=(8, 86, 72), wash=(222, 242, 234), mid=(86, 186, 160)),
    'cobalt': dict(accent=(32, 86, 186), deep=(22, 62, 142), wash=(224, 234, 250), mid=(104, 152, 226)),
    'teal': dict(accent=(10, 112, 128), deep=(6, 82, 96), wash=(219, 240, 244), mid=(88, 176, 190)),
    'violet': dict(accent=(88, 62, 168), deep=(64, 44, 130), wash=(234, 228, 248), mid=(148, 128, 216)),
    'steel': dict(accent=(44, 72, 110), deep=(28, 50, 82), wash=(228, 234, 242), mid=(122, 148, 180)),
}

_LOGO_CACHE = {}
_BG_CACHE = {}


# ==============================================================================
# کمکی‌های متن
# ==============================================================================

def layout_lines(draw, text, max_w, max_size=86, min_size=40, max_lines=3, step=2):
    """بزرگ‌ترین اندازهٔ قلمی که متن (با \\n اجباری) در عرض و تعداد سطر مجاز جا شود."""
    for sz in range(max_size, min_size - 1, -step):
        fnt = font(sz)
        lines = []
        ok = True
        for para in str(text).split('\n'):
            cur = ''
            for word in para.split():
                trial = (cur + ' ' + word).strip()
                if text_size(draw, trial, fnt)[0] <= max_w:
                    cur = trial
                else:
                    if cur:
                        lines.append(cur)
                    cur = word
            if cur:
                lines.append(cur)
        if len(lines) <= max_lines and all(text_size(draw, ln, fnt)[0] <= max_w for ln in lines):
            return fnt, lines, sz
    fnt = font(min_size)
    lines = []
    for para in str(text).split('\n'):
        cur = ''
        for word in para.split():
            trial = (cur + ' ' + word).strip()
            if text_size(draw, trial, fnt)[0] <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return fnt, lines[:max_lines], min_size


def ink(draw, xy, text, fnt, fill=INK, anchor='ra', shaped=False):
    s = text if shaped else fa(text)
    draw.text(xy, s, font=fnt, fill=fill, anchor=anchor)


def mix(c1, c2, t):
    """آمیختن دو رنگ: t=0 → c1، t=1 → c2 (برای ساختن ته‌رنگ‌های مات)."""
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def text_bottom(draw, text, fnt, xy, anchor='ma', shaped=False):
    s_ = text if shaped else fa(text)
    return draw.textbbox(xy, s_, font=fnt, anchor=anchor)[3]


def soft_underline(img, x1, x2, y, accent, width=5, alpha=190):
    """خط زیرِ نورانی مینیمال زیر عدد/تیتر (امضای بصری این سری)."""
    layer = Image.new('RGBA', (max(4, int(x2 - x1)), 26), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    w = max(4, int(x2 - x1))
    d.rounded_rectangle([0, 8, w, 8 + width], radius=width // 2,
                        fill=(accent[0], accent[1], accent[2], alpha))
    d.rounded_rectangle([w * 0.62, 10, w, 10 + width - 3], radius=3,
                        fill=(accent[0], accent[1], accent[2], 70))
    layer = layer.filter(ImageFilter.GaussianBlur(0.6))
    img.alpha_composite(layer, (int(x1), int(y)))


# ==============================================================================
# پس‌زمینهٔ روشن استودیویی
# ==============================================================================

def build_light_bg(palette, width=W, height=H, variant=0):
    """پس‌زمینهٔ کاغذی روشن با هالهٔ رنگی، پرتو نور و بافت ریز."""
    key = (palette, width, height, variant)
    if key in _BG_CACHE:
        return _BG_CACHE[key].copy()

    pal = PALETTES.get(palette, PALETTES['steel'])
    w0 = pal['wash']
    # ملایم‌سازی هاله: آمیختن با سفید تا کادر روشن و تمیز بماند
    wash = (int(w0[0] * 0.45 + 255 * 0.55), int(w0[1] * 0.45 + 255 * 0.55), int(w0[2] * 0.45 + 255 * 0.55))

    # ۱) گرادیان عمودی ملایم از سفید کاغذی به ته‌رنگ هاله
    base = Image.new('RGB', (width, height))
    bd = ImageDraw.Draw(base)
    step = max(1, height // 220)
    for y in range(0, height, step):
        t = y / max(1, height - 1)
        r = int(PAPER_TOP[0] + (wash[0] - PAPER_TOP[0]) * (0.18 + 0.62 * t))
        g = int(PAPER_TOP[1] + (wash[1] - PAPER_TOP[1]) * (0.18 + 0.62 * t))
        b = int(PAPER_TOP[2] + (wash[2] - PAPER_TOP[2]) * (0.18 + 0.62 * t))
        bd.rectangle([0, y, width, y + step], fill=(r, g, b))
    img = base.convert('RGBA')

    # ۲) دو هالهٔ نوری بزرگ (بالا-راست و پایین-چپ) برای عمق سه‌بعدی
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    acc = pal['accent']
    mid = pal['mid']
    gd.ellipse([width * (0.44 + 0.03 * variant), -height * 0.22,
                width * 1.24, height * 0.38], fill=(mid[0], mid[1], mid[2], 40))
    gd.ellipse([-width * 0.24, height * 0.58, width * 0.40, height * 1.18],
               fill=(acc[0], acc[1], acc[2], 20))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=max(60, width // 9)))
    img = Image.alpha_composite(img, glow)

    # ۳) پرتوهای مورب نور سافت‌باکس (بسیار محو، حس شیشهٔ براق)
    rays = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    for i, (x0, wdt, a) in enumerate([(-0.10, 0.16, 26), (0.16, 0.07, 18), (0.62, 0.13, 20)]):
        off = 0.06 * variant
        rd.polygon([
            (width * (x0 + off), 0),
            (width * (x0 + wdt + off), 0),
            (width * (x0 + wdt * 0.35 + off), height),
            (width * (x0 - wdt * 0.45 + off), height),
        ], fill=(255, 255, 255, a))
    rays = rays.filter(ImageFilter.GaussianBlur(radius=max(30, width // 26)))
    img = Image.alpha_composite(img, rays)

    # ۴) کف استودیویی: سایهٔ نرم افقی پایین کادر برای لنگر انداختن ترکیب
    floor = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    fd = ImageDraw.Draw(floor)
    fd.ellipse([-width * 0.25, height * 0.80, width * 1.25, height * 1.28],
               fill=(acc[0], acc[1], acc[2], 20))
    floor = floor.filter(ImageFilter.GaussianBlur(radius=max(50, width // 12)))
    img = Image.alpha_composite(img, floor)

    # ۵) بافت ریز کاغذ (نویز گاوسی کم‌دانه) برای جلوگیری از پخ‌شدگی گرادیان
    noise_small = Image.effect_noise((max(2, width // 3), max(2, height // 3)), 22).convert('L')
    noise = noise_small.resize((width, height), Image.BILINEAR)
    noise_rgba = Image.merge('RGBA', (noise, noise, noise, noise.point(lambda v: 12)))
    img = Image.alpha_composite(img, noise_rgba)

    _BG_CACHE[key] = img
    return img.copy()


# ==============================================================================
# شیشهٔ روشن براق (Light Liquid Glass)
# ==============================================================================

def glass_card(img, box, radius=34, pal=None, veil=132, blur=16, gloss=1.0,
               shadow=True, shadow_alpha=34, border_alpha=210, tint_bottom=None):
    """پنل شیشهٔ شیرِ روشن با بازتاب و لبهٔ دوگانه (بدون تاریکی)."""
    pal = pal or PALETTES['steel']
    x1, y1, x2, y2 = [int(v) for v in box]
    bw, bh = max(3, x2 - x1), max(3, y2 - y1)
    r = min(int(radius), bw // 2, bh // 2)
    accent = pal['accent']

    if shadow:
        pad = 46
        sh = Image.new('RGBA', (bw + pad * 2, bh + pad * 2), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.rounded_rectangle([pad + 2, pad + 16, pad + bw, pad + bh + 20], radius=r + 4,
                             fill=(accent[0], accent[1], accent[2], shadow_alpha))
        sd.rounded_rectangle([pad + 10, pad + 26, pad + bw - 10, pad + bh + 28], radius=r + 4,
                             fill=(40, 52, 72, max(6, shadow_alpha // 3)))
        sh = sh.filter(ImageFilter.GaussianBlur(26))
        img.alpha_composite(sh, (x1 - pad, y1 - pad))

    cx1, cy1 = max(0, x1), max(0, y1)
    cx2, cy2 = min(img.width, x2), min(img.height, y2)
    crop = img.crop((cx1, cy1, cx2, cy2)).convert('RGB')
    if crop.size != (bw, bh):
        full = Image.new('RGB', (bw, bh), (252, 251, 249))
        full.paste(crop, (cx1 - x1, cy1 - y1))
        crop = full

    frosted = crop.filter(ImageFilter.GaussianBlur(blur))
    frosted = ImageEnhance.Brightness(frosted).enhance(1.035)
    frosted = ImageEnhance.Color(frosted).enhance(0.90)
    panel = frosted.convert('RGBA')

    # پردهٔ سفید گرادیانی (بالا روشن‌تر، پایین شفاف‌تر با ته‌رنگ پالت)
    veil_layer = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veil_layer)
    tb = tint_bottom or pal['wash']
    step = max(2, bh // 60)
    for y in range(0, bh, step):
        t = y / max(1, bh - 1)
        a = int(veil * (1.0 - 0.22 * t))
        wmix = 0.0 if t < 0.55 else (t - 0.55) / 0.45 * 0.10
        rc = int(255 * (1 - wmix) + tb[0] * wmix)
        gc = int(255 * (1 - wmix) + tb[1] * wmix)
        bc = int(255 * (1 - wmix) + tb[2] * wmix)
        vd.rectangle([0, y, bw, min(bh, y + step)], fill=(rc, gc, bc, a))
    panel = Image.alpha_composite(panel, veil_layer)

    # بازتاب سقفی + برق مورب + بازتاب کف رنگی
    gl = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    band = max(18, int(bh * 0.34))
    for y in range(0, band, 2):
        t = y / max(1, band)
        a = int(84 * gloss * ((1.0 - t) ** 1.9))
        if a:
            gd.rectangle([0, y, bw, y + 2], fill=(255, 255, 255, a))
    gd.polygon([(int(bw * 0.02), 0), (int(bw * 0.30), 0),
                (int(bw * 0.16), bh), (-int(bw * 0.10), bh)],
               fill=(255, 255, 255, int(30 * gloss)))
    gd.ellipse([-int(bw * 0.20), -int(bh * 0.45), int(bw * 0.62), int(bh * 0.30)],
               fill=(255, 255, 255, int(58 * gloss)))
    gd.ellipse([int(bw * 0.10), int(bh * 0.86), int(bw * 0.94), int(bh * 1.16)],
               fill=(accent[0], accent[1], accent[2], int(24 * gloss)))
    gl = gl.filter(ImageFilter.GaussianBlur(radius=max(6, min(22, bh // 16))))
    panel = Image.alpha_composite(panel, gl)

    mask_big = Image.new('L', (bw * 2, bh * 2), 0)
    ImageDraw.Draw(mask_big).rounded_rectangle([0, 0, bw * 2 - 1, bh * 2 - 1], radius=r * 2, fill=255)
    mask = mask_big.resize((bw, bh), Image.LANCZOS)
    panel.putalpha(mask)
    img.alpha_composite(panel, (x1, y1))

    # لبهٔ دوگانه: سفید براق + خط رنگی بسیار لطیف داخلی
    rim = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    rdw = ImageDraw.Draw(rim)
    rdw.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=r, outline=(255, 255, 255, border_alpha), width=2)
    rdw.rounded_rectangle([2, 2, bw - 3, bh - 3], radius=max(2, r - 2),
                          outline=(accent[0], accent[1], accent[2], 40), width=1)
    fade = Image.new('L', (bw, bh), 0)
    fd = ImageDraw.Draw(fade)
    fh = max(10, int(bh * 0.5))
    for y in range(0, fh):
        t = y / max(1, fh)
        fd.line([(0, y), (bw, y)], fill=int(255 * ((1.0 - t) ** 1.6)))
    highlight = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    hd = ImageDraw.Draw(highlight)
    hd.rounded_rectangle([1, 1, bw - 2, bh - 2], radius=r, outline=(255, 255, 255, 250), width=1)
    r_ch, g_ch, b_ch, a_ch = highlight.split()
    highlight.putalpha(Image.composite(a_ch, Image.new('L', (bw, bh), 0), fade))
    rim = Image.alpha_composite(rim, highlight)
    img.alpha_composite(rim, (x1, y1))


# ==============================================================================
# سربرگ، پانوشت و اجزای برند
# ==============================================================================

def load_logo(target_w=210):
    key = target_w
    if key not in _LOGO_CACHE:
        im = Image.open(LOGO_DARK).convert('RGBA')
        ratio = target_w / im.width
        im = im.resize((target_w, max(1, int(im.height * ratio))), Image.LANCZOS)
        _LOGO_CACHE[key] = im
    return _LOGO_CACHE[key]


def chip(img, xy_text, text, pal, size=22, padding=30, accent_text=None, glass=True, strength=1.0):
    """کپسول شیشه‌ای روشن با نقطهٔ رنگی (راست‌چین: x پایانِ کپسول)."""
    d = ImageDraw.Draw(img)
    fnt = font(size)
    tw, th = text_size(d, text, fnt)
    wdt = tw + padding * 2
    hgt = th + 26
    x_right, y_center = xy_text
    box = (x_right - wdt, y_center - hgt // 2, x_right, y_center + hgt // 2)
    if glass:
        glass_card(img, box, radius=hgt // 2, pal=pal, veil=int(120 * strength), blur=12,
                   gloss=0.9, shadow=False, border_alpha=190)
    accent = pal['accent']
    dd = ImageDraw.Draw(img)
    dd.ellipse([box[0] + 15, y_center - 5, box[0] + 25, y_center + 5],
               fill=accent + (235,))
    ink(dd, (box[0] + 36, y_center + 1), text, fnt,
        fill=accent_text or pal['deep'], anchor='lm')
    return wdt, hgt


def draw_masthead(img, post, pal, top=58):
    """چیپ دسته‌بندی (راست) + برچسب (چپ) + تیتر بزرگ + زیرتیتر."""
    d = ImageDraw.Draw(img)
    M = 74

    chip(img, (W - M, top + 24), post['kicker'], pal, size=21)
    tag = 'اینفوگرافیک · sarzaminaryan.ir'
    f_t = font(19)
    tw, _ = text_size(d, tag, f_t)
    glass_card(img, (M, top + 4, M + tw + 44, top + 46), radius=21, pal=pal, veil=96,
               blur=10, gloss=0.7, shadow=False, border_alpha=150)
    ink(ImageDraw.Draw(img), (M + 22, top + 26), tag, f_t, fill=INK_SOFT, anchor='lm')

    y = top + 88
    f_title, lines, tsize = layout_lines(d, post['headline'], W - 2 * M, max_size=92,
                                        min_size=50, max_lines=2, step=2)
    gap = int(tsize * 1.16)
    start_y = y + 10
    for ln in lines:
        ink(d, (W // 2, start_y), ln, f_title, fill=INK, anchor='ma')
        start_y += gap

    # خط تأکید کوتاه بالای تیتر (امضای بصری، بدون تداخل با حروف)
    soft_underline(img, W / 2 - 68, W / 2 + 68, y - 22, pal['accent'], width=7, alpha=225)

    sub_y = start_y + 30
    f_sub, sub_lines, ssz = layout_lines(d, post['subline'], W - 2 * M - 40, max_size=27,
                                        min_size=19, max_lines=2, step=1)
    sub_y += 8
    for ln in sub_lines:
        ink(ImageDraw.Draw(img), (W // 2, sub_y), ln, f_sub, fill=INK_SOFT, anchor='ma')
        sub_y += int(ssz * 1.42)
    return sub_y


def draw_footer(img, post, pal):
    """نوار سلب مسئولیت + لوگوی تیره + کپسول sarzaminaryan.ir."""
    d = ImageDraw.Draw(img)
    M = 74

    # نوار سلب مسئولیت (قانون ۲.۲ / ۲.۱)
    note = post.get('disclaimer') or 'عدد مطلق است، نه نرخ؛ آمار ثبت‌شده و قطعی نیست.'
    f_note, note_lines, _ = layout_lines(d, note, W - 2 * M - 96, max_size=20, min_size=15,
                                        max_lines=1, step=1)
    bar_h = 54
    bar_y2 = 1178
    glass_card(img, (M, bar_y2 - bar_h, W - M, bar_y2), radius=27, pal=pal, veil=112,
               blur=12, gloss=0.75, shadow=False, border_alpha=165)
    dd = ImageDraw.Draw(img)
    dd.ellipse([W - M - 26, bar_y2 - bar_h // 2 - 5, W - M - 16, bar_y2 - bar_h // 2 + 5],
               fill=pal['accent'] + (200,))
    ink(dd, (W - M - 38, bar_y2 - bar_h // 2 + 1), note_lines[0], f_note, fill=INK_SOFT, anchor='rm')

    # لوگوی تیرهٔ برند (پایین-راست به‌سبک قانون ۳)
    logo = load_logo(240)
    img.alpha_composite(logo, (W - M - logo.width, 1218 + (74 - logo.height) // 2))

    # کپسول آدرس سایت (پایین-چپ)
    url = 'sarzaminaryan.ir'
    f_url = font(26)
    uw, _ = text_size(d, url, f_url, shaped=True)
    pill_w = uw + 78
    px1, py1 = M, 1222
    px2, py2 = M + pill_w, 1288
    glass_card(img, (px1, py1, px2, py2), radius=(py2 - py1) // 2, pal=pal, veil=150,
               blur=14, gloss=1.0, shadow=True, shadow_alpha=36, border_alpha=225)
    dd = ImageDraw.Draw(img)
    dd.ellipse([px1 + 18, (py1 + py2) // 2 - 6, px1 + 30, (py1 + py2) // 2 + 6],
               fill=pal['accent'] + (255,))
    ink(dd, (px1 + 44, (py1 + py2) // 2 + 1), url, f_url, fill=pal['deep'], anchor='lm', shaped=True)


# ==============================================================================
# چهار چیدمان داده
# ==============================================================================

def stat_rows(img, post, pal, top, bottom, rows=None, max_rows=None):
    """ردیف‌های شیشه‌ای با نوار پیشرفت رنگی (راست: نام، چپ: عدد)."""
    d = ImageDraw.Draw(img)
    M = 74
    rows = rows if rows is not None else post.get('rows', [])
    if not rows:
        return top
    n = len(rows)
    gap = 14 if n >= 4 else 20
    avail = bottom - top
    rh = min(162, int((avail - gap * (n - 1)) / n))
    vmax = max(r[2] for r in rows)
    y = top
    for i, (name, val, num) in enumerate(rows):
        glass_card(img, (M, y, W - M, y + rh), radius=28, pal=pal, veil=126, blur=14,
                   gloss=0.85, shadow=True, shadow_alpha=24, border_alpha=200)
        dd = ImageDraw.Draw(img)
        # مدال رتبه
        cx, cy = W - M - 52, y + rh // 2
        dd.ellipse([cx - 25, cy - 25, cx + 25, cy + 25], fill=(255, 255, 255, 200),
                   outline=pal['accent'] + (90,), width=2)
        ink(dd, (cx, cy + 1), to_fa(i + 1), font(26), fill=pal['deep'], anchor='mm')

        # نام
        f_name = font(32 if n <= 3 else 29)
        ink(dd, (W - M - 92, cy - 6), name, f_name, fill=INK, anchor='rm')

        # عدد
        f_val = font(40 if n <= 3 else 34)
        ink(dd, (M + 34, cy - 6), val, f_val, fill=pal['deep'], anchor='lm')

        # نوار نسبت (از راست به چپ)
        bar_x2 = W - M - 96
        bar_w = 300
        bar_x1 = bar_x2 - bar_w
        by = y + rh - 30
        frac = max(0.06, num / vmax)
        dd.rounded_rectangle([bar_x1, by, bar_x2, by + 9], radius=5,
                             fill=mix(WHITE, pal['accent'], 0.14))
        dd.rounded_rectangle([bar_x2 - int(bar_w * frac), by, bar_x2, by + 9], radius=5,
                             fill=pal['accent'])
        y += rh + gap
    return y


def draw_hero_value(img, post, pal, box, value_size=150):
    """عدد قهرمان روی صفحهٔ شیشه‌ای + برچسب و انعکاس کف براق."""
    d = ImageDraw.Draw(img)
    x1, y1, x2, y2 = box
    glass_card(img, box, radius=40, pal=pal, veil=140, blur=20, gloss=1.05,
               shadow=True, shadow_alpha=40, border_alpha=225)
    dd = ImageDraw.Draw(img)
    f_val, vlines, vsz = layout_lines(dd, post['hero_value'], (x2 - x1) - 110,
                                     max_size=value_size, min_size=54, max_lines=1, step=2)
    unit = post.get('hero_unit', '')
    f_unit = font(34)
    vw, _ = text_size(dd, vlines[0], f_val)
    uw = text_size(dd, unit, f_unit)[0] if unit else 0
    gap = 18 if unit else 0
    total = vw + gap + uw
    cx = (x1 + x2) // 2
    ty = y1 + int((y2 - y1) * 0.40) - int(vsz * 0.52)
    num_right = cx + total // 2
    ink(dd, (num_right, ty), vlines[0], f_val, fill=pal['accent'], anchor='ra')
    if unit:
        ink(dd, (cx - total // 2, ty + int(vsz * 0.56)), unit, f_unit, fill=INK_SOFT, anchor='la')

    # انعکاس کف شیشه‌ای
    refl_top = ty + int(vsz * 1.02)
    refl_h = min(int((y2 - refl_top) * 0.42), 62)
    if refl_h > 16:
        strip = img.crop((x1 + 24, refl_top, x2 - 24, refl_top + refl_h)).transpose(Image.FLIP_TOP_BOTTOM)
        strip = strip.filter(ImageFilter.GaussianBlur(radius=2.6))
        alpha = Image.new('L', strip.size, 0)
        ad = ImageDraw.Draw(alpha)
        for yy in range(strip.height):
            ad.line([(0, yy), (strip.width, yy)], fill=max(0, int(34 * (1 - yy / strip.height))))
        strip.putalpha(alpha)
        img.alpha_composite(strip.convert('RGBA'), (x1 + 24, refl_top))

    # برچسب پایین کارت
    label = post.get('hero_label', '')
    if label:
        f_lbl, llines, lsz = layout_lines(dd, label, (x2 - x1) - 120, max_size=23, min_size=16,
                                         max_lines=1, step=1)
        ink(dd, (cx, y2 - 24 - int(lsz * 0.9)), llines[0], f_lbl, fill=INK_FAINT, anchor='ma')


def draw_side_stat_card(img, post, pal, box, label, value, note):
    """کارت افقی آمار: راست برچسب و توضیح، چپ عدد بزرگ."""
    d = ImageDraw.Draw(img)
    x1, y1, x2, y2 = box
    h = y2 - y1
    glass_card(img, box, radius=26, pal=pal, veil=126, blur=14, gloss=0.9,
               shadow=True, shadow_alpha=20, border_alpha=185)
    dd = ImageDraw.Draw(img)

    # نوار رنگی باریک لبهٔ راست
    bar = Image.new('RGBA', (6, h - 34), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    for yy in range(bar.height):
        t = yy / max(1, bar.height - 1)
        a = int(210 * (1 - 0.55 * t))
        bd.rectangle([0, yy, 5, yy + 1], fill=pal['accent'] + (a,))
    img.alpha_composite(bar, (x2 - 8, y1 + 17))

    label_y = y1 + int(h * 0.36)
    note_y = y1 + int(h * 0.68)
    f_lbl, llines, lsz = layout_lines(dd, label, 470, max_size=23, min_size=15, max_lines=1, step=1)
    ink(dd, (x2 - 26, label_y), llines[0], f_lbl, fill=INK_SOFT, anchor='rm')
    if note:
        f_note, nlines, nsz = layout_lines(dd, note, 470, max_size=18, min_size=13, max_lines=1, step=1)
        ink(dd, (x2 - 26, note_y), nlines[0], f_note, fill=INK_FAINT, anchor='rm')

    f_v, vlines, vsz = layout_lines(dd, value, 300, max_size=46, min_size=24, max_lines=1, step=2)
    ink(dd, (x1 + 26, y1 + h // 2 + 2), vlines[0], f_v, fill=pal['deep'], anchor='lm')


def layout_hero(img, post, pal, top):
    """عدد قهرمان + سه آمار کلیدی."""
    bottom = 1108
    stats = post.get('stats', [])[:3]
    hero_box = (74, top, W - 74, top + 318)
    draw_hero_value(img, post, pal, hero_box, value_size=152)
    y = hero_box[3] + 26
    if stats:
        gap = 16
        ch = min(108, (bottom - y - gap * (len(stats) - 1)) // len(stats))
        for i, (label, value, note) in enumerate(stats):
            draw_side_stat_card(img, post, pal, (74, y, W - 74, y + ch), label, value, note)
            y += ch + gap
    return y


def layout_ranks(img, post, pal, top):
    """یک نوار عدد کلیدی + پنج ردیف رتبه."""
    bottom = 1094
    hero_val = post.get('hero_value')
    if hero_val:
        strip_h = 104
        glass_card(img, (74, top, W - 74, top + strip_h), radius=30, pal=pal, veil=142,
                   blur=14, gloss=1.0, shadow=True, shadow_alpha=28, border_alpha=205)
        dd = ImageDraw.Draw(img)
        unit = post.get('hero_unit', '')
        f_v, vlines, vsz = layout_lines(dd, hero_val, 330, max_size=52, min_size=30,
                                       max_lines=1, step=2)
        vw = text_size(dd, vlines[0], f_v)[0]
        f_u = font(23)
        uw = text_size(dd, unit, f_u)[0]
        right = W - 104
        ink(dd, (right, top + strip_h // 2 + 2), vlines[0], f_v, fill=pal['accent'], anchor='rm')
        if unit:
            ink(dd, (right - vw - 14, top + strip_h // 2 + 8), unit, f_u, fill=INK_SOFT, anchor='rm')
        f_lbl, llines, _ = layout_lines(dd, post.get('hero_label', ''),
                                        max(160, right - vw - uw - 90), max_size=20,
                                        min_size=13, max_lines=1, step=1)
        ink(dd, (104, top + strip_h // 2 + 2), llines[0], f_lbl, fill=INK_FAINT, anchor='lm')
        top += strip_h + 26

    stat_rows(img, post, pal, top, bottom)
    return bottom


def layout_spotlight(img, post, pal, top):
    """یک کارت بزرگ مرکزی + دو کارت بلند در دو سو (برای رکوردهای سه‌گانه)."""
    bottom = 1094
    rows = post['rows'][:3]
    if len(rows) < 3:
        return layout_ranks(img, post, pal, top)

    d = ImageDraw.Draw(img)
    big_w, big_h = 512, 496
    bx1 = (W - big_w) // 2
    big_box = (bx1, top, bx1 + big_w, top + big_h)
    glass_card(img, big_box, radius=42, pal=pal, veil=148, blur=20, gloss=1.12,
               shadow=True, shadow_alpha=44, border_alpha=232)
    dd = ImageDraw.Draw(img)

    cx = W // 2
    dd.ellipse([cx - 27, top + 30, cx + 27, top + 84], fill=(255, 255, 255, 230),
               outline=pal['accent'] + (115,), width=2)
    ink(dd, (cx, top + 58), '۱', font(31), fill=pal['deep'], anchor='mm')

    f_v, vlines, vsz = layout_lines(dd, rows[0][1], big_w - 90, max_size=132, min_size=60,
                                   max_lines=1, step=2)
    ink(dd, (cx, top + 108), vlines[0], f_v, fill=pal['accent'], anchor='ma')
    f_n, nlines, nsz = layout_lines(dd, rows[0][0], big_w - 60, max_size=42, min_size=24,
                                   max_lines=1, step=1)
    ink(dd, (cx, top + 300), nlines[0], f_n, fill=INK, anchor='ma')
    f_l, llines, _ = layout_lines(dd, post.get('hero_unit', ''), big_w - 70, max_size=21,
                                 min_size=14, max_lines=2, step=1)
    ly = top + 388
    for ln in llines:
        ink(dd, (cx, ly), ln, f_l, fill=INK_FAINT, anchor='ma')
        ly += 28

    # دو کارت کناری هم‌ارتفاع با کارت مرکزی
    side_w, side_h = 196, 430
    positions = [(70, top + 30), (W - 70 - side_w, top + 30)]
    for i, (sx, sy) in enumerate(positions, start=1):
        name, val, _ = rows[i]
        glass_card(img, (sx, sy, sx + side_w, sy + side_h), radius=32, pal=pal, veil=132,
                   blur=16, gloss=1.0, shadow=True, shadow_alpha=28, border_alpha=205)
        dd = ImageDraw.Draw(img)
        scx = sx + side_w // 2
        dd.ellipse([scx - 22, sy + 28, scx + 22, sy + 72], fill=(255, 255, 255, 220),
                   outline=pal['accent'] + (95,), width=2)
        ink(dd, (scx, sy + 51), to_fa(i + 1), font(26), fill=pal['deep'], anchor='mm')
        f_sv, svlines, svsz = layout_lines(dd, val, side_w - 34, max_size=64, min_size=30,
                                          max_lines=1, step=2)
        ink(dd, (scx, sy + 130), svlines[0], f_sv, fill=pal['deep'], anchor='mm')
        f_sn, snlines, snsz = layout_lines(dd, name, side_w - 26, max_size=23, min_size=14,
                                          max_lines=3, step=1)
        ny = sy + 200
        for ln in snlines:
            ink(dd, (scx, ny), ln, f_sn, fill=INK_SOFT, anchor='ma')
            ny += int(snsz * 1.34)

    insight = post.get('insight', '')
    if insight:
        f_i, ilines, isz = layout_lines(dd, insight, W - 190, max_size=22, min_size=15,
                                        max_lines=2, step=1)
        iy = top + big_h + 30
        for ln in ilines:
            ink(dd, (W // 2, iy), ln, f_i, fill=INK_SOFT, anchor='ma')
            iy += int(isz * 1.44)
    return bottom


def layout_duel(img, post, pal, top):
    """دو کارت مقایسه‌ای بزرگ (راست = مورد اول) + دو آمار پایین."""
    bottom = 1100
    rows = post['rows'][:2]
    gap = 24
    cw = (W - 2 * 74 - gap) // 2
    ch = 268
    vmax = max(r[2] for r in rows)
    for i, (name, val, num) in enumerate(rows):
        x2 = (W - 74) - i * (cw + gap)
        x1 = x2 - cw
        y1, y2 = top, top + ch
        glass_card(img, (x1, y1, x2, y2), radius=34, pal=pal, veil=140, blur=18,
                   gloss=1.05, shadow=True, shadow_alpha=36, border_alpha=222)
        d = ImageDraw.Draw(img)
        f_n, nlines, nsz = layout_lines(d, name, cw - 48, max_size=27, min_size=16,
                                        max_lines=1, step=1)
        ink(d, (x2 - 26, y1 + 36), nlines[0], f_n, fill=INK_SOFT, anchor='ra')
        f_v, vlines, vsz = layout_lines(d, val, cw - 56, max_size=84, min_size=42,
                                        max_lines=1, step=2)
        ink(d, (x2 - 26, y1 + 96), vlines[0], f_v, fill=pal['accent'], anchor='ra')
        # نوار نسبت در پایین کارت
        bx2, bw_ = x2 - 26, cw - 52
        bx1 = bx2 - bw_
        by = y2 - 34
        frac = max(0.10, num / vmax)
        d.rounded_rectangle([bx1, by, bx2, by + 9], radius=5, fill=mix(WHITE, pal['accent'], 0.14))
        d.rounded_rectangle([bx2 - int(bw_ * frac), by, bx2, by + 9], radius=5,
                            fill=pal['accent'])

    # چیپ تفاوت در مرکز
    insight = post.get('insight', '')
    if insight:
        f_i, ilines, isz = layout_lines(d, insight, W - 230, max_size=26, min_size=16,
                                        max_lines=2, step=1)
        iy = top + ch + 34
        for ln in ilines:
            ink(d, (W // 2, iy), ln, f_i, fill=INK_SOFT, anchor='ma')
            iy += int(isz * 1.4)

    stats = post.get('stats', [])[:2]
    y = max(iy + 22, top + ch + 96)
    if stats:
        sgap = 16
        sh = min(104, (bottom - y - sgap * (len(stats) - 1)) // len(stats))
        for label, value, note in stats:
            draw_side_stat_card(img, post, pal, (74, y, W - 74, y + sh), label, value, note)
            y += sh + sgap
    return y


LAYOUTS = dict(hero=layout_hero, ranks=layout_ranks, spotlight=layout_spotlight, duel=layout_duel)


# ==============================================================================
# رندر پست و استوری
# ==============================================================================

def render_post(post, variant=0):
    pal = PALETTES[post['palette']]
    img = build_light_bg(post['palette'], W, H, variant)
    top = draw_masthead(img, post, pal)
    layout = LAYOUTS[post['layout']]
    layout(img, post, pal, max(top + 34, 424))
    draw_footer(img, post, pal)
    return img.convert('RGB')


def chip_centered(img, cx, y, text, pal, size=22):
    d = ImageDraw.Draw(img)
    tw, _ = text_size(d, text, font(size))
    total_w = tw + size * 2 * 2 + 17  # padding ۲×size + عرض نقطه
    chip(img, (int(cx + total_w / 2), y), text, pal, size=size)


def render_story(post, variant=1):
    """استوری اختصاصی ۱۰۸۰×۱۹۲۰ با همان زبان بصری روشن و شیشهٔ براق."""
    pal = PALETTES[post['palette']]
    img = build_light_bg(post['palette'], STORY_W, STORY_H, variant)
    d = ImageDraw.Draw(img)

    # برند بالا (داخل ناحیهٔ امن استوری)
    logo = load_logo(272)
    img.alpha_composite(logo, ((STORY_W - logo.width) // 2, 146))

    chip_centered(img, STORY_W // 2, 322, post['category'], pal, size=23)

    # تیتر بزرگ
    y = 380
    f_t, lines, tsz = layout_lines(d, post['headline'], STORY_W - 140, max_size=94,
                                   min_size=48, max_lines=3, step=2)
    gap = int(tsz * 1.14)
    for ln in lines:
        ink(ImageDraw.Draw(img), (STORY_W // 2, y), ln, f_t, fill=INK, anchor='ma')
        y += gap
    underline_y = y - gap + int(tsz * 1.02)
    soft_underline(img, STORY_W / 2 - 70, STORY_W / 2 + 70, underline_y, pal['accent'], width=6, alpha=225)

    # عدد قهرمان
    hero_y1 = underline_y + 34
    hero_box = (86, hero_y1, STORY_W - 86, hero_y1 + 324)
    draw_hero_value(img, post, pal, hero_box, value_size=158)
    y = hero_box[3] + 26

    # سه آمار کلیدی
    dd = ImageDraw.Draw(img)
    stats = post.get('stats', [])[:3]
    if not stats and post.get('rows'):
        stats = [(name, val, '') for name, val, _ in post['rows'][:3]]
    if stats:
        sh = 116
        for label, value, note in stats:
            glass_card(img, (86, y, STORY_W - 86, y + sh), radius=26, pal=pal, veil=128,
                       blur=12, gloss=0.88, shadow=True, shadow_alpha=18, border_alpha=185)
            dd = ImageDraw.Draw(img)
            f_l, llines, _ = layout_lines(dd, label, 560, max_size=22, min_size=15,
                                         max_lines=1, step=1)
            ink(dd, (STORY_W - 118, y + sh // 2 + 2), llines[0], f_l, fill=INK_SOFT, anchor='rm')
            f_v, vlines, _ = layout_lines(dd, value, 320, max_size=42, min_size=24,
                                         max_lines=1, step=2)
            ink(dd, (118, y + sh // 2 + 1), vlines[0], f_v, fill=pal['deep'], anchor='lm')
            y += sh + 12
    y += 10

    # نکتهٔ کلیدی
    note = post.get('story_note') or post.get('insight', '')
    if note:
        f_n, nlines, nsz = layout_lines(dd, note, STORY_W - 176, max_size=27, min_size=17,
                                        max_lines=2, step=1)
        for ln in nlines:
            ink(dd, (STORY_W // 2, y), ln, f_n, fill=INK_SOFT, anchor='ma')
            y += int(nsz * 1.44)

    # کپسول سایت (جای استیکر لینک) — پویا، هرگز روی محتوا نمی‌افتد
    py1 = min(1540, max(y + 96, 1420))
    py2 = py1 + 116
    px1, px2 = 118, STORY_W - 118
    glass_card(img, (px1, py1, px2, py2), radius=(py2 - py1) // 2, pal=pal, veil=158,
               blur=16, gloss=1.08, shadow=True, shadow_alpha=46, border_alpha=238)
    dd = ImageDraw.Draw(img)
    ink(dd, (STORY_W // 2, py1 + 38), 'sarzaminaryan.ir', font(40), fill=pal['deep'],
        anchor='mm', shaped=True)
    ink(dd, (STORY_W // 2, py2 - 28), 'جزئیات کامل در کپشن پست', font(22), fill=INK_SOFT, anchor='mm')

    # سلب مسئولیت
    note2 = post.get('disclaimer') or 'آمار ثبت‌شده است و قطعی نیست.'
    f_d, dlines, _ = layout_lines(dd, note2, STORY_W - 210, max_size=20, min_size=14,
                                  max_lines=2, step=1)
    dy = py2 + 34
    for ln in dlines:
        ink(dd, (STORY_W // 2, dy), ln, f_d, fill=INK_FAINT, anchor='ma')
        dy += 28
    return img.convert('RGB')


def write_caption_file(out_dir, post):
    url = post['cta_url']
    if not url.startswith('http'):
        url = 'https://' + url.lstrip('/')
    body = (
        f"=== {post['folder']} ===\n"
        f"دسته: {post['category']}\n"
        f"سال داده: {post['year']}\n"
        f"لینک صفحهٔ سایت: {url}\n\n"
        "--- کپشن پست (آمادهٔ کپی در اینستاگرام) ---\n"
        f"{post['caption'].strip()}\n\n"
        "--- کامنت اول (بلافاصله بعد از انتشار) ---\n"
        f"{post['first_comment'].strip()}\n\n"
        "--- یادداشت داخلی منبع (برای ثبت در سایت، در اینستاگرام منتشر نشود) ---\n"
        f"منبع اصلی: {post['source_primary']}\n"
        f"یادداشت ثبت: {post.get('site_note', '')}\n"
        "قانون: منبع روی تصویر و کپشن فقط sarzaminaryan.ir است.\n"
    )
    path = os.path.join(out_dir, 'کپشن.txt')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(body)
    return path


def render_post_bundle(post, out_root, variant=0):
    out_dir = os.path.join(out_root, post['folder'])
    os.makedirs(out_dir, exist_ok=True)

    post_img = render_post(post, variant=variant)
    post_path = os.path.join(out_dir, 'post.jpg')
    post_img.save(post_path, 'JPEG', quality=94, optimize=True)

    story_img = render_story(post, variant=variant + 1)
    story_path = os.path.join(out_dir, 'story.jpg')
    story_img.save(story_path, 'JPEG', quality=93, optimize=True)

    txt_path = write_caption_file(out_dir, post)
    return dict(post=post_path, story=story_path, caption=txt_path)


if __name__ == '__main__':
    from bank_wave5_security import POSTS_W5
    out = 'tools/instagram/output/wave5_light'
    for p in POSTS_W5:
        r = render_post_bundle(p, out)
        print('✓', p['folder'], '→', r['post'])

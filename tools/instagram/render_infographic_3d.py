#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""موتور نسل سوم رندر اینفوگرافیک مینیمال، تمیز و سه‌بعدی با شیشه‌ای براق (High-Gloss Liquid Glass 3D).

ویژگی‌های طراحی این موتور (فقط برای سری جدید اینفوگرافیک‌های موضوعی):
- پس‌زمینهٔ استودیویی سه‌بعدی مینیمال (بدون شلوغی، نورپردازی حجمی و فضای تنفس بالا)
- شیشه‌ای فوق‌براق (High-Gloss Liquid Crystal Glass): سایهٔ سه‌بعدی معلق، انکسار محوشده با تقویت رنگ،
  بازتاب مورب و قوسی نور سافت‌باکس، لبهٔ دوگانهٔ درخشان بالا و برق نقطه‌ای گوشه‌ها
- چهار الگوی واقعی سه‌بعدی برای نمایش داده‌های مستند:
  1) podium3d  — سکوی سه‌بعدی طلا/نقره/برنز با ستون‌های اکسترودشده و بازتاب کف
  2) bars3d    — میله‌های شیشه‌ای سه‌بعدی افقی با درخشش استوانه‌ای و مدال رتبه
  3) duel3d    — دو برج سه‌بعدی متناسب (بیشترین در برابر کمترین) + گوی شیشه‌ای نسبت در مرکز
  4) tiers3d   — ستون‌های سه‌بعدی عمودی ۴ تا ۵تایی روی کف آینه‌ای استودیو
- فوتر مینیمال و تمیز با لوگوی رسمی سرزمین آریان (logo-light-960.webp) و کپسول براق sarzaminaryan.ir
- خروجی هر موضوع: infographic.jpg (1080×1350) + grid-square.jpg (1080×1080) + story.jpg (1080×1920) + کپشن و کامنت.txt
"""

import math
import os
import re
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1080, 1350
GRID_W, GRID_H = 1080, 1080
STORY_W, STORY_H = 1080, 1920

FONT_BOLD = 'wp-content/themes/sarzaminaryan-child/assets/fonts/og/Vazirmatn-Bold.ttf'
LOGO_LIGHT = 'wp-content/themes/sarzaminaryan-child/assets/img/logo-light-960.webp'
BG_3D_DIR = 'tools/instagram/output/_backgrounds_3d'

WHITE = (255, 255, 255)
IVORY = (248, 246, 240)
ICE = (212, 224, 240)
MUTED = (164, 182, 206)

# پالت‌های استودیویی سه‌بعدی (متناسب با موضوع هر اینفوگرافیک)
PALETTES = {
    'navy_gold': dict(
        bg='studio_navy_gold.jpg',
        tint=(16, 32, 58),
        accent=(246, 178, 58),
        accent2=(92, 188, 242),
        glow=(246, 178, 58),
    ),
    'emerald_water': dict(
        bg='studio_emerald_water.jpg',
        tint=(10, 38, 48),
        accent=(64, 214, 232),
        accent2=(246, 184, 72),
        glow=(64, 214, 232),
    ),
    'amber_solar': dict(
        bg='studio_amber_solar.jpg',
        tint=(34, 24, 18),
        accent=(252, 186, 56),
        accent2=(244, 128, 66),
        glow=(252, 186, 56),
    ),
    'indigo_city': dict(
        bg='studio_indigo_city.jpg',
        tint=(20, 28, 56),
        accent=(104, 182, 255),
        accent2=(246, 168, 72),
        glow=(104, 182, 255),
    ),
    'forest_nature': dict(
        bg='studio_forest_nature.jpg',
        tint=(12, 38, 34),
        accent=(72, 218, 164),
        accent2=(246, 188, 76),
        glow=(72, 218, 164),
    ),
    'crimson_alert': dict(
        bg='studio_crimson_alert.jpg',
        tint=(38, 18, 28),
        accent=(250, 118, 92),
        accent2=(248, 186, 86),
        glow=(250, 118, 92),
    ),
    'cobalt_olympic': dict(
        bg='studio_cobalt_olympic.jpg',
        tint=(14, 28, 60),
        accent=(248, 192, 68),
        accent2=(116, 192, 255),
        glow=(248, 192, 68),
    ),
    'violet_culture': dict(
        bg='studio_violet_culture.jpg',
        tint=(26, 22, 50),
        accent=(246, 184, 88),
        accent2=(168, 146, 255),
        glow=(168, 146, 255),
    ),
}

MEDAL_PALETTES = {
    1: ((252, 204, 86), (222, 146, 28), (156, 94, 14)),   # طلایی براق
    2: ((226, 236, 248), (168, 186, 210), (112, 130, 156)),  # نقره‌ای براق
    3: ((238, 164, 108), (194, 114, 62), (132, 72, 34)),   # برنزی براق
}

_RESHAPER = arabic_reshaper.ArabicReshaper({
    'delete_harakat': False,
    'support_ligatures': True,
})
_FONT_CACHE = {}
_LOGO_CACHE = {}
_BG_CACHE = {}
FA_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')


def to_fa(text):
    return str(text).translate(FA_DIGITS)


def fa(text):
    if not text:
        return ''
    return get_display(_RESHAPER.reshape(str(text)), base_dir='R')


def font(size):
    size = max(14, int(size))
    if size not in _FONT_CACHE:
        _FONT_CACHE[size] = ImageFont.truetype(FONT_BOLD, size)
    return _FONT_CACHE[size]


def text_size(draw, text, fnt, shaped=False):
    s = text if shaped else fa(text)
    bb = draw.textbbox((0, 0), s, font=fnt)
    return bb[2] - bb[0], bb[3] - bb[1]


def wrap_fa(draw, text, fnt, max_w, max_lines=3):
    """واژه‌چینی تمیز فارسی با حفظ حداکثر خط."""
    words = str(text).split()
    if not words:
        return ['']
    lines = []
    cur = words[0]
    for w in words[1:]:
        test = cur + ' ' + w
        tw, _ = text_size(draw, test, fnt)
        if tw <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
    return lines


def fit_lines(draw, text, max_w, max_size, min_size=20, max_lines=2):
    """پیدا کردن بزرگ‌ترین اندازه قلمی که در عرض و تعداد خط مجاز جا شود (با تعادل سطرها بدون تک‌کلمهٔ یتیم)."""
    words = str(text).split()
    for sz in range(max_size, min_size - 1, -2):
        fnt = font(sz)
        # اول تک‌خطی چک شود
        if text_size(draw, text, fnt)[0] <= max_w:
            return fnt, [str(text)], sz
        if max_lines == 2 and len(words) >= 4:
            # شکستن متوازن در نزدیک‌ترین نقطه به وسط تا سطر دوم تک‌کلمه نشود
            best = None
            best_diff = 10**9
            for k in range(1, len(words)):
                l1 = ' '.join(words[:k])
                l2 = ' '.join(words[k:])
                w1, _ = text_size(draw, l1, fnt)
                w2, _ = text_size(draw, l2, fnt)
                if w1 <= max_w and w2 <= max_w:
                    diff = abs(w1 - w2)
                    if diff < best_diff:
                        best_diff = diff
                        best = [l1, l2]
            if best:
                return fnt, best, sz
        lines = []
        cur = words[0] if words else ''
        for w in words[1:]:
            test = cur + ' ' + w
            tw, _ = text_size(draw, test, fnt)
            if tw <= max_w:
                cur = test
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        if len(lines) <= max_lines and all(text_size(draw, ln, fnt)[0] <= max_w for ln in lines):
            return fnt, lines, sz
    fnt = font(min_size)
    return fnt, wrap_fa(draw, text, fnt, max_w, max_lines=max_lines), min_size


def draw_text_shadow(img, xy, text, fnt, fill=IVORY, anchor='ra', shadow_alpha=120, shadow_dy=2, shaped=False):
    """متن تمیز با سایهٔ ظریف برای خوانایی حداکثری روی شیشهٔ براق."""
    s = text if shaped else fa(text)
    d = ImageDraw.Draw(img)
    x, y = xy
    if shadow_alpha > 0:
        d.text((x, y + shadow_dy), s, font=fnt, fill=(4, 10, 20, shadow_alpha), anchor=anchor)
    d.text((x, y), s, font=fnt, fill=fill, anchor=anchor)


def load_logo(target_w=205):
    key = ('light', target_w)
    if key not in _LOGO_CACHE:
        im = Image.open(LOGO_LIGHT).convert('RGBA')
        ratio = target_w / im.width
        im = im.resize((target_w, max(1, int(im.height * ratio))), Image.LANCZOS)
        _LOGO_CACHE[key] = im
    return _LOGO_CACHE[key]


def load_studio_bg(palette_name, width=W, height=H):
    """بارگذاری و برش مرکز پس‌زمینه استودیویی سه‌بعدی + ویگنت ملایم برای کنتراست شیشه."""
    key = (palette_name, width, height)
    if key in _BG_CACHE:
        return _BG_CACHE[key].copy()

    pal = PALETTES.get(palette_name, PALETTES['navy_gold'])
    path = os.path.join(BG_3D_DIR, pal['bg'])
    if os.path.exists(path):
        src = Image.open(path).convert('RGBA')
        # cover-crop مرکز
        sr = src.width / src.height
        tr = width / height
        if sr > tr:
            nh = height
            nw = int(height * sr)
        else:
            nw = width
            nh = int(width / sr)
        src = src.resize((nw, nh), Image.LANCZOS)
        left = (nw - width) // 2
        top = (nh - height) // 2
        bg = src.crop((left, top, left + width, top + height))
    else:
        bg = Image.new('RGBA', (width, height), pal['tint'] + (255,))

    # لایه بسیار لطیف تیره‌سازی مرکزی تا شیشه براق و تایپوگرافی بدرخشند
    tint = pal['tint']
    ov = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(0, height, 4):
        t = y / height
        # بالا و پایین کمی غنی‌تر، وسط شفاف‌تر تا بافت ۳بعدی پشت شیشه دیده شود
        a = int(58 + 38 * abs(2 * t - 1))
        od.rectangle([0, y, width, y + 4], fill=(tint[0], tint[1], tint[2], a))
    bg = Image.alpha_composite(bg, ov)

    # هالهٔ نوری ظریف استودیویی در بالای بوم
    glow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gc = pal['glow']
    gd.ellipse([width * 0.12, -height * 0.10, width * 0.88, height * 0.36], fill=(gc[0], gc[1], gc[2], 32))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=95))
    bg = Image.alpha_composite(bg, glow)

    _BG_CACHE[key] = bg
    return bg.copy()


def _clamp_rgb(r, g, b):
    return (max(0, min(255, int(r))), max(0, min(255, int(g))), max(0, min(255, int(b))))


def _lighten(rgb, f=0.35):
    return _clamp_rgb(rgb[0] + (255 - rgb[0]) * f, rgb[1] + (255 - rgb[1]) * f, rgb[2] + (255 - rgb[2]) * f)


def _darken(rgb, f=0.35):
    return _clamp_rgb(rgb[0] * (1 - f), rgb[1] * (1 - f), rgb[2] * (1 - f))


def draw_glossy_glass(img, box, radius=32, tint=(18, 34, 62), accent=(246, 178, 58),
                      blur=22, opacity=0.46, shine=1.0, shadow=True, border_alpha=210):
    """شیشه‌ای فوق‌براق سه‌بعدی (High-Gloss Liquid Crystal Glass).

    تفاوت کلیدی با نسخهٔ قبلی:
    - شفافیت بالاتر و انکسار زنده‌تر پس‌زمینهٔ سه‌بعدی
    - بازتاب قوسی و مورب پرنور سافت‌باکس در نیمهٔ بالایی شیشه (براق واقعی)
    - لبهٔ فوقانی درخشان سفید با گرادیان بازتابی به سمت پایین + لبهٔ داخلی رنگی لطیف
    - برق نقطه‌ای (specular glint) روی قوس بالای راست و چپ
    """
    x1, y1, x2, y2 = [int(v) for v in box]
    bw, bh = max(2, x2 - x1), max(2, y2 - y1)
    r = min(int(radius), bw // 2, bh // 2)

    # ۱) سایهٔ سه‌بعدی معلق (دولایه: سایهٔ عمیق نرم + سایهٔ تماسی)
    if shadow:
        pad = 54
        sh = Image.new('RGBA', (bw + pad * 2, bh + pad * 2), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.rounded_rectangle([pad + 4, pad + 16, pad + bw - 4, pad + bh + 18], radius=r + 2, fill=(2, 6, 16, 128))
        sh = sh.filter(ImageFilter.GaussianBlur(radius=24))
        img.alpha_composite(sh, (x1 - pad, y1 - pad))

    # ۲) برش و محوشدگی انکساری پس‌زمینه + تقویت رنگ و نور برای جلوهٔ کریستالی
    cx1, cy1 = max(0, x1), max(0, y1)
    cx2, cy2 = min(img.width, x2), min(img.height, y2)
    crop = img.crop((cx1, cy1, cx2, cy2))
    if crop.width != bw or crop.height != bh:
        full_crop = Image.new('RGBA', (bw, bh), tint + (255,))
        full_crop.paste(crop, (cx1 - x1, cy1 - y1))
        crop = full_crop

    frosted = crop.convert('RGB').filter(ImageFilter.GaussianBlur(radius=blur))
    frosted = ImageEnhance.Color(frosted).enhance(1.38)
    frosted = ImageEnhance.Brightness(frosted).enhance(1.12)
    frosted = ImageEnhance.Contrast(frosted).enhance(1.06)
    frosted = frosted.convert('RGBA')

    # ۳) بدنهٔ شیشه‌ای با گرادیان عمقی شفاف‌تر (بالا روشن و براق، پایین کمی عمیق‌تر)
    body = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    top_a = int(68 * opacity)
    bot_a = int(172 * opacity)
    step = max(2, bh // 64)
    for y in range(0, bh, step):
        t = y / max(1, bh - 1)
        a = int(top_a + (bot_a - top_a) * (t ** 1.15))
        # درخشان‌تر شدن بسیار لطیف نیمهٔ بالا با نور سفید
        mix_w = max(0.0, 1.0 - t * 2.2) * 0.22 * shine
        rc = int(tint[0] * (1 - mix_w) + 255 * mix_w)
        gc = int(tint[1] * (1 - mix_w) + 255 * mix_w)
        bc = int(tint[2] * (1 - mix_w) + 255 * mix_w)
        bd.rectangle([0, y, bw, min(bh, y + step)], fill=(rc, gc, bc, a))
    panel = Image.alpha_composite(frosted, body)

    # ۴) بازتاب فوق‌براق (Glossy Softbox Specular Reflection):
    # الف) قوس بازتاب نور در نیمهٔ بالایی شیشه (مثل صفحهٔ کریستال صیقلی)
    gloss = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gloss)
    # نوار درخشش بالای شیشه (۴۰٪ ارتفاع با لبهٔ نرم)
    top_band_h = max(16, int(bh * 0.40))
    for y in range(0, top_band_h, 2):
        t = y / max(1, top_band_h)
        a = int(78 * shine * ((1.0 - t) ** 1.75))
        if a > 0:
            gd.rectangle([0, y, bw, y + 2], fill=(255, 255, 255, a))

    # ب) هالهٔ بازتابی قوسی سافت‌باکس روی بالا-چپ و بالا-راست
    gd.ellipse([-int(bw * 0.14), -int(bh * 0.32), int(bw * 0.88), int(bh * 0.34)],
               fill=(255, 255, 255, int(52 * shine)))
    # پ) نوار مورب براق کریستالی (diagonal crystal streak)
    gd.polygon([
        (int(bw * 0.08), 0),
        (int(bw * 0.36), 0),
        (int(bw * 0.15), bh),
        (-int(bw * 0.06), bh),
    ], fill=(255, 255, 255, int(28 * shine)))
    gd.polygon([
        (int(bw * 0.42), 0),
        (int(bw * 0.51), 0),
        (int(bw * 0.30), bh),
        (int(bw * 0.21), bh),
    ], fill=(255, 255, 255, int(17 * shine)))
    # ت) بازتاب لطیف کف (bottom bounce light)
    gd.ellipse([int(bw * 0.15), int(bh * 0.84), int(bw * 0.85), int(bh * 1.14)],
               fill=(accent[0], accent[1], accent[2], int(26 * shine)))
    gloss = gloss.filter(ImageFilter.GaussianBlur(radius=max(6, min(20, bh // 18))))
    panel = Image.alpha_composite(panel, gloss)

    # ۵) برش به گوشهٔ گرد با آنتی‌آلیاسینگ نرم (2x supersampled mask)
    mask_big = Image.new('L', (bw * 2, bh * 2), 0)
    ImageDraw.Draw(mask_big).rounded_rectangle([0, 0, bw * 2 - 1, bh * 2 - 1], radius=r * 2, fill=255)
    mask = mask_big.resize((bw, bh), Image.LANCZOS)
    panel.putalpha(mask)
    img.alpha_composite(panel, (x1, y1))

    # ۶) لبهٔ دوگانهٔ درخشان براق (Bright Top-Weighted Specular Rim)
    rim = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim)
    # لبهٔ کلی کریستالی
    rd.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=r, outline=(255, 255, 255, int(border_alpha * 0.34)), width=2)
    # لبهٔ داخلی لطیف هم‌رنگ پالت
    if bw > 14 and bh > 14:
        rd.rounded_rectangle([2, 2, bw - 3, bh - 3], radius=max(2, r - 2),
                             outline=(accent[0], accent[1], accent[2], int(46 * shine)), width=1)
    # خط درخشش سفید تیز روی لبهٔ بالایی (top bevel glint)
    top_rim = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    trd = ImageDraw.Draw(top_rim)
    trd.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=r, outline=(255, 255, 255, border_alpha), width=2)
    # ماسک گرادیانی که لبهٔ بالایی را پرنور و پایین را محو می‌کند
    fade = Image.new('L', (bw, bh), 0)
    fd = ImageDraw.Draw(fade)
    fade_h = max(12, int(bh * 0.55))
    for y in range(0, fade_h):
        t = y / max(1, fade_h)
        a = int(255 * ((1.0 - t) ** 1.65))
        fd.line([(0, y), (bw, y)], fill=a)
    # ترکیب آلفا
    r_ch, g_ch, b_ch, a_ch = top_rim.split()
    new_a = Image.composite(a_ch, Image.new('L', (bw, bh), 0), fade)
    top_rim.putalpha(new_a)
    rim = Image.alpha_composite(rim, top_rim)

    # برق نقطه‌ای لطیف در لبهٔ بالا (specular catchlight)
    if bw >= 160 and shine >= 0.7:
        glint = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
        gld = ImageDraw.Draw(glint)
        gx1 = int(bw * 0.14)
        gx2 = int(bw * 0.58)
        gld.line([(gx1, 1), (gx2, 1)], fill=(255, 255, 255, int(235 * shine)), width=2)
        gld.ellipse([gx1 + 10, -4, gx1 + 110, 8], fill=(255, 255, 255, int(110 * shine)))
        glint = glint.filter(ImageFilter.GaussianBlur(radius=3))
        glint.putalpha(Image.composite(glint.split()[3], Image.new('L', (bw, bh), 0), mask))
        rim = Image.alpha_composite(rim, glint)

    img.alpha_composite(rim, (x1, y1))


def draw_3d_column(img, x, floor_y, width, height, base_color, depth_x=26, depth_y=22,
                   side='right', radius=16, floor_reflect=True):
    """ستون واقعی سه‌بعدی اکسترودشده با وجه بالایی براق، وجه جانبی سایه‌دار، درخشش عمودی و بازتاب کف."""
    x = int(x)
    floor_y = int(floor_y)
    w = int(width)
    h = max(44, int(height))
    top_y = floor_y - h
    dx = int(depth_x) if side == 'right' else -int(depth_x)
    dy = int(depth_y)

    c_top = _lighten(base_color, 0.44)
    c_front_top = _lighten(base_color, 0.16)
    c_front_bot = _darken(base_color, 0.24)
    c_side_top = _darken(base_color, 0.28)
    c_side_bot = _darken(base_color, 0.52)

    # ۱) بازتاب نوری کف زیر ستون (Glossy Studio Floor Reflection)
    if floor_reflect:
        ref_h = min(84, int(h * 0.32) + 24)
        ref = Image.new('RGBA', (w + abs(dx) + 80, ref_h + 40), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ref)
        ox = 40 + (abs(dx) if dx < 0 else 0)
        # هالهٔ رنگی زیر پایه
        rd.ellipse([ox - 12, 4, ox + w + 12, 34], fill=(base_color[0], base_color[1], base_color[2], 78))
        for ry in range(0, ref_h, 2):
            t = ry / max(1, ref_h)
            a = int(52 * ((1.0 - t) ** 2.1))
            rd.rectangle([ox + 6, 12 + ry, ox + w - 6, 14 + ry],
                         fill=(base_color[0], base_color[1], base_color[2], a))
        ref = ref.filter(ImageFilter.GaussianBlur(radius=10))
        img.alpha_composite(ref, (x - ox, floor_y - 10))

    # ۲) سایهٔ سه‌بعدی کنار و پشت ستون
    sh = Image.new('RGBA', (img.width, img.height), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([x - 16, floor_y - 12, x + w + max(0, dx) + 22, floor_y + 22], fill=(2, 6, 14, 155))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=16))
    img.alpha_composite(sh)

    # ۳) وجه جانبی سه‌بعدی (3D Extruded Side Face)
    layer = Image.new('RGBA', (img.width, img.height), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    if dx >= 0:
        side_poly = [
            (x + w, top_y),
            (x + w + dx, top_y - dy),
            (x + w + dx, floor_y - dy),
            (x + w, floor_y),
        ]
    else:
        side_poly = [
            (x, top_y),
            (x + dx, top_y - dy),
            (x + dx, floor_y - dy),
            (x, floor_y),
        ]
    # گرادیان عمودی برای وجه جانبی
    side_mask = Image.new('L', (img.width, img.height), 0)
    ImageDraw.Draw(side_mask).polygon(side_poly, fill=255)
    side_grad = Image.new('RGBA', (img.width, img.height), (0, 0, 0, 0))
    sgd = ImageDraw.Draw(side_grad)
    for yy in range(top_y - dy, floor_y + 1, 3):
        t = (yy - (top_y - dy)) / max(1, (floor_y - (top_y - dy)))
        cc = _clamp_rgb(
            c_side_top[0] + (c_side_bot[0] - c_side_top[0]) * t,
            c_side_top[1] + (c_side_bot[1] - c_side_top[1]) * t,
            c_side_top[2] + (c_side_bot[2] - c_side_top[2]) * t,
        )
        sgd.line([(min(p[0] for p in side_poly), yy), (max(p[0] for p in side_poly), yy)], fill=cc + (238,), width=3)
    side_grad.putalpha(Image.composite(side_grad.split()[3], Image.new('L', (img.width, img.height), 0), side_mask))
    layer = Image.alpha_composite(layer, side_grad)

    # ۴) وجه بالایی سه‌بعدی براق (Lit 3D Top Bevel Face)
    top_poly = [
        (x, top_y),
        (x + w, top_y),
        (x + w + dx, top_y - dy),
        (x + dx, top_y - dy),
    ]
    ld = ImageDraw.Draw(layer)
    ld.polygon(top_poly, fill=c_top + (246,))
    # درخشش سفید سافت‌باکس روی سطح بالایی
    top_gloss = Image.new('RGBA', (img.width, img.height), (0, 0, 0, 0))
    tgd = ImageDraw.Draw(top_gloss)
    tgd.polygon([
        (x + int(w * 0.06), top_y - 1),
        (x + int(w * 0.72), top_y - 1),
        (x + int(w * 0.72) + dx, top_y - dy + 1),
        (x + int(w * 0.06) + dx, top_y - dy + 1),
    ], fill=(255, 255, 255, 72))
    top_gloss = top_gloss.filter(ImageFilter.GaussianBlur(radius=4))
    top_mask = Image.new('L', (img.width, img.height), 0)
    ImageDraw.Draw(top_mask).polygon(top_poly, fill=255)
    top_gloss.putalpha(Image.composite(top_gloss.split()[3], Image.new('L', (img.width, img.height), 0), top_mask))
    layer = Image.alpha_composite(layer, top_gloss)

    # ۵) وجه جلویی شیشه‌ای-فلزی براق (Glossy Front Face)
    front = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(front)
    for yy in range(0, h, 2):
        t = yy / max(1, h - 1)
        cc = _clamp_rgb(
            c_front_top[0] + (c_front_bot[0] - c_front_top[0]) * t,
            c_front_top[1] + (c_front_bot[1] - c_front_top[1]) * t,
            c_front_top[2] + (c_front_bot[2] - c_front_top[2]) * t,
        )
        fd.rectangle([0, yy, w, yy + 2], fill=cc + (236,))

    # نوارهای براق عمودی و مورب روی وجه جلویی (crystal specular highlight)
    fgloss = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    fgd = ImageDraw.Draw(fgloss)
    fgd.rectangle([int(w * 0.07), 0, int(w * 0.24), h], fill=(255, 255, 255, 58))
    fgd.rectangle([int(w * 0.28), 0, int(w * 0.34), h], fill=(255, 255, 255, 28))
    # درخشش افقی لبهٔ بالا
    for yy in range(0, min(48, h), 2):
        t = yy / max(1, min(48, h))
        fgd.rectangle([0, yy, w, yy + 2], fill=(255, 255, 255, int(68 * (1 - t) ** 1.6)))
    fgloss = fgloss.filter(ImageFilter.GaussianBlur(radius=6))
    front = Image.alpha_composite(front, fgloss)

    # قاب شیشه‌ای بسیار ظریف روی لبهٔ جلو
    fdraw = ImageDraw.Draw(front)
    fdraw.rectangle([0, 0, w - 1, h - 1], outline=(255, 255, 255, 76), width=1)
    fdraw.line([(0, 1), (w - 1, 1)], fill=(255, 255, 255, 235), width=2)
    layer.alpha_composite(front, (x, top_y))

    # خط براق لبه‌های 3D
    ld = ImageDraw.Draw(layer)
    ld.line([top_poly[0], top_poly[1]], fill=(255, 255, 255, 235), width=2)
    ld.line([top_poly[1], top_poly[2]], fill=(255, 255, 255, 160), width=2)
    ld.line([top_poly[0], top_poly[3]], fill=(255, 255, 255, 130), width=1)
    if dx >= 0:
        ld.line([(x + w, top_y), (x + w, floor_y)], fill=(255, 255, 255, 120), width=1)
    else:
        ld.line([(x, top_y), (x, floor_y)], fill=(255, 255, 255, 120), width=1)

    img.alpha_composite(layer)
    return top_y - dy  # بالاترین نقطهٔ بصری ستون (برای جای‌گذاری عدد بالای ستون)


def draw_3d_bar_rtl(img, x1, y, x2, h, frac, color, glow_tip=True):
    """میلهٔ شیشه‌ای سه‌بعدی افقی (از راست به چپ برای خوانش طبیعی فارسی)."""
    x1, y, x2, h = int(x1), int(y), int(x2), int(h)
    r = h // 2
    track_w = x2 - x1

    # ۱) ریل شیشه‌ای فرورفته (recessed glossy track)
    tr = Image.new('RGBA', (track_w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(tr)
    td.rounded_rectangle([0, 0, track_w - 1, h - 1], radius=r, fill=(8, 16, 30, 128), outline=(255, 255, 255, 42), width=1)
    img.alpha_composite(tr, (x1, y))

    # ۲) بدنهٔ سه‌بعدی میلهٔ براق (از راست به چپ)
    fill_w = max(h + 6, int(track_w * max(0.06, min(1.0, frac))))
    bx1 = x2 - fill_w
    bx2 = x2

    # سایهٔ نرم زیر میله
    sh = Image.new('RGBA', (fill_w + 36, h + 36), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([18, 22, 18 + fill_w, 22 + h], radius=r, fill=(0, 0, 0, 115))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=9))
    img.alpha_composite(sh, (bx1 - 18, y - 16))

    # گرادیان ۳بعدی استوانه‌ای (بالا روشن، وسط رنگ خالص، پایین سایه)
    bar = Image.new('RGBA', (fill_w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    c_hi = _lighten(color, 0.42)
    c_mid = color
    c_lo = _darken(color, 0.34)
    for yy in range(0, h):
        t = yy / max(1, h - 1)
        if t < 0.42:
            k = t / 0.42
            cc = _clamp_rgb(c_hi[0] + (c_mid[0] - c_hi[0]) * k,
                            c_hi[1] + (c_mid[1] - c_hi[1]) * k,
                            c_hi[2] + (c_mid[2] - c_hi[2]) * k)
        else:
            k = (t - 0.42) / 0.58
            cc = _clamp_rgb(c_mid[0] + (c_lo[0] - c_mid[0]) * k,
                            c_mid[1] + (c_lo[1] - c_mid[1]) * k,
                            c_mid[2] + (c_lo[2] - c_mid[2]) * k)
        bd.line([(0, yy), (fill_w, yy)], fill=cc + (248,))

    # نوار درخشش شیشه‌ای استوانه‌ای در ۳۰٪ بالایی میله
    gloss = Image.new('RGBA', (fill_w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gloss)
    gd.rounded_rectangle([6, 2, fill_w - 6, max(5, int(h * 0.38))], radius=max(2, int(h * 0.18)),
                         fill=(255, 255, 255, 118))
    gloss = gloss.filter(ImageFilter.GaussianBlur(radius=2))
    bar = Image.alpha_composite(bar, gloss)

    # ماسک گرد ۲برابری
    mb = Image.new('L', (fill_w * 2, h * 2), 0)
    ImageDraw.Draw(mb).rounded_rectangle([0, 0, fill_w * 2 - 1, h * 2 - 1], radius=r * 2, fill=255)
    mask = mb.resize((fill_w, h), Image.LANCZOS)
    bar.putalpha(mask)
    img.alpha_composite(bar, (bx1, y))

    # لبهٔ سفید نازک براق
    rim = Image.new('RGBA', (fill_w, h), (0, 0, 0, 0))
    ImageDraw.Draw(rim).rounded_rectangle([0, 0, fill_w - 1, h - 1], radius=r, outline=(255, 255, 255, 145), width=1)
    img.alpha_composite(rim, (bx1, y))

    # درخشش نقطهٔ نوک چپ میله
    if glow_tip:
        gl = Image.new('RGBA', (44, h + 24), (0, 0, 0, 0))
        ImageDraw.Draw(gl).ellipse([10, 12, 34, 12 + h], fill=(255, 255, 255, 110))
        gl = gl.filter(ImageFilter.GaussianBlur(radius=7))
        img.alpha_composite(gl, (bx1 - 12, y - 12))


def draw_rank_orb(img, cx, cy, radius, rank_num, accent):
    """گوی شیشه‌ای سه‌بعدی نشان رتبه (۱، ۲، ۳ و ...)."""
    r = int(radius)
    cx, cy = int(cx), int(cy)
    if rank_num in MEDAL_PALETTES:
        c_hi, c_mid, c_lo = MEDAL_PALETTES[rank_num]
        txt_col = (14, 22, 36)
    else:
        c_hi = _lighten(accent, 0.25)
        c_mid = _darken(accent, 0.25)
        c_lo = _darken(accent, 0.55)
        txt_col = WHITE

    d = r * 2
    orb = Image.new('RGBA', (d + 20, d + 20), (0, 0, 0, 0))
    od = ImageDraw.Draw(orb)
    # سایه
    od.ellipse([10, 14, 10 + d, 14 + d], fill=(0, 0, 0, 110))
    orb = orb.filter(ImageFilter.GaussianBlur(radius=4))
    img.alpha_composite(orb, (cx - r - 10, cy - r - 10))

    ball = Image.new('RGBA', (d, d), (0, 0, 0, 0))
    bd = ImageDraw.Draw(ball)
    for yy in range(0, d):
        t = yy / max(1, d - 1)
        if t < 0.5:
            k = t / 0.5
            cc = _clamp_rgb(c_hi[0] + (c_mid[0] - c_hi[0]) * k,
                            c_hi[1] + (c_mid[1] - c_hi[1]) * k,
                            c_hi[2] + (c_mid[2] - c_hi[2]) * k)
        else:
            k = (t - 0.5) / 0.5
            cc = _clamp_rgb(c_mid[0] + (c_lo[0] - c_mid[0]) * k,
                            c_mid[1] + (c_lo[1] - c_mid[1]) * k,
                            c_mid[2] + (c_lo[2] - c_mid[2]) * k)
        bd.line([(0, yy), (d, yy)], fill=cc + (255,))
    # درخشش شیشه‌ای بالا-چپ گوی
    gl = Image.new('RGBA', (d, d), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse([int(d * 0.16), int(d * 0.08), int(d * 0.84), int(d * 0.50)], fill=(255, 255, 255, 135))
    gl = gl.filter(ImageFilter.GaussianBlur(radius=2))
    ball = Image.alpha_composite(ball, gl)

    mb = Image.new('L', (d * 2, d * 2), 0)
    ImageDraw.Draw(mb).ellipse([0, 0, d * 2 - 1, d * 2 - 1], fill=255)
    ball.putalpha(mb.resize((d, d), Image.LANCZOS))
    img.alpha_composite(ball, (cx - r, cy - r))

    ImageDraw.Draw(img).ellipse([cx - r, cy - r, cx + r - 1, cy + r - 1], outline=(255, 255, 255, 185), width=2)
    fnt = font(int(r * 1.08))
    ImageDraw.Draw(img).text((cx, cy + 1), fa(to_fa(rank_num)), font=fnt, fill=txt_col, anchor='mm')


def draw_header(img, topic, pal):
    """سربرگ مینیمال و تمیز: بج دسته + عنوان اصلی + زیرعنوان واحد."""
    d = ImageDraw.Draw(img)
    accent = pal['accent']
    tint = pal['tint']

    # ردیف بالای مینیمال: راست = دسته‌بندی · چپ = برچسب «آمار مستند ایران»
    cat_txt = topic['category']
    f_pill = font(21)
    cw, _ = text_size(d, cat_txt, f_pill)
    cat_w = cw + 54
    draw_glossy_glass(img, (W - 56 - cat_w, 46, W - 56, 94), radius=24, tint=tint, accent=accent,
                      blur=16, opacity=0.45, shine=1.05, shadow=False, border_alpha=215)
    # نقطه رنگی درخشان کنار دسته‌بندی
    ImageDraw.Draw(img).ellipse([W - 56 - 28, 64, W - 56 - 16, 76], fill=accent + (255,))
    draw_text_shadow(img, (W - 56 - 38, 70), cat_txt, f_pill, fill=IVORY, anchor='rm', shadow_alpha=90)

    tag_txt = topic.get('top_tag', 'اینفوگرافیک مستند')
    tw, _ = text_size(d, tag_txt, font(19))
    tag_w = tw + 40
    draw_glossy_glass(img, (56, 48, 56 + tag_w, 92), radius=22, tint=tint, accent=accent,
                      blur=14, opacity=0.38, shine=0.95, shadow=False, border_alpha=175)
    draw_text_shadow(img, (56 + tag_w // 2, 70), tag_txt, font(19), fill=ICE, anchor='mm', shadow_alpha=70)

    # عنوان اصلی (۱ تا ۲ خط، مرکزچین یا راست‌چین مینیمال — مرکزچین برای اینفوگرافیک فوق‌العاده متوازن است)
    f_title, lines, tsz = fit_lines(d, topic['title'], W - 120, max_size=48, min_size=34, max_lines=2)
    y_cur = 122 if len(lines) == 2 else 136
    line_gap = int(tsz * 1.28)
    for ln in lines:
        draw_text_shadow(img, (W // 2, y_cur), ln, f_title, fill=WHITE, anchor='ma', shadow_alpha=145, shadow_dy=3)
        y_cur += line_gap

    # زیرعنوان تک‌خطی (واحد و بازه زمانی)
    sub_y = max(y_cur + 6, 232) if len(lines) == 2 else 212
    f_sub, sub_lines, _ = fit_lines(d, topic['subtitle'], W - 140, max_size=24, min_size=18, max_lines=1)
    draw_text_shadow(img, (W // 2, sub_y), sub_lines[0], f_sub, fill=ICE, anchor='ma', shadow_alpha=105)


def draw_footer(img, topic, pal):
    """فوتر مینیمال با منبع دقیق + لوگوی رسمی سرزمین آریان + نام وبسایت sarzaminaryan.ir."""
    d = ImageDraw.Draw(img)
    accent = pal['accent']
    tint = pal['tint']

    # ۱) نوار شیشه‌ای منبع و سال آمار
    src_line = f"منبع: {topic['source']}  ·  {topic['year']}"
    if topic.get('note_short'):
        src_line += f"  ({topic['note_short']})"
    f_src, src_lines, _ = fit_lines(d, src_line, W - 156, max_size=20, min_size=15, max_lines=1)
    draw_glossy_glass(img, (56, 1126, W - 56, 1182), radius=24, tint=tint, accent=accent,
                      blur=16, opacity=0.40, shine=0.88, shadow=False, border_alpha=155)
    draw_text_shadow(img, (W // 2, 1154), src_lines[0], f_src, fill=ICE, anchor='mm', shadow_alpha=75)

    # ۲) خط جداکنندهٔ نورانی بسیار ظریف
    sep = Image.new('RGBA', (W, 4), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sep)
    for x in range(80, W - 80, 2):
        dist = abs((x - W / 2) / (W / 2 - 80))
        a = int(85 * (1.0 - dist ** 1.7))
        sd.line([(x, 1), (x + 2, 1)], fill=(255, 255, 255, a), width=1)
    img.alpha_composite(sep, (0, 1200))

    # ۳) برندینگ رسمی: راست = لوگوی سفید سرزمین آریان · چپ = کپسول شیشه‌ای براق sarzaminaryan.ir
    logo = load_logo(target_w=200)
    ly = 1218 + (86 - logo.height) // 2
    img.alpha_composite(logo, (W - 58 - logo.width, ly))

    # کپسول براق آدرس وبسایت + برند
    url_txt = 'sarzaminaryan.ir'
    f_url = font(24)
    uw, _ = text_size(d, url_txt, f_url, shaped=True)
    pill_w = uw + 68
    px1, py1, px2, py2 = 58, 1232, 58 + pill_w, 1290
    draw_glossy_glass(img, (px1, py1, px2, py2), radius=29, tint=tint, accent=accent,
                      blur=18, opacity=0.46, shine=1.12, shadow=True, border_alpha=225)
    ImageDraw.Draw(img).ellipse([px2 - 30, (py1 + py2) // 2 - 6, px2 - 18, (py1 + py2) // 2 + 6], fill=accent + (255,))
    draw_text_shadow(img, (px1 + (pill_w - 22) // 2, (py1 + py2) // 2 - 1), url_txt, f_url,
                     fill=WHITE, anchor='mm', shadow_alpha=95, shaped=True)


def draw_studio_floor_line(img, y, x1, x2, accent):
    """خط براق کف استودیوی سه‌بعدی."""
    fl = Image.new('RGBA', (W, 40), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fl)
    mid = (x1 + x2) / 2
    half = max(1, (x2 - x1) / 2)
    for x in range(int(x1), int(x2), 2):
        k = max(0.0, 1.0 - abs(x - mid) / half)
        a = int(135 * (k ** 1.3))
        fd.line([(x, 18), (x + 2, 18)], fill=(255, 255, 255, a), width=2)
        fd.line([(x, 20), (x + 2, 20)], fill=(accent[0], accent[1], accent[2], int(a * 0.45)), width=2)
    fl_blur = fl.filter(ImageFilter.GaussianBlur(radius=3))
    img.alpha_composite(fl_blur, (0, int(y) - 18))
    img.alpha_composite(fl, (0, int(y) - 18))


# ==============================================================================
# چهار الگوی سه‌بعدی داده (podium3d · bars3d · duel3d · tiers3d)
# ==============================================================================

def render_stage_podium3d(img, topic, pal):
    """سکوی سه‌بعدی براق طلا/نقره/برنز + رتبه‌های ۴ تا ۶ (در صورت وجود) یا کارت جمع‌بندی."""
    d = ImageDraw.Draw(img)
    accent = pal['accent']
    tint = pal['tint']
    items = topic['items']  # [(place, value_str, num_val, sub_opt), ...]
    top3 = items[:3]
    extras = items[3:6]

    stage_box = (52, 276, W - 52, 1102)
    draw_glossy_glass(img, stage_box, radius=38, tint=tint, accent=accent,
                      blur=24, opacity=0.42, shine=1.08, shadow=True, border_alpha=225)

    has_bottom_strip = bool(extras) or bool(topic.get('insight'))
    floor_y = 908 if has_bottom_strip else 978
    draw_studio_floor_line(img, floor_y, 92, W - 92, accent)

    # چیدمان سکو: چپ = رتبه ۳ (برنز) · وسط = رتبه ۱ (طلا) · راست = رتبه ۲ (نقره)
    max_num = max(x[2] for x in top3)
    min_h, max_h = 158, 342
    slots = [
        (2, 126, 224, MEDAL_PALETTES[3][1], 'right'),   # idx 2 -> rank 3 (left)
        (0, 412, 256, MEDAL_PALETTES[1][1], 'right'),   # idx 0 -> rank 1 (center tallest)
        (1, 730, 224, MEDAL_PALETTES[2][1], 'right'),   # idx 1 -> rank 2 (right)
    ]

    # ارتفاع متناسب با داده واقعی، با تضمین برتری بصری رتبه ۱ > ۲ > ۳
    raw_heights = {}
    for rank_idx, _, _, _, _ in slots:
        v = top3[rank_idx][2]
        ratio = (v / max_num) if max_num > 0 else 1.0
        raw_heights[rank_idx] = int(min_h + (max_h - min_h) * (ratio ** 0.85))
    # تضمین پلهٔ قابل تشخیص بین رتبه‌ها وقتی اعداد نزدیکند
    if raw_heights[0] - raw_heights[1] < 38:
        raw_heights[1] = max(min_h + 24, raw_heights[0] - 42)
    if raw_heights[1] - raw_heights[2] < 34:
        raw_heights[2] = max(min_h, raw_heights[1] - 38)

    for rank_idx, cx_left, col_w, base_col, side in slots:
        item = top3[rank_idx]
        place, val_str, _, sub_opt = item[0], item[1], item[2], (item[3] if len(item) > 3 else '')
        col_h = raw_heights[rank_idx]
        rank_num = rank_idx + 1

        top_peak = draw_3d_column(img, cx_left, floor_y, col_w, col_h, base_col,
                                  depth_x=24 if rank_num != 1 else 28,
                                  depth_y=20 if rank_num != 1 else 24,
                                  side=side, floor_reflect=True)

        col_cx = cx_left + col_w // 2
        # عدد بزرگ درخشان شناور درست بالای ستون سه‌بعدی (بدون هیچ‌گونه همپوشانی با واحد)
        val_sz = 50 if rank_num == 1 else 42
        f_val, vlines, _ = fit_lines(d, val_str, col_w + 40, max_size=val_sz, min_size=26, max_lines=1)
        if topic.get('unit_short'):
            draw_text_shadow(img, (col_cx + 12, top_peak - 52), vlines[0], f_val,
                             fill=(255, 234, 170) if rank_num == 1 else WHITE,
                             anchor='mb', shadow_alpha=155, shadow_dy=3)
            draw_text_shadow(img, (col_cx + 12, top_peak - 16), topic['unit_short'], font(20),
                             fill=ICE, anchor='mb', shadow_alpha=110)
        else:
            draw_text_shadow(img, (col_cx + 12, top_peak - 20), vlines[0], f_val,
                             fill=(255, 234, 170) if rank_num == 1 else WHITE,
                             anchor='mb', shadow_alpha=155, shadow_dy=3)

        # گوی رتبه + نام شهر/استان روی وجه جلویی ستون
        col_top = floor_y - col_h
        orb_r = 25 if rank_num == 1 else 21
        orb_y = col_top + orb_r + 22
        draw_rank_orb(img, col_cx, orb_y, orb_r, rank_num, accent)

        # نام استان/شهر روی وجه جلویی
        txt_fill = (16, 24, 38) if rank_num in (1, 2) else WHITE
        sh_a = 0 if rank_num in (1, 2) else 110
        f_pl, pl_lines, psz = fit_lines(d, place, col_w - 24, max_size=27 if rank_num == 1 else 24,
                                        min_size=18, max_lines=2)
        py = orb_y + orb_r + 18
        for ln in pl_lines:
            draw_text_shadow(img, (col_cx, py), ln, f_pl, fill=txt_fill, anchor='ma', shadow_alpha=sh_a)
            py += int(psz * 1.24)
        if sub_opt and (py + 22 < floor_y - 8):
            f_so, so_lines, _ = fit_lines(d, sub_opt, col_w - 22, max_size=18, min_size=14, max_lines=1)
            draw_text_shadow(img, (col_cx, floor_y - 24), so_lines[0], f_so,
                             fill=(34, 48, 70) if rank_num in (1, 2) else (246, 234, 224),
                             anchor='mm', shadow_alpha=0)

    # ردیف پایین استیج: رتبه‌های ۴ تا ۶ یا نکتهٔ کلیدی
    if extras:
        n_ex = len(extras)
        gap = 18
        total_w = W - 168
        card_w = (total_w - gap * (n_ex - 1)) // n_ex
        y1, y2 = 958, 1068
        # ترتیب راست به چپ (رتبه ۴ راست‌ترین)
        for i, item in enumerate(extras):
            rank_num = 4 + i
            place, val_str = item[0], item[1]
            cx2 = (W - 84) - i * (card_w + gap)
            cx1 = cx2 - card_w
            draw_glossy_glass(img, (cx1, y1, cx2, y2), radius=24, tint=tint, accent=accent,
                              blur=14, opacity=0.45, shine=0.92, shadow=False, border_alpha=175)
            draw_rank_orb(img, cx2 - 34, (y1 + y2) // 2, 18, rank_num, accent)
            f_p, plns, _ = fit_lines(d, place, card_w - 82, max_size=22, min_size=16, max_lines=1)
            draw_text_shadow(img, (cx2 - 64, y1 + 32), plns[0], f_p, fill=WHITE, anchor='rm', shadow_alpha=90)
            f_v, vlns, _ = fit_lines(d, val_str, card_w - 82, max_size=22, min_size=16, max_lines=1)
            draw_text_shadow(img, (cx2 - 64, y1 + 74), vlns[0], f_v, fill=accent, anchor='rm', shadow_alpha=85)
    elif topic.get('insight'):
        draw_glossy_glass(img, (86, 974, W - 86, 1062), radius=26, tint=tint, accent=accent,
                          blur=16, opacity=0.44, shine=0.95, shadow=False, border_alpha=185)
        f_ins, ilns, _ = fit_lines(d, topic['insight'], W - 220, max_size=24, min_size=17, max_lines=2)
        if len(ilns) == 1:
            draw_text_shadow(img, (W // 2, 1018), ilns[0], f_ins, fill=IVORY, anchor='mm', shadow_alpha=85)
        else:
            draw_text_shadow(img, (W // 2, 1002), ilns[0], f_ins, fill=IVORY, anchor='mm', shadow_alpha=85)
            draw_text_shadow(img, (W // 2, 1035), ilns[1], f_ins, fill=IVORY, anchor='mm', shadow_alpha=85)


def render_stage_bars3d(img, topic, pal):
    """میله‌های شیشه‌ای سه‌بعدی افقی با گوی رتبه و نوار مقایسهٔ پایین."""
    d = ImageDraw.Draw(img)
    accent = pal['accent']
    accent2 = pal['accent2']
    tint = pal['tint']
    items = topic['items']  # [(place, value_str, num_val), ...]

    stage_box = (52, 276, W - 52, 1102)
    draw_glossy_glass(img, stage_box, radius=38, tint=tint, accent=accent,
                      blur=24, opacity=0.42, shine=1.08, shadow=True, border_alpha=225)

    has_footer_card = bool(topic.get('insight'))
    n = len(items)
    top_y = 326
    bot_y = 958 if has_footer_card else 1060
    row_h = (bot_y - top_y) / max(1, n)
    max_num = max(x[2] for x in items)

    bar_x1 = 104
    bar_x2 = W - 104

    for idx, item in enumerate(items):
        rank_num = idx + 1
        place, val_str, num_val = item[0], item[1], item[2]
        ry = int(top_y + idx * row_h)

        # رنگ هر میله: رتبه ۱ طلایی/اکسنت، ۲ نقره‌ای/اکسنت۲، ۳ برنزی، بقیه فیروزه‌ای-کریستالی
        if rank_num == 1:
            bar_col = accent
        elif rank_num == 2:
            bar_col = _lighten(accent, 0.12) if topic.get('mono_bars') else accent2
        elif rank_num == 3:
            bar_col = MEDAL_PALETTES[3][1] if not topic.get('mono_bars') else _darken(accent, 0.14)
        else:
            bar_col = _darken(accent2, 0.10 + 0.08 * (rank_num - 4))

        # گوی رتبه در سمت راست
        orb_cy = ry + 26
        draw_rank_orb(img, bar_x2 - 22, orb_cy, 21, rank_num, accent)

        # نام استان/شهر در راست
        f_pl, plns, _ = fit_lines(d, place, 520, max_size=28 if n <= 5 else 25, min_size=19, max_lines=1)
        draw_text_shadow(img, (bar_x2 - 58, orb_cy + 1), plns[0], f_pl, fill=WHITE, anchor='rm', shadow_alpha=110)

        # مقدار عددی درخشان در چپ
        val_disp = val_str + (f" {topic['unit_inline']}" if topic.get('unit_inline') else '')
        f_val, vlns, _ = fit_lines(d, val_disp, 360, max_size=29 if n <= 5 else 25, min_size=19, max_lines=1)
        draw_text_shadow(img, (bar_x1, orb_cy + 1), vlns[0], f_val,
                         fill=(255, 232, 168) if rank_num == 1 else IVORY,
                         anchor='lm', shadow_alpha=120)

        # میلهٔ شیشه‌ای سه‌بعدی افقی
        bar_y = ry + (58 if n <= 5 else 54)
        bar_h = 34 if n <= 5 else 28
        frac = (num_val / max_num) if max_num > 0 else 0.1
        draw_3d_bar_rtl(img, bar_x1, bar_y, bar_x2, bar_h, frac, bar_col, glow_tip=(rank_num == 1))

    if has_footer_card:
        draw_glossy_glass(img, (86, 976, W - 86, 1068), radius=26, tint=tint, accent=accent,
                          blur=16, opacity=0.45, shine=0.96, shadow=False, border_alpha=190)
        f_ins, ilns, _ = fit_lines(d, topic['insight'], W - 220, max_size=24, min_size=17, max_lines=2)
        if len(ilns) == 1:
            draw_text_shadow(img, (W // 2, 1022), ilns[0], f_ins, fill=IVORY, anchor='mm', shadow_alpha=85)
        else:
            draw_text_shadow(img, (W // 2, 1004), ilns[0], f_ins, fill=IVORY, anchor='mm', shadow_alpha=85)
            draw_text_shadow(img, (W // 2, 1038), ilns[1], f_ins, fill=IVORY, anchor='mm', shadow_alpha=85)


def render_stage_duel3d(img, topic, pal):
    """دو برج سه‌بعدی متناسب (بیشترین در برابر کمترین) + گوی شیشه‌ای نسبت در مرکز."""
    d = ImageDraw.Draw(img)
    accent = pal['accent']
    accent2 = pal['accent2']
    tint = pal['tint']
    hi = topic['high']   # dict(label, place, value_str, num, sub)
    lo = topic['low']    # dict(label, place, value_str, num, sub)

    stage_box = (52, 276, W - 52, 1102)
    draw_glossy_glass(img, stage_box, radius=38, tint=tint, accent=accent,
                      blur=24, opacity=0.42, shine=1.08, shadow=True, border_alpha=225)

    floor_y = 924
    draw_studio_floor_line(img, floor_y, 96, W - 96, accent)

    # ارتفاع متناسب دو برج سه‌بعدی
    hi_h = 358
    ratio = (lo['num'] / hi['num']) if hi['num'] > 0 else 0.35
    lo_h = max(112, min(295, int(hi_h * ratio)))
    # اگر خیلی نزدیک بود کمی تفکیک بصری معقول حفظ شود، ولی همچنان واقعی
    if hi_h - lo_h < 42:
        lo_h = hi_h - 42

    col_w = 276
    rx = W - 114 - col_w    # برج بیشترین (راست)
    lx = 114                # برج کمترین (چپ)

    hi_peak = draw_3d_column(img, rx, floor_y, col_w, hi_h, accent, depth_x=28, depth_y=24, side='right')
    lo_peak = draw_3d_column(img, lx, floor_y, col_w, lo_h, accent2, depth_x=28, depth_y=24, side='right')

    # اطلاعات بالای برج بیشترین (راست)
    rcx = rx + col_w // 2 + 12
    draw_glossy_glass(img, (rcx - 86, hi_peak - 142, rcx + 86, hi_peak - 100), radius=21, tint=tint,
                      accent=accent, blur=14, opacity=0.52, shine=1.0, shadow=False, border_alpha=205)
    draw_text_shadow(img, (rcx, hi_peak - 121), hi.get('label', 'بیشترین'), font(21), fill=accent, anchor='mm')

    f_hv, hv_lines, _ = fit_lines(d, hi['value_str'], col_w + 40, max_size=56, min_size=36, max_lines=1)
    draw_text_shadow(img, (rcx, hi_peak - 62), hv_lines[0], f_hv, fill=WHITE, anchor='mm', shadow_alpha=155, shadow_dy=3)
    if topic.get('unit_short'):
        draw_text_shadow(img, (rcx, hi_peak - 20), topic['unit_short'], font(21), fill=ICE, anchor='mm')

    # نام مکان روی وجه جلویی برج بیشترین
    f_hp, hpl, hsz = fit_lines(d, hi['place'], col_w - 28, max_size=32, min_size=22, max_lines=2)
    hy = floor_y - hi_h // 2 - (int(hsz * 0.55) if len(hpl) == 2 else 0)
    for ln in hpl:
        draw_text_shadow(img, (rx + col_w // 2, hy), ln, f_hp, fill=(14, 22, 36), anchor='mm', shadow_alpha=0)
        hy += int(hsz * 1.28)
    if hi.get('sub'):
        f_hs, hsl, _ = fit_lines(d, hi['sub'], col_w - 28, max_size=19, min_size=15, max_lines=1)
        draw_text_shadow(img, (rx + col_w // 2, floor_y - 34), hsl[0], f_hs, fill=(28, 42, 62), anchor='mm', shadow_alpha=0)

    # اطلاعات بالای برج کمترین (چپ)
    lcx = lx + col_w // 2 + 12
    draw_glossy_glass(img, (lcx - 86, lo_peak - 142, lcx + 86, lo_peak - 100), radius=21, tint=tint,
                      accent=accent2, blur=14, opacity=0.52, shine=1.0, shadow=False, border_alpha=205)
    draw_text_shadow(img, (lcx, lo_peak - 121), lo.get('label', 'کمترین'), font(21), fill=accent2, anchor='mm')

    f_lv, lv_lines, _ = fit_lines(d, lo['value_str'], col_w + 40, max_size=52, min_size=34, max_lines=1)
    draw_text_shadow(img, (lcx, lo_peak - 62), lv_lines[0], f_lv, fill=WHITE, anchor='mm', shadow_alpha=155, shadow_dy=3)
    if topic.get('unit_short'):
        draw_text_shadow(img, (lcx, lo_peak - 20), topic['unit_short'], font(21), fill=ICE, anchor='mm')

    # نام مکان روی وجه جلویی برج کمترین (اگر ارتفاع کافی بود) یا درست زیر کف
    f_lp, lpl, lsz = fit_lines(d, lo['place'], col_w - 24, max_size=28, min_size=20, max_lines=2)
    ly = floor_y - lo_h // 2 - (int(lsz * 0.50) if len(lpl) == 2 else 0)
    for ln in lpl:
        draw_text_shadow(img, (lx + col_w // 2, ly), ln, f_lp, fill=(12, 22, 36), anchor='mm', shadow_alpha=0)
        ly += int(lsz * 1.24)

    # گوی شیشه‌ای نسبت (Ratio Orb) معلق در مرکز بین دو برج
    ratio_txt = topic.get('ratio_badge', '')
    if ratio_txt:
        ocx, ocy, orad = W // 2, 574, 84
        # هالهٔ درخشان پشت گوی
        gl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).ellipse([ocx - orad - 28, ocy - orad - 28, ocx + orad + 28, ocy + orad + 28],
                                   fill=(accent[0], accent[1], accent[2], 78))
        gl = gl.filter(ImageFilter.GaussianBlur(radius=24))
        img.alpha_composite(gl)
        draw_glossy_glass(img, (ocx - orad, ocy - orad, ocx + orad, ocy + orad), radius=orad,
                          tint=tint, accent=accent, blur=20, opacity=0.58, shine=1.22, shadow=True, border_alpha=240)
        f_rb, rbl, rsz = fit_lines(d, ratio_txt, orad * 2 - 26, max_size=32, min_size=20, max_lines=2)
        if len(rbl) == 1:
            draw_text_shadow(img, (ocx, ocy), rbl[0], f_rb, fill=(255, 232, 168), anchor='mm', shadow_alpha=130)
        else:
            draw_text_shadow(img, (ocx, ocy - int(rsz * 0.56)), rbl[0], f_rb, fill=(255, 232, 168), anchor='mm', shadow_alpha=130)
            draw_text_shadow(img, (ocx, ocy + int(rsz * 0.58)), rbl[1], f_rb, fill=WHITE, anchor='mm', shadow_alpha=120)

    # کارت جمع‌بندی پایین استیج
    if topic.get('insight'):
        draw_glossy_glass(img, (86, 976, W - 86, 1068), radius=26, tint=tint, accent=accent,
                          blur=16, opacity=0.45, shine=0.96, shadow=False, border_alpha=190)
        f_ins, ilns, _ = fit_lines(d, topic['insight'], W - 220, max_size=24, min_size=17, max_lines=2)
        if len(ilns) == 1:
            draw_text_shadow(img, (W // 2, 1022), ilns[0], f_ins, fill=IVORY, anchor='mm', shadow_alpha=85)
        else:
            draw_text_shadow(img, (W // 2, 1004), ilns[0], f_ins, fill=IVORY, anchor='mm', shadow_alpha=85)
            draw_text_shadow(img, (W // 2, 1038), ilns[1], f_ins, fill=IVORY, anchor='mm', shadow_alpha=85)


def render_stage_tiers3d(img, topic, pal):
    """۴ تا ۵ ستون سه‌بعدی عمودی کنار هم روی کف آینه‌ای (مناسب زیرساخت، سدها و مقایسه‌های چندتایی)."""
    d = ImageDraw.Draw(img)
    accent = pal['accent']
    accent2 = pal['accent2']
    tint = pal['tint']
    items = topic['items']  # [(label, value_str, num_val), ...]

    stage_box = (52, 276, W - 52, 1102)
    draw_glossy_glass(img, stage_box, radius=38, tint=tint, accent=accent,
                      blur=24, opacity=0.42, shine=1.08, shadow=True, border_alpha=225)

    floor_y = 858
    draw_studio_floor_line(img, floor_y, 90, W - 90, accent)

    n = len(items)
    max_num = max(x[2] for x in items)
    total_w = W - 216
    gap = 42 if n <= 4 else 32
    col_w = (total_w - gap * (n - 1)) // n
    max_h = 372
    min_h = 46

    # چینش راست به چپ (رتبه ۱ در سمت راست)
    for i, item in enumerate(items):
        label, val_str, num_val = item[0], item[1], item[2]
        cx_right = (W - 118) - i * (col_w + gap)
        cx_left = cx_right - col_w

        ratio = (num_val / max_num) if max_num > 0 else 0.05
        col_h = max(min_h, int(min_h + (max_h - min_h) * ratio))

        # گرادیان رنگی شیک از اکسنت اول به اکسنت دوم
        t = i / max(1, n - 1)
        col_rgb = _clamp_rgb(
            accent[0] * (1 - t) + accent2[0] * t,
            accent[1] * (1 - t) + accent2[1] * t,
            accent[2] * (1 - t) + accent2[2] * t,
        )

        peak_y = draw_3d_column(img, cx_left, floor_y, col_w, col_h, col_rgb,
                                depth_x=20, depth_y=18, side='right', floor_reflect=True)

        col_cx = cx_left + col_w // 2
        # عدد شناور بالای ستون
        f_v, vlns, _ = fit_lines(d, val_str, col_w + 26, max_size=34 if n <= 4 else 30, min_size=22, max_lines=1)
        draw_text_shadow(img, (col_cx + 8, peak_y - 26), vlns[0], f_v,
                         fill=(255, 232, 168) if i == 0 else WHITE,
                         anchor='mb', shadow_alpha=150, shadow_dy=3)

        # برچسب تمیز زیر کف استودیو (۱ تا ۲ خط)
        f_lb, lbls, lsz = fit_lines(d, label, col_w + 24, max_size=23 if n <= 4 else 20, min_size=15, max_lines=2)
        ly = floor_y + 34
        for ln in lbls:
            draw_text_shadow(img, (col_cx, ly), ln, f_lb, fill=IVORY, anchor='ma', shadow_alpha=110)
            ly += int(lsz * 1.25)

    if topic.get('insight'):
        draw_glossy_glass(img, (86, 982, W - 86, 1070), radius=26, tint=tint, accent=accent,
                          blur=16, opacity=0.45, shine=0.96, shadow=False, border_alpha=190)
        f_ins, ilns, _ = fit_lines(d, topic['insight'], W - 220, max_size=23, min_size=16, max_lines=2)
        if len(ilns) == 1:
            draw_text_shadow(img, (W // 2, 1026), ilns[0], f_ins, fill=IVORY, anchor='mm', shadow_alpha=85)
        else:
            draw_text_shadow(img, (W // 2, 1009), ilns[0], f_ins, fill=IVORY, anchor='mm', shadow_alpha=85)
            draw_text_shadow(img, (W // 2, 1042), ilns[1], f_ins, fill=IVORY, anchor='mm', shadow_alpha=85)


# ==============================================================================
# رندر خروجی اصلی (1080×1350)، کاور مربع (1080×1080) و استوری (1080×1920)
# ==============================================================================

def render_infographic(topic):
    """رندر تصویر اصلی اینفوگرافیک مینیمال و سه‌بعدی (1080×1350)."""
    pal = PALETTES.get(topic.get('palette', 'navy_gold'), PALETTES['navy_gold'])
    img = load_studio_bg(topic.get('palette', 'navy_gold'), W, H)

    draw_header(img, topic, pal)

    arch = topic['archetype']
    if arch == 'podium3d':
        render_stage_podium3d(img, topic, pal)
    elif arch == 'bars3d':
        render_stage_bars3d(img, topic, pal)
    elif arch == 'duel3d':
        render_stage_duel3d(img, topic, pal)
    elif arch == 'tiers3d':
        render_stage_tiers3d(img, topic, pal)
    else:
        raise ValueError(f"Unknown archetype: {arch}")

    draw_footer(img, topic, pal)
    return img.convert('RGB')


def render_grid_square(topic):
    """کاور مربع براق هماهنگ برای گرید پروفایل اینستاگرام (1080×1080)."""
    pal = PALETTES.get(topic.get('palette', 'navy_gold'), PALETTES['navy_gold'])
    img = load_studio_bg(topic.get('palette', 'navy_gold'), GRID_W, GRID_H)
    d = ImageDraw.Draw(img)
    accent = pal['accent']
    tint = pal['tint']

    # کارت مرکزی فوق‌براق
    draw_glossy_glass(img, (76, 86, GRID_W - 76, GRID_H - 86), radius=46, tint=tint, accent=accent,
                      blur=26, opacity=0.46, shine=1.18, shadow=True, border_alpha=235)

    # کپسول دسته‌بندی بالا
    cat = topic['category']
    cw, _ = text_size(d, cat, font(24))
    pw = cw + 58
    draw_glossy_glass(img, ((GRID_W - pw) // 2, 134, (GRID_W + pw) // 2, 188), radius=27, tint=tint,
                      accent=accent, blur=16, opacity=0.50, shine=1.08, shadow=False, border_alpha=215)
    draw_text_shadow(img, (GRID_W // 2, 161), cat, font(24), fill=accent, anchor='mm', shadow_alpha=85)

    # عدد/تیتر طلایی بزرگ در مرکز
    hero_stat = topic['grid_stat']
    f_hs, hsl, _ = fit_lines(d, hero_stat, GRID_W - 240, max_size=92, min_size=50, max_lines=1)
    draw_text_shadow(img, (GRID_W // 2, 344), hsl[0], f_hs, fill=(255, 232, 168), anchor='mm', shadow_alpha=155, shadow_dy=4)

    # عنوان موضوع
    f_t, tlines, tsz = fit_lines(d, topic['title'], GRID_W - 230, max_size=46, min_size=30, max_lines=2)
    ty = 486 if len(tlines) == 2 else 512
    for ln in tlines:
        draw_text_shadow(img, (GRID_W // 2, ty), ln, f_t, fill=WHITE, anchor='ma', shadow_alpha=135)
        ty += int(tsz * 1.32)

    # زیرعنوان کوتاه
    f_s, slines, _ = fit_lines(d, topic['grid_sub'], GRID_W - 240, max_size=26, min_size=19, max_lines=2)
    sy = max(ty + 18, 646)
    for ln in slines:
        draw_text_shadow(img, (GRID_W // 2, sy), ln, f_s, fill=ICE, anchor='ma', shadow_alpha=95)
        sy += 36

    # فوتر برند + وبسایت داخل کارت
    logo = load_logo(target_w=175)
    img.alpha_composite(logo, (GRID_W - 126 - logo.width, 868))
    draw_text_shadow(img, (132, 898), 'sarzaminaryan.ir', font(25), fill=accent, anchor='lm', shaped=True)
    return img.convert('RGB')


def render_story(topic):
    """استوری اختصاصی سه‌بعدی و فوق‌براق (1080×1920) با دعوت به مشاهده پست و سایت."""
    pal = PALETTES.get(topic.get('palette', 'navy_gold'), PALETTES['navy_gold'])
    img = load_studio_bg(topic.get('palette', 'navy_gold'), STORY_W, STORY_H)
    d = ImageDraw.Draw(img)
    accent = pal['accent']
    tint = pal['tint']

    # لوگوی بالا (در منطقهٔ امن استوری پایین‌تر از ۲۲۰ پیکسل)
    logo = load_logo(target_w=230)
    img.alpha_composite(logo, ((STORY_W - logo.width) // 2, 196))

    # کارت مرکزی بزرگ شیشه‌ای فوق‌براق
    draw_glossy_glass(img, (68, 336, STORY_W - 68, 1478), radius=48, tint=tint, accent=accent,
                      blur=26, opacity=0.45, shine=1.18, shadow=True, border_alpha=235)

    # دسته‌بندی
    cat = topic['category']
    cw, _ = text_size(d, cat, font(26))
    pw = cw + 66
    draw_glossy_glass(img, ((STORY_W - pw) // 2, 396, (STORY_W + pw) // 2, 456), radius=30, tint=tint,
                      accent=accent, blur=16, opacity=0.52, shine=1.08, shadow=False, border_alpha=220)
    draw_text_shadow(img, (STORY_W // 2, 426), cat, font(26), fill=accent, anchor='mm')

    # تیتر اصلی
    f_t, tlines, tsz = fit_lines(d, topic['title'], STORY_W - 210, max_size=56, min_size=36, max_lines=3)
    ty = 520
    for ln in tlines:
        draw_text_shadow(img, (STORY_W // 2, ty), ln, f_t, fill=WHITE, anchor='ma', shadow_alpha=145, shadow_dy=3)
        ty += int(tsz * 1.32)

    # عدد کلیدی بزرگ در باکس شیشه‌ای درخشان
    stat_y1 = max(ty + 40, 740)
    stat_y2 = stat_y1 + 250
    draw_glossy_glass(img, (124, stat_y1, STORY_W - 124, stat_y2), radius=38, tint=tint, accent=accent,
                      blur=20, opacity=0.52, shine=1.15, shadow=True, border_alpha=230)
    f_hs, hsl, _ = fit_lines(d, topic['grid_stat'], STORY_W - 300, max_size=88, min_size=48, max_lines=1)
    draw_text_shadow(img, (STORY_W // 2, stat_y1 + 98), hsl[0], f_hs, fill=(255, 232, 168), anchor='mm', shadow_alpha=155)
    f_gs, gsl, _ = fit_lines(d, topic['grid_sub'], STORY_W - 300, max_size=28, min_size=20, max_lines=2)
    draw_text_shadow(img, (STORY_W // 2, stat_y1 + 190), gsl[0], f_gs, fill=ICE, anchor='mm', shadow_alpha=95)

    # نکتهٔ کلیدی + منبع
    story_note = topic.get('story_note') or topic.get('insight')
    if story_note:
        f_i, ilns, isz = fit_lines(d, story_note, STORY_W - 220, max_size=30, min_size=22, max_lines=3)
        iy = stat_y2 + 64
        for ln in ilns:
            draw_text_shadow(img, (STORY_W // 2, iy), ln, f_i, fill=IVORY, anchor='ma', shadow_alpha=105)
            iy += int(isz * 1.34)

    src_txt = f"منبع: {topic['source']} · {topic['year']}"
    f_sr, srl, _ = fit_lines(d, src_txt, STORY_W - 220, max_size=23, min_size=17, max_lines=1)
    draw_text_shadow(img, (STORY_W // 2, 1418), srl[0], f_sr, fill=MUTED, anchor='mm')

    # کپسول لینک پایین استوری (جای استیکر لینک)
    draw_glossy_glass(img, (150, 1554, STORY_W - 150, 1664), radius=55, tint=tint, accent=accent,
                      blur=22, opacity=0.54, shine=1.20, shadow=True, border_alpha=240)
    draw_text_shadow(img, (STORY_W // 2, 1609), 'sarzaminaryan.ir', font(36), fill=WHITE, anchor='mm', shaped=True)
    draw_text_shadow(img, (STORY_W // 2, 1716), 'اینفوگرافیک کامل را در پست جدید ببینید', font(26), fill=ICE, anchor='mm')

    return img.convert('RGB')


def write_caption_file(out_dir, topic):
    """تولید فایل متنی کپشن و کامنت اول آمادهٔ انتشار."""
    caption = topic['caption'].strip()
    first_comment = topic['first_comment'].strip()
    url = topic['cta_url']
    if not url.startswith('http'):
        url = 'https://' + url.lstrip('/')
    body = (
        f"=== موضوع: {topic['folder']} ===\n"
        f"دسته‌بندی: {topic['category']}\n"
        f"منبع: {topic['source']} ({topic['year']})\n"
        f"لینک سایت: {url}\n\n"
        "--- کپشن پست ---\n"
        f"{caption}\n\n"
        "--- کامنت اول ---\n"
        f"{first_comment}\n"
    )
    path = os.path.join(out_dir, 'کپشن و کامنت.txt')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(body)
    return path


def render_topic_bundle(topic, out_root):
    """رندر کامل یک موضوع: infographic.jpg + grid-square.jpg + story.jpg + کپشن و کامنت.txt."""
    out_dir = os.path.join(out_root, topic['folder'])
    os.makedirs(out_dir, exist_ok=True)

    info_img = render_infographic(topic)
    info_path = os.path.join(out_dir, 'infographic.jpg')
    info_img.save(info_path, 'JPEG', quality=94, optimize=True)

    grid_img = render_grid_square(topic)
    grid_path = os.path.join(out_dir, 'grid-square.jpg')
    grid_img.save(grid_path, 'JPEG', quality=93, optimize=True)

    story_img = render_story(topic)
    story_path = os.path.join(out_dir, 'story.jpg')
    story_img.save(story_path, 'JPEG', quality=93, optimize=True)

    txt_path = write_caption_file(out_dir, topic)
    return dict(infographic=info_path, grid=grid_path, story=story_path, caption=txt_path)

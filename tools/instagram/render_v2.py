#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""موتور نسل دوم رندر کاروسل و استوری اینستاگرام سرزمین آریان (V2 — Editorial Data Card).

ویژگی‌های طراحی جدید نسبت به نمونه‌های قبلی:
- پس‌زمینهٔ تصویرسازی اختصاصی هر شهر/استان با ویگنت سینمایی و پنل شیشه‌ای مات (Frosted Glass)
- نوار پیشرفت بخش‌بندی‌شده (Segmented Progress Bar) + بج دسته‌بندی بالای اسلاید
- نمودار میله‌ای افقی رتبه‌بندی واقعی (Ranking Bar Chart) با نشان مدال طلا/نقره/برنز
- کارت مقایسهٔ دوطرفه (بیشترین در برابر کمترین) و کارت عدد کلیدی درخشان
- اسلاید آخر استاندارد: سال و دورهٔ آمار + منبع دقیق + یادداشت روش‌شناختی + دعوت به سایت
- لوگوی رسمی سفید سرزمین آریان (logo-light-960.webp) در فوتر + آدرس سایت

اندازه‌ها:
- کاروسل: ۱۰۸۰×۱۳۵۰ (نسبت ۴:۵ استاندارد اینستاگرام)
- استوری: ۱۰۸۰×۱۹۲۰ (نسبت ۹:۱۶)
"""

import os
import re
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1080, 1350
GRID_W, GRID_H = 1080, 1080
STORY_W, STORY_H = 1080, 1920

# پالت هویت بصری سرزمین آریان (نسخهٔ مدرن و پرکنتراست)
NAVY_DEEP = (13, 25, 44)
NAVY_CARD = (16, 30, 52)
NAVY_BOX = (25, 44, 74)
WHITE = (255, 255, 255)
CREAM = (245, 241, 232)
SUB_TEXT = (204, 216, 232)
MUTED_TEXT = (154, 172, 196)

# رنگ‌های تأکید (قابل شخصی‌سازی ملایم برای هر موضوع با حفظ هویت برند)
THEMES = {
    'amber': dict(accent=(238, 152, 46), soft=(255, 192, 102), bar_dim=(62, 92, 132)),
    'coral': dict(accent=(242, 114, 62), soft=(255, 162, 120), bar_dim=(66, 90, 128)),
    'emerald': dict(accent=(56, 189, 142), soft=(126, 224, 186), bar_dim=(52, 94, 124)),
    'turquoise': dict(accent=(56, 178, 206), soft=(124, 216, 236), bar_dim=(56, 92, 132)),
    'gold': dict(accent=(244, 180, 54), soft=(255, 212, 112), bar_dim=(64, 92, 130)),
    'copper': dict(accent=(232, 134, 68), soft=(248, 178, 122), bar_dim=(64, 92, 130)),
}

MEDAL_COLORS = {
    1: (244, 185, 66),   # طلایی
    2: (203, 213, 225),  # نقره‌ای
    3: (217, 138, 84),   # برنزی
}

FONT_BOLD = 'wp-content/themes/sarzaminaryan-child/assets/fonts/og/Vazirmatn-Bold.ttf'
LOGO_LIGHT = 'wp-content/themes/sarzaminaryan-child/assets/img/logo-light-960.webp'

_RESHAPER = arabic_reshaper.ArabicReshaper({
    'delete_harakat': False,
    'support_ligatures': True,
})
_FONT_CACHE = {}
_LOGO_CACHE = {}

PUNCT_ONLY = re.compile(r'^[،؛:.,!?»«"\'()\-–—]+$')
FA_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')


def to_fa_digits(text):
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


def _norm(text):
    return re.sub(r'[\u200c\u200f\u200e\u0640،؛:.,!?«»"\'()\-–—]', '', str(text)).strip()


def _theme(post):
    return THEMES.get(post.get('theme', 'amber'), THEMES['amber'])


def _build_kw_set(post):
    raw = list(post.get('keywords') or [])
    base = [
        'سومار', 'اهواز', 'زابل', 'مشهد', 'رفسنجان', 'مازندران', 'ساری',
        'سردشت', 'زنجان', 'کرمان', 'خوزستان', 'سیستان و بلوچستان', 'تهران',
        'آذربایجان غربی', 'کرمانشاه', 'گیلان', 'کردستان', 'یزد', 'اصفهان',
        'ایران', 'رتبه اول', 'کم‌جمعیت‌ترین', 'پرباران‌ترین', 'آلوده‌ترین',
        'گرم‌ترین', 'فرونشست', 'المپیک', 'پسته', 'یونسکو', 'مترو', 'فرودگاه',
        'مشارکت اقتصادی زنان', 'درجه', 'میلی‌متر', 'نفر', 'مدال طلا',
    ]
    kws = [k for k in (raw + base) if k]
    kw_norm = {_norm(k) for k in kws if _norm(k)}
    multi = sorted([k for k in kws if ' ' in _norm(k)], key=len, reverse=True)
    return kw_norm, multi


def _chunks_of(text, multiword):
    placeholders = {}
    out = str(text)
    for idx, phrase in enumerate(multiword):
        pattern = r'(?<![\u0600-\u06FF\u200c])' + re.escape(phrase).replace('\\ ', r'[\s\u200c]+') + r'(?![\u0600-\u06FF\u200c])'
        key = f'\x00{idx}\x00'

        def repl(m, key=key):
            placeholders[key] = m.group(0)
            return key

        out = re.sub(pattern, repl, out)

    chunks = []
    for raw in re.findall(r'\x00\d+\x00|[^\s\x00]+', out):
        piece = placeholders.get(raw, raw)
        if PUNCT_ONLY.match(piece) and chunks:
            chunks[-1] += piece
        else:
            chunks.append(piece)
    return chunks


def _is_kw(chunk, kw_norm):
    clean = _norm(chunk)
    if not clean:
        return False
    if clean in kw_norm:
        return True
    return any(clean.startswith(k) and 0 < len(clean) - len(k) <= 2 for k in kw_norm if len(k) > 3)


def _layout_lines(draw, text, max_w, fnt, multiword):
    lines, cur, cur_w = [], [], 0.0
    space = draw.textlength(' ', font=fnt)
    for ch in _chunks_of(text, multiword):
        w = draw.textlength(fa(ch), font=fnt)
        add = w if not cur else w + space
        if not cur or cur_w + add <= max_w:
            cur.append(ch)
            cur_w += add
        else:
            lines.append(cur)
            cur, cur_w = [ch], w
    if cur:
        lines.append(cur)
    return lines


def draw_paragraph(draw, x_right, y, text, fill, max_w, start=44, min_size=24,
                   spacing=14, max_lines=5, kw_fill=None, post=None, center_x=None):
    """رندر پاراگراف فارسی راست‌به‌چپ با هایلایت کلمات کلیدی و شکست خودکار سطر."""
    kw_norm, multi = _build_kw_set(post or {})
    size = start
    fnt = font(size)
    lines = _layout_lines(draw, text, max_w, fnt, multi)
    while size > min_size:
        fnt = font(size)
        lines = _layout_lines(draw, text, max_w, fnt, multi)
        space = draw.textlength(' ', font=fnt)
        over = any(
            sum(draw.textlength(fa(c), font=fnt) for c in ln) + space * max(len(ln) - 1, 0) > max_w
            for ln in lines
        )
        if not over and len(lines) <= max_lines:
            break
        size -= 2

    fnt = font(size)
    lines = _layout_lines(draw, text, max_w, fnt, multi)
    space = draw.textlength(' ', font=fnt)
    for ln in lines:
        line_w = sum(draw.textlength(fa(c), font=fnt) for c in ln) + space * max(len(ln) - 1, 0)
        x = (center_x + line_w / 2) if center_x is not None else x_right
        for ch in ln:
            val = fa(ch)
            w = draw.textlength(val, font=fnt)
            x -= w
            col = kw_fill if (kw_fill and _is_kw(ch, kw_norm)) else fill
            # سایهٔ بسیار ظریف پشت متن برای خوانایی عالی روی شیشهٔ واقعی
            draw.text((x, y + 2), val, font=fnt, fill=(4, 10, 22, 165))
            draw.text((x, y), val, font=fnt, fill=col)
            x -= space
        y += int(fnt.size * 1.18) + spacing
    return y


def _fit_latin(draw, text, max_w, start=34, min_size=18):
    size = start
    while size > min_size and draw.textlength(text, font=font(size)) > max_w:
        size -= 2
    return font(size)


def _fit_fa_single(draw, text, max_w, start=46, min_size=20):
    size = start
    val = fa(text)
    while size > min_size and draw.textlength(val, font=font(size)) > max_w:
        size -= 2
    return font(size)


def _cover_resize(im, tw, th):
    sw, sh = im.size
    scale = max(tw / sw, th / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    im = im.resize((nw, nh), Image.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return im.crop((left, top, left + tw, top + th))


def _load_logo():
    if LOGO_LIGHT not in _LOGO_CACHE:
        _LOGO_CACHE[LOGO_LIGHT] = Image.open(LOGO_LIGHT).convert('RGBA')
    return _LOGO_CACHE[LOGO_LIGHT]


def make_canvas(bg_path, accent, card_rect=(56, 136, 1024, 1142), size=(W, H)):
    """ساخت پس‌زمینهٔ سینمایی + ویگنت + پنل شیشه‌ای واقعی (True Glassmorphism) با انعکاس نور و سایهٔ سه‌بعدی."""
    cw, ch = size
    if bg_path and os.path.exists(bg_path):
        base = _cover_resize(Image.open(bg_path).convert('RGB'), cw, ch)
    else:
        base = Image.new('RGB', (cw, ch), NAVY_DEEP)

    # ویگنت نرم فقط بالا و پایین (تا تصویر اصلی در وسط زنده و درخشان پشت شیشه پیدا باشد)
    scrim = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(0, 220):
        a = int(165 * (1 - y / 220) ** 1.35)
        sd.line([(0, y), (cw, y)], fill=(6, 14, 28, a))
    for y in range(ch - 270, ch):
        t = (y - (ch - 270)) / 270
        a = int(205 * (t ** 1.25))
        sd.line([(0, y), (cw, y)], fill=(6, 14, 28, a))
    img = Image.alpha_composite(base.convert('RGBA'), scrim)

    if card_rect is not None:
        x0, y0, x1, y1 = card_rect
        pw, ph = x1 - x0, y1 - y0
        rad = 36

        # ۱. سایهٔ نرم سه‌بعدی پشت پنل شیشه‌ای تا حس شناور بودن روی تصویر ایجاد شود
        shadow = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle(
            [x0 + 4, y0 + 16, x1 + 4, y1 + 22], radius=rad + 4, fill=(3, 8, 18, 140)
        )
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=24))
        img = Image.alpha_composite(img, shadow)

        # ۲. مات‌شدگی واقعی شیشه روی تصویر زنده (با تقویت ملایم رنگ تا نور غروب/دریا از پشت شیشه بتابد)
        vivid_crop = base.crop((x0, y0, x1, y1))
        vivid_crop = ImageEnhance.Color(vivid_crop).enhance(1.28)
        vivid_crop = ImageEnhance.Brightness(vivid_crop).enhance(1.04)
        frosted = vivid_crop.filter(ImageFilter.GaussianBlur(radius=22)).convert('RGBA')

        # ۳. لایهٔ شیشه‌ای نیمه‌شفاف با گرادیان عمودی + انعکاس مورب نور (Specular Glass Sheen)
        glass_tint = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glass_tint)
        for gy in range(ph):
            t = gy / max(ph - 1, 1)
            # بالا کمی روشن‌تر و شیشه‌ای‌تر، پایین کمی عمیق‌تر برای خوانایی
            a = int(112 + 46 * (t ** 0.9))
            gd.line([(0, gy), (pw, gy)], fill=(10, 22, 42, a))

        # بازتاب نور مورب روی شیشه (Diagonal Specular Reflection)
        sheen = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
        shd = ImageDraw.Draw(sheen)
        shd.polygon([(0, 0), (int(pw * 0.68), 0), (int(pw * 0.24), int(ph * 0.56)), (0, int(ph * 0.36))],
                    fill=(255, 255, 255, 34))
        shd.polygon([(int(pw * 0.78), 0), (pw, 0), (int(pw * 0.58), int(ph * 0.42)), (int(pw * 0.46), int(ph * 0.42))],
                    fill=(255, 255, 255, 20))
        # درخشش بسیار نرم لبه بالایی شیشه
        for gy in range(0, 72):
            a = int(34 * (1 - gy / 72) ** 1.8)
            shd.line([(0, gy), (pw, gy)], fill=(255, 255, 255, a))
        sheen = sheen.filter(ImageFilter.GaussianBlur(radius=26))

        glass_pane = Image.alpha_composite(frosted, glass_tint)
        glass_pane = Image.alpha_composite(glass_pane, sheen)

        # ۴. سایهٔ بسیار لطیف نقشه ایران و گرید بسیار ظریف درون شیشه
        deco = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
        dd = ImageDraw.Draw(deco)
        step = 96
        for gx in range(step, pw, step):
            dd.line([(gx, 24), (gx, ph - 24)], fill=(255, 255, 255, 11), width=1)
        for gy in range(step, ph, step):
            dd.line([(24, gy), (pw - 24, gy)], fill=(255, 255, 255, 11), width=1)

        logo = _load_logo()
        map_crop = logo.crop((0, 0, int(logo.width * 0.47), logo.height))
        mw = 340
        mh = int(map_crop.height * (mw / map_crop.width))
        map_crop = map_crop.resize((mw, mh), Image.LANCZOS)
        tint = Image.new('RGBA', (mw, mh), (255, 255, 255, 0))
        tint.putalpha(map_crop.getchannel('A').point(lambda v: v * 15 // 255))
        deco.paste(tint, (24, ph - mh - 20), tint)
        glass_pane = Image.alpha_composite(glass_pane, deco)

        # ۵. اعمال ماسک گوشه‌گرد و الصاق پنل شیشه‌ای روی تصویر
        mask = Image.new('L', (pw, ph), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw, ph], radius=rad, fill=255)
        img.paste(glass_pane, (x0, y0), mask)

        # ۶. لبهٔ دوتایی شیشه‌ای (Inner White Specular Rim + Subtle Accent Bevel)
        rim = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rim)
        # قاب بیرونی ظریف با رنگ تأکید
        rd.rounded_rectangle([x0, y0, x1, y1], radius=rad, outline=(*accent, 115), width=2)
        # حاشیهٔ درخشنده سفید شیشه (Glass Specular Edge)
        rd.rounded_rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], radius=rad - 2,
                             outline=(255, 255, 255, 115), width=2)
        # خط درخشش تیز روی لبه بالایی شیشه (Top Rim Light)
        rd.line([(x0 + rad + 12, y0 + 3), (x1 - rad - 12, y0 + 3)], fill=(255, 255, 255, 195), width=2)
        # خط درخشش ظریف روی لبه چپ شیشه
        rd.line([(x0 + 3, y0 + rad + 12), (x0 + 3, y0 + int(ph * 0.48))], fill=(255, 255, 255, 130), width=2)
        # نوار تأکید رنگی کوتاه بالای پنل
        rd.rounded_rectangle([x1 - 210, y0 + 3, x1 - 48, y0 + 10], radius=4, fill=(*accent, 245))
        img = Image.alpha_composite(img, rim)

    return img


def draw_chrome(img, idx, total, category_badge, accent, is_last=False):
    """نوار پیشرفت بالای اسلاید + بج دسته + لوگوی رسمی سفید + آدرس سایت + نشانگر ورق زدن."""
    overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # بج دسته‌بندی (بالا-راست)
    cat_fnt = font(26)
    cat_txt = fa(category_badge)
    cw = int(d.textlength(cat_txt, font=cat_fnt)) + 44
    d.rounded_rectangle([W - 56 - cw, 50, W - 56, 102], radius=26,
                        fill=(14, 27, 48, 210), outline=(*accent, 190), width=2)
    d.text((W - 56 - cw // 2, 76), cat_txt, font=cat_fnt, fill=CREAM, anchor='mm')

    # نوار پیشرفت بخش‌بندی‌شده + شمارهٔ اسلاید (بالا-چپ)
    counter = fa(f'{to_fa_digits(idx)} / {to_fa_digits(total)}')
    d.text((62, 76), counter, font=font(28), fill=CREAM, anchor='lm')
    seg_x0 = 166
    seg_w = 34
    seg_gap = 9
    for s in range(1, total + 1):
        sx = seg_x0 + (s - 1) * (seg_w + seg_gap)
        col = (*accent, 255) if s <= idx else (255, 255, 255, 70)
        h_bar = 8 if s == idx else 6
        d.rounded_rectangle([sx, 76 - h_bar // 2, sx + seg_w, 76 + h_bar // 2], radius=4, fill=col)

    # فوتر: آدرس سایت + نشانگر ورق زدن (پایین-چپ)
    d.text((64, H - 104), 'sarzaminaryan.ir', font=font(30), fill=WHITE, anchor='la')
    if not is_last:
        cue_txt = fa('ورق بزن')
        cue_fnt = font(24)
        tw = int(d.textlength(cue_txt, font=cue_fnt))
        px0, py0, px1, py1 = 64, H - 56, 64 + tw + 56, H - 18
        d.rounded_rectangle([px0, py0, px1, py1], radius=19,
                            fill=(*accent, 42), outline=(*accent, 180), width=2)
        d.text((px1 - 18, (py0 + py1) // 2), cue_txt, font=cue_fnt, fill=CREAM, anchor='rm')
        # پیکان برداری سمت چپ (بدون اتکا به گلیف فونت!)
        ax = px0 + 22
        ay = (py0 + py1) // 2
        d.line([(ax + 12, ay), (ax, ay)], fill=accent, width=3)
        d.line([(ax + 6, ay - 6), (ax, ay), (ax + 6, ay + 6)], fill=accent, width=3)
    else:
        d.text((64, H - 52), fa('ذخیره کن و برای دوستت بفرست'), font=font(24), fill=SUB_TEXT, anchor='la')

    img = Image.alpha_composite(img, overlay)

    # لوگوی رسمی سفید سرزمین آریان (پایین-راست)
    logo = _load_logo()
    lw = 240
    lh = int(logo.height * (lw / logo.width))
    logo_r = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(logo_r, (W - 60 - lw, H - 30 - lh), logo_r)
    return img.convert('RGB')


def _draw_pill(draw, x_right, y, text, accent, fill_alpha=36, text_col=None, fsize=28, pad_x=28, h=52):
    fnt = font(fsize)
    val = fa(text)
    tw = int(draw.textlength(val, font=fnt)) + pad_x * 2
    draw.rounded_rectangle([x_right - tw, y, x_right, y + h], radius=h // 2,
                           fill=(*accent, fill_alpha), outline=(*accent, 210), width=2)
    draw.text((x_right - tw // 2, y + h // 2), val, font=fnt, fill=text_col or WHITE, anchor='mm')
    return tw


# ==================== اسلاید ۱: کاور قلاب‌دار ====================

def slide_cover(post, bg_path, idx, total):
    th = _theme(post)
    accent, soft = th['accent'], th['soft']
    img = make_canvas(bg_path, accent)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    x_r = 964
    max_w = 848
    y = 186

    # کیکر
    _draw_pill(d, x_r, y, post.get('kicker', 'آیا می‌دانستید؟'), accent, fill_alpha=52, text_col=soft, fsize=30, h=54)
    y += 88

    # تیتر اصلی
    y = draw_paragraph(d, x_r, y, post['cover_title'], WHITE, max_w,
                       start=76, min_size=48, spacing=14, max_lines=4, kw_fill=soft, post=post)
    y += 18

    # زیرتیتر
    y = draw_paragraph(d, x_r, y, post['cover_sub'], SUB_TEXT, max_w,
                       start=36, min_size=26, spacing=10, max_lines=3, kw_fill=soft, post=post)

    # باکس معما / عدد قلاب‌دار
    by = max(y + 34, 710)
    by = min(by, 830)
    bh = 190
    d.rounded_rectangle([112, by, x_r, by + bh], radius=28,
                        fill=(*accent, 235))
    # بخش عدد قلاب (سمت چپ باکس)
    badge = post.get('cover_stat', '؟')
    bfnt = _fit_fa_single(d, badge, 240, start=66, min_size=34)
    d.rounded_rectangle([136, by + 26, 386, by + bh - 26], radius=22,
                        fill=(14, 27, 48, 225))
    d.text((261, by + bh // 2), fa(badge), font=bfnt, fill=soft, anchor='mm')

    # متن پرسش (سمت راست باکس)
    d.text((x_r - 32, by + 34), fa('سؤال امروز'), font=font(30), fill=NAVY_DEEP, anchor='ra')
    draw_paragraph(d, x_r - 32, by + 84, post['question'], WHITE, 510,
                   start=38, min_size=26, spacing=8, max_lines=2)

    # تگ‌های موضوعی پایین پنل
    tags = post.get('tags') or []
    ty = by + bh + 34
    if tags and ty + 48 < 1118:
        cx = x_r
        for tag in tags[:3]:
            tw = _draw_pill(d, cx, ty, tag, accent, fill_alpha=24, text_col=CREAM, fsize=24, pad_x=22, h=46)
            cx -= tw + 14

    img = Image.alpha_composite(img, ov)
    return draw_chrome(img, idx, total, post['category_badge'], accent)


# ==================== اسلاید ۲ و ۳: سرنخ + کارت عدد ====================

def slide_clue(post, clue, clue_num, clue_total, bg_path, idx, total):
    th = _theme(post)
    accent, soft = th['accent'], th['soft']
    img = make_canvas(bg_path, accent)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    x_r = 964
    max_w = 848
    y = 186

    _draw_pill(d, x_r, y, f"سرنخ {to_fa_digits(clue_num)} از {to_fa_digits(clue_total)} · {clue['label']}",
               accent, fill_alpha=46, text_col=soft, fsize=28, h=52)
    y += 88

    y = draw_paragraph(d, x_r, y, clue['title'], WHITE, max_w,
                       start=64, min_size=42, spacing=14, max_lines=3, kw_fill=soft, post=post)
    y += 22

    y = draw_paragraph(d, x_r, y, clue['body'], SUB_TEXT, max_w,
                       start=38, min_size=26, spacing=14, max_lines=5, kw_fill=soft, post=post)

    # کارت عدد/مقایسهٔ برجسته در بخش پایینی پنل
    hl = clue.get('highlight')
    if hl:
        cy = max(y + 34, 770)
        cy = min(cy, 856)
        ch = 228
        d.rounded_rectangle([112, cy, x_r, cy + ch], radius=28,
                            fill=(12, 26, 50, 138), outline=(255, 255, 255, 95), width=2)
        # برچسب بالا
        d.text((x_r - 36, cy + 28), fa(hl['label']), font=font(28), fill=soft, anchor='ra')
        # عدد/عبارت کلیدی وسط
        vfnt = _fit_fa_single(d, hl['value'], max_w - 72, start=72, min_size=34)
        d.text((W // 2, cy + 118), fa(hl['value']), font=vfnt, fill=WHITE, anchor='mm')
        # توضیح کوتاه پایین
        if hl.get('sub'):
            sfnt = _fit_fa_single(d, hl['sub'], max_w - 72, start=28, min_size=20)
            d.text((W // 2, cy + 184), fa(hl['sub']), font=sfnt, fill=SUB_TEXT, anchor='mm')

    img = Image.alpha_composite(img, ov)
    return draw_chrome(img, idx, total, post['category_badge'], accent)


# ==================== اسلاید ۴: پاسخ + کارت KPI ====================

def slide_answer(post, bg_path, idx, total):
    th = _theme(post)
    accent, soft = th['accent'], th['soft']
    img = make_canvas(bg_path, accent)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    x_r = 964
    max_w = 848
    y = 186

    _draw_pill(d, x_r, y, 'پاسخ معما', accent, fill_alpha=68, text_col=WHITE, fsize=30, h=54)
    y += 86

    # نام شهر / استان
    y = draw_paragraph(d, x_r, y, post['answer'], WHITE, max_w,
                       start=104, min_size=62, spacing=10, max_lines=2)
    y += 10
    y = draw_paragraph(d, x_r, y, post['answer_sub'], soft, max_w,
                       start=40, min_size=28, spacing=10, max_lines=2)

    # کارت عدد کلیدی درخشان (ارتفاع پویا متناسب با خطوط stat_note تا هیچ متنی از کادر نزند بیرون)
    note_size = 28
    while note_size > 21:
        _nf = font(note_size)
        _nl = _layout_lines(d, post['stat_note'], max_w - 80, _nf, [])
        if len(_nl) <= 3:
            break
        note_size -= 2
    _nf = font(note_size)
    _nl = _layout_lines(d, post['stat_note'], max_w - 80, _nf, [])
    note_h = len(_nl) * (int(note_size * 1.38) + 8)
    ch = max(390, 290 + note_h + 26)
    cy = max(y + 28, 530)
    cy = min(cy, 1044 - ch)
    d.rounded_rectangle([112, cy, x_r, cy + ch], radius=32,
                        fill=(12, 26, 50, 148), outline=(255, 255, 255, 115), width=2)
    # نوار تزئینی بالای کارت عدد
    d.rounded_rectangle([W // 2 - 110, cy + 16, W // 2 + 110, cy + 23], radius=4, fill=(*accent, 255))

    vfnt = _fit_fa_single(d, post['stat_value'], max_w - 80, start=112, min_size=48)
    d.text((W // 2, cy + 126), fa(post['stat_value']), font=vfnt, fill=soft, anchor='mm')

    ufnt = _fit_fa_single(d, post['stat_unit'], max_w - 80, start=38, min_size=24)
    d.text((W // 2, cy + 228), fa(post['stat_unit']), font=ufnt, fill=WHITE, anchor='mm')

    # خط جداکننده
    d.line([(200, cy + 272), (W - 200, cy + 272)], fill=(255, 255, 255, 45), width=2)
    draw_paragraph(d, x_r - 40, cy + 290, post['stat_note'], SUB_TEXT, max_w - 80,
                   start=28, min_size=21, spacing=8, max_lines=3, center_x=W // 2)

    # نشان اطمینان پایین پنل
    d.text((W // 2, 1084), fa('منبع و سال دقیق آمار در برگهٔ آخر درج شده است'),
           font=font(26), fill=MUTED_TEXT, anchor='mm')

    img = Image.alpha_composite(img, ov)
    return draw_chrome(img, idx, total, post['category_badge'], accent)


# ==================== اسلاید ۵ (و ۶ اختیاری): نمودار میله‌ای رتبه‌بندی ====================

def slide_ranking(post, chart, bg_path, idx, total):
    """نمودار افقی رتبه‌بندی با مدال‌های طلا/نقره/برنز و میله‌های تناسبی."""
    th = _theme(post)
    accent, soft, bar_dim = th['accent'], th['soft'], th['bar_dim']
    img = make_canvas(bg_path, accent)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    x_r = 964
    max_w = 848
    y = 182

    _draw_pill(d, x_r, y, chart.get('kicker', 'رتبه‌بندی واقعی'), accent, fill_alpha=52, text_col=soft, fsize=28, h=50)
    y += 74

    y = draw_paragraph(d, x_r, y, chart['title'], WHITE, max_w,
                       start=54, min_size=34, spacing=10, max_lines=2, kw_fill=soft, post=post)
    if chart.get('subtitle'):
        y = draw_paragraph(d, x_r, y + 4, chart['subtitle'], SUB_TEXT, max_w,
                           start=28, min_size=22, spacing=6, max_lines=2)

    rows = chart['rows']
    n = len(rows)
    y_start = max(y + 24, 410)
    y_end = 1046
    avail = y_end - y_start
    gap = 16 if n <= 5 else 12
    row_h = min(114, max(82, (avail - gap * (n - 1)) // max(n, 1)))

    max_num = max((float(r['num']) for r in rows if r.get('num') is not None), default=1.0)
    if max_num <= 0:
        max_num = 1.0

    for i, r in enumerate(rows):
        ry = y_start + i * (row_h + gap)
        highlight = bool(r.get('highlight'))
        box_fill = (*accent, 52) if highlight else (14, 28, 52, 128)
        box_out = (*accent, 235) if highlight else (255, 255, 255, 78)
        d.rounded_rectangle([112, ry, x_r, ry + row_h], radius=20,
                            fill=box_fill, outline=box_out, width=3 if highlight else 2)

        # نشان رتبه (سمت راست) — طلا/نقره/برنز فقط برای رتبه‌های واقعی ۱، ۲، ۳
        rank_txt = str(r.get('rank', to_fa_digits(i + 1)))
        medal_by_rank = {'۱': MEDAL_COLORS[1], '۲': MEDAL_COLORS[2], '۳': MEDAL_COLORS[3]}
        medal_col = medal_by_rank.get(rank_txt, (74, 102, 138))
        cx, cy_m = x_r - 44, ry + row_h // 2
        rad = 26
        d.ellipse([cx - rad, cy_m - rad, cx + rad, cy_m + rad], fill=(*medal_col, 255))
        rfnt = _fit_fa_single(d, rank_txt, 42, start=28, min_size=18)
        r_fg = NAVY_DEEP if rank_txt in medal_by_rank else WHITE
        d.text((cx, cy_m), fa(rank_txt), font=rfnt, fill=r_fg, anchor='mm')

        # ردیف بالا درون باکس: نام مکان (راست) + مقدار (چپ)
        top_text_y = ry + 16
        val_txt = r['value']
        vfnt = _fit_fa_single(d, val_txt, 290, start=30, min_size=20)
        d.text((136, top_text_y), fa(val_txt), font=vfnt, fill=soft if highlight else WHITE, anchor='la')

        label_max_w = (x_r - 92) - (136 + int(d.textlength(fa(val_txt), font=vfnt)) + 20)
        lfnt = _fit_fa_single(d, r['label'], max(220, label_max_w), start=32, min_size=22)
        d.text((x_r - 88, top_text_y), fa(r['label']), font=lfnt, fill=WHITE, anchor='ra')

        # میلهٔ افقی پیشرفت (از راست به چپ برای خوانش طبیعی فارسی!)
        bar_x0 = 136
        bar_x1 = x_r - 88
        bar_y = ry + row_h - 28
        bar_h = 13
        d.rounded_rectangle([bar_x0, bar_y, bar_x1, bar_y + bar_h], radius=7, fill=(255, 255, 255, 28))
        ratio = max(0.06, min(1.0, float(r['num']) / max_num))
        fill_w = max(24, int((bar_x1 - bar_x0) * ratio))
        bar_col = (*accent, 255) if highlight else (*bar_dim, 235)
        d.rounded_rectangle([bar_x1 - fill_w, bar_y, bar_x1, bar_y + bar_h], radius=7, fill=bar_col)

    # پاورقی واحد و سال درون پنل
    if chart.get('footnote'):
        ffnt = _fit_fa_single(d, chart['footnote'], max_w, start=24, min_size=18)
        d.text((x_r, 1082), fa(chart['footnote']), font=ffnt, fill=MUTED_TEXT, anchor='ra')

    img = Image.alpha_composite(img, ov)
    return draw_chrome(img, idx, total, post['category_badge'], accent)


# ==================== اسلاید ۶ (حالت مقایسه دوطرفه بیشترین در برابر کمترین) ====================

def slide_vs(post, vs, bg_path, idx, total):
    th = _theme(post)
    accent, soft = th['accent'], th['soft']
    img = make_canvas(bg_path, accent)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    x_r = 964
    max_w = 848
    y = 186

    _draw_pill(d, x_r, y, vs.get('kicker', 'مقایسهٔ شگفت‌انگیز'), accent, fill_alpha=52, text_col=soft, fsize=28, h=50)
    y += 78

    y = draw_paragraph(d, x_r, y, vs['title'], WHITE, max_w,
                       start=58, min_size=38, spacing=12, max_lines=2, kw_fill=soft, post=post)

    # دو کارت کنار هم: سمت راست (برتر/شاخص) و سمت چپ (مقابل/مقایسه)
    cy = max(y + 34, 420)
    ch = 360
    gap = 26
    card_w = (max_w - gap) // 2
    right_box = (x_r - card_w, cy, x_r, cy + ch)
    left_box = (112, cy, 112 + card_w, cy + ch)

    # کارت راست (تأکید نارنجی/طلایی)
    r_data = vs['right']
    d.rounded_rectangle(right_box, radius=28, fill=(*accent, 42), outline=(*accent, 235), width=4)
    rx_mid = (right_box[0] + right_box[2]) // 2
    d.text((rx_mid, cy + 44), fa(r_data['tag']), font=font(26), fill=soft, anchor='mm')
    nfnt = _fit_fa_single(d, r_data['place'], card_w - 36, start=44, min_size=26)
    d.text((rx_mid, cy + 108), fa(r_data['place']), font=nfnt, fill=WHITE, anchor='mm')
    vfnt = _fit_fa_single(d, r_data['value'], card_w - 36, start=70, min_size=34)
    d.text((rx_mid, cy + 216), fa(r_data['value']), font=vfnt, fill=soft, anchor='mm')
    ufnt = _fit_fa_single(d, r_data['unit'], card_w - 36, start=26, min_size=18)
    d.text((rx_mid, cy + 296), fa(r_data['unit']), font=ufnt, fill=CREAM, anchor='mm')

    # کارت چپ (مقایسه شیشه‌ای سرد)
    l_data = vs['left']
    d.rounded_rectangle(left_box, radius=28, fill=(14, 28, 52, 132), outline=(255, 255, 255, 95), width=2)
    lx_mid = (left_box[0] + left_box[2]) // 2
    d.text((lx_mid, cy + 44), fa(l_data['tag']), font=font(26), fill=SUB_TEXT, anchor='mm')
    nfnt2 = _fit_fa_single(d, l_data['place'], card_w - 36, start=44, min_size=26)
    d.text((lx_mid, cy + 108), fa(l_data['place']), font=nfnt2, fill=WHITE, anchor='mm')
    vfnt2 = _fit_fa_single(d, l_data['value'], card_w - 36, start=70, min_size=34)
    d.text((lx_mid, cy + 216), fa(l_data['value']), font=vfnt2, fill=WHITE, anchor='mm')
    ufnt2 = _fit_fa_single(d, l_data['unit'], card_w - 36, start=26, min_size=18)
    d.text((lx_mid, cy + 296), fa(l_data['unit']), font=ufnt2, fill=SUB_TEXT, anchor='mm')

    # بج نسبت اختلاف وسط
    if vs.get('ratio_badge'):
        rb_y = cy + ch + 30
        rfnt = _fit_fa_single(d, vs['ratio_badge'], max_w - 60, start=34, min_size=22)
        bw = int(d.textlength(fa(vs['ratio_badge']), font=rfnt)) + 64
        d.rounded_rectangle([W // 2 - bw // 2, rb_y, W // 2 + bw // 2, rb_y + 62], radius=31,
                            fill=(*accent, 235))
        d.text((W // 2, rb_y + 31), fa(vs['ratio_badge']), font=rfnt, fill=WHITE, anchor='mm')
        note_y = rb_y + 88
    else:
        note_y = cy + ch + 40

    # جمع‌بندی تحلیلی کوتاه
    if vs.get('takeaway'):
        draw_paragraph(d, x_r, note_y, vs['takeaway'], SUB_TEXT, max_w,
                       start=32, min_size=23, spacing=10, max_lines=4, kw_fill=soft, post=post)

    img = Image.alpha_composite(img, ov)
    return draw_chrome(img, idx, total, post['category_badge'], accent)


# ==================== اسلاید ۷ (برگه آخر): سال + منبع + سلب مسئولیت + دعوت به سایت ====================

def slide_final(post, bg_path, idx, total):
    th = _theme(post)
    accent, soft = th['accent'], th['soft']
    img = make_canvas(bg_path, accent)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    x_r = 964
    max_w = 848
    y = 180

    _draw_pill(d, x_r, y, 'برگهٔ آخر · سال، منبع و دعوت به سایت', accent, fill_alpha=56, text_col=soft, fsize=26, h=50)
    y += 74

    # تیتر کوتاه
    y = draw_paragraph(d, x_r, y, post.get('final_title', 'شناسنامهٔ آماری این پست'), WHITE, max_w,
                       start=50, min_size=34, spacing=8, max_lines=2)
    y += 18

    # جعبه ۱: سال و دورهٔ آمار
    box1_h = 112
    d.rounded_rectangle([112, y, x_r, y + box1_h], radius=22,
                        fill=(14, 28, 52, 138), outline=(255, 255, 255, 92), width=2)
    d.text((x_r - 28, y + 20), fa('سال و دورهٔ آمار'), font=font(24), fill=soft, anchor='ra')
    yfnt = _fit_fa_single(d, post['data_year'], max_w - 56, start=34, min_size=22)
    d.text((x_r - 28, y + 60), fa(post['data_year']), font=yfnt, fill=WHITE, anchor='ra')
    y += box1_h + 18

    # جعبه ۲: منبع دقیق آمار
    box2_h = 152
    d.rounded_rectangle([112, y, x_r, y + box2_h], radius=22,
                        fill=(14, 28, 52, 138), outline=(255, 255, 255, 92), width=2)
    d.text((x_r - 28, y + 20), fa('منبع آمار و مرجع بررسی'), font=font(24), fill=soft, anchor='ra')
    draw_paragraph(d, x_r - 28, y + 58, post['data_source'], WHITE, max_w - 56,
                   start=29, min_size=21, spacing=8, max_lines=3)
    y += box2_h + 18

    # جعبه ۳: یادداشت روش‌شناختی / سلب مسئولیت
    box3_h = 166
    d.rounded_rectangle([112, y, x_r, y + box3_h], radius=22,
                        fill=(*accent, 26), outline=(*accent, 130), width=2)
    d.text((x_r - 28, y + 18), fa('یادداشت روش‌شناختی'), font=font(23), fill=soft, anchor='ra')
    draw_paragraph(d, x_r - 28, y + 54, post['disclaimer'], SUB_TEXT, max_w - 56,
                   start=25, min_size=19, spacing=8, max_lines=4)
    y += box3_h + 22

    # جعبه ۴: دعوت به سایت (هدف اصلی سایت و پیج یکی است!)
    cta_h = 178
    cta_y = min(y, 1114 - cta_h)
    d.rounded_rectangle([112, cta_y, x_r, cta_y + cta_h], radius=26, fill=(*accent, 245))
    d.text((x_r - 32, cta_y + 24), fa(post.get('cta_title', 'راهنمای کامل این شهر در سایت سرزمین آریان')),
           font=_fit_fa_single(d, post.get('cta_title', 'راهنمای کامل این شهر در سایت سرزمین آریان'), max_w - 64, start=32, min_size=22),
           fill=WHITE, anchor='ra')
    # باکس آدرس سایت
    d.rounded_rectangle([144, cta_y + 76, x_r - 32, cta_y + 128], radius=14, fill=(14, 27, 48, 225))
    url_txt = post['cta_url']
    d.text((W // 2, cta_y + 102), url_txt, font=_fit_latin(d, url_txt, max_w - 100, start=30, min_size=18),
           fill=soft, anchor='mm')
    d.text((W // 2, cta_y + 154), fa('نام شهرت را کامنت کن تا پست بعدی دربارهٔ شهر تو باشد!'),
           font=font(23), fill=NAVY_DEEP, anchor='mm')

    img = Image.alpha_composite(img, ov)
    return draw_chrome(img, idx, total, post['category_badge'], accent, is_last=True)


# ==================== پست تک‌عکسی اینفوگرافیک (۱۰۸۰×۱۳۵۰) ====================

def render_single_post(post, bg_path, out_path):
    """ساخت پست تک‌عکسی پرضرب (مناسب ذخیره و اشتراک سریع در استوری و دایرکت).

    دو چیدمان پشتیبانی می‌شود:
    - layout='vs': مقایسهٔ دوقطبی تکان‌دهنده (بیشترین در برابر کمترین) + نسبت اختلاف + سال و منبع
    - layout='ranking': نمودار میله‌ای افقی رتبه‌بندی + نکتهٔ تکمیلی + سال و منبع
    """
    th = _theme(post)
    accent, soft, bar_dim = th['accent'], th['soft'], th['bar_dim']
    img = make_canvas(bg_path, accent, card_rect=(56, 118, 1024, 1146))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # نوار بالا: بج دسته‌بندی (راست) + نشان تک‌برگ (چپ)
    cat_fnt = font(26)
    cat_txt = fa(post['category_badge'])
    cw = int(d.textlength(cat_txt, font=cat_fnt)) + 44
    d.rounded_rectangle([W - 56 - cw, 44, W - 56, 94], radius=25,
                        fill=(14, 27, 48, 215), outline=(*accent, 195), width=2)
    d.text((W - 56 - cw // 2, 69), cat_txt, font=cat_fnt, fill=CREAM, anchor='mm')

    badge_l = fa(post.get('top_tag', 'اینفوگرافیک آمار ایران'))
    bl_fnt = font(24)
    bw = int(d.textlength(badge_l, font=bl_fnt)) + 36
    d.rounded_rectangle([56, 46, 56 + bw, 92], radius=23,
                        fill=(*accent, 42), outline=(*accent, 185), width=2)
    d.text((56 + bw // 2, 69), badge_l, font=bl_fnt, fill=soft, anchor='mm')

    x_r = 964
    max_w = 848
    y = 158

    # کیکر قلاب‌دار
    _draw_pill(d, x_r, y, post.get('kicker', 'آیا می‌دانستید؟'), accent, fill_alpha=56, text_col=soft, fsize=28, h=50)
    y += 74

    # تیتر پرکشش
    y = draw_paragraph(d, x_r, y, post['title'], WHITE, max_w,
                       start=64, min_size=40, spacing=12, max_lines=3, kw_fill=soft, post=post)
    if post.get('subtitle'):
        y = draw_paragraph(d, x_r, y + 6, post['subtitle'], SUB_TEXT, max_w,
                           start=31, min_size=22, spacing=8, max_lines=2, kw_fill=soft, post=post)

    layout = post.get('single_layout', 'vs')
    sy = 1018
    if layout == 'vs':
        vs = post['vs']
        cy = max(y + 16, 404)
        ch = 282
        gap = 24
        card_w = (max_w - gap) // 2
        right_box = (x_r - card_w, cy, x_r, cy + ch)
        left_box = (112, cy, 112 + card_w, cy + ch)

        r_data = vs['right']
        d.rounded_rectangle(right_box, radius=26, fill=(*accent, 46), outline=(*accent, 235), width=4)
        rx_mid = (right_box[0] + right_box[2]) // 2
        d.text((rx_mid, cy + 34), fa(r_data['tag']), font=font(24), fill=soft, anchor='mm')
        d.text((rx_mid, cy + 84), fa(r_data['place']),
               font=_fit_fa_single(d, r_data['place'], card_w - 32, start=40, min_size=24),
               fill=WHITE, anchor='mm')
        d.text((rx_mid, cy + 168), fa(r_data['value']),
               font=_fit_fa_single(d, r_data['value'], card_w - 32, start=74, min_size=34),
               fill=soft, anchor='mm')
        d.text((rx_mid, cy + 238), fa(r_data['unit']),
               font=_fit_fa_single(d, r_data['unit'], card_w - 32, start=24, min_size=18),
               fill=CREAM, anchor='mm')

        l_data = vs['left']
        d.rounded_rectangle(left_box, radius=26, fill=(14, 28, 52, 132), outline=(255, 255, 255, 95), width=2)
        lx_mid = (left_box[0] + left_box[2]) // 2
        d.text((lx_mid, cy + 34), fa(l_data['tag']), font=font(24), fill=SUB_TEXT, anchor='mm')
        d.text((lx_mid, cy + 84), fa(l_data['place']),
               font=_fit_fa_single(d, l_data['place'], card_w - 32, start=40, min_size=24),
               fill=WHITE, anchor='mm')
        d.text((lx_mid, cy + 168), fa(l_data['value']),
               font=_fit_fa_single(d, l_data['value'], card_w - 32, start=74, min_size=34),
               fill=WHITE, anchor='mm')
        d.text((lx_mid, cy + 238), fa(l_data['unit']),
               font=_fit_fa_single(d, l_data['unit'], card_w - 32, start=24, min_size=18),
               fill=SUB_TEXT, anchor='mm')

        by = cy + ch + 18
        if vs.get('ratio_badge'):
            rfnt = _fit_fa_single(d, vs['ratio_badge'], max_w - 50, start=30, min_size=20)
            rbw = int(d.textlength(fa(vs['ratio_badge']), font=rfnt)) + 56
            d.rounded_rectangle([W // 2 - rbw // 2, by, W // 2 + rbw // 2, by + 52], radius=26, fill=(*accent, 240))
            d.text((W // 2, by + 26), fa(vs['ratio_badge']), font=rfnt, fill=WHITE, anchor='mm')
            by += 68
        if vs.get('takeaway'):
            avail_h = sy - by - 12
            t_start = 26 if avail_h >= 105 else 22
            draw_paragraph(d, x_r, by, vs['takeaway'], SUB_TEXT, max_w,
                           start=t_start, min_size=19, spacing=7, max_lines=3, kw_fill=soft, post=post)
    else:
        chart = post['chart']
        rows = chart['rows']
        n = len(rows)
        y_start = max(y + 14, 396)
        y_end = 892
        gap = 10 if n <= 5 else 8
        row_h = min(98, max(72, (y_end - y_start - gap * (n - 1)) // max(n, 1)))
        max_num = max((float(r['num']) for r in rows if r.get('num') is not None), default=1.0) or 1.0
        medal_by_rank = {'۱': MEDAL_COLORS[1], '۲': MEDAL_COLORS[2], '۳': MEDAL_COLORS[3]}

        last_row_bottom = y_start
        for i, r in enumerate(rows):
            ry = y_start + i * (row_h + gap)
            last_row_bottom = ry + row_h
            hl = bool(r.get('highlight'))
            d.rounded_rectangle([112, ry, x_r, ry + row_h], radius=18,
                                fill=(*accent, 54) if hl else (14, 28, 52, 128),
                                outline=(*accent, 235) if hl else (255, 255, 255, 78),
                                width=3 if hl else 2)
            rank_txt = str(r.get('rank', to_fa_digits(i + 1)))
            mcol = medal_by_rank.get(rank_txt, (74, 102, 138))
            cx, cy_m = x_r - 40, ry + row_h // 2
            d.ellipse([cx - 23, cy_m - 23, cx + 23, cy_m + 23], fill=(*mcol, 255))
            d.text((cx, cy_m), fa(rank_txt),
                   font=_fit_fa_single(d, rank_txt, 36, start=25, min_size=16),
                   fill=NAVY_DEEP if rank_txt in medal_by_rank else WHITE, anchor='mm')

            top_ty = ry + 11
            vfnt = _fit_fa_single(d, r['value'], 280, start=27, min_size=18)
            d.text((134, top_ty), fa(r['value']), font=vfnt, fill=soft if hl else WHITE, anchor='la')
            lmax = (x_r - 84) - (134 + int(d.textlength(fa(r['value']), font=vfnt)) + 16)
            lfnt = _fit_fa_single(d, r['label'], max(220, lmax), start=29, min_size=19)
            d.text((x_r - 82, top_ty), fa(r['label']), font=lfnt, fill=WHITE, anchor='ra')

            bx0, bx1 = 134, x_r - 82
            by_b = ry + row_h - 22
            d.rounded_rectangle([bx0, by_b, bx1, by_b + 10], radius=5, fill=(255, 255, 255, 28))
            ratio = max(0.06, min(1.0, float(r['num']) / max_num))
            fw = max(24, int((bx1 - bx0) * ratio))
            d.rounded_rectangle([bx1 - fw, by_b, bx1, by_b + 10], radius=5,
                                fill=(*accent, 255) if hl else (*bar_dim, 235))

        if chart.get('note'):
            draw_paragraph(d, x_r, last_row_bottom + 14, chart['note'], SUB_TEXT, max_w,
                           start=23, min_size=18, spacing=6, max_lines=3)

    # نوار شناسنامهٔ سال + منبع + لینک سایت پایین پنل شیشه‌ای
    d.rounded_rectangle([112, sy, x_r, 1122], radius=20,
                        fill=(12, 24, 46, 158), outline=(255, 255, 255, 90), width=2)
    src_line = f"سال: {post['data_year']}  ·  منبع: {post['data_source']}"
    d.text((x_r - 24, sy + 24), fa(src_line),
           font=_fit_fa_single(d, src_line, max_w - 48, start=22, min_size=15),
           fill=CREAM, anchor='ra')
    disc_line = post.get('short_disclaimer', 'رتبه‌ها فقط در محدوده و دورهٔ ذکرشده معتبرند · ادامهٔ معرفی در سایت')
    d.text((x_r - 24, sy + 62), fa(disc_line),
           font=_fit_fa_single(d, disc_line, max_w - 48, start=20, min_size=14),
           fill=MUTED_TEXT, anchor='ra')

    # فوتر پایین صفحه: لینک + لوگو
    d.text((64, H - 106), post['cta_url'],
           font=_fit_latin(d, post['cta_url'], 560, start=28, min_size=19),
           fill=WHITE, anchor='la')
    d.text((64, H - 54), fa('ذخیره کن و برای دوستت بفرست'), font=font(24), fill=soft, anchor='la')

    img = Image.alpha_composite(img, ov)
    logo = _load_logo()
    lw = 240
    lh = int(logo.height * (lw / logo.width))
    logo_r = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(logo_r, (W - 60 - lw, H - 30 - lh), logo_r)
    img.convert('RGB').save(out_path, quality=93)


# ==================== کاور مربع مخصوص فرم صفحه پروفایل (۱۰۸۰×۱۰۸۰) ====================

def render_square_grid(post, bg_path, out_path):
    """تصویر مربع ۱۰۸۰×۱۰۸۰ مخصوص نظم و زیبایی گرید پروفایل اینستاگرام."""
    th = _theme(post)
    accent, soft = th['accent'], th['soft']
    img = make_canvas(bg_path, accent, card_rect=(64, 118, GRID_W - 64, 912), size=(GRID_W, GRID_H))
    ov = Image.new('RGBA', (GRID_W, GRID_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # بج دسته بالا-راست
    cat_txt = fa(post['category_badge'])
    cat_fnt = font(26)
    cw = int(d.textlength(cat_txt, font=cat_fnt)) + 44
    d.rounded_rectangle([GRID_W - 64 - cw, 42, GRID_W - 64, 92], radius=25,
                        fill=(14, 27, 48, 215), outline=(*accent, 195), width=2)
    d.text((GRID_W - 64 - cw // 2, 67), cat_txt, font=cat_fnt, fill=CREAM, anchor='mm')

    # برچسب نوع پست بالا-چپ (تک‌برگ یا کاروسل)
    kind_lbl = 'پست تک‌برگ' if post.get('kind') == 'single' else 'کاروسل رتبه‌بندی'
    kfnt = font(24)
    kw = int(d.textlength(fa(kind_lbl), font=kfnt)) + 36
    d.rounded_rectangle([64, 44, 64 + kw, 90], radius=23,
                        fill=(*accent, 46), outline=(*accent, 195), width=2)
    d.text((64 + kw // 2, 67), fa(kind_lbl), font=kfnt, fill=soft, anchor='mm')

    # عدد/قلاب غول‌پیکر وسط-بالا (خوانا حتی در نمای ریز پروفایل!)
    g_stat = post.get('grid_stat') or post.get('cover_stat') or 'آیا می‌دانستید؟'
    d.rounded_rectangle([136, 168, GRID_W - 136, 336], radius=28,
                        fill=(*accent, 44), outline=(*accent, 235), width=3)
    d.text((GRID_W // 2, 252), fa(g_stat),
           font=_fit_fa_single(d, g_stat, 760, start=86, min_size=40),
           fill=soft, anchor='mm')

    # تیتر کوتاه و تیز (مرکزچین برای تقارن کامل در گرید پروفایل)
    g_title = post.get('grid_title') or post.get('cover_title') or post.get('title')
    y = draw_paragraph(d, GRID_W - 116, 380, g_title, WHITE, GRID_W - 232,
                       start=64, min_size=38, spacing=14, max_lines=3,
                       kw_fill=soft, post=post, center_x=GRID_W // 2)

    # زیرتیتر کوتاه
    g_sub = post.get('grid_sub') or post.get('question') or ''
    if g_sub:
        draw_paragraph(d, GRID_W - 120, min(y + 18, 724), g_sub, SUB_TEXT, GRID_W - 240,
                       start=32, min_size=22, spacing=8, max_lines=2, center_x=GRID_W // 2)

    # نوار پایینی درون کارت: نام شهر/استان یا دعوت به دیدن پست
    pill_txt = post.get('grid_pill') or 'پست را باز کن و آمار واقعی را ببین'
    pfnt = _fit_fa_single(d, pill_txt, 740, start=30, min_size=20)
    pw = int(d.textlength(fa(pill_txt), font=pfnt)) + 64
    d.rounded_rectangle([GRID_W // 2 - pw // 2, 814, GRID_W // 2 + pw // 2, 874], radius=30, fill=(*accent, 240))
    d.text((GRID_W // 2, 844), fa(pill_txt), font=pfnt, fill=WHITE, anchor='mm')

    # فوتر پایین: سایت + لوگوی رسمی
    d.text((68, GRID_H - 86), 'sarzaminaryan.ir', font=font(30), fill=WHITE, anchor='la')
    d.text((68, GRID_H - 44), fa('آمارترین‌های شهرها و استان‌های ایران'), font=font(22), fill=SUB_TEXT, anchor='la')

    img = Image.alpha_composite(img, ov)
    logo = _load_logo()
    lw = 225
    lh = int(logo.height * (lw / logo.width))
    logo_r = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(logo_r, (GRID_W - 60 - lw, GRID_H - 22 - lh), logo_r)
    img.convert('RGB').save(out_path, quality=93)


# ==================== استوری ۱۰۸۰×۱۹۲۰ ====================

def render_story(post, bg_path, out_path):
    th = _theme(post)
    accent, soft = th['accent'], th['soft']
    img = make_canvas(bg_path, accent, card_rect=(64, 320, STORY_W - 64, 1500), size=(STORY_W, STORY_H))
    ov = Image.new('RGBA', (STORY_W, STORY_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # لوگو بالای استوری
    logo = _load_logo()
    lw = 300
    lh = int(logo.height * (lw / logo.width))
    logo_r = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(logo_r, ((STORY_W - lw) // 2, 130), logo_r)

    x_r = STORY_W - 112
    max_w = STORY_W - 224
    y = 384
    _draw_pill(d, x_r, y, post.get('kicker', 'آیا می‌دانستید؟'), accent, fill_alpha=58, text_col=soft, fsize=34, h=60)
    y += 98

    st_title = post.get('story_title') or post.get('cover_title') or post.get('title')
    y = draw_paragraph(d, x_r, y, st_title, WHITE, max_w,
                       start=76, min_size=48, spacing=16, max_lines=4, kw_fill=soft, post=post)
    y += 22
    st_sub = post.get('story_sub') or post.get('cover_sub') or post.get('subtitle', '')
    if st_sub:
        y = draw_paragraph(d, x_r, y, st_sub, SUB_TEXT, max_w,
                           start=38, min_size=26, spacing=12, max_lines=3, kw_fill=soft, post=post)

    # کارت عدد کلیدی / قلاب میانی استوری
    st_stat = post.get('story_stat') or post.get('grid_stat') or post.get('cover_stat')
    if st_stat:
        sy_box = max(y + 24, 960)
        sy_box = min(sy_box, 1020)
        d.rounded_rectangle([128, sy_box, STORY_W - 128, sy_box + 132], radius=26,
                            fill=(22, 40, 70, 232), outline=(*accent, 215), width=3)
        d.text((STORY_W // 2, sy_box + 66), fa(st_stat),
               font=_fit_fa_single(d, st_stat, 760, start=66, min_size=34),
               fill=soft, anchor='mm')

    # باکس نظرسنجی / دعوت به کلیک روی پست
    by = 1196
    d.rounded_rectangle([112, by, x_r, by + 236], radius=30, fill=(*accent, 238))
    q_txt = post.get('story_question') or post.get('question') or 'آیا این آمار را می‌دانستی؟'
    d.text((STORY_W // 2, by + 68), fa(q_txt),
           font=_fit_fa_single(d, q_txt, max_w - 60, start=42, min_size=26),
           fill=WHITE, anchor='mm')
    d.rounded_rectangle([168, by + 126, STORY_W - 168, by + 198], radius=22, fill=(14, 27, 48, 228))
    cta_st = post.get('story_cta') or 'پست جدید را ببین و حدست را بنویس'
    d.text((STORY_W // 2, by + 162), fa(cta_st),
           font=_fit_fa_single(d, cta_st, 680, start=30, min_size=20), fill=soft, anchor='mm')

    # فوتر لینک (برای کاروسل معمایی ریشه سایت تا جواب لو نرود؛ برای تک‌عکسی لینک صفحه شهر)
    footer_url = post['cta_url'] if post.get('kind') == 'single' else 'sarzaminaryan.ir'
    d.text((STORY_W // 2, 1630), footer_url,
           font=_fit_latin(d, footer_url, 900, start=36, min_size=22),
           fill=WHITE, anchor='mm')
    d.text((STORY_W // 2, 1700), fa('راهنمای کامل شهرها و استان‌های ایران در سرزمین آریان'),
           font=font(29), fill=SUB_TEXT, anchor='mm')

    img = Image.alpha_composite(img, ov).convert('RGB')
    img.save(out_path, quality=92)


def render_carousel(post, outdir, bg_path=None):
    os.makedirs(outdir, exist_ok=True)
    clues = post['clues']
    has_slide6 = bool(post.get('chart2') or post.get('vs'))
    total = 1 + len(clues) + 1 + 1 + (1 if has_slide6 else 0) + 1

    slides = []
    n = 1
    slides.append(slide_cover(post, bg_path, n, total)); n += 1
    for ci, clue in enumerate(clues, 1):
        slides.append(slide_clue(post, clue, ci, len(clues), bg_path, n, total)); n += 1
    slides.append(slide_answer(post, bg_path, n, total)); n += 1
    slides.append(slide_ranking(post, post['chart1'], bg_path, n, total)); n += 1
    if post.get('chart2'):
        slides.append(slide_ranking(post, post['chart2'], bg_path, n, total)); n += 1
    elif post.get('vs'):
        slides.append(slide_vs(post, post['vs'], bg_path, n, total)); n += 1
    slides.append(slide_final(post, bg_path, n, total))

    for i, im in enumerate(slides, 1):
        im.save(os.path.join(outdir, f'slide-{i:02d}.jpg'), quality=93)

    render_story(post, bg_path, os.path.join(outdir, 'story-cover.jpg'))
    return len(slides)


def render_post_bundle(post, outdir, bg_path=None):
    """رندر کامل یک بستهٔ پست (تک‌عکسی یا کاروسل) + استوری جدا + کاور مربع فرم صفحه."""
    os.makedirs(outdir, exist_ok=True)
    if post.get('kind') == 'single':
        render_single_post(post, bg_path, os.path.join(outdir, 'single-post.jpg'))
        count = 1
    else:
        count = render_carousel(post, outdir, bg_path=bg_path)
        # نام یکسان story.jpg برای موج ۲ (در کنار story-cover.jpg)
    render_story(post, bg_path, os.path.join(outdir, 'story.jpg'))
    render_square_grid(post, bg_path, os.path.join(outdir, 'grid-square.jpg'))
    return count

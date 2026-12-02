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
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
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
    """ساخت پس‌زمینهٔ سینمایی + ویگنت + پنل شیشه‌ای مات + گرید ظریف + سایهٔ نقشه ایران."""
    cw, ch = size
    if bg_path and os.path.exists(bg_path):
        base = _cover_resize(Image.open(bg_path).convert('RGB'), cw, ch)
    else:
        base = Image.new('RGB', (cw, ch), NAVY_DEEP)

    # ویگنت نرم بالا و پایین برای خوانایی بی‌نقص هدر و فوتر
    scrim = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(0, 260):
        a = int(175 * (1 - y / 260) ** 1.3)
        sd.line([(0, y), (cw, y)], fill=(8, 16, 30, a))
    for y in range(ch - 320, ch):
        t = (y - (ch - 320)) / 320
        a = int(215 * (t ** 1.25))
        sd.line([(0, y), (cw, y)], fill=(8, 16, 30, a))
    # تیره کردن بسیار ملایم کل تصویر
    sd.rectangle([0, 0, cw, ch], fill=(10, 20, 38, 52))
    img = Image.alpha_composite(base.convert('RGBA'), scrim)

    if card_rect is not None:
        x0, y0, x1, y1 = card_rect
        # بلور واقعی پشت پنل (Frosted Glass)
        crop = img.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(radius=14))
        mask = Image.new('L', (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, x1 - x0, y1 - y0], radius=34, fill=255)
        img.paste(crop, (x0, y0), mask)

        # لایهٔ شیشه‌ای سرمه‌ای + گرید محو + حاشیهٔ طلایی
        panel = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        pd = ImageDraw.Draw(panel)
        pd.rounded_rectangle([x0, y0, x1, y1], radius=34, fill=(14, 27, 48, 214))

        # گرید بسیار محو درون پنل
        step = 88
        for gx in range(x0 + step, x1, step):
            pd.line([(gx, y0 + 24), (gx, y1 - 24)], fill=(255, 255, 255, 10), width=1)
        for gy in range(y0 + step, y1, step):
            pd.line([(x0 + 24, gy), (x1 - 24, gy)], fill=(255, 255, 255, 10), width=1)

        # سایهٔ بسیار محو نقشه ایران گوشهٔ پایین-چپ پنل
        logo = _load_logo()
        map_crop = logo.crop((0, 0, int(logo.width * 0.47), logo.height))
        mw = 360
        mh = int(map_crop.height * (mw / map_crop.width))
        map_crop = map_crop.resize((mw, mh), Image.LANCZOS)
        tint = Image.new('RGBA', (mw, mh), (255, 255, 255, 0))
        tint.putalpha(map_crop.getchannel('A').point(lambda v: v * 16 // 255))
        panel.paste(tint, (x0 + 26, y1 - mh - 24), tint)

        # حاشیهٔ ظریف + نوار تأکید بالای پنل
        pd.rounded_rectangle([x0, y0, x1, y1], radius=34, outline=(*accent, 175), width=3)
        pd.rounded_rectangle([x1 - 210, y0 + 2, x1 - 44, y0 + 10], radius=4, fill=(*accent, 255))

        img = Image.alpha_composite(img, panel)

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
                            fill=(24, 43, 74, 225), outline=(*accent, 175), width=3)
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

    # کارت عدد کلیدی درخشان
    cy = max(y + 38, 560)
    cy = min(cy, 620)
    ch = 390
    d.rounded_rectangle([112, cy, x_r, cy + ch], radius=32,
                        fill=(22, 41, 70, 232), outline=(*accent, 225), width=4)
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
    d.text((W // 2, 1076), fa('منبع و سال دقیق آمار در برگهٔ آخر درج شده است'),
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
        box_fill = (*accent, 42) if highlight else (24, 42, 72, 185)
        box_out = (*accent, 230) if highlight else (255, 255, 255, 36)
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

    # کارت چپ (مقایسه آبی سرد)
    l_data = vs['left']
    d.rounded_rectangle(left_box, radius=28, fill=(24, 44, 76, 215), outline=(140, 170, 210, 140), width=3)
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
                        fill=(24, 44, 76, 225), outline=(*accent, 190), width=2)
    d.text((x_r - 28, y + 20), fa('سال و دورهٔ آمار'), font=font(24), fill=soft, anchor='ra')
    yfnt = _fit_fa_single(d, post['data_year'], max_w - 56, start=34, min_size=22)
    d.text((x_r - 28, y + 60), fa(post['data_year']), font=yfnt, fill=WHITE, anchor='ra')
    y += box1_h + 18

    # جعبه ۲: منبع دقیق آمار
    box2_h = 152
    d.rounded_rectangle([112, y, x_r, y + box2_h], radius=22,
                        fill=(24, 44, 76, 225), outline=(*accent, 190), width=2)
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


# ==================== استوری ۱۰۸۰×۱۹۲۰ ====================

def render_story(post, bg_path, out_path):
    th = _theme(post)
    accent, soft = th['accent'], th['soft']
    img = make_canvas(bg_path, accent, card_rect=(64, 340, STORY_W - 64, 1460), size=(STORY_W, STORY_H))
    ov = Image.new('RGBA', (STORY_W, STORY_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # لوگو بالای استوری
    logo = _load_logo()
    lw = 300
    lh = int(logo.height * (lw / logo.width))
    logo_r = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(logo_r, ((STORY_W - lw) // 2, 140), logo_r)

    x_r = STORY_W - 112
    max_w = STORY_W - 224
    y = 408
    _draw_pill(d, x_r, y, post.get('kicker', 'آیا می‌دانستید؟'), accent, fill_alpha=58, text_col=soft, fsize=34, h=60)
    y += 104

    y = draw_paragraph(d, x_r, y, post['cover_title'], WHITE, max_w,
                       start=80, min_size=50, spacing=16, max_lines=4, kw_fill=soft, post=post)
    y += 26
    y = draw_paragraph(d, x_r, y, post['cover_sub'], SUB_TEXT, max_w,
                       start=40, min_size=28, spacing=12, max_lines=3, kw_fill=soft, post=post)

    # باکس نظرسنجی / پاسخ
    by = 1140
    d.rounded_rectangle([112, by, x_r, by + 230], radius=30, fill=(*accent, 238))
    d.text((W // 2, by + 68), fa(post['question']), font=_fit_fa_single(d, post['question'], max_w - 60, start=44, min_size=28),
           fill=WHITE, anchor='mm')
    d.rounded_rectangle([180, by + 124, STORY_W - 180, by + 194], radius=22, fill=(14, 27, 48, 225))
    d.text((W // 2, by + 159), fa('پست جدید را ببین و حدست را بنویس'), font=font(30), fill=soft, anchor='mm')

    # فوتر لینک (آدرس اصلی سایت تا جواب معما در استوری لو نرود)
    d.text((STORY_W // 2, 1620), 'sarzaminaryan.ir', font=font(38),
           fill=WHITE, anchor='mm')
    d.text((STORY_W // 2, 1690), fa('راهنمای کامل شهرهای ایران در سرزمین آریان'),
           font=font(30), fill=SUB_TEXT, anchor='mm')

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

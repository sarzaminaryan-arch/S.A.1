# -*- coding: utf-8 -*-
"""موتور طراحی «کارت رتبه» اینستاگرام سرزمین آریان (نسخهٔ ۲۰۲۶ — طراحی خلوت و پرضرب).

هر پست از دو فایل تصویری تشکیل می‌شود:
    post.jpg   1080×1350  (نسبت ۴:۵ — استاندارد فید اینستاگرام)
    story.jpg  1080×1920  (۹:۱۶ — استاندارد استوری)

زبان بصری:
    - پس‌زمینهٔ سرمه‌ای خیلی تیره + نقشهٔ برداری استان‌های ایران با درخشش نرم
    - یک عدد غول‌پیکر (رتبه) به‌عنوان قهرمان تصویر + علامت رتبه
    - تیتر بولد کوتاه، حداکثر دو سطر؛ بقیهٔ توضیح در کپشن می‌ماند
    - یک رنگ تأکید اختصاصی برای هر موضوع روی پالت مشترک برند
"""

import math
import os
import random
import re

import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import iran_map

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT_BOLD = os.path.join(ROOT, 'wp-content/themes/sarzaminaryan-child/assets/fonts/og/Vazirmatn-Bold.ttf')
FONT_MED = os.path.join(ROOT, 'tools/instagram/fonts/Vazirmatn-Medium.ttf')
FONT_REG = os.path.join(ROOT, 'tools/instagram/fonts/Vazirmatn-Regular.ttf')
LOGO = os.path.join(ROOT, 'wp-content/themes/sarzaminaryan-child/assets/img/logo-light-960.webp')

POST = (1080, 1350)
STORY = (1080, 1920)

CREAM = (247, 243, 234)
WHITE = (255, 255, 255)
DIM = (150, 166, 190)

# پالت موضوعی: base=تیره‌ترین، glow=هاله، accent=رنگ امضا
THEMES = {
    'saffron':  dict(base=(26, 16, 6),  glow=(120, 58, 6),  accent=(255, 172, 42),  soft=(255, 214, 148)),
    'oil':      dict(base=(4, 16, 24),  glow=(6, 62, 72),   accent=(46, 226, 200),  soft=(168, 246, 231)),
    'steel':    dict(base=(10, 14, 26), glow=(28, 44, 78),  accent=(128, 176, 255), soft=(198, 220, 255)),
    'heritage': dict(base=(22, 10, 12), glow=(92, 26, 30),  accent=(255, 116, 116), soft=(255, 198, 198)),
    'army':     dict(base=(8, 18, 12),  glow=(18, 66, 40),  accent=(112, 226, 152), soft=(196, 248, 214)),
    'science':  dict(base=(12, 8, 26),  glow=(52, 26, 92),  accent=(176, 138, 255), soft=(224, 208, 255)),
    'city':     dict(base=(6, 14, 22),  glow=(14, 52, 86),  accent=(86, 196, 255),  soft=(196, 232, 255)),
    'shadow':   dict(base=(16, 10, 18), glow=(70, 24, 62),  accent=(255, 128, 196), soft=(255, 208, 236)),
    'caution':  dict(base=(20, 14, 6),  glow=(96, 58, 10),  accent=(255, 146, 48),  soft=(255, 206, 158)),
    'blood':    dict(base=(24, 8, 10),  glow=(110, 18, 30), accent=(255, 86, 96),   soft=(255, 190, 196)),
}

_RESHAPER = arabic_reshaper.ArabicReshaper({'delete_harakat': False, 'support_ligatures': True})
_FONTS = {}
FA_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')


def fa_digits(t):
    return str(t).translate(FA_DIGITS)


def fa(t):
    """متن فارسی آمادهٔ رسم: شکل‌دهی حروف + ترتیب راست‌به‌چپ."""
    if not t:
        return ''
    # «هٔ» در بعضی قلم‌ها شبیه «ة» می‌شود؛ برای خوانایی به «ه» ساده تبدیل می‌شود
    t = str(t).replace('\u0647\u0654', '\u0647').replace('\u06c0', '\u0647')
    return get_display(_RESHAPER.reshape(t), base_dir='R')


def font(size, weight='bold'):
    path = {'bold': FONT_BOLD, 'med': FONT_MED, 'reg': FONT_REG}[weight]
    key = (size, weight)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(path, int(size))
    return _FONTS[key]


def _lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def _fit(text, size, max_w, weight='bold', prepare=True):
    """بزرگ‌ترین اندازه‌ای که متن در عرض داده‌شده جا شود."""
    s = size
    while s > 12:
        f = font(s, weight)
        s_txt = fa(text) if prepare else text
        if f.getlength(s_txt) <= max_w:
            return s
        s -= 2
    return s


PUNCT = '،؛.!؟:»'


def wrap(text, f, max_w, prepare=True):
    """شکستن متن فارسی به سطرهای جا-شده (بدون شروع سطر با نشانهٔ نگارشی)."""
    words = str(text).split()
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        measured = fa(t) if prepare else t
        if f.getlength(measured) <= max_w or not cur:
            cur = t
        else:
            # اگر واژهٔ بعدی نشانهٔ نگارشی است، به سطر قبل بچسبان
            if w[0] in PUNCT and cur:
                cur = t
                continue
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_fa(draw, xy, text, f, fill, anchor='ra'):
    draw.text(xy, fa(text), font=f, fill=fill, anchor=anchor)


# ---------------------------------------------------------------- پس‌زمینه

def _radial(size, center, radius, color, strength=1.0):
    """هالهٔ نرم شعاعی به‌صورت یک لایه RGBA."""
    w, h = size
    small = (max(2, w // 6), max(2, h // 6))
    layer = Image.new('L', small, 0)
    px = layer.load()
    cx, cy = center[0] * small[0] / w, center[1] * small[1] / h
    r = max(1e-3, radius * small[0] / w)
    for y in range(small[1]):
        dy = (y - cy) / r
        for x in range(small[0]):
            d = math.hypot((x - cx) / r, dy)
            v = max(0.0, 1.0 - d)
            px[x, y] = int(255 * (v ** 2.2) * strength)
    layer = layer.filter(ImageFilter.GaussianBlur(6)).resize((w, h), Image.BILINEAR)
    tint = Image.new('RGB', (w, h), color)
    return tint, layer


def _vgradient(size, top, bottom):
    w, h = size
    img = Image.new('RGB', (1, h))
    p = img.load()
    for y in range(h):
        p[0, y] = _lerp(top, bottom, y / max(1, h - 1))
    return img.resize((w, h), Image.BILINEAR)


# نگاشت استان‌های موضوعی به نامک نقشه
PROVINCE_BY_NAME = {
    'تهران': 'tehran', 'البرز': 'alborz', 'اصفهان': 'isfahan', 'فارس': 'fars',
    'خراسان رضوی': 'razavi-khorasan', 'خوزستان': 'khuzestan', 'کرمان': 'kerman',
    'یزد': 'yazd', 'هرمزگان': 'hormozgan', 'بوشهر': 'bushehr',
    'سیستان و بلوچستان': 'sistan-baluchestan', 'کرمانشاه': 'kermanshah',
    'کردستان': 'kurdistan', 'آذربایجان غربی': 'west-azerbaijan',
    'آذربایجان شرقی': 'east-azerbaijan', 'اردبیل': 'ardabil', 'گیلان': 'gilan',
    'مازندران': 'mazandaran', 'گلستان': 'golestan', 'سمنان': 'semnan',
    'قزوین': 'qazvin', 'قم': 'qom', 'مرکزی': 'markazi', 'همدان': 'hamadan',
    'لرستان': 'lorestan', 'ایلام': 'ilam', 'زنجان': 'zanjan',
    'چهارمحال و بختیاری': 'chaharmahal-bakhtiari',
    'کهگیلویه و بویراحمد': 'kohgiluyeh-boyer-ahmad',
    'خراسان شمالی': 'north-khorasan', 'خراسان جنوبی': 'south-khorasan',
}


def draw_map(layer, size, box, theme, highlight=(), focus=(), dots=(), drift=0.0):
    """نقشهٔ استان‌ها: خطوط محیطی محو، استان‌های موضوعی روشن، نقاط شهرها."""
    vb_w, vb_h = iran_map.viewbox()
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    scale = min(bw / vb_w, bh / vb_h)
    ox = x0 + (bw - vb_w * scale) / 2
    oy = y0 + (bh - vb_h * scale) / 2

    def tp(pt):
        return (ox + pt[0] * scale + drift, oy + pt[1] * scale)

    provs = iran_map.provinces()['all']
    line_dim = (48, 68, 98)
    hi_fill = theme['accent']
    fo_fill = theme['soft']

    for p in provs:
        slug = p['slug']
        is_hi = slug in highlight
        is_fo = slug in focus
        for poly in p['polys']:
            pts = [tp(q) for q in poly]
            if len(pts) < 3:
                continue
            if is_hi or is_fo:
                col = hi_fill if is_hi else fo_fill
                layer.polygon(pts, fill=(col[0], col[1], col[2], 104 if is_hi else 46))
            layer.line(pts + [pts[0]], fill=(line_dim[0], line_dim[1], line_dim[2], 255), width=3, joint='curve')

    # نقاط شهرها
    for (name, lx, ly) in dots:
        cx, cy = tp((lx, ly))
        for r, a in ((26, 26), (14, 60), (7, 200)):
            layer.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(theme['accent'][0], theme['accent'][1], theme['accent'][2], a))
        layer.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(255, 255, 255, 255))


def make_background(size, theme_name, highlight=(), focus=(), dots=(), focus_box=(0.30, 0.22, 0.98, 0.78), drift=0.0, seed=0):
    """پس‌زمینهٔ کامل: گرادیان + هالهٔ رنگ + نقشه + ویگنت + نویز ظریف."""
    th = THEMES[theme_name]
    w, h = size
    img = _vgradient(size, _lerp(th['base'], (0, 0, 0), 0.35), th['base']).convert('RGB')

    # هالهٔ اصلی
    tint, mask = _radial(size, (w * 0.72, h * 0.30), w * 0.95, th['glow'], 0.95)
    img = Image.composite(tint, img, mask)
    tint2, mask2 = _radial(size, (w * 0.18, h * 0.86), w * 0.6, th['glow'], 0.55)
    img = Image.composite(tint2, img, mask2)

    # نقشه روی لایهٔ شفاف
    layer = Image.new('RGBA', size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    draw_map(d, layer, focus_box if focus_box else (0, 0, w, h), th, highlight, focus, dots, drift)
    glow = layer.filter(ImageFilter.GaussianBlur(10))
    img = Image.alpha_composite(img.convert('RGBA'), glow.point(lambda v: v))
    img = Image.alpha_composite(img, layer)

    # ویگنت
    vig = Image.new('L', size, 0)
    dv = ImageDraw.Draw(vig)
    dv.ellipse([-w * 0.35, -h * 0.25, w * 1.35, h * 1.25], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(w // 8))
    dark = Image.new('RGBA', size, (0, 0, 0, 210))
    img = Image.composite(img, Image.alpha_composite(img, dark), vig)

    # نویز ظریف برای بافت
    rnd = random.Random(seed)
    noise = Image.effect_noise((w // 2, h // 2), 16).convert('L').resize((w, h), Image.BILINEAR)
    img = Image.composite(Image.new('RGBA', size, (255, 255, 255, 18)), img, noise.point(lambda v: max(0, v - 150)))
    return img.convert('RGB')


# ---------------------------------------------------------------- اجزای گرافیکی

def pill(draw, xy, text, f, accent, size_pad=(26, 14), filled=False, alpha=255):
    """چیپ/قرص گرد با متن فارسی. xy = گوشهٔ بالا-راست."""
    x, y = xy
    tw = f.getlength(fa(text))
    pw, ph = tw + size_pad[0] * 2, f.size + size_pad[1] * 2
    draw.rounded_rectangle([x - pw, y, x, y + ph], radius=ph / 2,
                           fill=(accent + (alpha if filled else 30)) if filled else (255, 255, 255, 16),
                           outline=None if filled else accent + (90,), width=2)
    draw.text((x - pw / 2, y + ph / 2), fa(text), font=f, anchor='mm',
              fill=(10, 16, 26, 255) if filled else accent + (255,))
    return ph


def rank_glyph(size, accent, soft, filled=False):
    """نشان رتبه: شش‌ضلعی/سپر با عدد درونش (خودِ عدد جدا رسم می‌شود)."""
    S = size * 2
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    R = size
    cx = cy = R
    n = 6
    pts = [(cx + R * 0.97 * math.cos(math.radians(-90 + i * 360 / n)),
            cy + R * 0.97 * math.sin(math.radians(-90 + i * 360 / n))) for i in range(n)]
    if filled:
        d.polygon(pts, fill=accent + (255,))
    else:
        d.polygon(pts, outline=accent + (200,), width=max(3, int(size * 0.045)))
    return img


def draw_logo(img, right=64, bottom=44, width=250, opacity=235):
    try:
        lg = Image.open(LOGO).convert('RGBA')
    except Exception:
        return
    ratio = width / lg.width
    lg = lg.resize((int(width), int(lg.height * ratio)), Image.LANCZOS)
    if opacity < 255:
        a = lg.split()[3].point(lambda v: int(v * opacity / 255))
        lg.putalpha(a)
    img.alpha_composite(lg, (img.width - right - lg.width, img.height - bottom - lg.height))


def site_line(draw, xy, text, f, color):
    draw.text(xy, text, font=f, fill=color, anchor='rs')


# ---------------------------------------------------------------- قالب پست

def _zones(kind):
    """چیدمان عمودی برای دو نسبت تصویر."""
    if kind == 'post':
        return dict(M=88, top=84, title=168, title_max=3, title_size=96,
                    fact_size=35, cx=540, cy=990, r=245, label_gap=48,
                    src=1252, logo_w=196, logo_b=28)
    return dict(M=96, top=148, title=296, title_max=4, title_size=108,
                fact_size=46, cx=540, cy=1400, r=296, label_gap=54,
                src=1748, logo_w=250, logo_b=58)


def _wrap_no_orphan(text, size, max_w, max_lines, min_size=48):
    """کوچک‌کردن اندازه تا سطرها بدون «یتیم» (تک‌واژهٔ آخر) جا شوند."""
    ts = size
    best = None
    while ts >= min_size:
        f = font(ts)
        lines = wrap(text, f, max_w, prepare=False)
        if len(lines) <= max_lines and all(len(l.split()) > 1 or len(lines) == 1 for l in lines):
            return f, lines
        if len(lines) <= max_lines and best is None:
            best = (f, lines)
        ts -= 2
    return best if best else (font(min_size), wrap(text, font(min_size), max_w, prepare=False))


def _medallion(img, d, center, r, th, num, total, kind):
    """نشان رتبه: حلقهٔ دوگانه + عدد غول‌پیکر."""
    cx, cy = center
    # هاله
    gl = Image.new('RGBA', img.size, (0, 0, 0, 0))
    dg = ImageDraw.Draw(gl)
    dg.ellipse([cx - r * 1.45, cy - r * 1.45, cx + r * 1.45, cy + r * 1.45],
               fill=th['accent'] + (30,))
    img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(90)))
    # بدنه
    body = Image.new('RGBA', img.size, (0, 0, 0, 0))
    db = ImageDraw.Draw(body)
    db.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(10, 16, 28, 150))
    img.alpha_composite(body)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=th['accent'] + (215,), width=7)
    d.ellipse([cx - r * 0.93, cy - r * 0.93, cx + r * 0.93, cy + r * 0.93],
              outline=th['accent'] + (60,), width=2)

    # عدد
    nsize = int(r * 1.16)
    f_num = font(nsize)
    while f_num.getlength(num) > r * 1.42 and nsize > 80:
        nsize -= 6
        f_num = font(nsize)
    ty = cy - (r * 0.12 if total else 0)
    d.text((cx, ty), num, font=f_num, fill=CREAM + (255,), anchor='mm',
           stroke_width=max(2, int(nsize * 0.012)), stroke_fill=CREAM + (255,))
    if total:
        f_tot = font(int(r * 0.115), 'med')
        d.text((cx, ty + nsize * 0.66), fa(total), font=f_tot,
               fill=(206, 220, 238, 240), anchor='mm')


def render_post(post, outdir, bg_cache=None):
    """رندر پست (۱۰۸۰×۱۳۵۰) و استوری (۱۰۸۰×۱۹۲۰) برای یک ردیف بانک."""
    os.makedirs(outdir, exist_ok=True)
    th = THEMES[post['theme']]
    res = {}

    for kind, size in (('post', POST), ('story', STORY)):
        W, H = size
        z = _zones(kind)
        M = z['M']
        right = W - M

        focus_box = ((W * -0.02, H * 0.24, W * 1.12, H * 1.02) if kind == 'post'
                     else (W * -0.06, H * 0.20, W * 1.12, H * 0.98))
        if bg_cache is not None and (kind, post['id']) in bg_cache:
            img = bg_cache[(kind, post['id'])].copy()
        else:
            img = make_background(size, post['theme'], post.get('highlight', ()),
                                  post.get('focus', ()), post.get('dots', ()),
                                  focus_box, post.get('drift', 0.0), seed=post['id'])
            if bg_cache is not None:
                bg_cache[(kind, post['id'])] = img.copy()
        img = img.convert('RGBA')
        d = ImageDraw.Draw(img)

        # --- سربرگ
        f_chip = font(27 if kind == 'post' else 31, 'med')
        pill(d, (right, z['top']), post['kicker'], f_chip, th['accent'])
        d.text((M, z['top'] + 10), 'GLOBAL RANK 2026',
               font=font(20 if kind == 'post' else 23, 'reg'), fill=(158, 174, 196, 185), anchor='la')

        # --- تیتر بولد
        f_title, lines = _wrap_no_orphan(post['title'], z['title_size'], W - 2 * M, z['title_max'])
        y = z['title']
        for ln in lines:
            draw_fa(d, (right, y), ln, f_title, CREAM + (255,))
            y += int(f_title.size * 1.24)

        # --- واقعیت (با محدودیت ارتفاع تا برچسب نشان)
        f_lbl = font(33 if kind == 'post' else 39, 'med')
        lbl_y = z['cy'] - z['r'] - z['label_gap']
        max_lines_h = lbl_y - 20 - (y + 14)

        fs = z['fact_size']
        f_fact = font(fs, 'med')
        fact_lines = wrap(post['fact'], f_fact, W - 2 * M - 30, prepare=False)
        while (len(fact_lines) * f_fact.size * 1.44 > max_lines_h or len(fact_lines) > 3) and fs > 26:
            fs -= 2
            f_fact = font(fs, 'med')
            fact_lines = wrap(post['fact'], f_fact, W - 2 * M - 30, prepare=False)
        fy = y + 14
        for ln in fact_lines:
            if fy + f_fact.size > lbl_y - 24:
                break
            draw_fa(d, (right, fy), ln, f_fact, (216, 228, 242, 238))
            fy += int(f_fact.size * 1.44)

        _medallion(img, d, (z['cx'], z['cy']), z['r'], th, fa_digits(post['rank']),
                   post.get('total'), kind)

        # --- برچسب روی نشان (روی قرص تیره تا روی نقشه خوانا بماند)
        tw = f_lbl.getlength(fa(post['rank_label']))
        ph = f_lbl.size + 26
        d.rounded_rectangle([W / 2 - tw / 2 - 30, lbl_y - 4, W / 2 + tw / 2 + 30, lbl_y - 4 + ph],
                            radius=ph / 2, fill=(8, 14, 26, 210), outline=th['accent'] + (130,), width=2)
        draw_fa(d, (W / 2, lbl_y - 4 + ph / 2), post['rank_label'], f_lbl, th['accent'] + (250,), anchor='mm')

        # --- منبع و لینک
        f_src = font(25 if kind == 'post' else 28, 'reg')
        d.line([M + 240, z['src'] - 30, right, z['src'] - 30], fill=(255, 255, 255, 40), width=2)
        draw_fa(d, (right, z['src']), post['source_line'], f_src, (176, 192, 214, 235))
        d.text((right, z['src'] + int(f_src.size * 1.55)), post['site_line'], font=f_src,
               fill=th['accent'] + (235,), anchor='ra')

        draw_logo(img, right=W - z['logo_w'] - 40, bottom=z['logo_b'], width=z['logo_w'], opacity=240)
        res[kind] = img.convert('RGB')

    res['post'].save(os.path.join(outdir, 'post.jpg'), quality=92, optimize=True, progressive=True)
    res['story'].save(os.path.join(outdir, 'story.jpg'), quality=92, optimize=True, progressive=True)
    return res

# -*- coding: utf-8 -*-
"""موتور طراحی «کارت رتبه» اینستاگرام سرزمین آریان — نسخهٔ ۲۰۲۶ / زبان بصری شیشه‌ای-روشن.

تفاوت بنیادی با نسخهٔ قبلی (تیره):
    - پس‌زمینهٔ روشن و شفاف: کاغذ سرد + لکه‌های رنگ بزرگ و محو (aurora) + نقشهٔ خط‌نازک
    - پنل شیشه‌ای (frosted glass): مستطیل گرد سفید نیمه‌شفاف با حاشیهٔ نور و سایهٔ نرم
    - عدد رتبه، قهرمان تصویر است: بسیار بزرگ، با رنگ تأکید روی شیشه
    - تیتر قلاب‌دار و چشمگیر در رنگ مرکب تیره؛ مابقی توضیح در کپشن
"""

import math
import os
import random

import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import iran_map

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT_BOLD = os.path.join(ROOT, 'wp-content/themes/sarzaminaryan-child/assets/fonts/og/Vazirmatn-Bold.ttf')
FONT_MED = os.path.join(ROOT, 'tools/instagram/fonts/Vazirmatn-Medium.ttf')
FONT_REG = os.path.join(ROOT, 'tools/instagram/fonts/Vazirmatn-Regular.ttf')
LOGO = os.path.join(ROOT, 'wp-content/themes/sarzaminaryan-child/assets/img/logo-dark-600.webp')

POST = (1080, 1350)
STORY = (1080, 1920)

INK = (14, 24, 38)
WHITE = (255, 255, 255)


def _mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


# پالت روشن موضوعی: paper=رنگ کاغذ، accent=رنگ امضا، soft=لکهٔ روشن، ink=رنگ متن
THEMES = {
    'saffron':  dict(paper=(255, 249, 238), accent=(214, 118, 6),  soft=(255, 206, 128), ink=(44, 30, 10)),
    'oil':      dict(paper=(238, 251, 248), accent=(8, 138, 126),  soft=(140, 230, 214), ink=(10, 40, 38)),
    'steel':    dict(paper=(242, 247, 255), accent=(36, 92, 214),  soft=(158, 196, 255), ink=(14, 30, 60)),
    'heritage': dict(paper=(255, 243, 244), accent=(198, 42, 62),  soft=(255, 174, 184), ink=(52, 16, 22)),
    'army':     dict(paper=(240, 251, 244), accent=(12, 122, 72),  soft=(150, 226, 178), ink=(10, 44, 28)),
    'science':  dict(paper=(246, 242, 255), accent=(102, 56, 214), soft=(198, 176, 255), ink=(30, 18, 58)),
    'city':     dict(paper=(239, 247, 255), accent=(6, 126, 208),  soft=(150, 212, 255), ink=(10, 34, 58)),
    'shadow':   dict(paper=(255, 242, 249), accent=(186, 32, 128), soft=(255, 168, 214), ink=(50, 12, 36)),
    'caution':  dict(paper=(255, 245, 236), accent=(206, 88, 6),   soft=(255, 190, 132), ink=(48, 26, 8)),
    'blood':    dict(paper=(255, 241, 242), accent=(190, 22, 42),  soft=(255, 162, 172), ink=(52, 12, 18)),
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
    t = str(t).replace('\u0647\u0654', '\u0647').replace('\u06c0', '\u0647')
    return get_display(_RESHAPER.reshape(t), base_dir='R')


def font(size, weight='bold'):
    path = {'bold': FONT_BOLD, 'med': FONT_MED, 'reg': FONT_REG}[weight]
    key = (int(size), weight)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(path, int(size))
    return _FONTS[key]


PUNCT = '،؛.!؟:»'


def wrap(text, f, max_w, prepare=False):
    """شکستن متن فارسی به سطرهای جا-شده (بدون شروع سطر با نشانهٔ نگارشی)."""
    words = str(text).split()
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        measured = fa(t) if prepare else t
        if f.getlength(measured) <= max_w or not cur:
            cur = t
        else:
            if w[0] in PUNCT:
                cur = t
                continue
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_fa(draw, xy, text, f, fill, anchor='ra'):
    draw.text(xy, fa(text), font=f, fill=fill, anchor=anchor)


def _wrap_no_orphan(text, size, max_w, max_lines, min_size=44):
    ts = size
    best = None
    while ts >= min_size:
        f = font(ts)
        lines = wrap(text, f, max_w)
        if len(lines) <= max_lines and all(len(l.split()) > 1 or len(lines) == 1 for l in lines):
            return f, lines
        if len(lines) <= max_lines and best is None:
            best = (f, lines)
        ts -= 2
    return best if best else (font(min_size), wrap(text, font(min_size), max_w))


# ---------------------------------------------------------------- پس‌زمینهٔ روشن

def _radial(size, center, radius, color, strength=1.0):
    """هالهٔ نرم شعاعی به‌صورت (رنگ، ماسک)."""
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
            px[x, y] = int(255 * (v ** 2.0) * strength)
    layer = layer.filter(ImageFilter.GaussianBlur(8)).resize((w, h), Image.BILINEAR)
    return Image.new('RGB', (w, h), color), layer


def _vgradient(size, top, bottom):
    w, h = size
    img = Image.new('RGB', (1, h))
    p = img.load()
    for y in range(h):
        p[0, y] = _mix(top, bottom, y / max(1, h - 1))
    return img.resize((w, h), Image.BILINEAR)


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


def draw_map(layer, size, box, th, highlight=(), focus=(), dots=(), drift=0.0):
    """نقشهٔ استان‌ها به‌صورت خط‌نازک روشن؛ استان‌های موضوعی پررنگ‌تر."""
    vb_w, vb_h = iran_map.viewbox()
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    scale = min(bw / vb_w, bh / vb_h)
    ox = x0 + (bw - vb_w * scale) / 2
    oy = y0 + (bh - vb_h * scale) / 2

    def tp(pt):
        return (ox + pt[0] * scale + drift, oy + pt[1] * scale)

    provs = iran_map.provinces()['all']
    ink = th['ink']
    acc = th['accent']

    for p in provs:
        slug = p['slug']
        is_hi = slug in highlight
        is_fo = slug in focus
        for poly in p['polys']:
            pts = [tp(q) for q in poly]
            if len(pts) < 3:
                continue
            if is_hi:
                layer.polygon(pts, fill=(acc[0], acc[1], acc[2], 74))
            elif is_fo:
                layer.polygon(pts, fill=(acc[0], acc[1], acc[2], 34))
            layer.line(pts + [pts[0]], fill=(ink[0], ink[1], ink[2], 74 if not (is_hi or is_fo) else 120),
                       width=2, joint='curve')

    for (name, lx, ly) in dots:
        cx, cy = tp((lx, ly))
        for r, a in ((34, 26), (18, 62), (9, 200)):
            layer.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(acc[0], acc[1], acc[2], a))
        layer.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 255, 255, 255))


def make_background(size, theme_name, highlight=(), focus=(), dots=(),
                    focus_box=None, drift=0.0, seed=0):
    """پس‌زمینهٔ روشن: کاغذ + لکه‌های رنگی محو + نقشهٔ خط‌نازک + نویز بسیار ملایم."""
    th = THEMES[theme_name]
    w, h = size
    img = _vgradient(size, th['paper'], _mix(th['paper'], WHITE, 0.62))

    # دو لکهٔ رنگی بزرگ و نرم (شیشهٔ رنگی پشت کاغذ)
    tint, mask = _radial(size, (w * 0.80, h * 0.16), w * 0.92, th['soft'], 0.85)
    img = Image.composite(tint, img, mask)
    tint2, mask2 = _radial(size, (w * 0.12, h * 0.92), w * 0.7, th['soft'], 0.6)
    img = Image.composite(tint2, img, mask2)
    tint3, mask3 = _radial(size, (w * 0.5, h * 0.55), w * 0.55, th['paper'], 0.5)
    img = Image.composite(tint3, img, mask3)
    img = img.filter(ImageFilter.GaussianBlur(2))

    # نقشه
    layer = Image.new('RGBA', size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    draw_map(d, layer, focus_box or (0, 0, w, h), th, highlight, focus, dots, drift)
    img = Image.alpha_composite(img.convert('RGBA'), layer.filter(ImageFilter.GaussianBlur(1)))

    # نویز خیلی ملایم برای حس کاغذ
    rnd = random.Random(seed)
    noise = Image.effect_noise((w // 2, h // 2), 12).convert('L').resize((w, h), Image.BILINEAR)
    paper = Image.new('RGBA', size, (255, 255, 255, 20))
    img = Image.composite(paper, img, noise.point(lambda v: max(0, v - 160)))
    return img.convert('RGB')


# ---------------------------------------------------------------- اجزای شیشه‌ای

def _overlay(img, fn, blur=0):
    """رسم روی لایهٔ شفاف و سپس آلفا-ترکیب (PIL آلفای draw را ترکیب نمی‌کند)."""
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(ov))
    if blur:
        ov = ov.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(ov)
    return img


def glass_panel(img, box, radius, th, alpha=142, frost=16):
    """پنل شیشه‌ای واقعی: بلور پس‌زمینه + سفید نیمه‌شفاف + بازتاب نور + سایهٔ نرم."""
    x0, y0, x1, y1 = box

    # ۱) محوکردن پس‌زمینه در محدودهٔ پنل (شیشهٔ مات)
    pad = frost * 2
    rx0, ry0 = max(0, int(x0 - pad)), max(0, int(y0 - pad))
    rx1, ry1 = min(img.width, int(x1 + pad)), min(img.height, int(y1 + pad))
    region = img.crop((rx0, ry0, rx1, ry1)).filter(ImageFilter.GaussianBlur(frost))
    mask = Image.new('L', (rx1 - rx0, ry1 - ry0), 0)
    ImageDraw.Draw(mask).rounded_rectangle([x0 - rx0, y0 - ry0, x1 - rx0, y1 - ry0],
                                          radius=radius, fill=255)
    img.paste(region, (rx0, ry0), mask)

    # ۲) سایهٔ نرم
    def shadow(d):
        d.rounded_rectangle([x0, y0 + 20, x1, y1 + 20], radius=radius, fill=(26, 46, 78, 44))
    _overlay(img, shadow, blur=32)

    # ۳) بدنهٔ سفید نیمه‌شفاف
    def body(d):
        d.rounded_rectangle(box, radius=radius, fill=(255, 255, 255, alpha))
    _overlay(img, body)

    # ۴) بازتاب بالا-چپ
    def refl(d):
        d.rounded_rectangle([x0 + 5, y0 + 5, x1 - 5, y0 + (y1 - y0) * 0.38],
                            radius=radius - 10, fill=(255, 255, 255, 96))
    _overlay(img, refl, blur=24)

    # ۶) حاشیهٔ نور
    def edge(d):
        d.rounded_rectangle(box, radius=radius, outline=(255, 255, 255, 245), width=3)
        d.rounded_rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], radius=radius - 3,
                            outline=th['accent'] + (40,), width=2)
    _overlay(img, edge)


def pill(img, xy, text, f, accent, pad=(28, 13), filled=False):
    """چیپ گرد. xy = گوشهٔ بالا-راست."""
    x, y = xy
    tw = f.getlength(fa(text))
    pw, ph = tw + pad[0] * 2, f.size + pad[1] * 2
    box = [x - pw, y, x, y + ph]

    def body(d):
        if filled:
            d.rounded_rectangle(box, radius=ph / 2, fill=accent + (255,))
        else:
            d.rounded_rectangle(box, radius=ph / 2, fill=(255, 255, 255, 165),
                                outline=accent + (120,), width=2)
    _overlay(img, body)
    d = ImageDraw.Draw(img)
    d.text((x - pw / 2, y + ph / 2), fa(text), font=f, anchor='mm',
           fill=(255, 255, 255, 255) if filled else accent + (255,))
    return ph


def draw_logo(img, right=64, bottom=44, width=210, opacity=255):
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


# ---------------------------------------------------------------- چیدمان

def _zones(kind):
    if kind == 'post':
        return dict(M=76, top=72, title=170, title_max=3, title_size=86,
                    panel_x=(66, 1014), panel_bot=1196, lbl=58, num_pad=112,
                    tot_gap=54, footer=1240, src=1258, logo_w=150, logo_b=28)
    return dict(M=90, top=140, title=272, title_max=4, title_size=100,
                panel_x=(80, 1000), panel_bot=1800, lbl=66, num_pad=128,
                tot_gap=62, footer=1790, src=1810, logo_w=184, logo_b=56)



def fit_glyph(text, max_w, max_h, color, start=820):
    """عدد را روی لایهٔ جدا می‌کشد، به جوهرِ خودش می‌بُرد و دقیقاً تا سقف داده‌شده بزرگ می‌کند."""
    size = start
    f = font(size, 'bold')
    while f.getlength(text) > max_w * 6 and size > 100:
        size -= 20
        f = font(size, 'bold')
    layer = Image.new('RGBA', (max(8, int(f.getlength(text)) + 80), int(size * 1.9)), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((layer.width / 2, layer.height / 2), text, font=f,
                               fill=color + (255,), anchor='mm')
    bb = layer.getbbox()
    layer = layer.crop(bb)
    sc = min(max_w / layer.width, max_h / layer.height)
    return layer.resize((max(1, int(layer.width * sc)), max(1, int(layer.height * sc))), Image.LANCZOS)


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
        ink = tuple(th['ink'])
        acc = tuple(th['accent'])

        focus_box = ((W * -0.04, H * 0.32, W * 1.14, H * 1.12) if kind == 'post'
                     else (W * -0.08, H * 0.28, W * 1.14, H * 1.06))
        if bg_cache is not None and (kind, post['id']) in bg_cache:
            img = bg_cache[(kind, post['id'])].copy()
        else:
            img = make_background(size, post['theme'], post.get('highlight', ()),
                                  post.get('focus', ()), post.get('dots', ()),
                                  focus_box, post.get('drift', 0.0), seed=post['id'])
            if bg_cache is not None:
                bg_cache[(kind, post['id'])] = img.copy()
        img = img.convert('RGBA')

        # --- سربرگ
        f_chip = font(26 if kind == 'post' else 30, 'med')
        pill(img, (right, z['top']), post['kicker'], f_chip, acc)
        ImageDraw.Draw(img).text((M, z['top'] + 8), 'GLOBAL RANK 2026',
                                 font=font(19 if kind == 'post' else 22, 'med'),
                                 fill=ink + (115,), anchor='la')

        # --- تیتر قلاب‌دار (بزرگ‌ترین عنصر بالای صفحه)
        d = ImageDraw.Draw(img)
        f_title, lines = _wrap_no_orphan(post['title'], z['title_size'], W - 2 * M, z['title_max'])
        y = z['title']
        for ln in lines:
            draw_fa(d, (right, y), ln, f_title, ink + (255,))
            y += int(f_title.size * 1.17)

        # --- عدد + برچسب + دامنه
        num_raw = fa_digits(str(post['rank']).replace('-', ' تا '))
        num = fa(num_raw) if ' ' in num_raw else num_raw
        total = post.get('total')
        px0, px1 = z['panel_x']
        glass_top = int(y + 30)
        f_lbl = font(28 if kind == 'post' else 33, 'med')
        lbl = post['rank_label']
        tw = f_lbl.getlength(fa(lbl))
        ph = f_lbl.size + 24
        head, gap = 46, 54

        # کارت فشرده + فضای خالی سخاوتمندانه
        inner = (px1 - px0) - 112
        head = 46
        budget = (z['panel_bot'] - glass_top) - (head + 44 + ph + (92 if total else 44))
        wide = len(num_raw) >= 4
        cap_h = (300 if wide else 400) if kind == 'post' else (380 if wide else 500)
        num_target_h = max(150, min(budget, cap_h))
        num_img = fit_glyph(num, int(inner * 0.93), num_target_h, acc)
        nw, nh = num_img.size
        gap = 44
        below = (92 if total else 44)
        glass_h = head + nh + gap + ph + below
        box = (px0, glass_top, px1, glass_top + max(glass_h, 360 if kind == 'post' else 470))
        glass_h = box[3] - box[1]
        glass_panel(img, box, 48, th)
        img.alpha_composite(num_img, (int(W / 2 - nw / 2), int(glass_top + head)))
        d = ImageDraw.Draw(img)

        # برچسب رتبه
        ly = glass_top + head + nh + gap + ph / 2
        pbox = [W / 2 - tw / 2 - 26, ly - ph / 2, W / 2 + tw / 2 + 26, ly + ph / 2]

        def chip(dd):
            dd.rounded_rectangle(pbox, radius=ph / 2, fill=acc + (30,), outline=acc + (95,), width=2)
        _overlay(img, chip)
        d = ImageDraw.Draw(img)
        draw_fa(d, (W / 2, ly), lbl, f_lbl, acc + (255,), anchor='mm')

        # دامنهٔ رتبه
        if total:
            f_tot = font(31 if kind == 'post' else 37, 'med')
            draw_fa(d, (W / 2, box[3] - 50), total, f_tot, ink + (160,), anchor='mm')

        # --- پانویس: منبع و سایت (راست) + لوگو (چپ)
        f_src = font(23 if kind == 'post' else 26, 'reg')
        d.line([M, z['footer'], right, z['footer']], fill=ink + (45,), width=2)
        draw_fa(d, (right, z['src']), post['source_line'], f_src, ink + (180,))
        d.text((right, z['src'] + int(f_src.size * 1.5)), post['site_line'],
               font=f_src, fill=acc + (240,), anchor='ra')

        draw_logo(img, right=W - z['logo_w'] - 38, bottom=z['logo_b'], width=z['logo_w'])
        res[kind] = img.convert('RGB')

    res['post'].save(os.path.join(outdir, 'post.jpg'), quality=93, optimize=True, progressive=True)
    res['story'].save(os.path.join(outdir, 'story.jpg'), quality=93, optimize=True, progressive=True)
    return res

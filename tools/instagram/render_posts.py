#!/usr/bin/env python3
"""رندر کاروسل اینستاگرام سرزمین آریان — PIL، ۱۰۸۰×۱۳۵۰.

طراحی: گرید محو، متن بولد، کلمات کلیدی نارنجی، لوگوی برند در فوتر.
"""
import records_iran

import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, os, re, unicodedata

W, H = 1080, 1350
NAVY = (42, 66, 98)
NAVY_D = (30, 47, 71)
RED = (240, 63, 43)
ORANGE = (232, 138, 38)        # کلمات کلیدی روی زمینهٔ تیره (کنتراست ۳٫۹)
ORANGE_DEEP = (196, 106, 20)   # کلمات کلیدی روی زمینهٔ کرم (کنتراست ۳٫۴)
ORANGE_FOR = {True: ORANGE, False: ORANGE_DEEP}
GREEN = (46, 158, 122)    # جایگزین سبز
CREAM = (244, 240, 230)
GREY = (120, 130, 145)
WHITE = (255, 255, 255)
SUB_DARK = (206, 216, 230)
SUB_LIGHT = (92, 104, 122)

FONT_BOLD = 'wp-content/themes/sarzaminaryan-child/assets/fonts/og/Vazirmatn-Bold.ttf'
FONT_BODY = 'wp-content/themes/sarzaminaryan-child/assets/fonts/yekan/yekan.ttf'
LOGO_LIGHT = 'wp-content/themes/sarzaminaryan-child/assets/img/logo-light-960.webp'   # برای زمینهٔ تیره
LOGO_DARK = 'wp-content/themes/sarzaminaryan-child/assets/img/logo-dark-1200.webp'    # برای زمینهٔ روشن

# کلمه‌هایی که در متن‌ها نارنجی می‌شوند (ریشه + مشتقات با نویسه‌های بی‌اثر)
KEYWORDS = [
    'پرباران‌ترین', 'بارش', 'میلی‌متر', 'رشت', 'بندرانزلی', 'خزر', 'تالاب',
    'بادگیر', 'قنات', 'کویر', 'یزد', 'دولت‌آباد', 'میراث جهانی', 'یونسکو',
    'مرتفع‌ترین', 'ارتفاع', 'متر', 'فریدون‌شهر', 'اصفهان', 'نقش‌جهان', 'زاینده‌رود',
    'مترو', 'قطار شهری', 'شوشتر', 'گرگر', 'ساسانی', 'آبی', 'مهندسی',
    'خلاف', 'خوراک', 'شهر خلاق', 'جمعیت', 'ثبت جهانی', 'ثبت‌جهانی', 'پاسخ', 'بلندترین',
    'بافت تاریخی', 'بافت‌تاریخی', 'مهاجر', 'بندر', 'رکورد', 'داده‌ها', 'داده', 'جغرافیا',
    'میراث‌جهانی', 'ثبت‌جهانی', 'شهر خلاق', 'قطار شهری',
    # رکوردها و داده‌های ثبت احوال
    'سیستان و بلوچستان', 'سیستان', 'بلوچستان', 'خراسان رضوی', 'خوزستان', 'کردستان',
    'گیلان', 'هرمزگان', 'ایلام', 'قم', 'البرز', 'فارس', 'تهران',
    'ثبت احوال', 'طلاق', 'ازدواج', 'تولد', 'فوت', 'مرگ', 'باروری', 'جمعیت',
    'کم‌باران‌ترین', 'پرباران‌ترین', 'خشکسالی', 'پرجمعیت‌ترین', 'کم‌جمعیت‌ترین',
    'شهرنشینی', 'شهرستان', 'امید به زندگی', 'میانگین سن', 'نام‌ها', 'نام دختر',
    'نام پسر', 'زابل', 'شهداد', 'یاسوج', 'سماور', 'بستنی', 'پناه', 'امیرعلی',
    'ماهلین', 'شاهان', 'رایان', 'مهرسام', 'دما', 'درجه', 'در هزار', 'سال',
]


def _norm(text):
    """حذف نویسه‌های بی‌اثر (نیم‌فاصله، علائم) برای تطبیق کلمات کلیدی."""
    return re.sub('[\u200c\u200f\u200e\u0640،؛:.,!?«»"\'()\-–—]', '', text).strip()


KEYWORD_SET = {_norm(k) for k in KEYWORDS}
KEYWORD_SET = {k for k in KEYWORD_SET if k}
PUNCT_ONLY = re.compile(r'^[،؛:.,!?»«"\'()\-–—]+$')


def fa(t):
    return get_display(arabic_reshaper.reshape(t))


def font(size, bold=True):
    # همهٔ متن‌ها بولد می‌شوند به‌جز جایی که صریحاً سطح دوم خواسته شود
    return ImageFont.truetype(FONT_BOLD if bold else FONT_BODY, size)


def is_keyword(word):
    clean = _norm(word)
    if not clean:
        return False
    if clean in KEYWORD_SET:
        return True
    # مشتقات کوتاه: «متروی» از «مترو»، «بارش‌ها» از «بارش»
    return any(clean.startswith(k) and len(clean) - len(k) <= 2 for k in KEYWORD_SET if len(k) > 2)


# ---------- شکستن خط بر اساس عرض واقعی ----------

def measure(draw, text, fnt):
    return draw.textlength(fa(text), font=fnt)


MULTIWORD = sorted([k for k in KEYWORDS if ' ' in _norm(k)], key=len, reverse=True)


def chunks_of(text):
    """متن را به تکه‌ها می‌شکند؛ عبارت کلیدی چندکلمه‌ای یک تکهٔ به‌هم‌پیوسته می‌ماند.

    این کار لازم است تا «میراث جهانی» یک واحد رنگی شود، بی‌آنکه فاصله‌اش از بین برود.
    نکته: جای‌نگهدار به علائم چسبیده («سیستان و بلوچستان،») نباید تکه‌تکه شود؛
    وگرنه جای‌نگهدارِ بازیابی‌نشده به‌صورت رقم روی اسلاید چاپ می‌شود.
    """
    placeholders = {}
    out = text
    for index, phrase in enumerate(MULTIWORD):
        pattern = re.escape(phrase).replace('\\ ', '[\\s\\u200c]+')
        key = f'\x00{index}\x00'

        def repl(match, key=key):
            placeholders[key] = match.group(0)
            return key

        out = re.sub(pattern, repl, out)

    chunks = []
    for raw in re.findall(r'\x00\d+\x00|[^\s\x00]+', out):
        piece = placeholders.get(raw, raw)
        if PUNCT_ONLY.match(piece) and chunks:
            chunks[-1] += piece          # «،» و «:» به واژهٔ قبلی می‌چسبند
        else:
            chunks.append(piece)
    return chunks


def layout(draw, text, max_w, fnt):
    """متن را به سطرهایی می‌شکند که هر سطر در max_w جا شود."""
    lines, cur, cur_w = [], [], 0.0
    space = draw.textlength(' ', font=fnt)
    for chunk in chunks_of(text):
        w = draw.textlength(fa(chunk), font=fnt)
        add = w if not cur else w + space
        if not cur or cur_w + add <= max_w:
            cur.append(chunk)
            cur_w += add
        else:
            lines.append(cur)
            cur, cur_w = [chunk], w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, max_w, start, min_size, spacing, max_lines=6):
    """بزرگ‌ترین قلمی که متن را در max_lines سطر و عرض max_w جا کند."""
    size = start
    while size > min_size:
        fnt = font(size)
        lines = layout(draw, text, max_w, fnt)
        over = any(
            sum(draw.textlength(fa(c), font=fnt) for c in line)
            + draw.textlength(' ', font=fnt) * (len(line) - 1) > max_w
            for line in lines
        )
        if not over and len(lines) <= max_lines:
            return fnt, lines, spacing
        size -= 2
    fnt = font(min_size)
    return fnt, layout(draw, text, max_w, fnt), spacing


def draw_chunks(draw, x_right, y, chunks, fnt, base_fill, keyword_fill):
    """یک سطر را از راست به چپ و تکه‌به‌تکه می‌کشد؛ واژهٔ نخست فارسی راست‌ترین است."""
    space = draw.textlength(' ', font=fnt)
    x = x_right
    for chunk in chunks:
        value = fa(chunk)
        w = draw.textlength(value, font=fnt)
        x -= w
        fill = keyword_fill if is_keyword(chunk) else base_fill
        draw.text((x, y), value, font=fnt, fill=fill)
        x -= space
    return x_right - x - space


def draw_paragraph(draw, x_right, y, text, fill, start=46, min_size=30, spacing=16,
                   max_w=None, max_lines=6, keyword_fill=None, center=False, dark=True):
    """پاراگراف راست‌چین با برجسته‌سازی کلمات کلیدی، با ترتیب صحیح فارسی."""
    max_w = max_w or (x_right - 70)
    if keyword_fill is None:
        keyword_fill = ORANGE_FOR[dark]

    fnt, lines, sp = fit_lines(draw, text, max_w, start, min_size, spacing, max_lines)
    space = draw.textlength(' ', font=fnt)
    for line in lines:
        line_w = sum(draw.textlength(fa(c), font=fnt) for c in line) + space * (len(line) - 1)
        right = (W + line_w) / 2 if center else x_right
        draw_chunks(draw, right, y, line, fnt, fill, keyword_fill)
        y += fnt.size + sp
    return y


# ---------- پس‌زمینه ----------

def grid_bg(base, seed=7, dark=True, size=None):
    """گرید بسیار محو + ذرات کم‌رنگ + هالهٔ نارنجی گوشه."""
    bw, bh = size or (W, H)
    img = Image.new('RGB', (bw, bh), base)
    overlay = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    rnd = random.Random(seed)

    step = 108
    grid_col = (255, 255, 255, 12) if dark else (42, 66, 98, 16)
    dot_col = (255, 255, 255, 26) if dark else (42, 66, 98, 34)

    for x in range(0, bw, step):
        d.line([(x, 0), (x, bh)], fill=grid_col, width=1)
    for y in range(0, bh, step):
        d.line([(0, y), (bw, y)], fill=grid_col, width=1)
    for x in range(step, bw, step):
        for y in range(step, bh, step):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=dot_col)

    # ذرات کم و محو
    for _ in range(34):
        x, y = rnd.randint(0, bw), rnd.randint(0, bh)
        r = rnd.randint(2, 5)
        a = rnd.randint(16, 44)
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=(255, 255, 255, a) if dark else (240, 63, 43, a))

    img = Image.alpha_composite(img.convert('RGBA'), overlay)

    # هالهٔ نارنجی ملایم گوشهٔ بالا-چپ
    glow = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-300, -340, 460, 260], fill=(232, 138, 38, 46))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img = Image.alpha_composite(img, glow)
    return img.convert('RGB')


# ---------- لوگو ----------

_LOGO_CACHE = {}


def paste_logo(img, dark, width=250, margin_right=64, bottom=44):
    """لوگوی برند را پایین-راست می‌گذارد (نسخهٔ سفید روی تیره، مشکی روی روشن)."""
    path = LOGO_LIGHT if dark else LOGO_DARK
    if path not in _LOGO_CACHE:
        _LOGO_CACHE[path] = Image.open(path).convert('RGBA')
    logo = _LOGO_CACHE[path]
    ratio = width / logo.width
    logo = logo.resize((width, int(logo.height * ratio)), Image.LANCZOS)
    x = W - margin_right - logo.width
    y = H - bottom - logo.height
    img.paste(logo, (x, y), logo)
    return img


def header_footer(img, idx, total, kicker, dark=False):
    """بالا: کیکر نارنجی + خط؛ پایین: نشانگر اسلاید، لوگو و آدرس."""
    d = ImageDraw.Draw(img)
    sub = SUB_DARK if dark else SUB_LIGHT

    d.text((W - 64, 58), fa(kicker), font=font(36), fill=ORANGE, anchor='ra')
    d.rectangle([W - 64 - 168, 116, W - 64, 123], fill=ORANGE)

    d.text((64, H - 92), f'{idx} / {total}', font=font(34), fill=sub, anchor='la')
    d.text((64, H - 48), 'sarzaminaryan.ir', font=font(30), fill=sub, anchor='la')
    return d


def finish(img, idx, total, kicker, dark):
    """فوتر مشترک: لوگو + شمارهٔ اسلاید + آدرس."""
    header_footer(img, idx, total, kicker, dark=dark)
    paste_logo(img, dark)
    return img




def base_rgb(img, dark):
    """رنگ زمینه را از گوشهٔ سمت چپ-پایین نمونه می‌گیرد تا نوار محافظ هم‌رنگ شود."""
    return img.getpixel((6, H - 6))[:3]


def ghost_map(img, dark, width=660, center_y=1060, alpha=30):
    """سایهٔ کم‌رنگ نقشهٔ ایران در پس‌زمینه (از همین لوگو استخراج می‌شود)."""
    path = LOGO_LIGHT if dark else LOGO_DARK
    if path not in _LOGO_CACHE:
        _LOGO_CACHE[path] = Image.open(path).convert('RGBA')
    logo = _LOGO_CACHE[path]
    crop = logo.crop((0, 0, int(logo.width * 0.47), logo.height))
    ratio = width / crop.width
    crop = crop.resize((width, int(crop.height * ratio)), Image.LANCZOS)
    color = (255, 255, 255) if dark else (42, 66, 98)
    tint = Image.new('RGBA', crop.size, color + (0,))
    tint.putalpha(crop.getchannel('A').point(lambda v: v * alpha // 255))
    x = (W - crop.width) // 2
    y = center_y - crop.height // 2
    img.paste(tint, (x, y), tint)
    return img



def lower_card(img, dark, title, items, top=880):
    """کارت پایین اسلاید: عنوان کوچک + فهرست سه‌گانه، برای پر کردن فضای خالی."""
    if not items:
        return img
    d = ImageDraw.Draw(img)
    accent = ORANGE_FOR[dark]
    fg = WHITE if dark else NAVY
    sub = SUB_DARK if dark else SUB_LIGHT

    card_img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card_img)
    height = 96 + 62 * len(items)
    cd.rounded_rectangle([64, top, W - 64, top + height], radius=28,
                         fill=(255, 255, 255, 18) if dark else (255, 255, 255, 150),
                         outline=(*accent, 110), width=3)
    img = Image.alpha_composite(img.convert('RGBA'), card_img).convert('RGB')
    d = ImageDraw.Draw(img)

    d.text((W - 104, top + 26), fa(title), font=font(34), fill=accent, anchor='ra')
    y = top + 92
    for item in items[:3]:
        d.ellipse([W - 112, y + 16, W - 100, y + 28], fill=accent)
        d.text((W - 132, y), fa(item), font=font(34), fill=fg if dark else fg, anchor='ra')
        y += 62
    return img


# ---------- اسلایدها ----------

def slide_cover(post, idx, total, style):
    dark = style != 'cream'
    img = grid_bg(NAVY if style == 'navy' else (NAVY_D if dark else CREAM), seed=idx * 13 + 1, dark=dark)
    d = header_footer(img, idx, total, post['kicker'], dark=dark)
    fg = WHITE if dark else NAVY
    sub = SUB_DARK if dark else GREY

    y = 220
    y = draw_paragraph(d, W - 64, y, post['cover_title'], fg, start=94, min_size=56,
                       spacing=18, max_lines=4, dark=dark)
    y += 26
    y = draw_paragraph(d, W - 64, y, post['cover_sub'], sub, start=44, min_size=30,
                       spacing=14, max_lines=3, dark=dark)
    y += 58

    # باکس سؤال
    d.rounded_rectangle([64, y, W - 64, y + 176], radius=30, fill=(232, 138, 38) if dark else NAVY)
    d.text((W - 104, y + 40), fa('سؤال امروز'), font=font(38), fill=WHITE, anchor='ra')
    d.text((W - 104, y + 98), fa(post['question']), font=font(48), fill=WHITE, anchor='ra')

    # چیپ‌های «معما» برای پر کردن فضای میانی و ایجاد ریتم
    tags = post.get('tags') or []
    if tags:
        ty = y + 236
        cx = W - 64
        for tag in tags[:3]:
            label = fa(tag)
            tw = d.textlength(label, font=font(32)) + 60
            if cx - tw < 64:
                break
            d.rounded_rectangle([cx - tw, ty, cx, ty + 64], radius=32,
                                outline=ORANGE_FOR[dark], width=3)
            d.text((cx - 30, ty + 16), label, font=font(32), fill=ORANGE_FOR[dark], anchor='ra')
            cx -= tw + 16

    # نقشهٔ کم‌رنگ ایران، فقط در فضای خالی میانی-پایین (پشت هیچ متنی نمی‌رود)
    ghost_map(img, dark, width=470, center_y=900, alpha=30)

    d = ImageDraw.Draw(img)
    d.text((W // 2, H - 268), fa(post.get('swipe_text', 'ورق بزن تا پاسخ را ببینی')), font=font(38), fill=sub, anchor='ma')
    return finish(img, idx, total, post['kicker'], dark)


def slide_clue(post, idx, total, clue, style):
    dark = style != 'cream'
    img = grid_bg(NAVY if style == 'navy' else (NAVY_D if dark else CREAM), seed=idx * 7 + 11, dark=dark)
    d = header_footer(img, idx, total, post['kicker'], dark=dark)
    fg = WHITE if dark else NAVY
    sub = SUB_DARK if dark else SUB_LIGHT

    y = 236
    d.text((W - 64, y), fa(clue['label']), font=font(42), fill=ORANGE, anchor='ra')
    y += 104
    y = draw_paragraph(d, W - 64, y, clue['title'], fg, start=78, min_size=46,
                       spacing=16, max_lines=4, dark=dark)
    y += 34
    y = draw_paragraph(d, W - 64, y, clue['body'], sub, start=46, min_size=30,
                       spacing=18, max_lines=5, dark=dark)
    if y < 860:
        img = lower_card(img, dark, 'کلیدواژه‌های این سرنخ', post.get('tags', []), top=900)
    return finish(img, idx, total, post['kicker'], dark)


def slide_answer(post, idx, total, style):
    dark = True
    img = grid_bg(NAVY, seed=idx * 5 + 21, dark=True)
    d = header_footer(img, idx, total, post['kicker'], dark=True)

    y = 226
    d.text((W - 64, y), fa('پاسخ'), font=font(42), fill=ORANGE, anchor='ra')
    y += 108
    y = draw_paragraph(d, W - 64, y, post['answer'], WHITE, start=126, min_size=66,
                       spacing=12, max_lines=2)
    y += 26
    y = draw_paragraph(d, W - 64, y, post['answer_sub'], SUB_DARK, start=46, min_size=30,
                       spacing=16, max_lines=4)

    # کارت عدد کلیدی
    if post.get('stat_value'):
        cy = max(y + 74, 690)
        cy = min(cy, H - 500)
        card = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([64, cy, W - 64, cy + 372], radius=32,
                             fill=(255, 255, 255, 24), outline=(232, 138, 38, 150), width=3)
        img = Image.alpha_composite(img.convert('RGBA'), card).convert('RGB')
        d = ImageDraw.Draw(img)
        d.text((W // 2, cy + 34), fa(post['stat_value']), font=font(122), fill=ORANGE, anchor='ma')
        y2 = draw_paragraph(d, W - 110, cy + 196, post['stat_unit'], WHITE, start=42,
                            min_size=26, spacing=10, max_lines=2)
        draw_paragraph(d, W - 110, max(y2 + 16, cy + 262), post['stat_note'], SUB_DARK,
                       start=32, min_size=22, spacing=8, max_lines=3)
    return finish(img, idx, total, post['kicker'], dark)


def slide_fact(post, idx, total, style):
    dark = style != 'cream'
    img = grid_bg(NAVY_D if dark else CREAM, seed=idx * 9 + 31, dark=dark)
    d = header_footer(img, idx, total, post['kicker'], dark=dark)
    fg = WHITE if dark else NAVY
    sub = SUB_DARK if dark else SUB_LIGHT

    y = 226
    d.text((W - 64, y), fa('نکتهٔ داده‌ای'), font=font(42), fill=ORANGE, anchor='ra')
    y += 104
    y = draw_paragraph(d, W - 64, y, post['fact_title'], fg, start=72, min_size=44,
                       spacing=16, max_lines=3, dark=dark)
    y += 28
    y = draw_paragraph(d, W - 64, y, post['fact_body'], sub, start=46, min_size=28,
                       spacing=16, max_lines=6, dark=dark)
    y += 40

    # باکس منبع
    box_h = 168
    if y + box_h < H - 210:
        d.rounded_rectangle([64, y, W - 64, y + box_h], radius=26, outline=ORANGE, width=4)
        d.text((W - 104, y + 26), fa('منبع'), font=font(36), fill=ORANGE, anchor='ra')
        draw_paragraph(d, W - 104, y + 78, post['source'], fg, start=36, min_size=22,
                       spacing=8, max_lines=2, dark=dark)
        if y + box_h < 1000:
            img = lower_card(img, dark, 'یادآوری', post.get('reminders', []), top=y + box_h + 46)
    return finish(img, idx, total, post['kicker'], dark)


def slide_records(post, idx, total, style):
    """اسلاید «از بقیهٔ ایران»: سه رکورد کشوری که پاسخ این پست را لو نمی‌دهند."""
    items = post.get('records') or []
    dark = style != 'cream'
    img = grid_bg(NAVY if dark else CREAM, seed=idx * 11 + 53, dark=dark)
    d = header_footer(img, idx, total, post['kicker'], dark=dark)
    fg = WHITE if dark else NAVY
    sub = SUB_DARK if dark else SUB_LIGHT

    y = 210
    d.text((W - 64, y), fa('رکوردهای ایران'), font=font(42), fill=ORANGE, anchor='ra')
    y += 70
    y = draw_paragraph(d, W - 64, y, 'کمترین‌ها و بیشترین‌های کشور', fg,
                       start=50, min_size=36, spacing=12, max_lines=1, dark=dark)
    y += 10
    y = draw_paragraph(d, W - 64, y, 'این‌ها جواب این پست نیستند؛ رکوردهای واقعی از جای دیگر ایران‌اند.',
                       sub, start=32, min_size=24, spacing=8, max_lines=2, dark=dark)
    y += 26

    cards = items[:3]
    gap = 20
    card_h = int(min(180, (1116 - y - gap * (len(cards) - 1)) / max(len(cards), 1)))
    for i, rec in enumerate(cards):
        card_top = y
        card_img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card_img)
        cd.rounded_rectangle([64, card_top, W - 64, card_top + card_h], radius=26,
                             fill=(255, 255, 255, 18) if dark else (255, 255, 255, 170),
                             outline=(*ORANGE_FOR[dark], 120), width=3)
        img = Image.alpha_composite(img.convert('RGBA'), card_img).convert('RGB')
        d = ImageDraw.Draw(img)

        d.text((104, card_top + 20), str(i + 1), font=font(38), fill=ORANGE_FOR[dark], anchor='la')
        y2 = draw_paragraph(d, W - 104, card_top + 20, rec['text'], fg, start=38,
                            min_size=26, spacing=6, max_lines=2, dark=dark, max_w=W - 250)
        draw_paragraph(d, W - 104, card_top + card_h - 52, rec['source'], sub,
                       start=26, min_size=18, spacing=4, max_lines=1, dark=dark,
                       max_w=W - 250)
        y = card_top + card_h + gap

    # منبع مشترک، پایین صفحه
    d.text((W - 64, 1140), fa('منبع‌ها: ثبت احوال، مرکز رصد جمعیت، وزارت نیرو'),
           font=font(26), fill=sub, anchor='ra')
    return finish(img, idx, total, post['kicker'], dark)


def slide_cta(post, idx, total, style):
    img = grid_bg(NAVY, seed=idx * 3 + 41, dark=True)
    d = header_footer(img, idx, total, post['kicker'], dark=True)

    y = 280
    y = draw_paragraph(d, W - 64, y, post['cta_title'], WHITE, start=82, min_size=48,
                       spacing=18, max_lines=3)
    y += 28
    y = draw_paragraph(d, W - 64, y, post['cta_body'], SUB_DARK, start=46, min_size=30,
                       spacing=16, max_lines=3)
    y += 54

    d.rounded_rectangle([64, y, W - 64, y + 178], radius=30, fill=ORANGE)
    d.text((W - 104, y + 38), fa('ادامهٔ مطلب در سایت'), font=font(40), fill=WHITE, anchor='ra')
    d.text((W - 104, y + 100), post['cta_url'], font=_latin_fit(d, post['cta_url'], W - 260, 42),
           fill=WHITE, anchor='ra')

    d.text((W // 2, y + 250), fa('ذخیره کن و برای دوستت بفرست'), font=font(40),
           fill=SUB_DARK, anchor='ma')
    return finish(img, idx, total, post['kicker'], True)


def slide_source(post, idx, total, style):
    """کادر آخر: سلب مسئولیت + نام منبع. عدد را قطعی اعلام نمی‌کنیم."""
    dark = style != 'cream'
    img = grid_bg(NAVY_D if dark else CREAM, seed=idx * 13 + 71, dark=dark)
    d = header_footer(img, idx, total, post['kicker'], dark=dark)
    fg = WHITE if dark else NAVY
    sub = SUB_DARK if dark else SUB_LIGHT

    y = 210
    d.text((W - 64, y), fa('پیش از باور کردن'), font=font(40), fill=ORANGE, anchor='ra')
    y += 92
    y = draw_paragraph(d, W - 64, y, post.get('cover_title', ''), fg, start=52,
                       min_size=36, spacing=14, max_lines=2, dark=dark)
    y += 26

    # جعبهٔ هشدار
    box = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(box)
    bd.rounded_rectangle([64, y, W - 64, y + 404], radius=30,
                         fill=(232, 138, 38, 30) if dark else (255, 255, 255, 200),
                         outline=(*ORANGE, 190), width=4)
    img = Image.alpha_composite(img.convert('RGBA'), box).convert('RGB')
    d = ImageDraw.Draw(img)

    d.text((W - 104, y + 30), fa('سلب مسئولیت'), font=font(34), fill=ORANGE, anchor='ra')
    yy = draw_paragraph(d, W - 104, y + 92, post.get('disclaimer', ''), fg,
                        start=40, min_size=28, spacing=14, max_lines=6, dark=dark)

    # منبع، زیر جعبه
    yy = max(yy + 28, y + 424)
    d.text((W - 64, yy), fa('منبع'), font=font(32), fill=ORANGE, anchor='ra')
    yy = draw_paragraph(d, W - 64, yy + 54, post.get('source_name', ''), sub,
                        start=34, min_size=24, spacing=10, max_lines=3, dark=dark)

    # دعوت به سایت، پایین
    by = min(max(yy + 60, 980), 1060)
    d.rounded_rectangle([64, by, W - 64, by + 150], radius=26, fill=ORANGE)
    d.text((W - 100, by + 26), fa('همهٔ «ترین»ها در سایت'), font=font(34), fill=WHITE, anchor='ra')
    d.text((W - 100, by + 82), post['cta_url'], font=_latin_fit(d, post['cta_url'], W - 240, 36),
           fill=WHITE, anchor='ra')
    return finish(img, idx, total, post['kicker'], dark)


def _latin_fit(draw, text, max_w, start=42, min_size=20):
    size = start
    while size > min_size and draw.textlength(text, font=font(size)) > max_w:
        size -= 2
    return font(size)


def render_post(post, outdir):
    os.makedirs(outdir, exist_ok=True)
    if not post.get('records'):
        post['records'] = records_iran.pick(post, 3)
    total = 2 + len(post['clues']) + 2 + (1 if post.get('records') else 0)
    style = post.get('style', 'navy')
    imgs = [slide_cover(post, 1, total, style)]
    n = 2
    for clue in post['clues']:
        imgs.append(slide_clue(post, n, total, clue, style))
        n += 1
    imgs.append(slide_answer(post, n, total, style)); n += 1
    imgs.append(slide_fact(post, n, total, style)); n += 1
    if post.get('records'):
        imgs.append(slide_records(post, n, total, style)); n += 1
    if post.get('disclaimer'):
        imgs.append(slide_source(post, n, total, style))
    else:
        imgs.append(slide_cta(post, n, total, style))
    for i, im in enumerate(imgs, 1):
        im.save(os.path.join(outdir, f'slide-{i:02d}.jpg'), quality=92)
    return len(imgs)

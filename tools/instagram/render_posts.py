#!/usr/bin/env python3
"""رندر کاروسل اینستاگرام سرزمین آریاییان — PIL، سایز ۱۰۸۰×۱۳۵۰ (۴:۵)."""
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, textwrap, os

W, H = 1080, 1350
NAVY = (42, 66, 98)
NAVY_D = (30, 47, 71)
RED = (240, 63, 43)
CREAM = (244, 240, 230)
CREAM_D = (237, 233, 221)
GREY = (95, 107, 128)
WHITE = (255, 255, 255)

FONT_BOLD = 'wp-content/themes/sarzaminaryan-child/assets/fonts/og/Vazirmatn-Bold.ttf'
FONT_BODY = 'wp-content/themes/sarzaminaryan-child/assets/fonts/yekan/yekan.ttf'

def fa(t):
    return get_display(arabic_reshaper.reshape(t))

def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_BODY, size)

def wrap_fa(text, max_chars):
    """شکستن متن فارسی بر اساس کلمه (قبل از reshape)."""
    words = text.split()
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if len(t) <= max_chars:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_font(draw, text, max_w, start=40, min_size=22, bold=False):
    """کوچک‌ترین قلمی که متن فارسی reshape‌شده را در عرض max_w جا می‌دهد."""
    if not text:
        return font(start, bold=bold)
    size = start
    v = fa(text)
    while size > min_size:
        f = font(size, bold=bold)
        if draw.textlength(v, font=f) <= max_w:
            return f
        size -= 2
    return font(min_size, bold=bold)


def _latin_fit(draw, text, max_w, start=44, min_size=20):
    """قلم خودتنظیم برای متن لاتین (بدون reshape)."""
    size = start
    while size > min_size and draw.textlength(text, font=font(size)) > max_w:
        size -= 2
    return font(size)


def wrap_fa_fit(draw, text, max_w, start=46, min_size=30, bold=False, spacing=14):
    """چندخطی با قلم خودتنظیم بر اساس عرض واقعی پیکسل."""
    size = start
    while size > min_size:
        f = font(size, bold=bold)
        lines, cur = [], ''
        for w in text.split():
            t = (cur + ' ' + w).strip()
            if draw.textlength(fa(t), font=f) <= max_w:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        over = any(draw.textlength(fa(l), font=f) > max_w for l in lines)
        max_lines = 6
        if not over and len(lines) <= max_lines and (size <= start // 2 or len(lines) <= 4):
            return f, lines, spacing
        size -= 2
    f = font(min_size, bold=bold)
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if draw.textlength(fa(t), font=f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return f, lines, spacing


def draw_rtl_fit(draw, xy, text, fill, start=46, min_size=28, bold=False, max_w=None, spacing=14):
    """متن راست‌چین با قلم خودتنظیم تا هرگز از عرض کادر بیرون نزند."""
    x, y = xy
    max_w = max_w or (x - 70)
    f, lines, sp = wrap_fa_fit(draw, text, max_w, start=start, min_size=min_size, bold=bold, spacing=spacing)
    for ln in lines:
        draw.text((x, y), fa(ln), font=f, fill=fill, anchor='ra')
        y += f.size + sp
    return y

def draw_rtl(draw, xy, text, fnt, fill, anchor='ra', spacing=14, max_w=None, max_chars=None):
    """متن راست‌چین با شکستن خودکار. xy = گوشهٔ راست بالا."""
    x, y = xy
    if max_chars:
        lines = wrap_fa(text, max_chars)
    else:
        lines = [text]
    for ln in lines:
        v = fa(ln)
        draw.text((x, y), v, font=fnt, fill=fill, anchor=anchor)
        y += fnt.size + spacing
    return y

def grid_bg(base, seed=7, light=True):
    img = Image.new('RGB', (W, H), base)
    d = ImageDraw.Draw(img, 'RGBA')
    rnd = random.Random(seed)
    step = 90
    grid_col = (255, 255, 255, 26) if light else (42, 66, 98, 40)
    for x in range(0, W, step):
        d.line([(x, 0), (x, H)], fill=grid_col, width=2)
    for y in range(0, H, step):
        d.line([(0, y), (W, y)], fill=grid_col, width=2)
    # نقاط تقاطع
    for x in range(step, W, step):
        for y in range(step, H, step):
            d.ellipse([x-4, y-4, x+4, y+4], fill=(255, 255, 255, 70) if light else (42, 66, 98, 90))
    # ذرات تصادفی
    for _ in range(70):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        r = rnd.randint(2, 6)
        a = rnd.randint(40, 130)
        d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 255, 255, a) if light else (240, 63, 43, a))
    # هالهٔ قرمز گوشهٔ بالا
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-260, -320, 420, 240], fill=(240, 63, 43, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img = Image.alpha_composite(img.convert('RGBA'), glow).convert('RGB')
    return img

def header_footer(img, idx, total, kicker, dark=False):
    d = ImageDraw.Draw(img)
    fg = WHITE if dark else NAVY
    sub = GREY if dark else (120, 130, 145)
    # کیکر بالا
    d.text((W-70, 60), fa(kicker), font=font(34), fill=RED, anchor='ra')
    # خط قرمز زیر کیکر
    d.rectangle([W-70-180, 118, W-70, 126], fill=RED)
    # فوتر
    d.text((W-70, H-110), fa('سرزمین آریاییان'), font=font(36), fill=fg, anchor='ra')
    d.text((70, H-110), f'{idx} / {total}', font=font(36, bold=False), fill=sub, anchor='la')
    d.text((W//2, H-52), 'sarzaminaryan.ir', font=font(30, bold=True), fill=sub, anchor='ma')
    return d

def slide_cover(post, idx, total, style):
    if style == 'navy':
        img = grid_bg(NAVY, seed=idx*13+1, light=True)
        dark = True
    elif style == 'cream':
        img = grid_bg(CREAM, seed=idx*13+2, light=False)
        dark = False
    else:
        img = grid_bg(NAVY_D, seed=idx*13+3, light=True)
        dark = True
    d = header_footer(img, idx, total, post['kicker'], dark=dark)
    fg = WHITE if dark else NAVY
    sub = (200, 210, 225) if dark else GREY
    y = 240
    y = draw_rtl_fit(d, (W-70, y), post['cover_title'], fg, start=92, min_size=54)
    y += 30
    y = draw_rtl_fit(d, (W-70, y), post['cover_sub'], sub, start=44, min_size=30, bold=False)
    y += 60
    # باکس سؤال
    box = [70, y, W-70, y+170]
    d.rounded_rectangle(box, radius=28, fill=RED if dark else NAVY)
    d.text((W-110, y+42), fa('سؤال امروز'), font=font(40), fill=WHITE, anchor='ra')
    d.text((W-110, y+98), fa(post['question']), font=font(48), fill=WHITE, anchor='ra')
    # راهنما پایین
    d.text((W//2, H-230), fa('ورق بزن و جواب را پیدا کن'), font=font(40, bold=False), fill=sub, anchor='ma')
    return img

def slide_clue(post, idx, total, clue, style):
    if style == 'cream':
        img = grid_bg(CREAM, seed=idx*7+11, light=False)
        dark = False
    else:
        img = grid_bg(NAVY if idx % 2 else NAVY_D, seed=idx*7+11, light=True)
        dark = True
    d = header_footer(img, idx, total, post['kicker'], dark=dark)
    fg = WHITE if dark else NAVY
    sub = (200, 210, 225) if dark else GREY
    y = 230
    d.text((W-70, y), fa(clue['label']), font=font(44), fill=RED, anchor='ra')
    y += 110
    y = draw_rtl_fit(d, (W-70, y), clue['title'], fg, start=76, min_size=44)
    y += 30
    y = draw_rtl_fit(d, (W-70, y), clue['body'], sub, start=46, min_size=30, bold=False, spacing=18)
    return img

def slide_answer(post, idx, total, style):
    img = grid_bg(NAVY, seed=idx*5+21, light=True)
    d = header_footer(img, idx, total, post['kicker'], dark=True)
    y = 250
    d.text((W-70, y), fa('پاسخ'), font=font(44), fill=RED, anchor='ra')
    y += 110
    y = draw_rtl_fit(d, (W-70, y), post['answer'], WHITE, start=120, min_size=64)
    y += 30
    y = draw_rtl_fit(d, (W-70, y), post['answer_sub'], (200, 210, 225), start=46, min_size=30, bold=False, spacing=18)
    # کارت عدد کلیدی — روی لایهٔ شفاف تا آلفا حفظ شود
    if post.get('stat_value'):
        cy = max(y + 80, 700)
        cy = min(cy, H - 480)
        overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        od.rounded_rectangle([70, cy, W-70, cy+360], radius=30, fill=(255, 255, 255, 22),
                             outline=(255, 255, 255, 70), width=3)
        img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
        d = ImageDraw.Draw(img)
        # عدد بزرگ، وسط‌چین بالای کارت
        d.text((W//2, cy+34), fa(post['stat_value']), font=font(120), fill=RED, anchor='ma')
        # برچسب، وسط‌چین
        y2 = draw_rtl_fit(d, (W-120, cy+186), post['stat_unit'], WHITE, start=42, min_size=26, spacing=10)
        y2 = max(y2, cy+250)
        draw_rtl_fit(d, (W-120, y2), post['stat_note'], (200, 210, 225), start=32, min_size=22,
                     bold=False, spacing=8)
    return img

def slide_fact(post, idx, total, style):
    if style == 'cream':
        img = grid_bg(CREAM, seed=idx*9+31, light=False)
        dark = False
    else:
        img = grid_bg(NAVY_D, seed=idx*9+31, light=True)
        dark = True
    d = header_footer(img, idx, total, post['kicker'], dark=dark)
    fg = WHITE if dark else NAVY
    sub = (200, 210, 225) if dark else GREY
    y = 230
    d.text((W-70, y), fa('نکتهٔ داده‌ای'), font=font(44), fill=RED, anchor='ra')
    y += 110
    y = draw_rtl_fit(d, (W-70, y), post['fact_title'], fg, start=70, min_size=42)
    y += 25
    y = draw_rtl_fit(d, (W-70, y), post['fact_body'], sub, start=46, min_size=28, bold=False, spacing=16)
    y += 30
    # باکس منبع
    d.rounded_rectangle([70, y, W-70, y+150], radius=24, outline=RED, width=4)
    d.text((W-110, y+28), fa('منبع'), font=font(38), fill=RED, anchor='ra')
    d.text((W-110, y+82), fa(post['source']), font=fit_font(d, post['source'], W-220, start=40, min_size=24), fill=fg, anchor='ra')
    return img

def slide_cta(post, idx, total, style):
    img = grid_bg(NAVY, seed=idx*3+41, light=True)
    d = header_footer(img, idx, total, post['kicker'], dark=True)
    y = 280
    y = draw_rtl_fit(d, (W-70, y), post['cta_title'], WHITE, start=80, min_size=48)
    y += 30
    y = draw_rtl_fit(d, (W-70, y), post['cta_body'], (200, 210, 225), start=46, min_size=30, bold=False, spacing=16)
    y += 50
    d.rounded_rectangle([70, y, W-70, y+170], radius=28, fill=RED)
    d.text((W-110, y+40), fa('ادامهٔ مطلب در سایت'), font=font(42), fill=WHITE, anchor='ra')
    d.text((W-110, y+100), post['cta_url'], font=_latin_fit(d, post['cta_url'], W-260, 44), fill=WHITE, anchor='ra')
    d.text((W//2, y+260), fa('ذخیره کن و برای دوستت بفرست'), font=font(42, bold=False), fill=(200, 210, 225), anchor='ma')
    return img

def render_post(post, outdir):
    os.makedirs(outdir, exist_ok=True)
    total = 2 + len(post['clues']) + 2  # cover + clues + answer + fact + cta
    # ترتیب: کاور، سرنخ‌ها، پاسخ، نکته، دعوت
    imgs = []
    imgs.append(slide_cover(post, 1, total, post.get('style', 'navy')))
    n = 2
    for c in post['clues']:
        imgs.append(slide_clue(post, n, total, c, post.get('style', 'navy')))
        n += 1
    imgs.append(slide_answer(post, n, total, post.get('style', 'navy'))); n += 1
    imgs.append(slide_fact(post, n, total, post.get('style', 'navy'))); n += 1
    imgs.append(slide_cta(post, n, total, post.get('style', 'navy')))
    for i, im in enumerate(imgs, 1):
        im.save(os.path.join(outdir, f'slide-{i:02d}.jpg'), quality=92)
    return len(imgs)

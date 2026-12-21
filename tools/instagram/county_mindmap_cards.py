#!/usr/bin/env python3
"""
تولیدکنندهٔ تک‌تصویرهای اینفوگرافیک (Mind-Map سفید، ۴ شاخهٔ بزرگ و واضح)
برای رتبه‌بندی شهرستان‌های ایران در دو سایز پست (1080x1350) و استوری (1080x1920)
همراه با کپشن فارسی تأییدشده.

اصول نسخهٔ نهایی:
- زمینه سفید خالص و ساده
- دلیل اولیهٔ انتخاب شهر درشت و بولد در بالای صفحه
- نام شهر بزرگ، بولد و مشکی در مرکز + نام استان بولد در خط پایین
- فقط ۳ تا ۴ شاخص کاملاً واضح و مردمی (بدون نسبت‌های پیچیده یا شاخص‌های گنگ!)
- باکس‌های بزرگ سفید سایه‌دار با حاشیهٔ خطی رنگی، متصل به مرکز با منحنی‌های Bézier نرم
- دایرهٔ عدد رتبه بزرگ و واضح قبل از عنوان (سمت راست در فارسی)
- رنگ‌بندی معنادار و درخشان:
    * رتبه‌های بالا: سبز فسفری و آبی ناوی
    * رتبه‌های پایین: زرد کهربایی و قرمز نئونی
    * رتبه اصالت شهر (در شهرهای دارای داده): نماد و قاب طلایی (بدون نوشتن کلمهٔ «طلایی»!)
- مقیاس تصویری رتبه‌بندی شهرستان‌ها در پایین هر کارت
- تیتر کلیدی شهر درشت در پایین تصویر (زیر خط مقیاس)
- نام سایت و لوگوی مینیمال، کوچک و ملایم در گوشهٔ پایین-راست

استفاده:
  python3 tools/instagram/county_mindmap_cards.py
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_OUT = REPO_ROOT / "irangeo" / "data" / "out"
LOGO_PATH = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "assets" / "img" / "logo-dark-600.webp"
STATIC_FONT_DIR = Path("/tmp/vazirmatn_static")
FALLBACK_BOLD_FONT = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "assets" / "fonts" / "og" / "Vazirmatn-Bold.ttf"
OUT_ROOT = REPO_ROOT / "tools" / "instagram" / "output" / "counties_mindmap"

sys.path.insert(0, str(REPO_ROOT / "tools" / "instagram"))
import fa_spell_filter  # noqa: E402

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
RESHAPER = arabic_reshaper.ArabicReshaper({
    "delete_harakat": False,
    "support_ligatures": True,
    "use_unshaped_instead_of_isolated": False,
})

# پالت درخشان و چشمگیر طبق دستور مالک
RANK_THEMES = {
    "green": {
        "name": "green",
        "border": (16, 224, 94),       # سبز فسفری درخشان #10E05E
        "circle": (18, 228, 96),       # #12E460
        "circle_fg": (5, 42, 18),      # کنتراست بالا روی فسفری
        "line": (22, 235, 102),
        "chip_bg": (225, 255, 235),
        "chip_fg": (6, 95, 40),
        "track_bg": (218, 252, 230),
    },
    "blue": {
        "name": "blue",
        "border": (11, 82, 184),       # آبی ناوی چشمگیر #0B52B8
        "circle": (10, 68, 158),       # #0A449E
        "circle_fg": (255, 255, 255),
        "line": (20, 104, 214),
        "chip_bg": (229, 240, 255),
        "chip_fg": (10, 56, 132),
        "track_bg": (218, 232, 252),
    },
    "amber": {
        "name": "amber",
        "border": (255, 174, 0),       # زرد کهربایی درخشان #FFAE00
        "circle": (255, 183, 3),       # #FFB703
        "circle_fg": (48, 26, 0),
        "line": (255, 190, 16),
        "chip_bg": (255, 246, 212),
        "chip_fg": (128, 72, 0),
        "track_bg": (255, 240, 194),
    },
    "red": {
        "name": "red",
        "border": (255, 36, 76),       # قرمز نئونی #FF244C
        "circle": (255, 29, 72),       # #FF1D48
        "circle_fg": (255, 255, 255),
        "line": (255, 45, 85),
        "chip_bg": (255, 229, 234),
        "chip_fg": (175, 12, 46),
        "track_bg": (255, 218, 226),
    },
    "gold": {
        "name": "gold",
        "border": (212, 160, 23),      # طلایی متالیک #D4A017
        "circle": (232, 179, 32),      # #E8B320
        "circle_fg": (46, 30, 0),      # کنتراست شیک و خوانا روی طلایی
        "line": (222, 170, 26),
        "chip_bg": (255, 249, 219),
        "chip_fg": (132, 90, 0),
        "track_bg": (252, 240, 196),
    },
}

PROVINCE_FA = {
    "alborz": "استان البرز",
    "ardabil": "استان اردبیل",
    "bushehr": "استان بوشهر",
    "chaharmahal-bakhtiari": "استان چهارمحال و بختیاری",
    "east-azerbaijan": "استان آذربایجان شرقی",
    "fars": "استان فارس",
    "gilan": "استان گیلان",
    "golestan": "استان گلستان",
    "hamadan": "استان همدان",
    "hormozgan": "استان هرمزگان",
    "ilam": "استان ایلام",
    "isfahan": "استان اصفهان",
    "kerman": "استان کرمان",
    "kermanshah": "استان کرمانشاه",
    "khuzestan": "استان خوزستان",
    "kohgiluyeh-boyer-ahmad": "استان کهگیلویه و بویراحمد",
    "kurdistan": "استان کردستان",
    "lorestan": "استان لرستان",
    "markazi": "استان مرکزی",
    "mazandaran": "استان مازندران",
    "north-khorasan": "استان خراسان شمالی",
    "qazvin": "استان قزوین",
    "qom": "استان قم",
    "razavi-khorasan": "استان خراسان رضوی",
    "semnan": "استان سمنان",
    "sistan-baluchestan": "استان سیستان و بلوچستان",
    "south-khorasan": "استان خراسان جنوبی",
    "tehran": "استان تهران",
    "west-azerbaijan": "استان آذربایجان غربی",
    "yazd": "استان یزد",
    "zanjan": "استان زنجان",
}

_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}
_LOGO_CACHE: dict[tuple[int, int], Image.Image] = {}


def fa_num(val: Any) -> str:
    return str(val).translate(FA_DIGITS)


def fmt_int(v: float | int) -> str:
    return fa_num(f"{int(round(v)):,}".replace(",", "٬"))


def fmt_dec(v: float, digits: int = 1) -> str:
    s = f"{v:,.{digits}f}".replace(",", "٬")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return fa_num(s.replace(".", "٫"))


def shape(text: str) -> str:
    return get_display(RESHAPER.reshape(text), base_dir="R")


def get_font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    key = (weight, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    fname = {
        "regular": "Vazirmatn-Regular.ttf",
        "medium": "Vazirmatn-Medium.ttf",
        "semibold": "Vazirmatn-SemiBold.ttf",
        "bold": "Vazirmatn-Bold.ttf",
        "extrabold": "Vazirmatn-ExtraBold.ttf",
        "black": "Vazirmatn-Black.ttf",
    }.get(weight, "Vazirmatn-Bold.ttf")
    p = STATIC_FONT_DIR / fname
    if not p.exists():
        p = FALLBACK_BOLD_FONT
    f = ImageFont.truetype(str(p), size)
    _FONT_CACHE[key] = f
    return f


def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> tuple[int, int]:
    bb = draw.textbbox((0, 0), shape(text), font=font)
    return bb[2] - bb[0], bb[3] - bb[1]


def draw_fa(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, ...],
    anchor: str = "mm",
) -> tuple[int, int, int, int]:
    sh = shape(text)
    bb = draw.textbbox(xy, sh, font=font, anchor=anchor)
    draw.text(xy, sh, font=font, fill=fill, anchor=anchor)
    return bb


def load_subtle_logo(width: int, opacity: float = 0.48) -> Image.Image:
    key = (width, int(opacity * 100))
    if key in _LOGO_CACHE:
        return _LOGO_CACHE[key]
    im = Image.open(LOGO_PATH).convert("RGBA")
    ratio = width / im.width
    h = int(round(im.height * ratio))
    im = im.resize((width, h), Image.Resampling.LANCZOS)
    r, g, b, a = im.split()
    a = a.point(lambda p: int(p * opacity))
    out = Image.merge("RGBA", (r, g, b, a))
    _LOGO_CACHE[key] = out
    return out


def format_value_short(metric_key: str, raw: float) -> str:
    if metric_key == "pop":
        if raw >= 1_000_000:
            return f"{fmt_dec(raw / 1_000_000, 2)} میلیون"
        return f"{fmt_int(raw)} نفر"
    if metric_key in ("female_literacy_rate", "graduate_unemployment_rate"):
        return f"{fmt_dec(raw, 1)}٪"
    if metric_key == "sis":
        return f"{fmt_dec(raw, 1)} امتیاز"
    if metric_key == "elevation_m":
        return f"{fmt_int(raw)} متر"
    if metric_key in ("latitude_deg", "longitude_deg"):
        return f"{fmt_dec(raw, 1)} درجه"
    if metric_key in ("distance_to_tehran_km", "distance_to_capital_km"):
        return f"{fmt_int(raw)} کیلومتر"
    if metric_key == "antiquity":
        return f"{fmt_dec(raw, 1)} امتیاز"
    return fmt_dec(raw, 1)


def human_metric_title(metric_key: str, rank: int, max_rank: int) -> str:
    """فقط عناوین کاملاً ساده، شفاف و مردمی (بدون اصطلاحات گنگ یا نسبتی)."""
    if metric_key == "pop":
        return "پرجمعیت‌ترین" if rank <= max_rank // 2 else "کم‌جمعیت‌ترین"
    if metric_key == "sis":
        return "امتیاز کلی شهرستان"
    if metric_key == "female_literacy_rate":
        return "باسوادی زنان"
    if metric_key == "graduate_unemployment_rate":
        return "کمترین بیکاری تحصیل‌کرده"
    if metric_key == "elevation_m":
        return "مرتفع‌ترین" if rank <= max_rank // 2 else "کم‌ارتفاع‌ترین"
    if metric_key == "latitude_deg":
        return "شمالی‌ترین" if rank <= max_rank // 2 else "جنوبی‌ترین"
    if metric_key == "longitude_deg":
        return "شرقی‌ترین" if rank <= max_rank // 2 else "غربی‌ترین"
    if metric_key == "distance_to_tehran_km":
        return "دورترین از تهران" if rank > max_rank // 2 else "نزدیکی به تهران"
    if metric_key == "antiquity":
        return "رتبه اصالت شهر"
    return metric_key


def scope_text(metric_key: str, max_rank: int) -> str:
    if metric_key == "antiquity":
        return f"از {fa_num(max_rank)} شهر"
    return f"از {fa_num(max_rank)} شهرستان"


def pick_rank_theme(metric_key: str, rank: int, max_rank: int) -> dict[str, Any]:
    # رتبه اصالت شهر همیشه با نماد طلایی (بدون نوشتن کلمهٔ طلایی!)
    if metric_key == "antiquity":
        return RANK_THEMES["gold"]
    ratio = (rank - 1) / max(1, max_rank - 1)
    if rank <= 10 or ratio <= 0.04:
        return RANK_THEMES["green"]
    if ratio <= 0.45:
        return RANK_THEMES["blue"]
    if ratio <= 0.85:
        return RANK_THEMES["amber"]
    return RANK_THEMES["red"]


def draw_gold_seal_star(draw: ImageDraw.ImageDraw, cx: float, cy: float, r_outer: float, r_inner: float, color: tuple[int, ...]) -> None:
    """ستارهٔ ۸پر مینیمال طلایی به عنوان نماد بصری اصالت (بدون متن!)."""
    pts: list[tuple[float, float]] = []
    for i in range(16):
        ang = math.radians(i * 22.5 - 90)
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    draw.polygon(pts, fill=color)


def draw_tapered_bezier(
    draw: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    c1: tuple[float, float],
    c2: tuple[float, float],
    p3: tuple[float, float],
    color: tuple[int, int, int, int],
    w_start: float,
    w_end: float,
    steps: int = 90,
) -> None:
    pts: list[tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (mt**3) * p0[0] + 3 * (mt**2) * t * c1[0] + 3 * mt * (t**2) * c2[0] + (t**3) * p3[0]
        y = (mt**3) * p0[1] + 3 * (mt**2) * t * c1[1] + 3 * mt * (t**2) * c2[1] + (t**3) * p3[1]
        pts.append((x, y))
    for i in range(steps):
        t = i / steps
        w = w_start * (1.0 - t) + w_end * t
        r = w * 0.5
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        draw.line((x0, y0, x1, y1), fill=color, width=max(1, int(round(w))))
        draw.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=color)
    rs = w_start * 0.5
    draw.ellipse((p0[0] - rs, p0[1] - rs, p0[0] + rs, p0[1] + rs), fill=color)


def load_county_datasets() -> tuple[dict[str, dict[str, dict[str, Any]]], dict[str, int], dict[str, tuple[int, int]]]:
    data: dict[str, dict[str, dict[str, Any]]] = {}
    max_ranks: dict[str, int] = {}
    for p in sorted(DATA_OUT.glob("*_county.json")):
        k = p.name.replace("_county.json", "")
        d = json.loads(p.read_text(encoding="utf-8"))
        mp = {r["geo_id"]: r for r in d["rows"] if r.get("rank_country") is not None}
        data[k] = mp
        max_ranks[k] = max(r["rank_country"] for r in mp.values())

    ag = json.loads((DATA_OUT / "aging_index_county.json").read_text(encoding="utf-8"))
    pop_rows = sorted([r for r in ag["rows"] if r.get("population_1395")], key=lambda x: -x["population_1395"])
    pop_rank = {r["geo_id"]: (i + 1, int(r["population_1395"])) for i, r in enumerate(pop_rows)}
    return data, max_ranks, pop_rank


@dataclass
class CountySpec:
    order: int
    slug: str
    geo_id: str
    bottom_title: str
    bottom_title_color: tuple[int, int, int]
    primary_reason: str
    metrics: list[str]
    hook_title: str
    caption_body: str
    hashtags: str


COUNTY_SPECS: list[CountySpec] = [
    CountySpec(
        order=1,
        slug="tehran",
        geo_id="IR-2301",
        bottom_title="بزرگ‌ترین کلانشهر ایران",
        bottom_title_color=(6, 95, 40),
        primary_reason="پرجمعیت‌ترین شهرستان ایران",
        metrics=["pop", "female_literacy_rate", "sis", "graduate_unemployment_rate"],
        hook_title="تهران روی ترازوی ۴۲۹ شهرستان ایران کجا می‌ایستد؟",
        caption_body=(
            "در میان ۴۲۹ شهرستان ایران، تهران تنها در جمعیت رتبهٔ اول نیست؛ "
            "بلکه در باسوادی زنان و امتیاز کلی شهر هم نزدیک صدر جدول ایستاده است:\n\n"
            "• پرجمعیت‌ترین: رتبهٔ ۱ از ۴۲۹ (۸٫۷۴ میلیون نفر)\n"
            "• باسوادی زنان: رتبهٔ ۲ از ۴۲۹ (۹۲٫۸٪)\n"
            "• امتیاز کلی شهرستان: رتبهٔ ۲ از ۴۲۹\n"
            "• کمترین بیکاری تحصیل‌کرده: رتبهٔ ۷۶ از ۴۲۹\n\n"
            "جالب است که حتی پایتخت هم در همهٔ شاخص‌ها رتبهٔ اول ندارد؛ "
            "برای نمونه در امتیاز کلی شهرستان یک پله پایین‌تر از کنگان قرار می‌گیرد."
        ),
        hashtags="#تهران #رتبه‌بندی_شهرها #سرزمین_آریان #جغرافیای_ایران #آمار_ایران #شهرستان‌های_ایران #باسوادی #جمعیت",
    ),
    CountySpec(
        order=2,
        slug="kangan",
        geo_id="IR-1806",
        bottom_title="رتبهٔ ۱ امتیاز کلی کشور",
        bottom_title_color=(6, 95, 40),
        primary_reason="شگفتی صدر جدول در امتیاز کلی شهرستان‌ها",
        metrics=["sis", "graduate_unemployment_rate", "female_literacy_rate", "elevation_m"],
        hook_title="می‌دانستید رتبهٔ ۱ امتیاز کلی در میان ۴۲۹ شهرستان کدام شهر است؟",
        caption_body=(
            "شهرستان کنگان در استان بوشهر، در امتیاز کلی شهرستان‌ها "
            "رتبهٔ نخست کل کشور را به دست آورده است:\n\n"
            "• امتیاز کلی شهرستان: رتبهٔ ۱ از ۴۲۹\n"
            "• کمترین بیکاری تحصیل‌کرده: رتبهٔ ۴ از ۴۲۹ (۷٫۲٪)\n"
            "• باسوادی زنان: رتبهٔ ۵۲ از ۴۲۹ (۸۵٪)\n"
            "• ارتفاع از سطح دریا: رتبهٔ ۴۴۴ از ۴۸۲ (۱۲ متر)\n\n"
            "ترکیب فعالیت‌های اقتصادی و موقعیت ساحلی خلیج فارس "
            "جایگاه متمایزی برای کنگان در کشور ساخته است."
        ),
        hashtags="#کنگان #بوشهر #رتبه‌بندی_شهرها #سرزمین_آریان #خلیج_فارس #جغرافیای_ایران #آمار_ایران #شهرستان‌های_ایران",
    ),
    CountySpec(
        order=3,
        slug="abumusa",
        geo_id="IR-2201",
        bottom_title="تضاد برترین‌ها و کمترین‌ها",
        bottom_title_color=(10, 56, 132),
        primary_reason="کم‌جمعیت‌ترین شهرستان ایران، با دو رتبهٔ ۱ کشوری",
        metrics=["female_literacy_rate", "graduate_unemployment_rate", "pop", "antiquity"],
        hook_title="یک شهرستان هم در رتبهٔ اول و هم در رتبهٔ آخر کشور!",
        caption_body=(
            "ابوموسی یکی از جالب‌ترین تضادها در رتبه‌بندی شهرستان‌های ایران است:\n\n"
            "• باسوادی زنان: رتبهٔ ۱ از ۴۲۹ (۹۸٫۳٪)\n"
            "• کمترین بیکاری تحصیل‌کرده: رتبهٔ ۱ از ۴۲۹ (۱٫۱٪)\n"
            "• کم‌جمعیت‌ترین: رتبهٔ ۴۲۹ از ۴۲۹ (۷٬۴۰۲ نفر)\n"
            "• رتبه اصالت شهر: رتبهٔ ۸۹ از ۹۷ شهر دارای داده اصالت\n\n"
            "توضیح مهم: جمعیت کم ابوموسی (۷٬۴۰۲ نفر) باعث می‌شود میانگین‌های آن "
            "با کلانشهرها قابل مقایسهٔ مستقیم نباشد."
        ),
        hashtags="#ابوموسی #هرمزگان #خلیج_فارس #رتبه‌بندی_شهرها #سرزمین_آریان #جغرافیای_ایران #آمار_ایران #اصالت_شهرها",
    ),
    CountySpec(
        order=4,
        slug="chabahar",
        geo_id="IR-1102",
        bottom_title="جنوبی‌ترین و دورترین",
        bottom_title_color=(175, 12, 46),
        primary_reason="جنوبی‌ترین و دورترین شهرستان ایران از تهران",
        metrics=["longitude_deg", "distance_to_tehran_km", "female_literacy_rate", "antiquity"],
        hook_title="چابهار در جدول شهرستان‌های ایران چه رکوردهایی دارد؟",
        caption_body=(
            "شهرستان چابهار در ساحل دریای عمان، چند جایگاه منحصربه‌فرد در ایران دارد:\n\n"
            "• شرقی‌ترین: رتبهٔ ۱۷ از ۴۲۹\n"
            "• دورترین از تهران: رتبهٔ ۴۲۹ از ۴۲۹ (۱٬۴۵۵ کیلومتر)\n"
            "• باسوادی زنان: رتبهٔ ۴۲۴ از ۴۲۹ (۵۲٫۹٪)\n"
            "• رتبه اصالت شهر: رتبهٔ ۹۷ از ۹۷ شهر دارای داده اصالت\n\n"
            "دوری از مرکز کشور در کنار موقعیت راهبردی اقیانوسی، "
            "تصویری متفاوت از چابهار در مقایسه با سایر شهرهای ایران می‌سازد."
        ),
        hashtags="#چابهار #سیستان_و_بلوچستان #دریای_عمان #رتبه‌بندی_شهرها #سرزمین_آریان #جغرافیای_ایران #آمار_ایران #شهرستان‌های_ایران",
    ),
    CountySpec(
        order=5,
        slug="kuhrang",
        geo_id="IR-1406",
        bottom_title="تضاد ارتفاع و امتیاز",
        bottom_title_color=(128, 72, 0),
        primary_reason="رتبهٔ ۴ ارتفاع در ایران، رتبهٔ ۴۲۹ امتیاز کلی",
        metrics=["elevation_m", "distance_to_tehran_km", "female_literacy_rate", "sis"],
        hook_title="یک شهرستان هم‌زمان در صدر ارتفاع و انتهای امتیاز کلی!",
        caption_body=(
            "کوهرنگ در کوهستان‌های چهارمحال و بختیاری تضادی چشمگیر دارد:\n\n"
            "• مرتفع‌ترین: رتبهٔ ۴ از ۴۸۲ (۲٬۳۴۰ متر)\n"
            "• نزدیکی به تهران: رتبهٔ ۱۴۹ از ۴۲۹ (۳۷۷ کیلومتر)\n"
            "• باسوادی زنان: رتبهٔ ۴۰۷ از ۴۲۹ (۶۰٫۶٪)\n"
            "• امتیاز کلی شهرستان: رتبهٔ ۴۲۹ از ۴۲۹\n\n"
            "این اختلاف نشان می‌دهد که برجستگی طبیعی یک منطقه لزوماً به معنای "
            "برخورداری مشابه در شاخص‌های آموزشی و زیرساختی نیست."
        ),
        hashtags="#کوهرنگ #چهارمحال_و_بختیاری #رتبه‌بندی_شهرها #سرزمین_آریان #جغرافیای_ایران #آمار_ایران #زاگرس #شهرستان‌های_ایران",
    ),
    CountySpec(
        order=6,
        slug="pasargad",
        geo_id="IR-0723",
        bottom_title="رتبهٔ ۱ اصالت و دیرینگی ایران",
        bottom_title_color=(132, 90, 0),
        primary_reason="پراصالت‌ترین شهر تاریخی ایران در رتبه اصالت",
        metrics=["antiquity", "elevation_m", "female_literacy_rate", "pop"],
        hook_title="می‌دانستید رتبهٔ ۱ اصالت و دیرینگی در میان شهرهای ایران کدام شهر است؟",
        caption_body=(
            "شهرستان پاسارگاد در استان فارس جایگاه نخست رتبه اصالت شهرها را در ایران دارد:\n\n"
            "• رتبه اصالت شهر: رتبهٔ ۱ از ۹۷ شهر دارای داده اصالت\n"
            "• مرتفع‌ترین: رتبهٔ ۶۶ از ۴۸۲ (۱٬۷۸۴ متر)\n"
            "• باسوادی زنان: رتبهٔ ۱۹۶ از ۴۲۹ (۷۸٪)\n"
            "• کم‌جمعیت‌ترین: رتبهٔ ۳۹۷ از ۴۲۹ (۳۰٬۱۱۸ نفر)\n\n"
            "شهرستانی کوچک از نظر جمعیت، اما بزرگ‌ترین نماد دیرینگی در فهرست اصالت شهرهای ایران."
        ),
        hashtags="#پاسارگاد #فارس #اصالت_شهرها #رتبه‌بندی_شهرها #سرزمین_آریان #تاریخ_ایران #جغرافیای_ایران #شهرستان‌های_ایران",
    ),
]


def node_positions_quad(mode: str, s: float) -> list[tuple[float, float, str]]:
    """چیدمان متقارن و بسیار جادار ۲×۲ (۲ باکس بزرگ بالا + ۲ باکس بزرگ پایین)."""
    if mode == "post":
        cx, cy = 540 * s, 668 * s
        return [
            (cx + 258 * s, cy - 294 * s, "top-right"),
            (cx - 258 * s, cy - 294 * s, "top-left"),
            (cx + 258 * s, cy + 294 * s, "bot-right"),
            (cx - 258 * s, cy + 294 * s, "bot-left"),
        ]
    else:
        cx, cy = 540 * s, 950 * s
        return [
            (cx + 258 * s, cy - 372 * s, "top-right"),
            (cx - 258 * s, cy - 372 * s, "top-left"),
            (cx + 258 * s, cy + 372 * s, "bot-right"),
            (cx - 258 * s, cy + 372 * s, "bot-left"),
        ]


def render_mindmap(
    spec: CountySpec,
    county_name: str,
    province_slug: str,
    items: list[dict[str, Any]],
    mode: str,
) -> Image.Image:
    s = 2
    w0, h0 = (1080, 1350) if mode == "post" else (1080, 1920)
    W, H = w0 * s, h0 * s

    canvas = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    draw = ImageDraw.Draw(canvas, "RGBA")

    cx = 540 * s
    cy = (668 if mode == "post" else 950) * s

    # --- 1) هدر بالای تصویر: دلیل اولیه درشت و بولد ---
    reason_y = (88 if mode == "post" else 248) * s
    reason_px = 42
    max_reason_w = (w0 - 96) * s
    while reason_px > 26:
        rw, _ = text_size(draw, spec.primary_reason, get_font("black", reason_px * s))
        if rw <= max_reason_w:
            break
        reason_px -= 2
    draw_fa(draw, (cx, reason_y), spec.primary_reason, get_font("black", reason_px * s), (15, 23, 42, 255), anchor="mm")
    draw_fa(draw, (cx, reason_y + 44 * s), "رتبه‌بندی شهرستان‌های ایران  ·  برترین‌ها و کمترین‌ها", get_font("semibold", 22 * s), (100, 116, 139, 255), anchor="mm")
    lw = 160 * s
    draw.line((cx - lw / 2, reason_y + 72 * s, cx + lw / 2, reason_y + 72 * s), fill=(226, 232, 240, 255), width=2 * s)

    # --- 2) بیضی مرکزی و ابعاد بزرگ‌تر باکس‌های ۴تایی ---
    ring_rx = 196 * s
    ring_ry = 148 * s
    outer_rx = (340 if mode == "post" else 360) * s
    outer_ry = (300 if mode == "post" else 380) * s
    draw.ellipse((cx - outer_rx, cy - outer_ry, cx + outer_rx, cy + outer_ry), outline=(243, 246, 250, 255), width=int(1.6 * s))

    positions = node_positions_quad(mode, s)
    node_w = 434 * s
    node_h = (206 if mode == "post" else 222) * s

    # --- 3) رسم شاخه‌های منحنی Bézier رنگی و نرم از مرکز به ۴ باکس ---
    for item, (nx, ny, corner) in zip(items, positions):
        th = item["theme"]
        line_col = (*th["line"], 228)
        dot_col = (*th["border"], 255)

        is_top = corner.startswith("top")
        is_right = corner.endswith("right")

        # نقطهٔ اتصال تمیز روی لبهٔ پایینی (برای بالا) یا بالایی (برای پایین) هر کارت
        tx = nx - (72 * s if is_right else -72 * s)
        ty = (ny + node_h / 2 - 4 * s) if is_top else (ny - node_h / 2 + 4 * s)

        ang = math.atan2(ty - cy, tx - cx)
        sx = cx + math.cos(ang) * (ring_rx - 2 * s)
        sy = cy + math.sin(ang) * (ring_ry - 2 * s)
        dy = ty - sy
        c1 = (sx, sy + dy * 0.48)
        c2 = (tx, ty - dy * 0.48)

        draw_tapered_bezier(draw, (sx, sy), c1, c2, (tx, ty), line_col, 10.0 * s, 5.0 * s, steps=90)
        r0 = 8.0 * s
        draw.ellipse((sx - r0, sy - r0, sx + r0, sy + r0), fill=dot_col, outline=(255, 255, 255, 255), width=int(2.4 * s))

    # --- 4) لایهٔ سایهٔ نرم زیر مرکز و ۴ باکس سفید ---
    shadow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow_layer, "RGBA")
    sd.ellipse((cx - ring_rx, cy - ring_ry + 9 * s, cx + ring_rx, cy + ring_ry + 9 * s), fill=(15, 23, 42, 26))
    for nx, ny, _corner in positions:
        x0, y0, x1, y1 = nx - node_w / 2, ny - node_h / 2, nx + node_w / 2, ny + node_h / 2
        sd.rounded_rectangle((x0, y0 + 8 * s, x1, y1 + 8 * s), radius=28 * s, fill=(15, 23, 42, 34))
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=16 * s))
    canvas.alpha_composite(shadow_layer)
    draw = ImageDraw.Draw(canvas, "RGBA")

    # --- 5) باکس مرکزی سفید بزرگ با نام شهر و استان بولد ---
    draw.ellipse((cx - ring_rx, cy - ring_ry, cx + ring_rx, cy + ring_ry), fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=int(2.6 * s))

    city_px = 122
    max_city_w = (ring_rx - 32 * s) * 2
    while city_px > 64:
        cw, _ = text_size(draw, county_name, get_font("black", city_px * s))
        if cw <= max_city_w:
            break
        city_px -= 4
    draw_fa(draw, (cx, cy - 22 * s), county_name, get_font("black", city_px * s), (11, 15, 23, 255), anchor="mm")

    prov_fa = PROVINCE_FA.get(province_slug, "")
    if prov_fa:
        prov_px = 31
        max_prov_w = (ring_rx - 34 * s) * 2
        while prov_px > 18:
            pw, _ = text_size(draw, prov_fa, get_font("extrabold", prov_px * s))
            if pw <= max_prov_w:
                break
            prov_px -= 1
        draw_fa(draw, (cx, cy + 62 * s), prov_fa, get_font("extrabold", prov_px * s), (15, 23, 42, 255), anchor="mm")

    # --- 6) رسم ۴ باکس سفید سایه‌دار و بسیار درشت ---
    for item, (nx, ny, corner) in zip(items, positions):
        th = item["theme"]
        is_gold = item["key"] == "antiquity"
        x0, y0, x1, y1 = nx - node_w / 2, ny - node_h / 2, nx + node_w / 2, ny + node_h / 2

        draw.rounded_rectangle(
            (x0, y0, x1, y1),
            radius=28 * s,
            fill=(255, 255, 255, 255),
            outline=(*th["border"], 245),
            width=int((3.4 if is_gold else 3.0) * s),
        )

        # نقطهٔ اتصال روی لبهٔ کارت
        is_top = corner.startswith("top")
        is_right = corner.endswith("right")
        ax = nx - (72 * s if is_right else -72 * s)
        ay = (y1 - 1 * s) if is_top else (y0 + 1 * s)
        ra = 7.0 * s
        draw.ellipse((ax - ra, ay - ra, ax + ra, ay + ra), fill=(*th["border"], 255), outline=(255, 255, 255, 255), width=int(2.2 * s))

        # دایرهٔ عدد رتبه بسیار بزرگ در سمت راست (قبل از محدوده/عنوان!)
        rank_str = fa_num(item["rank"])
        n_dig = len(str(item["rank"]))
        circ_r = (48 if mode == "post" else 51) * s
        circ_cx = x1 - 24 * s - circ_r
        circ_cy = y0 + (node_h - 42 * s) / 2 + 6 * s

        draw.ellipse((circ_cx - circ_r, circ_cy - circ_r, circ_cx + circ_r, circ_cy + circ_r), fill=(*th["circle"], 255))
        ir = circ_r - 4.5 * s
        draw.ellipse((circ_cx - ir, circ_cy - ir, circ_cx + ir, circ_cy + ir), outline=(255, 255, 255, 110 if is_gold else 85), width=int(1.8 * s))

        rk_px = 56 if n_dig == 1 else (46 if n_dig == 2 else 36)
        draw_fa(draw, (circ_cx, circ_cy - 1 * s), rank_str, get_font("black", rk_px * s), (*th["circle_fg"], 255), anchor="mm")

        # اگر اصالت است: نشان ستارهٔ طلایی مینیمال روی لبهٔ بالا-چپ دایره (بدون نوشتن کلمهٔ طلایی!)
        if is_gold:
            sx_star = circ_cx - circ_r * 0.72
            sy_star = circ_cy - circ_r * 0.72
            draw.ellipse((sx_star - 13 * s, sy_star - 13 * s, sx_star + 13 * s, sy_star + 13 * s), fill=(255, 255, 255, 255))
            draw_gold_seal_star(draw, sx_star, sy_star, 11.5 * s, 5.2 * s, (212, 160, 23, 255))

        # محدودهٔ متن بزرگ در سمت چپ دایره
        text_right = circ_cx - circ_r - 18 * s
        text_left = x0 + 22 * s
        avail_w = text_right - text_left

        # خط ۱: عنوان کاملاً ساده و درشت
        title_txt = item["title"]
        t_px = 30 if mode == "post" else 31
        while t_px > 20:
            tw, _ = text_size(draw, title_txt, get_font("extrabold", t_px * s))
            if tw <= avail_w:
                break
            t_px -= 1
        draw_fa(draw, (text_right, circ_cy - 28 * s), title_txt, get_font("extrabold", t_px * s), (15, 23, 42, 255), anchor="rm")

        # خط ۲: «از ۴۲۹ شهرستان» یا «از ۹۷ شهر» + چیپ مقدار واقعی (با auto-fit دقیق)
        of_txt = scope_text(item["key"], item["max_rank"])
        val_txt = item["val_str"]

        sc = 1.0
        for _ in range(8):
            of_font = get_font("bold", int(round(20 * sc)) * s)
            vl_font = get_font("extrabold", int(round(20 * sc)) * s)
            ow, _ = text_size(draw, of_txt, of_font)
            vw, _ = text_size(draw, val_txt, vl_font)
            gap = 10 * s * sc
            cpad = 12 * s * sc
            chip_w = vw + cpad * 2
            if ow + gap + chip_w <= avail_w:
                break
            sc *= 0.90

        row2_y = circ_cy + 24 * s
        draw_fa(draw, (text_right, row2_y), of_txt, of_font, (71, 85, 105, 255), anchor="rm")

        chip_right = text_right - ow - gap
        chip_left = chip_right - chip_w
        # اگر عرض خیلی کم بود، مقدار واقعی در خط کمی جمع‌تر بی‌تداخل می‌نشیند
        draw.rounded_rectangle(
            (chip_left, row2_y - 19 * s, chip_right, row2_y + 19 * s),
            radius=19 * s,
            fill=(*th["chip_bg"], 255),
            outline=(*th["border"], 105),
            width=int(1.4 * s),
        )
        draw_fa(draw, ((chip_left + chip_right) / 2, row2_y), val_txt, vl_font, (*th["chip_fg"], 255), anchor="mm")

        # خط ۳: مقیاس تصویری رتبه‌بندی شهرستان‌ها
        bx0, bx1 = x0 + 26 * s, x1 - 26 * s
        by = y1 - (28 if mode == "post" else 31) * s
        bh = 11 * s
        draw.rounded_rectangle((bx0, by - bh / 2, bx1, by + bh / 2), radius=bh / 2, fill=(*th["track_bg"], 255))

        mx = max(2, item["max_rank"])
        pos_ratio = max(0.0, min(1.0, 1.0 - (item["rank"] - 1) / (mx - 1)))
        dot_x = bx0 + pos_ratio * (bx1 - bx0)
        dr = 11.0 * s
        if dot_x > bx0 + dr * 1.45:
            draw.rounded_rectangle((bx0, by - bh / 2, dot_x, by + bh / 2), radius=bh / 2, fill=(*th["line"], 235))
        draw.ellipse((dot_x - dr, by - dr, dot_x + dr, by + dr), fill=(*th["circle"], 255), outline=(255, 255, 255, 255), width=int(2.8 * s))

    # --- 7) راهنمای تمیز مقیاس + تیتر درشت عنوان شهر در پایین ---
    legend_y = (1138 if mode == "post" else 1538) * s
    leg_w = 240 * s
    draw.line((cx - leg_w / 2, legend_y, cx + leg_w / 2, legend_y), fill=(203, 213, 225, 255), width=int(round(2.4 * s)))
    draw.ellipse((cx + leg_w / 2 - 7 * s, legend_y - 7 * s, cx + leg_w / 2 + 7 * s, legend_y + 7 * s), fill=(*RANK_THEMES["green"]["circle"], 255))
    draw.ellipse((cx - leg_w / 2 - 7 * s, legend_y - 7 * s, cx - leg_w / 2 + 7 * s, legend_y + 7 * s), fill=(*RANK_THEMES["red"]["circle"], 255))
    draw_fa(draw, (cx + leg_w / 2 + 16 * s, legend_y - 1 * s), "رتبهٔ ۱ (بالا)", get_font("bold", 19 * s), (6, 95, 40, 255), anchor="lm")
    draw_fa(draw, (cx - leg_w / 2 - 16 * s, legend_y - 1 * s), "آخرین رتبه (پایین)", get_font("bold", 19 * s), (175, 12, 46, 255), anchor="rm")

    draw_fa(draw, (cx, legend_y + 56 * s), spec.bottom_title, get_font("black", 38 * s), (*spec.bottom_title_color, 255), anchor="mm")

    # --- 8) نام سایت و لوگوی مینیمال، کوچک و ملایم در گوشهٔ پایین-راست ---
    logo = load_subtle_logo(width=106 * s, opacity=0.46)
    bottom_pad = (44 if mode == "post" else 132) * s
    right_pad = 48 * s
    canvas.alpha_composite(logo, (W - right_pad - logo.width, H - bottom_pad - logo.height))
    draw.text((W - right_pad, H - bottom_pad + 15 * s), "sarzaminaryan.ir", font=get_font("medium", 15 * s), fill=(148, 163, 184, 210), anchor="rm")

    return canvas.convert("RGB").resize((w0, h0), Image.Resampling.LANCZOS)


def build_caption(spec: CountySpec, county_name: str, province_slug: str) -> str:
    prov_fa = PROVINCE_FA.get(province_slug, "")
    lines = [
        spec.hook_title,
        "",
        f"در این نقشهٔ ساده، مهم‌ترین جایگاه‌های شهرستان {county_name} ({prov_fa}) را می‌بینید:",
        "",
        spec.caption_body,
        "",
        f"نظر شما دربارهٔ جایگاه {county_name} چیست؟ کدام رتبه بیشتر غافلگیرتان کرد؟ در کامنت بنویسید.",
        "",
        "منبع و رتبه‌بندی کامل: sarzaminaryan.ir",
        "",
        spec.hashtags,
    ]
    raw = "\n".join(lines).strip() + "\n"
    return fa_spell_filter.normalize_persian(raw)


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--range", dest="order_range", default="", help="مثال: 7-26 یا 1-6")
    ap.add_argument("--extra", dest="extra_module", default="", help="ماژول اضافهٔ لیست CountySpec (مثال: county_specs_batch2)")
    args = ap.parse_args()

    data, max_ranks, pop_rank = load_county_datasets()
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    specs: list[CountySpec] = list(COUNTY_SPECS)
    if args.extra_module:
        mod = __import__(args.extra_module)
        specs = list(mod.get_specs(CountySpec))

    if args.order_range:
        lo_s, hi_s = args.order_range.split("-", 1)
        lo, hi = int(lo_s), int(hi_s)
        specs = [sp for sp in specs if lo <= sp.order <= hi]

    total_ok = 0
    for spec in specs:
        base_row = data["aging_index"][spec.geo_id]
        county_name = base_row["name_fa"]
        province_slug = base_row["province_slug"]

        items: list[dict[str, Any]] = []
        for mk in spec.metrics:
            if mk == "pop":
                rk, pv = pop_rank[spec.geo_id]
                mx = len(pop_rank)
                val = float(pv)
            else:
                r = data[mk][spec.geo_id]
                rk = int(r["rank_country"])
                mx = int(max_ranks[mk])
                val = float(r["value"])
            items.append({
                "key": mk,
                "title": human_metric_title(mk, rk, mx),
                "rank": rk,
                "max_rank": mx,
                "val": val,
                "val_str": format_value_short(mk, val),
                "theme": pick_rank_theme(mk, rk, mx),
            })

        folder = OUT_ROOT / f"{spec.order:02d} - {county_name}"
        folder.mkdir(parents=True, exist_ok=True)

        post_img = render_mindmap(spec, county_name, province_slug, items, mode="post")
        story_img = render_mindmap(spec, county_name, province_slug, items, mode="story")
        post_img.save(folder / f"{spec.slug}-post-1080x1350.png", optimize=True)
        story_img.save(folder / f"{spec.slug}-story-1080x1920.png", optimize=True)

        cap = build_caption(spec, county_name, province_slug)
        (folder / "کپشن.txt").write_text(cap, encoding="utf-8")

        report = fa_spell_filter.check_text(cap)
        status = "PASS" if report.ok else f"FAIL ({len(report.errors)})"
        if report.ok:
            total_ok += 1
        colors = [it["theme"]["name"] for it in items]
        print(f"[{spec.order:02d}] {county_name:12s} | metrics={spec.metrics} | colors={colors} | caption={status}")
        if not report.ok:
            for iss in report.errors:
                print("   !", iss)

    print(f"DONE: {len(specs)} counties -> {OUT_ROOT} | captions PASS: {total_ok}/{len(specs)}")


if __name__ == "__main__":
    main()

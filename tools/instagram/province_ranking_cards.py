#!/usr/bin/env python3
"""
تولیدکنندهٔ کاروسل ۱۰اسلایدی اینستاگرام برای رتبه‌بندی ۳۱ استان ایران
بر پایهٔ داده‌های تأییدشدهٔ irangeo/data/out/*.json و نقشهٔ SVG استان‌ها.

استفاده:
  python3 tools/instagram/province_ranking_cards.py --provinces tehran
  python3 tools/instagram/province_ranking_cards.py --limit 3
  python3 tools/instagram/province_ranking_cards.py --all
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import random
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_OUT = REPO_ROOT / "irangeo" / "data" / "out"
MASTERS_PATH = REPO_ROOT / "irangeo" / "registry" / "masters.json"
MAP_PHP_PATH = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "data" / "rankings-map.php"
LOGO_PATH = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "assets" / "img" / "logo-dark-600.webp"
STATIC_FONT_DIR = Path("/tmp/vazirmatn_static")
FALLBACK_BOLD_FONT = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "assets" / "fonts" / "og" / "Vazirmatn-Bold.ttf"
OUT_ROOT = REPO_ROOT / "tools" / "instagram" / "output" / "provinces"

W, H = 1080, 1350

# پالت رنگی مدرن مینیمال با زمینه روشن بافت‌دار و ۴ رنگ هایلایت
PALETTE = {
    "bg_base": (244, 241, 234),      # کرم-سنگی بسیار روشن
    "bg_edge": (231, 226, 215),      # لبه بافت کاغذ گرم
    "card": (255, 255, 255),         # سفید خالص
    "card_soft": (250, 249, 246),    # سفید گرم ملایم
    "border": (218, 213, 202),       # قاب ظریف کارت
    "border_strong": (196, 190, 177),
    "ink": (15, 23, 42),             # مشکی-سرمه‌ای خوانا
    "ink_2": (51, 65, 85),           # متن ثانویه
    "muted": (100, 116, 139),        # برچسب و تاریخ
    "grid_dot": (182, 176, 163),     # نقاط معماری زمینه
    "shadow": (28, 35, 52),
    "map_other": (229, 226, 218),
    "map_border": (255, 255, 255),
}

# ۴ تم تاکیدی درخواستی کاربر: آبی، سبز، زرد، قرمز
THEMES = {
    "blue": {
        "accent": (37, 99, 235),       # #2563EB
        "accent_dark": (30, 58, 138),  # #1E3A8A
        "marker": (219, 234, 254),     # #DBEAFE
        "marker_strong": (191, 219, 254),
        "soft": (239, 246, 255),       # #EFF6FF
        "glow": (59, 130, 246),
    },
    "green": {
        "accent": (22, 163, 74),       # #16A34A
        "accent_dark": (20, 83, 45),   # #14532D
        "marker": (187, 247, 208),     # #BBF7D0
        "marker_strong": (134, 239, 172),
        "soft": (240, 253, 244),       # #F0FDF4
        "glow": (34, 197, 94),
    },
    "yellow": {
        "accent": (217, 119, 6),       # #D97706
        "accent_dark": (113, 63, 18),  # #713F12
        "marker": (254, 240, 138),     # #FEF08A
        "marker_strong": (253, 224, 71),
        "soft": (254, 252, 232),       # #FEFCE8
        "glow": (234, 179, 8),
    },
    "red": {
        "accent": (220, 38, 38),       # #DC2626
        "accent_dark": (127, 29, 29),  # #7F1D1D
        "marker": (254, 202, 202),     # #FECACA
        "marker_strong": (252, 165, 165),
        "soft": (254, 242, 242),       # #FEF2F2
        "glow": (239, 68, 68),
    },
}

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
RESHAPER = arabic_reshaper.ArabicReshaper({
    "delete_harakat": False,
    "support_ligatures": True,
    "use_unshaped_instead_of_isolated": False,
})

_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}
_BG_CACHE: dict[str, Image.Image] = {}
_LOGO_CACHE: dict[int, Image.Image] = {}


def fa_num(val: Any) -> str:
    return str(val).translate(FA_DIGITS)


def fmt_int(v: float | int) -> str:
    s = f"{int(round(v)):,}".replace(",", "٬")
    return fa_num(s)


def fmt_dec(v: float, digits: int = 1) -> str:
    s = f"{v:,.{digits}f}".replace(",", "٬")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    s = s.replace(".", "٫")
    return fa_num(s)


def shape(text: str) -> str:
    if not text:
        return ""
    return get_display(RESHAPER.reshape(str(text)), base_dir="R")


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    key = (weight, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    p = STATIC_FONT_DIR / f"Vazirmatn-{weight}.ttf"
    if not p.exists():
        p = FALLBACK_BOLD_FONT
    f = ImageFont.truetype(str(p), size)
    _FONT_CACHE[key] = f
    return f


def load_tinted_logo(target_w: int, color: tuple[int, int, int] = (15, 23, 42)) -> Image.Image:
    if target_w in _LOGO_CACHE:
        return _LOGO_CACHE[target_w]
    im = Image.open(LOGO_PATH).convert("RGBA")
    ratio = target_w / im.width
    target_h = int(round(im.height * ratio))
    im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
    _, _, _, a = im.split()
    tinted = Image.new("RGBA", im.size, color + (0,))
    tinted.putalpha(a)
    _LOGO_CACHE[target_w] = tinted
    return tinted


def parse_map_paths() -> tuple[tuple[int, int], dict[str, list[list[tuple[float, float]]]]]:
    raw = MAP_PHP_PATH.read_text(encoding="utf-8")
    vb_m = re.search(r"'viewBox'\s*=>\s*'0 0 (\d+) (\d+)'", raw)
    vw, vh = (int(vb_m.group(1)), int(vb_m.group(2))) if vb_m else (1404, 1276)
    groups: dict[str, list[list[tuple[float, float]]]] = {}
    for slug, d in re.findall(r"^\s*'([a-z0-9-]+)'\s*=>\s*'([^']+)'", raw, re.M):
        polys: list[list[tuple[float, float]]] = []
        for sub in d.split("Z"):
            sub = sub.strip()
            if not sub:
                continue
            pts = [(float(x), float(y)) for x, y in re.findall(r"[ML]\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)", sub)]
            if len(pts) >= 3:
                polys.append(pts)
        groups[slug] = polys
    return (vw, vh), groups


def poly_centroid(polys: list[list[tuple[float, float]]]) -> tuple[float, float]:
    # بزرگ‌ترین چندضلعی را برای مرکز بصری انتخاب می‌کنیم
    best = max(polys, key=lambda ps: abs(sum(ps[i][0] * ps[(i + 1) % len(ps)][1] - ps[(i + 1) % len(ps)][0] * ps[i][1] for i in range(len(ps)))))
    xs = [p[0] for p in best]
    ys = [p[1] for p in best]
    return (sum(xs) / len(xs), sum(ys) / len(ys))


# ─── متریک‌های رتبه‌بندی و توضیحات فارسی ──────────────────────────────────────────

METRIC_META: dict[str, dict[str, Any]] = {
    "sis": {
        "short": "شاخص ترکیبی سرزمین",
        "cat": "امتیاز کل ملی",
        "icon": "award",
        "theme": "blue",
        "unit": "امتیاز از ۱۰۰",
        "period": "ترکیب شاخص‌های رسمی",
        "fmt": "dec1",
        "gauge_mode": "score",
        "gauge_label": "امتیاز کل",
        "title_tpl": ("جایگاه کل {prov} در {hl}", "ترکیب ۱۵ شاخص کشور"),
        "hook_high": "در جمع پیشتازان کشور؛ {prov} با امتیاز {val} از ۱۰۰، عملکردی متوازن در آموزش، جمعیت و بازار کار دارد.",
        "hook_mid": "با امتیاز ترکیبی {val} از ۱۰۰، {prov} جایگاه میانی روبه‌رشدی در میان ۳۱ استان ایران ثبت کرده است.",
        "hook_low": "{prov} با امتیاز ترکیبی {val} از ۱۰۰ در کنار ظرفیت‌های اقلیمی و تاریخی خود، پتانسیل جهش بالایی دارد.",
        "priority": 100,
    },
    "population": {
        "short": "جمعیت کل استان",
        "cat": "جمعیت و مقیاس",
        "icon": "users",
        "theme": "blue",
        "unit": "نفر",
        "period": "سرشماری ۱۳۹۵",
        "fmt": "int",
        "gauge_mode": "pct",
        "gauge_label": "بیشتر از",
        "title_tpl": ("گزارش {hl}", "استان {prov} در ۳۱ استان ایران"),
        "hook_high": "استان {prov} با جمعیت {val} نفر در میان ۱۰ استان پرجمعیت ایران قرار دارد.",
        "hook_mid": "استان {prov} با جمعیت {val} نفر در میانهٔ رتبه‌بندی جمعیت استان‌های کشور قرار دارد.",
        "hook_low": "استان {prov} با جمعیت {val} نفر در میان استان‌های کم‌جمعیت‌تر کشور قرار دارد.",
        "priority": 96,
    },
    "population_share": {
        "short": "سهم از جمعیت ایران",
        "cat": "جمعیت و مقیاس",
        "icon": "pie",
        "theme": "yellow",
        "unit": "درصد",
        "period": "سرشماری ۱۳۹۵",
        "fmt": "pct1",
        "gauge_mode": "raw_pct",
        "gauge_label": "سهم از کشور",
        "title_tpl": ("چند درصد ایران {hl}؟", "در {prov} زندگی می‌کنند"),
        "hook_high": "{val} از کل جمعیت ایران در استان {prov} سکونت دارند.",
        "hook_mid": "سهم {prov} از جمعیت کل کشور برابر با {val} است.",
        "hook_low": "با سهم {val} از جمعیت کشور، {prov} جزو استان‌های خلوت‌تر ایران است.",
        "priority": 80,
    },
    "population_density": {
        "short": "تراکم جمعیت",
        "cat": "جمعیت و مقیاس",
        "icon": "grid",
        "theme": "red",
        "unit": "نفر در کم²",
        "period": "سرشماری ۱۳۹۵",
        "fmt": "dec1",
        "gauge_mode": "pct",
        "gauge_label": "صدک تراکم",
        "title_tpl": ("{hl} سکونت", "در هر کیلومتر مربع از {prov}"),
        "hook_high": "به‌طور میانگین در هر کیلومتر مربع از {prov} حدود {val} نفر زندگی می‌کنند.",
        "hook_mid": "تراکم {val} نفر در هر کیلومتر مربع، بافتی متعادل در سطح کشور نشان می‌دهد.",
        "hook_low": "با تنها {val} نفر در هر کیلومتر مربع، فضای طبیعی بسیار گسترده‌ای دارد.",
        "priority": 92,
    },
    "female_literacy_rate": {
        "short": "نرخ باسوادی زنان",
        "cat": "آموزش و سرمایه انسانی",
        "icon": "book",
        "theme": "green",
        "unit": "درصد",
        "period": "سرشماری ۱۳۹۵",
        "fmt": "pct1",
        "gauge_mode": "raw_pct",
        "gauge_label": "نرخ باسوادی",
        "title_tpl": ("رکورد {hl}", "در استان {prov}"),
        "hook_high": "نرخ باسوادی زنان ۱۵ ساله و بیشتر در {prov} به رقم درخشان {val} رسیده است.",
        "hook_mid": "با نرخ باسوادی {val} در میان زنان، {prov} جایگاه قابل‌توجهی در کشور دارد.",
        "hook_low": "نرخ باسوادی زنان در این استان {val} ثبت شده که رشد زیرساخت آموزشی را اولویت می‌کند.",
        "priority": 94,
    },
    "working_age_share": {
        "short": "سهم جمعیت در سن کار",
        "cat": "جمعیت و اقتصاد",
        "icon": "briefcase",
        "theme": "green",
        "unit": "درصد",
        "period": "سرشماری ۱۳۹۵",
        "fmt": "pct1",
        "gauge_mode": "raw_pct",
        "gauge_label": "سن کار (۱۵–۶۴)",
        "title_tpl": ("پتانسیل {hl}", "در ترکیب سنی {prov}"),
        "hook_high": "{val} از جمعیت {prov} در سن کار (۱۵ تا ۶۴ سال) قرار دارند؛ مزیت بزرگ اقتصادی.",
        "hook_mid": "سهم جمعیت فعال سنی در {prov} برابر با {val} است.",
        "hook_low": "جمعیت جوان‌تر و سهم {val} از افراد ۱۵ تا ۶۴ سال، آیندهٔ نیروی کار را شکل می‌دهد.",
        "priority": 86,
    },
    "lfs_unemployment": {
        "short": "نرخ بیکاری (تابستان ۱۴۰۴)",
        "cat": "بازار کار",
        "icon": "trend",
        "theme": "green",
        "unit": "درصد",
        "period": "تابستان ۱۴۰۴",
        "fmt": "pct1",
        "gauge_mode": "pct",
        "gauge_label": "صدک اشتغال",
        "title_tpl": ("وضعیت {hl}", "در بازار کار {prov}"),
        "hook_high": "با نرخ بیکاری {val} در تابستان ۱۴۰۴، {prov} در میان استان‌های با اشتغال بهتر قرار گرفت.",
        "hook_mid": "نرخ بیکاری تابستان ۱۴۰۴ در {prov} برابر {val} بوده است.",
        "hook_low": "نرخ بیکاری {val} در تابستان ۱۴۰۴ نشان‌دهندهٔ نیاز بیشتر به فرصت‌های شغلی پایدار است.",
        "priority": 90,
        "invert_theme_if_low": "red",
    },
    "graduate_unemployment_rate": {
        "short": "بیکاری دانش‌آموختگان",
        "cat": "بازار کار و آموزش",
        "icon": "cap",
        "theme": "yellow",
        "unit": "درصد",
        "period": "سرشماری ۱۳۹۵",
        "fmt": "pct1",
        "gauge_mode": "pct",
        "gauge_label": "صدک بهتر در کشور",
        "title_tpl": ("بازار کار {hl}", "در استان {prov}"),
        "hook_high": "در میان جمعیت دارای تحصیلات عالی، {prov} یکی از بهترین جایگاه‌های کشور را دارد ({val}).",
        "hook_mid": "نرخ بیکاری تحصیلات عالی در {prov} برابر با {val} گزارش شده است.",
        "hook_low": "نرخ بیکاری فارغ‌التحصیلان ({val}) چالش مهم پیوند دانشگاه و بازار کار را نشان می‌دهد.",
        "priority": 74,
        "invert_theme_if_low": "red",
    },
    "population_growth_1390_1395": {
        "short": "رشد سالانه جمعیت",
        "cat": "تحولات جمعیتی",
        "icon": "growth",
        "theme": "blue",
        "unit": "درصد در سال",
        "period": "دوره ۱۳۹۰ تا ۱۳۹۵",
        "fmt": "pct2",
        "gauge_mode": "pct",
        "gauge_label": "صدک رشد",
        "title_tpl": ("شتاب {hl}", "در استان {prov}"),
        "hook_high": "متوسط رشد سالانه {val} در یک دورهٔ پنج‌ساله، {prov} را در جمع استان‌های روبه‌رشد نگه داشت.",
        "hook_mid": "آهنگ رشد سالانه جمعیت در {prov} عدد {val} بوده است.",
        "hook_low": "رشد سالانه {val} نشان‌دهندهٔ تغییرات آرام جمعیتی و ثبات نسبی شهرهاست.",
        "priority": 78,
    },
    "unesco_wh_dossiers_count": {
        "short": "میراث جهانی یونسکو",
        "cat": "میراث جهانی و فرهنگ",
        "icon": "monument",
        "theme": "yellow",
        "unit": "پرونده جهانی",
        "period": "یونسکو ۲۰۲۶",
        "fmt": "int",
        "gauge_mode": "pct",
        "gauge_label": "صدک میراث جهانی",
        "title_tpl": ("افتخار {hl}", "با ثبت جهانی یونسکو"),
        "hook_high": "{prov} میزبان {val} پرونده ثبت‌شده در فهرست میراث جهانی یونسکو (شامل سریالی) است.",
        "hook_mid": "با {val} پرونده جهانی، {prov} در نقشه گردشگری فرهنگی ایران می‌درخشد.",
        "hook_low": "ظرفیت تاریخی غنی {prov} پشتوانه‌ای ارزشمند برای ثبت‌های جهانی آینده است.",
        "priority": 91,
    },
    "unesco_wh_standalone_count": {
        "short": "میراث جهانی تک‌استانی",
        "cat": "میراث جهانی و فرهنگ",
        "icon": "monument",
        "theme": "yellow",
        "unit": "پرونده مستقل",
        "period": "یونسکو ۲۰۲۶",
        "fmt": "int",
        "gauge_mode": "pct",
        "gauge_label": "صدک ملی",
        "title_tpl": ("ثبت {hl}", "به نام استان {prov}"),
        "hook_high": "دارای {val} پرونده مستقل (تک‌استانی) در فهرست میراث جهانی یونسکو.",
        "hook_mid": "{prov} دارای {val} پرونده تک‌استانی ثبت‌شده در یونسکو است.",
        "hook_low": "پرونده‌های جهانی مشترک و ظرفیت بومی، هویت فرهنگی {prov} را برجسته می‌کنند.",
        "priority": 70,
    },
    "world_honors_total": {
        "short": "مجموع افتخارات جهانی",
        "cat": "گردشگری و افتخار جهانی",
        "icon": "globe",
        "theme": "yellow",
        "unit": "عنوان جهانی",
        "period": "تا دسامبر ۲۰۲۶",
        "fmt": "int",
        "gauge_mode": "pct",
        "gauge_label": "صدک افتخارات",
        "title_tpl": ("{hl}", "در کارنامه جهانی {prov}"),
        "hook_high": "جمعاً {val} عنوان رسمی جهانی در فهرست یونسکو و گردشگری جهانی برای {prov}.",
        "hook_mid": "{prov} با {val} عنوان رسمی در میان استان‌های شناخته‌شده جهانی قرار دارد.",
        "hook_low": "میراث زنده و طبیعت بکر {prov} ظرفیت بالایی برای کسب عناوین بین‌المللی دارد.",
        "priority": 88,
    },
    "unesco_biosphere_count": {
        "short": "ذخیره‌گاه زیست‌کره",
        "cat": "طبیعت و محیط زیست",
        "icon": "leaf",
        "theme": "green",
        "unit": "ذخیره‌گاه",
        "period": "یونسکو ۲۰۲۶",
        "fmt": "int",
        "gauge_mode": "pct",
        "gauge_label": "صدک طبیعت جهانی",
        "title_tpl": ("ثروت {hl}", "ذخیره‌گاه زیست‌کره یونسکو"),
        "hook_high": "حضور {val} ذخیره‌گاه زیست‌کره یونسکو در {prov}؛ گنجینه کم‌نظیر تنوع زیستی ایران.",
        "hook_mid": "{prov} با {val} ذخیره‌گاه زیست‌کره، سهمی جدی در حفاظت از طبیعت دارد.",
        "hook_low": "زیست‌بوم‌های متنوع {prov} جایگاه ویژه‌ای در گردشگری طبیعت ایران دارند.",
        "priority": 76,
    },
    "antiquity": {
        "short": "اصالت و دیرینگی تاریخی",
        "cat": "تاریخ و تمدن",
        "icon": "compass",
        "theme": "yellow",
        "unit": "امتیاز از ۱۰۰",
        "period": "سال مرجع ۱۴۰۴",
        "fmt": "dec1",
        "gauge_mode": "score",
        "gauge_label": "امتیاز اصالت",
        "title_tpl": ("عمق {hl}", "در تاریخ استان {prov}"),
        "hook_high": "در میان استان‌های ارزیابی‌شده، {prov} با امتیاز {val} از پیشتازان اصالت تاریخی است.",
        "hook_mid": "امتیاز {val} از ۱۰۰ نشان‌دهندهٔ پیشینهٔ کهن و لایه‌های تاریخی {prov} است.",
        "hook_low": "امتیاز {val} از ۱۰۰ در کنار آثار بومی، بخشی از داستان تاریخی {prov} را روایت می‌کند.",
        "priority": 89,
    },
    "area_km2": {
        "short": "مساحت استان",
        "cat": "جغرافیا و مقیاس",
        "icon": "map",
        "theme": "blue",
        "unit": "کیلومتر مربع",
        "period": "مرزهای رسمی ۱۳۹۵",
        "fmt": "int",
        "gauge_mode": "pct",
        "gauge_label": "صدک وسعت",
        "title_tpl": ("جایگاه {hl}", "استان {prov} روی نقشه"),
        "hook_high": "با وسعت {val} کیلومتر مربع، {prov} یکی از پهناورترین استان‌های ایران است.",
        "hook_mid": "مساحت {prov} برابر با {val} کیلومتر مربع است.",
        "hook_low": "وسعت فشردهٔ {val} کیلومتر مربعی، دسترسی سریع‌تر بین شهرهای {prov} را ممکن کرده است.",
        "priority": 85,
        "invert_theme_if_low": "red",
    },
    "county_count_1395": {
        "short": "تعداد شهرستان‌ها",
        "cat": "تقسیمات کشوری",
        "icon": "layers",
        "theme": "blue",
        "unit": "شهرستان",
        "period": "سرشماری ۱۳۹۵",
        "fmt": "int",
        "gauge_mode": "pct",
        "gauge_label": "صدک شهرستان",
        "title_tpl": ("گستره {hl}", "در استان {prov}"),
        "hook_high": "این استان شامل {val} شهرستان در ساختار رسمی کشور است.",
        "hook_mid": "ساختار اداری {prov} بر پایهٔ {val} شهرستان شکل گرفته است.",
        "hook_low": "جمع‌وجور و منسجم؛ {prov} با {val} شهرستان اداره می‌شود.",
        "priority": 72,
    },
    "neighbor_provinces_count": {
        "short": "تعداد استان‌های هم‌مرز",
        "cat": "موقعیت جغرافیایی",
        "icon": "network",
        "theme": "blue",
        "unit": "استان هم‌مرز",
        "period": "مرزهای رسمی ۳۱ استان",
        "fmt": "int",
        "gauge_mode": "pct",
        "gauge_label": "صدک ارتباط",
        "title_tpl": ("چهارراه {hl}", "هم‌مرزی استان {prov}"),
        "hook_high": "{prov} با {val} استان هم‌مرز است؛ موقعیتی راهبردی در شبکه سفر و تجارت کشور.",
        "hook_mid": "هم‌مرزی با {val} استان، پیوند جغرافیایی متنوعی برای {prov} ساخته است.",
        "hook_low": "مرز مشترک با {val} استان، موقعیت ویژه و مستقل‌تری به {prov} بخشیده است.",
        "priority": 75,
    },
    "household_count_1395": {
        "short": "تعداد کل خانوارها",
        "cat": "جمعیت و خانواده",
        "icon": "home",
        "theme": "blue",
        "unit": "خانوار",
        "period": "سرشماری ۱۳۹۵",
        "fmt": "int",
        "gauge_mode": "pct",
        "gauge_label": "صدک خانوار",
        "title_tpl": ("{hl} ایران", "در استان {prov}"),
        "hook_high": "بیش از {val} خانوار در استان {prov} زندگی می‌کنند.",
        "hook_mid": "تعداد خانوارهای ثبت‌شده در {prov} برابر با {val} است.",
        "hook_low": "ساختار اجتماعی {prov} از {val} خانوار تشکیل شده است.",
        "priority": 68,
    },
    "household_size_1395": {
        "short": "متوسط بُعد خانوار",
        "cat": "جمعیت و خانواده",
        "icon": "home",
        "theme": "red",
        "unit": "نفر در خانوار",
        "period": "سرشماری ۱۳۹۵",
        "fmt": "dec2",
        "gauge_mode": "pct",
        "gauge_label": "صدک بُعد خانوار",
        "title_tpl": ("اندازه {hl}", "در استان {prov}"),
        "hook_high": "خانواده‌های پرجمعیت‌تر با میانگین {val} نفر در هر خانوار در {prov}.",
        "hook_mid": "میانگین تعداد اعضای هر خانوار در {prov} عدد {val} است.",
        "hook_low": "میانگین {val} نفر در هر خانوار، الگوی خانواده‌های کوچک‌تر و شهری‌تر را نشان می‌دهد.",
        "priority": 71,
    },
    "aging_index": {
        "short": "شاخص سالمندی",
        "cat": "ساختار سنی",
        "icon": "clock",
        "theme": "red",
        "unit": "سالمند به ۱۰۰ کودک",
        "period": "سرشماری ۱۳۹۵",
        "fmt": "dec1",
        "gauge_mode": "pct",
        "gauge_label": "صدک سالمندی",
        "title_tpl": ("جایگاه {hl}", "در ساختار سنی {prov}"),
        "hook_high": "به ازای هر ۱۰۰ کودک در {prov} حدود {val} سالمند زندگی می‌کنند؛ نیاز بیشتر به خدمات سلامت.",
        "hook_mid": "شاخص سالمندی {prov} برابر با {val} سالمند به ازای هر ۱۰۰ کودک است.",
        "hook_low": "جمعیت جوان‌تر؛ تنها {val} سالمند به ازای هر ۱۰۰ کودک در {prov}.",
        "priority": 79,
    },
    "elevation_m": {
        "short": "ارتفاع مرکز استان",
        "cat": "جغرافیا و اقلیم",
        "icon": "mountain",
        "theme": "blue",
        "unit": "متر از سطح دریا",
        "period": "مدل رقومی ارتفاع ۱۴۰۵",
        "fmt": "int",
        "gauge_mode": "pct",
        "gauge_label": "صدک ارتفاع",
        "title_tpl": ("ارتفاع {hl}", "مرکز استان {prov}"),
        "hook_high": "مرکز استان {prov} در ارتفاع چشمگیر {val} متری از سطح دریا قرار دارد.",
        "hook_mid": "ارتفاع مرکز استان {prov} از سطح دریا {val} متر ثبت شده است.",
        "hook_low": "قرارگیری در ارتفاع {val} متری، اقلیم متمایز این منطقه را رقم زده است.",
        "priority": 84,
    },
    "annual_precip_mm": {
        "short": "بارش سالانه",
        "cat": "اقلیم و طبیعت",
        "icon": "rain",
        "theme": "blue",
        "unit": "میلی‌متر در سال",
        "period": "میانگین ۲۵ساله",
        "fmt": "dec0",
        "gauge_mode": "pct",
        "gauge_label": "صدک بارش",
        "title_tpl": ("سهم {hl}", "در استان {prov}"),
        "hook_high": "میانگین بارش سالانه {val} میلی‌متر، {prov} را در جمع پرباران‌ترین مناطق کشور قرار داده است.",
        "hook_mid": "دریافت سالانه {val} میلی‌متر بارش در میانگین ۲۵ساله برای {prov}.",
        "hook_low": "بارش سالانه {val} میلی‌متر نشان‌دهندهٔ اقلیم خشک و آفتابی در این منطقه است.",
        "priority": 87,
    },
    "annual_solar_kwh_m2": {
        "short": "تابش خورشیدی روزانه",
        "cat": "انرژی و اقلیم",
        "icon": "sun",
        "theme": "yellow",
        "unit": "kWh/m²",
        "period": "میانگین ۲۵ساله",
        "fmt": "dec2",
        "gauge_mode": "pct",
        "gauge_label": "صدک انرژی خورشید",
        "title_tpl": ("ظرفیت {hl}", "در آسمان {prov}"),
        "hook_high": "تابش روزانه {val} کیلووات‌ساعت بر متر مربع، پتانسیل کم‌نظیری برای انرژی خورشیدی در {prov} می‌سازد.",
        "hook_mid": "میانگین تابش خورشیدی روزانه در {prov} عدد {val} است.",
        "hook_low": "تابش ملایم‌تر خورشید ({val}) همراه با آب‌وهوای معتدل‌تر و ابری‌تر.",
        "priority": 82,
    },
    "annual_mean_temp_c": {
        "short": "میانگین دمای سالانه",
        "cat": "اقلیم و آب‌وهوا",
        "icon": "temp",
        "theme": "red",
        "unit": "درجه سانتی‌گراد",
        "period": "میانگین ۲۵ساله",
        "fmt": "temp",
        "gauge_mode": "pct",
        "gauge_label": "صدک دما",
        "title_tpl": ("چهره {hl}", "میانگین دمای {prov}"),
        "hook_high": "با میانگین سالانه {val}، {prov} از گرم‌ترین استان‌های ایران است.",
        "hook_mid": "میانگین دمای ۲۵ساله در {prov} برابر با {val} است.",
        "hook_low": "با میانگین دمای {val}، {prov} جزو خنک‌ترین مناطق کشور به شمار می‌رود.",
        "priority": 73,
    },
    "warmest_month_temp_c": {
        "short": "دمای گرم‌ترین ماه",
        "cat": "اقلیم و آب‌وهوا",
        "icon": "temp",
        "theme": "red",
        "unit": "درجه سانتی‌گراد",
        "period": "میانگین ۲۵ساله",
        "fmt": "temp",
        "gauge_mode": "pct",
        "gauge_label": "صدک گرمای تابستان",
        "title_tpl": ("اوج {hl}", "در تابستان {prov}"),
        "hook_high": "دمای میانگین گرم‌ترین ماه در {prov} به {val} می‌رسد.",
        "hook_mid": "در گرم‌ترین ماه سال، میانگین دمای {prov} حوالی {val} است.",
        "hook_low": "تابستان‌های دلپذیرتر با میانگین دمای {val} در گرم‌ترین ماه سال.",
        "priority": 67,
    },
    "coldest_month_temp_c": {
        "short": "دمای سردترین ماه",
        "cat": "اقلیم و آب‌وهوا",
        "icon": "snow",
        "theme": "blue",
        "unit": "درجه سانتی‌گراد",
        "period": "میانگین ۲۵ساله",
        "fmt": "temp",
        "gauge_mode": "pct",
        "gauge_label": "صدک سرما",
        "title_tpl": ("سرمای {hl}", "در زمستان {prov}"),
        "hook_high": "با میانگین {val} در سردترین ماه، {prov} از زمستانی‌ترین استان‌های ایران است.",
        "hook_mid": "دمای میانگین سردترین ماه سال در {prov} حدود {val} ثبت شده است.",
        "hook_low": "زمستان‌های ملایم و معتدل با میانگین {val} در سردترین ماه سال.",
        "priority": 69,
    },
    "annual_humidity_pct": {
        "short": "رطوبت نسبی سالانه",
        "cat": "اقلیم و هوا",
        "icon": "drop",
        "theme": "blue",
        "unit": "درصد",
        "period": "میانگین ۲۵ساله",
        "fmt": "pct1",
        "gauge_mode": "raw_pct",
        "gauge_label": "رطوبت نسبی",
        "title_tpl": ("میزان {hl}", "در هوای استان {prov}"),
        "hook_high": "رطوبت نسبی سالانه {val}؛ هوایی مرطوب و سرسبز در {prov}.",
        "hook_mid": "میانگین رطوبت سالانه در {prov} برابر با {val} است.",
        "hook_low": "هوای خشک‌تر با میانگین رطوبت سالانه {val} در طول سال.",
        "priority": 73,
    },
}

HL_WORDS = {
    "sis": "رنکینگ ملی",
    "population": "صدر جدول",
    "population_share": "از جمعیت",
    "population_density": "تراکم بی‌رقیب",
    "female_literacy_rate": "باسوادی زنان",
    "working_age_share": "جمعیت مولد",
    "lfs_unemployment": "اشتغال و بیکاری",
    "graduate_unemployment_rate": "تحصیلات عالی",
    "population_growth_1390_1395": "رشد جمعیت",
    "unesco_wh_dossiers_count": "میراث جهانی",
    "unesco_wh_standalone_count": "پرونده مستقل",
    "world_honors_total": "افتخارات جهانی",
    "unesco_biosphere_count": "طبیعت جهانی",
    "antiquity": "اصالت و دیرینگی",
    "area_km2": "وسعت جغرافیایی",
    "county_count_1395": "تعداد شهرستان",
    "neighbor_provinces_count": "ارتباط استانی",
    "household_count_1395": "بزرگ‌ترین کانون خانوار",
    "household_size_1395": "بُعد خانوار",
    "aging_index": "شاخص سالمندی",
    "elevation_m": "از سطح دریا",
    "annual_precip_mm": "بارش سالانه",
    "annual_solar_kwh_m2": "تابش خورشید",
    "annual_mean_temp_c": "اقلیم و دما",
    "warmest_month_temp_c": "گرمای تابستان",
    "coldest_month_temp_c": "زمستان و برف",
    "annual_humidity_pct": "رطوبت هوا",
}


def format_metric_value(key: str, val: float) -> str:
    fmt = METRIC_META[key]["fmt"]
    if fmt == "int":
        return fmt_int(val)
    if fmt == "dec0":
        return fmt_int(val)
    if fmt == "dec1":
        return fmt_dec(val, 1)
    if fmt == "dec2":
        return fmt_dec(val, 2)
    if fmt == "pct1":
        return f"{fmt_dec(val, 1)}٪"
    if fmt == "pct2":
        return f"{fmt_dec(val, 2)}٪"
    if fmt == "temp":
        sign = "−" if val < 0 else ""
        return f"{sign}{fmt_dec(abs(val), 1)}°"
    return fa_num(val)


def load_all_data():
    masters = json.loads(MASTERS_PATH.read_text(encoding="utf-8"))
    provs_by_slug = {
        e["slug"]: e for e in masters["entities"] if e.get("level") == "province"
    }

    metrics: dict[str, dict[str, Any]] = {}
    for p in sorted(DATA_OUT.glob("*_province.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        k = d["metric"]["key"]
        if k not in METRIC_META:
            continue
        rows = [r for r in d["rows"] if r.get("rank_country") is not None and r.get("value") is not None]
        if not rows:
            continue
        vals = [float(r["value"]) for r in rows]
        avg_val = sum(vals) / len(vals)
        by_rank = sorted(rows, key=lambda r: (r["rank_country"], -float(r.get("score") or 0)))
        by_slug = {r["slug"]: r for r in rows}
        metrics[k] = {
            "key": k,
            "n_ranked": int(d["summary"].get("n_ranked") or len(rows)),
            "direction": d["metric"].get("direction", "desc"),
            "avg": avg_val,
            "min": min(vals),
            "max": max(vals),
            "top1": by_rank[0],
            "top2": by_rank[1] if len(by_rank) > 1 else by_rank[0],
            "by_slug": by_slug,
        }

    # ترتیب استان‌ها بر اساس جمعیت نزولی (از تهران)
    pop_rows = sorted(metrics["population"]["by_slug"].values(), key=lambda r: r["rank_country"])
    ordered_slugs = [r["slug"] for r in pop_rows]

    # افتخارات گردشگری یونسکو
    tour = json.loads((DATA_OUT / "tourism_phase9.json").read_text(encoding="utf-8"))
    honors = {h["slug"]: h for h in tour.get("province_honors", [])}

    return ordered_slugs, provs_by_slug, metrics, honors


def pick_metrics_for_province(slug: str, metrics: dict[str, dict[str, Any]]) -> tuple[list[str], list[str]]:
    """انتخاب ۸ متریک پرجاذبه برای اسلایدهای ۲ تا ۹ + ۱۲ متریک کل برای اسلاید ۱۰."""
    candidates: list[tuple[float, str]] = []
    for k, m in metrics.items():
        if slug not in m["by_slug"]:
            continue
        r = m["by_slug"][slug]
        rank = int(r["rank_country"])
        n = m["n_ranked"]
        val = float(r["value"])
        # امتیازدهی برای جذابیت اینستاگرامی (اولویت با رتبه‌های برجسته در بالا یا پایین جدول + تنوع موضوعی)
        standout = 0.0
        if rank == 1:
            standout += 42
        elif rank <= 3:
            standout += 34
        elif rank <= 5:
            standout += 26
        elif rank <= 10:
            standout += 18
        elif rank >= n - 2:
            standout += 22  # رکوردهای ویژه انتهای جدول هم جذاب‌اند (مثلاً کوچک‌ترین یا کم‌باران‌ترین)
        elif rank >= n - 5:
            standout += 12

        # حذف شاخص‌هایی که مقدارشان صفر است برای اسلایدهای اصلی مگر لازم باشد
        if k in ("unesco_biosphere_count", "unesco_wh_dossiers_count", "unesco_wh_standalone_count", "world_honors_total") and val == 0:
            standout -= 60
        if k == "population_share":
            standout -= 20  # نزدیک به population است
        if k == "household_count_1395":
            standout -= 20  # نزدیک به population است
        if k == "unesco_wh_standalone_count":
            standout -= 18  # نزدیک به unesco_wh_dossiers_count است

        score = METRIC_META[k]["priority"] + standout
        candidates.append((score, k))

    candidates.sort(reverse=True)

    # تضمین حضور حتماً sis و population در اولویت بالا و تنوع دسته‌ها
    flagship: list[str] = []
    used_cats: dict[str, int] = {}

    for forced in ("sis", "population"):
        if forced in metrics and slug in metrics[forced]["by_slug"]:
            flagship.append(forced)
            c = METRIC_META[forced]["cat"].split(" و ")[0]
            used_cats[c] = used_cats.get(c, 0) + 1

    # جلوگیری از دو شاخص دمایی پشت سر هم
    temp_family = {"annual_mean_temp_c", "warmest_month_temp_c", "coldest_month_temp_c"}
    used_temp = 0

    for _, k in candidates:
        if k in flagship:
            continue
        if len(flagship) >= 8:
            break
        if k in ("population_share", "household_count_1395", "unesco_wh_standalone_count"):
            continue
        if k in ("unesco_biosphere_count", "unesco_wh_dossiers_count", "world_honors_total") and float(metrics[k]["by_slug"][slug]["value"]) == 0:
            continue
        if k in temp_family and used_temp >= 1:
            continue
        c = METRIC_META[k]["cat"].split(" و ")[0]
        if used_cats.get(c, 0) >= 2:
            continue
        flagship.append(k)
        used_cats[c] = used_cats.get(c, 0) + 1
        if k in temp_family:
            used_temp += 1

    # ۱۲ متریک برای کارنامه نهایی اسلاید ۱۰
    summary_12 = list(flagship)
    for _, k in candidates:
        if len(summary_12) >= 12:
            break
        if k in summary_12:
            continue
        if k in ("unesco_biosphere_count", "unesco_wh_standalone_count") and float(metrics[k]["by_slug"][slug]["value"]) == 0:
            continue
        summary_12.append(k)

    # اگر هنوز کمتر از ۱۲ شد از بقیه پر کن
    for _, k in candidates:
        if len(summary_12) >= 12:
            break
        if k not in summary_12:
            summary_12.append(k)

    return flagship, summary_12


# ─── پس‌زمینه روشن بافت‌دار (واضح، مدرن و مینیمال) ────────────────────────────────

def make_textured_bg(theme_name: str) -> Image.Image:
    if theme_name in _BG_CACHE:
        return _BG_CACHE[theme_name].copy()

    rng = random.Random(42)
    base = Image.new("RGB", (W, H), PALETTE["bg_base"])

    # بافت کاغذ معماری دو‌مقیاسی واضح و لطیف
    # مقیاس درشت (الیاف ملایم کاغذ)
    coarse_w, coarse_h = W // 6, H // 6
    coarse = Image.new("L", (coarse_w, coarse_h))
    cpx = [int(max(0, min(255, 128 + rng.gauss(0, 26)))) for _ in range(coarse_w * coarse_h)]
    coarse.putdata(cpx)
    coarse = coarse.resize((W, H), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(1.6))

    # مقیاس ریز (دانه چاپ افست/مطبوعاتی واضح)
    fine_w, fine_h = W // 2, H // 2
    fine = Image.new("L", (fine_w, fine_h))
    fpx = [int(max(0, min(255, 128 + rng.gauss(0, 32)))) for _ in range(fine_w * fine_h)]
    fine.putdata(fpx)
    fine = fine.resize((W, H), Image.Resampling.BILINEAR)

    # ترکیب بافت با پایه کرم روشن
    base_rgba = base.convert("RGBA")
    grain_layer = Image.new("RGBA", (W, H), (120, 110, 92, 0))
    # آلفای واضح اما شیک
    c_alpha = coarse.point(lambda v: int(max(0, min(42, abs(v - 128) * 1.15))))
    f_alpha = fine.point(lambda v: int(max(0, min(30, abs(v - 128) * 0.85))))
    g1 = Image.new("RGBA", (W, H), (96, 88, 74, 0))
    g1.putalpha(c_alpha)
    g2 = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    g2.putalpha(f_alpha)
    base_rgba = Image.alpha_composite(base_rgba, g1)
    base_rgba = Image.alpha_composite(base_rgba, g2)

    # بافت خطوط توپوگرافی / کانتور بسیار ظریف در گوشه‌ها
    topo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(topo)
    for cx, cy, radii in [(W + 60, 140, range(180, 680, 56)), (-90, H - 180, range(160, 620, 58))]:
        for r in radii:
            td.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(168, 161, 146, 52), width=2)
    base_rgba = Image.alpha_composite(base_rgba, topo)

    # شبکه نقاط معماری واضح و مینیمال
    dots = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    step = 40
    for y in range(28, H, step):
        for x in range(28, W, step):
            dd.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=PALETTE["grid_dot"] + (95,))
    base_rgba = Image.alpha_composite(base_rgba, dots)

    # هاله نوری بسیار ملایم هم‌رنگ تم در گوشه بالا چپ و پایین راست
    th = THEMES[theme_name]
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-180, -140, 520, 520), fill=th["glow"] + (34,))
    gd.ellipse((W - 440, H - 480, W + 200, H + 160), fill=th["glow"] + (24,))
    glow = glow.filter(ImageFilter.GaussianBlur(95))
    base_rgba = Image.alpha_composite(base_rgba, glow)

    # وینیت نرم لبه‌ها برای عمق بافت کاغذ
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    for pad, alpha in [(0, 22), (26, 14), (56, 8)]:
        vd.rectangle((pad, pad, W - pad, H - pad), outline=(120, 110, 95, alpha), width=28)
    vig = vig.filter(ImageFilter.GaussianBlur(18))
    base_rgba = Image.alpha_composite(base_rgba, vig)

    # خطوط تقاطع مهندسی خیلی ریز در چهار گوشه
    cd = ImageDraw.Draw(base_rgba)
    tick_col = (145, 138, 124, 130)
    for tx, ty in [(34, 34), (W - 34, 34), (34, H - 34), (W - 34, H - 34)]:
        cd.line((tx - 10, ty, tx + 10, ty), fill=tick_col, width=2)
        cd.line((tx, ty - 10, tx, ty + 10), fill=tick_col, width=2)

    out = base_rgba.convert("RGBA")
    _BG_CACHE[theme_name] = out
    return out.copy()


def draw_framed_card(canvas: Image.Image, box: tuple[int, int, int, int], radius: int = 30,
                     fill: tuple[int, int, int] = (255, 255, 255),
                     border: tuple[int, int, int] | None = None, border_w: int = 2,
                     shadow_alpha: int = 22, accent_bar: tuple[int, int, int] | None = None):
    x1, y1, x2, y2 = box
    border = border or PALETTE["border"]
    # سایه نرم لایه‌ای
    pad = 36
    sh = Image.new("RGBA", (x2 - x1 + pad * 2, y2 - y1 + pad * 2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((pad, pad + 10, pad + (x2 - x1), pad + (y2 - y1) + 10), radius=radius,
                         fill=PALETTE["shadow"] + (shadow_alpha,))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    canvas.alpha_composite(sh, (x1 - pad, y1 - pad))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle(box, radius=radius, fill=fill + (255,), outline=border + (255,), width=border_w)
    if accent_bar:
        bar_h = 8
        mask = Image.new("L", (x2 - x1, y2 - y1), 0)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle((0, 0, x2 - x1, y2 - y1), radius=radius, fill=255)
        bar = Image.new("RGBA", (x2 - x1, y2 - y1), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bar)
        bd.rectangle((0, 0, x2 - x1, bar_h), fill=accent_bar + (255,))
        bar.putalpha(ImageChops.multiply(bar.split()[3], mask))
        canvas.alpha_composite(bar, (x1, y1))


# ─── رسم نمادهای وکتور مینیمال (Supersampled 2x) ──────────────────────────────────

def draw_topic_icon(icon_name: str, size: int, color: tuple[int, int, int],
                    bg: tuple[int, int, int]) -> Image.Image:
    s = size * 2
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = int(s * 0.28)
    d.rounded_rectangle((2, 2, s - 2, s - 2), radius=r, fill=bg + (255,), outline=color + (85,), width=4)
    cx, cy = s // 2, s // 2
    lw = max(6, int(s * 0.065))

    if icon_name == "users":
        d.ellipse((cx - 26, cy - 36, cx + 10, cy), outline=color, width=lw)
        d.arc((cx - 46, cy + 4, cx + 30, cy + 68), 180, 360, fill=color, width=lw)
        d.ellipse((cx + 12, cy - 28, cx + 38, cy - 2), outline=color, width=lw - 1)
        d.arc((cx + 4, cy + 10, cx + 52, cy + 60), 210, 355, fill=color, width=lw - 1)
    elif icon_name == "award":
        d.ellipse((cx - 28, cy - 38, cx + 28, cy + 18), outline=color, width=lw)
        d.ellipse((cx - 12, cy - 22, cx + 12, cy + 2), fill=color)
        d.polygon([(cx - 16, cy + 16), (cx - 28, cy + 50), (cx - 8, cy + 40), (cx + 2, cy + 18)], fill=color)
        d.polygon([(cx + 16, cy + 16), (cx + 28, cy + 50), (cx + 8, cy + 40), (cx - 2, cy + 18)], fill=color)
    elif icon_name == "pie":
        d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), outline=color, width=lw)
        d.pieslice((cx - 34, cy - 34, cx + 34, cy + 34), 270, 360, fill=color)
    elif icon_name == "grid":
        for dy in (-22, 6):
            for dx in (-22, 6):
                d.rounded_rectangle((cx + dx - 8, cy + dy - 8, cx + dx + 14, cy + dy + 14), radius=4, outline=color, width=lw - 1)
        d.rounded_rectangle((cx - 30, cy - 30, cx - 8, cy - 8), radius=4, fill=color)
    elif icon_name == "book":
        d.rounded_rectangle((cx - 36, cy - 28, cx + 36, cy + 30), radius=6, outline=color, width=lw)
        d.line((cx, cy - 28, cx, cy + 30), fill=color, width=lw)
        d.line((cx - 24, cy - 10, cx - 10, cy - 10), fill=color, width=lw - 2)
        d.line((cx - 24, cy + 6, cx - 10, cy + 6), fill=color, width=lw - 2)
        d.line((cx + 10, cy - 10, cx + 24, cy - 10), fill=color, width=lw - 2)
    elif icon_name == "briefcase":
        d.rounded_rectangle((cx - 36, cy - 18, cx + 36, cy + 32), radius=10, outline=color, width=lw)
        d.rounded_rectangle((cx - 16, cy - 32, cx + 16, cy - 16), radius=6, outline=color, width=lw)
        d.line((cx - 36, cy + 4, cx + 36, cy + 4), fill=color, width=lw - 2)
        d.ellipse((cx - 6, cy - 2, cx + 6, cy + 10), fill=color)
    elif icon_name == "trend":
        d.line((cx - 36, cy + 28, cx + 36, cy + 28), fill=color, width=lw - 2)
        d.line([(cx - 32, cy + 12), (cx - 10, cy - 6), (cx + 8, cy + 6), (cx + 32, cy - 24)], fill=color, width=lw)
        d.line([(cx + 16, cy - 24), (cx + 32, cy - 24), (cx + 32, cy - 8)], fill=color, width=lw)
    elif icon_name == "growth":
        for i, h in enumerate([16, 30, 48, 62]):
            x = cx - 32 + i * 20
            d.rounded_rectangle((x, cy + 30 - h, x + 12, cy + 30), radius=3, fill=color)
    elif icon_name == "cap":
        d.polygon([(cx, cy - 28), (cx + 40, cy - 8), (cx, cy + 12), (cx - 40, cy - 8)], outline=color, width=lw)
        d.line((cx - 22, cy + 4, cx - 22, cy + 26), fill=color, width=lw)
        d.line((cx + 22, cy + 4, cx + 22, cy + 26), fill=color, width=lw)
        d.arc((cx - 22, cy + 14, cx + 22, cy + 36), 0, 180, fill=color, width=lw)
    elif icon_name == "monument":
        d.line((cx - 36, cy + 30, cx + 36, cy + 30), fill=color, width=lw)
        d.polygon([(cx - 38, cy - 16), (cx, cy - 38), (cx + 38, cy - 16)], outline=color, width=lw)
        for dx in (-22, 0, 22):
            d.line((cx + dx, cy - 12, cx + dx, cy + 28), fill=color, width=lw)
    elif icon_name == "globe":
        d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), outline=color, width=lw)
        d.ellipse((cx - 16, cy - 34, cx + 16, cy + 34), outline=color, width=lw - 2)
        d.line((cx - 34, cy, cx + 34, cy), fill=color, width=lw - 2)
    elif icon_name == "leaf":
        d.ellipse((cx - 28, cy - 34, cx + 28, cy + 22), outline=color, width=lw)
        d.line((cx, cy - 16, cx, cy + 40), fill=color, width=lw)
        d.line((cx, cy + 4, cx + 18, cy - 10), fill=color, width=lw - 2)
    elif icon_name == "compass":
        d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), outline=color, width=lw)
        d.polygon([(cx + 16, cy - 18), (cx + 6, cy + 8), (cx - 16, cy + 18), (cx - 6, cy - 8)], fill=color)
    elif icon_name == "map":
        pts = [(cx - 34, cy - 22), (cx - 12, cy - 32), (cx + 12, cy - 20), (cx + 34, cy - 30),
               (cx + 34, cy + 24), (cx + 12, cy + 34), (cx - 12, cy + 22), (cx - 34, cy + 32)]
        d.polygon(pts, outline=color, width=lw)
        d.line((cx - 12, cy - 32, cx - 12, cy + 22), fill=color, width=lw - 2)
        d.line((cx + 12, cy - 20, cx + 12, cy + 34), fill=color, width=lw - 2)
    elif icon_name == "layers":
        for dy in (-18, 0, 18):
            d.polygon([(cx, cy - 14 + dy), (cx + 34, cy + dy), (cx, cy + 14 + dy), (cx - 34, cy + dy)], outline=color, width=lw - 1)
    elif icon_name == "network":
        nodes = [(cx, cy), (cx - 28, cy - 24), (cx + 28, cy - 20), (cx - 26, cy + 24), (cx + 24, cy + 24)]
        for n in nodes[1:]:
            d.line((nodes[0], n), fill=color, width=lw - 2)
        for i, n in enumerate(nodes):
            nr = 10 if i == 0 else 7
            d.ellipse((n[0] - nr, n[1] - nr, n[0] + nr, n[1] + nr), fill=color)
    elif icon_name == "home":
        d.polygon([(cx - 36, cy - 2), (cx, cy - 34), (cx + 36, cy - 2)], outline=color, width=lw)
        d.rectangle((cx - 24, cy - 2, cx + 24, cy + 32), outline=color, width=lw)
        d.rectangle((cx - 8, cy + 10, cx + 8, cy + 32), fill=color)
    elif icon_name == "clock":
        d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), outline=color, width=lw)
        d.line((cx, cy, cx, cy - 20), fill=color, width=lw)
        d.line((cx, cy, cx + 16, cy + 10), fill=color, width=lw)
    elif icon_name == "mountain":
        d.polygon([(cx - 40, cy + 28), (cx - 8, cy - 28), (cx + 12, cy + 6), (cx + 22, cy - 10), (cx + 42, cy + 28)], outline=color, width=lw)
    elif icon_name == "rain":
        d.arc((cx - 34, cy - 32, cx + 12, cy + 8), 180, 360, fill=color, width=lw)
        d.arc((cx - 4, cy - 22, cx + 34, cy + 10), 180, 360, fill=color, width=lw)
        d.line((cx - 30, cy + 4, cx + 30, cy + 4), fill=color, width=lw)
        for dx in (-18, 0, 18):
            d.line((cx + dx, cy + 16, cx + dx - 6, cy + 32), fill=color, width=lw)
    elif icon_name == "sun":
        d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=color)
        for ang in range(0, 360, 45):
            rad = math.radians(ang)
            x1, y1 = cx + math.cos(rad) * 26, cy + math.sin(rad) * 26
            x2, y2 = cx + math.cos(rad) * 38, cy + math.sin(rad) * 38
            d.line((x1, y1, x2, y2), fill=color, width=lw)
    elif icon_name == "temp":
        d.rounded_rectangle((cx - 10, cy - 36, cx + 10, cy + 12), radius=10, outline=color, width=lw)
        d.ellipse((cx - 18, cy + 4, cx + 18, cy + 40), outline=color, width=lw, fill=color)
        d.line((cx, cy - 18, cx, cy + 14), fill=color, width=lw - 1)
    elif icon_name == "snow":
        for ang in range(0, 180, 60):
            rad = math.radians(ang)
            d.line((cx - math.cos(rad) * 32, cy - math.sin(rad) * 32, cx + math.cos(rad) * 32, cy + math.sin(rad) * 32), fill=color, width=lw)
    elif icon_name == "drop":
        d.polygon([(cx, cy - 36), (cx + 26, cy + 8), (cx - 26, cy + 8)], fill=color)
        d.ellipse((cx - 26, cy - 10, cx + 26, cy + 36), fill=color)
    else:
        d.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), outline=color, width=lw)

    return img.resize((size, size), Image.Resampling.LANCZOS)


# ─── نمودار دایره‌ای درصدی تکنولوژیک (Supersampled 2x) ─────────────────────────────

def draw_tech_donut(size: int, pct: float, value_text: str, sub_text: str,
                    theme: dict[str, Any], badge_text: str | None = None) -> Image.Image:
    pct = max(2.0, min(100.0, pct))
    s = size * 2
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = s // 2, s // 2

    # حلقه تیک‌های بیرونی تکنولوژیک (هر ۶ درجه)
    r_tick_out = int(s * 0.47)
    for i in range(60):
        ang = math.radians(-90 + i * 6)
        major = (i % 5 == 0)
        r_in = r_tick_out - (16 if major else 8)
        col = theme["accent"] + (185 if i * (100 / 60) <= pct else 48,)
        x1, y1 = cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in
        x2, y2 = cx + math.cos(ang) * r_tick_out, cy + math.sin(ang) * r_tick_out
        d.line((x1, y1, x2, y2), fill=col, width=4 if major else 2)

    # حلقه زمینه داخلی
    r_arc = int(s * 0.39)
    arc_w = int(s * 0.082)
    bbox = (cx - r_arc, cy - r_arc, cx + r_arc, cy + r_arc)
    d.arc(bbox, 0, 360, fill=(226, 232, 240, 255), width=arc_w)

    # هاله نرم پشت قوس رنگی
    glow_layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    start_ang = -90
    sweep = 360 * (pct / 100.0)
    end_ang = start_ang + sweep
    gd.arc(bbox, start_ang, end_ang, fill=theme["glow"] + (110,), width=arc_w + 18)
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(14))
    img = Image.alpha_composite(img, glow_layer)
    d = ImageDraw.Draw(img)

    # قوس اصلی پیشرفت با انتهای گرد
    d.arc(bbox, start_ang, end_ang, fill=theme["accent"] + (255,), width=arc_w)
    r_mid = r_arc - arc_w / 2
    for ang_deg in (start_ang, end_ang):
        rad = math.radians(ang_deg)
        kx, ky = cx + math.cos(rad) * r_mid, cy + math.sin(rad) * r_mid
        cr = arc_w / 2
        d.ellipse((kx - cr, ky - cr, kx + cr, ky + cr), fill=theme["accent"] + (255,))
    # نقطه درخشان پایانی
    end_rad = math.radians(end_ang)
    ex, ey = cx + math.cos(end_rad) * r_mid, cy + math.sin(end_rad) * r_mid
    d.ellipse((ex - arc_w * 0.24, ey - arc_w * 0.24, ex + arc_w * 0.24, ey + arc_w * 0.24), fill=(255, 255, 255, 255))

    # حلقه داخلی سفید-معماری بسیار ظریف
    r_in_ring = int(s * 0.295)
    d.ellipse((cx - r_in_ring, cy - r_in_ring, cx + r_in_ring, cy + r_in_ring),
              fill=(255, 255, 255, 245), outline=(226, 232, 240, 255), width=3)

    # متن بزرگ وسط نمودار
    f_val = font("Black", int(s * (0.145 if len(value_text) <= 4 else 0.115)))
    v_shaped = shape(value_text)
    vb = d.textbbox((0, 0), v_shaped, font=f_val)
    vw, vh = vb[2] - vb[0], vb[3] - vb[1]
    y_shift = -int(s * 0.032) if sub_text else 0
    d.text((cx - vw // 2 - vb[0], cy - vh // 2 - vb[1] + y_shift), v_shaped, font=f_val, fill=PALETTE["ink"])

    if sub_text:
        f_sub = font("Bold", int(s * 0.048))
        s_shaped = shape(sub_text)
        sb = d.textbbox((0, 0), s_shaped, font=f_sub)
        sw, sh = sb[2] - sb[0], sb[3] - sb[1]
        d.text((cx - sw // 2 - sb[0], cy + int(s * 0.072) - sb[1]), s_shaped, font=f_sub, fill=theme["accent_dark"])

    if badge_text:
        f_b = font("Bold", int(s * 0.036))
        bs = shape(badge_text)
        bb = d.textbbox((0, 0), bs, font=f_b)
        bw, bh = bb[2] - bb[0], bb[3] - bb[1]
        px, py = 18, 8
        by = cy - int(s * 0.165)
        d.rounded_rectangle((cx - bw // 2 - px, by - bh // 2 - py, cx + bw // 2 + px, by + bh // 2 + py),
                            radius=20, fill=theme["marker"] + (255,))
        d.text((cx - bw // 2 - bb[0], by - bh // 2 - bb[1]), bs, font=f_b, fill=theme["accent_dark"])

    return img.resize((size, size), Image.Resampling.LANCZOS)


# ─── نقشه واقعی SVG ایران با هایلایت استان (Supersampled 2x) ──────────────────────

def draw_iran_map_widget(size_w: int, size_h: int, target_slug: str,
                         map_vb: tuple[int, int], map_groups: dict[str, list[list[tuple[float, float]]]],
                         theme: dict[str, Any]) -> Image.Image:
    sw, sh = size_w * 2, size_h * 2
    img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    vw, vh = map_vb
    pad = 26
    scale = min((sw - pad * 2) / vw, (sh - pad * 2) / vh)
    ox = (sw - vw * scale) / 2
    oy = (sh - vh * scale) / 2

    def tr(pt: tuple[float, float]) -> tuple[float, float]:
        return (ox + pt[0] * scale, oy + pt[1] * scale)

    # حلقه راداری پس‌زمینه نقشه
    cx_m, cy_m = sw // 2, sh // 2
    for r in (int(sh * 0.24), int(sh * 0.36), int(sh * 0.47)):
        d.ellipse((cx_m - r, cy_m - r, cx_m + r, cy_m + r), outline=(148, 163, 184, 52), width=2)
    d.line((cx_m - int(sh * 0.49), cy_m, cx_m + int(sh * 0.49), cy_m), fill=(148, 163, 184, 40), width=2)
    d.line((cx_m, cy_m - int(sh * 0.49), cx_m, cy_m + int(sh * 0.49)), fill=(148, 163, 184, 40), width=2)

    # استان‌های دیگر
    for slug, polys in map_groups.items():
        if slug == target_slug:
            continue
        for poly in polys:
            pts = [tr(p) for p in poly]
            d.polygon(pts, fill=PALETTE["map_other"] + (255,), outline=(255, 255, 255, 255))
            d.line(pts + [pts[0]], fill=(255, 255, 255, 255), width=4)

    # هاله درخشان زیر استان هدف
    if target_slug in map_groups:
        tpolys = map_groups[target_slug]
        glow = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        for poly in tpolys:
            gd.polygon([tr(p) for p in poly], fill=theme["glow"] + (165,))
        glow = glow.filter(ImageFilter.GaussianBlur(22))
        img = Image.alpha_composite(img, glow)
        d = ImageDraw.Draw(img)

        for poly in tpolys:
            pts = [tr(p) for p in poly]
            d.polygon(pts, fill=theme["accent"] + (255,))
            d.line(pts + [pts[0]], fill=(255, 255, 255, 255), width=6)

        # پین راداری روی استان هدف (اندازه متناسب تا مرز استان کاملاً دیده شود)
        pc = tr(poly_centroid(tpolys))
        px, py = pc
        for rr, al in [(56, 70), (34, 125)]:
            d.ellipse((px - rr, py - rr, px + rr, py + rr), outline=theme["accent"] + (al,), width=4)
        d.ellipse((px - 10, py - 10, px + 10, py + 10), fill=(255, 255, 255, 255), outline=theme["accent"] + (255,), width=5)

    return img.resize((size_w, size_h), Image.Resampling.LANCZOS)


# ─── رسم متن و هایلایت‌های مارکری (زرد/قرمز/سبز/آبی) ─────────────────────────────

def draw_text_rt(draw: ImageDraw.ImageDraw, x_right: int, y: int, text: str, fnt: ImageFont.FreeTypeFont,
                 fill: tuple[int, int, int]) -> tuple[int, int, int, int]:
    s = shape(text)
    bb = draw.textbbox((0, 0), s, font=fnt)
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    x = x_right - tw - bb[0]
    draw.text((x, y - bb[1]), s, font=fnt, fill=fill)
    return (x_right - tw, y, x_right, y + th)


def draw_text_lt(draw: ImageDraw.ImageDraw, x_left: int, y: int, text: str, fnt: ImageFont.FreeTypeFont,
                 fill: tuple[int, int, int]) -> tuple[int, int, int, int]:
    s = shape(text)
    bb = draw.textbbox((0, 0), s, font=fnt)
    draw.text((x_left - bb[0], y - bb[1]), s, font=fnt, fill=fill)
    return (x_left, y, x_left + (bb[2] - bb[0]), y + (bb[3] - bb[1]))


def draw_text_cx(draw: ImageDraw.ImageDraw, cx: int, y: int, text: str, fnt: ImageFont.FreeTypeFont,
                 fill: tuple[int, int, int]) -> tuple[int, int, int, int]:
    s = shape(text)
    bb = draw.textbbox((0, 0), s, font=fnt)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - tw // 2 - bb[0], y - bb[1]), s, font=fnt, fill=fill)
    return (cx - tw // 2, y, cx + tw // 2, y + th)


def draw_pill_rt(draw: ImageDraw.ImageDraw, x_right: int, y: int, text: str, fnt: ImageFont.FreeTypeFont,
                 bg: tuple[int, int, int], fg: tuple[int, int, int], px: int = 20, py: int = 10,
                 outline: tuple[int, int, int] | None = None, outline_w: int = 2,
                 dot_color: tuple[int, int, int] | None = None) -> tuple[int, int, int, int]:
    s = shape(text)
    bb = draw.textbbox((0, 0), s, font=fnt)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    dot_extra = 22 if dot_color else 0
    w = tw + px * 2 + dot_extra
    h = th + py * 2 + 4
    box = (x_right - w, y, x_right, y + h)
    draw.rounded_rectangle(box, radius=h // 2, fill=bg + (255,),
                           outline=(outline + (255,)) if outline else None, width=outline_w)
    if dot_color:
        dx = x_right - px - 6
        dy = y + h // 2
        draw.ellipse((dx - 6, dy - 6, dx + 6, dy + 6), fill=dot_color + (255,))
    tx = x_right - px - dot_extra - tw - bb[0]
    ty = y + (h - th) // 2 - bb[1]
    draw.text((tx, ty), s, font=fnt, fill=fg)
    return box


def draw_pill_lt(draw: ImageDraw.ImageDraw, x_left: int, y: int, text: str, fnt: ImageFont.FreeTypeFont,
                 bg: tuple[int, int, int], fg: tuple[int, int, int], px: int = 20, py: int = 10,
                 outline: tuple[int, int, int] | None = None, outline_w: int = 2) -> tuple[int, int, int, int]:
    s = shape(text)
    bb = draw.textbbox((0, 0), s, font=fnt)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w = tw + px * 2
    h = th + py * 2 + 4
    box = (x_left, y, x_left + w, y + h)
    draw.rounded_rectangle(box, radius=h // 2, fill=bg + (255,),
                           outline=(outline + (255,)) if outline else None, width=outline_w)
    draw.text((x_left + px - bb[0], y + (h - th) // 2 - bb[1]), s, font=fnt, fill=fg)
    return box


def draw_highlighted_line_rt(canvas: Image.Image, x_right: int, y: int,
                             segments: list[tuple[str, str | None]],
                             fnt: ImageFont.FreeTypeFont,
                             text_color: tuple[int, int, int] = (15, 23, 42)) -> int:
    """
    رسم یک خط فارسی راست‌به‌چپ با هایلایت مارکری روی عبارت‌های خاص.
    segments: [(text, None | 'yellow' | 'blue' | 'green' | 'red'), ...]
    """
    d = ImageDraw.Draw(canvas)
    space_w = d.textlength(" ", font=fnt)
    cur_x = x_right
    max_h = 0

    for idx, (seg_txt, hl) in enumerate(segments):
        if not seg_txt:
            continue
        s = shape(seg_txt)
        bb = d.textbbox((0, 0), s, font=fnt)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        max_h = max(max_h, th)

        if hl and hl in THEMES:
            t = THEMES[hl]
            pad_x, pad_y = 14, 6
            # فاصله‌گذاری قبل از شروع باکس هایلایت تا به کلمهٔ قبلی نچسبد
            if idx > 0:
                cur_x -= (pad_x + 4)
            # رسم پس‌زمینه هایلایت مارکری نرم با گوشه‌های گرد
            d.rounded_rectangle(
                (cur_x - tw - pad_x, y - pad_y + 4, cur_x + pad_x, y + th + pad_y + 6),
                radius=12, fill=t["marker"] + (245,),
            )
            # خط تاکید ظریف زیر هایلایت
            d.line((cur_x - tw - pad_x + 6, y + th + pad_y + 6, cur_x + pad_x - 6, y + th + pad_y + 6),
                   fill=t["accent"] + (220,), width=4)
            d.text((cur_x - tw - bb[0], y - bb[1]), s, font=fnt, fill=t["accent_dark"])
            cur_x -= (tw + pad_x + 6 + space_w * 0.9)
        else:
            d.text((cur_x - tw - bb[0], y - bb[1]), s, font=fnt, fill=text_color)
            cur_x -= (tw + space_w * 0.9)

    return y + max_h


def draw_wrapped_paragraph_rt(draw: ImageDraw.ImageDraw, x_right: int, y: int, max_w: int,
                              text: str, fnt: ImageFont.FreeTypeFont, fill: tuple[int, int, int],
                              line_gap: int = 16, max_lines: int = 4) -> int:
    words = text.split()
    lines: list[str] = []
    cur: list[str] = []
    for w in words:
        trial = " ".join(cur + [w])
        bb = draw.textbbox((0, 0), shape(trial), font=fnt)
        if not cur or (bb[2] - bb[0]) <= max_w:
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    lines = lines[:max_lines]

    cy = y
    for ln in lines:
        bb = draw.textbbox((0, 0), shape(ln), font=fnt)
        th = bb[3] - bb[1]
        draw_text_rt(draw, x_right, cy, ln, fnt, fill)
        cy += th + line_gap
    return cy


# ─── هدر و فوتر ثابت در تمام ۱۰ اسلاید ────────────────────────────────────────────

def draw_chrome(canvas: Image.Image, prov_name: str, capital: str, slide_idx: int,
                total_slides: int, theme: dict[str, Any]):
    d = ImageDraw.Draw(canvas)
    mx = 64

    # ── هدر: نام استان و مرکزش (واضح در تمامی تصاویر) ──
    hy = 48
    f_prov = font("ExtraBold", 24)
    f_small = font("Bold", 21)

    badge_txt = f"استان {prov_name}  ·  مرکز: {capital}"
    draw_pill_rt(d, W - mx, hy, badge_txt, f_prov,
                 bg=(255, 255, 255), fg=PALETTE["ink"],
                 px=24, py=11, outline=PALETTE["border"], outline_w=2,
                 dot_color=theme["accent"])

    # شمارنده اسلاید چپ بالا (بدون ابهام در راست‌به‌چپ)
    slide_txt = f"اسلاید {fa_num(slide_idx)} از {fa_num(total_slides)}"
    b_cnt = draw_pill_lt(d, mx, hy, slide_txt, f_small,
                         bg=theme["marker"], fg=theme["accent_dark"], px=20, py=11,
                         outline=theme["accent"], outline_w=2)

    # خط ظریف معماری زیر هدر
    d.line((mx, 118, W - mx, 118), fill=PALETTE["border"] + (200,), width=2)

    # ── فوتر: لوگو + نام سایت سرزمین آریان + آدرس سایت + نقاط پیشرفت ──
    fy_line = H - 122
    d.line((mx, fy_line, W - mx, fy_line), fill=PALETTE["border"] + (220,), width=2)

    # لوگوی رسمی تیره روی زمینه روشن
    logo = load_tinted_logo(142, PALETTE["ink"])
    logo_x = W - mx - logo.width
    logo_y = fy_line + (122 - logo.height) // 2 - 4
    canvas.alpha_composite(logo, (logo_x, logo_y))

    # نام سایت و دامنه کنار لوگو
    text_rx = logo_x - 20
    draw_text_rt(d, text_rx, fy_line + 26, "سرزمین آریان", font("Black", 25), PALETTE["ink"])
    f_url = font("SemiBold", 19)
    url_txt = "sarzaminaryan.ir"
    ubb = d.textbbox((0, 0), url_txt, font=f_url)
    d.text((text_rx - (ubb[2] - ubb[0]), fy_line + 64), url_txt, font=f_url, fill=theme["accent_dark"])

    # سمت چپ فوتر: منبع + نقاط پیشرفت کاروسل
    draw_text_lt(d, mx, fy_line + 28, "منبع: sarzaminaryan.ir", font("Medium", 19), PALETTE["muted"])
    dot_y = fy_line + 76
    dx = mx
    for i in range(1, total_slides + 1):
        if i == slide_idx:
            d.rounded_rectangle((dx, dot_y - 5, dx + 26, dot_y + 5), radius=5, fill=theme["accent"] + (255,))
            dx += 34
        else:
            d.ellipse((dx, dot_y - 5, dx + 10, dot_y + 5), fill=PALETTE["border_strong"] + (255,))
            dx += 18


# ─── اسلاید ۱: کاور و قلاب اصلی ───────────────────────────────────────────────────

def render_slide_01_cover(prov: dict[str, Any], rank_pop: int, metrics: dict[str, dict[str, Any]],
                          flagship: list[str], map_vb: tuple[int, int],
                          map_groups: dict[str, list[list[tuple[float, float]]]]) -> Image.Image:
    slug = prov["slug"]
    prov_name = prov["name_fa"]
    capital = prov["capital_fa"]

    # تم پویا بر اساس موقعیت استان
    theme_cycle = ["blue", "green", "yellow", "red"]
    th_name = theme_cycle[(rank_pop - 1) % 4]
    theme = THEMES[th_name]

    canvas = make_textured_bg(th_name)
    d = ImageDraw.Draw(canvas)
    mx = 64

    # برچسب‌های دوگانه اجباری: «رنکینگ شهرهای ایران» و «رتبه‌بندی شهرهای ایران»
    b1 = draw_pill_rt(d, W - mx, 148, "رنکینگ شهرهای ایران", font("Bold", 21),
                      bg=THEMES["yellow"]["marker"], fg=THEMES["yellow"]["accent_dark"],
                      px=20, py=9, outline=THEMES["yellow"]["accent"], outline_w=2)
    draw_pill_rt(d, b1[0] - 14, 148, "رتبه‌بندی شهرهای ایران", font("Bold", 21),
                 bg=THEMES["blue"]["marker"], fg=THEMES["blue"]["accent_dark"],
                 px=20, py=9, outline=THEMES["blue"]["accent"], outline_w=2)

    # شماره ترتیب جمعیت سمت چپ
    draw_pill_lt(d, mx, 148, f"پرجمعیت‌ترین #{fa_num(rank_pop)}", font("ExtraBold", 19),
                 bg=(255, 255, 255), fg=PALETTE["ink_2"], px=16, py=9,
                 outline=PALETTE["border"], outline_w=2)

    # تیتر قلاب اصلی
    sis_r = metrics["sis"]["by_slug"][slug]
    sis_rank = int(sis_r["rank_country"])
    sis_score = float(sis_r["value"])

    draw_text_rt(d, W - mx, 224, f"استان {prov_name}", font("Black", 78 if len(prov_name) <= 10 else 60), PALETTE["ink"])

    # زیرتیتر قلاب با هایلایت رنگی (سبز/قرمز/زرد/آبی)
    y_hl = 330 if len(prov_name) <= 10 else 318
    if sis_rank <= 5:
        segs = [("در جمع برترین‌ها:", None), (f"رتبهٔ {fa_num(sis_rank)} ایران!", "green")]
    elif sis_rank <= 15:
        segs = [("جایگاه واقعی در کشور:", None), (f"رتبهٔ {fa_num(sis_rank)} از ۳۱", "blue")]
    else:
        segs = [("واقعیت‌های پنهان:", None), (f"{fa_num(12)} رتبهٔ شگفت‌انگیز!", "red")]
    draw_highlighted_line_rt(canvas, W - mx, y_hl, segs, font("ExtraBold", 38))

    # معرفی کوتاه و جذاب
    pop_val = fmt_int(metrics["population"]["by_slug"][slug]["value"])
    intro = (
        f"از {pop_val} نفر جمعیت و جایگاه اقتصادی گرفته تا آموزش، میراث جهانی و اقلیم؛ "
        f"در این مجموعهٔ ۱۰ اسلایدی، مهم‌ترین رتبه‌های واقعی استان {prov_name} (مرکز: {capital}) را ببینید."
    )
    draw_wrapped_paragraph_rt(ImageDraw.Draw(canvas), W - mx, 408, W - mx * 2, intro,
                              font("Medium", 25), PALETTE["ink_2"], line_gap=14, max_lines=3)

    # کارت مرکزی نقشه ایران + حلقه درصدی امتیاز کلی سرزمین
    card_box = (mx, 536, W - mx, 1086)
    draw_framed_card(canvas, card_box, radius=34, fill=PALETTE["card"],
                     border=PALETTE["border"], border_w=2, accent_bar=theme["accent"])

    # نقشه واقعی ایران سمت چپ داخل کارت
    map_img = draw_iran_map_widget(500, 456, slug, map_vb, map_groups, theme)
    canvas.alpha_composite(map_img, (mx + 22, 568))

    # برچسب روی نقشه
    d = ImageDraw.Draw(canvas)
    draw_pill_lt(d, mx + 34, 568, f"مرکز: {capital}", font("Bold", 20),
                 bg=PALETTE["card"], fg=PALETTE["ink"], px=16, py=8,
                 outline=theme["accent"], outline_w=2)

    # ستون راست کارت: حلقه درصدی امتیاز ترکیبی + ۳ چیپ پیش‌نمایش
    rx = W - mx - 38
    donut = draw_tech_donut(210, sis_score, fa_num(f"{sis_score:.0f}"), "امتیاز از ۱۰۰",
                            THEMES["blue"], badge_text=f"رتبه {fa_num(sis_rank)}")
    canvas.alpha_composite(donut, (rx - 210, 574))
    draw_text_cx(d, rx - 105, 796, "شاخص ترکیبی سرزمین", font("Bold", 19), PALETTE["ink_2"])

    # خط جداکننده
    d.line((rx - 336, 840, rx, 840), fill=PALETTE["border"], width=2)

    # ۳ رتبه شاخص پیش‌نمایش (رنگ‌بندی زرد/سبز/قرمز/آبی)
    preview_keys = [k for k in flagship if k != "sis"][:3]
    chip_themes = ["green", "yellow", "red"]
    cy = 860
    for pk, ct in zip(preview_keys, chip_themes):
        pr = metrics[pk]["by_slug"][slug]
        t_c = THEMES[ct]
        d.rounded_rectangle((rx - 344, cy, rx, cy + 56), radius=16, fill=t_c["soft"], outline=t_c["marker_strong"], width=2)
        draw_text_rt(d, rx - 18, cy + 14, METRIC_META[pk]["short"], font("Bold", 20), PALETTE["ink"])
        draw_pill_lt(d, rx - 334, cy + 10, f"رتبه {fa_num(pr['rank_country'])}", font("ExtraBold", 17),
                     bg=t_c["accent"], fg=(255, 255, 255), px=14, py=5)
        cy += 68

    # نوار پایین دعوت به ورق زدن (CTA)
    cta_box = (mx, 1116, W - mx, 1198)
    draw_framed_card(canvas, cta_box, radius=24, fill=PALETTE["ink"], border=PALETTE["ink"], shadow_alpha=24)
    d = ImageDraw.Draw(canvas)
    draw_text_cx(d, W // 2, 1140, f"ورق بزنید  ←  ۱۲ رتبهٔ واقعی استان {prov_name} در ایران",
                 font("ExtraBold", 27), (255, 255, 255))

    draw_chrome(canvas, prov_name, capital, 1, 10, theme)
    return canvas


# ─── اسلایدهای ۲ تا ۹: اسلایدهای تخصصی رتبه‌بندی ───────────────────────────────────

def render_ranking_slide(prov: dict[str, Any], key: str, mdata: dict[str, Any],
                         slide_idx: int, total_slides: int, honors: dict[str, Any] | None) -> Image.Image:
    slug = prov["slug"]
    prov_name = prov["name_fa"]
    capital = prov["capital_fa"]
    meta = METRIC_META[key]
    row = mdata["by_slug"][slug]

    rank = int(row["rank_country"])
    n_ranked = int(mdata["n_ranked"])
    val = float(row["value"])
    score = float(row.get("score") if row.get("score") is not None else 50.0)
    pct_better = row.get("percentile_better_than")
    if pct_better is None:
        pct_better = 100.0 * (n_ranked - rank) / max(1, n_ranked - 1) if n_ranked > 1 else 100.0
    pct_better = max(0.0, min(100.0, float(pct_better)))

    # انتخاب تم رنگی هوشمند (آبی، سبز، زرد، قرمز)
    th_name = meta["theme"]
    if "invert_theme_if_low" in meta and rank > n_ranked * 0.55:
        th_name = meta["invert_theme_if_low"]
    # تنوع رنگی در سراسر اسلایدها
    theme = THEMES[th_name]
    hl_secondary = {"blue": "yellow", "green": "blue", "yellow": "green", "red": "yellow"}[th_name]

    canvas = make_textured_bg(th_name)
    d = ImageDraw.Draw(canvas)
    mx = 64

    # نوار بالایی موضوع + نماد + سال داده
    icon_img = draw_topic_icon(meta["icon"], 92, theme["accent"], theme["soft"])
    canvas.alpha_composite(icon_img, (W - mx - 92, 152))

    draw_text_rt(d, W - mx - 112, 160, meta["cat"], font("ExtraBold", 24), theme["accent_dark"])
    draw_text_rt(d, W - mx - 112, 198, meta["short"], font("Medium", 22), PALETTE["muted"])

    draw_pill_lt(d, mx, 168, meta["period"], font("Bold", 19),
                 bg=(255, 255, 255), fg=PALETTE["ink_2"], px=18, py=9,
                 outline=PALETTE["border"], outline_w=2)

    # تیتر جذاب رتبه‌بندی با هایلایت رنگی واضح
    line1_tpl, line2_tpl = meta["title_tpl"]
    hl_word = HL_WORDS.get(key, meta["short"])
    # تیتر واقعی و استاندارد برای برگهٔ جمعیت: فقط ده‌تای اول «صدر جدول/پرجمعیت‌ترین»، بقیه گزارشی
    if key == "population":
        if rank <= 3:
            line1_tpl, line2_tpl = "{prov} در {hl}", "پرجمعیت‌ترین استان‌های ایران"
            hl_word = "صدر جدول"
        elif rank <= 10:
            line1_tpl, line2_tpl = "{prov} در میان {hl}", "پرجمعیت‌ترین استان‌های ایران"
            hl_word = "۱۰ استان"
        else:
            line1_tpl, line2_tpl = "گزارش {hl}", "استان {prov} در میان ۳۱ استان ایران"
            hl_word = f"رتبهٔ {fa_num(rank)} جمعیت"
    # تبدیل الگو به بخش‌های هایلایت‌شده
    parts = line1_tpl.split("{hl}")
    segs: list[tuple[str, str | None]] = []
    if parts[0].strip():
        segs.append((parts[0].replace("{prov}", prov_name).strip(), None))
    segs.append((hl_word, th_name))
    if len(parts) > 1 and parts[1].strip():
        segs.append((parts[1].replace("{prov}", prov_name).strip(), None))

    y_after_t1 = draw_highlighted_line_rt(canvas, W - mx, 276, segs, font("Black", 43))
    draw_text_rt(ImageDraw.Draw(canvas), W - mx, y_after_t1 + 14,
                 line2_tpl.replace("{prov}", prov_name), font("ExtraBold", 38), PALETTE["ink"])

    # ── کارت سفید اصلی: رتبه در کشور + نمودار دایره‌ای تکنولوژیک ──
    hero_box = (mx, 424, W - mx, 836)
    draw_framed_card(canvas, hero_box, radius=34, fill=PALETTE["card"],
                     border=PALETTE["border"], border_w=2, accent_bar=theme["accent"])

    # بخش راست: عدد بزرگ رتبه در کشور + مقدار واقعی
    rx = W - mx - 44
    draw_text_rt(d, rx, 462, "جایگاه در کشور", font("Bold", 23), PALETTE["muted"])

    rank_str = fa_num(rank)
    f_rank_lbl = font("ExtraBold", 42)
    f_rank_num = font("Black", 128 if len(rank_str) == 1 else 108)
    d = ImageDraw.Draw(canvas)
    b_lbl = draw_text_rt(d, rx, 528, "رتبهٔ", f_rank_lbl, PALETTE["ink_2"])
    b_num = draw_text_rt(d, b_lbl[0] - 18, 492, rank_str, f_rank_num, theme["accent"])

    # چیپ از ۳۱ استان
    draw_pill_rt(d, rx, 650, f"از {fa_num(n_ranked)} استان ایران", font("Bold", 22),
                 bg=PALETTE["card_soft"], fg=PALETTE["ink_2"], px=20, py=9,
                 outline=PALETTE["border"], outline_w=2)

    # خط جداکننده داخل کارت
    d.line((rx - 390, 718, rx, 718), fill=PALETTE["border"], width=2)

    val_str = format_metric_value(key, val)
    draw_text_rt(d, rx, 738, "مقدار ثبت‌شده", font("Bold", 19), PALETTE["muted"])
    # هایلایت رنگی روی عدد کلیدی مقدار (بدون تکرار «درصد» کنار علامت ٪)
    unit_disp = "" if val_str.endswith("٪") or meta["unit"] == "درصد" else meta["unit"]
    val_segs: list[tuple[str, str | None]] = [(val_str, hl_secondary)]
    if unit_disp:
        val_segs.append((unit_disp, None))
    draw_highlighted_line_rt(canvas, rx, 768, val_segs, font("ExtraBold", 28))

    # خط عمودی جداکننده میان رتبه و نمودار دایره‌ای
    d = ImageDraw.Draw(canvas)
    d.line((496, 468, 496, 796), fill=PALETTE["border"], width=2)

    # بخش چپ: نمودار دایره‌ای درصدی تکنولوژیک
    gmode = meta["gauge_mode"]
    if gmode == "score":
        g_pct = max(4.0, min(100.0, score))
        g_txt = f"{fa_num(round(val))}"
    elif gmode == "raw_pct":
        g_pct = max(4.0, min(100.0, val))
        g_txt = f"{fmt_dec(val, 0)}٪"
    else:
        g_pct = max(4.0, min(100.0, pct_better))
        g_txt = f"{fa_num(round(pct_better))}٪"

    badge_top = ("بیشتر از" if key == "population" else "برتر از") if gmode == "pct" else None
    donut_label = "جمعیت استان‌ها" if key == "population" else meta["gauge_label"]
    donut = draw_tech_donut(316, g_pct, g_txt, donut_label, theme, badge_text=badge_top)
    canvas.alpha_composite(donut, (mx + 50, 474))

    # ── کارت مقایسه بصری با میانگین کشور و صدر جدول ──
    cmp_box = (mx, 868, W - mx, 1086)
    draw_framed_card(canvas, cmp_box, radius=28, fill=PALETTE["card"],
                     border=PALETTE["border"], border_w=2)
    d = ImageDraw.Draw(canvas)
    draw_text_rt(d, W - mx - 38, 892, "مقایسهٔ سریع در سطح ملی", font("ExtraBold", 23), PALETTE["ink"])

    avg_val = float(mdata["avg"])
    top1 = mdata["top1"]
    top2 = mdata["top2"]
    ref_row = top2 if top1["slug"] == slug else top1
    ref_label = f"رتبهٔ ۲ ({ref_row['name_fa']})" if top1["slug"] == slug else f"رتبهٔ ۱ ({ref_row['name_fa']})"
    ref_val = float(ref_row["value"])

    bars = [
        (f"استان {prov_name}", val, theme["accent"], PALETTE["ink"], True),
        (f"میانگین {fa_num(n_ranked)} استان", avg_val, (148, 163, 184), PALETTE["ink_2"], False),
        (ref_label, ref_val, theme["marker_strong"], PALETTE["ink_2"], False),
    ]
    max_bar_val = max(abs(b[1]) for b in bars) or 1.0
    by = 938
    bar_x_left = mx + 188
    bar_x_right = W - mx - 322
    bar_max_w = bar_x_right - bar_x_left

    def fmt_bar_val(bval: float, is_avg: bool) -> str:
        if is_avg and METRIC_META[key]["fmt"] == "int" and max_bar_val <= 15:
            return fmt_dec(bval, 1)
        return format_metric_value(key, bval)

    for b_idx, (lbl, bval, bcol, tcol, is_main) in enumerate(bars):
        # نام سمت راست (فضای کافی برای نام‌های طولانی مثل سیستان و بلوچستان)
        draw_text_rt(d, W - mx - 38, by + 5, lbl, font("Bold" if is_main else "Medium", 18 if len(lbl) > 22 else 20), tcol)
        # پس‌زمینه ریل
        d.rounded_rectangle((bar_x_left, by + 6, bar_x_right, by + 30), radius=12, fill=(241, 245, 249))
        # طول میله (برای مقادیر منفی یا صفر حداقل نمایش)
        ratio = max(0.06, min(1.0, abs(bval) / max_bar_val)) if max_bar_val > 0 else 0.1
        bw = max(18, int(bar_max_w * ratio))
        d.rounded_rectangle((bar_x_right - bw, by + 6, bar_x_right, by + 30), radius=12, fill=bcol)
        # مقدار سمت چپ
        draw_text_lt(d, mx + 34, by + 4, fmt_bar_val(bval, b_idx == 1),
                     font("ExtraBold" if is_main else "SemiBold", 20),
                     theme["accent_dark"] if is_main else PALETTE["muted"])
        by += 46

    # ── کادر نکته کلیدی پایین اسلاید (تراز عمودی دقیق) ──
    note_box = (mx, 1110, W - mx, 1198)
    draw_framed_card(canvas, note_box, radius=22, fill=theme["soft"],
                     border=theme["marker_strong"], border_w=2, shadow_alpha=12)
    d = ImageDraw.Draw(canvas)

    if key == "population":
        if rank == 1:
            hook_txt = "استان {prov} با جمعیت {val} نفر، پرجمعیت‌ترین استان ایران در سرشماری ۱۳۹۵ است."
        elif rank <= 3:
            hook_txt = "استان {prov} با جمعیت {val} نفر در صدر جدول پرجمعیت‌ترین استان‌های ایران قرار دارد."
        elif rank <= 10:
            hook_txt = "استان {prov} با جمعیت {val} نفر در میان ۱۰ استان پرجمعیت ایران قرار دارد."
        elif rank <= 20:
            hook_txt = "استان {prov} با جمعیت {val} نفر در میانهٔ رتبه‌بندی جمعیت ۳۱ استان ایران قرار دارد."
        elif rank == n_ranked:
            hook_txt = "استان {prov} با جمعیت {val} نفر، کم‌جمعیت‌ترین استان ایران در سرشماری ۱۳۹۵ است."
        else:
            hook_txt = "استان {prov} با جمعیت {val} نفر در میان استان‌های کم‌جمعیت‌تر کشور قرار دارد."
    elif rank <= max(5, int(n_ranked * 0.25)):
        hook_txt = meta["hook_high"]
    elif rank <= int(n_ranked * 0.65):
        hook_txt = meta["hook_mid"]
    else:
        hook_txt = meta["hook_low"]

    hook_txt = hook_txt.replace("{prov}", prov_name).replace("{val}", format_metric_value(key, val))
    if key == "unesco_wh_dossiers_count" and honors and honors.get("caravanserais", 0) > 0:
        hook_txt += f" شامل {fa_num(honors['caravanserais'])} کاروانسرای جهانی."

    f_note = font("SemiBold", 21)
    # محاسبه ارتفاع واقعی برای وسط‌چین عمودی
    note_max_w = W - mx * 2 - 56
    nw_lines: list[str] = []
    cur_l: list[str] = []
    for wd in hook_txt.split():
        trial = " ".join(cur_l + [wd])
        tb = d.textbbox((0, 0), shape(trial), font=f_note)
        if not cur_l or (tb[2] - tb[0]) <= note_max_w:
            cur_l.append(wd)
        else:
            nw_lines.append(" ".join(cur_l))
            cur_l = [wd]
    if cur_l:
        nw_lines.append(" ".join(cur_l))
    nw_lines = nw_lines[:2]
    total_note_h = len(nw_lines) * 28 + max(0, len(nw_lines) - 1) * 8
    note_y = (1110 + 1198 - total_note_h) // 2 + 2
    draw_wrapped_paragraph_rt(d, W - mx - 28, note_y, note_max_w, hook_txt,
                              f_note, theme["accent_dark"], line_gap=10, max_lines=2)

    draw_chrome(canvas, prov_name, capital, slide_idx, total_slides, theme)
    return canvas


# ─── اسلاید ۱۰: کارنامه کامل ۱۲ رتبه ملی + دعوت به سایت ───────────────────────────

def render_slide_10_summary(prov: dict[str, Any], summary_12: list[str],
                            metrics: dict[str, dict[str, Any]]) -> Image.Image:
    slug = prov["slug"]
    prov_name = prov["name_fa"]
    capital = prov["capital_fa"]
    theme = THEMES["blue"]

    canvas = make_textured_bg("blue")
    d = ImageDraw.Draw(canvas)
    mx = 64

    # تیتر
    draw_pill_rt(d, W - mx, 142, "کارنامهٔ کامل ملی", font("Bold", 20),
                 bg=THEMES["yellow"]["marker"], fg=THEMES["yellow"]["accent_dark"],
                 px=18, py=8, outline=THEMES["yellow"]["accent"], outline_w=2)
    draw_highlighted_line_rt(canvas, W - mx, 198,
                             [(f"{fa_num(len(summary_12))} رتبهٔ واقعی", "green"),
                              (f"استان {prov_name}", None)],
                             font("Black", 40))

    # شبکه ۲ ستونی ۱۲ کارت سفید کوچک و فوق‌العاده خوانا
    gap_x, gap_y = 20, 16
    cols = 2
    card_w = (W - mx * 2 - gap_x) // cols
    card_h = 122
    start_y = 278
    cycle = ["blue", "green", "yellow", "red"]

    for i, k in enumerate(summary_12[:12]):
        row_i = i // cols
        col_i = i % cols  # 0 = ستون راست، 1 = ستون چپ
        x2 = W - mx - col_i * (card_w + gap_x)
        x1 = x2 - card_w
        y1 = start_y + row_i * (card_h + gap_y)
        y2 = y1 + card_h

        m = metrics[k]
        r = m["by_slug"][slug]
        rank = int(r["rank_country"])
        n = int(m["n_ranked"])
        val = float(r["value"])
        ct_name = cycle[i % 4]
        ct = THEMES[ct_name]

        draw_framed_card(canvas, (x1, y1, x2, y2), radius=20, fill=PALETTE["card"],
                         border=PALETTE["border"], border_w=2, shadow_alpha=12)
        d = ImageDraw.Draw(canvas)
        # نوار عمودی رنگی کنار راست هر کارت
        d.rounded_rectangle((x2 - 10, y1 + 18, x2 - 4, y2 - 18), radius=3, fill=ct["accent"])

        # چیپ رتبه در گوشه چپ بالا (بدون ابهام اسلش)
        neutral_keys = {"aging_index", "household_size_1395", "elevation_m", "annual_mean_temp_c", "warmest_month_temp_c", "coldest_month_temp_c", "annual_humidity_pct"}
        badge_bg = ct["accent"] if (rank <= 5 and k not in neutral_keys) else ct["marker"]
        badge_fg = (255, 255, 255) if (rank <= 5 and k not in neutral_keys) else ct["accent_dark"]
        draw_pill_lt(d, x1 + 16, y1 + 18, f"رتبه {fa_num(rank)} از {fa_num(n)}",
                     font("ExtraBold", 16), bg=badge_bg, fg=badge_fg, px=12, py=5)

        # نام شاخص
        draw_text_rt(d, x2 - 22, y1 + 20, METRIC_META[k]["short"], font("Bold", 20), PALETTE["ink"])
        # مقدار
        val_disp = f"{format_metric_value(k, val)} {METRIC_META[k]['unit']}" if METRIC_META[k]["unit"] not in ("درصد",) else format_metric_value(k, val)
        draw_text_rt(d, x2 - 22, y1 + 66, val_disp, font("ExtraBold", 22), ct["accent_dark"])

    # نوار دعوت به اقدام (CTA) پایین اسلاید ۱۰
    cta_y = start_y + 6 * (card_h + gap_y) + 8
    cta_box = (mx, cta_y, W - mx, 1198)
    draw_framed_card(canvas, cta_box, radius=24, fill=PALETTE["ink"], border=PALETTE["ink"], shadow_alpha=24)
    d = ImageDraw.Draw(canvas)
    draw_text_cx(d, W // 2, cta_y + 18, "مقایسهٔ کامل ۴۸۳ شهرستان در sarzaminaryan.ir",
                 font("ExtraBold", 25), (255, 255, 255))
    draw_text_cx(d, W // 2, cta_y + 58, "رنکینگ شهرهای ایران  ·  این پست را ذخیره و برای هم‌استانی‌ها ارسال کنید",
                 font("Medium", 19), (203, 213, 225))

    draw_chrome(canvas, prov_name, capital, 10, 10, theme)
    return canvas


# ─── تولید کپشن آماده کپی (فقط کپشن، بدون هیچ توضیح اضافه) ─────────────────────────

def build_caption(prov: dict[str, Any], rank_pop: int, summary_12: list[str],
                  metrics: dict[str, dict[str, Any]]) -> str:
    slug = prov["slug"]
    prov_name = prov["name_fa"]
    capital = prov["capital_fa"]
    pop_val = fmt_int(metrics["population"]["by_slug"][slug]["value"])
    sis_rank = int(metrics["sis"]["by_slug"][slug]["rank_country"])
    sis_val = fmt_dec(metrics["sis"]["by_slug"][slug]["value"], 1)

    bullets = []
    emoji_map = {
        "sis": "🏆",
        "population": "👥",
        "population_share": "📊",
        "population_density": "🏙️",
        "female_literacy_rate": "📚",
        "working_age_share": "💼",
        "lfs_unemployment": "📈",
        "graduate_unemployment_rate": "🎓",
        "population_growth_1390_1395": "🚀",
        "unesco_wh_dossiers_count": "🏛️",
        "unesco_wh_standalone_count": "✨",
        "world_honors_total": "🌍",
        "unesco_biosphere_count": "🌿",
        "antiquity": "🕰️",
        "area_km2": "🗺️",
        "county_count_1395": "📍",
        "neighbor_provinces_count": "🧭",
        "household_count_1395": "🏠",
        "household_size_1395": "👨‍👩‍👧‍👦",
        "aging_index": "⏳",
        "elevation_m": "⛰️",
        "annual_precip_mm": "🌧️",
        "annual_solar_kwh_m2": "☀️",
        "annual_mean_temp_c": "🌡️",
        "warmest_month_temp_c": "🔥",
        "coldest_month_temp_c": "❄️",
        "annual_humidity_pct": "💧",
    }

    for k in summary_12[:12]:
        m = metrics[k]
        r = m["by_slug"][slug]
        rank = int(r["rank_country"])
        n = int(m["n_ranked"])
        val_txt = format_metric_value(k, float(r["value"]))
        unit = METRIC_META[k]["unit"]
        em = emoji_map.get(k, "▫️")
        val_part = f"{val_txt}" if unit in ("درصد",) else f"{val_txt} {unit}"
        bullets.append(f"{em} {METRIC_META[k]['short']}: رتبهٔ {fa_num(rank)} از {fa_num(n)} ({val_part})")

    prov_tag = prov_name.replace(" ", "_").replace("‌", "_")
    cap_tag = capital.replace(" ", "_").replace("‌", "_")

    lines = [
        f"استان {prov_name} در رنکینگ شهرهای ایران دقیقاً چه جایگاهی دارد؟",
        "",
        f"اگر فکر می‌کنید همه‌چیز را دربارهٔ استان {prov_name} (مرکز: {capital}) می‌دانید، این ۱۲ رتبهٔ واقعی در رتبه‌بندی شهرهای ایران شما را شگفت‌زده می‌کند! این استان با جمعیت {pop_val} نفر، جایگاه {fa_num(rank_pop)} جمعیت کشور و امتیاز ترکیبی {sis_val} (رتبهٔ {fa_num(sis_rank)}) را در اختیار دارد.",
        "",
        f"📊 مهم‌ترین رتبه‌های کشوری استان {prov_name}:",
        *bullets,
        "",
        f"به نظر شما بهترین ویژگی استان {prov_name} کدام است؟ و دوست دارید استان بعدی کدام باشد؟ در کامنت‌ها بنویسید.",
        "",
        "این پست را ذخیره کنید و برای هم‌استانی‌هایتان بفرستید.",
        "برای دیدن جدول کامل ۳۱ استان و رتبه‌بندی ۴۸۳ شهرستان ایران به سایت sarzaminaryan.ir سر بزنید.",
        "",
        "منبع: sarzaminaryan.ir",
        "",
        f"#استان_{prov_tag} #{cap_tag} #رنکینگ_شهرهای_ایران #رتبه‌بندی_شهرهای_ایران #ایران #سرزمین_آریان #رتبه‌بندی_استان‌ها #آمار_ایران #جغرافیای_ایران #سفر_در_ایران",
    ]
    return "\n".join(lines).strip() + "\n"


def build_headline(prov: dict[str, Any], rank_pop: int, metrics: dict[str, dict[str, Any]]) -> str:
    prov_name = prov["name_fa"]
    capital = prov["capital_fa"]
    sis_rank = int(metrics["sis"]["by_slug"][prov["slug"]]["rank_country"])
    return f"رنکینگ استان {prov_name} (مرکز: {capital}) — رتبهٔ {fa_num(sis_rank)} ایران در شاخص ترکیبی | جایگاه {fa_num(rank_pop)} جمعیت"


def generate_province(slug: str, rank_pop: int, provs_by_slug: dict[str, Any],
                      metrics: dict[str, dict[str, Any]], honors: dict[str, Any],
                      map_vb: tuple[int, int], map_groups: dict[str, Any]) -> Path:
    prov = provs_by_slug[slug]
    prov_name = prov["name_fa"]
    folder_name = f"{rank_pop:02d} - رنکینگ استان {prov_name}"
    out_dir = OUT_ROOT / folder_name
    out_dir.mkdir(parents=True, exist_ok=True)

    flagship, summary_12 = pick_metrics_for_province(slug, metrics)
    h_info = honors.get(slug)

    # اسلاید ۱
    s1 = render_slide_01_cover(prov, rank_pop, metrics, flagship, map_vb, map_groups)
    s1.convert("RGB").save(out_dir / "01-cover.png", "PNG", optimize=True)

    # اسلایدهای ۲ تا ۹
    for i, k in enumerate(flagship[:8], start=2):
        img = render_ranking_slide(prov, k, metrics[k], i, 10, h_info)
        img.convert("RGB").save(out_dir / f"{i:02d}-{k}.png", "PNG", optimize=True)

    # اسلاید ۱۰
    s10 = render_slide_10_summary(prov, summary_12, metrics)
    s10.convert("RGB").save(out_dir / "10-summary.png", "PNG", optimize=True)

    # کپشن آماده کپی (فقط کپشن!) + فیلتر خودکار املای صحیح و ویرایش فارسی
    caption = build_caption(prov, rank_pop, summary_12, metrics)
    try:
        from fa_spell_filter import check_text, normalize_persian
        caption = normalize_persian(caption)
        lint = check_text(caption, context=f"{folder_name}/کپشن.txt")
        if not lint.ok:
            raise ValueError("خطای فیلتر املای فارسی:\n  " + "\n  ".join(lint.errors))
    except ImportError:
        pass
    (out_dir / "کپشن.txt").write_text(caption, encoding="utf-8")

    # ذخیره متادیتای کمکی خارج از کپشن برای گزارش/تأیید
    meta_out = {
        "order": rank_pop,
        "slug": slug,
        "name_fa": prov_name,
        "capital_fa": prov["capital_fa"],
        "folder_name": folder_name,
        "headline": build_headline(prov, rank_pop, metrics),
        "flagship_metrics": flagship,
        "summary_12_metrics": summary_12,
    }
    (out_dir / "_meta.json").write_text(json.dumps(meta_out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out_dir


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provinces", help="Comma-separated slugs, e.g. tehran,isfahan")
    ap.add_argument("--limit", type=int, help="Render top N provinces by population")
    ap.add_argument("--all", action="store_true", help="Render all 31 provinces")
    args = ap.parse_args()

    ordered_slugs, provs_by_slug, metrics, honors = load_all_data()
    map_vb, map_groups = parse_map_paths()

    if args.provinces:
        wanted = [s.strip() for s in args.provinces.split(",") if s.strip()]
    elif args.limit:
        wanted = ordered_slugs[:args.limit]
    elif args.all:
        wanted = ordered_slugs
    else:
        wanted = ["tehran"]

    for slug in wanted:
        rank_pop = ordered_slugs.index(slug) + 1
        out_dir = generate_province(slug, rank_pop, provs_by_slug, metrics, honors, map_vb, map_groups)
        print(f"OK [{rank_pop:02d}/31] {slug} -> {out_dir}")


if __name__ == "__main__":
    main()

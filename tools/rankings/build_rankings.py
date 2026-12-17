#!/usr/bin/env python3
"""ساخت `data/rankings.php` — مجموعه‌دادهٔ رتبه‌بندی ملی استان‌ها و شهرستان‌ها.

منبع داده: نتایج تفصیلی «سرشماری عمومی نفوس و مسکن ۱۳۹۵» (مرکز آمار ایران)،
جدول ۱ (جمعیت برحسب سن، جنس و وضع سکونت) و جدول ۵ (جمعیت ۱۵ ساله و بیشتر
برحسب جنس، وضع فعالیت اقتصادی و سطح سواد). فایل‌های `xls` اصلیِ مرکز آمار از
مخزن `jalilian/iran2016census` (پروانهٔ GPL-3.0) خوانده می‌شوند؛ هیچ عددی
دستی وارد نمی‌شود.

اجرا (از ریشهٔ مخزن):

    python3 tools/rankings/build_rankings.py            # ساخت و نوشتن فایل
    python3 tools/rankings/build_rankings.py --check    # راستی‌آزمایی بدون نوشتن
    python3 tools/rankings/build_rankings.py --source /path/to/iran2016census-main

پیش‌نیاز: `xlrd` (فایل‌های `.xls` قدیمی) — `tools/rankings/requirements.txt`.

هر اجرا این گاردها را سخت‌گیرانه بررسی می‌کند و در صورت هر مغایرتی متوقف می‌شود:
  * ۴۲۹ شهرستان و ۳۱ استان، و مجموع کشوری ۷۹٬۹۲۶٬۲۷۰ نفر (۴۰٬۴۹۸٬۴۴۲ مرد و
    ۳۹٬۴۲۷٬۸۲۸ زن)؛
  * جمعیت ۱۵ ساله و بیشترِ جدول ۵ با جمع گروه‌های سنی جدول ۱ برای هر ۴۲۹ شهرستان
    دقیقاً برابر است؛
  * جمعیت هر استان با `data/region-facts.php` و جمعیت هر شهرستان با
    `tools/wp-agent/data/county-population-1395.csv` و CSV بالادستی یکی است؛
  * هر شهرستان سرشماری یا به یک نامک از `data/counties.php` نگاشت شده یا با
    پرچم `unregistered` ثبت می‌شود، و هر شهرستان سایت یا داده دارد یا در فهرست
    `missing` می‌آید.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import tempfile
import urllib.request
import zipfile
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

try:
    import xlrd
except ImportError as exc:  # pragma: no cover - environment guard
    sys.stderr.write("xlrd لازم است: pip install -r tools/rankings/requirements.txt\n")
    raise SystemExit(2) from exc

ROOT = Path(__file__).resolve().parents[2]
THEME = ROOT / "wp-content" / "themes" / "sarzaminaryan-child"
OUT = THEME / "data" / "rankings.php"
SITE_CSV = ROOT / "tools" / "wp-agent" / "data" / "county-population-1395.csv"

UPSTREAM_ZIP = "https://codeload.github.com/jalilian/iran2016census/zip/refs/heads/main"
UPSTREAM_COMMIT = "208d713f6fd07073321aa27719bd998d95054d39"
UPSTREAM_LICENSE = "GPL-3.0"

# نشانی صفحهٔ رسمی جدول‌های تفصیلی سرشماری ۱۳۹۵ در وب‌سایت مرکز آمار ایران
# (همان نشانی‌ای که اسکریپت R مخزن بالادستی به آن استناد کرده است).
SOURCE_URL = (
    "https://www.amar.org.ir/%D8%B3%D8%B1%D8%B4%D9%85%D8%A7%D8%B1%DB%8C-%D8%B9%D9%85%D9%88%D9%85%DB%8C-"
    "%D9%86%D9%81%D9%88%D8%B3-%D9%88-%D9%85%D8%B3%DA%A9%D9%86/%D9%86%D8%AA%D8%A7%DB%8C%D8%AC-"
    "%D8%B3%D8%B1%D8%B4%D9%85%D8%A7%D8%B1%DB%8C/%D9%86%D8%AA%D8%A7%DB%8C%D8%AC-%D8%AA%D9%81%D8%B5%DB%8C%D9%84%DB%8C-"
    "%D8%B3%D8%B1%D8%B4%D9%85%D8%A7%D8%B1%DB%8C-1395-%D8%B4%D9%87%D8%B1%D8%B3%D8%AA%D8%A7%D9%86/"
    "%D8%AC%D8%AF%D9%88%D9%84-1-%D8%AC%D9%85%D8%B9%D9%8A%D8%AA"
)
SOURCE_TITLE = "نتایج تفصیلی سرشماری عمومی نفوس و مسکن ۱۳۹۵ — جدول ۱ (جمعیت) و جدول ۵ (فعالیت اقتصادی و سطح سواد)"
SOURCE_ORG = "مرکز آمار ایران"
SOURCE_DATE = "۱۳۹۵"
CENSUS_LABEL = "سرشماری عمومی نفوس و مسکن ۱۳۹۵"

NATIONAL_POPULATION = 79_926_270
NATIONAL_MALE = 40_498_442
NATIONAL_FEMALE = 39_427_828
COUNTY_COUNT = 429
PROVINCE_COUNT = 31

# کد دو رقمی استان در سرشماری → نام استان (همان نگاشت اسکریپت R بالادستی).
PROVINCE_CODES = {
    "00": "مرکزی",
    "01": "گیلان",
    "02": "مازندران",
    "03": "آذربایجان شرقی",
    "04": "آذربایجان غربی",
    "05": "کرمانشاه",
    "06": "خوزستان",
    "07": "فارس",
    "08": "کرمان",
    "09": "خراسان رضوی",
    "10": "اصفهان",
    "11": "سیستان و بلوچستان",
    "12": "کردستان",
    "13": "همدان",
    "14": "چهارمحال و بختیاری",
    "15": "لرستان",
    "16": "ایلام",
    "17": "کهگیلویه و بویراحمد",
    "18": "بوشهر",
    "19": "زنجان",
    "20": "سمنان",
    "21": "یزد",
    "22": "هرمزگان",
    "23": "تهران",
    "24": "اردبیل",
    "25": "قم",
    "26": "قزوین",
    "27": "گلستان",
    "28": "خراسان شمالی",
    "29": "خراسان جنوبی",
    "30": "البرز",
}

# اصلاح املای نام شهرستان‌ها (همان جدول اسکریپت R بالادستی).
CENSUS_NAME_FIXES = {
    "طوالش": "تالش",
    "آران وبیدگل": "آران و بیدگل",
    "اسلام آبادغرب": "اسلام آباد غرب",
    "بو یین و میاندشت": "بوئین میاندشت",
    "تیران وکرون": "تیران و کرون",
    "حاجی اباد": "حاجی آباد",
    "رباطکریم": "رباط کریم",
    "رودبارجنوب": "رودبار جنوب",
    "شاهین شهرومیمه": "شاهین شهر و میمه",
    "فریدونشهر": "فریدون شهر",
    "قیروکارزین": "قیر و کارزین",
    "مانه وسملقان": "مانه و سملقان",
    "نایین": "نائین",
}

# نامِ سرشماری (پس از اصلاح‌ها) → نام در `data/counties.php`، وقتی با نرمال‌سازی
# ساده یکی نمی‌شوند. کلید: (نامک استان، نام سرشماری).
SITE_ALIASES = {
    ("gilan", "بندرانزلی"): "انزلی",
    ("khuzestan", "بندرماهشهر"): "ماهشهر",
    ("khuzestan", "هفتگل"): "هفتکل",
    ("isfahan", "بوئین میاندشت"): "بوئین و میاندشت",
    ("isfahan", "شاهین شهر و میمه"): "شاهین‌شهر",
    ("isfahan", "نائین"): "نایین",
    ("hormozgan", "بندرلنگه"): "لنگه",
    ("golestan", "بندرگز"): "گز",
    ("golestan", "علی آباد"): "علی‌آباد کتول",
    ("north-khorasan", "مانه و سملقان"): "مانه",
    # «دوره» در ۲۶ اسفند ۱۳۹۷ رسماً به «چگنی» تغییر نام داد (جمعیت ۴۱٬۷۵۶ نفر در ۱۳۹۵).
    ("lorestan", "دوره"): "چگنی",
}

# یادداشت‌های مربوط به ردیف‌هایی که نام یا مرزهایشان با فهرست کنونی سایت یکی نیست.
CENSUS_NOTES = {
    ("north-khorasan", "مانه و سملقان"): (
        "رقم‌های ۱۳۹۵ به نام «مانه و سملقان» ثبت شده است و هر دو شهرستان «مانه» و «سملقان» "
        "در فهرست کنونی سایت را پوشش می‌دهد."
    ),
    ("isfahan", "شاهین شهر و میمه"): (
        "رقم‌های ۱۳۹۵ به نام «شاهین‌شهر و میمه» ثبت شده است و هر دو شهرستان «شاهین‌شهر» و "
        "«میمه و وزوان» در فهرست کنونی سایت را پوشش می‌دهد."
    ),
    ("lorestan", "دوره"): (
        "رقم‌های ۱۳۹۵ به نام پیشین «دوره» ثبت شده است؛ این شهرستان در ۲۶ اسفند ۱۳۹۷ به «چگنی» "
        "تغییر نام داد."
    ),
}

# شهرستان‌های سایت که ردیف سرشماری‌شان زیر نامِ شهرستانِ دیگری ثبت شده است
# (کلید: استان و نام سرشماری → نامک شهرستان‌های پوشش‌داده‌شده در سایت).
SPLIT_COVERS = {
    ("north-khorasan", "مانه و سملقان"): ["samalqan"],
    ("isfahan", "شاهین شهر و میمه"): ["meymeh-vazvan"],
}

# شهرستان‌های سرشماری که در `data/counties.php` نیستند: نامکِ موقت برای جدول رتبه‌ها.
# (در حال حاضر هیچ‌کدام؛ اگر سرشماری شهرستانی بیاورد که سایت هنوز ثبت نکرده، ساخت متوقف
# می‌شود تا نامک آن اینجا اعلام شود.)
UNREGISTERED_SLUGS: dict[tuple[str, str], str] = {}

INDICATORS = [
    {
        "key": "population",
        "label": "جمعیت",
        "title": "جمعیت کل",
        "unit": "نفر",
        "unit_long": "نفر",
        "decimals": 0,
        "group": "population",
        "definition": "مجموع جمعیت شهرستان در سرشماری ۱۳۹۵ (نقاط شهری، روستایی و غیرساکن).",
    },
    {
        "key": "urban_share",
        "label": "سهم شهری",
        "title": "سهم جمعیت شهری",
        "unit": "٪",
        "unit_long": "درصد",
        "decimals": 1,
        "group": "population",
        "definition": "نسبت جمعیت نقاط شهری به کل جمعیت، ضربدر ۱۰۰.",
    },
    {
        "key": "sex_ratio",
        "label": "نسبت جنسیتی",
        "title": "نسبت جنسیتی (مرد به ازای هر ۱۰۰ زن)",
        "unit": "",
        "unit_long": "مرد به ازای هر ۱۰۰ زن",
        "decimals": 1,
        "group": "population",
        "definition": "نسبت جمعیت مردان به جمعیت زنان، ضربدر ۱۰۰.",
    },
    {
        "key": "median_age",
        "label": "میانهٔ سن",
        "title": "میانهٔ سن جمعیت",
        "unit": "سال",
        "unit_long": "سال",
        "decimals": 1,
        "group": "population",
        "definition": "سنی که نیمی از جمعیت کمتر از آن و نیمی بیشتر از آن دارند؛ از توزیع سنی تک‌ساله محاسبه شده است.",
    },
    {
        "key": "youth_share",
        "label": "زیر ۱۵ سال",
        "title": "سهم جمعیت زیر ۱۵ سال",
        "unit": "٪",
        "unit_long": "درصد",
        "decimals": 1,
        "group": "population",
        "definition": "نسبت جمعیت ۰ تا ۱۴ ساله به کل جمعیت، ضربدر ۱۰۰.",
    },
    {
        "key": "elderly_share",
        "label": "۶۵ سال و بیشتر",
        "title": "سهم جمعیت ۶۵ ساله و بیشتر",
        "unit": "٪",
        "unit_long": "درصد",
        "decimals": 1,
        "group": "population",
        "definition": "نسبت جمعیت ۶۵ ساله و بیشتر به کل جمعیت، ضربدر ۱۰۰.",
    },
    {
        "key": "dependency_ratio",
        "label": "نسبت وابستگی",
        "title": "نسبت وابستگی (جمعیت زیر ۱۵ سال و ۶۵ ساله و بیشتر به ازای هر ۱۰۰ نفر ۱۵ تا ۶۴ ساله)",
        "unit": "",
        "unit_long": "نفر به ازای هر ۱۰۰ نفر در سن کار",
        "decimals": 1,
        "group": "population",
        "definition": "نسبت جمعیت زیر ۱۵ سال و ۶۵ ساله و بیشتر به جمعیت ۱۵ تا ۶۴ ساله، ضربدر ۱۰۰.",
    },
    {
        "key": "unemployment_rate",
        "label": "نرخ بیکاری",
        "title": "نرخ بیکاری جمعیت ۱۵ ساله و بیشتر",
        "unit": "٪",
        "unit_long": "درصد",
        "decimals": 1,
        "group": "economy",
        "direction": "asc",
        "definition": "نسبت جمعیت بیکار به جمعیت فعال ۱۵ ساله و بیشتر، ضربدر ۱۰۰.",
    },
    {
        "key": "male_unemployment_rate",
        "label": "بیکاری مردان",
        "title": "نرخ بیکاری مردان ۱۵ ساله و بیشتر",
        "unit": "٪",
        "unit_long": "درصد",
        "decimals": 1,
        "group": "economy",
        "direction": "asc",
        "definition": "نسبت مردان بیکار به مردان فعال ۱۵ ساله و بیشتر، ضربدر ۱۰۰.",
    },
    {
        "key": "female_unemployment_rate",
        "label": "بیکاری زنان",
        "title": "نرخ بیکاری زنان ۱۵ ساله و بیشتر",
        "unit": "٪",
        "unit_long": "درصد",
        "decimals": 1,
        "group": "economy",
        "direction": "asc",
        "definition": "نسبت زنان بیکار به زنان فعال ۱۵ ساله و بیشتر، ضربدر ۱۰۰.",
    },
    {
        "key": "participation_rate",
        "label": "مشارکت اقتصادی",
        "title": "نرخ مشارکت اقتصادی جمعیت ۱۵ ساله و بیشتر",
        "unit": "٪",
        "unit_long": "درصد",
        "decimals": 1,
        "group": "economy",
        "definition": "نسبت جمعیت فعال (شاغل یا بیکار) به کل جمعیت ۱۵ ساله و بیشتر، ضربدر ۱۰۰.",
    },
    {
        "key": "female_participation_rate",
        "label": "مشارکت زنان",
        "title": "نرخ مشارکت اقتصادی زنان ۱۵ ساله و بیشتر",
        "unit": "٪",
        "unit_long": "درصد",
        "decimals": 1,
        "group": "economy",
        "definition": "نسبت زنان فعال به کل زنان ۱۵ ساله و بیشتر، ضربدر ۱۰۰.",
    },
    {
        "key": "literacy_rate",
        "label": "نرخ باسوادی",
        "title": "نرخ باسوادی جمعیت ۱۵ ساله و بیشتر",
        "unit": "٪",
        "unit_long": "درصد",
        "decimals": 1,
        "group": "education",
        "definition": "نسبت جمعیت باسواد به کل جمعیت ۱۵ ساله و بیشتر، ضربدر ۱۰۰.",
    },
    {
        "key": "higher_education_share",
        "label": "تحصیلات عالی",
        "title": "سهم دارای تحصیلات عالی در جمعیت ۱۵ ساله و بیشتر",
        "unit": "٪",
        "unit_long": "درصد",
        "decimals": 1,
        "group": "education",
        "definition": "نسبت جمعیت دارای تحصیلات عالی به کل جمعیت ۱۵ ساله و بیشتر، ضربدر ۱۰۰.",
    },
]

GROUPS = {
    "population": "جمعیت و ساختار سنی",
    "economy": "فعالیت اقتصادی",
    "education": "سواد و تحصیلات",
}

# چهار شاخصی که در کادر فشردهٔ صفحهٔ شهرستان/استان نشان داده می‌شوند.
TILE_INDICATORS = ["population", "unemployment_rate", "urban_share", "median_age"]

# بازه‌های منطقی هر شاخص (گارد خطای محاسبه).
RANGES = {
    "urban_share": (0.0, 100.0),
    # شهرستان‌های صنعتی/نظامی (عسلویه، ابوموسی) به‌دلیل نیروی کار مهاجر مرد، نسبت
    # جنسیتی بسیار بالا دارند؛ بازه فقط گاردِ خطای محاسبه (جابه‌جایی ستون) است.
    "sex_ratio": (50.0, 500.0),
    "median_age": (15.0, 60.0),
    "youth_share": (5.0, 60.0),
    "elderly_share": (0.0, 40.0),
    "dependency_ratio": (10.0, 150.0),
    "unemployment_rate": (0.0, 100.0),
    "male_unemployment_rate": (0.0, 100.0),
    "female_unemployment_rate": (0.0, 100.0),
    "participation_rate": (10.0, 100.0),
    "female_participation_rate": (0.0, 100.0),
    "literacy_rate": (30.0, 100.0),
    "higher_education_share": (0.0, 100.0),
}


class BuildError(RuntimeError):
    """یک گارد داده شکست خورد."""


def fail(message: str) -> None:
    raise BuildError(message)


# ---------------------------------------------------------------------------
# نرمال‌سازی متن فارسی
# ---------------------------------------------------------------------------

def norm(text: object) -> str:
    """یکسان‌سازی نویسه‌های عربی/فارسی و حذف فاصله‌ها."""
    s = str(text or "")
    for a, b in (
        ("ي", "ی"),
        ("ى", "ی"),
        ("ك", "ک"),
        ("ة", "ه"),
        ("أ", "ا"),
        ("إ", "ا"),
        ("آ", "ا"),
        ("ؤ", "و"),
        ("ۀ", "ه"),
    ):
        s = s.replace(a, b)
    s = re.sub(r"[\s\u200c\u200f\u200e]+", "", s)
    return s


def census_county_name(raw: str) -> str:
    """نام شهرستان از نام برگهٔ اکسل، با همان اصلاح‌های اسکریپت R بالادستی."""
    s = str(raw or "")
    s = s.replace("ي", "ی").replace("ك", "ک")
    s = re.sub(r"ئ(\s|$)", lambda m: "ی" + m.group(1), s)
    return CENSUS_NAME_FIXES.get(s, s)


def r1(value: float) -> float:
    """گرد کردن به یک رقم اعشار (نیم به بالا)، بدون خطای ممیز شناور."""
    return float(Decimal(repr(float(value))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def num(value: object) -> int:
    """سلول خالی اکسل صفر است؛ اعداد اعشاریِ نمایشی به عدد صحیح تبدیل می‌شوند."""
    if value is None or value == "":
        return 0
    return int(round(float(value)))


# ---------------------------------------------------------------------------
# خواندن منبع بالادستی
# ---------------------------------------------------------------------------

def ensure_source(source: Path | None) -> Path:
    """مسیر مخزن بالادستیِ استخراج‌شده را برمی‌گرداند (در صورت نبود، دانلود می‌کند)."""
    if source is not None:
        if not (source / "SCIdata" / "population2016census.zip").is_file():
            fail(f"منبع داده‌شده معتبر نیست: {source}")
        return source

    cache = Path(tempfile.gettempdir()) / "irancensus"
    extracted = cache / "iran2016census-main"
    if (extracted / "SCIdata" / "population2016census.zip").is_file():
        return extracted

    cache.mkdir(parents=True, exist_ok=True)
    archive = cache / "repo.zip"
    if not archive.is_file():
        with urllib.request.urlopen(UPSTREAM_ZIP, timeout=120) as response:  # noqa: S310
            archive.write_bytes(response.read())
    with zipfile.ZipFile(archive) as zf:
        zf.extractall(cache)
    if not (extracted / "SCIdata" / "population2016census.zip").is_file():
        fail("دانلود مخزن بالادستی ناقص بود.")
    return extracted


def parse_table1(source: Path) -> dict[str, dict]:
    """جدول ۱ — جمعیت برحسب سن، جنس و وضع سکونت (۴۲۹ شهرستان)."""
    out: dict[str, dict] = {}
    with zipfile.ZipFile(source / "SCIdata" / "population2016census.zip") as zf:
        for member in sorted(zf.namelist()):
            book = xlrd.open_workbook(file_contents=zf.read(member))
            for sheet in book.sheets():
                match = re.match(r"^(.*?)(\d+)$", sheet.name)
                if not match:
                    fail(f"نام برگهٔ ناشناخته در جدول ۱: {sheet.name!r}")
                raw_name, code = match.group(1), match.group(2)
                total_row = None
                for r in range(min(sheet.nrows, 20)):
                    if norm(sheet.cell_value(r, 1)) == norm("تمامي سنين"):
                        total_row = r
                        break
                if total_row is None:
                    fail(f"ردیف «تمامی سنین» در {sheet.name!r} پیدا نشد.")

                total = num(sheet.cell_value(total_row, 2))
                male = num(sheet.cell_value(total_row, 3))
                female = num(sheet.cell_value(total_row, 4))
                urban = num(sheet.cell_value(total_row, 5))
                rural = num(sheet.cell_value(total_row, 9))
                non_resident = num(sheet.cell_value(total_row, 12))
                if male + female != total:
                    fail(f"{sheet.name}: مرد + زن با جمع کل یکی نیست.")
                if urban + rural + non_resident != total:
                    fail(f"{sheet.name}: شهری + روستایی + غیرساکن با جمع کل یکی نیست.")

                ages: dict[int, int] = {}
                groups: dict[tuple[int, int], int] = {}
                r = total_row + 1
                while r < sheet.nrows:
                    label = norm(sheet.cell_value(r, 1))
                    if label == "":
                        break
                    value = num(sheet.cell_value(r, 2))
                    group = re.match(r"^(\d+)-(\d+)ساله$", label)
                    single = re.match(r"^(\d+)ساله$", label)
                    if group:
                        groups[(int(group.group(1)), int(group.group(2)))] = value
                    elif label == norm("کمتر از یک ساله"):
                        ages[0] = value
                    elif label.startswith("100"):
                        ages[100] = value
                        groups[(100, 999)] = value
                    elif single:
                        ages[int(single.group(1))] = value
                    else:
                        fail(f"{sheet.name}: برچسب سنی ناشناخته {label!r}")
                    r += 1
                if sum(groups.values()) != total:
                    fail(f"{sheet.name}: مجموع گروه‌های سنی با جمع کل یکی نیست.")
                if sum(ages.values()) != total:
                    fail(f"{sheet.name}: مجموع سن‌های تک‌ساله با جمع کل یکی نیست.")
                if set(ages) != set(range(101)):
                    fail(f"{sheet.name}: توزیع تک‌ساله ناقص است ({len(ages)} خانه).")
                if code in out:
                    fail(f"کد شهرستان تکراری در جدول ۱: {code}")
                out[code] = {
                    "code": code,
                    "raw_name": raw_name,
                    "name": census_county_name(raw_name),
                    "total": total,
                    "male": male,
                    "female": female,
                    "urban": urban,
                    "rural": rural,
                    "non_resident": non_resident,
                    "ages": ages,
                    "groups": groups,
                }
    return out


def parse_table5(source: Path) -> dict[str, dict]:
    """جدول ۵ — جمعیت ۱۵ ساله و بیشتر برحسب جنس، وضع فعالیت اقتصادی و سطح سواد."""
    out: dict[str, dict] = {}
    block_labels = ["total", "active", "employed", "unemployed", "inactive", "unstated"]
    block_rows = [norm("فعال"), norm("شاغل"), norm("بيكار"), norm("غير فعال"), norm("اظهار نشده")]
    head_all = norm("15 ساله و بیشتر")
    head_male = norm("مرد")
    head_female = norm("زن")
    with zipfile.ZipFile(source / "SCIdata" / "unemployment2016census.zip") as zf:
        for member in sorted(zf.namelist()):
            book = xlrd.open_workbook(file_contents=zf.read(member))
            for sheet in book.sheets():
                match = re.match(r"^(.*?)(\d+)$", sheet.name)
                if not match:
                    fail(f"نام برگهٔ ناشناخته در جدول ۵: {sheet.name!r}")
                raw_name, code = match.group(1), match.group(2)
                labels = [norm(sheet.cell_value(r, 0)) for r in range(sheet.nrows)]

                def read_block(start: int, head: str) -> dict[str, dict[str, int]]:
                    if labels[start : start + 6] != [head] + block_rows:
                        fail(f"{sheet.name}: ساختار بلوک جدول ۵ در ردیف {start} نامعتبر است.")
                    block: dict[str, dict[str, int]] = {}
                    for key, offset in zip(block_labels, range(6)):
                        row = start + offset
                        levels = sum(num(sheet.cell_value(row, c)) for c in (4, 5, 6, 8, 9, 10))
                        block[key] = {
                            "total": num(sheet.cell_value(row, 2)),
                            "literate": num(sheet.cell_value(row, 3)),
                            "higher": num(sheet.cell_value(row, 9)),
                            "illiterate": num(sheet.cell_value(row, 11)),
                            "unstated": num(sheet.cell_value(row, 12)),
                        }
                        if levels != block[key]["literate"]:
                            fail(f"{sheet.name}: مجموع سطوح تحصیلی با جمع باسوادان در ردیف {row} یکی نیست.")
                    return block

                start_all = labels.index(head_all)
                start_male = labels.index(head_male, start_all)
                start_female = labels.index(head_female, start_male)
                record = {
                    "code": code,
                    "raw_name": raw_name,
                    "all": read_block(start_all, head_all),
                    "male": read_block(start_male, head_male),
                    "female": read_block(start_female, head_female),
                }
                for name in ("all", "male", "female"):
                    block = record[name]
                    if block["total"]["total"] != block["active"]["total"] + block["inactive"]["total"] + block["unstated"]["total"]:
                        fail(f"{sheet.name} ({name}): فعال + غیرفعال + اظهارنشده با کل یکی نیست.")
                    if block["active"]["total"] != block["employed"]["total"] + block["unemployed"]["total"]:
                        fail(f"{sheet.name} ({name}): شاغل + بیکار با فعال یکی نیست.")
                    if block["total"]["total"] != block["total"]["literate"] + block["total"]["illiterate"] + block["total"]["unstated"]:
                        fail(f"{sheet.name} ({name}): باسواد + بی‌سواد + اظهارنشده با کل یکی نیست.")
                if code in out:
                    fail(f"کد شهرستان تکراری در جدول ۵: {code}")
                out[code] = record
    return out


# ---------------------------------------------------------------------------
# رجیستری سایت
# ---------------------------------------------------------------------------

def parse_php_rows(path: Path, fields: list[str]) -> list[dict[str, str]]:
    """خواندن ردیف‌های `array( 'key' => 'value', … )` از فایل دادهٔ PHP قالب."""
    src = path.read_text(encoding="utf-8")
    pattern = r"array\(\s*" + r"\s*,\s*".join(r"'%s'\s*=>\s*'([^']*)'" % f for f in fields) + r"\s*,"
    return [dict(zip(fields, m.groups())) for m in re.finditer(pattern, src)]


def parse_region_population(path: Path) -> dict[str, int]:
    """جمعیت ۳۱ استان از `data/region-facts.php` (فقط برای گارد راستی‌آزمایی)."""
    src = path.read_text(encoding="utf-8")
    out: dict[str, int] = {}
    for m in re.finditer(r"'([a-z0-9-]+)'\s*=>\s*array\(\s*'name'\s*=>\s*'[^']*'\s*,\s*'capital'\s*=>\s*'[^']*'\s*,\s*'population'\s*=>\s*(\d+)", src):
        out[m.group(1)] = int(m.group(2))
    return out


def load_registry() -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    provinces = parse_php_rows(THEME / "data" / "provinces.php", ["slug", "name", "en", "center"])
    counties = parse_php_rows(THEME / "data" / "counties.php", ["slug", "name", "province"])
    if len(provinces) != PROVINCE_COUNT:
        fail(f"data/provinces.php باید {PROVINCE_COUNT} استان داشته باشد ({len(provinces)}).")
    if len(counties) != 483:
        fail(f"data/counties.php باید ۴۸۳ شهرستان داشته باشد ({len(counties)}).")
    if len({p["slug"] for p in provinces}) != len(provinces) or len({c["slug"] for c in counties}) != len(counties):
        fail("نامک تکراری در رجیستری سایت.")
    return provinces, counties


# ---------------------------------------------------------------------------
# محاسبهٔ شاخص‌ها
# ---------------------------------------------------------------------------

def median_age(ages: dict[int, int]) -> float:
    """میانهٔ سن از توزیع تک‌ساله (درون‌یابی خطی درون هر خانهٔ یک‌ساله)."""
    half = sum(ages.values()) / 2
    cumulative = 0
    for age in range(101):
        count = ages.get(age, 0)
        if count > 0 and cumulative + count >= half:
            return age + (half - cumulative) / count
        cumulative += count
    return 100.0


def merge_ages(target: dict[int, int], source: dict[int, int]) -> None:
    for age, count in source.items():
        target[age] = target.get(age, 0) + count


def ratio(numerator: int, denominator: int) -> float | None:
    if denominator <= 0:
        return None
    return r1(numerator / denominator * 100)


def indicators_from(counts: dict, ages: dict[int, int]) -> dict:
    """۱۴ شاخص از شمارش‌های خام یک شهرستان/استان/کشور."""
    total = counts["total"]
    age_0_14 = sum(v for (lo, _hi), v in counts["groups"].items() if lo < 15)
    age_15_64 = sum(v for (lo, hi), v in counts["groups"].items() if lo >= 15 and hi <= 64)
    age_65_plus = total - age_0_14 - age_15_64
    act = counts["activity"]
    return {
        "population": total,
        "urban_share": ratio(counts["urban"], total),
        "sex_ratio": ratio(counts["male"], counts["female"]),
        "median_age": r1(median_age(ages)),
        "youth_share": ratio(age_0_14, total),
        "elderly_share": ratio(age_65_plus, total),
        "dependency_ratio": ratio(age_0_14 + age_65_plus, age_15_64),
        "unemployment_rate": ratio(act["all"]["unemployed"], act["all"]["active"]),
        "male_unemployment_rate": ratio(act["male"]["unemployed"], act["male"]["active"]),
        "female_unemployment_rate": ratio(act["female"]["unemployed"], act["female"]["active"]),
        "participation_rate": ratio(act["all"]["active"], act["all"]["total"]),
        "female_participation_rate": ratio(act["female"]["active"], act["female"]["total"]),
        "literacy_rate": ratio(act["all"]["literate"], act["all"]["total"]),
        "higher_education_share": ratio(act["all"]["higher"], act["all"]["total"]),
    }


def empty_counts() -> dict:
    zero_block = {"total": 0, "active": 0, "employed": 0, "unemployed": 0, "inactive": 0, "unstated": 0, "literate": 0, "higher": 0}
    return {
        "total": 0,
        "male": 0,
        "female": 0,
        "urban": 0,
        "rural": 0,
        "non_resident": 0,
        "groups": {},
        "activity": {name: dict(zero_block) for name in ("all", "male", "female")},
    }


def add_counts(target: dict, t1: dict, t5: dict) -> None:
    for key in ("total", "male", "female", "urban", "rural", "non_resident"):
        target[key] += t1[key]
    for group, value in t1["groups"].items():
        target["groups"][group] = target["groups"].get(group, 0) + value
    for name in ("all", "male", "female"):
        for key in ("total", "active", "employed", "unemployed", "inactive", "unstated"):
            target["activity"][name][key] += t5[name][key]["total"]
        target["activity"][name]["literate"] += t5[name]["total"]["literate"]
        target["activity"][name]["higher"] += t5[name]["total"]["higher"]


def check_ranges(values: dict, label: str) -> None:
    for key, (low, high) in RANGES.items():
        value = values.get(key)
        if value is None:
            fail(f"{label}: شاخص {key} بدون مقدار است.")
        if not low <= value <= high:
            fail(f"{label}: مقدار {key}={value} بیرون از بازهٔ منطقی [{low}, {high}] است.")


# ---------------------------------------------------------------------------
# ساخت مجموعه‌داده
# ---------------------------------------------------------------------------

def build(source: Path) -> tuple[dict, dict]:
    table1 = parse_table1(source)
    table5 = parse_table5(source)
    if len(table1) != COUNTY_COUNT:
        fail(f"جدول ۱ باید {COUNTY_COUNT} شهرستان داشته باشد ({len(table1)}).")
    if set(table1) != set(table5):
        fail("کد شهرستان‌های جدول ۱ و جدول ۵ یکی نیستند.")

    # گارد متقابل: جمعیت ۱۵ ساله و بیشترِ جدول ۵ = جمع گروه‌های سنی ۱۵+ جدول ۱.
    for code, t1 in table1.items():
        age_15_plus = sum(v for (lo, _hi), v in t1["groups"].items() if lo >= 15)
        if age_15_plus != table5[code]["all"]["total"]["total"]:
            fail(f"{t1['name']} ({code}): جمعیت ۱۵+ جدول ۱ و جدول ۵ یکی نیست.")

    provinces, counties = load_registry()
    province_by_name = {norm(p["name"]): p for p in provinces}
    province_slug_by_code: dict[str, str] = {}
    for code, name in PROVINCE_CODES.items():
        if norm(name) not in province_by_name:
            fail(f"استان «{name}» در data/provinces.php پیدا نشد.")
        province_slug_by_code[code] = province_by_name[norm(name)]["slug"]
    if len(set(province_slug_by_code.values())) != PROVINCE_COUNT:
        fail("نگاشت کد استان به نامک استان کامل نیست.")

    site_by_key: dict[tuple[str, str], list[dict[str, str]]] = {}
    for row in counties:
        site_by_key.setdefault((row["province"], norm(row["name"])), []).append(row)
    if len(site_by_key) != len(counties):
        fail("نام تکراری در یک استان در data/counties.php.")

    province_order = {p["slug"]: i for i, p in enumerate(provinces)}
    county_rows: dict[str, dict] = {}
    aliases: list[dict[str, str]] = []
    used_slugs: set[str] = set()
    national_counts = empty_counts()
    national_ages: dict[int, int] = {}
    province_counts: dict[str, dict] = {}
    province_ages: dict[str, dict[int, int]] = {}
    province_codes_seen: dict[str, str] = {}

    for code in sorted(table1):
        t1 = table1[code]
        t5 = table5[code]
        province_code = code[:2]
        if province_code not in province_slug_by_code:
            fail(f"کد استان ناشناخته در کد شهرستان {code}.")
        province_slug = province_slug_by_code[province_code]
        census_name = t1["name"]
        if norm(census_name) != norm(t5["raw_name"]) and norm(census_name) != norm(census_county_name(t5["raw_name"])):
            fail(f"نام شهرستان {code} در جدول ۱ و ۵ یکی نیست: {census_name!r} / {t5['raw_name']!r}")

        site_name = SITE_ALIASES.get((province_slug, census_name), census_name)
        key = (province_slug, norm(site_name))
        matches = site_by_key.get(key, [])
        note = CENSUS_NOTES.get((province_slug, census_name), "")
        slug = ""
        unregistered = False
        if len(matches) == 1:
            slug = matches[0]["slug"]
            site_display = matches[0]["name"]
            if site_name != census_name:
                aliases.append({"census": census_name, "site": site_display, "slug": slug, "province": province_slug})
        elif len(matches) > 1:
            fail(f"نام «{site_name}» در استان {province_slug} بیش از یک شهرستان دارد.")
        else:
            slug = UNREGISTERED_SLUGS.get((province_slug, census_name), "")
            if not slug:
                fail(f"شهرستان سرشماری «{census_name}» ({province_slug}) در رجیستری سایت نیست و نامک جایگزین ندارد.")
            if slug in {c["slug"] for c in counties}:
                fail(f"نامک جایگزین {slug} با رجیستری سایت تداخل دارد.")
            site_display = census_name
            unregistered = True
        if slug in county_rows:
            fail(f"نامک تکراری در خروجی: {slug}")

        counts = empty_counts()
        add_counts(counts, t1, t5)
        ages = dict(t1["ages"])
        values = indicators_from(counts, ages)
        check_ranges(values, f"{census_name} ({code})")
        row = {"name": site_display, "province": province_slug, "code": code, "_census_name": census_name}
        row.update(values)
        if note:
            row["note"] = note
        covers = SPLIT_COVERS.get((province_slug, census_name))
        if covers:
            row["covers"] = list(covers)
        if unregistered:
            row["unregistered"] = True
        county_rows[slug] = row
        used_slugs.add(slug)

        add_counts(national_counts, t1, t5)
        merge_ages(national_ages, ages)
        province_counts.setdefault(province_slug, empty_counts())
        add_counts(province_counts[province_slug], t1, t5)
        province_ages.setdefault(province_slug, {})
        merge_ages(province_ages[province_slug], ages)
        province_codes_seen[province_slug] = province_code

    covered_by = {slug: owner for owner, row in county_rows.items() for slug in row.get("covers", [])}
    missing = []
    for c in counties:
        if c["slug"] in used_slugs:
            continue
        item = {"slug": c["slug"], "name": c["name"], "province": c["province"]}
        if c["slug"] in covered_by:
            item["covered_by"] = covered_by[c["slug"]]
        missing.append(item)

    province_rows: dict[str, dict] = {}
    for p in provinces:
        slug = p["slug"]
        if slug not in province_counts:
            fail(f"هیچ شهرستانی برای استان {slug} خوانده نشد.")
        values = indicators_from(province_counts[slug], province_ages[slug])
        check_ranges(values, f"استان {p['name']}")
        row = {"name": p["name"], "code": province_codes_seen[slug]}
        row.update(values)
        province_rows[slug] = row

    national = indicators_from(national_counts, national_ages)
    check_ranges(national, "کشور")

    # مرتب‌سازی خروجی: استان‌ها به ترتیب رجیستری سایت، شهرستان‌ها به ترتیب استان و کد.
    ordered_counties = dict(
        sorted(
            county_rows.items(),
            key=lambda kv: (province_order[kv[1]["province"]], kv[1]["code"]),
        )
    )

    data = {
        "schema": "sa-rankings/1",
        "meta": {
            "generated": "",
            "census_year": 1395,
            "census_label": CENSUS_LABEL,
            "source_title": SOURCE_TITLE,
            "source_org": SOURCE_ORG,
            "source_url": SOURCE_URL,
            "source_date": SOURCE_DATE,
            "retrieval": f"https://github.com/jalilian/iran2016census@{UPSTREAM_COMMIT} ({UPSTREAM_LICENSE})",
            "repository": "https://github.com/jalilian/iran2016census",
            "upstream_commit": UPSTREAM_COMMIT,
            "license": f"پروندهٔ داده: {UPSTREAM_LICENSE} (مخزن بالادستی)؛ دادهٔ پایه: {SOURCE_ORG}.",
            "counties": COUNTY_COUNT,
            "provinces": PROVINCE_COUNT,
            "population": NATIONAL_POPULATION,
            "notes": [
                "رتبه‌ها در میان ۴۲۹ شهرستان و ۳۱ استانِ سرشماری ۱۳۹۵ محاسبه می‌شوند؛ شهرستان‌هایی که پس از ۱۳۹۵ ایجاد شده‌اند در این فهرست نیستند.",
                "نرخ‌های فعالیت اقتصادی و سواد با جمعیت ۱۵ ساله و بیشتر (جدول ۵) محاسبه شده‌اند.",
                "مقدارهای مساوی رتبهٔ یکسان می‌گیرند.",
            ],
        },
        "groups": GROUPS,
        "tiles": TILE_INDICATORS,
        "indicators": {ind["key"]: {k: v for k, v in ind.items() if k != "key"} for ind in INDICATORS},
        "national": national,
        "provinces": province_rows,
        "counties": ordered_counties,
        "missing": missing,
        "aliases": aliases,
    }
    stats = {
        "counties": len(ordered_counties),
        "registered": len(used_slugs) - sum(1 for r in ordered_counties.values() if r.get("unregistered")),
        "unregistered": [s for s, r in ordered_counties.items() if r.get("unregistered")],
        "missing": len(missing),
        "aliases": len(aliases),
        "national": national,
    }
    return data, stats


# ---------------------------------------------------------------------------
# گاردهای راستی‌آزمایی
# ---------------------------------------------------------------------------

def validate(data: dict, source: Path) -> None:
    counties = data["counties"]
    provinces = data["provinces"]
    if len(counties) != COUNTY_COUNT or len(provinces) != PROVINCE_COUNT:
        fail("تعداد شهرستان/استان خروجی نادرست است.")
    if sum(r["population"] for r in counties.values()) != NATIONAL_POPULATION:
        fail("مجموع جمعیت شهرستان‌ها با رقم رسمی کشور یکی نیست.")
    if sum(r["population"] for r in provinces.values()) != NATIONAL_POPULATION:
        fail("مجموع جمعیت استان‌ها با رقم رسمی کشور یکی نیست.")
    if data["national"]["population"] != NATIONAL_POPULATION:
        fail("جمعیت ملی نادرست است.")

    # ۱) جمعیت استان‌ها با دادهٔ موجود سایت.
    region = parse_region_population(THEME / "data" / "region-facts.php")
    if len(region) != PROVINCE_COUNT:
        fail(f"data/region-facts.php باید {PROVINCE_COUNT} استان بدهد ({len(region)}).")
    for slug, row in provinces.items():
        if region.get(slug) != row["population"]:
            fail(f"جمعیت استان {slug} با region-facts.php یکی نیست: {row['population']} / {region.get(slug)}")

    # ۲) جمعیت شهرستان‌ها با CSV محلی سایت.
    with SITE_CSV.open(encoding="utf-8", newline="") as handle:
        site_csv = {(norm(r["province"]), norm(r["county"])): int(r["population"]) for r in csv.DictReader(handle)}
    if len(site_csv) != COUNTY_COUNT:
        fail(f"county-population-1395.csv باید {COUNTY_COUNT} ردیف داشته باشد ({len(site_csv)}).")
    for slug, row in counties.items():
        province_name = provinces[row["province"]]["name"]
        key = (norm(province_name), norm(census_name_for(row)))
        if site_csv.get(key) != row["population"]:
            fail(f"جمعیت {slug} با county-population-1395.csv یکی نیست: {row['population']} / {site_csv.get(key)}")

    # ۳) جمعیت شهرستان‌ها با CSV بالادستی (جمع گروه‌های سنی).
    upstream: dict[str, int] = {}
    with (source / "iran2016census.csv").open(encoding="utf-8", newline="") as handle:
        for r in csv.DictReader(handle):
            upstream[r["county_code"]] = upstream.get(r["county_code"], 0) + int(r["male"]) + int(r["female"])
    if len(upstream) != COUNTY_COUNT:
        fail("CSV بالادستی باید ۴۲۹ شهرستان داشته باشد.")
    for slug, row in counties.items():
        if upstream.get(row["code"]) != row["population"]:
            fail(f"جمعیت {slug} با CSV بالادستی یکی نیست.")

    # ۴) نمونه‌های ثابت (گارد پوسیدگی داده).
    spot = {
        "bileh-savar": 51_404,
        "tehran-city": 8_737_510,
        "delijan": 51_621,
        "mahallat": 55_342,
    }
    for slug, population in spot.items():
        if counties.get(slug, {}).get("population") != population:
            fail(f"گارد نمونه: جمعیت {slug} باید {population} باشد ({counties.get(slug, {}).get('population')}).")

    # ۵) شهرستان‌های پوشش‌داده‌شده واقعاً ردیف مستقل ندارند.
    listed_slugs = {m["slug"] for m in data["missing"]}
    for slug, row in counties.items():
        for covered in row.get("covers", []):
            if covered not in listed_slugs:
                fail(f"{slug}: شهرستان پوشش‌داده‌شدهٔ {covered} در فهرست missing نیست.")
    for item in data["missing"]:
        owner = item.get("covered_by")
        if owner and owner not in counties:
            fail(f"{item['slug']}: شهرستان پوشش‌دهندهٔ {owner} در داده نیست.")

    # ۶) پوشش رجیستری سایت.
    registry_slugs = {c["slug"] for c in parse_php_rows(THEME / "data" / "counties.php", ["slug", "name", "province"])}
    listed = {m["slug"] for m in data["missing"]}
    known = set(counties) - {s for s, r in counties.items() if r.get("unregistered")}
    if known | listed != registry_slugs or known & listed:
        fail("پوشش رجیستری سایت کامل نیست (missing/known).")


def census_name_for(row: dict) -> str:
    """نام شهرستان در CSV محلی سایت (نامِ سرشماری، نه نامِ کوتاه‌شدهٔ رجیستری)."""
    return row.get("_census_name", row["name"])


# ---------------------------------------------------------------------------
# نوشتن فایل PHP
# ---------------------------------------------------------------------------

def php_str(value: str) -> str:
    return "'" + str(value).replace("\\", "\\\\").replace("'", "\\'") + "'"


def php_scalar(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return f"{value:.1f}"
    if value is None:
        return "null"
    return php_str(str(value))


def php_list(values: list) -> str:
    return "array( " + ", ".join(php_scalar(v) for v in values) + " )"


def php_row(row: dict) -> str:
    parts = []
    for key, value in row.items():
        if key.startswith("_"):
            continue
        rendered = php_list(value) if isinstance(value, list) else php_scalar(value)
        parts.append(f"{php_str(key)} => {rendered}")
    return "array( " + ", ".join(parts) + " )"


def render_php(data: dict) -> str:
    meta = data["meta"]
    lines: list[str] = []
    lines.append("<?php")
    lines.append("/**")
    lines.append(" * مجموعه‌دادهٔ رتبه‌بندی ملی استان‌ها و شهرستان‌ها — سرشماری عمومی نفوس و مسکن ۱۳۹۵.")
    lines.append(" *")
    lines.append(" * تولیدشده با `tools/rankings/build_rankings.py` — دستی ویرایش نشود.")
    lines.append(f" * منبع: {meta['source_org']}، {meta['census_label']} (جدول ۱ و جدول ۵).")
    lines.append(f" * بازیابی: {meta['retrieval']}")
    lines.append(f" * پروانه: {meta['license']}")
    lines.append(" *")
    lines.append(" * `counties` با نامکِ `data/counties.php` کلیدگذاری شده است؛ `missing` شهرستان‌های سایت")
    lines.append(" * بدون ردیف سرشماری ۱۳۹۵ را فهرست می‌کند و شهرستان‌های سرشماریِ بدون صفحهٔ سایت")
    lines.append(" * پرچم `unregistered` دارند.")
    lines.append(" *")
    lines.append(" * @package Sarzaminaryan_Child")
    lines.append(" */")
    lines.append("")
    lines.append("if ( ! defined( 'ABSPATH' ) ) {")
    lines.append("\texit;")
    lines.append("}")
    lines.append("")
    lines.append("return array(")
    lines.append(f"\t'schema'     => {php_str(data['schema'])},")
    lines.append("\t'meta'       => array(")
    for key, value in meta.items():
        if key == "notes":
            lines.append(f"\t\t{php_str(key)} => {php_list(value)},")
        else:
            lines.append(f"\t\t{php_str(key)} => {php_scalar(value)},")
    lines.append("\t),")
    lines.append("\t'groups'     => array(")
    for key, value in data["groups"].items():
        lines.append(f"\t\t{php_str(key)} => {php_str(value)},")
    lines.append("\t),")
    lines.append(f"\t'tiles'      => {php_list(data['tiles'])},")
    lines.append("\t'indicators' => array(")
    for key, definition in data["indicators"].items():
        fields = []
        for field, value in definition.items():
            if field == "levels":
                continue
            fields.append(f"{php_str(field)} => {php_scalar(value)}")
        fields.append("'levels' => array( 'province', 'county' )")
        lines.append(f"\t\t{php_str(key)} => array( {', '.join(fields)} ),")
    lines.append("\t),")
    lines.append(f"\t'national'   => {php_row(data['national'])},")
    lines.append("\t'provinces'  => array(")
    for slug, row in data["provinces"].items():
        lines.append(f"\t\t{php_str(slug)} => {php_row(row)},")
    lines.append("\t),")
    lines.append("\t'counties'   => array(")
    for slug, row in data["counties"].items():
        lines.append(f"\t\t{php_str(slug)} => {php_row(row)},")
    lines.append("\t),")
    lines.append("\t'missing'    => array(")
    for row in data["missing"]:
        lines.append(f"\t\t{php_row(row)},")
    lines.append("\t),")
    lines.append("\t'aliases'    => array(")
    for row in data["aliases"]:
        lines.append(f"\t\t{php_row(row)},")
    lines.append("\t),")
    lines.append(");")
    lines.append("")
    return "\n".join(lines)


def strip_generated(text: str) -> str:
    """مقایسهٔ دو ساخت بدون حساسیت به تاریخ تولید."""
    return re.sub(r"'generated' => '[^']*',", "'generated' => '',", text)


def main() -> int:
    parser = argparse.ArgumentParser(description="ساخت data/rankings.php از سرشماری ۱۳۹۵")
    parser.add_argument("--source", type=Path, default=None, help="مسیر مخزن بالادستیِ استخراج‌شده")
    parser.add_argument("--check", action="store_true", help="فقط راستی‌آزمایی؛ فایل نوشته نمی‌شود")
    parser.add_argument("--generated", default=None, help="تاریخ تولید (پیش‌فرض: امروز)")
    args = parser.parse_args()

    try:
        source = ensure_source(args.source)
        data, stats = build(source)
        validate(data, source)
    except BuildError as error:
        sys.stderr.write(f"FAIL: {error}\n")
        return 1

    from datetime import date

    data["meta"]["generated"] = args.generated or date.today().isoformat()
    text = render_php(data)

    if args.check:
        if not OUT.is_file():
            sys.stderr.write("FAIL: data/rankings.php وجود ندارد.\n")
            return 1
        current = OUT.read_text(encoding="utf-8")
        if strip_generated(current) != strip_generated(text):
            sys.stderr.write("FAIL: data/rankings.php با ساخت تازه یکی نیست.\n")
            return 1
        print("OK: data/rankings.php با دادهٔ منبع یکی است.")
        return 0

    OUT.write_text(text, encoding="utf-8")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
    national = stats["national"]
    print(f"نوشته شد: {OUT.relative_to(ROOT)} ({len(text.encode('utf-8')):,} بایت، sha256:{digest})")
    print(f"شهرستان‌ها: {stats['counties']} (ثبت‌شده در سایت: {stats['registered']}، بدون صفحهٔ سایت: {stats['unregistered']})")
    print(f"شهرستان‌های سایت بدون ردیف سرشماری ۱۳۹۵: {stats['missing']} | نام‌های هم‌خانواده: {stats['aliases']}")
    print(
        "کشور: جمعیت {population:,} | بیکاری {unemployment_rate}٪ | مشارکت {participation_rate}٪ | "
        "باسوادی {literacy_rate}٪ | میانهٔ سن {median_age}".format(**national)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

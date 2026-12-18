"""Deterministic builder for v2 Phase 9: UNESCO 2026 global Top-10, Iran world honors,
seasonal travel demand (grade B), and the interactive destination finder index.

Every number in this module is traced to an official primary source verified in December 2026:
  - UNESCO World Heritage Centre (post-48th session, Busan, July 2026):
    https://whc.unesco.org/en/list/stat  &  https://whc.unesco.org/en/statesparties/ir
  - UNESCO Tehran Cluster Office country counts:
    https://www.unesco.org/en/fieldoffice/tehran?hub=66974
  - UNESCO Biodiversity Portal (MAB Biosphere Reserves & Global Geoparks):
    https://biodiversity.unesco.org/profile/country/IRN
  - UNESCO Creative Cities Network (UCCN, incl. Kashan Architecture Oct 2025):
    https://www.unesco.org/en/creative-cities
  - UN Tourism Best Tourism Villages (2023–2026 official releases, incl. Dec 10, 2026):
    https://www.untourism.int/news/un-tourism-announces-best-tourism-villages-2026
  - Seasonal demand (grade B): imported verbatim from ``tools/season-priority/score.py``
    and documented in ``docs/live-site/season-priority-1405.md``.
  - Native county coordinates & province climates: ``data/region-facts.php``,
    ``data/attractions.php``, ``assets/js/iran-counties-map.js``, and
    ``irangeo/data/out/evolution_meta.json``.

Outputs (UTF-8 LF, deterministic):
  - ``irangeo/raw/unesco_wh_dossiers_count_province.csv``
  - ``irangeo/raw/unesco_wh_standalone_count_province.csv``
  - ``irangeo/raw/unesco_biosphere_count_province.csv``
  - ``irangeo/raw/world_honors_total_province.csv``
  - ``irangeo/data/out/tourism_phase9.json``
  - ``wp-content/themes/sarzaminaryan-child/data/rankings-tourism.php``

Usage:
    python3 -m irangeo.scripts.build_phase9 [--check]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

from ..registry import PROVINCE_COUNT, GeoRegistry
from .build_phase8 import EXTRA_COUNTY_COORDS, TEHRAN_CENTER_COORDS
from .export_php import _php_escape, _php_scalar

REPO_ROOT = Path(__file__).resolve().parents[2]
IRANGEO_DIR = REPO_ROOT / "irangeo"
RAW_DIR = IRANGEO_DIR / "raw"
DATA_OUT_DIR = IRANGEO_DIR / "data" / "out"
THEME_DIR = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child"
THEME_DATA = THEME_DIR / "data"
REGION_FACTS_PHP = THEME_DATA / "region-facts.php"
ATTRACTIONS_PHP = THEME_DATA / "attractions.php"
COUNTY_SHAPES_JS = THEME_DIR / "assets" / "js" / "iran-counties-map.js"
EVOLUTION_META_JSON = DATA_OUT_DIR / "evolution_meta.json"
SEASON_SCORE_PY = REPO_ROOT / "tools" / "season-priority" / "score.py"

TOURISM_JSON_OUT = DATA_OUT_DIR / "tourism_phase9.json"
TOURISM_PHP_OUT = THEME_DATA / "rankings-tourism.php"

EARTH_RADIUS_KM = 6371.0088

# ---------------------------------------------------------------------------
# 1. Global UNESCO World Heritage 2026 (post-48th session, Busan, July 2026)
#    Transboundary properties are counted once per participating State Party,
#    matching whc.unesco.org/en/list/stat country attribution.
# ---------------------------------------------------------------------------
GLOBAL_UNESCO_STATS: dict[str, Any] = {
    "session": "48th WHC (Busan, July 2026)",
    "session_fa": "اجلاس چهل‌وهشتم کمیتهٔ میراث جهانی (بوسان، تیر–مرداد ۱۴۰۵ / ژوئیهٔ ۲۰۲۶)",
    "checked_date": "2026-12-18",
    "total_properties": 1273,
    "cultural": 991,
    "natural": 240,
    "mixed": 42,
    "states_parties_with_sites": 173,
    "states_parties_total": 196,
    "transboundary": 51,
    "in_danger": 58,
    "iran_rank_global": 10,
    "iran_rank_middle_east": 1,
    "iran_tentative": 57,
    "source_url": "https://whc.unesco.org/en/list/stat",
}

UNESCO_TOP10_2026: tuple[dict[str, Any], ...] = (
    {
        "rank": 1,
        "iso2": "IT",
        "name_fa": "ایتالیا",
        "name_en": "Italy",
        "c": 56,
        "n": 6,
        "m": 0,
        "total": 62,
    },
    {
        "rank": 2,
        "iso2": "CN",
        "name_fa": "چین",
        "name_en": "China",
        "c": 42,
        "n": 15,
        "m": 4,
        "total": 61,
    },
    {
        "rank": 3,
        "iso2": "FR",
        "name_fa": "فرانسه",
        "name_en": "France",
        "c": 47,
        "n": 7,
        "m": 2,
        "total": 56,
    },
    {
        "rank": 4,
        "iso2": "DE",
        "name_fa": "آلمان",
        "name_en": "Germany",
        "c": 52,
        "n": 3,
        "m": 0,
        "total": 55,
    },
    {
        "rank": 5,
        "iso2": "ES",
        "name_fa": "اسپانیا",
        "name_en": "Spain",
        "c": 44,
        "n": 4,
        "m": 2,
        "total": 50,
    },
    {
        "rank": 6,
        "iso2": "IN",
        "name_fa": "هند",
        "name_en": "India",
        "c": 37,
        "n": 7,
        "m": 1,
        "total": 45,
    },
    {
        "rank": 7,
        "iso2": "MX",
        "name_fa": "مکزیک",
        "name_en": "Mexico",
        "c": 28,
        "n": 6,
        "m": 2,
        "total": 36,
    },
    {
        "rank": 8,
        "iso2": "GB",
        "name_fa": "بریتانیا",
        "name_en": "United Kingdom",
        "c": 29,
        "n": 5,
        "m": 1,
        "total": 35,
    },
    {
        "rank": 9,
        "iso2": "RU",
        "name_fa": "روسیه",
        "name_en": "Russia",
        "c": 22,
        "n": 11,
        "m": 0,
        "total": 33,
    },
    {
        "rank": 10,
        "iso2": "IR",
        "name_fa": "ایران",
        "name_en": "Iran",
        "c": 28,
        "n": 2,
        "m": 0,
        "total": 30,
        "is_iran": True,
    },
)

# Nearest peers immediately below rank 10 (total verified post-July 2026).
UNESCO_RUNNERS_UP_2026: tuple[dict[str, Any], ...] = (
    {"rank": 11, "iso2": "JP", "name_fa": "ژاپن", "name_en": "Japan", "total": 27},
    {"rank": 11, "iso2": "US", "name_fa": "ایالات متحده", "name_en": "United States", "total": 27},
    {"rank": 13, "iso2": "BR", "name_fa": "برزیل", "name_en": "Brazil", "total": 26},
)

# Iran vs all 7 land neighbors + Saudi Arabia (regional benchmark).
UNESCO_NEIGHBORS_2026: tuple[dict[str, Any], ...] = (
    {
        "iso2": "IR",
        "name_fa": "ایران",
        "relation_fa": "ایران",
        "c": 28,
        "n": 2,
        "m": 0,
        "total": 30,
        "is_iran": True,
        "land_neighbor": False,
    },
    {
        "iso2": "TR",
        "name_fa": "ترکیه",
        "relation_fa": "همسایهٔ زمینی",
        "c": 20,
        "n": 0,
        "m": 2,
        "total": 22,
        "land_neighbor": True,
    },
    {
        "iso2": "SA",
        "name_fa": "عربستان سعودی",
        "relation_fa": "مقایسهٔ منطقه‌ای",
        "c": 7,
        "n": 1,
        "m": 0,
        "total": 8,
        "land_neighbor": False,
    },
    {
        "iso2": "IQ",
        "name_fa": "عراق",
        "relation_fa": "همسایهٔ زمینی",
        "c": 5,
        "n": 0,
        "m": 1,
        "total": 6,
        "land_neighbor": True,
    },
    {
        "iso2": "PK",
        "name_fa": "پاکستان",
        "relation_fa": "همسایهٔ زمینی",
        "c": 6,
        "n": 0,
        "m": 0,
        "total": 6,
        "land_neighbor": True,
    },
    {
        "iso2": "AZ",
        "name_fa": "جمهوری آذربایجان",
        "relation_fa": "همسایهٔ زمینی",
        "c": 4,
        "n": 1,
        "m": 0,
        "total": 5,
        "land_neighbor": True,
    },
    {
        "iso2": "TM",
        "name_fa": "ترکمنستان",
        "relation_fa": "همسایهٔ زمینی",
        "c": 4,
        "n": 1,
        "m": 0,
        "total": 5,
        "land_neighbor": True,
    },
    {
        "iso2": "AM",
        "name_fa": "ارمنستان",
        "relation_fa": "همسایهٔ زمینی",
        "c": 3,
        "n": 0,
        "m": 0,
        "total": 3,
        "land_neighbor": True,
    },
    {
        "iso2": "AF",
        "name_fa": "افغانستان",
        "relation_fa": "همسایهٔ زمینی",
        "c": 2,
        "n": 0,
        "m": 0,
        "total": 2,
        "land_neighbor": True,
    },
)

# ---------------------------------------------------------------------------
# 2. Iran's 30 UNESCO World Heritage Dossiers (1979–2026)
#    28 cultural + 2 natural; 22 single-province + 8 multi-province serial.
# ---------------------------------------------------------------------------
# Component-level province counts for the 3 iconic serial cultural properties:
CARAVANSERAI_1668_BY_PROVINCE: dict[str, int] = {
    "isfahan": 8,
    "razavi-khorasan": 7,
    "semnan": 6,
    "yazd": 6,
    "east-azerbaijan": 3,
    "kerman": 3,
    "south-khorasan": 2,
    "hamadan": 2,
    "west-azerbaijan": 2,
    "alborz": 1,
    "ardabil": 1,
    "bushehr": 1,
    "fars": 1,
    "gilan": 1,
    "hormozgan": 1,
    "kermanshah": 1,
    "khuzestan": 1,
    "kohgiluyeh-boyer-ahmad": 1,
    "lorestan": 1,
    "markazi": 1,
    "north-khorasan": 1,
    "qazvin": 1,
    "qom": 1,
    "tehran": 1,
}

GARDEN_1372_BY_PROVINCE: dict[str, int] = {
    "fars": 2,  # Eram (Shiraz), Pasargadae
    "isfahan": 2,  # Chehel Sotoun (Isfahan), Fin (Kashan)
    "yazd": 2,  # Dolat Abad (Yazd), Pahlavanpour (Mehriz)
    "kerman": 1,  # Shazdeh (Mahan)
    "mazandaran": 1,  # Abbas Abad (Behshahr)
    "south-khorasan": 1,  # Akbariyeh (Birjand)
}

QANAT_1506_BY_PROVINCE: dict[str, int] = {
    "isfahan": 3,  # Vazvan, Mozdabad, Moon (Ardestan)
    "kerman": 3,  # Gohar-riz (Jupar), Qasemabad & Akbarabad (Bam)
    "yazd": 2,  # Zarch, Hasanabad-e Moshir
    "markazi": 1,  # Ebrahimabad (Arak)
    "razavi-khorasan": 1,  # Qasabeh (Gonabad)
    "south-khorasan": 1,  # Baladeh (Ferdows)
}

IRAN_WH_DOSSIERS: tuple[dict[str, Any], ...] = (
    {
        "id": "113",
        "year": 1979,
        "cat": "C",
        "name_fa": "چغازنبیل",
        "provinces": ["khuzestan"],
        "counties": ["shush"],
        "parts": 1,
    },
    {
        "id": "114",
        "year": 1979,
        "cat": "C",
        "name_fa": "تخت جمشید",
        "provinces": ["fars"],
        "counties": ["marvdasht"],
        "parts": 1,
    },
    {
        "id": "115",
        "year": 1979,
        "cat": "C",
        "name_fa": "میدان امام (نقش جهان) اصفهان",
        "provinces": ["isfahan"],
        "counties": ["isfahan-city"],
        "parts": 1,
    },
    {
        "id": "1077",
        "year": 2003,
        "cat": "C",
        "name_fa": "تخت سلیمان",
        "provinces": ["west-azerbaijan"],
        "counties": ["takab"],
        "parts": 1,
    },
    {
        "id": "1106",
        "year": 2004,
        "cat": "C",
        "name_fa": "پاسارگاد",
        "provinces": ["fars"],
        "counties": ["pasargad"],
        "parts": 1,
    },
    {
        "id": "1208",
        "year": 2004,
        "cat": "C",
        "name_fa": "بم و منظر فرهنگی آن",
        "provinces": ["kerman"],
        "counties": ["bam"],
        "parts": 1,
    },
    {
        "id": "1188",
        "year": 2005,
        "cat": "C",
        "name_fa": "سلطانیه",
        "provinces": ["zanjan"],
        "counties": ["soltaniyeh"],
        "parts": 1,
    },
    {
        "id": "1222",
        "year": 2006,
        "cat": "C",
        "name_fa": "بیستون",
        "provinces": ["kermanshah"],
        "counties": ["harsin"],
        "parts": 1,
    },
    {
        "id": "1262",
        "year": 2008,
        "cat": "C",
        "name_fa": "مجموعه آثار رهبانی ارامنهٔ ایران",
        "provinces": ["west-azerbaijan", "east-azerbaijan"],
        "counties": ["chaldoran", "maku", "jolfa"],
        "parts": 8,
        "serial": True,
    },
    {
        "id": "1315",
        "year": 2009,
        "cat": "C",
        "name_fa": "سازه‌های آبی تاریخی شوشتر",
        "provinces": ["khuzestan"],
        "counties": ["shushtar"],
        "parts": 13,
        "serial": True,
    },
    {
        "id": "1345",
        "year": 2010,
        "cat": "C",
        "name_fa": "آرامگاه و خانقاه شیخ صفی‌الدین اردبیلی",
        "provinces": ["ardabil"],
        "counties": ["ardabil-city"],
        "parts": 1,
    },
    {
        "id": "1346",
        "year": 2010,
        "cat": "C",
        "name_fa": "مجموعهٔ بازار تاریخی تبریز",
        "provinces": ["east-azerbaijan"],
        "counties": ["tabriz"],
        "parts": 1,
    },
    {
        "id": "1372",
        "year": 2011,
        "cat": "C",
        "name_fa": "باغ ایرانی (۹ باغ)",
        "provinces": sorted(GARDEN_1372_BY_PROVINCE),
        "counties": [
            "shiraz",
            "pasargad",
            "isfahan-city",
            "kashan",
            "yazd",
            "mehriz",
            "kerman",
            "behshahr",
            "birjand",
        ],
        "parts": 9,
        "serial": True,
    },
    {
        "id": "1397",
        "year": 2012,
        "cat": "C",
        "name_fa": "مسجد جامع اصفهان",
        "provinces": ["isfahan"],
        "counties": ["isfahan-city"],
        "parts": 1,
    },
    {
        "id": "1398",
        "year": 2012,
        "cat": "C",
        "name_fa": "گنبد قابوس",
        "provinces": ["golestan"],
        "counties": ["gonbad-e-kavus"],
        "parts": 1,
    },
    {
        "id": "1422",
        "year": 2013,
        "cat": "C",
        "name_fa": "کاخ گلستان",
        "provinces": ["tehran"],
        "counties": ["tehran-city"],
        "parts": 1,
    },
    {
        "id": "1456",
        "year": 2014,
        "cat": "C",
        "name_fa": "شهر سوخته",
        "provinces": ["sistan-baluchestan"],
        "counties": ["nimruz"],
        "parts": 1,
    },
    {
        "id": "1423",
        "year": 2015,
        "cat": "C",
        "name_fa": "منظر فرهنگی میمند",
        "provinces": ["kerman"],
        "counties": ["shahr-e-babak"],
        "parts": 1,
    },
    {
        "id": "1455",
        "year": 2015,
        "cat": "C",
        "name_fa": "شوش",
        "provinces": ["khuzestan"],
        "counties": ["shush"],
        "parts": 1,
    },
    {
        "id": "1505",
        "year": 2016,
        "cat": "N",
        "name_fa": "بیابان لوت",
        "provinces": ["kerman", "sistan-baluchestan", "south-khorasan"],
        "counties": ["kerman", "fahraj", "nehbandan", "zahedan"],
        "parts": 1,
    },
    {
        "id": "1506",
        "year": 2016,
        "cat": "C",
        "name_fa": "قنات ایرانی (۱۱ قنات)",
        "provinces": sorted(QANAT_1506_BY_PROVINCE),
        "counties": [
            "gonabad",
            "ferdows",
            "zarach",
            "mehriz",
            "arak",
            "ardestan",
            "kerman",
            "bam",
            "meymeh-vazvan",
        ],
        "parts": 11,
        "serial": True,
    },
    {
        "id": "1544",
        "year": 2017,
        "cat": "C",
        "name_fa": "شهر تاریخی یزد",
        "provinces": ["yazd"],
        "counties": ["yazd"],
        "parts": 1,
    },
    {
        "id": "1568",
        "year": 2018,
        "cat": "C",
        "name_fa": "چشم‌انداز باستان‌شناختی ساسانی منطقهٔ فارس",
        "provinces": ["fars"],
        "counties": ["firuzabad", "kazerun", "sarvestan"],
        "parts": 8,
        "serial": True,
    },
    {
        "id": "1584bis",
        "year": 2019,
        "cat": "N",
        "name_fa": "جنگل‌های هیرکانی (۱۵ قطعه در ایران)",
        "provinces": ["gilan", "mazandaran", "golestan"],
        "counties": ["talesh", "rudbar", "nowshahr", "sari", "gorgan", "galikash"],
        "parts": 15,
        "serial": True,
        "transboundary": "جمهوری آذربایجان (گسترش ۲۰۲۳؛ ۲ قطعه)",
    },
    {
        "id": "1585",
        "year": 2021,
        "cat": "C",
        "name_fa": "راه‌آهن سراسری ایران (۱۳۹۴ کم)",
        "provinces": [
            "golestan",
            "mazandaran",
            "semnan",
            "tehran",
            "qom",
            "markazi",
            "lorestan",
            "khuzestan",
        ],
        "counties": [
            "torkaman",
            "savadkuh",
            "sari",
            "garmsar",
            "tehran-city",
            "qom-city",
            "arak",
            "dorud",
            "andimeshk",
            "ahvaz-city",
        ],
        "parts": 1,
    },
    {
        "id": "1647",
        "year": 2021,
        "cat": "C",
        "name_fa": "منظر فرهنگی هورامان / اورامانات",
        "provinces": ["kurdistan", "kermanshah"],
        "counties": ["sarvabad", "marivan", "paveh"],
        "parts": 2,
        "serial": True,
    },
    {
        "id": "1668",
        "year": 2023,
        "cat": "C",
        "name_fa": "کاروانسراهای ایرانی (۵۴ کاروانسرا)",
        "provinces": sorted(CARAVANSERAI_1668_BY_PROVINCE),
        "counties": [
            "qazvin-city",
            "kermanshah",
            "aran-bidgol",
            "sarakhs",
            "damghan",
            "shahrud",
            "yazd",
            "meybod",
            "ardakan",
            "kerman",
            "siahkal",
            "jolfa",
        ],
        "parts": 54,
        "serial": True,
    },
    {
        "id": "1716",
        "year": 2024,
        "cat": "C",
        "name_fa": "هگمتانه",
        "provinces": ["hamadan"],
        "counties": ["hamedan"],
        "parts": 1,
    },
    {
        "id": "1744",
        "year": 2025,
        "cat": "C",
        "name_fa": "محوطه‌های پیش‌ازتاریخ درهٔ خرم‌آباد (۶ اثر)",
        "provinces": ["lorestan"],
        "counties": ["khorramabad"],
        "parts": 6,
        "serial": True,
    },
    {
        "id": "1770",
        "year": 2026,
        "cat": "C",
        "name_fa": "قلعه الموت و استحکامات وابسته (۷ اثر)",
        "provinces": ["qazvin"],
        "counties": ["qazvin-city"],
        "parts": 7,
        "serial": True,
    },
)

# ---------------------------------------------------------------------------
# 3. Other UNESCO & UN Tourism official networks in Iran (Dec 2026)
# ---------------------------------------------------------------------------
IRAN_GEOPARKS: tuple[dict[str, Any], ...] = (
    {
        "name_fa": "ژئوپارک جهانی جزیرهٔ قشم",
        "province": "hormozgan",
        "county": "qeshm",
        "year": 2017,
    },
    {
        "name_fa": "ژئوپارک جهانی ارس",
        "province": "east-azerbaijan",
        "county": "jolfa",
        "year": 2023,
    },
    {"name_fa": "ژئوپارک جهانی طبس", "province": "south-khorasan", "county": "tabas", "year": 2023},
)

IRAN_CREATIVE_CITIES: tuple[dict[str, Any], ...] = (
    {
        "name_fa": "اصفهان",
        "province": "isfahan",
        "county": "isfahan-city",
        "field_fa": "صنایع دستی و هنرهای مردمی",
        "year": 2015,
    },
    {
        "name_fa": "رشت",
        "province": "gilan",
        "county": "rasht",
        "field_fa": "خوراک و آشپزی",
        "year": 2015,
    },
    {
        "name_fa": "بندرعباس",
        "province": "hormozgan",
        "county": "bandar-e-abbas",
        "field_fa": "صنایع دستی و هنرهای مردمی",
        "year": 2019,
    },
    {
        "name_fa": "سنندج",
        "province": "kurdistan",
        "county": "sanandaj",
        "field_fa": "موسیقی",
        "year": 2019,
    },
    {
        "name_fa": "کرمانشاه",
        "province": "kermanshah",
        "county": "kermanshah",
        "field_fa": "خوراک و آشپزی",
        "year": 2021,
    },
    {
        "name_fa": "کاشان",
        "province": "isfahan",
        "county": "kashan",
        "field_fa": "معماری",
        "year": 2025,
    },
)

# UN Tourism Best Tourism Villages (2023–2026; official release Dec 10, 2026):
# 6 full recognized winners + 1 Upgrade Programme member (Moeil, 2026) = 7 in network.
IRAN_BTV_VILLAGES: tuple[dict[str, Any], ...] = (
    {
        "name_fa": "کندوان",
        "province": "east-azerbaijan",
        "county": "osku",
        "year": 2023,
        "tier": "recognized",
        "tier_fa": "نشان رسمی",
    },
    {
        "name_fa": "اصفهک",
        "province": "south-khorasan",
        "county": "tabas",
        "year": 2024,
        "tier": "recognized",
        "tier_fa": "نشان رسمی",
    },
    {
        "name_fa": "کندلوس",
        "province": "mazandaran",
        "county": "nowshahr",
        "year": 2025,
        "tier": "recognized",
        "tier_fa": "نشان رسمی",
    },
    {
        "name_fa": "شفیع‌آباد",
        "province": "kerman",
        "county": "kerman",
        "year": 2025,
        "tier": "recognized",
        "tier_fa": "نشان رسمی",
    },
    {
        "name_fa": "سهیلی",
        "province": "hormozgan",
        "county": "qeshm",
        "year": 2025,
        "tier": "recognized",
        "tier_fa": "نشان رسمی",
    },
    {
        "name_fa": "قلعه‌بالا",
        "province": "semnan",
        "county": "shahrud",
        "year": 2026,
        "tier": "recognized",
        "tier_fa": "نشان رسمی",
    },
    {
        "name_fa": "موئیل",
        "province": "ardabil",
        "county": "meshgin-shahr",
        "year": 2026,
        "tier": "upgrade",
        "tier_fa": "برنامهٔ ارتقا",
    },
)

# 14 UNESCO Biosphere Reserves (MAB) — biodiversity.unesco.org/profile/country/IRN
# Assigned to primary province for additive-free provincial table; shared edges noted.
IRAN_BIOSPHERE_RESERVES: tuple[dict[str, Any], ...] = (
    {"name_fa": "ارسباران", "province": "east-azerbaijan", "year": 1976},
    {"name_fa": "ارژن و پریشان", "province": "fars", "year": 1976},
    {"name_fa": "گنو", "province": "hormozgan", "year": 1976},
    {
        "name_fa": "گلستان",
        "province": "golestan",
        "year": 1976,
        "shared_note": "بخش شرقی در خراسان شمالی",
    },
    {"name_fa": "حرا", "province": "hormozgan", "year": 1976},
    {"name_fa": "کویر", "province": "semnan", "year": 1976, "shared_note": "بخش‌هایی در تهران و قم"},
    {
        "name_fa": "دریاچهٔ ارومیه",
        "province": "west-azerbaijan",
        "year": 1976,
        "shared_note": "مشترک با آذربایجان شرقی",
    },
    {
        "name_fa": "میان‌کاله",
        "province": "mazandaran",
        "year": 1976,
        "shared_note": "گوشهٔ شرقی در گلستان",
    },
    {"name_fa": "توران", "province": "semnan", "year": 1976},
    {"name_fa": "دنا", "province": "kohgiluyeh-boyer-ahmad", "year": 2010},
    {"name_fa": "تنگ صیاد و سبزکوه", "province": "chaharmahal-bakhtiari", "year": 2015},
    {"name_fa": "هامون", "province": "sistan-baluchestan", "year": 2016},
    {"name_fa": "کپه‌داغ", "province": "north-khorasan", "year": 2018},
    {"name_fa": "دالانکوه و قمیشلو", "province": "isfahan", "year": 2026},
)

# ---------------------------------------------------------------------------
# 4. SCI National Domestic Tourism Survey — top-10 overnight provinces
#    Source: docs/live-site/season-priority-1405.md (sources #8 & #9).
# ---------------------------------------------------------------------------
SCI_OVERNIGHT_SUMMER_1404: tuple[str, ...] = (
    "razavi-khorasan",
    "mazandaran",
    "tehran",
    "fars",
    "gilan",
    "isfahan",
    "hamadan",
    "kermanshah",
    "ardabil",
    "kurdistan",
)

SCI_OVERNIGHT_SPRING_1403: tuple[str, ...] = (
    "razavi-khorasan",
    "mazandaran",
    "tehran",
    "fars",
    "gilan",
    "isfahan",
    "khuzestan",
    "hormozgan",
    "markazi",
    "hamadan",
)

# Exact slug overrides for the 3 score.py labels that differ from masters.json name_fa.
SCORE_PY_SLUG_MAP: dict[str, str] = {
    "بندر انزلی": "bandar-e-anzali",
    "ساوجبلاغ (هشتگرد)": "savojablogh",
    "بندر لنگه (کیش)": "bandar-lengeh",
}

# Climate group mapping from data/region-facts.php strings → 6 clean finder codes.
CLIMATE_MAP: dict[str, str] = {
    "معتدل خزری": "caspian",
    "سرد کوهستانی": "cold_mountain",
    "معتدل کوهستانی": "mild_mountain",
    "نیمه‌خشک": "semiarid",
    "گرم و نیمه‌خشک": "semiarid",
    "خشک": "arid",
    "خشک کویری": "arid",
    "گرم و خشک": "arid",
    "گرم و شرجی": "humid_south",
}

# Default climate-implied comfortable seasons (used only when county is not in score.py's 38).
CLIMATE_DEFAULT_SEASONS: dict[str, tuple[str, ...]] = {
    "caspian": ("spring", "summer", "autumn"),
    "cold_mountain": ("spring", "summer"),
    "mild_mountain": ("spring", "summer", "autumn"),
    "semiarid": ("spring", "autumn"),
    "arid": ("spring", "autumn", "winter"),
    "humid_south": ("autumn", "winter"),
}


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return EARTH_RADIUS_KM * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _load_province_climates() -> dict[str, tuple[str, str]]:
    """Return ``province_slug -> (climate_code, raw_label_fa)`` from data/region-facts.php."""
    text = REGION_FACTS_PHP.read_text(encoding="utf-8")
    out: dict[str, tuple[str, str]] = {}
    for m in re.finditer(r"'([a-z0-9-]+)'\s*=>\s*array\([^)]*'climate'\s*=>\s*'([^']+)'", text):
        slug, label = m.group(1), m.group(2)
        if label in CLIMATE_MAP:
            out[slug] = (CLIMATE_MAP[label], label)
    return out


def _load_county_coords() -> dict[str, tuple[float, float]]:
    text = COUNTY_SHAPES_JS.read_text(encoding="utf-8")
    coords: dict[str, tuple[float, float]] = {}
    for m in re.finditer(
        r'"([a-z0-9-]+)"\s*:\s*\{[^{}]*"lat"\s*:\s*(-?\d+(?:\.\d+)?)[^{}]*"lng"\s*:\s*(-?\d+(?:\.\d+)?)',
        text,
    ):
        coords[m.group(1)] = (float(m.group(2)), float(m.group(3)))
    coords.update(EXTRA_COUNTY_COORDS)
    coords["tehran-city"] = TEHRAN_CENTER_COORDS
    return coords


def _load_attraction_counts(reg: GeoRegistry) -> dict[str, int]:
    """Count attractions in data/attractions.php per (province_slug, county_name_fa)."""
    text = ATTRACTIONS_PHP.read_text(encoding="utf-8")
    by_pair: dict[tuple[str, str], str] = {}
    for c in reg.counties:
        by_pair[(c.province_slug, c.name_fa)] = c.slug
    counts: dict[str, int] = {}
    for m in re.finditer(r"'province'\s*=>\s*'([a-z0-9-]+)'[^)]*'county'\s*=>\s*'([^']+)'", text):
        prov, cname = m.group(1), m.group(2).strip()
        cslug = by_pair.get((prov, cname))
        if cslug:
            counts[cslug] = counts.get(cslug, 0) + 1
    return counts


def _load_season_scores(reg: GeoRegistry) -> list[dict[str, Any]]:
    spec = importlib.util.spec_from_file_location("sa_season_score", SEASON_SCORE_PY)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {SEASON_SCORE_PY}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rows = mod.score()

    by_fa: dict[str, Any] = {}
    by_slug = {c.slug: c for c in reg.counties}
    for c in reg.counties:
        by_fa.setdefault(c.name_fa, []).append(c)

    enriched: list[dict[str, Any]] = []
    for row in rows:
        label = row["city"]
        if label in SCORE_PY_SLUG_MAP:
            county = by_slug[SCORE_PY_SLUG_MAP[label]]
        else:
            hits = by_fa.get(label, [])
            if len(hits) != 1:
                raise RuntimeError(f"Cannot uniquely map score.py county {label!r}: {hits}")
            county = hits[0]
        enriched.append(
            {
                "slug": county.slug,
                "geo_id": county.geo_id,
                "name_fa": label,
                "county_fa": county.name_fa,
                "province": county.province_slug,
                "demand": row["demand"],
                "trends": row["trends"],
                "ready": row["ready"],
                "trend": row["trend"],
                "total": row["total"],
                "peak": row["peak"],
                "present": row["present"],
            }
        )
    return enriched


def _assert_invariants(reg: GeoRegistry, season_rows: list[dict[str, Any]]) -> None:
    prov_slugs = {p.slug for p in reg.provinces}
    if len(prov_slugs) != PROVINCE_COUNT:
        raise RuntimeError(f"Expected {PROVINCE_COUNT} provinces, got {len(prov_slugs)}")

    for tbl_name, tbl in (("top10", UNESCO_TOP10_2026), ("neighbors", UNESCO_NEIGHBORS_2026)):
        prev = 10**9
        for item in tbl:
            if item["c"] + item["n"] + item["m"] != item["total"]:
                raise RuntimeError(f"{tbl_name} sum mismatch: {item}")
            if item["total"] > prev:
                raise RuntimeError(f"{tbl_name} not sorted desc at {item}")
            prev = item["total"]

    gs = GLOBAL_UNESCO_STATS
    if gs["cultural"] + gs["natural"] + gs["mixed"] != gs["total_properties"]:
        raise RuntimeError("Global UNESCO C+N+M != total")

    if len(IRAN_WH_DOSSIERS) != 30:
        raise RuntimeError(f"Expected 30 WH dossiers, got {len(IRAN_WH_DOSSIERS)}")
    if sum(1 for d in IRAN_WH_DOSSIERS if d["cat"] == "C") != 28:
        raise RuntimeError("Expected 28 cultural WH dossiers")
    if sum(1 for d in IRAN_WH_DOSSIERS if d["cat"] == "N") != 2:
        raise RuntimeError("Expected 2 natural WH dossiers")
    if sum(1 for d in IRAN_WH_DOSSIERS if len(d["provinces"]) == 1) != 22:
        raise RuntimeError("Expected 22 single-province WH dossiers")
    if len({d["id"] for d in IRAN_WH_DOSSIERS}) != 30:
        raise RuntimeError("Duplicate WH dossier ID")
    valid_counties = {c.slug for c in reg.counties}
    for d in IRAN_WH_DOSSIERS:
        for ps in d["provinces"]:
            if ps not in prov_slugs:
                raise RuntimeError(f"Unknown province {ps!r} in WH {d['id']}")
        for cs in d.get("counties", []):
            if cs not in valid_counties:
                raise RuntimeError(f"Unknown county {cs!r} in WH {d['id']}")
    for gp in IRAN_GEOPARKS:
        if gp["county"] not in valid_counties:
            raise RuntimeError(f"Unknown county {gp['county']!r} in geopark")
    for cc in IRAN_CREATIVE_CITIES:
        if cc["county"] not in valid_counties:
            raise RuntimeError(f"Unknown county {cc['county']!r} in creative city")
    for bv in IRAN_BTV_VILLAGES:
        if bv["county"] not in valid_counties:
            raise RuntimeError(f"Unknown county {bv['county']!r} in BTV village")

    if (
        sum(CARAVANSERAI_1668_BY_PROVINCE.values()) != 54
        or len(CARAVANSERAI_1668_BY_PROVINCE) != 24
    ):
        raise RuntimeError("Caravanserai 1668 must sum to 54 across 24 provinces")
    if sum(GARDEN_1372_BY_PROVINCE.values()) != 9 or len(GARDEN_1372_BY_PROVINCE) != 6:
        raise RuntimeError("Persian Garden 1372 must sum to 9 across 6 provinces")
    if sum(QANAT_1506_BY_PROVINCE.values()) != 11 or len(QANAT_1506_BY_PROVINCE) != 6:
        raise RuntimeError("Persian Qanat 1506 must sum to 11 across 6 provinces")

    if len(IRAN_GEOPARKS) != 3:
        raise RuntimeError("Expected 3 Global Geoparks")
    if len(IRAN_CREATIVE_CITIES) != 6:
        raise RuntimeError("Expected 6 Creative Cities")
    if sum(1 for v in IRAN_BTV_VILLAGES if v["tier"] == "recognized") != 6:
        raise RuntimeError("Expected 6 recognized BTV villages")
    if sum(1 for v in IRAN_BTV_VILLAGES if v["tier"] == "upgrade") != 1:
        raise RuntimeError("Expected 1 Upgrade Programme BTV village")
    if len(IRAN_BIOSPHERE_RESERVES) != 14:
        raise RuntimeError("Expected 14 Biosphere Reserves")
    if len(season_rows) != 38:
        raise RuntimeError(f"Expected 38 season-priority counties, got {len(season_rows)}")
    for ps in (*SCI_OVERNIGHT_SUMMER_1404, *SCI_OVERNIGHT_SPRING_1403):
        if ps not in prov_slugs:
            raise RuntimeError(f"Unknown SCI overnight province: {ps}")


def _to_php(value: Any, indent: int = 0) -> str:
    if value is None or isinstance(value, bool | int | float | str):
        return _php_scalar(value)
    pad = "\t" * indent
    inner = "\t" * (indent + 1)
    if isinstance(value, list | tuple):
        if not value:
            return "array()"
        if all(v is None or isinstance(v, bool | int | float | str) for v in value):
            return "array( " + ", ".join(_php_scalar(v) for v in value) + " )"
        lines = [f"{inner}{_to_php(v, indent + 1)}," for v in value]
        return "array(\n" + "\n".join(lines) + f"\n{pad})"
    if isinstance(value, dict):
        if not value:
            return "array()"
        if indent >= 2 and all(
            v is None or isinstance(v, bool | int | float | str) for v in value.values()
        ):
            parts = [f"'{_php_escape(str(k))}' => {_php_scalar(v)}" for k, v in value.items()]
            return "array( " + ", ".join(parts) + " )"
        lines = [
            f"{inner}'{_php_escape(str(k))}' => {_to_php(v, indent + 1)}," for k, v in value.items()
        ]
        return "array(\n" + "\n".join(lines) + f"\n{pad})"
    raise TypeError(f"Unsupported PHP type: {type(value)!r}")


def build_all() -> tuple[dict[str, str], dict[str, Any], str]:
    reg = GeoRegistry.load()
    season_rows = _load_season_scores(reg)
    _assert_invariants(reg, season_rows)

    prov_by_slug = {p.slug: p for p in reg.provinces}
    climates = _load_province_climates()
    coords = _load_county_coords()
    attr_counts = _load_attraction_counts(reg)

    # Load peer bands if evolution_meta.json exists (fallback to simple pop thresholds).
    peer_by_county: dict[str, str] = {}
    if EVOLUTION_META_JSON.is_file():
        evo = json.loads(EVOLUTION_META_JSON.read_text(encoding="utf-8"))
        for band_key, slugs in evo.get("peer_groups", {}).get("by_county", {}).items():
            if isinstance(slugs, list):
                for s in slugs:
                    peer_by_county[s] = band_key

    # County-level honor flags for finder (wh/gp/cc/btv) using verified slugs only.
    valid_county_slugs = {c.slug for c in reg.counties}
    county_honors: dict[str, set[str]] = {}
    for d in IRAN_WH_DOSSIERS:
        for cs in d.get("counties", []):
            if cs in valid_county_slugs:
                county_honors.setdefault(cs, set()).add("wh")
    for gp in IRAN_GEOPARKS:
        if gp["county"] in valid_county_slugs:
            county_honors.setdefault(gp["county"], set()).add("gp")
    for cc in IRAN_CREATIVE_CITIES:
        if cc["county"] in valid_county_slugs:
            county_honors.setdefault(cc["county"], set()).add("cc")
    for bv in IRAN_BTV_VILLAGES:
        if bv["county"] in valid_county_slugs and bv["tier"] == "recognized":
            county_honors.setdefault(bv["county"], set()).add("btv")

    # Provincial aggregation.
    prov_rows: list[dict[str, Any]] = []
    for p in sorted(reg.provinces, key=lambda x: x.geo_id):
        ps = p.slug
        wh_all = [d for d in IRAN_WH_DOSSIERS if ps in d["provinces"]]
        wh_single = [d for d in wh_all if len(d["provinces"]) == 1]
        wh_serial = [d for d in wh_all if len(d["provinces"]) > 1]
        gp_n = sum(1 for x in IRAN_GEOPARKS if x["province"] == ps)
        cc_n = sum(1 for x in IRAN_CREATIVE_CITIES if x["province"] == ps)
        btv_rec = sum(
            1 for x in IRAN_BTV_VILLAGES if x["province"] == ps and x["tier"] == "recognized"
        )
        btv_upg = sum(
            1 for x in IRAN_BTV_VILLAGES if x["province"] == ps and x["tier"] == "upgrade"
        )
        br_n = sum(1 for x in IRAN_BIOSPHERE_RESERVES if x["province"] == ps)
        total_honors = len(wh_all) + gp_n + cc_n + btv_rec + br_n
        prov_rows.append(
            {
                "geo_id": p.geo_id,
                "slug": ps,
                "name_fa": p.name_fa,
                "wh_dossiers": len(wh_all),
                "wh_standalone": len(wh_single),
                "wh_serial": len(wh_serial),
                "caravanserais": CARAVANSERAI_1668_BY_PROVINCE.get(ps, 0),
                "gardens": GARDEN_1372_BY_PROVINCE.get(ps, 0),
                "qanats": QANAT_1506_BY_PROVINCE.get(ps, 0),
                "geoparks": gp_n,
                "creative_cities": cc_n,
                "btv_recognized": btv_rec,
                "btv_upgrade": btv_upg,
                "biosphere": br_n,
                "total": total_honors,
            }
        )

    prov_honors_map = {r["slug"]: r for r in prov_rows}

    # Build 4 raw CSVs sorted by geo_id (31/31).
    def _csv(field: str) -> str:
        lines = ["geo_id,raw_value,denominator,year,confidence"]
        for r in prov_rows:
            lines.append(f"{r['geo_id']},{r[field]},,1405,A")
        return "\n".join(lines) + "\n"

    csv_files = {
        "unesco_wh_dossiers_count_province.csv": _csv("wh_dossiers"),
        "unesco_wh_standalone_count_province.csv": _csv("wh_standalone"),
        "unesco_biosphere_count_province.csv": _csv("biosphere"),
        "world_honors_total_province.csv": _csv("total"),
    }

    # Sort provincial honors for display (total desc, standalone, dossiers, caravanserais, slug).
    prov_rows_display = sorted(
        prov_rows,
        key=lambda r: (
            -r["total"],
            -r["wh_standalone"],
            -r["wh_dossiers"],
            -r["caravanserais"],
            r["slug"],
        ),
    )

    # Seasonal demand (by season).
    season_by_slug = {r["slug"]: r for r in season_rows}
    seasons_map: dict[str, list[dict[str, Any]]] = {}
    for skey in ("spring", "summer", "autumn", "winter"):
        items = []
        for r in season_rows:
            if skey in r["present"]:
                is_peak = skey in r["peak"]
                items.append(
                    {
                        "slug": r["slug"],
                        "name_fa": r["name_fa"],
                        "province": r["province"],
                        "province_fa": prov_by_slug[r["province"]].name_fa,
                        "score": round(r["total"] + (8.0 if is_peak else 0.0), 1),
                        "peak": is_peak,
                        "demand": r["demand"],
                        "trends": r["trends"],
                    }
                )
        items.sort(key=lambda x: (-x["score"], -x["demand"], x["slug"]))
        seasons_map[skey] = items

    # Compact destination finder items (all 483 counties, short keys for small HTML payload).
    season_code = {"spring": "sp", "summer": "su", "autumn": "au", "winter": "wi"}
    finder_items: list[dict[str, Any]] = []
    for c in sorted(reg.counties, key=lambda x: x.slug):
        ps = c.province_slug
        cl_code, _cl_fa = climates.get(ps, ("semiarid", "نیمه‌خشک"))
        if c.is_new or c.population_1395 is None:
            band = "new"
            pop = None
        else:
            pop = int(c.population_1395)
            band = peer_by_county.get(c.slug) or (
                "small" if pop < 50_000 else ("medium" if pop <= 200_000 else "large")
            )
        xy = coords.get(c.slug)
        dt = (
            None
            if xy is None
            else int(
                round(_haversine_km(TEHRAN_CENTER_COORDS[0], TEHRAN_CENTER_COORDS[1], xy[0], xy[1]))
            )
        )
        srow = season_by_slug.get(c.slug)
        if srow:
            se = ",".join(season_code[k] for k in srow["present"])
            pk = ",".join(season_code[k] for k in srow["peak"])
            sr = srow["total"]
        else:
            se = ",".join(
                season_code[k] for k in CLIMATE_DEFAULT_SEASONS.get(cl_code, ("spring", "autumn"))
            )
            pk = ""
            sr = None

        honors = set(county_honors.get(c.slug, set()))
        pr = prov_honors_map[ps]
        # Mark biosphere/province-wide serial presence separately with `br` when province has one.
        if pr["biosphere"] > 0:
            honors.add("br")

        finder_items.append(
            {
                "s": c.slug,
                "n": c.name_fa,
                "p": ps,
                "pn": prov_by_slug[ps].name_fa,
                "cl": cl_code,
                "b": band,
                "pop": pop,
                "dt": dt,
                "se": se,
                "pk": pk,
                "h": ",".join(sorted(honors)),
                "ac": attr_counts.get(c.slug, 0),
                "sr": sr,
            }
        )

    # Default sort: seasonal score, then county honors count, then attractions, then population.
    finder_items.sort(
        key=lambda x: (
            0 if x["sr"] is not None else 1,
            -(x["sr"] or 0.0),
            -(len([t for t in x["h"].split(",") if t and t != "br"])),
            -x["ac"],
            -(x["pop"] or 0),
            x["s"],
        )
    )

    payload: dict[str, Any] = {
        "schema": "sa-rankings-tourism/1",
        "generated_by": "python3 -m irangeo.scripts.build_phase9",
        "verified_date": "2026-12-18",
        "global_unesco": {
            "stats": GLOBAL_UNESCO_STATS,
            "top10": list(UNESCO_TOP10_2026),
            "runners_up": list(UNESCO_RUNNERS_UP_2026),
            "neighbors": list(UNESCO_NEIGHBORS_2026),
            "land_neighbors_sum": sum(
                x["total"] for x in UNESCO_NEIGHBORS_2026 if x.get("land_neighbor")
            ),
        },
        "iran_summary": {
            "wh_total": 30,
            "wh_cultural": 28,
            "wh_natural": 2,
            "wh_standalone": 22,
            "wh_serial_multi_province": 8,
            "caravanserais": 54,
            "caravanserai_provinces": 24,
            "gardens": 9,
            "qanats": 11,
            "geoparks": 3,
            "creative_cities": 6,
            "btv_recognized": 6,
            "btv_upgrade": 1,
            "btv_network_total": 7,
            "biosphere_reserves": 14,
            "tentative": 57,
        },
        "wh_dossiers": [
            {
                "id": d["id"],
                "year": d["year"],
                "cat": d["cat"],
                "name_fa": d["name_fa"],
                "provinces": d["provinces"],
                "parts": d["parts"],
                "serial": bool(d.get("serial", False)),
            }
            for d in IRAN_WH_DOSSIERS
        ],
        "geoparks": list(IRAN_GEOPARKS),
        "creative_cities": list(IRAN_CREATIVE_CITIES),
        "btv_villages": list(IRAN_BTV_VILLAGES),
        "biosphere_reserves": list(IRAN_BIOSPHERE_RESERVES),
        "province_honors": prov_rows_display,
        "seasonal_demand": {
            "confidence": "B",
            "period_fa": "۱۴۰۴–۱۴۰۵ (ستاد سفر، علی‌بابا، جاباما، فلای‌تودی، مرکز آمار)",
            "vfr_summer_1404_pct": 52,
            "vfr_spring_1403_pct": 59,
            "sci_summer_1404": [
                {"rank": i + 1, "slug": ps, "name_fa": prov_by_slug[ps].name_fa}
                for i, ps in enumerate(SCI_OVERNIGHT_SUMMER_1404)
            ],
            "sci_spring_1403": [
                {"rank": i + 1, "slug": ps, "name_fa": prov_by_slug[ps].name_fa}
                for i, ps in enumerate(SCI_OVERNIGHT_SPRING_1403)
            ],
            "overall": [
                {
                    "slug": r["slug"],
                    "name_fa": r["name_fa"],
                    "province": r["province"],
                    "province_fa": prov_by_slug[r["province"]].name_fa,
                    "demand": r["demand"],
                    "trends": r["trends"],
                    "ready": r["ready"],
                    "trend": r["trend"],
                    "total": r["total"],
                    "peak": r["peak"],
                }
                for r in season_rows
            ],
            "by_season": seasons_map,
        },
        "climates": [
            {"code": "caspian", "label_fa": "معتدل خزری (شمال)"},
            {"code": "cold_mountain", "label_fa": "سرد کوهستانی"},
            {"code": "mild_mountain", "label_fa": "معتدل کوهستانی"},
            {"code": "semiarid", "label_fa": "نیمه‌خشک"},
            {"code": "arid", "label_fa": "خشک و کویری"},
            {"code": "humid_south", "label_fa": "گرم و شرجی (جنوب)"},
        ],
        "finder_items": finder_items,
    }

    php_header = (
        "<?php\n"
        "/**\n"
        " * Generated deterministically by `python3 -m irangeo.scripts.build_phase9`.\n"
        " * Do NOT edit by hand — regenerate and verify with `--check`.\n"
        " *\n"
        " * Schema: sa-rankings-tourism/1 (v2 Phase 9 — UNESCO 2026, Iran world honors,\n"
        " * seasonal travel demand grade B, and destination finder index).\n"
        " *\n"
        " * @package Sarzaminaryan_Child\n"
        " * @since   2.50.18\n"
        " */\n\n"
        "if ( ! defined( 'ABSPATH' ) ) {\n"
        "\texit;\n"
        "}\n\n"
        "return "
    )
    php_text = php_header + _to_php(payload, 0) + ";\n"
    return csv_files, payload, php_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="irangeo build-phase9")
    parser.add_argument(
        "--check", action="store_true", help="Exit 1 if any generated file is stale."
    )
    args = parser.parse_args(argv)

    csv_files, payload, php_text = build_all()
    json_text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"

    targets: list[tuple[Path, str]] = [
        *((RAW_DIR / name, body) for name, body in sorted(csv_files.items())),
        (TOURISM_JSON_OUT, json_text),
        (TOURISM_PHP_OUT, php_text),
    ]

    if args.check:
        stale = []
        for path, expected in targets:
            if not path.is_file() or path.read_text(encoding="utf-8") != expected:
                stale.append(str(path.relative_to(REPO_ROOT)))
        if stale:
            print(
                f"ERROR: Phase 9 outputs out of date ({', '.join(stale)}); "
                "run `python3 -m irangeo.scripts.build_phase9`.",
                file=sys.stderr,
            )
            return 1
        print(
            "OK: Phase 9 outputs match "
            f"(4 CSVs, 30 WH dossiers, {len(payload['finder_items'])} finder counties, "
            f"rankings-tourism.php={len(php_text.encode('utf-8')):,} B)."
        )
        return 0

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    DATA_OUT_DIR.mkdir(parents=True, exist_ok=True)
    THEME_DATA.mkdir(parents=True, exist_ok=True)
    for path, body in targets:
        path.write_text(body, encoding="utf-8")
    print(
        f"Wrote 4 Phase 9 CSVs + tourism_phase9.json + rankings-tourism.php "
        f"({len(php_text.encode('utf-8')):,} B, {len(payload['finder_items'])} counties)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

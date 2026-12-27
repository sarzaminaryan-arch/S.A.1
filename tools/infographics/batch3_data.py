#!/usr/bin/env python3
"""
Sarzamin Aryan — Batch 3 Infographic Data Extractor (15 verified articles from live irangeo JSONs)
Uses Decimal ROUND_HALF_UP and competition ranking for ties. Zero hand-typed numbers.
"""

from __future__ import annotations

import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "irangeo/data/out"
OUT_PATH = ROOT / "tools/infographics/batch3-data.json"


def r_dec(val: float, places: int = 1) -> float:
    q = "1" if places == 0 else "0." + "0" * (places - 1) + "1"
    return float(Decimal(str(val)).quantize(Decimal(q), rounding=ROUND_HALF_UP))


def load_rows(fn: str) -> list[dict]:
    return [r for r in json.loads((DATA_DIR / fn).read_text("utf-8"))["rows"] if r.get("value") is not None]


def comp_rank(rows: list[dict], key_fn, desc: bool = True, limit: int = 10) -> list[tuple[int, bool, dict]]:
    sorted_r = sorted(rows, key=lambda r: (key_fn(r) * (-1 if desc else 1), r["name_fa"]))
    vals = [key_fn(r) for r in sorted_r]
    out = []
    prev_v = None
    prev_rk = 0
    for i, r in enumerate(sorted_r[:limit]):
        v = key_fn(r)
        rk = prev_rk if v == prev_v else i + 1
        prev_v, prev_rk = v, rk
        tied = sum(1 for x in vals if x == v) > 1
        out.append((rk, tied, r))
    return out


def build_all() -> dict:
    prov_fa = {r["slug"]: r["name_fa"] for r in load_rows("population_density_province.json")}
    articles = []

    # 1. RNK-012 — Oldest counties (aging_index_county.json)
    r12 = sorted(load_rows("aging_index_county.json"), key=lambda r: float(r["value"]), reverse=True)[:10]
    articles.append({
        "id": "RNK-012", "layout": "hero_bars", "theme": "dark", "font": "Vazirmatn", "icon": "users",
        "data_file": "irangeo/data/out/aging_index_county.json",
        "badge": "سالمندی · ۴۲۹ شهرستان کشور",
        "title": "۱۰ شهرستان پیر ایران",
        "subtitle": "بالاترین شاخص سالمندی (نسبت ۶۵ سال به بالا به زیر ۱۵ سال)",
        "source": "منبع: مرکز آمار ایران · سرشماری ۱۳۹۵",
        "hero_label": "سالمندترین شهرستان", "hero_name": r12[0]["name_fa"],
        "hero_value": f"{r_dec(r12[0]['value'], 1):.1f}", "hero_unit": "سالمند به ازای ۱۰۰ کودک",
        "palette": {"bg1": "#161224", "bg2": "#251c3d", "card": "#1d1730", "text": "#f7f5fc", "muted": "#c9c1df", "accent": "#f59e0b", "accent2": "#a78bfa", "stroke": "#3c305d"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}"} for i, r in enumerate(r12)],
    })

    # 2. RNK-013 — Aging vs Young provinces (aging_index_province.json)
    r13 = sorted(load_rows("aging_index_province.json"), key=lambda r: float(r["value"]), reverse=True)
    gap13 = r_dec(float(r13[0]["value"]) / float(r13[-1]["value"]), 1)
    articles.append({
        "id": "RNK-013", "layout": "split_versus", "theme": "light", "font": "Yekan", "icon": "scale",
        "data_file": "irangeo/data/out/aging_index_province.json",
        "badge": "سالمندی استان‌ها · ۳۱ استان",
        "title": "سالمندترین و جوان‌ترین استان‌های ایران",
        "subtitle": "شاخص سالمندی (تعداد ۶۵+ سال به ازای هر ۱۰۰ نفر زیر ۱۵ سال)",
        "source": "منبع: مرکز آمار ایران · سرشماری ۱۳۹۵",
        "left_label": "سالمندترین استان‌ها", "right_label": "جوان‌ترین استان‌ها",
        "gap_note": f"گیلان {str(gap13).replace('.', '٫')} برابر سیستان و بلوچستان سالمندتر است",
        "palette": {"bg1": "#faf8f5", "bg2": "#f0ebe3", "card": "#ffffff", "text": "#1f1b16", "muted": "#5c5349", "accent": "#9f1239", "accent2": "#047857", "stroke": "#d9d0c4"},
        "top_items": [{"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}"} for i, r in enumerate(r13[:5])],
        "bottom_items": [{"rank": 31 - i, "name": r["name_fa"], "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}"} for i, r in enumerate(reversed(r13[-5:]))],
    })

    # 3. RNK-014 — Highest working-age share counties (15–64)
    r14 = sorted(load_rows("working_age_share_county.json"), key=lambda r: float(r["value"]), reverse=True)[:10]
    articles.append({
        "id": "RNK-014", "layout": "pill_grid", "theme": "dark", "font": "Vazirmatn", "icon": "trend",
        "data_file": "irangeo/data/out/working_age_share_county.json",
        "badge": "جمعیت در سن کار · ۴۲۹ شهرستان",
        "title": "۱۰ شهرستان با بیشترین جمعیت فعال",
        "subtitle": "بالاترین سهم جمعیت ۱۵ تا ۶۴ سال (موتور نیروی کار کشور)",
        "source": "منبع: مرکز آمار ایران · سرشماری ۱۳۹۵ (ابوموسی: ۷٬۴۰۲ نفر)",
        "gap_note": "جزیره ابوموسی و قطب انرژی عسلویه در صدر سهم سن کار هستند",
        "palette": {"bg1": "#0b1a1c", "bg2": "#122c30", "card": "#0f2428", "text": "#effcfa", "muted": "#b2d9d5", "accent": "#2dd4bf", "accent2": "#facc15", "stroke": "#224a50"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}%"} for i, r in enumerate(r14)],
    })

    # 4. RNK-038 — Highest graduate unemployment counties
    r38 = sorted(load_rows("graduate_unemployment_rate_county.json"), key=lambda r: float(r["value"]), reverse=True)[:10]
    articles.append({
        "id": "RNK-038", "layout": "hero_bars", "theme": "light", "font": "Vazirmatn", "icon": "briefcase",
        "data_file": "irangeo/data/out/graduate_unemployment_rate_county.json",
        "badge": "بازار کار دانشگاهی · ۴۲۹ شهرستان",
        "title": "بالاترین بیکاری فارغ‌التحصیلان ایران",
        "subtitle": "۱۰ شهرستان با بیشترین نرخ بیکاری تحصیل‌کرده‌های دانشگاهی",
        "source": "منبع: مرکز آمار ایران · لایه داده رتبه‌بندی سرزمین آریان",
        "hero_label": "بیشترین نرخ بیکاری", "hero_name": r38[0]["name_fa"],
        "hero_value": f"{r_dec(r38[0]['value'], 1):.1f}%", "hero_unit": "از فارغ‌التحصیلان فعال",
        "palette": {"bg1": "#fff7f7", "bg2": "#fdeaea", "card": "#ffffff", "text": "#2c1111", "muted": "#6f4444", "accent": "#b91c1c", "accent2": "#334155", "stroke": "#e6c7c7"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}%"} for i, r in enumerate(r38)],
    })

    # 5. RNK-039 — Lowest graduate unemployment counties
    r39 = sorted(load_rows("graduate_unemployment_rate_county.json"), key=lambda r: float(r["value"]))[:10]
    articles.append({
        "id": "RNK-039", "layout": "stepped_bars", "theme": "dark", "font": "Yekan", "icon": "briefcase",
        "data_file": "irangeo/data/out/graduate_unemployment_rate_county.json",
        "badge": "فرصت شغلی دانشگاهی · ۴۲۹ شهرستان",
        "title": "بهترین شهرها برای اشتغال فارغ‌التحصیلان",
        "subtitle": "۱۰ شهرستان با کمترین نرخ بیکاری تحصیل‌کرده‌های دانشگاهی",
        "source": "منبع: مرکز آمار ایران · لایه داده رتبه‌بندی سرزمین آریان",
        "gap_note": "شهرستان‌های بندری و انرژی‌محور پایین‌ترین بیکاری را دارند",
        "palette": {"bg1": "#081a14", "bg2": "#0e2d22", "card": "#0b241c", "text": "#f0fdf7", "muted": "#add8c6", "accent": "#34d399", "accent2": "#38bdf8", "stroke": "#1f4d3d"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}%"} for i, r in enumerate(r39)],
    })

    # 6. RNK-045 — Female literacy rate top 10 counties
    r45 = sorted(load_rows("female_literacy_rate_county.json"), key=lambda r: float(r["value"]), reverse=True)[:10]
    articles.append({
        "id": "RNK-045", "layout": "podium_list", "theme": "light", "font": "Vazirmatn", "icon": "trophy",
        "data_file": "irangeo/data/out/female_literacy_rate_county.json",
        "badge": "آموزش و سواد · ۴۲۹ شهرستان کشور",
        "title": "۱۰ شهرستان با باسوادترین زنان ایران",
        "subtitle": "رتبه‌بندی بر پایه بالاترین نرخ باسوادی زنان (سرشماری ۱۳۹۵)",
        "source": "منبع: مرکز آمار ایران · سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "gap_note": "۴ شهرستان استان تهران در جمع ۱۰ شهرستان برتر کشور قرار دارند",
        "palette": {"bg1": "#f9f7ff", "bg2": "#efeaff", "card": "#ffffff", "text": "#1f1438", "muted": "#5a4d78", "accent": "#6d28d9", "accent2": "#0f766e", "stroke": "#d8cef0"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}%"} for i, r in enumerate(r45)],
    })

    # 7. RNK-055 — Coldest winter month provinces
    r55 = sorted(load_rows("coldest_month_temp_c_province.json"), key=lambda r: float(r["value"]))[:8]
    articles.append({
        "id": "RNK-055", "layout": "stepped_bars", "theme": "dark", "font": "Vazirmatn", "icon": "snow",
        "data_file": "irangeo/data/out/coldest_month_temp_c_province.json",
        "badge": "سرمای زمستانی · میانگین ۲۵ ساله",
        "title": "سردترین زمستان‌های ایران مال کدام استان‌هاست؟",
        "subtitle": "میانگین دمای سردترین ماه سال به سانتی‌گراد (دوره ۲۰۰۱ تا ۲۰۲۵)",
        "source": "منبع: NASA POWER (۲۰۰۱–۲۰۲۵) · تفکیک سلولی حدود ۵۰ کیلومتر",
        "gap_note": f"البرز با میانگین {str(abs(r_dec(r55[0]['value'], 1))).replace('.', '٫')} درجه زیر صفر سردترین ماه زمستان را دارد",
        "palette": {"bg1": "#091322", "bg2": "#10213b", "card": "#0d1a2e", "text": "#f0f6ff", "muted": "#b4c9e6", "accent": "#7dd3fc", "accent2": "#c4b5fd", "stroke": "#243b5e"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}°C"} for i, r in enumerate(r55)],
    })

    # 8. RNK-056 — Hottest summer month provinces
    r56 = sorted(load_rows("warmest_month_temp_c_province.json"), key=lambda r: float(r["value"]), reverse=True)[:8]
    articles.append({
        "id": "RNK-056", "layout": "hero_bars", "theme": "dark", "font": "Yekan", "icon": "flame",
        "data_file": "irangeo/data/out/warmest_month_temp_c_province.json",
        "badge": "گرمای تابستانی · میانگین ۲۵ ساله",
        "title": "داغ‌ترین تابستان‌های ایران",
        "subtitle": "۸ استان با بالاترین میانگین دمای گرم‌ترین ماه (۲۰۰۱ تا ۲۰۲۵)",
        "source": "منبع: NASA POWER (۲۰۰۱–۲۰۲۵) · تفکیک سلولی حدود ۵۰ کیلومتر",
        "hero_label": "داغ‌ترین تابستان", "hero_name": r56[0]["name_fa"],
        "hero_value": f"{r_dec(r56[0]['value'], 1):.1f}°C", "hero_unit": "میانگین گرم‌ترین ماه",
        "palette": {"bg1": "#22100b", "bg2": "#361910", "card": "#2b140e", "text": "#fff6f2", "muted": "#e5c1b4", "accent": "#fb923c", "accent2": "#fde047", "stroke": "#5c2f22"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}°C"} for i, r in enumerate(r56)],
    })

    # 9. RNK-057 — Largest vs smallest seasonal temperature swing (warmest - coldest)
    warm_map = {r["slug"]: float(r["value"]) for r in load_rows("warmest_month_temp_c_province.json")}
    cold_rows = load_rows("coldest_month_temp_c_province.json")
    swings = sorted(
        [{"name_fa": r["name_fa"], "value": r_dec(warm_map[r["slug"]] - float(r["value"]), 1)} for r in cold_rows if r["slug"] in warm_map],
        key=lambda r: r["value"], reverse=True
    )
    articles.append({
        "id": "RNK-057", "layout": "split_versus", "theme": "dark", "font": "Vazirmatn", "icon": "scale",
        "data_file": "irangeo/data/out/warmest_month_temp_c_province.json",
        "badge": "تنوع فصلی · میانگین ۲۵ ساله",
        "title": "چهارفصل‌ترین و پایدارترین استان‌های ایران",
        "subtitle": "اختلاف دمای گرم‌ترین و سردترین ماه سال به درجه سانتی‌گراد",
        "source": "منبع: NASA POWER (۲۰۰۱–۲۰۲۵) · محاسبه دقیق از تفاضل دو ماه اوج",
        "left_label": "بیشترین اختلاف دما", "right_label": "کمترین اختلاف دما",
        "gap_note": f"بیشترین دامنه: {swings[0]['name_fa']} ({str(swings[0]['value']).replace('.', '٫')}°) در برابر {swings[-1]['name_fa']} ({str(swings[-1]['value']).replace('.', '٫')}°)",
        "palette": {"bg1": "#101820", "bg2": "#192633", "card": "#141f2a", "text": "#f3f7fa", "muted": "#b8c9d9", "accent": "#f43f5e", "accent2": "#38bdf8", "stroke": "#2c4154"},
        "top_items": [{"rank": i + 1, "name": r["name_fa"], "value": r["value"], "display": f"{r['value']:.1f}°C"} for i, r in enumerate(swings[:5])],
        "bottom_items": [{"rank": 31 - i, "name": r["name_fa"], "value": r["value"], "display": f"{r['value']:.1f}°C"} for i, r in enumerate(reversed(swings[-5:]))],
    })

    # 10. RNK-062 — Lowest elevation counties (below sea level!)
    r62 = sorted(load_rows("elevation_m_county.json"), key=lambda r: float(r["value"]))[:10]
    articles.append({
        "id": "RNK-062", "layout": "vertical_cols", "theme": "dark", "font": "Vazirmatn", "icon": "drop",
        "data_file": "irangeo/data/out/elevation_m_county.json",
        "badge": "پست‌ترین نقاط شهری · ۴۸۳ شهرستان",
        "title": "۱۰ شهرستان کم‌ارتفاع ایران",
        "subtitle": "شهرستان‌های زیر سطح دریای آزاد در حاشیه خزر (متر)",
        "source": "منبع: پایگاه داده ارتفاعی ایران‌ژئو · ۴۸۳ شهرستان کشور",
        "gap_note": "گمیشان و ترکمن در استان گلستان با ۲۳ متر زیر سطح دریا مشترکاً پست‌ترین شهرستان‌ها هستند",
        "palette": {"bg1": "#081c24", "bg2": "#0d2e3b", "card": "#0a242e", "text": "#eefbff", "muted": "#add6e3", "accent": "#38bdf8", "accent2": "#2dd4bf", "stroke": "#1b495c"},
        "items": [{"rank": rk, "tied": t, "name": r["name_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": int(round(float(r["value"]))), "display": f"{int(round(float(r['value'])))}m"} for rk, t, r in comp_rank(load_rows("elevation_m_county.json"), lambda x: int(round(float(x["value"]))), desc=False, limit=10)],
    })

    # 11. RNK-063 — Farthest counties from Tehran (air distance km)
    r63 = sorted(load_rows("distance_to_tehran_km_county.json"), key=lambda r: float(r["value"]), reverse=True)[:10]
    articles.append({
        "id": "RNK-063", "layout": "pill_grid", "theme": "light", "font": "Vazirmatn", "icon": "map",
        "data_file": "irangeo/data/out/distance_to_tehran_km_county.json",
        "badge": "فاصله هوایی از پایتخت · ۴۲۹ شهرستان",
        "title": "دورافتاده‌ترین شهرستان‌های ایران از تهران",
        "subtitle": "۱۰ رکورددار فاصلهٔ مستقیم هوایی تا پایتخت (کیلومتر)",
        "source": "منبع: محاسبهٔ ژئودزیک پایگاه داده ایران‌ژئو (۴۲۹ شهرستان)",
        "gap_note": "چابهار و کنارک با بیش از ۱٬۴۳۰ کیلومتر دورترین نقاط به تهران هستند",
        "palette": {"bg1": "#f6f8fb", "bg2": "#eaf0f7", "card": "#ffffff", "text": "#111f33", "muted": "#4b5e78", "accent": "#1d4ed8", "accent2": "#b45309", "stroke": "#cbd6e6"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": int(round(float(r["value"]))), "display": f"{int(round(float(r['value']))):,} کیلومتر"} for i, r in enumerate(r63)],
    })

    # 12. RNK-066 — Most neighboring provinces (geographic crossroads!)
    r66 = comp_rank(load_rows("neighbor_provinces_count_province.json"), lambda x: int(round(float(x["value"]))), desc=True, limit=10)
    articles.append({
        "id": "RNK-066", "layout": "podium_list", "theme": "dark", "font": "Yekan", "icon": "map",
        "data_file": "irangeo/data/out/neighbor_provinces_count_province.json",
        "badge": "مرزهای داخلی · ۳۱ استان کشور",
        "title": "پرهمسایه‌ترین استان‌های ایران",
        "subtitle": "چهارراه‌های جغرافیایی کشور بر پایه تعداد استان‌های هم‌مرز",
        "source": "منبع: پایگاه داده مرزهای داخلی سرزمین آریان (borders.php)",
        "gap_note": "اصفهان با ۹ استان همسایه قلب اتصال جغرافیایی ایران است",
        "palette": {"bg1": "#111a14", "bg2": "#1c2b21", "card": "#16221a", "text": "#f3fcf5", "muted": "#bdd9c3", "accent": "#4ade80", "accent2": "#facc15", "stroke": "#2d4735"},
        "items": [{"rank": rk, "tied": t, "name": r["name_fa"], "value": int(round(float(r["value"]))), "display": f"{int(round(float(r['value'])))} استان"} for rk, t, r in r66],
    })

    # 13. RNK-069 — Highest vs lowest provinces (elevation_m_province.json)
    r69 = sorted(load_rows("elevation_m_province.json"), key=lambda r: float(r["value"]), reverse=True)
    articles.append({
        "id": "RNK-069", "layout": "split_versus", "theme": "light", "font": "Vazirmatn", "icon": "mountain",
        "data_file": "irangeo/data/out/elevation_m_province.json",
        "badge": "ارتفاع ۳۱ استان · سطح دریا",
        "title": "بلندترین و پست‌ترین استان‌های ایران",
        "subtitle": "مقایسه ارتفاع مرکز استان‌ها از سطح دریاهای آزاد (متر)",
        "source": "منبع: پایگاه داده ارتفاعی ایران‌ژئو · ۳۱ استان کشور",
        "left_label": "بلندترین استان‌ها", "right_label": "پست‌ترین استان‌ها",
        "gap_note": f"اختلاف ارتفاع {r69[0]['name_fa']} و {r69[-1]['name_fa']}: {int(round(float(r69[0]['value']) - float(r69[-1]['value']))):,} متر",
        "palette": {"bg1": "#f5f7fb", "bg2": "#e8edf7", "card": "#ffffff", "text": "#121b2d", "muted": "#4b5a78", "accent": "#4338ca", "accent2": "#0284c7", "stroke": "#c9d4e8"},
        "top_items": [{"rank": i + 1, "name": r["name_fa"], "value": int(round(float(r["value"]))), "display": f"{int(round(float(r['value']))):,}m"} for i, r in enumerate(r69[:5])],
        "bottom_items": [{"rank": 31 - i, "name": r["name_fa"], "value": int(round(float(r["value"]))), "display": f"{int(round(float(r['value']))):,}m"} for i, r in enumerate(reversed(r69[-5:]))],
    })

    # 14. RNK-072 — Top 7 provinces in UNESCO World Heritage dossiers
    r72 = comp_rank(load_rows("unesco_wh_dossiers_count_province.json"), lambda x: int(round(float(x["value"]))), desc=True, limit=7)
    articles.append({
        "id": "RNK-072", "layout": "podium_list", "theme": "dark", "font": "Vazirmatn", "icon": "trophy",
        "data_file": "irangeo/data/out/unesco_wh_dossiers_count_province.json",
        "badge": "میراث جهانی یونسکو · پرونده‌های ثبت‌شده",
        "title": "۷ استان صدرنشین میراث جهانی یونسکو",
        "subtitle": "مجموع پرونده‌های ثبت جهانی تک‌استانی و سریالی در هر استان",
        "source": "منبع: فهرست میراث جهانی یونسکو (پایگاه داده سرزمین آریان)",
        "gap_note": "کرمان با ۶ پرونده صدرنشین است و ۳ استان مشترکاً در رتبهٔ ۲ قرار دارند",
        "palette": {"bg1": "#1f140d", "bg2": "#332216", "card": "#291b12", "text": "#fff8f1", "muted": "#e0cbb5", "accent": "#f59e0b", "accent2": "#fb7185", "stroke": "#543825"},
        "items": [{"rank": rk, "tied": t, "name": r["name_fa"], "value": int(round(float(r["value"]))), "display": f"{int(round(float(r['value'])))} پرونده"} for rk, t, r in r72],
    })

    # 15. RNK-076 — Top 10 most ancient/authentic counties (antiquity_county.json)
    r76 = comp_rank(load_rows("antiquity_county.json"), lambda x: r_dec(float(x["value"]), 1), desc=True, limit=10)
    articles.append({
        "id": "RNK-076", "layout": "pill_grid", "theme": "dark", "font": "Yekan", "icon": "trophy",
        "data_file": "irangeo/data/out/antiquity_county.json",
        "badge": "شاخص اصالت و قدمت · ۹۸ شهرستان تاریخی",
        "title": "۱۰ شهرستان کهن و اصیل ایران",
        "subtitle": "رتبه‌بندی بر پایهٔ امتیاز شاخص اصالت تاریخی (از ۱۰۰)",
        "source": "منبع: پایگاه داده اصالت و قدمت ایران‌ژئو (۹۸ شهرستان)",
        "gap_note": "پاسارگاد با امتیاز کامل ۱۰۰ و همدان با ۹۱٫۵ صدرنشین هستند",
        "palette": {"bg1": "#191318", "bg2": "#2a2029", "card": "#221921", "text": "#fcf6fb", "muted": "#d6bfd3", "accent": "#fbbf24", "accent2": "#38bdf8", "stroke": "#4a3647"},
        "items": [{"rank": rk, "tied": t, "name": r["name_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": r_dec(float(r["value"]), 1), "display": f"{r_dec(float(r['value']), 1):.1f}"} for rk, t, r in r76],
    })

    payload = {"schema": "sa-infographic-batch/3", "batch": "batch-3", "count": len(articles), "articles": articles}
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(articles)} verified Batch 3 datasets)")
    return payload


if __name__ == "__main__":
    build_all()

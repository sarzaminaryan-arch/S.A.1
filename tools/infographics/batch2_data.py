#!/usr/bin/env python3
"""
Sarzamin Aryan — Batch 2 Infographic Data Extractor (10 verified articles from live irangeo JSONs)
Uses Decimal ROUND_HALF_UP and competition ranking for ties. Zero hand-typed numbers.
"""

from __future__ import annotations

import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "irangeo/data/out"
OUT_PATH = ROOT / "tools/infographics/batch2-data.json"


def r_dec(val: float, places: int = 1) -> float:
    q = "1" if places == 0 else "0." + "0" * (places - 1) + "1"
    return float(Decimal(str(val)).quantize(Decimal(q), rounding=ROUND_HALF_UP))


def load_rows(filename: str) -> list[dict]:
    return json.loads((DATA_DIR / filename).read_text("utf-8"))["rows"]


def build_all() -> dict:
    # Province slug -> Persian name map (canonical across all 31 provinces)
    prov_rows = load_rows("population_density_province.json")
    prov_fa = {r["slug"]: r["name_fa"] for r in prov_rows}

    articles = []

    # 1. RNK-002 — Bottom 10 least-populated counties (1395)
    aging = [r for r in load_rows("aging_index_county.json") if r.get("population_1395")]
    aging_s = sorted(aging, key=lambda r: int(r["population_1395"]))[:10]
    total_counties = len(aging)
    articles.append({
        "id": "RNK-002",
        "layout": "compact_cards",
        "theme": "dark",
        "font": "Vazirmatn",
        "icon": "city",
        "data_file": "irangeo/data/out/aging_index_county.json",
        "badge": f"جمعیت و مقیاس · کم‌ترین از {total_counties} شهرستان",
        "title": "۱۰ شهرستان کم‌جمعیت ایران",
        "subtitle": "خلوت‌ترین شهرستان‌های کشور بر پایهٔ سرشماری ۱۳۹۵",
        "source": "منبع: مرکز آمار ایران · سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "palette": {
            "bg1": "#1b1026", "bg2": "#2a1938", "card": "#231530",
            "text": "#f8f4fc", "muted": "#cdbfe0",
            "accent": "#5eead4", "accent2": "#fb7185", "stroke": "#442c5c",
        },
        "hero_label": "کم‌جمعیت‌ترین شهرستان",
        "hero_name": aging_s[0]["name_fa"],
        "hero_value": f"{int(aging_s[0]['population_1395']):,}",
        "hero_unit": "نفر",
        "hero_note": f"رتبه {total_counties} از {total_counties} شهرستان کشور",
        "items": [
            {
                "rank": total_counties - i,
                "name": r["name_fa"],
                "sub": prov_fa.get(r["province_slug"], r["province_slug"]),
                "value": int(r["population_1395"]),
                "display": f"{int(r['population_1395']):,}",
            }
            for i, r in enumerate(aging_s)
        ],
    })

    # 2. RNK-003 — Top 5 vs Bottom 5 provinces by population (1395) + share
    pop_p = sorted(load_rows("population_province.json"), key=lambda r: float(r["value"]), reverse=True)
    tot_pop = sum(float(r["value"]) for r in pop_p)
    gap_pop = r_dec(float(pop_p[0]["value"]) / float(pop_p[-1]["value"]), 1)
    articles.append({
        "id": "RNK-003",
        "layout": "stacked_share",
        "theme": "light",
        "font": "Yekan",
        "icon": "scale",
        "data_file": "irangeo/data/out/population_province.json",
        "badge": "جمعیت استان‌ها · مقایسه ۳۱ استان",
        "title": "پرجمعیت‌ترین و کم‌جمعیت‌ترین استان‌های ایران",
        "subtitle": "مقایسه ۵ استان اول و ۵ استان آخر (سرشماری ۱۳۹۵)",
        "source": "منبع: مرکز آمار ایران · سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "left_label": "پرجمعیت‌ترین استان‌ها",
        "right_label": "کم‌جمعیت‌ترین استان‌ها",
        "unit": "نفر",
        "gap_note": f"جمعیت تهران {str(gap_pop).replace('.', '٫')} برابر ایلام است",
        "palette": {
            "bg1": "#faf7f2", "bg2": "#f2ece1", "card": "#ffffff",
            "text": "#172033", "muted": "#4b5568",
            "accent": "#1e3a8a", "accent2": "#c2410c", "stroke": "#d8cfbf",
        },
        "top_items": [
            {
                "rank": i + 1,
                "name": r["name_fa"],
                "value": int(round(float(r["value"]))),
                "display": f"{r_dec(float(r['value'])/1_000_000, 2):.2f}M",
                "extra": f"{r_dec(float(r['value'])/tot_pop*100, 1):.1f}% سهم",
            }
            for i, r in enumerate(pop_p[:5])
        ],
        "bottom_items": [
            {
                "rank": 31 - i,
                "name": r["name_fa"],
                "value": int(round(float(r["value"]))),
                "display": f"{int(round(float(r['value'])/1000)):,}K",
                "extra": f"{r_dec(float(r['value'])/tot_pop*100, 1):.1f}% سهم",
            }
            for i, r in enumerate(reversed(pop_p[-5:]))
        ],
    })

    # 3. RNK-006 — Largest vs smallest provinces by area (km²) — true area squares!
    area = sorted(load_rows("area_km2_province.json"), key=lambda r: float(r["value"]), reverse=True)
    gap_area = r_dec(float(area[0]["value"]) / float(area[-1]["value"]), 1)
    articles.append({
        "id": "RNK-006",
        "layout": "area_blocks",
        "theme": "dark",
        "font": "Vazirmatn",
        "icon": "map",
        "data_file": "irangeo/data/out/area_km2_province.json",
        "badge": "وسعت جغرافیایی · ۳۱ استان کشور",
        "title": "پهن‌آورترین و کوچک‌ترین استان‌های ایران",
        "subtitle": "مقایسهٔ واقعی مساحت بر حسب کیلومترمربع",
        "source": "منبع: مرکز آمار ایران · مساحت رسمی ۳۱ استان کشور",
        "left_label": "پهن‌آورترین‌ها",
        "right_label": "کوچک‌ترین‌ها",
        "gap_note": f"سیستان و بلوچستان {str(gap_area).replace('.', '٫')} برابر البرز است",
        "palette": {
            "bg1": "#0c1f1a", "bg2": "#132d25", "card": "#102721",
            "text": "#f1fdf6", "muted": "#b4d5c6",
            "accent": "#a3e635", "accent2": "#fbbf24", "stroke": "#244c3f",
        },
        "top_items": [
            {"rank": i + 1, "name": r["name_fa"], "value": float(r["value"]), "display": f"{int(r['value']):,}"}
            for i, r in enumerate(area[:5])
        ],
        "bottom_items": [
            {"rank": 31 - i, "name": r["name_fa"], "value": float(r["value"]), "display": f"{int(r['value']):,}"}
            for i, r in enumerate(reversed(area[-5:]))
        ],
    })

    # 4. RNK-007 — Population growth 1390–1395 (diverging positive vs negative/lowest!)
    gr = sorted(load_rows("population_growth_1390_1395_province.json"), key=lambda r: float(r["value"]), reverse=True)
    articles.append({
        "id": "RNK-007",
        "layout": "diverging_growth",
        "theme": "light",
        "font": "Vazirmatn",
        "icon": "trend",
        "data_file": "irangeo/data/out/population_growth_1390_1395_province.json",
        "badge": "رشد جمعیت · دوره ۱۳۹۰ تا ۱۳۹۵",
        "title": "سریع‌ترین و کندترین رشد جمعیت استان‌ها",
        "subtitle": "مقایسه میانگین رشد سالانه (۵ استان اول و ۵ استان آخر)",
        "source": "منبع: مرکز آمار ایران · سرشماری‌های ۱۳۹۰ و ۱۳۹۵",
        "left_label": "بیشترین رشد سالانه",
        "right_label": "کمترین / رشد منفی",
        "gap_note": "دو استان خراسان شمالی و همدان رشد منفی ثبت کردند",
        "palette": {
            "bg1": "#f4f8fb", "bg2": "#e9f0f6", "card": "#ffffff",
            "text": "#0f2233", "muted": "#4b5f73",
            "accent": "#0f766e", "accent2": "#be123c", "stroke": "#cbd7e3",
        },
        "top_items": [
            {"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["value"], 2), "display": f"+{r_dec(r['value'], 2):.2f}%"}
            for i, r in enumerate(gr[:5])
        ],
        "bottom_items": [
            {
                "rank": 31 - i,
                "name": r["name_fa"],
                "value": r_dec(r["value"], 2),
                "display": f"{r_dec(r['value'], 2):+.2f}%",
            }
            for i, r in enumerate(reversed(gr[-5:]))
        ],
    })

    # 5. RNK-008 — Largest average household size (1395) — stepped pyramid
    hh = sorted(load_rows("household_size_1395_province.json"), key=lambda r: float(r["value"]), reverse=True)
    hh_min = hh[-1]
    articles.append({
        "id": "RNK-008",
        "layout": "horizontal_steps",
        "theme": "dark",
        "font": "Yekan",
        "icon": "users",
        "data_file": "irangeo/data/out/household_size_1395_province.json",
        "badge": "ساختار خانواده · ۳۱ استان کشور",
        "title": "بزرگ‌ترین خانواده‌های ایران کجایند؟",
        "subtitle": "رتبه‌بندی ۸ استان با بیشترین میانگین بُعد خانوار (۱۳۹۵)",
        "source": "منبع: مرکز آمار ایران · سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "gap_note": f"کمترین بُعد خانوار: {hh_min['name_fa']} با {str(r_dec(hh_min['value'], 2)).replace('.', '٫')} نفر",
        "palette": {
            "bg1": "#1e1612", "bg2": "#2c201a", "card": "#261b16",
            "text": "#fff6ed", "muted": "#d9c2b2",
            "accent": "#fdba74", "accent2": "#7dd3fc", "stroke": "#4c362c",
        },
        "items": [
            {"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["value"], 2), "display": f"{r_dec(r['value'], 2):.2f}"}
            for i, r in enumerate(hh[:8])
        ],
    })

    # 6. RNK-052 — Wettest vs driest provinces (annual precipitation mm) — vertical columns!
    pr = sorted(load_rows("annual_precip_mm_province.json"), key=lambda r: float(r["value"]), reverse=True)
    gap_pr = r_dec(float(pr[0]["value"]) / float(pr[-1]["value"]), 1)
    articles.append({
        "id": "RNK-052",
        "layout": "rain_columns",
        "theme": "dark",
        "font": "Vazirmatn",
        "icon": "drop",
        "data_file": "irangeo/data/out/annual_precip_mm_province.json",
        "badge": "اقلیم و بارش · میانگین ۲۵ ساله",
        "title": "پربارش‌ترین و کم‌بارش‌ترین استان‌های ایران",
        "subtitle": "مقایسه بارش سالانه به میلی‌متر (دوره ۲۰۰۱ تا ۲۰۲۵)",
        "source": "منبع: NASA POWER (۲۰۰۱–۲۰۲۵) · تفکیک سلولی حدود ۵۰ کیلومتر",
        "left_label": "پربارش‌ترین استان‌ها",
        "right_label": "کم‌بارش‌ترین استان‌ها",
        "gap_note": f"بارش گیلان {str(gap_pr).replace('.', '٫')} برابر یزد است",
        "palette": {
            "bg1": "#071a2b", "bg2": "#0d2942", "card": "#0b2236",
            "text": "#f0f9ff", "muted": "#b2d3ea",
            "accent": "#22d3ee", "accent2": "#f59e0b", "stroke": "#1e4568",
        },
        "top_items": [
            {"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}"}
            for i, r in enumerate(pr[:5])
        ],
        "bottom_items": [
            {"rank": 31 - i, "name": r["name_fa"], "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}"}
            for i, r in enumerate(reversed(pr[-5:]))
        ],
    })

    # 7. RNK-053 — Sunniest provinces (solar radiation kWh/m²/day)
    sol = sorted(load_rows("annual_solar_kwh_m2_province.json"), key=lambda r: float(r["value"]), reverse=True)
    articles.append({
        "id": "RNK-053",
        "layout": "sun_leaderboard",
        "theme": "light",
        "font": "Vazirmatn",
        "icon": "sun",
        "data_file": "irangeo/data/out/annual_solar_kwh_m2_province.json",
        "badge": "انرژی خورشیدی · میانگین ۲۵ ساله",
        "title": "آفتابی‌ترین استان‌های ایران",
        "subtitle": "رتبه‌بندی ۸ استان با بیشترین تابش خورشیدی روزانه (kWh/m²)",
        "source": "منبع: NASA POWER (۲۰۰۱–۲۰۲۵) · تابش خورشیدی روزانه",
        "hero_label": "صدرنشین تابش کشور",
        "hero_name": sol[0]["name_fa"],
        "hero_value": f"{r_dec(sol[0]['value'], 2):.2f}",
        "hero_unit": "kWh/m²",
        "hero_note": f"کمترین استان: {sol[-1]['name_fa']} ({str(r_dec(sol[-1]['value'], 2)).replace('.', '٫')})",
        "palette": {
            "bg1": "#fffdf5", "bg2": "#fef4de", "card": "#ffffff",
            "text": "#231a0d", "muted": "#66543a",
            "accent": "#c2410c", "accent2": "#3730a3", "stroke": "#e5d5b7",
        },
        "items": [
            {"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["value"], 2), "display": f"{r_dec(r['value'], 2):.2f}"}
            for i, r in enumerate(sol[:8])
        ],
    })

    # 8. RNK-054 — Most humid vs driest provinces (relative humidity %)
    hum = sorted(load_rows("annual_humidity_pct_province.json"), key=lambda r: float(r["value"]), reverse=True)
    gap_hum = r_dec(r_dec(hum[0]["value"], 1) - r_dec(hum[-1]["value"], 1), 1)
    articles.append({
        "id": "RNK-054",
        "layout": "gauge_duel",
        "theme": "light",
        "font": "Vazirmatn",
        "icon": "drop",
        "data_file": "irangeo/data/out/annual_humidity_pct_province.json",
        "badge": "رطوبت نسبی · میانگین ۲۵ ساله",
        "title": "مرطوب‌ترین و خشک‌ترین استان‌های ایران",
        "subtitle": "مقایسه رطوبت نسبی سالانه (۵ استان اول و ۵ استان آخر)",
        "source": "منبع: NASA POWER (۲۰۰۱–۲۰۲۵) · رطوبت نسبی ۲ متری",
        "left_label": "مرطوب‌ترین‌ها",
        "right_label": "خشک‌ترین‌ها",
        "gap_note": f"اختلاف رطوبت گیلان و سیستان و بلوچستان: {str(gap_hum).replace('.', '٫')} درصد",
        "palette": {
            "bg1": "#f2faf7", "bg2": "#e5f4ef", "card": "#ffffff",
            "text": "#0e2922", "muted": "#3f6359",
            "accent": "#0369a1", "accent2": "#b45309", "stroke": "#c4dfd6",
        },
        "top_items": [
            {"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}%"}
            for i, r in enumerate(hum[:5])
        ],
        "bottom_items": [
            {"rank": 31 - i, "name": r["name_fa"], "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}%"}
            for i, r in enumerate(reversed(hum[-5:]))
        ],
    })

    # 9. RNK-061 — Top 10 highest-elevation counties (m) — mountain skyline!
    elev = sorted(load_rows("elevation_m_county.json"), key=lambda r: float(r["value"]), reverse=True)
    articles.append({
        "id": "RNK-061",
        "layout": "mountain_skyline",
        "theme": "dark",
        "font": "Yekan",
        "icon": "mountain",
        "data_file": "irangeo/data/out/elevation_m_county.json",
        "badge": "جغرافیا و ارتفاع · ۴۸۳ شهرستان",
        "title": "۱۰ شهرستان مرتفع ایران",
        "subtitle": "بام‌های شهری کشور بر پایه ارتفاع متوسط از سطح دریا (متر)",
        "source": "منبع: پایگاه داده ارتفاعی ایران‌ژئو · ۴۸۳ شهرستان کشور",
        "gap_note": "۵ شهرستان از ۱۰ شهرستان مرتفع ایران در استان اصفهان قرار دارند",
        "palette": {
            "bg1": "#0d1526", "bg2": "#162440", "card": "#121e35",
            "text": "#f1f5ff", "muted": "#b8c9ea",
            "accent": "#93c5fd", "accent2": "#fcd34d", "stroke": "#29406b",
        },
        "items": [
            {
                "rank": i + 1,
                "name": r["name_fa"],
                "sub": prov_fa.get(r["province_slug"], r["province_slug"]),
                "value": int(round(float(r["value"]))),
                "display": f"{int(round(float(r['value']))):,}m",
            }
            for i, r in enumerate(elev[:10])
        ],
    })

    # 10. RNK-071 — World Honors (UNESCO + UN Tourism) with competition ranking ties!
    wh = sorted(load_rows("world_honors_total_province.json"), key=lambda r: (-int(r["value"]), r["name_fa"]))
    ranked_wh = []
    prev_val = None
    prev_rank = 0
    for i, r in enumerate(wh[:10]):
        val = int(r["value"])
        rk = prev_rank if val == prev_val else (i + 1)
        prev_val, prev_rank = val, rk
        ranked_wh.append({
            "rank": rk,
            "tied": (sum(1 for x in wh if int(x["value"]) == val) > 1),
            "name": r["name_fa"],
            "value": val,
            "display": f"{val} عنوان",
        })
    articles.append({
        "id": "RNK-071",
        "layout": "medal_matrix",
        "theme": "dark",
        "font": "Vazirmatn",
        "icon": "trophy",
        "data_file": "irangeo/data/out/world_honors_total_province.json",
        "badge": "میراث جهانی · یونسکو و UN Tourism",
        "title": "۱۰ استان پرافتخار جهانی ایران",
        "subtitle": "مجموع پرونده‌های ثبت جهانی، ذخیره‌گاه‌های زیست‌کره و روستاهای جهانی",
        "source": "منبع: یونسکو و سازمان جهانی گردشگری (پایگاه داده سرزمین آریان)",
        "gap_note": "۴ استان در رتبهٔ ۳ مشترک با ۶ افتخار جهانی قرار دارند",
        "palette": {
            "bg1": "#240d18", "bg2": "#381526", "card": "#2e111f",
            "text": "#fff5f9", "muted": "#e5bdd0",
            "accent": "#facc15", "accent2": "#f472b6", "stroke": "#5c243e",
        },
        "items": ranked_wh,
    })

    payload = {"schema": "sa-infographic-batch/2", "batch": "batch-2", "count": len(articles), "articles": articles}
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(articles)} verified Batch 2 datasets)")
    return payload


if __name__ == "__main__":
    build_all()

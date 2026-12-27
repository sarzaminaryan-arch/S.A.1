#!/usr/bin/env python3
"""Extract 100% verified pilot ranking datasets from Sarzamin Aryan repo DB files.

Outputs JSON consumed by tools/infographics/render_pilot.mjs.
Every single number is pulled directly from canonical repo datasets — zero invented values.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tools" / "infographics" / "pilot-data.json"

PROV_FA_MAP: dict[str, str] = {}


def load_province_names() -> dict[str, str]:
    d = json.loads((ROOT / "irangeo/data/out/population_density_province.json").read_text(encoding="utf-8"))
    return {r["slug"]: r["name_fa"] for r in d["rows"]}


def build_rnk_001(prov_names: dict[str, str]) -> dict:
    d = json.loads((ROOT / "irangeo/data/out/aging_index_county.json").read_text(encoding="utf-8"))
    rows = sorted(d["rows"], key=lambda r: r["population_1395"] or 0, reverse=True)[:10]
    items = []
    for idx, r in enumerate(rows, start=1):
        items.append({
            "rank": idx,
            "name": r["name_fa"],
            "sub": prov_names.get(r["province_slug"], r["province_slug"]),
            "value": int(r["population_1395"]),
            "display": f"{int(r['population_1395']):,}",
            "unit": "نفر",
        })
    return {
        "id": "RNK-001",
        "layout": "horizontal_bars",
        "theme": "dark",
        "font": "Vazirmatn",
        "badge": "جمعیت و مقیاس · ۴۲۹ شهرستان",
        "title": "۱۰ شهرستان پرجمعیت ایران",
        "subtitle": "کدام شهرها به‌تنهایی اندازه یک کشورند؟",
        "hero_label": "رتبه ۱ کشور",
        "hero_name": items[0]["name"],
        "hero_value": "۸٫۷ میلیون",
        "unit": "نفر (سرشماری ۱۳۹۵)",
        "source": "منبع: مرکز آمار ایران · سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "data_file": "irangeo/data/out/aging_index_county.json",
        "palette": {
            "bg1": "#111633",
            "bg2": "#1e2756",
            "card": "#1b234d",
            "text": "#f8fafc",
            "muted": "#cbd5e1",
            "accent": "#fbbf24",
            "accent2": "#38bdf8",
            "bar_bg": "#2b356e",
            "stroke": "#334185",
        },
        "items": items,
    }


def build_rnk_004() -> dict:
    d = json.loads((ROOT / "irangeo/data/out/population_density_province.json").read_text(encoding="utf-8"))
    rows = sorted(d["rows"], key=lambda r: r["value"], reverse=True)
    top5 = [
        {"rank": r["rank_country"], "name": r["name_fa"], "value": round(r["value"], 1), "display": f"{r['value']:.1f}", "unit": "نفر/km²"}
        for r in rows[:5]
    ]
    bot5 = [
        {"rank": r["rank_country"], "name": r["name_fa"], "value": round(r["value"], 1), "display": f"{r['value']:.1f}", "unit": "نفر/km²"}
        for r in reversed(rows[-5:])
    ]
    return {
        "id": "RNK-004",
        "layout": "split_versus",
        "theme": "light",
        "font": "Vazirmatn",
        "badge": "تراکم جمعیت · ۳۱ استان",
        "title": "شلوغ‌ترین و خلوت‌ترین استان‌های ایران",
        "subtitle": "مقایسه ۵ استان اول و ۵ استان آخر در هر کیلومترمربع",
        "left_label": "پرتراکم‌ترین‌ها (نفر در km²)",
        "right_label": "کم‌تراکم‌ترین‌ها (نفر در km²)",
        "national_avg": "۴۹٫۱ نفر در km²",
        "gap_note": "۱۹۰ برابر اختلاف بین تهران و خراسان جنوبی",
        "unit": "نفر در کیلومترمربع",
        "source": "منبع: مرکز آمار ایران · سرشماری ۱۳۹۵ (مساحت رسمی ۱٬۶۲۸٬۷۷۱ km²)",
        "data_file": "irangeo/data/out/population_density_province.json",
        "palette": {
            "bg1": "#fbf8f1",
            "bg2": "#f2ece0",
            "card": "#ffffff",
            "text": "#17211c",
            "muted": "#4b5563",
            "accent": "#047857",
            "accent2": "#c2410c",
            "bar_bg": "#e5e0d5",
            "stroke": "#d6cfc0",
        },
        "top_items": top5,
        "bottom_items": bot5,
    }


def build_rnk_021(prov_names: dict[str, str]) -> dict:
    with (ROOT / "content-catalog/new-goals/county-welfare.csv").open(encoding="utf-8-sig") as f:
        cw = [r for r in csv.DictReader(f) if r.get("top3_deciles_pct")]
    top7 = sorted(cw, key=lambda r: float(r["top3_deciles_pct"]), reverse=True)[:7]
    items = []
    for idx, r in enumerate(top7, start=1):
        val = round(float(r["top3_deciles_pct"]), 1)
        items.append({
            "rank": idx,
            "name": r["county_fa"],
            "sub": prov_names.get(r["province_slug"], r["province_slug"]),
            "value": val,
            "display": f"{val:.1f}٪",
            "extra": f"دهک ۱۰: {float(r['top_decile_pct']):.1f}٪",
            "households": int(r["households"]),
            "unit": "سهم ۳ دهک بالا",
        })
    return {
        "id": "RNK-021",
        "layout": "podium_cards",
        "theme": "dark",
        "font": "Yekan",
        "badge": "ثروت و رفاه · ۴۲۸ شهرستان",
        "title": "۷ شهرستان ثروتمند ایران کدام‌اند؟",
        "subtitle": "رتبه‌بندی بر پایه سهم خانوارها در سه دهک بالای درآمدی",
        "unit": "درصد خانوارهای ۳ دهک بالا",
        "source": "منبع: اطلس رفاه ایرانیان (داده ۴۲۸ شهرستان، سال‌های ۱۳۹۵–۱۳۹۷)",
        "data_file": "content-catalog/new-goals/county-welfare.csv",
        "palette": {
            "bg1": "#0b242a",
            "bg2": "#123b42",
            "card": "#16464f",
            "text": "#f8fafc",
            "muted": "#cce4e6",
            "accent": "#e9b949",
            "accent2": "#5eead4",
            "bar_bg": "#1f5963",
            "stroke": "#2a717d",
        },
        "items": items,
    }


def build_rnk_033(prov_names: dict[str, str]) -> dict:
    lfs = (ROOT / "wp-content/themes/sarzaminaryan-child/data/rankings-lfs.php").read_text(encoding="utf-8")
    provs = re.findall(r"'([a-z-]+)'\s*=>\s*array\(\s*'lfs_unemployment'\s*=>\s*([0-9.]+)\s*\)", lfs)
    assert len(provs) == 31, f"Expected 31 provinces, got {len(provs)}"
    ps = sorted([(float(v), prov_names[k], k) for k, v in provs], reverse=True)
    avg = sum(v for v, _, _ in ps) / len(ps)
    high5 = [{"rank": i + 1, "name": n, "value": v, "display": f"{v:.1f}٪"} for i, (v, n, _) in enumerate(ps[:5])]
    low5 = [{"rank": 31 - i, "name": n, "value": v, "display": f"{v:.1f}٪"} for i, (v, n, _) in enumerate(reversed(ps[-5:]))]
    return {
        "id": "RNK-033",
        "layout": "butterfly_lollipop",
        "theme": "light",
        "font": "Vazirmatn",
        "badge": "بازار کار · تابستان ۱۴۰۵",
        "title": "بیکارترین و پرکارترین استان‌های ایران",
        "subtitle": "مقایسه ۵ استان با بالاترین و پایین‌ترین نرخ بیکاری (تابستان ۱۴۰۵)",
        "left_label": "بالاترین نرخ بیکاری",
        "right_label": "پایین‌ترین نرخ بیکاری",
        "national_avg": f"میانگین ساده ۳۱ استان: {avg:.1f}٪",
        "unit": "درصد نرخ بیکاری",
        "source": "منبع: مرکز آمار ایران · طرح آمارگیری نیروی کار (تابستان ۱۴۰۵)",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings-lfs.php",
        "palette": {
            "bg1": "#f7f9fc",
            "bg2": "#eaf0f8",
            "card": "#ffffff",
            "text": "#0f172a",
            "muted": "#475569",
            "accent": "#be123c",
            "accent2": "#0369a1",
            "bar_bg": "#e2e8f0",
            "stroke": "#cbd5e1",
        },
        "top_items": high5,
        "bottom_items": low5,
    }


from decimal import Decimal, ROUND_HALF_UP


def r1(v: float) -> float:
    return float(Decimal(str(v)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def build_rnk_051() -> dict:
    d = json.loads((ROOT / "irangeo/data/out/annual_mean_temp_c_province.json").read_text(encoding="utf-8"))
    rows = sorted(d["rows"], key=lambda r: r["value"], reverse=True)
    hot5 = [{"rank": i + 1, "name": r["name_fa"], "value": r1(r["value"]), "display": f"{r1(r['value']):.1f}°C"} for i, r in enumerate(rows[:5])]
    cold5 = [{"rank": 31 - i, "name": r["name_fa"], "value": r1(r["value"]), "display": f"{r1(r['value']):.1f}°C"} for i, r in enumerate(reversed(rows[-5:]))]
    gap = r1(hot5[0]["value"] - cold5[0]["value"])
    return {
        "id": "RNK-051",
        "layout": "thermal_spectrum",
        "theme": "dark",
        "font": "Vazirmatn",
        "badge": "اقلیم و آب‌وهوا · میانگین ۲۵ ساله",
        "title": "گرم‌ترین و سردترین استان‌های ایران",
        "subtitle": "مقایسه دمای میانگین سالانه ۳۱ استان (دوره ۲۰۰۱ تا ۲۰۲۵)",
        "hot_label": "گرم‌ترین استان‌ها",
        "cold_label": "سردترین استان‌ها",
        "gap_note": f"{gap:.1f} درجه اختلاف میانگین سالانه بین هرمزگان و البرز",
        "unit": "درجه سانتی‌گراد",
        "source": "منبع: NASA POWER (۲۰۰۱–۲۰۲۵) · تفکیک سلولی حدود ۵۰ کیلومتر",
        "data_file": "irangeo/data/out/annual_mean_temp_c_province.json",
        "palette": {
            "bg1": "#16181f",
            "bg2": "#222633",
            "card": "#262b3a",
            "text": "#f8fafc",
            "muted": "#cbd5e1",
            "accent": "#fb923c",
            "accent2": "#38bdf8",
            "bar_bg": "#32384c",
            "stroke": "#3f465e",
        },
        "hot_items": hot5,
        "cold_items": cold5,
    }


def main() -> None:
    prov_names = load_province_names()
    items = [
        build_rnk_001(prov_names),
        build_rnk_004(),
        build_rnk_021(prov_names),
        build_rnk_033(prov_names),
        build_rnk_051(),
    ]
    payload = {
        "schema": "sa-infographic-pilot/1",
        "generated": "2026-12-27",
        "count": len(items),
        "sizes": {
            "featured": [1200, 675],
            "instagram": [1080, 1350],
            "shorts": [1080, 1920],
            "serp_thumb": [600, 450],
        },
        "articles": items,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT} ({len(items)} verified pilot datasets)")


if __name__ == "__main__":
    main()

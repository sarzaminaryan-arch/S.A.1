#!/usr/bin/env python3
"""Build verified Batch 4 infographic dataset (20 canonical articles -> 50/100 HALFWAY MILESTONE!)."""
import csv, json, re
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tools/infographics/batch4-data.json"

def r_dec(val, places=1):
    q = Decimal("1") if places == 0 else Decimal("1." + "0" * places)
    return float(Decimal(str(val)).quantize(q, rounding=ROUND_HALF_UP))

def load_json(name):
    raw = json.loads((ROOT / "irangeo/data/out" / name).read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return raw
    for k in ("rows", "items", "counties", "provinces", "data"):
        if k in raw and isinstance(raw[k], list):
            return raw[k]
    raise ValueError(f"Unknown schema for {name}")

def load_csv(rel):
    with open(ROOT / rel, encoding="utf-8") as f:
        return list(csv.DictReader(f))

def comp_rank(rows, key_fn, desc=True, limit=10):
    ordered = sorted(rows, key=key_fn, reverse=desc)
    vals = [key_fn(r) for r in ordered]
    out, prev, cur_rk = [], None, 0
    for i, r in enumerate(ordered):
        v = key_fn(r)
        if prev is None or v != prev:
            cur_rk = i + 1
        prev = v
        tied = vals.count(v) > 1
        out.append((cur_rk, tied, r))
    return out[:limit]

def main():
    prov_rows = load_csv("content-catalog/new-goals/province-data.csv")
    prov_fa = {r["slug"]: r["name_fa"] for r in prov_rows}
    cw_rows = load_csv("content-catalog/new-goals/county-welfare.csv")
    med_rows = load_csv("content-catalog/new-goals/medical-cities.csv")
    fc_rows = load_csv("content-catalog/new-goals/football-clubs.csv")

    articles = []

    # 1. RNK-005 — Provinces with most counties (province-data.csv: counties_1404)
    r5 = comp_rank(prov_rows, lambda x: int(x["counties_1404"]), desc=True, limit=10)
    articles.append({
        "id": "RNK-005", "layout": "podium_list", "theme": "dark", "font": "Vazirmatn", "icon": "map",
        "data_file": "content-catalog/new-goals/province-data.csv",
        "badge": "تقسیمات کشوری ۱۴۰۴ | ۳۱ استان",
        "title": "پرشهرستان‌ترین استان‌های ایران",
        "subtitle": "رتبه‌بندی استان‌ها بر پایه تعداد شهرستان‌های مصوب تا سال ۱۴۰۴",
        "source": "منبع: پایگاه داده تقسیمات کشوری سرزمین آریان (۱۴۰۴)",
        "gap_note": f"{r5[0][2]['name_fa']} با {r5[0][2]['counties_1404']} شهرستان گسترده‌ترین شبکه اداری کشور را دارد",
        "palette": {"bg1": "#09142b", "bg2": "#132952", "card": "#0e2042", "text": "#f1f6ff", "muted": "#b8d0f5", "accent": "#38bdf8", "accent2": "#fbbf24", "stroke": "#264880"},
        "items": [{"rank": rk, "tied": t, "name": r["name_fa"], "value": int(r["counties_1404"]), "display": f"{int(r['counties_1404'])} شهرستان"} for rk, t, r in r5],
    })

    # 2. RNK-022 — Highest low-3-deciles share (county-welfare.csv, all 428 counties, no floor!)
    r22 = comp_rank(cw_rows, lambda x: r_dec(x["low3_deciles_pct"], 1), desc=True, limit=10)
    articles.append({
        "id": "RNK-022", "layout": "hero_bars", "theme": "dark", "font": "Vazirmatn", "icon": "scale",
        "data_file": "content-catalog/new-goals/county-welfare.csv",
        "badge": "توزیع رفاه | ۴۲۸ شهرستان کشور",
        "title": "بیشترین تمرکز دهک‌های کم‌درآمد",
        "subtitle": "۱۰ شهرستان با بالاترین سهم خانوارها در سه دهک پایین درآمدی",
        "source": "منبع: پایگاه رفاه شهرستانی سرزمین آریان (۴۲۸ شهرستان)",
        "hero_label": "بالاترین سهم", "hero_name": r22[0][2]["county_fa"],
        "hero_value": f"{r_dec(r22[0][2]['low3_deciles_pct'], 1):.1f}%", "hero_unit": "در سه دهک پایین درآمدی",
        "palette": {"bg1": "#1c0b1d", "bg2": "#331436", "card": "#28102b", "text": "#fdf4ff", "muted": "#e9c5f0", "accent": "#e879f9", "accent2": "#fb7185", "stroke": "#5c2461"},
        "items": [{"rank": rk, "tied": t, "name": r["county_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": r_dec(r["low3_deciles_pct"], 1), "display": f"{r_dec(r['low3_deciles_pct'], 1):.1f}%"} for rk, t, r in r22],
    })

    # 3. RNK-023 — Richest provinces without oil (gdp_per_head_no_oil_1402)
    r23 = sorted(prov_rows, key=lambda x: float(x["gdp_per_head_no_oil_1402"]), reverse=True)[:10]
    articles.append({
        "id": "RNK-023", "layout": "hero_bars", "theme": "light", "font": "Yekan", "icon": "money",
        "data_file": "content-catalog/new-goals/province-data.csv",
        "badge": "تولید ناخالص غیرنفتی ۱۴۰۲ | ۳۱ استان",
        "title": "ثروتمندترین استان‌های ایران بدون نفت",
        "subtitle": "سرانه تولید ناخالص داخلی بدون نفت (میلیون تومان به ازای هر نفر)",
        "source": "منبع: حساب‌های منطقه‌ای ایران (سال ۱۴۰۲ | پایگاه داده سرزمین آریان)",
        "hero_label": "رتبه نخست غیرنفتی", "hero_name": r23[0]["name_fa"],
        "hero_value": f"{r_dec(r23[0]['gdp_per_head_no_oil_1402'], 1):.1f}", "hero_unit": "میلیون تومان سرانه",
        "palette": {"bg1": "#eefbf3", "bg2": "#d7f2e3", "card": "#ffffff", "text": "#0c281c", "muted": "#2f6049", "accent": "#059669", "accent2": "#0284c7", "stroke": "#b7e4cc"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["gdp_per_head_no_oil_1402"], 1), "display": f"{r_dec(r['gdp_per_head_no_oil_1402'], 1):.1f}"} for i, r in enumerate(r23)],
    })

    # 4. RNK-024 — Oil gap (gdp_per_head_1402 - gdp_per_head_no_oil_1402)
    gap_rows = sorted(
        [{"name_fa": r["name_fa"], "total": float(r["gdp_per_head_1402"]), "no_oil": float(r["gdp_per_head_no_oil_1402"]), "gap": r_dec(float(r["gdp_per_head_1402"]) - float(r["gdp_per_head_no_oil_1402"]), 1)} for r in prov_rows],
        key=lambda x: x["gap"], reverse=True
    )[:8]
    articles.append({
        "id": "RNK-024", "layout": "stepped_bars", "theme": "dark", "font": "Vazirmatn", "icon": "trend",
        "data_file": "content-catalog/new-goals/province-data.csv",
        "badge": "وابستگی نفتی ۱۴۰۲ | ۳۱ استان",
        "title": "بزرگ‌ترین شکاف نفتی اقتصاد استان‌ها",
        "subtitle": "اختلاف سرانه تولید ناخالص با نفت و بدون نفت (میلیون تومان)",
        "source": "منبع: حساب‌های منطقه‌ای ۱۴۰۲ (پایگاه داده سرزمین آریان)",
        "gap_note": f"{gap_rows[0]['name_fa']} با {gap_rows[0]['gap']:.1f} میلیون تومان بیشترین اختلاف نفتی را دارد",
        "palette": {"bg1": "#191206", "bg2": "#2e210b", "card": "#241908", "text": "#fef9ec", "muted": "#e8d1a0", "accent": "#f59e0b", "accent2": "#38bdf8", "stroke": "#5c4217"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "value": r["gap"], "display": f"{r['gap']:.1f} میلیون"} for i, r in enumerate(gap_rows)],
    })

    # 5. RNK-025 — Highest top-decile share (county-welfare.csv: top_decile_pct)
    r25 = comp_rank(cw_rows, lambda x: r_dec(x["top_decile_pct"], 1), desc=True, limit=10)
    articles.append({
        "id": "RNK-025", "layout": "pill_grid", "theme": "dark", "font": "Yekan", "icon": "star",
        "data_file": "content-catalog/new-goals/county-welfare.csv",
        "badge": "دهک دهم درآمدی | ۴۲۸ شهرستان",
        "title": "بیشترین سهم دهک ثروتمند در شهرستان‌ها",
        "subtitle": "۱۰ شهرستان با بالاترین درصد خانوار در بالاترین دهک درآمدی کشور",
        "source": "منبع: پایگاه داده رفاه شهرستانی سرزمین آریان (۴۲۸ شهرستان)",
        "gap_note": f"{r25[0][2]['county_fa']} با {r_dec(r25[0][2]['top_decile_pct'], 1):.1f} درصد پیشتاز دهک دهم است",
        "palette": {"bg1": "#0a1920", "bg2": "#122f3c", "card": "#0e2530", "text": "#eefaff", "muted": "#b2dbe8", "accent": "#22d3ee", "accent2": "#fbbf24", "stroke": "#215368"},
        "items": [{"rank": rk, "tied": t, "name": r["county_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": r_dec(r["top_decile_pct"], 1), "display": f"{r_dec(r['top_decile_pct'], 1):.1f}%"} for rk, t, r in r25],
    })

    # 6. RNK-027 — HDI 2023 (top 5 vs bottom 5, exact canonical competition rank from top)
    r27_all = comp_rank(prov_rows, lambda x: r_dec(x["hdi_2023"], 3), desc=True, limit=31)
    r27_top = r27_all[:5]
    r27_bot = list(reversed(r27_all[-5:]))
    r27 = [r for _, _, r in r27_all]
    articles.append({
        "id": "RNK-027", "layout": "split_versus", "theme": "light", "font": "Vazirmatn", "icon": "trend",
        "data_file": "content-catalog/new-goals/province-data.csv",
        "badge": "توسعه انسانی ۲۰۲۳ | ۳۱ استان",
        "title": "رتبه‌بندی استان‌ها در توسعه انسانی (HDI)",
        "subtitle": "مقایسه ۵ استان صدرنشین و ۵ استان پایین جدول در شاخص جهانی HDI",
        "source": "منبع: شاخص توسعه انسانی زیرملی (۲۰۲۳ | پایگاه سرزمین آریان)",
        "left_label": "بالاترین توسعه انسانی", "right_label": "پایین‌ترین توسعه انسانی",
        "gap_note": f"فاصله {r27[0]['name_fa']} ({r27[0]['hdi_2023']}) تا {r27[-1]['name_fa']} ({r27[-1]['hdi_2023']}): {r_dec(float(r27[0]['hdi_2023']) - float(r27[-1]['hdi_2023']), 3):.3f} امتیاز",
        "palette": {"bg1": "#f0f4ff", "bg2": "#dde6ff", "card": "#ffffff", "text": "#0f172a", "muted": "#3f4f73", "accent": "#2563eb", "accent2": "#e11d48", "stroke": "#c0cff5"},
        "top_items": [{"rank": rk, "tied": t, "name": r["name_fa"], "value": float(r["hdi_2023"]), "display": f"{float(r['hdi_2023']):.3f}"} for rk, t, r in r27_top],
        "bottom_items": [{"rank": rk, "tied": t, "name": r["name_fa"], "value": float(r["hdi_2023"]), "display": f"{float(r['hdi_2023']):.3f}"} for rk, t, r in r27_bot],
    })

    # 7. RNK-028 — Inflation 1405 Q2 (highest vs lowest 5)
    r28 = sorted(prov_rows, key=lambda x: float(x["inflation_1405_q2"]), reverse=True)
    articles.append({
        "id": "RNK-028", "layout": "split_versus", "theme": "dark", "font": "Vazirmatn", "icon": "scale",
        "data_file": "content-catalog/new-goals/province-data.csv",
        "badge": "تورم استانی ۱۴۰۵ | ۳۱ استان",
        "title": "پرتورم‌ترین و کم‌تورم‌ترین استان‌های ایران",
        "subtitle": "مقایسه ۵ استان با بیشترین و کمترین نرخ تورم (تابستان ۱۴۰۵)",
        "source": "منبع: گزارش تورم استانی تابستان ۱۴۰۵ (پایگاه سرزمین آریان)",
        "left_label": "بیشترین تورم", "right_label": "کمترین تورم",
        "gap_note": f"شکاف تورمی: {r28[0]['name_fa']} ({r28[0]['inflation_1405_q2']} درصد) در برابر {r28[-1]['name_fa']} ({r28[-1]['inflation_1405_q2']} درصد)",
        "palette": {"bg1": "#1e0d12", "bg2": "#36141e", "card": "#291017", "text": "#fff1f2", "muted": "#f0c2cc", "accent": "#fb7185", "accent2": "#34d399", "stroke": "#612535"},
        "top_items": [{"rank": i + 1, "name": r["name_fa"], "value": float(r["inflation_1405_q2"]), "display": f"{float(r['inflation_1405_q2']):.1f}%"} for i, r in enumerate(r28[:5])],
        "bottom_items": [{"rank": 31 - i, "name": r["name_fa"], "value": float(r["inflation_1405_q2"]), "display": f"{float(r['inflation_1405_q2']):.1f}%"} for i, r in enumerate(reversed(r28[-5:]))],
    })

    # 8. RNK-046 — Youth-adult literacy 10-49 (literacy_10_49_1400)
    r46 = comp_rank(prov_rows, lambda x: r_dec(x["literacy_10_49_1400"], 1), desc=True, limit=10)
    articles.append({
        "id": "RNK-046", "layout": "pill_grid", "theme": "light", "font": "Vazirmatn", "icon": "star",
        "data_file": "content-catalog/new-goals/province-data.csv",
        "badge": "سواد گروه سنی ۱۰ تا ۴۹ سال | ۳۱ استان",
        "title": "باسوادترین استان‌های ایران (۱۴۰۰)",
        "subtitle": "۱۰ استان پیشتاز در نرخ سواد جمعیت فعال و جوان ۱۰ تا ۴۹ سال",
        "source": "منبع: پایگاه داده سواد استانی سرزمین آریان (۱۴۰۰)",
        "gap_note": f"استان‌های صدرنشین ایران از مرز {r_dec(r46[0][2]['literacy_10_49_1400'], 1):.1f} درصد سواد گذشته‌اند",
        "palette": {"bg1": "#f5f3ff", "bg2": "#e5deff", "card": "#ffffff", "text": "#1e1b4b", "muted": "#4c4680", "accent": "#7c3aed", "accent2": "#0d9488", "stroke": "#ccc4f2"},
        "items": [{"rank": rk, "tied": t, "name": r["name_fa"], "value": r_dec(r["literacy_10_49_1400"], 1), "display": f"{r_dec(r['literacy_10_49_1400'], 1):.1f}%"} for rk, t, r in r46],
    })

    # 9. RNK-059 — Solar power potential (top 5 vs bottom 5 daily kWh/m2)
    r59 = sorted(load_json("annual_solar_kwh_m2_province.json"), key=lambda x: float(x["value"]), reverse=True)
    articles.append({
        "id": "RNK-059", "layout": "vertical_cols", "theme": "dark", "font": "Yekan", "icon": "sun",
        "data_file": "irangeo/data/out/annual_solar_kwh_m2_province.json",
        "badge": "انرژی خورشیدی | تابش روزانه",
        "title": "۱۰ استان برتر برای نیروگاه خورشیدی",
        "subtitle": "میانگین تابش روزانه خورشید (کیلووات‌ساعت بر مترمربع)",
        "source": "منبع: NASA POWER | پایگاه داده اقلیمی ایران‌ژئو",
        "gap_note": f"{r59[0]['name_fa']} با {r_dec(r59[0]['value'], 2):.2f} کیلووات‌ساعت در مترمربع صدرنشین تابش است",
        "palette": {"bg1": "#1a1308", "bg2": "#33240c", "card": "#261b0a", "text": "#fffbeb", "muted": "#f2daa0", "accent": "#fbbf24", "accent2": "#fb923c", "stroke": "#5e4318"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["value"], 2), "display": f"{r_dec(r['value'], 2):.2f}"} for i, r in enumerate(r59[:10])],
    })

    # 10. RNK-065 — Farthest counties from their OWN province capital
    r65 = sorted([x for x in load_json("distance_to_capital_km_county.json") if x.get("value") is not None], key=lambda x: float(x["value"]), reverse=True)[:10]
    articles.append({
        "id": "RNK-065", "layout": "hero_bars", "theme": "dark", "font": "Vazirmatn", "icon": "map",
        "data_file": "irangeo/data/out/distance_to_capital_km_county.json",
        "badge": "فاصله تا مرکز استان | ۴۸۳ شهرستان",
        "title": "دورافتاده‌ترین شهرستان‌ها از مرکز استان",
        "subtitle": "۱۰ رکورددار فاصله هوایی از مرکز استان خود (کیلومتر)",
        "source": "منبع: محاسبه ژئودزیک پایگاه داده ایران‌ژئو (۴۸۳ شهرستان)",
        "hero_label": "بیشترین فاصله", "hero_name": r65[0]["name_fa"],
        "hero_value": f"{int(round(float(r65[0]['value']))):,}", "hero_unit": "کیلومتر تا مرکز استان",
        "palette": {"bg1": "#0b1a1c", "bg2": "#133136", "card": "#0f2529", "text": "#f0fdfa", "muted": "#aedbd5", "accent": "#2dd4bf", "accent2": "#facc15", "stroke": "#22535c"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": int(round(float(r["value"]))), "display": f"{int(round(float(r['value']))):,} کیلومتر"} for i, r in enumerate(r65)],
    })

    # 11. RNK-068 — Northernmost vs Southernmost counties (latitude_deg_county.json)
    r68 = sorted([x for x in load_json("latitude_deg_county.json") if x.get("value") is not None], key=lambda x: float(x["value"]), reverse=True)
    articles.append({
        "id": "RNK-068", "layout": "split_versus", "theme": "light", "font": "Vazirmatn", "icon": "map",
        "data_file": "irangeo/data/out/latitude_deg_county.json",
        "badge": "عرض جغرافیایی | ۴۸۳ شهرستان",
        "title": "شمالی‌ترین و جنوبی‌ترین شهرستان‌های ایران",
        "subtitle": "مقایسه ۵ نقطه بالایی و ۵ نقطه پایینی کشور بر پایه عرض جغرافیایی",
        "source": "منبع: مختصات رسمی پایگاه داده ایران‌ژئو (درجه شمالی)",
        "left_label": "شمالی‌ترین شهرستان‌ها", "right_label": "جنوبی‌ترین شهرستان‌ها",
        "gap_note": f"گستره شمالی–جنوبی کشور: {r_dec(float(r68[0]['value']) - float(r68[-1]['value']), 2):.2f} درجه عرض جغرافیایی",
        "palette": {"bg1": "#f0f9ff", "bg2": "#d8efff", "card": "#ffffff", "text": "#0c2238", "muted": "#3b5f80", "accent": "#0284c7", "accent2": "#ea580c", "stroke": "#b5dcf5"},
        "top_items": [{"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["value"], 2), "display": f"{r_dec(r['value'], 2):.2f}°N"} for i, r in enumerate(r68[:5])],
        "bottom_items": [{"rank": 483 - i, "name": r["name_fa"], "value": r_dec(r["value"], 2), "display": f"{r_dec(r['value'], 2):.2f}°N"} for i, r in enumerate(reversed(r68[-5:]))],
    })

    # 12. RNK-070 — Unique license plate codes per province
    ptxt = (ROOT / "wp-content/themes/sarzaminaryan-child/data/county-plates.php").read_text(encoding="utf-8")
    pcodes = defaultdict(set)
    for line in ptxt.splitlines():
        m = re.search(r"=>\s*'([^']+)'[^/]*//\s*[^(]+\(([a-z0-9-]+)\)", line)
        if m:
            for c in re.findall(r"[۰-۹\d]+", m.group(1)):
                pcodes[m.group(2)].add(c)
    p70 = comp_rank([{"name_fa": prov_fa.get(slug, slug), "value": len(cs)} for slug, cs in pcodes.items()], lambda x: x["value"], desc=True, limit=10)
    articles.append({
        "id": "RNK-070", "layout": "podium_list", "theme": "dark", "font": "Vazirmatn", "icon": "shield",
        "data_file": "irangeo/data/out/county_count_1395_province.json",
        "badge": "پلاک خودروها | ۳۱ استان کشور",
        "title": "رکوردداران تعداد کد پلاک در ایران",
        "subtitle": "استان‌هایی با بیشترین کد عددی پلاک خودروی شخصی ثبت‌شده",
        "source": "منبع: پایگاه داده کدهای پلاک سرزمین آریان (county-plates.php)",
        "gap_note": f"{p70[0][2]['name_fa']} با {p70[0][2]['value']} کد عددی پلاک پیشتاز بلامنازع کشور است",
        "palette": {"bg1": "#111827", "bg2": "#1f2b42", "card": "#172033", "text": "#f8fafc", "muted": "#c2cde0", "accent": "#60a5fa", "accent2": "#f472b6", "stroke": "#334566"},
        "items": [{"rank": rk, "tied": t, "name": r["name_fa"], "value": r["value"], "display": f"{r['value']} کد"} for rk, t, r in p70],
    })

    # 13. RNK-073 — UNESCO Biosphere Reserves by province (all 12 provinces with >=1)
    bio_all = [r for r in load_json("unesco_biosphere_count_province.json") if int(round(float(r["value"]))) > 0]
    r73 = comp_rank(bio_all, lambda x: int(round(float(x["value"]))), desc=True, limit=10)
    articles.append({
        "id": "RNK-073", "layout": "pill_grid", "theme": "dark", "font": "Vazirmatn", "icon": "leaf",
        "data_file": "irangeo/data/out/unesco_biosphere_count_province.json",
        "badge": "ذخیره‌گاه‌های زیست‌کره یونسکو | ۱۲ استان",
        "title": "استان‌های میزبان زیست‌کره یونسکو",
        "subtitle": "۱۲ استان ایران دارای ذخیره‌گاه طبیعی ثبت‌شده در برنامه یونسکو",
        "source": "منبع: فهرست ذخیره‌گاه‌های زیست‌کره یونسکو (پایگاه ایران‌ژئو)",
        "gap_note": "هرمزگان و سمنان هر کدام با ۲ ذخیره‌گاه زیست‌کره مشترکاً در صدرند",
        "palette": {"bg1": "#081f17", "bg2": "#103a2c", "card": "#0b2b20", "text": "#ecfdf5", "muted": "#a7e0c9", "accent": "#34d399", "accent2": "#a3e635", "stroke": "#1c5e47"},
        "items": [{"rank": rk, "tied": t, "name": r["name_fa"], "value": int(round(float(r["value"]))), "display": f"{int(round(float(r['value'])))} ذخیره‌گاه"} for rk, t, r in r73],
    })

    # 14. RNK-081 — Medical hub cities (medical-cities.csv, all 9 cities)
    r81 = sorted(med_rows, key=lambda x: int(x["medical_members"]), reverse=True)
    articles.append({
        "id": "RNK-081", "layout": "stepped_bars", "theme": "light", "font": "Vazirmatn", "icon": "heart",
        "data_file": "content-catalog/new-goals/medical-cities.csv",
        "badge": "قطب‌های درمانی کشور | دی ۱۴۰۵",
        "title": "۹ قطب بزرگ پزشکی ایران",
        "subtitle": "تعداد اعضای ثبت‌شده سازمان نظام پزشکی در کلان‌شهرهای درمانی",
        "source": "منبع: آمار اعضای نظام پزشکی (دی ۱۴۰۵ | پایگاه سرزمین آریان)",
        "gap_note": f"تهران با {int(r81[0]['medical_members']):,} عضو و {r81[0]['hospitals']} بیمارستان قطب نخست است",
        "palette": {"bg1": "#fff5f7", "bg2": "#ffe1e8", "card": "#ffffff", "text": "#310d1b", "muted": "#75384c", "accent": "#e11d48", "accent2": "#0284c7", "stroke": "#f5bdca"},
        "items": [{"rank": i + 1, "name": r["city_fa"], "sub": f"{r['hospitals']} بیمارستان" if r["hospitals"].strip() else "", "value": int(r["medical_members"]), "display": f"{int(r['medical_members']):,}"} for i, r in enumerate(r81)],
    })

    # 15. RNK-082 — Total doctors by province (doctors_1405)
    r82 = sorted(prov_rows, key=lambda x: int(x["doctors_1405"]), reverse=True)[:10]
    articles.append({
        "id": "RNK-082", "layout": "vertical_cols", "theme": "light", "font": "Yekan", "icon": "heart",
        "data_file": "content-catalog/new-goals/province-data.csv",
        "badge": "پزشکان کشور ۱۴۰۵ | ۳۱ استان",
        "title": "۱۰ استان با بیشترین تعداد پزشک",
        "subtitle": "مجموع پزشکان شاغل در استان‌های پرجمعیت و درمانی کشور",
        "source": "منبع: پایگاه داده سلامت سرزمین آریان (۱۴۰۵)",
        "gap_note": f"{r82[0]['name_fa']} با {int(r82[0]['doctors_1405']):,} پزشک بیشترین تمرکز کادر درمان را دارد",
        "palette": {"bg1": "#f0fdfa", "bg2": "#d1f7f0", "card": "#ffffff", "text": "#0b2e29", "muted": "#2d665d", "accent": "#0d9488", "accent2": "#2563eb", "stroke": "#aee8de"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "value": int(r["doctors_1405"]), "display": f"{int(r['doctors_1405']):,}"} for i, r in enumerate(r82)],
    })

    # 16. RNK-083 — Doctors per 10k residents (top 5 vs bottom 5)
    r83 = sorted(prov_rows, key=lambda x: float(x["doctors_per_10k_1405"]), reverse=True)
    articles.append({
        "id": "RNK-083", "layout": "split_versus", "theme": "dark", "font": "Vazirmatn", "icon": "heart",
        "data_file": "content-catalog/new-goals/province-data.csv",
        "badge": "سرانه پزشک ۱۴۰۵ | هر ۱۰ هزار نفر",
        "title": "بیشترین و کمترین سرانه پزشک در ایران",
        "subtitle": "تعداد پزشک به ازای هر ۱۰ هزار نفر جمعیت در ۵ استان برتر و پایین",
        "source": "منبع: پایگاه داده سلامت سرزمین آریان (۱۴۰۵)",
        "left_label": "بالاترین سرانه پزشک", "right_label": "کمترین سرانه پزشک",
        "gap_note": f"شکاف {r_dec(float(r83[0]['doctors_per_10k_1405']) / float(r83[-1]['doctors_per_10k_1405']), 1):.1f} برابری بین {r83[0]['name_fa']} و {r83[-1]['name_fa']}",
        "palette": {"bg1": "#0a1628", "bg2": "#122a4d", "card": "#0e203b", "text": "#f0f9ff", "muted": "#b2d0eb", "accent": "#38bdf8", "accent2": "#fb7185", "stroke": "#234678"},
        "top_items": [{"rank": i + 1, "name": r["name_fa"], "value": float(r["doctors_per_10k_1405"]), "display": f"{float(r['doctors_per_10k_1405']):.1f}"} for i, r in enumerate(r83[:5])],
        "bottom_items": [{"rank": 31 - i, "name": r["name_fa"], "value": float(r["doctors_per_10k_1405"]), "display": f"{float(r['doctors_per_10k_1405']):.1f}"} for i, r in enumerate(reversed(r83[-5:]))],
    })

    # 17. RNK-092 — Football clubs by province (123 clubs!)
    fc_cnt = Counter(r["province_slug"] for r in fc_rows if r.get("province_slug"))
    r92 = comp_rank([{"name_fa": prov_fa.get(slug, slug), "value": cnt} for slug, cnt in fc_cnt.items()], lambda x: x["value"], desc=True, limit=10)
    articles.append({
        "id": "RNK-092", "layout": "podium_list", "theme": "dark", "font": "Yekan", "icon": "trophy",
        "data_file": "content-catalog/new-goals/football-clubs.csv",
        "badge": "فوتبال ایران ۱۴۰۵ | ۱۲۳ باشگاه",
        "title": "بزرگ‌ترین قطب‌های باشگاهی فوتبال ایران",
        "subtitle": "۱۰ استان دارای بیشترین باشگاه ثبت‌شده و تاریخی فوتبال کشور",
        "source": "منبع: پایگاه داده ۱۲۳ باشگاه فوتبال سرزمین آریان (فصل ۱۴۰۵–۰۶)",
        "gap_note": f"{r92[0][2]['name_fa']} ({r92[0][2]['value']}) و {r92[1][2]['name_fa']} ({r92[1][2]['value']}) دو قطب اصلی فوتبال کشورند",
        "palette": {"bg1": "#0b1e10", "bg2": "#14381e", "card": "#0f2b17", "text": "#f0fdf4", "muted": "#b2e3be", "accent": "#4ade80", "accent2": "#facc15", "stroke": "#245932"},
        "items": [{"rank": rk, "tied": t, "name": r["name_fa"], "value": r["value"], "display": f"{r['value']} باشگاه"} for rk, t, r in r92],
    })

    # 18. RNK-095 — Highest SIS county (429 counties)
    r95 = sorted(load_json("sis_county.json"), key=lambda x: float(x["value"]), reverse=True)[:10]
    articles.append({
        "id": "RNK-095", "layout": "pill_grid", "theme": "dark", "font": "Vazirmatn", "icon": "star",
        "data_file": "irangeo/data/out/sis_county.json",
        "badge": "شاخص ترکیبی SIS | ۴۲۹ شهرستان",
        "title": "برترین شهرستان‌های ایران در شاخص SIS",
        "subtitle": "۱۰ شهرستان پیشرو در شاخص ترکیبی اقتصاد، آموزش، جمعیت و زنان (از ۱۰۰)",
        "source": "منبع: شاخص ترکیبی اختصاصی سرزمین آریان (SIS | ۴۲۹ شهرستان)",
        "gap_note": f"{r95[0]['name_fa']} با امتیاز {r_dec(r95[0]['value'], 1):.1f} صدرنشین شهرستان‌های کشور است",
        "palette": {"bg1": "#150e2b", "bg2": "#281c52", "card": "#1d143d", "text": "#f5f3ff", "muted": "#cbbff5", "accent": "#a78bfa", "accent2": "#38bdf8", "stroke": "#443282"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}"} for i, r in enumerate(r95)],
    })

    # 19. RNK-096 — Lowest SIS county (429 counties)
    r96 = sorted(load_json("sis_county.json"), key=lambda x: float(x["value"]))[:10]
    articles.append({
        "id": "RNK-096", "layout": "hero_bars", "theme": "light", "font": "Vazirmatn", "icon": "scale",
        "data_file": "irangeo/data/out/sis_county.json",
        "badge": "شاخص ترکیبی SIS | ۴۲۹ شهرستان",
        "title": "شهرستان‌های نیازمند توجه در شاخص SIS",
        "subtitle": "۱۰ شهرستان دارای پایین‌ترین امتیاز در شاخص ترکیبی سرزمین آریان (از ۱۰۰)",
        "source": "منبع: شاخص ترکیبی اختصاصی سرزمین آریان (SIS | ۴۲۹ شهرستان)",
        "hero_label": "کمترین امتیاز", "hero_name": r96[0]["name_fa"],
        "hero_value": f"{r_dec(r96[0]['value'], 1):.1f}", "hero_unit": "امتیاز از ۱۰۰",
        "palette": {"bg1": "#fff8f1", "bg2": "#ffead5", "card": "#ffffff", "text": "#2c1705", "muted": "#6e4724", "accent": "#ea580c", "accent2": "#0284c7", "stroke": "#f5cfa8"},
        "items": [{"rank": 429 - i, "name": r["name_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}"} for i, r in enumerate(r96)],
    })

    # 20. RNK-097 — SIS Province top 5 vs bottom 5 (31 provinces)
    r97 = sorted(load_json("sis_province.json"), key=lambda x: float(x["value"]), reverse=True)
    articles.append({
        "id": "RNK-097", "layout": "split_versus", "theme": "dark", "font": "Vazirmatn", "icon": "trophy",
        "data_file": "irangeo/data/out/sis_province.json",
        "badge": "شاخص ترکیبی SIS | ۳۱ استان کشور",
        "title": "برترین و ضعیف‌ترین استان‌ها در شاخص SIS",
        "subtitle": "مقایسه ۵ استان صدرنشین و ۵ استان پایین جدول در امتیاز ترکیبی (از ۱۰۰)",
        "source": "منبع: شاخص ترکیبی اختصاصی سرزمین آریان (SIS | ۳۱ استان)",
        "left_label": "۵ استان صدرنشین", "right_label": "۵ استان پایین جدول",
        "gap_note": f"شکاف {r97[0]['name_fa']} ({r_dec(r97[0]['value'], 1):.1f}) تا {r97[-1]['name_fa']} ({r_dec(r97[-1]['value'], 1):.1f}): {r_dec(float(r97[0]['value']) - float(r97[-1]['value']), 1):.1f} امتیاز",
        "palette": {"bg1": "#0c1221", "bg2": "#172442", "card": "#111b33", "text": "#f8fafc", "muted": "#b8c8e8", "accent": "#38bdf8", "accent2": "#fb923c", "stroke": "#2a3f6e"},
        "top_items": [{"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}"} for i, r in enumerate(r97[:5])],
        "bottom_items": [{"rank": 31 - i, "name": r["name_fa"], "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}"} for i, r in enumerate(reversed(r97[-5:]))],
    })

    OUT.write_text(json.dumps({"batch": "batch-4", "style": "glass3d", "count": len(articles), "articles": articles}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT} ({len(articles)} verified Batch 4 articles)")

if __name__ == "__main__":
    main()

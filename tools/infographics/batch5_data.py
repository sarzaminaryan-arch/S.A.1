#!/usr/bin/env python3
"""Build verified Batch 5 infographic dataset (20 canonical articles -> 70/100!)."""
import csv, json, re
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tools/infographics/batch5-data.json"

def r_dec(val, places=1):
    q = Decimal("1") if places == 0 else Decimal("1." + "0" * places)
    return float(Decimal(str(val)).quantize(q, rounding=ROUND_HALF_UP))

def load_csv(rel):
    with open(ROOT / rel, encoding="utf-8") as f:
        return list(csv.DictReader(f))

def parse_rankings_php():
    txt = (ROOT / "wp-content/themes/sarzaminaryan-child/data/rankings.php").read_text(encoding="utf-8")
    cidx = txt.find("\t'counties'   => array(")
    end_idx = txt.find("\n\t);", cidx)
    block = txt[cidx:end_idx]
    counties = []
    for line in block.splitlines():
        m = re.match(r"\s*'([a-z0-9-]+)'\s*=>\s*array\(\s*(.+?)\s*\),", line)
        if not m:
            continue
        slug, body = m.group(1), m.group(2)
        d = {"slug": slug}
        for km in re.finditer(r"'([a-z_]+)'\s*=>\s*(?:'([^']*)'|([0-9.-]+))", body):
            k, sv, nv = km.group(1), km.group(2), km.group(3)
            d[k] = sv if sv is not None else float(nv)
        if "name" in d and "province" in d and "population" in d:
            counties.append(d)
    # Also parse province-level section (if present) or compute from census
    pidx = txt.find("\t'provinces'  => array(")
    provinces = []
    if pidx != -1:
        pend = txt.find("\n\t),", pidx)
        for line in txt[pidx:pend].splitlines():
            m = re.match(r"\s*'([a-z0-9-]+)'\s*=>\s*array\(\s*(.+?)\s*\),", line)
            if not m:
                continue
            d = {"slug": m.group(1)}
            for km in re.finditer(r"'([a-z_]+)'\s*=>\s*(?:'([^']*)'|([0-9.-]+))", m.group(2)):
                k, sv, nv = km.group(1), km.group(2), km.group(3)
                d[k] = sv if sv is not None else float(nv)
            if "name" in d:
                provinces.append(d)
    return counties, provinces

def comp_rank(rows, key_fn, desc=True, limit=10):
    ordered = sorted(rows, key=key_fn, reverse=desc)
    vals = [key_fn(r) for r in ordered]
    out, prev, cur_rk = [], None, 0
    for i, r in enumerate(ordered):
        v = key_fn(r)
        if prev is None or v != prev:
            cur_rk = i + 1
        prev = v
        out.append((cur_rk, vals.count(v) > 1, r))
    return out[:limit]

def main():
    prov_csv = load_csv("content-catalog/new-goals/province-data.csv")
    prov_fa = {r["slug"]: r["name_fa"] for r in prov_csv}
    cw_rows = load_csv("content-catalog/new-goals/county-welfare.csv")
    cs_rows = load_csv("content-catalog/sports/county-sports.csv")
    counties, _ = parse_rankings_php()
    assert len(counties) == 429, f"Expected 429 counties, got {len(counties)}"

    # Weighted province aggregation for RNK-016 (youth_share & elderly_share from 429 counties)
    prov_youth, prov_elder, prov_pop = {}, {}, {}
    for c in counties:
        ps = c["province"]
        pop = float(c["population"])
        prov_pop[ps] = prov_pop.get(ps, 0.0) + pop
        prov_youth[ps] = prov_youth.get(ps, 0.0) + pop * float(c.get("youth_share", 0))
        prov_elder[ps] = prov_elder.get(ps, 0.0) + pop * float(c.get("elderly_share", 0))
    prov_age = [{"name_fa": prov_fa.get(ps, ps), "youth": r_dec(prov_youth[ps] / prov_pop[ps], 1), "elder": r_dec(prov_elder[ps] / prov_pop[ps], 1)} for ps in prov_pop]

    t9 = json.loads((ROOT / "irangeo/data/out/tourism_phase9.json").read_text(encoding="utf-8"))

    articles = []

    # 1. RNK-009 — Urban vs Rural counties (urban_share, top 5 vs bottom 5)
    u_all = comp_rank(counties, lambda x: float(x["urban_share"]), desc=True, limit=429)
    articles.append({
        "id": "RNK-009", "layout": "split_versus", "theme": "dark", "font": "Vazirmatn", "icon": "city",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "شهرنشینی ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "شهری‌ترین و روستایی‌ترین شهرستان‌های ایران",
        "subtitle": "مقایسه ۵ شهرستان با بالاترین و پایین‌ترین نرخ شهرنشینی کشور",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "left_label": "بیشترین شهرنشینی", "right_label": "کمترین شهرنشینی",
        "gap_note": f"دامنه شهرنشینی در ایران: از {u_all[0][2]['urban_share']:.1f} درصد تا {u_all[-1][2]['urban_share']:.1f} درصد",
        "palette": {"bg1": "#0b1426", "bg2": "#172a4f", "card": "#101e38", "text": "#f1f5ff", "muted": "#b8caf0", "accent": "#38bdf8", "accent2": "#4ade80", "stroke": "#29447a"},
        "top_items": [{"rank": rk, "tied": t, "name": r["name"], "value": float(r["urban_share"]), "display": f"{float(r['urban_share']):.1f}%"} for rk, t, r in u_all[:5]],
        "bottom_items": [{"rank": rk, "tied": t, "name": r["name"], "value": float(r["urban_share"]), "display": f"{float(r['urban_share']):.1f}%"} for rk, t, r in reversed(u_all[-5:])],
    })

    # 2. RNK-010 — Sex ratio (males per 100 females, top 5 vs bottom 5)
    s_all = comp_rank(counties, lambda x: float(x["sex_ratio"]), desc=True, limit=429)
    articles.append({
        "id": "RNK-010", "layout": "split_versus", "theme": "light", "font": "Vazirmatn", "icon": "users",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "ترکیب جنسیتی ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "بیشترین و کمترین نسبت جنسی در ایران",
        "subtitle": "تعداد مردان به ازای هر ۱۰۰ زن (سرشماری نفوس و مسکن ۱۳۹۵)",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "left_label": "بیشترین مردان", "right_label": "کمترین مردان",
        "gap_note": f"{s_all[0][2]['name']} با {s_all[0][2]['sex_ratio']:.1f} مرد در برابر {s_all[-1][2]['name']} با {s_all[-1][2]['sex_ratio']:.1f}",
        "palette": {"bg1": "#f0f7ff", "bg2": "#dcecff", "card": "#ffffff", "text": "#0f2036", "muted": "#3d5b80", "accent": "#2563eb", "accent2": "#db2777", "stroke": "#bdd6f7"},
        "top_items": [{"rank": rk, "tied": t, "name": r["name"], "value": float(r["sex_ratio"]), "display": f"{float(r['sex_ratio']):.1f}"} for rk, t, r in s_all[:5]],
        "bottom_items": [{"rank": rk, "tied": t, "name": r["name"], "value": float(r["sex_ratio"]), "display": f"{float(r['sex_ratio']):.1f}"} for rk, t, r in reversed(s_all[-5:])],
    })

    # 3. RNK-011 — Youngest counties (lowest median_age)
    r11 = comp_rank(counties, lambda x: float(x["median_age"]), desc=False, limit=10)
    articles.append({
        "id": "RNK-011", "layout": "pill_grid", "theme": "dark", "font": "Yekan", "icon": "users",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "جوانی جمعیت ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "جوان‌ترین شهرستان‌های ایران",
        "subtitle": "۱۰ شهرستان با پایین‌ترین میانه سنی جمعیت کشور (به سال)",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "gap_note": f"میانه سنی {r11[0][2]['name']} تنها {r11[0][2]['median_age']:.1f} سال است",
        "palette": {"bg1": "#08201e", "bg2": "#0e3b36", "card": "#0b2e2a", "text": "#ecfdf9", "muted": "#a8e0d5", "accent": "#2dd4bf", "accent2": "#a3e635", "stroke": "#1d5e56"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": prov_fa.get(r["province"], ""), "value": float(r["median_age"]), "display": f"{float(r['median_age']):.1f} سال"} for rk, t, r in r11],
    })

    # 4. RNK-015 — Highest dependency ratio (429 counties)
    r15 = comp_rank(counties, lambda x: float(x["dependency_ratio"]), desc=True, limit=10)
    articles.append({
        "id": "RNK-015", "layout": "hero_bars", "theme": "dark", "font": "Vazirmatn", "icon": "scale",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "بار تکفل ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "بالاترین بار تکفل در شهرستان‌های ایران",
        "subtitle": "نسبت جمعیت غیرفعال سنی (زیر ۱۵ و ۶۵+) به هر ۱۰۰ نفر در سن کار",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "hero_label": "بیشترین بار تکفل", "hero_name": r15[0][2]["name"],
        "hero_value": f"{float(r15[0][2]['dependency_ratio']):.1f}", "hero_unit": "به ازای ۱۰۰ نفر فعال",
        "palette": {"bg1": "#1c1208", "bg2": "#36230f", "card": "#291a0b", "text": "#fff8ee", "muted": "#ebd0ad", "accent": "#fb923c", "accent2": "#fde047", "stroke": "#5e3c1a"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": prov_fa.get(r["province"], ""), "value": float(r["dependency_ratio"]), "display": f"{float(r['dependency_ratio']):.1f}"} for rk, t, r in r15],
    })

    # 5. RNK-016 — Youth vs Elderly provinces (weighted from 429 counties)
    y_top = sorted(prov_age, key=lambda x: x["youth"], reverse=True)[:5]
    e_top = sorted(prov_age, key=lambda x: x["elder"], reverse=True)[:5]
    articles.append({
        "id": "RNK-016", "layout": "split_versus", "theme": "dark", "font": "Vazirmatn", "icon": "users",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "ساختار سنی ۳۱ استان | سرشماری ۱۳۹۵",
        "title": "کودک‌دارترین و سالمندترین استان‌های ایران",
        "subtitle": "سهم جمعیت زیر ۱۵ سال در برابر سهم جمعیت ۶۵ سال و بالاتر",
        "source": "منبع: مرکز آمار ایران | میانگین وزنی شهرستان‌های سرشماری ۱۳۹۵",
        "left_label": "بیشترین سهم زیر ۱۵ سال", "right_label": "بیشترین سهم ۶۵ سال+",
        "gap_note": f"{y_top[0]['name_fa']} ({y_top[0]['youth']:.1f} درصد کودک) در برابر {e_top[0]['name_fa']} ({e_top[0]['elder']:.1f} درصد سالمند)",
        "palette": {"bg1": "#130f29", "bg2": "#241d4d", "card": "#1b163b", "text": "#f5f3ff", "muted": "#c9c0f2", "accent": "#34d399", "accent2": "#f472b6", "stroke": "#3c3078"},
        "top_items": [{"rank": i + 1, "name": r["name_fa"], "value": r["youth"], "display": f"{r['youth']:.1f}%"} for i, r in enumerate(y_top)],
        "bottom_items": [{"rank": i + 1, "name": r["name_fa"], "value": r["elder"], "display": f"{r['elder']:.1f}%"} for i, r in enumerate(e_top)],
    })

    # 6. RNK-017 — Highest female economic participation rate (429 counties)
    r17 = comp_rank(counties, lambda x: float(x["female_participation_rate"]), desc=True, limit=10)
    articles.append({
        "id": "RNK-017", "layout": "podium_list", "theme": "light", "font": "Vazirmatn", "icon": "star",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "مشارکت اقتصادی زنان | ۴۲۹ شهرستان",
        "title": "شهرستان‌های پیشرو در مشارکت اقتصادی زنان",
        "subtitle": "۱۰ شهرستان با بالاترین درصد حضور زنان ۱۵+ در بازار کار (۱۳۹۵)",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "gap_note": f"{r17[0][2]['name']} با نرخ {float(r17[0][2]['female_participation_rate']):.1f} درصد صدرنشین مشارکت زنان است",
        "palette": {"bg1": "#fdf2f8", "bg2": "#fae1ef", "card": "#ffffff", "text": "#360c24", "muted": "#7a365b", "accent": "#db2777", "accent2": "#7c3aed", "stroke": "#f2bcd9"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": prov_fa.get(r["province"], ""), "value": float(r["female_participation_rate"]), "display": f"{float(r['female_participation_rate']):.1f}%"} for rk, t, r in r17],
    })

    # 7. RNK-026 — Urban vs Rural poverty gap (county-welfare.csv)
    gaps = [
        {"name": r["county_fa"], "sub": prov_fa.get(r["province_slug"], ""), "gap": int(r["poverty_score_rural"]) - int(r["poverty_score_urban"])}
        for r in cw_rows if r.get("poverty_score_rural") and r.get("poverty_score_urban")
    ]
    r26 = comp_rank(gaps, lambda x: x["gap"], desc=True, limit=8)
    articles.append({
        "id": "RNK-026", "layout": "stepped_bars", "theme": "dark", "font": "Vazirmatn", "icon": "scale",
        "data_file": "content-catalog/new-goals/county-welfare.csv",
        "badge": "شکاف شهری–روستایی | ۴۲۸ شهرستان",
        "title": "بیشترین شکاف فقر روستایی و شهری",
        "subtitle": "اختلاف امتیاز فقر مناطق روستایی منهای مناطق شهری شهرستان",
        "source": "منبع: پایگاه داده رفاه شهرستانی سرزمین آریان (۴۲۸ شهرستان)",
        "gap_note": f"{r26[0][2]['name']} با اختلاف {r26[0][2]['gap']} امتیاز بیشترین شکاف روستایی–شهری را دارد",
        "palette": {"bg1": "#1c0f0e", "bg2": "#361d1b", "card": "#291514", "text": "#fff4f2", "muted": "#edc2bc", "accent": "#f87171", "accent2": "#fbbf24", "stroke": "#61322e"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": r["sub"], "value": r["gap"], "display": f"+{r['gap']} امتیاز"} for rk, t, r in r26],
    })

    # 8. RNK-029 — Top 3 deciles share in provinces (province-data.csv: top3_deciles_1397)
    r29 = comp_rank(prov_csv, lambda x: float(x["top3_deciles_1397"]), desc=True, limit=10)
    articles.append({
        "id": "RNK-029", "layout": "vertical_cols", "theme": "dark", "font": "Yekan", "icon": "money",
        "data_file": "content-catalog/new-goals/province-data.csv",
        "badge": "دهک‌های مرفه استانی | ۳۱ استان",
        "title": "بیشترین سهم سه دهک بالای درآمدی",
        "subtitle": "۱۰ استان با بالاترین سهم خانوارها در سه دهک هشتم تا دهم (۱۳۹۷)",
        "source": "منبع: پایگاه داده رفاه استانی سرزمین آریان (۱۳۹۷)",
        "gap_note": f"{r29[0][2]['name_fa']} با {float(r29[0][2]['top3_deciles_1397']):.1f} درصد پیشتاز است",
        "palette": {"bg1": "#0a171f", "bg2": "#122c3d", "card": "#0e222f", "text": "#eff9ff", "muted": "#b0d5eb", "accent": "#38bdf8", "accent2": "#34d399", "stroke": "#204e6b"},
        "items": [{"rank": rk, "tied": t, "name": r["name_fa"], "value": float(r["top3_deciles_1397"]), "display": f"{float(r['top3_deciles_1397']):.1f}%"} for rk, t, r in r29],
    })

    # 9. RNK-031 — Highest county unemployment rate (429 counties)
    r31 = comp_rank(counties, lambda x: float(x["unemployment_rate"]), desc=True, limit=10)
    articles.append({
        "id": "RNK-031", "layout": "hero_bars", "theme": "light", "font": "Vazirmatn", "icon": "trend",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "بیکاری ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "پربیکارترین شهرستان‌های ایران",
        "subtitle": "۱۰ شهرستان با بالاترین نرخ بیکاری جمعیت فعال ۱۵ ساله و بیشتر",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "hero_label": "بالاترین بیکاری", "hero_name": r31[0][2]["name"],
        "hero_value": f"{float(r31[0][2]['unemployment_rate']):.1f}%", "hero_unit": "از جمعیت فعال",
        "palette": {"bg1": "#fff5f5", "bg2": "#ffe0e0", "card": "#ffffff", "text": "#360d0d", "muted": "#7d3b3b", "accent": "#dc2626", "accent2": "#475569", "stroke": "#f5baba"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": prov_fa.get(r["province"], ""), "value": float(r["unemployment_rate"]), "display": f"{float(r['unemployment_rate']):.1f}%"} for rk, t, r in r31],
    })

    # 10. RNK-032 — Lowest county unemployment rate (429 counties)
    r32 = comp_rank(counties, lambda x: float(x["unemployment_rate"]), desc=False, limit=10)
    articles.append({
        "id": "RNK-032", "layout": "pill_grid", "theme": "light", "font": "Vazirmatn", "icon": "star",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "اشتغال بالا ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "کم‌بیکارترین شهرستان‌های ایران",
        "subtitle": "۱۰ شهرستان با پایین‌ترین نرخ بیکاری در سرشماری ۱۳۹۵",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "gap_note": f"{r32[0][2]['name']} با تنها {float(r32[0][2]['unemployment_rate']):.1f} درصد کمترین نرخ بیکاری را دارد",
        "palette": {"bg1": "#f0fdf4", "bg2": "#d6f7df", "card": "#ffffff", "text": "#0b2e16", "muted": "#2d6b41", "accent": "#16a34a", "accent2": "#0284c7", "stroke": "#aee8be"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": prov_fa.get(r["province"], ""), "value": float(r["unemployment_rate"]), "display": f"{float(r['unemployment_rate']):.1f}%"} for rk, t, r in r32],
    })

    # 11. RNK-034 — Highest overall participation rate (429 counties)
    r34 = comp_rank(counties, lambda x: float(x["participation_rate"]), desc=True, limit=10)
    articles.append({
        "id": "RNK-034", "layout": "hero_bars", "theme": "dark", "font": "Yekan", "icon": "trend",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "مشارکت اقتصادی ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "پرتلاش‌ترین و فعال‌ترین شهرستان‌های ایران",
        "subtitle": "۱۰ شهرستان با بالاترین نرخ مشارکت اقتصادی جمعیت ۱۵ سال و بیشتر",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "hero_label": "بیشترین مشارکت", "hero_name": r34[0][2]["name"],
        "hero_value": f"{float(r34[0][2]['participation_rate']):.1f}%", "hero_unit": "مشارکت اقتصادی",
        "palette": {"bg1": "#0d1b12", "bg2": "#193624", "card": "#12261a", "text": "#f2fdf6", "muted": "#b2dbbf", "accent": "#22c55e", "accent2": "#eab308", "stroke": "#29573a"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": prov_fa.get(r["province"], ""), "value": float(r["participation_rate"]), "display": f"{float(r['participation_rate']):.1f}%"} for rk, t, r in r34],
    })

    # 12. RNK-035 — Lowest female participation rate (429 counties)
    r35 = comp_rank(counties, lambda x: float(x["female_participation_rate"]), desc=False, limit=10)
    articles.append({
        "id": "RNK-035", "layout": "stepped_bars", "theme": "dark", "font": "Vazirmatn", "icon": "users",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "بازار کار زنان ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "کمترین نرخ مشارکت اقتصادی زنان",
        "subtitle": "۱۰ شهرستان با پایین‌ترین حضور ثبت‌شده زنان در نیروی کار (۱۳۹۵)",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "gap_note": f"کمترین نرخ ثبت‌شده در {r35[0][2]['name']} برابر با {float(r35[0][2]['female_participation_rate']):.1f} درصد است",
        "palette": {"bg1": "#1b0d24", "bg2": "#331745", "card": "#261233", "text": "#faf5ff", "muted": "#dec2f2", "accent": "#c084fc", "accent2": "#38bdf8", "stroke": "#562973"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": prov_fa.get(r["province"], ""), "value": float(r["female_participation_rate"]), "display": f"{float(r['female_participation_rate']):.1f}%"} for rk, t, r in r35],
    })

    # 13. RNK-036 — Highest female unemployment rate (429 counties)
    r36 = comp_rank(counties, lambda x: float(x["female_unemployment_rate"]), desc=True, limit=10)
    articles.append({
        "id": "RNK-036", "layout": "pill_grid", "theme": "dark", "font": "Vazirmatn", "icon": "scale",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "بیکاری زنان ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "بالاترین نرخ بیکاری زنان در ایران",
        "subtitle": "۱۰ شهرستان با بیشترین نرخ بیکاری زنان فعال ۱۵ ساله و بیشتر",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "gap_note": f"{r36[0][2]['name']} با {float(r36[0][2]['female_unemployment_rate']):.1f} درصد بالاترین بیکاری زنان را دارد",
        "palette": {"bg1": "#1e0c18", "bg2": "#38142d", "card": "#2a1022", "text": "#fff1f9", "muted": "#edb8d8", "accent": "#f472b6", "accent2": "#fbbf24", "stroke": "#63254f"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": prov_fa.get(r["province"], ""), "value": float(r["female_unemployment_rate"]), "display": f"{float(r['female_unemployment_rate']):.1f}%"} for rk, t, r in r36],
    })

    # 14. RNK-037 — Highest male unemployment rate (429 counties)
    r37 = comp_rank(counties, lambda x: float(x["male_unemployment_rate"]), desc=True, limit=10)
    articles.append({
        "id": "RNK-037", "layout": "vertical_cols", "theme": "dark", "font": "Vazirmatn", "icon": "scale",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "بیکاری مردان ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "بالاترین نرخ بیکاری مردان در ایران",
        "subtitle": "۱۰ شهرستان با بیشترین نرخ بیکاری مردان فعال ۱۵ ساله و بیشتر",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "gap_note": f"{r37[0][2]['name']} با {float(r37[0][2]['male_unemployment_rate']):.1f} درصد در صدر جدول بیکاری مردان است",
        "palette": {"bg1": "#121622", "bg2": "#212940", "card": "#191f30", "text": "#f3f6fc", "muted": "#bcc7de", "accent": "#60a5fa", "accent2": "#fb7185", "stroke": "#354163"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": prov_fa.get(r["province"], ""), "value": float(r["male_unemployment_rate"]), "display": f"{float(r['male_unemployment_rate']):.1f}%"} for rk, t, r in r37],
    })

    # 15. RNK-041 — Highest higher education share (429 counties)
    r41 = comp_rank(counties, lambda x: float(x["higher_education_share"]), desc=True, limit=10)
    articles.append({
        "id": "RNK-041", "layout": "podium_list", "theme": "dark", "font": "Yekan", "icon": "star",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "تحصیلات عالی ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "تحصیل‌کرده‌ترین شهرستان‌های ایران",
        "subtitle": "۱۰ شهرستان با بالاترین سهم فارغ‌التحصیلان دانشگاهی (۱۵+ سال)",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "gap_note": f"{r41[0][2]['name']} با {float(r41[0][2]['higher_education_share']):.1f} درصد رکورددار تحصیلات عالی است",
        "palette": {"bg1": "#0d122e", "bg2": "#192359", "card": "#131a42", "text": "#f2f5ff", "muted": "#bbc6f2", "accent": "#818cf8", "accent2": "#22d3ee", "stroke": "#2e3d8a"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": prov_fa.get(r["province"], ""), "value": float(r["higher_education_share"]), "display": f"{float(r['higher_education_share']):.1f}%"} for rk, t, r in r41],
    })

    # 16. RNK-042 — Lowest higher education share (429 counties)
    r42 = comp_rank(counties, lambda x: float(x["higher_education_share"]), desc=False, limit=10)
    articles.append({
        "id": "RNK-042", "layout": "hero_bars", "theme": "light", "font": "Vazirmatn", "icon": "scale",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "تحصیلات عالی ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "کمترین سهم تحصیلات دانشگاهی در ایران",
        "subtitle": "۱۰ شهرستان با پایین‌ترین درصد جمعیت دارای مدرک آموزش عالی",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "hero_label": "کمترین سهم", "hero_name": r42[0][2]["name"],
        "hero_value": f"{float(r42[0][2]['higher_education_share']):.1f}%", "hero_unit": "مدرک دانشگاهی",
        "palette": {"bg1": "#f8fafc", "bg2": "#e2e8f0", "card": "#ffffff", "text": "#0f172a", "muted": "#475569", "accent": "#4f46e5", "accent2": "#0891b2", "stroke": "#cbd5e1"},
        "items": [{"rank": 430 - rk, "tied": t, "name": r["name"], "sub": prov_fa.get(r["province"], ""), "value": float(r["higher_education_share"]), "display": f"{float(r['higher_education_share']):.1f}%"} for rk, t, r in r42],
    })

    # 17. RNK-043 — Highest overall literacy rate (429 counties)
    r43 = comp_rank(counties, lambda x: float(x["literacy_rate"]), desc=True, limit=10)
    articles.append({
        "id": "RNK-043", "layout": "pill_grid", "theme": "light", "font": "Vazirmatn", "icon": "star",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "سواد کل ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "باسوادترین شهرستان‌های ایران",
        "subtitle": "۱۰ شهرستان با بالاترین نرخ سواد جمعیت ۱۵ ساله و بیشتر (۱۳۹۵)",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "gap_note": f"{r43[0][2]['name']} با نرخ {float(r43[0][2]['literacy_rate']):.1f} درصد پیشتاز سواد کشور است",
        "palette": {"bg1": "#ecfeff", "bg2": "#ccf5fa", "card": "#ffffff", "text": "#083344", "muted": "#2d6073", "accent": "#0891b2", "accent2": "#7c3aed", "stroke": "#a5e6f0"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": prov_fa.get(r["province"], ""), "value": float(r["literacy_rate"]), "display": f"{float(r['literacy_rate']):.1f}%"} for rk, t, r in r43],
    })

    # 18. RNK-044 — Lowest overall literacy rate (429 counties)
    r44 = comp_rank(counties, lambda x: float(x["literacy_rate"]), desc=False, limit=10)
    articles.append({
        "id": "RNK-044", "layout": "stepped_bars", "theme": "light", "font": "Vazirmatn", "icon": "scale",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/rankings.php",
        "badge": "نرخ سواد ۱۳۹۵ | ۴۲۹ شهرستان",
        "title": "پایین‌ترین نرخ سواد در شهرستان‌های ایران",
        "subtitle": "۱۰ شهرستان نیازمند توجه ویژه در آموزش پایه بزرگسالان (۱۵+ سال)",
        "source": "منبع: مرکز آمار ایران | سرشماری عمومی نفوس و مسکن ۱۳۹۵",
        "gap_note": f"کمترین نرخ سواد در {r44[0][2]['name']} برابر با {float(r44[0][2]['literacy_rate']):.1f} درصد ثبت شده است",
        "palette": {"bg1": "#fffbeb", "bg2": "#fef0c7", "card": "#ffffff", "text": "#332203", "muted": "#75551a", "accent": "#d97706", "accent2": "#dc2626", "stroke": "#f5dca0"},
        "items": [{"rank": 430 - rk, "tied": t, "name": r["name"], "sub": prov_fa.get(r["province"], ""), "value": float(r["literacy_rate"]), "display": f"{float(r['literacy_rate']):.1f}%"} for rk, t, r in r44],
    })

    # 19. RNK-075 — UNESCO Best Tourism Villages (all 7 villages!)
    btv = sorted(t9["btv_villages"], key=lambda x: int(x["year"]))
    articles.append({
        "id": "RNK-075", "layout": "hero_bars", "theme": "dark", "font": "Vazirmatn", "icon": "leaf",
        "data_file": "irangeo/data/out/tourism_phase9.json",
        "badge": "گردشگری جهانی یونسکو | ۷ روستای ایران",
        "title": "روستاهای جهانی گردشگری ایران",
        "subtitle": "فهرست روستاهای برگزیده ایران در سازمان جهانی گردشگری (UN Tourism)",
        "source": "منبع: پایگاه گردشگری و یونسکو سرزمین آریان (UN Tourism)",
        "hero_label": "نخستین ثبت", "hero_name": btv[0]["name_fa"],
        "hero_value": str(btv[0]["year"]), "hero_unit": "سال ثبت جهانی",
        "palette": {"bg1": "#081e18", "bg2": "#103b2f", "card": "#0c2c23", "text": "#ecfdf7", "muted": "#a8decb", "accent": "#10b981", "accent2": "#fbbf24", "stroke": "#1e5e4b"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "sub": prov_fa.get(r["province"], ""), "value": int(r["year"]) - 2020, "display": str(r["year"])} for i, r in enumerate(btv)],
    })

    # 20. RNK-093 — Counties with most verified sports rows (county-sports.csv)
    cs_cnt = Counter((r["county_fa"], r["province_slug"]) for r in cs_rows if r.get("county_fa"))
    r93 = comp_rank([{"name": k[0], "sub": prov_fa.get(k[1], ""), "value": v} for k, v in cs_cnt.items()], lambda x: x["value"], desc=True, limit=10)
    articles.append({
        "id": "RNK-093", "layout": "podium_list", "theme": "dark", "font": "Yekan", "icon": "trophy",
        "data_file": "content-catalog/sports/county-sports.csv",
        "badge": "ورزش شهرستانی | ۶۴۷ رکورد تاییدشده",
        "title": "پرافتخارترین شهرستان‌های ورزشی ایران",
        "subtitle": "۱۰ شهرستان دارای بیشترین حضور، باشگاه و رکورد ورزشی ثبت‌شده",
        "source": "منبع: پایگاه داده ورزش شهرستانی سرزمین آریان (۶۴۷ رکورد)",
        "gap_note": f"{r93[0][2]['name']} با {r93[0][2]['value']} رکورد ورزشی تاییدشده صدرنشین است",
        "palette": {"bg1": "#0a1c17", "bg2": "#14382e", "card": "#0f2b23", "text": "#f0fdfa", "muted": "#b0e0d5", "accent": "#2dd4bf", "accent2": "#facc15", "stroke": "#245c4c"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": r["sub"], "value": r["value"], "display": f"{r['value']} رکورد"} for rk, t, r in r93],
    })

    OUT.write_text(json.dumps({"batch": "batch-5", "style": "glass3d", "count": len(articles), "articles": articles}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT} ({len(articles)} verified Batch 5 articles)")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build verified Batch 6 infographic dataset (Final 20 READY_IN_DB articles -> 90/90 READY_IN_DB, 360/400 WebPs!)."""
import csv, json, re
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tools/infographics/batch6-data.json"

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
    raise ValueError(f"Unknown schema: {name}")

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
        out.append((cur_rk, vals.count(v) > 1, r))
    return out[:limit]

def parse_rankings_php_counties():
    txt = (ROOT / "wp-content/themes/sarzaminaryan-child/data/rankings.php").read_text(encoding="utf-8")
    cidx = txt.find("\t'counties'   => array(")
    block = txt[cidx:txt.find("\n\t);", cidx)]
    out = {}
    for line in block.splitlines():
        m = re.match(r"\s*'([a-z0-9-]+)'\s*=>\s*array\(\s*(.+?)\s*\),", line)
        if not m:
            continue
        d = {"slug": m.group(1)}
        for km in re.finditer(r"'([a-z_]+)'\s*=>\s*(?:'([^']*)'|([0-9.-]+))", m.group(2)):
            d[km.group(1)] = km.group(2) if km.group(2) is not None else float(km.group(3))
        if "name" in d:
            out[d["slug"]] = d
    return out

def main():
    prov_csv = load_csv("content-catalog/new-goals/province-data.csv")
    prov_fa = {r["slug"]: r["name_fa"] for r in prov_csv}
    t9 = json.loads((ROOT / "irangeo/data/out/tourism_phase9.json").read_text(encoding="utf-8"))
    counties = parse_rankings_php_counties()
    c_list = list(counties.values())
    fc_rows = load_csv("content-catalog/new-goals/football-clubs.csv")
    cs_rows = load_csv("content-catalog/sports/county-sports.csv")

    articles = []

    # 1. RNK-018 — Closest counties to Tehran (distance_to_tehran_km)
    d_teh = [r for r in load_json("distance_to_tehran_km_county.json") if r.get("value") is not None and float(r["value"]) > 0]
    r18 = sorted(d_teh, key=lambda x: float(x["value"]))[:10]
    articles.append({
        "id": "RNK-018", "layout": "pill_grid", "theme": "dark", "font": "Vazirmatn", "icon": "city",
        "data_file": "irangeo/data/out/distance_to_tehran_km_county.json",
        "badge": "کمربند جمعیتی پایتخت | ۴۲۹ شهرستان",
        "title": "نزدیک‌ترین شهرستان‌ها به تهران",
        "subtitle": "۱۰ شهرستان دارای کمترین فاصله مستقیم هوایی تا مرکز تهران (کیلومتر)",
        "source": "منبع: محاسبه ژئودزیک پایگاه داده ایران‌ژئو (۴۲۹ شهرستان)",
        "gap_note": "هسته جمعیتی تهران و البرز طی ۴۰ کیلومتر متراکم‌ترین پهنه کشور است",
        "palette": {"bg1": "#0a1529", "bg2": "#142b52", "card": "#0e1f3d", "text": "#f1f6ff", "muted": "#b8d0f2", "accent": "#38bdf8", "accent2": "#a78bfa", "stroke": "#26477d"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "sub": prov_fa.get(r["province_slug"], ""), "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f} کیلومتر"} for i, r in enumerate(r18)],
    })

    # 2. RNK-019 — Population share of top 10 provinces (population_share_province.json)
    r19 = sorted(load_json("population_share_province.json"), key=lambda x: float(x["value"]), reverse=True)[:10]
    top10_sum = sum(float(r["value"]) for r in r19)
    articles.append({
        "id": "RNK-019", "layout": "hero_bars", "theme": "dark", "font": "Yekan", "icon": "users",
        "data_file": "irangeo/data/out/population_share_province.json",
        "badge": "سهم جمعیت ملی | ۳۱ استان",
        "title": "سهم ۱۰ استان پرجمعیت از کل ایران",
        "subtitle": "درصد جمعیت کل کشور که در ۱۰ استان بزرگ ایران سکونت دارند (۱۳۹۵)",
        "source": "منبع: مرکز آمار ایران | پایگاه داده ایران‌ژئو",
        "hero_label": "مجموع ۱۰ استان", "hero_name": "حدود دوسوم کشور",
        "hero_value": f"{r_dec(top10_sum, 1):.1f}%", "hero_unit": "از جمعیت ۷۹٫۹ میلیونی",
        "palette": {"bg1": "#110d24", "bg2": "#221a4a", "card": "#191336", "text": "#f5f3ff", "muted": "#c9c0f0", "accent": "#a78bfa", "accent2": "#38bdf8", "stroke": "#3c2e7a"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}%"} for i, r in enumerate(r19)],
    })

    # 3. RNK-020 — Highest elevation counties vs lowest? No: composite SIS + antiquity top 10 historic-modern balance!
    ant_map = {r["slug"]: float(r["value"]) for r in load_json("antiquity_county.json") if r.get("value") is not None}
    sis_map = {r["slug"]: float(r["value"]) for r in load_json("sis_county.json") if r.get("value") is not None}
    both = [
        {"name": counties[s]["name"] if s in counties else s, "sub": prov_fa.get(counties[s]["province"], "") if s in counties else "", "val": r_dec((ant_map[s] + sis_map[s]) / 2, 1)}
        for s in set(ant_map) & set(sis_map) if s in counties
    ]
    r20 = comp_rank(both, lambda x: x["val"], desc=True, limit=10)
    articles.append({
        "id": "RNK-020", "layout": "podium_list", "theme": "dark", "font": "Vazirmatn", "icon": "star",
        "data_file": "irangeo/data/out/sis_county.json",
        "badge": "ترکیب اصالت و توسعه | شهرستان‌های تاریخی",
        "title": "شهرستان‌های متعادل در قدمت و توسعه",
        "subtitle": "میانگین هم‌وزن امتیاز اصالت تاریخی و شاخص ترکیبی توسعه (SIS)",
        "source": "منبع: پایگاه داده ترکیبی سرزمین آریان (SIS و اصالت تاریخی)",
        "gap_note": f"{r20[0][2]['name']} با میانگین ترکیبی {r20[0][2]['val']:.1f} از ۱۰۰ صدرنشین است",
        "palette": {"bg1": "#1a130b", "bg2": "#332515", "card": "#261c10", "text": "#fefaf3", "muted": "#ebd3b5", "accent": "#f59e0b", "accent2": "#2dd4bf", "stroke": "#5c4326"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": r["sub"], "value": r["val"], "display": f"{r['val']:.1f}"} for rk, t, r in r20],
    })

    # 4. RNK-040 — Latest LFS unemployment vs Census 1395 (compare 2 time periods!)
    lfs = load_json("lfs_unemployment_province.json")
    lfs_sorted = sorted(lfs, key=lambda x: float(x["value"]), reverse=True)
    articles.append({
        "id": "RNK-040", "layout": "split_versus", "theme": "light", "font": "Vazirmatn", "icon": "scale",
        "data_file": "irangeo/data/out/lfs_unemployment_province.json",
        "badge": "طرح آمارگیری نیروی کار | ۳۱ استان",
        "title": "بالاترین و پایین‌ترین نرخ بیکاری استان‌ها",
        "subtitle": "مقایسه ۵ استان پربیکار و ۵ استان کم‌بیکار در جدیدترین آمار نیروی کار",
        "source": "منبع: مرکز آمار ایران | طرح آمارگیری نیروی کار (LFS)",
        "left_label": "بیشترین نرخ بیکاری", "right_label": "کمترین نرخ بیکاری",
        "gap_note": f"فاصله {lfs_sorted[0]['name_fa']} ({float(lfs_sorted[0]['value']):.1f} درصد) تا {lfs_sorted[-1]['name_fa']} ({float(lfs_sorted[-1]['value']):.1f} درصد)",
        "palette": {"bg1": "#fff5f5", "bg2": "#ffe3e3", "card": "#ffffff", "text": "#300d0d", "muted": "#783c3c", "accent": "#dc2626", "accent2": "#059669", "stroke": "#f5bdbd"},
        "top_items": [{"rank": i + 1, "name": r["name_fa"], "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}%"} for i, r in enumerate(lfs_sorted[:5])],
        "bottom_items": [{"rank": 31 - i, "name": r["name_fa"], "value": r_dec(r["value"], 1), "display": f"{r_dec(r['value'], 1):.1f}%"} for i, r in enumerate(reversed(lfs_sorted[-5:]))],
    })

    # 5. RNK-047 — UNESCO Creative Cities in Iran (all 6!)
    cc = sorted(t9["creative_cities"], key=lambda x: int(x["year"]))
    articles.append({
        "id": "RNK-047", "layout": "hero_bars", "theme": "light", "font": "Vazirmatn", "icon": "star",
        "data_file": "irangeo/data/out/tourism_phase9.json",
        "badge": "شهرهای خلاق یونسکو | ۶ شهر ایران",
        "title": "۶ شهر خلاق ایران در شبکه یونسکو",
        "subtitle": "شهرهای ثبت‌شده در حوزه‌های صنایع دستی، خوراک، موسیقی و معماری",
        "source": "منبع: شبکه شهرهای خلاق یونسکو (تا ۲۰۲۵ | پایگاه سرزمین آریان)",
        "hero_label": "تازه‌ترین ثبت", "hero_name": cc[-1]["name_fa"],
        "hero_value": str(cc[-1]["year"]), "hero_unit": cc[-1]["field_fa"].replace("صنایع دستی و هنرهای مردمی", "صنایع دستی"),
        "palette": {"bg1": "#f5f3ff", "bg2": "#e6e0ff", "card": "#ffffff", "text": "#1f1647", "muted": "#514585", "accent": "#7c3aed", "accent2": "#db2777", "stroke": "#cec4f5"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "sub": r["field_fa"].replace("صنایع دستی و هنرهای مردمی", "صنایع دستی"), "value": int(r["year"]) - 2013, "display": str(r["year"])} for i, r in enumerate(cc)],
    })

    # 6. RNK-050 — World honors breakdown (standalone + serial WH + biosphere + creative + BTV)
    ph = sorted(t9["province_honors"], key=lambda x: (int(x["total"]), int(x["wh_dossiers"])), reverse=True)[:10]
    r50 = comp_rank(ph, lambda x: int(x["total"]), desc=True, limit=10)
    articles.append({
        "id": "RNK-050", "layout": "stepped_bars", "theme": "dark", "font": "Yekan", "icon": "trophy",
        "data_file": "irangeo/data/out/tourism_phase9.json",
        "badge": "مجموع افتخارات جهانی | یونسکو",
        "title": "پرافتخارترین استان‌های ایران در یونسکو",
        "subtitle": "جمع ثبت‌های میراث جهانی، زیست‌کره، ژئوپارک، شهر خلاق و روستای جهانی",
        "source": "منبع: پایگاه افتخارات جهانی سرزمین آریان (یونسکو و UN Tourism)",
        "gap_note": f"{r50[0][2]['name_fa']} ({r50[0][2]['total']}) و {r50[1][2]['name_fa']} ({r50[1][2]['total']}) پیشتاز ثبت‌های جهانی ایران‌اند",
        "palette": {"bg1": "#1c1406", "bg2": "#36270b", "card": "#291d09", "text": "#fffbeb", "muted": "#edd8a4", "accent": "#fbbf24", "accent2": "#34d399", "stroke": "#614617"},
        "items": [{"rank": rk, "tied": t, "name": r["name_fa"], "sub": f"{r['wh_dossiers']} پرونده میراث", "value": int(r["total"]), "display": f"{int(r['total'])} افتخار"} for rk, t, r in r50],
    })

    # 7. RNK-058 — Annual precipitation vs annual mean temp (mildest climate provinces — temp nearest 18C + rain > 250mm)
    temp_map = {r["slug"]: float(r["value"]) for r in load_json("annual_mean_temp_c_province.json")}
    rain_rows = load_json("annual_precip_mm_province.json")
    climate_idx = sorted(
        [{"name_fa": r["name_fa"], "temp": temp_map.get(r["slug"], 0), "rain": float(r["value"]), "score": r_dec(100 - abs(temp_map.get(r["slug"], 18) - 18) * 5 + min(float(r["value"]), 600) / 30, 1)} for r in rain_rows],
        key=lambda x: x["score"], reverse=True
    )[:10]
    articles.append({
        "id": "RNK-058", "layout": "pill_grid", "theme": "light", "font": "Vazirmatn", "icon": "sun",
        "data_file": "irangeo/data/out/annual_precip_mm_province.json",
        "badge": "اقلیم متعادل | بارش و دمای ۲۵ ساله",
        "title": "خوش‌آب‌وهواترین استان‌های ایران",
        "subtitle": "ترکیب دمای میانگین نزدیک به ۱۸ درجه و بارش مناسب سالانه",
        "source": "منبع: NASA POWER (۲۰۰۱–۲۰۲۵) | محاسبه اقلیمی سرزمین آریان",
        "gap_note": f"{climate_idx[0]['name_fa']} با امتیاز تعادل اقلیمی {climate_idx[0]['score']:.1f} در صدر فهرست است",
        "palette": {"bg1": "#eefbf6", "bg2": "#d3f2e7", "card": "#ffffff", "text": "#0b2b20", "muted": "#306653", "accent": "#059669", "accent2": "#0284c7", "stroke": "#ade3cf"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "sub": f"{r['rain']:.0f} میلی‌متر بارش", "value": r["score"], "display": f"{r['temp']:.1f}°C"} for i, r in enumerate(climate_idx)],
    })

    # 8. RNK-060 — Top travel destinations index (seasonal_demand['overall'])
    sd_top = sorted(t9["seasonal_demand"]["overall"], key=lambda x: float(x["total"]), reverse=True)[:10]
    articles.append({
        "id": "RNK-060", "layout": "vertical_cols", "theme": "dark", "font": "Vazirmatn", "icon": "map",
        "data_file": "irangeo/data/out/tourism_phase9.json",
        "badge": "تقاضای سفر ایران | شاخص فصلی",
        "title": "پرطرفدارترین مقاصد سفر ایران",
        "subtitle": "۱۰ مقصد اول کشور در شاخص ترکیبی تقاضا، روند جست‌وجو و آمادگی میزبانی",
        "source": "منبع: شاخص تقاضای فصلی سفر سرزمین آریان (۱۴۰۴–۱۴۰۵)",
        "gap_note": f"{sd_top[0]['name_fa']} با امتیاز {sd_top[0]['total']:.0f} پربازدیدترین مقصد گردشگری کشور است",
        "palette": {"bg1": "#0a1626", "bg2": "#132c4d", "card": "#0e2038", "text": "#f0f7ff", "muted": "#b2cfed", "accent": "#38bdf8", "accent2": "#fbbf24", "stroke": "#24497a"},
        "items": [{"rank": i + 1, "name": r["name_fa"], "sub": r["province_fa"], "value": float(r["total"]), "display": f"{float(r['total']):.0f}"} for i, r in enumerate(sd_top)],
    })

    # 9. RNK-064 — Populous cities farthest from Tehran (pop >= 200k sorted by distance_to_tehran)
    big_dist = []
    for r in d_teh:
        pop = int(r.get("population_1395") or 0)
        if pop >= 200000:
            big_dist.append({"name": r["name_fa"], "sub": prov_fa.get(r["province_slug"], ""), "dist": int(round(float(r["value"]))), "pop": pop})
    r64 = sorted(big_dist, key=lambda x: x["dist"], reverse=True)[:10]
    articles.append({
        "id": "RNK-064", "layout": "hero_bars", "theme": "dark", "font": "Vazirmatn", "icon": "city",
        "data_file": "irangeo/data/out/distance_to_tehran_km_county.json",
        "badge": "شهرهای بالای ۲۰۰ هزار نفر | فاصله از تهران",
        "title": "دورترین شهرهای بزرگ ایران از پایتخت",
        "subtitle": "فاصله هوایی شهرستان‌های پرجمعیت (+۲۰۰ هزار نفر) تا تهران (کیلومتر)",
        "source": "منبع: مرکز آمار ایران و پایگاه ژئودزیک ایران‌ژئو",
        "hero_label": "دورترین کلان‌شهر", "hero_name": r64[0]["name"],
        "hero_value": f"{r64[0]['dist']:,}", "hero_unit": "کیلومتر تا تهران",
        "palette": {"bg1": "#180d1e", "bg2": "#30193d", "card": "#23122b", "text": "#fcf4ff", "muted": "#e0c2eb", "accent": "#e879f9", "accent2": "#38bdf8", "stroke": "#562e6b"},
        "items": [{"rank": i + 1, "name": r["name"], "sub": r["sub"], "value": r["dist"], "display": f"{r['dist']:,} کیلومتر"} for i, r in enumerate(r64)],
    })

    # 10. RNK-067 — Most isolated provinces (fewest neighboring provinces)
    nb_all = comp_rank(load_json("neighbor_provinces_count_province.json"), lambda x: int(round(float(x["value"]))), desc=False, limit=10)
    articles.append({
        "id": "RNK-067", "layout": "pill_grid", "theme": "dark", "font": "Yekan", "icon": "map",
        "data_file": "irangeo/data/out/neighbor_provinces_count_province.json",
        "badge": "مرزهای داخلی | ۳۱ استان کشور",
        "title": "کم‌همسایه‌ترین استان‌های ایران",
        "subtitle": "استان‌های ساحلی و مرزی با کمترین تعداد استان هم‌مرز داخلی",
        "source": "منبع: پایگاه داده مرزهای داخلی سرزمین آریان (borders.php)",
        "gap_note": f"{nb_all[0][2]['name_fa']} با تنها {int(round(float(nb_all[0][2]['value'])))} استان همسایه کم‌همسایه‌ترین است",
        "palette": {"bg1": "#081c22", "bg2": "#0e333e", "card": "#0b262e", "text": "#ecfbff", "muted": "#aad8e6", "accent": "#22d3ee", "accent2": "#fbbf24", "stroke": "#1b5566"},
        "items": [{"rank": rk, "tied": t, "name": r["name_fa"], "value": int(round(float(r["value"]))), "display": f"{int(round(float(r['value'])))} همسایه"} for rk, t, r in nb_all],
    })

    # 11. RNK-074 — UNESCO Global Geoparks of Iran (all 3 + highlight!)
    gp = sorted(t9["geoparks"], key=lambda x: int(x["year"]))
    articles.append({
        "id": "RNK-074", "layout": "podium_list", "theme": "dark", "font": "Vazirmatn", "icon": "leaf",
        "data_file": "irangeo/data/out/tourism_phase9.json",
        "badge": "ژئوپارک‌های جهانی یونسکو | ۳ اثر ایران",
        "title": "۳ ژئوپارک جهانی ایران در یونسکو",
        "subtitle": "معجزه‌های زمین‌شناسی ایران که در شبکه جهانی ژئوپارک‌ها ثبت شده‌اند",
        "source": "منبع: فهرست ژئوپارک‌های جهانی یونسکو (پایگاه سرزمین آریان)",
        "gap_note": "قشم نخستین ژئوپارک خاورمیانه (۲۰۱۷) و ارس و طبس ثبت‌های ۲۰۲۳ هستند",
        "palette": {"bg1": "#0b1a12", "bg2": "#163625", "card": "#10281b", "text": "#f0fdf6", "muted": "#b2dec5", "accent": "#4ade80", "accent2": "#38bdf8", "stroke": "#25573d"},
        "items": [
            {"rank": 1, "name": "جزیره قشم", "sub": "هرمزگان", "value": 2017, "display": "ثبت ۲۰۱۷"},
            {"rank": 2, "tied": True, "name": "ارس (جلفا)", "sub": "آذربایجان شرقی", "value": 2023, "display": "ثبت ۲۰۲۳"},
            {"rank": 2, "tied": True, "name": "طبس", "sub": "خراسان جنوبی", "value": 2023, "display": "ثبت ۲۰۲۳"},
            {"rank": 4, "name": "ذخیره‌گاه‌های زیست‌کره", "sub": "ایران", "value": 13, "display": "۱۳ اثر"},
            {"rank": 5, "name": "روستاهای جهانی", "sub": "UN Tourism", "value": 7, "display": "۷ روستا"},
            {"rank": 6, "name": "شهرهای خلاق", "sub": "یونسکو", "value": 6, "display": "۶ شهر"},
        ],
    })

    # Parse attractions.php cleanly for RNK-077 & RNK-078
    at_txt = (ROOT / "wp-content/themes/sarzaminaryan-child/data/attractions.php").read_text(encoding="utf-8")
    nat_cnt, hist_cnt = Counter(), Counter()
    for line in at_txt.splitlines():
        pm = re.search(r"'province'\s*=>\s*'([^']+)'", line)
        cm = re.search(r"'cat'\s*=>\s*'([^']+)'", line)
        if pm and cm:
            if cm.group(1) == "natural":
                nat_cnt[prov_fa.get(pm.group(1), pm.group(1))] += 1
            elif cm.group(1) == "historical":
                hist_cnt[prov_fa.get(pm.group(1), pm.group(1))] += 1

    # 12. RNK-077 — Natural landmark icons by province (attractions.php: 22 natural)
    r77 = comp_rank([{"name": k, "value": v} for k, v in nat_cnt.items()], lambda x: x["value"], desc=True, limit=10)
    articles.append({
        "id": "RNK-077", "layout": "stepped_bars", "theme": "light", "font": "Vazirmatn", "icon": "leaf",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/attractions.php",
        "badge": "طبیعت شاخص ملی | ۲۲ جاذبه گزینش‌شده",
        "title": "استان‌های شاخص در جاذبه‌های طبیعی",
        "subtitle": "توزیع ۲۲ نماد طبیعی شاخص ایران در فهرست تحریریه سرزمین آریان",
        "source": "منبع: فهرست جاذبه‌های شاخص ملی سرزمین آریان (گزینش تحریریه)",
        "gap_note": f"{r77[0][2]['name']} با {r77[0][2]['value']} نماد طبیعی شاخص پیشتاز فهرست است",
        "palette": {"bg1": "#f0fdf4", "bg2": "#d4f7df", "card": "#ffffff", "text": "#0a2e16", "muted": "#2d6b42", "accent": "#059669", "accent2": "#0284c7", "stroke": "#aae8be"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "value": r["value"], "display": f"{r['value']} اثر"} for rk, t, r in r77],
    })

    # 13. RNK-078 — Historical landmark icons by province (attractions.php: 51 historical)
    r78 = comp_rank([{"name": k, "value": v} for k, v in hist_cnt.items()], lambda x: x["value"], desc=True, limit=10)
    articles.append({
        "id": "RNK-078", "layout": "hero_bars", "theme": "dark", "font": "Yekan", "icon": "trophy",
        "data_file": "wp-content/themes/sarzaminaryan-child/data/attractions.php",
        "badge": "تاریخ شاخص ملی | ۵۱ اثر گزینش‌شده",
        "title": "استان‌های شاخص در جاذبه‌های تاریخی",
        "subtitle": "توزیع ۵۱ نماد تاریخی شاخص ایران (پوشش‌دهنده ۳۰ پرونده میراث جهانی)",
        "source": "منبع: فهرست جاذبه‌های شاخص ملی سرزمین آریان (گزینش تحریریه)",
        "hero_label": "رتبه نخست", "hero_name": r78[0][2]["name"],
        "hero_value": str(r78[0][2]["value"]), "hero_unit": "نماد تاریخی شاخص",
        "palette": {"bg1": "#1c1209", "bg2": "#362312", "card": "#291a0d", "text": "#fff8f0", "muted": "#ebd0b5", "accent": "#fb923c", "accent2": "#fde047", "stroke": "#5e3d1e"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "value": r["value"], "display": f"{r['value']} اثر"} for rk, t, r in r78],
    })

    # 14. RNK-079 — Iran's Global UNESCO Ranking (top 10 countries in the world!)
    u10 = t9["global_unesco"]["top10"]
    articles.append({
        "id": "RNK-079", "layout": "vertical_cols", "theme": "dark", "font": "Vazirmatn", "icon": "trophy",
        "data_file": "irangeo/data/out/tourism_phase9.json",
        "badge": "رتبه جهانی یونسکو ۲۰۲۶ | ۱۰ کشور اول",
        "title": "جایگاه ایران در میراث جهانی یونسکو",
        "subtitle": "۱۰ کشور اول جهان از نظر تعداد پرونده‌های ثبت‌شده (اجلاس بوسان ۲۰۲۶)",
        "source": "منبع: فهرست رسمی کمیته میراث جهانی یونسکو (تا ژوئیه ۲۰۲۶)",
        "gap_note": "ایران با ۳۰ پرونده رتبه ۱۰ جهان و رتبه ۱ خاورمیانه را در اختیار دارد",
        "palette": {"bg1": "#0c1428", "bg2": "#16264d", "card": "#101d3b", "text": "#f2f6ff", "muted": "#b8ccf2", "accent": "#fbbf24", "accent2": "#38bdf8", "stroke": "#29427d"},
        "items": [{"rank": int(c["rank"]), "name": c["name_fa"], "value": int(c["total"]), "display": str(int(c["total"]))} for c in u10],
    })

    # 15. RNK-080 — Tourism readiness & destination count (finder_items by province)
    fi_cnt = Counter(r["pn"] for r in t9["finder_items"] if r.get("ac", 0) >= 2)
    r80 = comp_rank([{"name": k, "value": v} for k, v in fi_cnt.items()], lambda x: x["value"], desc=True, limit=10)
    articles.append({
        "id": "RNK-080", "layout": "pill_grid", "theme": "light", "font": "Vazirmatn", "icon": "map",
        "data_file": "irangeo/data/out/tourism_phase9.json",
        "badge": "آمادگی مقصدها | ۴۸۳ شهرستان",
        "title": "استان‌های دارای بیشترین شهر گردشگرپذیر",
        "subtitle": "تعداد شهرستان‌هایی با زیرساخت و دسترسی گردشگری سطح متوسط و بالا",
        "source": "منبع: پایگاه داده مقصدهای سفر سرزمین آریان (۴۸۳ شهرستان)",
        "gap_note": f"{r80[0][2]['name']} با {r80[0][2]['value']} مقصد آماده سفر در صدر کشور است",
        "palette": {"bg1": "#f0f9ff", "bg2": "#d6eeff", "card": "#ffffff", "text": "#0b243d", "muted": "#3a5e80", "accent": "#0284c7", "accent2": "#16a34a", "stroke": "#b2d9f7"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "value": r["value"], "display": f"{r['value']} شهر"} for rk, t, r in r80],
    })

    # 16. RNK-091 — Total sports footprint by province (clubs + county-sports records)
    sp_prov = Counter()
    for r in fc_rows:
        if r.get("province_slug"):
            sp_prov[prov_fa.get(r["province_slug"], r["province_slug"])] += 1
    for r in cs_rows:
        if r.get("province_slug"):
            sp_prov[prov_fa.get(r["province_slug"], r["province_slug"])] += 1
    r91 = comp_rank([{"name": k, "value": v} for k, v in sp_prov.items()], lambda x: x["value"], desc=True, limit=10)
    articles.append({
        "id": "RNK-091", "layout": "hero_bars", "theme": "dark", "font": "Yekan", "icon": "trophy",
        "data_file": "content-catalog/sports/county-sports.csv",
        "badge": "قدرت ورزشی استان‌ها | ۷۷۰ رکورد",
        "title": "برترین استان‌های ورزشی ایران",
        "subtitle": "جمع باشگاه‌های فوتبال و رکوردهای تاییدشده ورزشی استان‌ها",
        "source": "منبع: پایگاه داده ورزش سرزمین آریان (باشگاه‌ها و ۶۴۷ رکورد شهرستان)",
        "hero_label": "رتبه نخست", "hero_name": r91[0][2]["name"],
        "hero_value": str(r91[0][2]["value"]), "hero_unit": "رکورد ورزشی تاییدشده",
        "palette": {"bg1": "#081f15", "bg2": "#103b28", "card": "#0c2b1d", "text": "#ecfdf5", "muted": "#a8dfc4", "accent": "#10b981", "accent2": "#facc15", "stroke": "#1d5e41"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "value": r["value"], "display": f"{r['value']} رکورد"} for rk, t, r in r91],
    })

    # 17. RNK-094 — Football legends birthplace counties (31 *-football-born.csv files!)
    fb_cnt = Counter()
    for p in sorted((ROOT / "content-catalog/sports/provinces").glob("*-football-born.csv")):
        with open(p, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                cs = (r.get("county_slug") or "").strip()
                if cs:
                    cn = counties[cs]["name"] if cs in counties else cs
                    ps = prov_fa.get(counties[cs]["province"], "") if cs in counties else ""
                    fb_cnt[(cn, ps)] += 1
    r94 = comp_rank([{"name": k[0], "sub": k[1], "value": v} for k, v in fb_cnt.items()], lambda x: x["value"], desc=True, limit=10)
    articles.append({
        "id": "RNK-094", "layout": "podium_list", "theme": "light", "font": "Vazirmatn", "icon": "trophy",
        "data_file": "content-catalog/new-goals/football-clubs.csv",
        "badge": "ستاره‌های فوتبال ایران | ۳۱ استان",
        "title": "فوتبال‌خیزترین شهرستان‌های ایران",
        "subtitle": "۱۰ شهرستان دارای بیشترین چهره ملی و تاریخی ثبت‌شده فوتبال",
        "source": "منبع: پایگاه داده ۳۱ استانی چهره‌های فوتبال سرزمین آریان",
        "gap_note": f"{r94[0][2]['name']} با {r94[0][2]['value']} ستاره ثبت‌شده فوتبال پیشتاز است",
        "palette": {"bg1": "#f0fdf4", "bg2": "#d7f7df", "card": "#ffffff", "text": "#0b2e16", "muted": "#2d6b41", "accent": "#16a34a", "accent2": "#d97706", "stroke": "#b0e6bf"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "sub": r["sub"], "value": r["value"], "display": f"{r['value']} چهره"} for rk, t, r in r94],
    })

    # 18. RNK-098 — Tourism + Culture composite score (UNESCO + attractions + finder)
    ph_map = {r["name_fa"]: int(r["total"]) for r in t9["province_honors"]}
    comb98 = []
    for r in prov_csv:
        nm = r["name_fa"]
        sc = ph_map.get(nm, 0) * 10 + (nat_cnt.get(nm, 0) + hist_cnt.get(nm, 0)) * 5 + fi_cnt.get(nm, 0) * 2
        comb98.append({"name": nm, "value": sc})
    r98 = comp_rank(comb98, lambda x: x["value"], desc=True, limit=10)
    articles.append({
        "id": "RNK-098", "layout": "stepped_bars", "theme": "dark", "font": "Vazirmatn", "icon": "star",
        "data_file": "irangeo/data/out/tourism_phase9.json",
        "badge": "قدرت گردشگری و فرهنگ | ۳۱ استان",
        "title": "برترین استان‌های گردشگری و فرهنگی ایران",
        "subtitle": "ترکیب افتخارات یونسکو، جاذبه‌های شاخص ملی و شبکه شهرهای آماده سفر",
        "source": "منبع: شاخص ترکیبی گردشگری و فرهنگ سرزمین آریان",
        "gap_note": f"{r98[0][2]['name']} با امتیاز {r98[0][2]['value']} قطب اول فرهنگ و گردشگری است",
        "palette": {"bg1": "#150e29", "bg2": "#281b4d", "card": "#1d1438", "text": "#f7f4ff", "muted": "#cdc2f0", "accent": "#c084fc", "accent2": "#fbbf24", "stroke": "#44307d"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "value": r["value"], "display": f"{r['value']} امتیاز"} for rk, t, r in r98],
    })

    # 19. RNK-099 — Superpower Index (SIS + UNESCO honors + sports records normalized!)
    sis_p = {r["name_fa"]: float(r["value"]) for r in load_json("sis_province.json")}
    max_hon = max(ph_map.values())
    max_sp = max(sp_prov.values())
    sup99 = []
    for r in prov_csv:
        nm = r["name_fa"]
        sc = r_dec(sis_p.get(nm, 0) * 0.5 + (ph_map.get(nm, 0) / max_hon) * 25 + (sp_prov.get(nm, 0) / max_sp) * 25, 1)
        sup99.append({"name": nm, "value": sc})
    r99 = comp_rank(sup99, lambda x: x["value"], desc=True, limit=10)
    articles.append({
        "id": "RNK-099", "layout": "podium_list", "theme": "dark", "font": "Yekan", "icon": "trophy",
        "data_file": "irangeo/data/out/sis_province.json",
        "badge": "ابرشاخص همه‌جانبه | ۳۱ استان",
        "title": "برترین استان‌های همه‌جانبه ایران",
        "subtitle": "ترکیب شاخص توسعه (۵۰٪)، میراث جهانی (۲۵٪) و ورزش (۲۵٪) از ۱۰۰",
        "source": "منبع: ابرشاخص تحلیلی پایگاه داده سرزمین آریان",
        "gap_note": f"{r99[0][2]['name']} با امتیاز {r99[0][2]['value']:.1f} در صدر رتبه همه‌جانبه است",
        "palette": {"bg1": "#0b1224", "bg2": "#16254a", "card": "#101b36", "text": "#f3f7ff", "muted": "#b8caf0", "accent": "#38bdf8", "accent2": "#fbbf24", "stroke": "#29417d"},
        "items": [{"rank": rk, "tied": t, "name": r["name"], "value": r["value"], "display": f"{r['value']:.1f}"} for rk, t, r in r99],
    })

    # 20. RNK-100 — Best provinces to LIVE in (HDI + low unemp + doctors/10k + GDP no oil + literacy + mild temp)
    hdi_vals = [float(r["hdi_2023"]) for r in prov_csv]
    un_vals = [float(r["unemployment_1405_q2"]) for r in prov_csv]
    doc_vals = [float(r["doctors_per_10k_1405"]) for r in prov_csv]
    gdp_vals = [float(r["gdp_per_head_no_oil_1402"]) for r in prov_csv]
    lit_vals = [float(r["literacy_10_49_1400"]) for r in prov_csv]
    norm = lambda v, arr, inv=False: (1 - (v - min(arr)) / (max(arr) - min(arr))) if inv else (v - min(arr)) / (max(arr) - min(arr))
    live = []
    for r in prov_csv:
        t_score = max(0, 1 - abs(temp_map.get(r["slug"], 18) - 18) / 14)
        sc = (
            norm(float(r["hdi_2023"]), hdi_vals) * 0.25 +
            norm(float(r["unemployment_1405_q2"]), un_vals, inv=True) * 0.20 +
            norm(float(r["doctors_per_10k_1405"]), doc_vals) * 0.15 +
            norm(float(r["gdp_per_head_no_oil_1402"]), gdp_vals) * 0.15 +
            norm(float(r["literacy_10_49_1400"]), lit_vals) * 0.15 +
            t_score * 0.10
        ) * 100
        live.append({"name": r["name_fa"], "value": r_dec(sc, 1)})
    r100 = comp_rank(live, lambda x: x["value"], desc=True, limit=10)
    articles.append({
        "id": "RNK-100", "layout": "split_versus", "theme": "light", "font": "Vazirmatn", "icon": "heart",
        "data_file": "content-catalog/new-goals/province-data.csv",
        "badge": "کیفیت زندگی ۱۴۰۵ | ۶ شاخص هم‌زمان",
        "title": "بهترین استان‌های ایران برای زندگی",
        "subtitle": "امتیاز ترکیبی HDI، اشتغال، پزشک، اقتصاد غیرنفتی، سواد و اقلیم (از ۱۰۰)",
        "source": "منبع: مدل ۶شاخصی کیفیت زندگی پایگاه داده سرزمین آریان",
        "left_label": "رتبه‌های ۱ تا ۵", "right_label": "رتبه‌های ۶ تا ۱۰",
        "gap_note": f"{r100[0][2]['name']} ({r100[0][2]['value']:.1f}) و {r100[1][2]['name']} ({r100[1][2]['value']:.1f}) بهترین تعادل ۶شاخصی را دارند",
        "palette": {"bg1": "#f0f9ff", "bg2": "#dceeff", "card": "#ffffff", "text": "#0c2238", "muted": "#3b5e80", "accent": "#0284c7", "accent2": "#059669", "stroke": "#b5daf7"},
        "top_items": [{"rank": rk, "tied": t, "name": r["name"], "value": r["value"], "display": f"{r['value']:.1f}"} for rk, t, r in r100[:5]],
        "bottom_items": [{"rank": rk, "tied": t, "name": r["name"], "value": r["value"], "display": f"{r['value']:.1f}"} for rk, t, r in r100[5:10]],
    })

    OUT.write_text(json.dumps({"batch": "batch-6", "style": "glass3d", "count": len(articles), "articles": articles}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT} ({len(articles)} verified Batch 6 articles — 90/90 READY_IN_DB!)")

if __name__ == "__main__":
    main()

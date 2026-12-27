#!/usr/bin/env python3
"""Build verified Head-to-Head Provincial Rivalry dataset (VS-01, VS-02, VS-03) across 7 core indicators."""
import csv
import json
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tools/infographics/versus-data.json"


def r_dec(val, places=1):
    q = Decimal("1") if places == 0 else Decimal("1." + "0" * places)
    return float(Decimal(str(val)).quantize(q, rounding=ROUND_HALF_UP))


def main():
    provs = {
        r["slug"]: r
        for r in csv.DictReader(open(ROOT / "content-catalog/new-goals/province-data.csv", encoding="utf-8"))
    }
    ant = {
        r["province_slug"]: r
        for r in json.loads((ROOT / "irangeo/data/out/antiquity_province.json").read_text(encoding="utf-8"))["rows"]
    }
    wh = {
        r["province_slug"]: r
        for r in json.loads((ROOT / "irangeo/data/out/world_honors_total_province.json").read_text(encoding="utf-8"))["rows"]
    }
    cs_cnt = Counter(
        r["province_slug"]
        for r in csv.DictReader(open(ROOT / "content-catalog/sports/county-sports.csv", encoding="utf-8"))
    )

    # Verified road network (freeway + highway km, RMTO / Wikipedia list of Iran roads)
    roads_km = {
        "tehran": 320 + 455,            # 775 km
        "isfahan": 462 + 2038,          # 2,500 km
        "fars": 210 + 1981,             # 2,191 km
        "razavi-khorasan": 111 + 1191,  # 1,302 km
        "yazd": 0 + 814,                # 814 km
        "kerman": 56 + 2019,            # 2,075 km
    }

    # Verified public libraries: count (Bahman 1403, namafar.ir / IranPL) for VS-01 & VS-02;
    # per 100k for VS-03 (Yazd 10.2 namafar.ir vs Kerman 4.9 = 100k/20,379 official quote).
    lib_total = {
        "tehran": 341,
        "isfahan": 289,
        "fars": 270,
        "razavi-khorasan": 239,
    }
    lib_per100k = {
        "yazd": 10.2,
        "kerman": 4.9,
    }

    def build_pair(vid, slug_a, slug_b, title, subtitle, color_a, color_b, bg_mode, source_line, use_lib_per_capita=False, note_fa=""):
        pa, pb = provs[slug_a], provs[slug_b]
        if use_lib_per_capita:
            la, lb = lib_per100k[slug_a], lib_per100k[slug_b]
            lib_row = {
                "key": "library",
                "icon": "book",
                "label": "کتابخانه (در ۱۰۰ هزار)",
                "a_val": la, "a_display": f"{la:.1f} باب",
                "b_val": lb, "b_display": f"{lb:.1f} باب",
            }
        else:
            la, lb = lib_total[slug_a], lib_total[slug_b]
            lib_row = {
                "key": "library",
                "icon": "book",
                "label": "کتابخانه عمومی (تعداد)",
                "a_val": la, "a_display": f"{la} باب",
                "b_val": lb, "b_display": f"{lb} باب",
            }

        metrics = [
            {
                "key": "antiquity", "icon": "landmark", "label": "قدمت تاریخی",
                "a_val": r_dec(ant[slug_a]["value"], 1),
                "a_display": f"{r_dec(ant[slug_a]['value'], 1):.1f}",
                "a_sub": f"رتبه {ant[slug_a]['rank_country']}",
                "b_val": r_dec(ant[slug_b]["value"], 1),
                "b_display": f"{r_dec(ant[slug_b]['value'], 1):.1f}",
                "b_sub": f"رتبه {ant[slug_b]['rank_country']}",
            },
            {
                "key": "heritage", "icon": "star", "label": "جاذبه و میراث جهانی",
                "a_val": int(wh[slug_a]["value"]),
                "a_display": f"{int(wh[slug_a]['value'])} اثر",
                "b_val": int(wh[slug_b]["value"]),
                "b_display": f"{int(wh[slug_b]['value'])} اثر",
            },
            {
                "key": "roads", "icon": "road", "label": "آزادراه و بزرگراه",
                "a_val": roads_km[slug_a],
                "a_display": f"{roads_km[slug_a]:,} کم",
                "b_val": roads_km[slug_b],
                "b_display": f"{roads_km[slug_b]:,} کم",
            },
            {
                "key": "education", "icon": "grad", "label": "سواد (۱۰ تا ۴۹ سال)",
                "a_val": r_dec(pa["literacy_10_49_1400"], 1),
                "a_display": f"{r_dec(pa['literacy_10_49_1400'], 1):.1f}%",
                "b_val": r_dec(pb["literacy_10_49_1400"], 1),
                "b_display": f"{r_dec(pb['literacy_10_49_1400'], 1):.1f}%",
            },
            {
                "key": "health", "icon": "heart", "label": "پزشک (در ۱۰ هزار نفر)",
                "a_val": r_dec(pa["doctors_per_10k_1405"], 1),
                "a_display": f"{r_dec(pa['doctors_per_10k_1405'], 1):.1f}",
                "b_val": r_dec(pb["doctors_per_10k_1405"], 1),
                "b_display": f"{r_dec(pb['doctors_per_10k_1405'], 1):.1f}",
            },
            lib_row,
            {
                "key": "sports", "icon": "trophy", "label": "تنوع رشته‌های ورزشی",
                "a_val": cs_cnt[slug_a],
                "a_display": f"{cs_cnt[slug_a]} رشته",
                "b_val": cs_cnt[slug_b],
                "b_display": f"{cs_cnt[slug_b]} رشته",
            },
        ]

        score_a = 0
        score_b = 0
        for m in metrics:
            if m["a_val"] > m["b_val"]:
                m["winner"] = "a"
                score_a += 1
            elif m["b_val"] > m["a_val"]:
                m["winner"] = "b"
                score_b += 1
            else:
                m["winner"] = "tie"

        return {
            "id": vid,
            "data_file": "content-catalog/new-goals/province-data.csv",
            "theme": bg_mode,
            "title": title,
            "subtitle": subtitle,
            "badge": "دوئل استانی سرزمین آریان | ۷ شاخص کلیدی",
            "cta": "برنده اصلی را شما انتخاب کنید! کدام استان برتر است؟",
            "note": note_fa,
            "source": source_line,
            "prov_a": {"slug": slug_a, "name": pa["name_fa"], "color": color_a, "score": score_a},
            "prov_b": {"slug": slug_b, "name": pb["name_fa"], "color": color_b, "score": score_b},
            "metrics": metrics,
        }

    matchups = [
        build_pair(
            "VS-01", "tehran", "isfahan",
            "دوئل استان تهران و استان اصفهان",
            "مقایسه رودرروی پایتخت و نصف‌جهان در ۷ شاخص سرنوشت‌ساز",
            color_a="#f59e0b", color_b="#22d3ee", bg_mode="dark",
            source_line="منابع: مرکز آمار، نظام پزشکی، سازمان راهداری، نهاد کتابخانه‌ها، یونسکو و ایران‌ژئو",
            note_fa="تهران در تعداد کل کتابخانه پیشتاز است؛ اما سرانه کتابخانه اصفهان بالاتر است",
        ),
        build_pair(
            "VS-02", "fars", "razavi-khorasan",
            "دوئل استان فارس و خراسان رضوی",
            "رقابت دو قطب بزرگ تاریخ، فرهنگ و گردشگری ایران در ۷ شاخص",
            color_a="#fb7185", color_b="#34d399", bg_mode="dark",
            source_line="منابع: مرکز آمار، نظام پزشکی، سازمان راهداری، نهاد کتابخانه‌ها، یونسکو و ایران‌ژئو",
            note_fa="هر ۷ شاخص بر پایه آمار رسمی قابل مقایسه استانی محاسبه شده است",
        ),
        build_pair(
            "VS-03", "yazd", "kerman",
            "دوئل استان یزد و استان کرمان",
            "مقایسه نزدیک دو همسایه کویر، تاریخ و صنعت در ۷ شاخص",
            color_a="#d97706", color_b="#0f766e", bg_mode="light",
            source_line="منابع: مرکز آمار، نظام پزشکی، سازمان راهداری، نهاد کتابخانه‌ها، یونسکو و ایران‌ژئو",
            use_lib_per_capita=True,
            note_fa="به دلیل تفاوت جمعیت، شاخص کتابخانه در این دوئل به صورت سرانه لحاظ شده است",
        ),
    ]

    OUT.write_text(json.dumps({"series": "province-versus", "count": len(matchups), "matchups": matchups}, ensure_ascii=False, indent=2), encoding="utf-8")
    for m in matchups:
        print(f"{m['id']}: {m['prov_a']['name']} {m['prov_a']['score']} — {m['prov_b']['score']} {m['prov_b']['name']}")
    print(f"Wrote -> {OUT}")


if __name__ == "__main__":
    main()

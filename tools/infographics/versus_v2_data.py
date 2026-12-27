#!/usr/bin/env python3
"""Build verified Head-to-Head Provincial Rivalry v2 dataset (VS-04, VS-05, VS-06):
- 2 images per duel (poster cover + 7-indicator stats infographic) × 4 sizes = 8 WebPs per duel
- NO overall winner score, NO winner checkmarks, NO audience winner CTA in images
- Identical format/size/text color for both provinces; dramatic contrasting dual-color textured arena & distinctive VS
"""
import csv
import json
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tools/infographics/versus-v2-data.json"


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

    roads_km = {
        "lorestan": 160 + 628,           # 788 km
        "kermanshah": 0 + 452,           # 452 km
        "east-azerbaijan": 282 + 623,    # 905 km
        "west-azerbaijan": 35 + 439,     # 474 km
        "gilan": 64 + 487,               # 551 km
        "golestan": 0 + 308,             # 308 km
    }
    libs_fixed = {
        "lorestan": 60,
        "kermanshah": 108,
        "east-azerbaijan": 154,
        "west-azerbaijan": 102,
        "gilan": 104,
        "golestan": 77,
    }

    def m_row(key, icon, label, av, ad, bv, bd):
        return {"key": key, "icon": icon, "label": label, "a_val": av, "a_display": ad, "b_val": bv, "b_display": bd}

    def build(vid, sa, sb, subtitle, glow_a, glow_b, landmarks_a, landmarks_b, motifs_a, motifs_b, first_metric="antiquity"):
        pa, pb = provs[sa], provs[sb]
        if first_metric == "antiquity":
            row1 = m_row(
                "antiquity", "landmark", "قدمت تاریخی (رتبه)",
                r_dec(ant[sa]["value"], 1), f"{r_dec(ant[sa]['value'], 1):.1f} (#{ant[sa]['rank_country']})",
                r_dec(ant[sb]["value"], 1), f"{r_dec(ant[sb]['value'], 1):.1f} (#{ant[sb]['rank_country']})",
            )
            row7 = m_row(
                "sports", "trophy", "تنوع رشته‌های ورزشی",
                cs_cnt[sa], f"{cs_cnt[sa]} رشته",
                cs_cnt[sb], f"{cs_cnt[sb]} رشته",
            )
        else:
            row1 = m_row(
                "heritage", "star", "میراث و آثار جهانی",
                int(wh[sa]["value"]), f"{int(wh[sa]['value'])} اثر",
                int(wh[sb]["value"]), f"{int(wh[sb]['value'])} اثر",
            )
            row7 = m_row(
                "hdi", "chart", "شاخص توسعه انسانی",
                r_dec(pa["hdi_2023"], 3), f"{r_dec(pa['hdi_2023'], 3):.3f}",
                r_dec(pb["hdi_2023"], 3), f"{r_dec(pb['hdi_2023'], 3):.3f}",
            )

        if first_metric == "antiquity":
            metrics = [
                row1,
                m_row("heritage", "star", "میراث و آثار جهانی", int(wh[sa]["value"]), f"{int(wh[sa]['value'])} اثر", int(wh[sb]["value"]), f"{int(wh[sb]['value'])} اثر"),
                m_row("roads", "road", "آزادراه و بزرگراه", roads_km[sa], f"{roads_km[sa]:,} کم", roads_km[sb], f"{roads_km[sb]:,} کم"),
                m_row("education", "grad", "سواد (۱۰ تا ۴۹ سال)", r_dec(pa["literacy_10_49_1400"], 1), f"{r_dec(pa['literacy_10_49_1400'], 1):.1f}%", r_dec(pb["literacy_10_49_1400"], 1), f"{r_dec(pb['literacy_10_49_1400'], 1):.1f}%"),
                m_row("health", "heart", "پزشک (در ۱۰ هزار نفر)", r_dec(pa["doctors_per_10k_1405"], 1), f"{r_dec(pa['doctors_per_10k_1405'], 1):.1f}", r_dec(pb["doctors_per_10k_1405"], 1), f"{r_dec(pb['doctors_per_10k_1405'], 1):.1f}"),
                m_row("library", "book", "کتابخانه عمومی (ثابت)", libs_fixed[sa], f"{libs_fixed[sa]} باب", libs_fixed[sb], f"{libs_fixed[sb]} باب"),
                row7,
            ]
        else:
            metrics = [
                row1,
                m_row("roads", "road", "آزادراه و بزرگراه", roads_km[sa], f"{roads_km[sa]:,} کم", roads_km[sb], f"{roads_km[sb]:,} کم"),
                m_row("education", "grad", "سواد (۱۰ تا ۴۹ سال)", r_dec(pa["literacy_10_49_1400"], 1), f"{r_dec(pa['literacy_10_49_1400'], 1):.1f}%", r_dec(pb["literacy_10_49_1400"], 1), f"{r_dec(pb['literacy_10_49_1400'], 1):.1f}%"),
                m_row("health", "heart", "پزشک (در ۱۰ هزار نفر)", r_dec(pa["doctors_per_10k_1405"], 1), f"{r_dec(pa['doctors_per_10k_1405'], 1):.1f}", r_dec(pb["doctors_per_10k_1405"], 1), f"{r_dec(pb['doctors_per_10k_1405'], 1):.1f}"),
                m_row("library", "book", "کتابخانه عمومی (ثابت)", libs_fixed[sa], f"{libs_fixed[sa]} باب", libs_fixed[sb], f"{libs_fixed[sb]} باب"),
                m_row("sports", "trophy", "تنوع رشته‌های ورزشی", cs_cnt[sa], f"{cs_cnt[sa]} رشته", cs_cnt[sb], f"{cs_cnt[sb]} رشته"),
                row7,
            ]

        return {
            "id": vid,
            "data_file": "content-catalog/new-goals/province-data.csv",
            "title": f"استان {pa['name_fa']} در برابر استان {pb['name_fa']}",
            "subtitle": subtitle,
            "badge": "دوئل استانی سرزمین آریان",
            "source": "منابع: مرکز آمار، نظام پزشکی، سازمان راهداری، نهاد کتابخانه‌ها، یونسکو و ایران‌ژئو",
            "glow_a": glow_a,   # contrasting arena lighting color A (right)
            "glow_b": glow_b,   # contrasting arena lighting color B (left)
            "prov_a": {"slug": sa, "name": pa["name_fa"], "motifs": motifs_a, "landmarks": landmarks_a},
            "prov_b": {"slug": sb, "name": pb["name_fa"], "motifs": motifs_b, "landmarks": landmarks_b},
            "metrics": metrics,
        }

    matchups = [
        build(
            "VS-04", "lorestan", "kermanshah",
            "مقایسه آماری دو قطب زاگرس در ۷ شاخص کلیدی",
            glow_a="#ff5436", glow_b="#00d2ff",
            landmarks_a="قلعه فلک‌الافلاک · آبشار بیشه · جنگل بلوط",
            landmarks_b="طاق‌بستان · کتیبه بیستون · قله پراو",
            motifs_a="falak_bisheh", motifs_b="taq_bistoon",
            first_metric="heritage",
        ),
        build(
            "VS-05", "east-azerbaijan", "west-azerbaijan",
            "مقایسه آماری دو همسایه بزرگ شمال‌غرب در ۷ شاخص کلیدی",
            glow_a="#ff9f1c", glow_b="#7c3aed",
            landmarks_a="عمارت ائل‌گلی · مقبره‌الشعرا · سهند",
            landmarks_b="دریاچه ارومیه · قره‌کلیسا · تخت سلیمان",
            motifs_a="elgoli_sahand", motifs_b="urmia_church",
            first_metric="antiquity",
        ),
        build(
            "VS-06", "gilan", "golestan",
            "مقایسه آماری دو استان سرسبز شمال در ۷ شاخص کلیدی",
            glow_a="#10b981", glow_b="#f43f5e",
            landmarks_a="ماسوله · مزارع چای · دریای خزر",
            landmarks_b="برج گنبد قابوس · جنگل هیرکانی · اسب ترکمن",
            motifs_a="masouleh_tea", motifs_b="gonbad_hyrcanian",
            first_metric="antiquity",
        ),
    ]

    OUT.write_text(json.dumps({"series": "province-versus-v2", "count": len(matchups), "matchups": matchups}, ensure_ascii=False, indent=2), encoding="utf-8")
    for m in matchups:
        print(f"{m['id']}: {m['prov_a']['name']} vs {m['prov_b']['name']} ({len(m['metrics'])} metrics, glows {m['glow_a']}/{m['glow_b']})")
    print(f"Wrote -> {OUT}")


if __name__ == "__main__":
    main()

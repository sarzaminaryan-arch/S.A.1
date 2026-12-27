#!/usr/bin/env python3
"""Build verified Head-to-Head Provincial Rivalry v3 dataset — Batch 3 (VS-07, VS-08, VS-09):
- Style: Game of Thrones Battle-Torn House Banners (owner reference sheet, Cinzel Black 900 English font)
- Stats: PURE BOLD NUMBERS ONLY (units moved into center labels), emerald green (#34d399) row winner + check,
         neutral tie handling, ZERO overall score/tally, ZERO overall winner badge, ZERO CTA
- Output: 3 duels × 2 images × 4 sizes = 24 WebPs
"""
import csv
import json
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tools/infographics/versus-v3-batch3-data.json"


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
        "mazandaran": 36 + 820,    # 856 km (Wikipedia Jun 2026)
        "khuzestan": 135 + 1341,   # 1,476 km
        "bushehr": 0 + 695,        # 695 km
        "hormozgan": 34 + 845,     # 879 km
        "hamadan": 85 + 662,       # 747 km
        "ardabil": 0 + 336,        # 336 km
    }
    libs_fixed = {
        "mazandaran": 94,   # 85 + 9 (Oct 2026 iranpl/IRIB/IMNA)
        "khuzestan": 215,   # 178 + 36 + 1 (Nov 2026 IRIB/Khabarban)
        "bushehr": 80,      # 67 + 13 (Mehr 2024/2025; Sep 2026 local 79)
        "hormozgan": 92,    # 74 + 18 (Nov 2026 IBNA x2)
        "hamadan": 123,     # 114 + 9 (Nov 2026 IRIB)
        "ardabil": 79,      # 63 + 16 (Sep 2026 IRIB; Nov 2026 ISCA/Borna 80 incl. 1 mobile)
    }

    def row(key, icon, label, av, astr, bv, bstr):
        return {"key": key, "icon": icon, "label": label, "a": av, "aStr": astr, "b": bv, "bStr": bstr}

    def build(vid, sa, sb, pa_theme, pb_theme, glow_a, glow_b, use_antiquity=False):
        pa, pb = provs[sa], provs[sb]
        if use_antiquity:
            metrics = [
                row("antiquity", "landmark", "قدمت تاریخی (امتیاز)", r_dec(ant[sa]["value"], 1), f"{r_dec(ant[sa]['value'], 1):.1f}", r_dec(ant[sb]["value"], 1), f"{r_dec(ant[sb]['value'], 1):.1f}"),
                row("heritage",  "star",     "میراث و آثار جهانی", int(wh[sa]["value"]), f"{int(wh[sa]['value'])}", int(wh[sb]["value"]), f"{int(wh[sb]['value'])}"),
                row("roads",     "road",     "آزادراه و بزرگراه (کیلومتر)", roads_km[sa], f"{roads_km[sa]:,}", roads_km[sb], f"{roads_km[sb]:,}"),
                row("education", "grad",     "نرخ سواد (درصد)", r_dec(pa["literacy_10_49_1400"], 1), f"{r_dec(pa['literacy_10_49_1400'], 1):.1f}", r_dec(pb["literacy_10_49_1400"], 1), f"{r_dec(pb['literacy_10_49_1400'], 1):.1f}"),
                row("health",    "heart",    "پزشک (در ۱۰ هزار نفر)", r_dec(pa["doctors_per_10k_1405"], 1), f"{r_dec(pa['doctors_per_10k_1405'], 1):.1f}", r_dec(pb["doctors_per_10k_1405"], 1), f"{r_dec(pb['doctors_per_10k_1405'], 1):.1f}"),
                row("library",   "book",     "کتابخانه عمومی (ثابت)", libs_fixed[sa], f"{libs_fixed[sa]}", libs_fixed[sb], f"{libs_fixed[sb]}"),
                row("sports",    "trophy",   "تنوع رشته‌های ورزشی", cs_cnt[sa], f"{cs_cnt[sa]}", cs_cnt[sb], f"{cs_cnt[sb]}"),
            ]
        else:
            metrics = [
                row("heritage",  "star",     "میراث و آثار جهانی", int(wh[sa]["value"]), f"{int(wh[sa]['value'])}", int(wh[sb]["value"]), f"{int(wh[sb]['value'])}"),
                row("roads",     "road",     "آزادراه و بزرگراه (کیلومتر)", roads_km[sa], f"{roads_km[sa]:,}", roads_km[sb], f"{roads_km[sb]:,}"),
                row("education", "grad",     "نرخ سواد (درصد)", r_dec(pa["literacy_10_49_1400"], 1), f"{r_dec(pa['literacy_10_49_1400'], 1):.1f}", r_dec(pb["literacy_10_49_1400"], 1), f"{r_dec(pb['literacy_10_49_1400'], 1):.1f}"),
                row("health",    "heart",    "پزشک (در ۱۰ هزار نفر)", r_dec(pa["doctors_per_10k_1405"], 1), f"{r_dec(pa['doctors_per_10k_1405'], 1):.1f}", r_dec(pb["doctors_per_10k_1405"], 1), f"{r_dec(pb['doctors_per_10k_1405'], 1):.1f}"),
                row("library",   "book",     "کتابخانه عمومی (ثابت)", libs_fixed[sa], f"{libs_fixed[sa]}", libs_fixed[sb], f"{libs_fixed[sb]}"),
                row("sports",    "trophy",   "تنوع رشته‌های ورزشی", cs_cnt[sa], f"{cs_cnt[sa]}", cs_cnt[sb], f"{cs_cnt[sb]}"),
                row("hdi",       "chart",    "شاخص توسعه انسانی", r_dec(pa["hdi_2023"], 3), f"{r_dec(pa['hdi_2023'], 3):.3f}", r_dec(pb["hdi_2023"], 3), f"{r_dec(pb['hdi_2023'], 3):.3f}"),
            ]
        return {
            "id": vid,
            "badge": "دوئل استانی سرزمین آریان",
            "source": "منابع: مرکز آمار، نظام پزشکی، سازمان راهداری، نهاد کتابخانه‌ها، یونسکو و ایران‌ژئو",
            "glowA": glow_a,
            "glowB": glow_b,
            "provA": {"slug": sa, "fa": pa["name_fa"], **pa_theme},
            "provB": {"slug": sb, "fa": pb["name_fa"], **pb_theme},
            "metrics": metrics,
        }

    matchups = [
        # VS-07: Tyrell Emerald Green vs Martell Burnt Orange
        build(
            "VS-07", "mazandaran", "khuzestan",
            {"en": "MAZANDARAN", "house": "tyrell",    "b1": "#1f8a4c", "b2": "#0d4b26", "ink": "#fff8e7", "accent": "#e9d44d", "sigil": "damavand", "textShadow": True},
            {"en": "KHUZESTAN",  "house": "martell",   "b1": "#f08500", "b2": "#b84300", "ink": "#180a02", "accent": "#9b1c1c", "sigil": "ziggurat", "textShadow": False},
            glow_a="#22c55e", glow_b="#f97316",
            use_antiquity=False,
        ),
        # VS-08: Baratheon Royal Gold vs Arryn Deep Cobalt Blue
        build(
            "VS-08", "bushehr", "hormozgan",
            {"en": "BUSHEHR",    "house": "baratheon", "b1": "#f4c400", "b2": "#b58300", "ink": "#0c0a05", "accent": "#111827", "sigil": "dhow",     "textShadow": False},
            {"en": "HORMOZGAN",  "house": "arryn",     "b1": "#1668c7", "b2": "#0a3470", "ink": "#f8fafc", "accent": "#ffffff", "sigil": "hormoz",   "textShadow": True},
            glow_a="#eab308", glow_b="#3b82f6",
            use_antiquity=True,
        ),
        # VS-09: Lannister Deep Crimson vs Stark Frost-White
        build(
            "VS-09", "hamadan", "ardabil",
            {"en": "HAMADAN",    "house": "lannister", "b1": "#b3191f", "b2": "#5d090e", "ink": "#fff8e1", "accent": "#f6c945", "sigil": "avicenna", "textShadow": True},
            {"en": "ARDABIL",    "house": "stark",     "b1": "#f8fafc", "b2": "#cbd5e1", "ink": "#0f172a", "accent": "#1e293b", "sigil": "sabalan",  "textShadow": False},
            glow_a="#ef4444", glow_b="#e2e8f0",
            use_antiquity=False,
        ),
    ]

    OUT.write_text(json.dumps({"series": "province-versus-v3-got", "batch": 3, "matchups": matchups}, ensure_ascii=False, indent=2), encoding="utf-8")
    for m in matchups:
        wa = sum(1 for r in m["metrics"] if r["a"] > r["b"])
        wb = sum(1 for r in m["metrics"] if r["b"] > r["a"])
        ti = sum(1 for r in m["metrics"] if r["a"] == r["b"])
        print(f"{m['id']}: {m['provA']['fa']} ({m['provA']['house']}) vs {m['provB']['fa']} ({m['provB']['house']}) -> {wa}-{wb}-{ti} tie")
    print(f"Wrote -> {OUT}")


if __name__ == "__main__":
    main()

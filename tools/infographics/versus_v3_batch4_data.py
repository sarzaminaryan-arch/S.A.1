#!/usr/bin/env python3
"""Build verified Head-to-Head Provincial Rivalry v3 dataset — Batch 4 (VS-10, VS-11, VS-12):
- LOCKED PERMANENT 7 FIXED INDICATORS (owner directive 2026-12-27):
  1. antiquity  (اصالت و دیرینگی — replaced تنوع رشته‌های ورزشی!)
  2. heritage   (میراث و آثار جهانی)
  3. roads      (آزادراه و بزرگراه — کیلومتر)
  4. education  (نرخ سواد — درصد)
  5. health     (پزشک — در ۱۰ هزار نفر)
  6. library    (کتابخانه عمومی — ثابت)
  7. hdi        (شاخص توسعه انسانی)
- All 6 unplayed provinces in Batch 4 have COMPLETE 100% REAL values across all 7 indicators!
"""
import csv
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tools/infographics/versus-v3-batch4-data.json"

FIXED_7_KEYS = ["antiquity", "heritage", "roads", "education", "health", "library", "hdi"]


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

    roads_km = {
        "semnan": 30 + 693,             # 723 km (Wikipedia Sep 2026)
        "alborz": 143 + 93,             # 236 km (Wikipedia Sep 2026; RMTO 1403: 235)
        "markazi": 259 + 567,           # 826 km (RMTO 1403 / amarfact)
        "zanjan": 200 + 160,            # 360 km (Wikipedia Sep 2026; Tabnak 1403: 340)
        "sistan-baluchestan": 0 + 639,  # 639 km (Wikipedia Sep 2026; RMTO 1403: 597)
        "ilam": 0 + 180,                # 180 km (Wikipedia Sep 2026; RMTO 1403: 160)
    }
    libs_fixed = {
        "semnan": 79,             # 56 + 20 + 3 (IRIB Nov 11, 2026)
        "alborz": 78,             # 78 excl. 6 mobile (IRIB & ISNA Nov 18, 2026)
        "markazi": 87,            # 78 + 7 + 2 (Mehr Sep 2025; Ensafnews Dec 2026: 88 incl. 1 mobile)
        "zanjan": 94,             # 44 + 36 + 14 (Mehr Oct 17, 2026; 100 incl. 6 mobile)
        "sistan-baluchestan": 88, # 69 + 17 + 2 (Defapress Nov 15, 2026)
        "ilam": 53,               # 33 + 14 + 6 (Hawar Zagros Sep 5, 2026)
    }

    def row(key, icon, label, av, astr, bv, bstr):
        return {"key": key, "icon": icon, "label": label, "a": av, "aStr": astr, "b": bv, "bStr": bstr}

    def build(vid, sa, sb, pa_theme, pb_theme, glow_a, glow_b):
        pa, pb = provs[sa], provs[sb]
        assert ant[sa]["value"] is not None and ant[sb]["value"] is not None, f"Missing antiquity for {sa}/{sb}"
        metrics = [
            row("antiquity", "landmark", "اصالت و دیرینگی (امتیاز)", r_dec(ant[sa]["value"], 1), f"{r_dec(ant[sa]['value'], 1):.1f}", r_dec(ant[sb]["value"], 1), f"{r_dec(ant[sb]['value'], 1):.1f}"),
            row("heritage",  "star",     "میراث و آثار جهانی", int(wh[sa]["value"]), f"{int(wh[sa]['value'])}", int(wh[sb]["value"]), f"{int(wh[sb]['value'])}"),
            row("roads",     "road",     "آزادراه و بزرگراه (کیلومتر)", roads_km[sa], f"{roads_km[sa]:,}", roads_km[sb], f"{roads_km[sb]:,}"),
            row("education", "grad",     "نرخ سواد (درصد)", r_dec(pa["literacy_10_49_1400"], 1), f"{r_dec(pa['literacy_10_49_1400'], 1):.1f}", r_dec(pb["literacy_10_49_1400"], 1), f"{r_dec(pb['literacy_10_49_1400'], 1):.1f}"),
            row("health",    "heart",    "پزشک (در ۱۰ هزار نفر)", r_dec(pa["doctors_per_10k_1405"], 1), f"{r_dec(pa['doctors_per_10k_1405'], 1):.1f}", r_dec(pb["doctors_per_10k_1405"], 1), f"{r_dec(pb['doctors_per_10k_1405'], 1):.1f}"),
            row("library",   "book",     "کتابخانه عمومی (ثابت)", libs_fixed[sa], f"{libs_fixed[sa]}", libs_fixed[sb], f"{libs_fixed[sb]}"),
            row("hdi",       "chart",    "شاخص توسعه انسانی", r_dec(pa["hdi_2023"], 3), f"{r_dec(pa['hdi_2023'], 3):.3f}", r_dec(pb["hdi_2023"], 3), f"{r_dec(pb['hdi_2023'], 3):.3f}"),
        ]
        assert [m["key"] for m in metrics] == FIXED_7_KEYS, "Fixed 7-metric contract violated!"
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
        # VS-10: Targaryen Slate-Charcoal/Crimson vs Arryn Royal Cobalt/Frost White
        build(
            "VS-10", "semnan", "alborz",
            {"en": "SEMNAN",                  "house": "targaryen", "b1": "#2d3138", "b2": "#12151a", "ink": "#f8fafc", "accent": "#dc2626", "sigil": "semnan",  "textShadow": True},
            {"en": "ALBORZ",                  "house": "arryn",     "b1": "#1668c7", "b2": "#0a3470", "ink": "#f8fafc", "accent": "#ffffff", "sigil": "alborz",  "textShadow": True},
            glow_a="#dc2626", glow_b="#3b82f6",
        ),
        # VS-11: Lannister Deep Crimson/Gold vs Baratheon Royal Gold/Black
        build(
            "VS-11", "markazi", "zanjan",
            {"en": "MARKAZI",                 "house": "lannister", "b1": "#b3191f", "b2": "#5d090e", "ink": "#fff8e1", "accent": "#f6c945", "sigil": "markazi", "textShadow": True},
            {"en": "ZANJAN",                  "house": "baratheon", "b1": "#f4c400", "b2": "#b58300", "ink": "#0c0a05", "accent": "#111827", "sigil": "zanjan",  "textShadow": False},
            glow_a="#ef4444", glow_b="#eab308",
        ),
        # VS-12: Martell Burnt Orange/Crimson vs Tyrell Emerald Green/Gold
        build(
            "VS-12", "sistan-baluchestan", "ilam",
            {"en": "SISTAN &\nBALUCHESTAN",   "house": "martell",   "b1": "#e87500", "b2": "#9c3800", "ink": "#180a02", "accent": "#7f1d1d", "sigil": "sistan",  "textShadow": False},
            {"en": "ILAM",                    "house": "tyrell",    "b1": "#1f8a4c", "b2": "#0d4b26", "ink": "#fff8e7", "accent": "#e9d44d", "sigil": "ilam",    "textShadow": True},
            glow_a="#f97316", glow_b="#22c55e",
        ),
    ]

    OUT.write_text(json.dumps({"series": "province-versus-v3-got", "batch": 4, "fixed7": FIXED_7_KEYS, "matchups": matchups}, ensure_ascii=False, indent=2), encoding="utf-8")
    for m in matchups:
        wa = sum(1 for r in m["metrics"] if r["a"] > r["b"])
        wb = sum(1 for r in m["metrics"] if r["b"] > r["a"])
        ti = sum(1 for r in m["metrics"] if r["a"] == r["b"])
        print(f"{m['id']}: {m['provA']['fa']} ({m['provA']['house']}) vs {m['provB']['fa']} ({m['provB']['house']}) -> {wa}-{wb}-{ti} tie")
    print(f"Wrote -> {OUT}")


if __name__ == "__main__":
    main()

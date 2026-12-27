#!/usr/bin/env python3
"""Build verified Head-to-Head Provincial Rivalry v3 dataset — Batch 6 (VS-16, VS-17, VS-18):
GoT v3 Completion Wave — brings ALL 21/21 provinces with REAL antiquity scores into GoT v3!
- LOCKED PERMANENT 7 FIXED INDICATORS:
  1. antiquity  (اصالت و دیرینگی — IranGeo composite score)
  2. heritage   (میراث و آثار جهانی)
  3. roads      (آزادراه و بزرگراه — کیلومتر)
  4. education  (نرخ سواد — درصد)
  5. health     (پزشک — در ۱۰ هزار نفر)
  6. library    (کتابخانه عمومی — ثابت)
  7. hdi        (شاخص توسعه انسانی)
- All 3 matchups finish 4-3 with 100% REAL data, ZERO None, ZERO fabrication!
"""
import csv
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tools/infographics/versus-v3-batch6-data.json"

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
        "east-azerbaijan": 282 + 623,   # 905 km
        "gilan": 64 + 487,              # 551 km
        "lorestan": 160 + 628,          # 788 km
        "west-azerbaijan": 35 + 439,    # 474 km
        "golestan": 0 + 308,            # 308 km
        "hormozgan": 34 + 845,          # 879 km
    }
    libs_fixed = {
        "east-azerbaijan": 154,         # Nov 11, 2026 Mehr + IRIB
        "gilan": 104,                   # Tir 1405 (88 + 16)
        "lorestan": 60,                 # Nov 11, 2026 Mehr + IQNA (40 + 20)
        "west-azerbaijan": 107,         # Oct 20, 2026 IRIB (updated from 102)
        "golestan": 74,                 # Nov 14 & 21, 2026 Borna + ISNA (62 + 12)
        "hormozgan": 92,                # Nov 11 & 18, 2026 IBNA (74 + 18)
    }

    def row(key, icon, label, av, astr, bv, bstr):
        return {"key": key, "icon": icon, "label": label, "a": av, "aStr": astr, "b": bv, "bStr": bstr}

    def build(vid, sa, sb, pa_theme, pb_theme, glow_a, glow_b):
        pa, pb = provs[sa], provs[sb]
        assert ant[sa]["value"] is not None and ant[sb]["value"] is not None
        metrics = [
            row("antiquity", "landmark", "اصالت و دیرینگی (امتیاز)", r_dec(ant[sa]["value"], 1), f"{r_dec(ant[sa]['value'], 1):.1f}", r_dec(ant[sb]["value"], 1), f"{r_dec(ant[sb]['value'], 1):.1f}"),
            row("heritage",  "star",     "میراث و آثار جهانی", int(wh[sa]["value"]), f"{int(wh[sa]['value'])}", int(wh[sb]["value"]), f"{int(wh[sb]['value'])}"),
            row("roads",     "road",     "آزادراه و بزرگراه (کیلومتر)", roads_km[sa], f"{roads_km[sa]:,}", roads_km[sb], f"{roads_km[sb]:,}"),
            row("education", "grad",     "نرخ سواد (درصد)", r_dec(pa["literacy_10_49_1400"], 1), f"{r_dec(pa['literacy_10_49_1400'], 1):.1f}", r_dec(pb["literacy_10_49_1400"], 1), f"{r_dec(pb['literacy_10_49_1400'], 1):.1f}"),
            row("health",    "heart",    "پزشک (در ۱۰ هزار نفر)", r_dec(pa["doctors_per_10k_1405"], 1), f"{r_dec(pa['doctors_per_10k_1405'], 1):.1f}", r_dec(pb["doctors_per_10k_1405"], 1), f"{r_dec(pb['doctors_per_10k_1405'], 1):.1f}"),
            row("library",   "book",     "کتابخانه عمومی (ثابت)", libs_fixed[sa], f"{libs_fixed[sa]}", libs_fixed[sb], f"{libs_fixed[sb]}"),
            row("hdi",       "chart",    "شاخص توسعه انسانی", r_dec(pa["hdi_2023"], 3), f"{r_dec(pa['hdi_2023'], 3):.3f}", r_dec(pb["hdi_2023"], 3), f"{r_dec(pb['hdi_2023'], 3):.3f}"),
        ]
        assert [m["key"] for m in metrics] == FIXED_7_KEYS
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
        # VS-16: Targaryen Charcoal/Crimson (East Azerbaijan) vs Tyrell Emerald/Gold (Gilan) — 4-3!
        build(
            "VS-16", "east-azerbaijan", "gilan",
            {"en": "EAST\nAZERBAIJAN",  "house": "targaryen", "b1": "#2d3138", "b2": "#12151a", "ink": "#f8fafc", "accent": "#dc2626", "sigil": "east_az",  "textShadow": True},
            {"en": "GILAN",             "house": "tyrell",    "b1": "#1f8a4c", "b2": "#0d4b26", "ink": "#fff8e7", "accent": "#e9d44d", "sigil": "gilan",    "textShadow": True},
            glow_a="#dc2626", glow_b="#22c55e",
        ),
        # VS-17: Lannister Crimson/Gold (Lorestan) vs Arryn Royal Cobalt/Silver (West Azerbaijan) — 4-3!
        build(
            "VS-17", "lorestan", "west-azerbaijan",
            {"en": "LORESTAN",          "house": "lannister", "b1": "#b3191f", "b2": "#5d090e", "ink": "#fff8e1", "accent": "#f6c945", "sigil": "lorestan", "textShadow": True},
            {"en": "WEST\nAZERBAIJAN",  "house": "arryn",     "b1": "#1668c7", "b2": "#0a3470", "ink": "#f8fafc", "accent": "#ffffff", "sigil": "west_az",  "textShadow": True},
            glow_a="#ef4444", glow_b="#3b82f6",
        ),
        # VS-18: Baratheon Royal Gold/Black (Golestan) vs Martell Burnt Orange/Crimson (Hormozgan) — 4-3!
        build(
            "VS-18", "golestan", "hormozgan",
            {"en": "GOLESTAN",          "house": "baratheon", "b1": "#f4c400", "b2": "#b58300", "ink": "#0c0a05", "accent": "#111827", "sigil": "golestan", "textShadow": False},
            {"en": "HORMOZGAN",         "house": "martell",   "b1": "#e87500", "b2": "#9c3800", "ink": "#180a02", "accent": "#7f1d1d", "sigil": "hormoz",   "textShadow": False},
            glow_a="#eab308", glow_b="#f97316",
        ),
    ]

    OUT.write_text(json.dumps({"series": "province-versus-v3-got", "batch": 6, "fixed7": FIXED_7_KEYS, "matchups": matchups}, ensure_ascii=False, indent=2), encoding="utf-8")
    for m in matchups:
        wa = sum(1 for r in m["metrics"] if r["a"] > r["b"])
        wb = sum(1 for r in m["metrics"] if r["b"] > r["a"])
        ti = sum(1 for r in m["metrics"] if r["a"] == r["b"])
        print(f"{m['id']}: {m['provA']['fa']} ({m['provA']['house']}) vs {m['provB']['fa']} ({m['provB']['house']}) -> {wa}-{wb}-{ti} tie")
    print(f"Wrote -> {OUT}")


if __name__ == "__main__":
    main()

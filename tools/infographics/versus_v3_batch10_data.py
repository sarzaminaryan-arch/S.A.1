#!/usr/bin/env python3
"""Build verified Head-to-Head Provincial Rivalry v3 dataset — Batch 10 SUPER-DERBIES SEASON 3 (VS-30, VS-31, VS-32):
- Milestone: Kermanshah enters GoT v3 (Taq-e Bostan crest) -> ALL 31/31 PROVINCES OF IRAN NOW IN GoT v3!
- Unified Permanent Fixed-7 w/ owner-restored `sports_diversity`:
  - VS-30: مازندران vs یزد (4-3) — Damavand vs Windcatchers (0.823 vs 0.824 HDI!)
  - VS-31: کرمانشاه vs خراسان جنوبی (4-3) — Taq-e Bostan vs Akbariyeh
  - VS-32: گیلان vs سمنان (4-3) — Caspian vs Silk Road Gate
"""
import csv
import json
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tools/infographics/versus-v3-batch10-data.json"

FIXED_7_KEYS = ["heritage", "roads", "education", "health", "library", "sports", "hdi"]


def r_dec(val, places=1):
    q = Decimal("1") if places == 0 else Decimal("1." + "0" * places)
    return float(Decimal(str(val)).quantize(q, rounding=ROUND_HALF_UP))


def main():
    provs = {
        r["slug"]: r
        for r in csv.DictReader(open(ROOT / "content-catalog/new-goals/province-data.csv", encoding="utf-8"))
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
        "mazandaran": 856,
        "yazd": 814,
        "kermanshah": 452,
        "south-khorasan": 849,
        "gilan": 551,
        "semnan": 723,
    }
    libs_fixed = {
        "mazandaran": 94,
        "yazd": 111,
        "kermanshah": 108,
        "south-khorasan": 83,
        "gilan": 104,
        "semnan": 79,
    }

    def row(key, icon, label, av, astr, bv, bstr):
        return {"key": key, "icon": icon, "label": label, "a": av, "aStr": astr, "b": bv, "bStr": bstr}

    def build(vid, sa, sb, pa_theme, pb_theme, glow_a, glow_b):
        pa, pb = provs[sa], provs[sb]
        metrics = [
            row("heritage",  "star",   "میراث و آثار جهانی", int(wh[sa]["value"]), f"{int(wh[sa]['value'])}", int(wh[sb]["value"]), f"{int(wh[sb]['value'])}"),
            row("roads",     "road",   "آزادراه و بزرگراه (کیلومتر)", roads_km[sa], f"{roads_km[sa]:,}", roads_km[sb], f"{roads_km[sb]:,}"),
            row("education", "grad",   "نرخ سواد (درصد)", r_dec(pa["literacy_10_49_1400"], 1), f"{r_dec(pa['literacy_10_49_1400'], 1):.1f}", r_dec(pb["literacy_10_49_1400"], 1), f"{r_dec(pb['literacy_10_49_1400'], 1):.1f}"),
            row("health",    "heart",  "پزشک (در ۱۰ هزار نفر)", r_dec(pa["doctors_per_10k_1405"], 1), f"{r_dec(pa['doctors_per_10k_1405'], 1):.1f}", r_dec(pb["doctors_per_10k_1405"], 1), f"{r_dec(pb['doctors_per_10k_1405'], 1):.1f}"),
            row("library",   "book",   "کتابخانه عمومی (ثابت)", libs_fixed[sa], f"{libs_fixed[sa]}", libs_fixed[sb], f"{libs_fixed[sb]}"),
            row("sports",    "trophy", "تنوع رشته‌های ورزشی", cs_cnt[sa], f"{cs_cnt[sa]}", cs_cnt[sb], f"{cs_cnt[sb]}"),
            row("hdi",       "chart",  "شاخص توسعه انسانی", r_dec(pa["hdi_2023"], 3), f"{r_dec(pa['hdi_2023'], 3):.3f}", r_dec(pb["hdi_2023"], 3), f"{r_dec(pb['hdi_2023'], 3):.3f}"),
        ]
        assert [m["key"] for m in metrics] == FIXED_7_KEYS
        return {
            "id": vid,
            "badge": "اَبَردربی استانی سرزمین آریان",
            "source": "منابع: مرکز آمار، نظام پزشکی، سازمان راهداری، نهاد کتابخانه‌ها، یونسکو و ایران‌ژئو",
            "glowA": glow_a,
            "glowB": glow_b,
            "provA": {"slug": sa, "fa": pa["name_fa"], **pa_theme},
            "provB": {"slug": sb, "fa": pb["name_fa"], **pb_theme},
            "metrics": metrics,
        }

    matchups = [
        # VS-30: Tyrell (Mazandaran) vs Baratheon (Yazd) — 4-3!
        build(
            "VS-30", "mazandaran", "yazd",
            {"en": "MAZANDARAN",        "house": "tyrell",    "b1": "#1f8a4c", "b2": "#0d4b26", "ink": "#fff8e7", "accent": "#e9d44d", "sigil": "damavand",   "textShadow": True},
            {"en": "YAZD",              "house": "baratheon", "b1": "#f4c400", "b2": "#b58300", "ink": "#0c0a05", "accent": "#111827", "sigil": "yazd",       "textShadow": False},
            glow_a="#22c55e", glow_b="#eab308",
        ),
        # VS-31: Lannister (Kermanshah) vs Martell (South Khorasan) — 4-3!
        build(
            "VS-31", "kermanshah", "south-khorasan",
            {"en": "KERMANSHAH",        "house": "lannister", "b1": "#b3191f", "b2": "#5d090e", "ink": "#fff8e1", "accent": "#f6c945", "sigil": "kermanshah", "textShadow": True},
            {"en": "SOUTH\nKHORASAN",   "house": "martell",   "b1": "#e87500", "b2": "#9c3800", "ink": "#180a02", "accent": "#7f1d1d", "sigil": "south_kh",   "textShadow": False},
            glow_a="#ef4444", glow_b="#f97316",
        ),
        # VS-32: Arryn (Gilan) vs Targaryen (Semnan) — 4-3!
        build(
            "VS-32", "gilan", "semnan",
            {"en": "GILAN",             "house": "arryn",     "b1": "#1668c7", "b2": "#0a3470", "ink": "#f8fafc", "accent": "#ffffff", "sigil": "gilan",      "textShadow": True},
            {"en": "SEMNAN",            "house": "targaryen", "b1": "#2d3138", "b2": "#12151a", "ink": "#f8fafc", "accent": "#dc2626", "sigil": "semnan",     "textShadow": True},
            glow_a="#3b82f6", glow_b="#dc2626",
        ),
    ]

    OUT.write_text(json.dumps({"series": "province-versus-v3-got", "batch": 10, "fixed7": FIXED_7_KEYS, "matchups": matchups}, ensure_ascii=False, indent=2), encoding="utf-8")
    for m in matchups:
        wa = sum(1 for r in m["metrics"] if r["a"] > r["b"])
        wb = sum(1 for r in m["metrics"] if r["b"] > r["a"])
        ti = sum(1 for r in m["metrics"] if r["a"] == r["b"])
        print(f"{m['id']}: {m['provA']['fa']} ({m['provA']['house']}) vs {m['provB']['fa']} ({m['provB']['house']}) -> {wa}-{wb}-{ti} tie")
    print(f"Wrote -> {OUT}")


if __name__ == "__main__":
    main()

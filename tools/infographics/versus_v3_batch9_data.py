#!/usr/bin/env python3
"""Build verified Head-to-Head Provincial Rivalry v3 dataset — Batch 9 SUPER-DERBIES SEASON 2 (VS-27, VS-28, VS-29):
Unified Permanent Fixed-7 w/ owner-restored `sports_diversity`:
  - VS-27: خراسان رضوی vs یزد (3-4) — Mashhad vs Yazd
  - VS-28: خوزستان vs آذربایجان شرقی (4-3) — Ahvaz vs Tabriz
  - VS-29: اصفهان vs فارس (5-2) — Half the World vs Persepolis (Heritage El Clásico!)
"""
import csv
import json
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tools/infographics/versus-v3-batch9-data.json"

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
        "razavi-khorasan": 1302,    # B1/B5
        "yazd": 814,                # B1/B5
        "khuzestan": 1476,          # B3
        "east-azerbaijan": 905,     # B2/B6
        "isfahan": 2500,            # B1/B5
        "fars": 2191,               # B1/B5
    }
    libs_fixed = {
        "razavi-khorasan": 239,     # B1/B5
        "yazd": 111,                # B5 (Nov 10, 2026)
        "khuzestan": 215,           # B3 (Nov 18, 2026)
        "east-azerbaijan": 154,     # B6 (Nov 11, 2026)
        "isfahan": 289,             # B1/B5
        "fars": 270,                # B1/B5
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
        # VS-27: Arryn (Razavi Khorasan) vs Baratheon (Yazd) — 3-4!
        build(
            "VS-27", "razavi-khorasan", "yazd",
            {"en": "RAZAVI\nKHORASAN",   "house": "arryn",     "b1": "#1668c7", "b2": "#0a3470", "ink": "#f8fafc", "accent": "#ffffff", "sigil": "razavi",   "textShadow": True},
            {"en": "YAZD",               "house": "baratheon", "b1": "#f4c400", "b2": "#b58300", "ink": "#0c0a05", "accent": "#111827", "sigil": "yazd",     "textShadow": False},
            glow_a="#3b82f6", glow_b="#eab308",
        ),
        # VS-28: Martell (Khuzestan) vs Targaryen (East Azerbaijan) — 4-3!
        build(
            "VS-28", "khuzestan", "east-azerbaijan",
            {"en": "KHUZESTAN",          "house": "martell",   "b1": "#e87500", "b2": "#9c3800", "ink": "#180a02", "accent": "#7f1d1d", "sigil": "ziggurat", "textShadow": False},
            {"en": "EAST\nAZERBAIJAN",   "house": "targaryen", "b1": "#2d3138", "b2": "#12151a", "ink": "#f8fafc", "accent": "#dc2626", "sigil": "east_az",  "textShadow": True},
            glow_a="#f97316", glow_b="#dc2626",
        ),
        # VS-29: Tyrell (Isfahan) vs Lannister (Fars) — 5-2! (Heritage El Clásico!)
        build(
            "VS-29", "isfahan", "fars",
            {"en": "ISFAHAN",            "house": "tyrell",    "b1": "#1f8a4c", "b2": "#0d4b26", "ink": "#fff8e7", "accent": "#e9d44d", "sigil": "isfahan",  "textShadow": True},
            {"en": "FARS",               "house": "lannister", "b1": "#b3191f", "b2": "#5d090e", "ink": "#fff8e1", "accent": "#f6c945", "sigil": "fars",     "textShadow": True},
            glow_a="#22c55e", glow_b="#ef4444",
        ),
    ]

    OUT.write_text(json.dumps({"series": "province-versus-v3-got", "batch": 9, "fixed7": FIXED_7_KEYS, "matchups": matchups}, ensure_ascii=False, indent=2), encoding="utf-8")
    for m in matchups:
        wa = sum(1 for r in m["metrics"] if r["a"] > r["b"])
        wb = sum(1 for r in m["metrics"] if r["b"] > r["a"])
        ti = sum(1 for r in m["metrics"] if r["a"] == r["b"])
        print(f"{m['id']}: {m['provA']['fa']} ({m['provA']['house']}) vs {m['provB']['fa']} ({m['provB']['house']}) -> {wa}-{wb}-{ti} tie")
    print(f"Wrote -> {OUT}")


if __name__ == "__main__":
    main()

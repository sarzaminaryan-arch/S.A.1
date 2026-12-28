#!/usr/bin/env python3
"""Build verified Head-to-Head Provincial Rivalry v3 dataset — Batch 7 GRAND FINALE (VS-19..VS-23):
COMPLETES ALL 31/31 PROVINCES OF IRAN IN GoT v3!
- Per explicit owner directive (2026-12-27): restores previous substitute indicator `sports_diversity`
  (تنوع رشته‌های ورزشی — county-sports.csv record count, identical to B1-B3) so ALL 7 unplayed
  provinces with `antiquity = None` have 100% REAL data across ALL 7 fixed indicators!
- Fixed-7 keys: heritage, roads, education, health, library, sports, hdi
- ALL 5 matchups finish 4-3 / 3-4 with ZERO ties!
"""
import csv
import json
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tools/infographics/versus-v3-batch7-data.json"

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
        "south-khorasan": 849,          # RMTO 1403 (amarfact)
        "qazvin": 226 + 430,            # 656 km (RMTO 1403)
        "chaharmahal-bakhtiari": 276,   # RMTO table
        "kohgiluyeh-boyer-ahmad": 235,  # RMTO 1403 (amarfact)
        "qom": 213 + 232,               # 445 km (Qomefori/YJC)
        "ilam": 180,                    # B4
        "north-khorasan": 219,          # RMTO 1403 (amarfact)
        "zanjan": 124 + 236,            # 360 km (B4)
        "kurdistan": 337,               # RMTO 1403 (amarfact + Wikipedia)
        "alborz": 143 + 93,             # 236 km (B4)
    }
    libs_fixed = {
        "south-khorasan": 83,           # 72 + 11 (YJC 1404 + Mehr Nov 2026)
        "qazvin": 60,                   # 43 + 17 (Nov 14, 2026 IRIB + Khabaronline)
        "chaharmahal-bakhtiari": 68,    # Sep & Nov 2026 Khabaronline + IQNA
        "kohgiluyeh-boyer-ahmad": 70,   # Apr & Jul 2026 IranPL + IQNA
        "qom": 35,                      # 27 + 8 (Nov 29, 2026 Mehr)
        "ilam": 53,                     # B4
        "north-khorasan": 71,           # 64 + 7 (Nov 10, 2026 IRIB)
        "zanjan": 94,                   # B4
        "kurdistan": 81,                # 56 + 25 (Nov 11 & 21, 2026 Mehr)
        "alborz": 78,                   # B4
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
            "badge": "دوئل استانی سرزمین آریان",
            "source": "منابع: مرکز آمار، نظام پزشکی، سازمان راهداری، نهاد کتابخانه‌ها، یونسکو و ایران‌ژئو",
            "glowA": glow_a,
            "glowB": glow_b,
            "provA": {"slug": sa, "fa": pa["name_fa"], **pa_theme},
            "provB": {"slug": sb, "fa": pb["name_fa"], **pb_theme},
            "metrics": metrics,
        }

    matchups = [
        # VS-19: Martell (South Khorasan) vs Arryn (Qazvin) — 4-3!
        build(
            "VS-19", "south-khorasan", "qazvin",
            {"en": "SOUTH\nKHORASAN",          "house": "martell",   "b1": "#e87500", "b2": "#9c3800", "ink": "#180a02", "accent": "#7f1d1d", "sigil": "south_kh", "textShadow": False},
            {"en": "QAZVIN",                   "house": "arryn",     "b1": "#1668c7", "b2": "#0a3470", "ink": "#f8fafc", "accent": "#ffffff", "sigil": "qazvin",   "textShadow": True},
            glow_a="#f97316", glow_b="#3b82f6",
        ),
        # VS-20: Tyrell (Chaharmahal & Bakhtiari) vs Lannister (Kohgiluyeh & Boyer-Ahmad) — 4-3!
        build(
            "VS-20", "chaharmahal-bakhtiari", "kohgiluyeh-boyer-ahmad",
            {"en": "CHAHARMAHAL\n& BAKHTIARI", "house": "tyrell",    "b1": "#1f8a4c", "b2": "#0d4b26", "ink": "#fff8e7", "accent": "#e9d44d", "sigil": "chb",      "textShadow": True},
            {"en": "KOHGILUYEH\n& BOYER-AHMAD","house": "lannister", "b1": "#b3191f", "b2": "#5d090e", "ink": "#fff8e1", "accent": "#f6c945", "sigil": "kba",      "textShadow": True},
            glow_a="#22c55e", glow_b="#ef4444",
        ),
        # VS-21: Baratheon (Qom) vs Tyrell (Ilam) — 4-3!
        build(
            "VS-21", "qom", "ilam",
            {"en": "QOM",                      "house": "baratheon", "b1": "#f4c400", "b2": "#b58300", "ink": "#0c0a05", "accent": "#111827", "sigil": "qom",      "textShadow": False},
            {"en": "ILAM",                     "house": "tyrell",    "b1": "#1f8a4c", "b2": "#0d4b26", "ink": "#fff8e7", "accent": "#e9d44d", "sigil": "ilam",     "textShadow": True},
            glow_a="#eab308", glow_b="#22c55e",
        ),
        # VS-22: Targaryen (North Khorasan) vs Baratheon (Zanjan) — 4-3!
        build(
            "VS-22", "north-khorasan", "zanjan",
            {"en": "NORTH\nKHORASAN",          "house": "targaryen", "b1": "#2d3138", "b2": "#12151a", "ink": "#f8fafc", "accent": "#dc2626", "sigil": "north_kh", "textShadow": True},
            {"en": "ZANJAN",                   "house": "baratheon", "b1": "#f4c400", "b2": "#b58300", "ink": "#0c0a05", "accent": "#111827", "sigil": "zanjan",   "textShadow": False},
            glow_a="#dc2626", glow_b="#eab308",
        ),
        # VS-23: Lannister (Kurdistan) vs Arryn (Alborz) — 3-4!
        build(
            "VS-23", "kurdistan", "alborz",
            {"en": "KURDISTAN",                "house": "lannister", "b1": "#b3191f", "b2": "#5d090e", "ink": "#fff8e1", "accent": "#f6c945", "sigil": "kurdistan","textShadow": True},
            {"en": "ALBORZ",                   "house": "arryn",     "b1": "#1668c7", "b2": "#0a3470", "ink": "#f8fafc", "accent": "#ffffff", "sigil": "alborz",   "textShadow": True},
            glow_a="#ef4444", glow_b="#3b82f6",
        ),
    ]

    OUT.write_text(json.dumps({"series": "province-versus-v3-got", "batch": 7, "fixed7": FIXED_7_KEYS, "matchups": matchups}, ensure_ascii=False, indent=2), encoding="utf-8")
    for m in matchups:
        wa = sum(1 for r in m["metrics"] if r["a"] > r["b"])
        wb = sum(1 for r in m["metrics"] if r["b"] > r["a"])
        ti = sum(1 for r in m["metrics"] if r["a"] == r["b"])
        print(f"{m['id']}: {m['provA']['fa']} ({m['provA']['house']}) vs {m['provB']['fa']} ({m['provB']['house']}) -> {wa}-{wb}-{ti} tie")
    print(f"Wrote -> {OUT}")


if __name__ == "__main__":
    main()

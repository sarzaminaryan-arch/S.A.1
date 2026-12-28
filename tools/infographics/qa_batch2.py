#!/usr/bin/env python3
"""
Sarzamin Aryan — Batch 2 Automated Infographic QA Gate
Verifies all 40 WebPs + exact DB accuracy vs irangeo/data/out/*.json + Persian spelling/ZWNJ.
"""

from __future__ import annotations

import json
import re
import struct
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "deliverables/ranking-infographics/batch-2/manifest.json"
BATCH_DATA = ROOT / "tools/infographics/batch2-data.json"
OUT_DIR = ROOT / "irangeo/data/out"

SIZE_SPECS = {
    "featured": (1200, 675, 140 * 1024),
    "instagram": (1080, 1350, 160 * 1024),
    "shorts": (1080, 1920, 190 * 1024),
    "serp_thumb": (600, 450, 55 * 1024),
}

ARABIC_BAD = {"\u064a": "ي", "\u0643": "ك"}
ZWNJ_BAD = [
    r"\bمی شود\b", r"\bمی کنند\b", r"\bرتبه بندی\b", r"\bپر جمعیت\b",
    r"\bکم جمعیت\b", r"\bکم تراکم\b", r"\bپر تراکم\b", r"\bکدام اند\b",
    r"\bاستان ها\b", r"\bشهرستان ها\b", r"\bخانوار ها\b", r"\bپهن آور\b",
]


def r_dec(val: float, places: int = 1) -> float:
    q = "1" if places == 0 else "0." + "0" * (places - 1) + "1"
    return float(Decimal(str(val)).quantize(Decimal(q), rounding=ROUND_HALF_UP))


def webp_dims(path: Path) -> tuple[int, int]:
    d = path.read_bytes()
    if d[:4] != b"RIFF" or d[8:12] != b"WEBP":
        raise ValueError(f"Not WebP: {path}")
    c = d[12:16]
    if c == b"VP8X":
        return 1 + int.from_bytes(d[24:27], "little"), 1 + int.from_bytes(d[27:30], "little")
    if c == b"VP8 ":
        return struct.unpack("<H", d[26:28])[0] & 0x3FFF, struct.unpack("<H", d[28:30])[0] & 0x3FFF
    if c == b"VP8L":
        b = int.from_bytes(d[21:25], "little")
        return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
    raise ValueError(f"Unknown WebP chunk {c!r}")


def check_fa(label: str, text: str, errs: list[str]) -> None:
    for ch, bad in ARABIC_BAD.items():
        if ch in text:
            errs.append(f"[SPELL] {label}: Arabic {bad}: {text!r}")
    if "  " in text:
        errs.append(f"[SPELL] {label}: double space: {text!r}")
    for pat in ZWNJ_BAD:
        if re.search(pat, text):
            errs.append(f"[ZWNJ] {label}: missing ZWNJ ({pat}): {text!r}")


def verify_db(articles: list[dict], errs: list[str]) -> None:
    by_id = {a["id"]: a for a in articles}
    load = lambda fn: json.loads((OUT_DIR / fn).read_text("utf-8"))["rows"]

    # RNK-002
    a2 = sorted([r for r in load("aging_index_county.json") if r.get("population_1395")], key=lambda r: int(r["population_1395"]))[:10]
    for it, exp in zip(by_id["RNK-002"]["items"], a2):
        if it["name"] != exp["name_fa"] or int(it["value"]) != int(exp["population_1395"]):
            errs.append(f"[DATA] RNK-002 mismatch: {it} vs {exp['name_fa']}={exp['population_1395']}")

    # RNK-003
    p3 = sorted(load("population_province.json"), key=lambda r: float(r["value"]), reverse=True)
    for it, exp in zip(by_id["RNK-003"]["top_items"], p3[:5]):
        if it["name"] != exp["name_fa"] or int(it["value"]) != int(round(float(exp["value"]))):
            errs.append(f"[DATA] RNK-003 top mismatch: {it} vs {exp['name_fa']}={exp['value']}")
    for it, exp in zip(by_id["RNK-003"]["bottom_items"], list(reversed(p3[-5:]))):
        if it["name"] != exp["name_fa"] or int(it["value"]) != int(round(float(exp["value"]))):
            errs.append(f"[DATA] RNK-003 bot mismatch: {it} vs {exp['name_fa']}={exp['value']}")

    # RNK-006
    a6 = sorted(load("area_km2_province.json"), key=lambda r: float(r["value"]), reverse=True)
    for it, exp in zip(by_id["RNK-006"]["top_items"], a6[:5]):
        if it["name"] != exp["name_fa"] or float(it["value"]) != float(exp["value"]):
            errs.append(f"[DATA] RNK-006 top mismatch: {it}")
    for it, exp in zip(by_id["RNK-006"]["bottom_items"], list(reversed(a6[-5:]))):
        if it["name"] != exp["name_fa"] or float(it["value"]) != float(exp["value"]):
            errs.append(f"[DATA] RNK-006 bot mismatch: {it}")

    # RNK-007
    g7 = sorted(load("population_growth_1390_1395_province.json"), key=lambda r: float(r["value"]), reverse=True)
    for it, exp in zip(by_id["RNK-007"]["top_items"], g7[:5]):
        if it["name"] != exp["name_fa"] or r_dec(it["value"], 2) != r_dec(exp["value"], 2):
            errs.append(f"[DATA] RNK-007 top mismatch: {it}")
    for it, exp in zip(by_id["RNK-007"]["bottom_items"], list(reversed(g7[-5:]))):
        if it["name"] != exp["name_fa"] or r_dec(it["value"], 2) != r_dec(exp["value"], 2):
            errs.append(f"[DATA] RNK-007 bot mismatch: {it}")

    # RNK-008
    h8 = sorted(load("household_size_1395_province.json"), key=lambda r: float(r["value"]), reverse=True)[:8]
    for it, exp in zip(by_id["RNK-008"]["items"], h8):
        if it["name"] != exp["name_fa"] or r_dec(it["value"], 2) != r_dec(exp["value"], 2):
            errs.append(f"[DATA] RNK-008 mismatch: {it}")

    # RNK-052
    pr = sorted(load("annual_precip_mm_province.json"), key=lambda r: float(r["value"]), reverse=True)
    for it, exp in zip(by_id["RNK-052"]["top_items"], pr[:5]):
        if it["name"] != exp["name_fa"] or r_dec(it["value"], 1) != r_dec(exp["value"], 1):
            errs.append(f"[DATA] RNK-052 top mismatch: {it}")
    for it, exp in zip(by_id["RNK-052"]["bottom_items"], list(reversed(pr[-5:]))):
        if it["name"] != exp["name_fa"] or r_dec(it["value"], 1) != r_dec(exp["value"], 1):
            errs.append(f"[DATA] RNK-052 bot mismatch: {it}")

    # RNK-053
    sl = sorted(load("annual_solar_kwh_m2_province.json"), key=lambda r: float(r["value"]), reverse=True)[:8]
    for it, exp in zip(by_id["RNK-053"]["items"], sl):
        if it["name"] != exp["name_fa"] or r_dec(it["value"], 2) != r_dec(exp["value"], 2):
            errs.append(f"[DATA] RNK-053 mismatch: {it}")

    # RNK-054
    hm = sorted(load("annual_humidity_pct_province.json"), key=lambda r: float(r["value"]), reverse=True)
    for it, exp in zip(by_id["RNK-054"]["top_items"], hm[:5]):
        if it["name"] != exp["name_fa"] or r_dec(it["value"], 1) != r_dec(exp["value"], 1):
            errs.append(f"[DATA] RNK-054 top mismatch: {it}")
    for it, exp in zip(by_id["RNK-054"]["bottom_items"], list(reversed(hm[-5:]))):
        if it["name"] != exp["name_fa"] or r_dec(it["value"], 1) != r_dec(exp["value"], 1):
            errs.append(f"[DATA] RNK-054 bot mismatch: {it}")

    # RNK-061
    el = sorted(load("elevation_m_county.json"), key=lambda r: float(r["value"]), reverse=True)[:10]
    for it, exp in zip(by_id["RNK-061"]["items"], el):
        if it["name"] != exp["name_fa"] or int(it["value"]) != int(round(float(exp["value"]))):
            errs.append(f"[DATA] RNK-061 mismatch: {it}")

    # RNK-071
    wh = sorted(load("world_honors_total_province.json"), key=lambda r: (-int(r["value"]), r["name_fa"]))[:10]
    for it, exp in zip(by_id["RNK-071"]["items"], wh):
        if it["name"] != exp["name_fa"] or int(it["value"]) != int(exp["value"]):
            errs.append(f"[DATA] RNK-071 mismatch: {it}")


def main() -> int:
    errs: list[str] = []
    manifest = json.loads(MANIFEST.read_text("utf-8"))
    data = json.loads(BATCH_DATA.read_text("utf-8"))
    print(f"=== Sarzamin Aryan Infographic QA ({manifest['batch']}) ===")
    print(f"Checking {manifest['count']} articles × 4 sizes = {manifest['count'] * 4} WebPs\n")

    layouts = set()
    sizes_kb = []
    for item in manifest["items"]:
        aid = item["id"]
        layouts.add(item["layout"])
        if item["contrast_text_card"] < 4.5 or item["contrast_muted_bg"] < 4.5:
            errs.append(f"[WCAG] {aid}: {item['contrast_text_card']}/{item['contrast_muted_bg']}")
        for sk, (ew, eh, mb) in SIZE_SPECS.items():
            fi = item["files"][sk]
            fp = ROOT / fi["path"]
            w, h = webp_dims(fp)
            sz = fp.stat().st_size
            sizes_kb.append(sz / 1024)
            if (w, h) != (ew, eh):
                errs.append(f"[DIM] {aid} {sk}: {w}x{h} != {ew}x{eh}")
            if sz > mb:
                errs.append(f"[SIZE] {aid} {sk}: {sz} > {mb}")
        print(f"  OK  {aid}  {item['layout']:18s}  WCAG={item['contrast_text_card']}/{item['contrast_muted_bg']}  logo={item['logo_variant']}  4/4 sizes")

    if len(layouts) != manifest["count"]:
        errs.append(f"[UNIQUE] {len(layouts)} unique layouts != {manifest['count']}")

    print("\nRunning Gate 1: Live irangeo DB Accuracy (all 10 datasets)...")
    verify_db(data["articles"], errs)
    print("Running Gate 2: Persian Spelling / ZWNJ / Script Hygiene...")
    for a in data["articles"]:
        for k in ("badge", "title", "subtitle", "source", "gap_note", "hero_label", "hero_note", "left_label", "right_label"):
            if a.get(k):
                check_fa(f"{a['id']}.{k}", str(a[k]), errs)
        for lk in ("items", "top_items", "bottom_items"):
            for it in a.get(lk, []):
                check_fa(f"{a['id']}.{lk}[{it['rank']}].name", it["name"], errs)
                if it.get("sub"):
                    check_fa(f"{a['id']}.{lk}[{it['rank']}].sub", it["sub"], errs)

    print()
    if errs:
        print(f"FAILED ({len(errs)} issues):")
        for e in errs:
            print("  FAIL:", e)
        return 1
    print(f"ALL CHECKS PASSED: {manifest['count']*4}/{manifest['count']*4} WebPs ({min(sizes_kb):.1f}–{max(sizes_kb):.1f} KB) | {len(layouts)} unique layouts | WCAG >= 4.5:1 | Gate 1 Data 100% | Gate 2 Persian/ZWNJ 100%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

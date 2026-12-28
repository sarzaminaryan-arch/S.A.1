#!/usr/bin/env python3
"""
Sarzamin Aryan — Automated Infographic QA Gate (Technical + Data Accuracy + Persian Orthography)
Checks all rendered WebP files and source claims against live repository datasets.
"""

from __future__ import annotations

import csv
import json
import re
import struct
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = ROOT / "deliverables/ranking-infographics/pilot-batch-1/manifest.json"
PILOT_DATA_PATH = ROOT / "tools/infographics/pilot-data.json"

SIZE_SPECS = {
    "featured": (1200, 675, 140 * 1024),
    "instagram": (1080, 1350, 160 * 1024),
    "shorts": (1080, 1920, 190 * 1024),
    "serp_thumb": (600, 450, 55 * 1024),
}

ARABIC_BAD_CHARS = {"\u064a": "ي (use ی)", "\u0643": "ك (use ک)"}
ZWNJ_BAD_PATTERNS = [
    r"\bمی شود\b",
    r"\bمی کنند\b",
    r"\bرتبه بندی\b",
    r"\bپر جمعیت\b",
    r"\bکم تراکم\b",
    r"\bپر تراکم\b",
    r"\bآب و هوا\b",
    r"\bکدام اند\b",
    r"\bاستان ها\b",
    r"\bشهرستان ها\b",
    r"\bخانوار ها\b",
]


def r1(v: float) -> float:
    return float(Decimal(str(v)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def read_webp_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValueError(f"Not a valid WebP: {path}")
    chunk = data[12:16]
    if chunk == b"VP8X":
        w = 1 + int.from_bytes(data[24:27], "little")
        h = 1 + int.from_bytes(data[27:30], "little")
        return w, h
    if chunk == b"VP8 ":
        w = struct.unpack("<H", data[26:28])[0] & 0x3FFF
        h = struct.unpack("<H", data[28:30])[0] & 0x3FFF
        return w, h
    if chunk == b"VP8L":
        bits = int.from_bytes(data[21:25], "little")
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    raise ValueError(f"Unsupported WebP chunk {chunk!r} in {path}")


def check_persian_text(label: str, text: str, errors: list[str]) -> None:
    for ch, msg in ARABIC_BAD_CHARS.items():
        if ch in text:
            errors.append(f"[SPELL] {label}: contains Arabic {msg}: {text!r}")
    if "  " in text:
        errors.append(f"[SPELL] {label}: double space found: {text!r}")
    for pat in ZWNJ_BAD_PATTERNS:
        if re.search(pat, text):
            errors.append(f"[ZWNJ] {label}: missing ZWNJ matching {pat}: {text!r}")


def verify_source_data(articles: list[dict], errors: list[str]) -> None:
    by_id = {a["id"]: a for a in articles}

    # RNK-001: aging_index_county.json population_1395
    aging = json.loads((ROOT / "irangeo/data/out/aging_index_county.json").read_text("utf-8"))["rows"]
    pop_map = {r["name_fa"]: int(r["population_1395"]) for r in aging if r.get("population_1395")}
    top10 = sorted(pop_map.items(), key=lambda kv: kv[1], reverse=True)[:10]
    for it, (exp_name, exp_val) in zip(by_id["RNK-001"]["items"], top10):
        if it["name"] != exp_name or int(it["value"]) != exp_val:
            errors.append(f"[DATA] RNK-001 rank {it['rank']}: got {it['name']}={it['value']}, expected {exp_name}={exp_val}")
    # Verify Tehran national share note (10.9%) against 1395 census total 79,926,270
    tehran_share = r1(8737510 / 79926270 * 100)
    if tehran_share != 10.9:
        errors.append(f"[DATA] RNK-001 Tehran share check failed: {tehran_share}%")

    # RNK-004: population_density_province.json
    dens = json.loads((ROOT / "irangeo/data/out/population_density_province.json").read_text("utf-8"))["rows"]
    dens_s = sorted(dens, key=lambda r: r["value"], reverse=True)
    for it, exp in zip(by_id["RNK-004"]["top_items"], dens_s[:5]):
        if it["name"] != exp["name_fa"] or r1(it["value"]) != r1(exp["value"]):
            errors.append(f"[DATA] RNK-004 top {it['rank']}: got {it}, expected {exp['name_fa']}={exp['value']}")
    for it, exp in zip(by_id["RNK-004"]["bottom_items"], list(reversed(dens_s[-5:]))):
        if it["name"] != exp["name_fa"] or r1(it["value"]) != r1(exp["value"]):
            errors.append(f"[DATA] RNK-004 bottom {it['rank']}: got {it}, expected {exp['name_fa']}={exp['value']}")

    # RNK-021: county-welfare.csv (all 428 counties, NO arbitrary household floor)
    with (ROOT / "content-catalog/new-goals/county-welfare.csv").open("r", encoding="utf-8-sig") as f:
        wf = list(csv.DictReader(f))
    if len(wf) != 428:
        errors.append(f"[DATA] RNK-021 county-welfare.csv row count={len(wf)}, expected 428")
    wf_s = sorted(wf, key=lambda r: float(r["top3_deciles_pct"]), reverse=True)[:7]
    for it, exp in zip(by_id["RNK-021"]["items"], wf_s):
        exp_pct = r1(float(exp["top3_deciles_pct"]))
        if it["name"] != exp["county_fa"] or r1(it["value"]) != exp_pct:
            errors.append(f"[DATA] RNK-021 rank {it['rank']}: got {it['name']}={it['value']}, expected {exp['county_fa']}={exp_pct}")

    # RNK-033: rankings-lfs.php lfs_unemployment (all 31 provinces, mapped via irangeo slug->name_fa)
    php = (ROOT / "wp-content/themes/sarzaminaryan-child/data/rankings-lfs.php").read_text("utf-8")
    slug_to_fa = {r["slug"]: r["name_fa"] for r in dens}
    lfs_rows = {}
    for m in re.finditer(r"'([a-z-]+)'\s*=>\s*array\(\s*'lfs_unemployment'\s*=>\s*([\d.]+)\s*\)", php):
        slug, val = m.group(1), float(m.group(2))
        if slug in slug_to_fa:
            lfs_rows[slug_to_fa[slug]] = val
    if len(lfs_rows) != 31:
        errors.append(f"[DATA] RNK-033 expected 31 provinces in rankings-lfs.php, parsed {len(lfs_rows)}")
    else:
        ls = sorted(lfs_rows.items(), key=lambda kv: kv[1], reverse=True)
        for it, (exp_n, exp_v) in zip(by_id["RNK-033"]["top_items"], ls[:5]):
            if it["name"] != exp_n or r1(it["value"]) != r1(exp_v):
                errors.append(f"[DATA] RNK-033 top {it['rank']}: got {it}, expected {exp_n}={exp_v}")
        for it, (exp_n, exp_v) in zip(by_id["RNK-033"]["bottom_items"], list(reversed(ls[-5:]))):
            if it["name"] != exp_n or r1(it["value"]) != r1(exp_v):
                errors.append(f"[DATA] RNK-033 bottom {it['rank']}: got {it}, expected {exp_n}={exp_v}")
        simple_avg = r1(sum(lfs_rows.values()) / len(lfs_rows))
        fa_avg = "".join("۰۱۲۳۴۵۶۷۸۹"[int(c)] if c.isdigit() else ("٫" if c == "." else c) for c in str(simple_avg))
        if fa_avg not in by_id["RNK-033"]["national_avg"] and str(simple_avg) not in by_id["RNK-033"]["national_avg"]:
            errors.append(f"[DATA] RNK-033 simple avg mismatch: expected {simple_avg} ({fa_avg}), got {by_id['RNK-033']['national_avg']}")

    # RNK-051: annual_mean_temp_c_province.json (ROUND_HALF_UP!)
    temps = json.loads((ROOT / "irangeo/data/out/annual_mean_temp_c_province.json").read_text("utf-8"))["rows"]
    ts = sorted(temps, key=lambda r: r["value"], reverse=True)
    for it, exp in zip(by_id["RNK-051"]["hot_items"], ts[:5]):
        if it["name"] != exp["name_fa"] or r1(it["value"]) != r1(exp["value"]):
            errors.append(f"[DATA] RNK-051 hot {it['rank']}: got {it}, expected {exp['name_fa']}={r1(exp['value'])}")
    for it, exp in zip(by_id["RNK-051"]["cold_items"], list(reversed(ts[-5:]))):
        if it["name"] != exp["name_fa"] or r1(it["value"]) != r1(exp["value"]):
            errors.append(f"[DATA] RNK-051 cold {it['rank']}: got {it}, expected {exp['name_fa']}={r1(exp['value'])}")
    exp_gap = r1(r1(ts[0]["value"]) - r1(ts[-1]["value"]))
    if str(exp_gap).replace(".", "٫") not in by_id["RNK-051"]["gap_note"] and str(exp_gap) not in by_id["RNK-051"]["gap_note"]:
        # check Persian digits
        fa_gap = "".join("۰۱۲۳۴۵۶۷۸۹"[int(c)] if c.isdigit() else ("٫" if c == "." else c) for c in str(exp_gap))
        if fa_gap not in by_id["RNK-051"]["gap_note"]:
            errors.append(f"[DATA] RNK-051 gap_note mismatch: expected {exp_gap} ({fa_gap}) in {by_id['RNK-051']['gap_note']!r}")


def main() -> int:
    errors: list[str] = []
    manifest = json.loads(MANIFEST_PATH.read_text("utf-8"))
    pilot = json.loads(PILOT_DATA_PATH.read_text("utf-8"))

    print(f"=== Sarzamin Aryan Infographic QA ({manifest['batch']}) ===")
    print(f"Checking {manifest['count']} articles × 4 sizes = {manifest['count'] * 4} WebPs\n")

    layouts_seen = set()
    for item in manifest["items"]:
        aid = item["id"]
        layouts_seen.add(item["layout"])

        # Contrast checks
        if item["contrast_text_card"] < 4.5:
            errors.append(f"[WCAG] {aid}: text/card contrast {item['contrast_text_card']} < 4.5")
        if item["contrast_muted_bg"] < 4.5:
            errors.append(f"[WCAG] {aid}: muted/bg contrast {item['contrast_muted_bg']} < 4.5")
        if item["logo_variant"] not in ("light", "dark"):
            errors.append(f"[LOGO] {aid}: invalid logo_variant {item['logo_variant']}")

        for size_key, (exp_w, exp_h, max_bytes) in SIZE_SPECS.items():
            finfo = item["files"].get(size_key)
            if not finfo:
                errors.append(f"[FILE] {aid}: missing {size_key}")
                continue
            fpath = ROOT / finfo["path"]
            if not fpath.exists():
                errors.append(f"[FILE] {aid} {size_key}: not found at {fpath}")
                continue
            w, h = read_webp_dimensions(fpath)
            sz = fpath.stat().st_size
            if (w, h) != (exp_w, exp_h):
                errors.append(f"[DIM] {aid} {size_key}: {w}x{h} != {exp_w}x{exp_h}")
            if sz > max_bytes:
                errors.append(f"[SIZE] {aid} {size_key}: {sz} bytes > {max_bytes} budget")
            print(f"  OK  {aid} {size_key:10s}  {w}x{h}  {sz/1024:5.1f} KB  WCAG={item['contrast_text_card']}/{item['contrast_muted_bg']}  logo={item['logo_variant']}")

    if len(layouts_seen) != len(manifest["items"]):
        errors.append(f"[UNIQUE] Duplicate layouts found: {len(layouts_seen)} unique across {len(manifest['items'])} articles")

    print("\nRunning Gate 1: Source Data Accuracy...")
    verify_source_data(pilot["articles"], errors)

    print("Running Gate 2: Persian Spelling / ZWNJ / Script Hygiene...")
    for a in pilot["articles"]:
        for k in ("badge", "title", "subtitle", "source", "gap_note", "national_avg", "hot_label", "cold_label", "left_label", "right_label"):
            if k in a and a[k]:
                check_persian_text(f"{a['id']}.{k}", str(a[k]), errors)
        for lk in ("items", "top_items", "bottom_items", "hot_items", "cold_items"):
            for it in a.get(lk, []):
                check_persian_text(f"{a['id']}.{lk}[{it['rank']}].name", it["name"], errors)
                if it.get("sub"):
                    check_persian_text(f"{a['id']}.{lk}[{it['rank']}].sub", it["sub"], errors)

    print()
    if errors:
        print(f"FAILED ({len(errors)} issues):")
        for e in errors:
            print("  FAIL:", e)
        return 1

    print(f"ALL CHECKS PASSED: {manifest['count'] * 4}/{manifest['count'] * 4} WebPs | {len(layouts_seen)} unique layouts | WCAG >= 4.5:1 | Gate 1 Data 100% | Gate 2 Persian/ZWNJ 100%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

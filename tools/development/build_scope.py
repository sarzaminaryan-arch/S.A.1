#!/usr/bin/env python3
"""Build a province scope file (counties, boundary guard, step-1 matrix) from the theme registry.

Why this exists: an extraction agent must never decide the province boundary itself. The
registry in `wp-content/themes/sarzaminaryan-child/data/` is the single in-repo source for
province/county slugs. This tool turns it into a machine-readable scope file plus a human
summary, so every run for a province starts from the same closed list.

It does NOT fetch, infer or invent any statistic. Population/area values come from
`province-profiles.json` and keep their year (1395). County population is not in the repo and
is therefore absent — the extractor must source it.

Usage:
    python3 tools/development/build_scope.py --province tehran --out docs/development/tehran

Outputs:
    <out>/scope-<province>.json
    <out>/scope-<province>.md
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
THEME_DATA = ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "data"

# Nine domains from the owner's third input (step 1). Keys are stable; labels are display-only.
DOMAINS = [
    ("health", "درمان و بیمارستان"),
    ("culture", "فرهنگ، هنر و سینما"),
    ("welfare_green", "رفاه، پارک و فضای سبز"),
    ("urban_roads", "معابر و آسفالت شهری"),
    ("gas", "گازرسانی شهری و روستایی"),
    ("road_network", "جاده، بزرگراه و راه‌های ارتباطی"),
    ("public_transport", "حمل‌ونقل عمومی، مترو و تاکسی"),
    ("water_power", "آب، برق و انرژی"),
    ("digital", "فناوری، ارتباطات و زیرساخت دیجیتال"),
]

# Provinces with a known boundary trap: counties that older or aggregated sources still
# attach to them. Kept explicit so the guard never invents an exclusion.
BOUNDARY_TRAPS = {"tehran": ["karaj"]}

# Proposal-only scope priority. Not a ranking, not a population claim; it decides how much
# project-extraction effort each county gets in step 3.
SCOPE_TIERS = {
    "tehran-city": (1, "capital", "کلان‌شهر پایتخت؛ دامنهٔ کامل در همهٔ گام‌ها"),
    "shahriar": (2, "urban", "شهرستان شهری/پیرامونی"),
    "eslamshahr": (2, "urban", "شهرستان شهری/پیرامونی"),
    "baharestan": (2, "urban", "شهرستان شهری/پیرامونی"),
    "qods": (2, "urban", "شهرستان شهری/پیرامونی"),
    "malard": (2, "urban", "شهرستان شهری/پیرامونی"),
    "robat-karim": (2, "urban", "شهرستان شهری/پیرامونی"),
    "varamin": (2, "urban", "شهرستان شهری/پیرامونی"),
    "pakdasht": (2, "urban", "شهرستان شهری/پیرامونی"),
    "pardis": (2, "urban", "شهرستان شهری/پیرامونی"),
    "qarchak": (2, "urban", "شهرستان شهری/پیرامونی"),
    "pishva": (2, "urban", "شهرستان شهری/پیرامونی"),
    "rey": (2, "urban", "همسایهٔ کلان‌شهر؛ دامنهٔ شهری"),
    "shemiranat": (3, "mountain", "شهرستان کوهستانی/ییلاقی"),
    "damavand": (3, "mountain", "شهرستان کوهستانی/ییلاقی"),
    "firuzkuh": (3, "mountain", "شهرستان کم‌تراکم کوهستانی"),
}

# Provincial-capital counties whose registry slug differs from the live permalink.
SLUG_ALIASES = {
    "tehran-city": {"live_slug": "tehran", "aliases": ["tehran", "tehran-city"]},
    "bushehr-county": {"live_slug": "bushehr", "aliases": ["bushehr", "bushehr-county"]},
}

COUNTY_RE = re.compile(
    r"array\(\s*'slug'\s*=>\s*'(?P<slug>[^']+)',\s*"
    r"'name'\s*=>\s*'(?P<name>[^']+)',\s*"
    r"'province'\s*=>\s*'(?P<province>[^']+)'"
)
PROVINCE_RE = re.compile(
    r"array\(\s*'slug'\s*=>\s*'(?P<slug>[^']+)',\s*"
    r"'name'\s*=>\s*'(?P<name>[^']+)',\s*"
    r"'en'\s*=>\s*'(?P<en>[^']+)',\s*"
    r"'center'\s*=>\s*'(?P<center>[^']*)'"
)
REGION_RE = re.compile(
    r"'(?P<slug>[a-z-]+)'\s*=>\s*array\(\s*'name'\s*=>\s*'(?P<name>[^']+)',\s*"
    r"'capital'\s*=>\s*'(?P<capital>[^']*)',\s*"
    r"'population'\s*=>\s*(?P<population>\d+),\s*"
    r"'area'\s*=>\s*(?P<area>[\d.]+),\s*"
    r"'climate'\s*=>\s*'(?P<climate>[^']*)',\s*"
    r"'neighbors'\s*=>\s*'(?P<neighbors>[^']*)'"
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_counties() -> list[dict[str, str]]:
    return [m.groupdict() for m in COUNTY_RE.finditer(read(THEME_DATA / "counties.php"))]


def load_provinces() -> dict[str, dict[str, str]]:
    return {m.group("slug"): m.groupdict() for m in PROVINCE_RE.finditer(read(THEME_DATA / "provinces.php"))}


def load_region_fact(slug: str) -> dict[str, str]:
    for m in REGION_RE.finditer(read(THEME_DATA / "region-facts.php")):
        if m.group("slug") == slug:
            return m.groupdict()
    return {}


def load_province_profile(slug: str) -> dict:
    data = json.loads(read(THEME_DATA / "province-profiles.json"))
    return (data.get("provinces") or {}).get(slug, {}) or {}


def build(province: str) -> dict:
    provinces = load_provinces()
    if province not in provinces:
        raise SystemExit(f"unknown province slug: {province}")
    counties_all = load_counties()
    counties = [c for c in counties_all if c["province"] == province]
    if not counties:
        raise SystemExit(f"no counties registered for province: {province}")

    profile = load_province_profile(province)
    stats = profile.get("stats") or {}
    region = load_region_fact(province)

    rows = []
    for c in counties:
        tier, role, why = SCOPE_TIERS.get(c["slug"], (0, "unassigned", "اولویت گام ۳ تعریف نشده"))
        alias = SLUG_ALIASES.get(c["slug"], {})
        live_slug = alias.get("live_slug", c["slug"])
        rows.append(
            {
                "name": c["name"],
                "slug": c["slug"],
                "live_slug": live_slug,
                "aliases": alias.get("aliases", [c["slug"]]),
                "live_path": f"/city/{live_slug}/",
                "role": role,
                "scope_tier": tier,
                "scope_note": why,
            }
        )
    rows.sort(key=lambda r: (r["scope_tier"], r["name"]))

    # Boundary guard: explicit traps + neighbour provinces (counts only, never merged).
    by_slug = {c["slug"]: c for c in counties_all}
    excluded = []
    for trap_slug in BOUNDARY_TRAPS.get(province, []):
        trap = by_slug.get(trap_slug)
        if trap and trap["province"] != province:
            excluded.append(
                {
                    "slug": trap["slug"],
                    "name": trap["name"],
                    "province": trap["province"],
                    "reason": (
                        f"{trap['name']} در رجیستری مخزن زیر استان {provinces[trap['province']]['name']} است، "
                        f"نه {provinces[province]['name']}؛ هر ردیف با این slug رد می‌شود."
                    ),
                }
            )

    province_names = {p["name"]: p["slug"] for p in provinces.values()}
    neighbour_slugs = []
    for name in [n.strip() for n in str(region.get("neighbors", "")).split("،") if n.strip()]:
        slug = province_names.get(name)
        if slug:
            neighbour_slugs.append(slug)
    neighbour_rows = []
    for slug in neighbour_slugs:
        neighbour_rows.append(
            {
                "slug": slug,
                "name": provinces[slug]["name"],
                "counties_count": sum(1 for c in counties_all if c["province"] == slug),
            }
        )

    tier_counts = {}
    for r in rows:
        tier_counts[str(r["scope_tier"])] = tier_counts.get(str(r["scope_tier"]), 0) + 1

    requested_cells = len(DOMAINS) * (1 + len(rows))

    return {
        "schema": "sa-province-scope/1.0",
        "generated": date.today().isoformat(),
        "generator": "tools/development/build_scope.py",
        "province": {
            "slug": province,
            "name": provinces[province]["name"],
            "en": provinces[province]["en"],
            "center": provinces[province]["center"],
            "area_km2": float(region["area"]) if region.get("area") else None,
            "climate": region.get("climate"),
            "population_1395": stats.get("population"),
            "population_estimate": stats.get("population_estimate"),
            "population_year": profile.get("population_year", 1395),
            "counties_count": len(rows),
            "districts": stats.get("district_count"),
            "rural_districts": stats.get("rural_district_count"),
            "cities": stats.get("city_count"),
            "settlements": stats.get("settlement_count"),
            "map_year": profile.get("map_year"),
            "neighbors": profile.get("neighbor_groups", []),
        },
        "counties": rows,
        "scope_policy": {
            "closed_list": True,
            "rule": "هیچ شهرستانی بیرون از این فهرست در دامنهٔ اجرا نیست؛ افزودن شهرستان فقط با به‌روزرسانی رجیستری.",
            "tiers": {
                "0": "اولویت تعریف‌نشده؛ پیش از گام ۳ در فایل پروژه تعیین شود",
                "1": "پایتخت؛ همهٔ گام‌ها با جزئیات کامل",
                "2": "شهرستان شهری/پیرامونی؛ گام ۳ با ۸–۱۲ پروژه",
                "3": "کوهستانی/کم‌تراکم؛ گام ۳ با ۳–۵ پروژه و تمرکز بر دسترسی و ایمنی",
            },
            "tier_counts": tier_counts,
        },
        "domains": [{"key": k, "label": v} for k, v in DOMAINS],
        "step1_matrix": {
            "jurisdictions": 1 + len(rows),
            "domains": len(DOMAINS),
            "requested_cells": requested_cells,
            "note": "یک ستون استان + یک ستون برای هر شهرستان؛ سلول بی‌داده در coverage شمرده می‌شود، پر نمی‌شود.",
        },
        "boundary_guard": {
            "excluded": excluded,
            "neighbours": neighbour_rows,
            "rules": [
                f"فیلتر همیشگی: province = {province} (نه نام فارسی، نه مرز تاریخی).",
                "هر slug شهرستان باید در counties همین فایل باشد؛ در غیر این صورت خطای سخت.",
                "دادهٔ تاریخی پیش از تغییر مرز فقط با برچسب سال و توضیح مرز قابل استفاده است.",
                "شهرستان‌های استان‌های همسایه در هیچ ستونی جمع نمی‌شوند.",
            ],
        },
        "sources_in_repo": [
            "wp-content/themes/sarzaminaryan-child/data/counties.php",
            "wp-content/themes/sarzaminaryan-child/data/provinces.php",
            "wp-content/themes/sarzaminaryan-child/data/province-profiles.json",
        ],
        "not_in_repo": [
            "جمعیت و مساحت هر شهرستان (فقط جمعیت و مساحت استان موجود است)",
            "هر شاخص امکانات یا پروژه — باید از منبع رسمی استخراج و ثبت شود",
        ],
    }


def fmt_num(value) -> str:
    """Format an int/float with thousands separators; never crash on None."""
    if value is None:
        return "—"
    if isinstance(value, float) and value.is_integer():
        return f"{int(value):,}"
    if isinstance(value, (int, float)):
        return f"{value:,}"
    return str(value)


def to_markdown(data: dict) -> str:
    p = data["province"]
    lines = [
        f"# دامنهٔ اجرای استان {p['name']} (مرز اداری فعلی)",
        "",
        f"> ساخته‌شده با `{data['generator']}` در {data['generated']}.",
        "> این فایل **دامنهٔ بسته** است؛ هیچ شهرستانی بیرون از آن در اجرا نیست.",
        "",
        "## مشخصات استان",
        "",
        "| مورد | مقدار | سال/یادداشت |",
        "|---|---|---|",
        f"| نامک استان | `{p['slug']}` | کلید ماشین |",
        f"| مرکز | {p['center']} | رجیستری `provinces.php` |",
        f"| مساحت | {fmt_num(p['area_km2'])} کیلومتر مربع | `region-facts.php` |",
        f"| جمعیت | {fmt_num(p['population_1395'])} | سرشماری {p['population_year']} |",
        f"| برآورد جمعیت | {fmt_num(p['population_estimate'])} | همان پروفایل |",
        f"| شهرستان | {p['counties_count']} | رجیستری `counties.php` |",
        f"| بخش / دهستان / شهر / آبادی | {p['districts']} / {p['rural_districts']} / {p['cities']} / {p['settlements']} | نقشهٔ {p['map_year']} |",
        "",
        "## شهرستان‌های دامنه (۱۶ مورد)",
        "",
        "| # | شهرستان | slug رجیستری | مسیر زنده | نقش | اولویت |",
        "|---|---|---|---|---|---|",
    ]
    for i, c in enumerate(data["counties"], 1):
        lines.append(
            f"| {i} | {c['name']} | `{c['slug']}` | `{c['live_path']}` | {c['role']} | {c['scope_tier']} |"
        )
    lines += [
        "",
        "> اولویت، **رتبه‌بندی جمعیت نیست**؛ فقط میزان تلاش گام ۳ را تعیین می‌کند.",
        "",
        "## نگهبان مرز",
        "",
    ]
    for rule in data["boundary_guard"]["rules"]:
        lines.append(f"- {rule}")
    for ex in data["boundary_guard"]["excluded"]:
        lines.append(f"- **خارج از دامنه:** {ex['name']} (`{ex['slug']}`) — {ex['reason']}")
    neighbours = data["boundary_guard"].get("neighbours") or []
    if neighbours:
        lines += ["", "**استان‌های همسایه (هیچ‌کدام در دامنه نیستند):**", ""]
        for n in neighbours:
            lines.append(f"- {n['name']} (`{n['slug']}`) — {n['counties_count']} شهرستان")
    lines += [
        "",
        "## ماتریس گام ۱",
        "",
        f"- دامنه‌ها: {data['step1_matrix']['domains']}",
        f"- ستون‌ها: {data['step1_matrix']['jurisdictions']} (استان + {len(data['counties'])} شهرستان)",
        f"- سلول‌های درخواستی: **{data['step1_matrix']['requested_cells']}**",
        "",
        "## آنچه در مخزن نیست",
        "",
    ]
    for item in data["not_in_repo"]:
        lines.append(f"- {item}")
    lines.append("")
    return "\n".join(lines)


def pretty_path(path: Path) -> str:
    """Relative to the repo when possible, absolute otherwise (e.g. --out /tmp)."""
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path.resolve())


def run_skeleton(scope: dict) -> dict:
    """Empty run envelope: proves the pipeline accepts a clean, data-free start."""
    requested = scope["step1_matrix"]["requested_cells"]
    return {
        "schema": "sa-development-run/1.0-draft",
        "run_id": f"{scope['generated']}-{scope['province']['slug']}-00-dryrun",
        "province": scope["province"]["slug"],
        "as_of": scope["generated"],
        "run_status": "not_run",
        "scope": {
            "counties": [c["slug"] for c in scope["counties"]],
            "domains": [d["key"] for d in scope["domains"]],
        },
        "steps": {
            "1": {"status": "not_run", "items": [], "coverage": {"requested": requested, "filled": 0, "not_published": 0}},
            "2": {"status": "not_run", "items": []},
            "3": {"status": "not_run", "items": []},
            "4": {"status": "not_run", "items": []},
        },
        "sources": [],
        "conflicts": [],
        "_meta": {
            "is_dry_run": True,
            "note": "پاکت خالی برای آزمون ساختاری؛ هیچ داده‌ای در آن نیست.",
            "scope_file": f"scope-{scope['province']['slug']}.json",
            "generated_by": "tools/development/build_scope.py --run-skeleton",
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--province", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--run-skeleton", action="store_true", help="also write an empty run file for the validator")
    args = ap.parse_args()

    data = build(args.province)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    json_path = out / f"scope-{args.province}.json"
    md_path = out / f"scope-{args.province}.md"
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(to_markdown(data), encoding="utf-8")
    print(f"wrote {pretty_path(json_path)}")
    print(f"wrote {pretty_path(md_path)}")
    if args.run_skeleton:
        run_path = out / f"dry-run-{args.province}.json"
        run_path.write_text(json.dumps(run_skeleton(data), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {pretty_path(run_path)}")
    print(f"counties={len(data['counties'])} cells={data['step1_matrix']['requested_cells']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

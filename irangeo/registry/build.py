"""Deterministic builder for ``irangeo/registry/{masters,aliases}.json``.

Reads strictly from committed repository sources:
- ``wp-content/themes/sarzaminaryan-child/data/provinces.php`` (31 provinces)
- ``wp-content/themes/sarzaminaryan-child/data/counties.php`` (483 counties)
- ``wp-content/themes/sarzaminaryan-child/data/rankings.php`` (SCI codes, 1395 pop, aliases)
- ``wp-content/themes/sarzaminaryan-child/data/region-facts.php`` (area_km2, lat/lng)
- ``wp-content/themes/sarzaminaryan-child/data/province-profiles.json`` (SCI 1402 counts)
- ``tools/rankings/build_rankings.py`` (PROVINCE_CODES, CENSUS_NAME_FIXES, SITE_ALIASES,
  CENSUS_NOTES, SPLIT_COVERS)

Run ``python3 -m irangeo.registry.build`` to regenerate, or pass ``--check`` in
CI to verify there is no drift against committed JSON files.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path
from typing import Any

from ..normalize import canonical_slug, normalize_text
from . import (
    CENSUS_1395_COUNTY_COUNT,
    COUNTY_COUNT,
    DEFAULT_ALIASES_PATH,
    DEFAULT_MASTERS_PATH,
    NATIONAL_POPULATION_1395,
    PROVINCE_COUNT,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
THEME_DATA = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "data"
BUILD_RANKINGS_PATH = REPO_ROOT / "tools" / "rankings" / "build_rankings.py"

# Curated exact-match pairs connecting counties.php slugs to alternate entries
# in data/region-facts.php whose names differ after orthographic normalization.
# (pol-e-dokhtar is absent from region-facts.php, so its lat/lng stays null.)
REGION_FACTS_NAME_OVERRIDES: dict[tuple[str, str], tuple[str, str]] = {
    ("isfahan", "shahin-shahr-meymeh"): ("shahin-shahr-and-meymeh", "شاهین شهر و میمه"),
    ("razavi-khorasan", "binalud"): ("torghabeh-shandiz", "طرقبه شاندیز"),
    ("khuzestan", "bagh-e-malek"): ("baghmalek", "باغ ملک"),
    ("khuzestan", "mahshahr"): ("bandar-e-mahshahr", "بندر ماهشهر"),
    ("fars", "chenar-shahijan"): ("kooh-chenar", "کوه‌چنار"),
}

# Verified exact-match province aliases (common official/statistical spellings).
PROVINCE_EXTRA_ALIASES: list[tuple[str, str, str, str]] = [
    ("Tehran Province", "tehran", "en_official", "English full province name"),
    ("Isfahan Province", "isfahan", "en_official", "English full province name"),
    ("Esfahan", "isfahan", "en_variant", "Common ASCII transliteration"),
    ("Khorasan Razavi", "razavi-khorasan", "en_variant", "Reversed English order"),
    ("khorasan-razavi", "razavi-khorasan", "slug_variant", "Alternate slug order"),
    ("Khorasan-e Razavi", "razavi-khorasan", "en_variant", "Ezafe English spelling"),
    ("Khorasan Jonubi", "south-khorasan", "en_variant", "Transliterated Persian"),
    ("Khorasan Shomali", "north-khorasan", "en_variant", "Transliterated Persian"),
    ("Hamedan", "hamadan", "en_variant", "Alternate transliteration matching county"),
    ("hamedan", "hamadan", "slug_variant", "Alternate slug matching county"),
    ("Chaharmahal & Bakhtiari", "chaharmahal-bakhtiari", "en_variant", "Ampersand form"),
    ("چهارمحال وبختیاری", "chaharmahal-bakhtiari", "fa_spacing", "Missing space after و"),
    ("Kohgiluyeh & Boyer-Ahmad", "kohgiluyeh-boyer-ahmad", "en_variant", "Ampersand form"),
    ("کهکیلویه و بویراحمد", "kohgiluyeh-boyer-ahmad", "fa_spelling", "Common ک/گ spelling"),
    ("Sistan & Baluchestan", "sistan-baluchestan", "en_variant", "Ampersand form"),
    ("Sistan and Baluchistan", "sistan-baluchestan", "en_variant", "Alternate vowel"),
    ("Azerbaijan Sharghi", "east-azerbaijan", "en_variant", "Transliterated Persian"),
    ("Azerbaijan Gharbi", "west-azerbaijan", "en_variant", "Transliterated Persian"),
    ("East Azarbaijan", "east-azerbaijan", "en_variant", "Alternate vowel"),
    ("West Azarbaijan", "west-azerbaijan", "en_variant", "Alternate vowel"),
    ("Kordestan", "kurdistan", "en_variant", "Transliterated Persian"),
    ("Lorestān", "lorestan", "en_variant", "Diacritic transliteration"),
    ("Kermānshāh", "kermanshah", "en_variant", "Diacritic transliteration"),
    ("Guilan", "gilan", "en_variant", "French/postal transliteration"),
    ("Khouzestan", "khuzestan", "en_variant", "French/postal transliteration"),
    ("Boushehr", "bushehr", "en_variant", "French/postal transliteration"),
    ("Qom Province", "qom", "en_official", "English full province name"),
    ("Markazi Province", "markazi", "en_official", "English full province name"),
    ("Alborz Province", "alborz", "en_official", "English full province name"),
]

# Extra verified county aliases not already in rankings.php SITE_ALIASES.
COUNTY_EXTRA_ALIASES: list[tuple[str, str, str, str, str]] = [
    ("hamadan", "hamadan", "hamedan", "slug_variant", "Province transliteration applied to county"),
    ("isfahan", "esfahan", "isfahan-city", "en_variant", "Alternate vowel transliteration"),
    ("isfahan", "isfahan", "isfahan-city", "slug_suffix", "Bare live-style slug -> registry slug"),
    ("tehran", "Tehran", "tehran-city", "en_official", "English county name"),
    ("tehran", "Tehran County", "tehran-city", "en_official", "English county label"),
    ("fars", "Shiraz", "shiraz", "en_official", "English county name"),
    ("razavi-khorasan", "Mashhad", "mashhad", "en_official", "English county name"),
    ("east-azerbaijan", "Tabriz", "tabriz", "en_official", "English county name"),
    ("khuzestan", "Ahvaz", "ahvaz-city", "en_official", "English county name"),
    ("khuzestan", "Ahwaz", "ahvaz-city", "en_variant", "Alternate transliteration"),
    ("alborz", "Karaj", "karaj", "en_official", "English county name"),
    ("qom", "Qom", "qom-city", "en_official", "English county name"),
    ("kermanshah", "Kermanshah", "kermanshah", "en_official", "English county name"),
    ("west-azerbaijan", "Orumiyeh", "urmia", "en_variant", "SCI English transliteration"),
    ("yazd", "Yazd", "yazd", "en_official", "English county name"),
    ("kerman", "Kerman", "kerman", "en_official", "English county name"),
    ("gilan", "Rasht", "rasht", "en_official", "English county name"),
    ("sistan-baluchestan", "Zahedan", "zahedan", "en_official", "English county name"),
    ("hormozgan", "Bandar Abbas", "bandar-e-abbas", "en_official", "English county name"),
    ("hormozgan", "بندر عباس", "bandar-e-abbas", "fa_spacing", "Spaced Persian spelling"),
    ("gilan", "بندر انزلی", "bandar-e-anzali", "fa_spacing", "Spaced Persian spelling"),
    ("khuzestan", "بندر ماهشهر", "mahshahr", "fa_spacing", "Spaced Persian spelling"),
    ("hormozgan", "بندر لنگه", "bandar-lengeh", "fa_spacing", "Spaced Persian spelling"),
    ("golestan", "بندر گز", "bandar-e-gaz", "fa_spacing", "Spaced Persian spelling"),
    ("fars", "کوه‌چنار", "chenar-shahijan", "region_facts_name", "Official 1398 county name"),
    ("razavi-khorasan", "طرقبه شاندیز", "binalud", "region_facts_name", "Renamed Binalud county"),
    ("khuzestan", "باغ ملک", "bagh-e-malek", "region_facts_name", "Spaced Persian spelling"),
    ("mazandaran", "قائم شهر", "qaemshahr", "fa_spacing", "Spaced Persian spelling"),
]


def _load_build_rankings_constants() -> dict[str, Any]:
    """Read pure literal constants from ``build_rankings.py`` via AST (no xlrd needed)."""
    wanted = {
        "PROVINCE_CODES",
        "CENSUS_NAME_FIXES",
        "SITE_ALIASES",
        "CENSUS_NOTES",
        "SPLIT_COVERS",
    }
    tree = ast.parse(BUILD_RANKINGS_PATH.read_text(encoding="utf-8"), str(BUILD_RANKINGS_PATH))
    found: dict[str, Any] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name) and target.id in wanted:
                found[target.id] = ast.literal_eval(node.value)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            if node.target.id in wanted and node.value is not None:
                found[node.target.id] = ast.literal_eval(node.value)
    missing = sorted(wanted - found.keys())
    if missing:
        raise RuntimeError(f"Missing constants in {BUILD_RANKINGS_PATH}: {', '.join(missing)}")
    return found


def _parse_provinces_php(path: Path) -> list[dict[str, str]]:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"'slug'\s*=>\s*'([^']+)'[^)]*'name'\s*=>\s*'([^']+)'"
        r"[^)]*'en'\s*=>\s*'([^']+)'[^)]*'center'\s*=>\s*'([^']+)'"
    )
    rows = [
        {"slug": m.group(1), "name": m.group(2), "en": m.group(3), "center": m.group(4)}
        for m in pattern.finditer(text)
    ]
    if len(rows) != PROVINCE_COUNT:
        raise ValueError(f"Expected {PROVINCE_COUNT} provinces in {path}, found {len(rows)}")
    return rows


def _parse_counties_php(path: Path) -> list[dict[str, str]]:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"'slug'\s*=>\s*'([^']+)'\s*,\s*'name'\s*=>\s*'([^']+)'"
        r"\s*,\s*'province'\s*=>\s*'([^']+)'\s*,\s*'status'\s*=>\s*'([^']+)'"
    )
    rows = [
        {
            "slug": m.group(1),
            "name": m.group(2),
            "province": m.group(3),
            "status": m.group(4),
        }
        for m in pattern.finditer(text)
    ]
    if len(rows) != COUNTY_COUNT:
        raise ValueError(f"Expected {COUNTY_COUNT} counties in {path}, found {len(rows)}")
    return rows


def _parse_rankings_php(
    path: Path,
) -> tuple[dict[str, tuple[str, int]], dict[str, tuple[str, int]], set[str]]:
    """Return (provinces, counties, missing_slugs) mapped to (sci_code, population_1395)."""
    provinces: dict[str, tuple[str, int]] = {}
    counties: dict[str, tuple[str, int]] = {}
    missing: set[str] = set()
    section: str | None = None

    row_re = re.compile(
        r"^\t\t'([a-z0-9-]+)'\s*=>\s*array\(.*?'code'\s*=>\s*'(\d+)'.*?'population'\s*=>\s*(\d+)"
    )
    miss_re = re.compile(r"'slug'\s*=>\s*'([a-z0-9-]+)'")

    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("\t'provinces'"):
            section = "provinces"
            continue
        if line.startswith("\t'counties'"):
            section = "counties"
            continue
        if line.startswith("\t'missing'"):
            section = "missing"
            continue
        if line.startswith("\t),"):
            section = None
            continue

        if section in ("provinces", "counties"):
            match = row_re.match(line)
            if match:
                target = provinces if section == "provinces" else counties
                target[match.group(1)] = (match.group(2), int(match.group(3)))
        elif section == "missing":
            match = miss_re.search(line)
            if match:
                missing.add(match.group(1))

    if len(provinces) != PROVINCE_COUNT:
        raise ValueError(f"Expected {PROVINCE_COUNT} ranked provinces, found {len(provinces)}")
    if len(counties) != CENSUS_1395_COUNTY_COUNT:
        raise ValueError(
            f"Expected {CENSUS_1395_COUNTY_COUNT} ranked counties, found {len(counties)}"
        )
    return provinces, counties, missing


def _parse_region_facts(
    path: Path,
) -> tuple[
    dict[str, dict[str, float]],
    dict[tuple[str, str], tuple[str, str, float, float]],
    dict[tuple[str, str], tuple[str, str, float, float]],
]:
    text = path.read_text(encoding="utf-8")
    prov_block, county_block = text.split("'counties' => array(", 1)

    prov_facts: dict[str, dict[str, float]] = {}
    prov_re = re.compile(
        r"^\t\t'([a-z0-9-]+)'\s*=>\s*array\(.*?'area'\s*=>\s*([0-9.]+)"
        r".*?'lat'\s*=>\s*([0-9.-]+),\s*'lng'\s*=>\s*([0-9.-]+)"
    )
    for line in prov_block.splitlines():
        match = prov_re.match(line)
        if match:
            prov_facts[match.group(1)] = {
                "area_km2": float(match.group(2)),
                "lat": float(match.group(3)),
                "lng": float(match.group(4)),
            }

    by_slug: dict[tuple[str, str], tuple[str, str, float, float]] = {}
    by_name: dict[tuple[str, str], tuple[str, str, float, float]] = {}
    cur_prov: str | None = None
    cur_re = re.compile(r"^\t\t'([a-z0-9-]+)'\s*=>\s*array\(")
    row_re = re.compile(
        r"^\t\t\t'([a-z0-9-]+)'\s*=>\s*array\(\s*'name'\s*=>\s*'([^']+)',"
        r"\s*'lat'\s*=>\s*([0-9.-]+),\s*'lng'\s*=>\s*([0-9.-]+)"
    )
    for line in county_block.splitlines():
        pm = cur_re.match(line)
        if pm:
            cur_prov = pm.group(1)
            continue
        cm = row_re.match(line)
        if cm and cur_prov is not None:
            rec = (cm.group(1), cm.group(2), float(cm.group(3)), float(cm.group(4)))
            by_slug[(cur_prov, cm.group(1))] = rec
            by_name[(cur_prov, normalize_text(cm.group(2)))] = rec

    return prov_facts, by_slug, by_name


def _load_province_profiles(path: Path) -> dict[str, dict[str, Any]]:
    doc = json.loads(path.read_text(encoding="utf-8"))
    provs = doc["provinces"]
    out: dict[str, dict[str, Any]] = {}
    items = provs.values() if isinstance(provs, dict) else provs
    for item in items:
        out[normalize_text(item["name"])] = item
    return out


def build_registry_documents() -> tuple[dict[str, Any], dict[str, Any]]:
    """Build ``(masters_doc, aliases_doc)`` in memory from committed repo data."""
    br = _load_build_rankings_constants()
    province_codes: dict[str, str] = br["PROVINCE_CODES"]
    census_name_fixes: dict[str, str] = br["CENSUS_NAME_FIXES"]
    site_aliases: dict[tuple[str, str], str] = br["SITE_ALIASES"]
    census_notes: dict[tuple[str, str], str] = br["CENSUS_NOTES"]
    split_covers: dict[tuple[str, str], list[str]] = br["SPLIT_COVERS"]
    provinces_php = _parse_provinces_php(THEME_DATA / "provinces.php")
    counties_php = _parse_counties_php(THEME_DATA / "counties.php")
    ranked_provs, ranked_counties, missing_slugs = _parse_rankings_php(THEME_DATA / "rankings.php")
    rf_provs, rf_c_slug, rf_c_name = _parse_region_facts(THEME_DATA / "region-facts.php")
    profiles = _load_province_profiles(THEME_DATA / "province-profiles.json")

    code_by_prov_norm = {normalize_text(name): code for code, name in province_codes.items()}

    entities: list[dict[str, Any]] = []
    prov_meta_by_slug: dict[str, tuple[str, str]] = {}  # slug -> (geo_id, code)

    # Sort provinces by official SCI 2-digit code (00..30).
    for prow in sorted(provinces_php, key=lambda r: code_by_prov_norm[normalize_text(r["name"])]):
        slug = prow["slug"]
        code = code_by_prov_norm[normalize_text(prow["name"])]
        geo_id = f"IR-{code}"
        r_code, pop_1395 = ranked_provs[slug]
        if r_code != code:
            raise ValueError(f"Province code mismatch for {slug}: {code} vs {r_code}")

        rf = rf_provs.get(slug, {})
        profile = profiles.get(normalize_text(prow["name"]), {})
        stats = profile.get("stats", {})
        divisions = (
            {
                "county_count": int(stats["county_count"]),
                "district_count": int(stats["district_count"]),
                "rural_district_count": int(stats["rural_district_count"]),
                "city_count": int(stats["city_count"]),
                "settlement_count": int(stats["settlement_count"]),
                "household_count": int(stats["household_count"]),
            }
            if stats
            else None
        )
        pop_est = stats.get("population_estimate")
        area_val = rf.get("area_km2")

        entities.append(
            {
                "geo_id": geo_id,
                "level": "province",
                "official_code": code,
                "province_code": code,
                "province_geo_id": None,
                "province_slug": slug,
                "slug": slug,
                "canonical_slug": slug,
                "name_fa": prow["name"],
                "name_en": prow["en"],
                "capital_fa": prow["center"],
                "in_census_1395": True,
                "is_new": False,
                "pending_page": False,
                "status": "published",
                "population_1395": pop_1395,
                "population_estimate": int(pop_est) if pop_est is not None else None,
                "area_km2": (
                    int(area_val) if area_val is not None and area_val.is_integer() else area_val
                ),
                "lat": rf.get("lat"),
                "lng": rf.get("lng"),
                "divisions": divisions,
                "census_note": None,
                "covers_slugs": [],
            }
        )
        prov_meta_by_slug[slug] = (geo_id, code)

    # Map (province_slug, normalized site county name) -> county row.
    county_by_prov_norm: dict[tuple[str, str], dict[str, str]] = {}
    for crow in counties_php:
        county_by_prov_norm[(crow["province"], normalize_text(crow["name"]))] = crow

    # Pre-index census notes and SPLIT_COVERS by county slug.
    note_by_slug: dict[str, str] = {}
    covers_by_slug: dict[str, list[str]] = {}
    for (pslug, census_name), note in census_notes.items():
        site_name = site_aliases.get((pslug, census_name), census_name)
        match = county_by_prov_norm.get((pslug, normalize_text(site_name)))
        if match:
            note_by_slug[match["slug"]] = note
    for (pslug, census_name), covered in split_covers.items():
        site_name = site_aliases.get((pslug, census_name), census_name)
        match = county_by_prov_norm.get((pslug, normalize_text(site_name)))
        if match:
            covers_by_slug[match["slug"]] = list(covered)

    county_geo_by_slug: dict[str, tuple[str, str]] = {}  # slug -> (geo_id, province_slug)
    rf_alt_slug_aliases: list[tuple[str, str, str]] = []  # (prov_slug, alt_slug, geo_id)

    def _county_sort_key(row: dict[str, str]) -> tuple[str, int, str]:
        _, pcode = prov_meta_by_slug[row["province"]]
        ranked = ranked_counties.get(row["slug"])
        if ranked is not None:
            return (pcode, 0, ranked[0])
        return (pcode, 1, row["slug"])

    for crow in sorted(counties_php, key=_county_sort_key):
        slug = crow["slug"]
        pslug = crow["province"]
        p_geo_id, pcode = prov_meta_by_slug[pslug]
        ranked = ranked_counties.get(slug)
        if ranked is not None:
            ccode, pop_1395 = ranked
            if not ccode.startswith(pcode):
                raise ValueError(f"County code {ccode} does not start with province code {pcode}")
            geo_id: str = f"IR-{ccode}"
            official_code: str | None = ccode
            in_census = True
            is_new = False
        else:
            if slug not in missing_slugs:
                raise ValueError(f"County {slug} absent from both counties and missing in rankings")
            geo_id = f"IR-{pcode}-{slug}"
            official_code = None
            pop_1395 = None
            in_census = False
            is_new = True

        # Coordinates from region-facts.php (exact match only; null if absent).
        rf_rec = rf_c_slug.get((pslug, slug)) or rf_c_name.get(
            (pslug, normalize_text(crow["name"]))
        )
        if rf_rec is None and (pslug, slug) in REGION_FACTS_NAME_OVERRIDES:
            ov_slug, _ = REGION_FACTS_NAME_OVERRIDES[(pslug, slug)]
            rf_rec = rf_c_slug.get((pslug, ov_slug))
        if rf_rec is not None and rf_rec[0] != slug:
            rf_alt_slug_aliases.append((pslug, rf_rec[0], geo_id))

        status = crow["status"]
        entities.append(
            {
                "geo_id": geo_id,
                "level": "county",
                "official_code": official_code,
                "province_code": pcode,
                "province_geo_id": p_geo_id,
                "province_slug": pslug,
                "slug": slug,
                "canonical_slug": canonical_slug(slug),
                "name_fa": crow["name"],
                "name_en": None,
                "capital_fa": None,
                "in_census_1395": in_census,
                "is_new": is_new,
                "pending_page": status != "published",
                "status": status,
                "population_1395": pop_1395,
                "population_estimate": None,
                "area_km2": None,
                "lat": rf_rec[2] if rf_rec is not None else None,
                "lng": rf_rec[3] if rf_rec is not None else None,
                "divisions": None,
                "census_note": note_by_slug.get(slug),
                "covers_slugs": covers_by_slug.get(slug, []),
            }
        )
        county_geo_by_slug[slug] = (geo_id, pslug)

    # Sanity-check population totals against national 1395 census figure.
    p_sum = sum(e["population_1395"] for e in entities if e["level"] == "province")
    c_sum = sum(
        e["population_1395"]
        for e in entities
        if e["level"] == "county" and e["population_1395"] is not None
    )
    if p_sum != NATIONAL_POPULATION_1395 or c_sum != NATIONAL_POPULATION_1395:
        raise ValueError(
            f"Population total mismatch: prov={p_sum}, county={c_sum}, "
            f"expected={NATIONAL_POPULATION_1395}"
        )

    masters_doc: dict[str, Any] = {
        "schema": "irangeo-masters/1",
        "meta": {
            "generated_by": "python3 -m irangeo.registry.build",
            "province_count": PROVINCE_COUNT,
            "county_count": COUNTY_COUNT,
            "census_1395_county_count": CENSUS_1395_COUNTY_COUNT,
            "new_post_1395_county_count": COUNTY_COUNT - CENSUS_1395_COUNTY_COUNT,
            "population_1395_national": NATIONAL_POPULATION_1395,
            "divisions_version": "1402",
            "sources": [
                "wp-content/themes/sarzaminaryan-child/data/provinces.php",
                "wp-content/themes/sarzaminaryan-child/data/counties.php",
                "wp-content/themes/sarzaminaryan-child/data/rankings.php",
                "wp-content/themes/sarzaminaryan-child/data/region-facts.php",
                "wp-content/themes/sarzaminaryan-child/data/province-profiles.json",
                "tools/rankings/build_rankings.py",
            ],
            "geo_id_convention": (
                "Provinces: IR-<SCI 2-digit code>; 1395 census counties: IR-<SCI 4-digit code>; "
                "post-1395 counties without an assigned census code in repo: IR-<prov2>-<slug> "
                "(official_code remains null until verified)."
            ),
        },
        "entities": entities,
    }

    # Build deduplicated, conflict-free exact-match alias table.
    aliases_map: dict[tuple[str, str | None, str], dict[str, Any]] = {}

    def _add_alias(
        alias: str,
        geo_id: str,
        level: str,
        province_slug: str | None,
        kind: str,
        note: str | None = None,
    ) -> None:
        norm = normalize_text(alias)
        if not norm:
            return
        key = (level, province_slug, norm)
        existing = aliases_map.get(key)
        if existing is not None:
            if existing["geo_id"] != geo_id:
                raise ValueError(f"Conflicting alias {key!r}: {existing['geo_id']} vs {geo_id}")
            return
        aliases_map[key] = {
            "alias": alias,
            "geo_id": geo_id,
            "level": level,
            "province_slug": province_slug,
            "kind": kind,
            "note": note,
        }

    # 1. Province aliases.
    for alias, pslug, kind, note in PROVINCE_EXTRA_ALIASES:
        gid, _ = prov_meta_by_slug[pslug]
        _add_alias(alias, gid, "province", pslug, kind, note)

    # 2. Census SITE_ALIASES (11 curated mappings from build_rankings.py).
    for (pslug, census_name), site_name in sorted(site_aliases.items()):
        crow = county_by_prov_norm[(pslug, normalize_text(site_name))]
        gid, _ = county_geo_by_slug[crow["slug"]]
        _add_alias(
            census_name,
            gid,
            "county",
            pslug,
            "census_1395_alias",
            f"build_rankings.py SITE_ALIASES -> {site_name}",
        )

    # 3. Census CENSUS_NAME_FIXES (13 spelling fixes from build_rankings.py).
    for bad_name, fixed_name in sorted(census_name_fixes.items()):
        fixed_norm = normalize_text(fixed_name)
        matches = [
            crow
            for crow in counties_php
            if normalize_text(crow["name"]) == fixed_norm
            or normalize_text(site_aliases.get((crow["province"], fixed_name), ""))
            == normalize_text(crow["name"])
        ]
        for crow in matches:
            gid, pslug = county_geo_by_slug[crow["slug"]]
            _add_alias(
                bad_name,
                gid,
                "county",
                pslug,
                "census_1395_spelling",
                f"build_rankings.py CENSUS_NAME_FIXES -> {fixed_name}",
            )

    # 4. Alternate Latin slugs from region-facts.php matched cleanly by (province, name).
    for pslug, alt_slug, gid in sorted(rf_alt_slug_aliases):
        _add_alias(
            alt_slug,
            gid,
            "county",
            pslug,
            "region_facts_slug",
            "Alternate Latin slug in data/region-facts.php",
        )

    # 5. Extra curated county aliases.
    for pslug, alias, cslug, kind, note in COUNTY_EXTRA_ALIASES:
        gid, real_pslug = county_geo_by_slug[cslug]
        if real_pslug != pslug:
            raise ValueError(f"County {cslug} belongs to {real_pslug}, not {pslug}")
        _add_alias(alias, gid, "county", pslug, kind, note)

    aliases_list = sorted(
        aliases_map.values(),
        key=lambda a: (a["level"], a["province_slug"] or "", a["geo_id"], a["alias"]),
    )
    aliases_doc: dict[str, Any] = {
        "schema": "irangeo-aliases/1",
        "meta": {
            "generated_by": "python3 -m irangeo.registry.build",
            "matching_policy": "exact-match-only (no fuzzy matching)",
            "count": len(aliases_list),
        },
        "aliases": aliases_list,
    }
    return masters_doc, aliases_doc


def _dump_json(doc: dict[str, Any]) -> str:
    return json.dumps(doc, ensure_ascii=False, indent=2) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build or check irangeo registry JSON files.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit non-zero if committed masters.json/aliases.json differ from fresh build.",
    )
    parser.add_argument("--masters", type=Path, default=DEFAULT_MASTERS_PATH)
    parser.add_argument("--aliases", type=Path, default=DEFAULT_ALIASES_PATH)
    args = parser.parse_args(argv)

    masters_doc, aliases_doc = build_registry_documents()
    masters_text = _dump_json(masters_doc)
    aliases_text = _dump_json(aliases_doc)

    if args.check:
        stale: list[str] = []
        if not args.masters.exists() or args.masters.read_text(encoding="utf-8") != masters_text:
            stale.append(str(args.masters))
        if not args.aliases.exists() or args.aliases.read_text(encoding="utf-8") != aliases_text:
            stale.append(str(args.aliases))
        if stale:
            print(f"Registry drift detected in: {', '.join(stale)}", file=sys.stderr)
            print("Run: python3 -m irangeo.registry.build", file=sys.stderr)
            return 1
        print(
            f"OK: registry in sync ({PROVINCE_COUNT} provinces, {COUNTY_COUNT} counties, "
            f"{aliases_doc['meta']['count']} aliases)."
        )
        return 0

    args.masters.write_text(masters_text, encoding="utf-8")
    args.aliases.write_text(aliases_text, encoding="utf-8")
    print(
        f"Wrote {args.masters.name} ({len(masters_doc['entities'])} entities) and "
        f"{args.aliases.name} ({aliases_doc['meta']['count']} aliases)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

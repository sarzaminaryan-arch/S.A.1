"""Deterministic builder for Phase 8 native geographic & SCI 1395 household raw CSVs.

Reads:
  - ``wp-content/themes/sarzaminaryan-child/assets/js/iran-counties-map.js``
    (GeoNames CC BY 4.0 county-seat coordinates for 477/483 canonical counties)
  - ``wp-content/themes/sarzaminaryan-child/data/region-facts.php``
    (symmetric verified 31-province land-neighbor graph)
  - ``wp-content/themes/sarzaminaryan-child/data/province-profiles.json``
    (CI-locked SCI 1395 province household counts; exact sum 24,196,035)
  - ``irangeo/registry/masters.json`` (31 provinces + 429 SCI 1395 coded counties)

Outputs (UTF-8 LF, sorted by ``geo_id``) under ``irangeo/raw/``:
  - ``distance_to_tehran_km_province.csv``
  - ``distance_to_tehran_km_county.csv``
  - ``distance_to_capital_km_county.csv``
  - ``latitude_deg_province.csv``
  - ``latitude_deg_county.csv``
  - ``longitude_deg_province.csv``
  - ``longitude_deg_county.csv``
  - ``neighbor_provinces_count_province.csv``
  - ``household_count_1395_province.csv``
  - ``household_size_1395_province.csv``

Usage:
    python3 -m irangeo.scripts.build_phase8 [--check]
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

from ..registry import (
    CENSUS_1395_COUNTY_COUNT,
    NATIONAL_HOUSEHOLDS_1395,
    NATIONAL_POPULATION_1395,
    PROVINCE_COUNT,
    GeoRegistry,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
THEME_DIR = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child"
RAW_DIR = REPO_ROOT / "irangeo" / "raw"
COUNTY_SHAPES_JS = THEME_DIR / "assets" / "js" / "iran-counties-map.js"
REGION_FACTS_PHP = THEME_DIR / "data" / "region-facts.php"
PROVINCE_PROFILES_JSON = THEME_DIR / "data" / "province-profiles.json"

EARTH_RADIUS_KM = 6371.0088

# Exact WGS84 coordinates for the two SCI 1395 coded counties whose canonical slugs
# differ from or are absent in iran-counties-map.js:
# - pol-e-dokhtar (IR-1508): Pol-e Dokhtar city, GeoNames ID 120949 (map only carries mamulan).
# - maneh (IR-2806): Ashkhaneh, seat of 1395 Maneh-va-Samalqan (carried under `samalqan` in map).
EXTRA_COUNTY_COORDS: dict[str, tuple[float, float]] = {
    "pol-e-dokhtar": (33.1525, 47.7101),
    "maneh": (37.5614, 56.9211),
}

# Standard WGS84 Tehran city-center reference (used for Tehran itself and origin of
# straight-line distance-to-Tehran so tehran / tehran-city is identically 0.0 km).
TEHRAN_CENTER_COORDS: tuple[float, float] = (35.6892, 51.3890)

# Province capital whose county name differs from the capital city name.
CAPITAL_COUNTY_OVERRIDES: dict[str, str] = {
    "kohgiluyeh-boyer-ahmad": "boyer-ahmad",  # Yasuj is in Boyer-Ahmad county
}

_NEIGHBOR_RE = re.compile(
    r"'([a-z0-9-]+)'\s*=>\s*array\(\s*'name'\s*=>\s*'([^']+)'.*?'neighbors'\s*=>\s*'([^']*)'"
)


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Great-circle straight-line distance in kilometers on the WGS84 mean sphere."""
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(a)))


def _load_county_coords() -> dict[str, tuple[float, float]]:
    text = COUNTY_SHAPES_JS.read_text(encoding="utf-8")
    marker = "window.SA_COUNTY_SHAPES"
    idx = text.find(marker)
    if idx < 0:
        raise ValueError(f"Missing {marker} in {COUNTY_SHAPES_JS}")
    eq = text.find("=", idx)
    brace_start = text.find("{", eq)
    # Strip trailing semicolon / whitespace.
    tail = text[brace_start:].rstrip()
    if tail.endswith(";"):
        tail = tail[:-1].rstrip()
    payload = json.loads(tail)

    coords: dict[str, tuple[float, float]] = {}
    for p_obj in payload.values():
        for c_obj in p_obj.get("counties", []):
            slug = str(c_obj["slug"])
            lat = float(c_obj["lat"])
            lng = float(c_obj["lng"])
            if not (24.5 <= lat <= 40.2 and 43.8 <= lng <= 64.0):
                raise ValueError(f"Coordinate out of Iran bounds for {slug}: ({lat}, {lng})")
            coords[slug] = (lat, lng)

    coords.update(EXTRA_COUNTY_COORDS)
    coords["tehran-city"] = TEHRAN_CENTER_COORDS
    return coords


def _load_province_neighbors() -> dict[str, list[str]]:
    text = REGION_FACTS_PHP.read_text(encoding="utf-8")
    out: dict[str, list[str]] = {}
    for m in _NEIGHBOR_RE.finditer(text):
        slug = m.group(1)
        items = [x.strip() for x in m.group(3).split("،") if x.strip()]
        out[slug] = items
    if len(out) != PROVINCE_COUNT:
        raise ValueError(f"Expected {PROVINCE_COUNT} provinces in region-facts.php, got {len(out)}")
    return out


def _render_csv(rows: list[tuple[str, str, str, int, str]]) -> str:
    lines = ["geo_id,raw_value,denominator,year,confidence"]
    for geo_id, raw_val, denom, year, conf in sorted(rows, key=lambda r: r[0]):
        lines.append(f"{geo_id},{raw_val},{denom},{year},{conf}")
    return "\n".join(lines) + "\n"


def build_phase8_csvs() -> dict[str, str]:
    """Generate all Phase 8 raw CSV payloads keyed by filename."""
    reg = GeoRegistry.load()
    coords = _load_county_coords()
    neighbors = _load_province_neighbors()
    profiles = json.loads(PROVINCE_PROFILES_JSON.read_text(encoding="utf-8"))["provinces"]

    coded_counties = [c for c in reg.counties if c.in_census_1395 and not c.is_new]
    if len(coded_counties) != CENSUS_1395_COUNTY_COUNT:
        raise ValueError(
            f"Expected {CENSUS_1395_COUNTY_COUNT} coded counties, got {len(coded_counties)}"
        )

    counties_by_prov: dict[str, list] = {}
    for c in coded_counties:
        counties_by_prov.setdefault(c.province_slug, []).append(c)

    # Resolve each province's capital county slug -> coordinates.
    capital_slug_of: dict[str, str] = {}
    prov_coords: dict[str, tuple[float, float]] = {}
    for p in reg.provinces:
        override = CAPITAL_COUNTY_OVERRIDES.get(p.slug)
        if override:
            cap_slug = override
        else:
            hits = [c.slug for c in counties_by_prov[p.slug] if c.name_fa == p.capital_fa]
            if len(hits) != 1:
                raise ValueError(
                    f"Cannot uniquely resolve capital county for {p.slug} ({p.capital_fa}): {hits}"
                )
            cap_slug = hits[0]
        if cap_slug not in coords:
            raise ValueError(f"Missing coordinates for capital county {cap_slug}")
        capital_slug_of[p.slug] = cap_slug
        prov_coords[p.slug] = TEHRAN_CENTER_COORDS if p.slug == "tehran" else coords[cap_slug]

    t_lat, t_lng = TEHRAN_CENTER_COORDS

    dist_tehran_p: list[tuple[str, str, str, int, str]] = []
    lat_p: list[tuple[str, str, str, int, str]] = []
    lng_p: list[tuple[str, str, str, int, str]] = []
    nbr_p: list[tuple[str, str, str, int, str]] = []
    hh_count_p: list[tuple[str, str, str, int, str]] = []
    hh_size_p: list[tuple[str, str, str, int, str]] = []

    hh_sum = 0
    pop_sum = 0
    for p in reg.provinces:
        plat, plng = prov_coords[p.slug]
        dt = 0.0 if p.slug == "tehran" else haversine_km(plat, plng, t_lat, t_lng)
        dist_tehran_p.append((p.geo_id, f"{dt:.2f}", "", 1405, "A"))
        lat_p.append((p.geo_id, f"{plat:.4f}", "", 1405, "A"))
        lng_p.append((p.geo_id, f"{plng:.4f}", "", 1405, "A"))
        nbr_p.append((p.geo_id, str(len(neighbors[p.slug])), "", 1405, "A"))

        stats = profiles[p.slug]["stats"]
        hh = int(stats["household_count"])
        pop = int(p.population_1395 or 0)
        if pop <= 0 or hh <= 0:
            raise ValueError(f"Invalid pop/household for {p.slug}: {pop}/{hh}")
        hh_sum += hh
        pop_sum += pop
        hh_count_p.append((p.geo_id, str(hh), "", 1395, "A"))
        hh_size_p.append((p.geo_id, f"{pop / hh:.6f}", "", 1395, "A"))

    if hh_sum != NATIONAL_HOUSEHOLDS_1395:
        raise ValueError(f"Household sum {hh_sum} != {NATIONAL_HOUSEHOLDS_1395}")
    if pop_sum != NATIONAL_POPULATION_1395:
        raise ValueError(f"Population sum {pop_sum} != {NATIONAL_POPULATION_1395}")

    dist_tehran_c: list[tuple[str, str, str, int, str]] = []
    dist_cap_c: list[tuple[str, str, str, int, str]] = []
    lat_c: list[tuple[str, str, str, int, str]] = []
    lng_c: list[tuple[str, str, str, int, str]] = []

    for c in coded_counties:
        if c.slug not in coords:
            raise ValueError(f"Missing coordinates for coded county {c.slug} ({c.geo_id})")
        clat, clng = coords[c.slug]
        cap_slug = capital_slug_of[c.province_slug]
        cap_lat, cap_lng = prov_coords[c.province_slug]
        dt = 0.0 if c.slug == "tehran-city" else haversine_km(clat, clng, t_lat, t_lng)
        dc = 0.0 if c.slug == cap_slug else haversine_km(clat, clng, cap_lat, cap_lng)
        dist_tehran_c.append((c.geo_id, f"{dt:.2f}", "", 1405, "A"))
        dist_cap_c.append((c.geo_id, f"{dc:.2f}", "", 1405, "A"))
        lat_c.append((c.geo_id, f"{clat:.4f}", "", 1405, "A"))
        lng_c.append((c.geo_id, f"{clng:.4f}", "", 1405, "A"))

    return {
        "distance_to_tehran_km_province.csv": _render_csv(dist_tehran_p),
        "distance_to_tehran_km_county.csv": _render_csv(dist_tehran_c),
        "distance_to_capital_km_county.csv": _render_csv(dist_cap_c),
        "latitude_deg_province.csv": _render_csv(lat_p),
        "latitude_deg_county.csv": _render_csv(lat_c),
        "longitude_deg_province.csv": _render_csv(lng_p),
        "longitude_deg_county.csv": _render_csv(lng_c),
        "neighbor_provinces_count_province.csv": _render_csv(nbr_p),
        "household_count_1395_province.csv": _render_csv(hh_count_p),
        "household_size_1395_province.csv": _render_csv(hh_size_p),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build Phase 8 native geo & household raw CSVs.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify existing irangeo/raw/*.csv files match freshly computed output.",
    )
    args = parser.parse_args(argv)

    outputs = build_phase8_csvs()
    if args.check:
        stale: list[str] = []
        for fname, content in sorted(outputs.items()):
            target = RAW_DIR / fname
            if not target.is_file() or target.read_text(encoding="utf-8") != content:
                stale.append(fname)
        if stale:
            print(f"STALE Phase 8 CSVs: {', '.join(stale)}", file=sys.stderr)
            return 1
        print(f"OK: {len(outputs)} Phase 8 CSVs match deterministic build.")
        return 0

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for fname, content in sorted(outputs.items()):
        (RAW_DIR / fname).write_text(content, encoding="utf-8", newline="\n")
        n_rows = content.count("\n") - 1
        print(f"WROTE {fname} ({n_rows} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

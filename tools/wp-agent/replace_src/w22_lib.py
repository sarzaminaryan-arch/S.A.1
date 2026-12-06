#!/usr/bin/env python3
"""Assemble one `data/<slug>.json` for the w22 wave from authored Persian text.

Why this exists: `county_page.py` needs a complete county file (body sections,
sources, ~40 meta keys, a five-row FAQ), and the meta scaffolding is identical
for every county. Writing it by hand twenty times is where typos creep in
(a Persian-numeral coordinate, a neighbour slug the theme cannot resolve, a FAQ
with two rows). This module keeps the authored part — the prose — and generates
the mechanical part once, in exactly the shape `abyek.json` (w21 reference) has.

Every fact in the prose comes from `docs/live-site/briefs/<slug>.md`; the source
keys used in the body must be declared in `sources`, which the builder turns into
the `sa_sources` lines the theme renders.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa_num(value) -> str:
    return str(value).translate(FA)


def src(title: str, org: str, url: str, seen: str = "۱۴۰۵/۰۹/۱۵") -> dict:
    return {"title": title, "org": org, "url": url, "accessed_on": seen}


def write(**kw) -> Path:
    """Write `data/<slug>.json`; all keys except `meta_extra` are explicit."""
    slug = kw["slug"]
    lat, lng = str(kw["lat"]), str(kw["lng"])
    meta = {
        "sa_city_latitude": lat,
        "sa_city_longitude": lng,
        "sa_city_elevation": str(kw.get("elevation") or ""),
        "sa_schema_contained_in": kw["province_slug"],
        "sa_cty_center": kw["center"],
        "sa_cty_population": str(kw["population"]),
        "sa_cty_census_year": "1395",
        "sa_cty_area": str(kw.get("area") or ""),
        "sa_cty_districts": str(kw.get("districts") or ""),
        "sa_cty_cities": str(kw.get("cities") or ""),
        "sa_cty_rural_districts": str(kw.get("rural") or ""),
        "sa_cty_villages": str(kw.get("villages") or ""),
        "sa_cty_distance_center": str(kw.get("distance") or ""),
        "sa_cty_climate": kw["climate"],
        "sa_cty_best_time": kw["best_time"],
        "sa_cty_language": kw["language"],
        "sa_cty_livelihood": kw["livelihood"],
        "sa_cty_poi_heritage": kw["poi_heritage"],
        "sa_cty_poi_nature": kw["poi_nature"],
        "sa_cty_poi_offbeat": kw["poi_offbeat"],
        "sa_province_id": str(kw["province_id"]),
        "sa_google_map_url": f"https://www.google.com/maps/search/?api=1&query={lat},{lng}",
        "sa_access_road": kw["access_road"],
        "sa_access_rail": kw["access_rail"],
        "sa_access_air": kw["access_air"],
        "sa_seo_title": kw["seo_title"],
        "sa_seo_description": kw["seo_description"],
        "sa_og_title": kw["og_title"],
        "sa_og_description": kw["og_description"],
        "sa_focus_keyword": kw["focus_keyword"],
        "sa_map_zoom": "10",
        "sa_facts_checked": "2026-12-06",
        "sa_faq": json.dumps(kw["faq"], ensure_ascii=False),
    }
    meta.update(kw.get("meta_extra") or {})

    doc = {
        "id": kw["id"],
        "slug": slug,
        "name": kw["name"],
        "tagline": kw["tagline"],
        "lat": lat,
        "lng": lng,
        "neighbors_text": kw["neighbors_text"],
        "neighbors": [],
        "intro": kw["intro"],
        "map": kw["map"],
        "history": kw["history"],
        "people": kw["people"],
        "people_list": kw["people_list"],
        "economy": kw["economy"],
        "economy_list": kw["economy_list"],
        "stay": kw["stay"],
        "stay_list": kw["stay_list"],
        "modern": kw["modern"],
        "food": kw["food"],
        "food_list": kw["food_list"],
        "sources": kw["sources"],
        "meta": meta,
    }
    if kw.get("notables"):
        doc["notables"] = kw["notables"]
    DATA.mkdir(parents=True, exist_ok=True)
    path = DATA / f"{slug}.json"
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


def modern_block(heading: str, paragraphs: list, keys: list) -> dict:
    """One `modern` block: heading + paragraphs, each citing the same keys."""
    return {"h": heading, "p": [{"p": p, "sources": keys} for p in paragraphs]}

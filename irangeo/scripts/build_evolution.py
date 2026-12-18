"""Build Phase 7 (Evolution) deterministic outputs: SIS v1, peer groups, rank deltas.

Usage:
    python3 -m irangeo.scripts.build_evolution [--check]
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path
from typing import Any

from ..engine.composite import (
    SIS_CLUSTERS,
    compute_peer_groups,
    compute_rank_deltas,
    compute_sis_scores,
)
from ..engine.ranking import load_observations_csv
from ..registry import COUNTY_COUNT, PROVINCE_COUNT, GeoRegistry
from ..specs import load_all_specs
from .export_php import DATA_OUT_DIR, THEME_DATA, _parse_exported_php

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = REPO_ROOT / "irangeo" / "raw"
EVOLUTION_META_PATH = DATA_OUT_DIR / "evolution_meta.json"


def _load_metric_values(
    reg: GeoRegistry,
) -> tuple[dict[str, dict[str, float]], dict[str, dict[str, float]], dict[str, str]]:
    """Read verified base (rankings.php) and irangeo (data/out/*.json) numeric series."""
    census = _parse_exported_php((THEME_DATA / "rankings.php").read_text(encoding="utf-8"))
    specs = load_all_specs()
    directions = {k: s.direction for k, s in specs.items()}

    prov_vals: dict[str, dict[str, float]] = {}
    co_vals: dict[str, dict[str, float]] = {}

    for mkey in census.get("indicators", {}):
        p_map: dict[str, float] = {}
        for slug, row in census.get("provinces", {}).items():
            if isinstance(row, dict) and isinstance(row.get(mkey), int | float):
                p_map[str(slug)] = float(row[mkey])
        if p_map:
            prov_vals[str(mkey)] = p_map

        c_map: dict[str, float] = {}
        for slug, row in census.get("counties", {}).items():
            if isinstance(row, dict) and isinstance(row.get(mkey), int | float):
                c_map[str(slug)] = float(row[mkey])
        if c_map:
            co_vals[str(mkey)] = c_map

    # Load all live irangeo outputs (excluding `sis`, which we are computing now).
    for mkey, spec in sorted(specs.items()):
        if spec.status != "live" or mkey == "sis":
            continue
        if mkey in prov_vals or mkey in co_vals:
            continue
        for level in spec.levels:
            jpath = DATA_OUT_DIR / f"{mkey}_{level}.json"
            if not jpath.is_file():
                continue
            jdata = json.loads(jpath.read_text(encoding="utf-8"))
            target = prov_vals if level == "province" else co_vals
            series: dict[str, float] = {}
            for row in jdata.get("rows", []):
                if row.get("flag") is None and row.get("value") is not None:
                    series[str(row["slug"])] = float(row["value"])
            if series:
                target[mkey] = series

    # Validate registry slugs against census keys.
    prov_slugs = {p.slug for p in reg.provinces}
    if set(prov_vals.get("population", {}).keys()) != prov_slugs:
        raise RuntimeError("Census province slugs do not match GeoRegistry")

    return prov_vals, co_vals, directions


def _load_pop_1390_tabas_adjusted(reg: GeoRegistry) -> dict[str, float]:
    csv_path = RAW_DIR / "population_growth_1390_1395_province.csv"
    obs = load_observations_csv(csv_path)
    out: dict[str, float] = {}
    for item in obs:
        ent = reg.by_geo_id(item.geo_id)
        if ent is None or item.denominator is None:
            continue
        out[ent.slug] = float(item.denominator)
    return out


def _render_json(payload: Any) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=False) + "\n"


def _render_sis_csv(payload: dict[str, Any]) -> str:
    buf = io.StringIO(newline="")
    cluster_keys = [c.key for c in SIS_CLUSTERS]
    fieldnames = [
        "geo_id",
        "slug",
        "name_fa",
        "rank_country",
        "rank_province",
        "value",
        "score",
        "tier",
        "stars",
        "band",
        "confidence",
        "weight_coverage",
        "metric_count",
        "flag",
        *[f"cluster_{ck}" for ck in cluster_keys],
    ]
    writer = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in payload["rows"]:
        c_scores = row.get("cluster_scores", {})
        rec = {k: ("" if row.get(k) is None else row[k]) for k in fieldnames[:14]}
        for ck in cluster_keys:
            rec[f"cluster_{ck}"] = "" if ck not in c_scores else c_scores[ck]
        writer.writerow(rec)
    return buf.getvalue()


def generate_evolution_files() -> dict[Path, str]:
    """Compute all Phase 7 artifact texts in memory (deterministic, no timestamps)."""
    reg = GeoRegistry.load()
    prov_vals, co_vals, directions = _load_metric_values(reg)

    prov_by_gid = {p.geo_id: p for p in reg.provinces}
    prov_entities = {
        p.slug: {
            "geo_id": p.geo_id,
            "name_fa": p.name_fa,
            "province_geo_id": None,
            "province_slug": None,
            "population": p.population_1395,
            "_total_expected": PROVINCE_COUNT,
        }
        for p in reg.provinces
    }
    co_entities = {
        c.slug: {
            "geo_id": c.geo_id,
            "name_fa": c.name_fa,
            "province_geo_id": c.province_geo_id,
            "province_slug": prov_by_gid[c.province_geo_id].slug,
            "population": c.population_1395,
            "_total_expected": COUNTY_COUNT,
        }
        for c in reg.counties
        if c.in_census_1395
    }

    sis_prov, sis_prov_clusters = compute_sis_scores(prov_entities, prov_vals, level="province")
    sis_co, sis_co_clusters = compute_sis_scores(co_entities, co_vals, level="county")

    # Include SIS itself in county peer-group rankings.
    co_vals_with_sis = dict(co_vals)
    co_vals_with_sis["sis"] = {
        str(r["slug"]): float(r["value"]) for r in sis_co["rows"] if r["value"] is not None
    }
    directions_with_sis = dict(directions)
    directions_with_sis["sis"] = "desc"

    peer_groups = compute_peer_groups(
        {c.slug: int(c.population_1395 or 0) for c in reg.counties if c.in_census_1395},
        co_vals_with_sis,
        directions_with_sis,
    )

    pop_1390 = _load_pop_1390_tabas_adjusted(reg)
    pop_1395 = {p.slug: float(p.population_1395 or 0) for p in reg.provinces}
    area_km2 = {p.slug: float(p.area_km2 or 0) for p in reg.provinces}
    rank_delta = compute_rank_deltas(pop_1390, pop_1395, area_km2)

    meta_payload = {
        "schema": "irangeo-evolution/1",
        "sis_meta": sis_prov["sis_meta"],
        "sis_clusters": {
            "province": sis_prov_clusters,
            "county": sis_co_clusters,
        },
        "peer_groups": peer_groups,
        "rank_delta": rank_delta,
    }

    return {
        DATA_OUT_DIR / "sis_province.json": _render_json(sis_prov),
        DATA_OUT_DIR / "sis_province.csv": _render_sis_csv(sis_prov),
        DATA_OUT_DIR / "sis_county.json": _render_json(sis_co),
        DATA_OUT_DIR / "sis_county.csv": _render_sis_csv(sis_co),
        EVOLUTION_META_PATH: _render_json(meta_payload),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="irangeo build-evolution",
        description="Build or check SIS v1, county peer groups, and 1390->1395 rank deltas.",
    )
    parser.add_argument("--check", action="store_true", help="Exit 1 if any artifact is stale.")
    args = parser.parse_args(argv)

    files = generate_evolution_files()
    if args.check:
        stale = [
            p for p, content in files.items() if not p.is_file() or p.read_text("utf-8") != content
        ]
        if stale:
            for p in stale:
                print(f"ERROR: stale artifact {p.relative_to(REPO_ROOT)}", file=sys.stderr)
            print("Run: python3 -m irangeo build-evolution", file=sys.stderr)
            return 1
        print(f"OK: {len(files)} evolution artifact(s) match deterministic build.")
        return 0

    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"WROTE {path.relative_to(REPO_ROOT)} ({len(content.encode('utf-8'))} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

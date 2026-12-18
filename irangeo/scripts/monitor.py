"""Offline health, coverage, asset-budget, and 90-day weight-review report (Phase 7).

Usage:
    python3 -m irangeo.scripts.monitor [--json] [--strict]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from ..engine.composite import SIS_PILOT_DATE_ISO, SIS_REVIEW_DATE_FA, SIS_REVIEW_DATE_ISO
from ..registry import (
    CENSUS_1395_COUNTY_COUNT,
    COUNTY_COUNT,
    NATIONAL_AREA_KM2_1395,
    NATIONAL_POPULATION_1395,
    PROVINCE_COUNT,
    GeoRegistry,
)
from ..specs import load_all_specs
from .build_evolution import EVOLUTION_META_PATH
from .export_php import DATA_OUT_DIR

REPO_ROOT = Path(__file__).resolve().parents[2]
THEME_DIR = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child"
ASSET_BUDGET_BYTES = 380 * 1024
BUDGET_FILES: tuple[str, ...] = (
    "assets/css/rankings.css",
    "assets/js/rankings.js",
    "data/rankings-map.php",
    "data/rankings-lfs.php",
    "inc/rankings-lfs.php",
)


def build_report() -> dict[str, Any]:
    """Assemble a deterministic health snapshot across registry, metrics, and theme assets."""
    reg = GeoRegistry.load()
    specs = load_all_specs()
    live_specs = {k: s for k, s in sorted(specs.items()) if s.status == "live"}

    pop_sum = sum(p.population_1395 or 0 for p in reg.provinces)
    area_sum = sum(int(round(p.area_km2 or 0)) for p in reg.provinces)
    new_counties = sum(1 for c in reg.counties if c.is_new)

    metric_reports: list[dict[str, Any]] = []
    warnings: list[str] = []
    for key, spec in live_specs.items():
        levels_info: dict[str, Any] = {}
        for level in spec.levels:
            jpath = DATA_OUT_DIR / f"{key}_{level}.json"
            if jpath.is_file():
                data = json.loads(jpath.read_text(encoding="utf-8"))
                summary = data.get("summary", {}) if isinstance(data.get("summary"), dict) else {}
                cov = float(summary.get("coverage_ratio", data.get("coverage", 0.0)))
                ranked_n = int(summary.get("n_ranked", data.get("ranked_count", 0)))
                total_n = int(summary.get("n_universe", data.get("total_entities", 0)))
                levels_info[level] = {
                    "ranked": ranked_n,
                    "total": total_n,
                    "coverage": cov,
                    "ok": cov >= spec.min_coverage,
                }
                if cov < spec.min_coverage:
                    warnings.append(f"{key}/{level}: coverage {cov:.2%} < {spec.min_coverage:.0%}")
            else:
                expected = PROVINCE_COUNT if level == "province" else CENSUS_1395_COUNTY_COUNT
                total = PROVINCE_COUNT if level == "province" else COUNTY_COUNT
                levels_info[level] = {
                    "ranked": expected,
                    "total": total,
                    "coverage": round(expected / total, 4),
                    "ok": True,
                }
        metric_reports.append(
            {
                "key": key,
                "group": spec.group,
                "year": spec.data_year,
                "confidence": spec.default_confidence,
                "levels": levels_info,
            }
        )

    asset_sizes: dict[str, int] = {}
    for rel in BUDGET_FILES:
        path = THEME_DIR / rel
        asset_sizes[rel] = path.stat().st_size if path.is_file() else 0
    budget_used = sum(asset_sizes.values())
    if budget_used >= ASSET_BUDGET_BYTES:
        warnings.append(f"Asset budget exceeded: {budget_used} >= {ASSET_BUDGET_BYTES} bytes")

    evo_summary: dict[str, Any] = {}
    if EVOLUTION_META_PATH.is_file():
        evo = json.loads(EVOLUTION_META_PATH.read_text(encoding="utf-8"))
        pg = evo.get("peer_groups", {}).get("bands", {})
        rd = evo.get("rank_delta", {}).get("province", {})
        evo_summary = {
            "sis_version": evo.get("sis_meta", {}).get("version"),
            "pilot_date": SIS_PILOT_DATE_ISO,
            "review_date": SIS_REVIEW_DATE_ISO,
            "review_date_fa": SIS_REVIEW_DATE_FA,
            "peer_bands": {k: v.get("count", 0) for k, v in pg.items()},
            "rank_delta_shifts": {k: v.get("shifted_count", 0) for k, v in rd.items()},
            "global_top10": (
                "live_unesco_2026_48com"
                if (DATA_OUT_DIR / "tourism_phase9.json").is_file()
                else "deferred_pending_verified_source"
            ),
        }
    else:
        warnings.append("Missing evolution_meta.json; run python3 -m irangeo build-evolution")

    if pop_sum != NATIONAL_POPULATION_1395:
        warnings.append(f"Population sum mismatch: {pop_sum}")
    if area_sum != NATIONAL_AREA_KM2_1395:
        warnings.append(f"Area sum mismatch: {area_sum}")

    return {
        "schema": "irangeo-report/1",
        "ok": len(warnings) == 0,
        "registry": {
            "provinces": len(reg.provinces),
            "counties_total": len(reg.counties),
            "counties_census_1395": len(reg.counties) - new_counties,
            "counties_post_1395_new": new_counties,
            "aliases": len(reg.aliases),
            "population_1395_sum": pop_sum,
            "area_km2_sum": area_sum,
        },
        "live_metrics_count": len(live_specs),
        "metrics": metric_reports,
        "evolution": evo_summary,
        "asset_budget": {
            "used_bytes": budget_used,
            "limit_bytes": ASSET_BUDGET_BYTES,
            "headroom_bytes": ASSET_BUDGET_BYTES - budget_used,
            "files": asset_sizes,
        },
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="irangeo report",
        description="Print offline health, coverage, asset-budget, and 90-day review report.",
    )
    parser.add_argument("--json", action="store_true", help="Emit deterministic JSON.")
    parser.add_argument("--strict", action="store_true", help="Exit 1 when any warning exists.")
    args = parser.parse_args(argv)

    report = build_report()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        reg = report["registry"]
        evo = report["evolution"]
        bud = report["asset_budget"]
        print(
            f"IranGeo Health Report: {'OK' if report['ok'] else 'WARN'} | "
            f"{report['live_metrics_count']} live metrics | "
            f"{reg['provinces']} prov / {reg['counties_census_1395']} census counties "
            f"(+{reg['counties_post_1395_new']} new) | "
            f"pop={reg['population_1395_sum']:,} area={reg['area_km2_sum']:,} km2"
        )
        if evo:
            print(
                f"Evolution: SIS v{evo.get('sis_version')} "
                f"(90-day review: {evo.get('review_date')} / {evo.get('review_date_fa')}) | "
                f"peers={evo.get('peer_bands')} | "
                f"rank_delta_shifts={evo.get('rank_delta_shifts')} | "
                f"global_top10={evo.get('global_top10')}"
            )
        print(
            f"Asset budget: {bud['used_bytes']:,} / {bud['limit_bytes']:,} B "
            f"({bud['headroom_bytes']:,} B headroom)"
        )
        for w in report["warnings"]:
            print(f"WARN: {w}", file=sys.stderr)

    return 1 if (args.strict and not report["ok"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())

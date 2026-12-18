"""Census 1405 (register-based, SCI) ingestion & validation harness (v2 Phase 10).

Prepares the deterministic pipeline for the 1405 General Population and Housing
Census without inventing or publishing any preliminary figures. Supports:

* 8 core Census metrics (``population``, ``households``, ``urban_share``,
  ``sex_ratio``, ``median_age``, ``literacy_rate``, ``unemployment_rate``,
  ``participation_rate``) with direction-aware 10-year rank deltas.
* Persian/Arabic-Indic digit & decimal parsing plus strict plausibility bounds.
* Non-fabricated reconciliation of the 54 post-1395 counties (reads verified
  ``covers_slugs`` links from ``GeoRegistry`` plus an optional ``--split-map`` CSV;
  never guesses unverified parent-child mappings).
* Derived-metric synthesis (``population_share``, ``population_density``,
  ``household_size``, and 10-year ``population_growth_1395_1405`` CAGR).

Every output flags ``methodology_break = "1405_register_based_vs_1395_traditional"`` so
downstream UI and methodology copy never treat a 1395→1405 shift as an identical-method
enumeration change.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..registry import CENSUS_1395_COUNTY_COUNT, PROVINCE_COUNT, GeoRegistry
from .export_php import THEME_DATA, _parse_exported_php

REPO_ROOT = Path(__file__).resolve().parents[2]
IRANGEO_DIR = REPO_ROOT / "irangeo"
RAW_DIR = IRANGEO_DIR / "raw"
DATA_OUT_DIR = IRANGEO_DIR / "data" / "out"

METHODOLOGY_BREAK = "1405_register_based_vs_1395_traditional"
CENSUS_YEAR = 1405
BASELINE_YEAR = 1395
YEARS_SPAN = CENSUS_YEAR - BASELINE_YEAR
VALID_LEVELS = ("province", "county")
TEMPLATE_COLUMNS = ("geo_id", "slug", "name_fa", "is_new_county", "raw_value", "source_ref")
SPLIT_TEMPLATE_COLUMNS = (
    "child_geo_id",
    "child_slug",
    "child_name_fa",
    "province_slug",
    "parent_1395_geo_id",
    "parent_1395_slug",
    "status",
    "source_ref",
)
OUT_COLUMNS = ("geo_id", "raw_value", "denominator", "year", "confidence", "methodology_break")


@dataclass(frozen=True)
class CensusMetricSpec:
    """Validation and aggregation contract for one Census 1405 metric."""

    key: str
    kind: str  # "count" | "rate" | "ratio" | "age"
    direction: str  # "desc" | "asc"
    bounds: tuple[float, float]
    decimals: int = 0
    national_sum_bounds: tuple[float, float] | None = None
    reconcile_mode: str = "sum"  # "sum" | "pop_weighted"
    cagr_warn_pct: float | None = 10.0
    pp_warn_abs: float | None = None


METRIC_SPECS: dict[str, CensusMetricSpec] = {
    "population": CensusMetricSpec(
        key="population",
        kind="count",
        direction="desc",
        bounds=(1, 50_000_000),
        decimals=0,
        national_sum_bounds=(70_000_000, 130_000_000),
        reconcile_mode="sum",
        cagr_warn_pct=10.0,
    ),
    "households": CensusMetricSpec(
        key="households",
        kind="count",
        direction="desc",
        bounds=(1, 20_000_000),
        decimals=0,
        national_sum_bounds=(20_000_000, 45_000_000),
        reconcile_mode="sum",
        cagr_warn_pct=10.0,
    ),
    "urban_share": CensusMetricSpec(
        key="urban_share",
        kind="rate",
        direction="desc",
        bounds=(0.0, 100.0),
        decimals=1,
        reconcile_mode="pop_weighted",
        cagr_warn_pct=None,
        pp_warn_abs=20.0,
    ),
    "sex_ratio": CensusMetricSpec(
        key="sex_ratio",
        kind="ratio",
        direction="desc",
        bounds=(50.0, 200.0),
        decimals=1,
        reconcile_mode="pop_weighted",
        cagr_warn_pct=None,
        pp_warn_abs=15.0,
    ),
    "median_age": CensusMetricSpec(
        key="median_age",
        kind="age",
        direction="desc",
        bounds=(10.0, 70.0),
        decimals=1,
        reconcile_mode="pop_weighted",
        cagr_warn_pct=None,
        pp_warn_abs=12.0,
    ),
    "literacy_rate": CensusMetricSpec(
        key="literacy_rate",
        kind="rate",
        direction="desc",
        bounds=(0.0, 100.0),
        decimals=1,
        reconcile_mode="pop_weighted",
        cagr_warn_pct=None,
        pp_warn_abs=15.0,
    ),
    "unemployment_rate": CensusMetricSpec(
        key="unemployment_rate",
        kind="rate",
        direction="asc",
        bounds=(0.0, 100.0),
        decimals=1,
        reconcile_mode="pop_weighted",
        cagr_warn_pct=None,
        pp_warn_abs=15.0,
    ),
    "participation_rate": CensusMetricSpec(
        key="participation_rate",
        kind="rate",
        direction="desc",
        bounds=(0.0, 100.0),
        decimals=1,
        reconcile_mode="pop_weighted",
        cagr_warn_pct=None,
        pp_warn_abs=15.0,
    ),
}

VALID_METRICS = tuple(METRIC_SPECS.keys())
DEFAULT_TEMPLATE_PAIRS: tuple[tuple[str, str], ...] = (
    ("province", "population"),
    ("province", "households"),
    ("county", "population"),
)

_DIGIT_TRANS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫/", "01234567890123456789..")
_RANKINGS_PHP_CACHE: dict[str, Any] | None = None


def _load_rankings_php() -> dict[str, Any]:
    global _RANKINGS_PHP_CACHE
    if _RANKINGS_PHP_CACHE is None:
        path = THEME_DATA / "rankings.php"
        parsed = _parse_exported_php(path.read_text(encoding="utf-8"))
        _RANKINGS_PHP_CACHE = parsed if isinstance(parsed, dict) else {}
    return _RANKINGS_PHP_CACHE


@dataclass
class ValidationReport:
    """Outcome of validating a candidate Census 1405 CSV against GeoRegistry & 1395."""

    level: str
    metric: str
    rows_seen: int = 0
    rows_valid: int = 0
    new_counties_filled: int = 0
    boundary_adjusted_count: int = 0
    total_1405: int | float = 0
    total_1395_comparable: int | float = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    cleaned_rows: list[tuple[str, int | float]] = field(default_factory=list)
    rank_deltas: list[dict[str, Any]] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0 and self.rows_valid > 0

    def to_summary_dict(self) -> dict[str, Any]:
        return {
            "schema": "irangeo-census-1405-report/2",
            "ok": self.ok,
            "level": self.level,
            "metric": self.metric,
            "direction": METRIC_SPECS[self.metric].direction,
            "baseline_year": BASELINE_YEAR,
            "census_year": CENSUS_YEAR,
            "methodology_break": METHODOLOGY_BREAK,
            "rows_seen": self.rows_seen,
            "rows_valid": self.rows_valid,
            "new_counties_filled": self.new_counties_filled,
            "boundary_adjusted_count": self.boundary_adjusted_count,
            "total_1405": self.total_1405,
            "total_1395_comparable": self.total_1395_comparable,
            "errors": list(self.errors),
            "warnings": list(self.warnings),
            "rank_deltas": list(self.rank_deltas),
        }


def _competition_ranks(
    values: Mapping[str, int | float],
    *,
    ascending: bool = False,
) -> dict[str, int]:
    """Return 1-based standard competition ranks (tie-safe by geo_id)."""
    if ascending:
        ordered = sorted(values.items(), key=lambda kv: (kv[1], kv[0]))
    else:
        ordered = sorted(values.items(), key=lambda kv: (-kv[1], kv[0]))
    ranks: dict[str, int] = {}
    prev_val: int | float | None = None
    prev_rank = 0
    for idx, (gid, val) in enumerate(ordered, start=1):
        if prev_val is None or val != prev_val:
            prev_rank = idx
            prev_val = val
        ranks[gid] = prev_rank
    return ranks


def _load_baseline_1395(reg: GeoRegistry, level: str, metric: str) -> dict[str, int | float]:
    """Load official 1395 baseline values keyed by geo_id."""
    if metric == "population":
        if level == "province":
            return {p.geo_id: int(p.population_1395) for p in reg.provinces if p.population_1395}
        return {
            c.geo_id: int(c.population_1395)
            for c in reg.counties
            if c.in_census_1395 and not c.is_new and c.population_1395
        }
    if metric == "households" and level == "province":
        csv_path = RAW_DIR / "household_count_1395_province.csv"
        if not csv_path.is_file():
            return {}
        out: dict[str, int | float] = {}
        with csv_path.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                out[row["geo_id"].strip()] = int(float(row["raw_value"].strip()))
        return out

    # Remaining 6 rate/ratio/age metrics live in the verified 1395 theme table.
    rankings = _load_rankings_php()
    bucket_key = "provinces" if level == "province" else "counties"
    bucket = rankings.get(bucket_key, {})
    if not isinstance(bucket, dict):
        return {}
    units = reg.provinces if level == "province" else reg.counties
    by_slug = {u.slug: u for u in units}
    out_rates: dict[str, int | float] = {}
    for slug, row in bucket.items():
        if not isinstance(row, dict) or metric not in row:
            continue
        unit = by_slug.get(str(slug))
        if unit is None:
            continue
        if level == "county" and getattr(unit, "is_new", False):
            continue
        val = row.get(metric)
        if isinstance(val, int | float):
            out_rates[unit.geo_id] = float(val)
    return out_rates


def load_split_map(
    reg: GeoRegistry,
    split_map_path: Path | None = None,
) -> tuple[dict[str, str], list[str]]:
    """Return verified ``{child_new_geo_id: parent_1395_geo_id}`` mappings and any errors.

    Starts from ``covers_slugs`` verified inside ``GeoRegistry`` (currently 2 counties)
    and optionally merges an official ``--split-map`` CSV. Never guesses unmapped rows.
    """
    errors: list[str] = []
    by_gid = {c.geo_id: c for c in reg.counties}
    by_slug = {c.slug: c for c in reg.counties}
    new_ids = {c.geo_id for c in reg.counties if c.is_new}
    base_ids = {c.geo_id for c in reg.counties if c.in_census_1395 and not c.is_new}

    mapping: dict[str, str] = {}
    for county in reg.counties:
        if county.geo_id not in base_ids:
            continue
        for covered_slug in getattr(county, "covers_slugs", ()) or ():
            child = by_slug.get(str(covered_slug))
            if child is not None and child.geo_id in new_ids:
                mapping[child.geo_id] = county.geo_id

    if split_map_path is None:
        return mapping, errors

    if not split_map_path.is_file():
        errors.append(f"Split-map CSV not found: {split_map_path}")
        return mapping, errors

    with split_map_path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for line_no, row in enumerate(reader, start=2):
            cg = (row.get("child_geo_id") or "").strip()
            cs = (row.get("child_slug") or "").strip()
            pg = (row.get("parent_1395_geo_id") or row.get("parent_geo_id") or "").strip()
            ps = (row.get("parent_1395_slug") or row.get("parent_slug") or "").strip()
            if not pg and not ps:
                continue  # blank unfilled row from template
            child = by_gid.get(cg) or by_slug.get(cs)
            parent = by_gid.get(pg) or by_slug.get(ps)
            if child is None or child.geo_id not in new_ids:
                errors.append(
                    f"Split-map line {line_no}: child ({cg!r}/{cs!r}) is not a post-1395 county."
                )
                continue
            if parent is None or parent.geo_id not in base_ids:
                errors.append(
                    f"Split-map line {line_no}: parent ({pg!r}/{ps!r}) is not a 1395 county."
                )
                continue
            if child.geo_id in mapping and mapping[child.geo_id] != parent.geo_id:
                errors.append(
                    f"Split-map line {line_no}: conflicting parent for {child.slug} "
                    f"({mapping[child.geo_id]} vs {parent.geo_id})."
                )
                continue
            mapping[child.geo_id] = parent.geo_id

    return mapping, errors


def reconcile_split_counties(
    values: Mapping[str, int | float],
    spec: CensusMetricSpec,
    split_map: Mapping[str, str],
    *,
    reg: GeoRegistry,
    weights_1405: Mapping[str, float] | None = None,
) -> tuple[dict[str, int | float], dict[str, list[str]], list[str]]:
    """Roll mapped post-1395 counties back into their 1395 parent for apples-to-apples deltas.

    Returns ``(adjusted_values_by_gid, merged_children_slugs_by_parent_gid, warnings)``.
    """
    by_gid = {c.geo_id: c for c in reg.counties}
    new_ids = {c.geo_id for c in reg.counties if c.is_new}
    warnings: list[str] = []

    children_by_parent: dict[str, list[str]] = {}
    for child_gid in sorted(values):
        if child_gid not in new_ids:
            continue
        parent_gid = split_map.get(child_gid)
        if parent_gid is None:
            continue
        if parent_gid not in values:
            warnings.append(
                f"Mapped child {by_gid[child_gid].slug} present without parent {parent_gid}."
            )
            continue
        children_by_parent.setdefault(parent_gid, []).append(child_gid)

    unmapped = sorted(gid for gid in values if gid in new_ids and gid not in split_map)
    if unmapped:
        sample = ", ".join(by_gid[g].slug for g in unmapped[:5])
        warnings.append(
            f"{len(unmapped)} post-1395 counties have no verified parent mapping "
            f"(pass --split-map CSV; e.g. {sample})."
        )

    adjusted: dict[str, int | float] = dict(values)
    merged_slugs: dict[str, list[str]] = {}
    for parent_gid, child_gids in sorted(children_by_parent.items()):
        if spec.reconcile_mode == "sum":
            total = values[parent_gid] + sum(values[c] for c in child_gids)
            adjusted[parent_gid] = int(total) if spec.kind == "count" else round(float(total), 4)
            merged_slugs[parent_gid] = [by_gid[c].slug for c in child_gids]
        elif weights_1405 is not None and all(
            g in weights_1405 and weights_1405[g] > 0 for g in (parent_gid, *child_gids)
        ):
            group = (parent_gid, *child_gids)
            w_sum = sum(weights_1405[g] for g in group)
            w_val = sum(float(values[g]) * weights_1405[g] for g in group) / w_sum
            adjusted[parent_gid] = round(w_val, spec.decimals or 2)
            merged_slugs[parent_gid] = [by_gid[c].slug for c in child_gids]
        else:
            warnings.append(
                f"Cannot population-weight reconcile {by_gid[parent_gid].slug} for "
                f"{spec.key} without 1405 population weights; keeping raw value."
            )

    return adjusted, merged_slugs, warnings


def compute_derived_metrics(
    population_1405: Mapping[str, int | float],
    *,
    households_1405: Mapping[str, int | float] | None = None,
    level: str = "province",
    reg: GeoRegistry | None = None,
) -> dict[str, dict[str, float]]:
    """Compute derived Census 1405 indicators strictly from verified inputs."""
    registry = reg or GeoRegistry.load()
    units = registry.provinces if level == "province" else registry.counties
    by_gid = {u.geo_id: u for u in units}
    total_pop = float(sum(population_1405.values()))

    share: dict[str, float] = {}
    density: dict[str, float] = {}
    hh_size: dict[str, float] = {}
    growth_cagr: dict[str, float] = {}

    for gid, pop_raw in sorted(population_1405.items()):
        pop = float(pop_raw)
        unit = by_gid.get(gid)
        if unit is None or pop <= 0:
            continue
        if total_pop > 0:
            share[gid] = round((pop / total_pop) * 100.0, 2)
        area = getattr(unit, "area_km2", None)
        if isinstance(area, int | float) and area > 0:
            density[gid] = round(pop / float(area), 2)
        if households_1405 and gid in households_1405 and float(households_1405[gid]) > 0:
            hh_size[gid] = round(pop / float(households_1405[gid]), 2)
        base_pop = getattr(unit, "population_1395", None)
        if (
            isinstance(base_pop, int | float)
            and base_pop > 0
            and not getattr(unit, "is_new", False)
        ):
            growth_cagr[gid] = round(
                (math.pow(pop / float(base_pop), 1.0 / YEARS_SPAN) - 1.0) * 100.0, 3
            )

    return {
        "population_share": share,
        "population_density": density,
        "household_size": hh_size,
        "population_growth_1395_1405": growth_cagr,
    }


def write_templates(
    out_dir: Path,
    reg: GeoRegistry | None = None,
    *,
    all_metrics: bool = False,
) -> list[Path]:
    """Write blank UTF-8-SIG templates (default 3 core files, or all 8 metrics + split map)."""
    registry = reg or GeoRegistry.load()
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    pairs = (
        tuple((lv, mk) for lv in VALID_LEVELS for mk in VALID_METRICS)
        if all_metrics
        else DEFAULT_TEMPLATE_PAIRS
    )

    for level, metric in pairs:
        units = (
            sorted(registry.provinces, key=lambda u: u.geo_id)
            if level == "province"
            else sorted(registry.counties, key=lambda u: u.geo_id)
        )
        path = out_dir / f"{metric}_{CENSUS_YEAR}_{level}.template.csv"
        with path.open("w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.writer(fh, lineterminator="\n")
            writer.writerow(TEMPLATE_COLUMNS)
            for u in units:
                is_new = "1" if (level == "county" and getattr(u, "is_new", False)) else "0"
                writer.writerow([u.geo_id, u.slug, u.name_fa, is_new, "", ""])
        written.append(path)

    if all_metrics:
        verified_map, _ = load_split_map(registry)
        by_gid = {c.geo_id: c for c in registry.counties}
        split_path = out_dir / f"split_counties_{BASELINE_YEAR}_to_{CENSUS_YEAR}.template.csv"
        with split_path.open("w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.writer(fh, lineterminator="\n")
            writer.writerow(SPLIT_TEMPLATE_COLUMNS)
            for c in sorted(registry.counties, key=lambda u: u.geo_id):
                if not c.is_new:
                    continue
                pg = verified_map.get(c.geo_id, "")
                ps = by_gid[pg].slug if pg else ""
                status = "verified_registry" if pg else "pending_official_table"
                writer.writerow(
                    [c.geo_id, c.slug, c.name_fa, c.province_slug or "", pg, ps, status, ""]
                )
        written.append(split_path)

    return written


def _parse_int_strict(raw: str) -> int | None:
    cleaned = raw.strip().replace(",", "").replace("٬", "").replace("_", "")
    if not cleaned:
        return None
    cleaned = cleaned.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))
    if not cleaned.isdigit():
        return None
    val = int(cleaned)
    return val if val > 0 else None


def _parse_value_strict(raw: str, spec: CensusMetricSpec) -> int | float | None:
    if spec.kind == "count":
        val = _parse_int_strict(raw)
        if val is None:
            return None
        return val if spec.bounds[0] <= val <= spec.bounds[1] else None

    cleaned = raw.strip().replace("%", "").replace("٪", "").replace(" ", "")
    if not cleaned:
        return None
    cleaned = cleaned.translate(_DIGIT_TRANS)
    if not re.fullmatch(r"\d+(?:\.\d{1,3})?", cleaned):
        return None
    fval = float(cleaned)
    if not (spec.bounds[0] <= fval <= spec.bounds[1]):
        return None
    return round(fval, spec.decimals or 2)


def validate_csv(
    csv_path: Path,
    level: str,
    metric: str,
    *,
    allow_coded_only: bool = False,
    split_map_path: Path | None = None,
    reconcile_splits: bool = False,
    weights_1405: Mapping[str, float] | None = None,
    reg: GeoRegistry | None = None,
) -> ValidationReport:
    """Strictly validate a candidate Census 1405 CSV against GeoRegistry & 1395 baseline."""
    if level not in VALID_LEVELS:
        raise ValueError(f"Unsupported level {level!r}; expected {VALID_LEVELS}")
    if metric not in METRIC_SPECS:
        raise ValueError(f"Unsupported metric {metric!r}; expected {VALID_METRICS}")

    spec = METRIC_SPECS[metric]
    registry = reg or GeoRegistry.load()
    report = ValidationReport(level=level, metric=metric)

    units = registry.provinces if level == "province" else registry.counties
    by_geo_id = {u.geo_id: u for u in units}
    by_slug = {u.slug: u for u in units}
    seen_ids: set[str] = set()
    values: dict[str, int | float] = {}

    if not csv_path.is_file():
        report.errors.append(f"Input CSV not found: {csv_path}")
        return report

    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames or "raw_value" not in reader.fieldnames:
            report.errors.append("CSV must contain a 'raw_value' header column.")
            return report
        if "geo_id" not in reader.fieldnames and "slug" not in reader.fieldnames:
            report.errors.append("CSV must contain a 'geo_id' or 'slug' column.")
            return report

        for line_no, row in enumerate(reader, start=2):
            report.rows_seen += 1
            gid = (row.get("geo_id") or "").strip()
            slug = (row.get("slug") or "").strip()
            raw_str = (row.get("raw_value") or "").strip()

            unit = by_geo_id.get(gid) or by_slug.get(slug)
            if unit is None:
                report.errors.append(
                    f"Line {line_no}: unknown {level} (geo_id={gid!r}, slug={slug!r})."
                )
                continue
            if gid and slug and unit.slug != slug:
                report.errors.append(
                    f"Line {line_no}: geo_id {gid} resolves to {unit.slug!r}, not {slug!r}."
                )
                continue
            if unit.geo_id in seen_ids:
                report.errors.append(
                    f"Line {line_no}: duplicate {level} {unit.geo_id} ({unit.slug})."
                )
                continue
            seen_ids.add(unit.geo_id)

            is_new = level == "county" and getattr(unit, "is_new", False)
            if raw_str == "" and is_new and allow_coded_only:
                continue

            parsed = _parse_value_strict(raw_str, spec)
            if parsed is None:
                report.errors.append(
                    f"Line {line_no}: invalid {spec.kind} raw_value {raw_str!r} "
                    f"for {unit.slug} (expected within {spec.bounds})."
                )
                continue

            values[unit.geo_id] = parsed
            if is_new:
                report.new_counties_filled += 1

    # Coverage checks.
    if level == "province":
        missing = sorted(set(by_geo_id) - set(values))
        if len(values) != PROVINCE_COUNT or missing:
            report.errors.append(
                f"Expected {PROVINCE_COUNT} provinces, got {len(values)} (missing: {missing[:5]})."
            )
    else:
        coded_ids = {c.geo_id for c in registry.counties if c.in_census_1395 and not c.is_new}
        all_ids = set(by_geo_id)
        missing_coded = sorted(coded_ids - set(values))
        if missing_coded:
            report.errors.append(
                f"Missing {len(missing_coded)}/{CENSUS_1395_COUNTY_COUNT} baseline 1395 "
                f"coded counties (first 5: {missing_coded[:5]})."
            )
        missing_new = sorted((all_ids - coded_ids) - set(values))
        if missing_new and not allow_coded_only:
            report.errors.append(
                f"Missing {len(missing_new)} post-1395 new counties "
                f"(pass --allow-coded-only for interim runs; first 5: {missing_new[:5]})."
            )

    report.rows_valid = len(values)
    report.cleaned_rows = sorted(values.items(), key=lambda kv: kv[0])
    if spec.kind == "count":
        report.total_1405 = int(sum(values.values()))
        if (
            spec.national_sum_bounds is not None
            and level == "province"
            and len(values) == PROVINCE_COUNT
        ):
            lo, hi = spec.national_sum_bounds
            if not (lo <= report.total_1405 <= hi):
                report.errors.append(
                    f"National {metric} sum {report.total_1405:,} "
                    f"is outside sanity range [{int(lo):,}, {int(hi):,}]."
                )
    elif values:
        report.total_1405 = round(sum(float(v) for v in values.values()) / len(values), 2)

    # Optional split-county reconciliation for apples-to-apples 1395→1405 deltas.
    values_for_delta: Mapping[str, int | float] = values
    merged_children: dict[str, list[str]] = {}
    if level == "county" and (reconcile_splits or split_map_path is not None):
        split_map, split_errors = load_split_map(registry, split_map_path)
        report.errors.extend(split_errors)
        if not split_errors:
            values_for_delta, merged_children, split_warns = reconcile_split_counties(
                values, spec, split_map, reg=registry, weights_1405=weights_1405
            )
            report.warnings.extend(split_warns)
            report.boundary_adjusted_count = len(merged_children)

    # Compare against 1395 baseline and compute direction-aware 10-year rank deltas.
    base_1395 = _load_baseline_1395(registry, level, metric)
    comparable_ids = sorted(set(values_for_delta) & set(base_1395))
    if comparable_ids:
        sub_1395 = {gid: base_1395[gid] for gid in comparable_ids}
        sub_1405 = {gid: values_for_delta[gid] for gid in comparable_ids}
        if spec.kind == "count":
            report.total_1395_comparable = int(sum(sub_1395.values()))
        else:
            report.total_1395_comparable = round(
                sum(float(v) for v in sub_1395.values()) / len(sub_1395), 2
            )
        asc = spec.direction == "asc"
        ranks_1395 = _competition_ranks(sub_1395, ascending=asc)
        ranks_1405 = _competition_ranks(sub_1405, ascending=asc)

        deltas: list[dict[str, Any]] = []
        for gid in comparable_ids:
            u = by_geo_id[gid]
            v0 = sub_1395[gid]
            v1 = sub_1405[gid]
            abs_change = (v1 - v0) if spec.kind == "count" else round(float(v1) - float(v0), 2)
            pct_change = ((float(v1) - float(v0)) / float(v0)) * 100.0 if v0 else 0.0
            cagr_pct = (
                (math.pow(float(v1) / float(v0), 1.0 / YEARS_SPAN) - 1.0) * 100.0
                if (v0 > 0 and v1 > 0)
                else 0.0
            )
            r0 = ranks_1395[gid]
            r1 = ranks_1405[gid]
            rdelta = r0 - r1  # positive = improved rank (moved closer to #1)

            if spec.cagr_warn_pct is not None and abs(cagr_pct) > spec.cagr_warn_pct:
                report.warnings.append(
                    f"Outlier CAGR {cagr_pct:+.2f}%/yr for {u.slug} ({v0:,} → {v1:,}); "
                    "verify boundary split or typo."
                )
            if spec.pp_warn_abs is not None and abs(float(abs_change)) > spec.pp_warn_abs:
                report.warnings.append(
                    f"Large shift {abs_change:+.2f} for {u.slug} ({metric}: {v0} → {v1}); verify."
                )

            entry: dict[str, Any] = {
                "geo_id": gid,
                "slug": u.slug,
                "name_fa": u.name_fa,
                "value_1395": v0,
                "value_1405": v1,
                "abs_change": abs_change,
                "pct_change": round(pct_change, 2),
                "cagr_pct": round(cagr_pct, 3),
                "rank_1395": r0,
                "rank_1405": r1,
                "rank_delta": rdelta,
                "methodology_break": METHODOLOGY_BREAK,
            }
            if gid in merged_children:
                entry["boundary_adjusted"] = True
                entry["raw_value_1405"] = values[gid]
                entry["merged_children"] = merged_children[gid]
            deltas.append(entry)
        report.rank_deltas = deltas

    return report


def apply_report(
    report: ValidationReport,
    *,
    raw_dir: Path = RAW_DIR,
    out_dir: Path = DATA_OUT_DIR,
    confidence: str = "A",
) -> tuple[Path, Path]:
    """Write validated 1405 raw CSV and rank-delta JSON (refuses if report.ok is False)."""
    if not report.ok:
        raise RuntimeError(f"Refusing to apply invalid Census 1405 report: {report.errors}")

    raw_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    raw_path = raw_dir / f"{report.metric}_{CENSUS_YEAR}_{report.level}.csv"
    with raw_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(OUT_COLUMNS)
        for gid, val in report.cleaned_rows:
            writer.writerow([gid, str(val), "", str(CENSUS_YEAR), confidence, METHODOLOGY_BREAK])

    delta_path = (
        out_dir / f"rank_delta_{BASELINE_YEAR}_{CENSUS_YEAR}_{report.metric}_{report.level}.json"
    )
    rows_by_slug = {
        str(r["slug"]): {
            "prev": r["rank_1395"],
            "now": r["rank_1405"],
            "delta": r["rank_delta"],
            "prev_val": r["value_1395"],
            "now_val": r["value_1405"],
            "methodology_break": r["methodology_break"],
            "boundary_adjusted": bool(r.get("boundary_adjusted", False)),
            "merged_children": list(r.get("merged_children", [])),
        }
        for r in report.rank_deltas
    }
    payload = {
        "schema": "irangeo-rank-delta/2",
        "level": report.level,
        "metric": report.metric,
        "direction": METRIC_SPECS[report.metric].direction,
        "from_year": BASELINE_YEAR,
        "to_year": CENSUS_YEAR,
        "prev_label": "۱۳۹۵",
        "now_label": "۱۴۰۵",
        "methodology_break": METHODOLOGY_BREAK,
        "comparable_count": len(report.rank_deltas),
        "boundary_adjusted_count": report.boundary_adjusted_count,
        "total_1395_comparable": report.total_1395_comparable,
        "total_1405": report.total_1405,
        "rows": report.rank_deltas,
        "rows_by_slug": rows_by_slug,
    }
    delta_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return raw_path, delta_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Census 1405 ingestion & validation harness.")
    parser.add_argument("--template", type=Path, help="Directory to write blank CSV templates.")
    parser.add_argument(
        "--all-metrics",
        action="store_true",
        help="With --template, emit all 8 metrics x 2 levels plus the split-counties template.",
    )
    parser.add_argument("--validate", type=Path, help="Candidate Census 1405 CSV to validate.")
    parser.add_argument("--level", choices=VALID_LEVELS, help="Geographic level for --validate.")
    parser.add_argument("--metric", choices=VALID_METRICS, help="Metric name for --validate.")
    parser.add_argument(
        "--allow-coded-only",
        action="store_true",
        help="Allow county CSVs covering only the 429 coded 1395 counties (skipping 54 new).",
    )
    parser.add_argument(
        "--split-map",
        type=Path,
        help="Official CSV mapping post-1395 child counties to their 1395 parent county.",
    )
    parser.add_argument(
        "--reconcile-splits",
        action="store_true",
        help="Roll mapped post-1395 counties into their 1395 parent for rank_delta comparison.",
    )
    parser.add_argument(
        "--weights-csv",
        type=Path,
        help="Optional 1405 population CSV used for population-weighted rate reconciliation.",
    )
    parser.add_argument(
        "--households-csv",
        type=Path,
        help="Optional validated 1405 households CSV (with --compute-derived).",
    )
    parser.add_argument(
        "--compute-derived",
        action="store_true",
        help="When validating population, also compute derived indicators (share/density/hh/CAGR).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Validate and print summary only.")
    parser.add_argument(
        "--apply", action="store_true", help="Write raw CSV & rank_delta JSON if valid."
    )
    parser.add_argument("--json-out", type=Path, help="Optional path to save full JSON report.")
    args = parser.parse_args(argv)

    if args.template:
        paths = write_templates(args.template, all_metrics=args.all_metrics)
        for p in paths:
            print(f"wrote {p}")
        return 0

    if not args.validate:
        parser.print_help()
        return 2
    if not args.level or not args.metric:
        parser.error("--validate requires --level and --metric")
    if args.apply and args.dry_run:
        parser.error("Choose either --dry-run or --apply, not both")

    weights_1405: dict[str, float] | None = None
    if args.weights_csv:
        w_rep = validate_csv(
            args.weights_csv,
            args.level,
            "population",
            allow_coded_only=args.allow_coded_only,
        )
        if not w_rep.ok:
            print(f"ERROR: invalid --weights-csv: {w_rep.errors}", file=sys.stderr)
            return 1
        weights_1405 = {gid: float(val) for gid, val in w_rep.cleaned_rows}

    report = validate_csv(
        args.validate,
        args.level,
        args.metric,
        allow_coded_only=args.allow_coded_only,
        split_map_path=args.split_map,
        reconcile_splits=args.reconcile_splits,
        weights_1405=weights_1405,
    )

    summary = report.to_summary_dict()
    if args.compute_derived and args.metric == "population" and report.ok:
        pop_map = dict(report.cleaned_rows)
        hh_map: dict[str, int | float] | None = None
        if args.households_csv:
            hh_rep = validate_csv(
                args.households_csv,
                args.level,
                "households",
                allow_coded_only=args.allow_coded_only,
            )
            if not hh_rep.ok:
                print(f"ERROR: invalid --households-csv: {hh_rep.errors}", file=sys.stderr)
                return 1
            hh_map = dict(hh_rep.cleaned_rows)
        summary["derived_metrics"] = compute_derived_metrics(
            pop_map, households_1405=hh_map, level=args.level
        )

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    status = "OK" if report.ok else "FAIL"
    print(
        f"[{status}] census-1405 {report.level}/{report.metric}: "
        f"valid={report.rows_valid}/{report.rows_seen} "
        f"new_filled={report.new_counties_filled} "
        f"boundary_adj={report.boundary_adjusted_count} "
        f"total_1405={report.total_1405} "
        f"errors={len(report.errors)} warnings={len(report.warnings)}"
    )
    for err in report.errors:
        print(f"  ERROR: {err}", file=sys.stderr)
    for warn in report.warnings[:15]:
        print(f"  WARN:  {warn}")

    if not report.ok:
        return 1

    if args.apply:
        raw_path, delta_path = apply_report(report)
        print(f"applied raw CSV:  {raw_path}")
        print(f"applied deltas:   {delta_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

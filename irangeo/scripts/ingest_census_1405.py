"""Census 1405 (register-based, SCI) ingestion & validation harness (v2 Phase 10 prep).

This module prepares the deterministic pipeline for the 1405 General Population and
Housing Census without inventing or publishing any preliminary figures. Once the
Statistical Centre of Iran (SCI) publishes official tables (expected late Bahman /
early Esfand 1405 for the 31 provinces, and early 1406 for all 483 counties including
the 54 post-1395 counties), operators run:

    1. Generate blank CSV templates:
       python3 -m irangeo ingest-census-1405 --template /tmp/census1405

    2. Fill ``raw_value`` from official SCI tables and run strict dry-run validation:
       python3 -m irangeo ingest-census-1405 \
           --validate /tmp/census1405/population_1405_province.csv \
           --level province --metric population --dry-run

    3. After reviewing warnings (especially ``|CAGR| > 10%`` or methodology-break notes),
       apply to ``irangeo/raw/`` and write ``rank_delta_1395_1405_*.json``:
       python3 -m irangeo ingest-census-1405 \
           --validate ... --level province --metric population --apply

Every output flags ``methodology_break = "1405_register_based_vs_1395_traditional"`` so
downstream UI and methodology copy never treat a 1395→1405 shift as an identical-method
enumeration change.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..registry import CENSUS_1395_COUNTY_COUNT, PROVINCE_COUNT, GeoRegistry

REPO_ROOT = Path(__file__).resolve().parents[2]
IRANGEO_DIR = REPO_ROOT / "irangeo"
RAW_DIR = IRANGEO_DIR / "raw"
DATA_OUT_DIR = IRANGEO_DIR / "data" / "out"

METHODOLOGY_BREAK = "1405_register_based_vs_1395_traditional"
CENSUS_YEAR = 1405
BASELINE_YEAR = 1395
YEARS_SPAN = CENSUS_YEAR - BASELINE_YEAR
VALID_LEVELS = ("province", "county")
VALID_METRICS = ("population", "households")
TEMPLATE_COLUMNS = ("geo_id", "slug", "name_fa", "is_new_county", "raw_value", "source_ref")
OUT_COLUMNS = ("geo_id", "raw_value", "denominator", "year", "confidence", "methodology_break")


@dataclass
class ValidationReport:
    """Outcome of validating a candidate Census 1405 CSV against GeoRegistry & 1395."""

    level: str
    metric: str
    rows_seen: int = 0
    rows_valid: int = 0
    new_counties_filled: int = 0
    total_1405: int = 0
    total_1395_comparable: int = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    cleaned_rows: list[tuple[str, int]] = field(default_factory=list)
    rank_deltas: list[dict[str, Any]] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0 and self.rows_valid > 0

    def to_summary_dict(self) -> dict[str, Any]:
        return {
            "schema": "irangeo-census-1405-report/1",
            "ok": self.ok,
            "level": self.level,
            "metric": self.metric,
            "baseline_year": BASELINE_YEAR,
            "census_year": CENSUS_YEAR,
            "methodology_break": METHODOLOGY_BREAK,
            "rows_seen": self.rows_seen,
            "rows_valid": self.rows_valid,
            "new_counties_filled": self.new_counties_filled,
            "total_1405": self.total_1405,
            "total_1395_comparable": self.total_1395_comparable,
            "errors": list(self.errors),
            "warnings": list(self.warnings),
            "rank_deltas": list(self.rank_deltas),
        }


def _competition_ranks(values: dict[str, int]) -> dict[str, int]:
    """Return 1-based standard competition ranks (descending, tie-safe by geo_id)."""
    ordered = sorted(values.items(), key=lambda kv: (-kv[1], kv[0]))
    ranks: dict[str, int] = {}
    prev_val: int | None = None
    prev_rank = 0
    for idx, (gid, val) in enumerate(ordered, start=1):
        if prev_val is None or val != prev_val:
            prev_rank = idx
            prev_val = val
        ranks[gid] = prev_rank
    return ranks


def _load_baseline_1395(reg: GeoRegistry, level: str, metric: str) -> dict[str, int]:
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
        out: dict[str, int] = {}
        with csv_path.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                out[row["geo_id"].strip()] = int(float(row["raw_value"].strip()))
        return out
    return {}


def write_templates(out_dir: Path, reg: GeoRegistry | None = None) -> list[Path]:
    """Write blank UTF-8-SIG templates for 31 provinces and 483 counties."""
    registry = reg or GeoRegistry.load()
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    for level in VALID_LEVELS:
        units = (
            sorted(registry.provinces, key=lambda u: u.geo_id)
            if level == "province"
            else sorted(registry.counties, key=lambda u: u.geo_id)
        )
        for metric in VALID_METRICS:
            if level == "county" and metric == "households":
                continue
            path = out_dir / f"{metric}_{CENSUS_YEAR}_{level}.template.csv"
            with path.open("w", encoding="utf-8-sig", newline="") as fh:
                writer = csv.writer(fh, lineterminator="\n")
                writer.writerow(TEMPLATE_COLUMNS)
                for u in units:
                    is_new = "1" if (level == "county" and getattr(u, "is_new", False)) else "0"
                    writer.writerow([u.geo_id, u.slug, u.name_fa, is_new, "", ""])
            written.append(path)
    return written


def _parse_int_strict(raw: str) -> int | None:
    cleaned = raw.strip().replace(",", "").replace("٬", "").replace("_", "")
    if not cleaned:
        return None
    # Convert Persian/Arabic-Indic digits if pasted straight from an SCI table.
    trans = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
    cleaned = cleaned.translate(trans)
    if not cleaned.isdigit():
        return None
    val = int(cleaned)
    return val if val > 0 else None


def validate_csv(
    csv_path: Path,
    level: str,
    metric: str,
    *,
    allow_coded_only: bool = False,
    reg: GeoRegistry | None = None,
) -> ValidationReport:
    """Strictly validate a candidate Census 1405 CSV against GeoRegistry & 1395 baseline."""
    if level not in VALID_LEVELS:
        raise ValueError(f"Unsupported level {level!r}; expected {VALID_LEVELS}")
    if metric not in VALID_METRICS:
        raise ValueError(f"Unsupported metric {metric!r}; expected {VALID_METRICS}")

    registry = reg or GeoRegistry.load()
    report = ValidationReport(level=level, metric=metric)

    units = registry.provinces if level == "province" else registry.counties
    by_geo_id = {u.geo_id: u for u in units}
    by_slug = {u.slug: u for u in units}
    seen_ids: set[str] = set()
    values: dict[str, int] = {}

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

            parsed = _parse_int_strict(raw_str)
            if parsed is None:
                report.errors.append(
                    f"Line {line_no}: invalid positive integer "
                    f"raw_value {raw_str!r} for {unit.slug}."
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
    report.total_1405 = sum(values.values())
    report.cleaned_rows = sorted(values.items(), key=lambda kv: kv[0])

    # Plausibility bounds for national Iran totals (catches missing zeros / unit typos).
    if metric == "population" and level == "province" and len(values) == PROVINCE_COUNT:
        if not (70_000_000 <= report.total_1405 <= 130_000_000):
            report.errors.append(
                f"National population sum {report.total_1405:,} "
                "is outside sanity range [70M, 130M]."
            )
    if metric == "households" and level == "province" and len(values) == PROVINCE_COUNT:
        if not (20_000_000 <= report.total_1405 <= 45_000_000):
            report.errors.append(
                f"National households sum {report.total_1405:,} is outside sanity range [20M, 45M]."
            )

    # Compare against 1395 baseline and compute 10-year rank deltas on comparable cohort.
    base_1395 = _load_baseline_1395(registry, level, metric)
    comparable_ids = sorted(set(values) & set(base_1395))
    if comparable_ids:
        sub_1395 = {gid: base_1395[gid] for gid in comparable_ids}
        sub_1405 = {gid: values[gid] for gid in comparable_ids}
        report.total_1395_comparable = sum(sub_1395.values())
        ranks_1395 = _competition_ranks(sub_1395)
        ranks_1405 = _competition_ranks(sub_1405)

        deltas: list[dict[str, Any]] = []
        for gid in comparable_ids:
            u = by_geo_id[gid]
            v0 = sub_1395[gid]
            v1 = sub_1405[gid]
            cagr_pct = (math.pow(v1 / v0, 1.0 / YEARS_SPAN) - 1.0) * 100.0
            pct_change = ((v1 - v0) / v0) * 100.0
            r0 = ranks_1395[gid]
            r1 = ranks_1405[gid]
            rdelta = r0 - r1  # positive = improved rank (moved closer to #1)
            if abs(cagr_pct) > 10.0:
                report.warnings.append(
                    f"Outlier CAGR {cagr_pct:+.2f}%/yr for {u.slug} ({v0:,} → {v1:,}); "
                    "verify boundary split or typo."
                )
            deltas.append(
                {
                    "geo_id": gid,
                    "slug": u.slug,
                    "name_fa": u.name_fa,
                    "value_1395": v0,
                    "value_1405": v1,
                    "abs_change": v1 - v0,
                    "pct_change": round(pct_change, 2),
                    "cagr_pct": round(cagr_pct, 3),
                    "rank_1395": r0,
                    "rank_1405": r1,
                    "rank_delta": rdelta,
                    "methodology_break": METHODOLOGY_BREAK,
                }
            )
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
    payload = {
        "schema": "irangeo-rank-delta/1",
        "level": report.level,
        "metric": report.metric,
        "from_year": BASELINE_YEAR,
        "to_year": CENSUS_YEAR,
        "methodology_break": METHODOLOGY_BREAK,
        "comparable_count": len(report.rank_deltas),
        "total_1395_comparable": report.total_1395_comparable,
        "total_1405": report.total_1405,
        "rows": report.rank_deltas,
    }
    delta_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return raw_path, delta_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Census 1405 ingestion & validation harness.")
    parser.add_argument("--template", type=Path, help="Directory to write blank CSV templates.")
    parser.add_argument("--validate", type=Path, help="Candidate Census 1405 CSV to validate.")
    parser.add_argument("--level", choices=VALID_LEVELS, help="Geographic level for --validate.")
    parser.add_argument("--metric", choices=VALID_METRICS, help="Metric name for --validate.")
    parser.add_argument(
        "--allow-coded-only",
        action="store_true",
        help="Allow county CSVs covering only the 429 coded 1395 counties (skipping 54 new).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Validate and print summary only.")
    parser.add_argument(
        "--apply", action="store_true", help="Write raw CSV & rank_delta JSON if valid."
    )
    parser.add_argument("--json-out", type=Path, help="Optional path to save full JSON report.")
    args = parser.parse_args(argv)

    if args.template:
        paths = write_templates(args.template)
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

    report = validate_csv(
        args.validate,
        args.level,
        args.metric,
        allow_coded_only=args.allow_coded_only,
    )
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(
            json.dumps(report.to_summary_dict(), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    status = "OK" if report.ok else "FAIL"
    print(
        f"[{status}] census-1405 {report.level}/{report.metric}: "
        f"valid={report.rows_valid}/{report.rows_seen} "
        f"new_filled={report.new_counties_filled} total_1405={report.total_1405:,} "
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

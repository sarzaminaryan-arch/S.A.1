"""CLI for ranking a metric from CSV input into deterministic JSON/CSV output.

Usage:
    python3 -m irangeo rank --spec lfs_unemployment --level province \
        --input irangeo/raw/lfs_unemployment_1405_q2.csv \
        --out irangeo/data/out/lfs_unemployment_province.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ..engine import (
    EngineValidationError,
    aggregate_provinces,
    load_observations_csv,
    rank_metric,
    write_ranking_csv,
    write_ranking_json,
)
from ..registry import GeoRegistry
from ..specs import SPECS_DIR, VALID_LEVELS, VALID_NORMALIZATIONS, SpecValidationError, load_spec


def _resolve_spec_path(spec_arg: str) -> Path:
    candidate = Path(spec_arg)
    if candidate.is_file():
        return candidate
    if not spec_arg.endswith(".yaml"):
        candidate = SPECS_DIR / f"{spec_arg}.yaml"
    else:
        candidate = SPECS_DIR / spec_arg
    if candidate.is_file():
        return candidate
    raise FileNotFoundError(f"Metric spec not found: {spec_arg!r}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="irangeo rank",
        description="Compute deterministic ranks and 0..100 scores for one metric.",
    )
    parser.add_argument("--spec", required=True, help="Metric key (e.g. population) or YAML path.")
    parser.add_argument("--level", required=True, choices=sorted(VALID_LEVELS))
    parser.add_argument("--input", required=True, type=Path, help="Input UTF-8 CSV file.")
    parser.add_argument("--out", required=True, type=Path, help="Output JSON path.")
    parser.add_argument("--csv-out", type=Path, default=None, help="Optional output CSV path.")
    parser.add_argument("--method", choices=sorted(VALID_NORMALIZATIONS), default=None)
    parser.add_argument("--target", type=float, default=None, help="Target value (method=target).")
    parser.add_argument(
        "--reference-year", type=int, default=None, help="Reference year (method=year_age)."
    )
    parser.add_argument("--winsor-low", type=float, default=None)
    parser.add_argument("--winsor-high", type=float, default=None)
    parser.add_argument(
        "--aggregate-provinces",
        action="store_true",
        help=(
            "Input CSV contains county rows; aggregate raw totals to provinces "
            "(requires level=province)."
        ),
    )
    parser.add_argument(
        "--precomputed",
        action="store_true",
        help="Treat raw_value as already computed (skip per_capita/density division).",
    )
    parser.add_argument(
        "--strict-coverage",
        action="store_true",
        help="Exit non-zero if ranked coverage falls below spec.min_coverage.",
    )
    args = parser.parse_args(argv)

    try:
        spec = load_spec(_resolve_spec_path(args.spec))
        registry = GeoRegistry.load()
        observations = load_observations_csv(args.input)
        if args.aggregate_provinces:
            if args.level != "province":
                raise EngineValidationError("--aggregate-provinces requires --level province")
            observations = aggregate_provinces(registry, observations, spec)
        result = rank_metric(
            registry,
            spec,
            observations,
            level=args.level,
            method=args.method,
            target_value=args.target,
            reference_year=args.reference_year,
            winsor_low=args.winsor_low,
            winsor_high=args.winsor_high,
            fail_on_low_coverage=args.strict_coverage,
            precomputed_values=args.precomputed,
        )
    except (FileNotFoundError, SpecValidationError, EngineValidationError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    write_ranking_json(result, args.out)
    if args.csv_out is not None:
        write_ranking_csv(result, args.csv_out)

    s = result.summary
    print(
        f"OK: {spec.key} ({args.level}, {result.method}) — "
        f"{s['n_ranked']}/{s['n_universe']} ranked "
        f"(coverage {s['coverage_ratio']:.1%}, publishable={s['publishable']}) -> {args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

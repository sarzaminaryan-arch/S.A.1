"""Pure-Python ranking and scoring engine (Phase 1)."""

from __future__ import annotations

from .ranking import (
    SCHEMA_VERSION,
    EngineValidationError,
    RankedRow,
    RankingResult,
    RawObservation,
    aggregate_provinces,
    format_ranking_json,
    load_observations_csv,
    rank_metric,
    write_ranking_csv,
    write_ranking_json,
)
from .scoring import (
    VALID_NORMALIZATIONS,
    assign_band_and_stars,
    assign_tier,
    linear_percentile,
    mad_outlier_flags,
    normalize_scores,
)

__all__ = [
    "SCHEMA_VERSION",
    "VALID_NORMALIZATIONS",
    "EngineValidationError",
    "RankedRow",
    "RankingResult",
    "RawObservation",
    "aggregate_provinces",
    "assign_band_and_stars",
    "assign_tier",
    "format_ranking_json",
    "linear_percentile",
    "load_observations_csv",
    "mad_outlier_flags",
    "normalize_scores",
    "rank_metric",
    "write_ranking_csv",
    "write_ranking_json",
]

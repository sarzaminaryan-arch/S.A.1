"""Pure-Python 0..100 normalization methods, tiers, bands, and MAD outliers.

Implements the five roadmap Phase 1 methods (``percentile``, ``log_minmax``,
``winsor_minmax``, ``target``, ``year_age``) merged from source docs 01, 03,
06, 11, and 12 — with zero third-party dependencies (DEC-20261218-01).
"""

from __future__ import annotations

import math
from statistics import median

from ..specs import VALID_DIRECTIONS, VALID_NORMALIZATIONS

TIER_SPECS: tuple[tuple[float, str, str], ...] = (
    (0.01, "top1", "برترین ۱٪"),
    (0.05, "top5", "برترین ۵٪"),
    (0.20, "top20", "برترین ۲۰٪"),
    (0.80, "mid", "میانه"),
    (1.01, "low", "پایینی‌ها"),
)

BAND_SPECS: tuple[tuple[float, int, str], ...] = (
    (90.0, 5, "سرآمد ملی"),
    (75.0, 4, "قوی"),
    (60.0, 3, "بالای میانگین"),
    (40.0, 2, "متوسط"),
    (-1.0, 1, "ضعیف"),
)

CONFIDENCE_BADGES_FA: dict[str, str | None] = {
    "A": None,
    "B": None,
    "C": "≈ تقریبی",
}

__all__ = [
    "BAND_SPECS",
    "CONFIDENCE_BADGES_FA",
    "TIER_SPECS",
    "VALID_NORMALIZATIONS",
    "assign_band_and_stars",
    "assign_tier",
    "linear_percentile",
    "mad_outlier_flags",
    "normalize_scores",
]


def linear_percentile(values: list[float], pct: float) -> float:
    """Linear-interpolated percentile matching ``numpy.percentile(..., 'linear')``."""
    if not values:
        raise ValueError("Cannot compute percentile of an empty sequence")
    if not (0.0 <= pct <= 100.0):
        raise ValueError(f"Percentile must be in [0, 100], got {pct}")
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    pos = (len(ordered) - 1) * (pct / 100.0)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return ordered[lo]
    frac = pos - lo
    return ordered[lo] + frac * (ordered[hi] - ordered[lo])


def _clamp_score(val: float) -> float:
    return round(min(100.0, max(0.0, val)), 2)


def _minmax_raw(values: list[float]) -> list[float]:
    if len(values) == 1:
        return [100.0]
    lo = min(values)
    hi = max(values)
    if hi == lo:
        return [50.0] * len(values)
    span = hi - lo
    return [((v - lo) / span) * 100.0 for v in values]


def _percentile_raw(values: list[float]) -> list[float]:
    """Average-rank percentile scaled to 0..100 (doc 01: ``(rank_avg - 1)/(N - 1)*100``)."""
    n = len(values)
    if n == 1:
        return [100.0]
    indexed = sorted(enumerate(values), key=lambda pair: pair[1])
    avg_ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        # 1-indexed average rank across the tied slice [i, j].
        avg_r = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            avg_ranks[indexed[k][0]] = avg_r
        i = j + 1
    denom = n - 1
    return [((r - 1.0) / denom) * 100.0 for r in avg_ranks]


def normalize_scores(
    values: list[float],
    *,
    method: str = "percentile",
    direction: str = "desc",
    target_value: float | None = None,
    reference_year: int | None = None,
    winsor_low: float = 5.0,
    winsor_high: float = 95.0,
) -> list[float]:
    """Map a list of numeric values to direction-adjusted 0..100 scores.

    Higher score always means better rank (``100`` for rank 1 when not tied,
    except ``target`` where ``100`` means reaching or surpassing the target).
    For ``desc`` (higher = rank 1), larger values score higher; for ``asc``
    (lower = rank 1), smaller values score higher via ``100 - raw``.
    For a single-element list (``N == 1``), non-target methods return ``[100.0]``
    and for all-equal multi-element lists they return ``[50.0, ...]``.
    """
    if method not in VALID_NORMALIZATIONS:
        allowed = sorted(VALID_NORMALIZATIONS)
        raise ValueError(f"Unknown normalization method {method!r}; expected one of {allowed}")
    if direction not in VALID_DIRECTIONS:
        raise ValueError(f"Invalid direction {direction!r}; expected 'asc' or 'desc'")
    if not values:
        return []

    n = len(values)

    if method == "target":
        if target_value is None or target_value <= 0:
            raise ValueError("Normalization 'target' requires a positive target_value")
        out: list[float] = []
        for v in values:
            if direction == "desc":
                out.append(_clamp_score((v / target_value) * 100.0))
            else:
                if v <= target_value:
                    out.append(100.0)
                else:
                    out.append(_clamp_score((target_value / v) * 100.0))
        return out

    if method == "year_age":
        if reference_year is None:
            raise ValueError("Normalization 'year_age' requires reference_year")
        ages = [reference_year - v for v in values]
        if any(age < 0 for age in ages):
            raise ValueError(f"year_age found year greater than reference_year ({reference_year})")
        raw_age = _minmax_raw(ages)
        if n == 1:
            return [100.0]
        # Smaller founding year (asc) => larger age => score 100.
        if direction == "asc":
            return [_clamp_score(s) for s in raw_age]
        return [_clamp_score(100.0 - s) for s in raw_age]

    if method == "percentile":
        raw = _percentile_raw(values)
    elif method == "log_minmax":
        if any(v < 0 for v in values):
            raise ValueError("Normalization 'log_minmax' requires non-negative values")
        raw = _minmax_raw([math.log1p(v) for v in values])
    elif method == "winsor_minmax":
        if not (0.0 <= winsor_low < winsor_high <= 100.0):
            raise ValueError(
                f"Invalid winsor bounds ({winsor_low}, {winsor_high}); need 0 <= low < high <= 100"
            )
        if n == 1:
            raw = [100.0]
        else:
            p_lo = linear_percentile(values, winsor_low)
            p_hi = linear_percentile(values, winsor_high)
            if p_hi == p_lo:
                raw = _minmax_raw(values)
            else:
                span = p_hi - p_lo
                raw = [((min(max(v, p_lo), p_hi) - p_lo) / span) * 100.0 for v in values]
    else:  # pragma: no cover - guarded above
        raise ValueError(f"Unsupported method: {method!r}")

    if n == 1:
        return [100.0]
    if direction == "asc":
        return [_clamp_score(100.0 - s) for s in raw]
    return [_clamp_score(s) for s in raw]


def assign_tier(rank: int, total: int) -> tuple[str, str]:
    """Return ``(tier_code, tier_label_fa)`` from rank ratio ``rank / total``."""
    if total <= 0 or rank <= 0:
        raise ValueError(f"Invalid rank/total: {rank}/{total}")
    ratio = rank / total
    for threshold, code, label in TIER_SPECS:
        if ratio <= threshold:
            return code, label
    return "low", "پایینی‌ها"


def assign_band_and_stars(score: float) -> tuple[int, str]:
    """Return ``(stars 1..5, band_label_fa)`` from a 0..100 score (doc 11 step 3)."""
    for threshold, stars, label in BAND_SPECS:
        if score >= threshold:
            return stars, label
    return 1, "ضعیف"


def mad_outlier_flags(values: list[float], *, threshold: float = 3.5) -> list[bool]:
    """Return non-destructive modified-Z-score outlier flags (doc 12)."""
    if len(values) < 4:
        return [False] * len(values)
    med = median(values)
    abs_devs = [abs(v - med) for v in values]
    mad = median(abs_devs)
    if mad == 0:
        return [False] * len(values)
    scale = 1.4826 * mad
    return [(d / scale) > threshold for d in abs_devs]

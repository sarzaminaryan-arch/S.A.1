"""Core ranking engine applying the 8 rules of doc 12 (pure Python 3.11+).

Rules enforced:
1. Relative computation (``per_capita`` / ``density``) when spec requires it.
2. Minimum population gate (``min_population`` -> ``low_population`` flag).
3. Explicit direction (``asc`` / ``desc``) carried into output & scores.
4. Ties resolved with ``method="min"`` (identical to PHP ``sa_rankings_rank_rows``).
5. Missing values (``no_data``) are strictly distinct from real zero (``0``).
6. Province aggregation computed strictly from raw numerators & denominators.
7. Uniform data year across every input row (must match ``spec.data_year``).
8. Boundary notes preserved from ``GeoRegistry`` plus non-destructive MAD
   outlier warnings.
"""

from __future__ import annotations

import csv
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from ..registry import CENSUS_1395_COUNTY_COUNT, GeoEntity, GeoRegistry
from ..specs import VALID_CONFIDENCES, VALID_LEVELS, VALID_NORMALIZATIONS, MetricSpec
from .scoring import (
    CONFIDENCE_BADGES_FA,
    assign_band_and_stars,
    assign_tier,
    mad_outlier_flags,
    normalize_scores,
)

SCHEMA_VERSION = "irangeo-rank/1"


class EngineValidationError(ValueError):
    """Raised when input observations or parameters violate engine invariants."""


@dataclass(frozen=True, slots=True)
class RawObservation:
    """Single validated input observation keyed by ``geo_id``."""

    geo_id: str
    raw_value: float | None
    denominator: float | None = None
    year: int | None = None
    confidence: str | None = None


@dataclass(frozen=True, slots=True)
class RankedRow:
    """Single output row for one registered entity (ranked or flagged)."""

    geo_id: str
    official_code: str | None
    slug: str
    canonical_slug: str
    name_fa: str
    province_slug: str
    province_geo_id: str | None
    raw_value: float | None
    value: float | None
    flag: str | None
    rank_country: int | None
    rank_province: int | None
    n_province: int | None
    score: float | None
    percentile_better_than: float | None
    tier: str | None
    tier_label_fa: str | None
    stars: int | None
    band_label_fa: str | None
    confidence: str | None
    confidence_badge_fa: str | None
    eligible_top10: bool
    outlier_warning: bool
    population_1395: int | None
    census_note: str | None
    covers_slugs: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["covers_slugs"] = list(self.covers_slugs)
        return data


@dataclass(frozen=True, slots=True)
class RankingResult:
    """Deterministic output artifact of ``rank_metric`` (no wall-clock timestamp)."""

    schema: str
    metric: dict[str, Any]
    level: str
    method: str
    summary: dict[str, Any]
    rows: tuple[RankedRow, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "metric": self.metric,
            "level": self.level,
            "method": self.method,
            "summary": self.summary,
            "rows": [row.to_dict() for row in self.rows],
        }


def _parse_optional_float(raw: str | None, *, field: str, row_num: int) -> float | None:
    if raw is None:
        return None
    cleaned = raw.strip()
    if not cleaned:
        return None
    try:
        val = float(cleaned)
    except ValueError as exc:
        raise EngineValidationError(
            f"Row {row_num}: invalid numeric value for {field!r}: {raw!r}"
        ) from exc
    if not math.isfinite(val):
        raise EngineValidationError(f"Row {row_num}: non-finite value for {field!r}: {raw!r}")
    return val


def _parse_optional_int(raw: str | None, *, field: str, row_num: int) -> int | None:
    if raw is None:
        return None
    cleaned = raw.strip()
    if not cleaned:
        return None
    try:
        return int(cleaned)
    except ValueError as exc:
        raise EngineValidationError(
            f"Row {row_num}: invalid integer for {field!r}: {raw!r}"
        ) from exc


def load_observations_csv(path: Path) -> list[RawObservation]:
    """Load observations from UTF-8 CSV (``geo_id``, ``raw_value`` or ``value``).

    Empty cells become ``None`` (``no_data``); ``0`` stays ``0.0``.
    Optional columns: ``denominator``, ``year``, ``confidence``.
    """
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise EngineValidationError(f"{path.name}: CSV has no header row")
        fields = {f.strip() for f in reader.fieldnames if f is not None}
        if "geo_id" not in fields:
            raise EngineValidationError(f"{path.name}: missing required 'geo_id' column")
        val_col = "raw_value" if "raw_value" in fields else ("value" if "value" in fields else None)
        if val_col is None:
            raise EngineValidationError(
                f"{path.name}: missing required 'raw_value' (or 'value') column"
            )

        out: list[RawObservation] = []
        for idx, raw_row in enumerate(reader, start=2):
            row = {k.strip(): v for k, v in raw_row.items() if k is not None}
            gid = (row.get("geo_id") or "").strip()
            if not gid:
                raise EngineValidationError(f"{path.name}:{idx}: empty geo_id")
            raw_val = _parse_optional_float(row.get(val_col), field=val_col, row_num=idx)
            denom = _parse_optional_float(row.get("denominator"), field="denominator", row_num=idx)
            year = _parse_optional_int(row.get("year"), field="year", row_num=idx)
            conf_raw = (row.get("confidence") or "").strip().upper()
            conf = conf_raw if conf_raw else None
            out.append(
                RawObservation(
                    geo_id=gid,
                    raw_value=raw_val,
                    denominator=denom,
                    year=year,
                    confidence=conf,
                )
            )
    return out


def _validate_observations(
    registry: GeoRegistry,
    spec: MetricSpec,
    observations: list[RawObservation],
    *,
    level: str,
    allow_negative: bool,
) -> dict[str, RawObservation]:
    """Validate pandera-grade schema & referential invariants in stdlib."""
    by_id: dict[str, RawObservation] = {}
    errors: list[str] = []

    for obs in observations:
        gid = obs.geo_id.strip()
        if gid in by_id:
            errors.append(f"Duplicate geo_id in input: {gid}")
            continue
        entity = registry.by_geo_id(gid)
        if entity is None:
            errors.append(f"Unknown geo_id not in registry: {gid}")
            continue
        if entity.level != level:
            errors.append(
                f"geo_id {gid} has level {entity.level!r}, expected {level!r}"
            )
            continue
        if obs.raw_value is not None:
            if not math.isfinite(obs.raw_value):
                errors.append(f"{gid}: non-finite raw_value {obs.raw_value!r}")
                continue
            if not allow_negative and obs.raw_value < 0:
                errors.append(f"{gid}: negative raw_value {obs.raw_value} not allowed")
                continue
        if obs.denominator is not None and (
            not math.isfinite(obs.denominator) or obs.denominator < 0
        ):
            errors.append(f"{gid}: invalid denominator {obs.denominator!r}")
            continue
        if obs.year is not None and obs.year != spec.data_year:
            errors.append(
                f"{gid}: year mismatch ({obs.year} != spec.data_year {spec.data_year})"
            )
            continue
        if obs.confidence is not None and obs.confidence not in VALID_CONFIDENCES:
            errors.append(f"{gid}: invalid confidence {obs.confidence!r}; expected A, B, or C")
            continue
        by_id[gid] = obs

    if errors:
        preview = "; ".join(errors[:10])
        suffix = f" (+{len(errors) - 10} more)" if len(errors) > 10 else ""
        raise EngineValidationError(f"Input validation failed: {preview}{suffix}")
    return by_id


def _compute_value(
    entity: GeoEntity,
    obs: RawObservation,
    spec: MetricSpec,
    *,
    precomputed: bool,
) -> float | None:
    if obs.raw_value is None:
        return None
    if precomputed or spec.kind in ("absolute", "rate", "share", "ratio", "median", "composite"):
        return float(obs.raw_value)
    if spec.kind == "per_capita":
        denom = obs.denominator if obs.denominator is not None else entity.population_1395
        if denom is None or denom <= 0:
            raise EngineValidationError(
                f"{entity.geo_id}: missing positive population/denominator for per_capita"
            )
        scale = float(spec.scale) if spec.scale is not None else 1.0
        return (float(obs.raw_value) / float(denom)) * scale
    if spec.kind == "density":
        denom = obs.denominator if obs.denominator is not None else entity.area_km2
        if denom is None or denom <= 0:
            raise EngineValidationError(
                f"{entity.geo_id}: missing positive area_km2/denominator for density"
            )
        scale = float(spec.scale) if spec.scale is not None else 1.0
        return (float(obs.raw_value) / float(denom)) * scale
    raise EngineValidationError(f"Unsupported spec.kind: {spec.kind!r}")


def aggregate_provinces(
    registry: GeoRegistry,
    county_observations: list[RawObservation],
    spec: MetricSpec,
    *,
    allow_negative: bool | None = None,
) -> list[RawObservation]:
    """Aggregate county observations to provinces strictly from raw totals (Rule 6).

    Never averages pre-computed county rates. For ``absolute``, sums
    ``raw_value``. For ``per_capita`` / ``density`` / ``rate`` / ``share`` /
    ``ratio``, sums ``raw_value`` (numerator) and ``denominator`` (explicit, or
    ``population_1395`` for ``per_capita``, or ``area_km2`` for ``density``).
    For ``median`` or ``composite``, refuses aggregation.
    """
    if spec.kind in ("median", "composite"):
        raise EngineValidationError(
            f"Cannot aggregate spec.kind={spec.kind!r} from county rows without microdata"
        )
    neg = spec.allow_negative if allow_negative is None else allow_negative
    by_id = _validate_observations(
        registry, spec, county_observations, level="county", allow_negative=neg
    )

    num_by_prov: dict[str, float] = {}
    den_by_prov: dict[str, float] = {}
    conf_rank = {"A": 0, "B": 1, "C": 2}
    inv_conf = {0: "A", 1: "B", 2: "C"}
    worst_conf: dict[str, int] = {}

    for gid, obs in by_id.items():
        if obs.raw_value is None:
            continue
        entity = registry.by_geo_id(gid)
        assert entity is not None and entity.province_geo_id is not None
        pgid = entity.province_geo_id

        num_by_prov[pgid] = num_by_prov.get(pgid, 0.0) + float(obs.raw_value)
        c_val = conf_rank[obs.confidence or spec.default_confidence]
        worst_conf[pgid] = max(worst_conf.get(pgid, 0), c_val)

        if spec.kind == "absolute":
            continue
        denom = obs.denominator
        if denom is None and spec.kind == "per_capita":
            denom = None if entity.population_1395 is None else float(entity.population_1395)
        elif denom is None and spec.kind == "density":
            denom = entity.area_km2
        if denom is None or denom <= 0:
            raise EngineValidationError(
                f"{gid}: cannot aggregate {spec.kind!r} without positive denominator "
                "(averaging county rates is forbidden)"
            )
        den_by_prov[pgid] = den_by_prov.get(pgid, 0.0) + float(denom)

    scale = float(spec.scale) if spec.scale is not None else 1.0
    out: list[RawObservation] = []
    for prov in registry.provinces:
        pgid = prov.geo_id
        if pgid not in num_by_prov:
            out.append(RawObservation(geo_id=pgid, raw_value=None, year=spec.data_year))
            continue
        if spec.kind == "absolute":
            out.append(
                RawObservation(
                    geo_id=pgid,
                    raw_value=num_by_prov[pgid],
                    year=spec.data_year,
                    confidence=inv_conf[worst_conf[pgid]],
                )
            )
        elif spec.kind in ("per_capita", "density"):
            out.append(
                RawObservation(
                    geo_id=pgid,
                    raw_value=num_by_prov[pgid],
                    denominator=den_by_prov[pgid],
                    year=spec.data_year,
                    confidence=inv_conf[worst_conf[pgid]],
                )
            )
        else:
            # rate / share / ratio: compute weighted aggregate rate directly.
            agg_rate = (num_by_prov[pgid] / den_by_prov[pgid]) * scale
            out.append(
                RawObservation(
                    geo_id=pgid,
                    raw_value=agg_rate,
                    denominator=den_by_prov[pgid],
                    year=spec.data_year,
                    confidence=inv_conf[worst_conf[pgid]],
                )
            )
    return out


def _assign_min_ranks(
    items: list[tuple[str, str, float]], *, ascending: bool
) -> dict[str, int]:
    """Assign competition ranks (``method='min'``), matching ``sa_rankings_rank_rows``."""
    ordered = sorted(
        items,
        key=lambda t: (t[2], t[1]) if ascending else (-t[2], t[1]),
    )
    ranks: dict[str, int] = {}
    prev: float | None = None
    rank = 0
    for idx, (gid, _, val) in enumerate(ordered, start=1):
        if prev is None or val != prev:
            rank = idx
            prev = val
        ranks[gid] = rank
    return ranks


def rank_metric(
    registry: GeoRegistry,
    spec: MetricSpec,
    observations: list[RawObservation],
    *,
    level: str,
    method: str | None = None,
    target_value: float | None = None,
    reference_year: int | None = None,
    winsor_low: float | None = None,
    winsor_high: float | None = None,
    allow_negative: bool | None = None,
    fail_on_low_coverage: bool = False,
    precomputed_values: bool = False,
) -> RankingResult:
    """Validate, compute, rank, and score a metric across one geographic level."""
    if level not in VALID_LEVELS:
        raise EngineValidationError(f"Invalid level {level!r}")
    if level not in spec.levels:
        raise EngineValidationError(
            f"Spec {spec.key!r} does not allow level {level!r} (allowed: {list(spec.levels)})"
        )

    eff_method = spec.normalization if method is None else method
    if eff_method not in VALID_NORMALIZATIONS:
        raise EngineValidationError(f"Invalid normalization method {eff_method!r}")
    eff_target = spec.target_value if target_value is None else target_value
    eff_ref_year = (
        spec.reference_year
        if reference_year is None and spec.reference_year is not None
        else (spec.data_year if reference_year is None else reference_year)
    )
    eff_wlo = spec.winsor_low if winsor_low is None else winsor_low
    eff_whi = spec.winsor_high if winsor_high is None else winsor_high
    eff_neg = spec.allow_negative if allow_negative is None else allow_negative

    obs_by_id = _validate_observations(
        registry, spec, observations, level=level, allow_negative=eff_neg
    )
    universe = registry.provinces if level == "province" else registry.counties

    # Compute values & eligibility flags.
    computed: dict[str, tuple[float | None, float | None, str | None, str | None]] = {}
    ranked_entities: list[tuple[GeoEntity, float]] = []

    for entity in universe:
        obs = obs_by_id.get(entity.geo_id)
        if obs is None or obs.raw_value is None:
            computed[entity.geo_id] = (None, None, "no_data", None)
            continue

        val = _compute_value(entity, obs, spec, precomputed=precomputed_values)
        assert val is not None
        conf = obs.confidence or spec.default_confidence

        if level == "county" and spec.min_population > 0:
            pop = entity.population_1395
            if pop is None or pop < spec.min_population:
                computed[entity.geo_id] = (obs.raw_value, val, "low_population", conf)
                continue

        computed[entity.geo_id] = (obs.raw_value, val, None, conf)
        ranked_entities.append((entity, val))

    n_universe = len(universe)
    n_ranked = len(ranked_entities)
    n_no_data = sum(1 for _, _, fl, _ in computed.values() if fl == "no_data")
    n_low_pop = sum(1 for _, _, fl, _ in computed.values() if fl == "low_population")
    coverage_ratio = round(n_ranked / n_universe, 4) if n_universe > 0 else 0.0
    coverage_ok = coverage_ratio >= spec.min_coverage

    if fail_on_low_coverage and not coverage_ok:
        raise EngineValidationError(
            f"Coverage {coverage_ratio:.2%} is below min_coverage {spec.min_coverage:.2%} "
            f"({n_ranked}/{n_universe})"
        )

    ascending = spec.direction == "asc"
    country_ranks = _assign_min_ranks(
        [(e.geo_id, e.slug, v) for e, v in ranked_entities], ascending=ascending
    )

    # Province-level ranks for counties.
    prov_ranks: dict[str, int] = {}
    prov_counts: dict[str, int] = {}
    if level == "county":
        by_prov: dict[str, list[tuple[str, str, float]]] = {}
        for entity, val in ranked_entities:
            assert entity.province_geo_id is not None
            by_prov.setdefault(entity.province_geo_id, []).append((entity.geo_id, entity.slug, val))
        for p_items in by_prov.values():
            p_ranks = _assign_min_ranks(p_items, ascending=ascending)
            p_n = len(p_items)
            for gid, r in p_ranks.items():
                prov_ranks[gid] = r
                prov_counts[gid] = p_n

    ranked_vals = [v for _, v in ranked_entities]
    try:
        scores_list = normalize_scores(
            ranked_vals,
            method=eff_method,
            direction=spec.direction,
            target_value=eff_target,
            reference_year=eff_ref_year,
            winsor_low=eff_wlo,
            winsor_high=eff_whi,
        )
    except ValueError as exc:
        raise EngineValidationError(str(exc)) from exc

    outliers_list = mad_outlier_flags(ranked_vals)
    score_by_id = {ranked_entities[i][0].geo_id: scores_list[i] for i in range(n_ranked)}
    outlier_by_id = {ranked_entities[i][0].geo_id: outliers_list[i] for i in range(n_ranked)}

    # Assemble rows.
    rows: list[RankedRow] = []
    for entity in universe:
        raw_val, val, flag, conf = computed[entity.geo_id]
        if flag is None:
            assert val is not None and conf is not None
            r_country = country_ranks[entity.geo_id]
            score = score_by_id[entity.geo_id]
            if n_ranked == 1:
                pct_better = 100.0
            elif ascending:
                worse = sum(1 for other in ranked_vals if other > val)
                pct_better = round((worse / (n_ranked - 1)) * 100.0, 2)
            else:
                worse = sum(1 for other in ranked_vals if other < val)
                pct_better = round((worse / (n_ranked - 1)) * 100.0, 2)
            tier, tier_label = assign_tier(r_country, n_ranked)
            stars, band_label = assign_band_and_stars(score)
            badge = CONFIDENCE_BADGES_FA[conf]
            rows.append(
                RankedRow(
                    geo_id=entity.geo_id,
                    official_code=entity.official_code,
                    slug=entity.slug,
                    canonical_slug=entity.canonical_slug,
                    name_fa=entity.name_fa,
                    province_slug=entity.province_slug,
                    province_geo_id=entity.province_geo_id,
                    raw_value=raw_val,
                    value=val,
                    flag=None,
                    rank_country=r_country,
                    rank_province=prov_ranks.get(entity.geo_id),
                    n_province=prov_counts.get(entity.geo_id),
                    score=score,
                    percentile_better_than=pct_better,
                    tier=tier,
                    tier_label_fa=tier_label,
                    stars=stars,
                    band_label_fa=band_label,
                    confidence=conf,
                    confidence_badge_fa=badge,
                    eligible_top10=conf != "C",
                    outlier_warning=outlier_by_id[entity.geo_id],
                    population_1395=entity.population_1395,
                    census_note=entity.census_note,
                    covers_slugs=entity.covers_slugs,
                )
            )
        else:
            badge = CONFIDENCE_BADGES_FA[conf] if conf in CONFIDENCE_BADGES_FA else None
            rows.append(
                RankedRow(
                    geo_id=entity.geo_id,
                    official_code=entity.official_code,
                    slug=entity.slug,
                    canonical_slug=entity.canonical_slug,
                    name_fa=entity.name_fa,
                    province_slug=entity.province_slug,
                    province_geo_id=entity.province_geo_id,
                    raw_value=raw_val,
                    value=val,
                    flag=flag,
                    rank_country=None,
                    rank_province=None,
                    n_province=None,
                    score=None,
                    percentile_better_than=None,
                    tier=None,
                    tier_label_fa=None,
                    stars=None,
                    band_label_fa="داده ناکافی" if flag == "no_data" else "زیر حد جمعیت",
                    confidence=conf,
                    confidence_badge_fa=badge,
                    eligible_top10=False,
                    outlier_warning=False,
                    population_1395=entity.population_1395,
                    census_note=entity.census_note,
                    covers_slugs=entity.covers_slugs,
                )
            )

    rows.sort(key=lambda r: (0, r.rank_country, r.slug) if r.rank_country else (1, 0, r.slug))

    outlier_ids = [r.geo_id for r in rows if r.outlier_warning]
    summary: dict[str, Any] = {
        "n_universe": n_universe,
        "n_ranked": n_ranked,
        "n_no_data": n_no_data,
        "n_low_population": n_low_pop,
        "coverage_ratio": coverage_ratio,
        "min_coverage": spec.min_coverage,
        "coverage_ok": coverage_ok,
        "insufficient_coverage": not coverage_ok,
        "publishable": coverage_ok and n_ranked > 0,
        "min_value": min(ranked_vals) if ranked_vals else None,
        "max_value": max(ranked_vals) if ranked_vals else None,
        "outlier_warnings": outlier_ids,
    }
    if level == "county" and spec.data_year == 1395:
        summary["coverage_census_1395"] = round(n_ranked / CENSUS_1395_COUNTY_COUNT, 4)

    metric_meta = {
        "key": spec.key,
        "label_fa": spec.label_fa,
        "title_fa": spec.title_fa,
        "group": spec.group,
        "kind": spec.kind,
        "unit_fa": spec.unit_fa,
        "unit_long_fa": spec.unit_long_fa,
        "decimals": spec.decimals,
        "direction": spec.direction,
        "direction_label_fa": spec.direction_label_fa,
        "min_population": spec.min_population,
        "data_year": spec.data_year,
        "period_label_fa": spec.period_label_fa,
        "population_basis_year": spec.population_basis_year,
        "source_id": spec.source_id,
        "source_name": spec.source_name,
        "source_url": spec.source_url,
        "source_doc": spec.source_doc,
        "license": spec.license,
        "neutral_phrase_fa": spec.neutral_phrase_fa,
        "status": spec.status,
    }
    return RankingResult(
        schema=SCHEMA_VERSION,
        metric=metric_meta,
        level=level,
        method=eff_method,
        summary=summary,
        rows=tuple(rows),
    )


def format_ranking_json(result: RankingResult) -> str:
    """Serialize a ``RankingResult`` to deterministic formatted UTF-8 JSON."""
    return json.dumps(result.to_dict(), ensure_ascii=False, indent=2) + "\n"


def write_ranking_json(result: RankingResult, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(format_ranking_json(result), encoding="utf-8")


CSV_COLUMNS: tuple[str, ...] = (
    "rank_country",
    "geo_id",
    "official_code",
    "slug",
    "name_fa",
    "province_slug",
    "raw_value",
    "value",
    "score",
    "percentile_better_than",
    "tier",
    "stars",
    "confidence",
    "eligible_top10",
    "rank_province",
    "n_province",
    "flag",
    "outlier_warning",
)


def write_ranking_csv(result: RankingResult, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(CSV_COLUMNS))
        writer.writeheader()
        for row in result.rows:
            data = row.to_dict()
            writer.writerow({col: "" if data[col] is None else data[col] for col in CSV_COLUMNS})

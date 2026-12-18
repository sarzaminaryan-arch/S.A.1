"""Composite index (SIS v1), county peer groups, and historical rank deltas.

Phase 7 (Evolution):
- ``SIS v1`` (Sarzamin Index Score): 6 declared clusters weighted 20/20/20/15/15/10
  using only verified, same-year 1395 SCI indicators with zero double-counting.
  Formula: ``SIS = sum(w_i * c_i) / sum(w_i)`` over available clusters, gated by
  ``weight_coverage >= 0.60`` and ``metric_count >= 5`` (doc 03 section 6.4).
- Peer groups: 429 census counties banded by 1395 population into ``small`` (<50k),
  ``medium`` (50k-200k), and ``large`` (>200k), ranked with ``method=min``.
- Rank delta: verified Tabas-adjusted 1390 -> 1395 province rank shifts for
  ``population``, ``population_density``, and ``population_share`` (doc 03 section 6.6).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .ranking import SCHEMA_VERSION, _assign_min_ranks
from .scoring import assign_band_and_stars, assign_tier, normalize_scores

FLAG_INSUFFICIENT = "insufficient_data"


def _rank_slugs(values: Mapping[str, float], direction: str) -> dict[str, int]:
    """Assign ``method=min`` competition ranks keyed by slug."""
    items = [(slug, slug, float(val)) for slug, val in values.items()]
    return _assign_min_ranks(items, ascending=(direction == "asc"))

SIS_VERSION = "1.0"
SIS_PILOT_DATE_ISO = "2026-12-18"
SIS_REVIEW_DATE_ISO = "2027-03-18"
SIS_REVIEW_DATE_FA = "۲۷ اسفند ۱۴۰۵"
SIS_MIN_WEIGHT_COVERAGE = 0.60
SIS_MIN_METRICS = 5
SIS_BASIS_YEAR = 1395

DELTA_INDICATORS: tuple[str, ...] = (
    "population",
    "population_density",
    "population_share",
)
DELTA_PREV_YEAR = 1390
DELTA_NOW_YEAR = 1395
DELTA_PREV_LABEL_FA = "۱۳۹۰"
DELTA_NOW_LABEL_FA = "۱۳۹۵"
DELTA_NATIONAL_POP_1390 = 75_149_669


@dataclass(frozen=True)
class SisMetricDef:
    """One verified base indicator participating in a SIS cluster."""

    key: str
    direction: str  # "desc" | "asc"
    normalization: str  # "percentile" | "log_minmax"


@dataclass(frozen=True)
class SisClusterDef:
    """One weighted SIS cluster."""

    key: str
    label_fa: str
    short_fa: str
    weight: int  # integer percentage; total across clusters == 100
    description_fa: str
    metrics: tuple[SisMetricDef, ...]


SIS_CLUSTERS: tuple[SisClusterDef, ...] = (
    SisClusterDef(
        key="labor",
        label_fa="بازار کار و اشتغال",
        short_fa="بازار کار",
        weight=20,
        description_fa="نرخ بیکاری کل (کمتر بهتر)، بیکاری تحصیلات عالی (کمتر بهتر) و نرخ مشارکت.",
        metrics=(
            SisMetricDef("unemployment_rate", "asc", "percentile"),
            SisMetricDef("graduate_unemployment_rate", "asc", "percentile"),
            SisMetricDef("participation_rate", "desc", "percentile"),
        ),
    ),
    SisClusterDef(
        key="education",
        label_fa="سواد و آموزش",
        short_fa="سواد و آموزش",
        weight=20,
        description_fa="نرخ باسوادی کل و سهم جمعیت با تحصیلات عالی.",
        metrics=(
            SisMetricDef("literacy_rate", "desc", "percentile"),
            SisMetricDef("higher_education_share", "desc", "percentile"),
        ),
    ),
    SisClusterDef(
        key="demographics",
        label_fa="ساختار سنی و سن کار",
        short_fa="ساختار سنی",
        weight=20,
        description_fa="سهم جمعیت در سن کار (۱۵ تا ۶۴ سال) و نسبت بار تکفل (کمتر بهتر).",
        metrics=(
            SisMetricDef("working_age_share", "desc", "percentile"),
            SisMetricDef("dependency_ratio", "asc", "percentile"),
        ),
    ),
    SisClusterDef(
        key="women",
        label_fa="مشارکت و فرصت زنان",
        short_fa="فرصت زنان",
        weight=15,
        description_fa="نرخ مشارکت اقتصادی، نرخ بیکاری (کمتر بهتر) و نرخ باسوادی زنان.",
        metrics=(
            SisMetricDef("female_participation_rate", "desc", "percentile"),
            SisMetricDef("female_unemployment_rate", "asc", "percentile"),
            SisMetricDef("female_literacy_rate", "desc", "percentile"),
        ),
    ),
    SisClusterDef(
        key="urban_scale",
        label_fa="مقیاس و شهرنشینی",
        short_fa="مقیاس شهری",
        weight=15,
        description_fa="جمعیت (تبدیل لگاریتمی برای پرهیز از غلبهٔ نقاط دورافتاده) و سهم شهرنشینی.",
        metrics=(
            SisMetricDef("population", "desc", "log_minmax"),
            SisMetricDef("urban_share", "desc", "percentile"),
        ),
    ),
    SisClusterDef(
        key="geography",
        label_fa="گسترهٔ سرزمینی",
        short_fa="سرزمین",
        weight=10,
        description_fa="مساحت، تعداد شهرستان و تراکم جمعیت (فعلاً ویژهٔ سطح استان).",
        metrics=(
            SisMetricDef("area_km2", "desc", "log_minmax"),
            SisMetricDef("county_count_1395", "desc", "percentile"),
            SisMetricDef("population_density", "desc", "log_minmax"),
        ),
    ),
)

# Pending roadmap clusters intentionally excluded until verified official datasets arrive.
SIS_PENDING_CLUSTERS: tuple[str, ...] = (
    "گردشگری و میزبانی",
    "طبیعت و محیط‌زیست",
    "کشاورزی و منابع",
    "کیفیت زندگی و زیرساخت",
)


@dataclass(frozen=True)
class PeerBandDef:
    """Population band used to rank counties alongside same-size peers."""

    key: str
    label_fa: str
    short_fa: str
    min_pop: int
    max_pop: int | None


PEER_BANDS: tuple[PeerBandDef, ...] = (
    PeerBandDef("small", "زیر ۵۰ هزار نفر", "زیر ۵۰k", 0, 49_999),
    PeerBandDef("medium", "۵۰ تا ۲۰۰ هزار نفر", "۵۰–۲۰۰k", 50_000, 200_000),
    PeerBandDef("large", "بیش از ۲۰۰ هزار نفر", "بیش از ۲۰۰k", 200_001, None),
)


def classify_peer_band(population: int | float) -> str:
    """Return the peer band key (``small`` | ``medium`` | ``large``) for a county."""
    pop = int(round(float(population)))
    if pop < 50_000:
        return "small"
    if pop <= 200_000:
        return "medium"
    return "large"


def sis_meta_dict() -> dict[str, Any]:
    """Return static, deterministic SIS metadata for JSON and PHP export."""
    return {
        "version": SIS_VERSION,
        "basis_year": SIS_BASIS_YEAR,
        "pilot_date": SIS_PILOT_DATE_ISO,
        "review_date": SIS_REVIEW_DATE_ISO,
        "review_date_fa": SIS_REVIEW_DATE_FA,
        "min_weight_coverage": SIS_MIN_WEIGHT_COVERAGE,
        "min_metrics": SIS_MIN_METRICS,
        "pending_clusters": list(SIS_PENDING_CLUSTERS),
        "clusters": [
            {
                "key": c.key,
                "label": c.label_fa,
                "short": c.short_fa,
                "weight": c.weight,
                "description": c.description_fa,
                "metrics": [m.key for m in c.metrics],
            }
            for c in SIS_CLUSTERS
        ],
    }


def _assert_valid_clusters(clusters: tuple[SisClusterDef, ...]) -> None:
    total_w = sum(c.weight for c in clusters)
    if total_w != 100:
        raise ValueError(f"SIS cluster weights must sum to 100, got {total_w}")
    seen: set[str] = set()
    for cluster in clusters:
        for metric in cluster.metrics:
            if metric.key in seen:
                raise ValueError(f"Duplicate metric {metric.key!r} across SIS clusters")
            seen.add(metric.key)


def compute_sis_scores(
    entities: Mapping[str, Mapping[str, Any]],
    metric_values: Mapping[str, Mapping[str, float]],
    *,
    level: str,
    clusters: tuple[SisClusterDef, ...] = SIS_CLUSTERS,
    min_weight_coverage: float = SIS_MIN_WEIGHT_COVERAGE,
    min_metrics: int = SIS_MIN_METRICS,
) -> tuple[dict[str, Any], dict[str, dict[str, float]]]:
    """Compute SIS v1 ranking payload and per-entity cluster scores (0..100).

    ``entities`` maps ``slug -> {"geo_id", "name_fa", "province_slug", "population", ...}``.
    ``metric_values`` maps ``metric_key -> {slug: float_value}``.
    """
    _assert_valid_clusters(clusters)
    slugs = sorted(entities.keys())

    # 1. Normalize each base indicator independently across all available entities at `level`.
    norm_by_metric: dict[str, dict[str, float]] = {}
    for cluster in clusters:
        for mdef in cluster.metrics:
            raw_map = metric_values.get(mdef.key, {})
            avail_slugs = [s for s in slugs if s in raw_map and raw_map[s] is not None]
            if not avail_slugs:
                norm_by_metric[mdef.key] = {}
                continue
            vals = [float(raw_map[s]) for s in avail_slugs]
            scores = normalize_scores(vals, method=mdef.normalization, direction=mdef.direction)
            norm_by_metric[mdef.key] = dict(zip(avail_slugs, scores, strict=True))

    # 2. Aggregate cluster averages and weighted SIS per entity.
    cluster_scores_out: dict[str, dict[str, float]] = {}
    valid_vals: dict[str, float] = {}
    metric_counts: dict[str, int] = {}
    weight_covs: dict[str, float] = {}

    for slug in slugs:
        c_scores: dict[str, float] = {}
        w_sum = 0.0
        weighted_total = 0.0
        m_count = 0
        for cluster in clusters:
            parts = [
                norm_by_metric[m.key][slug]
                for m in cluster.metrics
                if slug in norm_by_metric[m.key]
            ]
            if not parts:
                continue
            c_avg = round(sum(parts) / len(parts), 2)
            c_scores[cluster.key] = c_avg
            w_frac = cluster.weight / 100.0
            w_sum += w_frac
            weighted_total += w_frac * c_avg
            m_count += len(parts)

        cluster_scores_out[slug] = c_scores
        metric_counts[slug] = m_count
        weight_covs[slug] = round(w_sum, 4)

        if w_sum >= min_weight_coverage - 1e-9 and m_count >= min_metrics:
            valid_vals[slug] = round(weighted_total / w_sum, 2)

    # 3. Assign country and in-province min ranks.
    country_ranks = _rank_slugs(valid_vals, "desc")
    n_ranked = len(valid_vals)

    prov_ranks: dict[str, int] = {}
    if level == "county":
        by_prov: dict[str, dict[str, float]] = {}
        for slug, val in valid_vals.items():
            p_slug = str(entities[slug].get("province_slug", ""))
            by_prov.setdefault(p_slug, {})[slug] = val
        for p_vals in by_prov.values():
            prov_ranks.update(_rank_slugs(p_vals, "desc"))

    # 4. Population-weighted national SIS summary (rounded to 2 decimals).
    pop_num = 0.0
    pop_den = 0.0
    for slug, val in valid_vals.items():
        pop = entities[slug].get("population")
        if pop is not None and float(pop) > 0:
            pop_num += float(pop) * val
            pop_den += float(pop)
    national_value = round(pop_num / pop_den, 2) if pop_den > 0 else None

    rows: list[dict[str, Any]] = []
    for slug in slugs:
        ent = entities[slug]
        val = valid_vals.get(slug)
        if val is None:
            rows.append(
                {
                    "geo_id": str(ent["geo_id"]),
                    "slug": slug,
                    "name_fa": str(ent["name_fa"]),
                    "province_geo_id": ent.get("province_geo_id"),
                    "province_slug": ent.get("province_slug"),
                    "raw_value": None,
                    "value": None,
                    "rank_country": None,
                    "rank_province": None,
                    "score": None,
                    "tier": None,
                    "stars": None,
                    "band": None,
                    "confidence": "B",
                    "outlier": False,
                    "flag": FLAG_INSUFFICIENT,
                    "weight_coverage": weight_covs[slug],
                    "metric_count": metric_counts[slug],
                    "cluster_scores": cluster_scores_out[slug],
                }
            )
            continue

        rank = country_ranks[slug]
        stars, band = assign_band_and_stars(val)
        tier_code, tier_label = assign_tier(rank, n_ranked)
        rows.append(
            {
                "geo_id": str(ent["geo_id"]),
                "slug": slug,
                "name_fa": str(ent["name_fa"]),
                "province_geo_id": ent.get("province_geo_id"),
                "province_slug": ent.get("province_slug"),
                "raw_value": val,
                "value": val,
                "rank_country": rank,
                "rank_province": prov_ranks.get(slug) if level == "county" else None,
                "score": val,
                "tier": tier_code,
                "tier_label": tier_label,
                "stars": stars,
                "band": band,
                "confidence": "B",
                "outlier": False,
                "flag": None,
                "weight_coverage": weight_covs[slug],
                "metric_count": metric_counts[slug],
                "cluster_scores": cluster_scores_out[slug],
            }
        )

    rows.sort(key=lambda r: (r["rank_country"] is None, r["rank_country"] or 0, r["slug"]))

    total_expected = int(entities[slugs[0]].get("_total_expected", len(slugs))) if slugs else 0
    cov_ratio = round(n_ranked / total_expected, 4) if total_expected else 0.0
    vals_list = list(valid_vals.values())
    payload = {
        "schema": SCHEMA_VERSION,
        "metric": {
            "key": "sis",
            "label_fa": "شاخص ترکیبی سرزمین",
            "direction": "desc",
            "direction_label_fa": "بیشتر = رتبهٔ ۱",
            "unit_fa": "امتیاز",
        },
        "level": level,
        "year": SIS_BASIS_YEAR,
        "direction": "desc",
        "method": "weighted_mean",
        "sis_version": SIS_VERSION,
        "national_value": national_value,
        "summary": {
            "n_universe": total_expected,
            "n_ranked": n_ranked,
            "n_no_data": total_expected - n_ranked,
            "coverage_ratio": cov_ratio,
            "min_coverage": min_weight_coverage,
            "coverage_ok": cov_ratio >= min_weight_coverage,
            "publishable": cov_ratio >= min_weight_coverage and n_ranked > 0,
            "min_value": min(vals_list) if vals_list else None,
            "max_value": max(vals_list) if vals_list else None,
        },
        "sis_meta": sis_meta_dict(),
        "rows": rows,
    }
    return payload, cluster_scores_out


def compute_peer_groups(
    county_populations: Mapping[str, int | float],
    metric_values: Mapping[str, Mapping[str, float]],
    metric_directions: Mapping[str, str],
) -> dict[str, Any]:
    """Classify census counties into 3 population bands and compute in-band min ranks."""
    county_band: dict[str, str] = {}
    band_members: dict[str, list[str]] = {b.key: [] for b in PEER_BANDS}

    for slug in sorted(county_populations.keys()):
        bkey = classify_peer_band(county_populations[slug])
        county_band[slug] = bkey
        band_members[bkey].append(slug)

    bands_out: dict[str, dict[str, Any]] = {}
    for band in PEER_BANDS:
        bands_out[band.key] = {
            "label": band.label_fa,
            "short": band.short_fa,
            "min": band.min_pop,
            "max": band.max_pop,
            "count": len(band_members[band.key]),
        }

    ranks_out: dict[str, dict[str, int]] = {}
    for mkey in sorted(metric_values.keys()):
        vals = metric_values[mkey]
        direction = metric_directions.get(mkey, "desc")
        m_ranks: dict[str, int] = {}
        for members in band_members.values():
            subset = {s: float(vals[s]) for s in members if s in vals and vals[s] is not None}
            if subset:
                m_ranks.update(_rank_slugs(subset, direction))
        if m_ranks:
            ranks_out[mkey] = dict(sorted(m_ranks.items()))

    return {
        "basis_year": SIS_BASIS_YEAR,
        "bands": bands_out,
        "county_band": county_band,
        "ranks": ranks_out,
    }


def compute_rank_deltas(
    pop_1390_by_slug: Mapping[str, float],
    pop_1395_by_slug: Mapping[str, float],
    area_km2_by_slug: Mapping[str, float],
) -> dict[str, Any]:
    """Compute verified Tabas-adjusted 1390 -> 1395 province rank shifts."""
    slugs = sorted(pop_1395_by_slug.keys())
    if set(slugs) != set(pop_1390_by_slug.keys()):
        raise ValueError("1390 and 1395 province slug sets must match exactly")

    sum_1390 = sum(float(pop_1390_by_slug[s]) for s in slugs)
    sum_1395 = sum(float(pop_1395_by_slug[s]) for s in slugs)
    if int(round(sum_1390)) != DELTA_NATIONAL_POP_1390:
        raise ValueError(
            f"1390 Tabas-adjusted population sum {int(round(sum_1390))} "
            f"!= {DELTA_NATIONAL_POP_1390}"
        )

    pairs: dict[str, tuple[dict[str, float], dict[str, float], str]] = {
        "population": (
            {s: float(pop_1390_by_slug[s]) for s in slugs},
            {s: float(pop_1395_by_slug[s]) for s in slugs},
            "desc",
        ),
        "population_share": (
            {s: float(pop_1390_by_slug[s]) / sum_1390 * 100.0 for s in slugs},
            {s: float(pop_1395_by_slug[s]) / sum_1395 * 100.0 for s in slugs},
            "desc",
        ),
        "population_density": (
            {s: float(pop_1390_by_slug[s]) / float(area_km2_by_slug[s]) for s in slugs},
            {s: float(pop_1395_by_slug[s]) / float(area_km2_by_slug[s]) for s in slugs},
            "desc",
        ),
    }

    indicators_out: dict[str, dict[str, Any]] = {}
    for mkey in DELTA_INDICATORS:
        prev_vals, now_vals, direction = pairs[mkey]
        r_prev = _rank_slugs(prev_vals, direction)
        r_now = _rank_slugs(now_vals, direction)
        rows: dict[str, dict[str, Any]] = {}
        shifted = 0
        for s in slugs:
            diff = r_prev[s] - r_now[s]  # positive = improved (moved toward rank 1)
            if diff != 0:
                shifted += 1
            rows[s] = {
                "prev": r_prev[s],
                "now": r_now[s],
                "delta": diff,
            }
        indicators_out[mkey] = {
            "prev_year": DELTA_PREV_YEAR,
            "now_year": DELTA_NOW_YEAR,
            "prev_label": DELTA_PREV_LABEL_FA,
            "now_label": DELTA_NOW_LABEL_FA,
            "shifted_count": shifted,
            "rows": rows,
        }

    return {
        "province": indicators_out,
    }

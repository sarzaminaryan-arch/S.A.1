"""Labour Force Survey (LFS) ingestion, validation, and parity checker (v2 Phase 10).

Keeps the four LFS artifacts in strict sync without ever fabricating figures:
    1. ``irangeo/raw/lfs_unemployment_<period_key>.csv`` (31 ``geo_id`` rows)
    2. ``irangeo/specs/lfs_unemployment.yaml`` (live metric spec)
    3. ``irangeo/data/out/lfs_unemployment_province.{json,csv}`` (via ``irangeo.engine``)
    4. ``wp-content/themes/sarzaminaryan-child/data/rankings-lfs.php`` (theme overlay)

Typical workflow once an official SCI PDF (e.g. ``nirooyekar05-02.pdf``) is verified:

    # 1. Generate a blank 31-province CSV template
    python3 -m irangeo ingest-lfs --template /tmp/lfs_1405_q2.template.csv

    # 2. Validate (dry-run) against GeoRegistry & CI/sanity rules
    python3 -m irangeo ingest-lfs --validate /tmp/lfs_1405_q2.csv \\
        --period-key 1405_q2 --period-fa "تابستان ۱۴۰۵" --data-year 1405 \\
        --national 7.8 --ci-low 7.4 --ci-high 8.2 \\
        --source-date "۱۴۰۵/۰۹/۱۱" \\
        --source-url "https://www.amar.org.ir/Portals/0/Articles/nirooyekar05-02.pdf" \\
        --confidence A --dry-run

    # 3. Apply atomically (archives previous period/national in rankings-lfs.php meta)
    python3 -m irangeo ingest-lfs ... --apply

    # 4. Parity check (also called by ``validate --check-build``)
    python3 -m irangeo ingest-lfs --check
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..engine import (
    load_observations_csv,
    rank_metric,
    write_ranking_csv,
    write_ranking_json,
)
from ..registry import PROVINCE_COUNT, GeoRegistry
from ..specs import SPECS_DIR, load_spec
from .export_php import DATA_OUT_DIR, THEME_DATA, _parse_exported_php

REPO_ROOT = Path(__file__).resolve().parents[2]
IRANGEO_DIR = REPO_ROOT / "irangeo"
RAW_DIR = IRANGEO_DIR / "raw"
LFS_SPEC_PATH = SPECS_DIR / "lfs_unemployment.yaml"
LFS_PHP_PATH = THEME_DATA / "rankings-lfs.php"
LFS_JSON_PATH = DATA_OUT_DIR / "lfs_unemployment_province.json"
LFS_CSV_OUT_PATH = DATA_OUT_DIR / "lfs_unemployment_province.csv"

METRIC_KEY = "lfs_unemployment"
VALID_CONFIDENCES = ("A", "B", "C")
PERIOD_KEY_RE = re.compile(r"^[0-9]{4}(_q[1-4]|_annual)$")
TEMPLATE_COLUMNS = ("geo_id", "slug", "name_fa", "raw_value", "source_ref")

# Official Persian alphabetical ordering used by SCI tables and rankings-lfs.php.
PHP_PROVINCE_ORDER: tuple[str, ...] = (
    "east-azerbaijan",
    "west-azerbaijan",
    "ardabil",
    "isfahan",
    "alborz",
    "ilam",
    "bushehr",
    "tehran",
    "chaharmahal-bakhtiari",
    "south-khorasan",
    "razavi-khorasan",
    "north-khorasan",
    "khuzestan",
    "zanjan",
    "semnan",
    "sistan-baluchestan",
    "fars",
    "qazvin",
    "qom",
    "kurdistan",
    "kerman",
    "kermanshah",
    "kohgiluyeh-boyer-ahmad",
    "golestan",
    "gilan",
    "lorestan",
    "mazandaran",
    "markazi",
    "hormozgan",
    "hamadan",
    "yazd",
)

_DIGIT_TO_ASCII = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫/", "01234567890123456789..")
_DIGIT_TO_FA = str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫")


def to_fa_num(value: float, decimals: int = 1) -> str:
    """Format a float with Persian digits and decimal separator (``٫``)."""
    return f"{value:.{decimals}f}".translate(_DIGIT_TO_FA)


def parse_rate_strict(raw: str) -> float | None:
    """Parse a percentage in [0.0, 100.0] allowing Persian/Arabic-Indic digits."""
    cleaned = raw.strip().replace("%", "").replace("٪", "").replace(" ", "")
    if not cleaned:
        return None
    cleaned = cleaned.translate(_DIGIT_TO_ASCII)
    if not re.fullmatch(r"\d+(?:\.\d{1,2})?", cleaned):
        return None
    val = float(cleaned)
    if not (0.0 <= val <= 100.0):
        return None
    return round(val, 1)


def parse_ci_fa(ci_text: str) -> tuple[float, float] | None:
    """Parse a Persian confidence interval like ``۷٫۰ تا ۷٫۷`` into ``(low, high)``."""
    ascii_text = ci_text.translate(_DIGIT_TO_ASCII)
    nums = re.findall(r"\d+(?:\.\d+)?", ascii_text)
    if len(nums) != 2:
        return None
    return float(nums[0]), float(nums[1])


@dataclass(frozen=True)
class LfsReleaseMeta:
    """Metadata required to stage or publish one complete 31-province LFS release."""

    period_key: str
    period_fa: str
    data_year: int
    national: float
    ci_low: float
    ci_high: float
    source_date: str
    source_url: str
    confidence: str = "A"
    retrieval_fa: str = ""
    source_org: str = "مرکز آمار ایران"
    prev_period_fa: str = ""
    prev_national: float | None = None


@dataclass
class LfsValidationReport:
    """Result of validating a candidate 31-province LFS CSV and release metadata."""

    meta: LfsReleaseMeta
    rows_seen: int = 0
    rows_valid: int = 0
    values_by_gid: dict[str, float] = field(default_factory=dict)
    values_by_slug: dict[str, float] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0 and self.rows_valid == PROVINCE_COUNT


def write_template(out_path: Path, reg: GeoRegistry | None = None) -> Path:
    """Write a blank UTF-8-SIG 31-province LFS CSV template in official SCI order."""
    registry = reg or GeoRegistry.load()
    by_slug = {p.slug: p for p in registry.provinces}
    ordered = [by_slug[s] for s in PHP_PROVINCE_ORDER if s in by_slug]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(TEMPLATE_COLUMNS)
        for prov in ordered:
            writer.writerow([prov.geo_id, prov.slug, prov.name_fa, "", ""])
    return out_path


def validate_lfs_csv(
    csv_path: Path,
    meta: LfsReleaseMeta,
    *,
    reg: GeoRegistry | None = None,
) -> LfsValidationReport:
    """Strictly validate a 31-province LFS CSV and release metadata."""
    registry = reg or GeoRegistry.load()
    report = LfsValidationReport(meta=meta)

    if not PERIOD_KEY_RE.fullmatch(meta.period_key):
        report.errors.append(
            f"Invalid period_key {meta.period_key!r}; expected e.g. '1405_q2' or '1405_annual'."
        )
    if meta.confidence not in VALID_CONFIDENCES:
        report.errors.append(
            f"Invalid confidence {meta.confidence!r}; expected one of {VALID_CONFIDENCES}."
        )
    if not (1390 <= meta.data_year <= 1450):
        report.errors.append(f"data_year {meta.data_year} outside [1390, 1450].")
    if not (0.0 <= meta.ci_low <= meta.national <= meta.ci_high <= 100.0):
        report.errors.append(
            f"National rate/CI invariant violated: "
            f"ci_low={meta.ci_low}, national={meta.national}, ci_high={meta.ci_high}."
        )
    if not meta.period_fa.strip():
        report.errors.append("period_fa must be non-empty.")
    if not meta.source_url.startswith(("https://", "http://")):
        report.errors.append(f"source_url must start with https:// or http://: {meta.source_url!r}")
    if meta.confidence == "A" and "amar.org.ir" not in meta.source_url:
        report.warnings.append(
            "confidence='A' normally cites amar.org.ir directly; confirm official PDF provenance."
        )

    if not csv_path.is_file():
        report.errors.append(f"Input CSV not found: {csv_path}")
        return report

    by_gid = {p.geo_id: p for p in registry.provinces}
    by_slug = {p.slug: p for p in registry.provinces}
    seen: set[str] = set()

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

            unit = by_gid.get(gid) or by_slug.get(slug)
            if unit is None:
                report.errors.append(
                    f"Line {line_no}: unknown province (geo_id={gid!r}, slug={slug!r})."
                )
                continue
            if gid and slug and unit.slug != slug:
                report.errors.append(
                    f"Line {line_no}: geo_id {gid} resolves to {unit.slug!r}, not {slug!r}."
                )
                continue
            if unit.geo_id in seen:
                report.errors.append(f"Line {line_no}: duplicate province {unit.geo_id}.")
                continue
            seen.add(unit.geo_id)

            val = parse_rate_strict(raw_str)
            if val is None:
                report.errors.append(
                    f"Line {line_no}: invalid percentage raw_value {raw_str!r} for {unit.slug}."
                )
                continue
            report.values_by_gid[unit.geo_id] = val
            report.values_by_slug[unit.slug] = val

    missing = sorted(set(by_gid) - set(report.values_by_gid))
    if missing:
        report.errors.append(
            f"Missing {len(missing)}/{PROVINCE_COUNT} provinces (first 5: {missing[:5]})."
        )

    report.rows_valid = len(report.values_by_gid)
    if report.rows_valid == PROVINCE_COUNT:
        min_v = min(report.values_by_gid.values())
        max_v = max(report.values_by_gid.values())
        if not (min_v <= meta.national <= max_v):
            report.errors.append(
                f"National rate {meta.national}% lies outside province range [{min_v}%, {max_v}%]."
            )
        # Soft check: 1395-population-weighted mean should sit within ~2.0 pp of SCI national.
        w_sum = 0.0
        vw_sum = 0.0
        for p in registry.provinces:
            if p.population_1395:
                w = float(p.population_1395)
                w_sum += w
                vw_sum += w * report.values_by_gid[p.geo_id]
        if w_sum > 0:
            w_mean = vw_sum / w_sum
            if abs(w_mean - meta.national) > 2.0:
                report.warnings.append(
                    f"Pop-weighted province mean ({w_mean:.2f}%) differs from national "
                    f"({meta.national:.1f}%) by more than 2.0 pp; double-check digits."
                )

    return report


def _php_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("'", "\\'")


def _render_yaml(meta: LfsReleaseMeta) -> str:
    source_id = f"sci-lfs-{meta.period_key.replace('_', '-')}"
    ci_fa = f"{to_fa_num(meta.ci_low)} تا {to_fa_num(meta.ci_high)}"
    nat_fa = to_fa_num(meta.national)
    lines = [
        f"key: {METRIC_KEY}",
        'label_fa: "نرخ بیکاری"',
        f'title_fa: "نرخ بیکاری استان‌ها — {meta.period_fa}"',
        "group: lfs",
        "levels: [province]",
        "kind: rate",
        'unit_fa: "٪"',
        'unit_long_fa: "درصد"',
        "decimals: 1",
        "direction: asc",
        "scale: 100",
        "min_population: 0",
        "min_coverage: 0.6",
        f"data_year: {meta.data_year}",
        f'period_label_fa: "{meta.period_fa}"',
        "population_basis_year: null",
        f"source_id: {source_id}",
        f'source_name: "{meta.source_org}"',
        f'source_url: "{meta.source_url}"',
        f'source_doc: "چکیدهٔ نتایج طرح آمارگیری نیروی کار — {meta.period_fa} '
        f'(منتشرشده {meta.source_date})"',
        'license: "دادهٔ پایه: مرکز آمار ایران (انتشار عمومی)."',
        'neutral_phrase_fa: "کمترین نرخ / بیشترین نرخ"',
        f'definition_fa: "نسبت جمعیت بیکار (۱۵ ساله و بیشتر، جویای کار، آمادهٔ کار و در هفتهٔ مرجع '
        f"شاغل نبودن) به جمعیت فعال ۱۵ ساله و بیشتر، ضربدر ۱۰۰. منبع: طرح آمارگیری نیروی کار مرکز "
        f'آمار ایران، {meta.period_fa}. مقدار کمتر = وضع بهتر؛ رتبهٔ ۱ کمترین نرخ است."',
        "status: live",
        "precise: true",
        f'default_confidence: "{meta.confidence}"',
        f'notes_fa: "رقم کشوری {nat_fa}٪ (فاصلهٔ اطمینان {ci_fa}٪). ویژهٔ ۳۱ استان."',
    ]
    return "\n".join(lines) + "\n"


def _render_php(report: LfsValidationReport) -> str:
    meta = report.meta
    ci_fa = f"{to_fa_num(meta.ci_low)} تا {to_fa_num(meta.ci_high)}"
    retrieval = meta.retrieval_fa or f"ورود و اعتبارسنجی خودکار با ingest-lfs ({meta.period_fa})"
    prev_nat_php = "null" if meta.prev_national is None else f"{meta.prev_national:.1f}"
    defn = (
        "نسبت جمعیت بیکار (۱۵ ساله و بیشتر، جویای کار، آمادهٔ کار و در هفتهٔ مرجع شاغل نبودن) "
        f"به جمعیت فعال ۱۵ ساله و بیشتر، ضربدر ۱۰۰. منبع: طرح آمارگیری نیروی کار مرکز آمار ایران، "
        f"{meta.period_fa}. مقدار کمتر = وضع بهتر؛ رتبهٔ ۱ کمترین نرخ است."
    )
    prov_lines = []
    for slug in PHP_PROVINCE_ORDER:
        val = report.values_by_slug[slug]
        pad = " " * max(1, 24 - len(slug))
        prov_lines.append(f"\t\t'{slug}'{pad}=> array( '{METRIC_KEY}' => {val:.1f} ),")

    return (
        "<?php\n"
        "/**\n"
        " * شاخص‌های طرح آمارگیری نیروی کار (لایهٔ دادهٔ رتبه‌بندی) — آخرین دورهٔ کاملِ منتشرشده.\n"
        " *\n"
        " * تولید و اعتبارسنجی‌شده با `python3 -m irangeo ingest-lfs`؛ بدون تغییر کد در جدول،\n"
        " * نقشه، صفحهٔ نخست، روش‌شناسی، JSON-LD و CSV بازتاب می‌یابد.\n"
        " *\n"
        f" * دورهٔ داده: {meta.period_fa} | درجهٔ اطمینان: {meta.confidence}\n"
        f" * منبع: {meta.source_org} — چکیدهٔ نتایج طرح آمارگیری نیروی کار، {meta.period_fa}.\n"
        " *\n"
        " * @package Sarzaminaryan_Child\n"
        " */\n\n"
        "if ( ! defined( 'ABSPATH' ) ) {\n"
        "\texit;\n"
        "}\n\n"
        "return array(\n"
        "\t'meta'       => array(\n"
        f"\t\t'lfs_period'        => '{_php_escape(meta.period_fa)}',\n"
        f"\t\t'lfs_source_org'    => '{_php_escape(meta.source_org)}',\n"
        f"\t\t'lfs_source_title'  => 'چکیدهٔ نتایج طرح آمارگیری نیروی کار — "
        f"{_php_escape(meta.period_fa)}',\n"
        f"\t\t'lfs_source_url'    => '{_php_escape(meta.source_url)}',\n"
        f"\t\t'lfs_source_date'   => '{_php_escape(meta.source_date)}',\n"
        f"\t\t'lfs_retrieval'     => '{_php_escape(retrieval)}',\n"
        f"\t\t'lfs_national_ci'   => '{_php_escape(ci_fa)}',\n"
        f"\t\t'lfs_confidence'    => '{meta.confidence}',\n"
        f"\t\t'lfs_prev_period'   => '{_php_escape(meta.prev_period_fa)}',\n"
        f"\t\t'lfs_prev_national' => {prev_nat_php},\n"
        "\t),\n"
        "\t'groups'     => array(\n"
        "\t\t'lfs' => 'بازار کار — طرح آمارگیری نیروی کار',\n"
        "\t),\n"
        "\t'indicators' => array(\n"
        "\t\t'lfs_unemployment' => array(\n"
        "\t\t\t'label'      => 'نرخ بیکاری',\n"
        f"\t\t\t'title'      => 'نرخ بیکاری استان‌ها — {_php_escape(meta.period_fa)}',\n"
        "\t\t\t'unit'       => '٪',\n"
        "\t\t\t'unit_long'  => 'درصد',\n"
        "\t\t\t'decimals'   => 1,\n"
        "\t\t\t'precise'    => true,\n"
        "\t\t\t'group'      => 'lfs',\n"
        "\t\t\t'direction'  => 'asc',\n"
        "\t\t\t'source'     => 'lfs',\n"
        "\t\t\t'levels'     => array( 'province' ),\n"
        f"\t\t\t'definition' => '{_php_escape(defn)}',\n"
        "\t\t),\n"
        "\t),\n"
        "\t'national'   => array(\n"
        f"\t\t'lfs_unemployment' => {meta.national:.1f},\n"
        "\t),\n"
        "\t'provinces'  => array(\n" + "\n".join(prov_lines) + "\n\t),\n"
        ");\n"
    )


def apply_lfs_report(
    report: LfsValidationReport,
    *,
    raw_dir: Path = RAW_DIR,
    spec_path: Path = LFS_SPEC_PATH,
    php_path: Path = LFS_PHP_PATH,
    out_dir: Path = DATA_OUT_DIR,
    reg: GeoRegistry | None = None,
) -> dict[str, Path]:
    """Write validated CSV, YAML spec, ranked JSON/CSV, and PHP overlay."""
    if not report.ok:
        raise RuntimeError(f"Refusing to apply invalid LFS report: {report.errors}")

    registry = reg or GeoRegistry.load()
    meta = report.meta

    raw_dir.mkdir(parents=True, exist_ok=True)
    spec_path.parent.mkdir(parents=True, exist_ok=True)
    php_path.parent.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    raw_path = raw_dir / f"{METRIC_KEY}_{meta.period_key}.csv"
    with raw_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["geo_id", "raw_value", "year", "confidence"])
        for gid in sorted(report.values_by_gid):
            writer.writerow(
                [gid, f"{report.values_by_gid[gid]:.1f}", str(meta.data_year), meta.confidence]
            )

    yaml_text = _render_yaml(meta)
    spec_path.write_text(yaml_text, encoding="utf-8", newline="\n")
    # load_spec validates every schema key and invariant on the written YAML.
    spec = load_spec(spec_path)
    if spec.key != METRIC_KEY:
        raise RuntimeError(f"Unexpected spec key after write: {spec.key!r}")

    obs = load_observations_csv(raw_path)
    ranked = rank_metric(registry, spec, obs, level="province", fail_on_low_coverage=True)
    json_path = out_dir / f"{METRIC_KEY}_province.json"
    csv_out_path = out_dir / f"{METRIC_KEY}_province.csv"
    write_ranking_json(ranked, json_path)
    write_ranking_csv(ranked, csv_out_path)

    php_text = _render_php(report)
    php_path.write_text(php_text, encoding="utf-8", newline="\n")

    return {
        "raw": raw_path,
        "spec": spec_path,
        "json": json_path,
        "csv_out": csv_out_path,
        "php": php_path,
    }


def _read_existing_prev(php_path: Path, new_period_fa: str) -> tuple[str, float | None]:
    if not php_path.is_file():
        return "", None
    parsed = _parse_exported_php(php_path.read_text(encoding="utf-8"))
    meta = parsed.get("meta", {}) if isinstance(parsed, dict) else {}
    nat = parsed.get("national", {}) if isinstance(parsed, dict) else {}
    old_period = str(meta.get("lfs_period") or "").strip()
    old_nat = nat.get(METRIC_KEY)
    if old_period and old_period != new_period_fa and isinstance(old_nat, int | float):
        return old_period, round(float(old_nat), 1)
    prev_p = str(meta.get("lfs_prev_period") or "").strip()
    prev_n = meta.get("lfs_prev_national")
    return prev_p, (round(float(prev_n), 1) if isinstance(prev_n, int | float) else None)


def check_parity(
    *,
    raw_dir: Path = RAW_DIR,
    spec_path: Path = LFS_SPEC_PATH,
    php_path: Path = LFS_PHP_PATH,
    json_path: Path = LFS_JSON_PATH,
    reg: GeoRegistry | None = None,
) -> list[str]:
    """Verify strict parity across LFS YAML spec, raw CSV, ranked JSON, and PHP overlay."""
    errors: list[str] = []
    registry = reg or GeoRegistry.load()

    if not spec_path.is_file():
        return [f"Missing LFS spec: {spec_path}"]
    if not php_path.is_file():
        return [f"Missing LFS PHP overlay: {php_path}"]
    if not json_path.is_file():
        return [f"Missing LFS ranked JSON: {json_path}"]

    spec = load_spec(spec_path)
    php_data: Any = _parse_exported_php(php_path.read_text(encoding="utf-8"))
    json_data: Any = json.loads(json_path.read_text(encoding="utf-8"))

    php_meta = php_data.get("meta", {})
    php_period = str(php_meta.get("lfs_period") or "")
    if php_period != spec.period_label_fa:
        errors.append(f"LFS period mismatch: spec={spec.period_label_fa!r} vs php={php_period!r}.")

    php_conf = str(php_meta.get("lfs_confidence") or "A")
    if php_conf not in VALID_CONFIDENCES:
        errors.append(f"Invalid lfs_confidence in PHP overlay: {php_conf!r}.")

    php_nat = php_data.get("national", {}).get(METRIC_KEY)
    if not isinstance(php_nat, int | float):
        errors.append("Missing numeric national.lfs_unemployment in PHP overlay.")
    else:
        ci_parsed = parse_ci_fa(str(php_meta.get("lfs_national_ci") or ""))
        if ci_parsed is None:
            errors.append(f"Unparseable lfs_national_ci: {php_meta.get('lfs_national_ci')!r}.")
        elif not (ci_parsed[0] <= float(php_nat) <= ci_parsed[1]):
            errors.append(f"National rate {php_nat} outside lfs_national_ci {ci_parsed}.")

    # Resolve matching raw CSV from spec.source_id (e.g. sci-lfs-1404-q2 -> 1404_q2).
    suffix = spec.source_id.removeprefix("sci-lfs-").replace("-", "_")
    raw_path = raw_dir / f"{METRIC_KEY}_{suffix}.csv"
    if not raw_path.is_file():
        errors.append(f"Missing matching raw CSV for source_id {spec.source_id!r}: {raw_path}")
        return errors

    by_gid = {p.geo_id: p.slug for p in registry.provinces}
    csv_by_slug: dict[str, float] = {}
    with raw_path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            gid = row["geo_id"].strip()
            slug = by_gid.get(gid)
            if slug is None:
                errors.append(f"Unknown geo_id {gid!r} in {raw_path.name}.")
                continue
            val = parse_rate_strict(row["raw_value"])
            if val is None:
                errors.append(f"Invalid raw_value {row['raw_value']!r} for {gid}.")
                continue
            csv_by_slug[slug] = val

    if len(csv_by_slug) != PROVINCE_COUNT:
        errors.append(f"Raw CSV {raw_path.name} has {len(csv_by_slug)} rows, expected 31.")

    php_provs = php_data.get("provinces", {})
    if len(php_provs) != PROVINCE_COUNT:
        errors.append(f"PHP overlay has {len(php_provs)} provinces, expected 31.")
    for slug, cval in sorted(csv_by_slug.items()):
        pval = (php_provs.get(slug) or {}).get(METRIC_KEY)
        if not isinstance(pval, int | float) or round(float(pval), 1) != cval:
            errors.append(f"CSV vs PHP mismatch for {slug}: csv={cval} php={pval!r}.")

    json_rows = {str(r["slug"]): r.get("value") for r in json_data.get("rows", [])}
    if json_data.get("metric", {}).get("source_id") != spec.source_id:
        errors.append(
            f"JSON source_id mismatch: {json_data.get('metric', {}).get('source_id')!r} "
            f"vs spec {spec.source_id!r}."
        )
    for slug, cval in sorted(csv_by_slug.items()):
        jval = json_rows.get(slug)
        if not isinstance(jval, int | float) or round(float(jval), 1) != cval:
            errors.append(f"CSV vs JSON mismatch for {slug}: csv={cval} json={jval!r}.")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="irangeo ingest-lfs",
        description="Validate, apply, or parity-check SCI Labour Force Survey releases.",
    )
    parser.add_argument("--template", type=Path, help="Write a blank 31-province CSV template.")
    parser.add_argument("--check", action="store_true", help="Check parity of live LFS files.")
    parser.add_argument("--validate", type=Path, help="Candidate 31-province LFS CSV to validate.")
    parser.add_argument("--period-key", help="Canonical key, e.g. 1405_q2 or 1405_annual.")
    parser.add_argument("--period-fa", help="Persian period label, e.g. 'تابستان ۱۴۰۵'.")
    parser.add_argument("--data-year", type=int, help="Solar Hijri year, e.g. 1405.")
    parser.add_argument("--national", type=float, help="National unemployment rate (%).")
    parser.add_argument("--ci-low", type=float, help="Lower bound of national 95% CI (%).")
    parser.add_argument("--ci-high", type=float, help="Upper bound of national 95% CI (%).")
    parser.add_argument("--source-date", default="", help="Persian release date, e.g. ۱۴۰۵/۰۹/۱۱.")
    parser.add_argument("--source-url", help="Official source document URL.")
    parser.add_argument("--confidence", choices=VALID_CONFIDENCES, default="A")
    parser.add_argument("--retrieval-fa", default="", help="Optional Persian provenance note.")
    parser.add_argument("--dry-run", action="store_true", help="Validate without writing files.")
    parser.add_argument("--apply", action="store_true", help="Write CSV, YAML, JSON, and PHP.")
    args = parser.parse_args(argv)

    if args.template:
        out = write_template(args.template)
        print(f"wrote {out}")
        return 0

    if args.check:
        errors = check_parity()
        if errors:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)
            return 1
        print("OK: LFS YAML, raw CSV, ranked JSON, and PHP overlay match (31 provinces).")
        return 0

    if not args.validate:
        parser.print_help()
        return 2

    required = (
        ("period_key", "--period-key"),
        ("period_fa", "--period-fa"),
        ("data_year", "--data-year"),
        ("national", "--national"),
        ("ci_low", "--ci-low"),
        ("ci_high", "--ci-high"),
        ("source_url", "--source-url"),
    )
    missing = [flag for attr, flag in required if getattr(args, attr) is None]
    if missing:
        parser.error(f"--validate requires: {', '.join(missing)}")
    if args.apply and args.dry_run:
        parser.error("Choose either --dry-run or --apply, not both")

    prev_period, prev_national = _read_existing_prev(LFS_PHP_PATH, args.period_fa)
    meta = LfsReleaseMeta(
        period_key=args.period_key,
        period_fa=args.period_fa,
        data_year=args.data_year,
        national=args.national,
        ci_low=args.ci_low,
        ci_high=args.ci_high,
        source_date=args.source_date,
        source_url=args.source_url,
        confidence=args.confidence,
        retrieval_fa=args.retrieval_fa,
        prev_period_fa=prev_period,
        prev_national=prev_national,
    )
    report = validate_lfs_csv(args.validate, meta)
    status = "OK" if report.ok else "FAIL"
    print(
        f"[{status}] ingest-lfs {meta.period_key}: valid={report.rows_valid}/{report.rows_seen} "
        f"national={meta.national:.1f}% ({meta.ci_low:.1f}-{meta.ci_high:.1f}%) "
        f"conf={meta.confidence} errors={len(report.errors)} warnings={len(report.warnings)}"
    )
    for err in report.errors:
        print(f"  ERROR: {err}", file=sys.stderr)
    for warn in report.warnings:
        print(f"  WARN:  {warn}")

    if not report.ok:
        return 1

    if args.apply:
        written = apply_lfs_report(report)
        for label, path in written.items():
            print(f"applied {label:7s}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Deterministic exporter and parity checker from ``irangeo`` JSON to WordPress PHP.

Generates ``wp-content/themes/sarzaminaryan-child/data/rankings-irangeo.php`` as a
read-only overlay loaded by ``sa_rankings_data()`` alongside ``data/rankings-lfs.php``.
No timestamps are written so repeated runs are byte-for-byte identical.

Usage:
    python3 -m irangeo export-php [--out PATH] [--check]
    python3 -m irangeo diff [--php PATH]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from .. import __version__
from ..registry import NATIONAL_AREA_KM2_1395, GeoRegistry
from ..specs import SPECS_DIR, MetricSpec, load_all_specs

IRANGEO_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = IRANGEO_DIR.parent
DATA_OUT_DIR = IRANGEO_DIR / "data" / "out"
THEME_DATA = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "data"
DEFAULT_OUT_PHP = THEME_DATA / "rankings-irangeo.php"

EXPORTABLE_STATUSES = frozenset({"live", "preview"})
VALUE_DECIMALS = 6

EXTRA_GROUP_LABELS_FA: dict[str, str] = {
    "geography": "جغرافیا و محیط",
    "climate": "اقلیم و آب‌وهوا",
    "society": "اجتماعی و خدمات",
    "tourism": "گردشگری و میراث جهانی",
    "composite": "شاخص‌های ترکیبی",
    "heritage": "میراث و اصالت",
}

PHP_HEADER = """\
<?php
/**
 * لایهٔ شاخص‌های محاسبه‌شدهٔ `irangeo` (پایتون ← وردپرس).
 *
 * تولیدشده به‌صورت خودکار و قطعی با دستور `python3 -m irangeo export-php` — دستی ویرایش نشود.
 * همهٔ محاسبه‌های رتبه، نرمال‌سازی (۰ تا ۱۰۰)، رده و رقم کشوری در پایتون (`irangeo/`)
 * انجام شده است و `sa_rankings_data()` این پرونده را کنار `data/rankings-lfs.php` بارگذاری می‌کند.
 *
 * برای راستی‌آزمایی هم‌خوانی: `python3 -m irangeo diff` و `python3 -m irangeo export-php --check`.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
\texit;
}

return """


def extract_php_section_keys(path: Path, section: str) -> set[str]:
    """Return 2-tab keys inside a top-level ``'<section>' => array(`` PHP block."""
    if not path.is_file():
        return set()
    keys: set[str] = set()
    in_block = False
    start_re = re.compile(rf"^\t'{re.escape(section)}'\s*=>\s*array\(")
    for line in path.read_text(encoding="utf-8").splitlines():
        if start_re.match(line):
            in_block = True
            continue
        if in_block and line.startswith("\t),"):
            break
        if in_block:
            match = re.match(r"^\t\t'([a-z0-9_]+)'\s*=>\s*", line)
            if match:
                keys.add(match.group(1))
    return keys


def extract_php_indicator_keys(path: Path) -> set[str]:
    """Return top-level indicator keys from a WordPress rankings PHP data file."""
    return extract_php_section_keys(path, "indicators")


def extract_php_live_indicator_keys(path: Path) -> set[str]:
    """Return indicator keys from ``rankings-irangeo.php`` whose ``status`` is ``live``."""
    if not path.is_file():
        return set()
    live: set[str] = set()
    in_ind = False
    current: str | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if re.match(r"^\t'indicators'\s*=>\s*array\(", line):
            in_ind = True
            continue
        if in_ind and line.startswith("\t),"):
            break
        if not in_ind:
            continue
        key_match = re.match(r"^\t\t'([a-z0-9_]+)'\s*=>\s*array\(", line)
        if key_match:
            current = key_match.group(1)
            continue
        if line.startswith("\t\t),"):
            current = None
            continue
        if current is not None and re.match(r"^\t\t\t'status'\s*=>\s*'live',", line):
            live.add(current)
    return live


def _php_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("'", "\\'")


def _php_scalar(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        text = f"{value:.{VALUE_DECIMALS}f}".rstrip("0")
        if text.endswith("."):
            text += "0"
        return "0.0" if text == "-0.0" else text
    if isinstance(value, str):
        return f"'{_php_escape(value)}'"
    raise TypeError(f"Unsupported PHP scalar type: {type(value).__name__}")


def _php_inline_value(value: Any) -> str:
    if isinstance(value, (dict, list)):
        return _php_inline_array(value)
    return _php_scalar(value)


def _php_inline_array(items: list[Any] | dict[str, Any]) -> str:
    if isinstance(items, dict):
        if not items:
            return "array()"
        parts = [f"'{_php_escape(str(k))}' => {_php_inline_value(v)}" for k, v in items.items()]
        return "array( " + ", ".join(parts) + " )"
    if not items:
        return "array()"
    return "array( " + ", ".join(_php_inline_value(v) for v in items) + " )"


def _php_block_array(mapping: dict[str, Any], indent: int) -> str:
    if not mapping:
        return "array()"
    pad = "\t" * indent
    close_pad = "\t" * (indent - 1)
    lines = ["array("]
    for key, val in mapping.items():
        if isinstance(val, dict):
            if val and all(not isinstance(v, (dict, list)) for v in val.values()) and indent >= 3:
                # Keep leaf row dicts compact when exporting province/county values & score tuples.
                if indent >= 4 or len(val) <= 2:
                    lines.append(f"{pad}'{_php_escape(key)}' => {_php_inline_array(val)},")
                    continue
            rendered = _php_block_array(val, indent + 1)
            lines.append(f"{pad}'{_php_escape(key)}' => {rendered},")
        elif isinstance(val, list):
            lines.append(f"{pad}'{_php_escape(key)}' => {_php_inline_array(val)},")
        else:
            lines.append(f"{pad}'{_php_escape(key)}' => {_php_scalar(val)},")
    lines.append(f"{close_pad})")
    return "\n".join(lines)


def _compute_national_value(
    spec: MetricSpec,
    payload: dict[str, Any],
    registry: GeoRegistry,
) -> float | None:
    """Compute weighted national aggregate strictly from raw sums (never average rates)."""
    ranked = [r for r in payload["rows"] if r.get("flag") is None and r.get("value") is not None]
    if not ranked:
        return None
    scale = float(spec.scale) if spec.scale is not None else 1.0
    if spec.kind == "density":
        num = sum(float(r["raw_value"]) for r in ranked if r.get("raw_value") is not None)
        den = 0.0
        for row in ranked:
            entity = registry.by_geo_id(str(row["geo_id"]))
            if entity is None or entity.area_km2 is None or entity.area_km2 <= 0:
                return None
            den += float(entity.area_km2)
        return round((num / den) * scale, VALUE_DECIMALS) if den > 0 else None
    if spec.kind == "per_capita":
        num = sum(float(r["raw_value"]) for r in ranked if r.get("raw_value") is not None)
        den = sum(float(r["population_1395"] or 0) for r in ranked)
        return round((num / den) * scale, VALUE_DECIMALS) if den > 0 else None
    if spec.kind == "absolute":
        return round(sum(float(r["value"]) for r in ranked), VALUE_DECIMALS)
    if spec.kind == "composite":
        raw_nat = payload.get("national_value")
        return round(float(raw_nat), VALUE_DECIMALS) if isinstance(raw_nat, int | float) else None
    if spec.national_value is not None:
        # Verified weighted aggregate computed strictly from raw sums/CAGR in the upstream builder.
        return round(float(spec.national_value), VALUE_DECIMALS)
    return None


def _select_export_specs(specs_dir: Path = SPECS_DIR) -> list[MetricSpec]:
    base_keys = extract_php_indicator_keys(THEME_DATA / "rankings.php")
    base_keys |= extract_php_indicator_keys(THEME_DATA / "rankings-lfs.php")
    all_specs = load_all_specs(specs_dir)
    selected = [
        spec
        for key, spec in sorted(all_specs.items())
        if key not in base_keys and spec.status in EXPORTABLE_STATUSES
    ]
    return selected


def build_export_payload(
    *,
    specs_dir: Path = SPECS_DIR,
    out_dir: Path = DATA_OUT_DIR,
    registry: GeoRegistry | None = None,
) -> dict[str, Any]:
    """Assemble the exact structured dict emitted to ``data/rankings-irangeo.php``."""
    reg = GeoRegistry.load() if registry is None else registry
    base_groups = extract_php_section_keys(THEME_DATA / "rankings.php", "groups")
    base_groups |= extract_php_section_keys(THEME_DATA / "rankings-lfs.php", "groups")

    selected = _select_export_specs(specs_dir)
    groups: dict[str, str] = {}
    indicators: dict[str, dict[str, Any]] = {}
    national: dict[str, float] = {}
    provinces: dict[str, dict[str, float]] = {}
    counties: dict[str, dict[str, float]] = {}
    scores: dict[str, dict[str, dict[str, dict[str, Any]]]] = {}

    for spec in selected:
        if spec.group not in base_groups and spec.group in EXTRA_GROUP_LABELS_FA:
            groups[spec.group] = EXTRA_GROUP_LABELS_FA[spec.group]

        level_payloads: dict[str, dict[str, Any]] = {}
        for level in spec.levels:
            json_path = out_dir / f"{spec.key}_{level}.json"
            if not json_path.is_file():
                raise FileNotFoundError(
                    f"Missing ranked artifact {json_path.name} for {spec.status} spec {spec.key!r}"
                )
            level_payloads[level] = json.loads(json_path.read_text(encoding="utf-8"))

        ref_level = "province" if "province" in level_payloads else spec.levels[0]
        ref_payload = level_payloads[ref_level]
        metric_meta = ref_payload["metric"]

        ind_def: dict[str, Any] = {
            "label": spec.label_fa,
            "title": spec.title_fa,
            "unit": spec.unit_fa,
            "unit_long": spec.unit_long_fa,
            "decimals": int(spec.decimals),
            "precise": bool(spec.precise),
            "group": spec.group,
            "direction": spec.direction,
            "direction_label": str(metric_meta["direction_label_fa"]),
            "source": "irangeo",
            "status": spec.status,
            "period_label": spec.period_label_fa,
            "data_year": int(spec.data_year),
            "source_name": spec.source_name,
            "source_doc": spec.source_doc,
            "source_url": spec.source_url,
            "normalization": str(ref_payload["method"]),
            "confidence": spec.default_confidence,
            "levels": list(spec.levels),
            "definition": spec.definition_fa,
        }
        if spec.palette is not None:
            ind_def["palette"] = spec.palette
        if spec.notes_fa:
            ind_def["notes"] = spec.notes_fa
        indicators[spec.key] = ind_def

        nat_val = _compute_national_value(spec, ref_payload, reg)
        if nat_val is not None:
            national[spec.key] = nat_val

        for level, payload in sorted(level_payloads.items()):
            target = provinces if level == "province" else counties
            level_scores = scores.setdefault(level, {})
            for row in sorted(payload["rows"], key=lambda r: str(r["slug"])):
                if row.get("flag") is not None or row.get("value") is None:
                    continue
                slug = str(row["slug"])
                val = round(float(row["value"]), VALUE_DECIMALS)
                target.setdefault(slug, {})[spec.key] = val
                level_scores.setdefault(slug, {})[spec.key] = {
                    "rank": int(row["rank_country"]),
                    "score": round(float(row["score"]), 2),
                    "tier": str(row["tier"]),
                    "stars": int(row["stars"]),
                    "confidence": str(row["confidence"]),
                    "method": str(payload["method"]),
                    "approx": row.get("confidence") == "C",
                }

    provinces = {slug: provinces[slug] for slug in sorted(provinces)}
    counties = {slug: counties[slug] for slug in sorted(counties)}
    scores = {
        lvl: {slug: scores[lvl][slug] for slug in sorted(scores[lvl])} for lvl in sorted(scores)
    }

    result: dict[str, Any] = {
        "meta": {
            "irangeo_schema": "irangeo-rank/1",
            "irangeo_version": __version__,
            "irangeo_national_area_km2": NATIONAL_AREA_KM2_1395,
        },
        "groups": groups,
        "indicators": indicators,
        "national": national,
        "provinces": provinces,
    }
    if counties:
        result["counties"] = counties
    result["scores"] = scores

    evo_path = out_dir / "evolution_meta.json"
    if evo_path.is_file():
        evo = json.loads(evo_path.read_text(encoding="utf-8"))
        for evo_key in ("sis_meta", "sis_clusters", "peer_groups", "rank_delta"):
            if evo_key in evo:
                result[evo_key] = evo[evo_key]

    return result


def render_php(payload: dict[str, Any]) -> str:
    """Render ``build_export_payload()`` as a formatted deterministic PHP file."""
    return PHP_HEADER + _php_block_array(payload, indent=1) + ";\n"


def _php_rank_rows(values: dict[str, float], direction: str) -> dict[str, int]:
    """Exact replica of ``sa_rankings_rank_rows()`` tie-handling (standard competition min-rank)."""
    ascending = direction == "asc"
    ordered = sorted(values.items(), key=lambda kv: (kv[1] if ascending else -kv[1], kv[0]))
    ranks: dict[str, int] = {}
    prev_val: float | None = None
    prev_rank = 0
    for pos, (slug, val) in enumerate(ordered, start=1):
        rank = prev_rank if (prev_val is not None and val == prev_val) else pos
        ranks[slug] = rank
        prev_val = val
        prev_rank = rank
    return ranks


def _parse_exported_php(text: str) -> dict[str, Any]:
    """Parse the constrained PHP array literal emitted by ``render_php()``."""
    marker = "\nreturn "
    idx = text.find(marker)
    if idx < 0:
        raise ValueError("Missing 'return ' expression in exported PHP file")
    src = text[idx + len(marker) :].strip()
    if src.endswith(";"):
        src = src[:-1].strip()
    pos = 0
    length = len(src)

    def skip_ws() -> None:
        nonlocal pos
        while pos < length and src[pos] in " \t\r\n":
            pos += 1

    def parse_string() -> str:
        nonlocal pos
        assert src[pos] == "'"
        pos += 1
        chars: list[str] = []
        while pos < length:
            ch = src[pos]
            if ch == "\\" and pos + 1 < length and src[pos + 1] in ("'", "\\"):
                chars.append(src[pos + 1])
                pos += 2
                continue
            if ch == "'":
                pos += 1
                return "".join(chars)
            chars.append(ch)
            pos += 1
        raise ValueError("Unterminated PHP single-quoted string")

    def parse_value() -> Any:
        nonlocal pos
        skip_ws()
        if src.startswith("array(", pos):
            pos += len("array(")
            skip_ws()
            if pos < length and src[pos] == ")":
                pos += 1
                return {}
            entries: list[tuple[Any, Any]] = []
            is_map: bool | None = None
            while pos < length:
                skip_ws()
                if src[pos] == ")":
                    pos += 1
                    break
                first = parse_value()
                skip_ws()
                if src.startswith("=>", pos):
                    if is_map is False:
                        raise ValueError("Mixed list and map in PHP array")
                    is_map = True
                    pos += 2
                    val = parse_value()
                    entries.append((first, val))
                else:
                    if is_map is True:
                        raise ValueError("Mixed map and list in PHP array")
                    is_map = False
                    entries.append((None, first))
                skip_ws()
                if pos < length and src[pos] == ",":
                    pos += 1
            return {k: v for k, v in entries} if is_map else [v for _, v in entries]
        if src[pos] == "'":
            return parse_string()
        for tok, val in (("true", True), ("false", False), ("null", None)):
            if src.startswith(tok, pos) and (
                pos + len(tok) == length or not src[pos + len(tok)].isalnum()
            ):
                pos += len(tok)
                return val
        num_match = re.match(r"-?\d+(?:\.\d+)?", src[pos:])
        if num_match:
            pos += num_match.end()
            raw = num_match.group(0)
            return float(raw) if "." in raw else int(raw)
        raise ValueError(f"Unexpected PHP token near: {src[pos : pos + 40]!r}")

    parsed = parse_value()
    if not isinstance(parsed, dict):
        raise ValueError("Exported PHP root must be an associative array")
    return parsed


def diff_php_export(
    *,
    php_path: Path = DEFAULT_OUT_PHP,
    specs_dir: Path = SPECS_DIR,
    out_dir: Path = DATA_OUT_DIR,
) -> tuple[list[str], int, int]:
    """Compare exported PHP overlay against fresh ``irangeo`` Python outputs."""
    errors: list[str] = []
    if not php_path.is_file():
        return ([f"Missing PHP overlay: {php_path}"], 0, 0)

    expected = build_export_payload(specs_dir=specs_dir, out_dir=out_dir)
    actual = _parse_exported_php(php_path.read_text(encoding="utf-8"))

    if actual.get("indicators", {}) != expected["indicators"]:
        errors.append("Indicator definitions differ between Python specs and PHP overlay")
    if actual.get("national", {}) != expected["national"]:
        errors.append(
            f"National values differ: php={actual.get('national')} vs py={expected['national']}"
        )
    for evo_key in ("sis_meta", "sis_clusters", "peer_groups", "rank_delta"):
        if evo_key in expected and actual.get(evo_key) != expected[evo_key]:
            errors.append(f"Evolution section {evo_key!r} differs between JSON and PHP overlay")

    reg = GeoRegistry.load()
    rows_checked = 0
    for spec in _select_export_specs(specs_dir):
        for level in spec.levels:
            json_path = out_dir / f"{spec.key}_{level}.json"
            py_data = json.loads(json_path.read_text(encoding="utf-8"))
            section = "provinces" if level == "province" else "counties"
            php_rows: dict[str, dict[str, Any]] = actual.get(section, {})
            php_vals: dict[str, float] = {}

            for row in py_data["rows"]:
                if row.get("flag") is not None or row.get("value") is None:
                    continue
                slug = str(row["slug"])
                rows_checked += 1
                py_val = round(float(row["value"]), VALUE_DECIMALS)
                php_entry = php_rows.get(slug, {})
                if spec.key not in php_entry:
                    errors.append(f"{spec.key}/{level}/{slug}: missing from PHP overlay")
                    continue
                php_val = float(php_entry[spec.key])
                php_vals[slug] = php_val
                if abs(py_val - php_val) > 1e-6:
                    errors.append(f"{spec.key}/{level}/{slug}: value php={php_val} vs py={py_val}")

                if spec.kind == "density":
                    ent = reg.by_geo_id(str(row["geo_id"]))
                    assert ent is not None and ent.area_km2 is not None
                    recalc = round(float(row["raw_value"]) / float(ent.area_km2), VALUE_DECIMALS)
                    if abs(recalc - php_val) > 1e-6:
                        errors.append(
                            f"{spec.key}/{level}/{slug}: pop/area={recalc} vs php={php_val}"
                        )

                php_score = actual.get("scores", {}).get(level, {}).get(slug, {}).get(spec.key)
                py_score = {
                    "rank": int(row["rank_country"]),
                    "score": round(float(row["score"]), 2),
                    "tier": str(row["tier"]),
                    "stars": int(row["stars"]),
                    "confidence": str(row["confidence"]),
                    "method": str(py_data["method"]),
                    "approx": row.get("confidence") == "C",
                }
                if php_score != py_score:
                    errors.append(
                        f"{spec.key}/{level}/{slug}: score php={php_score} vs py={py_score}"
                    )

            php_ranks = _php_rank_rows(php_vals, spec.direction)
            for row in py_data["rows"]:
                if row.get("flag") is not None or row.get("value") is None:
                    continue
                slug = str(row["slug"])
                if php_ranks.get(slug) != int(row["rank_country"]):
                    errors.append(
                        f"{spec.key}/{level}/{slug}: rank php={php_ranks.get(slug)} "
                        f"vs py={row['rank_country']}"
                    )

    return (errors, len(expected["indicators"]), rows_checked)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="irangeo export-php",
        description="Export ranked irangeo overlays into WordPress PHP.",
    )
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_PHP)
    parser.add_argument("--check", action="store_true", help="Exit 1 if file is out of date.")
    args = parser.parse_args(argv)

    payload = build_export_payload()
    rendered = render_php(payload)

    if args.check:
        if not args.out.is_file() or args.out.read_text(encoding="utf-8") != rendered:
            print(
                f"ERROR: {args.out} is out of date. Run: python3 -m irangeo export-php",
                file=sys.stderr,
            )
            return 1
        print(
            f"OK: {args.out.name} matches deterministic export "
            f"({len(payload['indicators'])} indicator(s), {len(payload['provinces'])} province(s))."
        )
        return 0

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(rendered, encoding="utf-8", newline="\n")
    print(
        f"OK: wrote {args.out} ({len(payload['indicators'])} indicator(s), "
        f"{len(payload['provinces'])} province(s), {len(rendered.encode('utf-8'))} bytes)."
    )
    return 0


def diff_main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="irangeo diff",
        description="Verify zero drift between Python JSON outputs and PHP overlay.",
    )
    parser.add_argument("--php", type=Path, default=DEFAULT_OUT_PHP)
    args = parser.parse_args(argv)

    errors, n_metrics, n_rows = diff_php_export(php_path=args.php)
    if errors:
        for err in errors:
            print(f"DIFF: {err}", file=sys.stderr)
        print(f"ERROR: {len(errors)} mismatch(es) found.", file=sys.stderr)
        return 1
    print(f"OK: diff 0 mismatches across {n_metrics} metric(s), {n_rows} row(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

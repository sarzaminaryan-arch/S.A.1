"""Metric specification loader and strict validator (YAML, PyYAML optional).

Follows the repository convention from ``ai_cleaner/patterns.py``: uses
``yaml.safe_load`` whenever PyYAML is installed, and falls back to a strict
standard-library YAML-subset parser (flat mappings, inline/block lists,
booleans, ints, floats, null, single/double-quoted strings) so Phase 0+ runs
offline on pure Python 3.11+.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SPECS_DIR = Path(__file__).resolve().parent

VALID_LEVELS = frozenset({"province", "county"})
VALID_DIRECTIONS = frozenset({"asc", "desc"})
VALID_KINDS = frozenset(
    {"absolute", "rate", "share", "ratio", "per_capita", "density", "median", "composite"}
)
VALID_STATUSES = frozenset({"draft", "preview", "live", "retired"})
VALID_GROUPS = frozenset(
    {
        "population",
        "economy",
        "education",
        "lfs",
        "geography",
        "climate",
        "society",
        "tourism",
        "composite",
        "heritage",
    }
)
VALID_NORMALIZATIONS = frozenset(
    {"percentile", "log_minmax", "winsor_minmax", "target", "year_age"}
)
VALID_CONFIDENCES = frozenset({"A", "B", "C"})
VALID_PALETTES = frozenset({"sequential", "semantic"})
KEY_RE = re.compile(r"^[a-z][a-z0-9_]{1,63}$")

REQUIRED_FIELDS = frozenset(
    {
        "key",
        "label_fa",
        "title_fa",
        "group",
        "levels",
        "kind",
        "unit_fa",
        "unit_long_fa",
        "decimals",
        "direction",
        "scale",
        "min_population",
        "min_coverage",
        "data_year",
        "period_label_fa",
        "population_basis_year",
        "source_id",
        "source_name",
        "source_url",
        "source_doc",
        "license",
        "neutral_phrase_fa",
        "definition_fa",
        "status",
    }
)
OPTIONAL_FIELDS = frozenset(
    {
        "precise",
        "notes_fa",
        "normalization",
        "target_value",
        "reference_year",
        "winsor_low",
        "winsor_high",
        "allow_negative",
        "default_confidence",
        "palette",
        "national_value",
    }
)
ALL_FIELDS = REQUIRED_FIELDS | OPTIONAL_FIELDS


class SpecValidationError(ValueError):
    """Raised when a metric-spec YAML file violates the schema."""


def _parse_scalar(raw: str) -> Any:
    val = raw.strip()
    if val in ("null", "Null", "NULL", "~", ""):
        return None
    if val in ("true", "True", "TRUE"):
        return True
    if val in ("false", "False", "FALSE"):
        return False
    if len(val) >= 2 and val[0] == "'" and val[-1] == "'":
        return val[1:-1].replace("''", "'")
    if len(val) >= 2 and val[0] == '"' and val[-1] == '"':
        inner = val[1:-1]
        return (
            inner.replace('\\"', '"')
            .replace("\\n", "\n")
            .replace("\\t", "\t")
            .replace("\\\\", "\\")
        )
    if re.fullmatch(r"-?\d+", val):
        return int(val)
    if re.fullmatch(r"-?\d+\.\d+", val):
        return float(val)
    if ": " in val or val.endswith(":"):
        raise SpecValidationError(f"Unquoted colon in YAML scalar (quote it): {val!r}")
    return val


def _strip_inline_comment(text: str) -> str:
    in_single = False
    in_double = False
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and in_double:
            i += 2
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double and (i == 0 or text[i - 1].isspace()):
            return text[:i].rstrip()
        i += 1
    return text.rstrip()


def _parse_inline_list(raw: str) -> list[Any]:
    inner = raw[1:-1].strip()
    if not inner:
        return []
    items: list[str] = []
    buf: list[str] = []
    in_single = False
    in_double = False
    for ch in inner:
        if ch == "'" and not in_double:
            in_single = not in_single
            buf.append(ch)
        elif ch == '"' and not in_single:
            in_double = not in_double
            buf.append(ch)
        elif ch == "," and not in_single and not in_double:
            items.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    items.append("".join(buf).strip())
    return [_parse_scalar(item) for item in items]


def parse_simple_yaml(text: str) -> dict[str, Any]:
    """Parse a flat YAML mapping (with simple block/inline lists) without PyYAML."""
    data: dict[str, Any] = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        raw_line = lines[i]
        stripped = _strip_inline_comment(raw_line).strip()
        i += 1
        if not stripped:
            continue
        if raw_line.startswith((" ", "\t")):
            raise SpecValidationError(f"Unexpected indentation at line {i}: {raw_line!r}")
        if ":" not in stripped:
            raise SpecValidationError(f"Expected 'key: value' at line {i}: {raw_line!r}")
        key, rest = stripped.split(":", 1)
        key = key.strip()
        rest = rest.strip()
        if not rest:
            items: list[Any] = []
            while i < len(lines):
                nxt = _strip_inline_comment(lines[i])
                if not nxt.strip():
                    i += 1
                    continue
                if re.match(r"^\s+-\s+", nxt):
                    item_raw = re.sub(r"^\s+-\s+", "", nxt, count=1)
                    items.append(_parse_scalar(item_raw))
                    i += 1
                else:
                    break
            data[key] = items if items else None
        elif rest.startswith("[") and rest.endswith("]"):
            data[key] = _parse_inline_list(rest)
        else:
            data[key] = _parse_scalar(rest)
    return data


def load_yaml_mapping(text: str, *, force_stdlib: bool = False) -> dict[str, Any]:
    """Load a YAML mapping via PyYAML when available, else stdlib fallback."""
    if not force_stdlib:
        try:
            import yaml  # type: ignore[import-not-found]
        except ImportError:
            pass
        else:
            loaded = yaml.safe_load(text)
            if not isinstance(loaded, dict):
                raise SpecValidationError("Metric spec root must be a YAML mapping")
            return loaded
    return parse_simple_yaml(text)


@dataclass(frozen=True, slots=True)
class MetricSpec:
    """Validated specification for a single ranking metric."""

    key: str
    label_fa: str
    title_fa: str
    group: str
    levels: tuple[str, ...]
    kind: str
    unit_fa: str
    unit_long_fa: str
    decimals: int
    direction: str
    scale: int | float | None
    min_population: int
    min_coverage: float
    data_year: int
    period_label_fa: str
    population_basis_year: int | None
    source_id: str
    source_name: str
    source_url: str
    source_doc: str
    license: str
    neutral_phrase_fa: str
    definition_fa: str
    status: str
    precise: bool = False
    notes_fa: str | None = None
    normalization: str = "percentile"
    target_value: float | None = None
    reference_year: int | None = None
    winsor_low: float = 5.0
    winsor_high: float = 95.0
    allow_negative: bool = False
    default_confidence: str = "A"
    palette: str | None = None
    national_value: float | None = None

    @property
    def higher_is_better(self) -> bool:
        return self.direction == "desc"

    @property
    def direction_label_fa(self) -> str:
        return "کمتر = بهتر" if self.direction == "asc" else "بیشتر = رتبهٔ ۱"


def validate_spec_dict(raw: dict[str, Any], *, expected_key: str | None = None) -> MetricSpec:
    """Validate a parsed metric-spec mapping and return a ``MetricSpec``."""
    keys = set(raw.keys())
    missing = sorted(REQUIRED_FIELDS - keys)
    if missing:
        raise SpecValidationError(f"Missing required field(s): {', '.join(missing)}")
    unknown = sorted(keys - ALL_FIELDS)
    if unknown:
        raise SpecValidationError(f"Unknown field(s): {', '.join(unknown)}")

    key = raw["key"]
    if not isinstance(key, str) or not KEY_RE.fullmatch(key):
        raise SpecValidationError(f"Invalid metric key: {key!r}")
    if expected_key is not None and key != expected_key:
        raise SpecValidationError(f"Filename stem {expected_key!r} != spec key {key!r}")

    for field in (
        "label_fa",
        "title_fa",
        "unit_long_fa",
        "period_label_fa",
        "source_id",
        "source_name",
        "source_doc",
        "license",
        "neutral_phrase_fa",
        "definition_fa",
    ):
        val = raw[field]
        if not isinstance(val, str) or not val.strip():
            raise SpecValidationError(f"Field {field!r} must be a non-empty string")

    if raw["unit_fa"] is None:
        unit_fa = ""
    elif isinstance(raw["unit_fa"], str):
        unit_fa = raw["unit_fa"]
    else:
        raise SpecValidationError("Field 'unit_fa' must be a string")

    source_url = raw["source_url"]
    if not isinstance(source_url, str) or not source_url.startswith(("https://", "http://")):
        raise SpecValidationError(f"Field 'source_url' must be an http(s) URL: {source_url!r}")

    group = raw["group"]
    if group not in VALID_GROUPS:
        raise SpecValidationError(f"Invalid group {group!r}; allowed: {sorted(VALID_GROUPS)}")

    levels_raw = raw["levels"]
    if (
        not isinstance(levels_raw, list)
        or not levels_raw
        or any(not isinstance(lv, str) or lv not in VALID_LEVELS for lv in levels_raw)
    ):
        raise SpecValidationError(f"Invalid levels {levels_raw!r}")
    if len(set(levels_raw)) != len(levels_raw):
        raise SpecValidationError(f"Duplicate entries in levels: {levels_raw!r}")

    kind = raw["kind"]
    if kind not in VALID_KINDS:
        raise SpecValidationError(f"Invalid kind {kind!r}; allowed: {sorted(VALID_KINDS)}")

    direction = raw["direction"]
    if direction not in VALID_DIRECTIONS:
        raise SpecValidationError(f"Invalid direction {direction!r}; expected 'asc' or 'desc'")

    status = raw["status"]
    if status not in VALID_STATUSES:
        raise SpecValidationError(f"Invalid status {status!r}; allowed: {sorted(VALID_STATUSES)}")

    decimals = raw["decimals"]
    if isinstance(decimals, bool) or not isinstance(decimals, int) or not (0 <= decimals <= 6):
        raise SpecValidationError(f"Invalid decimals {decimals!r}; expected int 0..6")

    scale = raw["scale"]
    if scale is not None and (
        isinstance(scale, bool) or not isinstance(scale, (int, float)) or scale <= 0
    ):
        raise SpecValidationError(f"Invalid scale {scale!r}; expected positive number or null")

    min_pop = raw["min_population"]
    if isinstance(min_pop, bool) or not isinstance(min_pop, int) or min_pop < 0:
        raise SpecValidationError(f"Invalid min_population {min_pop!r}; expected int >= 0")

    min_cov = raw["min_coverage"]
    if isinstance(min_cov, bool) or not isinstance(min_cov, (int, float)) or not (0 < min_cov <= 1):
        raise SpecValidationError(f"Invalid min_coverage {min_cov!r}; expected float in (0, 1]")

    data_year = raw["data_year"]
    if (
        isinstance(data_year, bool)
        or not isinstance(data_year, int)
        or not (1300 <= data_year <= 2100)
    ):
        raise SpecValidationError(f"Invalid data_year {data_year!r}")

    pop_year = raw["population_basis_year"]
    if pop_year is not None and (
        isinstance(pop_year, bool)
        or not isinstance(pop_year, int)
        or not (1300 <= pop_year <= 2100)
    ):
        raise SpecValidationError(f"Invalid population_basis_year {pop_year!r}")

    precise = raw.get("precise", False)
    if not isinstance(precise, bool):
        raise SpecValidationError(f"Invalid precise {precise!r}; expected bool")

    notes_fa = raw.get("notes_fa")
    if notes_fa is not None and not isinstance(notes_fa, str):
        raise SpecValidationError("Field 'notes_fa' must be a string or null")

    normalization = raw.get("normalization", "percentile")
    if normalization not in VALID_NORMALIZATIONS:
        raise SpecValidationError(
            f"Invalid normalization {normalization!r}; allowed: {sorted(VALID_NORMALIZATIONS)}"
        )

    target_value = raw.get("target_value")
    if target_value is not None and (
        isinstance(target_value, bool)
        or not isinstance(target_value, int | float)
        or target_value <= 0
    ):
        raise SpecValidationError(f"Invalid target_value {target_value!r}; expected > 0 or null")

    reference_year = raw.get("reference_year")
    if reference_year is not None and (
        isinstance(reference_year, bool)
        or not isinstance(reference_year, int)
        or not (1300 <= reference_year <= 2100)
    ):
        raise SpecValidationError(f"Invalid reference_year {reference_year!r}")

    winsor_low = raw.get("winsor_low", 5.0)
    winsor_high = raw.get("winsor_high", 95.0)
    if (
        isinstance(winsor_low, bool)
        or isinstance(winsor_high, bool)
        or not isinstance(winsor_low, int | float)
        or not isinstance(winsor_high, int | float)
        or not (0 <= winsor_low < winsor_high <= 100)
    ):
        raise SpecValidationError(
            f"Invalid winsor bounds ({winsor_low!r}, {winsor_high!r}); need 0 <= low < high <= 100"
        )

    allow_negative = raw.get("allow_negative", False)
    if not isinstance(allow_negative, bool):
        raise SpecValidationError(f"Invalid allow_negative {allow_negative!r}; expected bool")

    default_confidence = raw.get("default_confidence", "A")
    if default_confidence not in VALID_CONFIDENCES:
        raise SpecValidationError(
            f"Invalid default_confidence {default_confidence!r}; expected A, B, or C"
        )

    palette = raw.get("palette")
    if palette is not None and palette not in VALID_PALETTES:
        raise SpecValidationError(
            f"Invalid palette {palette!r}; expected one of {sorted(VALID_PALETTES)} or null"
        )

    national_value = raw.get("national_value")
    if national_value is not None:
        if isinstance(national_value, bool) or not isinstance(national_value, int | float):
            raise SpecValidationError(
                f"Invalid national_value {national_value!r}; expected number or null"
            )
        if national_value != national_value or national_value in (float("inf"), float("-inf")):
            raise SpecValidationError(f"Non-finite national_value {national_value!r}")
        if not allow_negative and national_value < 0:
            raise SpecValidationError(
                f"Negative national_value {national_value!r} requires allow_negative: true"
            )

    return MetricSpec(
        key=key,
        label_fa=raw["label_fa"].strip(),
        title_fa=raw["title_fa"].strip(),
        group=group,
        levels=tuple(levels_raw),
        kind=kind,
        unit_fa=unit_fa,
        unit_long_fa=raw["unit_long_fa"].strip(),
        decimals=decimals,
        direction=direction,
        scale=scale,
        min_population=min_pop,
        min_coverage=float(min_cov),
        data_year=data_year,
        period_label_fa=raw["period_label_fa"].strip(),
        population_basis_year=pop_year,
        source_id=raw["source_id"].strip(),
        source_name=raw["source_name"].strip(),
        source_url=source_url.strip(),
        source_doc=raw["source_doc"].strip(),
        license=raw["license"].strip(),
        neutral_phrase_fa=raw["neutral_phrase_fa"].strip(),
        definition_fa=raw["definition_fa"].strip(),
        status=status,
        precise=precise,
        notes_fa=notes_fa.strip() if notes_fa else None,
        normalization=str(normalization),
        target_value=None if target_value is None else float(target_value),
        reference_year=reference_year,
        winsor_low=float(winsor_low),
        winsor_high=float(winsor_high),
        allow_negative=allow_negative,
        default_confidence=str(default_confidence),
        palette=None if palette is None else str(palette),
        national_value=None if national_value is None else float(national_value),
    )


def load_spec(path: Path, *, force_stdlib: bool = False) -> MetricSpec:
    """Load and validate a single ``.yaml`` metric specification file."""
    text = path.read_text(encoding="utf-8")
    raw = load_yaml_mapping(text, force_stdlib=force_stdlib)
    try:
        return validate_spec_dict(raw, expected_key=path.stem)
    except SpecValidationError as exc:
        raise SpecValidationError(f"{path.name}: {exc}") from exc


def load_all_specs(directory: Path = SPECS_DIR) -> dict[str, MetricSpec]:
    """Load every non-template ``*.yaml`` spec in ``directory``."""
    specs: dict[str, MetricSpec] = {}
    for path in sorted(directory.glob("*.yaml")):
        if path.name.startswith("_"):
            continue
        spec = load_spec(path)
        if spec.key in specs:
            raise SpecValidationError(f"Duplicate metric key: {spec.key}")
        specs[spec.key] = spec
    return specs

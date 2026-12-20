"""Deterministic builder for the fourth ranking dimension: «اصالت / دیرینگی تاریخی».

Merges the three city datasets of this repository (``data/phase1`` — ancient cities,
``data/phase2`` — cities created/upgraded since 1300 SH, ``data/phase3`` — new and
under-construction cities), scores every city, aggregates to counties and provinces,
and emits engine-ready artifacts through the standard ``irangeo`` ranking pipeline.

Method (owner spec, گام ۲ تا ۵):
  - ``years_before_now`` = 2025 - (shamsi + 621); else 2025 - gregorian year; else the
    ``MANUAL_BCE_MAP`` numeric year for phase-1 free text (negative = BCE); else null.
  - Base bucket: >2000 → 100 | 1000–2000 → 85 | 500–1000 → 70 | 100–500 → 50 |
    45–100 → 30 | 5–45 → 10 | <5 or null → 5 | status «در حال ایجاد» → 3.
  - Confidence factor: high 1.00, medium 0.85, low 0.60, null 0.50.
  - ``antiquity_score`` = min(100, base × factor + 5 if provincial capital).
  - county_antiquity  = 0.65·max + 0.20·avg_top3 + 0.15·(100·ancient_ratio).
  - province_antiquity = 0.60·max + 0.25·avg_top3_counties +
    0.15·(100·ancient_county_ratio) with the ratio over ALL registry counties.
  - Scores are ranked with the shared engine (``direction: desc``,
    ``normalization: target`` with ``target_value: 100`` so score == value on the
    site's 0..100 scale — the same composite convention as SIS).

Outputs (UTF-8 LF, deterministic, no timestamps):
  - ``irangeo/raw/antiquity_county.csv`` / ``irangeo/raw/antiquity_province.csv``
  - ``irangeo/data/out/antiquity_cities.json``
  - ``irangeo/data/out/antiquity_county.json`` / ``antiquity_province.json``
  - ``irangeo/data/out/antiquity_county_detail.json`` / ``antiquity_province_detail.json``
  - ``irangeo/data/out/antiquity_meta.json``

Usage:
    python3 -m irangeo.scripts.build_antiquity [--check]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from ..engine import RawObservation, rank_metric
from ..registry import GeoLookupError, GeoRegistry
from ..specs import SPECS_DIR, load_spec

REPO_ROOT = Path(__file__).resolve().parents[2]
IRANGEO_DIR = REPO_ROOT / "irangeo"
RAW_DIR = IRANGEO_DIR / "raw"
DATA_OUT_DIR = IRANGEO_DIR / "data" / "out"
PHASE_DIRS = {
    1: REPO_ROOT / "data" / "phase1" / "ancient_cities_phase1.json",
    2: REPO_ROOT / "data" / "phase2" / "modern_cities_phase2.json",
    3: REPO_ROOT / "data" / "phase3" / "new_cities_phase3.json",
}

REFERENCE_YEAR_CE = 2025
STATUS_UNDER_CONSTRUCTION = "در حال ایجاد"
STATUS_ESTABLISHED = "تأسیس‌شده"

# (lower bound inclusive, score, era label) for years_before_now after the >2000 branch.
BUCKETS: tuple[tuple[int, int, str], ...] = (
    (1000, 85, "قرون اولیهٔ اسلامی (۱۰۰۰ تا ۲۰۰۰ سال پیش)"),
    (500, 70, "میانهٔ اسلامی (۵۰۰ تا ۱۰۰۰ سال پیش)"),
    (100, 50, "صفوی و قاجار (۱۰۰ تا ۵۰۰ سال پیش)"),
    (45, 30, "پهلوی (۴۵ تا ۱۰۰ سال پیش)"),
    (5, 10, "پس از انقلاب (۵ تا ۴۵ سال پیش)"),
)
ERA_ANCIENT = "پیش از اسلام (بیش از ۲۰۰۰ سال پیش)"
ERA_NO_DATE = "تازه‌تأسیس یا بدون تاریخ معتبر"

CONFIDENCE_FACTOR: dict[str | None, float] = {
    "high": 1.00,
    "medium": 0.85,
    "low": 0.60,
    None: 0.50,
}
CONFIDENCE_GRADE: dict[str | None, str] = {"high": "A", "medium": "B", "low": "C", None: "C"}

IMPORTANT_BONUS = 5
COUNTY_WEIGHTS = (0.65, 0.20, 0.15)
PROVINCE_WEIGHTS = (0.60, 0.25, 0.15)
COUNTY_ANCIENT_THRESHOLD = 70
PROVINCE_ANCIENT_THRESHOLD = 60

# Phase-1 free-text dates → numeric year (negative = BCE). Every basis is copied from
# the record's own sourced `founding_date_approx` (sources live in data/phase1).
MANUAL_BCE_MAP: dict[str, dict[str, Any]] = {
    "شوش": {"year": -4000, "basis": "حدود ۴۰۰۰ پیش از میلاد (شکل‌گیری شهری)"},
    "همدان (هگمتانه)": {"year": -650, "basis": "قرن هفتم پیش از میلاد (بنیان‌گذاری مادها)"},
    "شهر سوخته": {"year": -3200, "basis": "حدود ۳۲۰۰ پیش از میلاد"},
    "کاشان (تپه سیلک)": {"year": -5500, "basis": "هزارهٔ ششم پیش از میلاد"},
    "دامغان (تپه حصار)": {"year": -2500, "basis": "هزارهٔ چهارم تا اول پیش از میلاد (میانه)"},
    "جیرفت": {"year": -3000, "basis": "اوایل هزارهٔ سوم پیش از میلاد"},
    "ری": {"year": -6000, "basis": "حدود ۶۰۰۰ پیش از میلاد (سکونت مداوم)"},
    "تخت جمشید (پارسه)": {"year": -518, "basis": "۵۱۸ پیش از میلاد"},
    "پاسارگاد": {"year": -550, "basis": "حدود ۵۵۰ پیش از میلاد"},
    "بیشاپور": {"year": 266, "basis": "۲۶۶ میلادی"},
    "استخر": {"year": -4000, "basis": "حدود ۴۰۰۰ پیش از میلاد (معادل تقریبی قدمت شش‌هزارساله)"},
    "شاپورخواست (خرم‌آباد)": {
        "year": 240,
        "basis": "دورهٔ ساسانی، به فرمان شاپور اول (سدهٔ سوم میلادی)",
    },
    "نیشابور": {"year": 250, "basis": "میانهٔ سدهٔ سوم میلادی (به فرمان شاپور اول)"},
    "ارگ بم": {"year": -500, "basis": "حدود ۵۰۰ پیش از میلاد (دورهٔ اشکانی–ساسانی)"},
    "تبریز": {"year": 350, "basis": "سدهٔ سوم تا چهارم میلادی (میانه)"},
    "اصفهان": {
        "year": -500,
        "basis": "پیش از اسلام (نام کهن گی/جی؛ عدد مبنا: سدهٔ ششم تا پنجم پیش از میلاد)",
    },
    "شیراز": {"year": 300, "basis": "پیش از اسلام: قلعهٔ دورهٔ ساسانی (عدد مبنا: سدهٔ سوم میلادی)"},
    "یزد": {
        "year": -500,
        "basis": "پیش از اسلام، شواهد دورهٔ هخامنشی (عدد مبنا: سدهٔ ششم تا پنجم پیش از میلاد)",
    },
}

# Phase-1 records carry no `county` field; these are their registry counties.
P1_COUNTY_MAP: dict[str, str] = {
    "شوش": "شوش",
    "همدان (هگمتانه)": "همدان",
    "شهر سوخته": "زابل",
    "کاشان (تپه سیلک)": "کاشان",
    "دامغان (تپه حصار)": "دامغان",
    "جیرفت": "جیرفت",
    "ری": "ری",
    "تخت جمشید (پارسه)": "مرودشت",
    "پاسارگاد": "پاسارگاد",
    "بیشاپور": "کازرون",
    "استخر": "مرودشت",
    "شاپورخواست (خرم‌آباد)": "خرم‌آباد",
    "نیشابور": "نیشابور",
    "ارگ بم": "بم",
    "تبریز": "تبریز",
    "اصفهان": "اصفهان",
    "شیراز": "شیراز",
    "یزد": "یزد",
}

# Phase-2 records with an empty `county` cell whose administrative affiliation is
# documented (each entry carries its own basis + source; appended to the record).
COUNTY_FALLBACK_MAP: dict[str, dict[str, str]] = {
    "اندیشه": {
        "county": "شهریار",
        "basis": "در بخش مرکزی شهرستان شهریار",
        "source": "https://fa.wikipedia.org/wiki/اندیشه_(شهریار)",
    },
    "هشتگرد": {
        "county": "ساوجبلاغ",
        "basis": "مرکز شهرستان ساوجبلاغ",
        "source": "https://fa.wikipedia.org/wiki/هشتگرد",
    },
    "پرند": {
        "county": "رباط کریم",
        "basis": "در شهرستان رباط کریم",
        "source": "https://fa.wikipedia.org/wiki/پرند",
    },
}

_PAREN_RE = re.compile(r"\s*[（(].*?[)）]\s*")
_FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def _fa(text: object) -> str:
    """Persian digits for display-facing strings."""
    return str(text).translate(_FA_DIGITS)


def _json_dumps(payload: Any) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def _base_name(city: str) -> str:
    """Strip a trailing parenthetical, e.g. «همدان (هگمتانه)» → «همدان»."""
    return _PAREN_RE.sub("", city).strip()


def _load_phase(phase: int) -> list[dict[str, Any]]:
    path = PHASE_DIRS[phase]
    data = json.loads(path.read_text(encoding="utf-8"))
    records = data.get("records")
    if not isinstance(records, list) or not records:
        raise ValueError(f"{path.name}: no records")
    return records


def _resolve_geo(name: str | None, reg: GeoRegistry, level: str) -> str | None:
    """Exact-match resolve against masters ``name_fa`` and curated aliases."""
    if not name:
        return None
    try:
        entity = reg.resolve(name, level=level, strict=False)
    except GeoLookupError:
        return None
    return entity.geo_id if entity is not None else None


def _gregorian_label(
    shamsi: int | None, gregorian: str | None, manual_year: int | None
) -> str | None:
    if shamsi is not None:
        # Approximate window of the Gregorian calendar spanned by a Jalali year.
        return f"~{shamsi + 621}-{shamsi + 622} میلادی"
    if gregorian:
        return gregorian
    if manual_year is not None:
        if manual_year < 0:
            return f"~{abs(manual_year)} پیش از میلاد"
        return f"~{manual_year} میلادی"
    return None


def _years_before_now(
    shamsi: int | None, gregorian: str | None, manual: dict[str, Any] | None
) -> int | None:
    if shamsi is not None:
        return REFERENCE_YEAR_CE - (shamsi + 621)
    if gregorian:
        digits = re.search(r"\d{3,4}", gregorian)
        if digits:
            return REFERENCE_YEAR_CE - int(digits.group(0))
    if manual is not None:
        return REFERENCE_YEAR_CE - int(manual["year"])
    return None


def _bucket(years: int | None, status: str) -> tuple[int, str]:
    if status == STATUS_UNDER_CONSTRUCTION:
        return 3, ERA_NO_DATE
    if years is None:
        return 5, ERA_NO_DATE
    if years > 2000:
        return 100, ERA_ANCIENT
    for bound, score, era in BUCKETS:
        if years >= bound:
            return score, era
    return 5, ERA_NO_DATE


def _build_cities(reg: GeoRegistry) -> list[dict[str, Any]]:
    """Merge phases 1→3 into one scored city table (phase priority for duplicates)."""
    capitals: set[tuple[str, str]] = set()
    for prov in reg.provinces:
        if prov.capital_fa:
            capitals.add((prov.name_fa, prov.capital_fa))

    merged: dict[str, dict[str, Any]] = {}
    for phase in (1, 2, 3):
        for rec in _load_phase(phase):
            city = str(rec["city"]).strip()
            key = _base_name(city).casefold()
            province = str(rec.get("province") or "").strip() or None
            county_name = rec.get("county")
            if phase == 1:
                county_name = P1_COUNTY_MAP.get(city)
            fallback_basis: str | None = None
            fallback_source: str | None = None
            if not county_name and city in COUNTY_FALLBACK_MAP:
                fb = COUNTY_FALLBACK_MAP[city]
                county_name = fb["county"]
                fallback_basis = fb["basis"]
                fallback_source = fb["source"]
            shamsi = rec.get("establishment_year_shamsi")
            if shamsi is None and phase == 1:
                shamsi = rec.get("founding_year_shamsi")
            gregorian = rec.get("establishment_year_gregorian")
            if phase == 1:
                gregorian = None
            confidence = rec.get("date_confidence")
            status = rec.get("status") or STATUS_ESTABLISHED
            if phase in (1, 2):
                status = STATUS_ESTABLISHED

            manual = MANUAL_BCE_MAP.get(city) if phase == 1 else None
            raw_date: str | None
            if phase == 1:
                raw_date = rec.get("founding_date_approx")
            elif shamsi is not None:
                raw_date = f"{shamsi} شمسی"
            else:
                raw_date = gregorian

            county_geo = _resolve_geo(county_name, reg, "county")
            province_geo = _resolve_geo(province, reg, "province")
            important = bool(province and (province, _base_name(city)) in capitals)

            entry: dict[str, Any] = {
                "city": city,
                "province": province,
                "county": county_name,
                "county_geo_id": county_geo,
                "province_geo_id": province_geo,
                "phase": phase,
                "founding_year_shamsi": shamsi,
                "founding_year_gregorian_approx": _gregorian_label(
                    shamsi, gregorian, manual and manual["year"]
                ),
                "founding_date_raw": raw_date,
                "date_confidence": confidence,
                "status": status,
                "is_important_city": 1 if important else 0,
                "manual_date_basis": manual["basis"] if manual else None,
                "source": rec.get("source"),
                "sources": list(rec.get("sources") or []),
                "notes": rec.get("notes") or "",
            }
            if fallback_basis:
                entry["notes"] = "؛ ".join(
                    b for b in (entry["notes"], f"وابستگی اداری: {fallback_basis}") if b
                )
                if fallback_source:
                    entry["sources"].append(fallback_source)

            existing = merged.get(key)
            if existing is None:
                merged[key] = entry
                continue
            # Lower phase number wins (ancient record beats modern establishment).
            if phase < existing["phase"]:
                entry["notes"] = _merge_notes(entry["notes"], existing, rec)
                entry["sources"] = _merge_sources(entry["sources"], existing["sources"])
                merged[key] = entry
            else:
                existing["notes"] = _merge_notes(existing["notes"], entry, rec)
                existing["sources"] = _merge_sources(existing["sources"], entry["sources"])

    cities: list[dict[str, Any]] = []
    for key in sorted(merged):
        rec = merged[key]
        years = _years_before_now(
            rec["founding_year_shamsi"],
            rec["founding_year_gregorian_approx"] if rec["phase"] != 1 else None,
            MANUAL_BCE_MAP.get(rec["city"]) if rec["phase"] == 1 else None,
        )
        # Phase-1 rows resolve through MANUAL_BCE_MAP even when the label parse fails.
        if years is None and rec["phase"] == 1:
            manual = MANUAL_BCE_MAP.get(rec["city"])
            if manual is not None:
                years = REFERENCE_YEAR_CE - int(manual["year"])
        base, era = _bucket(years, rec["status"])
        factor = CONFIDENCE_FACTOR[rec["date_confidence"]]
        score = base * factor
        if rec["is_important_city"]:
            score += IMPORTANT_BONUS
        score = round(min(100.0, score), 2)
        rec["years_before_now"] = years
        rec["base_score"] = base
        rec["confidence_factor"] = factor
        rec["antiquity_score"] = score
        rec["founding_era"] = era
        cities.append(rec)
    return cities


def _merge_notes(notes: str, other: dict[str, Any], rec: dict[str, Any]) -> str:
    """Attach the duplicate record's establishment fact to the winning record."""
    year = rec.get("establishment_year_shamsi") or other.get("founding_year_shamsi")
    kind = rec.get("establishment_type") or other.get("establishment_type")
    bits = [b for b in (notes or "").split("؛") if b]
    year_txt = f" {year} شمسی" if year else ""
    extra = f"در فاز {other['phase']} نیز ثبت ({kind or 'ثبت اداری'}{year_txt})"
    if extra not in "؛".join(bits):
        bits.append(extra)
    return "؛ ".join(b.strip() for b in bits if b.strip())


def _merge_sources(primary: list[str], secondary: list[str]) -> list[str]:
    out = list(primary)
    for src in secondary:
        if src and src not in out:
            out.append(src)
    return out


def _aggregate_counties(
    cities: list[dict[str, Any]], reg: GeoRegistry
) -> dict[str, dict[str, Any]]:
    by_county: dict[str, list[dict[str, Any]]] = {}
    for city in cities:
        gid = city.get("county_geo_id")
        if gid:
            by_county.setdefault(gid, []).append(city)

    w_max, w_top, w_ratio = COUNTY_WEIGHTS
    out: dict[str, dict[str, Any]] = {}
    for gid, members in by_county.items():
        members = sorted(members, key=lambda c: (-c["antiquity_score"], c["city"]))
        scores = [c["antiquity_score"] for c in members]
        top3 = scores[:3]
        ancient = sum(1 for s in scores if s >= COUNTY_ANCIENT_THRESHOLD)
        value = round(
            w_max * scores[0]
            + w_top * (sum(top3) / len(top3))
            + w_ratio * (100.0 * ancient / len(scores)),
            2,
        )
        oldest = members[0]
        entity = reg.by_geo_id(gid)
        assert entity is not None
        province_entity = reg.by_geo_id(entity.province_geo_id or "")
        phases = sorted({c["phase"] for c in members})
        phase_txt = " و ".join(_fa(p) for p in phases)
        out[gid] = {
            "county": entity.name_fa,
            "province": province_entity.name_fa if province_entity else None,
            "county_antiquity": value,
            "oldest_city": oldest["city"],
            "oldest_city_score": oldest["antiquity_score"],
            "founding_era": oldest["founding_era"],
            "ancient_city_count": ancient,
            "city_count": len(members),
            "confidence": CONFIDENCE_GRADE[oldest["date_confidence"]],
            "notes": f"{_fa(len(members))} شهر ثبت‌شده در فاز {phase_txt}",
        }
    return out


def _aggregate_provinces(
    counties: dict[str, dict[str, Any]], reg: GeoRegistry
) -> dict[str, dict[str, Any]]:
    grouped: dict[str, list[tuple[str, dict[str, Any]]]] = {}
    for gid, detail in counties.items():
        entity = reg.by_geo_id(gid)
        assert entity is not None and entity.province_geo_id
        grouped.setdefault(entity.province_geo_id, []).append((gid, detail))
    by_province = grouped

    w_max, w_top, w_ratio = PROVINCE_WEIGHTS
    out: dict[str, dict[str, Any]] = {}
    for prov in reg.provinces:
        members = by_province.get(prov.geo_id, [])
        total_counties = sum(1 for c in reg.counties if c.province_geo_id == prov.geo_id)
        if not members:
            out[prov.geo_id] = {
                "province": prov.name_fa,
                "province_antiquity": None,
                "oldest_city_in_province": None,
                "oldest_city_score": None,
                "top_county": None,
                "province_rank": None,
                "notes": "داده ناکافی — هیچ شهری از فازهای ۱ تا ۳ در این استان ثبت نشده است",
                "confidence": None,
                "covered_counties": 0,
                "total_counties": total_counties,
            }
            continue
        values = [float(d["county_antiquity"]) for _, d in members]
        top3 = sorted(values, reverse=True)[:3]
        ancient = sum(1 for v in values if v >= PROVINCE_ANCIENT_THRESHOLD)
        value = round(
            w_max * max(values)
            + w_top * (sum(top3) / len(top3))
            + w_ratio * (100.0 * ancient / total_counties),
            2,
        )
        top_gid, top_detail = max(members, key=lambda item: (item[1]["county_antiquity"], item[0]))
        # Oldest city across the province = highest-scoring city anywhere in it (a
        # county can top the composite without holding the oldest city).
        oldest_detail = max(
            members, key=lambda item: (item[1]["oldest_city_score"], item[1]["county"])
        )
        oldest_city = oldest_detail[1]["oldest_city"]
        oldest_score = oldest_detail[1]["oldest_city_score"]
        out[prov.geo_id] = {
            "province": prov.name_fa,
            "province_antiquity": value,
            "oldest_city_in_province": oldest_city,
            "oldest_city_score": oldest_score,
            "top_county": top_detail["county"],
            "province_rank": None,  # filled after ranking
            "notes": (
                f"پوشش: {_fa(len(members))} از {_fa(total_counties)} شهرستان استان؛ "
                f"بیشینه از شهرستان {top_detail['county']}"
            ),
            "confidence": top_detail["confidence"],
            "covered_counties": len(members),
            "total_counties": total_counties,
            "top_county_geo_id": top_gid,
        }
    return out


def _write_observations_csv(path: Path, rows: list[tuple[str, float | None, str, int]]) -> str:
    lines = ["geo_id,raw_value,confidence,year"]
    for gid, value, conf, year in rows:
        value_txt = "" if value is None else f"{value:g}"
        lines.append(f"{gid},{value_txt},{conf},{year}")
    return "\n".join(lines) + "\n"


def _national_value(rows: list[tuple[str, float, str]], reg: GeoRegistry) -> float | None:
    num = 0.0
    den = 0.0
    for gid, value, _conf in rows:
        entity = reg.by_geo_id(gid)
        pop = entity.population_1395 if entity else None
        if pop is not None and pop > 0:
            num += pop * value
            den += pop
    return round(num / den, 2) if den > 0 else None


def generate_outputs() -> dict[Path, str]:
    """Build every artifact in memory: ``{path: content}``."""
    reg = GeoRegistry.load()
    spec = load_spec(SPECS_DIR / "antiquity.yaml")

    cities = _build_cities(reg)
    counties = _aggregate_counties(cities, reg)
    provinces = _aggregate_provinces(counties, reg)

    # --- observations (all universe rows; empty value = no_data) ------------------
    county_rows: list[tuple[str, float | None, str, int]] = []
    for entity in reg.counties:
        detail = counties.get(entity.geo_id)
        county_rows.append(
            (
                entity.geo_id,
                detail["county_antiquity"] if detail else None,
                detail["confidence"] if detail else "B",
                spec.data_year,
            )
        )
    province_rows: list[tuple[str, float | None, str, int]] = []
    for entity in reg.provinces:
        detail = provinces[entity.geo_id]
        province_rows.append(
            (
                entity.geo_id,
                detail["province_antiquity"],
                detail["confidence"] or "B",
                spec.data_year,
            )
        )

    county_csv = _write_observations_csv(RAW_DIR / "antiquity_county.csv", county_rows)
    province_csv = _write_observations_csv(RAW_DIR / "antiquity_province.csv", province_rows)

    outputs: dict[Path, str] = {
        RAW_DIR / "antiquity_county.csv": county_csv,
        RAW_DIR / "antiquity_province.csv": province_csv,
    }

    # --- engine ranking (rank + 0..100 score, method=min ties) --------------------
    engine_payloads: dict[str, dict[str, Any]] = {}
    for level, rows in (("county", county_rows), ("province", province_rows)):
        observations = [
            RawObservation(geo_id=gid, raw_value=value, confidence=conf, year=spec.data_year)
            for gid, value, conf, _year in rows
        ]
        result = rank_metric(reg, spec, observations, level=level)
        payload = result.to_dict()
        ranked = [
            (str(r.geo_id), float(r.value), str(r.confidence))
            for r in result.rows
            if r.flag is None and r.value is not None
        ]
        nat = _national_value(ranked, reg)
        if nat is not None:
            # Insert before the (long) rows block to keep the file readable.
            ordered: dict[str, Any] = {}
            for key, val in payload.items():
                if key == "rows":
                    ordered["national_value"] = nat
                ordered[key] = val
            payload = ordered
        engine_payloads[level] = payload
        outputs[DATA_OUT_DIR / f"antiquity_{level}.json"] = _json_dumps(payload)

    # --- detail records (owner's per-entity output columns) ----------------------
    rank_by_geo = {
        level: {
            str(r["geo_id"]): int(r["rank_country"])
            for r in payload["rows"]
            if r["rank_country"] is not None
        }
        for level, payload in engine_payloads.items()
    }

    county_detail: dict[str, Any] = {}
    for gid in sorted(counties):
        detail = dict(counties[gid])
        detail["geo_id"] = gid
        detail["rank"] = rank_by_geo["county"].get(gid)
        county_detail[gid] = detail
    for entity in reg.counties:
        if entity.geo_id not in county_detail:
            prov_entity = reg.by_geo_id(entity.province_geo_id or "")
            county_detail[entity.geo_id] = {
                "geo_id": entity.geo_id,
                "county": entity.name_fa,
                "province": prov_entity.name_fa if prov_entity else None,
                "county_antiquity": None,
                "oldest_city": None,
                "oldest_city_score": None,
                "founding_era": None,
                "ancient_city_count": 0,
                "city_count": 0,
                "confidence": None,
                "rank": None,
                "notes": "داده ناکافی — هیچ شهری از فازهای ۱ تا ۳ در این شهرستان ثبت نشده است",
            }

    province_detail: dict[str, Any] = {}
    for gid in sorted(provinces):
        detail = dict(provinces[gid])
        detail["geo_id"] = gid
        detail["province_rank"] = rank_by_geo["province"].get(gid)
        detail.pop("top_county_geo_id", None)
        province_detail[gid] = detail

    outputs[DATA_OUT_DIR / "antiquity_county_detail.json"] = _json_dumps(county_detail)
    outputs[DATA_OUT_DIR / "antiquity_province_detail.json"] = _json_dumps(province_detail)

    # --- unified city table -------------------------------------------------------
    cities_doc = {
        "schema": "sa-antiquity-cities/1",
        "reference_year_ce": REFERENCE_YEAR_CE,
        "score_formula": "min(100, bucket(years_before_now) × confidence_factor + 5 if capital)",
        "record_count": len(cities),
        "records": cities,
    }
    outputs[DATA_OUT_DIR / "antiquity_cities.json"] = _json_dumps(cities_doc)

    # --- meta / statistics for the report and the validation test -----------------
    dated = sum(1 for c in cities if c["years_before_now"] is not None)

    def _top(payload: dict[str, Any], n: int = 10) -> list[dict[str, Any]]:
        rows = [r for r in payload["rows"] if r["rank_country"] is not None]
        rows.sort(key=lambda r: (int(r["rank_country"]), str(r["slug"])))
        return [
            {"rank": int(r["rank_country"]), "name": r["name_fa"], "value": float(r["value"])}
            for r in rows[:n]
        ]

    meta = {
        "schema": "sa-antiquity-meta/1",
        "reference_year_ce": REFERENCE_YEAR_CE,
        "city_count": len(cities),
        "dated_city_count": dated,
        "date_coverage": round(dated / len(cities), 4) if cities else 0.0,
        "county_ranked": sum(1 for v in counties.values()),
        "county_universe": len(reg.counties),
        "province_ranked": sum(
            1 for v in provinces.values() if v["province_antiquity"] is not None
        ),
        "province_universe": len(reg.provinces),
        "unmapped_cities": sorted(
            c["city"] for c in cities if not c.get("county_geo_id")
        ),
        "top10_counties": _top(engine_payloads["county"]),
        "top10_provinces": _top(engine_payloads["province"]),
    }
    outputs[DATA_OUT_DIR / "antiquity_meta.json"] = _json_dumps(meta)
    return outputs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="irangeo build-antiquity",
        description="Build or check the antiquity (اصالت) ranking artifacts.",
    )
    parser.add_argument(
        "--check", action="store_true", help="Exit 1 if any generated file is stale."
    )
    args = parser.parse_args(argv)

    try:
        outputs = generate_outputs()
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.check:
        stale = [
            str(path.relative_to(REPO_ROOT))
            for path, content in outputs.items()
            if not path.is_file() or path.read_text(encoding="utf-8") != content
        ]
        if stale:
            for path in stale:
                print(f"ERROR: stale artifact {path}", file=sys.stderr)
            print("Run: python3 -m irangeo.scripts.build_antiquity", file=sys.stderr)
            return 1
        print(f"OK: {len(outputs)} antiquity artifact(s) match deterministic build.")
        return 0

    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"WROTE {path.relative_to(REPO_ROOT)} ({len(content.encode('utf-8'))} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

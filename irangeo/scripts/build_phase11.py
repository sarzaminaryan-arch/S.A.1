"""Deterministic Phase 11-a builder: elevation (DEM) and 25-year climate (NASA POWER).

Generates 8 UTF-8 LF raw observation CSVs under ``irangeo/raw/`` from the two
committed, metadata-stamped source snapshots:

* ``phase11_copernicus_dem_glo90.json`` — Copernicus DEM GLO-90 (90 m, EGM2008,
  retrieved via Open-Meteo Elevation API, confidence ``A``) for all 483 counties
  (including the 54 post-1395 counties) and 31 province capitals.
* ``phase11_nasa_power_2001_2025.json`` — NASA POWER v2.10.2 25-year climatology
  (2001–2025, MERRA-2 ~50×60 km and CERES SYN1deg 1°×1°, confidence ``B``) for
  all 31 province capitals.

Usage::

    python3 -m irangeo build-phase11            # write raw CSVs + ranked JSONs
    python3 -m irangeo build-phase11 --check    # verify raw CSVs match snapshot
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path
from typing import Any

from ..engine import RawObservation, rank_metric, write_ranking_json
from ..registry import COUNTY_COUNT, PROVINCE_COUNT, GeoRegistry
from ..specs import SPECS_DIR, load_spec

IRANGEO_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = IRANGEO_DIR / "raw"
OUT_DIR = IRANGEO_DIR / "data" / "out"

DEM_SNAPSHOT = RAW_DIR / "phase11_copernicus_dem_glo90.json"
NASA_SNAPSHOT = RAW_DIR / "phase11_nasa_power_2001_2025.json"

DAYS_PER_YEAR = 365.25
WM2_TO_KWH_M2_DAY = 0.024

DEM_YEAR = 1405
CLIMATE_YEAR = 1404

PHASE11_SPECS: tuple[tuple[str, str], ...] = (
    ("elevation_m", "province"),
    ("elevation_m", "county"),
    ("annual_mean_temp_c", "province"),
    ("warmest_month_temp_c", "province"),
    ("coldest_month_temp_c", "province"),
    ("annual_precip_mm", "province"),
    ("annual_humidity_pct", "province"),
    ("annual_solar_kwh_m2", "province"),
)

CLIMATE_KEYS: tuple[str, ...] = (
    "annual_mean_temp_c",
    "warmest_month_temp_c",
    "coldest_month_temp_c",
    "annual_precip_mm",
    "annual_humidity_pct",
    "annual_solar_kwh_m2",
)


def _format_csv(rows: list[tuple[str, str, int, str]]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["geo_id", "raw_value", "denominator", "year", "confidence"])
    for geo_id, value_str, year, conf in sorted(rows, key=lambda r: r[0]):
        writer.writerow([geo_id, value_str, "", str(year), conf])
    return buf.getvalue()


def load_snapshots(
    dem_path: Path = DEM_SNAPSHOT,
    nasa_path: Path = NASA_SNAPSHOT,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Load both Phase 11-a source snapshots."""
    dem = json.loads(dem_path.read_text(encoding="utf-8"))
    nasa = json.loads(nasa_path.read_text(encoding="utf-8"))
    return dem, nasa


def _validate_dem(dem: dict[str, Any], registry: GeoRegistry) -> None:
    if dem.get("schema") != "irangeo-phase11-dem/1":
        raise ValueError(f"Unexpected DEM schema: {dem.get('schema')!r}")
    counties = dem.get("counties", [])
    provs = dem.get("provinces", [])
    if len(counties) != COUNTY_COUNT:
        raise ValueError(f"Expected {COUNTY_COUNT} county DEM rows, got {len(counties)}")
    if len(provs) != PROVINCE_COUNT:
        raise ValueError(f"Expected {PROVINCE_COUNT} province DEM rows, got {len(provs)}")

    seen_c: set[str] = set()
    for row in counties:
        gid = str(row["geo_id"])
        ent = registry.by_geo_id(gid)
        if ent is None or ent.level != "county" or ent.slug != row["slug"]:
            raise ValueError(f"County DEM mismatch for {gid}: {row.get('slug')!r}")
        if gid in seen_c:
            raise ValueError(f"Duplicate county DEM geo_id: {gid}")
        seen_c.add(gid)
        elev = float(row["elevation_m"])
        if not (-50.0 <= elev <= 4000.0):
            raise ValueError(f"Out-of-range county elevation for {gid}: {elev}")

    seen_p: set[str] = set()
    for row in provs:
        gid = str(row["geo_id"])
        ent = registry.by_geo_id(gid)
        if ent is None or ent.level != "province" or ent.slug != row["slug"]:
            raise ValueError(f"Province DEM mismatch for {gid}: {row.get('slug')!r}")
        if gid in seen_p:
            raise ValueError(f"Duplicate province DEM geo_id: {gid}")
        seen_p.add(gid)
        elev = float(row["elevation_m"])
        if not (-50.0 <= elev <= 4000.0):
            raise ValueError(f"Out-of-range province elevation for {gid}: {elev}")


def _validate_nasa(nasa: dict[str, Any], registry: GeoRegistry) -> None:
    if nasa.get("schema") != "irangeo-phase11-nasa-power/1":
        raise ValueError(f"Unexpected NASA schema: {nasa.get('schema')!r}")
    provs = nasa.get("provinces", {})
    if len(provs) != PROVINCE_COUNT:
        raise ValueError(f"Expected {PROVINCE_COUNT} province climate rows, got {len(provs)}")
    for gid, row in provs.items():
        ent = registry.by_geo_id(gid)
        if ent is None or ent.level != "province" or ent.slug != row["slug"]:
            raise ValueError(f"Province climate mismatch for {gid}: {row.get('slug')!r}")
        t_min = float(row["t2m_coldest_month_c"])
        t_ann = float(row["t2m_ann_c"])
        t_max = float(row["t2m_warmest_month_c"])
        if not (-20.0 <= t_min < t_ann < t_max <= 48.0):
            raise ValueError(f"Invalid temperature ordering for {gid}: {t_min}/{t_ann}/{t_max}")
        prcp = float(row["prcp_ann_mm_day"])
        rh = float(row["rh2m_ann_pct"])
        sw = float(row["sw_dwn_ann_wm2"])
        if not (0.0 <= prcp <= 10.0):
            raise ValueError(f"Out-of-range precip for {gid}: {prcp}")
        if not (10.0 <= rh <= 95.0):
            raise ValueError(f"Out-of-range RH for {gid}: {rh}")
        if not (80.0 <= sw <= 320.0):
            raise ValueError(f"Out-of-range SW for {gid}: {sw}")


def build_raw_csvs(
    *,
    registry: GeoRegistry | None = None,
    dem_path: Path = DEM_SNAPSHOT,
    nasa_path: Path = NASA_SNAPSHOT,
) -> dict[str, str]:
    """Return mapping of ``filename -> UTF-8 LF CSV content`` for all 8 Phase 11-a CSVs."""
    reg = GeoRegistry.load() if registry is None else registry
    dem, nasa = load_snapshots(dem_path, nasa_path)
    _validate_dem(dem, reg)
    _validate_nasa(nasa, reg)

    elev_prov = [
        (str(r["geo_id"]), str(int(r["elevation_m"])), DEM_YEAR, "A") for r in dem["provinces"]
    ]
    elev_county = [
        (str(r["geo_id"]), str(int(r["elevation_m"])), DEM_YEAR, "A") for r in dem["counties"]
    ]

    t_ann: list[tuple[str, str, int, str]] = []
    t_hot: list[tuple[str, str, int, str]] = []
    t_cld: list[tuple[str, str, int, str]] = []
    prcp_yr: list[tuple[str, str, int, str]] = []
    rh_yr: list[tuple[str, str, int, str]] = []
    sw_kwh: list[tuple[str, str, int, str]] = []

    for gid, r in sorted(nasa["provinces"].items()):
        t_ann.append((gid, f"{float(r['t2m_ann_c']):.2f}", CLIMATE_YEAR, "B"))
        t_hot.append((gid, f"{float(r['t2m_warmest_month_c']):.2f}", CLIMATE_YEAR, "B"))
        t_cld.append((gid, f"{float(r['t2m_coldest_month_c']):.2f}", CLIMATE_YEAR, "B"))
        mm_year = round(float(r["prcp_ann_mm_day"]) * DAYS_PER_YEAR, 1)
        prcp_yr.append((gid, f"{mm_year:.1f}", CLIMATE_YEAR, "B"))
        rh_yr.append((gid, f"{float(r['rh2m_ann_pct']):.2f}", CLIMATE_YEAR, "B"))
        kwh_day = round(float(r["sw_dwn_ann_wm2"]) * WM2_TO_KWH_M2_DAY, 3)
        sw_kwh.append((gid, f"{kwh_day:.3f}", CLIMATE_YEAR, "B"))

    return {
        "elevation_m_province.csv": _format_csv(elev_prov),
        "elevation_m_county.csv": _format_csv(elev_county),
        "annual_mean_temp_c_province.csv": _format_csv(t_ann),
        "warmest_month_temp_c_province.csv": _format_csv(t_hot),
        "coldest_month_temp_c_province.csv": _format_csv(t_cld),
        "annual_precip_mm_province.csv": _format_csv(prcp_yr),
        "annual_humidity_pct_province.csv": _format_csv(rh_yr),
        "annual_solar_kwh_m2_province.csv": _format_csv(sw_kwh),
    }


def _parse_csv_observations(csv_text: str) -> list[RawObservation]:
    rows: list[RawObservation] = []
    reader = csv.DictReader(io.StringIO(csv_text))
    for rec in reader:
        rows.append(
            RawObservation(
                geo_id=rec["geo_id"],
                raw_value=float(rec["raw_value"]),
                denominator=None,
                year=int(rec["year"]),
                confidence=rec["confidence"] or None,
            )
        )
    return rows


def rank_all(
    outputs: dict[str, str],
    *,
    registry: GeoRegistry,
    specs_dir: Path = SPECS_DIR,
    out_dir: Path = OUT_DIR,
) -> list[Path]:
    """Compute and write all 8 ranked JSON artifacts under ``out_dir``."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for key, level in PHASE11_SPECS:
        spec = load_spec(specs_dir / f"{key}.yaml")
        obs = _parse_csv_observations(outputs[f"{key}_{level}.csv"])
        res = rank_metric(
            registry,
            spec,
            obs,
            level=level,
            fail_on_low_coverage=True,
        )
        dest = out_dir / f"{key}_{level}.json"
        write_ranking_json(res, dest)
        written.append(dest)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="irangeo build-phase11",
        description="Build Phase 11-a elevation (DEM) and climate (NASA POWER) CSVs & JSONs.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 1 if committed raw CSVs differ from deterministic snapshot output.",
    )
    parser.add_argument(
        "--raw-only",
        action="store_true",
        help="Write only raw CSVs under irangeo/raw/ without writing ranked JSONs.",
    )
    args = parser.parse_args(argv)

    reg = GeoRegistry.load()
    outputs = build_raw_csvs(registry=reg)

    if args.check:
        stale = [
            fname
            for fname, content in sorted(outputs.items())
            if not (RAW_DIR / fname).is_file()
            or (RAW_DIR / fname).read_text(encoding="utf-8") != content
        ]
        if stale:
            print(f"STALE Phase 11-a CSVs: {', '.join(stale)}", file=sys.stderr)
            return 1
        print(f"OK: {len(outputs)} Phase 11-a CSVs match deterministic build.")
        return 0

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for fname, content in sorted(outputs.items()):
        (RAW_DIR / fname).write_text(content, encoding="utf-8", newline="\n")
        print(f"WROTE raw/{fname} ({content.count(chr(10)) - 1} rows)")

    if not args.raw_only:
        written = rank_all(outputs, registry=reg)
        for path in written:
            print(f"WROTE data/out/{path.name}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

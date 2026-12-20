"""Validate ``irangeo`` registry, aliases, and YAML metric specs.

Usage:
    python3 -m irangeo.scripts.validate [--check-build] [--check-live-parity]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from ..registry import (
    CENSUS_1395_COUNTY_COUNT,
    COUNTY_COUNT,
    NATIONAL_AREA_KM2_1395,
    NATIONAL_HOUSEHOLDS_1395,
    NATIONAL_POPULATION_1395,
    PROVINCE_COUNT,
    GeoRegistry,
)
from ..registry import build as registry_build
from ..specs import SPECS_DIR, load_all_specs, load_spec, validate_spec_dict
from . import (
    build_antiquity,
    build_evolution,
    build_phase8,
    build_phase9,
    build_phase11,
    export_php,
    ingest_lfs,
    simulate_sis_v2,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
THEME_DATA = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "data"

IRAN_LAT_RANGE = (24.0, 40.5)
IRAN_LNG_RANGE = (43.5, 64.0)


def _extract_php_indicator_keys(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8")
    keys: set[str] = set()
    in_block = False
    for line in text.splitlines():
        if line.startswith("\t'indicators'"):
            in_block = True
            continue
        if in_block and line.startswith("\t),"):
            break
        if in_block:
            match = re.match(r"^\t\t'([a-z0-9_]+)'\s*=>\s*array\(", line)
            if match:
                keys.add(match.group(1))
    return keys


def validate_registry(reg: GeoRegistry) -> list[str]:
    """Return a list of validation errors (empty when valid)."""
    errors: list[str] = []

    if len(reg.provinces) != PROVINCE_COUNT:
        errors.append(f"Expected {PROVINCE_COUNT} provinces, got {len(reg.provinces)}")
    if len(reg.counties) != COUNTY_COUNT:
        errors.append(f"Expected {COUNTY_COUNT} counties, got {len(reg.counties)}")

    census_counties = [c for c in reg.counties if c.in_census_1395]
    new_counties = [c for c in reg.counties if c.is_new]
    if len(census_counties) != CENSUS_1395_COUNTY_COUNT:
        errors.append(
            f"Expected {CENSUS_1395_COUNTY_COUNT} census counties, got {len(census_counties)}"
        )
    if len(new_counties) != COUNTY_COUNT - CENSUS_1395_COUNTY_COUNT:
        errors.append(f"Unexpected new county count: {len(new_counties)}")

    prov_ids = {p.geo_id for p in reg.provinces}
    for county in reg.counties:
        if county.province_geo_id not in prov_ids:
            errors.append(f"{county.geo_id}: unknown parent province {county.province_geo_id}")
        if county.in_census_1395 == county.is_new:
            errors.append(f"{county.geo_id}: in_census_1395 and is_new must be mutually exclusive")
        if county.in_census_1395 and county.official_code is None:
            errors.append(f"{county.geo_id}: census county missing official_code")
        if county.is_new and county.official_code is not None:
            errors.append(f"{county.geo_id}: post-1395 county should not carry fabricated code")

    for entity in reg.entities:
        if (entity.lat is None) != (entity.lng is None):
            errors.append(f"{entity.geo_id}: half-missing coordinates")
        if entity.lat is not None and entity.lng is not None:
            if not (IRAN_LAT_RANGE[0] <= entity.lat <= IRAN_LAT_RANGE[1]):
                errors.append(f"{entity.geo_id}: lat out of Iran bounds ({entity.lat})")
            if not (IRAN_LNG_RANGE[0] <= entity.lng <= IRAN_LNG_RANGE[1]):
                errors.append(f"{entity.geo_id}: lng out of Iran bounds ({entity.lng})")
        if entity.level == "province" and (entity.area_km2 is None or entity.area_km2 <= 0):
            errors.append(f"{entity.geo_id}: province missing positive area_km2")

    p_sum = sum(p.population_1395 or 0 for p in reg.provinces)
    c_sum = sum(c.population_1395 or 0 for c in reg.counties if c.population_1395 is not None)
    a_sum = sum(int(round(p.area_km2 or 0)) for p in reg.provinces)
    if p_sum != NATIONAL_POPULATION_1395:
        errors.append(f"Province population sum {p_sum} != {NATIONAL_POPULATION_1395}")
    if c_sum != NATIONAL_POPULATION_1395:
        errors.append(f"County population sum {c_sum} != {NATIONAL_POPULATION_1395}")
    if a_sum != NATIONAL_AREA_KM2_1395:
        errors.append(f"Province area sum {a_sum} != {NATIONAL_AREA_KM2_1395}")

    # Phase 8 CI lock (BUG-20261218-02): verified SCI 1395 household/population totals and
    # canonical 483-county counts inside theme data/province-profiles.json.
    profiles_path = THEME_DATA / "province-profiles.json"
    if profiles_path.is_file():
        import json
        from collections import Counter

        pdata = json.loads(profiles_path.read_text(encoding="utf-8"))
        provs_map = pdata.get("provinces", {})
        if len(provs_map) != PROVINCE_COUNT:
            errors.append(
                f"province-profiles.json has {len(provs_map)} provinces, expected {PROVINCE_COUNT}"
            )
        else:
            pp_pop = sum(int(v["stats"]["population"]) for v in provs_map.values())
            pp_hh = sum(int(v["stats"]["household_count"]) for v in provs_map.values())
            pp_cc = sum(int(v["stats"]["county_count"]) for v in provs_map.values())
            if pp_pop != NATIONAL_POPULATION_1395:
                errors.append(
                    f"province-profiles.json population sum {pp_pop} != {NATIONAL_POPULATION_1395}"
                )
            if pp_hh != NATIONAL_HOUSEHOLDS_1395:
                errors.append(
                    f"province-profiles.json household_count sum {pp_hh} "
                    f"!= {NATIONAL_HOUSEHOLDS_1395}"
                )
            if pp_cc != COUNTY_COUNT:
                errors.append(f"province-profiles.json county_count sum {pp_cc} != {COUNTY_COUNT}")
            reg_cc = Counter(c.province_slug for c in reg.counties)
            for p_ent in reg.provinces:
                p_stats = provs_map.get(p_ent.slug, {}).get("stats", {})
                if int(p_stats.get("population", -1)) != int(p_ent.population_1395 or -2):
                    errors.append(f"province-profiles.json population mismatch for {p_ent.slug}")
                if int(p_stats.get("county_count", -1)) != reg_cc[p_ent.slug]:
                    errors.append(
                        f"province-profiles.json county_count mismatch for {p_ent.slug}: "
                        f"{p_stats.get('county_count')} != {reg_cc[p_ent.slug]}"
                    )

    return errors


def validate_specs(specs_dir: Path = SPECS_DIR, *, check_live_parity: bool = True) -> list[str]:
    """Validate all YAML specs and verify stdlib fallback matches PyYAML."""
    errors: list[str] = []
    template = specs_dir / "_template.yaml"
    if not template.exists():
        errors.append("Missing irangeo/specs/_template.yaml")
    else:
        from ..specs import load_yaml_mapping

        validate_spec_dict(load_yaml_mapping(template.read_text(encoding="utf-8")))

    specs = load_all_specs(specs_dir)
    if not specs:
        errors.append("No metric specs found in irangeo/specs/")
        return errors

    for key, spec in specs.items():
        path = specs_dir / f"{key}.yaml"
        stdlib_spec = load_spec(path, force_stdlib=True)
        if stdlib_spec != spec:
            errors.append(f"{path.name}: stdlib YAML parser differs from PyYAML")

    if check_live_parity:
        census_keys = _extract_php_indicator_keys(THEME_DATA / "rankings.php")
        lfs_keys = _extract_php_indicator_keys(THEME_DATA / "rankings-lfs.php")
        irangeo_keys = export_php.extract_php_live_indicator_keys(
            THEME_DATA / "rankings-irangeo.php"
        )
        expected_live = census_keys | lfs_keys | irangeo_keys
        actual_live = {k for k, s in specs.items() if s.status == "live"}
        missing = sorted(expected_live - actual_live)
        extra = sorted(actual_live - expected_live)
        if missing:
            errors.append(f"Live PHP indicators missing spec: {', '.join(missing)}")
        if extra:
            errors.append(f"Live specs missing from PHP data files: {', '.join(extra)}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate irangeo registry and metric specs.")
    parser.add_argument(
        "--check-build",
        action="store_true",
        help="Also verify masters.json/aliases.json match fresh build output.",
    )
    parser.add_argument(
        "--no-live-parity",
        action="store_true",
        help="Skip comparing live YAML specs against theme PHP indicator lists.",
    )
    args = parser.parse_args(argv)

    if args.check_build:
        rc = registry_build.main(["--check"])
        if rc != 0:
            return rc
        rc = build_evolution.main(["--check"])
        if rc != 0:
            return rc
        rc = build_phase8.main(["--check"])
        if rc != 0:
            return rc
        rc = build_phase9.main(["--check"])
        if rc != 0:
            return rc
        rc = build_phase11.main(["--check"])
        if rc != 0:
            return rc
        rc = build_antiquity.main(["--check"])
        if rc != 0:
            return rc
        rc = export_php.main(["--check"])
        if rc != 0:
            return rc
        rc = export_php.diff_main([])
        if rc != 0:
            return rc
        rc = ingest_lfs.main(["--check"])
        if rc != 0:
            return rc
        rc = simulate_sis_v2.main(["--check"])
        if rc != 0:
            return rc

    reg = GeoRegistry.load()
    errors = validate_registry(reg) + validate_specs(check_live_parity=not args.no_live_parity)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    specs = load_all_specs()
    live_count = sum(1 for s in specs.values() if s.status == "live")
    print(
        f"OK: {len(reg.provinces)} provinces, {len(reg.counties)} counties "
        f"({CENSUS_1395_COUNTY_COUNT} census + {COUNTY_COUNT - CENSUS_1395_COUNTY_COUNT} new), "
        f"{len(reg.aliases)} aliases, {len(specs)} specs ({live_count} live)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

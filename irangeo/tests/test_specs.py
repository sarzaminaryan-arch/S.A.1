"""Unit tests for ``irangeo.specs`` YAML loader and strict validator."""

from __future__ import annotations

import copy
import unittest

from irangeo.scripts.validate import validate_specs
from irangeo.specs import (
    SPECS_DIR,
    SpecValidationError,
    load_all_specs,
    load_yaml_mapping,
    validate_spec_dict,
)


class TestSpecs(unittest.TestCase):
    def test_all_live_specs_and_parity(self) -> None:
        self.assertEqual(validate_specs(SPECS_DIR, check_live_parity=True), [])
        specs = load_all_specs(SPECS_DIR)
        live = {k: s for k, s in specs.items() if s.status == "live"}
        self.assertEqual(len(live), 32)

        # Unemployment indicators must be ascending (lower = rank 1).
        for key in (
            "unemployment_rate",
            "male_unemployment_rate",
            "female_unemployment_rate",
            "graduate_unemployment_rate",
            "lfs_unemployment",
        ):
            self.assertEqual(live[key].direction, "asc", msg=key)
            self.assertFalse(live[key].higher_is_better)

        # Population and literacy must be descending (higher = rank 1).
        for key in (
            "population",
            "literacy_rate",
            "female_literacy_rate",
            "higher_education_share",
            "area_km2",
            "county_count_1395",
            "population_share",
            "population_growth_1390_1395",
            "working_age_share",
            "aging_index",
        ):
            self.assertEqual(live[key].direction, "desc", msg=key)
            self.assertTrue(live[key].higher_is_better)

        # LFS is province-only and Summer 1404; census is province+county and 1395.
        self.assertEqual(live["lfs_unemployment"].levels, ("province",))
        self.assertEqual(live["lfs_unemployment"].data_year, 1404)
        self.assertEqual(live["population"].levels, ("province", "county"))
        self.assertEqual(live["population"].data_year, 1395)
        self.assertEqual(live["population_density"].kind, "density")
        self.assertEqual(live["population_density"].direction, "desc")
        self.assertEqual(live["population_density"].normalization, "log_minmax")
        self.assertEqual(live["population_density"].levels, ("province",))
        self.assertEqual(live["population_density"].data_year, 1395)

        # Wave 1 specs (Phase 5): verify palettes, negative-value permission, and levels.
        self.assertEqual(live["area_km2"].group, "geography")
        self.assertEqual(live["area_km2"].palette, "sequential")
        self.assertTrue(live["population_growth_1390_1395"].allow_negative)
        self.assertEqual(live["population_growth_1390_1395"].palette, "sequential")
        self.assertEqual(live["graduate_unemployment_rate"].palette, "semantic")
        self.assertEqual(live["graduate_unemployment_rate"].levels, ("province", "county"))
        self.assertEqual(live["female_literacy_rate"].palette, "semantic")
        self.assertEqual(live["female_literacy_rate"].levels, ("province", "county"))

        # Phase 7 SIS v1 composite index spec.
        self.assertEqual(live["sis"].group, "composite")
        self.assertEqual(live["sis"].kind, "composite")
        self.assertEqual(live["sis"].palette, "semantic")
        self.assertEqual(live["sis"].direction, "desc")
        self.assertEqual(live["sis"].default_confidence, "B")
        self.assertEqual(live["sis"].levels, ("province", "county"))

    def test_template_is_valid_draft(self) -> None:
        text = (SPECS_DIR / "_template.yaml").read_text(encoding="utf-8")
        raw = load_yaml_mapping(text)
        spec = validate_spec_dict(raw)
        self.assertEqual(spec.status, "draft")
        self.assertEqual(spec.levels, ("province", "county"))

    def test_rejects_invalid_specs(self) -> None:
        text = (SPECS_DIR / "_template.yaml").read_text(encoding="utf-8")
        base = load_yaml_mapping(text)

        # Missing required source.
        bad = copy.deepcopy(base)
        del bad["source_name"]
        with self.assertRaises(SpecValidationError):
            validate_spec_dict(bad)

        # Unknown key.
        bad = copy.deepcopy(base)
        bad["extra_field"] = 1
        with self.assertRaises(SpecValidationError):
            validate_spec_dict(bad)

        # Invalid direction.
        bad = copy.deepcopy(base)
        bad["direction"] = "sideways"
        with self.assertRaises(SpecValidationError):
            validate_spec_dict(bad)

        # Invalid min_coverage.
        bad = copy.deepcopy(base)
        bad["min_coverage"] = 1.5
        with self.assertRaises(SpecValidationError):
            validate_spec_dict(bad)

        # Filename stem mismatch.
        with self.assertRaises(SpecValidationError):
            validate_spec_dict(base, expected_key="wrong_name")

        # Unquoted colon inside YAML scalar fails even in stdlib fallback.
        with self.assertRaises(SpecValidationError):
            load_yaml_mapping("license: داده: مرکز آمار\n", force_stdlib=True)

        # Missing source URL scheme.
        bad = copy.deepcopy(base)
        bad["source_url"] = "amar.org.ir"
        with self.assertRaises(SpecValidationError):
            validate_spec_dict(bad)


if __name__ == "__main__":
    unittest.main()

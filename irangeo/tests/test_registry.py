"""Unit tests for ``irangeo.normalize`` and ``irangeo.registry``."""

from __future__ import annotations

import unittest
from collections import Counter

from irangeo.normalize import canonical_slug, normalize_code, normalize_text
from irangeo.registry import (
    CENSUS_1395_COUNTY_COUNT,
    COUNTY_COUNT,
    NATIONAL_AREA_KM2_1395,
    NATIONAL_POPULATION_1395,
    PROVINCE_COUNT,
    AmbiguousGeoError,
    GeoRegistry,
    UnknownGeoError,
)
from irangeo.scripts.validate import validate_registry


class TestNormalize(unittest.TestCase):
    def test_arabic_letters_digits_and_zwnj(self) -> None:
        self.assertEqual(normalize_text("استان\u200cتهران"), "استان تهران")
        self.assertEqual(normalize_text("كاشان / يزد"), "کاشان / یزد")
        self.assertEqual(normalize_text("بستان‌آباد"), "بستان آباد")
        self.assertEqual(normalize_text("استان تهران", strip_prefix=True), "تهران")
        self.assertEqual(normalize_text("Tehran Province", strip_prefix=True), "tehran")
        self.assertEqual(normalize_text("Tehran County", strip_prefix=True), "tehran")
        self.assertEqual(normalize_code("۲۳۰۱"), "2301")

    def test_canonical_slug(self) -> None:
        self.assertEqual(canonical_slug("tehran-city"), "tehran")
        self.assertEqual(canonical_slug("isfahan-city"), "isfahan")
        self.assertEqual(canonical_slug("bushehr-county"), "bushehr")
        self.assertEqual(canonical_slug("shiraz"), "shiraz")


class TestRegistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.reg = GeoRegistry.load()

    def test_counts_and_validator(self) -> None:
        self.assertEqual(len(self.reg.provinces), PROVINCE_COUNT)
        self.assertEqual(len(self.reg.counties), COUNTY_COUNT)
        self.assertEqual(len(self.reg.entities), PROVINCE_COUNT + COUNTY_COUNT)
        self.assertEqual(
            sum(1 for c in self.reg.counties if c.in_census_1395),
            CENSUS_1395_COUNTY_COUNT,
        )
        self.assertEqual(
            sum(1 for c in self.reg.counties if c.is_new),
            COUNTY_COUNT - CENSUS_1395_COUNTY_COUNT,
        )
        self.assertEqual(validate_registry(self.reg), [])

    def test_unique_ids_codes_and_scoped_slugs(self) -> None:
        self.assertEqual(len({e.geo_id for e in self.reg.entities}), len(self.reg.entities))
        codes = [e.official_code for e in self.reg.entities if e.official_code is not None]
        self.assertEqual(len(codes), PROVINCE_COUNT + CENSUS_1395_COUNTY_COUNT)
        self.assertEqual(len(set(codes)), len(codes))

        scoped_slugs = Counter((e.level, e.slug) for e in self.reg.entities)
        self.assertEqual([k for k, v in scoped_slugs.items() if v > 1], [])

        # Confirm the three known cross-level shared slugs stay distinct by level.
        for shared in ("kerman", "kermanshah", "yazd"):
            prov = self.reg.by_slug("province", shared)
            cnty = self.reg.by_slug("county", shared)
            self.assertIsNotNone(prov)
            self.assertIsNotNone(cnty)
            assert prov is not None and cnty is not None
            self.assertNotEqual(prov.geo_id, cnty.geo_id)

    def test_population_sums_and_province_facts(self) -> None:
        self.assertEqual(
            sum(p.population_1395 or 0 for p in self.reg.provinces),
            NATIONAL_POPULATION_1395,
        )
        self.assertEqual(
            sum(c.population_1395 or 0 for c in self.reg.counties),
            NATIONAL_POPULATION_1395,
        )
        self.assertEqual(
            sum(int(round(p.area_km2 or 0)) for p in self.reg.provinces),
            NATIONAL_AREA_KM2_1395,
        )
        for slug, expected_area in (
            ("tehran", 13_692),
            ("alborz", 5_122),
            ("yazd", 73_477),
            ("south-khorasan", 151_193),
            ("markazi", 29_127),
        ):
            prov = self.reg.by_slug("province", slug)
            assert prov is not None
            self.assertEqual(prov.area_km2, expected_area, msg=slug)
        fars = self.reg.by_slug("province", "fars")
        assert fars is not None
        self.assertEqual(fars.geo_id, "IR-07")
        self.assertEqual(fars.population_1395, 4_851_274)
        self.assertIsNotNone(fars.area_km2)
        self.assertIsNotNone(fars.divisions)

    def test_exact_match_resolution_and_disambiguation(self) -> None:
        # Province resolution by code, Arabic letters, English variant, explicit prefix.
        for query in ("23", "۲۳", "IR-23", "استان تهران", "Tehran Province", "tehran"):
            ent = self.reg.resolve(query, level="province")
            assert ent is not None
            self.assertEqual(ent.geo_id, "IR-23", msg=f"failed for {query!r}")

        # Explicit administrative qualifier disambiguates without passing level=.
        tehran_fa = self.reg.resolve("استان تهران")
        tehran_en = self.reg.resolve("Tehran Province")
        assert tehran_fa is not None and tehran_en is not None
        self.assertEqual(tehran_fa.geo_id, "IR-23")
        self.assertEqual(tehran_en.geo_id, "IR-23")
        tehran_c = self.reg.resolve("شهرستان تهران")
        assert tehran_c is not None
        self.assertEqual(tehran_c.level, "county")
        self.assertEqual(tehran_c.slug, "tehran-city")

        # Bare "تهران" without level is genuinely ambiguous (province vs county).
        with self.assertRaises(AmbiguousGeoError):
            self.reg.resolve("تهران")

        # Suffixed county slug resolution (`isfahan` -> `isfahan-city`).
        isf = self.reg.resolve("isfahan", level="county")
        assert isf is not None
        self.assertEqual(isf.slug, "isfahan-city")
        self.assertEqual(isf.canonical_slug, "isfahan")

        # Curated census alias & renamed county.
        chegeni = self.reg.resolve("دوره", level="county", province="lorestan")
        assert chegeni is not None
        self.assertEqual(chegeni.slug, "chegeni")
        self.assertIsNotNone(chegeni.census_note)

        # Split coverage metadata.
        shahin = self.reg.by_slug("county", "shahin-shahr-meymeh")
        assert shahin is not None
        self.assertIn("meymeh-vazvan", shahin.covers_slugs)

        # Census spelling fix & region-facts alternate name.
        binalud = self.reg.resolve("طرقبه شاندیز", level="county", province="خراسان رضوی")
        assert binalud is not None
        self.assertEqual(binalud.slug, "binalud")

        # Post-1395 county has no fabricated SCI code or population.
        zarach = self.reg.by_slug("county", "zarach")
        assert zarach is not None
        self.assertTrue(zarach.is_new)
        self.assertFalse(zarach.in_census_1395)
        self.assertIsNone(zarach.official_code)
        self.assertIsNone(zarach.population_1395)

        # Alternate province spelling.
        kb = self.reg.resolve("کهکیلویه و بویراحمد", level="province")
        assert kb is not None
        self.assertEqual(kb.slug, "kohgiluyeh-boyer-ahmad")

    def test_no_fuzzy_matching(self) -> None:
        with self.assertRaises(UnknownGeoError):
            self.reg.resolve("تهرن", level="province")
        with self.assertRaises(UnknownGeoError):
            self.reg.resolve("Shirazz", level="county")
        self.assertIsNone(self.reg.resolve("ناموجود", strict=False))


if __name__ == "__main__":
    unittest.main()

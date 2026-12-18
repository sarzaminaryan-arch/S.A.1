"""Unit and live-parity tests for ``irangeo.engine`` (Phase 1)."""

from __future__ import annotations

import json
import math
import re
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from irangeo.__main__ import main as cli_main
from irangeo.engine import (
    SCHEMA_VERSION,
    EngineValidationError,
    RawObservation,
    aggregate_provinces,
    assign_band_and_stars,
    assign_tier,
    format_ranking_json,
    linear_percentile,
    load_observations_csv,
    mad_outlier_flags,
    normalize_scores,
    rank_metric,
)
from irangeo.registry import GeoRegistry
from irangeo.specs import SPECS_DIR, MetricSpec, load_all_specs, load_spec

REPO_ROOT = Path(__file__).resolve().parents[2]
THEME_DATA = REPO_ROOT / "wp-content" / "themes" / "sarzaminaryan-child" / "data"
IRANGEO_DIR = REPO_ROOT / "irangeo"


def _make_spec(**overrides: object) -> MetricSpec:
    base = load_spec(SPECS_DIR / "population.yaml")
    return replace(base, **overrides)  # type: ignore[arg-type]


def _php_rank_rows(rows: dict[str, float], direction: str) -> dict[str, int]:
    """Exact replica of ``sa_rankings_rank_rows`` in ``inc/rankings.php``."""
    asc = direction == "asc"
    ordered = sorted(
        rows.items(),
        key=lambda kv: (kv[1], kv[0]) if asc else (-kv[1], kv[0]),
    )
    out: dict[str, int] = {}
    prev: float | None = None
    rank = 0
    for i, (slug, val) in enumerate(ordered, start=1):
        if prev is None or val != prev:
            rank = i
            prev = val
        out[slug] = rank
    return out


class TestScoring(unittest.TestCase):
    def test_percentile_desc_asc_ties_and_edge_cases(self) -> None:
        self.assertEqual(normalize_scores([], method="percentile"), [])
        self.assertEqual(normalize_scores([42.0], method="percentile", direction="desc"), [100.0])
        self.assertEqual(normalize_scores([42.0], method="percentile", direction="asc"), [100.0])
        self.assertEqual(
            normalize_scores([10.0, 10.0, 10.0], method="percentile"),
            [50.0, 50.0, 50.0],
        )
        self.assertEqual(
            normalize_scores([10.0, 20.0, 30.0], method="percentile", direction="desc"),
            [0.0, 50.0, 100.0],
        )
        self.assertEqual(
            normalize_scores([10.0, 20.0, 30.0], method="percentile", direction="asc"),
            [100.0, 50.0, 0.0],
        )
        # Tie at middle: [10, 20, 20, 30] -> avg ranks [1, 2.5, 2.5, 4] -> [0, 50, 50, 100].
        self.assertEqual(
            normalize_scores([10.0, 20.0, 20.0, 30.0], method="percentile", direction="desc"),
            [0.0, 50.0, 50.0, 100.0],
        )

    def test_log_minmax_hand_values_and_negative_rejection(self) -> None:
        # Matches doc 01 formula: (ln(1+x) - ln(1+min)) / (ln(1+max) - ln(1+min)) * 100.
        vals = [0.0, 9_000.0, 98_000.0]
        expected_mid = round(math.log1p(9_000.0) / math.log1p(98_000.0) * 100.0, 2)
        self.assertEqual(
            normalize_scores(vals, method="log_minmax", direction="desc"),
            [0.0, expected_mid, 100.0],
        )
        self.assertEqual(
            normalize_scores(vals, method="log_minmax", direction="asc"),
            [100.0, round(100.0 - expected_mid, 2), 0.0],
        )
        with self.assertRaises(ValueError):
            normalize_scores([-1.0, 5.0], method="log_minmax")

    def test_winsor_minmax_clips_outliers(self) -> None:
        # 20 values 1..20 with an extreme outlier at 1000 instead of 20.
        vals = [float(i) for i in range(1, 20)] + [1000.0]
        p5 = linear_percentile(vals, 5)
        p95 = linear_percentile(vals, 95)
        self.assertLess(p95, 1000.0)
        self.assertGreater(p5, 1.0)
        scores = normalize_scores(vals, method="winsor_minmax", direction="desc")
        self.assertEqual(scores[0], 0.0)
        self.assertEqual(scores[-1], 100.0)
        # Value 10 should sit around ~14, not ~0.9 (as unclipped minmax would produce).
        self.assertGreater(scores[9], 10.0)
        # Constant-core fallback does not divide by zero.
        self.assertEqual(
            normalize_scores([5.0] * 10, method="winsor_minmax"),
            [50.0] * 10,
        )

    def test_target_desc_and_asc(self) -> None:
        # Doc 01: min(100, 100 * x / target).
        self.assertEqual(
            normalize_scores([0.0, 50.0, 100.0, 180.0], method="target", target_value=100.0),
            [0.0, 50.0, 100.0, 100.0],
        )
        # Lower-is-better target (e.g. target unemployment <= 5%).
        self.assertEqual(
            normalize_scores(
                [3.0, 5.0, 10.0, 20.0], method="target", direction="asc", target_value=5.0
            ),
            [100.0, 100.0, 50.0, 25.0],
        )
        with self.assertRaises(ValueError):
            normalize_scores([10.0], method="target", target_value=None)

    def test_year_age_older_and_newer(self) -> None:
        # Founding years: 1316 (oldest, age 88), 1360 (age 44), 1404 (newest, age 0).
        years = [1316.0, 1360.0, 1404.0]
        # direction="asc" means smaller year = rank 1 (oldest gets 100).
        self.assertEqual(
            normalize_scores(years, method="year_age", direction="asc", reference_year=1404),
            [100.0, 50.0, 0.0],
        )
        # direction="desc" means larger year = rank 1 (newest gets 100).
        self.assertEqual(
            normalize_scores(years, method="year_age", direction="desc", reference_year=1404),
            [0.0, 50.0, 100.0],
        )
        with self.assertRaises(ValueError):
            normalize_scores([1410.0], method="year_age", reference_year=1404)

    def test_tiers_bands_and_mad_outliers(self) -> None:
        self.assertEqual(assign_tier(1, 400)[0], "top1")
        self.assertEqual(assign_tier(10, 400)[0], "top5")
        self.assertEqual(assign_tier(50, 400)[0], "top20")
        self.assertEqual(assign_tier(200, 400)[0], "mid")
        self.assertEqual(assign_tier(350, 400)[0], "low")
        self.assertEqual(assign_band_and_stars(95.0), (5, "سرآمد ملی"))
        self.assertEqual(assign_band_and_stars(80.0), (4, "قوی"))
        self.assertEqual(assign_band_and_stars(65.0), (3, "بالای میانگین"))
        self.assertEqual(assign_band_and_stars(45.0), (2, "متوسط"))
        self.assertEqual(assign_band_and_stars(10.0), (1, "ضعیف"))
        flags = mad_outlier_flags([10.0, 11.0, 10.5, 11.5, 10.2, 100.0])
        self.assertEqual(flags, [False, False, False, False, False, True])


class TestEngineRules(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.reg = GeoRegistry.load()

    def test_per_capita_doc12_example(self) -> None:
        # Doc 12: A=900/1M (90), B=480/240k (200 -> rank 1), C=300/200k (150 -> rank 2).
        spec = _make_spec(kind="per_capita", scale=100_000, direction="desc", min_coverage=0.01)
        tehran = self.reg.by_slug("province", "tehran")
        fars = self.reg.by_slug("province", "fars")
        yazd = self.reg.by_slug("province", "yazd")
        assert tehran and fars and yazd
        obs = [
            RawObservation(tehran.geo_id, 900.0, denominator=1_000_000.0),
            RawObservation(fars.geo_id, 480.0, denominator=240_000.0),
            RawObservation(yazd.geo_id, 300.0, denominator=200_000.0),
        ]
        res = rank_metric(self.reg, spec, obs, level="province")
        by_id = {r.geo_id: r for r in res.rows}
        self.assertEqual(by_id[fars.geo_id].rank_country, 1)
        self.assertAlmostEqual(by_id[fars.geo_id].value or 0.0, 200.0)
        self.assertEqual(by_id[yazd.geo_id].rank_country, 2)
        self.assertEqual(by_id[tehran.geo_id].rank_country, 3)

    def test_min_population_boundary_and_province_rank(self) -> None:
        # Abumusa pop_1395 = 7,402 (< 20,000 -> low_population);
        # Tehran-city = 8,737,510 and Shiraz = 1,869,001 (>= 20,000 -> ranked).
        spec = _make_spec(min_population=20_000, min_coverage=0.01, direction="desc")
        abumusa = self.reg.by_slug("county", "abumusa")
        bandar = self.reg.by_slug("county", "bandar-e-abbas")
        qeshm = self.reg.by_slug("county", "qeshm")
        assert abumusa and bandar and qeshm
        self.assertLess(abumusa.population_1395 or 0, 20_000)
        obs = [
            RawObservation(abumusa.geo_id, 999.0),
            RawObservation(bandar.geo_id, 500.0),
            RawObservation(qeshm.geo_id, 700.0),
        ]
        res = rank_metric(self.reg, spec, obs, level="county")
        by_id = {r.geo_id: r for r in res.rows}
        self.assertEqual(by_id[abumusa.geo_id].flag, "low_population")
        self.assertIsNone(by_id[abumusa.geo_id].rank_country)
        self.assertEqual(by_id[abumusa.geo_id].value, 999.0)
        self.assertEqual(by_id[qeshm.geo_id].rank_country, 1)
        self.assertEqual(by_id[qeshm.geo_id].rank_province, 1)
        self.assertEqual(by_id[qeshm.geo_id].n_province, 2)
        self.assertEqual(by_id[bandar.geo_id].rank_province, 2)

    def test_zero_distinct_from_missing_and_csv_parsing(self) -> None:
        spec = _make_spec(direction="desc", min_coverage=0.01)
        p0, p1, p2 = self.reg.provinces[0], self.reg.provinces[1], self.reg.provinces[2]
        csv_body = (
            "geo_id,raw_value,year,confidence\n"
            f"{p0.geo_id},0,1395,A\n"
            f"{p1.geo_id},10,1395,C\n"
            f"{p2.geo_id},,1395,A\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "in.csv"
            csv_path.write_text(csv_body, encoding="utf-8")
            obs = load_observations_csv(csv_path)
        res = rank_metric(self.reg, spec, obs, level="province")
        by_id = {r.geo_id: r for r in res.rows}
        # Zero is a real ranked value, NOT no_data.
        self.assertIsNone(by_id[p0.geo_id].flag)
        self.assertEqual(by_id[p0.geo_id].value, 0.0)
        self.assertEqual(by_id[p0.geo_id].rank_country, 2)
        self.assertEqual(by_id[p0.geo_id].score, 0.0)
        # Missing cell is strictly no_data.
        self.assertEqual(by_id[p2.geo_id].flag, "no_data")
        self.assertIsNone(by_id[p2.geo_id].value)
        self.assertIsNone(by_id[p2.geo_id].rank_country)
        self.assertIsNone(by_id[p2.geo_id].score)
        # Confidence C is flagged ineligible for Top-10 highlight cards.
        self.assertEqual(by_id[p1.geo_id].confidence, "C")
        self.assertEqual(by_id[p1.geo_id].confidence_badge_fa, "≈ تقریبی")
        self.assertFalse(by_id[p1.geo_id].eligible_top10)

    def test_province_aggregation_from_raw_totals_not_naive_mean(self) -> None:
        # Qom province has 1 census county; use Fars counties Shiraz & Marvdasht.
        spec = _make_spec(kind="rate", scale=100, min_coverage=0.01)
        shiraz = self.reg.by_slug("county", "shiraz")
        marv = self.reg.by_slug("county", "marvdasht")
        fars = self.reg.by_slug("province", "fars")
        assert shiraz and marv and fars
        # Shiraz: 10/100 (10%), Marvdasht: 800/1000 (80%).
        # Naive mean = 45%, true raw-total aggregate = 810/1100 = 73.6363...%.
        agg = aggregate_provinces(
            self.reg,
            [
                RawObservation(shiraz.geo_id, 10.0, denominator=100.0, confidence="A"),
                RawObservation(marv.geo_id, 800.0, denominator=1000.0, confidence="B"),
            ],
            spec,
        )
        by_id = {o.geo_id: o for o in agg}
        self.assertAlmostEqual(by_id[fars.geo_id].raw_value or 0.0, (810.0 / 1100.0) * 100.0)
        # Propagates conservative confidence (max -> B).
        self.assertEqual(by_id[fars.geo_id].confidence, "B")

        # Refuses aggregating a rate when denominator is missing.
        with self.assertRaises(EngineValidationError):
            aggregate_provinces(self.reg, [RawObservation(shiraz.geo_id, 10.0)], spec)

    def test_validation_rejects_bad_inputs_and_low_coverage(self) -> None:
        spec = _make_spec(min_coverage=0.6)
        p0 = self.reg.provinces[0]
        # Duplicate geo_id.
        with self.assertRaises(EngineValidationError):
            rank_metric(
                self.reg,
                spec,
                [RawObservation(p0.geo_id, 1.0), RawObservation(p0.geo_id, 2.0)],
                level="province",
            )
        # Unknown geo_id.
        with self.assertRaises(EngineValidationError):
            rank_metric(self.reg, spec, [RawObservation("IR-99", 1.0)], level="province")
        # Year mismatch.
        with self.assertRaises(EngineValidationError):
            rank_metric(
                self.reg, spec, [RawObservation(p0.geo_id, 1.0, year=1400)], level="province"
            )
        # Negative value when allow_negative=False.
        with self.assertRaises(EngineValidationError):
            rank_metric(self.reg, spec, [RawObservation(p0.geo_id, -5.0)], level="province")
        # Low coverage marks publishable=False, and strict mode raises.
        res = rank_metric(self.reg, spec, [RawObservation(p0.geo_id, 10.0)], level="province")
        self.assertFalse(res.summary["publishable"])
        self.assertTrue(res.summary["insufficient_coverage"])
        with self.assertRaises(EngineValidationError):
            rank_metric(
                self.reg,
                spec,
                [RawObservation(p0.geo_id, 10.0)],
                level="province",
                fail_on_low_coverage=True,
            )

    def test_full_live_php_parity_all_15_metrics(self) -> None:
        specs = load_all_specs(SPECS_DIR)
        r_text = (THEME_DATA / "rankings.php").read_text(encoding="utf-8")
        prov_rows: dict[str, dict[str, float]] = {}
        county_rows: dict[str, dict[str, float]] = {}
        section: str | None = None
        for line in r_text.splitlines():
            if line.startswith("\t'provinces'"):
                section = "p"
                continue
            if line.startswith("\t'counties'"):
                section = "c"
                continue
            if line.startswith("\t),"):
                section = None
                continue
            if section in ("p", "c"):
                sm = re.match(r"^\t\t'([a-z0-9-]+)'\s*=>\s*array\(", line)
                if not sm:
                    continue
                slug = sm.group(1)
                vals = {
                    k: float(v)
                    for k, v in re.findall(r"'([a-z_]+)'\s*=>\s*(-?\d+(?:\.\d+)?)", line)
                }
                (prov_rows if section == "p" else county_rows)[slug] = vals

        checked = 0
        for key, spec in specs.items():
            if key not in prov_rows["tehran"]:
                continue
            for level, php_map in (("province", prov_rows), ("county", county_rows)):
                raw_dict = {sl: d[key] for sl, d in php_map.items() if key in d}
                expected_ranks = _php_rank_rows(raw_dict, spec.direction)
                obs = [
                    RawObservation(
                        self.reg.by_slug(level, sl).geo_id,  # type: ignore[union-attr]
                        val,
                        year=1395,
                    )
                    for sl, val in raw_dict.items()
                ]
                res = rank_metric(self.reg, spec, obs, level=level, fail_on_low_coverage=True)
                actual = {r.slug: r.rank_country for r in res.rows if r.rank_country is not None}
                self.assertEqual(actual, expected_ranks, msg=f"mismatch for {key}/{level}")
                checked += len(actual)

        # LFS Summer 1404 (31 provinces).
        lfs_text = (THEME_DATA / "rankings-lfs.php").read_text(encoding="utf-8")
        lfs_dict = {
            sl: float(v)
            for sl, v in re.findall(
                r"^\t\t'([a-z0-9-]+)'\s*=>\s*array\(\s*'lfs_unemployment'\s*=>\s*([0-9.]+)",
                lfs_text,
                flags=re.M,
            )
        }
        lfs_spec = specs["lfs_unemployment"]
        lfs_obs = [
            RawObservation(
                self.reg.by_slug("province", sl).geo_id,  # type: ignore[union-attr]
                val,
                year=1404,
            )
            for sl, val in lfs_dict.items()
        ]
        lfs_res = rank_metric(self.reg, lfs_spec, lfs_obs, level="province")
        self.assertEqual(
            {r.slug: r.rank_country for r in lfs_res.rows if r.rank_country is not None},
            _php_rank_rows(lfs_dict, "asc"),
        )
        # Verify known 3-way tie at 6.4% (rank 8) and Fars 7.5% (rank 16).
        by_slug = {r.slug: r for r in lfs_res.rows}
        self.assertEqual(by_slug["west-azerbaijan"].rank_country, 1)
        self.assertEqual(by_slug["tehran"].rank_country, 8)
        self.assertEqual(by_slug["mazandaran"].rank_country, 8)
        self.assertEqual(by_slug["south-khorasan"].rank_country, 8)
        self.assertEqual(by_slug["north-khorasan"].rank_country, 11)
        self.assertEqual(by_slug["fars"].rank_country, 16)
        self.assertEqual(by_slug["khuzestan"].rank_country, 31)
        checked += len(lfs_dict)
        # 31*14 + 429*14 + 31 = 6471 exact rank rows verified.
        self.assertEqual(checked, 6471)

    def test_cli_and_pilot_artifacts_are_byte_deterministic(self) -> None:
        pilot_json = IRANGEO_DIR / "data" / "out" / "lfs_unemployment_province.json"
        pilot_csv = IRANGEO_DIR / "raw" / "lfs_unemployment_1404_q2.csv"
        with tempfile.TemporaryDirectory() as tmp:
            out_json = Path(tmp) / "lfs.json"
            out_csv = Path(tmp) / "lfs.csv"
            rc = cli_main(
                [
                    "rank",
                    "--spec",
                    "lfs_unemployment",
                    "--level",
                    "province",
                    "--input",
                    str(pilot_csv),
                    "--out",
                    str(out_json),
                    "--csv-out",
                    str(out_csv),
                    "--strict-coverage",
                ]
            )
            self.assertEqual(rc, 0)
            self.assertEqual(
                out_json.read_text(encoding="utf-8"),
                pilot_json.read_text(encoding="utf-8"),
            )
            doc = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(doc["schema"], SCHEMA_VERSION)
            self.assertEqual(len(doc["rows"]), 31)
            self.assertIn("rank_country,geo_id,", out_csv.read_text(encoding="utf-8"))

        # Check population pilot artifact reproducibility too.
        pop_spec = load_spec(SPECS_DIR / "population.yaml")
        pop_obs = load_observations_csv(IRANGEO_DIR / "raw" / "population_1395_province.csv")
        pop_res = rank_metric(self.reg, pop_spec, pop_obs, level="province", method="log_minmax")
        pop_json = IRANGEO_DIR / "data" / "out" / "population_province.json"
        self.assertEqual(format_ranking_json(pop_res), pop_json.read_text(encoding="utf-8"))

    def test_population_density_pilot_and_php_export_parity(self) -> None:
        from irangeo.registry import NATIONAL_AREA_KM2_1395, NATIONAL_POPULATION_1395
        from irangeo.scripts.export_php import (
            DEFAULT_OUT_PHP,
            build_export_payload,
            diff_php_export,
        )

        spec = load_spec(SPECS_DIR / "population_density.yaml")
        raw_csv = IRANGEO_DIR / "raw" / "population_density_1395_province.csv"
        out_json = IRANGEO_DIR / "data" / "out" / "population_density_province.json"
        out_csv = IRANGEO_DIR / "data" / "out" / "population_density_province.csv"
        obs = load_observations_csv(raw_csv)
        self.assertEqual(len(obs), 31)
        # Doc 12 checks: year homogeneity, denominator alignment, exact national sums.
        self.assertEqual({o.year for o in obs}, {1395})
        self.assertEqual(sum(int(o.raw_value or 0) for o in obs), NATIONAL_POPULATION_1395)
        self.assertEqual(sum(int(o.denominator or 0) for o in obs), NATIONAL_AREA_KM2_1395)
        for item in obs:
            ent = self.reg.by_geo_id(item.geo_id)
            assert ent is not None
            self.assertEqual(item.denominator, ent.area_km2, msg=item.geo_id)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_json = Path(tmp) / "den.json"
            tmp_csv = Path(tmp) / "den.csv"
            rc = cli_main(
                [
                    "rank",
                    "--spec",
                    spec.key,
                    "--level",
                    "province",
                    "--input",
                    str(raw_csv),
                    "--out",
                    str(tmp_json),
                    "--csv-out",
                    str(tmp_csv),
                    "--strict-coverage",
                ]
            )
            self.assertEqual(rc, 0)
            self.assertEqual(tmp_json.read_bytes(), out_json.read_bytes())
            self.assertEqual(tmp_csv.read_bytes(), out_csv.read_bytes())

        doc = json.loads(out_json.read_text(encoding="utf-8"))
        self.assertEqual(doc["method"], "log_minmax")
        self.assertTrue(doc["summary"]["publishable"])
        self.assertEqual(doc["summary"]["n_ranked"], 31)
        rows = {r["slug"]: r for r in doc["rows"]}
        self.assertEqual(rows["tehran"]["rank_country"], 1)
        self.assertEqual(rows["tehran"]["score"], 100.0)
        self.assertAlmostEqual(rows["tehran"]["value"], 13_267_637 / 13_692, places=6)
        self.assertEqual(rows["alborz"]["rank_country"], 2)
        self.assertEqual(rows["south-khorasan"]["rank_country"], 31)
        self.assertEqual(rows["south-khorasan"]["score"], 0.0)
        self.assertAlmostEqual(rows["south-khorasan"]["value"], 768_898 / 151_193, places=6)

        payload = build_export_payload()
        self.assertAlmostEqual(
            payload["national"]["population_density"],
            round(NATIONAL_POPULATION_1395 / NATIONAL_AREA_KM2_1395, 6),
            places=6,
        )
        self.assertEqual(cli_main(["export-php", "--check"]), 0)
        errors, n_metrics, n_rows = diff_php_export(php_path=DEFAULT_OUT_PHP)
        self.assertEqual(errors, [])
        # 10 irangeo live metrics: 5 province-only (155) + 5 province+county (2300) = 2455 rows.
        self.assertEqual((n_metrics, n_rows), (10, 2455))
        self.assertEqual(cli_main(["diff"]), 0)

    def test_wave1_indicators_reproducible_and_verified(self) -> None:
        from irangeo.__main__ import main as cli_main
        from irangeo.registry import NATIONAL_AREA_KM2_1395, NATIONAL_POPULATION_1395
        from irangeo.scripts.export_php import build_export_payload

        wave1_inputs = [
            ("area_km2", "province", "area_km2_1395_province.csv", 31),
            ("county_count_1395", "province", "county_count_1395_province.csv", 31),
            ("population_share", "province", "population_share_1395_province.csv", 31),
            (
                "population_growth_1390_1395",
                "province",
                "population_growth_1390_1395_province.csv",
                31,
            ),
            ("working_age_share", "province", "working_age_share_1395_province.csv", 31),
            ("working_age_share", "county", "working_age_share_1395_county.csv", 429),
            ("aging_index", "province", "aging_index_1395_province.csv", 31),
            ("aging_index", "county", "aging_index_1395_county.csv", 429),
            (
                "graduate_unemployment_rate",
                "province",
                "graduate_unemployment_rate_1395_province.csv",
                31,
            ),
            (
                "graduate_unemployment_rate",
                "county",
                "graduate_unemployment_rate_1395_county.csv",
                429,
            ),
            ("female_literacy_rate", "province", "female_literacy_rate_1395_province.csv", 31),
            ("female_literacy_rate", "county", "female_literacy_rate_1395_county.csv", 429),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for key, level, raw_name, expected_n in wave1_inputs:
                raw_csv = IRANGEO_DIR / "raw" / raw_name
                obs = load_observations_csv(raw_csv)
                self.assertEqual(len(obs), expected_n, msg=raw_name)
                self.assertEqual({o.year for o in obs}, {1395}, msg=raw_name)
                out_json = IRANGEO_DIR / "data" / "out" / f"{key}_{level}.json"
                out_csv = IRANGEO_DIR / "data" / "out" / f"{key}_{level}.csv"
                tmp_json = tmp_dir / f"{key}_{level}.json"
                tmp_csv = tmp_dir / f"{key}_{level}.csv"
                rc = cli_main(
                    [
                        "rank",
                        "--spec",
                        key,
                        "--level",
                        level,
                        "--input",
                        str(raw_csv),
                        "--out",
                        str(tmp_json),
                        "--csv-out",
                        str(tmp_csv),
                        "--strict-coverage",
                    ]
                )
                self.assertEqual(rc, 0, msg=f"{key}/{level}")
                self.assertEqual(tmp_json.read_bytes(), out_json.read_bytes(), msg=f"{key}/{level}")
                self.assertEqual(tmp_csv.read_bytes(), out_csv.read_bytes(), msg=f"{key}/{level}")

        payload = build_export_payload()
        nat = payload["national"]
        self.assertEqual(nat["area_km2"], float(NATIONAL_AREA_KM2_1395))
        self.assertEqual(nat["county_count_1395"], 429.0)
        self.assertEqual(nat["population_share"], 100.0)
        self.assertAlmostEqual(
            sum(payload["provinces"][s]["population_share"] for s in payload["provinces"]),
            100.0,
            places=4,
        )
        self.assertAlmostEqual(
            nat["population_growth_1390_1395"],
            ((NATIONAL_POPULATION_1395 / 75_149_669) ** 0.2 - 1.0) * 100.0,
            places=6,
        )
        self.assertAlmostEqual(nat["working_age_share"], 69.892023, places=6)
        self.assertAlmostEqual(nat["aging_index"], 25.382186, places=6)
        self.assertAlmostEqual(nat["graduate_unemployment_rate"], 18.258628, places=6)
        self.assertAlmostEqual(nat["female_literacy_rate"], 81.960917, places=6)

        # Tabas-adjusted 1390-1395 growth ranks: Yazd #1 (+2.53%), Hamadan #31 (-0.23%).
        g_rows = {
            r["slug"]: r
            for r in json.loads(
                (IRANGEO_DIR / "data" / "out" / "population_growth_1390_1395_province.json")
                .read_text(encoding="utf-8")
            )["rows"]
        }
        self.assertEqual(g_rows["yazd"]["rank_country"], 1)
        self.assertAlmostEqual(g_rows["yazd"]["value"], 2.53, places=2)
        self.assertAlmostEqual(g_rows["south-khorasan"]["value"], 0.98, places=2)
        self.assertEqual(g_rows["north-khorasan"]["rank_country"], 30)
        self.assertAlmostEqual(g_rows["north-khorasan"]["value"], -0.11, places=2)
        self.assertEqual(g_rows["hamadan"]["rank_country"], 31)
        self.assertAlmostEqual(g_rows["hamadan"]["value"], -0.23, places=2)

    def test_phase7_sis_peer_groups_deltas_and_monitor(self) -> None:
        from irangeo.engine.composite import (
            SIS_CLUSTERS,
            classify_peer_band,
            compute_sis_scores,
        )
        from irangeo.scripts.monitor import build_report

        # 6 declared clusters sum strictly to 100 with zero duplicate base metrics.
        self.assertEqual(len(SIS_CLUSTERS), 6)
        self.assertEqual(sum(c.weight for c in SIS_CLUSTERS), 100)
        all_keys = [m.key for c in SIS_CLUSTERS for m in c.metrics]
        self.assertEqual(len(all_keys), len(set(all_keys)))
        self.assertEqual(len(all_keys), 15)

        # Peer-band boundaries match doc 03 (<50k / 50k-200k / >200k).
        self.assertEqual(classify_peer_band(49_999), "small")
        self.assertEqual(classify_peer_band(50_000), "medium")
        self.assertEqual(classify_peer_band(200_000), "medium")
        self.assertEqual(classify_peer_band(200_001), "large")

        # Coverage gate (<60% weight or <5 metrics -> insufficient_data).
        ents = {
            "a": {"geo_id": "1", "name_fa": "الف", "population": 1000},
            "b": {"geo_id": "2", "name_fa": "ب", "population": 1000},
        }
        sparse = {"unemployment_rate": {"a": 5.0, "b": 10.0}}
        res_sparse, _ = compute_sis_scores(ents, sparse, level="province")
        self.assertEqual(res_sparse["summary"]["n_ranked"], 0)
        self.assertTrue(all(r["flag"] == "insufficient_data" for r in res_sparse["rows"]))

        # Live Phase 7 artifacts are byte-deterministic and match verified invariants.
        self.assertEqual(cli_main(["build-evolution", "--check"]), 0)
        sis_p = json.loads((IRANGEO_DIR / "data" / "out" / "sis_province.json").read_text("utf-8"))
        sis_c = json.loads((IRANGEO_DIR / "data" / "out" / "sis_county.json").read_text("utf-8"))
        self.assertEqual(sis_p["summary"]["n_ranked"], 31)
        self.assertEqual(sis_c["summary"]["n_ranked"], 429)
        self.assertEqual(sis_p["rows"][0]["slug"], "tehran")
        self.assertEqual(sis_p["rows"][0]["weight_coverage"], 1.0)
        self.assertEqual(sis_p["rows"][0]["metric_count"], 15)
        self.assertEqual(sis_c["rows"][0]["weight_coverage"], 0.9)
        self.assertEqual(sis_c["rows"][0]["metric_count"], 12)

        evo = json.loads((IRANGEO_DIR / "data" / "out" / "evolution_meta.json").read_text("utf-8"))
        bands = evo["peer_groups"]["bands"]
        counts = (bands["small"]["count"], bands["medium"]["count"], bands["large"]["count"])
        self.assertEqual(counts, (113, 228, 88))
        self.assertEqual(len(evo["peer_groups"]["ranks"]), 19)

        pop_delta = evo["rank_delta"]["province"]["population"]
        self.assertEqual(pop_delta["shifted_count"], 10)
        self.assertEqual(pop_delta["rows"]["hormozgan"]["delta"], 2)
        self.assertEqual(pop_delta["rows"]["hamadan"]["delta"], -2)
        den_delta = evo["rank_delta"]["province"]["population_density"]
        self.assertEqual(den_delta["rows"]["bushehr"]["delta"], 3)

        report = build_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["live_metrics_count"], 25)
        self.assertEqual(cli_main(["report", "--strict"]), 0)


if __name__ == "__main__":
    unittest.main()

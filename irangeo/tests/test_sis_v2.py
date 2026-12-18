"""Tests for draft SIS v2 sensitivity simulator & live SIS v1 lock (v2 Phase 10)."""

from __future__ import annotations

import json
import unittest

from irangeo.engine.composite import (
    SIS_CLUSTERS,
    SIS_REVIEW_DATE_ISO,
    SIS_VERSION,
)
from irangeo.registry import PROVINCE_COUNT
from irangeo.scripts import simulate_sis_v2 as mod
from irangeo.specs import SPECS_DIR, load_all_specs


class TestSisV2Simulator(unittest.TestCase):
    def test_live_sis_v1_remains_strictly_locked(self) -> None:
        self.assertEqual(SIS_VERSION, "1.0")
        self.assertEqual(SIS_REVIEW_DATE_ISO, "2027-03-18")
        self.assertEqual(len(SIS_CLUSTERS), 6)
        self.assertEqual(sum(c.weight for c in SIS_CLUSTERS), 100)
        self.assertNotIn("heritage_tourism", {c.key for c in SIS_CLUSTERS})
        # Draft file must stay outside irangeo/specs/*.yaml.
        self.assertFalse((SPECS_DIR / "sis_v2_draft.yaml").exists())
        self.assertEqual(len(load_all_specs()), 36)

    def test_draft_spec_variants_sum_to_100(self) -> None:
        draft = json.loads(mod.DRAFT_SPEC_PATH.read_text(encoding="utf-8"))
        self.assertEqual(draft["status"], "draft")
        self.assertTrue(draft["locked_until_review"])
        self.assertEqual(draft["review_date_iso"], "2027-03-18")
        for vkey in ("v2_doc05", "v2_dedup"):
            clusters = mod._parse_clusters(draft["variants"][vkey]["clusters"])
            self.assertEqual(len(clusters), 7)
            self.assertEqual(sum(c.weight for c in clusters), 100, vkey)
            for hw in (8, 12, 16):
                scaled = mod.scale_heritage_weight(clusters, hw)
                self.assertEqual(sum(c.weight for c in scaled), 100)
                hw_actual = next(c.weight for c in scaled if c.key == "heritage_tourism")
                self.assertEqual(hw_actual, hw)

    def test_rank_correlations_exactness(self) -> None:
        xs = [1.0, 2.0, 3.0, 4.0, 5.0]
        self.assertAlmostEqual(mod.spearman_rho(xs, xs), 1.0, places=6)
        self.assertAlmostEqual(mod.kendall_tau_b(xs, xs), 1.0, places=6)
        self.assertAlmostEqual(mod.spearman_rho(xs, list(reversed(xs))), -1.0, places=6)
        self.assertAlmostEqual(mod.kendall_tau_b(xs, list(reversed(xs))), -1.0, places=6)

    def test_simulation_and_report_are_in_sync(self) -> None:
        sim = mod.run_simulation()
        self.assertEqual(sim["province_count"], PROVINCE_COUNT)
        for vkey in ("v2_doc05", "v2_dedup"):
            comp = sim["variants"][vkey]["comparison_census_base"]
            self.assertEqual(len(comp["rows"]), PROVINCE_COUNT)
            self.assertGreater(comp["spearman_rho"], 0.7)
            self.assertLessEqual(comp["spearman_rho"], 1.0)
            self.assertEqual(len(comp["top_gainers"]), 5)
            self.assertEqual(len(comp["top_losers"]), 5)
        self.assertEqual(len(sim["sensitivity_sweep"]), 6)

        self.assertTrue(
            mod.DEFAULT_REPORT_PATH.is_file(), "Missing 06-SIS-V2-SENSITIVITY-REPORT.md"
        )
        self.assertEqual(
            mod.DEFAULT_REPORT_PATH.read_text(encoding="utf-8"), mod.render_markdown(sim)
        )


if __name__ == "__main__":
    unittest.main()

"""Regression tests for v2 Phase 12 deterministic rankings quiz builder."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from irangeo.scripts import build_phase12

REPO_ROOT = Path(__file__).resolve().parents[2]


class Phase12QuizTests(unittest.TestCase):
    def test_build_is_deterministic_and_matches_committed_files(self) -> None:
        self.assertEqual(build_phase12.main(["--check"]), 0)
        p1, php1 = build_phase12.build_all()
        p2, php2 = build_phase12.build_all()
        self.assertEqual(p1, p2)
        self.assertEqual(php1, php2)

    def test_quiz_contract_and_verified_only_bank_cards(self) -> None:
        payload, php_text = build_phase12.build_all()
        self.assertEqual(payload["schema"], "sa-rankings-quiz/1")
        items = payload["items"]
        self.assertEqual(len(items), 24)
        self.assertEqual(payload["count"], 24)
        self.assertIn("defined( 'ABSPATH' )", php_text)

        bank = json.loads(
            (REPO_ROOT / "tools" / "question-bank" / "iran_city_quiz_bank.json").read_text(
                encoding="utf-8"
            )
        )
        bank_status = {str(c["id"]): str(c["status"]) for c in bank["cards"]}

        seen_ids: set[str] = set()
        seen_indices: set[int] = set()
        for item in items:
            qid = item["id"]
            self.assertNotIn(qid, seen_ids)
            seen_ids.add(qid)
            self.assertEqual(len(item["options"]), 4)
            self.assertEqual(len(set(item["options"])), 4)
            idx = item["answer_idx"]
            self.assertIn(idx, (0, 1, 2, 3))
            seen_indices.add(idx)
            self.assertNotIn("الف)", item["prompt"])
            self.assertNotIn("http", item["link"])
            self.assertTrue(item["link"].startswith("/rankings/"))
            self.assertTrue(item["source"].strip())
            self.assertTrue(item["explain"].strip())
            if "bank_id" in item:
                self.assertEqual(bank_status[item["bank_id"]], "verified")

        self.assertGreaterEqual(len(seen_indices), 3)


if __name__ == "__main__":
    unittest.main()

"""Tests for tools/instagram/export_irangeo_slides.py (zero-manual-number export)."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_irangeo_slides as mod

REQUIRED_STORY_KEYS = {
    "folder",
    "style",
    "kicker",
    "cover_title",
    "cover_sub",
    "question",
    "top5",
}


class TestExportIrangeoSlides(unittest.TestCase):
    def test_export_all_returns_valid_story_cards(self) -> None:
        stories = mod.export_all_stories()
        self.assertGreaterEqual(len(stories), 4)
        for card in stories:
            self.assertTrue(REQUIRED_STORY_KEYS.issubset(card.keys()), card.keys())
            self.assertEqual(len(card["top5"]), 5)
            self.assertIn(card["style"], ("navy", "cream"))
            self.assertTrue(card["source_org"])

    def test_unesco_global_matches_tourism_json(self) -> None:
        raw = json.loads(mod.TOURISM_JSON.read_text(encoding="utf-8"))
        iran = next(r for r in raw["global_unesco"]["top10"] if r["iso2"] == "IR")
        card = mod.build_unesco_global_story()
        self.assertIsNotNone(card)
        assert card is not None
        self.assertIn(mod.to_fa_digits(iran["total"]), card["cover_sub"])
        self.assertEqual(card["top5"][0]["slug"], "it")

    def test_world_honors_matches_out_json(self) -> None:
        card = mod.build_metric_story("world_honors_total")
        self.assertIsNotNone(card)
        assert card is not None
        self.assertEqual(card["top5"][0]["slug"], "isfahan")
        self.assertEqual(card["top5"][0]["value"], 8)


if __name__ == "__main__":
    unittest.main()

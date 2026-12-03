#!/usr/bin/env python3
"""Unit tests for the offline site link-graph builder."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_link_graph as blg


class LinkGraphTests(unittest.TestCase):
    def test_parse_neighbor_slugs_preserves_hyphens(self):
        raw = "\n".join([
            "torbat-heydarieh - جنوب",
            "raz-jargalan - شمال",
            "aran-bidgol - شرق و شمال",
            "meshgin-shahr – شمال\u200cغرب",
            "  ",
        ])
        self.assertEqual(
            blg.parse_neighbor_slugs(raw),
            ["torbat-heydarieh", "raz-jargalan", "aran-bidgol", "meshgin-shahr"],
        )

    def test_normalize_internal_path(self):
        self.assertEqual(
            blg.normalize_internal_path("https://sarzaminaryan.ir/city/qaemshahr"),
            (True, "/city/qaemshahr/", "sarzaminaryan.ir"),
        )
        self.assertEqual(
            blg.normalize_internal_path("/province/mazandaran/"),
            (True, "/province/mazandaran/", "sarzaminaryan.ir"),
        )
        self.assertEqual(
            blg.normalize_internal_path("https://whc.unesco.org/en/list/1506"),
            (False, "https://whc.unesco.org/en/list/1506", "whc.unesco.org"),
        )
        self.assertEqual(blg.normalize_internal_path("#faq"), (False, "", ""))

    def test_synthetic_graph_detects_missing_and_duplicate_links(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            corpus = {
                "records": [
                    {
                        "wp_id": 10,
                        "post_type": "province",
                        "slug": "tehran",
                        "title": "استان تهران",
                        "status": "publish",
                        "date_modified": "2026-11-20 10:00:00",
                        "permalink": "https://sarzaminaryan.ir/province/tehran/",
                        "content": '<p><a href="/city/varamin/">ورامین</a></p>',
                    },
                    {
                        "wp_id": 218,
                        "post_type": "city",
                        "slug": "varamin",
                        "title": "ورامین",
                        "status": "publish",
                        "date_modified": "2026-12-01 10:00:00",
                        "permalink": "https://sarzaminaryan.ir/city/varamin/",
                        "relations": {"province": "tehran"},
                        "content": "",
                    },
                    {
                        "wp_id": 5516,
                        "post_type": "attraction",
                        "slug": "varamin-jameh-mosque",
                        "title": "مسجد جامع ورامین",
                        "status": "publish",
                        "date_modified": "2026-11-21 10:00:00",
                        "permalink": "https://sarzaminaryan.ir/attraction/varamin-jameh-mosque/",
                        "relations": {"province": "tehran", "city": "varamin"},
                        "content": '<p><a href="/city/varamin/">ورامین</a></p>',
                    },
                ]
            }
            corpus_path = tmp / "corpus.json"
            corpus_path.write_text(json.dumps(corpus, ensure_ascii=False), encoding="utf-8")

            waves_path = tmp / "waves.json"
            waves_path.write_text(
                json.dumps(
                    {
                        "waves": [
                            {
                                "id": "w06",
                                "counties": [
                                    {
                                        "slug": "varamin",
                                        "registry_slug": "varamin",
                                        "province_slug": "tehran",
                                        "rank": 59,
                                    }
                                ],
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )

            outbox_root = tmp / "outbox"
            ob = outbox_root / "20261117-replace-varamin"
            ob.mkdir(parents=True)
            # Missing province link, duplicate link to broken target, and invalid neighbor
            (ob / "varamin-218.html").write_text(
                '<p><a href="/city/does-not-exist/">خراب</a> <a href="/city/does-not-exist/">تکرار</a></p>',
                encoding="utf-8",
            )
            (ob / "varamin-218.meta.json").write_text(
                json.dumps(
                    {
                        "sa_province_id": 10,
                        "sa_cty_neighbors": "bad-neighbor - شمال",
                        "sa_sources": ["https://whc.unesco.org/en/list/1"],
                    }
                ),
                encoding="utf-8",
            )

            results_dir = tmp / "results"
            results_dir.mkdir()
            (results_dir / "20261203-w06-publish.json").write_text(
                json.dumps(
                    {
                        "ok": True,
                        "steps": [
                            {
                                "cmd": "update",
                                "slug": "varamin",
                                "result": {"id": 218, "modified_gmt": "2026-12-03 11:32:08"},
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )

            graph = blg.build_graph(
                corpus_path=corpus_path,
                outbox_mode="published",
                outbox_root=outbox_root,
                results_dir=results_dir,
                waves_file=waves_path,
            )
            c = graph["counts"]
            self.assertEqual(c["wave_missing_province_body_link"], 1)
            self.assertEqual(c["wave_missing_attraction_body_link"], 1)
            self.assertEqual(c["duplicate_body_destinations"], 1)
            self.assertEqual(c["broken_body_internal_links"], 2)
            self.assertEqual(c["broken_neighbor_slugs"], 1)
            self.assertEqual(graph["recent_10_rail"][0]["path"], "/city/varamin/")

    def test_real_registry_graph_builds_cleanly(self):
        graph = blg.build_graph(corpus_path=blg.REGISTRY_FALLBACK, outbox_mode="published")
        expected_waves = len(list((blg.ROOT / "tools/wp-agent/results").glob("20261203-w*-publish.json")))
        self.assertGreater(graph["counts"]["total_nodes"], 600)
        self.assertGreaterEqual(expected_waves, 6)
        self.assertEqual(len(graph["wave_summaries"]), expected_waves)
        self.assertEqual(graph["counts"]["duplicate_body_destinations"], 0)
        wave_broken_neighbors = [x for x in graph["issues"]["broken_neighbor_slugs"] if x.get("has_outbox_overlay")]
        self.assertEqual(wave_broken_neighbors, [])


if __name__ == "__main__":
    unittest.main()

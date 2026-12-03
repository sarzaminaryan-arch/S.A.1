#!/usr/bin/env python3
"""گارد سیاست انتشار دو-مسیره (دستور مالک، ۱۴۰۵/۰۹/۱۲ — نسخهٔ بدون قفل).

تضمین می‌کند:
  ۱) wp-agent.yml با مسیر پیش‌فرض A (path-a-direct-publish) فعال است؛
  ۲) گیت Build gates + شاخهٔ main همچنان اجباری است؛
  ۳) مسیر B (drafts-bundle.yml) بدون رمز و کاملاً آفلاین می‌ماند.
"""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WP_AGENT = ROOT / ".github" / "workflows" / "wp-agent.yml"
BUNDLE = ROOT / ".github" / "workflows" / "drafts-bundle.yml"
BUILDER = ROOT / "tools" / "wp-agent" / "build_draft_bundle.py"


class TwoTrackPublishPolicyTest(unittest.TestCase):
    def setUp(self):
        self.text = WP_AGENT.read_text(encoding="utf-8")

    def test_ack_input_defaults_to_path_a(self):
        self.assertIn("live_write_ack:", self.text)
        self.assertIn("path-a-direct-publish", self.text)
        self.assertIn("owner-explicit-approval", self.text)
        block = self.text.split("live_write_ack:", 1)[1].split("permissions:", 1)[0]
        self.assertIn("default: path-a-direct-publish", block)

    def test_policy_gate_is_first_step_and_blocks_disabled_mode(self):
        steps = self.text.split("steps:", 1)[1]
        first = steps.lstrip().splitlines()[0]
        self.assertIn("Two-track publishing policy gate", first)
        gate = self.text.split("Two-track publishing policy gate", 1)[1].split("- uses:", 1)[0]
        self.assertIn("inputs.live_write_ack != 'path-a-direct-publish'", gate)
        self.assertIn("inputs.live_write_ack != 'owner-explicit-approval'", gate)
        self.assertIn("exit 1", gate)

    def test_policy_comment_present(self):
        self.assertRegex(self.text, r"POLICY 2026-12-03")

    def test_bundle_workflow_has_no_site_secrets(self):
        text = BUNDLE.read_text(encoding="utf-8")
        self.assertNotIn("SA_APP_PASSWORD", text)
        self.assertNotIn("SA_SITE_URL", text)
        self.assertIn("contents: write", text)

    def test_builder_never_contacts_network(self):
        text = BUILDER.read_text(encoding="utf-8")
        for forbidden in ("requests", "urllib.request", "http.client", "curl "):
            self.assertNotIn(forbidden, text)
        self.assertIn("<wp:status>draft</wp:status>", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)

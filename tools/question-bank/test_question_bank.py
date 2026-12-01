#!/usr/bin/env python3
"""تست گارد بانک سؤال: بانک واقعی باید پاس شود و هر قاعده باید واقعاً بگیرد."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import validate_bank  # noqa: E402

BANK = json.loads(validate_bank.DEFAULT_BANK.read_text(encoding="utf-8"))


def card(card_id: str = "K-001") -> dict:
    return copy.deepcopy(next(c for c in BANK["cards"] if c["id"] == card_id))


def errors_for(cards: list[dict]) -> list[str]:
    bank = copy.deepcopy(BANK)
    bank["cards"] = cards
    return validate_bank.validate(bank)


class RealBankTests(unittest.TestCase):
    def test_repository_bank_passes_its_own_guard(self):
        self.assertEqual(validate_bank.validate(BANK), [])

    def test_repository_bank_has_publishable_cards(self):
        summary = validate_bank.summarize(BANK)
        self.assertGreaterEqual(summary["publishable"], 30)
        self.assertEqual(summary["cards"], len(BANK["cards"]))

    def test_cli_exit_code_is_zero_for_real_bank(self):
        self.assertEqual(validate_bank.main(["--quiet"]), 0)


class RuleTests(unittest.TestCase):
    def test_verified_card_without_source_fails(self):
        bad = card()
        bad["sources"] = []
        issues = errors_for([bad])
        self.assertTrue(any("بدون دست‌کم یک منبع verified" in issue for issue in issues))

    def test_verified_card_without_year_fails(self):
        bad = card()
        bad["year"] = "—"
        self.assertTrue(any("باید سال داده را بگوید" in issue for issue in errors_for([bad])))

    def test_verified_card_without_answer_fails(self):
        bad = card()
        bad["answer"] = "—"
        self.assertTrue(any("باید پاسخ داشته باشد" in issue for issue in errors_for([bad])))

    def test_verified_card_without_definition_fails(self):
        bad = card()
        bad["definition"] = "—"
        self.assertTrue(any("تعریف محدوده" in issue for issue in errors_for([bad])))

    def test_source_without_note_fails(self):
        bad = card()
        bad["sources"][0]["note"] = ""
        self.assertTrue(any("یادداشت ندارد" in issue for issue in errors_for([bad])))

    def test_source_without_url_fails(self):
        bad = card()
        bad["sources"][0]["url"] = "ویکی‌پدیا"
        self.assertTrue(any("نشانی معتبر ندارد" in issue for issue in errors_for([bad])))

    def test_template_only_card_may_be_empty(self):
        empty = card()
        empty.update(status="template_only", answer="—", year="—", definition="—", sources=[])
        self.assertEqual(errors_for([empty]), [])

    def test_conflicted_without_verified_source_fails(self):
        bad = card()
        bad["status"] = "conflicted"
        bad["sources"][0]["status"] = "template_only"
        self.assertTrue(any("وضعیت «conflicted»" in issue for issue in errors_for([bad])))

    def test_latin_digits_fail(self):
        bad = card()
        bad["prompt"] = "در سال 2015 کدام شهر؟"
        self.assertTrue(any("رقم لاتین" in issue for issue in errors_for([bad])))

    def test_banned_editorial_word_fails(self):
        bad = card()
        bad["note"] = "این کارت در حال ساخت است."
        self.assertTrue(any("BANNED" in issue for issue in errors_for([bad])))

    def test_duplicate_id_fails(self):
        one, two = card("K-001"), card("K-002")
        two["id"] = one["id"]
        self.assertTrue(any("شناسهٔ تکراری" in issue for issue in errors_for([one, two])))

    def test_duplicate_prompt_fails(self):
        one, two = card("K-001"), card("K-002")
        two["prompt"] = one["prompt"]
        self.assertTrue(any("پرسش تکراری" in issue for issue in errors_for([one, two])))

    def test_template_number_out_of_range_fails(self):
        bad = card()
        bad["template_no"] = 99
        self.assertTrue(any("شمارهٔ قالب" in issue for issue in errors_for([bad])))

    def test_unknown_group_fails(self):
        bad = card()
        bad["group"] = "nope"
        self.assertTrue(any("گروه ناشناخته" in issue for issue in errors_for([bad])))

    def test_unknown_card_key_fails(self):
        bad = card()
        bad["claim"] = "چیزی که کسی نخوانده"
        self.assertTrue(any("کلید ناشناخته" in issue for issue in errors_for([bad])))

    def test_long_prompt_fails(self):
        bad = card()
        bad["prompt"] = "الف " * 300
        self.assertTrue(any("بلندتر از" in issue for issue in errors_for([bad])))

    def test_template_outside_catalogue_fails(self):
        bad = card()
        bad["template_no"] = 63
        # ۶۳ داخل بازهٔ ۱ تا ۶۲ نیست
        self.assertTrue(any("شمارهٔ قالب" in issue for issue in errors_for([bad])))

    def test_answer_type_is_checked(self):
        bad = card()
        bad["answer_type"] = "province"
        self.assertTrue(any("نوع پاسخ نامعتبر" in issue for issue in errors_for([bad])))


class TemplateCatalogueTests(unittest.TestCase):
    def test_catalogue_has_all_62_templates(self):
        numbers = validate_bank.template_numbers()
        self.assertEqual(numbers, set(range(1, 63)))

    def test_every_card_uses_a_catalogue_template(self):
        numbers = validate_bank.template_numbers()
        for card_ in BANK["cards"]:
            self.assertIn(card_["template_no"], numbers, card_["id"])

    def test_card_with_template_missing_from_catalogue_fails(self):
        bad = card()
        bad["template_no"] = 5
        issues = validate_bank.validate({**copy.deepcopy(BANK), "cards": [bad]}, templates=set(range(1, 5)))
        self.assertTrue(any("در فهرست ۶۲ قالبی نیست" in issue for issue in issues))


class DocSyncTests(unittest.TestCase):
    DOC = validate_bank.DEFAULT_DOC

    def test_repository_doc_is_in_sync_with_bank(self):
        before = self.DOC.read_text(encoding="utf-8")
        changed = validate_bank.sync_doc(BANK, self.DOC)
        if changed:  # نوشتن را برمی‌گردانیم تا تست سند را تغییر ندهد
            self.DOC.write_text(before, encoding="utf-8")
        self.assertFalse(changed, "جدول‌های سند با JSON ناهم‌خوان‌اند — --emit-doc را اجرا کنید")

    def test_every_card_appears_in_rendered_tables(self):
        tables = validate_bank.render_tables(BANK)
        for card in BANK["cards"]:
            self.assertIn(card["id"], tables)

    def test_doc_without_marker_is_left_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "no-marker.md"
            doc.write_text("سند بدون نشانگر", encoding="utf-8")
            self.assertFalse(validate_bank.sync_doc(BANK, doc))
            self.assertEqual(doc.read_text(encoding="utf-8"), "سند بدون نشانگر")

    def test_mismatched_doc_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "doc.md"
            doc.write_text("# سند\n\n" + validate_bank.DOC_MARKER + "\n\nجدول کهنه\n\n---\n\n## پایان\n",
                           encoding="utf-8")
            self.assertTrue(validate_bank.sync_doc(BANK, doc))
            text = doc.read_text(encoding="utf-8")
            self.assertNotIn("جدول کهنه", text)
            self.assertIn("K-001", text)
            self.assertIn("## پایان", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)

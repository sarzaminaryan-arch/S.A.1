#!/usr/bin/env python3
"""گارد بانک سؤال «حدس شهر ایران».

چرا این گارد: سند ایدهٔ محتوایی بانک سؤال را می‌خواهد و بزرگ‌ترین خطر این قالب،
ادعای بی‌منبع است («پرباران‌ترین»، «اولین»، «بزرگ‌ترین»). این گارد نمی‌گذارد
کارتی بی‌منبع یا با عدد و سال مبهم وارد کاروسل شود.

چه چیزهایی را می‌گیرد:
  ۱) نبود کلید لازم یا کلید ناشناخته در فایل/کارت؛
  ۲) وضعیت نامعتبر یا ادعای «verified» بدون منبع خوانده‌شدهٔ verified؛
  ۳) ادعای verified بدون سال و بدون تعریف محدوده («شهر» یعنی چه)؛
  ۴) پاسخ خالی («—») برای کارت verified؛
  ۵) شناسهٔ تکراری، متن پرسش تکراری و شمارهٔ قالب خارج از بازه؛
  ۶) رقم لاتین در متن نمایشی (فارسی باید فارسی نوشته شود)؛
  ۷) خطای املا/نگارش فارسی با همان فیلتر پروژه (`fa_lint.py`)؛
  ۸) طول بیش از حد متن (کاروسل باید خوانا بماند).

اجرا:
    python3 tools/question-bank/validate_bank.py
    python3 tools/question-bank/validate_bank.py --json      # خلاصهٔ ماشینی
    python3 tools/question-bank/validate_bank.py path.json
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BANK = ROOT / "tools/question-bank/iran_city_quiz_bank.json"
DEFAULT_DOC = ROOT / "docs/content/iran-city-guess-question-bank.md"
DEFAULT_TEMPLATES = ROOT / "docs/content/iran-city-quiz-templates.md"
DOC_MARKER = "<!-- AUTO-TABLES -->"
FA_LINT = ROOT / "tools/wp-agent/replace_src/fa_lint.py"

STATUSES = {"verified", "conflicted", "template_only"}
ANSWER_TYPES = {"city", "natural_site", "group"}
SOURCE_REQUIRED = {"publisher", "title", "url", "accessed", "status", "note"}
TOP_REQUIRED = {"schema_version", "title", "updated", "scope_note",
                "answer_types", "status_values", "groups", "cards"}
CARD_REQUIRED = {"id", "group", "template_no", "question_type", "prompt", "answer",
                 "answer_type", "definition", "metric", "year", "sources", "status",
                 "difficulty", "note"}
CARD_TEXT_KEYS = ("question_type", "prompt", "answer", "definition", "metric", "year", "note")
MAX_LEN = {"prompt": 420, "answer": 240, "note": 320, "definition": 200, "question_type": 40}
TEMPLATE_MIN, TEMPLATE_MAX = 1, 62
EMPTY_MARK = "—"
LATIN_DIGIT_RE = re.compile(r"[0-9]")


def load_fa_lint():
    spec = importlib.util.spec_from_file_location("fa_lint", FA_LINT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def template_numbers(path: Path = DEFAULT_TEMPLATES) -> set[int]:
    """شمارهٔ قالب‌های موجود در فهرست ۶۲ قالبی (ستون اول جدول سند)."""
    if not path.exists():
        return set()
    numbers: set[int] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\|\s*(\d{1,2})\s*\|", line)
        if match:
            numbers.add(int(match.group(1)))
    return numbers


def validate(bank: dict, fa_lint=None, templates: set[int] | None = None) -> list[str]:
    errors: list[str] = []
    fa_lint = fa_lint or load_fa_lint()

    missing = TOP_REQUIRED - set(bank)
    if missing:
        errors.append("TOP: کلیدهای غایب — " + "، ".join(sorted(missing)))
        return errors
    extra = set(bank) - TOP_REQUIRED
    if extra:
        errors.append("TOP: کلید ناشناخته — " + "، ".join(sorted(extra)))

    if templates is None:
        templates = template_numbers()
    groups = {g.get("id") for g in bank["groups"] if isinstance(g, dict)}
    cards = bank["cards"]
    if not isinstance(cards, list) or not cards:
        return errors + ["TOP: فهرست کارت‌ها خالی یا نامعتبر است"]

    seen_ids: dict[str, int] = {}
    seen_prompts: dict[str, str] = {}
    for index, card in enumerate(cards):
        label = card.get("id", f"#{index}")
        if not isinstance(card, dict):
            errors.append(f"{label}: کارت باید شیء باشد")
            continue

        missing = CARD_REQUIRED - set(card)
        if missing:
            errors.append(f"{label}: کلیدهای غایب — " + "، ".join(sorted(missing)))
            continue
        extra = set(card) - CARD_REQUIRED
        if extra:
            errors.append(f"{label}: کلید ناشناخته — " + "، ".join(sorted(extra)))

        if not re.fullmatch(r"[A-Z]+-\d{3}", card["id"]):
            errors.append(f"{label}: شناسه باید مانند K-001 باشد")
        else:
            if card["id"] in seen_ids:
                errors.append(f"{label}: شناسهٔ تکراری (کارت شمارهٔ {seen_ids[card['id']]})")
            seen_ids.setdefault(card["id"], index)

        if not str(card.get("question_type", "")).strip():
            errors.append(f"{label}: «question_type» نباید خالی باشد")
        if card["group"] not in groups:
            errors.append(f"{label}: گروه ناشناخته «{card['group']}»")
        if not isinstance(card["template_no"], int) or not TEMPLATE_MIN <= card["template_no"] <= TEMPLATE_MAX:
            errors.append(f"{label}: شمارهٔ قالب باید عددی بین {TEMPLATE_MIN} و {TEMPLATE_MAX} باشد")
        elif templates and card["template_no"] not in templates:
            errors.append(f"{label}: قالب {card['template_no']} در فهرست ۶۲ قالبی نیست")
        if card["status"] not in STATUSES:
            errors.append(f"{label}: وضعیت نامعتبر «{card['status']}»")
        if card["answer_type"] not in ANSWER_TYPES:
            errors.append(f"{label}: نوع پاسخ نامعتبر «{card['answer_type']}»")
        if not isinstance(card["difficulty"], int) or not 1 <= card["difficulty"] <= 5:
            errors.append(f"{label}: سختی باید عددی بین ۱ تا ۵ باشد")

        prompt = str(card["prompt"]).strip()
        if prompt in seen_prompts:
            errors.append(f"{label}: پرسش تکراری با کارت {seen_prompts[prompt]}")
        seen_prompts.setdefault(prompt, label)

        for key in CARD_TEXT_KEYS:
            value = card[key]
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{label}: «{key}» باید متن ناتهی باشد")
                continue
            if key in MAX_LEN and len(value) > MAX_LEN[key]:
                errors.append(f"{label}: «{key}» بلندتر از {MAX_LEN[key]} نویسه است ({len(value)})")
            if LATIN_DIGIT_RE.search(value):
                errors.append(f"{label}: «{key}» رقم لاتین دارد — ارقام فارسی به‌کار رود")
            for issue in fa_lint.scan(value, f"{label}.{key}: "):
                errors.append(issue)
            # «RTL/LTR»: خط تیرهٔ دوسویهٔ عربی و فاصلهٔ باریک هم مشکل‌سازند
            if "\u200f" in value or "\u200e" in value:
                errors.append(f"{label}: «{key}» نشانگر جهت نامرئی دارد")

        sources = card["sources"]
        if not isinstance(sources, list):
            errors.append(f"{label}: «sources» باید فهرست باشد")
            sources = []
        for s_index, source in enumerate(sources):
            if not isinstance(source, dict):
                errors.append(f"{label}: منبع {s_index} باید شیء باشد")
                continue
            s_missing = SOURCE_REQUIRED - set(source)
            if s_missing:
                errors.append(f"{label}: منبع {s_index} کلید غایب دارد — " + "، ".join(sorted(s_missing)))
            s_extra = set(source) - SOURCE_REQUIRED
            if s_extra:
                errors.append(f"{label}: منبع {s_index} کلید ناشناخته — " + "، ".join(sorted(s_extra)))
            url = str(source.get("url", ""))
            if not url.startswith(("http://", "https://", "doi:")):
                errors.append(f"{label}: منبع {s_index} نشانی معتبر ندارد")
            if source.get("status") not in STATUSES:
                errors.append(f"{label}: منبع {s_index} وضعیت نامعتبر دارد")
            if not str(source.get("note", "")).strip():
                errors.append(f"{label}: منبع {s_index} یادداشت ندارد — چه چیزی از آن خوانده شد؟")

        verified_sources = [s for s in sources if isinstance(s, dict) and s.get("status") == "verified"]
        if card["status"] in ("verified", "conflicted") and not verified_sources:
            errors.append(f"{label}: وضعیت «{card['status']}» بدون دست‌کم یک منبع verified مجاز نیست")
        if card["status"] == "verified":
            if not sources:
                errors.append(f"{label}: کارت verified باید منبع داشته باشد")
            if str(card["year"]).strip() in ("", EMPTY_MARK):
                errors.append(f"{label}: کارت verified باید سال داده را بگوید")
            if str(card["definition"]).strip() in ("", EMPTY_MARK):
                errors.append(f"{label}: کارت verified باید تعریف محدوده را بگوید")
            if str(card["answer"]).strip() in ("", EMPTY_MARK):
                errors.append(f"{label}: کارت verified باید پاسخ داشته باشد")
        if str(card["year"]).strip() == EMPTY_MARK and card["status"] != "template_only":
            errors.append(f"{label}: سال خالی فقط برای کارت template_only مجاز است")
    return errors


def summarize(bank: dict) -> dict:
    cards = bank["cards"]
    by_status: dict[str, int] = {}
    for card in cards:
        by_status[card["status"]] = by_status.get(card["status"], 0) + 1
    return {
        "cards": len(cards),
        "by_status": dict(sorted(by_status.items())),
        "by_group": {g["id"]: sum(1 for c in cards if c["group"] == g["id"]) for g in bank["groups"]},
        "publishable": sum(1 for c in cards if c["status"] == "verified"),
    }


STATUS_LABELS = {
    "verified": "آمادهٔ انتشار (verified)",
    "conflicted": "دارای اختلاف منبع (conflicted)",
    "template_only": "فقط قالب (template_only)",
}
STATUS_ORDER = ("verified", "conflicted", "template_only")


def _cell(text: str, limit: int = 0) -> str:
    text = re.sub(r"\s+", " ", str(text)).replace("|", "/").strip()
    if limit and len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text


def render_tables(bank: dict) -> str:
    """جدول‌های سند از همان JSON ساخته می‌شوند تا سند و داده از هم جدا نیفتند."""
    cards = bank["cards"]
    groups = {g["id"]: g["title"] for g in bank["groups"]}
    lines: list[str] = []
    for status in STATUS_ORDER:
        rows = [c for c in cards if c["status"] == status]
        if not rows:
            continue
        lines.append(f"### {STATUS_LABELS[status]} — {len(rows)} کارت\n")
        lines.append("| شناسه | قالب | گروه | پرسش | پاسخ | سال داده | منبع اصلی |")
        lines.append("|---|---|---|---|---|---|---|")
        for card in rows:
            primary = card["sources"][0] if card["sources"] else {}
            source = _cell(primary.get("title", "—"), 46)
            publisher = _cell(primary.get("publisher", ""), 30)
            source_cell = f"{publisher} — {source}" if publisher else source
            lines.append(
                "| {id} | {tpl} | {group} | {prompt} | {answer} | {year} | {source} |".format(
                    id=card["id"],
                    tpl=card["template_no"],
                    group=_cell(groups.get(card["group"], card["group"]), 24),
                    prompt=_cell(card["prompt"], 120),
                    answer=_cell(card["answer"], 60),
                    year=_cell(card["year"], 40),
                    source=source_cell,
                )
            )
        lines.append("")
    lines.append("شرح فیلدها و قاعدهٔ هر وضعیت در بخش ۲ همین سند آمده است.")
    return "\n".join(lines)


def sync_doc(bank: dict, doc_path: Path) -> bool:
    """جدول‌های سند را از JSON بازتولید می‌کند. True یعنی سند تغییر کرد."""
    if not doc_path.exists():
        return False
    text = doc_path.read_text(encoding="utf-8")
    if DOC_MARKER not in text:
        return False
    head, tail = text.split(DOC_MARKER, 1)
    # بخش خودکار تا خط افقی بعدی جایگزین می‌شود
    if "\n---\n" in tail:
        rest = "\n---\n" + tail.split("\n---\n", 1)[1]
    else:
        rest = tail
    new_text = head + DOC_MARKER + "\n\n" + render_tables(bank) + "\n" + rest
    if new_text == text:
        return False
    doc_path.write_text(new_text, encoding="utf-8")
    return True


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="گارد بانک سؤال حدس شهر ایران")
    parser.add_argument("path", nargs="?", default=str(DEFAULT_BANK))
    parser.add_argument("--json", action="store_true", help="خلاصهٔ ماشینی چاپ شود")
    parser.add_argument("--quiet", action="store_true", help="فقط خطاها چاپ شوند")
    parser.add_argument("--emit-doc", action="store_true", help="جدول‌های سند را از JSON بازتولید کن")
    parser.add_argument("--check-doc", action="store_true", help="اگر جدول‌های سند با JSON ناهم‌خوان باشند خطا بده")
    parser.add_argument("--doc", default=str(DEFAULT_DOC), help="مسیر سند راهنما")
    args = parser.parse_args(argv)

    path = Path(args.path)
    try:
        bank = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"خطا در خواندن {path}: {exc}", file=sys.stderr)
        return 2

    errors = validate(bank)
    doc_path = Path(args.doc)
    if args.emit_doc:
        changed = sync_doc(bank, doc_path)
        print("سند به‌روز شد." if changed else "سند از قبل هم‌خوان بود.")
    elif args.check_doc:
        before = doc_path.read_text(encoding="utf-8") if doc_path.exists() else ""
        if sync_doc(bank, doc_path):
            doc_path.write_text(before, encoding="utf-8")
            errors.append("DOC: جدول‌های سند با JSON ناهم‌خوان‌اند — --emit-doc را اجرا کنید")
    if args.json:
        print(json.dumps({"errors": errors, **summarize(bank)}, ensure_ascii=False, indent=2))
    else:
        if not args.quiet:
            print(f"بانک: {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")
            print(json.dumps(summarize(bank), ensure_ascii=False, indent=2))
        for issue in errors:
            print(f"❌ {issue}")
        if errors:
            print(f"\n{len(errors)} ایراد — تا رفع آن‌ها کارت‌ها منتشر نشوند.")
        else:
            print("\n✅ همهٔ کارت‌ها سازگار با قاعدهٔ منبع‌داری‌اند.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

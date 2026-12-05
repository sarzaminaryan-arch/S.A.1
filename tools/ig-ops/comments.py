#!/usr/bin/env python3
"""
Comment management: fetch -> classify -> draft replies in the brand voice.

APPROVAL GATE:
    Default mode is read-only: it fetches comments and prints drafts.
    `--hide-spam` and `--reply` require `--approve`; without it nothing is written.

    python3 tools/ig-ops/comments.py --media-id <id>                 # read + drafts
    python3 tools/ig-ops/comments.py --recent 5 --json out.json      # last 5 posts
    python3 tools/ig-ops/comments.py --media-id <id> --hide-spam --approve
    python3 tools/ig-ops/comments.py --media-id <id> --reply --category praise --approve

Classification is rule-based (deterministic, auditable). No third-party NLP, no scraping.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ig_api import GraphClient, GraphError, client_from_env  # noqa: E402

CATEGORIES = ("question", "praise", "complaint", "spam", "neutral")

QUESTION_PATTERNS = [
    r"[؟?]", r"\bچطور\b", r"\bچگونه\b", r"\bچرا\b", r"\bکی\b", r"\bکجا\b", r"\bکدام\b",
    r"\bچیه\b", r"\bچیست\b", r"\bمیشه\b", r"\bمی‌شه\b", r"\bراهنمایی\b", r"\bمنبعش\b",
    r"\bآمارش\b", r"\bچند\s", r"\bکدوم\b",
    r"\bhow\b", r"\bwhy\b", r"\bwhen\b", r"\bwhere\b", r"\bwhat\b", r"\bcan i\b",
]
PRAISE_PATTERNS = [
    r"مرسی", r"ممنون", r"عالی", r"فوق.العاده", r"بی.نظیر", r"آفرین", r"دمت", r"ای.ل",
    r"❤", r"👏", r"🔥", r"😍", r"\blove\b", r"\bamazing\b", r"\bbeautiful\b", r"\bgreat\b",
]
COMPLAINT_PATTERNS = [
    r"اشتباه", r"غلط", r"نادرست", r"بی.ربط", r"نارضایت", r"شکایت",
    r"خیلی بد", r"ناپسندید", r"ناراحت", r"دروغ", r"جعلی", r"بی.عرض",
    r"\bwrong\b", r"\bfake\b", r"\bscam\b", r"\bterrible\b",
]
SPAM_PATTERNS = [
    r"follow.?back", r"\bf4f\b", r"\bfollowed\b", r"دنبال کنم", r"دنبال\.ت", r"پی.وی", r"دایرکت",
    r"DM me", r"bit\.ly", r"tinyurl", r"t\.me/", r"whatsapp", r"telegram",
    r"کسب و کار", r"همکاری", r"تبلیغ", r"ارزدان", r"سرمایه", r"رمزارز", r"crypto",
    r"بزن رو", r" join ", r"https?://\S+\s*@\w+",
]
URL_RE = re.compile(r"https?://")
PHONE_RE = re.compile(r"(?:\+?\d[\d\s\-()]{8,})")
MENTION_RE = re.compile(r"@\w+")


def load_brand(path: Optional[str]) -> Dict[str, Any]:
    default = {
        "reply_voice": {
            "greeting": "سلام 👋",
            "sign_off": "— سرزمین آریان",
            "rules": [],
        }
    }
    if path and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            return {**default, **json.load(fh)}
    return default


def classify(text: str) -> Dict[str, Any]:
    raw = text or ""
    low = raw.lower()
    scores = {"question": 0, "praise": 0, "complaint": 0, "spam": 0}
    hits: Dict[str, List[str]] = {k: [] for k in scores}

    for name, patterns in (
        ("question", QUESTION_PATTERNS), ("praise", PRAISE_PATTERNS),
        ("complaint", COMPLAINT_PATTERNS), ("spam", SPAM_PATTERNS),
    ):
        for pat in patterns:
            if re.search(pat, low if pat.isascii() else raw, flags=re.IGNORECASE):
                scores[name] += 1
                hits[name].append(pat)

    spam_signals = 0
    if URL_RE.search(raw):
        spam_signals += 1
    if PHONE_RE.search(raw):
        spam_signals += 1
    if len(MENTION_RE.findall(raw)) >= 2:
        spam_signals += 1
    if len(raw) > 400:
        spam_signals += 1
    scores["spam"] += spam_signals
    if spam_signals:
        hits["spam"] += [f"structural:{n}" for n in range(spam_signals)]

    best = max(scores, key=lambda k: scores[k])
    category = best if scores[best] > 0 else "neutral"
    return {"category": category, "scores": scores, "hits": {k: v for k, v in hits.items() if v}}


def draft_reply(comment: Dict[str, Any], brand: Dict[str, Any], context: Dict[str, Any]) -> str:
    voice = brand.get("reply_voice", {})
    greeting = voice.get("greeting", "سلام 👋")
    sign_off = voice.get("sign_off", "")
    site = brand.get("site", "https://sarzaminaryan.ir")
    category = comment["category"]
    text = (comment.get("text") or "").strip()

    if category == "spam":
        return ""  # spam is hidden, never answered
    if category == "praise":
        body = "ممنون از انرژی خوبت 🙏 اگر دنبال جزئیات و منبع عددی همین پستی، صفحهٔ همان استان در سایت هست."
    elif category == "question":
        body = (
            "سؤال خوبی است. عدد و منبع این پست در صفحهٔ همان استان/شهر در سایت کامل آمده "
            f"({site}) — و یادت باشد که این اعداد قطعی نیستند و «غیررسمی» علامت خورده‌اند."
        )
    elif category == "complaint":
        body = (
            "ممنون که گفتی. اگر خطایی در عدد یا منبع دیدی، همان صفحه در سایت مرجع دقیق را دارد و "
            "اصلاحش می‌کنیم. برای ادامهٔ گفت‌وگو لطفاً مشخصات خطا را بنویس."
        )
    else:
        body = "مرسی از حضورت 👇 حدس تو برای پست بعدی چه بود؟"

    parts = [greeting, body]
    if sign_off:
        parts.append(sign_off)
    return "\n".join(parts)


def fetch_comments(client: GraphClient, media_id: str, limit: int = 100) -> List[Dict[str, Any]]:
    fields = "id,text,username,timestamp,like_count,hidden,is_hidden,replies"
    out: List[Dict[str, Any]] = []
    try:
        for item in client.paginate(f"/{media_id}/comments", {"fields": fields, "limit": 50}):
            out.append(item)
            if len(out) >= limit:
                break
    except GraphError as exc:
        print(f"  comments fetch failed for {media_id}: {exc}")
    return out


def run(args: argparse.Namespace) -> Dict[str, Any]:
    client = client_from_env(mode=args.mode, version=args.version, token_file=args.token_file)
    ig_id = args.ig_user_id or os.environ.get("IG_USER_ID") or ""
    brand = load_brand(args.brand)

    media_ids: List[str] = []
    if args.media_id:
        media_ids = [args.media_id]
    elif args.recent:
        res = client.get(f"/{ig_id}/media", {"fields": "id,permalink,timestamp,caption",
                                             "limit": args.recent})
        media_ids = [m["id"] for m in res.get("data", []) if m.get("id")]
    else:
        raise SystemExit("give --media-id or --recent N")

    report: Dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "media": [],
        "counts": {c: 0 for c in CATEGORIES},
        "actions_taken": [],
    }

    for mid in media_ids:
        comments = fetch_comments(client, mid, args.limit)
        rows = []
        for c in comments:
            info = classify(c.get("text") or "")
            entry = {
                "id": c.get("id"),
                "from": c.get("username") or c.get("from", {}).get("username"),
                "text": (c.get("text") or "")[:500],
                "timestamp": c.get("timestamp"),
                "like_count": c.get("like_count"),
                "hidden": c.get("is_hidden") or c.get("hidden"),
                "category": info["category"],
                "scores": info["scores"],
                "evidence": info["hits"],
                "draft_reply": draft_reply({**c, "category": info["category"]}, brand, {}),
            }
            rows.append(entry)
            report["counts"][info["category"]] += 1
        report["media"].append({"media_id": mid, "comments": rows})

    # ---- gated actions ------------------------------------------------------
    wants_write = args.hide_spam or args.reply
    if wants_write and not args.approve:
        report["blocked"] = (
            "Write action requested without --approve. Nothing was sent to Instagram. "
            "Re-run with --approve after reading the drafts."
        )
    elif wants_write:
        for block in report["media"]:
            for row in block["comments"]:
                if args.hide_spam and row["category"] == "spam" and not row["hidden"]:
                    try:
                        client.post(f"/{row['id']}", {"hide": "true"})
                        report["actions_taken"].append({"action": "hide", "comment_id": row["id"]})
                    except GraphError as exc:
                        report["actions_taken"].append({"action": "hide", "comment_id": row["id"],
                                                        "error": str(exc)})
                if args.reply and row["category"] in (args.category or []) and row["draft_reply"]:
                    try:
                        res = client.post(f"/{row['id']}/replies", {"message": row["draft_reply"]})
                        report["actions_taken"].append({"action": "reply", "comment_id": row["id"],
                                                        "reply_id": res.get("id")})
                    except GraphError as exc:
                        report["actions_taken"].append({"action": "reply", "comment_id": row["id"],
                                                        "error": str(exc)})
    return report


def print_report(report: Dict[str, Any], verbose: bool) -> None:
    print("=" * 72)
    print(f"Comment triage — {report['generated_at']}")
    print(f"counts: {json.dumps(report['counts'], ensure_ascii=False)}")
    if report.get("blocked"):
        print(f"\nBLOCKED: {report['blocked']}")
    for block in report["media"]:
        print(f"\n--- media {block['media_id']} ({len(block['comments'])} comments) ---")
        for row in block["comments"]:
            flag = "HIDDEN" if row["hidden"] else row["category"].upper()
            print(f"\n[{flag}] {row['from']} · {str(row['timestamp'])[:16]}")
            print(f"  text : {row['text'][:160]}")
            if verbose:
                print(f"  why  : {row['evidence']}")
            if row["draft_reply"]:
                print(f"  draft: {row['draft_reply'][:200]}")
    if report["actions_taken"]:
        print(f"\nactions taken: {json.dumps(report['actions_taken'], ensure_ascii=False)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch, classify and draft replies for IG comments.")
    parser.add_argument("--media-id")
    parser.add_argument("--recent", type=int, default=0)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--category", action="append", choices=list(CATEGORIES),
                        help="categories to auto-draft/reply to (repeatable)")
    parser.add_argument("--reply", action="store_true", help="post drafted replies (needs --approve)")
    parser.add_argument("--hide-spam", action="store_true", help="hide spam comments (needs --approve)")
    parser.add_argument("--approve", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--brand", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "brand.json"))
    parser.add_argument("--mode", choices=["facebook", "instagram"], default=None)
    parser.add_argument("--version", default=None)
    parser.add_argument("--ig-user-id", default=None)
    parser.add_argument("--token-file", default=None)
    parser.add_argument("--json", dest="json_out", default=None)
    args = parser.parse_args()

    report = run(args)
    print_report(report, args.verbose)
    if args.json_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)) or ".", exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
        print(f"\nwrote {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

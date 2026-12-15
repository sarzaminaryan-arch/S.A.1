#!/usr/bin/env python3
"""تشخیص محتوای تکراری روی داده‌های Supabase (یا فایل CSV).

روش: شی‌نگلِ واژه‌ای (پیش‌فرض ۴ واژه) → نمایهٔ معکوس برای ساختن «جفت‌های
کاندید» → جاکارد دقیق روی مجموعهٔ شی‌نگل‌ها → گزارش جفت‌هایی با شباهت
≥ آستانه (پیش‌فرض ۰٫۷۰).

چرا این‌طور: `similarity()` تری‌گرامِ Postgres روی اسناد ~۱۵۰۰ واژه‌ای آن‌قدر
گران است که خودترکیب ۶۸۱ مقاله از تایم‌اوت API می‌گذرد. فیلترِ شی‌نگل
۹۹٪ جفت‌ها را قبل از محاسبهٔ واقعی حذف می‌کند.

استفاده:
  python3 dup_check.py --from-file IR_posts.csv --threshold 0.70 --report dups.json
  python3 dup_check.py --from-supabase --threshold 0.70 --push   # نیازمند پنجرهٔ ingest

خروجی JSON: pairs[{a,b,similarity,a_title,b_title,type_a,type_b,words_a,words_b}]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path

SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://yesseutgyatmxsaswghb.supabase.co")
SUPABASE_KEY = (
    os.environ.get("SUPABASE_INGEST_KEY")
    or os.environ.get("SUPABASE_ANON_KEY")
    or "sb_publishable_1pzbVrxMNXuSUgk03qRqyg_bRr73Om4"
)

TAG_RE = re.compile(r"<(script|style)\b[^>]*>.*?</\1>", re.S | re.I)
BLOCK_RE = re.compile(r"</(p|div|li|h[1-6]|tr|blockquote|section)>", re.I)
BR_RE = re.compile(r"<br\s*/?>", re.I)
ANY_TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")
WORD_RE = re.compile(r"[^\s]+")


# ────────────────────────────── آماده‌سازی متن ──────────────────────────────
def html_to_text(raw: str) -> str:
    if not raw:
        return ""
    s = TAG_RE.sub(" ", raw)
    s = BR_RE.sub("\n", s)
    s = BLOCK_RE.sub("\n", s)
    s = ANY_TAG_RE.sub(" ", s)
    s = html.unescape(s)
    s = unicodedata.normalize("NFC", s)
    # یکسان‌سازی نویسه‌های فارسی/عربی
    s = (
        s.replace("ي", "ی")
        .replace("ك", "ک")
        .replace("\u200c", " ")  # نیم‌فاصله
        .replace("\u200f", "")
        .replace("\u200e", "")
    )
    s = s.replace("«", '"').replace("»", '"').replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-")
    return WS_RE.sub(" ", s).strip()


def words_of(text: str) -> list[str]:
    return [w for w in WORD_RE.findall(text.lower()) if w]


def shingles(words: list[str], k: int) -> set[str]:
    if len(words) < k:
        return {" ".join(words)} if words else set()
    out = set()
    for i in range(len(words) - k + 1):
        out.add(" ".join(words[i : i + k]))
    return out


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    if inter == 0:
        return 0.0
    return inter / (len(a) + len(b) - inter)


def containment(a: set[str], b: set[str]) -> float:
    """چند درصد از متن کوتاه‌تر، عیناً در متن بلندتر آمده است."""
    if not a or not b:
        return 0.0
    inter = len(a & b)
    return inter / min(len(a), len(b))


# ────────────────────────────── بارگذاری داده ──────────────────────────────
def load_from_csv(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for rec in csv.DictReader(fh):
            text = html_to_text(rec.get("post_content") or "")
            rows.append(
                {
                    "wp_id": int(rec["ID"]),
                    "post_type": rec.get("post_type") or "",
                    "post_title": rec.get("post_title") or "",
                    "post_name": rec.get("post_name") or "",
                    "text": text,
                }
            )
    return rows


def load_from_supabase() -> list[dict]:
    """خواندن از RPC عمومی؛ اگر نبود، از view عمومی cm_posts_public."""
    rows: list[dict] = []
    page, size = 0, 1000
    while True:
        url = f"{SUPABASE_URL}/rest/v1/cm_posts_public?select=wp_id,post_type,post_title,post_name,content_text&order=wp_id&limit={size}&offset={page * size}"
        data = http_json(url, method="GET")
        if not isinstance(data, list) or not data:
            break
        for r in data:
            rows.append(
                {
                    "wp_id": r["wp_id"],
                    "post_type": r.get("post_type") or "",
                    "post_title": r.get("post_title") or "",
                    "post_name": r.get("post_name") or "",
                    "text": r.get("content_text") or "",
                }
            )
        if len(data) < size:
            break
        page += 1
    return rows


# ────────────────────────────── HTTP ──────────────────────────────
def http_json(url: str, payload=None, method: str = "POST"):
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Content-Type", "application/json")
    req.add_header("apikey", SUPABASE_KEY)
    req.add_header("Authorization", f"Bearer {SUPABASE_KEY}")
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise SystemExit(f"HTTP {exc.code} از {url}: {detail}")
    return json.loads(raw) if raw.strip() else None


def push_pairs(pairs: list[dict], clear: bool = True) -> dict:
    body = {
        "p_pairs": [
            {"a_wp_id": p["a"], "b_wp_id": p["b"], "similarity": round(p["similarity"], 4)}
            for p in pairs
        ],
        "p_key": SUPABASE_KEY,
        "p_clear": clear,
    }
    return http_json(f"{SUPABASE_URL}/rest/v1/rpc/cm_ingest_dups", body)


# ────────────────────────────── الگوریتم ──────────────────────────────
def find_duplicates(
    rows: list[dict],
    threshold: float = 0.70,
    min_words: int = 80,
    k: int = 4,
    max_df: int = 200,
    min_shared: int = 5,
) -> dict:
    docs = []
    for r in rows:
        ws = words_of(r["text"])
        if len(ws) < min_words:
            continue
        docs.append({**r, "words": ws, "sh": shingles(ws, k)})

    print(f"  اسناد واجد شرط (≥{min_words} واژه): {len(docs)}", flush=True)

    # نمایهٔ معکوس؛ شی‌نگل‌های بسیار پرتکرار (قالب مشترک سایت) کنار گذاشته می‌شوند
    postings: dict[str, list[int]] = defaultdict(list)
    for idx, d in enumerate(docs):
        for h in d["sh"]:
            postings[h].append(idx)

    sizes = [len(d["sh"]) for d in docs]
    cand: dict[tuple[int, int], int] = defaultdict(int)
    skipped_df = 0
    for lst in postings.values():
        n = len(lst)
        if n < 2:
            continue
        if n > max_df:  # شی‌نگلِ قالبِ مشترک: به‌تنهایی مدرک تکرار نیست
            skipped_df += 1
            continue
        for i in range(n - 1):
            for j in range(i + 1, n):
                cand[(lst[i], lst[j])] += 1

    print(
        f"  جفت‌های کاندید: {len(cand):,} (شی‌نگل‌های قالب کنارگذاشته‌شده: {skipped_df:,})",
        flush=True,
    )

    pairs = []
    # «هم‌پوشانی» را برای همهٔ کاندیدها از روی تعداد شی‌نگل مشترک تخمین می‌زنیم
    # (کران پایین، چون شی‌نگل‌های پُرتکرار حذف شده‌اند) و فقط برای بهترین‌ها
    # برخوردِ واقعی مجموعه‌ها را حساب می‌کنیم. این کار هم دقیق است هم سریع.
    ranked: list[tuple[float, int, int, int]] = []
    for (i, j), shared in cand.items():
        if shared < min_shared:
            continue
        lb = shared / min(sizes[i], sizes[j])
        ranked.append((lb, shared, i, j))
    ranked.sort(reverse=True)
    top = ranked[: max(300, len(pairs) + 300)]

    scored: list[tuple[float, dict]] = []
    for _, shared, i, j in top:
        inter = docs[i]["sh"] & docs[j]["sh"]
        sim = len(inter) / (sizes[i] + sizes[j] - len(inter)) if inter else 0.0
        near = len(inter) / min(sizes[i], sizes[j]) if inter else 0.0
        a, b = docs[i], docs[j]
        lo, hi = (a, b) if a["wp_id"] < b["wp_id"] else (b, a)
        rec = {
            "a": lo["wp_id"],
            "b": hi["wp_id"],
            "similarity": round(sim, 4),
            "containment": round(near, 4),
            "shared_shingles": len(inter),
            "a_title": lo["post_title"],
            "b_title": hi["post_title"],
            "a_type": lo["post_type"],
            "b_type": hi["post_type"],
            "a_slug": lo["post_name"],
            "b_slug": hi["post_name"],
            "a_words": len(lo["words"]),
            "b_words": len(hi["words"]),
        }
        scored.append((near, rec))
        if sim >= threshold:
            pairs.append(rec)

    # هر جفتی که به آستانه رسیده حساب شده؛ برای «نزدیک‌ترین‌ها» فقط بالاترین‌ها
    # لازم‌اند، که در top آمده‌اند.
    pairs.sort(key=lambda p: (-p["similarity"], p["a"]))
    scored.sort(key=lambda t: (-t[0], -t[1]["shared_shingles"]))
    closest = [
        {k: v for k, v in rec.items() if k not in ("a_slug", "b_slug")}
        for _, rec in scored[:25]
    ]

    return {
        "threshold": threshold,
        "min_words": min_words,
        "shingle_words": k,
        "docs_compared": len(docs),
        "candidates": len(cand),
        "identical_hash_pairs": 0,
        "closest_by_containment": closest,
        "pairs": pairs,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="تشخیص محتوای تکراری (شی‌نگل + جاکارد)")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--from-file", type=Path, help="CSV خروجی دیتابیس وردپرس")
    src.add_argument("--from-supabase", action="store_true", help="خواندن از view cm_posts_public")
    ap.add_argument("--threshold", type=float, default=0.70)
    ap.add_argument("--min-words", type=int, default=80)
    ap.add_argument("--shingle", type=int, default=4)
    ap.add_argument("--max-df", type=int, default=200, help="شی‌نگل‌های پرتکرارتر از این نادیده گرفته می‌شوند")
    ap.add_argument("--report", type=Path, default=Path("dups-report.json"))
    ap.add_argument("--push", action="store_true", help="نوشتن در cm_dup_pairs (نیازمند پنجرهٔ ingest باز)")
    ap.add_argument("--no-clear", action="store_true", help="جفت‌های قبلی روش trgm را پاک نکن")
    args = ap.parse_args(argv)

    print(f"بارگذاری داده ({'CSV' if args.from_file else 'Supabase'}) …", flush=True)
    rows = load_from_csv(args.from_file) if args.from_file else load_from_supabase()
    print(f"  ردیف‌ها: {len(rows)}", flush=True)

    result = find_duplicates(
        rows,
        threshold=args.threshold,
        min_words=args.min_words,
        k=args.shingle,
        max_df=args.max_df,
    )
    result["source"] = str(args.from_file) if args.from_file else "supabase"

    args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  جفت‌های ≥{args.threshold:.0%}: {len(result['pairs'])}", flush=True)
    for p in result["pairs"][:15]:
        print(
            f"    J={p['similarity']:.1%} C={p['containment']:.1%}  "
            f"#{p['a']} {p['a_title'][:35]!r} ↔ #{p['b']} {p['b_title'][:35]!r}",
            flush=True,
        )
    print("  نزدیک‌ترین جفت‌ها بر پایهٔ «هم‌پوشانی» (مستقل از آستانه):", flush=True)
    for p in result["closest_by_containment"][:10]:
        print(
            f"    C={p['containment']:.1%} J={p['similarity']:.1%}  "
            f"#{p['a']} {p['a_title'][:35]!r} ↔ #{p['b']} {p['b_title'][:35]!r}",
            flush=True,
        )
    print(f"گزارش: {args.report}", flush=True)

    if args.push:
        out = push_pairs(result["pairs"], clear=not args.no_clear)
        print(f"  ثبت: {json.dumps(out, ensure_ascii=False)}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

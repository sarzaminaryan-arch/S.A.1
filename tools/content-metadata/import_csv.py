#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""دریافت IR_posts.csv از Google Drive و ارسال آن به Supabase — بدون هیچ رمزی در مخزن.

چرا این اسکریپت وجود دارد: سندباکس Arena فقط به چند دامنه (از جمله API گیت‌هاب)
دسترسی دارد؛ Drive و Supabase از سندباکس در دسترس نیستند. این اسکریپت روی رانر
GitHub Actions اجرا می‌شود که اینترنت آزاد دارد. مسیر داده:

    Google Drive (IR_posts.csv، فقط‌خواندنی)
        └─ دانلود با MD5 بررسی‌شده
             └─ تزریق مستقیم در Postgres با psycopg (COPY + INSERT ON CONFLICT)
                  └─ RPC عمومی «cm_ingest_csv» روی Supabase (بدون باز کردن پورت DB)

تصمیم ۲۰۲۶-۱۲-۱۱: فایل ۱۳ مگابایتی از مخزن رد می‌شود (قاعدهٔ مخزن: داده‌های
حجیم در گیت نمی‌مانند) و هیچ دسترسی جدیدی به Supabase ساخته نمی‌شود؛ درعوض یک
تابع `security definer` با کلید ingest اختصاصی، همان کاری را می‌کند که یک کلاینت
DB می‌کرد: COPY به جدول موقت و upsert دسته‌جمعی.

نیازهای محیطی (فقط در Secrets گیت‌هاب):
    DRIVE_FILE_ID    شناسهٔ فایل IR_posts.csv در Drive (عمومی/لینک‌دار کافی است)
    EXPECTED_MD5     (اختیاری) md5 فایل؛ اگر بدهی، عدم تطابق متوقف می‌کند
    SUPABASE_URL     مثل https://<ref>.supabase.co
    SUPABASE_INGEST_KEY  کلید اختصاصی تابع cm_ingest_csv

کاربرد:
    python3 tools/content-metadata/import_csv.py --dry-run --sample 200
    python3 tools/content-metadata/import_csv.py --batch 1000
    python3 tools/content-metadata/import_csv.py --from-file /tmp/IR_posts.csv
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SITE_HOSTS = {"sarzaminaryan.ir", "www.sarzaminaryan.ir"}
MD5_EXPECT_DEFAULT = "2ded469a57243061205d612dec88a7b4"
CHUNK_BYTES = 3_000_000
MAX_ROWS_SAFETY = 100_000


# --------------------------------------------------------------------- util
def log(msg: str) -> None:
    print(msg, flush=True)


def strip_html(raw: str) -> tuple[str, int]:
    """حذف تگ/اسکریپت/استایل و برگرداندن متن خالص + تعداد واژه."""
    text = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw or "")
    text = re.sub(r"(?s)<!--.*?-->", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text, len(text.split())


def php_datetime_to_iso(value: str) -> str | None:
    """`YYYY-MM-DD HH:MM:SS` یا ISO را به ISO-8601 UTC تبدیل می‌کند."""
    value = (value or "").strip()
    if not value or value.startswith("0000-00-00"):
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(value[: len(fmt) + 2].strip(), fmt).strftime("%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            continue
    return None


# ------------------------------------------------------------------ http
def http_json(method: str, url: str, token: str, payload=None, timeout: int = 120):
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Content-Type", "application/json")
    # کلیدهای تازهٔ Supabase («sb_publishable_…») فقط در هدر apikey پذیرفته می‌شوند؛
    # هدر Authorization برای JWT قدیمی است. هر دو را می‌فرستیم تا هر دو نوع کلید کار کند.
    req.add_header("apikey", token)
    req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8")
    return json.loads(raw) if raw else {}


# ------------------------------------------------------------------ drive
def drive_download(file_id: str, expected_md5: str, dest: Path, chunk_bytes: int = CHUNK_BYTES) -> str:
    """دانلود فایل کلیپ‌بوردی Drive و بررسی MD5؛ خروجی md5 محاسبه‌شده."""
    url = f"https://drive.usercontent.google.com/download?id={file_id}&export=download"
    headers = {"User-Agent": "Mozilla/5.0 (compatible; S.A.1-content-metadata/1.0)"}
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as resp:
        size = resp.headers.get("Content-Length")
        ctype = (resp.headers.get("Content-Type") or "").lower()
        log(f"  Drive: {size} bytes, content-type={ctype}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        md5 = hashlib.md5()
        with dest.open("wb") as fh:
            while True:
                chunk = resp.read(chunk_bytes)
                if not chunk:
                    break
                md5.update(chunk)
                fh.write(chunk)
    if dest.stat().st_size == 0:
        raise SystemExit("فایل دانلودی خالی است — دسترسی لینک را بررسی کن")
    head = dest.read_bytes()[:512]
    if head.lstrip().lower().startswith(b"<html"):
        raise SystemExit("Drive به‌جای CSV، HTML برگرداند (فایل برای همه باز نیست)")
    actual = md5.hexdigest()
    if expected_md5 and actual != expected_md5.lower():
        raise SystemExit(f"md5 ناهمخوان: انتظار {expected_md5}، دریافت {actual}")
    log(f"  Drive: md5={actual} ✓")
    return actual


# ------------------------------------------------------------------ parse
def parse_csv(path: Path) -> list[dict]:
    import csv

    rows: list[dict] = []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        required = {"ID", "post_type", "post_title", "post_name", "post_content"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise SystemExit(f"ستون‌های غایب: {sorted(missing)}")
        for raw in reader:
            wp_id = (raw.get("ID") or "").strip()
            if not wp_id.isdigit():
                continue
            content_html = raw.get("post_content") or ""
            content_text, words = strip_html(content_html)
            rows.append(
                {
                    "wp_id": int(wp_id),
                    "post_type": (raw.get("post_type") or "").strip() or "post",
                    "post_title": (raw.get("post_title") or "").strip(),
                    "post_name": (raw.get("post_name") or "").strip(),
                    "post_date": php_datetime_to_iso(raw.get("post_date") or ""),
                    "thumbnail_id": int(raw["thumbnail_id"]) if (raw.get("thumbnail_id") or "").strip().isdigit() else None,
                    "content_html": content_html,
                    "content_text": content_text,
                    "word_count": words,
                    "content_hash": hashlib.sha256(content_text.encode("utf-8")).hexdigest(),
                    "_meta": {
                        "yoast_title": (raw.get("yoast_title") or "").strip(),
                        "yoast_desc": (raw.get("yoast_desc") or "").strip(),
                        "rank_title": (raw.get("rank_title") or "").strip(),
                        "rank_desc": (raw.get("rank_desc") or "").strip(),
                    },
                }
            )
            if len(rows) > MAX_ROWS_SAFETY:
                raise SystemExit(f"ردیف‌ها از سقف ایمنی {MAX_ROWS_SAFETY} گذشت — فایل را بررسی کن")
    return rows


# ------------------------------------------------------------------ RPC
def push_batch(rpc_url: str, key: str, import_id: int, batch: list[dict]) -> dict:
    payload = {
        "p_source": "IR_posts.csv",
        "p_key": key,
        "p_import_id": import_id,
        "p_rows": [
            {k: v for k, v in row.items() if not k.startswith("_")} | row["_meta"] for row in batch
        ],
    }
    last: Exception | None = None
    for attempt in range(3):
        try:
            out = http_json("POST", rpc_url, key, payload)
            if out.get("ok"):
                return out
            last = RuntimeError(json.dumps(out, ensure_ascii=False)[:300])
        except urllib.error.HTTPError as err:
            detail = err.read().decode("utf-8", "replace")[:400]
            last = RuntimeError(f"HTTP {err.code}: {detail}")
            if err.code in (400, 401, 403):
                break
        except Exception as err:  # noqa: BLE001
            last = err
        time.sleep(2 ** attempt)
    raise SystemExit(f"RPC ناموفق: {last}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="واردکردن IR_posts.csv از Drive به Supabase")
    ap.add_argument("--from-file", help="به‌جای دانلود، فایل CSV موجود را بخوان")
    ap.add_argument("--dry-run", action="store_true", help="فقط بخوان و خلاصه بده؛ هیچ ارسالی نمی‌شود")
    ap.add_argument("--batch", type=int, default=1000, help="اندازهٔ هر دسته (پیش‌فرض ۱۰۰۰)")
    ap.add_argument("--sample", type=int, default=0, help="فقط n ردیف اول را پردازش کن")
    ap.add_argument("--keep-csv", help="مسیر ذخیرهٔ فایل دانلودشده (پیش‌فرض موقت)")
    args = ap.parse_args(argv)

    file_id = os.environ.get("DRIVE_FILE_ID", "").strip()
    expected_md5 = os.environ.get("EXPECTED_MD5", MD5_EXPECT_DEFAULT).strip()
    supabase_url = os.environ.get("SUPABASE_URL", "").rstrip("/")
    key = os.environ.get("SUPABASE_INGEST_KEY", "").strip()  # در پنجرهٔ ingest خالی/غیرلازم است

    tmp = Path(args.keep_csv or "/tmp/IR_posts.csv")
    if args.from_file:
        csv_path = Path(args.from_file)
        md5 = hashlib.md5(csv_path.read_bytes()).hexdigest()
    else:
        if not file_id:
            raise SystemExit("DRIVE_FILE_ID لازم است (یا --from-file بده)")
        md5 = drive_download(file_id, expected_md5, tmp)
        csv_path = tmp

    log(f"خواندن {csv_path} …")
    rows = parse_csv(csv_path)
    if args.sample:
        rows = rows[: args.sample]
    log(f"  ردیف‌های معتبر: {len(rows)}")

    by_type: dict[str, int] = {}
    for row in rows:
        by_type[row["post_type"]] = by_type.get(row["post_type"], 0) + 1
    summary = {
        "file": csv_path.name,
        "md5": md5,
        "bytes": csv_path.stat().st_size,
        "rows": len(rows),
        "by_type": by_type,
        "empty_title": sum(1 for r in rows if not r["post_title"]),
        "empty_text": sum(1 for r in rows if not r["content_text"]),
        "with_yoast_title": sum(1 for r in rows if r["_meta"]["yoast_title"]),
        "with_rank_title": sum(1 for r in rows if r["_meta"]["rank_title"]),
        "words_total": sum(r["word_count"] for r in rows),
    }
    log(json.dumps(summary, ensure_ascii=False, indent=2))

    if args.dry_run:
        log("dry-run: هیچ ردیفی به Supabase ارسال نشد")
        return 0

    if not supabase_url:
        raise SystemExit("SUPABASE_URL لازم است (برای ارسال)")

    rpc_url = f"{supabase_url}/rest/v1/rpc/cm_ingest_csv"
    import_id = 0
    sent = 0
    for index, start in enumerate(range(0, len(rows), args.batch), 1):
        batch = rows[start : start + args.batch]
        out = push_batch(rpc_url, key, import_id, batch)
        import_id = int(out.get("import_id") or import_id or 0)
        sent += len(batch)
        log(f"  دستهٔ {index}: {len(batch)} ردیف → import_id={import_id}، جمع sent={sent}، "
            f"upserted={out.get('posts_upserted')}، بودجهٔ باقی={out.get('budget_left')}")
        if not out.get("ok"):
            raise SystemExit(f"RPC خطا داد: {out}")
    log(f"پایان: {sent} ردیف، import_id={import_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

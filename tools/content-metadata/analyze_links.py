#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""استخراج لینک‌های داخلی از CSV و بررسی HTTP — سپس ثبت در Supabase.

چرا اینجا: سندباکس به Drive/Supabase/سایت دسترسی ندارد؛ رانر GitHub Actions
هم به Drive و Supabase وصل است و هم وب آزاد دارد. هیچ نوشتنی روی سایت انجام
نمی‌شود؛ این ابزار فقط GET می‌زند و در Supabase ثبت می‌کند.

مسیر:
    IR_posts.csv → cm_posts (قبلاً وارد شده) یا مستقیم از CSV
        └─ استخراج <a href> + یکتا‌سازی + تشخیص internal (هم‌دامنه یا نسبی)
             └─ GET همهٔ URLهای یکتا (HEAD سپس GET برای سایت‌هایی که HEAD را رد می‌کنند)
                  └─ RPC «cm_ingest_links/1» — درج cm_links و cm_link_targets

کاربرد:
    python3 tools/content-metadata/analyze_links.py --from-file /tmp/IR_posts.csv --dry-run
    python3 tools/content-metadata/analyze_links.py --from-file /tmp/IR_posts.csv --workers 6
    # یا مسیر کامل: دانلود از Drive و ثبت در Supabase

    python3 tools/content-metadata/analyze_links.py --workers 6
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from import_csv import (  # noqa: E402
    MD5_EXPECT_DEFAULT,
    drive_download,
    http_json,
    log,
    parse_csv,
)

SITE_HOSTS = {"sarzaminaryan.ir", "www.sarzaminaryan.ir"}
LINK_RE = re.compile(r"""(?is)<a\b[^>]*?href\s*=\s*("([^"]*)"|'([^']*)'|([^\s>]+))""")
SKIP_SCHEMES = ("mailto:", "tel:", "javascript:", "data:", "#")
USER_AGENT = "Mozilla/5.0 (compatible; S.A.1-link-audit/1.0; +https://sarzaminaryan.ir)"


def normalize(href: str, base: str) -> str | None:
    href = (href or "").strip()
    if not href or href.lower().startswith(SKIP_SCHEMES):
        return None
    absolute = urllib.parse.urljoin(base, href)
    parsed = urllib.parse.urlparse(absolute)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None
    # حذف fragment و یکسان‌سازی اسلش پایانی برای جلوگیری از تکرار
    path = parsed.path or "/"
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/") + "/"
    query = ("?" + parsed.query) if parsed.query else ""
    return urllib.parse.urlunparse((parsed.scheme, parsed.netloc.lower(), path, "", query.lstrip("?"), ""))


def extract_links(rows: list[dict], base: str) -> tuple[list[dict], dict[str, dict]]:
    link_rows: list[dict] = []
    targets: dict[str, dict] = {}
    per_post: dict[int, collections.Counter] = {}
    for row in rows:
        counter = per_post.setdefault(row["wp_id"], collections.Counter())
        for match in LINK_RE.finditer(row["content_html"]):
            raw = match.group(2) or match.group(3) or match.group(4) or ""
            url = normalize(raw, base)
            if not url:
                continue
            counter[url] += 1
    for wp_id, counter in per_post.items():
        for url, count in counter.items():
            host = urllib.parse.urlparse(url).netloc.lower()
            internal = host in SITE_HOSTS
            link_rows.append(
                {"from_wp_id": wp_id, "href": url, "url": url, "link_type": "internal" if internal else "external",
                 "occurrences": count}
            )
            targets.setdefault(url, {"url": url, "host": host, "link_type": "internal" if internal else "external"})
    return link_rows, targets


def check_url(url: str, timeout: int = 25) -> dict:
    """HEAD، و اگر 405/501/403 بود GET کوچک؛ خروجی وضعیت واقعی + مقصد نهایی."""
    result = {"url": url, "status_code": None, "final_url": None, "content_type": None, "error": None}
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                result.update(status_code=resp.status, final_url=resp.geturl(),
                              content_type=(resp.headers.get("Content-Type") or "").split(";")[0])
            return result
        except urllib.error.HTTPError as err:
            result.update(status_code=err.code, final_url=url,
                          content_type=(err.headers.get("Content-Type") or "").split(";")[0] if err.headers else None)
            if method == "HEAD" and err.code in (403, 405, 501, 400, 429):
                continue  # برخی سایت‌ها HEAD را رد می‌کنند
            return result
        except Exception as err:  # noqa: BLE001
            result["error"] = f"{type(err).__name__}: {str(err)[:180]}"
            if method == "HEAD":
                continue
            return result
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="استخراج و بررسی لینک‌ها + ثبت در Supabase")
    ap.add_argument("--from-file", help="CSV محلی (بدون دانلود)")
    ap.add_argument("--dry-run", action="store_true", help="بدون ارسال به Supabase")
    ap.add_argument("--check", action="store_true", help="HTTP واقعی بزن (پیش‌فرض: فقط استخراج)")
    ap.add_argument("--internal-only", action="store_true", default=True, help="فقط لینک‌های داخلی بررسی شوند")
    ap.add_argument("--all-links", dest="internal_only", action="store_false")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0, help="حداکثر چند URL بررسی شود (۰ = همه)")
    ap.add_argument("--report", default="/tmp/links-report.json")
    ap.add_argument("--keep-csv", default="/tmp/IR_posts.csv")
    args = ap.parse_args(argv)

    base = os.environ.get("SITE_URL", "https://sarzaminaryan.ir")
    supabase_url = os.environ.get("SUPABASE_URL", "").rstrip("/")
    key = os.environ.get("SUPABASE_INGEST_KEY", "").strip()

    if args.from_file:
        csv_path = Path(args.from_file)
    else:
        file_id = os.environ.get("DRIVE_FILE_ID", "").strip()
        if not file_id:
            raise SystemExit("DRIVE_FILE_ID لازم است (یا --from-file بده)")
        csv_path = Path(args.keep_csv)
        drive_download(file_id, os.environ.get("EXPECTED_MD5", MD5_EXPECT_DEFAULT), csv_path)

    rows = parse_csv(csv_path)
    log(f"ردیف‌ها: {len(rows)}")
    links, targets = extract_links(rows, base)
    internal = [t for t in targets.values() if t["link_type"] == "internal"]
    log(f"لینک‌ها: {len(links)} (یکتا {len(targets)}) — داخلی {len(internal)}")

    checks: list[dict] = []
    if args.check:
        pool_urls = [t["url"] for t in targets.values() if (t["link_type"] == "internal" or not args.internal_only)]
        if args.limit:
            pool_urls = pool_urls[: args.limit]
        log(f"بررسی HTTP روی {len(pool_urls)} آدرس با {args.workers} worker…")
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            for i, res in enumerate(ex.map(check_url, pool_urls), 1):
                checks.append(res)
                if i % 50 == 0:
                    log(f"  {i}/{len(pool_urls)}")
        bad = [c for c in checks if c["status_code"] is None or c["status_code"] >= 400]
        log(f"  خراب/خطا: {len(bad)}")

    report = {
        "rows": len(rows),
        "links": len(links),
        "unique_targets": len(targets),
        "internal_targets": len(internal),
        "checked": len(checks),
        "broken": sum(1 for c in checks if c["status_code"] is None or c["status_code"] >= 400),
        "checks": checks[:2000],
    }
    Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log(f"گزارش: {args.report}")

    if args.dry_run:
        log("dry-run: هیچ چیزی به Supabase نرفت")
        return 0
    if not supabase_url:
        raise SystemExit("SUPABASE_URL لازم است")

    payload = {"p_links": links, "p_targets": checks or [], "p_key": key}
    for start in range(0, len(payload["p_links"]), 5000):
        chunk = {"p_key": key,
                 "p_links": links[start : start + 5000],
                 "p_targets": checks if start == 0 else []}
        out = http_json("POST", f"{supabase_url}/rest/v1/rpc/cm_ingest_links", key, chunk)
        log(f"  ثبت: {json.dumps(out, ensure_ascii=False)[:200]}")
    log("پایان ثبت لینک‌ها")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

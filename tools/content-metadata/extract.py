#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""استخراج فقط‌خواندنی یک لایه از افزونهٔ sa-content-metadata.

چرا این اسکریپت لازم است: سندباکس توسعه به سایت دسترسی ندارد (TLS/شبکه بسته است)
ولی رانر GitHub Actions دارد. این اسکریپت همان جایی اجرا می‌شود که افزونهٔ
`tools/wp-agent` اجرا می‌شود و هیچ چیز جز GET نمی‌فرستد.

ورودی از محیط (هرگز در مخزن ذخیره نشود):
    SA_SITE_URL       مثل https://sarzaminaryan.ir
    SA_USER           نام کاربری وردپرس
    SA_APP_PASSWORD   Application Password همان کاربر

کاربرد:
    python3 tools/content-metadata/extract.py --status
    python3 tools/content-metadata/extract.py --layer L2 --post-type city
    python3 tools/content-metadata/extract.py --layer L0 --out-dir /tmp/cm
    python3 tools/content-metadata/extract.py --layer L2 --from-file /tmp/L2.json

خروجی:
    <out>/snapshots/<LAYER>-<YYYY-MM-DD>.csv   ← سبک، نسخه‌پذیر، بدون بدنهٔ مقاله
    <out>/runs/<LAYER>-<YYYY-MM-DD>.json       ← خلاصهٔ شمارش/بررسی‌ها/هش
    <out>/raw/<LAYER>-<YYYY-MM-DD>.json        ← فقط با --keep-raw (پیش‌فرض خاموش)

قاعده: حداکثر ۱۰۰ ردیف در هر درخواست (سقف وردپرس) و توقف روی `total_pages`.
"""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_OUT = ROOT / "tools" / "content-metadata"
API_PREFIX = "/wp-json/sa-meta/v1"
PER_PAGE = 100
USER_AGENT = "sa-content-metadata/0.1 (read-only extract)"

ID_COLUMNS = [
    "wp_id",
    "post_type",
    "slug",
    "title",
    "permalink",
    "date_modified",
    "layer",
]
TAIL_COLUMNS = ["content_hash", "h1", "h1_count", "base_hash"]


# ---------------------------------------------------------------- transport
class Http:
    """کلاینت حداقلی GET با Basic Auth و تلاش مجدد برای 429/5xx."""

    def __init__(self, base: str, user: str, password: str, retries: int = 3, sleep=time.sleep):
        self.base = base.rstrip("/")
        token = base64.b64encode(f"{user}:{password}".encode("utf-8")).decode("ascii")
        self.auth = f"Basic {token}"
        self.retries = retries
        self.sleep = sleep

    def get(self, path: str, params: dict | None = None):
        url = self.base + path
        if params:
            query = "&".join(
                f"{k}={urllib.parse.quote(str(v), safe='')}" for k, v in params.items() if v not in (None, "")
            )
            if query:
                url += ("&" if "?" in url else "?") + query
        last: Exception | None = None
        for attempt in range(self.retries):
            req = urllib.request.Request(url, headers={"Authorization": self.auth, "User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    return json.loads(resp.read().decode("utf-8")), dict(resp.headers)
            except urllib.error.HTTPError as err:
                body = err.read().decode("utf-8", "replace")[:500]
                if err.code == 429 or 500 <= err.code < 600:
                    last = RuntimeError(f"HTTP {err.code}: {body}")
                else:
                    raise SystemExit(f"خطای HTTP {err.code} در {url}: {body}") from err
            except Exception as err:  # noqa: BLE001 — شبکهٔ بسته/قطعی
                last = err
            if attempt + 1 < self.retries:
                self.sleep(2 ** attempt)
        raise SystemExit(f"درخواست ناموفق پس از {self.retries} تلاش: {url} ({last})")


# ---------------------------------------------------------------- shaping
def ordered_columns(rows: list[dict]) -> list[str]:
    """ستون‌ها: شناسه‌ها → فیلدهای لایه (به ترتیب دیده‌شدن) → هش/ها."""
    seen: list[str] = []
    for row in rows:
        for key in row:
            if key not in seen:
                seen.append(key)
    head = [c for c in ID_COLUMNS if c in seen]
    tail = [c for c in TAIL_COLUMNS if c in seen]
    middle = [c for c in seen if c not in head and c not in tail]
    return head + middle + tail


def write_csv(path: Path, rows: list[dict]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    columns = ordered_columns(rows)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({c: row.get(c, "") for c in columns})
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checks_for(layer: str, rows: list[dict]) -> dict:
    """بررسی‌های سبک همان لایه — فقط نشانه، نه داوری نهایی."""
    out: dict[str, int | list] = {}
    if layer == "L2":
        titles = [str(r.get("sa_seo_title", "")) for r in rows]
        long_rows = [r["wp_id"] for r, t in zip(rows, titles) if len(t) > 60]
        out["seo_title_gt60"] = len(long_rows)
        out["seo_title_gt60_ids"] = long_rows[:50]
        duplicates = {t for t in titles if t and titles.count(t) > 1}
        out["seo_title_duplicates"] = len(duplicates)
        out["seo_title_empty"] = sum(1 for t in titles if not t.strip())
    elif layer == "L3":
        descs = [str(r.get("sa_seo_description", "")) for r in rows]
        out["seo_desc_gt160"] = sum(1 for d in descs if len(d) > 160)
        out["seo_desc_empty"] = sum(1 for d in descs if not d.strip())
        out["seo_desc_duplicates"] = len({d for d in descs if d and descs.count(d) > 1})
    elif layer == "L4":
        out["og_title_missing"] = sum(1 for r in rows if not str(r.get("sa_og_title", "")).strip())
        out["og_desc_missing"] = sum(1 for r in rows if not str(r.get("sa_og_description", "")).strip())
        out["focus_keyword_missing"] = sum(1 for r in rows if not str(r.get("sa_focus_keyword", "")).strip())
    elif layer == "L1":
        out["h1_zero"] = sum(1 for r in rows if int(r.get("h1_count") or 0) == 0)
        out["h1_multiple"] = sum(1 for r in rows if int(r.get("h1_count") or 0) > 1)
        title_counts: dict[str, int] = {}
        for r in rows:
            title_counts[str(r.get("title", ""))] = title_counts.get(str(r.get("title", "")), 0) + 1
        out["title_duplicates"] = sum(1 for t, n in title_counts.items() if t and n > 1)
    return out


# ---------------------------------------------------------------- extraction
def fetch_layer(http: Http, layer: str, post_type: str, max_pages: int | None = None, log=print) -> list[dict]:
    rows: list[dict] = []
    page = 1
    total_pages = 1
    while page <= total_pages:
        payload, _headers = http.get(
            f"{API_PREFIX}/export",
            {"layer": layer, "post_type": post_type, "page": page, "per_page": PER_PAGE},
        )
        if not isinstance(payload, dict) or "rows" not in payload:
            raise SystemExit(f"پاسخ نامعتبر در صفحهٔ {page}: انتظار کلید rows")
        page_rows = payload.get("rows") or []
        total_pages = int(payload.get("total_pages") or 1)
        rows.extend(page_rows)
        log(f"  صفحه {page}/{total_pages}: {len(page_rows)} ردیف (جمع {len(rows)} از {payload.get('total')})")
        if not page_rows or (max_pages and page >= max_pages):
            break
        page += 1
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="استخراج فقط‌خواندنی یک لایه از sa-meta/v1")
    parser.add_argument("--layer", help="L0..L5")
    parser.add_argument("--post-type", default="", help="city / province / attraction / post / page / (خالی = همه)")
    parser.add_argument("--status", action="store_true", help="فقط GET /status و نمایش")
    parser.add_argument("--from-file", help="به‌جای شبکه، JSON ذخیره‌شدهٔ /export را دوباره پردازش کن")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT))
    parser.add_argument("--keep-raw", action="store_true", help="پاسخ خام را هم ذخیره کن (حجیم)")
    parser.add_argument("--max-pages", type=int, default=0, help="محدودکردن تعداد صفحه برای آزمون")
    parser.add_argument("--date", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    parser.add_argument("--prefix", default="", help="پیشوند نام فایل (مثل L2-city یا L2-p2)")
    args = parser.parse_args(argv)

    out_dir = Path(args.out_dir)
    site = os.environ.get("SA_SITE_URL", "").rstrip("/")
    user = os.environ.get("SA_USER", "")
    password = os.environ.get("SA_APP_PASSWORD", "")

    if args.from_file:
        payload = json.loads(Path(args.from_file).read_text(encoding="utf-8"))
        layer = str(payload.get("layer") or args.layer or "").upper()
        rows = payload.get("rows") or []
        if not layer or not rows:
            raise SystemExit("فایل ورودی باید layer و rows داشته باشد")
        source = f"file:{args.from_file}"
    elif args.status:
        if not (site and user and password):
            raise SystemExit("برای --status سه متغیر SA_SITE_URL/SA_USER/SA_APP_PASSWORD لازم است")
        payload, _h = Http(site, user, password).get(f"{API_PREFIX}/status")
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    else:
        layer = (args.layer or "").upper()
        if layer not in {"L0", "L1", "L2", "L3", "L4", "L5"}:
            raise SystemExit("--layer باید یکی از L0..L5 باشد")
        if not (site and user and password):
            raise SystemExit("سه متغیر SA_SITE_URL/SA_USER/SA_APP_PASSWORD لازم است")
        http = Http(site, user, password)
        print(f"استخراج {layer} از {site} (post_type={args.post_type or 'همه'})")
        rows = fetch_layer(http, layer, args.post_type, args.max_pages or None)
        source = site
        if args.keep_raw:
            raw = out_dir / "raw" / f"{stem}.json"
            raw.parent.mkdir(parents=True, exist_ok=True)
            raw.write_text(json.dumps({"layer": layer, "rows": rows}, ensure_ascii=False), encoding="utf-8")
            print(f"  خام: {raw}")

    if not rows:
        raise SystemExit("هیچ ردیفی برنگشت — لایه/نوع محتوا را بررسی کن")

    types: dict[str, int] = {}
    for row in rows:
        key = str(row.get("post_type", "?"))
        types[key] = types.get(key, 0) + 1

    stem = f"{layer}-{args.prefix + '-' if args.prefix else ''}{args.date}"
    csv_path = out_dir / "snapshots" / f"{stem}.csv"
    digest = write_csv(csv_path, rows)
    summary = {
        "layer": layer,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": source,
        "post_type_filter": args.post_type,
        "prefix": args.prefix,
        "total_rows": len(rows),
        "by_post_type": types,
        "csv": str(csv_path.relative_to(ROOT)) if csv_path.is_relative_to(ROOT) else str(csv_path),
        "csv_sha256": digest,
        "checks": checks_for(layer, rows),
        "next": "review CSV → import to Google Sheets workbench (120-row batches) → edit J → approve",
    }
    run_path = out_dir / "runs" / f"{stem}.json"
    run_path.parent.mkdir(parents=True, exist_ok=True)
    run_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"  CSV: {csv_path} ({len(rows)} ردیف)")
    print(f"  خلاصه: {run_path}")
    print("  بررسی‌ها: " + json.dumps(summary["checks"], ensure_ascii=False))
    print("::group::summary")
    print(json.dumps({k: summary[k] for k in ("layer", "total_rows", "by_post_type", "checks")}, ensure_ascii=False))
    print("::endgroup::")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

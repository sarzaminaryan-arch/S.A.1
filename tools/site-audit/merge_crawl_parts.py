#!/usr/bin/env python3
"""ادغام خروجی سگمنت‌های خزش HTML (G-01) به یک live_inventory کامل.

هر اجرای سگمنتی گردش‌کار، یک فایل `live_inventory.<part>.csv` (+ متای کناری)
روی شاخه کامیت می‌کند. این ابزار همهٔ پارت‌ها را می‌خواند، بر اساس URL
بدون تکرار ادغام می‌کند (تازه‌ترین `collected_at` برنده است)، و سه خروجی
استاندارد خزنده را می‌سازد:
  - live_inventory.csv   (ترتیب: جهان seed+sitemap، بعد بقیهٔ URLها مرتب)
  - site_tree.json       (گره‌ها از ستون‌های parent_url/depth/page_type)
  - crawl_meta.json      (خلاصهٔ ادغام: پارت‌ها، شمارش وضعیت‌ها، کامل بودن)

کامل بودن: اگر `--sitemaps` داده شود، اندازهٔ جهان = یکتای seed+URLهای نقشهٔ
سایت محاسبه می‌شود و `complete` یعنی همهٔ URLهای جهان در خروجی نهایی باشند.
فقط کتابخانهٔ استاندارد.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def read_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def universe_from_sitemaps(sitemaps: Path, base: str) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for u in [f"{base}/"] + [r["url"] for r in read_rows(sitemaps)]:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Merge segmented crawl part CSVs into full live outputs")
    ap.add_argument("--part", action="append", required=True, help="live_inventory.<part>.csv (تکرارپذیر)")
    ap.add_argument("--sitemaps", default="", help="live_sitemaps.csv برای ترتیب و بررسی کامل بودن (اختیاری)")
    ap.add_argument("--out-dir", default="data/site-audit/live")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    merged: dict[str, dict] = {}
    fieldnames: list[str] = []
    part_stats = []
    for part_path_str in args.part:
        p = Path(part_path_str)
        rows = read_rows(p)
        part_stats.append({"file": p.name, "rows": len(rows)})
        for r in rows:
            url = r.get("url", "")
            if not url:
                continue
            for k in r:
                if k not in fieldnames:
                    fieldnames.append(k)
            prev = merged.get(url)
            # تازه‌ترین collected_at برنده است؛ تساوی را فایل دیرترِ خط فرمان می‌برد.
            if prev is None or (r.get("collected_at", "") >= prev.get("collected_at", "")):
                merged[url] = r

    base = ""
    if args.sitemaps:
        universe = universe_from_sitemaps(Path(args.sitemaps), "https://sarzaminaryan.ir")
        if universe:
            from urllib.parse import urlsplit
            base = f"{urlsplit(universe[0]).scheme}://{urlsplit(universe[0]).netloc}"
        ordered = [u for u in universe if u in merged]
        ordered += sorted(u for u in merged if u not in set(universe))
        complete = len(ordered) == len(universe)
        universe_size = len(universe)
    else:
        ordered = sorted(merged)
        complete = False
        universe_size = 0

    rows = [merged[u] for u in ordered]
    inv_path = out_dir / "live_inventory.csv"
    with inv_path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, restval="")
        w.writeheader()
        w.writerows(rows)
    print(f"merged inventory: {len(rows)} rows -> {inv_path} (complete={complete})")

    children: dict[str, list[str]] = {}
    for r in rows:
        parent = r.get("parent_url") or ""
        if parent:
            children.setdefault(parent, []).append(r["url"])
    nodes = {}
    for r in rows:
        try:
            st = int(r.get("http_status") or 0)
        except ValueError:
            st = r.get("http_status", "")
        try:
            depth = int(r.get("depth") or 0)
        except ValueError:
            depth = 0
        nodes[r["url"]] = {
            "type": r.get("page_type", ""),
            "status": st,
            "depth": depth,
            "children": children.get(r["url"], []),
            "parent": (r.get("parent_url") or None),
            "source": r.get("discovered_via", ""),
        }
    seed = f"{base}/" if base else (ordered[0] if ordered else "")
    tree = {"generated_at": now, "base": base, "data_epoch": "live",
            "source_system": "merged crawl parts (merge_crawl_parts.py)",
            "roots": [seed] if seed else [], "nodes": nodes}
    (out_dir / "site_tree.json").write_text(json.dumps(tree, ensure_ascii=False, indent=1), encoding="utf-8")

    status_counts = Counter(r.get("http_status", "") for r in rows)
    error_rows = [r["url"] for r in rows if str(r.get("http_status")) == "0"]
    meta = {
        "generated_at": now,
        "base": base,
        "source_system": "merged crawl parts (merge_crawl_parts.py)",
        "data_epoch": "live",
        "complete": complete,
        "universe_size": universe_size,
        "pages_fetched": len(rows),
        "sitemap_urls": max(0, universe_size - 1) if universe_size else 0,
        "merged_from": part_stats,
        "status_counts": dict(sorted(status_counts.items())),
        "error_count": len(error_rows),
        "errors": error_rows[:200],
        "no_follow": True,
        "segmented": True,
    }
    (out_dir / "crawl_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"meta: {out_dir / 'crawl_meta.json'} status_counts={dict(status_counts)}")
    if not complete and args.sitemaps:
        print("WARNING: merged rows != sitemap universe (incomplete); meta.complete=false", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

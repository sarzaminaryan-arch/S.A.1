#!/usr/bin/env python3
"""Ingest a G-01 crawl artifact into data/site-audit/live (Phase 1-B).

Copies the crawl_site.py outputs from a downloaded GitHub Action artifact
into the live epoch (never overwriting legacy), sanity-counts them, and
updates the SRC-LIVE-CRAWL row of live_source_inventory.csv. Collect-only:
no values are edited, no rows are dropped; mismatches are printed, not fixed.

Usage
  gh run download <RUN_ID> -n site-audit-crawl-<RUN_ID> -D /tmp/crawl-artifact
  python3 tools/site-audit/ingest_live_crawl.py \\
      --artifact-dir /tmp/crawl-artifact --run-id <RUN_ID>
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
from pathlib import Path

EXPECTED = ["live_inventory.csv", "live_sitemaps.csv", "site_tree.json", "live_robots.txt", "crawl_meta.json"]


def read_rows(path: Path) -> tuple[list[str], list[dict]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        r = csv.DictReader(fh)
        return list(r.fieldnames or []), list(r)


def main() -> int:
    ap = argparse.ArgumentParser(description="Ingest G-01 crawl artifact into live epoch")
    ap.add_argument("--artifact-dir", required=True)
    ap.add_argument("--live-dir", default="data/site-audit/live")
    ap.add_argument("--run-id", default="")
    ap.add_argument("--repo", default="sarzaminaryan-arch/S.A.1")
    args = ap.parse_args()

    src = Path(args.artifact_dir)
    dst = Path(args.live_dir)
    missing = [n for n in EXPECTED if not (src / n).exists()]
    if missing:
        print(f"MISSING artifact files: {missing}")
        return 2

    meta = json.loads((src / "crawl_meta.json").read_text(encoding="utf-8"))
    inv_fields, inv_rows = read_rows(src / "live_inventory.csv")
    _sm_fields, sm_rows = read_rows(src / "live_sitemaps.csv")
    template_fields: list[str] = []
    tpl = dst / "live_inventory_TEMPLATE.csv"
    if tpl.exists():
        template_fields, _ = read_rows(tpl)
    absent_cols = [c for c in template_fields if c not in inv_fields]

    dst.mkdir(parents=True, exist_ok=True)
    for name in EXPECTED:
        shutil.copyfile(src / name, dst / name)
        print(f"copied {name} -> {dst / name}")

    inv_path = dst / "live_source_inventory.csv"
    fields, rows = read_rows(inv_path)
    run_url = f"https://github.com/{args.repo}/actions/runs/{args.run_id}" if args.run_id else ""
    updated = False
    for r in rows:
        if r.get("source_id") == "SRC-LIVE-CRAWL":
            r["name"] = "خزش کامل HTML سایت — GitHub Action (site-audit-crawl.yml)"
            r["location"] = f"{meta.get('base', '')} · artifact run {args.run_id}".strip()
            r["what_it_covers"] = "HTML هر صفحه: عنوان/متا/تیترها/canonical/schema/لینک‌ها/تصاویر (crawl_site.py)"
            r["approx_records"] = f"{len(inv_rows)} صفحه خزیده‌شده، {len(sm_rows)} URL نقشهٔ سایت"
            r["data_date"] = meta.get("generated_at", "")[:10]
            r["access"] = "available (GitHub Action artifact)"
            r["coverage"] = (
                "full (بدون سقف)" if meta.get("max_pages") == 0
                else f"partial (سقف max_pages={meta.get('max_pages')})"
            )
            r["validity"] = "live_crawl_snapshot"
            r["data_epoch"] = "live"
            r["collected_at"] = meta.get("generated_at", "")
            r["notes"] = (
                f"اجرا: {run_url} · صفحات خوانده‌شده meta={meta.get('pages_fetched')} · "
                f"خطا={meta.get('error_count')} · بازتولید: workflow_dispatch در site-audit-crawl.yml"
            )
            updated = True
    if not updated:
        print("WARNING: SRC-LIVE-CRAWL row not found; inventory not updated")
    else:
        with inv_path.open("w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields, restval="")
            w.writeheader()
            w.writerows(rows)
        print(f"updated SRC-LIVE-CRAWL in {inv_path}")

    print(json.dumps({
        "inventory_rows": len(inv_rows),
        "sitemap_rows": len(sm_rows),
        "inventory_columns_absent_vs_template": absent_cols,
        "meta": meta,
    }, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

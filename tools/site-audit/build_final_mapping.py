#!/usr/bin/env python3
"""Final legacy <-> live mapping (Phase 1-D) + no-judgement crawl stats (1-E).

Collect/classify only: no scoring, no SEO judgement, nothing is deleted or
rewritten on either side. Legacy fields are copied verbatim; live fields come
from the G-01 crawl inventory (data/site-audit/live/live_inventory.csv).

Match order per legacy record (first hit wins, all recorded in `notes`):
  1. exact normalised URL in inventory           -> canonical / slug+post_type
  2. legacy URL is an inventory row's final_url  -> redirect_chain
  3. inventory row whose canonical == legacy URL -> canonical
  4. unique slug + compatible post_type          -> slug+post_type (medium)
  5. slug found but ambiguous                    -> low
  6. no live row                                 -> missing_live / none

Outputs
  mapping/mapping_legacy_to_live.csv   (DATA-DICTIONARY section 6 columns)
  live/live_crawl_stats.csv            metric,value rows (counts only)

Usage
  python3 tools/site-audit/build_final_mapping.py
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import urllib.parse
from collections import Counter, defaultdict
from pathlib import Path

LEGACY_POSTTYPE_TO_PAGETYPE = {
    "city": {"city"},
    "province": {"province"},
    "attraction": {"attraction"},
    "post": {"post", "page", "guide", "home", "archive"},
    "page": {"page", "guide", "home", "archive"},
}


def norm_key(url: str) -> str:
    """Normalised match key: host + path without trailing slash (+ query)."""
    if not url:
        return ""
    parts = urllib.parse.urlsplit(url.strip())
    path = re.sub(r"/{2,}", "/", parts.path or "/")
    if len(path) > 1:
        path = path.rstrip("/")
    return f"{parts.netloc.lower()}{path}?{parts.query}" if parts.query else f"{parts.netloc.lower()}{path}"


def slug_of(url: str) -> str:
    path = urllib.parse.urlsplit(url or "").path.rstrip("/")
    return path.rsplit("/", 1)[-1]


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, restval="", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def build_mapping(legacy: list[dict], inventory: list[dict], gsc_by_legacy: dict[str, dict]) -> list[dict]:
    by_url: dict[str, list[dict]] = defaultdict(list)
    by_final: dict[str, list[dict]] = defaultdict(list)
    by_canonical: dict[str, list[dict]] = defaultdict(list)
    by_slug: dict[str, list[dict]] = defaultdict(list)
    for r in inventory:
        if r.get("url"):
            by_url[norm_key(r["url"])].append(r)
        if r.get("final_url") and r.get("final_url") != r.get("url"):
            by_final[norm_key(r["final_url"])].append(r)
        if r.get("canonical"):
            by_canonical[norm_key(r["canonical"])].append(r)
        s = slug_of(r.get("final_url") or r.get("url") or "")
        if s:
            by_slug[s].append(r)

    out: list[dict] = []
    for leg in legacy:
        legacy_url = leg.get("url", "")
        key = norm_key(legacy_url)
        slug = slug_of(legacy_url)
        post_type = leg.get("post_type", "")
        row: dict | None = None
        match_type, match_key = "", key
        confidence, flag = "none", "missing_live"
        notes: list[str] = []

        exact = by_url.get(key, [])
        if exact:
            row = exact[0]
            match_key = key
            if len(exact) > 1:
                flag, confidence = "duplicate_live", "medium"
                notes.append(f"{len(exact)} inventory rows share this URL; first used")
            elif row.get("redirected") == "yes":
                match_type, flag, confidence = "redirect_chain", "url_changed", "high"
                notes.append(f"row redirects to {row.get('final_url')}")
            elif row.get("canonical") and norm_key(row["canonical"]) == key:
                match_type, flag, confidence = "canonical", "no", "high"
            else:
                match_type, flag, confidence = "slug+post_type", "no", "high"
        elif key in by_final:
            row = by_final[key][0]
            match_type, match_key = "redirect_chain", norm_key(row.get("final_url", ""))
            flag, confidence = "url_changed", "medium"
            notes.append(f"legacy URL only appears as final_url of {row.get('url')}")
        elif key in by_canonical:
            row = by_canonical[key][0]
            match_type, match_key = "canonical", key
            flag, confidence = "url_changed", "medium"
            notes.append(f"matched via canonical of {row.get('url')}")
        else:
            cands = by_slug.get(slug, [])
            compat = [c for c in cands if c.get("page_type") in LEGACY_POSTTYPE_TO_PAGETYPE.get(post_type, set())]
            if len(compat) == 1:
                row = compat[0]
                match_type, match_key = "slug+post_type", slug
                flag, confidence = "url_changed", "medium"
                notes.append(f"unique slug match (live url {row.get('url')})")
            elif len(cands) > 1:
                flag, confidence = "duplicate_live", "low"
                notes.append(f"slug {slug} ambiguous: {len(cands)} inventory rows")
            elif cands:
                flag, confidence = "url_changed", "low"
                notes.append(f"slug match only with incompatible page_type(s): {sorted({c.get('page_type','') for c in cands})}")

        if row is not None and match_type == "redirect_chain" and flag == "no":
            flag = "url_changed"

        gsc = gsc_by_legacy.get(leg.get("record_key", ""), {})
        if gsc.get("gsc_page_in_top1000") == "yes":
            notes.append("also present in GSC top-1000 pages export")

        out.append({
            "mapping_id": f"M-{leg.get('record_key', '')}",
            "match_key": match_key,
            "match_type": match_type,
            "legacy_record_key": leg.get("record_key", ""),
            "legacy_wp_id": leg.get("wp_id", ""),
            "legacy_url": legacy_url,
            "legacy_source_system": leg.get("source_system", ""),
            "legacy_data_date": leg.get("data_date", ""),
            "live_url": (row or {}).get("url", ""),
            "live_http_status": (row or {}).get("http_status", ""),
            "live_source_system": (row or {}).get("source_system", ""),
            "live_collected_at": (row or {}).get("collected_at", ""),
            "match_confidence": confidence,
            "conflict_flag": flag,
            "notes": "; ".join(notes),
        })
    return out


def build_stats(inventory: list[dict], sitemaps: list[dict], mapping: list[dict], crawl_meta: dict) -> list[dict]:
    stats: dict[str, object] = {}
    stats["inventory_rows"] = len(inventory)
    for status, n in sorted(Counter(r.get("http_status", "") for r in inventory).items()):
        stats[f"inventory_http_{status or 'blank'}"] = n
    for ptype, n in sorted(Counter(r.get("page_type", "") for r in inventory).items()):
        stats[f"inventory_type_{ptype or 'blank'}"] = n
    stats["inventory_redirected_yes"] = sum(1 for r in inventory if r.get("redirected") == "yes")
    stats["inventory_canonical_self_yes"] = sum(1 for r in inventory if r.get("canonical_self") == "yes")
    stats["inventory_rows_missing_title"] = sum(1 for r in inventory if not (r.get("title") or "").strip())

    sm_keys = {norm_key(r.get("url", "")) for r in sitemaps if r.get("url")}
    inv_keys = {norm_key(r.get("url", "")) for r in inventory if r.get("url")}
    stats["sitemap_rows"] = len(sitemaps)
    stats["inventory_urls_in_sitemap"] = len(inv_keys & sm_keys)
    stats["sitemap_urls_not_in_inventory"] = len(sm_keys - inv_keys)
    stats["inventory_urls_not_in_sitemap"] = len(inv_keys - sm_keys)

    stats["mapping_total"] = len(mapping)
    for conf, n in sorted(Counter(r.get("match_confidence", "") for r in mapping).items()):
        stats[f"mapping_confidence_{conf}"] = n
    for flag, n in sorted(Counter(r.get("conflict_flag", "") for r in mapping).items()):
        stats[f"mapping_flag_{flag}"] = n
    for mtype, n in sorted(Counter(r.get("match_type", "") for r in mapping).items()):
        stats[f"mapping_type_{mtype or 'blank'}"] = n

    if crawl_meta:
        stats["crawl_pages_fetched"] = crawl_meta.get("pages_fetched", "")
        stats["crawl_sitemap_urls_reported"] = crawl_meta.get("sitemap_urls", "")
        stats["crawl_error_count"] = crawl_meta.get("error_count", "")
        stats["crawl_robots_status"] = crawl_meta.get("robots_status", "")

    return [{"metric": k, "value": v} for k, v in stats.items()]


def main() -> int:
    ap = argparse.ArgumentParser(description="Phase 1-D final mapping + 1-E stats (collect only)")
    ap.add_argument("--legacy", default="data/site-audit/legacy/legacy_live_registry_snapshot_2026-11-11.csv")
    ap.add_argument("--inventory", default="data/site-audit/live/live_inventory.csv")
    ap.add_argument("--sitemaps", default="data/site-audit/live/live_sitemaps.csv")
    ap.add_argument("--gsc-mapping", default="data/site-audit/mapping/mapping_legacy_gsc_pages.csv")
    ap.add_argument("--crawl-meta", default="data/site-audit/live/crawl_meta.json")
    ap.add_argument("--out-map", default="data/site-audit/mapping/mapping_legacy_to_live.csv")
    ap.add_argument("--out-stats", default="data/site-audit/live/live_crawl_stats.csv")
    args = ap.parse_args()

    legacy = read_csv(Path(args.legacy))
    inventory = read_csv(Path(args.inventory))
    sitemaps = read_csv(Path(args.sitemaps))
    gsc_by_legacy = {r.get("legacy_record_key", ""): r for r in read_csv(Path(args.gsc_mapping))}
    crawl_meta: dict = {}
    meta_path = Path(args.crawl_meta)
    if meta_path.exists():
        crawl_meta = json.loads(meta_path.read_text(encoding="utf-8"))

    mapping = build_mapping(legacy, inventory, gsc_by_legacy)
    map_fields = [
        "mapping_id", "match_key", "match_type", "legacy_record_key", "legacy_wp_id",
        "legacy_url", "legacy_source_system", "legacy_data_date", "live_url",
        "live_http_status", "live_source_system", "live_collected_at",
        "match_confidence", "conflict_flag", "notes",
    ]
    write_csv(Path(args.out_map), map_fields, mapping)

    stats = build_stats(inventory, sitemaps, mapping, crawl_meta)
    write_csv(Path(args.out_stats), ["metric", "value"], stats)

    print(f"legacy={len(legacy)} inventory={len(inventory)} sitemaps={len(sitemaps)} mapping={len(mapping)}")
    for s in stats:
        print(f"{s['metric']}={s['value']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

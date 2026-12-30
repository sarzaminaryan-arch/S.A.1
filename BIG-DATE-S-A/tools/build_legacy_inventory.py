#!/usr/bin/env python3
"""Build the LEGACY (historical) inventory files for the site-analysis project.

Phase-1 rule: this script only *collects and classifies*. It makes no
judgement, no scoring, no SEO analysis. Every output row carries
`data_epoch=legacy`, `source_system`, `collected_at` and `data_date`.

Sources (all inside this repository, i.e. source_system="GitHub-Repo"):
  docs/live-site/registry/live-articles.json      WordPress DB snapshot 2026-11-11 (622 records)
  docs/live-site/registry/page-paths.txt          page post_type paths, same dump
  tools/content-metadata/runs/links-report.json   HTTP link checks run 2026-12-11
  tools/content-metadata/runs/db-truth.json       Supabase-verified KPIs 2026-12-11
  tools/content-metadata/runs/seo-audit.json      audit KPIs 2026-12-11

Outputs (never merged with live data):
  data/site-audit/legacy/legacy_live_registry_snapshot_2026-11-11.csv
  data/site-audit/legacy/legacy_link_checks_2026-12-11.csv
  data/site-audit/legacy/legacy_page_paths_2026-11-11.csv
  data/site-audit/legacy/legacy_kpis_2026-12-11.csv

No PII: the WordPress `author` field is dropped on purpose.
"""
from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "site-audit" / "legacy"
COLLECTED_AT = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

REGISTRY = ROOT / "docs/live-site/registry/live-articles.json"
PAGE_PATHS = ROOT / "docs/live-site/registry/page-paths.txt"
LINKS = ROOT / "tools/content-metadata/runs/links-report.json"
DB_TRUTH = ROOT / "tools/content-metadata/runs/db-truth.json"
SEO_AUDIT = ROOT / "tools/content-metadata/runs/seo-audit.json"


def heading_counts(headings: list[dict]) -> dict[int, int]:
    out = {i: 0 for i in range(1, 7)}
    for h in headings or []:
        lvl = h.get("level")
        if isinstance(lvl, int) and 1 <= lvl <= 6:
            out[lvl] += 1
    return out


def registry_rows():
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    data_date = data.get("snapshot_date") or "unknown"
    for rec in data["records"]:
        seo = rec.get("seo") or {}
        hc = heading_counts(rec.get("headings") or [])
        yield {
            "record_key": rec.get("key"),
            "wp_id": rec.get("wp_id"),
            "url": rec.get("permalink"),
            "post_type": rec.get("post_type"),
            "slug": rec.get("slug"),
            "title": rec.get("title"),
            "wp_status": rec.get("status"),
            "date_published": rec.get("date_published") or "unknown",
            "date_modified": rec.get("date_modified") or "unknown",
            "word_count": rec.get("word_count"),
            "h1_count": hc[1],
            "h2_count": hc[2],
            "h3_count": hc[3],
            "h4_count": hc[4],
            "h5_count": hc[5],
            "h6_count": hc[6],
            "heading_total": sum(hc.values()),
            "has_featured_image": "yes" if rec.get("featured_file") else "no",
            "content_image_count": len(rec.get("content_image_files") or []),
            "meta_count": rec.get("meta_count"),
            "seo_title_present": "yes" if seo.get("sa_og_title") else "no",
            "seo_title_len": len(seo.get("sa_og_title") or ""),
            "seo_desc_present": "yes" if seo.get("sa_og_description") else "no",
            "seo_desc_len": len(seo.get("sa_og_description") or ""),
            "focus_keyword": seo.get("sa_focus_keyword") or "",
            "faq_count": rec.get("faq_count"),
            "internal_link_count": len(rec.get("internal_links") or []),
            "external_link_count": rec.get("external_link_count"),
            "province_terms": "|".join((rec.get("terms") or {}).get("province_tax") or []),
            "flags": "|".join(rec.get("flags") or []),
            "repo_match": (rec.get("repo") or {}).get("status") or "",
            "data_epoch": "legacy",
            "source_system": "GitHub-Repo:docs/live-site/registry/live-articles.json",
            "source_detail": "WordPress DB snapshot (post WP IDs / permalinks / meta counts)",
            "collected_at": COLLECTED_AT,
            "data_date": data_date,
            "validity": "as_of_snapshot_unknown_live",
            "notes": "HTTP status not measured in this source; see legacy_link_checks_2026-12-11.csv",
        }


def link_rows():
    data = json.loads(LINKS.read_text(encoding="utf-8"))
    for chk in data.get("checks", []):
        status = chk.get("status_code")
        yield {
            "url": chk.get("url"),
            "http_status": status if status is not None else "no_response",
            "final_url": chk.get("final_url") or "",
            "redirected": "yes" if chk.get("final_url") and chk.get("final_url") != chk.get("url") else "no",
            "content_type": chk.get("content_type") or "",
            "tls_error": chk.get("error") or "",
            "data_epoch": "legacy",
            "source_system": "GitHub-Repo:tools/content-metadata/runs/links-report.json",
            "source_detail": "HTTP HEAD/GET link check batch (925 targets, 4330 links)",
            "collected_at": COLLECTED_AT,
            "data_date": "2026-12-11",
            "validity": "dated_http_check_not_current",
            "notes": "Not a crawl: only link targets that appeared in the DB dump were checked.",
        }


def page_path_rows():
    for line in PAGE_PATHS.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        yield {
            "url": line,
            "post_type": "page",
            "data_epoch": "legacy",
            "source_system": "GitHub-Repo:docs/live-site/registry/page-paths.txt",
            "source_detail": "page post_type paths from cm_posts dump",
            "collected_at": COLLECTED_AT,
            "data_date": "2026-12-11",
            "validity": "as_of_snapshot_unknown_live",
            "notes": "Static pages are NOT part of the 622-record article registry.",
        }


def kpi_rows():
    dbt = json.loads(DB_TRUTH.read_text(encoding="utf-8"))
    aud = json.loads(SEO_AUDIT.read_text(encoding="utf-8"))
    for scope, vals in (dbt.get("kpis") or {}).items():
        if isinstance(vals, dict):
            for k, v in vals.items():
                yield {
                    "metric_group": scope, "metric": k, "value": v,
                    "data_epoch": "legacy",
                    "source_system": "GitHub-Repo:tools/content-metadata/runs/db-truth.json",
                    "source_detail": dbt.get("source", ""),
                    "collected_at": COLLECTED_AT,
                    "data_date": dbt.get("snapshot", "unknown"),
                    "validity": "supabase_verified_snapshot",
                    "notes": "",
                }
        else:
            yield {
                "metric_group": "global", "metric": scope, "value": vals,
                "data_epoch": "legacy",
                "source_system": "GitHub-Repo:tools/content-metadata/runs/db-truth.json",
                "source_detail": dbt.get("source", ""),
                "collected_at": COLLECTED_AT,
                "data_date": dbt.get("snapshot", "unknown"),
                "validity": "supabase_verified_snapshot",
                "notes": "",
            }
    for k, v in (aud.get("kpis") or {}).items():
        if isinstance(v, (int, float, str)):
            yield {
                "metric_group": "seo_audit", "metric": k, "value": v,
                "data_epoch": "legacy",
                "source_system": "GitHub-Repo:tools/content-metadata/runs/seo-audit.json",
                "source_detail": "audit KPIs (registry + db-truth)",
                "collected_at": COLLECTED_AT,
                "data_date": aud.get("snapshot_date", "unknown"),
                "validity": "mixed_registry_and_db_verified",
                "notes": "",
            }


def write(name: str, rows) -> int:
    rows = list(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    if not rows:
        return 0
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows -> {path.relative_to(ROOT)}")
    return len(rows)


if __name__ == "__main__":
    write("legacy_live_registry_snapshot_2026-11-11.csv", registry_rows())
    write("legacy_link_checks_2026-12-11.csv", link_rows())
    write("legacy_page_paths_2026-11-11.csv", page_path_rows())
    write("legacy_kpis_2026-12-11.csv", kpi_rows())
    print("collected_at =", COLLECTED_AT)

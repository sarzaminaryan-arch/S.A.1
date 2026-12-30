#!/usr/bin/env python3
"""Normalise the Google Search Console export bundle (Drive folder) into Phase-1 tables.

Input : a folder holding the raw GSC export files exactly as downloaded from Drive
        (default `data/site-audit/live/_raw_gsc`).
Output: `data/site-audit/live/gsc_*.csv` (+ `live_gsc_source_files.csv` inventory).

Rules
  * collection only — no scoring, no diagnosis, no recommendations
  * every output row carries: data_epoch, source_system, source_file, collected_at, data_date, validity
  * identical files (same sha256) are recorded once and listed as duplicates, never merged or dropped
  * original column names are preserved (snake_cased) so nothing is reinterpreted
"""
from __future__ import annotations

import csv
import hashlib
import io
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path

RAW = Path("data/site-audit/live/_raw_gsc")
OUT = Path("data/site-audit/live")
COLLECTED = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
SOURCE_SYSTEM = "GSC export (Google Drive folder 'اسکرین صفحات سایت برای انالیز')"


def snake(name: str) -> str:
    s = name.strip().lower()
    s = re.sub(r"[^0-9a-z\u0600-\u06FF]+", "_", s)
    return re.sub(r"_+", "_", s).strip("_") or "col"


def read_csv_bytes(data: bytes) -> tuple[list[str], list[dict]]:
    text = data.decode("utf-8-sig", errors="replace")
    rdr = csv.reader(io.StringIO(text))
    rows = list(rdr)
    if not rows:
        return [], []
    header = [snake(h) for h in rows[0]]
    out = []
    for r in rows[1:]:
        if not any(c.strip() for c in r):
            continue
        out.append({header[i]: (r[i] if i < len(r) else "") for i in range(len(header))})
    return header, out


def target_name(prefix: str, member: str, rows: list[dict], filters: dict) -> str:
    m = re.sub(r"_csv$", "", snake(member))
    window = filters.get("date", "").replace(" ", "_").replace("'", "") or "unknown_window"
    sm = filters.get("sitemap", "")
    if sm and sm != "All known pages":
        sitemap_slug = "_" + snake(sm.replace("https://sarzaminaryan.ir/", ""))
    elif sm == "":
        sitemap_slug = "_sitemap_filter_blank"
    else:
        sitemap_slug = "_all_known_pages"
    if "Generative-AI-Features" in prefix:
        return f"gsc_generative_ai_{window}_{m}.csv"
    if prefix.startswith("Performance-on-Search"):
        return f"gsc_performance_{window}_{m}.csv"
    if "Coverage-Drilldown" in prefix:
        issue = (filters.get("issue") or "unknown_issue")
        return f"gsc_indexing_drilldown_{snake(issue)}{sitemap_slug}_{m}.csv"
    if "Coverage-Valid" in prefix:
        return f"gsc_indexing_valid{sitemap_slug}_{m}.csv"
    if prefix.startswith("Coverage"):
        return f"gsc_indexing{sitemap_slug}_{m}.csv"
    if prefix.startswith("Crawl-stats-By-purpose"):
        return f"gsc_crawl_discovery_{m}.csv"
    if prefix.startswith("Crawl-stats-Host-status"):
        return f"gsc_crawl_host_status_{m}.csv"
    if prefix.startswith("Crawl-stats"):
        return f"gsc_crawl_{m}.csv"
    if prefix.startswith("Breadcrumbs"):
        return f"gsc_breadcrumbs_{m}.csv"
    return f"gsc_other_{snake(prefix)}_{m}.csv"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    inventory: list[dict] = []
    written: dict[str, list[dict]] = {}
    headers: dict[str, list[str]] = {}
    seen_hash: dict[str, str] = {}
    member_seen: set[tuple[str, str]] = set()
    payload_hashes: dict[str, set[str]] = {}

    files = sorted(RAW.glob("*"))
    for path in files:
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        entry = {
            "file_name": path.name,
            "size_bytes": path.stat().st_size,
            "sha256": sha,
            "kind": "zip" if path.suffix == ".zip" else "csv",
            "members": "",
            "outputs": "",
            "duplicate_of": seen_hash.get(sha, ""),
            "data_epoch": "live",
            "source_system": SOURCE_SYSTEM,
            "collected_at": COLLECTED,
            "notes": "",
        }
        seen_hash.setdefault(sha, path.name)

        if path.suffix == ".zip":
            try:
                zf = zipfile.ZipFile(path)
            except Exception as exc:  # noqa: BLE001
                entry["notes"] = f"unreadable_zip:{type(exc).__name__}"
                inventory.append(entry)
                continue
            members = zf.namelist()
            entry["members"] = "|".join(members)
            prefix = path.stem.replace("https___sarzaminaryan.ir_-", "")
            prefix = re.sub(r"\(\d+\)$", "", prefix)
            prefix = re.sub(r"-2026-12-30$", "", prefix)
            contents = {m: zf.read(m) for m in members}
            filters: dict[str, str] = {}
            for m in ("Filters.csv", "Metadata.csv"):
                if m in contents:
                    _h, rows = read_csv_bytes(contents[m])
                    for r in rows:
                        k = list(r.values())[0].lower() if r else ""
                        v = list(r.values())[1] if len(r) > 1 else ""
                        if k in ("date", "issue", "search_type", "sitemap", "type"):
                            filters[k] = v
            outs = []
            for m, data in contents.items():
                h, rows = read_csv_bytes(data)
                if not rows:
                    continue
                out_name = target_name(prefix, m, rows, filters)
                member_hash = hashlib.sha256(data).hexdigest()
                if (out_name, member_hash) in member_seen:
                    entry["notes"] = (entry["notes"] + f"dup_member:{m};").strip(";")
                    continue
                member_seen.add((out_name, member_hash))
                if out_name in written and member_hash not in payload_hashes.get(out_name, set()):
                    out_name = out_name[:-4] + f"_{member_hash[:6]}.csv"
                payload_hashes.setdefault(out_name, set()).add(member_hash)
                if out_name not in written:
                    written[out_name] = []
                    headers[out_name] = h
                data_date = filters.get("date", "unknown")
                if m.lower().startswith("chart"):
                    dates = sorted(r.get(h[0], "") for r in rows if r.get(h[0], ""))
                    if dates and re.match(r"\d{4}-\d{2}-\d{2}", dates[-1]):
                        data_date = dates[-1]
                for r in rows:
                    r.update({
                        "data_epoch": "live",
                        "source_system": SOURCE_SYSTEM,
                        "source_file": path.name,
                        "source_member": m,
                        "collected_at": COLLECTED,
                        "data_date": data_date,
                        "validity": "gsc_export_filter_" + snake(filters.get("date", "unknown")),
                        "notes": "",
                    })
                written[out_name].extend(rows)
                outs.append(out_name)
            entry["outputs"] = "|".join(sorted(set(outs)))
        else:
            h, rows = read_csv_bytes(path.read_bytes())
            name = "live_gsc_" + snake(path.stem.replace("https___sarzaminaryan.ir_-", "")) + ".csv"
            for r in rows:
                r.update({
                    "data_epoch": "live",
                    "source_system": SOURCE_SYSTEM,
                    "source_file": path.name,
                    "source_member": "",
                    "collected_at": COLLECTED,
                    "data_date": "2026-12-30",
                    "validity": "gsc_export_header_only" if not rows else "gsc_export",
                    "notes": "",
                })
            if not rows:
                entry["notes"] = "no data rows (header only)"
            written[name] = written.get(name, []) + rows
            headers.setdefault(name, h)
            entry["outputs"] = name
        inventory.append(entry)

    # write outputs ---------------------------------------------------------
    prov = ["data_epoch", "source_system", "source_file", "source_member", "collected_at", "data_date", "validity", "notes"]
    summary = []
    for name, rows in sorted(written.items()):
        cols = list(dict.fromkeys(headers.get(name, []) + prov))
        with (OUT / name).open("w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, restval="")
            w.writeheader()
            w.writerows(rows)
        summary.append({"output_file": name, "rows": len(rows)})

    with (OUT / "live_gsc_source_files.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(inventory[0].keys()))
        w.writeheader()
        w.writerows(inventory)

    with (OUT / "live_gsc_outputs.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["output_file", "rows", "data_epoch", "source_system", "collected_at"])
        w.writeheader()
        for s in summary:
            s.update({"data_epoch": "live", "source_system": SOURCE_SYSTEM, "collected_at": COLLECTED})
            w.writerow(s)

    print(f"{len(inventory)} source files -> {len(summary)} outputs")
    for s in summary:
        print(f"  {s['output_file']}: {s['rows']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

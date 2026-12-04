#!/usr/bin/env python3
"""ابزار پایش وضعیت ایندکس موج‌های منتشرشده در Google Search Console.

این ابزار فهرست دقیق آدرس‌های منتشرشدهٔ موج‌ها را از `tools/wp-agent/results/20261203-w*-publish.json`
می‌گیرد و در سه حالت کار می‌کند:
  ۱. `--export-urls <file>`: ذخیرهٔ فهرست آدرس‌های زندهٔ موج‌ها (یک URL در هر خط).
  ۲. `--analyze-export <zip|csv|json|dir>...`: تحلیل آفلاین خروجی‌های Search Console
     (فایل‌های ZIP بخش Pages/Coverage با `Table.csv` و `Metadata.csv`، فایل‌های CSV بخش Performance،
     یا خروجی JSON از URL Inspection API) و ساخت گزارش Markdown و JSON.
  ۳. `--inspect-api --service-account <sa.json>`: استعلام مستقیم وضعیت ایندکس تک‌تک آدرس‌ها
     از طریق Google Search Console URL Inspection API (محدودیت ۲٬۰۰۰ استعلام در روز).
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import time
import urllib.error
import urllib.request
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = ROOT / "tools/wp-agent/results"
WAVES_FILE = ROOT / "tools/wp-agent/data/county-waves.json"
DEFAULT_SITE_URL = "https://sarzaminaryan.ir/"
INSPECT_ENDPOINT = "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect"
GSC_SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"


def normalize_url(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""
    p = urlparse(url)
    host = (p.netloc or "sarzaminaryan.ir").lower().removeprefix("www.")
    path = unquote(p.path or "/")
    if not path.startswith("/"):
        path = "/" + path
    if path != "/" and not path.endswith("/"):
        path += "/"
    return f"https://{host}{path}"


def load_published_wave_urls(
    waves: list[str] | None = None,
    results_dir: Path = RESULTS_DIR,
    waves_file: Path = WAVES_FILE,
) -> list[dict]:
    """Extract exact published wave county URLs (`w01`–`w06`, etc.) enriched with wave metadata."""
    meta_by_slug: dict[str, dict] = {}
    if waves_file.exists():
        wdata = json.loads(waves_file.read_text(encoding="utf-8"))
        for w in wdata.get("waves", []):
            wid = w["id"]
            for c in w.get("counties", []):
                info = {
                    "wave_id": wid,
                    "rank": c.get("rank"),
                    "canonical_slug": c["slug"],
                    "name": c.get("name", ""),
                    "province": c.get("province", ""),
                    "province_slug": c.get("province_slug", ""),
                }
                meta_by_slug[c["slug"]] = info
                if c.get("registry_slug"):
                    meta_by_slug.setdefault(c["registry_slug"], info)
                stripped = re.sub(r"-(city|county)$", "", c["slug"])
                meta_by_slug.setdefault(stripped, info)

    wanted = set(waves or [])
    items: list[dict] = []
    seen_slugs: set[str] = set()

    for p in sorted(results_dir.glob("20261203-w*-publish.json")):
        m = re.search(r"-(w\d+)-publish\.json$", p.name)
        wid = m.group(1) if m else ""
        if wanted and wid not in wanted:
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        if not data.get("ok"):
            continue
        for step in data.get("steps", []):
            if step.get("cmd") not in ("update", "replace-post", "create"):
                continue
            slug = step.get("slug")
            if not slug or slug in seen_slugs:
                continue
            seen_slugs.add(slug)
            res = step.get("result") or {}
            stripped = re.sub(r"-(city|county)$", "", slug)
            winfo = meta_by_slug.get(slug) or meta_by_slug.get(stripped) or {}
            canon_slug = winfo.get("canonical_slug") or slug
            if canon_slug != slug:
                url = normalize_url(f"https://sarzaminaryan.ir/city/{canon_slug}/")
                slug = canon_slug
            else:
                url = normalize_url(res.get("url") or f"https://sarzaminaryan.ir/city/{slug}/")
            items.append(
                {
                    "wave_id": wid or winfo.get("wave_id", ""),
                    "rank": winfo.get("rank"),
                    "slug": slug,
                    "name": winfo.get("name", slug),
                    "province": winfo.get("province", ""),
                    "wp_id": res.get("id"),
                    "modified_gmt": res.get("modified_gmt", ""),
                    "url": url,
                }
            )
    return items


def _clean_multiline_url(raw: str) -> str:
    # GSC Coverage ZIPs occasionally wrap long percent-encoded URLs across lines.
    return "".join((raw or "").split())


def parse_csv_text(text: str, source_name: str, default_issue: str = "") -> list[dict]:
    rows_out: list[dict] = []
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff")))
    if not reader.fieldnames:
        return rows_out
    fields = {f.strip().lower(): f for f in reader.fieldnames if f}
    url_col = fields.get("url") or fields.get("top pages") or fields.get("page") or fields.get("pages")
    if not url_col:
        return rows_out
    crawl_col = fields.get("last crawled")
    clicks_col = fields.get("clicks")
    impr_col = fields.get("impressions")
    ctr_col = fields.get("ctr")
    pos_col = fields.get("position")

    for row in reader:
        raw_url = _clean_multiline_url(row.get(url_col, ""))
        norm = normalize_url(raw_url)
        if not norm:
            continue
        rec = {
            "url": norm,
            "source": source_name,
            "kind": "performance" if clicks_col or impr_col else "coverage",
            "issue": default_issue,
            "last_crawled": (row.get(crawl_col, "") or "").strip() if crawl_col else "",
            "clicks": int(float(row.get(clicks_col, 0) or 0)) if clicks_col else None,
            "impressions": int(float(row.get(impr_col, 0) or 0)) if impr_col else None,
            "ctr": (row.get(ctr_col, "") or "").strip() if ctr_col else "",
            "position": float(row.get(pos_col, 0) or 0) if pos_col and row.get(pos_col) else None,
        }
        rows_out.append(rec)
    return rows_out


def parse_gsc_zip(zip_path: Path) -> tuple[dict[str, str], list[dict]]:
    metadata: dict[str, str] = {}
    records: list[dict] = []
    with zipfile.ZipFile(zip_path) as zf:
        names = set(zf.namelist())
        if "Metadata.csv" in names:
            meta_text = zf.read("Metadata.csv").decode("utf-8-sig", errors="replace")
            for row in csv.DictReader(io.StringIO(meta_text)):
                prop = (row.get("Property") or "").strip()
                val = (row.get("Value") or "").strip()
                if prop:
                    metadata[prop] = val
        issue = metadata.get("Issue") or metadata.get("Reason") or metadata.get("Status") or ""
        if not issue and "Valid" in zip_path.name:
            issue = "Valid (Indexed)"
        if "Table.csv" in names:
            table_text = zf.read("Table.csv").decode("utf-8-sig", errors="replace")
            records.extend(parse_csv_text(table_text, zip_path.name, default_issue=issue))
        else:
            for n in sorted(names):
                if n.lower().endswith(".csv") and n not in ("Chart.csv", "Metadata.csv"):
                    t = zf.read(n).decode("utf-8-sig", errors="replace")
                    records.extend(parse_csv_text(t, f"{zip_path.name}:{n}", default_issue=issue))
    return metadata, records


def parse_inspect_json(json_path: Path) -> list[dict]:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    raw_list = data.get("results", data) if isinstance(data, dict) else data
    out: list[dict] = []
    if isinstance(raw_list, dict):
        iterable = [{"url": k, **(v if isinstance(v, dict) else {})} for k, v in raw_list.items()]
    elif isinstance(raw_list, list):
        iterable = raw_list
    else:
        return out

    for item in iterable:
        url = normalize_url(item.get("url") or item.get("inspectedUrl") or "")
        if not url:
            continue
        ir = item.get("inspectionResult") or item
        idx = ir.get("indexStatusResult") or {}
        verdict = idx.get("verdict") or item.get("verdict") or ""
        coverage = idx.get("coverageState") or item.get("coverageState") or ""
        last_crawl = idx.get("lastCrawlTime") or item.get("lastCrawlTime") or ""
        indexing_state = idx.get("indexingState") or ""
        robots_state = idx.get("robotsTxtState") or ""
        canonical = idx.get("googleCanonical") or ""
        out.append(
            {
                "url": url,
                "source": json_path.name,
                "kind": "inspection_api",
                "verdict": verdict,
                "coverage_state": coverage,
                "indexing_state": indexing_state,
                "robots_state": robots_state,
                "google_canonical": canonical,
                "last_crawled": last_crawl,
            }
        )
    return out


def collect_export_inputs(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for p in paths:
        if p.is_dir():
            for child in sorted(p.iterdir()):
                if child.is_file() and child.suffix.lower() in (".zip", ".csv", ".json"):
                    files.append(child)
        elif p.is_file():
            files.append(p)
    return files


def audit_urls_against_exports(wave_items: list[dict], export_paths: list[Path]) -> dict:
    coverage_by_url: dict[str, list[dict]] = {}
    perf_by_url: dict[str, dict] = {}
    inspect_by_url: dict[str, dict] = {}
    parsed_sources: list[dict] = []

    for f in collect_export_inputs(export_paths):
        suf = f.suffix.lower()
        if suf == ".zip":
            meta, recs = parse_gsc_zip(f)
            parsed_sources.append({"file": str(f), "kind": "zip", "metadata": meta, "rows": len(recs)})
            for r in recs:
                if r["kind"] == "performance":
                    perf_by_url[r["url"]] = r
                else:
                    coverage_by_url.setdefault(r["url"], []).append(r)
        elif suf == ".csv":
            txt = f.read_text(encoding="utf-8-sig", errors="replace")
            recs = parse_csv_text(txt, f.name)
            parsed_sources.append({"file": str(f), "kind": "csv", "rows": len(recs)})
            for r in recs:
                if r["kind"] == "performance":
                    perf_by_url[r["url"]] = r
                else:
                    coverage_by_url.setdefault(r["url"], []).append(r)
        elif suf == ".json":
            recs = parse_inspect_json(f)
            parsed_sources.append({"file": str(f), "kind": "json", "rows": len(recs)})
            for r in recs:
                inspect_by_url[r["url"]] = r

    results: list[dict] = []
    status_counts: Counter[str] = Counter()
    reason_counts: Counter[str] = Counter()
    by_wave: dict[str, Counter[str]] = {}

    for item in wave_items:
        url = item["url"]
        wid = item["wave_id"]
        by_wave.setdefault(wid, Counter())

        insp = inspect_by_url.get(url)
        covs = coverage_by_url.get(url, [])
        perf = perf_by_url.get(url)

        status = "NOT_IN_EXPORT"
        reason = "در خروجی‌های ارائه‌شده نبود (نیاز به بررسی زنده / یا زیرمجموعه جدول ۱٬۰۰۰تایی)"
        last_crawled = ""

        if insp:
            verdict = (insp.get("verdict") or "").upper()
            cov_state = insp.get("coverage_state") or ""
            last_crawled = insp.get("last_crawled") or ""
            if verdict == "PASS" or "indexed" in cov_state.lower() and "not indexed" not in cov_state.lower():
                status = "INDEXED"
            elif verdict in ("FAIL", "NEUTRAL", "PARTIAL") or "not indexed" in cov_state.lower():
                status = "NOT_INDEXED"
            else:
                status = verdict or "INSPECTED_OTHER"
            reason = cov_state or verdict or "URL Inspection API"
        elif covs:
            # Prefer indexed record if both present, else first coverage issue
            indexed_rec = next((c for c in covs if "valid" in (c.get("issue") or "").lower() or c.get("issue") == "Indexed"), None)
            chosen = indexed_rec or covs[0]
            issue = chosen.get("issue") or chosen.get("source") or ""
            last_crawled = chosen.get("last_crawled") or ""
            if indexed_rec:
                status = "INDEXED"
            else:
                status = "NOT_INDEXED"
            reason = issue
        elif perf:
            status = "INDEXED_PERF"
            reason = f"دیده شده در Performance (Clicks={perf.get('clicks')}, Impr={perf.get('impressions')})"

        status_counts[status] += 1
        reason_counts[reason] += 1
        by_wave[wid][status] += 1

        results.append(
            {
                **item,
                "index_status": status,
                "reason": reason,
                "last_crawled": last_crawled,
                "clicks": perf.get("clicks") if perf else None,
                "impressions": perf.get("impressions") if perf else None,
                "position": perf.get("position") if perf else None,
                "google_canonical": insp.get("google_canonical", "") if insp else "",
            }
        )

    return {
        "tool": "gsc_wave_index_audit.py",
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_urls": len(wave_items),
        "parsed_sources": parsed_sources,
        "status_counts": dict(status_counts),
        "reason_counts": dict(reason_counts.most_common()),
        "by_wave": {wid: dict(cnt) for wid, cnt in sorted(by_wave.items())},
        "items": results,
    }


def run_url_inspection_api(
    wave_items: list[dict],
    service_account_path: Path,
    site_url: str = DEFAULT_SITE_URL,
    delay_sec: float = 0.15,
) -> list[dict]:
    """Query GSC URL Inspection API for every URL using google-auth credentials."""
    try:
        from google.oauth2 import service_account
        from google.auth.transport.requests import Request
    except ImportError as exc:
        raise RuntimeError(
            "برای اجرای حالت --inspect-api بستهٔ `google-auth` لازم است: pip install google-auth"
        ) from exc

    creds = service_account.Credentials.from_service_account_file(str(service_account_path), scopes=[GSC_SCOPE])
    creds.refresh(Request())

    raw_results: list[dict] = []
    for item in wave_items:
        if not creds.valid:
            creds.refresh(Request())
        payload = json.dumps({"inspectionUrl": item["url"], "siteUrl": site_url, "languageCode": "fa-IR"}).encode("utf-8")
        req = urllib.request.Request(
            INSPECT_ENDPOINT,
            data=payload,
            headers={
                "Authorization": f"Bearer {creds.token}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                raw_results.append({"url": item["url"], **body})
        except urllib.error.HTTPError as err:
            err_text = err.read().decode("utf-8", errors="replace")
            raw_results.append({"url": item["url"], "error": f"HTTP {err.code}: {err_text}"})
        if delay_sec > 0:
            time.sleep(delay_sec)
    return raw_results


def render_markdown_report(report: dict) -> str:
    lines = [
        "# گزارش وضعیت ایندکس ۶۰ صفحهٔ اول شهرستان‌ها (`w01`–`w06`) در Search Console",
        "",
        f"- **زمان تولید (UTC):** `{report['generated_at_utc']}`",
        f"- **تعداد کل آدرس‌های بررسی‌شده:** {report['total_urls']}",
        "",
        "## ۱. جمع‌بندی وضعیت",
        "",
        "| وضعیت | تعداد |",
        "|---|---:|",
    ]
    for st, cnt in report["status_counts"].items():
        lines.append(f"| `{st}` | {cnt} |")

    lines.extend(["", "## ۲. وضعیت به تفکیک موج", "", "| موج | ایندکس‌شده (`INDEXED`/`PERF`) | ایندکس‌نشده | نامشخص/خارج از خروجی |", "|---|---:|---:|---:|"])
    for wid, cnts in report["by_wave"].items():
        idx_cnt = cnts.get("INDEXED", 0) + cnts.get("INDEXED_PERF", 0)
        not_idx = cnts.get("NOT_INDEXED", 0)
        unk = sum(v for k, v in cnts.items() if k not in ("INDEXED", "INDEXED_PERF", "NOT_INDEXED"))
        lines.append(f"| `{wid}` | {idx_cnt} | {not_idx} | {unk} |")

    lines.extend(["", "## ۳. جزئیات هر ۶۰ آدرس", "", "| # | موج | شهرستان | وضعیت | دلیل / وضعیت خزش | آخرین خزش |", "|---:|---|---|---|---|---|"])
    for idx, it in enumerate(report["items"], 1):
        lines.append(
            f"| {idx} | `{it['wave_id']}` | [{it['name']}]({it['url']}) | `{it['index_status']}` | {it['reason']} | `{it['last_crawled'] or '-'}` |"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Audit Google Search Console indexing for published county waves")
    ap.add_argument("--waves", default="w01,w02,w03,w04,w05,w06", help="Comma-separated wave IDs (or 'all')")
    ap.add_argument("--export-urls", type=Path, default=None, help="Write exact live URLs to a text file")
    ap.add_argument("--analyze-export", type=Path, nargs="*", default=None, help="GSC ZIP/CSV/JSON files or folders")
    ap.add_argument("--inspect-api", action="store_true", help="Call GSC URL Inspection API directly")
    ap.add_argument("--service-account", type=Path, default=None, help="Google Cloud service account JSON key")
    ap.add_argument("--site-url", default=DEFAULT_SITE_URL, help="Search Console property URL (or sc-domain:sarzaminaryan.ir)")
    ap.add_argument("--save-inspect-json", type=Path, default=ROOT / "docs/live-site/gsc-inspect-raw.json")
    ap.add_argument("--out-md", type=Path, default=ROOT / "docs/live-site/gsc-wave-index-report.md")
    ap.add_argument("--out-json", type=Path, default=ROOT / "docs/live-site/gsc-wave-index-report.json")
    args = ap.parse_args(argv)

    waves = None if args.waves.strip().lower() == "all" else [w.strip() for w in args.waves.split(",") if w.strip()]
    wave_items = load_published_wave_urls(waves=waves)

    if args.export_urls:
        args.export_urls.parent.mkdir(parents=True, exist_ok=True)
        args.export_urls.write_text("\n".join(it["url"] for it in wave_items) + "\n", encoding="utf-8")
        print(f"Exported {len(wave_items)} URLs to {args.export_urls}")

    export_inputs: list[Path] = list(args.analyze_export or [])
    if args.inspect_api:
        if not args.service_account or not args.service_account.exists():
            ap.error("--inspect-api requires an existing --service-account JSON file")
        raw = run_url_inspection_api(wave_items, args.service_account, site_url=args.site_url)
        args.save_inspect_json.parent.mkdir(parents=True, exist_ok=True)
        args.save_inspect_json.write_text(json.dumps({"results": raw}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        export_inputs.append(args.save_inspect_json)

    if export_inputs:
        report = audit_urls_against_exports(wave_items, export_inputs)
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        args.out_md.write_text(render_markdown_report(report), encoding="utf-8")
        print(f"GSC audit complete ({report['total_urls']} URLs): {report['status_counts']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

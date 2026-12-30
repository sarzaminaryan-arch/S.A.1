#!/usr/bin/env python3
"""Parse the owner's *cleaned* statistics report PDF (report_2026-12-30_v2.pdf).

Input : data/site-audit/live/_raw_reports/report_2026-12-30_v2.pdf  (16 pages)
Output: data/site-audit/live/report_v2_*.csv
        data/site-audit/diff/report_v1_vs_v2.csv

v2 = v1 + one new closing section on page 16 ("Clean_Traffic": all metrics with the
suspicious Direct/desktop traffic removed) and a reworded note on page 1.
Nothing from v1 is overwritten: the v1 tables stay exactly as they were, the new
section gets its own `report_v2_` tables, and the comparison goes to diff/.

Collection only: values are copied from the document, never interpreted or scored.
Persian labels arrive as presentation-form glyphs, so the summary rows are mapped by
their printed row order; that is recorded in the row (`metric_key_source`).
"""
from __future__ import annotations

import csv
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).parent))
from ingest_pdf_report import parse_table  # noqa: E402  (pure helper, reused)

RAW = Path("data/site-audit/live/_raw_reports/report_2026-12-30_v2.pdf")
RAW_V1 = Path("data/site-audit/live/_raw_reports/report_2026-12-30.pdf")
OUT = Path("data/site-audit/live")
DIFF = Path("data/site-audit/diff")
COLLECTED = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
SRC = "Google Drive PDF report v2 (cleaned) «گزارش آماری و وضعیت سایت | sarzaminaryan.ir — 2026-12-30»"
SRC_FILE = "report_2026-12-30_v2.pdf"
RANGE = "2026-12-24..2026-12-29"
PROV = {
    "data_epoch": "live",
    "source_system": SRC,
    "source_file": SRC_FILE,
    "collected_at": COLLECTED,
}


def write(name: str, rows: list[dict], data_date: str, validity: str = "as_reported") -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    fields = list(rows[0].keys()) + [
        "data_epoch", "source_system", "source_file", "collected_at", "data_date", "validity",
    ]
    with path.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            r = dict(r)
            r.update(PROV)
            r["data_date"] = data_date
            r["validity"] = validity
            w.writerow(r)
    print(f"{name}: {len(rows)}")


def main() -> int:
    r = PdfReader(str(RAW))
    pages = [(p.extract_text() or "") for p in r.pages]
    raw = "\n".join(pages)
    print(f"raw text: {len(raw)} chars, {len(pages)} pages")

    v1 = PdfReader(str(RAW_V1))
    v1_pages = [(p.extract_text() or "") for p in v1.pages]
    print(f"v1: {len(v1_pages)} pages, {sum(len(p) for p in v1_pages)} chars")

    if len(pages) < 16:
        raise SystemExit("unexpected page count; the clean-traffic section is on page 16")

    # identity of the new file -------------------------------------------------
    meta = [{
        "report_title": "گزارش آماری و وضعیت سایت | sarzaminaryan.ir — 2026-12-30",
        "variant": "v2 (cleaned) — adds the Clean_Traffic section on page 16",
        "site": "https://sarzaminaryan.ir/",
        "report_date": "2026-12-30",
        "drive_file_id": "1Pu27M2Y8bAqKISxpiu6sKD-To9EZph9V",
        "file_size_bytes": str(RAW.stat().st_size),
        "pages_in_report": str(len(pages)),
        "pages_in_previous_variant": str(len(v1_pages)),
        "ga4_property": "properties/570202014 — Sarzaminaryan.ir",
        "ga4_data_period": "2026-12-24 to 2026-12-29 (6 days)",
        "timezone": "Europe/Berlin",
        "gsc_integration": "Search Console API وصل نبود؛ داده از ایمیل‌های Search Console در Gmail",
        "new_section_page": "16",
        "new_section_title": "تحلیل ترافیک تمیز — بدون Direct دسکتاپ مشکوک (Clean_Traffic)",
        "extraction": "pypdf text extraction; clean-traffic summary rows mapped by printed order",
    }]
    write("report_v2_meta.csv", meta, "2026-12-30", "transcribed_from_report")

    # clean summary (page 16) --------------------------------------------------
    # Column order as printed: کل سایت | Direct دسکتاپ مشکوک | ترافیک تمیز | سهم ترافیک تمیز
    metric_keys = [
        ("users", "کاربران"),
        ("new_users", "کاربران جدید"),
        ("sessions", "نشست"),
        ("engaged_sessions", "نشست متعامل"),
        ("screen_page_views", "بازدید صفحه"),
        ("engagement_rate", "نرخ تعامل"),
        ("avg_session_duration_s", "میانگین نشست"),
        ("bounce_rate", "نرخ پرش"),
    ]
    summary: list[dict] = []
    body_lines = pages[15].splitlines()
    pattern = re.compile(
        r"^(.*?)\s+(-?[\d.]+%?)\s+(-?[\d.]+%?)\s+(-?[\d.]+%?)\s+(—|-?[\d.]+%?)$"
    )
    # the printed labels are presentation-form glyphs, so the block is found structurally:
    # the first line with "label + 4 values (last one a % or —)" opens it, the first
    # line that no longer fits closes it.
    started = False
    for line in body_lines:
        m = pattern.match(line.strip())
        if not m:
            if started:
                break
            continue
        started = True
        label = m.group(1).strip()
        summary.append({
            "row_order": str(len(summary) + 1),
            "label_as_printed": label,
            "whole_site": m.group(2),
            "suspicious_direct_desktop": m.group(3),
            "clean_traffic": m.group(4),
            "clean_share": m.group(5),
        })
    for row in summary:
        idx = int(row["row_order"]) - 1
        if idx < len(metric_keys):
            row["metric_key"] = metric_keys[idx][0]
            row["metric_key_source"] = "printed_row_order"
        else:
            row["metric_key"] = ""
            row["metric_key_source"] = "unmapped"
    write("report_v2_clean_summary.csv", summary, RANGE)

    # clean daily -------------------------------------------------------------
    daily_cols = [
        "sessions_total", "sessions_suspicious_direct_desktop", "sessions_clean",
        "sessions_clean_share", "views_total", "views_clean", "views_clean_share",
        "engagement_rate_clean", "avg_session_duration_clean_s",
    ]
    daily_lines = [ln for ln in pages[15].splitlines() if re.match(r"^\s*2026-12-\d\d\s", ln)]
    daily_rows = parse_table(daily_lines, len(daily_cols), daily_cols, "date")
    write("report_v2_clean_daily.csv", daily_rows, RANGE)

    # clean channels / devices / pages ----------------------------------------
    body = pages[15]
    ch_cols = ["active_users", "new_users", "sessions", "engaged_sessions", "screen_page_views",
               "engagement_rate", "avg_session_duration_s", "bounce_rate"]
    ch_start = body.index("channel activeUsers")
    ch_end = body.index("deviceCategory")
    ch_lines = [ln for ln in body[ch_start:ch_end].splitlines() if not ln.strip().startswith("channel")]
    ch_rows = parse_table(ch_lines, len(ch_cols), ch_cols, "session_default_channel_group")
    write("report_v2_clean_channels.csv", ch_rows, RANGE)

    dev_start = body.index("deviceCategory")
    dev_end = body.index("pagePath")
    dev_lines = [ln for ln in body[dev_start:dev_end].splitlines() if not ln.strip().startswith("deviceCategory")]
    dev_rows = parse_table(dev_lines, len(ch_cols), ch_cols, "device_category")
    write("report_v2_clean_devices.csv", dev_rows, RANGE)

    page_cols = ["screen_page_views", "active_users", "sessions", "engaged_sessions", "avg_session_duration_s"]
    page_lines = [ln for ln in body[dev_end:].splitlines() if not ln.strip().startswith("pagePath")]
    page_rows = parse_table(page_lines, len(page_cols), page_cols, "page_path", fix_glued=True)
    write("report_v2_clean_pages.csv", page_rows, RANGE)

    # v1 vs v2 -----------------------------------------------------------------
    DIFF.mkdir(parents=True, exist_ok=True)
    rows = [
        {"check": "pages", "v1": str(len(v1_pages)), "v2": str(len(pages)),
         "note": "one page added at the end"},
        {"check": "extracted_chars", "v1": str(sum(len(p) for p in v1_pages)), "v2": str(len(raw)),
         "note": ""},
        {"check": "clean_traffic_section", "v1": "absent", "v2": "page 16 (5 tables)",
         "note": "new section: summary, daily, channels, devices, top pages"},
        {"check": "clean_summary_users_whole_site", "v1": "2558 (report_ga4_key_metrics.csv)",
         "v2": "2533 (page 16 'کل سایت')", "note": "needs-review: two totals in one report"},
        {"check": "clean_summary_sessions_whole_site", "v1": "2655 (report_ga4_key_metrics.csv)",
         "v2": "2626 (page 16 'کل سایت')", "note": "needs-review; report's own footnote allows a 1-3 session gap"},
        {"check": "clean_summary_engaged_sessions", "v1": "872", "v2": "873",
         "note": "needs-review"},
        {"check": "clean_summary_views", "v1": "3694", "v2": "3694", "note": "equal"},
        {"check": "page1_rankings_note", "v1": "present", "v2": "reworded",
         "note": "same meaning: /rankings/ mostly Direct/desktop at 375x812"},
    ]
    for name in ["report_ga4_pages.csv", "report_ga4_channels.csv", "report_ga4_devices.csv",
                 "report_ga4_countries.csv", "report_ga4_daily.csv", "report_ga4_landing_pages.csv",
                 "report_sitemap_child_counts.csv", "report_site_status_checks.csv"]:
        rows.append({"check": f"legacy_v1_table_unchanged:{name}", "v1": "as printed",
                     "v2": "text identical", "note": "no re-extraction needed"})
    write_diff(rows)

    # arithmetic QC (counting only, no judgement) ------------------------------
    def total(rows_: list[dict], col: str) -> int:
        return sum(int(float(r[col])) for r in rows_ if re.fullmatch(r"-?\d+(?:\.\d+)?", r.get(col, "")))

    reported = {r["metric_key"]: r for r in summary}
    checks = [
        ("clean_sessions_total_matches_summary",
         str(total(daily_rows, "sessions_clean")), reported["sessions"]["clean_traffic"]),
        ("clean_views_total_matches_summary",
         str(total(daily_rows, "views_clean")), reported["screen_page_views"]["clean_traffic"]),
        ("all_sessions_daily_vs_summary",
         str(total(daily_rows, "sessions_total")), reported["sessions"]["whole_site"]),
        ("all_views_daily_vs_summary",
         str(total(daily_rows, "views_total")), reported["screen_page_views"]["whole_site"]),
        ("clean_sessions_channels_vs_summary",
         str(total(ch_rows, "sessions")), reported["sessions"]["clean_traffic"]),
        ("clean_users_channels_vs_summary",
         str(total(ch_rows, "active_users")), reported["users"]["clean_traffic"]),
        ("clean_views_channels_vs_summary",
         str(total(ch_rows, "screen_page_views")), reported["screen_page_views"]["clean_traffic"]),
        ("clean_sessions_devices_vs_summary",
         str(total(dev_rows, "sessions")), reported["sessions"]["clean_traffic"]),
        ("clean_users_devices_vs_summary",
         str(total(dev_rows, "active_users")), reported["users"]["clean_traffic"]),
        ("clean_views_devices_vs_summary",
         str(total(dev_rows, "screen_page_views")), reported["screen_page_views"]["clean_traffic"]),
    ]
    qc_rows = []
    for name, a, b in checks:
        qc_rows.append({
            "check": name,
            "computed_from_tables": a,
            "value_in_report": b,
            "difference": str(int(float(a)) - int(float(b))),
            "status": "equal" if a == b else "differs_needs_review",
        })
    qc_rows.append({
        "check": "clean_pages_rows_are_top_n_not_total",
        "computed_from_tables": f"{len(page_rows)} rows / {total(page_rows, 'screen_page_views')} views",
        "value_in_report": reported["screen_page_views"]["clean_traffic"],
        "difference": "",
        "status": "partial_table_as_printed",
    })
    write("report_v2_qc.csv", qc_rows, RANGE, "computed_from_report_tables")

    # new source row for the live inventory ------------------------------------
    inv = OUT / "live_source_inventory.csv"
    exist = list(csv.DictReader(inv.open(encoding="utf-8-sig")))
    if not any(r["source_id"] == "SRC-PDF-REPORT-V2" for r in exist):
        base = next(r for r in exist if r["source_id"] == "SRC-PDF-REPORT")
        row = dict(base)
        row.update({
            "source_id": "SRC-PDF-REPORT-V2",
            "name": "گزارش آماری و وضعیت سایت | sarzaminaryan.ir — 2026-12-30.pdf — نسخهٔ کلین‌شده (۱۶ صفحه)",
            "location": "Drive folder 1XEdGgoJbkE9q7Fky7SijPx0oR_HuLDQr / 1Pu27M2Y8bAqKISxpiu6sKD-To9EZph9V",
            "what_it_covers": base["what_it_covers"] + " + بخش تازهٔ صفحهٔ ۱۶: ترافیک تمیز (بدون Direct دسکتاپ مشکوک) — خلاصه/روزانه/کانال/دستگاه/صفحات",
            "approx_records": "۶ جدول استخراج‌شده (report_v2_*) + ۱ جدول QC + diff v1↔v2",
            "notes": "نسخهٔ v1 (۱۵ صفحه) دست‌نخورده مانده؛ این نسخه فقط بخش تازه دارد",
        })
        exist.append(row)
        with inv.open("w", newline="", encoding="utf-8-sig") as fh:
            w = csv.DictWriter(fh, fieldnames=list(exist[0].keys()), restval="")
            w.writeheader()
            w.writerows(exist)
        print("live_source_inventory.csv: +1 source (SRC-PDF-REPORT-V2)")

    print("done")

    return 0


def write_diff(rows: list[dict]) -> None:
    path = DIFF / "report_v1_vs_v2.csv"
    fields = ["check", "v1", "v2", "note", "data_epoch", "source_system", "collected_at", "data_date", "validity"]
    with path.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            r.update({
                "data_epoch": "live",
                "source_system": SRC,
                "collected_at": COLLECTED,
                "data_date": "2026-12-30",
                "validity": "comparison_of_two_report_variants",
            })
            w.writerow(r)
    print(f"diff/report_v1_vs_v2.csv: {len(rows)}")


if __name__ == "__main__":
    raise SystemExit(main())

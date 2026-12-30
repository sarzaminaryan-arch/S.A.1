#!/usr/bin/env python3
"""Parse the owner's statistics report PDF (Drive folder) into Phase-1 tables.

Input : data/site-audit/live/_raw_reports/report_2026-12-30.pdf
Output: data/site-audit/live/report_*.csv + report_2026-12-30_text.txt

Collection only: values are copied from the document, never interpreted.
Rows in tables that the PDF lays out cleanly (GA4 sections) are parsed
mechanically; free-text sections (page 1 summary, page 10 mail events,
page 13 status checks) are transcribed by hand and marked as such.
"""
from __future__ import annotations

import csv
import re
from datetime import datetime, timezone
from pathlib import Path

from pypdf import PdfReader

RAW = Path("data/site-audit/live/_raw_reports/report_2026-12-30.pdf")
OUT = Path("data/site-audit/live")
COLLECTED = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
SRC = "Google Drive PDF report «گزارش آماری و وضعیت سایت | sarzaminaryan.ir — 2026-12-30»"
SRC_FILE = "report_2026-12-30.pdf"
GA4_RANGE = "2026-12-24..2026-12-29"


def read_pages() -> list[str]:
    r = PdfReader(str(RAW))
    return [(p.extract_text() or "") for p in r.pages]


def parse_table(lines: list[str], n_numeric: int, cols: list[str], label_col: str, fix_glued: bool = False) -> list[dict]:
    """Line = label (may contain spaces) + N numeric tokens at the end.

    fix_glued repairs the PDF quirk where the first value is glued to the label,
    e.g. "/category/x/ 28 2 4 3 57.1" losing a column -> label ends with digits.
    """
    out = []
    for line in lines:
        s = line.strip()
        if not s:
            continue
        toks = s.split()
        nums, label_toks = [], []
        for t in reversed(toks):
            if len(nums) < n_numeric and re.fullmatch(r"-?\d+(?:\.\d+)?%?", t):
                nums.append(t)
            else:
                label_toks = toks[: len(toks) - len(nums)]
                break
        if not nums:
            continue
        nums.reverse()
        label = " ".join(label_toks).strip()
        row = {label_col: label}
        for c, v in zip(cols, nums):
            row[c] = v
        if len(nums) < n_numeric:
            gm = re.match(r"^(/\S*?)(\d+)$", label) if fix_glued else None
            if gm:
                label = gm.group(1)
                nums = [gm.group(2)] + nums
                row = {label_col: label}
                for c, v in zip(cols, nums):
                    row[c] = v
            else:
                row["notes"] = f"incomplete_row({len(nums)}/{n_numeric})"
        out.append(row)
    return out


def write(name: str, rows: list[dict], data_date: str = "2026-12-30", validity: str = "as_published_in_report") -> None:
    if not rows:
        print(f"{name}: SKIPPED (no rows)")
        return
    prov = {
        "data_epoch": "live",
        "source_system": SRC,
        "source_file": SRC_FILE,
        "collected_at": COLLECTED,
        "data_date": data_date,
        "validity": validity,
    }
    cols = list(dict.fromkeys([k for r in rows for k in r] + list(prov)))
    with (OUT / name).open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, restval="")
        w.writeheader()
        for r in rows:
            r.update({k: v for k, v in prov.items() if k not in r})
            w.writerow(r)
    print(f"{name}: {len(rows)}")


def main() -> int:
    pages = read_pages()
    # raw text dump -----------------------------------------------------------
    text = "\n".join(f"--- page {i}\n{t}" for i, t in enumerate(pages, 1))
    (OUT / "report_2026-12-30_text.txt").write_text(text, encoding="utf-8")
    print(f"raw text: {len(text)} chars, {len(pages)} pages")

    def block(pno: int, start_marker: str | None = None) -> list[str]:
        lines = pages[pno - 1].splitlines()
        if start_marker:
            for i, ln in enumerate(lines):
                if start_marker in ln:
                    return lines[i + 1:]
        return lines

    # 1. GA4 pages (page 2)
    write("report_ga4_pages.csv", parse_table(
        block(2)[1:],
        5,
        ["screen_page_views", "active_users", "sessions", "engaged_sessions", "avg_session_duration_s"],
        "page_path",
        fix_glued=True,
    ), GA4_RANGE)

    # 2. GA4 events (page 3)
    write("report_ga4_events.csv", parse_table(
        block(3)[1:],
        4,
        ["event_count", "active_users", "sessions", "screen_page_views"],
        "event_name",
    ), GA4_RANGE)

    # 3. GA4 cities (page 4)
    write("report_ga4_cities.csv", parse_table(
        block(4)[1:],
        6,
        ["sessions", "active_users", "engaged_sessions", "screen_page_views", "engagement_rate", "avg_session_duration_s"],
        "city",
    ), GA4_RANGE)

    # 4. devices (page 5)
    write("report_ga4_devices.csv", parse_table(
        block(5)[1:],
        8,
        ["active_users", "new_users", "sessions", "engaged_sessions", "screen_page_views",
         "engagement_rate", "avg_session_duration_s", "bounce_rate"],
        "device_category",
    ), GA4_RANGE)

    # 5. channels (page 6)
    write("report_ga4_channels.csv", parse_table(
        block(6)[1:],
        8,
        ["active_users", "new_users", "sessions", "engaged_sessions", "screen_page_views",
         "engagement_rate", "avg_session_duration_s", "bounce_rate"],
        "session_default_channel_group",
    ), GA4_RANGE)

    # 6. countries (page 7)
    write("report_ga4_countries.csv", parse_table(
        block(7)[1:],
        6,
        ["sessions", "active_users", "engaged_sessions", "screen_page_views", "engagement_rate", "avg_session_duration_s"],
        "country",
    ), GA4_RANGE)

    # 7. daily (page 8)
    write("report_ga4_daily.csv", parse_table(
        block(8)[1:],
        8,
        ["new_users", "active_users", "sessions", "engaged_sessions", "screen_page_views",
         "engagement_rate", "avg_session_duration_s", "bounce_rate"],
        "date",
    ), GA4_RANGE)

    # 8. source / medium (page 9)
    write("report_ga4_source_medium.csv", parse_table(
        block(9)[1:],
        6,
        ["sessions", "active_users", "engaged_sessions", "screen_page_views", "engagement_rate", "avg_session_duration_s"],
        "session_source_medium",
    ), GA4_RANGE)

    # 9. /rankings/ by channel & device (page 11, first table only)
    p11 = pages[10].splitlines()
    head = [i for i, ln in enumerate(p11) if ln.startswith("رﺳﯾد") or "ﮐﺎﻧﺎل" in ln]
    start = head[0] if head else 1
    cd_lines = []
    for ln in p11[start + 1:]:
        if "/Direct" in ln or "بازدﯾد" in ln:
            break
        cd_lines.append(ln)
    write("report_rankings_channel_device.csv", parse_table(
        cd_lines,
        6,
        ["sessions", "active_users", "engaged_sessions", "screen_page_views", "engagement_rate", "avg_session_duration_s"],
        "channel_device",
    ), GA4_RANGE)

    # 10. browser / OS / screen (page 11, second table)
    b_lines = []
    grab = False
    for ln in p11:
        if "screenResolution" in ln:
            grab = True
            continue
        if grab:
            if "rankings" in ln or ln.strip().startswith("rank"):
                break
            b_lines.append(ln)
    write("report_ga4_browser_screen.csv", parse_table(
        b_lines,
        5,
        ["sessions", "active_users", "screen_page_views", "avg_session_duration_s"],
        "browser_os_resolution",
    ), GA4_RANGE)

    # 11. /rankings/ URL parameters (pages 11-12)
    # The PDF text layer drops some numbers in this table, so the columns cannot be
    # aligned reliably. Record the row as printed: rank, URL, and the numbers that survived.
    param_rows: list[dict] = []
    for pno in (11, 12):
        for ln in pages[pno - 1].splitlines():
            m = re.match(r"^\s*(\d{1,2})\s+(/rankings/\S*)\s+(.*)$", ln.strip())
            if m:
                nums = [t for t in m.group(3).split() if re.fullmatch(r"-?\d+(?:\.\d+)?", t)]
                param_rows.append({
                    "rank": m.group(1),
                    "page_path_plus_query": m.group(2),
                    "numbers_after_path": "|".join(nums),
                    "numbers_count": len(nums),
                    "notes": "column alignment not recoverable from the PDF text layer" if len(nums) != 5 else "",
                })
    write("report_rankings_url_params.csv", param_rows, GA4_RANGE)

    # 12. landing pages (page 15)
    write("report_ga4_landing_pages.csv", parse_table(
        block(15)[1:],
        6,
        ["sessions", "active_users", "engaged_sessions", "screen_page_views", "engagement_rate", "avg_session_duration_s"],
        "landing_page",
    ), GA4_RANGE)

    # 13. sitemap child counts (page 13)
    sm_rows = []
    grab = False
    for ln in pages[12].splitlines():
        if ln.strip().startswith("sitemap_url"):
            grab = True
            continue
        if grab:
            m = re.match(r"^\s*([\w\-]+\.xml)\s*(\d+)\s*(\w*)", ln)
            if m:
                sm_rows.append({"sitemap_file": m.group(1), "url_count": m.group(2), "post_type_hint": m.group(3)})
            m2 = re.match(r"^\s*TOTAL\s*(\d+)", ln)
            if m2:
                sm_rows.append({"sitemap_file": "TOTAL", "url_count": m2.group(1), "post_type_hint": ""})
    write("report_sitemap_child_counts.csv", sm_rows)

    # 14. robots.txt exactly as printed in the report (pages 13-14)
    robots_lines: list[str] = []
    grab = False
    for pno in (13, 14):
        for ln in pages[pno - 1].splitlines():
            if "robots.txt content" in ln:
                grab = True
                continue
            if grab:
                if ln.strip() and ln.isascii():
                    robots_lines.append(ln)
                elif not ln.strip():
                    continue
                else:
                    grab = False
    robots_txt = "\n".join(robots_lines).strip()
    (OUT / "live_robots_txt_from_report_2026-12-30.txt").write_text(
        "# extracted verbatim from the owner's PDF report (pages 13-14)\n" + robots_txt + "\n", encoding="utf-8")
    print(f"robots from report: {len(robots_txt)} chars")

    # 15. hand-transcribed sections (page 1, 10, 13-status) -------------------
    meta = [{
        "report_title": "گزارش آماری و وضعیت سایت | sarzaminaryan.ir — 2026-12-30",
        "site": "https://sarzaminaryan.ir/",
        "report_date": "2026-12-30",
        "ga4_property": "properties/570202014 — Sarzaminaryan.ir",
        "ga4_data_period": "2026-12-24 to 2026-12-29 (6 days)",
        "timezone": "Europe/Berlin",
        "gsc_integration": "Search Console API وصل نبود؛ داده از ایمیل‌های Search Console در Gmail",
        "pages_in_report": str(len(pages)),
        "extraction": "pypdf text extraction + manual transcription of free-text sections",
    }]
    write("report_meta.csv", meta, "2026-12-30", "transcribed_from_report")

    km = [
        ("users_all_channels", "2558", "کاربران (جمع کانال‌ها)"),
        ("new_users", "2749", "کاربران جدید"),
        ("sessions_all_channels", "2655", "نشست‌ها"),
        ("engaged_sessions", "872", "نشست‌های متعامل"),
        ("screen_page_views", "3694", "بازدید صفحه"),
        ("engagement_rate", "32.84%", "نرخ تعامل"),
        ("avg_session_duration", "53.0s", "میانگین مدت نشست"),
        ("bounce_rate", "67.16%", "نرخ پرش"),
        ("key_events", "0", "رویداد کلیدی ثبت‌شده"),
        ("users_non_direct", "810", "کاربران بدون Direct"),
        ("sessions_non_direct", "882", "نشست بدون Direct"),
        ("engaged_sessions_non_direct", "607", "نشست متعامل بدون Direct"),
        ("views_non_direct", "1592", "بازدید بدون Direct"),
        ("engagement_rate_non_direct", "68.82%", "نرخ تعامل بدون Direct"),
        ("avg_duration_non_direct", "140.4s", "میانگین مدت بدون Direct"),
        ("bounce_non_direct", "31.18%", "نرخ پرش بدون Direct"),
        ("users_direct_only", "1748", "کاربران فقط Direct"),
        ("sessions_direct_only", "1773", "نشست فقط Direct"),
        ("engaged_sessions_direct_only", "265", "نشست متعامل فقط Direct"),
        ("views_direct_only", "2102", "بازدید فقط Direct"),
        ("engagement_rate_direct_only", "14.95%", "نرخ تعامل فقط Direct"),
        ("avg_duration_direct_only", "9.56s", "میانگین مدت فقط Direct"),
        ("bounce_direct_only", "85.05%", "نرخ پرش فقط Direct"),
    ]
    write("report_ga4_key_metrics.csv",
          [{"metric": m, "value": v, "as_described_in_report": d} for m, v, d in km],
          GA4_RANGE, "transcribed_from_report")

    cm = [
        ("clicks_google_search_28d", "2.1K", "28 روز منتج به 8 دسامبر 2026 (به‌همان صورت متن گزارش)", "page 1"),
        ("clicks_google_search_28d", "1.2K", "2026-12-24", "page 10 (ایمیل Search Console)"),
        ("indexing_discovered_not_indexed", "147", "در حال اعتبارسنجی", "page 1 + page 10"),
        ("indexing_not_found_404", "48", "در حال اعتبارسنجی", "page 1 + page 10"),
        ("indexing_page_with_redirect", "53", "page 1/10 (در export: 52)", "needs-review"),
        ("indexing_duplicate_without_canonical", "85", "در حال اعتبارسنجی", "page 1 + page 10"),
        ("indexing_excluded_by_noindex", "146", "در حال اعتبارسنجی", "page 1 + page 10"),
        ("indexing_crawled_not_indexed", "9", "در حال اعتبارسنجی", "page 1 + page 10"),
    ]
    write("report_gsc_email_metrics.csv",
          [{"metric": m, "value": v, "context": c, "where": w} for m, v, c, w in cm],
          "2026-12-30", "transcribed_from_report_email_extract")

    status = [
        ("robots.txt", "https://sarzaminaryan.ir/robots.txt", "200", "593B؛ Sitemap و گروه‌های AI؛ Disallow /rankings/?* برای *؛ Allow برای Googlebot/Bingbot"),
        ("llms.txt", "https://sarzaminaryan.ir/llms.txt", "200", "1834B؛ فعال؛ عنوان و توضیح سایت"),
        ("wp-sitemap.xml", "https://sarzaminaryan.ir/wp-sitemap.xml", "200", "8 زیرنقشه؛ مجموع 764 URL؛ 813B"),
        ("homepage", "https://sarzaminaryan.ir/", "200", "robots index,follow؛ canonical سالم"),
        ("rankings_hub", "https://sarzaminaryan.ir/rankings/", "200", "robots index,follow؛ title و canonical سالم"),
        ("rankings_methodology", "https://sarzaminaryan.ir/rankings/methodology/", "200", "robots index,follow"),
        ("rankings_unemployment", "https://sarzaminaryan.ir/rankings/unemployment/", "200", "robots index,follow"),
        ("rankings_indicators", "https://sarzaminaryan.ir/rankings/indicators/", "200", "robots index,follow"),
        ("rankings_compare", "https://sarzaminaryan.ir/rankings/compare/", "200", "robots index,follow"),
        ("city_baharestan", "https://sarzaminaryan.ir/city/baharestan/", "200", "robots index,follow"),
        ("iran_map", "https://sarzaminaryan.ir/iran-map/", "200", "robots index,follow"),
        ("travel_guide_wild_boar", "https://sarzaminaryan.ir/travel-guide/wild-boar-encounter/", "200", "robots index,follow"),
    ]
    def _bytes(d: str) -> str:
        m = re.search(r"(\d+)\s*B\b", d)
        return m.group(1) if m else ""

    def _robots(d: str) -> str:
        m = re.search(r"robots\s+(index,\s*follow)", d)
        return m.group(1).replace(" ", "") if m else ""

    write("report_site_status_checks.csv",
          [{
              "item": i,
              "url": u,
              "http_status": s,
              "response_bytes": _bytes(d),
              "robots_meta": _robots(d),
              "details_in_report": d,
          } for i, u, s, d in status],
          "2026-12-30", "transcribed_from_report")

    # 16. new source row for the live inventory
    inv = OUT / "live_source_inventory.csv"
    exist = list(csv.DictReader(inv.open(encoding="utf-8-sig")))
    if not any(r["source_id"] == "SRC-PDF-REPORT" for r in exist):
        exist.append({
            "source_id": "SRC-PDF-REPORT",
            "source_system": "Google Drive PDF report",
            "name": "گزارش آماری و وضعیت سایت | sarzaminaryan.ir — 2026-12-30.pdf (۱۵ صفحه)",
            "location": "Drive folder 1XEdGgoJbkE9q7Fky7SijPx0oR_HuLDQr / 19gvoX3JNoARAbBVIISJGk-IDjCU78CfA",
            "what_it_covers": "GA4 (۶ روز: pages/events/cities/devices/channels/countries/daily/source-medium/params/landing)، خلاصهٔ ایمیل‌های GSC، وضعیت robots/llms/sitemap، جدول ۱۱ URL نمونه",
            "approx_records": "16 جدول استخراج‌شده",
            "data_date": "GA4: 2026-12-24..2026-12-29 · GSC email: تا 2026-12-27 · گزارش: 2026-12-30",
            "access": "available (download + pypdf)", "coverage": "partial (GA4 فقط ۶ روز؛ GSC از ایمیل نه API)",
            "validity": "as_published_in_report", "data_epoch": "live", "collected_at": COLLECTED,
            "notes": "ابزار: python3 tools/site-audit/ingest_pdf_report.py (نیازمند pypdf)",
        })
        with inv.open("w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(exist[0].keys()), restval="")
            w.writeheader()
            w.writerows(exist)
        print("live_source_inventory.csv: +1 source (SRC-PDF-REPORT)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

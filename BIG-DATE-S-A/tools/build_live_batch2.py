#!/usr/bin/env python3
"""Phase-1 (live batch 2) artefacts from the Drive folder review.

Creates:
  live/live_screenshots_index.csv     25 screenshots: identity + what the screen shows
  live/live_wp_admin_snapshot.csv     counts/versions readable on the wp-admin screens
  live/live_gsc_property_facts.csv    property settings, verification, users, milestones
  live/live_gsc_headline_metrics.csv  aggregate numbers as displayed by GSC on 2026-12-30
  live/live_gsc_indexing_reasons.csv  "why pages aren't indexed" as displayed
  live/live_robots_txt_2026-12-30.txt robots.txt as displayed in the browser (transcribed)
  live/live_sitemap_index_2026-12-30.txt wp-sitemap.xml index (transcribed)
  mapping/mapping_legacy_gsc_pages.csv legacy 622 vs GSC top-1000 pages (URL join)

Everything is transcribed data, not analysis: values are copied as displayed, with
provenance columns. Where an email address appears it is masked (PII rule).
"""
from __future__ import annotations

import csv
import re
from datetime import datetime, timezone
from pathlib import Path

LIVE = Path("data/site-audit/live")
MAP = Path("data/site-audit/mapping")
COLLECTED = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
DATA_DATE = "2026-12-30"
DRIVE_FOLDER = "1XEdGgoJbkE9q7Fky7SijPx0oR_HuLDQr"
SS_SRC = "Google Drive screenshot (manual visual transcription)"


def w(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), restval="")
        wr.writeheader()
        wr.writerows(rows)
    print(f"{path.name}: {len(rows)}")


# --- 1. screenshots index -----------------------------------------------------
# (file name, drive file id, screen type, what is visible / values extracted)
SCREENS = [
    ("Screenshot_2026-12-30-05-00-41-729_org.mozilla.firefox.jpg", "1LeDtxmEgT0vsbo3irS_ul-F2XP-NW_HL",
     "wp-admin dashboard", "/wp -> پیشخوان: ۲۱ نوشته منتشرشده، ۴۸۳ شهرستان منتشرشده، ۴۹ دیدنی، ۶۸ راهنمای سفر؛ «در یک نگاه»: ۲۰ نوشته، ۴۹ برگه؛ پوسته GeneratePress 3.1 + فرزند 2.55.40؛ WP Toolkit Security Risk = Failed to load security risk data (Unauthorized)"),
    ("Screenshot_2026-12-30-05-01-37-052_org.mozilla.firefox.jpg", "1Yudf6E9HBDvZdH7dDoCEcpowDSm9egyd",
     "wp-admin theme updater", "مرکز به‌روزرسانی پوسته: نسخهٔ فعال 2.55.40؛ بازگشت به 2.55.39 ممکن است"),
    ("Screenshot_2026-12-30-05-02-00-964_org.mozilla.firefox.jpg", "1PTq75pbcORlgcv54ka2CRg3k_B4-FU_a",
     "wp-admin content hub", "مدیریت محتوای سرزمین آریان: استان‌ها ۳۱، شهرستان‌ها ۴۸۳، دیدنی‌ها ۴۹، راهنمای سفر ۶۸ (همه منتشرشده)"),
    ("Screenshot_2026-12-30-05-02-18-860_org.mozilla.firefox.jpg", "15kMgAXvAJ8E1cNomBXeyTs9uS0aaKw1I",
     "live robots.txt (browser)", "robots.txt زنده: Sitemap: https://sarzaminaryan.ir/wp-sitemap.xml؛ OAI-SearchBot/ChatGPT-User Allow: /؛ GPTBot Disallow: /؛ Allow/Disallow /rankings/? و /rankings/?* برای Googlebot و Bingbot"),
    ("Screenshot_2026-12-30-05-02-36-281_org.mozilla.firefox.jpg", "1wdMageBdEz5jzIODcahTtq_l1vucw3qd",
     "live wp-sitemap.xml (browser)", "sitemapindex با ۸ نقشهٔ فرزند: posts, page, posts-province, posts-city, posts-attraction, posts-guide, taxonomies-category, taxonomies-attraction_type"),
    ("Screenshot_2026-12-30-05-03-05-406_org.mozilla.firefox.jpg", "1Uf7uiA-_UGHql-tu9xWPbpNlJ8xtmQX0",
     "GSC overview", "Performance 3,209 کلیک؛ Indexing: 589 ایندکس‌شده / 487 ایندکس‌نشده؛ Core Web Vitals: No data؛ HTTPS 109 (0 غیر HTTPS)؛ Breadcrumbs 113 valid / 0 invalid؛ Subscribed Content 13 valid"),
    ("Screenshot_2026-12-30-05-03-19-431_org.mozilla.firefox.jpg", "19lzKkOxHS_sX0YcVH_42vSFBD84eyWXH",
     "GSC Insights (28 days)", "Clicks 1.88K (+117%)، Impressions 138K (+148%)؛ ایران ۱۰۰٪؛ Branded 0%؛ Image search 11 کلیک"),
    ("Screenshot_2026-12-30-05-03-31-171_org.mozilla.firefox.jpg", "1IjTa8O75VxINmWtV--KjkJipkTORYtH5",
     "GSC Insights (7 days)", "Clicks 957 (+71%)، Impressions 78.6K (+101%)؛ Branded 0%؛ Image search 5"),
    ("Screenshot_2026-12-30-05-03-42-577_org.mozilla.firefox.jpg", "1xXG6LT9yDLvhM2ufADjGSLDe8OYoi6zg",
     "GSC Insights (3 months)", "Clicks 3.21K، Impressions 224K؛ Branded 1% / Non-branded 99%؛ Image search 14"),
    ("Screenshot_2026-12-30-05-04-08-980_org.mozilla.firefox.jpg", "1e5ev3BeWaxnSjLh0FVhT-mm64VAqcZDr",
     "GSC Performance (3 months, web, Pages tab)", "3.21K clicks / 224K impressions / CTR 1.4% / position 8.5؛ ۱۰ صفحهٔ اول با کلیک/نمایش/CTR (trash-bag 132, city/baharestan 115, ...)"),
    ("Screenshot_2026-12-30-05-04-30-707_org.mozilla.firefox.jpg", "1PsUsVqyDD4O9G-G4IlOamd2-J24q6_7i",
     "GSC Performance (6 months, web, Pages tab)", "همان اعداد 3.21K/224K/1.4%/8.5 با فیلتر ۶ ماه ⇒ دادهٔ GSC پیش از ~۲۰۲۶-۰۹-۲۹ وجود ندارد"),
    ("Screenshot_2026-12-30-05-07-12-544_org.mozilla.firefox.jpg", "12tM7aVXHzmWgQ27_cNypN4m6Ii_yJv6v",
     "GSC Page indexing (all known pages)", "۴۸۷ ایندکس‌نشده (۶ دلیل) / ۵۸۹ ایندکس‌شده؛ 404=48 (Failed)، noindex=146، duplicate w/o canonical=85، redirect=52، Discovered=147، Crawled=9؛ last update 12/25/26"),
    ("Screenshot_2026-12-30-05-07-23-796_org.mozilla.firefox.jpg", "1gILlpeJzAz2Zt3nnoYo8SqS9yphcBJv9",
     "GSC Page indexing (wp-sitemap.xml)", "۴۶۹ ایندکس‌شده / ۲۳۴ ایندکس‌نشده: noindex=78، 404=2، Discovered=147، Crawled=7"),
    ("Screenshot_2026-12-30-05-07-46-875_org.mozilla.firefox.jpg", "17jcKzu97MppUZH0n3I0ui1Ha24-dE7Bu",
     "GSC Breadcrumbs", "۱۱۳ valid / ۰ invalid؛ «No issues detected in the last 90 days»؛ last update 12/28/26"),
    ("Screenshot_2026-12-30-05-08-09-542_org.mozilla.firefox.jpg", "1iHf1QWKVw-seFGyu1Gn5rXy8tq0uOJBq",
     "GSC Subscribed Content", "۱۳ valid / ۰ invalid؛ آیتم‌ها از ~۱۲/۱۷/۲۶ شروع شده‌اند"),
    ("Screenshot_2026-12-30-05-09-00-181_org.mozilla.firefox.jpg", "1qLodPPfku9U9gM8mFbmmyafUIj_ELGxp",
     "GSC Achievements", "نقاط عطف کلیک ۲۸ روزه: 1.8K (Dec 28)، 1.5K (Dec 26)، 1.2K (Dec 24)، 1K (Nov 15)، 900 (Nov 12)، 800 (Nov 10)، 700 (Nov 8)، 600 ...؛ هدف بعدی 2K"),
    ("Screenshot_2026-12-30-05-09-16-478_org.mozilla.firefox.jpg", "1PTbzXDk2eX-Yjbj5MqcLcYexbsP5nvVh",
     "GSC Settings", "مالک تأییدشده؛ robots.txt Valid؛ Crawl stats 8.02K در ۹۰ روز؛ Search generative AI: Include؛ Property added: December 16, 2026"),
    ("Screenshot_2026-12-30-05-09-42-405_org.mozilla.firefox.jpg", "1kuODiLaVbXzHWVidN7F8_u_4YZW-d3Hh",
     "GSC Ownership verification", "روش‌های تأیید: HTML file ✅ و Domain name provider ✅"),
    ("Screenshot_2026-12-30-05-10-04-620_org.mozilla.firefox.jpg", "1c8lWRc948AlySvOVU55Lnm581FRrE8NI",
     "GSC Crawl stats", "8.02K درخواست، 132M حجم، 1.68K میانگین پاسخ؛ Host had problems in the past؛ پاسخ‌ها: 200=91%، 404=5%، 301=3%؛ نوع فایل HTML 34%، JS 18%، CSS 18%، JSON 11%، Image 10%؛ Purpose: Refresh 88% / Discovery 12%"),
    ("Screenshot_2026-12-30-05-10-26-954_org.mozilla.firefox.jpg", "16eSeieFyinwk1Wi7f1qyfo0ajgVr-2CX",
     "GSC Host status", "robots.txt fetch: acceptable؛ DNS: acceptable؛ Server connectivity: acceptable recently، high in the past"),
    ("Screenshot_2026-12-30-05-10-45-734_org.mozilla.firefox.jpg", "1UBA0t7FQ1J3v8NJIkXFCsgEEdM41uAQM",
     "GSC Host status (expanded)", "نمودارها: robots/DNS ~۰٪ خطا در کل بازه؛ server connectivity جهش ~۱۰۰٪ حدود ۱۳ اکتبر ۲۰۲۶ و سپس نزدیک صفر"),
    ("Screenshot_2026-12-30-05-12-13-895_org.mozilla.firefox.jpg", "1vNv7GJAI67TteR-GuMNbHLqCBoIWtnq0",
     "GSC robots.txt report", "https://sarzaminaryan.ir/robots.txt — Checked on 12/29/26 5:10 AM، Status Fetched، Size 593 bytes، بدون خطا"),
    ("Screenshot_2026-12-30-05-12-49-180_org.mozilla.firefox.jpg", "1okJTeD1iAwfQdRkvr_edcwwfmwzz6JPs",
     "GSC Associations", "GA4 «سرزمین آریان» Data Stream: Website، URL https://sarzaminaryan.ir/"),
    ("Screenshot_2026-12-30-05-13-04-944_org.mozilla.firefox.jpg", "1jALCFR3dAYXKeBQQ0o71TFPWtVqlprOy",
     "GSC Users and permissions", "۲ کاربر: سرویس‌اکانت gsc-arian-bot (Owner, ***@site-audit-reporting-q.iam.gserviceaccount.com) و مالک (Owner, Verified, ایمیل ماسک‌شده)"),
    ("Screenshot_2026-12-30-05-16-06-988_org.mozilla.firefox.jpg", "16_M5aPn7WCHuWCfhzZnlU_ajT_QylIsq",
     "GSC Discovered – currently not indexed (drilldown)", "۱۴۷ صفحه؛ Validation started 12/4/26؛ نمونه‌ها: /attraction-type/beach|historical|nature|recreational|religious/ و چند /attraction/…"),
]
rows = []
for name, fid, screen, content in SCREENS:
    rows.append({
        "file_name": name,
        "drive_file_id": fid,
        "drive_folder_id": DRIVE_FOLDER,
        "screen_type": screen,
        "visible_content_transcribed": content,
        "captured_at_phone_clock": re.search(r"Screenshot_(\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2})", name).group(1).replace("-", ":", 2).replace("-", ":") if re.search(r"Screenshot_(\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2})", name) else "",
        "data_epoch": "live",
        "source_system": SS_SRC,
        "collected_at": COLLECTED,
        "data_date": DATA_DATE,
        "validity": "transcribed_from_screenshot_capture_of_live_ui",
        "notes": "",
    })
w(LIVE / "live_screenshots_index.csv", rows)

# --- 2. wp-admin snapshot -----------------------------------------------------
wp = [
    ("posts_published", "21", "پیشخوان › سرزمین آریان (سایت من)", "count widget"),
    ("posts_published_at_a_glance", "20", "پیشخوان › در یک نگاه", "conflicts with the 21 above — needs-review"),
    ("pages_published", "49", "پیشخوان › در یک نگاه", "pages (post_type=page)"),
    ("province_published", "31", "مدیریت محتوا › استان‌ها", "post_type=province"),
    ("city_published", "483", "مدیریت محتوا › شهرستان‌ها", "post_type=city"),
    ("attraction_published", "49", "مدیریت محتوا › دیدنی‌ها", "post_type=attraction"),
    ("guide_published", "68", "مدیریت محتوا › راهنمای سفر", "post_type=guide"),
    ("theme_active_version", "2.55.40", "مرکز به‌روزرسانی پوسته", "live theme version installed by owner"),
    ("theme_rollback_target", "2.55.39", "مرکز به‌روزرسانی پوسته", "previous installed version offered for rollback"),
    ("parent_theme", "GeneratePress 3.1", "پیشخوان + مدیریت محتوا", "parent theme version"),
    ("theme_slug", "sa-gp-child", "مدیریت محتوا", "child theme folder"),
    ("wp_toolkit_security", "Failed to load security risk data (Unauthorized)", "WP Toolkit widget", "state at capture time"),
    ("comments", "2", "پیشخوان › در یک نگاه", "comment count as displayed"),
]
w(LIVE / "live_wp_admin_snapshot.csv", [{
    "item": i, "value": v, "where_shown": wh, "what_it_is": note,
    "data_epoch": "live", "source_system": SS_SRC, "source_detail": wh,
    "collected_at": COLLECTED, "data_date": DATA_DATE,
    "validity": "admin_ui_display_value", "notes": "",
} for i, v, wh, note in wp])

# --- 3. GSC property facts + headline metrics ---------------------------------
facts = [
    ("property", "https://sarzaminaryan.ir/ (URL-prefix property, verified)", "Settings"),
    ("ownership_verification", "HTML file = verified; Domain name provider = verified", "Settings › Ownership verification"),
    ("users_count", "2 owners (1 human + 1 service account)", "Settings › Users and permissions"),
    ("service_account", "gsc-arian-bot@site-audit-reporting-q.iam.gserviceaccount.com (Owner)", "Users and permissions"),
    ("human_owner_email", "sa********@gmail.com (masked, PII rule)", "Users and permissions"),
    ("analytics_association", "GA4 property «سرزمین آریان» — Data Stream: Website — https://sarzaminaryan.ir/", "Settings › Associations"),
    ("generative_ai_control", "Include", "Settings › AI controls"),
    ("robots_txt_status", "Valid / Fetched 2026-12-29 05:10, 593 bytes, no issues", "Settings + robots.txt report"),
    ("property_added_on", "2026-12-16", "Settings › About (conflicts with performance data starting 2026-09-29 — needs-review)"),
    ("sitemap_declared", "https://sarzaminaryan.ir/wp-sitemap.xml", "robots.txt + Page indexing filter"),
]
w(LIVE / "live_gsc_property_facts.csv", [{
    "fact": f, "value": v, "where_shown": wh,
    "data_epoch": "live", "source_system": SS_SRC, "source_detail": wh,
    "collected_at": COLLECTED, "data_date": DATA_DATE,
    "validity": "gsc_settings_ui_value", "notes": "",
} for f, v, wh in facts])

headline = [
    ("clicks", "3,209", "9/29/26–12/26/26", "Overview: total web search clicks"),
    ("clicks", "3.21K", "last 3 months (web)", "Performance summary card"),
    ("clicks", "3.21K", "last 6 months (web)", "Performance summary card — identical, so no data before ~2026-09-29"),
    ("clicks", "1.88K", "last 28 days", "Insights card (+117% vs previous)"),
    ("clicks", "957", "last 7 days", "Insights card (+71% vs previous)"),
    ("impressions", "224K", "last 3 months (web)", "Performance summary card"),
    ("impressions", "138K", "last 28 days", "Insights card (+148%)"),
    ("impressions", "78.6K", "last 7 days", "Insights card (+101%)"),
    ("ctr", "1.4%", "last 3 months (web)", "Performance summary card"),
    ("average_position", "8.5", "last 3 months (web)", "Performance summary card"),
    ("indexed_pages", "589", "as of 2026-12-25", "Page indexing (all known pages)"),
    ("not_indexed_pages", "487", "as of 2026-12-25", "Page indexing (all known pages)"),
    ("indexed_pages_wp_sitemap", "469", "as of 2026-12-25", "Page indexing filtered to wp-sitemap.xml"),
    ("not_indexed_pages_wp_sitemap", "234", "as of 2026-12-25", "Page indexing filtered to wp-sitemap.xml"),
    ("crawl_requests_90d", "8.02K", "last 90 days", "Crawl stats"),
    ("crawl_download_size", "132M", "last 90 days", "Crawl stats"),
    ("avg_response_time_ms", "1.68K", "last 90 days", "Crawl stats"),
    ("breadcrumbs_valid", "113", "as of 2026-12-28", "Breadcrumbs enhancement"),
    ("subscribed_content_valid", "13", "as of 2026-12-28", "Subscribed Content enhancement"),
    ("https_valid", "109", "as of 2026-12-30", "HTTPS report; 0 non-HTTPS"),
    ("core_web_vitals", "No data (mobile + desktop)", "as of 2026-12-30", "Experience report"),
    ("branded_share", "1%", "last 3 months", "Insights → Branded traffic"),
]
w(LIVE / "live_gsc_headline_metrics.csv", [{
    "metric": m, "value": v, "window": win, "where_shown": wh,
    "data_epoch": "live", "source_system": SS_SRC, "source_detail": wh,
    "collected_at": COLLECTED, "data_date": DATA_DATE,
    "validity": "as_displayed_in_gsc_ui", "notes": "",
} for m, v, win, wh in headline])

reasons = [
    ("2026-12-25", "all known pages", "Not found (404)", "Website", "Failed", "48"),
    ("2026-12-25", "all known pages", "Excluded by 'noindex' tag", "Website", "Started", "146"),
    ("2026-12-25", "all known pages", "Duplicate without user-selected canonical", "Website", "Started", "85"),
    ("2026-12-25", "all known pages", "Page with redirect", "Website", "Started", "52"),
    ("2026-12-25", "all known pages", "Discovered - currently not indexed", "Google systems", "Started", "147"),
    ("2026-12-25", "all known pages", "Crawled - currently not indexed", "Google systems", "Started", "9"),
    ("2026-12-25", "all known pages", "Server error (5xx)", "Website", "N/A", "0"),
    ("2026-12-25", "all known pages", "Alternate page with proper canonical tag", "Website", "Passed", "0"),
    ("2026-12-25", "all known pages", "Duplicate, Google chose different canonical than user", "Google systems", "Passed", "0"),
    ("2026-12-25", "wp-sitemap.xml", "Excluded by 'noindex' tag", "Website", "Started", "78"),
    ("2026-12-25", "wp-sitemap.xml", "Not found (404)", "Website", "Started", "2"),
    ("2026-12-25", "wp-sitemap.xml", "Discovered - currently not indexed", "Google systems", "Started", "147"),
    ("2026-12-25", "wp-sitemap.xml", "Crawled - currently not indexed", "Google systems", "Started", "7"),
    ("2026-12-25", "wp-sitemap.xml", "Page with redirect", "Website", "N/A", "0"),
    ("2026-12-25", "wp-sitemap.xml", "Duplicate, Google chose different canonical than user", "Google systems", "N/A", "0"),
]
w(LIVE / "live_gsc_indexing_reasons.csv", [{
    "as_of": a, "scope": sc, "reason": r, "source_of_issue": s, "validation": v, "pages": p,
    "data_epoch": "live", "source_system": SS_SRC, "source_detail": "GSC › Page indexing", "collected_at": COLLECTED,
    "data_date": DATA_DATE, "validity": "as_displayed_in_gsc_ui", "notes": "",
} for a, sc, r, s, v, p in reasons])

# --- 4. robots.txt + sitemap transcriptions -----------------------------------
(LIVE / "live_robots_txt_2026-12-30.txt").write_text(
    """# source: Google Drive screenshot 2026-12-30 05:02 (transcribed verbatim)
# machine-readable size reported by GSC: 593 bytes, fetched 2026-12-29 05:10
User-agent: *
Disallow: /wp-admin/
Allow: /wp-admin/admin-ajax.php

Sitemap: https://sarzaminaryan.ir/wp-sitemap.xml

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: GPTBot
Disallow: /

User-agent: *
Disallow: /rankings/?$
Disallow: /rankings/?*
User-agent: Googlebot
Allow: /rankings/?$
Allow: /rankings/?*
Disallow: /wp-admin/
Allow: /wp-admin/admin-ajax.php
User-agent: Bingbot
Allow: /rankings/?$
Allow: /rankings/?*
Disallow: /wp-admin/
Allow: /wp-admin/admin-ajax.php
""", encoding="utf-8")

(LIVE / "live_sitemap_index_2026-12-30.txt").write_text(
    """# source: Google Drive screenshot 2026-12-30 05:02 — https://sarzaminaryan.ir/wp-sitemap.xml
https://sarzaminaryan.ir/wp-sitemap-posts-post-1.xml
https://sarzaminaryan.ir/wp-sitemap-posts-page-1.xml
https://sarzaminaryan.ir/wp-sitemap-posts-province-1.xml
https://sarzaminaryan.ir/wp-sitemap-posts-city-1.xml
https://sarzaminaryan.ir/wp-sitemap-posts-attraction-1.xml
https://sarzaminaryan.ir/wp-sitemap-posts-guide-1.xml
https://sarzaminaryan.ir/wp-sitemap-taxonomies-category-1.xml
https://sarzaminaryan.ir/wp-sitemap-taxonomies-attraction_type-1.xml
""", encoding="utf-8")
print("robots + sitemap transcriptions written")

# --- 5. mapping legacy <-> GSC pages ------------------------------------------
def norm(u: str) -> str:
    u = u.strip().split("?")[0].split("#")[0]
    u = re.sub(r"^http://", "https://", u)
    return u.rstrip("/").lower()


gsc_pages: dict[str, dict] = {}
src = LIVE / "gsc_performance_Last_3_months_pages.csv"
for r in csv.DictReader(src.open(encoding="utf-8-sig")):
    key = norm(r["top_pages"])
    gsc_pages[key] = r

legacy = list(csv.DictReader(open("data/site-audit/legacy/legacy_live_registry_snapshot_2026-11-11.csv", encoding="utf-8-sig")))
map_rows = []
matched = 0
for r in legacy:
    key = norm(r["url"])
    g = gsc_pages.get(key)
    if g:
        matched += 1
    map_rows.append({
        "mapping_id": f"M-{r['record_key']}",
        "match_key": key,
        "match_type": "url_exact_normalised",
        "legacy_record_key": r["record_key"],
        "legacy_wp_id": r["wp_id"],
        "legacy_url": r["url"],
        "legacy_source_system": r["source_system"],
        "legacy_data_date": r["data_date"],
        "gsc_page_in_top1000": "yes" if g else "no",
        "gsc_clicks": g["clicks"] if g else "",
        "gsc_impressions": g["impressions"] if g else "",
        "gsc_ctr": g["ctr"] if g else "",
        "gsc_position": g["position"] if g else "",
        "gsc_source_file": g["source_file"] if g else "",
        "live_url": "",
        "live_http_status": "",
        "live_source_system": "",
        "live_collected_at": "",
        "match_confidence": "high" if g else "none_in_gsc_top1000",
        "conflict_flag": "no",
        "notes": "GSC join only; live crawl still pending",
        "data_epoch": "mixed",
        "source_system": "mapping (legacy registry + GSC export)",
        "collected_at": COLLECTED,
        "data_date": DATA_DATE,
    })
w(MAP / "mapping_legacy_gsc_pages.csv", map_rows)
print(f"legacy rows matched in GSC top-1000 pages: {matched}/{len(legacy)}")
gsc_only = set(gsc_pages) - {norm(r["url"]) for r in legacy}
print(f"GSC pages not in legacy registry: {len(gsc_only)}")

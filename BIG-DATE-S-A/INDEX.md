# BIG-DATE-S-A — بستهٔ کامل دادهٔ آنالیز سایت sarzaminaryan.ir

**تاریخ ساخت بسته:** ۲۰۲۶-۱۲-۳۰ (UTC) · **شاخهٔ منبع:** `arena/e86954b2-s-a-1` · **مخزن:** `sarzaminaryan-arch/S.A.1`

**محتوا:** 176 فایل · 39,057,793 بایت (~37.2 MB) · کپی خواندنی از `data/site-audit/`, `docs/site-analysis/`, `tools/site-audit/` در لحظهٔ ساخت. فایل‌های اصلی در مسیرهای اصلی مخزن می‌مانند؛ این پوشه فقط بستهٔ تحویل است.

**فهرست ماشینی:** `MANIFEST.csv` — برای هر فایل: مسیر، نوع، اندازه، تعداد خط، epoch داده، تاریخ داده/جمع‌آوری (از داخل فایل)، تاریخ ایجاد در گیت و منبع آن، SHA-256، مسیر اصلی در مخزن.

> **دربارهٔ «تاریخ ایجاد»:** تاریخچهٔ کامل گیت در این فضای کاری موجود نیست (فقط از کامیت `bdc4945`، ‏۲۰۲۶-۱۲-۳۰ ‏06:18 UTC به بعد). فایل‌هایی که در این شاخه ساخته شدند تاریخ دقیق کامیت دارند؛ بقیه با `≤ 2026-12-30T06:18` علامت خورده‌اند و تاریخ واقعی داده‌شان در ستون `data_or_collected_date` (از داخل خود فایل) آمده است.


## ۱. فایل‌های کلیدی

| فایل | شرح |
|---|---|
| `data/live/live_inventory.csv` | موجودی زندهٔ ۷۶۴ صفحه (HTTP، عنوان، متا، تیترها، canonical، robots، schema، لینک‌ها، تصاویر) |
| `data/live/live_link_edges.csv` | گراف لینک داخلی — ۵۸٬۱۳۰ یال / ۷۱٬۹۴۸ نمونهٔ لینک (مبدأ، مقصد، rel، ناحیه، لنگر، تعداد) |
| `data/live/live_link_graph_nodes.csv` | ۱۳٬۳۵۵ گره با درجهٔ ورودی/خروجی، عمق از خانه، پرچم یتیمی |
| `data/live/live_wp_export_inventory.csv` | ۷۴۵ قلم منتشرشدهٔ دیتابیس وردپرس (محتوا/هش/متا/تاکسونومی) |
| `data/live/live_sitemaps.csv` | ۷۶۴ URL نقشهٔ سایت |
| `data/mapping/mapping_legacy_to_live.csv` | تطبیق نهایی ۶۲۲ رکورد legacy با صفحات زنده |
| `data/legacy/legacy_live_registry_snapshot_2026-11-11.csv` | رجیستری میراثی ۶۲۲ رکورد |
| `docs/STATS-UNJUDGED.md` | آمار بدون قضاوت فاز ۱ (۱۲ بخش) |
| `docs/DATA-DICTIONARY.md` | معنای هر ستون در هر فایل |
| `docs/DATA-GAPS.md` | شکاف‌های داده و وضعیت هرکدام |

## ۲. ساختار پوشه

- `data/diff/` — 1 فایل، 4,616 بایت. مقایسهٔ نسخهٔ v1 و v2 گزارش PDF.
- `data/legacy/` — 8 فایل، 749,017 بایت. دادهٔ میراثی (اسنپ‌شات‌های پیش از ۲۰۲۶-۱۲-۳۰): رجیستری ۶۲۲ رکورد وردپرس (۲۰۲۶-۱۱-۱۱)، لینک‌چک ۹۲۵ مقصد (۲۰۲۶-۱۲-۱۱)، KPIهای قبلی، فهرست منابع Drive/Supabase/Linear/Notion.
- `data/live/` — 132 فایل، 36,256,459 بایت. دادهٔ زندهٔ ۲۰۲۶-۱۲-۳۰: خزش HTML کامل (۷۶۴ صفحه)، گراف لینک داخلی، خروجی دیتابیس وردپرس (۷۴۵ قلم)، ۵۵ جدول GSC، جدول‌های GA4/گزارش PDF مالک، robots/sitemap، متادیتای خزش‌ها.
- `data/live/_raw_gsc/` — 2 فایل، 37 بایت. فایل‌های خام export ‏GSC همان‌طور که از مالک رسید.
- `data/live/_raw_reports/` — 2 فایل، 280,323 بایت. گزارش‌های PDF مالک (v1/v2) و خروجی خام افزونهٔ ممیزی وردپرس.
- `data/live/_raw_reports/owner_wp_export_2026-12-30/` — 3 فایل، 913,600 بایت. خروجی خام JSON افزونهٔ `sa-live-article-audit` (۷۴۵ قلم publish) + گزارش ممیزی قالب.
- `data/mapping/` — 4 فایل، 591,237 بایت. تطبیق legacy↔live: Mapping نهایی ۶۲۲ سطر (۵۵۱ high/۶۷ medium/۱ low/۳ none)، Mapping ‏GSC، بذر و قالب.
- `docs/` — 12 فایل، 112,283 بایت. اسناد فاز ۰ و ۱: دامنه و دسترسی، نقشهٔ جمع‌آوری، شکاف‌های داده، کیفیت legacy، دیکشنری داده، آمار بدون قضاوت (شامل گراف لینک §۱۲)، گزارش‌ها و HANDOFF.
- `tools/` — 12 فایل، 150,221 بایت. ابزارهای بازتولید (فقط کتابخانهٔ استاندارد پایتون) + گردش‌کار خزش.

## ۳. فهرست کامل فایل‌ها (نوع · اندازه · تاریخ داده · تاریخ ایجاد در گیت)


### `data/diff/`

| فایل | نوع | بایت | خط | تاریخ داده/جمع‌آوری | ایجاد در گیت |
|---|---|---:|---:|---|---|
| `report_v1_vs_v2.csv` | CSV table | 4,616 | 17 | 2026-12-30 | 2026-12-30T09:48:17 |

### `data/legacy/`

| فایل | نوع | بایت | خط | تاریخ داده/جمع‌آوری | ایجاد در گیت |
|---|---|---:|---:|---|---|
| `legacy_drive_sheets.csv` | CSV table | 2,997 | 12 | 2026-12-28 | 2026-12-30T09:48:17 |
| `legacy_kpis_2026-12-11.csv` | CSV table | 10,035 | 51 | 2026-12-11 | 2026-12-30T09:48:17 |
| `legacy_linear_notion.csv` | CSV table | 1,123 | 6 | 2026-12-21 | 2026-12-30T09:48:17 |
| `legacy_link_checks_2026-12-11.csv` | CSV table | 371,203 | 926 | 2026-12-11 | 2026-12-30T09:48:17 |
| `legacy_live_registry_snapshot_2026-11-11.csv` | CSV table | 354,951 | 623 | 2026-11-11 | 2026-12-30T09:48:17 |
| `legacy_page_paths_2026-11-11.csv` | CSV table | 1,754 | 8 | 2026-12-11 | 2026-12-30T09:48:17 |
| `legacy_source_inventory.csv` | CSV table | 4,458 | 10 | 2026-09-26 → 2026-12-30 (created→last push) | 2026-12-30T09:48:17 |
| `legacy_supabase_tables.csv` | CSV table | 2,496 | 12 | 2026-12-11 (cm_*) / rolling (articles, ranking_article_topics) | 2026-12-30T09:48:17 |

### `data/live/`

| فایل | نوع | بایت | خط | تاریخ داده/جمع‌آوری | ایجاد در گیت |
|---|---|---:|---:|---|---|
| `crawl_meta.g000.json` | JSON | 498 | 23 | 2026-12-30T09:53:53Z | 2026-12-30T09:57:26 |
| `crawl_meta.g191.json` | JSON | 690 | 26 | 2026-12-30T09:53:56Z | 2026-12-30T09:57:38 |
| `crawl_meta.g382.json` | JSON | 500 | 23 | 2026-12-30T09:53:58Z | 2026-12-30T09:57:38 |
| `crawl_meta.g573.json` | JSON | 1,182 | 30 | 2026-12-30T09:54:01Z | 2026-12-30T09:57:49 |
| `crawl_meta.json` | JSON | 695 | 38 | 2026-12-30T10:11:07Z | 2026-12-30T09:48:17 |
| `crawl_meta.pass2.json` | JSON | 532 | 23 | 2026-12-30T09:59:46Z | 2026-12-30T10:10:05 |
| `crawl_meta.retry8.json` | JSON | 529 | 23 | 2026-12-30T09:59:45Z | 2026-12-30T10:00:41 |
| `crawl_meta.seg600.json` | JSON | 460 | 21 | 2026-12-30T06:14:22Z | 2026-12-30T09:48:17 |
| `crawl_meta.seg696.json` | JSON | 460 | 21 | 2026-12-30T06:14:21Z | 2026-12-30T09:48:17 |
| `gsc_breadcrumbs_chart.csv` | CSV table | 21,299 | 90 | 2026-12-28 | 2026-12-30T09:48:17 |
| `gsc_breadcrumbs_table.csv` | CSV table | 31,638 | 114 | unknown | 2026-12-30T09:48:17 |
| `gsc_crawl_discovery_chart.csv` | CSV table | 22,600 | 90 | 2026-12-28 | 2026-12-30T09:48:17 |
| `gsc_crawl_discovery_metadata.csv` | CSV table | 352 | 2 | unknown | 2026-12-30T09:48:17 |
| `gsc_crawl_discovery_table.csv` | CSV table | 325,008 | 1079 | unknown | 2026-12-30T09:48:17 |
| `gsc_crawl_file_type_table.csv` | CSV table | 2,065 | 9 | unknown | 2026-12-30T09:48:17 |
| `gsc_crawl_googlebot_type_table.csv` | CSV table | 1,619 | 7 | unknown | 2026-12-30T09:48:17 |
| `gsc_crawl_host_status_availability.csv` | CSV table | 1,250 | 5 | unknown | 2026-12-30T09:48:17 |
| `gsc_crawl_host_status_dns_resolution_chart.csv` | CSV table | 22,904 | 90 | unknown | 2026-12-30T09:48:17 |
| `gsc_crawl_host_status_robots_txt_fetch_chart.csv` | CSV table | 23,082 | 90 | unknown | 2026-12-30T09:48:17 |
| `gsc_crawl_host_status_server_connectivity_chart.csv` | CSV table | 23,392 | 90 | unknown | 2026-12-30T09:48:17 |
| `gsc_crawl_hosts_table.csv` | CSV table | 384 | 2 | unknown | 2026-12-30T09:48:17 |
| `gsc_crawl_purpose_table.csv` | CSV table | 600 | 3 | unknown | 2026-12-30T09:48:17 |
| `gsc_crawl_response_table.csv` | CSV table | 1,878 | 8 | unknown | 2026-12-30T09:48:17 |
| `gsc_crawl_summary_crawl_stats_chart.csv` | CSV table | 23,408 | 90 | unknown | 2026-12-30T09:48:17 |
| `gsc_generative_ai_Last_3_months_chart.csv` | CSV table | 25,106 | 92 | 2026-12-28 | 2026-12-30T09:48:17 |
| `gsc_generative_ai_Last_3_months_countries.csv` | CSV table | 11,058 | 40 | Last 3 months | 2026-12-30T09:48:17 |
| `gsc_generative_ai_Last_3_months_devices.csv` | CSV table | 961 | 4 | Last 3 months | 2026-12-30T09:48:17 |
| `gsc_generative_ai_Last_3_months_filters.csv` | CSV table | 678 | 3 | Last 3 months | 2026-12-30T09:48:17 |
| `gsc_generative_ai_Last_3_months_pages.csv` | CSV table | 47,622 | 154 | Last 3 months | 2026-12-30T09:48:17 |
| `gsc_indexing_all_known_pages_chart.csv` | CSV table | 20,624 | 87 | 2026-12-25 | 2026-12-30T09:48:17 |
| `gsc_indexing_all_known_pages_critical_issues.csv` | CSV table | 2,595 | 10 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_all_known_pages_metadata.csv` | CSV table | 347 | 2 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_drilldown_crawled_currently_not_indexed_all_known_pages_chart.csv` | CSV table | 20,179 | 84 | 2026-12-25 | 2026-12-30T09:48:17 |
| `gsc_indexing_drilldown_crawled_currently_not_indexed_all_known_pages_metadata.csv` | CSV table | 626 | 3 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_drilldown_crawled_currently_not_indexed_all_known_pages_table.csv` | CSV table | 2,032 | 8 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_drilldown_discovered_currently_not_indexed_all_known_pages_chart.csv` | CSV table | 20,281 | 84 | 2026-12-25 | 2026-12-30T09:48:17 |
| `gsc_indexing_drilldown_discovered_currently_not_indexed_all_known_pages_metadata.csv` | CSV table | 629 | 3 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_drilldown_discovered_currently_not_indexed_all_known_pages_table.csv` | CSV table | 41,318 | 148 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_drilldown_not_found_404_all_known_pages_chart.csv` | CSV table | 20,116 | 84 | 2026-12-25 | 2026-12-30T09:48:17 |
| `gsc_indexing_drilldown_not_found_404_all_known_pages_chart_452d90.csv` | CSV table | 19,941 | 84 | 2026-12-25 | 2026-12-30T09:48:17 |
| `gsc_indexing_drilldown_not_found_404_all_known_pages_metadata.csv` | CSV table | 610 | 3 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_drilldown_not_found_404_all_known_pages_table.csv` | CSV table | 684 | 3 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_drilldown_not_found_404_all_known_pages_table_c56479.csv` | CSV table | 13,557 | 49 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_valid_all_known_pages_chart.csv` | CSV table | 19,701 | 84 | 2026-12-25 | 2026-12-30T09:48:17 |
| `gsc_indexing_valid_all_known_pages_metadata.csv` | CSV table | 353 | 2 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_valid_all_known_pages_table.csv` | CSV table | 161,924 | 591 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_valid_sitemap_filter_blank_chart.csv` | CSV table | 19,934 | 84 | 2026-12-25 | 2026-12-30T09:48:17 |
| `gsc_indexing_valid_sitemap_filter_blank_metadata.csv` | CSV table | 341 | 2 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_valid_sitemap_filter_blank_table.csv` | CSV table | 33,648 | 122 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_valid_wp_sitemap_xml_chart.csv` | CSV table | 19,910 | 84 | 2026-12-25 | 2026-12-30T09:48:17 |
| `gsc_indexing_valid_wp_sitemap_xml_metadata.csv` | CSV table | 380 | 2 | unknown | 2026-12-30T09:48:17 |
| `gsc_indexing_valid_wp_sitemap_xml_table.csv` | CSV table | 130,153 | 470 | unknown | 2026-12-30T09:48:17 |
| `gsc_performance_Last_3_months_chart.csv` | CSV table | 24,256 | 92 | 2026-12-28 | 2026-12-30T09:48:17 |
| `gsc_performance_Last_3_months_countries.csv` | CSV table | 30,559 | 116 | Last 3 months | 2026-12-30T09:48:17 |
| `gsc_performance_Last_3_months_devices.csv` | CSV table | 943 | 4 | Last 3 months | 2026-12-30T09:48:17 |
| `gsc_performance_Last_3_months_filters.csv` | CSV table | 638 | 3 | Last 3 months | 2026-12-30T09:48:17 |
| `gsc_performance_Last_3_months_pages.csv` | CSV table | 370,794 | 1001 | Last 3 months | 2026-12-30T09:48:17 |
| `gsc_performance_Last_3_months_queries.csv` | CSV table | 287,756 | 1001 | Last 3 months | 2026-12-30T09:48:17 |
| `gsc_performance_Last_6_months_chart.csv` | CSV table | 24,736 | 95 | 2026-12-28 | 2026-12-30T09:48:17 |
| `gsc_performance_Last_6_months_countries.csv` | CSV table | 30,214 | 116 | Last 6 months | 2026-12-30T09:48:17 |
| `gsc_performance_Last_6_months_devices.csv` | CSV table | 934 | 4 | Last 6 months | 2026-12-30T09:48:17 |
| `gsc_performance_Last_6_months_filters.csv` | CSV table | 632 | 3 | Last 6 months | 2026-12-30T09:48:17 |
| `gsc_performance_Last_6_months_pages.csv` | CSV table | 367,794 | 1001 | Last 6 months | 2026-12-30T09:48:17 |
| `gsc_performance_Last_6_months_queries.csv` | CSV table | 284,756 | 1001 | Last 6 months | 2026-12-30T09:48:17 |
| `live_crawl_stats.csv` | CSV table | 924 | 35 | — | 2026-12-30T09:38:59 |
| `live_gsc_headline_metrics.csv` | CSV table | 4,729 | 23 | 2026-12-30 | 2026-12-30T09:48:17 |
| `live_gsc_indexing_reasons.csv` | CSV table | 3,379 | 16 | 2026-12-30 | 2026-12-30T09:48:17 |
| `live_gsc_latest_links_2026_12_30.csv` | CSV table | 119 | 1 | — | 2026-12-30T09:48:17 |
| `live_gsc_more_sample_links_2026_12_30.csv` | CSV table | 106 | 1 | — | 2026-12-30T09:48:17 |
| `live_gsc_outputs.csv` | CSV table | 9,585 | 58 | 2026-12-30T02:07:18Z | 2026-12-30T09:48:17 |
| `live_gsc_property_facts.csv` | CSV table | 2,561 | 11 | 2026-12-30 | 2026-12-30T09:48:17 |
| `live_gsc_source_files.csv` | CSV table | 8,504 | 19 | 2026-12-30T02:07:18Z | 2026-12-30T09:48:17 |
| `live_inventory.csv` | CSV table | 696,065 | 765 | 2026-12-30 | 2026-12-30T09:48:17 |
| `live_inventory.g000.csv` | CSV table | 171,197 | 192 | 2026-12-30 | 2026-12-30T09:57:26 |
| `live_inventory.g191.csv` | CSV table | 174,176 | 192 | 2026-12-30 | 2026-12-30T09:57:38 |
| `live_inventory.g382.csv` | CSV table | 174,414 | 192 | 2026-12-30 | 2026-12-30T09:57:38 |
| `live_inventory.g573.csv` | CSV table | 171,498 | 192 | 2026-12-30 | 2026-12-30T09:57:49 |
| `live_inventory.pass2.csv` | CSV table | 254,837 | 583 | 2026-12-30 | 2026-12-30T10:10:05 |
| `live_inventory.retry8.csv` | CSV table | 8,111 | 9 | 2026-12-30 | 2026-12-30T10:00:41 |
| `live_inventory.seg600.csv` | CSV table | 93,789 | 97 | 2026-12-30 | 2026-12-30T09:48:17 |
| `live_inventory.seg696.csv` | CSV table | 57,365 | 69 | 2026-12-30 | 2026-12-30T09:48:17 |
| `live_inventory_TEMPLATE.csv` | CSV table | 389 | 1 | — | 2026-12-30T09:48:17 |
| `live_link_edges.csv` | CSV table | 11,663,543 | 58131 | 2026-12-30 | 2026-12-30T10:13:23 |
| `live_link_edges.g000.csv` | CSV table | 3,154,881 | 15758 | 2026-12-30 | 2026-12-30T09:57:26 |
| `live_link_edges.g191.csv` | CSV table | 3,183,962 | 16130 | 2026-12-30 | 2026-12-30T09:57:38 |
| `live_link_edges.g382.csv` | CSV table | 3,099,425 | 15787 | 2026-12-30 | 2026-12-30T09:57:38 |
| `live_link_edges.g573.csv` | CSV table | 2,120,758 | 9960 | 2026-12-30 | 2026-12-30T09:57:49 |
| `live_link_edges.pass2.csv` | CSV table | 3,111,140 | 13265 | 2026-12-30 | 2026-12-30T10:10:05 |
| `live_link_edges.retry8.csv` | CSV table | 104,969 | 500 | 2026-12-30 | 2026-12-30T10:00:41 |
| `live_link_graph_nodes.csv` | CSV table | 3,019,767 | 13409 | — | 2026-12-30T10:13:23 |
| `live_link_graph_stats.csv` | CSV table | 881 | 31 | — | 2026-12-30T10:13:23 |
| `live_link_targets_unknown.txt` | plain text | 1,220,310 | 12063 | — | 2026-12-30T10:13:23 |
| `live_robots.txt` | plain text | 593 | 34 | — | 2026-12-30T09:48:17 |
| `live_robots_txt_2026-12-30.txt` | plain text | 660 | 30 | 2026-12-30 | 2026-12-30T09:48:17 |
| `live_robots_txt_from_report_2026-12-30.txt` | plain text | 649 | 28 | 2026-12-30 | 2026-12-30T09:48:17 |
| `live_screenshots_index.csv` | CSV table | 11,717 | 26 | 2026-12-30 | 2026-12-30T09:48:17 |
| `live_sitemap_index_2026-12-30.txt` | plain text | 555 | 9 | 2026-12-30 | 2026-12-30T09:48:17 |
| `live_sitemaps.csv` | CSV table | 113,908 | 765 | 2026-12-30 | 2026-12-30T09:48:17 |
| `live_source_inventory.csv` | CSV table | 9,683 | 10 | دادهٔ ۲۰۲۶-۰۹-۲۶ تا ۲۰۲۶-۱۲-۲۸ · بروزرسانی آخر ۲۰۲۶-۱۲-۲۵/۲۸ | 2026-12-30T09:48:17 |
| `live_wp_admin_snapshot.csv` | CSV table | 3,368 | 14 | 2026-12-30 | 2026-12-30T09:48:17 |
| `live_wp_audit_field_differences.csv` | CSV table | 188,298 | 925 | — | 2026-12-30T09:48:17 |
| `live_wp_audit_summary.csv` | CSV table | 1,690 | 49 | — | 2026-12-30T09:48:17 |
| `live_wp_export_inventory.csv` | CSV table | 526,363 | 746 | 2026-12-30T02:36:57+00:00 | 2026-12-30T09:48:17 |
| `pass2_urls.txt` | plain text | 56,613 | 585 | — | 2026-12-30T09:59:25 |
| `report_2026-12-30_text.txt` | plain text | 20,884 | 341 | 2026-12-30 | 2026-12-30T09:48:17 |
| `report_2026-12-30_v2_text.txt` | plain text | 24,284 | 384 | 2026-12-30 | 2026-12-30T09:48:17 |
| `report_ga4_browser_screen.csv` | CSV table | 1,756 | 7 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_ga4_channels.csv` | CSV table | 1,560 | 6 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_ga4_cities.csv` | CSV table | 6,336 | 26 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_ga4_countries.csv` | CSV table | 6,218 | 26 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_ga4_daily.csv` | CSV table | 1,814 | 7 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_ga4_devices.csv` | CSV table | 1,003 | 4 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_ga4_events.csv` | CSV table | 2,186 | 10 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_ga4_key_metrics.csv` | CSV table | 6,030 | 24 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_ga4_landing_pages.csv` | CSV table | 6,434 | 26 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_ga4_pages.csv` | CSV table | 7,629 | 32 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_ga4_source_medium.csv` | CSV table | 2,214 | 9 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_gsc_email_metrics.csv` | CSV table | 2,431 | 9 | 2026-12-30 | 2026-12-30T09:48:17 |
| `report_meta.csv` | CSV table | 748 | 2 | 2026-12-30 | 2026-12-30T09:48:17 |
| `report_rankings_channel_device.csv` | CSV table | 1,674 | 7 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_rankings_url_params.csv` | CSV table | 17,991 | 51 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_site_status_checks.csv` | CSV table | 3,771 | 13 | 2026-12-30 | 2026-12-30T09:48:17 |
| `report_sitemap_child_counts.csv` | CSV table | 2,184 | 10 | 2026-12-30 | 2026-12-30T09:48:17 |
| `report_v2_clean_channels.csv` | CSV table | 1,595 | 6 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_v2_clean_daily.csv` | CSV table | 1,835 | 7 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_v2_clean_devices.csv` | CSV table | 1,010 | 4 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_v2_clean_pages.csv` | CSV table | 5,102 | 21 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_v2_clean_summary.csv` | CSV table | 2,478 | 9 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `report_v2_meta.csv` | CSV table | 1,069 | 2 | 2026-12-30 | 2026-12-30T09:48:17 |
| `report_v2_qc.csv` | CSV table | 3,245 | 12 | 2026-12-24..2026-12-29 | 2026-12-30T09:48:17 |
| `retry_urls_g.txt` | plain text | 526 | 9 | — | 2026-12-30T09:59:25 |
| `site_tree.json` | JSON | 130,626 | 6122 | 2026-12-30T10:11:07Z | 2026-12-30T09:48:17 |

### `data/live/_raw_gsc/`

| فایل | نوع | بایت | خط | تاریخ داده/جمع‌آوری | ایجاد در گیت |
|---|---|---:|---:|---|---|
| `https___sarzaminaryan.ir_-Latest links-2026-12-30.csv` | CSV table | 25 | 0 | 2026-12-30 | 2026-12-30T09:48:17 |
| `https___sarzaminaryan.ir_-More sample links-2026-12-30.csv` | CSV table | 12 | 0 | 2026-12-30 | 2026-12-30T09:48:17 |

### `data/live/_raw_reports/`

| فایل | نوع | بایت | خط | تاریخ داده/جمع‌آوری | ایجاد در گیت |
|---|---|---:|---:|---|---|
| `report_2026-12-30.pdf` | PDF | 132,176 |  | 2026-12-30 | 2026-12-30T09:48:17 |
| `report_2026-12-30_v2.pdf` | PDF | 148,147 |  | 2026-12-30 | 2026-12-30T09:48:17 |

### `data/live/_raw_reports/owner_wp_export_2026-12-30/`

| فایل | نوع | بایت | خط | تاریخ داده/جمع‌آوری | ایجاد در گیت |
|---|---|---:|---:|---|---|
| `audit-report-20261230-023721.json` | JSON | 410,254 | 9780 | — | 2026-12-30T09:48:17 |
| `audit-report-20261230-023726.csv` | CSV table | 191,279 | 925 | — | 2026-12-30T09:48:17 |
| `live-articles-20261230-023708.csv` | CSV table | 312,067 | 746 | — | 2026-12-30T09:48:17 |

### `data/mapping/`

| فایل | نوع | بایت | خط | تاریخ داده/جمع‌آوری | ایجاد در گیت |
|---|---|---:|---:|---|---|
| `mapping_legacy_gsc_pages.csv` | CSV table | 252,762 | 623 | 2026-12-30 | 2026-12-30T09:48:17 |
| `mapping_legacy_to_live.csv` | CSV table | 207,590 | 623 | — | 2026-12-30T09:38:59 |
| `mapping_legacy_to_live_TEMPLATE.csv` | CSV table | 216 | 1 | — | 2026-12-30T09:48:17 |
| `mapping_legacy_to_live_seed.csv` | CSV table | 130,669 | 623 | — | 2026-12-30T09:48:17 |

### `docs/`

| فایل | نوع | بایت | خط | تاریخ داده/جمع‌آوری | ایجاد در گیت |
|---|---|---:|---:|---|---|
| `DATA-DICTIONARY.md` | Markdown document | 11,851 | 140 | — | 2026-12-30T09:48:17 |
| `DATA-GAPS.md` | Markdown document | 13,308 | 139 | — | 2026-12-30T09:48:17 |
| `HANDOFF-2026-12-30.md` | Markdown document | 13,258 | 147 | 2026-12-30 | 2026-12-30T09:48:17 |
| `LEGACY-QUALITY.md` | Markdown document | 10,818 | 119 | — | 2026-12-30T09:48:17 |
| `PHASE-0-scope-and-access.md` | Markdown document | 6,809 | 50 | — | 2026-12-30T09:48:17 |
| `PHASE-1-LIVE-BATCH2.md` | Markdown document | 7,427 | 79 | — | 2026-12-30T09:48:17 |
| `PHASE-1-REPORT-2026-12-30-v2.md` | Markdown document | 7,135 | 92 | 2026-12-30 | 2026-12-30T09:48:17 |
| `PHASE-1-REPORT-2026-12-30.md` | Markdown document | 7,162 | 78 | 2026-12-30 | 2026-12-30T09:48:17 |
| `PHASE-1-collection-plan.md` | Markdown document | 5,187 | 44 | — | 2026-12-30T09:48:17 |
| `README.md` | Markdown document | 7,399 | 79 | — | 2026-12-30T09:48:17 |
| `ROADMAP-0-100.md` | Markdown document | 7,632 | 64 | — | 2026-12-30T09:48:17 |
| `STATS-UNJUDGED.md` | Markdown document | 14,297 | 193 | — | 2026-12-30T09:38:59 |

### `tools/`

| فایل | نوع | بایت | خط | تاریخ داده/جمع‌آوری | ایجاد در گیت |
|---|---|---:|---:|---|---|
| `build_final_mapping.py` | Python tool | 10,902 | 240 | — | 2026-12-30T09:48:17 |
| `build_legacy_inventory.py` | Python tool | 8,739 | 197 | — | 2026-12-30T09:48:17 |
| `build_link_graph.py` | Python tool | 10,835 | 231 | — | 2026-12-30T09:53:35 |
| `build_live_batch2.py` | Python tool | 20,891 | 308 | — | 2026-12-30T09:48:17 |
| `crawl_site.py` | Python tool | 29,171 | 634 | — | 2026-12-30T09:48:17 |
| `ingest_gsc_exports.py` | Python tool | 9,422 | 219 | — | 2026-12-30T09:48:17 |
| `ingest_live_crawl.py` | Python tool | 4,344 | 103 | — | 2026-12-30T09:48:17 |
| `ingest_pdf_report.py` | Python tool | 17,704 | 390 | — | 2026-12-30T09:48:17 |
| `ingest_pdf_report_v2.py` | Python tool | 14,375 | 291 | — | 2026-12-30T09:48:17 |
| `ingest_wp_live_export.py` | Python tool | 10,045 | 198 | — | 2026-12-30T09:48:17 |
| `merge_crawl_parts.py` | Python tool | 6,338 | 150 | — | 2026-12-30T09:48:17 |
| `site-audit-crawl.yml` | GitHub Actions workflow | 7,455 | 187 | — | 2026-12-30T09:48:17 |

## ۴. منشأ داده‌ها (خلاصه)

- **خزش HTML و گراف لینک:** GitHub Actions ‏`site-audit-crawl.yml` روی runner (نه روی سرور سایت)، با احترام به robots و فاصلهٔ درخواست ≥ ۱ ثانیه؛ runها: ‏52688568222، 52692939732، 52692943191 (خزش اول)؛ 52725339310، 52725343271، 52725347175، 52725350779، 52726244249، 52726247816 (گراف لینک + گذر دوم).
- **GSC / GA4 / گزارش PDF / خروجی وردپرس:** فایل‌هایی که مالک در Google Drive گذاشت و با ابزارهای `tools/ingest_*.py` نرمال شدند. سایت زیر ۶ ماه عمر دارد؛ دادهٔ بلندمدت‌تر وجود ندارد.
- **legacy:** از `docs/live-site/`، Supabase، Linear، Notion و Drive پروژه (جزئیات: `data/legacy/legacy_source_inventory.csv`).

## ۵. قواعد

- هیچ فایلی در این بسته «تحلیل/قضاوت» نیست؛ همه شمارش و واقعیت خام‌اند (فاز ۱). فاز ۲ فقط با دستور مالک.
- بازتولید: `python3 tools/build_final_mapping.py` و `python3 tools/build_link_graph.py` (از ریشهٔ مخزن با مسیرهای اصلی).
- صحت فایل‌ها: `sha256sum -c` با ستون `sha256` در `MANIFEST.csv`.

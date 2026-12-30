# واژه‌نامهٔ داده (Data Dictionary)

قواعد عمومی برای همهٔ خروجی‌های `data/site-audit/`.

## ۱. ستون‌های provenance — در هر ردیف، در هر فایل، اجباری

| ستون | معنا | مقادیر مجاز |
|---|---|---|
| `data_epoch` | دورهٔ داده | `legacy` (تاریخی/اسنپ‌شات) · `live` (جمع‌آوری امروز از سایت/GSC) · `mixed` (جدول عمداً شامل هر دو، با تفکیک در `validity`) |
| `source_system` | سامانه‌ای که داده از آن آمده | `GitHub-Repo`, `Supabase`, `Google Drive (Sheets|Docs)`, `Linear`, `Notion`, `live crawl`, `sitemap.xml`, `robots.txt`, `GSC`, `manual` — با جزئیات بعد از `·` |
| `source_detail` | مسیر فایل/جدول/شناسهٔ دقیق در آن سامانه | مسیر ریپو یا `project_ref.table` یا شناسهٔ فایل Drive |
| `collected_at` | زمان جمع‌آوری داده توسط ما (UTC، ISO‑8601) | مثال `2026-12-30T01:30:00Z` |
| `data_date` | زمان واقعیِ داده (نه زمان جمع‌آوری) | تاریخ ISO یا `unknown` — هرگز حدس زده نمی‌شود |
| `validity` | دامنهٔ اعتبار | `as_of_snapshot`, `dated_http_check`, `verified_now`, `supabase_verified_snapshot`, `stale_unknown`, `out_of_domain` |
| `notes` | توضیح آزاد کوتاه | — |

## ۲. رجیستری legacy (`legacy_live_registry_snapshot_2026-11-11.csv`)

| ستون | معنا |
|---|---|
| `record_key` | هویت رکورد: `<post_type>:<slug>` (یکتا) |
| `wp_id` | شناسهٔ پست در وردپرس (عدد یا `unknown`) |
| `url` | پیوند یکتای ثبت‌شده در اسنپ‌شات |
| `post_type` | `city` · `post` · `attraction` · `province` · `page` |
| `slug` / `title` | نامک و عنوان ثبت‌شده |
| `wp_status` | وضعیت وردپرس در اسنپ‌شات (`publish`/…) |
| `date_published`, `date_modified` | تاریخ‌های وردپرس |
| `word_count` | شمارش واژهٔ ذخیره‌شده در اسنپ‌شات |
| `h1_count` … `h6_count`, `heading_total` | تعداد تیترها در HTML ذخیره‌شده |
| `has_featured_image` | `yes`/`no` |
| `content_image_count` | تعداد تصویر داخل محتوا |
| `meta_count` | تعداد ردیف متای پست |
| `seo_title_present` / `seo_title_len` / `seo_desc_present` / `seo_desc_len` | حضور و طول عنوان/توضیح سئو (مقدار خام، بدون داوری) |
| `focus_keyword` | کلیدواژهٔ کانونی ثبت‌شده |
| `faq_count` | تعداد بلوک پرسش‌وپاسخ |
| `internal_link_count` / `external_link_count` | تعداد لینک در محتوا |
| `province_terms` | نام استان‌های اشاره‌شده در متن |
| `flags` | پرچم‌های ابزارهای قبلی — **میراثی، نه قضاوت فاز ۱** |
| `repo_match` | `identical` / `different` / `live_only` (تطبیق با نسخهٔ ریپو) |

> فیلد `author` وردپرس عمداً در خروجی نیست (قاعدهٔ PII).

## ۳. لینک‌چک (`legacy_link_checks_2026-12-11.csv`)

`url`, `http_status` (کد HTTP یا `no_response`), `final_url`, `redirected`, `content_type`, `tls_error` + provenance.
`http_status` هرگز بازنویسی نمی‌شود؛ اگر خزش زنده کد دیگری داد، در `diff/` مقایسه می‌شود نه جایگزین.

## ۴. موجودی زنده (`live/live_inventory.csv`)

ستون‌های کامل در `live/live_inventory_TEMPLATE.csv` و در docstring ابزار `crawl_site.py`.
نکات: `page_type` فقط دسته‌بندی ساختاری است (`home`, `city`, `province`, `attraction`, `guide`, `archive`, `page`, `app`, `sitemap`, `feed`)؛ `canonical_self` = `yes|no`؛ `schema_types` جدا‌شده با `|`؛ `robots_meta` متن خام.

## ۵. GSC (`live/gsc_*_TEMPLATE.csv`)

`date` (YYYY-MM-DD), `query` (برای تب Pages خالی), `page`, `country` (ISO‑3), `device` (`DESKTOP|MOBILE|TABLET`), `clicks`, `impressions`, `ctr`, `position`, `search_type` (`web|image|video|news`).
قواعد: بازهٔ تاریخ با `data_date` والد هم‌خوان باشد؛ صفرها حذف نشوند؛ ردیف‌های `(not set)` نگه داشته شوند.

## ۶. Mapping (`mapping/mapping_legacy_to_live.csv`)

| ستون | معنا |
|---|---|
| `mapping_id` | شناسهٔ ردیف (در بذر خالی است، در نسخهٔ نهایی پر می‌شود) |
| `match_key` | کلید تطبیق (slug + post_type، یا canonical نرمال‌شده) |
| `match_type` | `slug+post_type` · `canonical` · `redirect_chain` · `title_fuzzy` · `gsc_page` |
| `legacy_record_key`, `legacy_wp_id`, `legacy_url`, `legacy_source_system`, `legacy_data_date` | سمت legacy — **تغییرناپذیر** |
| `live_url`, `live_http_status`, `live_source_system`, `live_collected_at` | سمت live |
| `match_confidence` | `pending` · `high` · `medium` · `low` · `none` |
| `conflict_flag` | `no` · `url_changed` · `status_mismatch` · `missing_live` · `duplicate_live` |
| `notes` | توضیح |

## ۷. آنچه هرگز در داده نمی‌نویسیم

PII (نام/ایمیل/تلفن اشخاص)، رمز و توکن، نمرهٔ سئو در جدول‌های فاز ۱، توصیهٔ بهبود، و حدس دربارهٔ تاریخ داده.

## ۸. جدول‌های گزارش PDF مالک (`live/report_*.csv`)

همهٔ این جدول‌ها `data_epoch=live` دارند؛ `source_system` = «Google Drive PDF report «گزارش آماری و وضعیت سایت | sarzaminaryan.ir — 2026-12-30»»؛ `source_file` = `report_2026-12-30.pdf`؛ `collected_at = 2026-12-30`؛ `validity` = `as_reported` (مقدار مستقیماً از گزارش) یا `transcribed_from_report` (بخش متنی که ماشینی قابل استخراج نبود و دستی رونویسی شد).

| فایل | کلید اصلی | یادداشت |
|---|---|---|
| `report_meta.csv` | `report_title` | ملک GA4، بازه، منطقهٔ زمانی، روش اتصال GSC |
| `report_ga4_key_metrics.csv` | `metric` | سه برش: کل / بدون Direct / فقط Direct |
| `report_ga4_pages.csv` | `page_path` | `data_date` = `2026-12-24/2026-12-29` |
| `report_ga4_landing_pages.csv` | `landing_page_path` | `sessions` اول ستون‌هاست |
| `report_ga4_events.csv` | `event_name` | — |
| `report_ga4_cities.csv` / `report_ga4_countries.csv` | `city` / `country` | ردیف `(not set)` و ردیف خالی نگه داشته شد |
| `report_ga4_devices.csv` / `report_ga4_channels.csv` / `report_ga4_source_medium.csv` | `device_category` / `session_default_channel_group` / `source_medium` | — |
| `report_ga4_daily.csv` | `date` | ۶ روز |
| `report_ga4_browser_screen.csv` | `browser` + `screen_resolution` | — |
| `report_rankings_channel_device.csv` | `channel` + `device` | فقط مسیر `/rankings/` |
| `report_rankings_url_params.csv` | `rank` | ستون‌های عددی در لایهٔ متن PDF جابه‌جا می‌شوند ⇒ اعداد خام در `numbers_after_path` (با `numbers_count`) و پرچم در `notes` |
| `report_sitemap_child_counts.csv` | `sitemap_file` | ۸ نقشهٔ فرزند + ردیف `TOTAL` (۷۶۴) |
| `report_site_status_checks.csv` | `item` | `response_bytes` و `robots_meta` از متن گزارش استخراج شد |
| `report_gsc_email_metrics.csv` | `metric` (تکراری) | دو مقدار متفاوت برای کلیک ۲۸ روزه — عمداً هر دو نگه داشته شد |

فایل متنی خام: `live/report_2026-12-30_text.txt` (۱۵ صفحه، ۱۸٬۸۴۸ کاراکتر) و robots استخراج‌شده: `live/live_robots_txt_from_report_2026-12-30.txt`.

## ۹. جدول‌های نسخهٔ کلین‌شدهٔ گزارش (`live/report_v2_*.csv`)

همه با `data_epoch=live`، `source_system` = «… PDF report v2 (cleaned) …»، `source_file=report_2026-12-30_v2.pdf`، `collected_at=2026-12-30`، `data_date=2026-12-24..2026-12-29`.

| فایل | کلید | یادداشت |
|---|---|---|
| `report_v2_meta.csv` | `variant` | هویت فایل کلین‌شده + تفاوت با v1 |
| `report_v2_clean_summary.csv` | `row_order` | ۴ ستون: `whole_site` · `suspicious_direct_desktop` · `clean_traffic` · `clean_share`. برچسب‌های فارسی در PDF گلیف نمایشی‌اند؛ `metric_key` بر اساس **ترتیب چاپ** تعیین شده و در ستون `metric_key_source` ثبت است |
| `report_v2_clean_daily.csv` | `date` | ۴ گروه ستون: نشست/بازدید (کل، مشکوک، تمیز، سهم) + تعامل و مدت تمیز |
| `report_v2_clean_channels.csv` | `session_default_channel_group` | مقدار `Direct (mobile/tablet)` عیناً از گزارش |
| `report_v2_clean_devices.csv` | `device_category` | — |
| `report_v2_clean_pages.csv` | `page_path` | ۲۰ سطر برش نمایشی |
| `report_v2_qc.csv` | `check` | فقط جمع‌زدن سطرها و مقایسه با عدد گزارش؛ `status` = `equal` / `differs_needs_review` / `partial_table_as_printed` |
| `diff/report_v1_vs_v2.csv` | `check` | مقایسهٔ دو نسخه (`data_epoch=live`, `validity=comparison_of_two_report_variants`) |

## ۱۰. گراف لینک داخلی (`live/live_link_edges.csv`، `live/live_link_graph_nodes.csv`)

**یال‌ها (`live_link_edges.csv`)** — یک ردیف به‌ازای (مبدأ، مقصد، `rel`، ناحیه)؛ تولید: `crawl_site.py` (پارت‌های `live_link_edges.<part>.csv`) → ادغام با `build_link_graph.py`.

| ستون | معنا |
|---|---|
| `source_url` | صفحهٔ مبدأ (از جهان خزش) |
| `target_url` | مقصد همان‌طور که در HTML بود (نرمال‌شده به URL مطلق) |
| `rel` | مقدار `rel` لنگر (مثلاً `nofollow`؛ خالی = معمولی) |
| `region` | نزدیک‌ترین عنصر محیطی: `nav` / `header` / `footer` / `aside` / `main` / `article` / `body` |
| `anchor_text` | متن لنگر اولین نمونه (تا ۸۰ نویسه) |
| `count` | تعداد تکرار همین (مبدأ، مقصد، rel، ناحیه) در صفحه |
| `self_link` | `yes` اگر مقصد = مبدأ |
| provenance | `data_epoch=live`، `source_system`، `collected_at`، `data_date` |

**گره‌ها (`live_link_graph_nodes.csv`)** — یک ردیف به‌ازای هر URL که یا خزیده شده یا مقصد لینک است.

| ستون | معنا |
|---|---|
| `crawled` | `yes` (در جهان seed+sitemap) / `second_pass` (در گذر دوم فقط وضعیت گرفته شد) / `no` |
| `in_sitemap`, `http_status`, `final_url`, `page_type` | از موجودی خزش |
| `out_links_total/body/follow`, `out_unique_targets` | درجهٔ خروجی (کل / فقط ناحیه‌های غیر nav-header-footer-aside / بدون nofollow) |
| `in_links_total/body/follow`, `in_unique_pages`, `in_unique_pages_body` | درجهٔ ورودی (بدون خودارجاع) |
| `link_depth_from_home` | کمینهٔ تعداد گام از `/` روی یال‌های follow (خالی = دست‌نیافتنی) |
| `no_inbound`, `no_inbound_body` | پرچم‌های شمارشی (بدون قضاوت) |
| `top_anchor_text`, `distinct_anchor_texts` | پرتکرارترین متن لنگر ورودی و تعداد متن‌های متمایز |

**فایل‌های کمکی:** `live_link_graph_stats.csv` (metric,value) · `live_link_targets_unknown.txt` (مقصدهای خارج از جهان که هنوز وضعیت ندارند) · `pass2_urls.txt` / `retry_urls_g.txt` (ورودی‌های `--urls-file`).

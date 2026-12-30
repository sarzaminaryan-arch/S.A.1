# فاز ۱ — استخراج گزارش آماری PDF (Drive، ۲۰۲۶-۱۲-۳۰)

**فایل مبدأ:** «گزارش آماری و وضعیت سایت | sarzaminaryan.ir — 2026-12-30.pdf» · ۱۵ صفحه · ۱۳۲KB
**شناسهٔ Drive:** `19gvoX3JNoARAbBVIISJGk-IDjCU78CfA` (همان پوشهٔ «اسکرین صفحات سایت برای انالیز»)
**ابزار:** `python3 tools/site-audit/ingest_pdf_report.py` (نیازمند `pypdf`)

## ۱. این گزارش چیست

گزارش تولیدشده توسط مالک (خارج از این محیط) که **GA4** را از API خوانده و **Search Console** را از ایمیل‌های Gmail استخراج کرده است. خودِ گزارش تصریح می‌کند: «Search Console API وصل نبود؛ داده از ایمیل‌های Search Console در Gmail».

| مشخصه | مقدار |
|---|---|
| ملک GA4 | `properties/570202014 — Sarzaminaryan.ir` (**منبع تازه‌ای که تا امروز در فهرست منابع نبود**) |
| بازهٔ دادهٔ GA4 | ۲۰۲۶-۱۲-۲۴ تا ۲۰۲۶-۱۲-۲۹ (۶ روز) |
| منطقهٔ زمانی | Europe/Berlin |
| دادهٔ GSC | خلاصهٔ ایمیل‌های Search Console تا ۲۰۲۶-۱۲-۲۷ + یک عدد کلیک ۲۸ روزه |

## ۲. خروجی‌ها (۱۶ جدول + متن خام)

| فایل | سطر | محتوا |
|---|---|---|
| `live/report_meta.csv` | ۱ | هویت گزارش، ملک GA4، بازه، روش استخراج |
| `live/report_ga4_key_metrics.csv` | ۲۳ | شاخص‌های کلیدی صفحهٔ ۱ (کل / بدون Direct / فقط Direct) |
| `live/report_ga4_pages.csv` | ۳۱ | صفحه‌ها: بازدید/کاربر/نشست/نشست متعامل/مدت |
| `live/report_ga4_events.csv` | ۹ | رویدادها (page_view 3,694 · session_start 2,843 · first_visit 2,749 · …) |
| `live/report_ga4_cities.csv` | ۲۵ | شهرها (Tehran 258 نشست · Frankfurt am Main 191 · …) |
| `live/report_ga4_devices.csv` | ۳ | desktop / mobile / tablet |
| `live/report_ga4_channels.csv` | ۵ | Direct 1,773 · Organic Search 819 · Unassigned 28 · AI Assistant 24 · Referral 11 |
| `live/report_ga4_countries.csv` | ۲۵ | کشورها (Iran 904 نشست · US 467 · DE 236 · …) |
| `live/report_ga4_daily.csv` | ۶ | روزانه ۱۲/۲۴ تا ۱۲/۲۹ |
| `live/report_ga4_source_medium.csv` | ۸ | google/organic · chatgpt.com/ai-assistant · bing/organic · zarebin.ir/referral · perplexity · … |
| `live/report_rankings_channel_device.csv` | ۶ | `/rankings/` به تفکیک کانال×دستگاه (Direct/desktop 1,667 نشست) |
| `live/report_ga4_browser_screen.csv` | ۶ | e.g. Chrome/Macintosh 375x812 → 680 نشست |
| `live/report_rankings_url_params.csv` | ۵۰ | ۵۰ URL پارامتری `/rankings/?county=…&indicator=…` |
| `live/report_ga4_landing_pages.csv` | ۲۵ | لندینگ‌پیج‌ها (سشن/کاربر/متعامل/بازدید/نرخ/مدت) |
| `live/report_sitemap_child_counts.csv` | ۹ | شمار URL هر ۸ نقشهٔ فرزند + TOTAL |
| `live/report_site_status_checks.csv` | ۱۲ | robots/llms/sitemap و ۹ URL نمونه با وضعیت و robots meta |
| `live/report_gsc_email_metrics.csv` | ۸ | اعداد استخراج‌شده از ایمیل‌های GSC |
| `live/live_robots_txt_from_report_2026-12-30.txt` | — | robots.txt چاپ‌شده در گزارش (۵۸۵ کاراکتر) |
| `live/report_2026-12-30_text.txt` | ۱۵ صفحه | متن خام استخراج‌شده (قابل بازبینی) |

همهٔ جدول‌ها ستون‌های `data_epoch=live`، `source_system`، `source_file`، `collected_at`، `data_date`، `validity` دارند.

## ۳. کنترل کیفیت

| بررسی | نتیجه |
|---|---|
| جمع `page_view` در جدول رویدادها | ۳٬۶۹۴ = عدد «بازدید صفحه» در صفحهٔ ۱ ✅ |
| جمع `sessions` کانال‌ها | ۲٬۶۵۵ = «نشست‌ها (جمع کانال‌ها)» ✅ |
| جمع `sessions` دستگاه‌ها | ۱٬۷۹۳+۸۳۸+۹ = ۲٬۶۴۰ (≠ ۲٬۶۵۵) ⇒ اختلاف ۱۵ نشست، `needs-review` |
| جمع `sessions` روزانه | ۲٬۶۲۷ (≠ ۲٬۶۵۵) ⇒ اختلاف ۲۸، `needs-review` |
| جدول صفحه‌ها | فقط ۳۱ ردیف (جدول برش‌دار است، نه کامل) — جمع ۲٬۶۴۵ بازدید ≠ ۳٬۶۹۴ کل |
| جدول کشورها | Iran 904 + US 467 + … (برش نمایشی) |
| سطرهای خراب PDF | ۲ سطر که عدد اول به انتهای مسیر چسبیده بود ترمیم شد؛ ۰ ردیف ناقص باقی ماند |
| جدول ۵۰ URL پارامتری | ستون‌ها در لایهٔ متن PDF جابه‌جا می‌شوند ⇒ اعداد خام در ستون `numbers_after_path` با `numbers_count` و یادداشت ثبت شد (بدون حدس) |

## ۴. تناقض‌ها و یافته‌های تازه (ثبت‌شده، بدون رفع)

| # | موضوع | مقدار A | مقدار B | علامت |
|---|---|---|---|---|
| ۱ | تعداد جاذبه‌ها | نقشهٔ سایت: **۹۴** | wp-admin: ۴۹ · رجیستری legacy: ۳۹ · سند قدیمی: ۹۳ | `needs-review` |
| ۲ | مجموع URL نقشه‌های سایت | ۷۶۴ | — (تازه ثبت شد) | ثبت شد |
| ۳ | `llms.txt` | HTTP 200 · ۱٬۸۳۴ بایت · فعال | در منابع قبلی وجود نداشت | ثبت شد (دارایی تازه) |
| ۴ | کلیک GSC ۲۸ روزه | ۲٫۱K (صفحهٔ ۱) و ۱٫۲K (صفحهٔ ۱۰، ۲۰۲۶-۱۲-۲۴) | ۳٬۲۰۹ کلیک ۳ ماهه در export | پنجره‌های متفاوت — `needs-review` |
| ۵ | Page with redirect | ۵۳ (گزارش/ایمیل) | ۵۲ (export + رابط GSC) | `needs-review` |
| ۶ | robots.txt | نسخهٔ گزارش: `Disallow: /rankings/?*` و `/rankings/*/?*` برای `*`؛ برای Googlebot/Bingbot چهار `Allow` شامل `/rankings/*/` | نسخهٔ رونویسی اسکرین‌شات: `?$` و `?*` و بدون `/*/` | `needs-review` (نسخهٔ گزارش با Fetch واقعی ۲۰۰/۵۹۳B هم‌خوان است و مقدم است؛ هر دو فایل نگه داشته شد) |
| ۷ | نشست‌های GA4 | ۲٬۶۵۵ کل | ۲٬۶۴۰ (دستگاه) / ۲٬۶۲۷ (روزانه) | `needs-review` |
| ۸ | کانال Direct | ۱٬۷۷۳ نشست (۶۶٪) با نرخ پرش ۸۵٪ و مدت ۹٫۶s | Organic Search ۸۱۹ نشست با نرخ تعامل ۷۰٫۶٪ | واقعیت ثبت‌شده (بدون داوری) |

> نکتهٔ روشی: طبق قرارداد فاز ۱، این اعداد **تفسیر نمی‌شوند**؛ فقط با منبع، بازه و وضعیت اعتبار ثبت شده‌اند.

## ۵. PII

هیچ مورد PII در این گزارش نبود (ایمیل‌ها فقط به‌صورت «Search Console email» ذکر شده‌اند).

## ۶. منبع تازه در فهرست

`live/live_source_inventory.csv` یک ردیف گرفت: `SRC-PDF-REPORT` (وضعیت: available · epoch: live · پوشش: GA4 شش‌روزه + GSC ایمیلی).

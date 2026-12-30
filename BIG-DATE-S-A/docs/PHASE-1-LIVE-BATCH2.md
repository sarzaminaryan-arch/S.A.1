# فاز ۱-ج و ۱-ب (بخشی) — استخراج کامل درایو، اسکرین‌شات‌ها و داده‌های سرچ کنسول

**تاریخ:** ۲۰۲۶-۱۲-۳۰ · **منبع:** پوشهٔ Drive «اسکرین صفحات سایت برای انالیز» (`1XEdGgoJbkE9q7Fky7SijPx0oR_HuLDQr`)
**قاعده:** فقط جمع‌آوری و ثبت؛ هیچ نمره، تشخیص، اولویت یا پیشنهاد. هیچ ردیفی حذف یا بازنویسی نشد.

## ۱. چه چیزی استخراج شد

| دستهٔ منبع | تعداد فایل | خروجی نرمال‌شده | سطر |
|---|---|---|---|
| Performance on Search (تب‌های Chart/Queries/Pages/Countries/Devices/Search appearance/Filters) — ۳ نسخه با پنجرهٔ ۳ ماه و ۶ ماه | ۴ zip | `gsc_performance_Last_3_months_*.csv` (۶ فایل) + `gsc_performance_Last_6_months_*.csv` (۶ فایل) | ۱٬۰۰۰ صفحه و ۱٬۰۰۰ کوئری در هر پنجره + ۹۱/۹۴ روز نمودار + کشورها + دستگاه‌ها |
| Performance on Search — Generative AI Features | ۱ zip | `gsc_generative_ai_Last_3_months_*.csv` | ۱۵۳ صفحه + ۳۹ کشور + ۳ دستگاه + ۹۱ روز |
| Page indexing (Coverage) | ۱ zip | `gsc_indexing_all_known_pages_*.csv` | ۹ دلیل + ۸۶ روز نمودار |
| Page indexing — indexed URL lists (۳ برش: all known pages / wp-sitemap.xml / sitemap filter blank) | ۳ zip | `gsc_indexing_valid_*_table.csv` | ۵۸۹ + ۴۶۹ + ۱۲۰ |
| Page indexing — drilldowns (404 ×۲ برش، Discovered، Crawled) | ۴ zip | `gsc_indexing_drilldown_*_table.csv` | ۵۰ + ۱۴۷ + ۷ + نمودارها |
| Crawl stats (summary + By purpose/Discovery + Host status) | ۳ zip | `gsc_crawl_*.csv` | ۸۹ روز + ۹۹۹ درخواست آخر + توزیع‌ها + ۴ شاخص host status |
| Breadcrumbs | ۱ zip | `gsc_breadcrumbs_*.csv` | ۱۱۳ آیتم + ۸۹ روز |
| دو فایل CSV خالی («Latest links»، «More sample links») | ۲ فایل | `live_gsc_*_2026_12_30.csv` | ۰ (فقط سرستون) |
| اسکرین‌شات‌های wp-admin + GSC | ۲۵ تصویر JPG | `live_screenshots_index.csv` | ۲۵ |
| **جمع** | **۴۴ فایل** | **۵۵ جدول GSC + ۶ جدول واقعیت** | **۸٬۵۳۷ سطر دادهٔ GSC** |

## ۲. جدول‌های خروجی (نمونهٔ محتوا)

| فایل | محتوا |
|---|---|
| `live/live_screenshots_index.csv` | شناسهٔ Drive + نام + نوع صفحه + متن استخراج‌شده از هر ۲۵ تصویر |
| `live/live_wp_admin_snapshot.csv` | ۱۳ مورد: تعداد استان/شهرستان/دیدنی/راهنما، نسخهٔ پوسته، وضعیت WP Toolkit |
| `live/live_gsc_property_facts.csv` | ۱۰ مورد: مالکیت، کاربران، اتصال GA4، کنترل AI، تاریخ افزودن property |
| `live/live_gsc_headline_metrics.csv` | ۲۲ شاخص سرصفحهٔ GSC با پنجرهٔ زمانی هر کدام |
| `live/live_gsc_indexing_reasons.csv` | ۱۵ ردیف دلیل ایندکس‌نشدن (هم برای «همه صفحات» و هم برای «wp-sitemap») |
| `live/live_source_inventory.csv` | ۴ منبع زنده (GSC export، اسکرین‌شات، خزش، GSC API) |
| `live/live_robots_txt_2026-12-30.txt` | robots.txt زنده (رونویسی از اسکرین‌شات؛ GSC: ۵۹۳ بایت، Fetch ۲۰۲۶-۱۲-۲۹) |
| `live/live_sitemap_index_2026-12-30.txt` | ۸ نقشهٔ فرزند wp-sitemap |
| `live/live_gsc_source_files.csv` | فهرست ۱۹ فایل مبدأ با SHA-256، اعضای zip و خروجی‌ها |
| `live/live_gsc_outputs.csv` | نقشهٔ «هر خروجی ← چند سطر» |

## ۳. Mapping جدید: legacy ← GSC

`mapping/mapping_legacy_gsc_pages.csv` — ۶۲۲ ردیف legacy با ستون‌های GSC (`gsc_page_in_top1000`, `clicks`, `impressions`, `ctr`, `position`).

- **۴۳۲ از ۶۲۲** نشانی legacy در ۱٬۰۰۰ صفحهٔ اول GSC حاضرند (`match_confidence=high`).
- **۱۱۴** نشانی GSC در رجیستری legacy نیستند (محتوای منتشرشده بعد از ۲۰۲۶-۱۱-۱۱ یا نشانی‌های دیگر).
- سمت `live_url` عمداً خالی است تا خزش برسد؛ هیچ رکوردی بازنویسی نشد (`data_epoch=mixed` با تفکیک ستون‌ها).

## ۴. کنترل کیفیت و بررسی‌های تطابق

| بررسی | نتیجه |
|---|---|
| جمع کلیک‌های نمودار ۳ ماه | ۳٬۲۰۹ (در GSC: «3.21K» / «3,209») ✅ |
| جمع نمایش‌های نمودار ۳ ماه | ۲۲۳٬۸۵۲ (در GSC: «224K») ✅ |
| تعداد URL ایندکس‌شده در فایل «valid» | ۵۸۹ ردیف (در GSC: «589 indexed») ✅ |
| تعداد URL ایندکس‌شده در برش wp-sitemap | ۴۶۹ ردیف (در GSC: «469») ✅ |
| «Discovered – not indexed» در فایل و در UI | ۱۴۷ = ۱۴۷ ✅ |
| جمع کلیک جدول Pages | ۳٬۲۱۹ (≠ ۳٬۲۰۹ کل) — ناشی از گروه‌بندی GSC؛ `needs-review` ثبت شد |
| پنجرهٔ ۳ ماه و ۶ ماه | هر دو از ۲۰۲۶-۰۹-۲۹ (یا ۰۹-۲۶) شروع می‌شوند ⇒ دادهٔ GSC قبل از این تاریخ وجود ندارد |
| فایل‌های تکراری | ۲ نسخهٔ ۳ماههٔ Performance بایت‌به‌بایت یکسان؛ در `live_gsc_source_files.csv` ستون `duplicate_of` پر شده، هیچ نسخه‌ای دور ریخته نشد |

## ۵. تناقض‌های تازه (ثبت، بدون رفع)

| موضوع | مقدار A | مقدار B | علامت |
|---|---|---|---|
| جاذبه‌ها | رجیستری legacy: ۳۹ | wp-admin: ۴۹ | `needs-review` |
| شهرستان‌ها | رجیستری legacy: ۴۸۵ | wp-admin: ۴۸۳ | `needs-review` |
| راهنمای سفر | رجیستری legacy (در `post`): ۶۷ | wp-admin: ۶۸ | `needs-review` |
| نوشته‌ها | ۲۱ (ویجت) | ۲۰ («در یک نگاه») | `needs-review` |
| تاریخ افزودن property در GSC | ۲۰۲۶-۱۲-۱۶ | دادهٔ عملکرد از ۲۰۲۶-۰۹-۲۹ | `needs-review` |
| نسخهٔ پوستهٔ زنده | حافظهٔ پروژه: ۲٫۵۵٫۱۹ | اسکرین‌شات: ۲٫۵۵٫۴۰ (بازگشت به ۲٫۵۵٫۳۹) | ثبت شد ✅ (این یکی با شاهد مستقیم حل شد) |
| تعداد پست‌ها | `cm_posts` ۶۸۱ / db-truth ۶۷۴ / رجیستری ۶۲۲ / wp-admin ۲۱+۴۹+۳۱+۴۸۳+۴۹+۶۸ | — | `needs-review` |

## ۶. PII

تنها مورد PII: ایمیل مالک در صفحهٔ Users and permissions GSC — ماسک شد (`sa********@gmail.com`). نام کاربری سرویس‌اکانت (شناسهٔ فنی، نه شخص) نگه داشته شد چون برای دسترسی API لازم است.

## ۷. بازتولید

```bash
python3 tools/site-audit/ingest_gsc_exports.py     # فایل‌های خام → ۵۵ جدول GSC
python3 tools/site-audit/build_live_batch2.py      # ایندکس اسکرین‌شات‌ها، واقعیت‌های wp-admin/GSC، robots/sitemap، mapping
```
فایل‌های خام در `data/site-audit/live/_raw_gsc/` (۲۰۰ کیلوبایت) نگه داشته می‌شوند؛ تصاویر (۷ مگابایت) در گیت نیستند و شناسهٔ Drive در ایندکس ثبت شده است.

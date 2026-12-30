# درگاه جاری آنالیز و اجرای سئو

> **تحویل جدید:** [دلتای۲٫۵۵٫۴۵، هش، CI و نصب](PHASE-4-DELIVERY-2.55.45-2026-12-30.md)؛ [بدهی‌های پذیرفته‌شده](PHASE-4-DEFERRED-2026-12-30.md). نسخهٔ زنده هنوز۲٫۵۵٫۴۴ است؛ وضعیت‌های قدیمی پایین، سوابق پیش از تحویل‌اند.

- **فاز چهارم مجاز و آغازشده:** [پلن](PHASE-4-EXECUTION-2026-12-30.md)؛ [نتایج A2](PHASE-4-A2-2026-12-30.md)؛ [تصمیم B و پیش‌نویس C](PHASE-4-B-C-2026-12-30.md).
- **A2 🟢:** ۷۶۴/۷۶۴ پاسخ موفق، ۱۴۷/۱۴۷ ورودی کل صفحه و ۱۳۶ ورودی از wrapper متن؛ ۱۱ صف مطالعه، هشت پیوند صف backup/preview.
- **B 🟢:** حفظ سیاست صحیح صفحه‌بندی، بدون دلتای noindex عمومی. **C 🟡:** شش عنوان پیش‌نویس و ۲۰ نامزد Pages، اعمال نشده. **D 🔴:** export/زمان ۲۸روزه لازم است.
- بازتولید: `python3 tools/site-audit/rebuild_phase4.py`. محصول در این نشست تغییر/نصب نشد؛ کد نسخهٔ ۲٫۵۵٫۴۴ است. CI کامل پس از اصلاح گارد قدیمی هنوز در انتظار است.

## سوابق مرحلهٔ آماده‌سازی (تاریخی؛ وضعیت فعال نیست)

# آنالیز کل سایت — Sarzaminaryan.ir (فاز ۰ + شروع فاز ۱)

## وضعیت

| بخش | وضعیت | محل |
|---|---|---|
| فاز ۰ — دامنه/منابع/دسترسی | ✅ | `PHASE-0-scope-and-access.md` |
| فاز ۱-الف — Legacy (۵ منبع) | ✅ | `data/site-audit/legacy/` (۸ فایل، ~۷۵۰ KB) |
| فاز ۱-ب — Live crawl | ⏳ منتظر اجرا روی ماشین مالک | `tools/site-audit/crawl_site.py` → `data/site-audit/live/` |
| فاز ۱-ج — GSC + درایو + اسکرین‌شات | ✅ استخراج شد (۲۰۲۶-۱۲-۳۰) | `data/site-audit/live/` (۵۵ جدول GSC + ۶ جدول واقعیت) |
| فاز ۱-ج — گزارش PDF مالک (GA4 + وضعیت سایت) | ✅ استخراج شد (۲۰۲۶-۱۲-۳۰) | `live/report_*.csv` (۱۷ فایل) + `live/report_2026-12-30_text.txt` |
| فاز ۱-ج — نسخهٔ کلین‌شدهٔ همان گزارش (v2) | ✅ استخراج شد (۲۰۲۶-۱۲-۳۰) | `live/report_v2_*.csv` (۶ فایل) + `live/report_v2_qc.csv` + `diff/report_v1_vs_v2.csv` |
| فاز ۱-ج — GSC از API | 🟡 اختیاری (G-11/G-14) | `tools/site-audit/fetch_gsc_api.py` (ساخته نشده) |
| فاز ۱-د — Mapping/Diff | 🟡 بذر legacy (۶۲۲) + نگاشت GSC (۶۲۲، ۴۳۲ تطبیق) | `mapping/mapping_legacy_to_live_seed.csv`، `mapping/mapping_legacy_gsc_pages.csv` |
| فاز ۲ / ۳ | ⛔ شروع نشده (طبق دستور) | — |

## سند‌ها

| فایل | محتوا |
|---|---|
| `ROADMAP-0-100.md` | رودمپ کامل ۴ فاز، جدول ورودی/خروجی/معیار پایان، قواعد سخت، مسیر پوشه‌ها |
| `PHASE-0-scope-and-access.md` | محدوده، ۹ منبع، ماتریس دسترسی، محدودیت‌ها، تعریف legacy/live/mixed |
| `PHASE-1-collection-plan.md` | ترتیب ۹ دسته (B1–B9)، روش تفکیک، کنترل کیفیت |
| `DATA-DICTIONARY.md` | تعریف همهٔ ستون‌ها، مقادیر مجاز، قواعد provenance |
| `DATA-GAPS.md` | ۱۰ شکاف + دستور دقیق اجرای خزنده + روش export از GSC |
| `LEGACY-QUALITY.md` | تناقض‌های عددی، تاریخ نامشخص، پرچم‌ها، پیشنهاد Pruning (اجرا نشده)، تناقض legacy↔live |
| `PHASE-1-LIVE-BATCH2.md` | استخراج ۴۴ فایل Drive (GSC + اسکرین‌شات)، جدول‌های خروجی، کنترل کیفیت، تناقض‌ها |
| `PHASE-1-REPORT-2026-12-30.md` | استخراج گزارش PDF مالک (GA4 شش‌روزه + وضعیت سایت + نقشه‌ها)، ۱۷ فایل، کنترل کیفیت، ۸ تناقض ثبت‌شده |
| `PHASE-1-REPORT-2026-12-30-v2.md` | نسخهٔ کلین‌شدهٔ گزارش: بخش تازهٔ «ترافیک تمیز» (صفحهٔ ۱۶)، ۶ جدول، QC جمع‌ها، ۶ تناقض |
| **`HANDOFF-2026-12-30.md`** | **نقطهٔ شروع برای نشست جدید:** درخواست اولیه، وضعیت فازها، اعداد کلیدی، تناقض‌ها، شکاف G-01 + سه راه‌حل، لینک‌ها، متن آمادهٔ ادامه، لینک پوشهٔ Drive تحویل |

## داده‌ها (`data/site-audit/`)

| فایل | سطر | epoch | منبع |
|---|---|---|---|
| `legacy/legacy_source_inventory.csv` | ۹ | legacy | repo + کانکتورها |
| `legacy/legacy_live_registry_snapshot_2026-11-11.csv` | ۶۲۲ | legacy | اسنپ‌شات وردپرس |
| `legacy/legacy_link_checks_2026-12-11.csv` | ۹۲۵ | legacy | `links-report.json` |
| `legacy/legacy_page_paths_2026-11-11.csv` | ۷ | legacy | `page-paths.txt` |
| `legacy/legacy_kpis_2026-12-11.csv` | ۵۰ | mixed | `db-truth.json` + `seo-audit.json` |
| `legacy/legacy_drive_sheets.csv` | ۱۱ | legacy | Google Sheets |
| `legacy/legacy_supabase_tables.csv` | ۱۱ | legacy | Supabase |
| `legacy/legacy_linear_notion.csv` | ۵ | legacy | Linear + Notion |
| `live/live_inventory_TEMPLATE.csv` | قالب | live | خزش |
| `live/gsc_query_page_TEMPLATE.csv` | قالب | live | GSC |
| `live/gsc_page_query_TEMPLATE.csv` | قالب | live | GSC |
| `mapping/mapping_legacy_to_live_seed.csv` | ۶۲۲ | mapping | legacy side only |
| `mapping/mapping_legacy_gsc_pages.csv` | ۶۲۲ | mixed | legacy × GSC (۴۳۲ تطبیق، ۱۱۴ URL تازه) |
| `live/gsc_*.csv` (۵۵ فایل) | ۸٬۵۳۷ | live | Google Search Console export |
| `live/live_screenshots_index.csv` | ۲۵ | live | اسکرین‌شات‌های wp-admin/GSC |
| `live/live_wp_admin_snapshot.csv` | ۱۳ | live | شمارش‌ها و نسخهٔ پوستهٔ زنده |
| `live/live_gsc_*.csv` (headline/property/reasons/source/outputs) | ۵۰ | live | واقعیت‌های GSC و فهرست فایل‌های مبدأ |
| `live/report_ga4_*.csv` (۹ فایل) | ۱۳۷ | live | GA4 شش‌روزه از گزارش PDF مالک (صفحه/رویداد/شهر/دستگاه/کانال/کشور/روزانه/منبع-واسط/لندینگ) |
| `live/report_rankings_*.csv` + `report_sitemap_child_counts.csv` + `report_site_status_checks.csv` + `report_gsc_email_metrics.csv` + `report_meta.csv` + `report_ga4_browser_screen.csv` + `report_ga4_key_metrics.csv` (۸ فایل) | ۱۱۵ | live | `/rankings/` تفکیکی، شمار نقشه‌های سایت، وضعیت ۱۲ URL، اعداد ایمیلی GSC، هویت گزارش |
| `live/report_v2_*.csv` (۶ فایل) + `live/report_v2_qc.csv` | ۵۴ | live | نسخهٔ کلین‌شده: خلاصه/روزانه/کانال/دستگاه/صفحهٔ ترافیک تمیز + کنترل جمع‌ها |
| `diff/report_v1_vs_v2.csv` | ۱۶ | diff | مقایسهٔ دو نسخهٔ گزارش (چه چیزی تازه شد، چه عددی تفاوت دارد) |
| `live/_raw_reports/report_2026-12-30.pdf` | ۱۵ صفحه | live | نسخهٔ خام v1 گزارش مالک (برای بازتولید) |
| `live/_raw_reports/report_2026-12-30_v2.pdf` | ۱۶ صفحه | live | نسخهٔ خام v2 (کلین‌شده) |

## بازتولید

```bash
python3 tools/site-audit/build_legacy_inventory.py                      # بازسازی legacy از فایل‌های موجود در ریپو
python3 tools/site-audit/crawl_site.py --max-pages 25 --delay 2        # اجرای آزمایشی خزنده (نیازمند دسترسی به دامنه)
python3 tools/site-audit/crawl_site.py --max-pages 0 --delay 1.5       # خزش کامل
```

## گام بعدی (نیازمند مالک)

1. **G-01 (تنها شکاف بزرگ):** اجرای `python3 tools/site-audit/crawl_site.py --max-pages 0 --delay 1.5` و ارسال ZIP.
2. G-05/G-06/G-04: تکمیل Linear/Notion/Docs.
3. G-11 (اختیاری): کلید سرویس‌اکانت GSC در GitHub Secrets برای دادهٔ کامل بدون سقف ۱۰۰۰ ردیف.

~~G-03~~ ✅ انجام شد (۲۰۲۶-۱۲-۳۰).

## تحویل نهایی این مرحله (۲۰۲۶-۱۲-۳۰)

- پوشهٔ Drive (عمومی/خواندنی): https://drive.google.com/drive/folders/1kYkiOCKmh8ppyVLeP9qIFxNUnlsIhR5k
- `SITE-AUDIT-2026-12-30.zip` — ۱۵۱ فایل: ۱۰ سند، ۸ فایل legacy، ۵۵ جدول GSC، ۱۴ جدول واقعیت، ۱۸ فایل گزارش v1، ۸ فایل گزارش v2، ۲ PDF خام، ۲۵ اسکرین‌شات، ۳ فایل mapping، ۱ diff، ۶ ابزار + `MANIFEST.csv`.

# آنالیز کل سایت — Sarzaminaryan.ir (فاز ۰ + شروع فاز ۱)

## وضعیت

| بخش | وضعیت | محل |
|---|---|---|
| فاز ۰ — دامنه/منابع/دسترسی | ✅ | `PHASE-0-scope-and-access.md` |
| فاز ۱-الف — Legacy (۵ منبع) | ✅ | `data/site-audit/legacy/` (۸ فایل، ~۷۵۰ KB) |
| فاز ۱-ب — Live crawl | ⏳ منتظر اجرا روی ماشین مالک | `tools/site-audit/crawl_site.py` → `data/site-audit/live/` |
| فاز ۱-ج — GSC | ⏳ منتظر فایل | `live/gsc_*_TEMPLATE.csv` |
| فاز ۱-د — Mapping/Diff | 🟡 بذر legacy آماده (۶۲۲ سطر) | `mapping/mapping_legacy_to_live_seed.csv` |
| فاز ۲ / ۳ | ⛔ شروع نشده (طبق دستور) | — |

## سند‌ها

| فایل | محتوا |
|---|---|
| `ROADMAP-0-100.md` | رودمپ کامل ۴ فاز، جدول ورودی/خروجی/معیار پایان، قواعد سخت، مسیر پوشه‌ها |
| `PHASE-0-scope-and-access.md` | محدوده، ۹ منبع، ماتریس دسترسی، محدودیت‌ها، تعریف legacy/live/mixed |
| `PHASE-1-collection-plan.md` | ترتیب ۹ دسته (B1–B9)، روش تفکیک، کنترل کیفیت |
| `DATA-DICTIONARY.md` | تعریف همهٔ ستون‌ها، مقادیر مجاز، قواعد provenance |
| `DATA-GAPS.md` | ۱۰ شکاف + دستور دقیق اجرای خزنده + روش export از GSC |
| `LEGACY-QUALITY.md` | تناقض‌های عددی، تاریخ نامشخص، پرچم‌ها، پیشنهاد Pruning (اجرا نشده) |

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

## بازتولید

```bash
python3 tools/site-audit/build_legacy_inventory.py                      # بازسازی legacy از فایل‌های موجود در ریپو
python3 tools/site-audit/crawl_site.py --max-pages 25 --delay 2        # اجرای آزمایشی خزنده (نیازمند دسترسی به دامنه)
python3 tools/site-audit/crawl_site.py --max-pages 0 --delay 1.5       # خزش کامل
```

## گام بعدی (نیازمند مالک)

1. **G-01:** اجرای خزنده و ارسال ZIP (`DATA-GAPS.md`).
2. **G-03:** خروجی CSV از Google Search Console.
3. اجازهٔ خواندن کامل Drive Docs، ایشوهای Linear و ردیف‌های Notion (G-04/G-05/G-06).

بدون موارد ۱ و ۳، فاز ۱ ناقص می‌ماند؛ فاز ۲/۳ آغاز نمی‌شود.

# فاز ۱ — نقشهٔ جمع‌آوری (بدون قضاوت)

**هدف:** ساختن تصویر کامل و قابل ردیابی از «چه چیزی امروز روی سایت هست» و «چه چیزی قبلاً ثبت شده بود»، بدون هیچ تفسیر یا پیشنهاد.

## ۱. ترتیب دسته‌ها (تحویل دسته‌به‌دسته)

| دسته | نام | منبع | خروجی | وضعیت |
|---|---|---|---|---|
| **B1** | موجودی منابع legacy | repo + کانکتورها | `legacy/legacy_source_inventory.csv` (۹ منبع) | ✅ تحویل‌شده |
| **B2** | رجیستری ۶۲۲ رکورد وردپرس | `live-articles.json` | `legacy/legacy_live_registry_snapshot_2026-11-11.csv` (۶۲۲ سطر، ۳۶ ستون) | ✅ تحویل‌شده |
| **B3** | لینک‌چک تاریخی | `links-report.json` | `legacy/legacy_link_checks_2026-12-11.csv` (۹۲۵ مقصد با کد HTTP) | ✅ تحویل‌شده |
| **B4** | شاخص‌های تأییدشدهٔ قبلی | `db-truth.json` + `seo-audit.json` | `legacy/legacy_kpis_2026-12-11.csv` (۵۰ شاخص) | ✅ تحویل‌شده |
| **B5** | منابع ابری تفکیک‌شده | Drive/Sheets/Docs، Supabase، Linear، Notion | `legacy_drive_sheets.csv`، `legacy_supabase_tables.csv`، `legacy_linear_notion.csv` | ✅ تحویل‌شده (Docs/Linear/Notion نمونه‌اند) |
| **B6** | موجودی زندهٔ صفحات | خزش `crawl_site.py` | `live/live_inventory.csv` + `live/site_tree.json` + `live/live_sitemaps.csv` + `live/live_robots.txt` | ✅ تحویل‌شده (۷۶۴/۷۶۴، همه 200، ۲۰۲۶-۱۲-۳۰) |
| **B7** | دادهٔ GSC | فایل مالک | `live/gsc_*.csv` (۵۵ جدول) | ✅ تحویل‌شده (export مالک) |
| **B8** | تطبیق و مقایسه | B2–B7 | `mapping/mapping_legacy_to_live.csv` (۶۲۲ سطر: ۵۵۱ high · ۶۷ medium · ۱ low · ۳ none) | ✅ تحویل‌شده (`build_final_mapping.py`) |
| **B9** | آمار بدون قضاوت + کیفیت داده | B1–B8 | `STATS-UNJUDGED.md` + `live/live_crawl_stats.csv` | ✅ تحویل‌شده (۲۰۲۶-۱۲-۳۰) |

## ۲. روش جداسازی legacy / live (اجباری)

1. **پوشهٔ جدا:** legacy فقط در `data/site-audit/legacy/`، live فقط در `data/site-audit/live/`. هیچ فایلی بین این دو جابه‌جا/ادغام نمی‌شود.
2. **ستون‌های اجباری در هر ردیف:** `data_epoch` (legacy|live|mixed) · `source_system` · `collected_at` (زمان جمع‌آوری، UTC) · `data_date` (زمان واقعی داده، یا `unknown`).
3. **سه ستون کمکی:** `validity` (اعتبار: `as_of_snapshot_unknown_live`، `dated_http_check_not_current`، `supabase_verified_snapshot`، …) و `source_detail` و `notes`.
4. **تطبیق فقط از راه Mapping:** `mapping/mapping_legacy_to_live_seed.csv` سمت legacy را دارد (۶۲۲ سطر، `match_confidence=pending`). سمت live وقتی خزش رسید پر می‌شود. هیچ ردیفی overwrite نمی‌شود.
5. **هویت رکورد legacy:** `record_key` (`<post_type>:<slug>`) + `wp_id`. هویت live: URL نرمال‌شده. کلید تطبیق: `slug` + `post_type` + (در صورت نیاز) canonical.
6. **در صورت تناقض:** هر دو مقدار می‌مانند؛ تناقض در `conflict_flag` Mapping و در `LEGACY-QUALITY.md` ثبت می‌شود.

## ۳. کنترل کیفیت هر دسته

- **یکتایی:** تعداد ردیف‌ها با تعداد رکورد منبع باید برابر باشد (B2: ۶۲۲=۶۲۲).
- **پوشش ستون‌ها:** هیچ ستون اجباری خالی نباشد؛ `unknown` مجاز است، خالی نه.
- **بازتولیدپذیری:** B2–B4 با `python3 tools/site-audit/build_legacy_inventory.py` بازتولید می‌شوند (اثر انگشت فایل‌ها در پیام تحویل).
- **حسابرسی نمونه:** ۱۰ ردیف تصادفی از B2 با فایل منبع مقایسه شد (slug/عنوان/تعداد واژه).
- **حد بیکاری:** هیچ عددی از حافظه/گزارش قبلی نقل نمی‌شود؛ هر عدد از فایل یا کوئری همان لحظه آمده است.

## ۴. آماری که در پایان فاز ۱ تولید می‌شود (بدون قضاوت)

تعداد صفحات به تفکیک: `page_type`، `post_type`، زبان، `http_status`، عمق، منبع کشف، epoch · توزیع تعداد تیترها (h1–h6) · حضور/طول متا · تعداد لینک داخلی/خارجی · انواع schema · تصاویر و `alt` · وضعیت canonical و robots meta. (این جدول‌ها در B9 ساخته می‌شوند؛ هیچ‌کدام «خوب/بد» ارزیابی نمی‌شوند.)

## ۵. آنچه عمداً انجام نمی‌شود

- هیچ تشخیص خطا، اولویت‌بندی، پیشنهاد بهبود، نمرهٔ سئو یا مقایسهٔ کیفی.
- هیچ حذف/آرشیو داده بدون تأیید مالک.
- هیچ تغییری روی سایت زنده، وردپرس، Drive یا Supabase.

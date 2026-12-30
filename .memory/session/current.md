# نشست جاری — ۲۰۲۶-۱۲-۳۰

**هدف:** آنالیز صفر تا صد سایت `sarzaminaryan.ir`؛ فقط فاز ۰ و شروع فاز ۱ (جمع‌آوری، بدون قضاوت).
**شاخه:** `arena/5c9c7631-s-a-1`

## انجام‌شده
- فاز ۰ کامل + فاز ۱-الف (legacy: ۸ فایل) + فاز ۱-ج (GSC/درایو/اسکرین‌شات: ۵۵ جدول) + **گزارش PDF مالک: ۱۷ جدول** + **نسخهٔ کلین‌شدهٔ گزارش: ۶ جدول + QC + diff**.
- ابزارها: `build_legacy_inventory.py`، `crawl_site.py`، `ingest_gsc_exports.py`، `build_live_batch2.py`، `ingest_pdf_report.py`، `ingest_pdf_report_v2.py`.
- اسناد: `ROADMAP-0-100`، `PHASE-0`، `PHASE-1-collection-plan`، `PHASE-1-LIVE-BATCH2`، `PHASE-1-REPORT-2026-12-30`، `PHASE-1-REPORT-2026-12-30-v2`، `DATA-DICTIONARY`، `DATA-GAPS`، `LEGACY-QUALITY`، `README`.

## تحویل
- پوشهٔ Drive: https://drive.google.com/drive/folders/1kYkiOCKmh8ppyVLeP9qIFxNUnlsIhR5k (HANDOFF + zip ۱۵۱ فایل + MANIFEST)
- سند ادامه در مخزن: `docs/site-analysis/HANDOFF-2026-12-30.md`

## منتظر مالک
- G-01 خزش HTML (تنها شکاف بزرگ) · G-13 تاریخچهٔ بلندمدت GA4 · G-14/G-11 دادهٔ GSC از API.

## قواعد فعال
- فاز ۱ = فقط جمع‌آوری؛ بدون نمره/تشخیص/پیشنهاد. فاز ۲ شروع نمی‌شود.
- legacy و live هرگز ادغام نمی‌شوند؛ فقط mapping.
- هیچ حذفی بدون log + خلاصه + تأیید مالک (soft delete).

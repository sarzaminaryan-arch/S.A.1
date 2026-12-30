# نشست جاری — ۲۰۲۶-۱۲-۳۰

**هدف:** آنالیز صفر تا صد سایت `sarzaminaryan.ir`؛ فقط فاز ۰ و شروع فاز ۱ (جمع‌آوری، بدون قضاوت).
**شاخه:** `arena/5c9c7631-s-a-1`

## انجام‌شده
- ۶ سند فاز ۰/۱ در `docs/site-analysis/`.
- ۸ فایل دادهٔ legacy در `data/site-audit/legacy/` + قالب‌های live + بذر mapping ۶۲۲ سطری.
- دو ابزار: `build_legacy_inventory.py`، `crawl_site.py`.

## منتظر مالک
- G-01 ZIP خروجی خزنده · G-03 CSV سرچ کنسول · اجازهٔ خواندن کامل Docs/Linear/Notion.

## قواعد فعال
- فاز ۱ = فقط جمع‌آوری؛ بدون نمره/تشخیص/پیشنهاد.
- legacy و live هرگز ادغام نمی‌شوند؛ فقط mapping.
- هیچ حذفی بدون log + خلاصه + تأیید مالک (soft delete).

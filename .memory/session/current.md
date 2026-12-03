# هدف نشست جاری — ۲۰۲۶-۱۲-۰۳ — تحویل موج w01

- تکمیل بازنویسی، راستی‌آزمایی ۱۴۰۴–۱۴۰۵، ساخت، فیلتر PASS و بسته‌بندی ZIP برای هر ۱۰ شهرستان موج `w01`: `tehran`, `mashhad`, `isfahan-city`, `karaj`, `shiraz`, `tabriz`, `ahvaz`, `qom`, `kermanshah`, `urmia`.
- وضعیت: هر ۱۰ شهرستان `w01` در `tools/wp-agent/outbox/20261117-replace-*/` و `tools/wp-agent/outbox/zips/w01/` تولید و با/بدون `--corpus` PASS شدند؛ همپوشانی متقاطع ۸واژه‌ای بین ۱۰ فایل = ۰؛ `wave_report.py` و `county_waves.py` روی **۱۰ از ۴۸۳** به‌روز شدند.
- قدم بعد: بررسی `build-gates.yml`، انتشار Release `county-wave-w01` و ورود ZIPها در پیشخوان توسط مالک؛ موج بعدی صف `w02` (رشت تا زنجان). هیچ نوشتن زنده‌ای به سایت انجام نشد.

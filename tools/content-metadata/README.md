# راهنمای اجرای نشستهای آینده — برنامهٔ متادیتای لایهای

> **اول بخوان:** [`docs/live-site/content-metadata-pipeline-plan.md`](../../docs/live-site/content-metadata-pipeline-plan.md)
> **بعد بخوان:** `program-state.json` — تکمنبع وضعیت لحظهای بین نشستها.

## ترتیب ثابت هر نشست

1. `SESSION-STATE.md` → `.memory/wiki/hot.md` → `.memory/wiki/roadmap.md` → `AGENTS.md` → `program-state.json`.
2. لایهٔ `active_layer` و فاز `phase` را از state بگیر؛ هیچ لایهای را جلو نزن.
3. اگر فاز `extract` است، **از روی رانر GitHub اجرا کن** (سندباکس به سایت دسترسی ندارد):
   - Actions → **Content metadata extract** → Run workflow؛ `layer` و `post_type` را بده. پیش‌فرض‌ها: `post_type` خالی = همه، `prefix` خالی، `keep_raw=false`.
   - همین گردش‌کار اول تست آفلاین `test_extract.py` (سرور جعلی ۲۰۵ ردیفی) را می‌زند، بعد `GET /status` و بعد صفحه‌به‌صفحهٔ `/export?per_page=100`.
   - خروجی `snapshots/<L>-<date>.csv` + `runs/<L>-<date>.json` داخل **artifact** همان اجرا (۳۰ روز) است و در گیت ignore می‌شود.
   - اگر یک دسته بیش از ۳۰۰ ردیف شد، دو اجرا با `prefix` جدا (`province`، `part2`) بگیر.
   - معادل محلی: `SA_SITE_URL=… SA_USER=… SA_APP_PASSWORD=… python3 tools/content-metadata/extract.py --layer L2` (همان سه Secret گردش‌کار `wp-agent`).
4. CSV artifact را دانلود کن و در تب لایهٔ همان Sheet، در بازه‌های ۱۲۰ ردیفی، `paste` کن؛ فایل خام ۳ MBای را تکراری کامیت نکن.
5. در Google Sheets حتماً بازههای ۱۲۰ ردیفی بخوان/بنویس (`A1:L120`, `A121:L240`, …) تا وسط JSON بریده نشود.
6. فقط ستون `J=new_value` و `K=status` آزادند؛ `A:I` و `M:Q` محافظتشده.
7. پیش از `apply`: `POST /preview` → بررسی diff → تأیید مالک → پشتیبان → `apply` ≤۵۰ ردیف → `verify` → `cache-purge` → probe HTML.
8. در پایان نشست، `program-state.json` + چهار فایل حافظه (`SESSION-STATE.md`, `hot.md`, `roadmap.md`, `log.md`) + Linear/Notion را همزمان بهروز کن.

## ساختار پیشنهادی پوشهها

```
tools/content-metadata/
├── README.md              ← این فایل
├── program-state.json     ← وضعیت ماشینی
├── snapshots/             ← CSV/JSONL کوچک و نسخهپذیر هر لایه
├── runs/                  ← نتیجهٔ dry-run / apply / verify هر بچ
└── schemas/               ← تعریف ستونها و issue_codeها
```

## یادآوری تلهها

- `google_sheets:get_values` روی >۱۵۰ ردیف وسط خروجی را میبُرد.
- پارامترها در کانکتورها حتماً داخل `{"input": {...}}` و فیلدهای بیکار `null` باشند.
- `per_page` وردپرس حداکثر ۱۰۰ است؛ `per_page=101` → ۴۰۰.
- `200 OK` وردپرس اثبات ذخیرهٔ متا نیست؛ حتماً دوباره بخوان.
- منبع سئو `sa_*` است؛ به `rank_math_*` ننویس.
- `county-waves.json` مال رودمپ ۳۴۶/۴۸۳ شهرستان است، نه ۶۲۲ رکورد کل سایت.

## پیش‌نیاز یک‌بارهٔ فاز ۱ (مالک)

| گزینه | کار مالک | نتیجه |
|---|---|---|
| **نصب افزونه** | دانلود `sa-content-metadata-0.1.0.zip` از [Release](https://github.com/sarzaminaryan-arch/S.A.1/releases/tag/content-metadata-v0.1.0) → پیشخوان → افزونه‌ها → افزودن → بارگذاری → فعال‌سازی | `GET /sa-meta/v1/status` برمی‌گردد |
| **اجرای گردش‌کار** | Actions → Content metadata extract → Run workflow | اگر افزونه فعال نباشد، `/status` = 404 و اجرا همان‌جا می‌ایستد |

- Secretهای لازم همان‌هایی هستند که `wp-agent` استفاده می‌کند: `SA_SITE_URL`, `SA_USER`, `SA_APP_PASSWORD` (تنظیمات → Secrets and variables → Actions).
- مسیر نصب دستی (`/wp-admin/plugin-install.php`) با کاربر مدیر انجام می‌شود؛ ایجنت به پیشخوان دسترسی ندارد.
- تا قبل از این پیش‌نیاز، هیچ لایه‌ای «استخراج» نمی‌شود؛ عمداً جلوی نصفه‌کاره‌شدن گرفته شده است.

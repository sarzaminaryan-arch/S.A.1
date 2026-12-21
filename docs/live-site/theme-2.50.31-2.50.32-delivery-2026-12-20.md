# گزارش تحویل و بازرسی 2.50.31 → 2.50.32 — ۲۰ دسامبر ۲۰۲۶

## این نسخه و هدف

- **2.50.31 — شاخص اصالت و دیرینگی تاریخی (فاز ۴)** (قبلاً نصب و تأیید شده).
- **2.50.32 — بازتنظیم عنوان و معرفی سایت** (بر اساس تأیید مالک): معرفی سایت از «دانشنامه سفر و شناخت ایران زمین» به سامانهٔ رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران — تگ‌لاین واحد `sa_home_tagline()`، H1 صفحهٔ نخست «رتبه‌بندی شهرها و استان‌های ایران»، زیرتیتر ۴۴ شاخص، متای صفحهٔ اول، متنهای فوتر، `llms.txt`، توضیح Organization و کلمات کلیدی (`<meta name="keywords">` سراسری + `keywords` JSON-LD).

## وضعیت انتشار

- **PR #513** (شاخهٔ `arena/ad72e434-s-a-1`) — تمام گیت‌های CI سبز (php-lint، phpunit، build-gates، release-workflow آماده). انتظار: ادغام = تریگر `sarzaminaryan-child-v2.50.32`.
- مبنای دلتا: **نسخهٔ نصب‌شدهٔ 2.50.31.** نصب فقط روی 2.50.31 (یا بعد) امن است؛ پیشنیازهای `2.50.30 → 2.50.31` نصب‌اند.
- Baseline: `tools/gp-release/baselines/2.50.32.json` — ۶۰۰ فایل.

## هنوز باز

1. ادغام PR #513 توسط مالک و چک کامل release workflow؛
2. اجرای دلتای `2.50.31 → 2.50.32` در مسیر `wp-content/themes/sa-gp-child/` و چک هنرمندی‌شدهٔ ۱۳ فایل؛
3. تأیید ظاهری پس از نصب؛
4. رصد `17/18 چرخه` لید/میزان فهرست‌شدن؛
5. بررسی بعدی بازرسی محتوا و پشتیبانی دادهٔ رسمی، آمار اجتماعی و اقتصادی.

## نتایج محلی (موتور درست، نتایج خوب)

- **php-wasm `php -l`** روی ۱۳ فایل تغییریافته: خروجی تمیز، exit 0.
- **`test-home-v232.php`** — PASS با تگ‌لاین/H1 جدید (۳۶+۱۰۰+۱۰۰).
- **`test-ai-visibility.php`** — PASS؛ **`test-og-card.php`** — PASS؛ **`test-rankings-lfs.php`** — PASS (۱۴۴).
- **`test-city-ctr-meta-v241.php`** — PASS؛ **`test-seo-cleanup-v240.php`** — PASS؛ **`test_v01_and_build.php`** — PASS (baseline ۶۰۰).
- **`fa_lint.py`** — PASS؛ **`prose_guard.py`** — PASS. فقط `test-rankings.php` با شکست شناخته‌شدهٔ محیط `share` (پیش از تغییر هم بود).
- **`tools/gp-release/build.py`** — با مجوز مالک با baseline تازه (`2.50.32.json`) اجرا شد؛ `theme.patch` با ۴ هانک نسخه هم‌تراز است.

## هنوز باز / نیاز به اقدام بعدی

1. اجرای دلتا روی نسخهٔ نصب‌شدهٔ `2.50.31` (۱۳ فایل، ۲۷۹٬۸۴۲ بایت) و چک هنرمندی‌شده؛
2. تأیید نهایی پس از نصب: عبارت‌های جدید در فرانت‌اند؛
3. رصد «۱۷/۱۸» چرخه؛
4. پاک‌سازی استتیک‌ها و رفع بازماندگان «۴۳ شاخص» (فقط اسناد تاریخی و محتوای قدیمی).

## دارایی‌های این تحویل

| فایل | Google Drive |
|---|---|
| `deliverables/sa-delta-2.50.31-to-2.50.32.zip` | [`1QIhpLddPRpHj8IiWfr0cg5QzxyEeFmj0`](https://drive.google.com/file/d/1QIhpLddPRpHj8IiWfr0cg5QzxyEeFmj0/view) — ۱۳ فایل، 279,842 B، SHA-256 `bfdfcf836000c9932974b77b5c21f728a0ab9e693d4dc9912343abb522d634f1` |
| `deliverables/sa-delta-2.50.31-to-2.50.32.zip.sha256` | [`18x6oaFNiflCHmCQuYZTOodWZgrmTYKrQ`](https://drive.google.com/file/d/18x6oaFNiflCHmCQuYZTOodWZgrmTYKrQ/view) |
| `deliverables/sa-gp-child-2.50.32.zip` | [`1fcDzThvsOlaG6WfKMmrelMTi3gd1sYBZ`](https://drive.google.com/file/d/1fcDzThvsOlaG6WfKMmrelMTi3gd1sYBZ/view) — 28,736,643 B، SHA-256 `10fa4113adcf8a379972390713881d1a9a91bbfa0dd1b2d28ecb05fe54806129` |
| `deliverables/sa-gp-child-2.50.32.zip.sha256` | [`1tRZLTjCYtLqgUxEno6PpO3OMY_H86mjJ`](https://drive.google.com/file/d/1tRZLTjCYtLqgUxEno6PpO3OMY_H86mjJ/view) |

همه در پوشهٔ تحویل‌ها: `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`. فایل‌ها/چک‌سام‌های تحویل‌های پیشین (2.50.30، 2.50.31) در پوشه‌های تحویل مالک باقی می‌مانند.

## روش نصب

- **دلتای پیشنهادی (از 2.50.31):** unzip → پوشاندن ۱۳ فایل روی `wp-content/themes/sa-gp-child/` → فهرست‌بندی مجدد در صورت وجود.
- **جایگزین:** نصب کامل ZIP 2.50.32 روی تم (فقط پوشهٔ تم را جایگزین کن).
- **نکتهٔ صریح:** به‌روزرسانی‌های مستقل فایل‌های `data/*.php` بین نسخهٔ نصب‌شده و هدف را **می‌پوشاند**؛ پس فقط بین نسخه‌های سازگار (2.50.31 → 2.50.32) اجرا کن.

## علائم خرابی (پیش از گزارش)

`php -l` روی `functions.php`، `header.php`، `front-page.php`، `inc/rankings.php` و `data/rankings-irangeo.php`؛ جایگزینی با فایل‌های ZIP کامل؛ مقایسه با baseline `tools/gp-release/baselines/2.50.32.json`.

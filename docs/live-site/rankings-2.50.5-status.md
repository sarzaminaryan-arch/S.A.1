# رتبه‌بندی نرخ بیکاری استان‌های ایران — نسخهٔ ۲.۵۰.۵ قالب زنده (۲۶ آذر ۱۴۰۵ / ۱۷ دسامبر ۲۰۲۶)

**وضعیت (۲۰۲۶-۱۲-۱۷):** **روی سایت زنده نصب و راستی‌آزمایی شد ✅ (فاز F16 بسته شد).** نسخهٔ زنده در پروب `wp-agent` (`tools/wp-agent/results/20261217-f16-rankings-2.50.5-probe.json`، اجرای `50084656466`) با `2.50.5` تأیید شد: CSV پاک (`4,142` B، بدون هشدار PHP 8.4 و بدون کش)، `<h1>` فارسی، نسبت‌دهی ODbL زیر نقشه، شمارش تهران `۲۱` با تک‌فاصله، `/rank/` با ۳۱۰ به `/rankings/`، بنر و چیپ صفحهٔ نخست فعال. تنها نکتهٔ باقی‌مانده هم‌پوشانی اولویت `wp_robots` (`noindex, follow, index` به‌دلیل اولویت ۱۰ در برابر ۲۰ در `inc/seo.php`) و درخواست مالک برای حذف تیتر محدود «نرخ بیکاری» است که در دلتای نهایی **`2.50.6`** (`docs/live-site/rankings-2.50.6-status.md`) بسته شدند.

## چه تغییراتی در `2.50.5` هست

1. **رفع خرابی خروجی CSV در PHP 8.4:** پارامتر صریح پنجم `''` در هر دو فراخوانی `fputcsv()` (`inc/rankings-lfs.php`) تا ۳۲ خط هشدار `Deprecated` درون فایل دانلودی چاپ نشود؛ افزودن `DONOTCACHEPAGE`، `litespeed_control_set_nocache` و هدر `X-Robots-Tag: noindex, nofollow`.
2. **اعمال کامل CSS و نمایش تمام‌عرض `/rankings/`:** افزودن `sa_rankings_template_include()` (الگوی `inc/dashboard.php`) برای برگه‌های خالی بدون قالب اختصاصی تا `template-rankings.php` اجرا شود؛ پوشش `.sa-rank-page.sa-rank-page--embed` در مسیر fallback `sa_rankings_page_content()`؛ اصلاح عرض ۳۶۰px (`min(9rem, 100%)` در کارت و `box-sizing: border-box` روی `textarea` گزارش).
3. **حفظ کادر جست‌وجو در جاوااسکریپت:** اصلاح `lfsSelect()` در `assets/js/rankings.js` تا هنگام نبودن کارت/پیام قبلی با `insertAdjacentHTML('afterend', html)` زیر `.sa-lfs__hero` درج شود (دیگر کادر جست‌وجو با `outerHTML` حذف نمی‌شود).
4. **عنوان `<h1>` فارسی:** `sa_rankings_filter_title()` روی `the_title` برای جایگزینی عنوان انگلیسی قدیمی `Rankings` با «رتبه‌بندی نرخ بیکاری استان‌های ایران» در حلقهٔ اصلی برگهٔ رتبه‌بندی.
5. **نسبت‌دهی ODbL روی نقشه:** افزودن خط «مرزهای نقشه: © مشارکت‌کنندگان OpenStreetMap (پروانهٔ ODbL).» در `sa_rankings_lfs_map_html()`، دورهٔ پویا در `aria-label`، و حذف فاصلهٔ تکراری پیش از جملهٔ هم‌رتبه‌ها.
6. **گارد `robots` برای فیلترها:** نشانی‌های دارای پارامترهای صریح `lfs`، `sa_lfs_csv`، `indicator`، `level`، `province`، `q`، `dir`، `rank_page`، `county` و `c1..c3`/`cdir` همگی `noindex, follow` می‌گیرند و نمای پاک `/rankings/` همچنان `index, follow` می‌ماند (`sa_rankings_request_args()` دست‌نخورده است).
7. **اصلاح شمارش `better` در تساوی‌ها:** کم‌کردن تعداد هم‌رتبه‌ها در PHP و payload JS (تهران/مازندران/خراسان جنوبی در رتبهٔ ۸: **۲۱** به‌جای ۲۳؛ آذربایجان شرقی/گیلان در رتبهٔ ۱۹: **۱۱** به‌جای ۱۲).
8. **بنر معرفی صفحهٔ نخست و پیوند در مسیرهای اصلی (F15):** افزودن `.sa-fp-rank-banner` بالای `front-page.php` (تک‌لنگره، HTML+CSS خالص بدون `<img>`، نمودار ۶ستونهٔ متحرک هم‌رنگ نقشه، خاموش در `prefers-reduced-motion: reduce`، سازگار با حالت تیره و عرض ۳۶۰px، صفر `!important`) و چیپ «رتبه‌بندی نرخ بیکاری استان‌ها» در کنار چیپ‌های «چهار مسیر اصلی» (تنها وقتی برگه منتشر و فعال است).
9. **اصلاح جزئی GP patch و CI:** حذف hunk قدیمی `placeholder` چسبیدهٔ `template-dashboard.php` از `tools/gp-release/theme.patch`، افزودن گاردهای رگرسیون به `tests/test-rankings-lfs.php` و اتصال آن به `.github/workflows/build-gates.yml`.

## تحویل

| فایل | شناسهٔ درایو | SHA-256 |
|---|---|---|
| `sa-delta-2.50.4-to-2.50.5.zip` (۲۵۰٬۳۱۹ بایت، ۱۰ فایل) | `1v7PFb2XO97dvOGA06NWEX4ciCh7g7xgN` | `98cd12b03bcd2bef1d0f0faf1fc9e6a55c0744fe5aa35a89ef9cd5da9e8504f4` |
| `sa-gp-child-2.50.5.zip` (۲۸٬۴۴۱٬۵۳۴ بایت، ۵۹۲ فایل — بازتولیدپذیر با `build.py`، در گیت ذخیره نمی‌شود) | — | `1657c304e6f8fbe6dbe26991fc4aa05d0f00aa4da3dd938255160eca3bd8c2cc` |

- **پوشهٔ درایو:** «رتبه بندی شهرهای ایران» (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`) — دسترسی خصوصی (`shared: false`).
- **MD5 دلتا:** `0ef085b6fe03588d2937290b702a0505` — اندازه (`250319` بایت)، MD5 و SHA-256 فایل بارگذاری‌شده در درایو با فایل محلی ۱۰۰٪ برابر است.
- **پیوند دانلود مستقیم:** `https://drive.google.com/uc?id=1v7PFb2XO97dvOGA06NWEX4ciCh7g7xgN&export=download`
- **پیوند مشاهده:** `https://drive.google.com/file/d/1v7PFb2XO97dvOGA06NWEX4ciCh7g7xgN/view`
- **۱۰ مسیر داخل دلتا (همگی ویرایش؛ ۵۸۲ فایل دیگر بایت‌به‌بایت یکسان با `2.50.4`):**
  - `CHANGELOG.md`
  - `assets/css/rankings.css`
  - `assets/home.css`
  - `assets/js/rankings.js`
  - `front-page.php`
  - `functions.php`
  - `inc/rankings-lfs.php`
  - `inc/rankings.php`
  - `style.css`
  - `template-dashboard.php`
- **مبنای دلتا `sa-gp-child 2.50.4` است** (روی سایت زنده نصب و در `50076331897` تأیید شده است).

## گام‌های نصب (مالک)

1. گرفتن پشتیبان تازه (فایل‌ها و پایگاه داده، مثلاً با UpdraftPlus).
2. دانلود `sa-delta-2.50.4-to-2.50.5.zip` از درایو و کپی کد SHA-256 بالا (`98cd12b03bcd2bef1d0f0faf1fc9e6a55c0744fe5aa35a89ef9cd5da9e8504f4`).
3. در پیشخوان وردپرس: **سرزمین آریان ← به‌روزرسانی پوسته** (نه «افزودن پوسته» و نه «ورود مقاله»). بستهٔ `sarzaminaryan-child-v2.50.5.zip` در GitHub Releases را **نصب نکنید** (آن بسته برای والد قدیمی `sarzaminaryan` است).
4. انتخاب فایل دلتا، وارد کردن کد SHA-256، بررسی فهرست ۱۰ فایل و تأیید نهایی.
5. **پاک‌سازی کش LiteSpeed (`Purge All`)** — به‌ویژه ضروری است چون خروجی CSV معیوبِ `2.50.4` قبلاً در LiteSpeed کش شده بود (`cache: hit`).
6. اعلام «نصب شد» تا کار فقط‌خواندنی آمادهٔ `tools/wp-agent/jobs/20261217-f16-rankings-2.50.5-probe.json` اجرا شود، نسخهٔ `2.50.5` و سلامت CSV/robots/بنر/نقشه تأیید گردد، و فازهای **F16** و **F17** بسته شوند.

**توصیهٔ امنیتی هاست (`V02`، جدا از قالب):** در پروب F13 مشخص شد روی PHP 8.4 هاست، `display_errors` فعال است و هشدارهای `Deprecated` مسیر فیزیکی سرور را چاپ می‌کنند. در فرصت مناسب از بخش Select PHP Version سی‌پنل یا `wp-config.php` (`WP_DEBUG_DISPLAY = false`) آن را خاموش کنید (چک‌لیست: `docs/ops/V02-PHP-ERROR-DISPLAY-CHECKLIST.md`). همچنین در ممیزی `fputcsv` دو فراخوانی قدیمیِ ۲آرگومانی در `inc/media-restore.php:1380,1393` (ابزار مدیریتی، بیرون از دامنهٔ عملیات ۰.۱) دیده شد که برای پیگیری جزئی بعدی ثبت می‌شود.

**بازگشت:** `SA_GP_Delta` آخرین پشتیبان فشردهٔ فایل‌های تغییرکرده را در پایگاه داده نگه می‌دارد (گزینهٔ بازگشت در همان صفحه). در صورت نیاز به بازگردانی کامل، از بستهٔ `sa-gp-child-2.50.4.zip` یا پشتیبان UpdraftPlus استفاده شود.

## راستی‌آزمایی انجام‌شده

- `node --check wp-content/themes/sarzaminaryan-child/assets/js/rankings.js` ✅
- `python3 tools/live-site/test_no_array_cast.py` ✅
- `python3 tools/gp-release/build.py` + `test_v01_and_build.py` ✅ (`592` فایل، تطابق دقیق با `baselines/2.50.5.json`).
- بررسی مستقل قرارداد `SA_GP_Delta`: قالب `sa-gp-delta/1`، تم `sa-gp-child`، ارتقای `2.50.4 → 2.50.5`، تطابق هر ۱۰ فایل با `baselines/2.50.4.json` و `baselines/2.50.5.json` و `file-0..9`، یکسان‌بودن ۵۸۲ فایل دیگر، حجم ZIP `250,319` B ≪ ۴ MiB، مجموع بازشدهٔ جدید `888,986` B ≪ ۶ MiB، رفع `placeholder` تکراری در `template-dashboard.php`، نبود `inc/github-updater.php`.
- CI روی PR #482 (اجرای `50078046548` و `50078046681`): `check-protected-files` ✅ و `Persian lint + county template + photo rules (offline)` ✅ (شامل `test-rankings-lfs.php`، `test-rankings.php`، `test-design-2026.php`، `test-home-v232.php`، `test-home-rails.php`، `test-dashboard-home.php`، `test-tarin-ha.php`، `test-heading-levels.php`، `test-seo-coord-archive-fixes.php` و `test_v01_and_build.py --require-php`).
- تطابق بارگذاری درایو: `size` (`250319`)، `md5Checksum` و `sha256Checksum` عیناً برابر فایل محلی.

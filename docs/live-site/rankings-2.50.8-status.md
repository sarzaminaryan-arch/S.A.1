# گزارش انتشار `sa-gp-child 2.50.8` — فاز `0-الف` (رتبه‌بندی و رفع انحراف `2.50.7`)

- **تاریخ انتشار و تأیید:** ۲۰۲۶-۱۲-۱۷ (ساخت و PR #488) · **۲۰۲۶-۱۲-۱۸ (نصب و تأیید زنده ✅)**
- **وضعیت:** **بسته و تأییدشده روی سایت زنده (`✅`)** — PR #488 در `9cd14ee2623fdeeffb605a41ad63211531735149` ادغام شد (`Build gates` `50175134993` و `Release child theme` `50175135155` سبز) و پس از نصب دستی توسط مالک با اجرای `wp-agent.yml` **`50263437344`** (نتیجه در کامیت **`a1146b3`**) تأیید شد.
- **پایهٔ کد:** `main` (`2.50.6`، `94c7308`) — شمارهٔ نسخهٔ `2.50.7` رها شد (`DEC-20261217-07` و `DEC-20261217-08`)
- **بستهٔ کامل:** `sa-gp-child-2.50.8.zip` — ۵۹۲ فایل — SHA-256 `f597cd231389c3a4e37ab6354c70e61262d9d5107cf5f95ea99f4a9ccef27098` — مبنا: `tools/gp-release/baselines/2.50.8.json`

## تصمیم‌های مستند به راهنمای گوگل و وردپرس (`DEC-20261217-08`)

1. **عدم افزودن مسیر `POST /sa-agent/v1/theme-delta` روی Application Passwords:** Application Password در وردپرس احراز هویت HTTP Basic با تمام سطح دسترسی کاربر است؛ افزودن مسیر آپلود/اجرای PHP هر نشت کلید را به RCE تبدیل می‌کند و خلاف اصل `DISALLOW_FILE_MODS` است. استقرار قالب از راه `SA_GP_Delta` (با بررسی SHA-256 و پشتیبان برگشت‌پذیر) حفظ می‌شود؛ مسیر استاندارد خودکار در صورت فعال‌شدن SSH هاست، `rsync` با کلید محدود `ed25519` روی شاخهٔ `main` است.
2. **سئوی `/rankings/` و اسکیمای `Dataset`:** نشانی‌های فیلترشده قابل خزش اما `noindex, follow` (همراه با `canonical` `/rankings/`) می‌مانند و در `robots.txt` بسته نمی‌شوند (طبق راهنمای گوگل، بستن در `robots.txt` مانع دیده شدن `noindex` می‌شود). اسکیمای `Dataset` JSON-LD (طبق به‌روزرسانی Google Search Central، ویژهٔ Google Dataset Search) صرفاً روی نشانی پاک `/rankings/` منتشر می‌شود.
3. **رفع یک‌ضرب انحراف `2.50.7`:** هر دو دلتای زیر با خروجی بایت‌به‌بایت یکسان (`592` فایل) ساخته شده‌اند؛ مبنای `2.50.7` هرگز در مخزن کامیت نشده است.

## تغییرات کد در `2.50.8`

| # | ایراد زنده | اصلاح انجام‌شده | فایل‌ها |
|---|---|---|---|
| ۱ | انحراف `2.50.7` (`ui-refresh.css` و ۲ الگو) | دلتای `2.50.7→2.50.8` با `new: null` هر ۳ فایل اضافی را پاک می‌کند و `functions.php`/`style.css` را به `2.50.8` می‌برد | `functions.php`, `style.css`, `tools/gp-release/` |
| ۲ | نبود `direction` روی ۱۴ شاخص سرشماری (بیکاری بالاتر برنده می‌شد) | `sa_rankings_indicator_direction()` + `direction: 'asc'` در `sa_rankings_data()` (بدون ویرایش دستی `data/rankings.php`) برای ۳ شاخص بیکاری + حالت `cdir='auto'` پیش‌فرض در مقایسه با برچسب `(کمتر = بهتر)` | `inc/rankings.php`, `tools/rankings/build_rankings.py`, `assets/css/rankings.css` |
| ۳ | دو سطر «نرخ بیکاری» بی‌برچسب دوره در `/province/*` | افزودن `(سرشماری ۱۳۹۵)` و `(تابستان ۱۴۰۴)` در جزئیات، `(۱۳۹۵)` روی کاشی، و به‌روزرسانی کیکر استان | `inc/rankings.php` |
| ۴ | تکرار جدول ۳۱ استان در `/rankings/` و قرارگیری LFS بالای فیلترها | `show_table` در `sa_rankings_table_html()`؛ در `/rankings/` پاک جدول فقط یک‌بار چاپ می‌شود؛ در نماهای فیلترشده/مقایسه ابتدا جدول/مقایسه می‌آید و LFS زیر آن | `template-rankings.php`, `inc/rankings.php` |
| ۵ | متن نادرست «۱۵ شاخص سرشماری ۱۳۹۵» | شمارش جداگانهٔ ۱۴ شاخص سرشماری + ۱ شاخص طرح آمارگیری نیروی کار (`تابستان ۱۴۰۴`) | `inc/rankings.php` |
| ۶ | نادیده‌گرفته‌شدن `?c2=isfahan` | فراخوانی `sa_rankings_dataset_slug()` در `sa_rankings_find_county()` (`isfahan` → `isfahan-city`) | `inc/rankings.php` |
| ۷ | ویرگول هزارگان در سال سرشماری `(۱٬۳۹۵)` | استفاده از `sa_fa_digits()` به‌جای `sa_2026_num()` | `single-province.php` |
| ۸ | نبود اسکیمای `Dataset` | `sa_rankings_dataset_schema()` روی `wp_head` (اولویت ۳۵)، فقط در نشانی پاک `/rankings/` | `inc/rankings.php` |

## بسته‌های دلتا (پوشهٔ درایو `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`)

- **پیشنهادی (نصب یک‌ضرب از زندهٔ `2.50.7` بدون نیاز به Restore):** `sa-delta-2.50.7-to-2.50.8.zip` — درایو [`1_5fMlLSyq2LWVtOdik2U-8Wscheg9wVL`](https://drive.google.com/file/d/1_5fMlLSyq2LWVtOdik2U-8Wscheg9wVL/view) — ۱۰ فایل (۷ ویرایش + حذف `assets/css/ui-refresh.css`، `patterns/sa-banner-community.php`، `patterns/sa-banner-explore.php`) — `233,908` بایت — SHA-256 `6016d82e8bffbe13a541fe23793849675b1433234fd191fffa805eeae599cccd` — MD5 `dc437421fa068ab5d6fc8004f52a7daf`
- **پشتیبان (اگر قبلاً Restore به `2.50.6` زده‌اید):** `sa-delta-2.50.6-to-2.50.8.zip` — درایو [`1GmgWzP7rsdz6LTahoNX35ysTOn7Nla44`](https://drive.google.com/file/d/1GmgWzP7rsdz6LTahoNX35ysTOn7Nla44/view) — ۷ فایل — `233,731` بایت — SHA-256 `68e17c8fbaee40eb1536775d32d1ea5c041f547da545a9c877fdf3973c50da56` — MD5 `61ec5a9c88b3bdbdf5a54bfc42bae3b2`

## راستی‌آزمایی زنده (`✅` — ۲۰۲۶-۱۲-۱۸)

- **اجرای `wp-agent.yml`:** **`50263437344`** (`tools/wp-agent/jobs/20261217-r0-verify-2.50.8.json` → `tools/wp-agent/results/20261217-r0-verify-2.50.8.json`، کامیت **`a1146b3`**) — وضعیت کل `ok: true`.
- **`ping`:** `ok: true`، `theme: "2.50.8"`، `can_write: true`، `can_theme: true`.
- **`cache-purge`:** `purged: "all"` (پاک‌سازی کامل LiteSpeed).
- **پروب ۱۴ نشانی (`14/14` مطابق انتظار):**
  - `sa-gp-child/style.css` ← `200` (`1,982` بایت، مطابق مبنای `2.50.8`).
  - سه فایل اضافی `2.50.7` (`assets/css/ui-refresh.css`، `patterns/sa-banner-community.php`، `patterns/sa-banner-explore.php`) ← هر سه **`404`** (حذف کامل).
  - `/rankings/` ← `200`، `index, follow`، `canonical` `/rankings/`، جدول تکی ۳۱ استان، و اسکیمای JSON-LD شامل `Dataset` و `DataDownload`.
  - هر ۴ نشانی فیلترشده/مقایسه (`?lfs=fars`، `?indicator=population`، `?level=county&indicator=unemployment_rate`، `?c1=tehran-city&c2=isfahan&c3=shiraz`) ← `200`، **`follow, noindex` خالص**، `canonical` `/rankings/`، و **بدون** `Dataset`/`DataDownload`.
  - `/rankings/?sa_lfs_csv=1` ← `200` (`4,142` بایت، بدون کش).
  - `/rank/` ← `301` به `/rankings/`.
  - `/province/fars/`، `/city/shiraz/`، `/` ← `200`، `index, follow`، تک `<h1>`.
- **بررسی دیداری/محتوایی زنده (`fetch_page`):**
  - `/rankings/`: جدول ۳۱ استان فقط یک‌بار نمایش داده شد؛ کارت‌های KPI و مقایسه زیر آن.
  - `/rankings/?c1=tehran-city&c2=isfahan&c3=shiraz`: جدول مقایسه بالای بخش LFS؛ `isfahan` ← `/city/isfahan-city/`؛ برچسب `(کمتر = بهتر)` روی نرخ‌های بیکاری؛ تهران برندهٔ بیکاری (`۱۲٪` رتبهٔ ۱۹۳ در برابر اصفهان `۱۳٪` رتبهٔ ۲۷۹ و شیراز `۱۲٪` رتبهٔ ۲۳۰؛ جمع `9/2/3`).
  - `/rankings/?level=county&indicator=population`: متن مقدمه دقیقاً «۱۴ شاخص سرشماری ۱۳۹۵ و ۱ شاخص طرح آمارگیری نیروی کار (تابستان ۱۴۰۴، ویژهٔ استان‌ها)» و جدول ۴۲۹ شهرستان در بالای صفحه.
  - `/province/fars/`: `۴٬۸۵۱٬۰۰۰ نفر (۱۳۹۵)` بدون ویرگول، کیکر ترکیبی، و تفکیک شفاف `نرخ بیکاری (سرشماری ۱۳۹۵)` (`۱۲٪`، ۱۰/۳۱) از `نرخ بیکاری (تابستان ۱۴۰۴)` (`۷٫۵٪`، ۱۶/۳۱).

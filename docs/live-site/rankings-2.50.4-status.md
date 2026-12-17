# رتبه‌بندی نرخ بیکاری استان‌های ایران — نسخهٔ ۲.۵۰.۴ قالب زنده (۲۶ آذر ۱۴۰۵ / ۱۷ دسامبر ۲۰۲۶)

**وضعیت (۲۰۲۶-۱۲-۱۷):** **دلتا ساخته، راستی‌آزمایی و در گوگل‌درایو بارگذاری شد — منتظر نصب دستی مالک از پیشخوان ⏳.** کد نسخهٔ `2.50.4` پیش‌تر با PR #475 (`386d20a`) روی `main` ادغام و در `Build gates` (`50050243267`) سبز شده است. عنوان سئوی برگهٔ `/rankings/` (شناسهٔ `8227`) نیز در فاز F11 (اجرای `50045309883`) به «رتبه‌بندی نرخ بیکاری استان‌های ایران» تغییر داده شد.

## ریشه‌یابی شکست F12 و تصحیح نسخهٔ زنده

- **چرا `theme-update` شکست خورد:** در اجرای `50048085610` (`20261217-f12-theme-2.50.4.json`)، مسیر `POST /sa-agent/v1/theme-update` با خطای `HTTP 500 sa_agent_no_updater` متوقف شد. علت طراحی عمدی بستهٔ GeneratePress است: `tools/gp-release/theme.patch` فایل `inc/github-updater.php` را بارگذاری نمی‌کند (چون ریلیز گیت‌هاب `sarzaminaryan-child-v2.50.4.zip` برای والد قدیمی `sarzaminaryan` است، نه `generatepress`). همچنین ماژول `tools/gp-release/files/inc/gp-delta.php` (`SA_GP_Delta`) فقط در محیط پیشخوان مدیر (`is_admin() && ! wp_doing_ajax()`) بار می‌شود و هیچ مسیر REST جایگزینی در `sa-agent/v1` ندارد.
- **نسخهٔ واقعیِ قالب فعال زنده (`2.50.3`، نه `2.46.1`):** گزارش قبلی که به اشتباه `2.46.1` ثبت شده بود مربوط به پوستهٔ قدیمی و غیرفعال `sarzaminaryan-child` بود. پوستهٔ فعال سایت با سه شاهد مستقل **`sa-gp-child 2.50.3`** تأیید شد:
  1. گام اول نتیجهٔ `tools/wp-agent/results/20261217-f12-theme-2.50.4.json` (`theme-mods`): `"stylesheet": "sa-gp-child"`، `"version": "2.50.3"`.
  2. واکشی مستقیم `https://sarzaminaryan.ir/wp-content/themes/sa-gp-child/style.css` (`Version: 2.50.3`، `Template: generatepress`).
  3. اسکرین‌شات پیشخوان وردپرس مالک در ۲۰۲۶-۱۲-۱۷ (پوستهٔ فعال: «سرزمین آریان — فرزند GeneratePress»، نگارش `2.50.3`).
  - بنابراین تأیید پیشین `TD-07` دقیق بوده است و مبنای درست دلتا `2.50.3` است.

## تحویل

| فایل | شناسهٔ درایو | SHA-256 |
|---|---|---|
| `sa-delta-2.50.3-to-2.50.4.zip` (۲۵۶٬۸۲۵ بایت، ۱۰ فایل) | `1WNL7gBjCd_EWRHh03_YkU1EK7hJClJpx` | `ed58d9eafe045bd1d71ea5eab3f99982503977dd11aa86aeacfb36e9a33b7a1a` |
| `sa-gp-child-2.50.4.zip` (۲۸٬۴۳۸٬۰۵۶ بایت، ۵۹۲ فایل — بازتولیدپذیر با `build.py`، در گیت ذخیره نمی‌شود) | — | `56fd310d21ff49e5ff450020fc5759f943276b0cca993301e482bdd8be7e7e8b` |

- **پوشهٔ درایو:** «رتبه بندی شهرهای ایران» (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`) — دسترسی خصوصی (`shared: false`، در مالکیت حساب متصل فعلی). *(تذکر: پوشهٔ تحویل‌های قدیمی‌تر `1bIiDR-TxvYuB2_kpNzcL06sj9Nmh1M_h` در حساب درایو متصل به این نشست وجود نداشت.)*
- **MD5 دلتا:** `7e2275742ed3b37e9f1f336ef630651e` — اندازه (`256825` بایت)، MD5 و SHA-256 فایل بارگذاری‌شده در درایو با فایل محلی ۱۰۰٪ برابر است.
- **پیوند دانلود مستقیم:** `https://drive.google.com/uc?id=1WNL7gBjCd_EWRHh03_YkU1EK7hJClJpx&export=download`
- **پیوند مشاهده:** `https://drive.google.com/file/d/1WNL7gBjCd_EWRHh03_YkU1EK7hJClJpx/view`
- **۱۰ مسیر داخل دلتا (۷ ویرایش، ۳ جدید؛ ۵۸۲ فایل دیگر بایت‌به‌بایت یکسان با `2.50.3`):**
  - `CHANGELOG.md` (ویرایش)
  - `assets/css/rankings.css` (ویرایش)
  - `assets/js/rankings.js` (ویرایش)
  - `data/rankings-lfs.php` (جدید)
  - `data/rankings-map.php` (جدید)
  - `functions.php` (ویرایش)
  - `inc/rankings-lfs.php` (جدید)
  - `inc/rankings.php` (ویرایش)
  - `style.css` (ویرایش)
  - `template-rankings.php` (ویرایش)
- **مبنای دلتا `sa-gp-child 2.50.3` است.** `SA_GP_Delta` پیش از نوشتن هر فایل، هش SHA-256 کل فایل ZIP و همهٔ فایل‌های مبنا را چک می‌کند و در صورت هرگونه اختلاف بدون تغییر متوقف می‌شود.

## گام‌های نصب (مالک)

1. گرفتن پشتیبان تازه (فایل‌ها و پایگاه داده، مثلاً از UpdraftPlus در نوار بالای پیشخوان).
2. دانلود `sa-delta-2.50.3-to-2.50.4.zip` از درایو و کپی کد SHA-256 بالا (`ed58d9eafe045bd1d71ea5eab3f99982503977dd11aa86aeacfb36e9a33b7a1a`).
3. در پیشخوان وردپرس: **سرزمین آریان ← به‌روزرسانی پوسته** (نه «افزودن پوسته» و نه «ورود مقاله»). بستهٔ `sarzaminaryan-child-v2.50.4.zip` موجود در GitHub Releases را **نصب نکنید** (آن بسته برای والد قدیمی `sarzaminaryan` است).
4. انتخاب فایل دلتا، وارد کردن کد SHA-256، بررسی فهرست ۱۰ فایل و تأیید نهایی.
5. پاک‌سازی کش LiteSpeed (`Purge All`) و تأیید تغییر شمارهٔ نسخه در پیشخوان به **`2.50.4`**.
6. اعلام «نصب شد» تا فاز **F13** (راستی‌آزمایی زندهٔ `/rankings/`، جست‌وجو، کارت، نقشهٔ ۳۱ استان، CSV، robots، نسبت‌دهی ODbL و بررسی H1) و سپس فازهای F14 تا F17 اجرا شوند.

**بازگشت:** `SA_GP_Delta` هنگام نصب، آخرین پشتیبان فشردهٔ فایل‌های تغییرکرده را در پایگاه داده نگه می‌دارد (گزینهٔ بازگشت در همان صفحه). در صورت نیاز به بازگردانی کامل، از بستهٔ کامل `sa-gp-child-2.50.3.zip` یا پشتیبان UpdraftPlus استفاده شود.

## راستی‌آزمایی انجام‌شده

- ساخت با `python3 tools/gp-release/build.py` روی `main` (`f3acfbb`): خروجی `sa-gp-child-2.50.4.zip` با `tools/gp-release/baselines/2.50.4.json` (۵۹۲ فایل) بایت‌به‌بایت یکسان است (`56fd310d…7e8b`).
- ساخت دلتا با `python3 tools/gp-release/delta.py tools/gp-release/baselines/2.50.3.json deliverables/sa-gp-child-2.50.4.zip deliverables/sa-delta-2.50.3-to-2.50.4.zip`.
- بررسی مستقل قرارداد `SA_GP_Delta`: قالب `sa-gp-delta/1`، تم `sa-gp-child`، ارتقای `2.50.3 → 2.50.4`، تطابق همهٔ ۱۰ ردیف `manifest.json` با هش‌های `baselines/2.50.3.json`، `baselines/2.50.4.json` و بایت‌های `file-0..9` داخل ZIP، یکسان‌بودن ۵۸۲ فایل دیگر، رعایت سقف‌ها (حجم ZIP `256,825` B ≪ ۴ MiB، مجموع بازشدهٔ جدید `895,460` B ≪ ۶ MiB، ۱۰ مسیر ≪ ۶۴)، وجود `Template: generatepress` و `Version: 2.50.4` و `SA_CHILD_VERSION = '2.50.4'`، حضور `inc/rankings-lfs.php` در `functions.php` و نبودِ `inc/github-updater.php`.
- نحو JS (`node --check wp-content/themes/sarzaminaryan-child/assets/js/rankings.js`): سالم.
- CI روی `main` (`f3acfbb`، اجرای `50050243267` `Build gates`): همهٔ گام‌ها سبز (شامل `test-rankings.php`، `test_v01_and_build.py --require-php` و `render_contract_fixture.py`)؛ و `release-child-theme.yml` (`50042662275`) همهٔ فایل‌های PHP را با `php -l` سبز رد کرده است.
- تطابق بارگذاری درایو: `size`، `md5Checksum` و `sha256Checksum` عیناً برابر فایل محلی.

## یادداشت‌های فنی (برای پیگیری در F13 یا 2.50.5)

- در `tools/gp-release/theme.patch` (خط پایانی، `template-dashboard.php`) یک صفت `placeholder` چسبیدهٔ قدیمی از نسخه‌های قبل وجود دارد (`placeholder="جست‌وجوی استان"جست‌وجو در جدول ۳۱ استان…`). برای حفظ تطابق ۱۰۰٪ مبنای `2.50.4` در این فاز دست زده نشد؛ در `2.50.5` (F15/F16) قابل اصلاح است.
- برگهٔ `/rankings/` (`8227`) اکنون عنوان `post_title` برابر `Rankings` دارد؛ پس از نصب در F13 بررسی می‌شود که آیا `<h1>` صفحه فارسی شده است (از مسیر `template-rankings.php`) یا هنوز قالب پیش‌فرض `page.php` فعال است.

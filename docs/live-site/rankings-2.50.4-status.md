# رتبه‌بندی نرخ بیکاری استان‌های ایران — نسخهٔ ۲.۵۰.۴ قالب زنده (۲۶ آذر ۱۴۰۵ / ۱۷ دسامبر ۲۰۲۶)

**وضعیت (۲۰۲۶-۱۲-۱۷):** **نصب شد و زنده است ✅ (`sa-gp-child 2.50.4`) — فازهای F12، F13 و F14 بسته شدند؛ ۷ ایراد زنده در F13 شناسایی و برای رفع در دلتای `2.50.5` (همراه بنر F15) ثبت شد.** کد نسخهٔ `2.50.4` با PR #475 (`386d20a`) روی `main` ادغام و در `Build gates` (`50050243267`) سبز شد، عنوان سئوی برگهٔ `/rankings/` (شناسهٔ `8227`) در فاز F11 (اجرای `50045309883`) به «رتبه‌بندی نرخ بیکاری استان‌های ایران» تنظیم شد، و نصب دلتا در تاریخ ۲۰۲۶-۱۲-۱۷ توسط مالک انجام و با دو شاهد مستقل تأیید گردید.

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

- در `tools/gp-release/theme.patch` (خط پایانی، `template-dashboard.php`) یک صفت `placeholder` چسبیدهٔ قدیمی از نسخه‌های قبل وجود دارد (`placeholder="جست‌وجوی استان"جست‌وجو در جدول ۳۱ استان…`). برای حفظ تطابق ۱۰۰٪ مبنای `2.50.4` در این فاز دست زده نشد؛ در `2.50.5` رفع می‌شود.
- برگهٔ `/rankings/` (`8227`) عنوان `post_title` برابر `Rankings` و بدنهٔ خالی (`content: ""`) دارد؛ در F13 تأیید شد که قالب پیش‌فرض `page.php` به‌جای `template-rankings.php` اجرا شده است (بند ۴ زیر).

## گزارش فارسی نهایی راستی‌آزمایی زنده — فاز F13 و F14 (۲۰۲۶-۱۲-۱۷)

**شواهد تأیید نصب (F12 ✅):**
- `https://sarzaminaryan.ir/wp-content/themes/sa-gp-child/style.css` → `Version: 2.50.4`، `Template: generatepress`، `Update URI: false`.
- کار فقط‌خواندنی `wp-agent` (`tools/wp-agent/jobs/20261217-f13-rankings-probe.json`، PR #481، اجرای `50076331897`، نتیجه در `tools/wp-agent/results/20261217-f13-rankings-probe.json`): `ping` با `require_theme: "2.50.4"` موفق؛ `rankings.css` (`41,385` B) و `rankings.js` (`20,209` B) هر دو `HTTP 200` با اندازهٔ دقیق نسخهٔ `2.50.4`.

**موارد سالمِ تأییدشده روی سایت زنده:**
- `/rankings/` → `HTTP 200` (`cache: hit`)، `<title>` فارسی «رتبه‌بندی نرخ بیکاری استان‌های ایران»، `robots: max-image-preview:large, index, follow`، `canonical` خودش، `og:image` سالم (`1200×630`، `35,358` B)، JSON-LD شامل `BreadcrumbList/WebPage/WebSite/Organization/ImageObject`.
- جدول ۳۱ استان (تابستان ۱۴۰۴، رقم کشوری `۷٫۴٪`): آذربایجان غربی `۴٫۱٪` (رتبهٔ ۱) تا خوزستان `۱۰٫۶٪` (رتبهٔ ۳۱)؛ تساوی‌ها درست (تهران/مازندران/خراسان جنوبی هر سه رتبهٔ ۸ در `۶٫۴٪`؛ آذربایجان شرقی/گیلان هر دو رتبهٔ ۱۹ در `۸٫۳٪`).
- جست‌وجو و نرمال‌سازی: `?lfs=شیراز` → فارس (رتبهٔ ۱۶ از ۳۱، `۷٫۵٪`، بهتر از ۱۵)؛ `?lfs=آذربایجان` → نمایش هر دو نامزد شرقی/غربی؛ `?lfs=قزوين` (با `ي` عربی) → قزوین (رتبهٔ ۲ از ۳۱، `۴٫۶٪`، بهتر از ۲۹)؛ `/rank/` → `301` به `/rankings/`.

**۷ ایراد واقعی کشف‌شده در `2.50.4` (همگی در `2.50.5` رفع می‌شوند):**
1. **خرابی خروجی CSV و هشدار PHP 8.4 (بحرانی):** در پروب `50076331897`، نشانی `/rankings/?sa_lfs_csv=1` با `HTTP 200` (`cache: hit`، `11,278` B) برگشت، اما چون هاست روی PHP 8.4 با `display_errors = On` است، فراخوانی ۴آرگومانی `fputcsv()` در `inc/rankings-lfs.php` (خط‌های ۶۷۵ و ۶۷۷) ۳۲ خط HTML هشدار `Deprecated: fputcsv(): the $escape parameter must be provided...` (همراه با افشای مسیر فیزیکی سرور `.../wp-content/themes/sa-gp-child/inc/rankings-lfs.php`) درون فایل CSV چاپ کرده و LiteSpeed هم همان خروجی معیوب را کش کرده است.
   - *رفع در `2.50.5`:* افزودن پارامتر صریح پنجم `''` به هر دو `fputcsv()`، تنظیم `DONOTCACHEPAGE` و `litespeed_control_set_nocache` و هدر `X-Robots-Tag: noindex, nofollow`. *(توصیهٔ امنیتی هاست — `V02`: غیرفعال‌کردن `display_errors` / `WP_DEBUG_DISPLAY` روی PHP 8.4 تا هیچ مسیر داخلی چاپ نشود.)*
2. **اعمال‌نشدن کل CSS بخش نرخ بیکاری (بحرانی):** چون برگهٔ `8227` از قالب پیش‌فرض `page.php` (`sa_rankings_page_content()`) رندر می‌شود و نه `template-rankings.php`، کلاس `.sa-rank-page` در HTML وجود ندارد؛ در حالی که تمام ۱۰۱ قاعدهٔ `.sa-lfs__*` در `assets/css/rankings.css` (رنگ‌های نقشه، کارت، جست‌وجو، جدول و بازخورد) زیر `.sa-rank-page` اسکوپ شده‌اند. همچنین `page.php` محتوا را در ستون `lg:col-span-8` همراه سایدبار فشرده می‌کرد.
3. **حذف کادر جست‌وجو با اولین انتخاب در جاوااسکریپت (بحرانی):** در `assets/js/rankings.js` تابع `lfsSelect()`، وقتی هنوز کارت یا پیامی در صفحه نیست، `anchor` روی `.sa-lfs__hero` می‌افتاد و با `anchor.outerHTML = html` کل بخش جست‌وجو را حذف می‌کرد (به‌جای `insertAdjacentHTML('afterend', html)`).
4. **ماندن `<h1>` به انگلیسی (`Rankings`) (مهم):** به دلیل نبودن `template-rankings.php` روی برگهٔ `8227` و مقدار `post_title: "Rankings"`.
5. **نبود نسبت‌دهی ODbL در HTML رندرشده (بحرانی):** متن «© مشارکت‌کنندگان OpenStreetMap (ODbL)» فقط در کامنت PHP فایل `data/rankings-map.php` بود و در خروجی `sa_rankings_lfs_map_html()` چاپ نمی‌شد.
6. **ایندکس‌شدن نشانی‌های فیلترشدهٔ `?lfs=` (بحرانی):** در پروب زنده، `/rankings/?lfs=fars` و `/rankings/?indicator=population` هر دو با `robots: index, follow` برگشتند چون `sa_rankings_robots()` کلید `lfs`، `sa_lfs_csv` و پارامترهای صریح کوئری را بررسی نمی‌کرد.
7. **خطای شمارش `better` در رتبه‌های هم‌تراز (مهم):** فرمول `total - rank` تعداد هم‌رتبه‌ها را کم نمی‌کرد؛ مثلاً روی `?lfs=تهران` (رتبهٔ ۸ با ۲ هم‌رتبه: مازندران و خراسان جنوبی) نوشته می‌شد «از **۲۳** استان دیگر بهتر است» به‌جای **۲۱** (و برای آذربایجان شرقی/گیلان در رتبهٔ ۱۹، **۱۲** به‌جای **۱۱**).
- *یادداشت جانبی:* توضیح متای صفحه (`desc`) فعلاً خالی است و خط `lfs_retrieval` در `data/rankings-lfs.php` حاوی یادداشت داخلی بازیابی است؛ در صورت نیاز پس از `2.50.5` قابل پاک‌سازی‌اند.

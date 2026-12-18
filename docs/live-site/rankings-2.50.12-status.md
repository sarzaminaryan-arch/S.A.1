# وضعیت انتشار `sa-gp-child 2.50.12` — فاز `6` (سئو، صفحهٔ عمومی روش‌شناسی و آمادهٔ راه‌اندازی)

- **تاریخ:** ۲۷ آذر ۱۴۰۵ / ۱۸ دسامبر ۲۰۲۶
- **وضعیت:** **✅ بسته — زنده و تأییدشده (`2026-12-18`)** — PR **#494** (`778efd92a47e6acf91c4fd0beff9822761815cd3`، `Build gates` `50311781608` و `Release child theme` `50311781514` سبز)؛ مالک دلتای `1lgdsDXqXv_tD8RgZ5AWXHgLr-tQCkiZP` را نصب کرد و اجرای `wp-agent.yml` **`50312329896`** (`a0309200fc2d191fc20dbf4593265df9fac646b7`، نتیجه: `tools/wp-agent/results/20261218-p6-verify-2.50.12.json`) با `ok: true` سبز شد (`id=8239`، `backup_id=8240`، انتشار برگهٔ عمومی `/rankings/methodology/` فرزند `8227`، پاک‌سازی کش LiteSpeed و **۱۳/۱۳ پروب HTTP `200`**). هر ۴ نکتهٔ ریزِ دیده‌شده در بازبینی زنده (`sa_content_fa_digits` روی متن لینک‌های لاتین، تاریخ اسفند/بهمن ۱۳۹۱ طبس، خوانش کشوری `population_share = 100%` و انحراف `+00:00` ناشی از `post_modified_gmt = 0000-00-00 00:00:00` در سایت‌مپ برگهٔ `8239`) در `2.50.13` (فاز `7`) برطرف شده‌اند.
- **مبنای نسخه:** `sa-gp-child 2.50.11` (`tools/gp-release/baselines/2.50.11.json`، ۵۹۳ فایل) ← هدف **`sa-gp-child 2.50.12`** (`tools/gp-release/baselines/2.50.12.json`، **۵۹۳ فایل**).
- **تصمیم معماری مرتبط:** `DEC-20261218-06` (ادامهٔ کامل در معماری بدون‌پلاگین `DEC-20261217-01`/`07`؛ بدون `FAQPage`/`Table` rich-result؛ بدون افزودن فیلترهای `noindex` به سایت‌مپ XML).

---

## ۱. بستهٔ تحویلی در گوگل‌درایو

| فیلد | مقدار |
|---|---|
| پوشهٔ مقصد | `رتبه بندی شهرهای ایران` (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`) |
| نام فایل | **`sa-delta-2.50.11-to-2.50.12.zip`** |
| شناسهٔ فایل (Drive ID) | `1lgdsDXqXv_tD8RgZ5AWXHgLr-tQCkiZP` |
| پیوند مشاهده | https://drive.google.com/file/d/1lgdsDXqXv_tD8RgZ5AWXHgLr-tQCkiZP/view?usp=drivesdk |
| پیوند دانلود مستقیم | https://drive.google.com/uc?id=1lgdsDXqXv_tD8RgZ5AWXHgLr-tQCkiZP&export=download |
| حجم دقیق | **`272,218` بایت** (حدود ۲۶۵٫۸ کیلوبایت) |
| **SHA-256** | `9954c1d2b5d4f7da3c5193a9b3cc9a4a80b7184380b90db20b36e4c13d676ed1` |
| **MD5** (تطبیق با گوگل‌درایو ✅) | `3994bddd57755aa97682b74813a34a0b` |
| SHA-256 بستهٔ کامل `sa-gp-child-2.50.12.zip` (`28,514,943` B) | `92db9356bc1ca93af1eea08de7d362c80966258786260a3c9a35d3a98d9f012c` |

### محتوای `manifest.json` (`6` فایل، بدون حذف)

| # | مسیر داخل `sa-gp-child` | وضعیت | توضیح |
|---|---|---|---|
| ۱ | `CHANGELOG.md` | تغییر | ثبت گزارش تغییرات نسخهٔ `2.50.12` (فاز `6` — سئو و راه‌اندازی) |
| ۲ | `assets/css/rankings.css` | تغییر | افزودن استایل‌های `.sa-rank-method__*` و `.sa-rank__explore-meta` (`+4,928` بایت؛ سازگار با RTL، موبایل و جدول‌های اسکرول‌پذیر با `overflow-x: auto`؛ کل بسته `176,819 B / 380 KB`) |
| ۳ | `functions.php` | تغییر | افزایش `SA_CHILD_VERSION` به `2.50.12` |
| ۴ | `inc/rankings.php` | تغییر | ثابت `SA_RANKINGS_DATA_UPDATED` (`2026-12-18T13:47:00+00:00`)؛ ارتقای کامل `sa_rankings_dataset_schema()` (فیلدهای `identifier`، `version`، `dateModified`، `keywords`، `measurementTechnique`، `spatialCoverage` با `Q794`/`IR` و **`24` `DataDownload` CSV** برای همهٔ شاخص‌های زنده — منحصراً روی `/rankings/` کانونیکال)؛ صفحهٔ عمومی روش‌شناسی (`sa_rankings_methodology_page_html()`، فیلتر خودکار `sa_rankings_methodology_page_content()` روی `the_content`، شورت‌کد `[sa_rankings_methodology]`، `sa_rankings_methodology_page_url()` بدون ۴۰۴، `sa_rankings_methodology_url()`، `sa_rankings_is_methodology_page()`)؛ اصلاح متن گرد کردن و افزودن `#sa-rank-method` + جعبهٔ خلاصه در `sa_rankings_methodology_html()`؛ پیوندهای دوسویه در نوار کاوش و سطر منبع (`sa_rankings_source_method_suffix()`)؛ بارگذاری صرفاً CSS روی صفحهٔ روش‌شناسی؛ ترجمهٔ عنوان قدیمی `Rankings` به فارسی در breadcrumb صفحهٔ فرزند (`sa_rankings_filter_title()`)؛ و تازه‌سازی `<lastmod>` سایت‌مپ XML با `sa_rankings_sitemap_lastmod()` |
| ۵ | `inc/seo.php` | تغییر | افزودن `<meta name="twitter:description">` و `<meta name="twitter:image">` در `sa_seo_head()`؛ افزودن پیوند `/rankings/` و (در صورت انتشار) `/rankings/methodology/` به `sa_llms_txt_content()` در `/llms.txt` |
| ۶ | `style.css` | تغییر | افزایش `Version: 2.50.12` |

*(هیچ تغییری در `data/*`، `inc/rankings-lfs.php`، `template-rankings.php`، `assets/js/rankings.js`، `front-page.php` و `footer.php` داده نشده است.)*

---

## ۲. پوشش ۶ محور فاز `6` (`03-ROADMAP.md` و `02-RESEARCH.md`)

1. **اسکیمای `Dataset` JSON-LD (Google Search Central):**
   - صرفاً روی نشانی کانونیکال `/rankings/` چاپ می‌شود؛ تمام نشانی‌های فیلترشده (`noindex, follow`) و صفحهٔ `/rankings/methodology/` فاقد `Dataset` تکراری هستند (`DEC-20261217-08`).
   - فیلدها: `identifier` (`https://sarzaminaryan.ir/rankings/#dataset`)، `name` یکتا، `description` فارسی (در بازهٔ مجاز `50..5000` کاراکتر)، `url`، `version` (`2.50.12`)، `dateModified` (`2026-12-18`)، `inLanguage` (`fa-IR`)، `isAccessibleForFree` (`true`)، `keywords` (۱۱ عبارت فارسی)، `temporalCoverage` (`2011/2025-09`)، `spatialCoverage` (`ایران` + `wikidata:Q794` + `addressCountry: IR`)، `creator` (مرکز آمار ایران)، `publisher` (سرزمین آریان)، `license` کانونی (`https://www.gnu.org/licenses/gpl-3.0.html` منطبق با `jalilian/iran2016census`)، `measurementTechnique` (پیوند مستقیم به راهنمای روش‌شناسی)، `isBasedOn`، `variableMeasured` (هر ۲۴ شاخص)، و `distribution` (**۲۴ `DataDownload`** با `text/csv`، `inLanguage: fa-IR` و `contentUrl` یکتا: ۱ LFS + ۱۴ سرشماری + ۹ `irangeo`).
   - **یادآوری سیاستی (`02-RESEARCH.md` §2):** `Dataset` از نوامبر ۲۰۲۵ صرفاً توسط Google Dataset Search مصرف می‌شود؛ هیچ اسکیمای `FAQPage` (حذف‌شده در مه ۲۰۲۶) یا `Table` (پشتیبانی‌نشده) اضافه یا ادعا نشده است.
2. **صفحهٔ عمومی روش‌شناسی (`/rankings/methodology/`):**
   - برگهٔ فرزند واقعی برگهٔ `8227` (`post_type=page`, `post_parent=8227`, `slug=methodology`) — بدون نیاز به `flush_rewrite_rules` و بدون افزونه.
   - محتوای ذخیره‌شده در وردپرس متن فارسی خالص (`tools/wp-agent/outbox/rankings-methodology.content.html` — بدون خطای `fa_lint`/`LATIN`) است و فیلتر `sa_rankings_methodology_page_content()` بدنهٔ پویا را (هم‌الگو با `sa_rankings_page_content()`) می‌افزاید؛ شورت‌کد `[sa_rankings_methodology]` نیز برای استفادهٔ دستی/سفارشی بدون تکرار در دسترس است.
   - پوشش کامل: قواعد رتبه‌بندی و تساوی `method=min`، جهت طبیعی، تجمیع استانی از مجموع خام (`49.1 نفر/کم²`)، ۵ روش نرمال‌سازی (`percentile`، `log_minmax`، `winsor_minmax`، `target`، `year_age`)، تشخیص غیرمخرب دورافتاده (`MAD > 3.5`)، جدول دقیق امتیاز–ستاره و `TIER_SPECS` منطبق با `irangeo/engine/scoring.py`، دو پالت `sequential`/`semantic`، پوشش ۴۲۹ در برابر ۴۸۳ شهرستان و «دادهٔ ناکافی»، هم‌ترازی مرز البرز/طبس (`69,658` نفر، `1,628,771` کم²)، درجه‌های اطمینان `A/B/C`، منابع و پروانه‌ها (`GPL-3.0`، `ODbL`)، ۵ پرسش متداول دیده‌شده (`<details>` بدون `FAQPage`)، و تعریف کامل همهٔ ۲۴ شاخص.
   - پیش از انتشار برگهٔ مستقل، همهٔ پیوندها به‌صورت خودکار به `#sa-rank-method` روی `/rankings/` برمی‌گردند (صفر ۴۰۴).
3. **لینک‌دهی دوسویه:**
   - موجود و تأییدشده: هدر (`sa_2026_nav_items`)، فوتر (`sa_2026_footer_explore`)، بنر و لینک صفحهٔ نخست (`front-page.php`)، و صفحه‌های `/province/*` و `/city/*` همگی به `/rankings/` پیوند دارند.
   - جدید: نوار کاوش `/rankings/`، باکس خلاصهٔ روش‌شناسی، و سطر منبع هر جدول (`sa_rankings_source_method_suffix()`) ← `/rankings/methodology/`؛ و breadcrumb + دکمهٔ بالای `/rankings/methodology/` ← `/rankings/`.
4. **سایت‌مپ XML و `llms.txt`:**
   - طبق `DEC-20261217-01`/`08`، نشانی‌های فیلترشدهٔ `?indicator=...` دارای `noindex, follow` هستند و **نباید** در سایت‌مپ بیایند. هر دو نشانی کانونیکال و ایندکس‌پذیر (`/rankings/` و پس از انتشار `/rankings/methodology/`) داخل `wp-sitemap-posts-page-1.xml` قرار می‌گیرند و `sa_rankings_sitemap_lastmod()` تاریخ `<lastmod>` آن‌ها را دست‌کم به `2026-12-18T13:47:00+00:00` ارتقا می‌دهد (پیش‌تر `/rankings/` روی `2026-12-15` مانده بود).
   - `robots.txt` بررسی شد: پاک است، فیلترهای `/rankings/` را نمی‌بندد، `Sitemap: https://sarzaminaryan.ir/wp-sitemap.xml` دارد، `OAI-SearchBot`/`ChatGPT-User` مجازند و `GPTBot` بسته است.
   - `/llms.txt` اکنون پیوند `/rankings/` و (در صورت انتشار) `/rankings/methodology/` را نیز معرفی می‌کند.
5. **کارت‌های اشتراک‌گذاری و متای شبکه‌های اجتماعی:**
   - `og:image` `1200×630` روی `/rankings/` (`inc/og-card.php`) فعال و HTTP `200` است (`35,358` B)؛ اکنون `twitter:description` و `twitter:image` نیز برای کل سایت چاپ می‌شوند.
   - کارت اشتراک‌گذاری خالص HTML+JSON (`[sa_ranking_gadget layout="card"]`، `320×420`) از فاز `4` آمادهٔ استفاده است.
6. **چک‌لیست کیفیت پیش از انتشار (سند ۰۱ §۸ + نقشهٔ راه):**
   - هر شاخص منبع رسمی و سال مرجع دارد (همهٔ ۲۴ شاخص با اطمینان `A`) ✅
   - نام‌های شهرستان با جدول نگاشت `masters.json`/`aliases.json` یکسان است ✅
   - صفحهٔ عمومی «روش‌شناسی» با فرمول‌ها، منابع و محدودیت‌ها آمادهٔ انتشار است (در کار `20261218-p6-verify-2.50.12.json` منتشر می‌شود) ✅
   - پالت رنگی شاخص‌های توصیفی خنثی/ترتیبی آبی و شاخص‌های هنجاری معنایی سبز تا قرمز است ✅
   - مرزهای نقشه از OpenStreetMap (`ODbL`) و بدون نقض حق کپی‌اند؛ صفر `<img>` اضافه و صفر CDN خارجی ✅
   - برای ۵۴ شهرستان جدید «دادهٔ ناکافی» نمایش داده می‌شود، نه صفر ✅
   - نسخهٔ موبایل (جدول‌های `overflow-x: auto`، بدون سرریز، گاردهای `test-responsive-*`) و RTL و حالت کم‌حرکت تست شده‌اند ✅
   - بدون افزونهٔ مازاد (۱۰۰٪ درون `sa-gp-child`) ✅
   - `Dataset` بدون ادعای `FAQPage`/`Table` rich-result ✅
   - نکتهٔ خارج از قالب (یادآوری هاست): بررسی `display_errors=Off` در `php.ini` هاست (درون `sa-gp-child` هیچ `display_errors` وجود ندارد — تأییدشده با `V02`).

---

## ۳. راهنمای کوتاه مالک برای Google Search Console (پس از تأیید زندهٔ `2.50.12`)

1. در Search Console مطمئن شوید `https://sarzaminaryan.ir/wp-sitemap.xml` ثبت است (و در صورت نیاز یک‌بار «ارسال مجدد» بزنید تا `<lastmod>` تازهٔ `/rankings/` و نشانی جدید `/rankings/methodology/` سریع‌تر خوانده شوند).
2. برای هر دو نشانی `https://sarzaminaryan.ir/rankings/` و `https://sarzaminaryan.ir/rankings/methodology/` در بخش **URL Inspection** بررسی کرده و **Request Indexing** بزنید.
3. برای کنترل ساختاری `Dataset`، نشانی `https://sarzaminaryan.ir/rankings/` را در **Schema Markup Validator** (`validator.schema.org`) و **Google Rich Results Test** بررسی کنید (توجه: پیام نبود ریچ‌نتیجهٔ `Dataset` در نتایج عادی وب طبیعی است؛ `Dataset` در Google Dataset Search نمایه می‌شود).

---

## ۴. آزمون‌های محلی اجراشده و سبز

- **PHP 8.3 WASM (`14/14` سبز):**
  - `tests/test-rankings.php` (**`35,374` بررسی سبز** — شامل گاردهای کامل `v2.50.12`)
  - `tests/test-rankings-lfs.php` (**`141` بررسی سبز**)
  - `tests/test-ai-visibility.php`، `tests/test-seo-cleanup-v240.php`، `tests/test-seo-coord-archive-fixes.php`، `tests/test-seo-single-source.php`، `tests/test-trust-bundle.php`، `tests/test-css-min.php`، `tests/test-home-rails.php`، `tests/test-agent-bridge.php`، `tests/test-responsive-overflow.php`، `tests/test-responsive-tables.php`، `tests/test-heading-levels.php`، `tests/test-design-2026.php` — همگی سبز.
  - *(یادداشت: `tests/test-og-card.php` در WASM به‌دلیل تعریف‌نشدن ثابت CLI `STDERR` خطا داد و `inc/og-card.php` در این نسخه تغییر نکرده است.)*
- **پایتون و بیلد:** `py_compile`، `test_fa_lint.py` (شامل بررسی مستقیم `outbox/rankings-methodology.{content.html,meta.json}` و `excerpt`: عنوان `51` و توضیح `153` کاراکتر، `0` خطا)، `test_live_write_policy.py` (`5/5`)، `test_wp_agent_jobs.py`، `test_wp_agent_upsert_publish.py`، `test_ci_coverage.py`، `test_workflow_safety.py`، `test_build_gate.py` (`17/17`)، `test_no_array_cast.py`، و `tools/gp-release/test_v01_and_build.py` (`baselines/2.50.12.json` — **`593` فایل**).
- **بودجه و امنیت:** `0` مورد `cdn.`؛ حجم کل دارایی‌های رتبه‌بندی (`rankings.css` + `rankings.js` + `rankings-map.php` + `rankings-lfs.php` + `inc/rankings-lfs.php`) برابر **`176,819` بایت** از سقف `380 KB`؛ `0` عبارت ممنوعهٔ قاعدهٔ ۱۴.

---

## ۵. دستورالعمل نصب و برنامهٔ بازگشت (Rollback)

1. فایل **`sa-delta-2.50.11-to-2.50.12.zip`** را از گوگل‌درایو دانلود کنید و در صورت تمایل SHA-256 (`9954c1d2…676ed1`) را بررسی کنید.
2. در پیشخوان وردپرس بروید به: **`سرزمین آریان ← به‌روزرسانی پوسته`** (`wp-admin/admin.php?page=sa-gp-delta`).
3. فایل ZIP را انتخاب کرده و روی **نصب بستهٔ به‌روزرسانی** کلیک کنید (`SA_GP_Delta` به‌صورت خودکار OPcache و کش LiteSpeed را پاک می‌کند و پشتیبان HMAC ذخیره می‌نماید).
4. پس از نصب، در همین گفتگو بنویسید: **«نصب شد»** تا کار `tools/wp-agent/jobs/20261218-p6-verify-2.50.12.json` روی `main` اجرا شود، برگهٔ `/rankings/methodology/` ساخته و منتشر گردد، ۱۳ نشانی زنده بررسی شوند، فاز `6` بسته شود (`7/8`) و وارد آخرین فاز (`فاز 7`) شویم.
5. **بازگشت فوری در صورت نیاز (Rollback):** در همان صفحهٔ `wp-admin/admin.php?page=sa-gp-delta` روی دکمهٔ **«بازگردانی فایل‌ها»** کلیک کنید تا هر ۶ فایل به `2.50.11` برگردند.

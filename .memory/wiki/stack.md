# پشتهٔ فنی فعلی سایت (Stack)

> **وضعیت نهایی22:31UTC:** نسخه۲٫۵۵٫۴۵نصب‌شده/رفتارپنجhrefتأیید؛PR572ادغام‌شدهmain=`7c5a3dd`؛ مدل داده۱٫۶؛بدهی‌هاباز.

> **22:24 UTC:** نصب۲٫۵۵٫۴۵ با مشاهدهٔ پنجhref روی سایت وچهارمنبع/پنج مقصد200/selfcanonical تأیید عملکردی شد؛ بیلد باbaselineتحویل یکسان؛ ادغامmain هنوز منتظرگیت است.

> **21:20 UTC:** نسخهٔ۲٫۵۵٫۴۵ طبق اعلام مالک نصب و کش پاک شد؛ مدل۱٫۶. کاوش مستقل پس از نصب هنوز باقی است؛ یادداشت‌های انتظار نصب پایین تاریخی‌اند.

> **تحویل نهایی ۲۰۲۶-۱۲-۳۰ 21:00 UTC:** نسخهٔ بسته `2.55.45` در Drive، سورس50ba325 ودوCI کاملسبز؛ زندهٔ تأییدشده هنوز `2.55.44` است، نصب جدید ادعا نمی‌شود. مرجع: PHASE-4-DELIVERY-2.55.45-2026-12-30.md.

> **به‌روزرسانی ۲۰۲۶-۱۲-۳۰ 20:54 UTC:** سورس/بستهٔ GP `2.55.45` (رفع مسیر FAQ) آماده شد؛ آخرین نسخهٔ زندهٔ تأییدشده `2.55.44` است. مدل `1.6`؛ CI/تحویل جدید هنوز منتظر.

> **آخرین راستی‌آزمایی مخزن:** 2026-12-30 20:09 UTC؛ قالب `2.55.44` و مدل `1.6` از سورس تحویل بازیابی‌شده تأیید شد. نصب ۲٫۵۵٫۴۴ در تحویل قبلی با اعلام مالک و خزش ثبت شده؛ در این نشست نصب تازه انجام نشده است.

## ۱. هستهٔ وردپرس و قالب‌ها
- **وردپرس هدف:** Requires at least `6.4`, Tested up to `7.1`, Requires PHP `7.4+`.
- **قالب والد:** `sarzaminaryan` نسخهٔ `1.1.0` (`wp-content/themes/sarzaminaryan/`) — **ممنوعیت تغییر قطعی** (محافظت‌شده در `.github/workflows/protect.yml`). تمام توسعه فقط در قالب فرزند انجام می‌شود.
- **قالب فرزند فعال:** `sarzaminaryan-child` نسخهٔ مخزن **`2.55.44`** (بازیابی تحویل و راستی‌آزمایی سورس در ۲۰۲۶-۱۲-۳۰؛ بدون تغییر محصول در این نشست) — شامل:
  - صفحهٔ نخست هاب سئو و تجربهٔ کاربری (`front-page.php`, `inc/home-sections.php`, `inc/schema.php`): هیرو دوقلو با قاب منظرهٔ ایران و جست‌وجوی فراگیر (استان، شهر، جاذبه و ۶۷ راهنمای سفر)، ۶ گنجینهٔ ملی از ۶ استان متمایز، کاوشگر ۵پهنه‌ای ۳۱ استان، ویترین ۴ راهنمای سفر با کاور WebP، و اسکیمای `CollectionPage` (`hasPart`).
  - داشبورد و نقشهٔ تعاملی ۲مرحله‌ای قاب‌دار (`template-dashboard.php`, `inc/dashboard.php`, `assets/css/dashboard.css`, `assets/js/dashboard.js`) با دو تم تیره/روشن آنی، `vector-effect: non-scaling-stroke` و حذف تکرار لوگو/بازگشت در حالت `body.sa-dash--framed`.
  - دانشنامهٔ «ترین‌های سرزمین آریان» (`/tarin-ha/` — `template-tarin-ha.php`, `inc/tarin-ha.php`, `assets/css/tarin-ha.css`, `assets/js/tarin-ha.js`) با ۱۳۶ چهره در ۲۳ استان، فیلتر قطعی دورهٔ زمانی (`sa_tarin_ha_resolve_era`: `pre + post === 136`) و جست‌وجوی آنی فارسی.
  - بازنشستگی کامل ریچ‌ریزالت منسوخ `FAQPage` مطابق استاندارد می ۲۰۲۶ گوگل (با حفظ نمایش آکاردئونی پرسش‌ها در UI) و مهاجرت کامل ۶۷/۶۷ راهنمای سفر به پست‌تایپ مستقل `guide` (`/travel-guide/<slug>/`).
  - دروازهٔ ۷۰۰ واژه (`SA_COUNTY_MIN_INDEX_WORDS` در `inc/helpers.php`)، تبصرهٔ سرشماری رسمی ۱۳۹۵ (`sa_2026_census_note`) و کریدیت تصاویر مجوزدار (`.sa-license-credit`).
  - رتبه‌بندی ملی شهرستان‌ها و استان‌ها (`inc/rankings.php`, `data/rankings.php`, `assets/css/rankings.css`, `template-rankings.php`, `tests/test-rankings.php`): ۴۲۹ شهرستان و ۳۱ استان در ۱۴ شاخص سرشماری ۱۳۹۵؛ داده با `tools/rankings/build_rankings.py` (نیازمند `xlrd==2.0.1`) از پروندهٔ `jalilian/iran2016census` ساخته می‌شود؛ کلید خاموشی `SA_RANKINGS`.
  - **نرخ بیکاری استان‌ها (v2.50.4، عملیات ۰.۱):** لایهٔ `data/rankings-lfs.php` (شاخص `lfs_unemployment`، تابستان ۱۴۰۴، `precise` یک اعشار، صعودی) + `inc/rankings-lfs.php` (جست‌وجو، کارت، نقشه، فهرست، CSV `?sa_lfs_csv=1`، بازخورد) + `data/rankings-map.php` (نقشهٔ ۳۱ استان، **ODbL** — نسبت‌دهی الزامی). گاردها: `tests/test-rankings-lfs.php` (۱۱۸) و `tests/test-rankings.php` (۲۷٬۲۰۷). مرجع مسیر: `docs/iran-city-ranking/v0.1/PHASES.md`.
- **مدل داده:** `SA_MODEL_VERSION = '1.6'`.
- **نوع‌های محتوای اختصاصی (CPT) و طبقه‌بندی‌ها (`inc/post-types.php`, `inc/taxonomies.php`, `inc/guide-cpt.php`):**
  - فعال: `province`, `city`, `attraction`, `guide` (`/travel-guide/`), `travel_route`, `local_food`, `souvenir`.
  - رزرو/غیرفعال: `accommodation` (`SA_ENABLE_ACCOMMODATION = false`).
  - پیشخوان و مشارکت مردمی «شهر من» (`inc/city-contrib.php`, `inc/experience-form.php`, `inc/contact-form.php`) داخلی قالب و بدون افزونه پیاده‌سازی شده‌اند.

## ۲. فونت و تایپوگرافی فارسی (RTL)
- **فونت اصلی:** `Vazirmatn` کاملاً **self-hosted** درون قالب والد:
  - مسیر فایل‌ها: `wp-content/themes/sarzaminaryan/assets/fonts/fa/Vazirmatn-{Regular,Medium,Bold}.woff2` (وزن‌های `400`, `500`, `700`, فرمت `woff2`, مجوز `SIL OFL 1.1`).
  - تعریف `@font-face` در `wp-content/themes/sarzaminaryan/assets/css/fonts.css` با `font-display: swap` و **صفر درخواست خارجی**.
  - `assets/fonts/og/Vazirmatn-Bold.ttf` در قالب فرزند صرفاً برای رندر سرور-ساید تصاویر `og:image` (`inc/og-card.php`).
- **پیش‌بارگذاری و کنترل CLS:**
  - والد `Regular` را پیش‌بارگذاری می‌کند؛ فرزند `Vazirmatn-Bold.woff2` را در `wp_head` اولویت ۲ با `sa_child_preload_bold_font()` (`functions.php`) پیش‌بارگذاری می‌کند.
  - فونت جایگزین هم‌متریک `Vazirmatn Fallback` در `assets/css/child.css`: `local('Tahoma')`, `local('Noto Naskh Arabic')`, `size-adjust: 108%`, `ascent-override: 102.54%`, `descent-override: 53.71%`, `line-gap-override: 0%` (نگه‌داری‌شده با تست `tests/test-font-loading.php`).

## ۳. استایل‌دهی و سیستم طراحی (CSS)
- **طراحی ۱۴۰۵ (`inc/design-2026.php`):**
  - استایل‌شیت کامپایل‌شدهٔ استاتیک: `assets/css/sa-2026.css` (خروجی Tailwind v3.4.17 — بدون بارگذاری Tailwind CDN یا بیلد زمان اجرا در وردپرس).
  - پالت‌های متغیر CSS: `sa-palette--teal` (پیش‌فرض)، `sa-palette--home` (صفحهٔ اصلی)، `sa-palette--treasure` (دیدنی‌ها).
  - کلید بازگشت اضطراری سه‌لایه به قالب‌های `legacy/`: ثابت `SA_2026_DESIGN`, گزینهٔ `sa_2026_design` و فیلتر `sa_2026_design_enabled`.
- **استایل مکمل قالب فرزند:** `assets/css/child.css` با CSS Grid/Flex بومی، CSS Custom Properties و Logical Properties (`inset-inline-*`, `padding-inline-*`, `border-inline-*`). شامل استایل کارت‌های `.sa-county-boxes`, آکاردئون `.sa-faq-accordions`, باکس‌های منابع `.sa-source-boxes` و قوانین `.sa-2026-prose`.
- **بارگذاری شرطی CSS:**
  - `assets/css/landing.css` فقط برای `template-home.php` یا حالت طراحی قدیمی صفحهٔ اول.
  - `assets/css/gallery.css` فقط در `is_singular( array( 'province', 'city' ) )`.
  - cache-busting با `filemtime()` در `sa_child_asset_version()`.

## ۴. جاوااسکریپت و تعاملات
- **پرهیز از jQuery:** تعاملات بخش ۱۴۰۵ در `assets/js/sa-2026.js` با **Vanilla JS** خالص (بدون وابستگی و بدون jQuery) و با گزینهٔ `['in_footer' => true, 'strategy' => 'defer']` بارگذاری می‌شوند.
- **قابلیت‌های `sa-2026.js`:** منوی موبایل، جستجوی هدر با کلید `/`, مودال ثبت تجربه، جستجوی فوری صفحهٔ اول و شهرستان‌ها با نرمال‌سازی ی/ک/نیم‌فاصله، تب‌های دسته‌بندی جاذبه‌ها، scroll-spy و بوکمارک سفر.
- **اسکریپت‌های شرطی دیگر:** `assets/js/gallery.js` (فقط استان/شهرستان)، `assets/js/iran-provinces-map.js` / `iran-counties-map.js`، `assets/js/dashboard.js`، `assets/js/city-contrib.js`.

## ۵. سئوی فنی، اسکیما و بهینه‌سازی عملکرد (CWV)
- **سئوی داخلی (`inc/seo.php`, `inc/breadcrumbs.php`):** عنوان و توضیح یکتای متا، `canonical`, `robots` (`inc/agent-ops.php` به عنوان دروازهٔ ایندکس), کارت‌های OG/Twitter (`inc/og-card.php` ۱۲۰۰×۶۳۰).
- **دادهٔ ساخت‌یافته (`inc/schema.php`):** خروجی یکپارچهٔ `@graph` شامل `Organization` (با لوگوی رسمی داخل قالب در `sa_brand_logo()`), `WebSite` + `SearchAction`, `BreadcrumbList`, `Place`/`AdministrativeArea`/`TouristDestination`/`TouristAttraction`, `GeoCoordinates`, `Article`, و `FAQPage` هماهنگ با `sa_faq`.
- **بهینه‌سازی عملکرد (`inc/performance.php`):**
  - حذف اسکریپت/استایل ایموجی، حذف `dashicons` برای کاربران مهمان، حذف `wp-block-library`/`global-styles` روی صفحات موجودیت‌ها و آرشیوها، حذف `wp-embed` خارج از `post`/`page`، حذف `heartbeat` در فرانت‌اند مهمان، حذف `dns-prefetch` اضافی `s.w.org`.
  - تصاویر: `decoding="async"`, کیفیت JPEG `82`، تبدیل خودکار اندازهٔ تصاویر به `WebP` در صورت پشتیبانی GD/Imagick، سقف `big_image_size_threshold = 2000`.
  - کش موقت: `sa_entity_counts` (۱ ساعت)، واژه‌نامهٔ `sa_autolink` (۱۲ ساعت).

## ۶. اتوماسیون، کیفیت و زیرساخت استقرار (CI/CD & Agent)
- **گیت‌ها و تست‌های آفلاین (`.github/workflows/build-gates.yml`):** `pytest`, `py_compile`, `fa_lint.py`, `test_county_template.py`, `test_wp_agent_jobs.py` و ده‌ها تست مستقل PHP در `wp-content/themes/sarzaminaryan-child/tests/` (از جمله `test-design-2026.php`, `test-font-loading.php`, `test-ai-visibility.php`, `test-responsive-tables.php`, `test-sources-last.php`, `test-sources-sanitization.php`, `test-internal-links.php`, `test-toc.php`).
- **محافظت شاخه و فایل‌ها (`.github/workflows/protect.yml`):** مسدودسازی تغییر در `wp-config.php`, `.htaccess` و کل پوشهٔ قالب والد `wp-content/themes/sarzaminaryan/`.
- **انتشار قالب (`.github/workflows/release-child-theme.yml`):** اعتبارسنجی انطباق `Version` در `style.css` با `SA_CHILD_VERSION`, تست‌های PHP و تولید فایل ZIP + `.sha256` روی GitHub Releases در شاخهٔ `main`.
- **انتشار روی سایت زنده (`.github/workflows/wp-agent.yml` + `tools/wp-agent/` + `inc/agent-bridge.php` + `inc/agent-ops.php`):** اجرای دستی روی `main` با جاب JSON مشخص (`ping`, `theme-update` با `rollback_to`, `update` با `backup_id` قبل از نوشتن، `cache-purge`, `probe`).
- **حافظهٔ داده و محتوا (Supabase):** پروژهٔ `yesseutgyatmxsaswghb` (PostgreSQL 17 + `pgvector` و جدول‌های `articles`, `sources`, `embeddings`).
- **افزونه‌های یک‌بارمصرف داخل مخزن** (`wp-content/plugins/`، نصب دستی از ZIP ریلیز، حذف پس از اجرا): `sa-editorial-fix` (یادداشت‌های ویرایشی)، `sa-faq-restore`، `sa-seo-meta-fix`، `sa-refs-tables-fix` ۱.۰.۰ (۲۰۲۶-۱۲-۰۲: نشانگرهای پانویس + لینک بیرونیِ آزاد + جدول‌ها → فهرست/حذف). الگوی مشترک: موتور مستقل از وردپرس + فیکسچر CLI در `build-gates.yml`، پیش‌نمایش → اعمال با پشتیبان → گزارش → بازگردانی.

## ۷. WP Persian Extractor
- **نسخهٔ تحویل:** `1.0.0`؛ هدف WordPress 6.4+ و PHP 8.1+؛ شاخهٔ `arena/4faa0c39-s-a-1`.
- **وضعیت ۲۰۲۶-۱۲-۲۰:** Stage 1–4 با PR #515 در `main` مرج شد؛ commit محصول `5c06a47916f73e05d429071a57e66173cc0a0ef3` و merge commit `5c060f089f44471d60b1ba3a4c021cf0ece09f1c`. موتور هفت extractor، چهار exporter، analyzer/dashboard با ۱۱ metric و دانلود امن پیاده و ۳۸ فایل محصول tracked است.
- **وابستگی‌ها:** PhpSpreadsheet `2.4.10`، TCPDF `6.11.4`، composer/pcre `3.2.0`، maennchen/zipstream-php `3.1.0`، markbaker/complex `3.0.2`، markbaker/matrix `3.0.1` و psr/simple-cache `3.0.0`؛ content-hash `7eae54478a27dd2d2d2d5fafd0708fce`. درخت vendor در Git ignore شده ولی کامل داخل ZIP است و از `composer.lock` قابل‌بازسازی است.
- **تحویل:** ZIP خصوصی Drive `1RK_3k78XqreuPXTcAVTaMDiGnqvdaNh5` با ۹۳۴ فایل/`17,058,077` بایت و SHA-256 `75bae5a8c1351a71208e8cf15176143c3404ee01a594ba7ca262262ffb071950`؛ سند ۳۲فایلی exact با Drive ID `1y1oZgvcPGQhe_J0FcchCQBl5abFnPPi3`.
- **QA/مرز:** هر دو CI محصول سبز و package smoke از ZIP استخراج‌شده با `package_smoke_rc=0` موفق بود (۷۱۵ PHP، XLSX/PDF و Vazirmatn بدون fallback). WordPress واقعی، Excel rendering، browser download، visual shaping فارسی PDF و error_log سایت verify نشده‌اند. Stage 5/6 شروع نشده و دو مرحله باقی است.

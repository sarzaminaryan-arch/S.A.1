# ثبت باگ‌ها و راه‌حل‌ها (Bugs & Root Causes)

> **Supersede وضعیت تحویل — ۲۰۲۶-۱۲-۲۰:** هر ورودی پایین که در زمان رفع «هنوز commit نشده» داشت، اکنون در commit محصول `5c06a47916f73e05d429071a57e66173cc0a0ef3` ثبت و با PR #515 / merge commit `5c060f089f44471d60b1ba3a4c021cf0ece09f1c` در `main` مرج شده است. package smoke نهایی نیز روی ZIP استخراج‌شده سبز بود؛ این یادداشت وضعیت تاریخی آن ورودی‌ها را supersede می‌کند.

[BUG-20261220-03] regex گستردهٔ جایگزینی `get_fields()` کد شش extractor را مصرف کرد

· وضعیت: **رفع‌شده در درخت کاری و با recovery exact + regression سبز؛ هنوز commit نشده.**
· علائم: جایگزینی broad DOTALL فقط بدنهٔ روش را هدف نگرفت و declarations/کد پس از آن را در شش extractor مصرف کرد.
· علت ریشه‌ای: regex بدون مرز دقیق روش روی چند فایل اعمال شد.
· مسیرهای امتحان‌شده و شکست‌خورده: تکرار همان broad regex مجاز نیست. recovery با مرز دقیق روش از `/tmp/arena-workspace/coding.patch` موفق شد؛ سپس `/tmp/wp-pe-revert-field-contract.py` قرارداد list-based `get_fields()` را عیناً به baseline بازگرداند.
· راه‌حل نهایی/گواه: تطبیق byte-for-byte interface و هفت extractor با baseline و اجرای Stage 2/3/4 سبز شد.
· فایل: `wp-persian-extractor/includes/extractors/*`
· تاریخ: ۲۰۲۶-۱۲-۲۰

---

[BUG-20261220-04] انتخاب فیلد نمایشی می‌توانست فیلد لازم analyzer را حذف و metric را کاذب صفر کند

· وضعیت: **رفع‌شده و با edge-case preview/analysis تأییدشده؛ هنوز commit نشده.**
· علائم: unchecking `content`, `categories`, `link_type`, `seo_title`, `meta_description` یا `noindex` می‌توانست ورودی analyzer را ناقص و نتیجه را گمراه‌کننده کند.
· علت ریشه‌ای: selection کاربر مستقیماً ورودی تحلیل شده بود، در حالی که برخی فیلدها برای محاسبهٔ metric الزامی‌اند نه صرفاً ستون نمایشی.
· راه‌حل نهایی: required-field map در handler merge می‌شود؛ posts `post_id/content/categories`، pages `page_id/content`، postmeta `post_id`، users `user_id`، comments `comment_id`، links `source_post_id/link_type` و SEO `post_id/seo_title/meta_description/noindex`. فیلدهای انتخابی و filters تب فعال حفظ می‌شوند؛ انتخاب خالی نوع‌ها نیز به تب فعال با همان merge fallback می‌کند.
· گواه: با ارسال فقط `post_id,title` همهٔ ۱۱ metric درست ماند و فیلدهای لازم در selections ظاهر شدند؛ raw data همچنان ذخیره/دانلود نمی‌شود. تست جداگانه با `analysis_types=[]` نیز content/categories را در fallback تک‌نوع تأیید کرد.
· فایل: `wp-persian-extractor/includes/class-export-handler.php`
· تاریخ: ۲۰۲۶-۱۲-۲۰

---

[BUG-20261220-05] dashboard یکی از ۱۱ metric analyzer را نمایش نمی‌داد

· وضعیت: **رفع‌شده و با DOM assertion تأییدشده؛ هنوز commit نشده.**
· علائم: analyzer کلید `posts_without_category` را برمی‌گرداند ولی dashboard ده کارت داشت.
· علت ریشه‌ای: فهرست دستی کارت‌ها با کلیدهای summary هم‌گام نشده بود.
· راه‌حل نهایی: کارت «نوشته‌های بدون دسته‌بندی» با `dashicons-category` بین میانگین محتوا و noindex اضافه و readme/PO به‌روز شد.
· گواه: تست DOM اکنون دقیقاً ۱۱ کارت با ترتیب و مقدار مطابق summary و عنوان فارسی/عدد/icon بررسی می‌کند.
· فایل: `wp-persian-extractor/admin/views/analysis-dashboard.php`, `/tmp/wp-pe-tests/stage4-dashboard-view.php`
· تاریخ: ۲۰۲۶-۱۲-۲۰

---


[BUG-20261220-02] regex اعتبارسنجی MIME در دانلود مرحله ۳ warning تولید می‌کرد

· وضعیت: **رفع‌شده در درخت کاری و با تست دانلود/admin-post تأییدشده؛ هنوز commit نشده.**
· علائم: نخستین اجرای isolated download با error handler سخت‌گیر به `preg_match(): Unknown modifier '$'` در `class-export-handler.php:150` ختم شد؛ چون warning به exception تبدیل شده بود، دانلود انجام نشد.
· علت ریشه‌ای: pattern با delimiter `#` نوشته شده بود اما character-class آن نیز `#` داشت؛ در PHP این کاراکتر باید escape شود یا delimiter متفاوتی انتخاب شود.
· مسیرهای امتحان‌شده: اجرای behavioral عادی این مسیر `download()` را به‌دلیل `exit` پوشش نمی‌داد؛ harness جداگانه با output buffer و `register_shutdown_function` لازم شد و باگ را آشکار کرد.
· راه‌حل نهایی: delimiter regex به `~` تغییر کرد. اجرای مجدد محتوا، MIME، Content-Disposition، Content-Length، nosniff، robots و `exit` را تأیید کرد؛ admin-post end-to-end و error log خالی نیز سبز شدند.
· فایل: `wp-persian-extractor/includes/class-export-handler.php`
· منبع: `/tmp/wp-pe-tests/stage3-download.php` و `stage3-admin-download.php` (موقت، خارج از Git)
· تاریخ: ۲۰۲۶-۱۲-۲۰

---


[BUG-20261220-01] فهرست صریح requireهای extractor با قاعدهٔ extensibility مرحله ۲ ناسازگار بود

· وضعیت: **رفع‌شده در درخت کاری و smoke-test شده؛ هنوز commit نشده.**
· علائم: بازبینی نهایی نشان داد `class-plugin.php` هر هفت class را جداگانه require می‌کرد؛ بنابراین افزودن extractor هشتم علاوه بر class و ثبت در manager، ویرایش loader را نیز لازم می‌کرد.
· علت ریشه‌ای: یکپارچه‌سازی اولیه به‌جای کشف خودکار فایل‌های extractor، فهرست دستی ساخته بود.
· مسیرهای امتحان‌شده: فهرست صریح `require_once` از نظر سینتکس سالم بود ولی شرط معماری را نقض می‌کرد و نگه داشته نشد.
· راه‌حل نهایی: بارگذاری interface به‌صورت صریح و سپس `glob(WP_PE_PATH . 'includes/extractors/class-*.php')` با بررسی `is_array`، مرتب‌سازی و `require_once` برای هر فایل؛ ثبت نوع همچنان فقط در `WP_PE_Extract_Manager::register_default_extractors()` انجام می‌شود. smoke-test واقعی بارگذاری `class-plugin.php` با mount، وجود هر هفت نوع و getter را تأیید کرد.
· فایل: `wp-persian-extractor/includes/class-plugin.php`, `wp-persian-extractor/includes/class-extract-manager.php`
· منبع: بازبینی کد مرحله ۲ و harness `/tmp/wp-pe-tests/plugin-integration.php` (موقت، خارج از Git)
· تاریخ: ۲۰۲۶-۱۲-۲۰

---


[BUG-20261218-02] داده‌های تاییدنشده و مغایرت آمار خانوار/شهرستان در `data/province-profiles.json`

· وضعیت: **رفع‌شده در بخش‌های سرشماری ۱۳۹۵ و شمار شهرستان (فاز `8` / `2.50.16` — قفل دائمی CI)**؛ فیلدهای تقسیمات زیرشهرستانی (`district_count`/`rural_district_count`/`city_count`/`settlement_count` با سال نقشهٔ مخلوط `1402`/`1403`)، `population_estimate` و `data/borders.php` (`verified: false`) همچنان در قرنطینهٔ `irangeo` هستند.
  - اصلاح `۱۲` فیلد در `data/province-profiles.json`: تعداد خانوار `۹` استان (تهران `4,748,863 → 4,288,563`، البرز `856,116`، اردبیل `377,423`، ایلام `159,310`، خراسان شمالی `254,747`، خوزستان `1,280,645`، زنجان `321,983`، فارس `1,443,027`، قم `383,532`؛ مجموع دقیق `24,196,035` برابر رسمی مرکز آمار، `DIFF = 0`)، جمعیت زنجان (`1,057,611 → 1,057,461`؛ مجموع `79,926,270`)، و شمار شهرستان `۲` استان (آذربایجان شرقی `23 → 22`، خوزستان `30 → 29`؛ مجموع `483` برابر `data/counties.php`). قفل CI در `irangeo/scripts/validate.py` و `irangeo/tests/test_phase8.py`.
· علائم: هنگام ممیزی منابع محلی برای موج ۱ فاز `5` مشخص شد `data/province-profiles.json` دارای برچسب `pending_direct_human_verification` و `map_year` مخلوط (`1402`/`1403`) است. مجموع `household_count` آن **`24,636,236`** است در برابر عدد رسمی سرشماری ۱۳۹۵ مرکز آمار ایران (**`24,196,035`**، اختلاف **`+440,201`**؛ تهران `4,748,863` در برابر `~4,287,733`). همچنین مجموع `county_count` آن **`485`** است در برابر **`483`** رجیستری `irangeo/registry/masters.json` (آذربایجان شرقی `23/22`، خوزستان `30/29`) و فیلد `population_estimate` نیز بدون منبع تأییدشده است. (همچنین `data/borders.php` دارای `'verified' => false` است.)
· علت ریشه‌ای: پرشدن پرونده از منابع غیرهم‌تراز و بدون ممیزی انسانی یا قفل CI علیه جمع‌های رسمی مرکز آمار ایران.
· راه‌حل: از ورود هرگونه شاخص از `data/province-profiles.json` (و `data/borders.php`) با اطمینان `A` به موج ۱ فاز `5` (`2.50.11`) جلوگیری شد (`DEC-20261218-05`) و تنها جدول‌های رسمی سرشماری ۱۳۹۰/۱۳۹۵ (`jalilian/iran2016census`، `208d713f…`) استفاده شدند. این فایل تا زمان ممیزی کامل انسانی و هم‌ترازی با مرکز آمار/وزارت کشور نباید به‌عنوان منبع `irangeo` استفاده شود.
· فایل: `wp-content/themes/sarzaminaryan-child/data/province-profiles.json`، `wp-content/themes/sarzaminaryan-child/data/borders.php`، `docs/live-site/rankings-2.50.11-status.md`
· تاریخ: ۲۰۲۶-۱۲-۱۸

---


[BUG-20261218-01] مغایرت مساحت ۷ استان در `data/region-facts.php` (از جمله مساحت پیش از ۱۳۸۹ تهران شامل البرز)

· وضعیت: **رفع‌شده و تأییدشده روی سایت زنده ✅ (`sa-gp-child 2.50.9`، PR #491 → `19d95ab`، `wp-agent` `50275574721` → `e445726`)**
· علائم: هنگام ممیزی فاز `3` (پایلوت تراکم جمعیت)، مجموع مساحت ۳۱ استان در `data/region-facts.php` (و به تبع آن `irangeo/registry/masters.json`) برابر **`1,638,053` کم²** به‌دست آمد که **`+9,282` کم²** بیشتر از جدول رسمی مرکز آمار ایران (**`1,628,771` کم²**) بود. بدترین مورد: تهران `18,814` کم² (دقیقاً `13,692 + 5,122` پیش از تفکیک البرز در ۱۳۸۹) همراه با البرز `5,833` کم² ثبت شده بود (دوبارشماری البرز!) که تراکم تهران را `705.2` به‌جای **`969.0`** نفر/کم² (`-27%` خطا) می‌کرد؛ یزد `76,469` به‌جای `73,477`، مرکزی `29,530` به‌جای `29,127`، خراسان رضوی `118,884` به‌جای `118,851`، ایلام `20,150` به‌جای `20,133` و چهارمحال و بختیاری `16,332` به‌جای `16,328` بود.
· علت ریشه‌ای: پروندهٔ اولیهٔ `region-facts.php` از `regions.json` (Iran Map v0.8.0) آورده شده بود و بدون قفل جمع مساحت ملی در CI نگهداری می‌شد؛ همچنین برخی ارقام به مرزهای پیش از ۱۳۸۹ تعلق داشتند.
· راه‌حل: اصلاح مستقیم هر ۷ ردیف در `data/region-facts.php` با جدول رسمی مرکز آمار ایران (مرزهای پس از تفکیک البرز ۱۳۸۹ و انتقال طبس ۱۳۹۱؛ `13,692 + 5,122 = 18,814` و `73,477 + 151,193 = 224,670`؛ مجموع دقیق **`1,628,771` کم²**)، بازسازی `irangeo/registry/masters.json`، و افزودن قفل دائمی `NATIONAL_AREA_KM2_1395 = 1_628_771` در `irangeo/scripts/validate.py`، `irangeo/tests/test_registry.py` و `tests/test-rankings.php`.
· فایل: `wp-content/themes/sarzaminaryan-child/data/region-facts.php`، `irangeo/registry/{__init__.py,masters.json}`، `irangeo/scripts/validate.py`، `irangeo/tests/test_registry.py`، `wp-content/themes/sarzaminaryan-child/tests/test-rankings.php`
· تاریخ: ۲۰۲۶-۱۲-۱۸

---


[BUG-20261217-01] هفت ایراد زنده روی `/rankings/` پس از نصب `sa-gp-child 2.50.4` (فاز F13)

· وضعیت: **رفع‌شده و تأییدشده روی سایت زنده ✅ (`2.50.5` در `50084656466` + اولویت `wp_robots=30` در `2.50.6`، اجرای `50088271258`)**
· علائم: در پروب زندهٔ `20261217-f13-rankings-probe.json` (اجرای `50076331897`) و ممیزی کد: (۱) `/rankings/?sa_lfs_csv=1` با `11,278` B و `cache: hit` ۳۲ خط HTML هشدار `Deprecated: fputcsv(): the $escape parameter must be provided...` (PHP 8.4 با `display_errors=On`) درون CSV چاپ کرد و مسیر فیزیکی سرور را افشا نمود؛ (۲) برگهٔ `8227` با `page.php` رندر شد و بدون `.sa-rank-page` هر ۱۰۱ قاعدهٔ `.sa-lfs__*` غیرفعال ماند؛ (۳) `lfsSelect()` در `rankings.js` در اولین انتخاب روی `.sa-lfs__hero` دستور `outerHTML = html` زد و کادر جست‌وجو را پاک کرد؛ (۴) `<h1>` انگلیسی `Rankings` ماند؛ (۵) نسبت‌دهی ODbL نقشه فقط در کامنت PHP بود و رندر نمی‌شد؛ (۶) `/rankings/?lfs=fars` و `/rankings/?indicator=population` با `robots: index, follow` ماندند؛ (۷) شمارش `better` در تساوی‌ها هم‌رتبه‌ها را کم نمی‌کرد (تهران ۲۳ به‌جای ۲۱؛ آذربایجان شرقی/گیلان ۱۲ به‌جای ۱۱).
· علت ریشه‌ای: (۱) PHP 8.4 پارامتر پنجم `$escape` را در `fputcsv()` الزامی کرده و هاست `display_errors=On` دارد (مرتبط با `V02`)؛ (۲) `sa_rankings_page_content()` بدون کلاس `.sa-rank-page` و بدون `template_include` برای برگهٔ خالی بود؛ (۳) اشتباه جایگزینی `outerHTML` به‌جای `insertAdjacentHTML('afterend', html)`؛ (۴) نبودن `template-rankings.php` روی `8227` و نبود فیلتر `the_title`؛ (۵) جاافتادن `<p class="sa-lfs__attrib">` و نبود تست رندر HTML در `test-rankings-lfs.php`؛ (۶) خارج‌ماندن `lfs`/`sa_lfs_csv` از `sa_rankings_robots()`؛ (۷) فرمول `total - rank` به‌جای `max(0, total - rank - count($peers))`. ضمن آن‌که `test-rankings-lfs.php` اصلاً در `build-gates.yml` اجرا نمی‌شد.
· راه‌حل: (۱) `fputcsv(..., ',', '"', '')` + `DONOTCACHEPAGE` + `litespeed_control_set_nocache` + `X-Robots-Tag: noindex, nofollow` (و یادآوری خاموش‌کردن `display_errors` هاست به مالک)؛ (۲) `sa_rankings_template_include()` برای برگهٔ خالی بدون قالب اختصاصی (الگوی `inc/dashboard.php`) + پوشش `.sa-rank-page.sa-rank-page--embed` در `sa_rankings_page_content()`؛ (۳) `insertAdjacentHTML('afterend', html)` وقتی کارت/پیام قبلی نیست؛ (۴) `sa_rankings_filter_title()`؛ (۵) افزودن خط ODbL داخل `sa_rankings_lfs_map_html()`؛ (۶) بررسی صریح `lfs`/`sa_lfs_csv` و پارامترهای کوئری رتبه‌بندی در `sa_rankings_robots()` بدون دست‌زدن به `sa_rankings_request_args()`؛ (۷) کم‌کردن هم‌رتبه‌ها در PHP و payload JS؛ و افزودن تست‌های رگرسیون به `test-rankings-lfs.php` + اتصال آن به `build-gates.yml`.
· فایل: `inc/rankings-lfs.php`، `inc/rankings.php`، `assets/js/rankings.js`، `assets/css/rankings.css`، `tests/test-rankings-lfs.php`، `.github/workflows/build-gates.yml`
· تاریخ: ۲۰۲۶-۱۲-۱۷

---


[BUG-20261216-01] شکست `collect.yml` (run `49787061836`) در ۱۹ ثانیه با پوشهٔ خالی `reports/`

· وضعیت: **رفع و در `main` ادغام شد (`PR #472` / `8dde0fec`) — اجرای زندهٔ `49921692965` نشان داد ۰/۵ Secret تنظیم است**
· علائم: اجرای دستی `Collect search and analytics reports` (`49787061836`) در ۱۹ ثانیه با کد خروج `1` متوقف شد؛ هیچ فایل `*-ERROR.txt` یا گزارشی در `reports/` ساخته نشد و `upload-artifact` هم روی `if-no-files-found: error` شکست خورد.
· علت ریشه‌ای: `scripts/collect.py` (PR #470) تابع `google_credentials()` را پیش از حلقهٔ `try/except` صدا می‌زد. در GitHub Actions رازِ تنظیم‌نشده به‌صورت رشتهٔ خالی `""` وارد `env` می‌شود؛ نبود یا خرابی `GOOGLE_SERVICE_ACCOUNT_JSON` باعث کرش فوری پیش از اجرای Bing و پیش از ساخت هر `*-ERROR.txt` می‌شد. علاوه بر این، `os.environ['...']` رشتهٔ خالی را رد نمی‌کرد، فقط JSON خام پذیرفته می‌شد، بازآزمایی/تایم‌اوت سوکت Google نبود و `str(exc)` در خطای Bing می‌توانست `apikey` داخل URL را دربر گیرد.
· راه‌حل: بارگذاری تنبل و کش‌شدهٔ `google_credentials()` درون `try/except`، بررسی وجود/غیرخالی‌بودن ۵ راز (صرفاً بولی، بدون چاپ مقدار)، پشتیبانی از JSON خام (با حذف BOM) و `base64` و اعتبارسنجی فیلدها، نرمال‌سازی `GA4_PROPERTY_ID`، `socket.setdefaulttimeout(60)` و `num_retries=3` برای GSC/GA4، بازآزمایی ۳نوبته و جداسازی ۴ endpoint برای Bing با پیام خطای امن (بدون `apikey`)، تولید همیشگی `summary.json`/`summary.md` و انتشار در `GITHUB_STEP_SUMMARY`، و ۱۰ آزمون آفلاین در `scripts/test_collect.py` (متصل به `build-gates.yml`). راهنما: `docs/ops/ANALYTICS-COLLECT-SETUP.md`.
· فایل: `scripts/collect.py`، `scripts/test_collect.py`، `.github/workflows/collect.yml`، `.github/workflows/build-gates.yml`، `docs/ops/ANALYTICS-COLLECT-SETUP.md`
· تاریخ: ۲۰۲۶-۱۲-۱۶

---

[BUG-20261214-01] ۴۰۳ «Access to this resource on the server is denied!» برای یک گوشی با VPN در حالی که سایت از بیرون سالم است

· وضعیت: **سایت سالم است؛ بلاک روی IP همان اتصال (خروجی VPN) محتمل‌ترین علت است — منتظر نتیجهٔ تست بدون VPN و پاسخ پشتیبانی میزبان**
· علائم: اسکرین‌شات گوشی در ۱۴۰۵/۰۹/۲۳ ۲۲:۱۸ با VPN روشن: صفحهٔ `403 Forbidden — Access to this resource on the server is denied!` روی دامنهٔ اصلی؛ همهٔ مرورگرهای همان گوشی همین را می‌دهند.
· سنجش همان روز (رانر GitHub، `site-probe.yml`، run `49402932348`، job `probe` `152057379062`، ۲۱:۵۷–۲۱:۵۸ UTC): **۳۱ از ۳۸ مسیر ۲۰۰**، صفر ۴۰۳، صفر نشانهٔ «Access … denied»؛ پنج ۳۰۱ عمدی (`/ostan/tehran/`، `/city/bushehr-city/`، `/city/borazjan/`، `/?p=2246`، `/policy/`)، یک ۴۰۱ عادی برای ping بی‌احراز هویت ایجنت، `/this-page-should-be-404-xyz/` → ۴۰۴ درست. `/`، `/wp-login.php` (۲۰۰ noindex)، `/wp-json/`، `/province/tehran/`، `/city/tabriz/`، `/travel-guide/`، `/wp-sitemap.xml` سالم. DNS: `A → 88.135.68.12`، بدون AAAA.
· علت ریشه‌ای (تشخیص محتمل، نه قطعی): صفحهٔ ۴۰۳ پیش‌فرض **LiteSpeed** در cPanel پیش از وردپرس برگشته؛ محتمل‌ترین لایه‌ها: IP Blocker سی‌پنل یا Imunify360/CSF/ModSecurity میزبان برای IP خروجی VPN، قاعدهٔ `Deny`/`[F]` در `.htaccess` هاست، یا per-client throttle لایت‌اسپید. Wordfence/iThemes روی سایت نیست و کد قالب هیچ ۴۰۳ صفحه‌ای نمی‌سازد؛ جست‌وجوی `Deny from`/`Require all denied` در مخزن فقط `.htaccess` پوشهٔ پشتیبان `inc/guide-migrate.php` (`wp-content/sa-guide-backups/`) را نشان می‌دهد که بی‌ربط به ریشه است.
· مسیرهایی که امتحان شد و شکست خورد: —
· راه‌حل پیشنهادی (دستور کار مالک، `docs/ops/403-BLOCKED-VISITOR-2026-12-14.md`): ۱) تست بدون VPN؛ ۲) دیدن IP لحظهٔ بلاک (بدون ارسال در چت)؛ ۳) سی‌پنل ← Security → IP Blocker؛ ۴) Metrics → Errors برای ModSecurity/Rule ID؛ ۵) تیکت به میزبان‌فا (`91001379 - 021`) با زمان/IP و اسکرین‌شات. `site-probe.yml` دستی ابزار «سایت سالم است یا نه» با کد وضعیت واقعی است.
· فایل/خط درگیر: `docs/ops/403-BLOCKED-VISITOR-2026-12-14.md`، `tools/ops/probe_urls.py`، `.github/workflows/site-probe.yml`
· منبع: اسکرین‌شات مالک (۲۰۲۶-۱۲-۱۴) + run `49402932348` + DNS گوگل DoH
· تاریخ: ۲۰۲۶-۱۲-۱۴

---

[BUG-20261208-07] ماندن `active['intent']` گام قبلی در `job_state.py` و شکار نشدن `TimeoutError` در `Client.call()` مانع بازآزمایی خودکار تایم‌اوت `GET` شد

· وضعیت: **رفع شد در PR #407 (`d4dbede`) و تأییدشده در runهای `48224828504` و `48225487159`**
· علائم: در اجرای `48223050804`، هفت شهرستان دستهٔ ت با موفقیت منتشر شدند؛ در آغاز گام ۹ (`buin-zahra`، شناسهٔ `355`) درخواست پیش‌ازنوشتن `GET /post/355` دچار تایم‌اوت خواندن سوکت (`The read operation timed out`) شد و با وجود `retry_attempts: 4` بدون بازآزمایی متوقف گردید و وضعیت ژورنال نیز به `manual reconciliation required` رفت.
· علت ریشه‌ای: دو نقص هم‌زمان: (۱) `after_step()` و `before_step()` در `tools/wp-agent/job_state.py` کلید `active['intent']` گام قبلی (`target: 460`) را پاک نمی‌کردند؛ بنابراین `_can_retry_after_error()` تصور می‌کرد یک `POST` در جریان بوده، `/post/460` را بررسی می‌کرد (`match`) و بازآزمایی گام ۹ را رد می‌کرد؛ (۲) `Client.call()` فقط `urllib.error.URLError` را می‌گرفت، در حالی که تایم‌اوت خواندن در `http.client` استثنای مستقیم `TimeoutError` (زیرکلاس `OSError`، نه `URLError`) پرتاب می‌کند.
· راه‌حل: پاک‌سازی `active.pop("intent", None)` در `before_step` و `after_step` در `job_state.py`، و شکار `(urllib.error.URLError, TimeoutError, OSError)` در `Client.call()` در `wp_agent.py`.
· فایل: `tools/wp-agent/job_state.py`، `tools/wp-agent/wp_agent.py`
· تاریخ: ۲۰۲۶-۱۲-۰۸

---

[BUG-20261208-06] خطای موقت `Errno 111 Connection refused` روی کارگرهای PHP در LiteSpeed بلافاصله پس از `cache-purge` کامل در `theme-update` و ذخیره نشدن رسید در خطای سطح بالا

· وضعیت: **رفع شد در PRهای #405 و #406 (`fb79d8a`, `183e3d8`) و تأییدشده در run `48222579920`**
· علائم: بلافاصله پس از نصب ZIP قالب `2.44.0` و اجرای `cache-purge` سراسری، پروب فوری صفحهٔ اصلی به کارگر بازراه‌اندازی‌شوندهٔ LiteSpeed برخورد کرد (`Connection refused`) و باعث بازگشت خودکار یا خطای سطح بالای بدون فایل رسید شد.
· راه‌حل: افزودن بازآزمایی ۳نوبتهٔ خطاهای سوکت/TCP در `probe_url()`، مکث استقرار ۸ثانیه‌ای کارگرهای LiteSpeed پس از پاک‌سازی کش قالب + پاس دوم پروب در `cmd_theme_update()`، ذخیرهٔ حتماً رسید `results/<job>.json` در بلوک `except AgentError` سطح بالا، و افزودن فیلد `acknowledge_reconciled_job` برای تأیید صریح وضعیت بررسی‌شده در جاب جایگزین.
· فایل: `tools/wp-agent/wp_agent.py`، `tools/wp-agent/job_state.py`
· تاریخ: ۲۰۲۶-۱۲-۰۸

---

[BUG-20261208-05] متن‌ها پر از «به گفتهٔ/به گزارش/به معرفی/همان منبع» بودند؛ استناد درون‌متنی جایی در سند نبود

· وضعیت: **رفع شد + گارد + قاعدهٔ دائمی**
· علائم: مالک هنگام خواندن صفحه‌های تازه‌منتشرشده خشمگین شد: هر خط «به گفتهٔ …»، «به گزارش خبرگزاری …»، «همان معرفی …» داشت؛ در حالی که قاعده این است که راوی با صدای خودش (به‌عنوان کسی که مطالعه کرده) بنویسد و منابع فقط در پایان صفحه بیاید.
· شمارش: ۴۵۱ مورد در **بدنهٔ** ۱۳۳ فایل (بدون احتساب `sa_sources`)؛ بیشتر در بخش `modern` (۲۶۶ مورد).
· علت ریشه‌ای: هیچ بندی در `county-selected-template.md` استناد درون‌متنی را صریح ممنوع نکرده بود و هیچ گاردی آن را نمی‌گرفت؛ قالب‌های نسل قبل («بر پایهٔ گزارش …») هم در فایل‌های قدیمی تکثیر شده بود.
· راه‌حل: (۱) §۹٫۱ در سند اصلی + قانون ۱۴ در `AGENTS.md`؛ (۲) `check_voice()` در `replace_src/check_template.py` که هر صفحهٔ حاوی این الگوها را FAIL می‌کند (CI روی همهٔ صفحه‌های بازسازی‌شده اجرا می‌شود) + تست در `test_county_template.py`؛ (۳) `replace_src/voice_strip.py` برای پاک‌سازی: بند استنادِ آغاز/میان جمله حذف می‌شود، تاریخ و عدد می‌ماند، «همان معرفی می‌گوید X» به «X» تبدیل می‌شود، و جمله‌های سخت دست‌نخورده در فهرست «نیازمند دست» می‌آیند.
· نتیجه: ۱۴۹ جمله خودکار + ۴۹ جملهٔ موج ۲۵ دستی + ۵۹ بازنویسی دستی دیگر؛ **موج ۲۵ صفر مورد**؛ ۴۹ جمله در پیش‌نویس‌های w26–w34 می‌ماند که با گارد جدید منتشر نمی‌شوند.
· فایل: `docs/live-site/county-selected-template.md`، `AGENTS.md`، `replace_src/check_template.py`، `replace_src/voice_strip.py`، `test_county_template.py`
· تاریخ: ۲۰۲۶-۱۲-۰۸

---

[BUG-20261208-04] بعد از هر انتشار، `main` هیچ run سبزِ Build gates نداشت و انتشار بعدی همیشه با «Build gate waiting» می‌بست

· وضعیت: **رفع شد (استثنای محدود و ممیزی‌پذیر)**
· علائم: پس از انتشار موفق دستهٔ ب (run `47996138343`، کمیت نتیجه `b45e8e2`)، اجرای دستهٔ پ در گام «Verify build gates for this exact commit» فوراً `failure` شد؛ `gh run list` نشان داد برای `b45e8e2` هیچ Build gates‌ای وجود ندارد.
· علت ریشه‌ای: کمیت نتیجهٔ `wp-agent` با `GITHUB_TOKEN` روی `main` فرستاده می‌شود و گیت‌هاب برای کمیت‌های همان توکن گردش‌کار `push` اجرا نمی‌کند؛ `check_build_gate.py` هم فقط گیتِ **همان SHA** را می‌پذیرفت. پس هر انتشار، انتشار بعدی را قفل می‌کرد (سند قبلی فقط راه‌حل دستی «PR حافظه ادغام کن» داشت).
· راه‌حل: `check_build_gate.py` حالا اگر برای `HEAD` **هیچ** run‌ای نباشد، نزدیک‌ترین جدِ سبز را می‌پذیرد به شرطی که `gh api compare` نشان دهد همهٔ فایل‌های فاصله فقط از `tools/wp-agent/results/`، `tools/wp-agent/state/` یا `backup/agent/` هستند؛ اگر حتی یک فایل محتوا/کد/گردش‌کار/حافظه در فاصله باشد، یا برای HEAD run ناتمام/ناموفق وجود داشته باشد، دروازه مثل قبل بسته می‌ماند. ۹ تست تازه در `test_build_gate.py` (شامل «تغییر محتوا در فاصله ⇒ بسته» و «run ناتمام HEAD ⇒ بسته»).
· شاهد روی مخزن واقعی: `GATE_SHA=b45e8e2…` با جدِ سبز `05e029f` ⇒ «touches only publisher output — allowed».
· فایل: `tools/wp-agent/check_build_gate.py`، `tools/wp-agent/test_build_gate.py`
· تاریخ: ۲۰۲۶-۱۲-۰۸

---

[BUG-20261208-03] گام «Reciprocal county link counts» با ۴۸۰ رندر سریالِ PHP ‏۲m۴۲s طول می‌کشید و کل چک را از سقف سه‌دقیقه‌ای رد می‌کرد

· وضعیت: **رفع شد**
· علائم: زمان‌سنجی گام‌های jobِ `Persian lint + county template + photo rules` در اجرای `47987510263`: تنها گام سنگین، «Reciprocal county link counts and rendered destination checks» با **04:34:19→04:37:01 = ۲m۴۲s**؛ بقیهٔ گام‌ها ۰–۶ ثانیه. نتیجه: هیچ انتظاری برای PR نمی‌توانست زیر سه دقیقه بماند (`wait_run.py` روی بودجهٔ ۱۵۰s تمام شد).
· علت ریشه‌ای: `tools/live-site/render_contract_fixture.py` برای هر صفحه یک `php render.php <id> <kind> <slug>` جدا و **یکی‌پس‌از‌دیگری** اجرا می‌کرد (۴۸۰+ صفحه) در حالی که رندرها کاملاً مستقل و فقط‌خواندنی‌اند.
· راه‌حل: تابع `render_all(php, wp, pages, jobs=4)` با `ThreadPoolExecutor` + پرچم `--jobs`/`SA_RENDER_JOBS`؛ ترتیب و بایت‌های خروجی و **همهٔ همان assertionها** حفظ شدند (یا=۴۸ با پشتیبان). یک retry روی خطای موقت قفل SQLite. تست: `tools/live-site/test_render_fanout.py` (برابری سری/موازی، سرعت، انتشار خطا، کران jobs) در همان گام Build gates.
· فایل/خط درگیر: `tools/live-site/render_contract_fixture.py`، `tools/live-site/test_render_fanout.py`، `.github/workflows/build-gates.yml`
· تاریخ: ۲۰۲۶-۱۲-۰۸

---

[BUG-20261208-02] یک `- name:` بدون گیومه در `build-gates.yml` کل گردش‌کار را نامعتبر کرد؛ run با صفر job شکست خورد و خودِ گیت نتوانست خرابی‌اش را گزارش کند

· وضعیت: **رفع شد + گارد مستقل افزوده شد**
· علائم: پس از افزودن گام «Bounded CI waiter (owner rule: never wait more than three minutes)» به `build-gates.yml` در PR #394، اجرای `47989177562` با نام خودِ فایل (`.github/workflows/build-gates.yml`) در چند ثانیه `failure` شد، بدون هیچ job؛ `gh pr checks` هم چیزی جز `check-protected-files` نشان نمی‌داد.
· علت ریشه‌ای: مقدار `name:` بدون گیومه حاوی `: ` بود (دقیقاً همان الگوی `[LEARN-20261127-02]`). پارسر YAML کل فایل را رد می‌کند، GitHub گردش‌کار را نامعتبر می‌داند و صفر job می‌سازد. چون فایلِ خراب **خودِ Build gates** بود، هیچ گامی داخل همان گردش‌کار نمی‌توانست آن را بگیرد.
· راه‌حل: (۱) نام گام گیومه شد؛ (۲) `tools/wp-agent/check_workflows_yaml.py` همهٔ `.github/workflows/*.yml` را با PyYAML می‌خواند و نبودِ `jobs`/`steps`/`run|uses` را هم می‌گیرد؛ (۳) گام اجرای همین گارد به `protect.yml` (گردش‌کار مستقل روی هر PR) اضافه شد تا خرابی `build-gates.yml` هرگز بی‌صدا ادغام نشود؛ (۴) `test_check_workflows_yaml.py` (شامل بازتولید همان خطای «کولون بدون گیومه») به `Build gates` اضافه شد.
· فایل/خط درگیر: `.github/workflows/build-gates.yml`، `.github/workflows/protect.yml`، `tools/wp-agent/check_workflows_yaml.py`، `tools/wp-agent/test_check_workflows_yaml.py`
· تاریخ: ۲۰۲۶-۱۲-۰۸

---

[BUG-20261208-01] `gh run watch` بیش از سه دقیقه بی‌خروجی معلق می‌ماند، در حالی که خودِ run ۸۷ ثانیه‌ای تمام شده است

· وضعیت: **رفع شد — ابزار جانشین `tools/wp-agent/wait_run.py` + قاعدهٔ سه دقیقه در `AGENTS.md`**
· علائم: پس از `gh workflow run wp-agent.yml -f job=tools/wp-agent/jobs/20261208-w25-batch-a-tidy.json`، دستور `timeout 900 gh run watch 47988696385 --exit-status | tail -8` بیش از سه دقیقه هیچ خروجی نداد و نشست قطع شد؛ همان run در `04:43:11→04:44:38` (۸۷ ثانیه) با موفقیت تمام شده بود و هیچ گامی معلق نبود.
· علت ریشه‌ای: خودِ اجرا سالم بود؛ **ابزار انتظار** مشکل بود. `gh run watch` جریان زنده می‌فرستد و در نشست غیرتعاملی (بدون TTY، خروجی پایپ‌شده به `tail`) می‌تواند تا پایان بی‌پیام بماند؛ سقف `timeout 900` هم بسیار بالاتر از آستانهٔ سه‌دقیقه‌ای مالک بود، پس توقف زودهنگام هم نداشت. آزمون دوباره روی همان runِ تمام‌شده فوراً با کد `0` خارج شد → نشان می‌دهد مشکل در حالت «در حال اجرا» است، نه در شناسه یا احراز هویت.
· راه‌حل: (۱) ابزار تازهٔ `tools/wp-agent/wait_run.py` که با سقف پیش‌فرض ۱۵۰ ثانیه، هر ۸ ثانیه `gh run view <id> --json status,conclusion,jobs` (GraphQL) را می‌خواند، گامِ در حال اجرا و زمانش را چاپ می‌کند و در پایان بودجه با کد `2` و پیام «دیگر منتظر نمان» + دیپ‌لینک خارج می‌شود؛ (۲) `AGENTS.md` بازنویسی شد: هر انتظار حداکثر ۱۸۰ ثانیه، `gh run watch` ممنوع، `gh pr checks --watch` فقط با `timeout 180`؛ (۳) تست `test_wait_run.py` (بودجه، موفقیت، شکست، سقف) در CI.
· فایل/خط درگیر: `tools/wp-agent/wait_run.py`، `tools/wp-agent/test_wait_run.py`، `AGENTS.md` §انتظار برای CI، `docs/live-site/RUNBOOK-w23-plus-2026-12-06.md` §۱۸
· تاریخ: ۲۰۲۶-۱۲-۰۸

---

[BUG-20261203-01] شکست `wp-agent.yml` روی کارهای مستقیم `outbox` با `404 sa_agent_no_ready_article` (`sync_ready_article: true`)

· وضعیت: **رفع شد در مسیر A (`w02` و `w01`، runهای `47025938088` و `47027702894`)**
· علائم: اجرای `wp-agent.yml` (`47024378804`) روی گام دوم (`rasht`) با خطای `HTTP 404` و کد `sa_agent_no_ready_article` متوقف شد، در حالی که `content_file` و `meta_file` درست بودند.
· علت ریشه‌ای: در `wp-content/themes/sarzaminaryan-child/inc/agent-bridge.php` وقتی `"sync_ready_article": true` ارسال شود، تابع `sa_agent_resolve_ready_sync_args()` فقط پوشهٔ `ready-articles/` داخل قالب را جست‌وجو می‌کند و `fields`/`meta` ارسالی از `outbox` را نادیده می‌گیرد. به‌علاوه، وجود فایل نتیجهٔ شکست‌خورده در `tools/wp-agent/results/<job>.json` باعث می‌شود اجرای دوبارهٔ همان نامِ job رد (skip) شود.
· راه‌حل: در کارهای مستقیم `outbox` مسیر A هرگز `"sync_ready_article": true` نگذارید و برای اجرای مجدد، نام job تازه بسازید (`20261203-w02-publish.json`). مستند کامل: `docs/live-site/path-a-runbook-lessons-2026-12-03.md`.
· تاریخ: ۲۰۲۶-۱۲-۰۳

---

[BUG-20261203-02] قفل شدن `wp-agent.yml` پس از کمیت نتایج ربات یا با وجود سبز بودن `workflow_dispatch` `Build gates`

· وضعیت: **تشخیص‌داده‌شده و مستندشده (`47026728407`)**
· علائم: پس از آنکه اجرای موفق `w02` فایل نتیجه را روی `main` کمیت کرد (`cb0444e`)، اجرای بعدی `wp-agent.yml` برای `w01` با خطای `Build gate waiting; production is blocked` متوقف شد — حتی پس از اجرای دستی `gh workflow run build-gates.yml --ref main` (`47026249019`).
· علت ریشه‌ای: (۱) کمیت‌های خودکار `GITHUB_TOKEN` رویداد `push` نمی‌سازند؛ (۲) `tools/wp-agent/check_build_gate.py` صراحتاً `event == 'push'` روی شاخهٔ `main` را شرط گذاشته و اجرای `workflow_dispatch` را نمی‌پذیرد.
· راه‌حل: پس از کمیت نتایج توسط `wp-agent.yml`، تغییر بعدی (مثل به‌روزرسانی `.memory/wiki/`) را با PR روی `main` ادغام کنید تا یک `Build gates` واقعی با `event == 'push'` روی `HEAD` جدید `main` سبز شود، و سپس `wp-agent.yml` را اجرا کنید.
· تاریخ: ۲۰۲۶-۱۲-۰۳

---

[BUG-20261203-03] خطای دسترسی فایل‌سیستم پیشخوان در درون‌ریزی ZIP (`county-import.php`)

· وضعیت: **دور زده شد با سیاست دو-مسیره (مسیر A)**
· علائم: هنگام آپلود ۱۰ ZIP موج `w01` در پیشخوان وردپرس، هر ۱۰ مورد خطای «باز کردن ZIP ممکن نشد؛ دسترسی به فایل‌سیستم امکان‌پذیر نیست» دادند.
· راه‌حل: بر اساس `docs/live-site/publish-policy-2026-12-03.md`، مسیر A (انتشار مستقیم از راه `wp-agent.yml`) مسیر پیش‌فرض است و هر ۱۰ شهرستان `w01` از همین راه روی سایت زنده منتشر شدند (`47027702894`).
· تاریخ: ۲۰۲۶-۱۲-۰۳

---

[BUG-20261130-01] زنجیرهٔ جاذبه با مقدار roadmap غیرنگاشت crash می‌کرد

· وضعیت: اصلاح محلی در این شاخه؛ CI هنوز اجرا نشده است.
· علائم: `chain.py` در مرحلهٔ اسکیما روی `(fm.get('roadmap') or {}).get(...)` با `AttributeError` متوقف می‌شد؛ parser اختیاری frontmatter می‌تواند `roadmap` را رشته بدهد.
· علت ریشه‌ای: فرض بدون type-check دربارهٔ مقدار nested YAML در `stage3_schema` و استفاده از `\s*` در fallback parser که می‌توانست از مرز خط بگذرد.
· راه‌حل: type-check برای roadmap و محدودکردن whitespace parser به space/tab؛ وابستگی PyYAML برای تست schema در `tools/attraction-pipeline/requirements.txt` ثبت و regression test به build-gates افزوده شد.
· فایل‌ها: `tools/attraction-pipeline/chain.py`, `test_chain.py`, `requirements.txt`, `.github/workflows/build-gates.yml`.
· آزمون محلی: `test_chain.py` با PyYAML پاس شد. کل زنجیرهٔ محتوا هنوز برای انتشار قرمز است؛ این اصلاح فقط crash parser را رفع می‌کند.
· تاریخ: ۲۰۲۶-۱۱-۳۰

---

> **قانون ضد تکرار:** هرگز راه‌حلی که یک بار شکست خورده را بدون دلیل جدید تکرار نکن. پیش از هر اصلاح، این فایل را چک کن.

---

[BUG-20261128-03] افشای مسیر مطلق سرور روی صفحهٔ عمومی شهرستان (Array to string)

· وضعیت: **رفع شد در v2.24.25**
· علائم: وسط `/city/tabriz/` این متن چاپ می‌شد: `Warning: Array to string conversion in /home/haftpair/public_html/wp-includes/formatting.php on line 1128` و بعد `Array`.
· علت ریشه‌ای: `sa_county_profile()` مقدار `divisions` را آرایه برمی‌گرداند (`array('بخش'=>'۳','شهر'=>'۴',...)`)، و `single-city.php` آن را مستقیم به `esc_html()` می‌داد. `esc_html` روی آرایه هم هشدار می‌دهد و هم رشتهٔ `Array` چاپ می‌کند؛ نمایش `wp-includes/...` مسیر سرور را لو می‌دهد.
· راه‌حل: قالب آرایه را به «۳ بخش · ۴ شهر · ۷ دهستان · ۹۰ روستا» تبدیل می‌کند، صفر/خالی را دور می‌ریزد و متای رشته‌ای قدیمی را عبور می‌دهد.
· نگهبان: `tools/live-site/test_no_array_cast.py` (هر `esc_html`/`esc_attr` روی متغیرِ آرایه‌ای) + `test_no_array_cast_selftest.py` (اثبات کارکرد نگهبان) + `tests/test-county-divisions.php`.
· درس: هشدار PHP روی سایت زنده فقط «زشتی» نیست؛ **افشای اطلاعات** است. هر warning تولیدی باید باگ بدانیم.
· تاریخ: ۲۰۲۶-۱۱-۲۸

---

[BUG-20261128-02] قالبِ نصب‌شده روی سایت ۲٫۲۴٫۲۲ بود، پس اصلاح ۲٫۲۴٫۲۴ هرگز اجرا نشد

· وضعیت: **ریشهٔ واقعیِ ادامهٔ ۴۰۴ها** — تشخیص با درخواست مستقیم فایل نسخه.
· علائم: `‎/province/tehran/` همچنان ۴۰۴، در حالی که نقشهٔ سایت همان نوع‌ها ۲۰۰ است و `‎/wp-admin/` هم ۳۰۲ سالم می‌دهد.
· علت ریشه‌ای: `GET /wp-content/themes/sarzaminaryan-child/style.css` مقدار `Version: 2.24.22` را برگرداند. ماژول `inc/rewrite-heal.php` که در `2.24.24` اضافه شد، روی هاست وجود نداشت. **«مرج در GitHub» با «نصب روی سایت» یکی نیست.**
· شاهد دوم: نقشه‌های `wp-sitemap-posts-{province,city,attraction,guide}-1.xml` همه ۲۰۰ و پر از URL درست‌اند، ولی همان مسیرها ۴۰۴ می‌دهند ⇒ داده و پست‌تایپ سالم، قاعدهٔ rewrite ناقص.
· مسیرهایی که امتحان شد و شکست خورد:
  - «حذف `rewrite_rules` از phpMyAdmin» به‌تنهایی: وردپرس آن را با **همان** مجموعهٔ ناقص بازمی‌سازد (چون عاملِ نقص، ترتیب/زمان بازسازی است نه خودِ ردیف).
  - `r.jina.ai` برای گرفتن کد وضعیت: برای همه چیز ۴۰۳ می‌دهد (از طرف خود jina).
  - شکستن کش با `?cb=`: LiteSpeed در تنظیمات پیش‌فرض query string را از کلید کش حذف می‌کند، پس این آزمون نتیجهٔ قطعی نمی‌دهد.
· راه‌حل: `docs/ops/OWNER-STEPS-404-FIX.md` — نصب ۲٫۲۴٫۲۴ + ذخیرهٔ «پیوندهای یکتا» با نوع‌های محتوا ثبت‌شده + Purge All.
· درس دائمی: **پیش از هر تشخیصِ «کد ما کار نکرد»، نسخهٔ نصب‌شده را از `style.css` بخوان.**
· تاریخ: ۲۰۲۶-۱۱-۲۸

---

[BUG-20261128-01] مسیرهای استان/شهرستان/جاذبه ۴۰۴ می‌دهند در حالی که صفحه‌های ساده سالم‌اند (rewrite_rules کهنه)

· وضعیت: **ریشه شناسایی شد؛ اصلاح در قالب v2.24.24 آماده است** (PR #186). رفع فوری دستی: تنظیمات → پیوندهای یکتا → ذخیره.
· علائم: `‎/`، `‎/about/`، `‎/contact/`، `‎/dashboard/`، `‎/privacy/`، `‎/editorial-policy/` = ۲۰۰؛ اما `‎/province/`، `‎/province/tehran/`، `‎/province/fars/`، `‎/city/`، `‎/city/tabriz/`، `‎/attraction/`، `‎/attraction/bisheh-waterfall-dorud/`، `‎/travel-guide/`، `‎/wp-sitemap.xml` = **۴۰۴** (قالب «صفحه پیدا نشد»، نه ۵۰۰).
· علت ریشه‌ای (Root Cause): پس از تغییر دامنه در پنل میزبان، `siteurl`/`home` درست شدند اما `rewrite_rules` ذخیره‌شده بازسازی نشد؛ پس مسیر زیبا به پرس‌وجو تبدیل نمی‌شد. **داده، نوع‌محتوا و قالب همه سالم بودند.**
· آزمون قطعی (یک خط): `‎/?province=tehran` → ۲۰۰ با عنوان «استان تهران؛ راهنمای ۱۶ شهرستان»؛ در همان حال `‎/province/tehran/` → ۴۰۴. اگر این دو با هم این‌طور باشند، مشکل فقط بازنویسی است.
· مسیرهایی که امتحان شد و شکست خورد:
  - **`fetch_page` تنها، بدون کد وضعیت**: فقط «Failed to fetch page» می‌دهد و ۵۰۰/۴۰۳/۴۰۴/timeout را از هم جدا نمی‌کند → تشخیص گمراه‌کننده. **هرگز بر مبنای آن «سایت خراب است» اعلام نکن.**
  - **`r.jina.ai`**: برای همهٔ آدرس‌ها (حتی صفحهٔ اصلی) ۴۰۳ می‌دهد؛ از طرف خود jina است، نه سایت → **فرضیهٔ ۴۰۳ باطل شد؛ دوباره امتحان نشود.**
  - **curl/proxy محلی**: TLS EOF (شبکهٔ سندباکس به IPهای ایرانی بسته است).
· راه‌حل نهایی: `inc/rewrite-heal.php` (v2.24.24) — اثر انگشت (نسخهٔ قالب + ساختار پیوند + نامک پایهٔ موجودیت‌ها) + بررسی وجود قاعدهٔ آرشیو هر موجودیت فعال؛ اگر کهنه بود یک بار `flush_rewrite_rules( false )` + پاک‌سازی کش LiteSpeed. اگر بازسازی اثر نکند، یک ساعت خود را خاموش می‌کند (بدون flush در هر درخواست).
· نکتهٔ پیاده‌سازی: کلید `rewrite_rules` وردپرس **بدون `^`** ذخیره می‌شود (`'province/?$'`)، وگرنه مقایسه همیشه ناسازگار می‌شود و در هر درخواست flush می‌کند. آزمون CI همین را گرفت.
· فایل/خط درگیر: `wp-content/themes/sarzaminaryan-child/inc/rewrite-heal.php`، `tests/test-rewrite-heal.php`، `tools/ops/probe_urls.py`، `.github/workflows/site-probe.yml`، `docs/ops/REWRITE-404-OUTAGE-2026-11-28.md`
· منبع: کاوش با کد وضعیت واقعی از رانر GitHub (۲۶ آدرس)، ۲۰۲۶-۱۱-۲۸
· تاریخ: ۲۰۲۶-۱۱-۲۸

---

[BUG-20261127-01] قطع کامل سایت زنده پس از انتقال دامنه به حالت Addon Domain (vhost/SSL ندارد)

· وضعیت: **بسته شد (۲۰۲۶-۱۱-۲۷)** — مالک دامنه را از cPanel برگرداند و سایت بالا آمد؛ ریشهٔ واقعی: تایپو در siteurl/home (رجوع به BUG-20261127-02). اصلاح در انتظار دسترسی مالک به cPanel/هاست
· علائم: `https://sarzaminaryan.ir/` هیچ صفحه‌ای نمی‌دهد؛ پورت ۸۰ پاسخ `SORRY! … Default Web Site Page` (`/cgi-sys/defaultwebpage.cgi`) و پورت ۴۴۳ هنگام دست‌دادن TLS با SNI دامنه با EOF قطع می‌شود (هیچ گواهی‌ای ارائه نمی‌شود)؛ `/wp-json/` هم از بیرون در دسترس نیست.
· علت ریشه‌ای (Root Cause): DNS سالم است (`A → 88.135.68.12`، `www` هم CNAME همان، NS و MX هاست دست‌نخورده و ایمیل سایت برقرار)، اما روی سرور Apache برای این دامنه **vhost/سند درست** و **گواهی SSL** وجود ندارد؛ درخواست به «سایت پیش‌فرض» سرور می‌افتد. آخرین گواهی ثبت‌شده (Let's Encrypt، ۷ اکتبر ۲۰۲۶) نشان می‌دهد تا پیش از تغییر دامنه، vhost و SSL برقرار بوده است.
· مسیرهایی که امتحان شد و شکست خورد: — (این نشست فقط‌خواندنی بود؛ هیچ تغییری روی سایت/هاست انجام نشد)
· راه‌حل نهایی (دستور کار مالک در cPanel): ۱) پشتیبان کامل؛ ۲) پیدا کردن مسیر واقعی `wp-config.php` در File Manager؛ ۳) `Domains → Document Root` دامنه را به همان مسیر اصلاح یا دامنه را دوباره اضافه کردن؛ ۴) `SSL/TLS Status → Run AutoSSL`؛ ۵) در صورت ریدایرکت به دامنهٔ قبلی، اصلاح `home`/`siteurl` در `wp_options` و `WP_HOME`/`WP_SITEURL`؛ ۶) Purge All کش. سپس `python3 tools/ops/site_health.py` باید `ok` بدهد.
· فایل/خط درگیر: `tools/ops/site_health.py` (ابزار سنجش)، `docs/ops/DOMAIN-DOWN-2026-11-27.md` (سند تشخیص و دستور کار)
· منبع (گیت‌هاب/داک): سنجش زندهٔ ۲۰۲۶-۱۱-۲۷ و پاسخ بیرونی `http://sarzaminaryan.ir/cgi-sys/defaultwebpage.cgi`
· تاریخ: ۲۰۲۶-۱۱-۲۷

---

[BUG-20261124-01] شکست `test_county_run.py` در `Build gates` روی `main` پس از افزودن فایل‌های بریف دزفول

· وضعیت: حل‌شده
· علائم: اجرای `Build gates` (`45281372345`) روی `main` پس از ادغام `PR #151` در گام `test_county_run.py` با `AssertionError: ('briefs/dezful-evidence.md', ['بریف docs/live-site/briefs/dezful.md'])` شکست خورد.
· علت ریشه‌ای (Root Cause): تست `missing_witnesses("dezful")` در `tools/wp-agent/test_county_run.py` بدون ایزوله‌کردن مسیرهای `cr.BRIEFS` و `cr.OUTBOX` روی پوشهٔ واقعی مخزن اجرا می‌شد و فرض می‌کرد هیچ‌یک از سه شاهد دزفول در مخزن وجود ندارند؛ به محض افزوده‌شدن `dezful-evidence.md` و `dezful-gates.md` در `PR #151` تست شکست خورد.
· مسیرهایی که امتحان شد و شکست خورد: تکیه بر نامک واقعی دست‌نخورده در مخزن (با پیشروی پروژه دیر یا زود آن نامک هم فایل بریف می‌گیرد و دوباره CI را قرمز می‌کند).
· راه‌حل نهایی: ایزوله‌سازی کامل `cr.BRIEFS` و `cr.OUTBOX` درون پوشهٔ موقت `tempfile` هنگام آزمون `missing_witnesses` در `tools/wp-agent/test_county_run.py`.
· فایل/خط درگیر: `tools/wp-agent/test_county_run.py`
· منبع (گیت‌هاب/داک): اجرای ناموفق `Build gates` شمارهٔ `45281372345` روی `main`
· تاریخ: ۲۰۲۶-۱۱-۲۴

---

[BUG-20261123-03] خطای کاذب سلامت در گام `probe` هنگام ارسال URL فایل باینری تصویر (`image/webp`)

· وضعیت: حل‌شده (قاعدهٔ عملیاتی ثبت‌شده)
· علائم: کار `20261123-10-county-covers-repair.json` در گام `probe` متوقف شد و URLهای تصویر `county-*.webp` را با وجود پاسخ `HTTP 200` «صفحهٔ ناسالم» تشخیص داد.
· علت ریشه‌ای (Root Cause): دستور `probe` در `wp_agent.py` برای بررسی سلامت صفحات HTML طراحی شده و نبود ساختار HTML/تگ‌های صفحه در پاسخ باینری `image/webp` را به‌عنوان خرابی صفحه قضاوت می‌کند.
· مسیرهایی که امتحان شد و شکست خورد: قراردادن نشانی مستقیم فایل‌های رسانهٔ `.webp` در آرایهٔ `probe` درون جاب‌های دارای `rollback_on_fail: true`.
· راه‌حل نهایی: در گام `probe` صرفاً نشانی برگه‌ها و نوشته‌های HTML سایت قرار داده شود؛ برای ممیزی سلامت فایل‌های تصویر شاخص از زیرفرمان اختصاصی `featured-audit` استفاده گردد.
· فایل/خط درگیر: `tools/wp-agent/results/20261123-10-county-covers-repair.json`, `tools/wp-agent/results/20261123-11-featured-audit-readonly.json`
· منبع (گیت‌هاب/داک): گزارش اجرای کارهای ۱۰ و ۱۱ در `.agent/STATUS.md`
· تاریخ: ۲۰۲۶-۱۱-۲۳

---

[BUG-20261123-01] پیوند خوردن واژه‌های صفتی/مرکبِ دارای پسوند نیم‌فاصله («شهرستان کوهپایه‌ای جم») در `sa_autolink_fragment()`

· وضعیت: حل‌شده (مستقر روی تولید در `2.24.18` / `2.24.19`)
· علائم: در صفحهٔ زندهٔ استان بوشهر، عبارت «در حالی که شهرستان کوهپایه‌ای جم هوایی خنک‌تر از نوار ساحلی دارد» بخش «شهرستان کوهپایه» را به `/city/kuhpayeh/` (در استان اصفهان) پیوند داده و پسوند `‌ای جم` را بیرون لینک گذاشته بود.
· علت ریشه‌ای (Root Cause): در `sa_autolink_char_map()` کاراکتر نیم‌فاصله (`\xE2\x80\x8C`) برای تطبیق نام‌های مرکب («بستان‌آباد»/«بستان آباد») به فاصله `' '` نگاشته می‌شود؛ در نتیجه هنگام اجرای `$state['regex']` روی رشتهٔ نرمال‌شده، هیچ `\x{200C}` در `$subject` نمی‌ماند و مرز واژهٔ `(?![\p{L}\p{N}\p{M}\x{200C}])` پیش از پسوندهای چسبیده با نیم‌فاصله (`کوهپایه` + ZWNJ + `ای`) به‌غلط تطبیق می‌خورد، بدون اینکه `sa_autolink_fragment()` متن اصلی `$text` را در لبه‌های `$start`/`$finish` بررسی کند.
· مسیرهایی که امتحان شد و شکست خورد: حذف تبدیل نیم‌فاصله در `sa_autolink_char_map()` نام‌های مرکبِ دارای املای با/بی نیم‌فاصله را می‌شکند؛ اصلاح صرفِ یک جمله در `bushehr-41.html` هم بقیهٔ صفحات سایت را در برابر همین الگو محافظت نمی‌کرد.
· راه‌حل نهایی: افزودن نگهبان مرز نیم‌فاصله در متن اصلی `$text` درون `sa_autolink_fragment()` بلافاصله پس از محاسبهٔ `$start` و `$finish`: رد کردن تطبیق اگر پیش از `$start` الگوی `[\p{L}\p{N}\p{M}]\x{200C}$` یا پس از `$finish` الگوی `^\x{200C}[\p{L}\p{N}\p{M}]` وجود داشته باشد، همراه حفظ نام‌های مرکب دارای نیم‌فاصلهٔ درونی («شهرستان بستان‌آباد»).
· فایل/خط درگیر: `wp-content/themes/sarzaminaryan-child/inc/internal-links.php`, `tests/test-internal-links.php`
· منبع (گیت‌هاب/داک): گزارش زندهٔ کاربر روی `/province/bushehr/` (`2026-11-23`)
· تاریخ: ۲۰۲۶-۱۱-۲۳

---

[BUG-20261123-02] ناهماهنگی شمار شهرستان‌های اصفهان (`۲۸ شهرستان (۲۹ راهنمای فعال)`)

· وضعیت: حل‌شده (مستقر روی تولید در `2.24.18` / `2.24.19`)
· علائم: باکس شناسنامه در صفحهٔ استان اصفهان مقدار «۲۸ شهرستان (۲۹ راهنمای فعال)» چاپ می‌کرد در حالی که ۲۹ راهنمای شهرستان منتشر و در متن معرفی شده بود.
· علت ریشه‌ای (Root Cause): `single-province.php` عدد `$sa_county_count` را از `data/province-profiles.json` (`provinces.isfahan.stats.county_count`) می‌خواند که هنوز با مقدار پیش از تفکیک شهرستان «میمه و وزوان» (`1403`) برابر `28` مانده بود و `meymeh-vazvan` نیز در `data/region-facts.php` (`counties['isfahan']`) وجود نداشت.
· مسیرهایی که امتحان شد و شکست خورد: به‌روزرسانی متن و متای `isfahan-35` به‌تنهایی کافی نبود چون کارت بالای صفحه مستقیم از `province-profiles.json` می‌خواند.
· راه‌حل نهایی: اصلاح `county_count` استان اصفهان از `28` به `29` در `data/province-profiles.json`، افزودن `meymeh-vazvan` با مختصات رسمی (`33.4200, 51.1800`) به `data/region-facts.php`، و افزودن assertion در `tests/test-province-county-links.php`.
· فایل/خط درگیر: `wp-content/themes/sarzaminaryan-child/data/province-profiles.json`, `data/region-facts.php`, `tests/test-province-county-links.php`
· منبع (گیت‌هاب/داک): گزارش زندهٔ کاربر روی `/province/isfahan/` و دادهٔ زندهٔ `/city/meymeh-vazvan/` (`2026-11-23`)
· تاریخ: ۲۰۲۶-۱۱-۲۳

---

[BUG-20261122-03] باقی ماندن تگ‌های مردهٔ `<a>` بدون `href` با خط زیرین در `sa_2026_relation_content()`

· وضعیت: حل‌شده (در `2.24.16`)
· علائم: نام استان‌های هم‌مرز (همدان، مرکزی، اصفهان، خوزستان، ایلام، کرمانشاه، کرمانشاه و نیز در کرمانشاه) و باکس‌های تکراری شهرستان در بدنهٔ `.sa-2026-prose` به‌صورت متن آبی خط‌زیرین غیرقابل کلیک دیده می‌شدند، در حالی که «چهارمحال و بختیاری» لینک باقی مانده بود.
· علت ریشه‌ای (Root Cause): `sa_2026_relation_content()` با `WP_HTML_Tag_Processor::remove_attribute('href')` تنها صفت `href` را حذف می‌کرد و تگ `<a>...</a>` را نگه می‌داشت که زیر قانون `.sa-2026-prose a { color: rgb(var(--sa-brand)); text-decoration: underline; }` شبیه لینک خراب رندر می‌شد؛ هم‌زمان `sa-autolink-off` روی جملهٔ استان‌های هم‌مرز نبود و لیست همسایگان `region-facts.php` لرستان شامل چهارمحال نبود.
· مسیرهایی که امتحان شد و شکست خورد: حذف کامل همهٔ لینک‌های `/province/` درون `sa_2026_relation_content()` با قرارداد `render_contract_fixture.py` (آزمون فارس انتظار دارد لینک استان منتشرشدهٔ بیرون از `#neighbors-section` باقی بماند) ناسازگار می‌شد.
· راه‌حل نهایی: جایگزینی `remove_attribute('href')` با `sa_2026_unwrap_relation_links()` برای جداسازی کامل تگ‌های `<a ...>...</a>` هم‌کلید با `$keys` (همراه حفظ بلوک‌های حساس و لینک‌های تصویری `<img>/<svg>/<picture>/<figure>`)، استفاده از `sa-autolink-off` روی فهرست متنی استان‌های هم‌مرز، و محدودسازی خط زیرین CSS به `a[href]:not([href=""]):not(.sa-source-box)`.
· فایل/خط درگیر: `inc/design-2026.php`, `assets/css/child.css`, `tests/test-design-2026.php`, `tools/wp-agent/outbox/20261122-province-lorestan-478/lorestan-478.html`
· منبع (گیت‌هاب/داک): گزارش تصویری موبایل مالک (`2026-11-22`), `render_contract_fixture.py`
· تاریخ: ۲۰۲۶-۱۱-۲۲

---

[BUG-20261122-04] تقدم بارگذاری `sa-2026.css` بر `child.css` در قالب ۱۴۰۵

· وضعیت: حل‌شده (در `2.24.16`)
· علائم: قواعد هم‌اختصاصیت (مانند `.sa-2026-prose h2` یا `.sa-2026-prose a`) اگر بدون اختصاصیت بالاتر در `child.css` نوشته شوند، توسط `sa-2026.css` بازنویسی می‌شوند.
· علت ریشه‌ای (Root Cause): در `sa_2026_assets()` (`inc/design-2026.php`), استایل `sa-2026` با وابستگی `array( 'sarzaminaryan-child' )` ثبت شده، بنابراین `sa-2026.css` پس از `child.css` بارگذاری می‌شود.
· مسیرهایی که امتحان شد و شکست خورد: تغییر بدون مطالعهٔ ترتیب enqueue و نوشتن سلکتور `(0,1,1)` هم‌تراز با `sa-2026.css`.
· راه‌حل نهایی: استفاده از پیشوند `body.sa-2026` با اختصاصیت بالاتر (`(0,2,2)` به بالا) در `child.css` برای غلبهٔ تمیز بر `sa-2026.css` و `main.css` بدون `!important`.
· فایل/خط درگیر: `wp-content/themes/sarzaminaryan-child/inc/design-2026.php`, `assets/css/child.css`
· منبع (گیت‌هاب/داک): بازبینی `sa_2026_assets()` (۲۰۲۶-۱۱-۲۲)
· تاریخ: ۲۰۲۶-۱۱-۲۲

---

[BUG-20261122-01] تبدیل لینک‌های باکس منابع به پانویس `#sa-ref-N` و نمایش خط‌زیر لینک متنی

· وضعیت: حل‌شده
· علائم: لینک‌های بیرونی قرارگرفته داخل `.sa-source-boxes` در بخش «منابع» صفحهٔ لرستان به‌صورت پاورقی درون‌صفحه‌ای و بدون لینک مستقیم رندر می‌شدند و قواعد `.sa-2026-prose a` روی آن‌ها `text-decoration: underline` اعمال می‌کرد.
· علت ریشه‌ای (Root Cause): فیلتر `sa_citations_filter()` در اولویت ۱۳ روی کل `the_content` اجرا می‌شود و تمام `<a>`های بیرونی را جمع‌آوری و به ارجاع شماره‌دار تبدیل می‌کند؛ همچنین سلکتور `.sa-2026-prose a` اختصاصیت بالاتری از استایل‌های عمومی کارت داشت.
· مسیرهایی که امتحان شد و شکست خورد: قرار دادن صرف لینک‌های بیرونی در بخش `منابع` بدون محافظت PHP در `inc/citations.php` و تکیه بر استایل تک‌کلاسهٔ خارج از `.sa-2026-prose`.
· راه‌حل نهایی: افزودن تابع `sa_protect_source_boxes()` در `inc/citations.php` (فراخوانی‌شده در `sa_citations_filter()` و `sa_build_unified_sources()` به صورت تک‌لایه بدون `div` تو در تو) + کلاس `.sa-autolink-off` روی کانتینر + سلکتور ترکیبی `.sa-2026-prose .sa-source-boxes a.sa-source-box, .sa-source-boxes a.sa-source-box` در `assets/css/child.css`.
· فایل/خط درگیر: `wp-content/themes/sarzaminaryan-child/inc/citations.php`, `inc/template-tags.php`, `assets/css/child.css`, `tests/test-sources-last.php`
· منبع (گیت‌هاب/داک): PR `#128`, انتشار `sarzaminaryan-child` `2.24.15` (`1073146`)
· تاریخ: ۲۰۲۶-۱۱-۲۲

---

[BUG-20261122-02] خطای پارسر `wp-agent` با کلیدهای نامعتبر `excerpt_file` و `probe` درون گام `update`

· وضعیت: حل‌شده
· علائم: اجرای `tools/wp-agent/test_wp_agent_jobs.py` روی فایل جاب با خطای `unrecognized arguments: --excerpt-file ... --probe ...` متوقف شد.
· علت ریشه‌ای (Root Cause): زیرفرمان `update` در `tools/wp-agent/wp_agent.py` تنها آرگومان درون‌خطی `--excerpt` را می‌پذیرد و پاک‌سازی کش یا پروب نشانی‌ها هر کدام زیرفرمان مستقل خودشان را دارند.
· مسیرهایی که امتحان شد و شکست خورد: قرار دادن `excerpt_file` و `probe` به‌عنوان فیلدهای داخل شیء گام `update` در JSON جاب.
· راه‌حل نهایی: درج مقدار متنی `excerpt` به‌صورت مستقیم درون گام `update` و تعریف گام‌های مستقل `cache-purge` (با آرایهٔ شناسهٔ پست) و `probe` پس از آن.
· فایل/خط درگیر: `tools/wp-agent/jobs/20261122-17-province-lorestan-boxes-theme-22415.json`, `tools/wp-agent/wp_agent.py`
· منبع (گیت‌هاب/داک): `tools/wp-agent/test_wp_agent_jobs.py`
· تاریخ: ۲۰۲۶-۱۱-۲۲

---

[BUG-20261121-01] شکست نشانی‌های فارسی Percent-encoded در `sa_sources` و تکرار لینک‌های داخلی

· وضعیت: حل‌شده
· علائم: نشانی‌های فارسی دارای `%XX` هنگام ذخیره‌سازی/خواندن `sa_sources` و `extra_places` دچار به‌هم‌ریختگی می‌شدند و لینک‌های داخلی در بدنهٔ ۴۳۸ صفحه تکرار می‌شدند.
· علت ریشه‌ای (Root Cause): پاک‌سازی بیش‌ازحد نشانی‌ها هنگام خواندن متا و نبود یکتاسازی لینک‌های تکراری پیش‌تر ذخیره‌شده در بدنه در زمان رندر.
· مسیرهایی که امتحان شد و شکست خورد: ویرایش دستی متا بدون اصلاح منطق رندر قالب باعث بازگشت یا پوشش‌ندادن کل سایت می‌شد.
· راه‌حل نهایی: حفظ percent-encoding در `sa_sources` و حذف خودکار پیوندهای داخلی تکراری/خودارجاعی هنگام رندر بدنه در نسخهٔ `2.24.9` همراه با تست‌های محافظ `test-sources-sanitization.php` و `test-internal-links.php`.
· فایل/خط درگیر: `wp-content/themes/sarzaminaryan-child/inc/citations.php`, `inc/internal-links.php`, `tests/test-sources-sanitization.php`
· منبع (گیت‌هاب/داک): `CHANGELOG.md`, `.agent/STATUS.md` (نسخهٔ `2.24.9`)
· تاریخ: ۲۰۲۶-۱۱-۲۱

---

[BUG-20261120-01] خطای مرگبار PHP (`usort` با آرگومان رفرنسی) در صفحهٔ `/travel-guide/`

· وضعیت: حل‌شده
· علائم: پس از نصب نسخهٔ `2.23.4` روی سایت زنده، صفحهٔ `/travel-guide/` با `Fatal error: usort(): Argument #1 ($array) could not be passed by reference` متوقف شد.
· علت ریشه‌ای (Root Cause): ارسال خروجی `(array)` به‌صورت مستقیم به `usort()` که در PHP جدید خطای مرگبار می‌دهد و گاردهای متنی پیشین آن را نمی‌گرفتند.
· مسیرهایی که امتحان شد و شکست خورد: اتکا به گاردهای صرفاً رشته‌ای/استاتیک در PHP بدون تست اجرایی واقعی (runtime) روی مسیرهای بخش آموزش سفر.
· راه‌حل نهایی: بازنویسی منطق در `sa_guide_post_label()` بدون `usort` روی عبارت کست‌شده، و افزودن تست اجرایی با stub در `tests/test-guide-hub.php` (نسخهٔ `2.23.5`).
· فایل/خط درگیر: `wp-content/themes/sarzaminaryan-child/template-parts/2026/guide-hub.php`, `tests/test-guide-hub.php`
· منبع (گیت‌هاب/داک): `.agent/STATUS.md` (هات‌فیکس `2.23.5`)
· تاریخ: ۲۰۲۶-۱۱-۲۰

---

[BUG-20261119-01] مسدودبودن اجرای `run-job` روی runner میزبانی‌شده بدون state پایدار

· وضعیت: باز (محدودیت زیرساختی ثبت‌شده)
· علائم: استفاده از حالت قدیمی `run-job` بدون `SA_WP_AGENT_STATE_DIR` پایدار به‌صورت fail-closed مسدود است و اجرای هم‌زمان یا خودکار روی شاخهٔ غیر از `main` اجازه ندارد.
· علت ریشه‌ای (Root Cause): runner موقت گیت‌هاب فاقد ژورنال پایدار محلی برای حالت صف خودکار `run-job` است.
· مسیرهایی که امتحان شد و شکست خورد: اتکا به کشف خودکار فایل‌های صف (`ls tools/wp-agent/jobs/`) یا dispatch از شاخه‌های کاری غیر از `main`.
· راه‌حل نهایی: برای عملیات زنده صرفاً از `workflow_dispatch` روی `main` با تعیین صریح `job=<path>` در `.github/workflows/wp-agent.yml` استفاده شود و پیش از تکمیل بررسی/تأیید هرگز انتشار تکراری یا rollback کور انجام نگیرد.
· فایل/خط درگیر: `.github/workflows/wp-agent.yml`, `tools/wp-agent/test_workflow_safety.py`, `.agent/ROADMAP.md`
· منبع (گیت‌هاب/داک): `tools/wp-agent/test_workflow_safety.py`, `.agent/ROADMAP.md`
· تاریخ: ۲۰۲۶-۱۱-۱۹

---

[BUG-20261111-01] پرش لایه (CLS `0.176`) روی CTA هیرو در بارگذاری فونت فارسی

· وضعیت: حل‌شده
· علائم: گزارش PageSpeed `52w4rqrdi4` تغییر CLS بین `0` و `0.176` را در بخش هیرو نشان می‌داد.
· علت ریشه‌ای (Root Cause): قالب والد فقط `Vazirmatn-Regular.woff2` را preload می‌کرد؛ فونت `Bold` دیرتر از stylesheet کشف می‌شد و فونت سیستم جایگزین پیش از swap عرض/خط متفاوتی اشغال می‌کرد.
· مسیرهایی که امتحان شد و شکست خورد: اتکا به `font-display: swap` تنها بدون preload وزن `Bold` و بدون metric-override روی فونت جایگزین.
· راه‌حل نهایی: افزودن `sa_child_preload_bold_font()` در `functions.php` (اولویت ۲ `wp_head`) و تعریف `@font-face 'Vazirmatn Fallback'` با `size-adjust: 108%`, `ascent-override: 102.54%`, `descent-override: 53.71%` و قفل رگرسیون در `tests/test-font-loading.php`.
· فایل/خط درگیر: `wp-content/themes/sarzaminaryan-child/functions.php`, `assets/css/child.css`, `tests/test-font-loading.php`
· منبع (گیت‌هاب/داک): `wp-content/themes/sarzaminaryan-child/tests/test-font-loading.php`
· تاریخ: ۲۰۲۶-۱۱-۱۱

---

[BUG-20261125-01] دوشاخهشدن وضعیت خوشهها بین `.memory/` و `topic_clusters_100.json`

· وضعیت: حلشده (همگامسازی داده، بدون تغییر کد محصول)
· علائم: `.memory/wiki/roadmap.md` و `hot.md` شش خوشه و ۱۸ شاخهٔ تهران را منتشرشده نشان میدادند، در حالی که `tools/wp-agent/topic_clusters_100.json` همهٔ ۱۰۰ خوشه را `cluster_status: "todo"`، همهٔ ۲۳۹ شاخه را `status: "todo"` و `summary.completed_clusters: 0` نگه داشته بود. نتیجه: هر نشست تازهای از روی دادهٔ ماشینی، خوشهٔ #1 تهران را دوباره «انجامنشده» تشخیص میداد.
· علت ریشهای (Root Cause): قانون ثبت پیشرفت پایان نشست فقط سه فایل `.memory/wiki/{hot,roadmap,log}.md` و `.agent/*` را الزامی کرده بود؛ بهروزرسانی `topic_clusters_100.json` در عمل فراموش شد و گارد `test_memory_protocol.py` فقط ساختار (۱۰۰ خوشه / ۲۳۹ شاخه / ترتیب استانها) را میسنجد، نه محتوای وضعیتها.
· مسیرهایی که امتحان شد و شکست خورد: تکیه بر شمارندهٔ متنی حافظه بهعنوان منبع واحد (دادهٔ ماشینی همچنان کهنه ماند).
· راهحل نهایی: همگامسازی وضعیتهای شش خوشه و ۱۸ شاخهٔ منتشرشده به `done`، اسلامشهر/پاکدشت به `draft_local`، بهروزرسانی `summary` و `updated`، و درج یادداشت صریح «منتشرشده ≠ پیشنویس محلی» در `hot.md`/`roadmap.md`. پیشنهاد برای نشست بعد: افزودن یک assertion سبک به `test_memory_protocol.py` که اختلاف شمارندهٔ `roadmap.md` و `summary.completed_clusters` را گزارش کند.
· فایل/خط درگیر: `tools/wp-agent/topic_clusters_100.json`, `.memory/wiki/roadmap.md`, `tools/wp-agent/test_memory_protocol.py`
· منبع: ممیزی نشست ۲۰۲۶-۱۱-۲۵ و فایلهای نتایج `20261124-tehran-cluster-publish-v4` / `20261124-tehran-hubs-publish` / `20261124-tehran-cluster-v5b-purge-probe`
· تاریخ: ۲۰۲۶-۱۱-۲۵

---

[BUG-20261125-02] خوانش اشتباه «شهر سوم» بهجای «شوش» و حذف اصفهان #3 از سند تحویل

· وضعیت: حلشده (همگامسازی اسناد؛ بدون تغییر محصول)
· علائم: در `HANDOFF-2026-11-25.md` و سه فایل حافظه، عبارت پایانی مالک «شهر شوم» به «شهر شوش / استان خوزستان» تفسیر و بهصورت «مورد نیازمند تأیید» ثبت شد؛ همچنین سند تحویل فقط «استان ۲ خراسان رضوی» را بهعنوان عملیات بعدی نشان میداد و جایگاه **#3 اصفهان (۷ شاخه، استان ۳)** را قفل نکرده بود.
· علت ریشهای (Root Cause): تکیه بر حدس املایی بهجای خواندن مستقیم `tools/wp-agent/topic_clusters_100.json` (`clusters[0:3]` و `province_execution_order[0:3]`)؛ هیچ گارد CI ای هم ترتیب سه خوشهٔ نخست را نمیسنجید.
· مسیرهایی که امتحان شد و شکست خورد: پرسیدن «منظورتان شوش است؟» از مالک در `ask_user`؛ پاسخ بهصورت تصحیح صریح ترتیب رودمپ آمد، نه تأیید شوش.
· راهحل نهایی: حذف کامل تفسیر شوش، درج جدول سه خوشهٔ نخست در `hot.md`, `roadmap.md`, `HANDOFF-2026-11-25.md` و `topic-cluster-roadmap.md`، همگامسازی `.agent/{STATUS,ROADMAP}.md` و `session/current.md`، و افزودن `test_memory_protocol.py::test_first_three_clusters_and_province_order` به CI.
· فایل/خط درگیر: `docs/live-site/HANDOFF-2026-11-25.md` §۲/§۵, `.memory/wiki/hot.md`, `.memory/wiki/roadmap.md`, `tools/wp-agent/test_memory_protocol.py`
· منبع: تصحیح مالک (۲۰۲۶-۱۱-۲۵) + `tools/wp-agent/topic_clusters_100.json`
· تاریخ: ۲۰۲۶-۱۱-۲۵

[BUG-20261127-02] تایپوی دامنه در `home`/`siteurl` — ریشهٔ واقعی قطعی سایت
· وضعیت: **بسته شد (تشخیص) — اصلاح آماده، منتظر اجرای مالک**
· نشانه: بازدید `sarzaminyaran.ir` (NXDOMAIN)؛ vhost درست پاسخ نمی‌دهد.
· ریشه: در `IR_options` دو گزینهٔ `siteurl` و `home` = `https://sarzaminyaran.ir` (یک y اضافه). وردپرس از این مقدار آدرس کانونیک و ریدایرکت می‌سازد.
· دامنهٔ تایپی وجود ندارد (NXDOMAIN)؛ `sarzaminaryan.ir` سالم است.
· دامنهٔ مشکل: ۲ گزینهٔ `options` (بحرانی)، ۲۰۱ `post_content` (آدرس تصویر: جاذبه ۳۱، راهنما ۶۷، صفحه ۵، ناوبری ۱، پیوست ۳، بازبینی ۹۴)، ۱۰۵ `postmeta`، ۱ `users.user_url`، ۱۰۷ `iaa_reports.post_url`، ۴۶٬۷۵۴ ردیف Clarity. `guid` **پاک** است (۰ مورد) → هیچ لینک دائمی نیاز به مهاجرت ندارد.
· اصلاح: `docs/ops/sql/domain-typo-fix.sql` (پشتیبان → پیش‌شمارش → REPLACE محدود → راستی‌آزمایی). جایگزینی هم‌طول است (۱۳→۱۳) پس سریالایزها سالم می‌مانند. اعتبارسنجی روی کپی واقعی داده: هر ۵ شمارنده صفر، `siteurl`/`home` درست، `s:25` هنوز ۲۵ نویسه.
· ابزار: `tools/ops/domain_typo_fix.py` + ۷ تست `tools/ops/test_domain_typo_fix.py`.
· آموزش: پیش از هر تشخیص زیرساختی (DNS/SSL/vhost)، `SELECT option_value FROM wp_options WHERE option_name IN ('siteurl','home')` را بخوانید.

## [BUG-20261230-01] اندازه‌گیری عنوان و لینک نسبی — رفع‌شده
- نشانه/علت: `<title>` داخل SVG عنوان سند را بازنویسی می‌کرد و URL نسبی با ریشه resolve می‌شد؛ شاهد A: عنوان خانه «۳۱. البرز: ۱۱٫۶٪».
- رفع/فایل: نادیده‌گرفتن SVG title و resolve از final_url در `tools/site-audit/crawl_site.py`؛ گراف قدیمی محفوظ، گراف زمینه‌دار تازه جداست.
- گواه/درس: خزش تازه عنوان صحیح خانه را ثبت کرد؛ تست‌های بازگشت در `test_phase4.py` سبزند؛ PIT-25، تاریخ ۲۰۲۶-۱۲-۳۰.

## [BUG-20261230-02] TLS خاموش در کاوش قدیمی — رفع‌شده
- نشانه/علت: `CERT_NONE` و `check_hostname=False` هویت میزبان را اعتبارسنجی نمی‌کردند؛ مسیر شکست‌خوردهٔ غیرفعال‌کردن TLS تکرار نمی‌شود.
- رفع/فایل: `make_opener()` در `tools/site-audit/phase1_probe.py` از context استاندارد امن استفاده می‌کند؛ خرابی گواهی خطا می‌ماند، نه موفقیت ساختگی.
- گواه/درس: تست بازگشت CERT_REQUIRED/hostname سبز؛ بازکاوش واقعیِ این نشست با خزندهٔ از ابتدا امن انجام شد؛ PIT-28، تاریخ ۲۰۲۶-۱۲-۳۰.

## [BUG-20261230-03] گارد منسوخ کارت تصادفی با قرارداد ۲٫۵۵٫۴۴ — رفع محلی، گیت جدید در انتظار
- نشانه/علت: run 52832916198، گام Four random attractions، exit 255؛ دابل esc_attr غایب و انتظار alt خالی برخلاف محصول بود.
- رفع/فایل: فقط `tests/test-random-attractions.php`؛ دابل escape، alt توصیفی هر کارت و فیکسچر کاراکترهای خاص افزوده شد، نه حذف گارد و نه تغییر محصول.
- گواه/درس: همان گارد با `tools/dev/php-wasm-runner.mjs` سبز؛ نتیجهٔ کامل گیت جدید پس از پوش ثبت می‌شود؛ PIT-30، تاریخ ۲۰۲۶-۱۲-۳۰.

## [BUG-20261230-04] گارد خانه منسوخ — رفع محلی، CI تازه لازم
- runهای 52834242535 و 52834298785 فقط در test-home-v232 شکستند؛ کارت تصادفی از CI عبور کرد.
- هم‌ترازی با هشت hub/پنج گنجینه/پنج مقاله و گارد تک-anchor؛ محصول دست‌نخورده، سه PHP-WASM و ۴۵ Python PASS؛ PIT-31.
- PR572 پیش‌نویس است؛ گیت کامل جدید هنوز نامعلوم و مانع ادغام/انتشار است.

## [BUG-20261230-05] زمان ساختگی صفر در waiter — رفع‌شده
- gh run view در نسخهٔ جاری timestamp گام را نمی‌دهد؛ ابزار بدون شاهد 0s چاپ می‌کرد.
- unknown و هر دو املای timestamp + دو تست بازگشت؛ سقف انتظار عوض نشده و REST زمان معتبر داشت؛ PIT-32.
- اجرای raw WASM بدون processId نیز شکست و با runner استاندارد موجود رفع شد؛ ابزار جدیدی برای دورزدن runner ساخته نشد.

## [BUG-20261230-06] FAQ از resolver راهنماها عبور نمی‌کرد — رفع کد ۲٫۵۵٫۴۵، نصب منتظر
- شاهد: پنج href قدیمی در main چهار راهنما + همان پنج href در FAQ منبع؛ template FAQ بیرون the_content اجرا می‌شود.
- رفع: هر دو template FAQ از resolver موجود بدنه پس از wp_kses_post استفاده می‌کنند؛ DB و anchor/text دست‌نخورده‌اند.
- گواه: تست integration روی FAQ واقعی منبع و دو قالب فقط تغییر پنج href را می‌پذیرد؛ مقصد نامعلوم/پیش‌نویس/خارجی ثابت؛ سنجش زنده پس از نصب لازم است.

## [BUG-20261230-07] گارد منسوخ robots — رفع محلی
- CI52835486625 روی 5502d97 در Agent ops شکست؛ کد صحیح از `$sa_output` استفاده می‌کرد ولی گارد `$output` می‌خواست.
- تست اجرای واقعیِ رفتار Sitemap جایگزین source-string شد؛ همهٔ شاخه‌های سایت خصوصی/SEO plugin و عدم تکرار پوشش دارند؛ PIT-33.
- مشکلات runner WASM و ساخت نسخهٔ قبلی از سورس تغییریافته نیز بدون تغییر baseline/محصول رفع شدند؛ PIT-34/35.

### نتیجهٔ نهایی رفع BUG-20261230-03/04/07 و بستهٔ BUG-06 — 20:59 UTC
- سورس 50ba325: هر دو CI کامل `52837909204` (PR) و `52837899293` (push) success؛ گاردهای قدیمی کارت/خانه/robots بدون skip از CI عبور کردند.
- ۳۸ گارد PHP-WASM و ۴۵ Python محلی PASS؛ بسته/Drive SHA-256 یکسان، تحویل ۲٫۵۵٫۴۵ آمادهٔ نصب دستی است.
- BUG-06 فقط در کد رفع شده؛ اثر زنده/پنج href پس از نصب و پاک‌سازی کش هنوز باید سنجیده شود. گیت اسنادیِ احتمالی بعدی مستقل است.

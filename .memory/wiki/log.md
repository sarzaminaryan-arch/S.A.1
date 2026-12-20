## ۲۰۲۶-۱۲-۲۰ | پیام تحویل به نشست بعد — پروژهٔ تاریخ تأسیس شهرها (فاز ۳)

**وضعیت:** فاز ۲ بسته شد. فاز ۳ (استان به استان، شهر به شهر) شروع شده؛ فقط آذربایجان غربی کامل است (۲۰ شهرستان: تأسیس شهرستان + تأسیس شهر + جداشده از = «در منبع ذکر نشده»). آذربایجان شرقی نیمه‌کاره: فهرست شهرستان‌ها در ۱۵ قسمت است و جدول اصلی (تاریخ تأسیس شهرستان) در قسمت‌های ۲ به بعد است. قسمت‌های ۰ و ۲ خوانده شد و داده‌ای ثبت نشد. JSON: ۶۰ ردیف researched_partial از ۴۸۳.

**منابع استاندارد هر استان:**
1. فهرست شهرستان‌های استان (fa.wikipedia): تأسیس شهرستان، و در صورت وجود ستون «جداشده از».
2. فهرست شهرهای استان (fa.wikipedia): سال تأسیس شهر مرکز (شمسی → میلادی با +۶۲۱).
3. تاریخ‌های قبل از دوره‌های مدرن فقط با منبع (Britannica/Iranica/ویکی‌پدیا) و با برچسب اطمینان.

**قوانین کار:**
- فقط داده‌ای را ثبت کن که منبع داشته باشد؛ نبود داده = خالی + «در منبع ذکر نشده».
- ترتیب: مرتب‌سازی بر اساس settlement_year (ASC، خالی‌ها آخر).
- بعد از هر استان: JSON پارس شود → `tools/export_xlsx.py` اجرا شود (نیاز به venv: `python3 -m venv /tmp/xlvenv && /tmp/xlvenv/bin/pip install openpyxl`، چون /tmp ممکن است پاک شود) → سند استان در `sources/phase3-<province>.md` → کامیت و پوش.
- **توقف و ذخیره هر ده استان:** بعد از هر ۱۰ استان کارِ کامل‌شده را ذخیره کن (JSON + اکسل + سند + حافظه) و یک گزارش مختصر فارسی بده: چند استان کامل، چند شهرستان داده‌دار، چه مانده.

**ترتیب استان‌ها (slugs از counties-founding.json):** آذربایجان شرقی (نیمه‌کاره) → بقیه به ترتیب الفبای فارسی؛ استان‌های با مرکز از فاز ۲ هم کامل شوند.

**گام بعدی:** آذربایجان شرقی را از قسمت ۲ به بعد بخوان و کامل کن.

## ۲۰۲۶-۱۲-۲۰ | خروجی اکسل + آغاز آذربایجان شرقی

- خروجی اکسل: `docs/city-founding-history/counties-founding.xlsx` (۴۸۳ ردیف، ستون‌های فارسی، فیلتر و فریز). ساخته‌شده با `docs/city-founding-history/tools/export_xlsx.py` (openpyxl از venv موقت /tmp/xlvenv). هر بار JSON تغییر کرد، اسکریپت را دوباره اجرا کن.
- آذربایجان غربی: کامل (JSON ۶۰ ردیف `researched_partial`، ستون county_founding_year و separated_from اضافه شد).
- آذربایجان شرقی: صفحهٔ فهرست شهرستان‌ها ۱۶ قسمت دارد و جدول دیرتر است؛ هنوز پردازش نشده.
- قدم بعد: آذربایجان شرقی، سپس استان‌های بعدی. هر صفحه چند قسمت دارد، پس هر نوبت چند استان ممکن است.

## ۲۰۲۶-۱۲-۲۰ | فاز ۳ آغاز شد — آذربایجان غربی (پایلوت)

- منبع بلک‌لیست‌شده نیست: فهرست شهرهای استان آذربایجان غربی در ویکی‌پدیای فارسی (سال تأسیس شهر بر پایهٔ سرشماری). روش: سال شمسی به میلادی (+۶۲۱)، ستون استقرار خالی.
- سند: `docs/city-founding-history/sources/phase3-west-azerbaijan-counties.md`. ۱۹ شهرستان به‌روز شد؛ ارومیه از فاز ۲.
- مشکل: هر صفحهٔ استان ۴ قسمت دارد و هر قسمت ~۱۰هزار کاراکتر؛ برای ۳۰ استان باقی‌مانده چند ده درخواست لازم است. باید در چند نوبت انجام شود.
- JSON: ۶۰ ردیف `researched_partial`.

## ۲۰۲۶-۱۲-۲۰ | فاز ۲ کامل شد — بخش ۲ و ۳ ب

- سندها: `sources/batch-02-provincial-capitals-part2.md` (اردبیل، مشهد، اهواز، یزد، قم، رشت) و `part3b.md` (۱۷ شهر؛ یاسوج فقط در سند، چون در فهرست ۴۸۳ نیست).
- JSON: ۴۱ ردیف `researched_partial` (تصحیح: قبلاً عدد ۳۱ گزارش شد که نادرست بود). مرتب‌سازی: سال ASC، خالی‌ها در آخر.
- فاز ۲ بسته شد. بعدی: فاز ۳ — سایر شهرستان‌ها (تقریباً ۴۴۰ ردیف) طبق README.
- پاسخ فارسی به درخواست اصلی: در پیام بعدی.

- یادداشت: بخش ۲ (اردبیل، مشهد، اهواز، یزد، قم، رشت) هنوز فایل ندارد؛ ردیف‌هایشان not_researched است. کرج تاریخ استقرار قطعی ندارد (null).

## ۲۰۲۶-۱۲-۲۰ | تاریخ ایجاد شهرها — دسته ۰۲ بخش ۳ الف (ارومیه، کرج، ایلام، بوشهر)

- سند: `docs/city-founding-history/sources/batch-02-provincial-capitals-part3a.md` (منابع اولیه و ثانویه، اختلاف‌ها).
- JSON: ۳۱ ردیف با داده؛ ارومیه، ایلام و بوشهر (تأسیس نادریه ۱۷۳۴) با تاریخ مبنا؛ کرج تاریخ تأسیس قطعی ندارد.
- قدم بعدی: دسته ۰۲ بخش ۳ ب — ۱۷ مرکز استان باقی‌مانده (تهران، شهرکرد، بیرجند، بجنورد، زنجان، سمنان، زاهدان، قزوین، سنندج، کرمانشاه، یاسوج، گرگان، خرم‌آباد، ساری، اراک، بندرعباس، همدان).

## ۲۰۲۶-۱۲-۲۰ | تاریخ ایجاد شهرها — دسته ۰۲ بخش ۲ (اردبیل، مشهد، اهواز، یزد، قم، رشت) + کامیت/پوش (`00500e1`)

- سند جدید: `docs/city-founding-history/sources/batch-02-provincial-capitals-part2.md` با منابع اولیه (Iranica، Britannica) و ثانویه (ویکی‌پدیا، یونسکو، سایت‌های گردشگری)؛ اختلاف‌ها ثبت شد.
- JSON: ۲۸ ردیف با داده (`counties-founding.json`، `batch_doc` و `sources` برای هر شهر).
- اختلاف‌های مهم: سازندهٔ هرمزداردشیر (اهواز: اردشیر اول/هرمزد اول)؛ تاریخ نام «مشهد» (۱۳۸۹ یا دورهٔ صفوی)؛ تاریخ شهرشدن قم (قرن ۸–۹) و رشت (۱۴۹۵ یا ۱۵۹۵).
- قدم بعدی: دسته ۰۲ بخش ۳ — ۲۱ مرکز استان باقی‌مانده (ارومیه، کرج، ایلام، بوشهر، تهران، شهرکرد، بیرجند، بجنورد، زنجان، سمنان، زاهدان، قزوین، سنندج، کرمانشاه، یاسوج، گرگان، خرم‌آباد، ساری، اراک، بندرعباس، همدان).

## ۲۰۲۶-۱۲-۲۰ | پوشهٔ تاریخ ایجاد شهرها (`docs/city-founding-history/`) — جمع‌آوری منابع اولیه و ثانویه؛ دسته ۰۲ بخش ۱ (اصفهان، شیراز، تبریز، کرمان)

- ساختار قابل گسترش: `README.md` + `counties-founding.json` (۴۸۳ شهرستان، ۲۳ ردیف با داده) + `sources/` (یک فایل Markdown به‌ازای هر دسته).
- سند `sources/batch-02-provincial-capitals-part1.md`: منابع اولیه (ایرانیکا، بریتانیکا، لیوی، کتیبه‌ها) و ثانویه (ویکی‌پدیا، سایت‌های عمومی)؛ اختلاف‌های حل‌نشده ثبت شده‌اند (شیراز ۶۹۳/۶۸۴؛ تبریز ۷۱۴ پ.م./قرن ۳–۷؛ کرمان نام‌گذاری؛ اصفهان افسانه اسکندر).
- قاعدهٔ جدید: هر ادعا با URL، افسانه با برچسب، ادعای ناسازگار یادداشت شود (در README).
- قدم بعدی: دسته ۰۲ بخش ۲ (مراکز ۲۷ استان باقی‌مانده) با همین قالب؛ سپس فاز ۳.

## ۲۰۲۶-۱۲-۲۰ | پایگاه تاریخ شهرستان‌ها — فاز ۱ انجام شد (۱۹ ردیف با منبع؛ ۴۶۴ ردیف باقی)

- فازبندی: فاز ۱ شهرستان‌های با منبع مستقیم و تغییر نام‌های ۱۳۱۴؛ فاز ۲ مراکز استان‌ها و نام‌های تاریخی؛ فاز ۳ بقیه بر اساس استان.
- فاز ۱: شوش، همدان، ری، اراک، جیرفت، هیرمند (شهر سوخته) + ۱۳ شهرستان تغییرنام ۱۳۱۴ (`counties-founding.json`، `status: researched_partial`، منبع URL برای هر ردیف).
- قدم بعدی: فاز ۲ — مراکز ۳۱ استان با جست‌وجوی منابع و ثبت `confidence`.

## ۲۰۲۶-۱۲-۲۰ | پایگاه داده تاریخ تأسیس ۴۸۳ شهرستان — ساختار و نام‌ها ساخته شد؛ تاریخ‌ها هنوز تحقیق نشده (`arena/f0e6e145-s-a-1`)

- مالک: هر دو ستون (اولین سکونت + تأسیس شهر)، رتبه‌بندی سطح شهرستان، خروجی JSON.
- ساخته‌شده: `docs/county-founding/counties-founding.json` (۴۸۳ ردیف از `counties.php`) + `README.md`. همه `status: not_researched`، تاریخ‌ها خالی.
- قدم بعدی: پر کردن تاریخ‌ها به‌تدریج با منبع و `confidence` برای هر ردیف؛ بدون منبع چیزی وارد نشود. سپس مرتب‌سازی صعودی بر `settlement_year`.

## ۲۰۲۶-۱۲-۲۰ | بازیابی وضعیت «WP Persian Extractor» از نشست دیگر (شاخهٔ `arena/4faa0c39-s-a-1`) — بررسی هدفمند، بدون تغییر کد

- بررسی: شاخهٔ `origin/arena/4faa0c39-s-a-1` در `ba2d761` فقط **مرحلهٔ ۱** (۱۰ فایل `wp-persian-extractor/`) را دارد. مراحل ۲ تا ۴ (حدود ۳۲ فایل، سند `deliverables/wp-persian-extractor-stage4-source.md`، پوشه‌های `/tmp/wp-pe-*`) در این مخزن و در ریموت نیستند و در نشست دیگر کامیت/پوش نشده‌اند.
- نشست دیگر با «Daily usage limit» متوقف شد (ریست ۲۹:۱۴ فردا). چت آن نشست هم حافظهٔ این نشست نیست.
- قدم بعدی: نشست فردا از ba2d761 شروع کند؛ کد مراحل ۲–۴ باید از خروجی آن نشست (فایل دانلودی یا کامیت) بازیابی شود، وگرنه از مرحلهٔ ۲ بازسازی شود.

## ۲۰۲۶-۱۲-۲۰ | پرسش وضعیت افزونهٔ «WP Persian Extractor» — گزارش بدون تولید/تغییر کد (شاخهٔ `arena/f0e6e145-s-a-1`)

- **درخواست مالک:** «ساخت افزونه — نام: WP Persian Extractor — نوع: افزونهٔ اختصاصی وردپرس؛ تا کجا پیشرفته؟ فقط گزارش بده.»
- **یافته (بدون اسکن اضافه):** هیچ پوشه/افزونهٔ با نام «WP Persian Extractor» در `wp-content/plugins/` نیست؛ فهرست فعلی: `sa-ai-sentence-cleaner`, `sa-content-metadata`, `sa-editorial-fix`, `sa-faq-restore`, `sa-link-desk`, `sa-live-article-audit`, `sa-refs-tables-fix`, `sa-seo-meta-fix`. نزدیک‌ترین مورد `sa-content-metadata` v0.1.0 (فقط‌خواندنی، استخراج لایه‌ای متادیتا؛ ZIP روی Release `content-metadata-v0.1.0`) است؛ نصب زنده‌اش هنوز تأیید نشده.
- **وضعیت:** پروژهٔ «WP Persian Extractor» در مخزن ثبت/شروع نشده؛ تولیدی انجام نشد و هیچ فایلی جز یادداشت‌های حافظه تغییر نکرد.
- **قدم بعدی:** منتظر تصمیم مالک درباره اینکه این افزونه مستقل ساخته شود یا به `sa-content-metadata` ادغام شود.

## ۲۰۲۶-۱۲-۲۰ | **هیروهای بخش‌های اصلی با پالت مینیمال (رتبه‌بندی مستثنا) — نصب `2.50.30` طبق گزارش مالک؛ QA مستقل باز**

- درخواست مالک: یکدست‌سازی هیروی تصویر مرجع برای بخش‌های اصلی؛ سفید حدود ۷۰٪، خاکستری روشن، کهربایی و سرمه‌ای، مینیمال؛ صفحهٔ رتبه‌بندی مستثنا.
- `m3.css`/`m3.min.css`: هیروهای آرشیو شهرستان/استان/دیدنی، جست‌وجو، هاب راهنما، راهنماهای مقاله، داشبورد نقشه و هیروی صفحهٔ «ترین‌ها»؛ `home.css`: هیروی صفحهٔ نخست (پشتیبانی تم تیره حفظ شد). selector هیروی رتبه‌بندی اضافه نشد؛ قاب عکس‌محور صفحات تکی حفظ شد. نگهبان طراحی در `test-design-2026.php`.
- هم‌زمان اصلاح ریسپانسیو مرحلهٔ قبل در `child.css`/`child.min.css` و تست overflow نگه داشته شد.
- QA ساخت: minifier `--check` و `git diff --check` سبز؛ PHP/browser اجرا نشد. نسخهٔ `2.50.30` ساخته شد؛ دلتا (۸ فایل، 342,614 B، SHA-256 `a10186cebeaf935569a8fbd36162ea1d44971549ae05a33ec5c4958bb7e91633`) و فایل هش در Drive تحویل شدند (ZIP ID `1vTjiqkKG-X-RBsQbCleyUXwur4nA7nyw`, checksum ID `1eDdNzYzaRK4zwrHitvEU4t_NzDydCjfe`). مالک اکنون نصب به‌روزرسانی‌ها را روی سایت زنده گزارش کرده؛ تأیید مستقل نسخه/ظاهر پس از نصب هنوز اجرا نشده.
- شرح ثبت انتشار و گام پروب read-only: `docs/live-site/theme-2.50.30-live-status-2026-12-20.md`.

## ۲۰۲۶-۱۲-۱۹ | **چیپ‌های کلمه‌ای به‌جای کارت‌های کادردارِ شهرستان‌ها (single-city + archive-city) + نسخه `2.50.27 → 2.50.28` تحویل شد**

- **درخواست مالک (۳ اسکرین‌شات):** نام شهرستان‌های هم‌استانی و لیست شهرستان‌های استان که هر نام در کادر بزرگ است → **مدل کوچک کلمه‌ای** مثل چیپ‌های فیلتر صفحهٔ استان (نمونهٔ موجود در سایت).
- **`single-city.php`:** گرید کارت‌های `sa-card-linked` + زیرنویس + `sa-stretched-link` حذف → `<ul flex flex-wrap gap-2>` با چیپ‌های `px-3 py-1.5 text-sm font-bold` هم‌شکلِ چیپ‌های v2.50.1؛ پیشوند «شهرستان » حذف؛ «بدون توضیح»؛ `data-sa-relation` + `#neighbor-counties-section` پابرجا. (marquer `grid-cols-4` تکی نبود → جایگزینی با python روی حلقهٔ `foreach ( $sa_siblings ...`).)
- **`archive-city.php`:** کارت‌های `sa-city-hub-chip` (تیتر+زیرنویس+فلش) → چیپ فقط با نام خام؛ **هر چهار `data-sa-hub-*` حفظ** (فیلتر پهنه/استان/جست‌وجو/شمارنده‌های `sa-2026.js`)؛ زیرنویس به `title` آنکر؛ `is-capital` با رنگ برند + وزن ۸۰۰. `child.css`: بلوک `.sa-city-hub-chip` به حداقل رسید (رنگ از utility های sa-2026)؛ ردهای `__sub/__arrow/...` حذف؛ `child.min` بازتولید.
- **نگهبان:** `test-design-2026` — دو assert تازه جایگزین assert قدیمی stretched-link شد؛ **درس:** assert باید متن منبع PHP را عیناً بگیرد (echo داخل attr باعث FAIL اول شد). ۵۲ سبز / ۴ محیطیِ از پیش موجود؛ `minify --check`، `test_v01_and_build`، `git apply --check` سبز؛ php-wasm وسط نشست دوباره پاک شد → نصب مجدد.
- **دست‌نخورده:** «شهرهای هم‌استانی» بالای منابع و آکاردئون بخش‌های شهرستان جدا هستند؛ `archive-province` کلاس چیپ ندارد.
- **تحویل:** `2.50.28` (پنج نقطهٔ نگهبان + پچ؛ CHANGELOG تم/ریشه؛ `baselines/2.50.28.json` ۵۹۹ فایل)؛ دلتا **`sa-delta-2.50.27-to-2.50.28.zip`** (**۷ فایل**: `CHANGELOG.md`, `archive-city.php`, `assets/css/child.css`, `assets/css/child.min.css`, `functions.php`, `single-city.php`, `style.css`؛ `328,834` B، MD5 **`e00777e42ef4cd246d79b87cb57642c8`**، SHA-256 **`cfd00042e0fea9992fa9f011b3433d6570c28741465f0fd7b044d56dd8979999`**) در درایو **`1a8rxaqRQ5T65jbVCD34NfmjVwuCZl2oT`** (MD5-تأیید؛ `.sha256` `1NtRNgVEhqLEBOq0La6Oyzm5esDhz32pi`، `.md5` `1u2YmVyxsPkOEst8PCw-sjfCZQWpn7M2k`)؛ ZIP کامل `28,726,251` B، SHA-256 **`a2dee40b66e606067ded00faab37c2a54f155915c928da97c95f26190d1c5df0`**، درایو `18hYIlUzAv7NzzfE2PzL3-hb8dxWFO6ZI`.
- **نکات ادامه:** دلتای 2.50.27 (محتوی m3 + inc/toc.php) اگر نصب نشده با هم لازم است؛ PR `arena/e34f795e-s-a-1` ← `main`.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **فهرست مطالب: پوستهٔ inline در `inc/toc.php` (سرور دارای CSS کهنه) + نسخه `2.50.27` و دلتای `2.50.26 → 2.50.27` تحویل شد**

- **بازخورد مالک (اسکرین‌شات ۱۸:۵۹):** «فهرست فقط مونده... بقیه درست شدند» — کارت شناسنامه حذف‌شده (PHP نصب شده) ولی TOC هنوز قرص قرمز/نوار تیرهٔ قدیمی.
- **ریشه‌یابی:** کد مخزن صفر قانون قرمز/تیره برای TOC دارد؛ enqueue با `filemtime` cache-bust است؛ پس **CSSِ سرور کهنه مانده** (نصب دستی PHP را اعمال کرده ولی `m3.min.css`/`child.css` قدیمی‌اند یا CDN کوئری را نادیده می‌گیرد) — HTML تازه است چون کارت رفته.
- **راه‌حل (2.50.27):** `sa_toc_head_skin()` در `inc/toc.php` روی `wp_head` (اولویت ۳۰) → `<style id="sa-toc-skin">` با تعریف‌های بلوک «۱۹» **+ `!important`** (قاب `2px #14161a`، سطح سفید، خط `#d4d4d8`، چیپ `#f4f4f5`، تیتر بدون قرص، آیکون بدون پس‌زمینه، لینک/شماره مشکی، فوکوس مشکی، `overflow:hidden` + `border-radius:0` روی summary) — با همان فرایند نصب `single-province.php` می‌رسد و روی هر CSS کهنه‌ای می‌نشیند. گیت: singular + enabled + بدون `_sa_no_toc` + `sa_toc_post_types` (شامل guide).
- **نگهبان:** بند ۸ `test-toc` چهار assert تازه (`id="sa-toc-skin"`، `border:2px solid #14161a!important`، `background:#fff!important`، ثبت `add_action` روی `wp_head`)؛ ۵۲ سبز / ۴ محیطیِ از پیش موجود؛ `minify --check`، `test_v01_and_build`، `git apply --check` سبز؛ php-wasm سندباکس جدید پاک بود → نصب مجدد.
- **نسخه/ساخت:** `2.50.27` در پنج نقطهٔ نگهبان + ۴ رشتهٔ پچ؛ CHANGELOG تم/ریشه؛ `baselines/2.50.27.json` (`599` فایل).
- **تحویل:** دلتا **`sa-delta-2.50.26-to-2.50.27.zip`** (**۶ فایل**: `CHANGELOG.md`, `assets/css/m3.css`, `assets/css/m3.min.css`, `functions.php`, `inc/toc.php`, `style.css`؛ `240,792` B، MD5 **`9584e525fa026d63eece6fef31ae9c70`**، SHA-256 **`286ab9192ef4ad63b8e6845d38944b148fea1d67a0d32a4cc9aaaae2795a024e`**) در درایو **`18WUSEJ8m6ILK248fQTZTo5upVAn4GRBT`** آپلود و MD5-تأیید شد (`.sha256` `187asXwa8UyQ_-_wF58ZSPuHY6pbBkhrP`، `.md5` `11ke9_RUBpejP5PKorz_4McM58y752alU`)؛ ZIP کامل `sa-gp-child-2.50.27.zip` (`28,725,426` B، SHA-256 **`f026643f3856f3607a3abd70be86e9efa5becc75b8932efe59745d48e43a4f55`**، MD5 `b07d31ba3cf24bd2df26fcd3eb070a4e`) درایو `1530IBeO8WbR90QGJKCM33LjTsx-ALacI`.
- **نکات ادامه:** پاسخ = ریشهٔ مشکل (CSS کهنه) + نصب دلتا + refresh سخت/پاک‌سازی CDN + `m3.min.css` را هم جایگزین کند؛ PR `arena/aff94a9f-s-a-1` ← `main`.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **فهرست مطالب: قاب مشکی/طوسی مینیمال + حذف کارت شناسنامهٔ ۳۱ استان + نسخه `2.50.26` و دلتای `2.50.25 → 2.50.26` تحویل شد**

- **درخواست مالک (۳ اسکرین‌شات):** فهرست مطالب ساده/سبک/سفید/مینیمال ولی ناحیهٔ دورش واضح با **قاب مشکی و طوسی**؛ و در صفحهٔ استان‌ها چون اطلاعات کلیدی تمیز زیر تیتر می‌آید، کارت «شناسنامه و داده‌های کلیدی استان» از هر ۳۱ استان حذف شود. اسکرین‌شات‌ها ظاهر قدیمیِ زنده (نوار تیره/قرص قرمز از نسخهٔ نصب‌نشده) را نشان می‌دهند.
- **فایکس TOC:** بلوک «۱۹» انتهای `m3.css` — بازتعریف `--sa-toc-amber*` به `#14161a`/`#f4f4f5` (همهٔ کاربردهای var خودکار خاکستری/مشکی) + قاب `border: 2px solid #14161a`، خط `#d4d4d8` زیر نوار خلاصه، تیتر بدون قرص، چیپ/هار `#f4f4f5`، فوکوس مشکی؛ فونت/۴8px/`overflow-wrap` دست‌نخورده؛ `m3.min.css` بازتولید.
- **حذف کارت شناسنامه:** `single-province.php` — div `lg:col-span-5` (خطوط ۱۲۴–۱۹۹) با assert عمق حذف، ستون محتوا ← `lg:col-span-12`؛ **یادداشت سرشماری زیر نوار رتبه جابه‌جا شد** با `sa_2026_census_note( sa_fa_digits( (string) $sa_pop_year ), true )` تا پین‌های `test-rankings.php:832` و `test-design-2026.php:251` بدون تغییر تست سبز بمانند.
- **`theme.patch`:** پچ در کپی موقتِ build اعمال می‌شود و سمت قدیمش باید با درخت کاری یکی باشد؛ دو هنک `@@ -157`/`@@ -166` داخل کارت حذف‌شده → **۱۷ خط از پچ حذف** (هنک `@@ -89` «به‌روزرسانی: <time>» ماند)؛ `git apply --check` سبز. php-wasm سندباکس جدید پاک بود → نصب مجدد `@php-wasm/node`.
- **تست/نسخه:** بند ۸ `test-toc` به‌روز (قاب مشکی + خط طوسی + چیپ خاکستری + نبودِ کارت + بودِ census note)؛ ۵۲ سبز / ۴ محیطیِ از پیش موجود؛ `minify --check`، `test_v01_and_build`، پروتکل ۷/۷؛ `2.50.26` در پنج نقطهٔ نگهبان + `theme.patch`؛ CHANGELOG تم/ریشه؛ `baselines/2.50.26.json` (`599` فایل).
- **تحویل:** دلتا **`sa-delta-2.50.25-to-2.50.26.zip`** (**۶ فایل**: `CHANGELOG.md`, `assets/css/m3.css`, `assets/css/m3.min.css`, `functions.php`, `single-province.php`, `style.css`؛ **`239,255` B**، MD5 **`445372e17eb97f5608cd9f0ffdecd1c8`**، SHA-256 **`8b0f41f59b2ff9c0e4a391694b8a5a64e0574bcc24de748c5f25242f77d976b2`**) در درایو **`1zYRpv5XhKT_O6AKh3aUgNb1UX1URjp2z`** آپلود و MD5-تأیید شد (`.sha256` `1whQc-1jibEgtr9osCwiU0MJPjbv28siD`، `.md5` `1G02WErwFdvYpbuTTQql010OqtH-MhF1e`)؛ ZIP کامل `sa-gp-child-2.50.26.zip` (`28,723,804` B، SHA-256 **`1fbb8685a2672e94a5876809ca492e3649eb6533563b46c89fb4d64f4f170388`**، MD5 `c4089431d537b8a6e4c98e4f5a51d220`) درایو `1J-DsM3J6HHpIYTpcqUoPHh7g8PPRDyKc`.
- **نکات ادامه:** سایت زنده تا نصب دستی مالک؛ PR شاخه ← `main` برای CI؛ با هر جابه‌جایی خط بالای `single-province.php:89` هنک `@@ -89` پچ باید دوباره چک شود.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **فهرست مطالب سفید/کهربایی (مرور و ادغام PR #506) + «راهنمای برگزیده» + نسخه `2.50.25` و دلتای `2.50.24 → 2.50.25` تحویل شد**

- **مرور PR #506 (به دستور مالک، قبل از هر کاری):** PR از قبل MERGED بود (`e0e1da3`)؛ ۴ فایل (`m3.css`/`m3.min.css`/`single-province.php`/`test-toc.php`) و پوشش کامل دستور (پوستهٔ سفید/کهربایی `#sa-toc` در همهٔ قالب‌ها، فونت آکاردئون و ۴8px دست‌نخورده، kicker «روایت تحریریه» ← «راهنمای برگزیده» فقط در `single-province.php` — تنها محل وجودش). اما **دو ورک‌فلوی main قرمز بودند** (Build gates + Release child theme؛ روی `9e42053` سبز): ریشهٔ محتمل = تغییر فایلِ تم بدون bump نسخه → ناهمخوانی `baselines/2.50.23.json` → شکست `test_v01_and_build.py` (لاگ blob از سندباکس EOF می‌خورد؛ annotation ها عمومی).
- **ادغام و حل تعارض:** `origin/main` ← این شاخه؛ تنها تعارض دُم `m3.css` (بلوک‌های ۱۶–۱۸ حفظ + پوستهٔ PR به‌عنوان لایهٔ آخر)؛ `m3.min.css` بازتولید (source-sha `1dd3c5010a4c3fb9…`، `--check` سبز). بازبینی تداخل: مارکاپ TOC = `__summary`/`__badge` (سازگار با سلکتورهای PR)؛ رگه‌های `child.css` (num سرمه‌ای، هاور `#ede9dd`، `__count` مرده) زیر m3 بازنده‌اند — دوباره‌کاری لازم نیست.
- **نسخه/ساخت:** `2.50.25` در پنج نقطهٔ نگهبان + `theme.patch` (هر۴ رشته)؛ CHANGELOG تم/ریشه؛ `baselines/2.50.25.json` (`599` فایل). تست: ۵۲ سبز / ۴ محیطیِ از پیش موجود؛ `test-toc` با ادعاهای جدید PASS (۱۰۵ مقاله)؛ `minify --check`، `test_v01_and_build`، پروتکل ۷/۷ سبز.
- **تحویل:** دلتا **`sa-delta-2.50.24-to-2.50.25.zip`** (**۶ فایل**: `CHANGELOG.md`, `assets/css/m3.css`, `assets/css/m3.min.css`, `functions.php`, `single-province.php`, `style.css`؛ **`238,838` B**، MD5 **`589e2b009ba06ea713d77ea07652f15c`**، SHA-256 **`2656c62a7c58c31ef131d56ffa38291dbed39cd264f0545a4bc32e5d05aff808`**) در درایو **`1h4Z70p50KSprH7UXpR7_ISwM_uRut2AG`** آپلود و MD5-تأیید شد (`.sha256` `1eYu8yeiNQLCsl_vNkh2qA7TxQWqceh99`، `.md5` `1SBhkVODoD61fGiNftaEy1pM7UDXBtZ6Y`)؛ ZIP کامل `sa-gp-child-2.50.25.zip` (`28,723,388` B، SHA-256 **`0ff4b2ffce1eb3015538260f7a140a0c70ad7429a1780ce7786dd6b86cba48db`**، MD5 `28c919042f1831a00feb092991e282ef`) درایو `1o596O-NBAZevPO-fz9PaBb6ljYbTnHqo`.
- **نکات ادامه:** سایت زنده تا نصب دستی مالک؛ PR شاخه ← `main` برای سبزشدن CI واقعی (php) و بستن قرمزی main؛ درس: تغییر فایلِ تم روی main بدون bump+baseline = قرمزی هر دو ورک‌فلو.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **رفع باگ «منوی همبرگری کلاً نمایش داده نمی‌شد» + نسخه `2.50.24` و دلتای `2.50.23 → 2.50.24` تحویل شد**

- **ریشه (تأییدشده با CSS Filter Effects 2 + MDN + Chromium issue):** `#sa-mobile-nav` فرزند مستقیم `<header … backdrop-blur-md …>` بود؛ `backdrop-filter` با مقدار غیر از `none` برای فرزندان `position: fixed` بلاکِ containing می‌سازد → `top:4rem;bottom:0` پنل داخل باکسِ 4rem هدر صفر می‌شد و پنل/بک‌دپ/شیت رسم نمی‌شدند؛ دکمه با `initNav()` درست به ✕ می‌چرخید. باگ با دلتای 2.50.23 (کوچِ صفحهٔ نخست به هدر استاندارد) آشکار شد؛ اسکرین‌شات‌های مالک (fp و `/rankings/`) همین را نشان می‌داد.
- **فایکس:** بلوک کامل پنل (کامنت `v2.50.24 (۱۴۰۵/۰۹/۲۹)` + markup) از داخل `<header>` به سطح `body` و بلافاصله بعد از `</header>` منتقل شد (`header.php` ۲۰۰ خط: `</header>` :137، پنل :147→انتها، input جست‌وجو :160)؛ هدر `@@ -149,7 +149,7 @@` در `tools/gp-release/theme.patch` به `@@ -159,7 +159,7 @@` تغییر کرد و `git apply --check` از داخل پوشهٔ تم پاک است؛ `docs/audit/responsive-fixture.html` هم آینه‌ای منتقل شد (پنل بعد از `</header>` :180). ظاهر شیشه‌ای هدر دست‌نخورده.
- **نسخه/ساخت:** `2.50.24` در `style.css:8`، `functions.php:17`، `build.py:19`، هر ۴ رشتهٔ `theme.patch` (functions :44-45 + style :551/:555) و نگهبان `test-seo-coord-archive-fixes.php:617`؛ CHANGELOG تم (`## 2.50.24`) و CHANGELOG ریشه ثبت شد؛ `baselines/2.50.24.json` (`599` فایل) ساخته شد.
- **تست:** ۵۲ PHP-WASM سبز / ۴ شکست محیطیِ از پیش موجود (همان ۴ تا)؛ `minify-css.py --check`، `test_v01_and_build.py` و `test_memory_protocol` سبز.
- **تحویل:** دلتا **`sa-delta-2.50.23-to-2.50.24.zip`** (**۴ فایل**: `CHANGELOG.md`, `functions.php`, `header.php`, `style.css`؛ **`216,754` B**، MD5 **`b01879160d760da7f83355f4319e4665`**، SHA-256 **`ca7ec4095f20ac107421b985fcd716dad1096bcb9f8723cdaf4df277296fee3e`**) در درایو **`1PR7gtRJs4HWGMzkvKUrDYsTjGiHMJOs3`** آپلود و MD5-تأیید شد (`.sha256` = `1I5dyFok8RgpOyyRlrKggwbVl9vfb2N0b`، `.md5` = `1u3gHWaY_Y_98VH-d92lZnjxnVi-M6s2u`)؛ ZIP کامل `sa-gp-child-2.50.24.zip` (`28,721,944` B، SHA-256 **`5fa218c70b7eaa782cafedc0f7690c65821d5d36281f99362e4ee969aa7da2cc`**، MD5 `ada40a07c189eb8544be99e6bdcd9e95`، درایو `1PGlTKAqpgz2OOJunWf4fxBm5C-isiaDd`)؛ پوشهٔ دلتاها `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`.
- **نکات ادامه:** سایت زنده تا نصب دستی مالک؛ `delta.py` پوزیشنال‌هایش PATH است (baseline JSON/zip، نه رشتهٔ نسخه)؛ بررسی پچ فقط از داخل پوشهٔ تم؛ `tests/` داخل zip کامل نیست؛ هیچ تستی به داخل‌بودن پنل در header گیر نمی‌دهد.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **بازطراحی سراسری مالک + نسخه `2.50.23` و دلتای `2.50.22 → 2.50.23` تحویل شد**

- **بازطراحی سراسری (دستور مالک:۸۰٪ سفید +۲۰٪ سرمه‌ای/کهربایی، خط آبی عناوین بجای کادر، فهرست مطالب کارتی، موبایل‌فرندلی):** بلوک «۱۸» `m3.css` (canvas/surface سفید + `--sa-line: 201 209 224` + قاعدهٔ سراسری `border-inline-start: 4px solid currentColor` با `font-weight: 800` + `.sa-2026-prose` `16px` + فیلدهای فرم `≥16px` زیر `640px`)؛ `child.css` (حذف کادرهای بژ/سایهٔ عمیق از `entry-content h2`، هدر آرشیو/مقاله/بخش، `single-attraction h2`؛ `.sa-section__title`/`.sa-card__title` تک‌خطی+بولد؛ `.sa-toc` کارت سفید اِلِواتِد + چیپ/حلقهٔ کهربایی)؛ `rankings.css` (`.sa-rank__tile-label` بولد)؛ `archive-attraction.php` (هیروی سفید، چیپ فعال `bg-petrol`، دکمهٔ ثبت تجربه سرمه‌ای)؛ `front-page.php` (`get_header()`/`get_footer()` استاندارد + `#primary tabindex=-1`). استثناهای مالک با `:not([id="story-heading"])` و `:not(.font-bold)` حفظ شدند.
- **نسخه/ساخت/تحویل:** `2.50.23` در `style.css`/`functions.php`/`build.py`/`theme.patch` + نگهبان `test-seo-coord-archive-fixes.php`؛ `baselines/2.50.23.json` (`599` فایل) ساخته شد؛ `test_v01_and_build.py` سبز. دلتا **`sa-delta-2.50.22-to-2.50.23.zip`** (`14` فایل، **`363,529` B**، MD5 **`ec279b7146615361956e02d19c234585`**، SHA-256 **`d3fa6b845a487a91de411e0a443f57ac87ec26b9f90f83a7062a4a1e0ca9f391`**) در درایو (**`1ZhCPJ77e5bTDwsW018sxXakxwiles2Ku`**) آپلود و MD5-تأیید شد؛ ZIP کامل `sa-gp-child-2.50.23.zip` (`28,721,050` B، SHA-256 `b450928de5f6c1bb6e62f3e77dc5bc05afdb475a2a38c9b090d040e59f3995bb`) در `deliverables/`. آزمون‌ها: ۵۲ PHP-WASM سبز / ۴ شکست محیطیِ از پیش موجود، `minify --check` و `test_memory_protocol` ۷/۷ سبز. نصب با مالک؛ سایت زنده تا آن زمان `2.50.22`.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC. Progress: `11/13` operational phases closed.

## ۲۰۲۶-۱۲-۱۹ | **درخواست طراحی مالک: فوتر آبی تیره با نقطهٔ کهربایی + منوی همبرگریِ «ستون سمت راست» (در `2.50.23` بسته‌بندی شد)**

- **فوتر (همهٔ صفحات):** `footer.php` کلاس `sa-footer-dark` گرفت؛ پس‌زمینه `rgb(var(--sa-brand-dark))` (#1D2D44)، لاک‌آپ رسمی به نسخهٔ سفید (`sa_brand_logo_url('light', 480)` — `logo-light-480.webp`) تغییر کرد و `tests/test-brand-logo.php` با آن هم‌سان شد؛ سرعنوان‌ها/متن‌ها/حاشیه‌ها روشن و hover لینک‌ها کهربایی شد. جلوی هر لینک فهرست و دکمهٔ «ثبت تجربه و مشارکت» یک دایرهٔ ۷px زرد کهربایی `#fbbf24` با `::before` می‌نشیند. همه در بلوک «۱۶» انتهای `assets/css/m3.css` (آخرین لایهٔ بارگذاری) + بازتولید `m3.min.css` با `tools/dev/minify-css.py`.
- **فوتر صفحهٔ نخست:** `footer-home.php` ← `sa_brand_logo('light', 480)`؛ `home.css`: سطح آبی تیره، چیپ‌های نیمه‌شفاف روشن با نقطهٔ کهربایی داخل هر چیپ، تگ‌لاین `#aebdd4` و فوکوس کهربایی.
- **منوی همبرگری:** شیت `sa-mobile-glass__sheet` به ستون سفید `right:0` با عرض `min(86vw, 21rem)` تبدیل شد (تک‌ستونه `minmax(0,1fr)`، تیترها `0.83rem/800`، `overflow-wrap` و اسکرول عمودی داخل ستون → هیچ لینکی از صفحه بیرون نمی‌رود) — بلوک «۱۷» انتهای `m3.css`. صفحهٔ نخست: `sa-fp-nav` زیر ۶۴۰px ستون سفید سمت راست با لینک‌های `13px` بولد شد و کلیک بیرون در `home.js` آن را می‌بندد.
- **پیش‌نمایش/آزمون:** `docs/audit/responsive-fixture.html` به‌روز شد (لینک‌های `m3.css`/`home.css` که جا افتاده بود، مارکاپ دقیق فوتر، مارکاپ `sa-mobile-glass` + بخش صفحهٔ نخست با هر دو منو و هارنس باز/بستن) و روی پورت `8093` سرو می‌شود. **۵۱ تست PHP-WASM سبز**؛ ۴ شکست فقط‌محیطی از پیش موجود (`test-font-loading`/`test-guide-hub` = نیازمند قالب والد، `test-internal-links`/`test-og-card` = نیازمند `STDOUT`/`STDERR` در runner) و `test-tarin-ha` هم `89/89` سبز. `minify-css.py --check` و `node --check home.js` سبز.
- **بدون انتشار:** نسخه/دلتا/`build.py` تغییری نکرد؛ تغییرات از مسیر مشترک (`wp-content/themes/sarzaminaryan-child` ← اسکلت `sa-gp-child`) با بستهٔ بعدی به سایت می‌رسد.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **بستن فاز `11` با اسکیپ موارد دسترسی‌ناپذیر ⏭**

- **دستور مالک:** موارد بدون دسترسی را عبور کن و اگر مورد دیگری نیست فاز را تمام کن. ممیزی مخزن نشان داد `11-b` تا `11-d` فقط به منابع رسمی در دسترس‌نشده یا دادهٔ موجود وابسته‌اند؛ بنابراین این زیرموج‌ها اسکیپ شدند و فاز `11` با این وضعیت بسته شد، نه با ادعای تکمیل داده‌ها.
- **نتایج:** `11-a` (`2.50.22`) زنده و بدون تغییر است؛ `43` شاخص زنده، LFS تابستان ۱۴۰۴ درجهٔ `A` و قفل `SIS v1` تا `2027-03-18` حفظ شدند. هیچ شاخص/عدد/صفحهٔ جدید منتشر نشد.
- **GitHub:** PR #503 → `cffc5a7039dce295aa704420d17c0a27804d744f`؛ PR #504 → `7bafee8c745fd82de367b712718d06f326a66f99`.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC. Progress: `11/13` operational phases closed (`10` complete + Phase `11` with skips).

## ۲۰۲۶-۱۲-۱۹ | **بستن `PR #503` (`2.50.22` → `cffc5a7039dce295aa704420d17c0a27804d744f`)**

- **ادغام و تأیید زنده:** با انتخاب `merge_squash` توسط مالک، PR #503 با `--squash` ادغام شد. قبل از ادغام، CI مرتبط سبز و بررسی زندهٔ `2.50.22` شامل `43` شاخص، ارتفاع `483/483`، خمام `−16`، فرخ‌شهر `2107`، سه شاخص اقلیمی NASA، LFS تابستان ۱۴۰۴ درجهٔ `A` و قفل `SIS v1` تا `2027-03-18` موفق بود.
- **remaining phases: 3** — Phase `10` data-blocked، Phase `11` زیرموج‌های `11-b`+، Phase `12` موارد خارجی/GSC.

## ۲۰۲۶-۱۲-۱۸/۱۹ | **بستن `PR #502` (`2.50.21` → `849c9ea`) و تحویل `sa-gp-child 2.50.22` (فاز `11-الف`: ارتفاع و اقلیم از منابع باز)**

- **تأیید زنده و ادغام `PR #502` (`2.50.21`):** بررسی زنده (`8/8` `fetch_page`) روی `style.css`، `/rankings/methodology/`، `/`، `population`، `lfs=tehran`، `sis` و `/province/tehran/` تأیید شد؛ PR `#502` با `--squash` در `main` ادغام شد (`849c9ea`). مالک با `ask_user` اجرای کامل موج `11-الف` (`full_11a_dem_plus_nasa`) و حفظ LFS روی تابستان ۱۴۰۴ درجهٔ `A` (`keep_1404_q2`) را تأیید کرد.
- **فاز `11-الف` (`sa-gp-child 2.50.22` — `36 → 43` شاخص زنده):** دریافت قطعی ارتفاع `483/483` شهرستان (شامل تکمیل ۴ مختصات جدید: بام و صفی‌آباد `1,233 m`، ترکمانچای `1,621 m`، فرخ‌شهر `2,107 m`، میمه و وزوان `2,005 m`) + `31/31` مرکز استان از `Copernicus DEM GLO-90` via `Open-Meteo Elevation API` (۵ درخواست دسته‌ای، درجهٔ `A`) و اقلیم ۲۵سالهٔ (`2001–2025`) `31/31` مرکز استان از `NASA POWER v2.10.2` (`MERRA-2` / `CERES SYN1deg`، درجهٔ `B`). ساخت ۲ اسنپ‌شات خام JSON، `irangeo/scripts/build_phase11.py` (متصل به `validate --check-build`)، `8` CSV خام، `7` فایل YAML، `8` JSON رتبه‌بندی‌شده، بازتولید `evolution_meta.json` (`peer_groups` `23 → 24`، `SIS v1.0` صفر تغییر) و `data/rankings-irangeo.php` (`1,430,561 B`، `28` شاخص، `5,181` ردیف، `diff=0`). در `inc/rankings.php`: جداسازی مقادیر ۵۴ شهرستان جدید در `$data['extra_counties']` با `sa_rankings_rows_for_indicator()` (حفظ پایهٔ `429` سرشماری)، نمایش یادداشت ارتفاع در `sa_rankings_missing_html()` و جدول مقایسه، فرمت منفی RTL (`LRM + −`) برای `precise=false`، حذف ستاره‌های قضاوتی برای هر ۷ شاخص جدید، کادر `.sa-rank__meta-note` با افشای شفاف تفکیک `~50 km` و اختلاف ارتفاع مدل سلول (البرز `2,429 m` در برابر کرج `1,341 m`، سمنان `+570 m`، خراسان رضوی `+527 m`، ایلام `−500 m`)، توضیح فارسی ساده در `sa_rankings_plain()`، و به‌روزرسانی `§5`/`§6` روش‌شناسی و `Dataset` JSON-LD (`43` شاخص). آزمون‌ها سبز (`irangeo` `58/58` با `PyYAML`، `ruff` تمیز، `validate --check-build` `0` مغایرت، `report --strict` `248,121 / 389,120` B، `test-rankings` `48,203`، `test-rankings-lfs` `144`، `test-seo-coord-archive-fixes`، `test-tarin-ha` `89/89`، `test-dashboard-home`، `test-css-min`، `test-heading-levels`، `test-ai-visibility`، `TOKEN_PARSE` `6/6`، `test_irangeo_slides` `3/3`، `test_relation_html` `2/2`، `test_no_array_cast_selftest` `17/17`، `test_memory_protocol` `7/7`، `test_live_write_policy` `5/5`، `test_v01_and_build.py` `599` فایل). دلتای `sa-delta-2.50.21-to-2.50.22.zip` (`6` فایل، `441,887` B، MD5 `8585f25f2c7d27f1993273abe0699b3f`، SHA-256 `da74364b1b72684e75fddba94b8ac1940ba4955f3fefdc73f5829e746aa8e491`) در درایو (**`1JcFN_YwrNeLGKMtHhkUDqyFQxawP2lCq`**) آپلود و MD5-تأیید شد.

## ۲۰۲۶-۱۲-۱۸ | **بستن `PR #501` (`2.50.20` → `69004b4`) و تحویل `sa-gp-child 2.50.21` (زیرساخت کامل فاز `10`)**

- **ادغام `PR #501` (`2.50.20`):** با دستور صریح مالک (`ask_user`: `yes_merge`, `wait_pdf_grade_a`, `full_prep_25021`)، PR `#501` با `--squash` در `main` ادغام شد (`69004b4`). آینهٔ رسمی PDF نیروی کار تابستان ۱۴۰۵ در خبرگزاری مهر (`media.mehrnews.com/d/2026/12/17/0/6305050.pdf`) یافت شد اما به دلیل نبود جدول `ToUnicode` فونت فارسی، جداول آن در `fetch_page` خالی خوانده می‌شوند؛ بنابراین سایت زنده روی تابستان ۱۴۰۴ درجهٔ `A` نگه داشته شد تا مالک تصویر/PDF جدول ۲ را ارسال کند.
- **زیرساخت کامل فاز `10` (`sa-gp-child 2.50.21`):** افزودن `irangeo/scripts/ingest_lfs.py` + `test_lfs.py` (متصل به `validate --check-build`)، افزودن کلیدهای `lfs_confidence`/`lfs_prev_period`/`lfs_prev_national` در `data/rankings-lfs.php`، حذف کامل رشته‌های ثابت «تابستان ۱۴۰۴ / ۱۴۰۴/۰۷/۱۶ / ۷٫۰ تا ۷٫۷» از `front-page.php`، `template-rankings.php`، `inc/rankings-lfs.php` و `inc/rankings.php` با `sa_rankings_lfs_period_label()` و حفظ ۳ سطر گردشگری VFR. گسترش `ingest_census_1405.py` به ۸ شاخص رسمی (جهت صعودی برای `unemployment_rate`، بارگذاری پایهٔ ۱۳۹۵ از `rankings.php`، `--all-metrics` ۱۷ قالب، `compute_derived_metrics`، `load_split_map` و `reconcile_split_counties` بدون حدس روی ۵۴ شهرستان جدید). پشتیبانی `methodology_break`/`boundary_adjusted` و سرستون پویای `sa_rankings_rank_delta_meta()` + بخش `§8` (`#method-census-1405`) در `/rankings/methodology/` (و جابه‌جایی FAQ به `§9`). افزودن `irangeo/drafts/sis_v2_draft.json` (خارج از `specs/`)، `simulate_sis_v2.py`، `test_sis_v2.py` و گزارش `docs/iran-city-ranking/06-SIS-V2-SENSITIVITY-REPORT.md` (`v2_doc05` `ρ=0.9593`، `v2_dedup` `ρ=0.9355`؛ حساسیت `8/12/16%`؛ `SIS v1` زنده تا `2027-03-18` قفل ماند). آزمون‌ها سبز (`irangeo` `55/55`، `ruff check/format` تمیز، `validate --check-build` `0` مغایرت، `report --strict` `247,879 / 389,120` B، `test-rankings` `45,424`، `test-rankings-lfs` `144`، `test-seo-coord-archive-fixes`، `test-tarin-ha` `89/89`، `TOKEN_PARSE` `9/9`، `test_relation_html` `2/2`، `test_no_array_cast_selftest` `17/17`، `test_memory_protocol` `7/7`، `test_v01_and_build.py` `599` فایل). دلتای `sa-delta-2.50.20-to-2.50.21.zip` (`9` فایل، `316,334` B، MD5 `2328b7ca97320acd776d8ffdfc02c8cb`، SHA-256 `cd9a0352756b4f3a3615d785a6948325586a4d90eea2539bf984af8e52ada06c`) در درایو (**`1WTk_zmuAb0m5EXEJ_MuW83XC-1cJLRvH`**) آپلود شد.

## ۲۰۲۶-۱۲-۱۸ | **بستن `PR #500` (`2.50.19` → `8231472`) و تحویل `sa-gp-child 2.50.20` (تکمیل بخش‌های داخل قالب فاز `12`)**

- **تأیید زنده و ادغام `PR #500` (`2.50.19`):** ممیزی زنده روی `style.css`، `/rankings/`، `?f_season=sp&f_honor=wh`، `?level=province&indicator=world_honors_total`، `?c1=tehran-city&c2=isfahan-city`، `/rankings/methodology/`، `/city/isfahan-city/` و `/province/isfahan/` تأیید شد؛ PR `#500` با `--squash` در `main` ادغام شد (`8231472`). مالک دستور دائمی داد در پایان هر گزارش تعداد فازهای باقی‌مانده تا اتمام ذکر شود.
- **تکمیل بخش‌های داخل قالب فاز `12` (`sa-gp-child 2.50.20`):** ساخت خط‌لولهٔ قطعی `irangeo/scripts/build_phase12.py` (`python3 -m irangeo build-phase12` + `test_phase12.py`) و خروجی `quiz_phase12.json` و `data/rankings-quiz.php` (`18,285` B، `24` سؤال ۴گزینه‌ای: `18` درجهٔ `A` + `6` کارت `verified` یونسکو؛ صفر `conflicted`/`template_only`، ضد تساوی، بُر زدن با SHA-256). افزودن `sa_rankings_quiz_html()` در `inc/rankings-tourism.php` (SSR + fallback `<details>`)، اتصال به `template-rankings.php` و `sa_rankings_page_content()`، کارت دهم میان‌بُر `#sa-rank-quiz`، `initRankingsQuiz()` در `rankings.js` (`innerHTML=1`, `http=0`)، استایل‌های hex/rgba در `rankings.css`. هم‌ترازی جدول مقایسه (برچسب `(توصیفی)` برای شاخص‌های جغرافیایی بدون `is-top` و بدون `(کمتر = بهتر)`؛ جمع فوتر هم‌تراز با خلاصهٔ خودکار) و تبدیل `<aside class="sa-rank-notables">` به `<div role="note">`. آزمون‌ها سبز (`irangeo` `43/43`، `ruff`، `validate --check-build`، `report --strict` `246,347 / 389,120` B، `test-rankings` `45,419`، `test-rankings-lfs` `141`، `test-seo-coord-archive-fixes`، `test-dashboard-home`، `test-tarin-ha` `89/89`، `TOKEN_PARSE` `5/5`، `test_relation_html` `2/2`، `test_no_array_cast_selftest` `17/17`، `test_memory_protocol` `7/7`، `test_v01_and_build.py` `599` فایل). دلتای `sa-delta-2.50.19-to-2.50.20.zip` (`9` فایل، `327,416` B، MD5 `23e1abf4310e6bb822a4de3048b75af4`، SHA-256 `8693eeeb1876b430a8d35a035936e9c9346b4aec8874e9edfe9f47f0e64fb786`) در درایو (**`1mjezT_SZiFhchoLdZGdZXrqwq3lQjw6_`**) آپلود شد.

## ۲۰۲۶-۱۲-۱۸ | **بستن فاز `9` (`PR #499` → `9c94bb4`) و تحویل `sa-gp-child 2.50.19` (پالایش `9` + `10-الف` + `12`)**

- **تأیید زنده و ادغام `PR #499` (`2.50.18`):** پس از بررسی `style.css`، `/rankings/`، `/iran-map/`، `/dashboard/`، `?indicator=latitude_deg`، `?indicator=world_honors_total`، `?f_season=sp&f_honor=wh` (`12/61` SSR) و `/rankings/methodology/`، PR `#499` به `main` ادغام شد (`9c94bb4`).
- **پالایش و توسعه (`sa-gp-child 2.50.19`):** رفع فاصله تا تهران یابنده در `build_phase9.py` (`1/483 → 479/483` با استفاده مجدد از `_load_county_coords` فاز `8`)، برچسب `پایتخت` برای تهران، سال‌های بدون ویرگول (`sa_rankings_tourism_year`)، لینک مستقیم `sa_rankings_entity_url()` در PHP/JS، حذف `..` در ۴ YAML جدید، به‌روزرسانی روش‌شناسی (`۳۵ شاخص پایه` + منابع یونسکو/UN Tourism/فصلی) و `Dataset` JSON-LD (`۳۶ شاخص`). افزودن `irangeo/scripts/ingest_census_1405.py` + `test_census_1405.py` + `docs/iran-city-ranking/05-CENSUS-1405-AND-SIS-V2-PLAN.md` (بدون عدد پیش‌دستانه؛ LFS تابستان ۱۴۰۵ با `۷٫۸٪` در انتظار دریافت مستقیم PDF `nirooyekar05-02.pdf`). افزودن رادار SVG خالص ۶ خوشهٔ `SIS` (`sa_rankings_sis_radar_svg`)، خلاصهٔ خودکار دوئل، نوار چهره‌های نامدار `/tarin-ha/` (`sa_rankings_notable_people_html`) و `tools/instagram/export_irangeo_slides.py` + تست. آزمون‌ها سبز (`irangeo` `41/41`، `export_irangeo_slides` `3/3`، `ruff`، `validate --check-build` `0` مغایرت، `test-rankings` `45,412`، `test-rankings-lfs` `141`، `test-seo-coord-archive-fixes`، `test-dashboard-home`، `test-tarin-ha` `89/89`، `TOKEN_PARSE` `5/5`، `test_relation_html` `2/2`، `test_no_array_cast_selftest` `17/17`، `test_memory_protocol` `7/7`، `test_v01_and_build.py` `598` فایل). دلتای `sa-delta-2.50.18-to-2.50.19.zip` (`9` فایل، `461,642` B، MD5 `2bbe06ff3af41c7292e5ba4385d0f109`، SHA-256 `5b8e1abb2e3149a8fbb98c95557828cdb9fd98b16c9231d1c46ca76ca2dec0db`) در درایو (**`1OCkUzgDHJwnH_FgBZizf2UohZiCeHe2h`**) آپلود شد.

## ۲۰۲۶-۱۲-۱۸ | **ادغام `PR #498` (`2.50.17` → `cd1442a`) + تکمیل فنی فاز `9` نسل ۲ (`sa-gp-child 2.50.18`)**

- **ادغام `PR #498` (`2.50.17` — فاز `8`):** پس از تأیید زنده روی `sarzaminaryan.ir` (`Version: 2.50.17`)، `PR #498` در `main` ادغام شد (`cd1442a`). اسلاگ داشبورد توسط مالک به `/iran-map/` تغییر یافت.
- **فاز `9` (`sa-gp-child 2.50.18`):** ساخت `build_phase9.py` (قفل داده‌های رسمی یونسکو ۲۰۲۶ و UN Tourism BTV Dec 10, 2026 PDF و `score.py`)، افزودن ۴ شاخص استانی جدید درجهٔ `A` (`32 → 36`: `unesco_wh_dossiers_count`, `unesco_wh_standalone_count`, `unesco_biosphere_count`, `world_honors_total`)، پیاده‌سازی ۳ بخش `#sa-rank-global`، `#sa-rank-finder` (SSR + JS روی `483` شهرستان، `noindex` فیلترها) و `#sa-rank-seasonal` (درجهٔ `B` با هشدار سهم دیدار اقوام `52%`/`59%`) در `inc/rankings-tourism.php`، نشان خنثی «توصیفی» برای ۵ شاخص جغرافیایی، هم‌ترازی کامل `iran-map` + ریدایرکت `301` از `/dashboard/`، اصلاح نشان کندوان/مرنجاب و اصلاح یادداشت `موئیل` (Upgrade Programme) در `04-V2-RESEARCH-AND-ROADMAP.md`. آزمون‌ها سبز (`irangeo` `37/37`، `ruff`، `test-rankings` `45,404`، `test-rankings-lfs` `141`، `TOKEN_PARSE` ۱۰/۱۰، `report --strict` `235,896 / 389,120` B، `test_v01_and_build.py`). دلتای مستقیم `sa-delta-2.50.17-to-2.50.18.zip` (`14` فایل، `495,544` B، MD5 `6cecc02b49291b7d77c122eba46ce1e7`، SHA-256 `fe91f87de1e975f61129d0c63d4430b003bd4e95084f8c7d451ea2937ce3f4e8`) در درایو (**`1lliGUvihLHS5Wd0XNyWgVUrGvBoq95it`**) آپلود و هش‌چک شد.

## ۲۰۲۶-۱۲-۱۸ | **ادغام `PR #497` (`2.50.15` → `5d314b7`) و تکمیل فنی فاز `8` نسل ۲ (`sa-gp-child 2.50.16`)**

- **ادغام `PR #497` (`2.50.15` — پیش‌فاز تثبیت):** بستهٔ ترکیبی `sa-delta-2.50.13-to-2.50.15.zip` (`19` فایل، `354,105` B، MD5 `79358f695e6f58edf49a70a772f34401`، درایو `1G5hRk0UvRe0jPym_5cnUSrIuXA9xkRnA`) توسط مالک نصب و تأیید شد (رفع بریدگی موبایل `/rankings/methodology/`، سرتیترهای متحرک HTML/CSS، قفل `noindex, follow` + `X-Robots-Tag` جست‌وجوها، `#method-ownership`، PDF واترمارک‌دار `?sa_rank_pdf=1`، و تک‌دکمهٔ اشتراک‌گذاری زرد). `PR #497` در `main` ادغام شد (`5d314b7`).
- **تکمیل فنی فاز `8` (`sa-gp-child 2.50.16`):** (۱) نقشهٔ تعاملی ۴۷۸ شهرستان با بارگذاری تنبل (`IntersectionObserver`، بدون `innerHTML`، زوم استانی + بازنشانی، `0` بایت اضافه در نمای استان)؛ (۲) افزودن ۷ شاخص جدید با درجهٔ `A` در `irangeo` (`25 → 32` شاخص فعال، `build_phase8.py` قطعی: فاصله تا تهران/مرکز استان، عرض/طول جغرافیایی، استان‌های هم‌مرز، تعداد و بُعد خانوار ۱۳۹۵؛ `SIS v1.0` بی‌تغییر)؛ (۳) رفع `[BUG-20261218-02]` با ۱۲ اصلاح در `data/province-profiles.json` (جمع خانوار دقیق `24,196,035`، جمعیت `79,926,270`، شهرستان `483`) + قفل CI؛ (۴) همگام‌سازی `data/attractions.php` با ۳۰ پروندهٔ میراث جهانی یونسکو ایران تا ۲۰۲۶ (`80 → 87`، نشان الموت و جنگل ابر + ۷ پروندهٔ جدید + `aliases`) و شفاف‌سازی `87 vs 94` در داشبورد؛ (۵) کارت جمع‌وجور «رتبه و موقعیت» در بالای صفحات شهرستان و استان. آزمون‌ها سبز (`test-rankings` `44,889`، `test-rankings-lfs` `141`، `irangeo` `30/30`، `ruff`، `report --strict` `221,617 / 389,120` B، `test_v01_and_build.py`). دلتای `sa-delta-2.50.15-to-2.50.16.zip` (`11` فایل، `455,217` B، MD5 `a48cce7e5a5a5596cc745a44f5aa8c79`) در درایو (**`1y4zTn442PUjsEYdbOV4KXaeV-DuSfe3w`**) آپلود شد (منسوخ‌شده با `2.50.17` و نصب‌نشده).
- **اصلاحیهٔ `2.50.17` روی PR `#498`:** بررسی زنده تأیید کرد سایت هنوز روی `2.50.15` است؛ گام ۲۵ CI (`render-contract-fixture`) لینک دوم استان در `.sa-rank-strip__loc` را گرفت (`expected 1, found 2`). با تبدیل نام استان در `.sa-rank-strip__loc` به `<strong>` (افزودن گارد رگرسیون در `test-rankings.php` → `44,890` چک)، دقیق‌سازی یادداشت نقشه (`پلدختر، مانه و ۴ شهرستان تازه‌تأسیس`) و افزودن تطبیق `aliases` در `sa_dashboard_attractions_with_articles()` (`inc/dashboard.php`)، نسخهٔ `2.50.17` با دلتای ترکیبی مستقیم `sa-delta-2.50.15-to-2.50.17.zip` (`11` فایل، `455,793` B، MD5 `26944da15b9328b39f642b990d93c691`، SHA-256 `9242b1124cc78eab3406b610e5bed51a0575876ffe9bc8ef2c8b7fab770a6c8b`) ساخته، با قرارداد `SA_GP_Delta` و دلتای نصب‌شدهٔ `2.50.13 → 2.50.15` راستی‌آزمایی و در درایو (**`1rjCoUx_s3M7nuiJhRmcIixyCmta4iAr_`**) آپلود شد.

## ۲۰۲۶-۱۲-۱۸ | **کارهای تکمیلی فاز `7` (`PR #496` → `33ad40a` + دلتای `2.50.14`) و پژوهش/فازبندی نسل ۲ (`فاز ۸ تا ۱۲`)**

- **PR #496** پس از سبز شدن چک‌ها در `main` ادغام شد (`33ad40a`). بستهٔ اصلاحات تکمیلی `sa-gp-child 2.50.14` (رفع ۲ نکتهٔ ظاهری فاز `7` + CSV `peer`؛ `4` فایل، `253,879` B، MD5 `c3b776d36aa4d7cd78e08fd484ed7df1`، درایو `1g-RBotBeykE-kacvzJelz_xlc54_lOk_`) ساخته و با تست‌های PHP-WASM (`37,239` / `141`) و `irangeo` (`26/26`) تأیید شد. سند پژوهش و نقشهٔ راه پیشنهادی نسل ۲ (`docs/iran-city-ranking/04-V2-RESEARCH-AND-ROADMAP.md`، **فازهای `8` تا `12`**) تدوین شد و منتظر تأیید مالک است.

## ۲۰۲۶-۱۲-۱۸ | **بستن فاز `7` (`2.50.13` ✅) — تکمیل کامل نقشهٔ راه (`۸ از ۸` فاز فعال)**

- **بستن فاز `7`:** PR #495 در `4a79ae8` ادغام (`Build gates` `50318723507` و `Release child theme` `50318723502` سبز). پس از نصب دلتا توسط مالک (`1fnwMGSn0ntqzW6HQW8oj3pzggOBrynyI`)، `wp-agent.yml` **`50319323175`** (`7793fe9`) سبز شد (`theme=2.50.13`، متای `8227` به ۲۵ شاخص با `backup_id=8242`، `cache-purge: all`، **۱۵/۱۵ پروب HTTP `200`**، `Dataset` فقط روی `/rankings/`، `follow, noindex` روی ۶ فیلتر، CSVهای `sis` بدون کش `7,499` B / `107,598` B). بازبینی زنده (`fetch_page`) همگی قابلیت‌های فاز `7` و رفع هر ۴ نکتهٔ فاز `6` را تأیید کرد؛ `docs/live-site/rankings-2.50.13-status.md` بسته شد و **۸/۸ فاز فعال** به پایان رسید. موعد بازنگری ۹۰روزهٔ وزن‌های `SIS v1`: **`2027-03-18` (۲۷ اسفند ۱۴۰۵)**.

## ۲۰۲۶-۱۲-۱۸ | بستن فاز `6` (`2.50.12` ✅) و آمادهٔ نصب شدن فاز `7` (`sa-gp-child 2.50.13` — ۷ از ۸ بسته)

- **بستن فاز `6`:** PR #494 در `778efd92` ادغام (`Build gates` `50311781608` و `Release child theme` `50311781514` سبز). پس از نصب دلتا توسط مالک، `wp-agent.yml` **`50312329896`** (`a0309200`) سبز شد (`id=8239`، `backup_id=8240`، انتشار `/rankings/methodology/`، `cache-purge: all`، ۱۳/۱۳ پروب HTTP `200`). ۸ صفحهٔ زنده بازبینی و `docs/live-site/rankings-2.50.12-status.md` بسته شد.
- **تکمیل فنی فاز `7` (`DEC-20261218-07`):** افزودن `SIS v1` (۶ خوشه `۲۰/۲۰/۲۰/۱۵/۱۵/۱۰`، درجهٔ `B`، صفر شمارش مضاعف، بازتوزیع وزن شهرستان ۹۰٪←۱۰۰٪، اسلایدر SSR-امن بدون `innerHTML` با `#w=...`)، گروه‌های همتا (`113/228/88` × `19` شاخص، فیلتر `?peer=` `noindex`)، `rank_delta` ۱۳۹۰→۱۳۹۵ هم‌تراز طبس (`10` جابه‌جایی در `population`/`density`/`share`)، پایش آفلاین `python3 -m irangeo report --strict`، موعد بازنگری ۹۰روزه (`2027-03-18` / ۲۷ اسفند ۱۴۰۵)، و رفع هر ۴ نکتهٔ فاز `6`. دلتای ۷فایلی `sa-delta-2.50.12-to-2.50.13.zip` (`364,417` B، MD5 `41047505367a2e3ef927d31eb6c71a8f`) در درایو (`1fnwMGSn0ntqzW6HQW8oj3pzggOBrynyI`) آپلود شد. منتظر «نصب شد» مالک ← اجرای `20261218-p7-verify-2.50.13.json` ← بستن فاز `7` (**۸/۸**).

## ۲۰۲۶-۱۲-۱۸ | بستن فاز `5` (`2.50.11` ✅) و آمادهٔ نصب شدن فاز `6` (`sa-gp-child 2.50.12` — ۶ از ۸ بسته)

- **بستن فاز `5`:** PR #493 در `3d6e1d4` ادغام (`Build gates` `50283682297` و `Release child theme` `50283682083` سبز). پس از نصب دلتا توسط مالک، `wp-agent.yml` **`50308170456`** (`56419c5`) سبز شد (`theme=2.50.11`، متای `8227` به «۲۴ شاخص رسمی» با `backup_id: 8238`، `cache-purge: all`، ۱۹/۱۹ پروب HTTP `200`، `Dataset` فقط روی `/rankings/`). ۹ صفحهٔ زنده بازبینی و `docs/live-site/rankings-2.50.11-status.md` بسته شد.
- **تکمیل فنی فاز `6` (`DEC-20261218-06`):** ارتقای کامل اسکیمای `Dataset` روی `/rankings/` کانونیکال (`identifier`، `version`، `dateModified`، `keywords`، `measurementTechnique`، `spatialCoverage` با `Q794`/`IR` و **۲۴ `DataDownload` CSV**؛ بدون `FAQPage`/`Table`)، ساخت صفحهٔ عمومی روش‌شناسی `/rankings/methodology/` (`sa_rankings_methodology_page_html()` + فیلتر خودکار `the_content` + `[sa_rankings_methodology]` + جدول دقیق امتیاز/ستاره مطابق `irangeo/engine/scoring.py` + لینک‌های دوسویه + اصلاح متن گرد کردن + ترجمهٔ `Rankings` در breadcrumb فرزند)، افزودن `sa_rankings_sitemap_lastmod()` (بدون نشانی `noindex`)، افزودن `/rankings/` و `/rankings/methodology/` به `/llms.txt` و افزودن `twitter:description`/`twitter:image` به `inc/seo.php`.
- **آزمون و تحویل:** ۱۴/۱۴ تست PHP WASM (`test-rankings.php` `35,374`، `test-rankings-lfs.php` `141`، `test-ai-visibility`، `test-seo-*` و …)، کل تست‌های Python (`fa_lint` بدون خطا، `live_write_policy`، `wp_agent_jobs`، `upsert_publish` و …) و `test_v01_and_build.py` (`baselines/2.50.12.json`، `593` فایل) سبز؛ دلتای ۶فایلی `sa-delta-2.50.11-to-2.50.12.zip` (`272,218` B، SHA-256 `9954c1d2…676ed1`، MD5 `3994bddd57755aa97682b74813a34a0b`) در درایو (`1lgdsDXqXv_tD8RgZ5AWXHgLr-tQCkiZP`) آپلود و تطبیق MD5 شد. منتظر «نصب شد» مالک ← اجرای `20261218-p6-verify-2.50.12.json` ← بستن فاز `6` ← شروع فاز `7`.

## ۲۰۲۶-۱۲-۱۸ | بستن فاز `4` (`2.50.10` ✅) و آمادهٔ نصب شدن فاز `5` موج ۱ (`sa-gp-child 2.50.11` — ۵ از ۸ بسته)

- **بستن فاز `4`:** PR #492 در `01218c2` ادغام (`Build gates` `50279067291` و `Release child theme` `50279067021` سبز). پس از نصب دلتا توسط مالک، `wp-agent.yml` **`50280353426`** (`b9dd6ce`) سبز شد (`theme=2.50.10`، متای `8227` به «۱۶ شاخص رسمی» با `backup_id: 8237`، `cache-purge: all`، ۱۷/۱۷ پروب HTTP `200`). ۹ صفحهٔ زنده بازبینی و `docs/live-site/rankings-2.50.10-status.md` بسته شد.
- **تکمیل فنی فاز `5` — موج ۱ (`DEC-20261218-05`):** رد `data/province-profiles.json` تاییدنشده (`+440,201` اختلاف خانوار، `[BUG-20261218-02]`)؛ افزودن ۸ شاخص رسمی با اطمینان `A` از سرشماری ۱۳۹۰/۱۳۹۵ (`16 → 24` شاخص زنده: ۴ استانی + ۴ استان+۴۲۹ شهرستان، هم‌ترازی طبس `69,658` در رشد `1390–1395` با رقم کشوری `1.240084%`). `build_wave1.py`، ۱۲ CSV خام، ۲۴ خروجی JSON/CSV، بازتولید `data/rankings-irangeo.php` (`452,228` B، `9` شاخص، `1,995` ردیف، **۰ اختلاف**)، به‌روزرسانی `inc/rankings.php` (خواندن `palette`، CSV با `0` اعشار، ۸ میان‌بُر، منفی RTL، ۸ خوانش ساده، منبع طبس، `Dataset` پویا با `2011/2025-09`).
- **آزمون و تحویل:** `ruff`، `validate --check-build`، `pytest`/`unittest` (`25/25`)، `test-rankings.php` (`35,292`)، `test-rankings-lfs.php` (`141`)، `test-seo-coord-archive-fixes.php`، `test_live_write_policy.py` (`5/5`) و `test_v01_and_build.py` (`baselines/2.50.11.json`، `593` فایل) سبز؛ دلتای ۵فایلی `sa-delta-2.50.10-to-2.50.11.zip` (`273,289` B، SHA-256 `bc348c6a…8b9275`، MD5 `666cbbcbd493402130086e83c4ad7eb3`) در درایو (`1-BjImERCgU1orMqkevwsfUbMx8lWs27S`) آپلود و تطبیق MD5 شد. منتظر «نصب شد» مالک ← اجرای `20261218-p5-verify-2.50.11.json` ← بستن فاز `5` ← شروع فاز `6`.

## ۲۰۲۶-۱۲-۱۸ | بستن فاز `3` (`2.50.9` ✅) و آمادهٔ نصب شدن فاز `4` (`sa-gp-child 2.50.10` — ۴ از ۸ بسته)

- **بستن فاز `3`:** PR #491 در `19d95ab` ادغام (`Build gates` `50274341863` و `Release child theme` `50274341570` سبز). پس از نصب دلتا توسط مالک، `wp-agent.yml` **`50275574721`** (`e445726`) سبز شد (`theme=2.50.9`، `cache-purge: all`، ۱۴/۱۴ پروب HTTP `200`). ۸ صفحهٔ زنده بازبینی و `docs/live-site/rankings-2.50.9-status.md` بسته شد.
- **تکمیل فنی فاز `4` (`DEC-20261218-04`):** ارتقای لایهٔ نمایش بدون‌پلاگین `/rankings/` در `inc/rankings.php`، `template-rankings.php`، `assets/js/rankings.js` و `assets/css/rankings.css` (نوار کاوش، نقشهٔ عمومی ۳۱ استان با `data/rankings-map.php` و پالت‌های `sequential`/`semantic` + تولتیپ شناور RTL، حذف تکرار LFS روی فیلترها، امتیاز/ستاره/نشان `≈ تقریبی` فقط برای `C`، نوار متادیتا و هشدار پوشش `<60%`، مرتب‌سازی SSR با `aria-sort`، CSV عمومی `?sa_rank_csv=1`، ۱۲ جفت مقایسهٔ سریع، کارت اشتراک‌گذاری `layout="card"` ۳۲۰×۴۲۰ + JSON، `DataDownload` در `Dataset`، و به‌روزرسانی متای سئوی `8227` به «۱۶ شاخص رسمی»). بدون تغییر در `inc/rankings-lfs.php` و `front-page.php`.
- **آزمون و تحویل:** `test-rankings.php` (`27,400`)، `test-rankings-lfs.php` (`141`)، `test-seo-coord-archive-fixes.php`، `node --check`، `test_live_write_policy.py` (`5/5`) و `test_v01_and_build.py` (`baselines/2.50.10.json`، `593` فایل) سبز؛ دلتای ۷فایلی `sa-delta-2.50.9-to-2.50.10.zip` (`252,490` B، SHA-256 `6ed29b38…f77c9`، MD5 `3e91fa8571ea271657330012c7a52d73`) در درایو (`1wJ7LY9xzTZbHzsyhhIVEjBL1YuiMWncX`) آپلود و تطبیق MD5 شد. منتظر «نصب شد» مالک ← اجرای `20261218-p4-verify-2.50.10.json` ← بستن فاز `4` ← شروع فاز `5`.

## ۲۰۲۶-۱۲-۱۸ | فاز `3` ⏳ آمادهٔ نصب (`sa-gp-child 2.50.9` — پایلوت تراکم جمعیت ۳۱ استان)

- PR #490 (فاز `1`) در `6e23541` ادغام و `Build gates` push **`50270963787`** سبز شد.
- در ممیزی سند ۱۲، `[BUG-20261218-01]` کشف و رفع شد: مساحت ۷ استان در `data/region-facts.php` (`1,638,053` ← `1,628,771` کم²، از جمله تهران `18,814→13,692` و البرز `5,833→5,122`) با جدول رسمی مرکز آمار هم‌تراز و در CI قفل شد.
- `population_density.yaml` + CSV خام + خروجی‌های JSON/CSV + `irangeo/scripts/export_php.py` (`export-php` و `diff` با **۰ اختلاف**) + لایهٔ قطعی `data/rankings-irangeo.php` ساخته و بدون پلاگین در `inc/rankings.php` (همراه `sa_rankings_score()` و قفل پیش‌نمایش مدیر `?ranking_preview=1`) متصل شد (`DEC-20261218-03`).
- `24/24` آزمون پایتون سبز، `ruff` پاک؛ دلتای ۶فایلی `sa-delta-2.50.8-to-2.50.9.zip` (`236,730` B، SHA-256 `59540623…57bcabbf`، MD5 `97c129a6a05aa8509ccd5e7216fe13da`) در درایو (`1akVA8mh00MGq-7eYN9JtkYTy6aKqjoEi`) آپلود شد. منتظر نصب مالک ← اجرای `20261218-p3-verify-2.50.9.json` ← شروع فاز `4`.

## ۲۰۲۶-۱۲-۱۸ | تکمیل فاز `1` (`irangeo/engine/` ✅ — ۳ از ۸ فاز فعال)

- اجرای `Build gates` روی `345b9a6` (`50265819580`) سبز تأیید شد.
- موتور رتبه‌بندی و امتیازدهی `irangeo/engine/{scoring,ranking}.py` + CLI (`python3 -m irangeo rank`) + ۷ فیلد اختیاری spec + ۲ ورودی/خروجی پایلوت در `irangeo/data/out/` ساخته و با `23/23` آزمون (از جمله تطابق ۶٬۴۷۱/۶٬۴۷۱ با ۱۵ شاخص زندهٔ PHP و تکرارپذیری بایت‌به‌بایت) تأیید شد (`DEC-20261218-02`).
- دستور دائمی گزارش پایان فاز مالک نیز در `DEC-20261218-02` و `next-session.md` ثبت شد. فاز بعدی: **فاز `3` (پایلوت تراکم جمعیت)** — ۵ فاز فعال باقی‌مانده (`3, 4, 5, 6, 7`).

## ۲۰۲۶-۱۲-۱۸ | بستن فاز `0-الف` (`2.50.8` ✅) و تکمیل فاز `0` (`irangeo/` ✅)

- پس از نصب `sa-gp-child 2.50.8` توسط مالک، کار `20261217-r0-verify-2.50.8.json` با اجرای **`50263437344`** (`a1146b3`) سبز شد: `theme=2.50.8`، `cache-purge: all`، ۱۴/۱۴ پروب (۳ فایل `2.50.7` ← `404`، `Dataset` فقط روی `/rankings/`، `follow, noindex` روی فیلترها). بررسی زندهٔ ۴ نشانی نیز تکمیل و `docs/live-site/rankings-2.50.8-status.md` بسته شد.
- فاز `0` (`irangeo/`) ساخته و با `ruff`، `PyYAML`، `validate --check-build` و `pytest` (`10/10`) تأیید شد: `masters.json` (۵۱۴ موجودیت)، `aliases.json` (۱۴۷ نگاشت دقیق بدون fuzzy)، `_template.yaml` + ۱۵ spec زندهٔ YAML (تطابق ۱:۱ با `data/rankings*.php`)، گیت CI در `build-gates.yml`، و ثبت `DEC-20261218-01`. فاز بعدی: **فاز `1` (`irangeo/engine/`)** (فاز `2` `sz-rank` طبق `DEC-20261217-07` منسوخ است).

## ۲۰۲۶-۱۲-۱۷ | فاز ۰-الف رتبه‌بندی (`2.50.8`) — ثبت `DEC-20261217-08` و آمادهٔ نصب

- آزمون زندهٔ `wp-agent` (PR #487، اجرای `50167410439` → `94c7308`) سبز شد و تأیید کرد سایت زنده همچنان روی `2.50.7` است.
- پس از بررسی مستندات Google Search Central و WordPress Developer Handbook، تصمیم‌های `DEC-20261217-08` ثبت شدند (بدون REST ZIP deploy روی Application Password؛ فیلترهای `/rankings/` قابل خزش `noindex, follow`؛ `Dataset` JSON-LD فقط کانونیکال؛ نصب یک‌ضرب `2.50.7→2.50.8`).
- نسخهٔ **`sa-gp-child 2.50.8`** روی پایهٔ `2.50.6` ساخته شد (اصلاح `direction` بیکاری و `cdir='auto'`، برچسب دوره روی استان، حذف تکرار جدول ۳۱ استان، متن ۱۴+۱، نگاشت اسلاگ `isfahan`→`isfahan-city`، حذف ویرگول `(۱۳۹۵)`، اسکیمای `Dataset` کانونیکال، گاردهای رگرسیون، و کار `20261217-r0-verify-2.50.8.json`). گزارش: `docs/live-site/rankings-2.50.8-status.md`.

## ۲۰۲۶-۱۲-۱۷ | فاز ۰-الف رتبه‌بندی — گزارش زنده، بستن PR #486 و ثبت `DEC-20261217-07`

- گزارش سایت زنده تهیه شد (`site-probe.yml` سبز: `50163730589` و `50163735639`). ناهماهنگی `sa-gp-child 2.50.7` (درایو `1C311Ct5gj5lS-pLCfD4NdSEw0ym1lAdm`) در برابر `main` (`2.50.6`) ردیابی شد.
- به دستور مالک: PR #486 بسته شد (شاخه محفوظ)، مسیر **بدون پلاگین** طبق برنامهٔ اولیه تثبیت شد، و کارهای `20261217-r0-wp-agent-test.json` (آزمون زندهٔ `wp-agent`) و `20261217-r0-verify-2.50.6.json` (تأیید پس از بازگشت `2.50.7 → 2.50.6`) اضافه شدند. بازگشت قالب نیازمند کلیک مالک روی «بازگردانی فایل‌ها» در `wp-admin/admin.php?page=sa-gp-delta` است (`wp-agent` مسیر REST برای `SA_GP_Delta` ندارد).

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ — **F17 ✅ · پروندهٔ نسخهٔ ۰.۱ بسته شد (۱۸/۱۸)** (`sa-gp-child 2.50.6` زنده)

- PR #483 ادغام شد (`761acfc`)، مالک `sa-gp-child 2.50.6` را نصب کرد و کار نهایی `wp-agent` (`50088271258`، `backup_id: 8235`) متاهای `sa_seo_title`/`sa_seo_description` برگهٔ `8227` را به‌روز کرد، کش LiteSpeed را پاک کرد و تأیید زنده گرفت (`follow, noindex` خالص روی فیلترها، CSV پاک `4,142` B، تیتر/توضیح/بنر جامع). گزارش: `docs/live-site/rankings-2.50.6-status.md`.

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ — F16 ✅ (`2.50.5` تأیید زنده) و تحویل دلتای نهایی `2.50.5 → 2.50.6` (`F17 ⏳`)

- **F16 ✅:** PR #482 ادغام (`c2b38f6`)، نصب زندهٔ `2.50.5` و پروب `wp-agent` (`50084656466`): CSV پاک (`4,142` B، بدون هشدار و کش)، `<h1>` فارسی، ODbL، تهران `۲۱`، بنر و چیپ فعال و مورد پسند مالک.
- **F17 ⏳ (`2.50.6`):** اولویت `sa_rankings_robots` از ۱۰ به ۳۰ رسید (`noindex, follow` خالص بدون `index` کنار آن) و تیتر بنر/چیپ/`<h1>` به دستور مالک از «نرخ بیکاری» به «رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران» تغییر یافت (بدون دست‌زدن به ظاهر بنر). دلتای `sa-delta-2.50.5-to-2.50.6.zip` (۶ فایل، ۲۲۰٬۶۴۵ B، SHA-256 `84990b9d6279a3bc2ebd0a55150977c9c98c7ef7cfc7d389a98a4218d8e18dae`) در درایو (`19HGE7BEIvgliT1Y5GOTlABtDUswpqTht`) آپلود و هش‌چک شد. کار نهایی آماده: `20261217-f17-rankings-2.50.6-close.json`.

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ — F12–F15 ✅، رفع ۷ ایراد زندهٔ F13 + بنر F15، و تحویل دلتای `2.50.4 → 2.50.5`

- **F12 ✅:** نصب زندهٔ `sa-gp-child 2.50.4` با `style.css` و `wp-agent ping` (`50076331897`، PR #481) تأیید شد.
- **F13/F14 ✅:** پروب فقط‌خواندنی `20261217-f13-rankings-probe.json` (`50076331897`) و ممیزی کد ۷ ایراد واقعی روی `2.50.4` یافت (`[BUG-20261217-01]`: هشدار `Deprecated: fputcsv()` PHP 8.4 درون CSV کش‌شده، نبود `.sa-rank-page` در مسیر `page.php`، حذف `.sa-lfs__hero` در `lfsSelect()`، `<h1>` انگلیسی، نبود ODbL در HTML، `index,follow` ماندن `?lfs=`/`?indicator=population`، و خطای شمارش `better` در تساوی‌ها ۲۳→۲۱ و ۱۲→۱۱). گزارش کامل فارسی در `docs/live-site/rankings-2.50.4-status.md` ثبت شد.
- **F15 ✅ و F16 ⏳ (`2.50.5`، PR #482):** پس از F14، هر ۷ ایراد رفع شد + بنر معرفی HTML+CSS خالص `.sa-fp-rank-banner` (بدون `<img>`) و چیپ در «چهار مسیر اصلی» + حذف `placeholder` تکراری `template-dashboard.php` + اتصال `test-rankings-lfs.php` به `build-gates.yml` (CI سبز `50078046548`). دلتای `sa-delta-2.50.4-to-2.50.5.zip` (۱۰ فایل، ۲۵۰٬۳۱۹ B، SHA-256 `98cd12b03bcd2bef1d0f0faf1fc9e6a55c0744fe5aa35a89ef9cd5da9e8504f4`، MD5 `0ef085b6fe03588d2937290b702a0505`) در درایو (`1v7PFb2XO97dvOGA06NWEX4ciCh7g7xgN`) بارگذاری و هش‌چک شد. گزارش: `docs/live-site/rankings-2.50.5-status.md`. کار پروب پس‌از‌نصب آماده است (`20261217-f16-rankings-2.50.5-probe.json`).

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ — F12: تصحیح نسخهٔ زنده (`sa-gp-child 2.50.3`) و تحویل دلتای `2.50.3 → 2.50.4` به درایو

- **ریشه‌یابی شکست F12:** بررسی `theme.patch`، `inc/agent-ops.php`، `inc/agent-bridge.php` و `tools/gp-release/files/inc/gp-delta.php` تأیید کرد `sa-gp-child` عمداً `inc/github-updater.php` را بار نمی‌کند (بنابراین `theme-update` همیشه `sa_agent_no_updater` می‌دهد) و `SA_GP_Delta` هیچ مسیر REST در `sa-agent/v1` ندارد (فقط پیشخوان مدیر).
- **تصحیح نسخهٔ زنده:** ادعای قبلی `2.46.1` اشتباه خواندن پوستهٔ غیرفعال `sarzaminaryan-child` بود. پوستهٔ فعال زنده با سه شاهد (`theme-mods` نتیجهٔ `20261217-f12`، واکشی زندهٔ `sa-gp-child/style.css` و اسکرین‌شات پیشخوان مالک) **`sa-gp-child 2.50.3`** تأیید شد (`TD-07` درست بود).
- **تحویل دلتا:** `build.py` (تطابق ۱۰۰٪ با `baselines/2.50.4.json`، ۵۹۲ فایل، SHA-256 `56fd310d21ff49e5ff450020fc5759f943276b0cca993301e482bdd8be7e7e8b`) + `delta.py` ← `sa-delta-2.50.3-to-2.50.4.zip` (۱۰ فایل، ۲۵۶٬۸۲۵ بایت، SHA-256 `ed58d9eafe045bd1d71ea5eab3f99982503977dd11aa86aeacfb36e9a33b7a1a`، MD5 `7e2275742ed3b37e9f1f336ef630651e`). در پوشهٔ درایو `رتبه بندی شهرهای ایران` (`1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`) با شناسهٔ `1WNL7gBjCd_EWRHh03_YkU1EK7hJClJpx` بارگذاری و تطابق حجم/MD5/SHA-256 تأیید شد. سند: `docs/live-site/rankings-2.50.4-status.md`. (یادداشت: در این حساب درایو، پوشهٔ قدیمی `1bIiDR-TxvYuB2_kpNzcL06sj9Nmh1M_h` وجود نداشت.)
- **وضعیت:** هیچ نوشتنی روی سایت انجام نشد؛ **F12 منتظر نصب دستی مالک** از «سرزمین آریان ← به‌روزرسانی پوسته»، سپس F13–F17.

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱ (ادامه): F9–F11 کامل شد، F12 با sa_agent_no_updater مسدود — توقف دستوری مالک تا همین‌جا

- **F9 ✅:** گیت‌های `ecbfc8d` سبز → `gh pr merge 475 --merge` → `386d20a`.
- **F10 ✅:** `release-child-theme.yml` run `50042662275` سبز؛ تگ + Release `sarzaminaryan-child-v2.50.4` (Latest).
- **F11 ✅:** PR #476 (فایل کار) ادغام؛ job `20261217-f11` (run `50045309883`) متای `sa_seo_title` روی صفحهٔ 8227 نوشت + cache-purge + probe: `<title>` زنده فارسی، robots `index,follow`، canonical خودش. نکته: تغییر post_title با 409 سایت رد می‌شود؛ متا مسیر درست است.
- **درس dispatch:** اولین اجرای F11 با «Build gate waiting» شکست چون بلافاصله بعد از merge اجرا شد؛ صبر تا سبز شدن build-gates همان SHA، بعد dispatch (به‌عنوان گیت محلی با `check_build_gate.py` قبل از dispatch تکرار شد).
- **F12 ⛔:** PR #477 (فایل کار + تیک‌های PHASES) ادغام (`13c4f09`)؛ job `20261217-f12-theme-2.50.4` (run `50048085610`) با `HTTP 500 sa_agent_no_updater` شکست — dead-end قدیمی `learnings.md` (قالب زنده updater ندارد). مسیر درست: `build.py`+`delta.py` → درایو → پیشخوان. **کشف مهم:** style.css زنده (با cache-buster) = **2.46.1**؛ ادعای «2.50.3 زنده» در TD-07 احتمالاً مثبت کاذب (آخرین theme-update موفق `20261208-theme-2.46.1`).
- **توقف دستوری مالک («تا همینجا ثبت کن. ادامه برای بعد»):** حافظه به‌روز شد؛ نشست بعدی از F12 (مسیر جایگین نصب) آغاز می‌شود.

## ۲۰۲۶-۱۲-۱۷ | عملیات ۰.۱: پیاده‌سازی کامل نرخ بیکاری استان‌ها (2.50.4) در PR #475 با گیت‌های سبز + پروتکل ادامهٔ خودکار فازبه‌فاز

- **F0–F8:** داده (تابستان ۱۴۰۴ با اعتبارسنجی سه‌گانه)، نقشهٔ ۳۱ استان (GeoJSON ODbL، corr=0.9698)، `inc/rankings-lfs.php` (جست‌وجو/کارت/نقشه/فهرست/CSV/بازخورد)، اتصال قالب/JS/CSS، نسخه 2.50.4، مستندات (I-11، رأی تک‌صفحه)، بازبازی گیت GP (`baselines/2.50.4.json`). تست: `test-rankings-lfs` ۱۱۸ + `test-rankings` ۲۷٬۲۰۷ سبز؛ ۵۲/۵۶ محلی. PR **#475** گیت‌ها سبز.
- **پروتکل مالک:** ادامهٔ خودکار تا اتمام پروژه + مجوز انتشار هر فاز قابل انتشار؛ ثبت در `PHASES.md` و `.memory/next-session.md`؛ فازهای F9–F17 (ادغام، ریلیز، عنوان، نصب زنده، راستی‌آزمایی، گزارش، بنر معرفی صفحهٔ اصلی، انتشار بنر، بستن).

## ۲۰۲۶-۱۲-۱۶ | ادغام PR #473، بستن تمام ۷ PR و ۵ Issue باز و ثبت کامل بدهی‌ها (`TD-09`–`TD-13`)

- **ادغام و پاک‌سازی PRها و Issueها (به دستور مالک):** **PR #473** با کامیت `06cd3ee` در `main` ادغام شد. تمام **۷ PR بازِ پیشین** (`#446`، `#423`، `#421`، `#389`، `#373`، `#304`، `#179`) و تمام **۵ Issue باز** (`#426`، `#427`، `#429`، `#432`، `#433` با وضعیت `not planned`) با کامنت توضیحی بسته شدند تا هیچ مورد بازی نماند. شاخه‌های بایگانی `origin/arena/dfebbd05-s-a-1` (`TD-02`) و `origin/arena/dd191150-s-a-1` (`TD-11`) حذف نشده‌اند.
- **ثبت بدهی:** `TD-06` به‌روزرسانی و `TD-09` تا `TD-13` (شامل `V02` سمت هاست، جلفا `8086`، PR #304 و `#426/#427` و `county-waves.json`، Issueهای `#429/#432/#433`، و باقی‌ماندهٔ `V03`–`V39` / بررسی دیداری `2.50.3`) به `docs/ops/TECH-DEBT.md` افزوده شدند. کار تازه تا دستور بعدی مالک متوقف است.

## ۲۰۲۶-۱۲-۱۶ | ادغام فاز ۲ (`PR #472`) و تکمیل فاز ۳ (`V01`/`V02`/جلفا) و فاز ۴ (مستندات و تریاژ)

- **ادغام فاز ۲:** PR #472 در `main` (`8dde0fec`) ادغام شد و `Build gates` روی `main` (`49921675947`) سبز شد. اجرای دستی فقط‌خواندنی `collect.yml` (`49921692965`) گام‌های `Install collector dependencies`، `Publish step summary` و `Upload report artifact` (`site-reports-49921692965`، `1821` بایت) را با موفقیت گذراند و از طریق annotations تأیید کرد که فعلاً **۰ از ۵ Secret** تنظیم شده است.
- **تأیید زندهٔ `2.50.3` (`TD-07`):** بررسی فقط‌خواندنی `/rankings/` و `/city/bileh-savar/` تأیید کرد که `sa-gp-child 2.50.3` روی سایت زنده نصب شده است (مقایسهٔ ۲–۳ شهرستان، فهرست ۳۱ استان/۴۸۳ شهرستان، نوار بالای «رتبه در ایران» و عددهای گردشده).
- **فاز ۳:** مشخص شد `V01` (`inc/telegram-bot.php`) در قالب فعال زنده `sa-gp-child` از `2.46.3` درون `tools/gp-release/theme.patch` رفع شده است؛ برای حفاظت دائمی، `tools/gp-release/test-v01-telegram-bot.php` (شامل شبیه‌سازی double-sanitize `#21989`) و `tools/gp-release/test_v01_and_build.py` (تطبیق کامل `baselines/2.50.3.json` و ۵۸۹ فایل + گاردهای `V01`/`V02`) ساخته و به `build-gates.yml` متصل شدند. هم‌ترازی قالب پایهٔ قدیمی `sarzaminaryan-child/inc/telegram-bot.php` به `TD-08` (هنگام `2.50.4`) موکول شد. برای `V02` چک‌لیست هاست `docs/ops/V02-PHP-ERROR-DISPLAY-CHECKLIST.md` نوشته شد (`S80` خصوصی ماند و صفر فراخوانی نمایش خطا در قالب تأیید شد). برای جلفا، بررسی فقط‌خواندنی زنده تأیید کرد نوشتهٔ `8086` در وضعیت `publish` است و هنوز HTML قدیمی ایستا دارد (به دلیل شرط `draft` در `article-zip.php:189–190` و تلهٔ `visit-guide.php:8–10`)؛ نتیجه در `docs/live-site/attraction-tracker/NEXT.md` ثبت شد.
- **فاز ۴:** گزارش تریاژ `docs/ops/TRIAGE-2026-12-16.md` (۷ PR، ۵ Issue، شاخهٔ `arena/dfebbd05-s-a-1`) نوشته شد (بدون بستن/حذف خودسرانه). `docs/ops/TECH-DEBT.md`، `PROJECT_STATUS.md`، `tools/gp-release/README.md`، `docs/live-site/rankings-2.50.3-status.md`، `SESSION-STATE.md`، `.agent/STATUS.md` و `.memory/` همگام‌سازی شدند.
- **وضعیت سایت زنده:** صفر نوشتن روی وردپرس.

## ۲۰۲۶-۱۲-۱۶ | ادغام فاز ۱ (`v2.50.3`)، ثبت بدهی فنی و تکمیل فاز ۲ (`collect.py` / `collect.yml`)

- **تکمیل و ادغام فاز ۱:** در نخستین اجرای CI روی PR #471 (`49916938026`)، پس از سبز شدن `no-array-cast`، گام `render-contract-fixture` روی تکرار پیوند استان←شهرستان در `#ranking-section` خطا داد (`[article]: expected 1, found 2`). با کامیت `c49a5900` پیوندهای سادهٔ درون `<section id="ranking-section">` در `tools/live-site/check_relation_html.py` از شمارش تکرار `[article]` مستثنا شدند (با تست در `test_relation_html.py` و مستندسازی در `docs/live-site/province-links/standard.md`). پس از سبز شدن `Protect Critical Files` (`49917680723`) و `Build gates` (`49917680696` و `49917664502`)، PR #471 در `main` (`534dc854`) ادغام شد. `Release child theme` (`49919385310`) ریلیز `sarzaminaryan-child-v2.50.3` را منتشر کرد و `Build gates` روی `main` (`49919385417`) سبز شد.
- **ثبت بدهی فنی:** دفترچهٔ `docs/ops/TECH-DEBT.md` با ۷ مورد (`TD-01` تا `TD-07`) ایجاد شد.
- **فاز ۲ (`scripts/collect.py` و `.github/workflows/collect.yml`):** پس از پژوهش روی GitHub Actions secrets، `googleapiclient.http` (`num_retries` و `socket.setdefaulttimeout`) و Bing Webmaster API، کل اسکریپت `scripts/collect.py` مقاوم‌سازی شد (بارگذاری تنبل و کش‌شدهٔ `google_credentials()` درون `try/except`، JSON خام/BOM و `base64`، نرمال‌سازی `GA4_PROPERTY_ID`، پیام خطای امن بدون نشت راز/`apikey`، بازآزمایی، تولید همیشگی `summary.json`/`summary.md` و `GITHUB_STEP_SUMMARY`). ۱۰ آزمون آفلاین در `scripts/test_collect.py` نوشته و به `build-gates.yml` متصل شدند. راهنمای `docs/ops/ANALYTICS-COLLECT-SETUP.md` ایجاد شد.
- **وضعیت سایت زنده:** هیچ نوشتنی روی وردپرس انجام نشد.

## ۲۰۲۶-۱۲-۱۶ | فاز ۱ — همگام‌سازی رتبه‌بندی ملی `2.50.3` و رفع ۴ مثبت کاذب `test_no_array_cast.py`

- **دستور کار:** اجرای فاز ۱ از برنامهٔ ۴فازی: آوردن کار رتبه‌بندی ملی `2.50.3` (`arena/dfebbd05-s-a-1`) روی `main`، رفع ۴ خطای `Array to string` در CI و باز کردن PR (با پژوهش در گیت‌هاب/گوگل برای راهکار بهتر و سریع‌تر).
- **یافته:** هر ۴ خطای `inc/rankings.php` (۱۴۸۰، ۱۷۶۸، ۱۸۸۰، ۱۸۹۴) در run `49663288693` مثبت کاذبِ `tools/live-site/test_no_array_cast.py` بودند؛ تمام ۱۰۸ فراخوانی `esc_*` و ورودی‌های `$_GET` (از مسیر `sanitize_text_field`) بازبینی شدند. ۲۷ فایل خام `county-*.txt` (~۲ مگابایت از موج `w28/w29` در ۱۰ دسامبر، دارای نسخه در Google Docs) و `tools/content-metadata/runs/ingest-last.log` عمداً روی `arena/dfebbd05-s-a-1` نگه داشته شدند تا ریشهٔ `main` با فایل‌های خام آلوده نشود و چیزی حذف نگردد.
- **تغییرات:** انتقال ۳۴ فایل رتبه‌بندی `2.50.0–2.50.3` (شامل `.memory/wiki/learnings.md` و `decisions.md` و `stack.md`) بدون تغییر در درخت `wp-content/themes/sarzaminaryan-child/`؛ ارتقای `tools/live-site/test_no_array_cast.py` (پوشاندن HTML/رشته/توضیح/heredoc، حوزهٔ تابع، پیش‌فرض پارامتر، `global` و `use(...)`، تفکیک سه‌تایی امن از `?:` و `??`، پیش‌فیلتر `RISKY`) و افزودن ۱۷ سنجه به `tools/live-site/test_no_array_cast_selftest.py`.
- **راستی‌آزمایی محلی:** `build.py` بستهٔ `sa-gp-child-2.50.3.zip` را با همان `SHA-256 78424a9c9a08ec00624cdc40f7679c7da7c780768821a19992505f6a87057631` و تطابق دقیق `baselines/2.50.3.json` ساخت؛ `test_no_array_cast.py` (۰ خطا، ~۰٫۵۵ ثانیه)؛ `test_no_array_cast_selftest.py` (۱۷/۱۷ سبز)؛ `node --check` برای `rankings.js` و `php-wasm-runner.mjs`؛ آزمون‌های پایتونِ `test_memory_protocol`، `test_ci_coverage`، `test_workflow_safety`، `test_build_gate`، `test_changed_counties`، `test_relation_html`، `test_render_fanout` همگی سبز.
- **وضعیت سایت زنده:** هیچ نوشتنی روی وردپرس انجام نشد.

## ۲۰۲۶-۱۲-۱۵ | بازسازی بخش آموزش کمپینگ — متن‌ها پاک، قالب‌ها منتشر، اجرای زنده منتظر نصب دلتا

- پوشهٔ درایو «آموزش و بقا» (۱۰ فایل) خوانده شد؛ گزارش `docs/camping-education/REBUILD-REPORT-2026-12-15.md`، بریف یکپارچه، مقالهٔ تازهٔ `backpack-packing-guide` (۵ FAQ، ۳ کارت WebP تولیدی). رد ماشینی از ۶۸ مقاله پاک شد (۵ مقاله ویرایش لحن)؛ لینت ۰ هشدار؛ `ready-guides.php` ۶۸ راهنما.
- قالب قدیمی ۲.۴۶.۱→۲.۴۶.۲: PR #449 ادغام؛ Build gates روی main پس از سه آزمون ناهمخوان (MAIN_CITY، figcaption کارت جایگزین، و `'12 // LICENSE_PLATE'`/`'13 // AREA_CODE'` در `section-identity.php` — PR #450) برای نخستین بار از ۱۳ دسامبر سبز شد؛ Release 2.46.2 منتشر. افزونهٔ ممیزی ۱.۲.۳.
- اجرای زندهٔ job ۰۱ در گام `theme-update` ایستاد: قالب فعال `sa-gp-child 2.46.10` به‌روزرسان گیت‌هاب ندارد. بستهٔ GP ۲.۴۶.۱۱ با `tools/gp-release/build.py` ساخته و دلتای ۸ فایلی به پوشهٔ تحویل‌های درایو رفت؛ job ۰۲ بدون theme-update و با پیش‌شرط `ping require_theme=2.46.11` (ویژگی تازهٔ `wp_agent.py`) آماده است (PR #451).
- **اجرای زنده انجام شد:** مالک دلتا را نصب کرد؛ job 02 (run 49510096706) موفق: ping قالب ۲.۴۶.۱۱، ۶۷ به‌روزرسانی پشتیبان‌دار، راهنمای تازه ID 8224 منتشر، کش پاک، پروب ۲۰۰.
- ابزار تازه: `tools/dev/php-wasm-runner.mjs` اجرای آزمون‌های PHP قالب بدون php محلی.

## ۲۰۲۶-۱۲-۱۴ | برنامهٔ اختصاصی الگوی جاذبه‌ها — تصمیم مالک، ۳ پایلوت و پژوهش لنگرها (بدون تغییر سایت)

- **دامنهٔ مالک:** قالب واحد + ۳ پایلوت برای تأیید، بعد گسترش به ۶۰؛ نقشه «شماتیک تمام‌خودکار» از مقصد/پارکینگ/شهر نزدیک/مختصات تأییدشده (سبز خودرو، خط‌چین پیاده، نشان سایت، مقیاس تقریبی؛ بدون ادعای مسیر دقیق) و دانلود SVG؛ امتیاز هر محور یک نمرهٔ واحد از دادهٔ وب + خوانش نظرها، با جملهٔ «پس از پژوهش از سطح اینترنت و نظرات مردم در سایت‌های مختلف…، به ترتیب این‌گونه گزارش شده» و بدون نام منبع در متن نمایان؛ منابع فقط در `report.sources` (پنل «منابع:» + ۴ برچسب اول با «؛»).
- **پایلوت‌ها (از `queue.csv`، نه در `live.csv`):** `ahvaz-karun-riverfront` (اهواز ۲۷۱ / خوزستان ۲۵۷) · `fandoqlu-forest-ardabil` (نمین ۱۴۶ / اردبیل ۳۳) · `shorabil-lake-ardabil` (اردبیل ۱۴۱ / اردبیل ۳۳). پیش‌نویس‌های قدیمی در `docs/live-site/attraction-drafts/{khuzestan,ardabil}/` باید بازنویسی شوند (جملهٔ تکراری، «تجربهٔ میدانی من»، مختصات قدیمی).
- **سند کامل:** `docs/live-site/attraction-tracker/PLAN-2026-12-14-template-3-pilots.md` — تصمیم‌ها، قواعد `sa-trip-draft/1` و whitelist متا، زنجیرهٔ اعتبار عکس، قواعد نقشه و KSES، ۸ محور `sa_trip_axes`، لنگرهای مختصات، وضعیت کاورها، تعارض‌های عددی، پرچم‌های باز و گام‌ها.
- **لنگرهای تازه (فقط Nominatim؛ Overpass در دسترس نیست):** فندقلو relation 9709958 → ۳۸٫۳۹۵۷۳/۴۸٫۵۵۷۵۴ (پارکینگ در OSM ثبت نیست؛ «پارکینگ» در کادر فندقلو خالی)؛ نمین ۳۸٫۴۲۴۰/۴۸٫۴۸۴۰؛ تله‌کابین حیران way 447684919 → ۳۸٫۴۱۷۳۵/۴۸٫۵۷۷۲۵؛ جاده تله‌کابین فندقلو ۳۸٫۴۱۰۸۷/۴۸٫۵۶۹۴۱؛ خانقاه–فندقلو ۳۸٫۳۹۵۰۳/۴۸٫۵۳۲۶۰. اهواز، شورابیل و پل‌ها/پارکینگ‌های ساحلی از قبل ثبت‌اند (سند بخش ۶).
- **کاور:** شورابیل آماده (panoramio، Alireza Javaheri، CC BY 3.0، ۴۹۲۸×۳۲۶۴؛ جایگزین‌ها CC BY-SA 4.0). فندقلو: گزینه‌های تازهٔ تأییدشده `File:Ardebil.jpg` (۴۰۳۲×۳۰۲۴، IranMinaEbrahimi، CC BY-SA 4.0) و سری `Autumn in the Namin Forest 1–12 (Mehr, 2025)` (۱۲۸۰×۸۵۳، Mohammad Dashti، CC BY 4.0) در برابر پانوراما ۱۲۴۷۲×۲۷۷۰. کارون: کاور تأییدشدهٔ با ابعاد کافی **ندارد** (فقط ۱۰۰۰×۶۶۷ «Karun River hosting migratory birds 01» و ۱۰۰۰×۶۶۲، هر دو CC BY 4.0) → نیازمند فایل مالک (`sa-archive`)، اصل Commons یا همان کیفیت پایین.
- **ابزار:** زیر php-wasm گارد `if ('cli' !== PHP_SAPI) exit;` در `tools/visit-lab/preview.php` بی‌صدا ۰ بایت می‌دهد (`PHP_SAPI === 'wasm'`)؛ رفع: پذیرش `cli`+`wasm`. API ویکی‌انبار فقط با `fetch_page`؛ `curl` مستقیم rc=35/000؛ `image_search` نام دقیق فایل را هدف نمی‌گیرد؛ Nominatim همیشه `viewbox`+`bounded=1`.
- **انجام‌نشده (عمدی):** هیچ فایل کد/قالب/دادهٔ پایلوت ساخته یا تغییر نکرد و هیچ انتشار/تغییر زنده‌ای نیست. قدم بعد: تعیین کاور فندقلو/کارون با مالک ← وصلهٔ گارد SAPI ← ساخت `tools/attraction-lab/` و ۳ بستهٔ پایلوت ← تأیید مالک ← دستهٔ ۶۰.

## ۲۰۲۶-۱۲-۱۴ | ۴۰۳ گوشی با VPN در برابر سایت سالم — بدون تغییر سایت

- **گزارش مالک:** اسکرین‌شات گوشی (VPN روشن) صفحهٔ `403 Forbidden — Access to this resource on the server is denied!` روی دامنهٔ اصلی نشان می‌داد؛ همهٔ مرورگرهای همان گوشی.
- **سنجش همان شب با کاوش فقط‌خواندنی رانر GitHub** (`site-probe.yml`، run `49402932348`، job `probe` `152057379062`، ۲۱:۵۷–۲۱:۵۸ UTC): **۳۱/۳۸ مسیر ۲۰۰، صفر ۴۰۳**؛ پنج ۳۰۱ عمدی، یک ۴۰۱ عادی ping بی‌احراز، `/this-page-should-be-404-xyz/` → ۴۰۴ درست؛ `/`، `/wp-login.php`، `/wp-json/`، `/province/tehran/`، `/city/tabriz/`، `/travel-guide/`، `/wp-sitemap.xml` سالم. DNS: `A → 88.135.68.12` بدون AAAA. **سایت سالم است؛ ۴۰۳ مخصوص IP همان اتصال VPN است** (صفحهٔ پیش‌فرض LiteSpeed پیش از وردپرس).
- **رد فرضیه‌های کد/افزونه:** Wordfence/iThemes روی سایت نیست؛ قالب هیچ ۴۰۳ صفحه‌ای نمی‌سازد؛ تنها `Deny from`/`Require all denied` مخزن `.htaccess` پوشهٔ پشتیبان `inc/guide-migrate.php` (`wp-content/sa-guide-backups/`) است که بی‌ربط به ریشه است. `.htaccess` ریشه در Git نیست.
- **تحویل:** سند `docs/ops/403-BLOCKED-VISITOR-2026-12-14.md` (سنجش + دستور کار مالک: تست بدون VPN، دیدن IP، IP Blocker سی‌پنل، Metrics → Errors، تیکت میزبان‌فا ۹۱۰۰۱۳۷۹-۰۲۱ با متن آماده)؛ `BUG-20261214-01` در `bugs.md`؛ `LEARN-20261214-01` در `learnings.md`.
- **هیچ تغییر زنده، `.htaccess`، افزونه یا تنظیم هاست انجام نشد.** قدم بعد: نتیجهٔ تست بدون VPN مالک؛ اگر باز شد ← پرونده از سمت سایت بسته است.

## ۲۰۲۶-۱۲-۱۴ | توقف موقت پروندهٔ مستقل آنالیز — دستور مالک

- پوشهٔ تخصصی `tools/seo-analytics/` مستقل از کد سایت تثبیت شد؛ `docs/site-analytics.md` نقشهٔ ابزارها، گزارش/دادهٔ خصوصی تاریخ‌دار، Drive/Sheets و محدودیت‌ها را ثبت می‌کند. README ریشه، TOOLBOX و README تخصصی به آن ارجاع دارند؛ دادهٔ حساب در Git عمومی قرار نگرفت.
- مالک خواست PR #447 ادغام و پرونده تا بعد بسته/متوقف شود. وضعیت نهایی ادغام در خود PR مرجع است؛ درخواست ادغام به معنی deploy یا فعال‌کردن collector نیست. تا دستور بعدی کار تازه، نصب/OAuth، trigger یا ممیزی جدید انجام نشود.
- ۷ تست Node و۵ Python قبلاً موفق؛ گیت کلی کارت MAIN_CITY خطا دارد و رفع/دورزدن آن در این پرونده انجام نشده است. هیچ تغییر سایت یا ارسال ایندکس مجاز/اجرا نشد.

## ۲۰۲۶-۱۲-۱۴ | گسترش مجاز ممیزی Google/Bing — سایت دست‌نخورده

- مجوز مالک برای استخراج و ممیزی فقط‌خواندنی گسترش یافت؛ اجرای تغییر سایت، robots/noindex، canonical، redirect، tag، ارسال sitemap یا درخواست index همچنان مجاز نشده است. صفر نوشتن زنده.
- ایمیل‌های Bing/Clarity و خروجی‌های اضافی Drive خوانده و منابع نامرتبط قرنطینه شدند. تصاویر تاریخی از وضعیت زنده جدا و تطبیق مستقل روزانهٔ دو خروجی GSC انجام شد. گزارش تفصیلی/متریک و شناسه‌های حساب فقط در مسیر ignored خصوصی و دفتر Sheets است، نه Git عمومی.
- `public_audit.py` و job دستی GET-only به `site-probe.yml` افزوده شد: HTTPS/TLS معتبر، origin محدود، سقف زمان/اندازه/تعداد، بدون secrets و بدون deploy. اجرای نهایی `49279158754` موفق؛ ۳۵ نمونه و همهٔ۷sitemap فرزند خوانده شد. این شواهد عمومی اثبات ایندکس یا لاگ موتور جست‌وجو نیستند.
- دانلود artifact به blob محدود بود؛ متادیتای صرفاً عمومی از API annotations بازیابی شد. تله: سقف notice در هر گام۱۰است، نه۴۸؛ خروجی فشرده و تست round-trip اصلاح شد. dispatch workflow تازه تا ثبت در default branch ممکن است404دهد؛ از `site-probe.yml -f mode=seo-evidence` روی همین شاخه استفاده شود.
- collector اجازهٔ دقیق فرستنده Bing/Clarity دارد؛ ۷ تست Node +۵ تست Python محلی موفق. خطای تشابه‌دامنه در توسعه با تست کشف و پیش از اجرای collector اصلاح شد. این موفقیت برابر CIسبز نیست؛ Build gates قبلاً در کارت MAIN_CITY شکست داشته و تغییر سایت برای رفع آن انجام نشد.
- گزارش پایه نهایتاً Driveشد؛ بارگذاری محاسبات مجدداً rate-limit خورد. گزارش تکمیلی وJSONممیزی در `tools/seo-analytics/private/2026-12-14/` تحویل محلی؛ collector/OAuth/trigger/APIخصوصی GSC/GA/Bing و تحلیل خودکار آینده فعال نشده‌اند. دفتر Sheets با مجوز جدید و نتایج به‌روز شد.
- قدم بعد: دادهٔ تازه/URLهای خصوصی پنل و انتساب GA، بررسی نتیجهٔ گوگل در برابرsnapshot فعلی، پیشنهاد موردی برای تأیید مالک؛ بدون تغییر زنده و بدون ارسال اطلاعات حساب به Gitعمومی.

## ۲۰۲۶-۱۲-۱۴ | دفتر مستقل تحلیل SEO — بدون تغییر سایت

- به درخواست مالک، `tools/seo-analytics/` جدا از سایت ساخته شد: Apps Script collector با Gmail فقط‌خواندنی، آرشیو MIME/پیوست، dedup، lock، قرنطینه property و ثبت needs_analysis؛ هیچ مسیر نوشتن سایت ندارد.
- Gmail خوانده شد؛ دفتر ۸برگی Sheets و آرشیو تاریخ‌دار Drive ساخته و دو خروجی سرچ‌کنسول snapshot شدند. گزارش خصوصی و دادهٔ حساب در `tools/seo-analytics/private/` و Drive/Sheets هستند؛ مخزن عمومی است و داده/شناسهٔ پیام نباید به Git برود.
- مهم: collector فقط آمادهٔ نصب است؛ Apps Script/OAuth/trigger اجرا نشده و تحلیل خودکار آینده یا sync دادهٔ خصوصی به GitHub فعال نیست. گزارش‌ها با property نامطمئن نباید ترکیب شوند.
- سقف انتقال فایل مانع بارگذاری گزارش کامل، محاسبات و بستهٔ نصب شد؛ شواهد استخراجی در Drive و خلاصه در Sheets ذخیره شد. گزارش کامل در فایل‌های نشست تحویل می‌شود.
- مرحلهٔ بعد: نصب و OAuth توسط مالک در Google، تأیید مقصد خصوصی و انتساب property، دادهٔ تازه و بررسی فقط‌خواندنی؛ هیچ پیشنهاد اجرایی تا تأیید صریح مالک اعمال نمی‌شود. کار زندهٔ قبلی جلفا در این نشست دست‌نخورده ماند.

## ۲۰۲۶-۱۲-۱۳ | وضعیت نهایی این مرحله

بازنویسی شهرستان‌ها پایان یافت؛ ۱۳۵/۱۳۵ در سه تطبیق تأیید شد. استخراج ۶۷۴ مقاله تمام، تحلیل سایت در جریان است. [مرجع مشترک](../../docs/live-site/audit-2026-12-13/)؛ ۳۹ ردیف باز، ابتدا V01 و V02. گزارش علائم است، نه دستور تغییر. داده خام و عکس پیشخوان عمومی نشود.

## ۲۰۲۶-۱۲-۱۳ — تحویل نوبت‌های ۱۰ و ۱۱ و بستن صف

**پایان صف تحویل شهرستان‌ها: ۱۳۵/۱۳۵، باقی‌مانده صفر (۲۰۲۶-۱۲-۱۳).** با دستور مالک ترتیب حفظ و دو نوبت آخر ۹+۹ شد.

- نوبت ۱۰: [batch10-counties.zip](https://drive.google.com/file/d/1e9G_FhCgDHJ2wVkZshRJKwpInHdBGYvL/view) و ۹ تکی در import-ready؛ 12006 واژه بدنه، PHP ۹/۹، شنگل شش‌تایی و امضا درون دسته و مقابل 117 متن قبلی صفر. MD5 هر ده فایل مطابق نسخه محلی.
- نوبت ۱۱: [batch11-counties.zip](https://drive.google.com/file/d/16zBBhKMWqrpt3FXiR_i0lgWEVMzhTBsF/view) و ۹ تکی در import-ready؛ 12069 واژه بدنه، PHP ۹/۹، شنگل شش‌تایی و امضا درون دسته و مقابل 126 متن قبلی صفر. MD5 هر ده فایل مطابق نسخه محلی.

فقط بسته‌های درون‌ریزی تحویل شد؛ این دو نوبت روی سایت درون‌ریزی یا منتشر نشدند. شناسه‌ها و مبنای داده‌ها در `docs/live-site/county-import-delivery-process.md` §۶.۱۱ و §۶.۱۲.

## ۲۰۲۶-۱۲-۱۳ — تحویل w32

**نوبت ۹ تحویل شد (۲۰۲۶-۱۲-۱۳)** — [batch9-counties.zip](https://drive.google.com/file/d/1tCXx7RXm6HEaeGCxy4-bJ4hMZ3OJ_8te/view) و ۱۴ زیپ تکی در import-ready، تطبیق MD5 هر ۱۵ فایل. PHP: ۱۴/۱۴، شنگل شش‌تایی و امضا درون نوبت و نسبت به ۱۰۳ متن پیشین: صفر. بدون انتشار در سایت.

**بعدی: نوبت ۱۰ — ۱۵ شهرستان، ورزنه تا بیضا**؛ فهرست در `docs/live-site/county-import-sop-remaining-101.md` و شناسه‌های نوبت ۹ در `docs/live-site/county-import-delivery-process.md` §۶.۱۰. از ۱۳۵ شهرستان، ۱۱۷ تحویل و ۱۸ باقی مانده است.

## ۲۰۲۶-۱۲-۱۱ — یتیم واقعی صفر: اصلاح شمارش لینک قالبی

- **تست قرارداد لینک طبق دستور مالک:** ۴ هاب (`/city/` ۲۲۷۲ · `/travel-guide/` ۵۹۶ · `/province/` ۵۸۶ · `/attraction/` ۴۸۴)؛ پسوند `-city` فقط روی ۱ شهر (`isfahan-city`). هنجار = نامک بدون پسوند.
- **ریشه:** `seo_audit.py` سه لینک قالبی را نمی‌دید — `design-2026.php:818`، `single-city.php:46`، `section-identity.php:466`.
- **اعتبارسنجی زنده:** `/city/ramshir/` سالم (۲٬۲۸۰ واژه) · `/province/khuzestan/` کارت رامشیر لینک‌دار · `/province/kermanshah/` هر ۴ شهر کارت دارند.
- **نتیجه:** ۴۰ شهر بدون لینک بدنه → ۳۲ کارت استان + ۸ مرکز استان → **صفر یتیم واقعی**.
- **۲۸ شهر باقی‌مانده نبودند:** همه بازسازی‌شده، `post_date` ۲۰۲۶-۱۰-۰۲…۰۷.
- `test_seo_audit.py` تازه — ۲۰ بررسی ALL PASS. `db-truth.json` `orphan_total: 0`.
- PR #438 `ea30e8bf` · GitHub #430 CLOSED · LAK-41 Done.

---

## ۲۰۲۶-۱۲-۱۱ — صندوق ابزار v1.0 + تصحیح «۴۲ یتیم» ← ۲۸

- **صندوق ابزار:** `docs/TOOLBOX.md` (۱۲ بخش) + `tools/toolbox/build_toolbox.py` (منبع یکتا) + ۶ CSV در `docs/toolbox/` = ۲۰۶ ردیف (۱۰۸ ابزار + ۴۵ Drive + ۱۱ شیت + ۲۵ Supabase + ۱۵ Linear + ۲ Notion).
- **شیت** `1VgdnSoflpzhtMs8RRHkjN7kB6jvl6FD7KplmowjmJCo` با ۷ برگ؛ سند Drive `1tG2WP1T…`؛ هر دو در پوشهٔ `1U3UdLclK…` و ستاره‌دار.
- **تصحیح یتیم:** ۴۲ ← **۲۸**. تفکیک ۴۸۳ شهر: ۴۴۳ حل‌شده · ۱۲ لینک-هست-تارگت-خالی (۶۱ لینک) · ۲۸ بدون لینک. اثبات: `/city/tehran/` سالم است.
- **دو ادعای رد‌شده:** نامک‌های `-city` غلط بود (۴۷۳ از ۴۸۳ نامک بدون پسوند) · «۳۹ شهر در رجیستری نیست» غلط (فقط ۸ مرکز استان).
- **`db-truth.json` ردیابی شد** (در `.gitignore` بود و تصحیح گم می‌شد).
- **PR #435** `154c8156` (صندوق) · **PR #436** `63abf48e` (تصحیح یتیم). GitHub #430 و Linear LAK-41 بازنویسی شدند.

---

## ۲۰۲۶-۱۲-۱۱ — فاز ۲: Supabase + تحلیل لینک/تکرار + داشبورد

- ساخت schema `cm_*` (posts/meta/links/targets/dups/imports/config) با RLS و RPCهای security-definer.
- `import_csv.py`, `analyze_links.py`, `dup_check.py`, `arm_ingest.py` + گردش‌کار `content-metadata-ingest.yml` (push-trigger روی `trigger/ingest.json`).
- اجرای واقعی: ۶۸۱ مقاله، ۴٬۳۳۰ لینک، ۹۲۵ مقصد، ۱۱ شکست: ۵ داخلی + ۱۰۵ زیرساختی، ۰ تکرار.
- داشبورد Sheets `1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg`؛ توضیح در plan §۱۳.
- فایل Drive پس از واردکردن دوباره خصوصی شد.

# معماری و اسکلت‌گذاری خط تولید متادیتای محتوا — ۲۰۲۶-۱۲-۱۱

- **دستور مالک:** «استخراج مهم‌ترین اطلاعات ۶۰۰ مقاله، ویرایش گروهی، جایگزاری تمیز؛ لایه‌لایه و وظیفه‌تکی؛ اول تحقیق.»
- **تحقیق:** منابع گوگل (title link, snippet, meta tags)، وردپرس رسمی (REST pagination, Application Passwords, `register_post_meta`, `register_rest_route` + `permission_callback`)، Yoast REST meta، و مخازن GitHub `trimarkdigital/yoast-bulk-meta`، `WPPlugins/bulk-seo-meta-editor-for-ai-agents`، `CrawlCove/wordpress-seo-connector`، `ItinerisLtd/wp-cli-post-meta-import`، `aamirtechs/wp-seo-doctor`، Rank Math KB، techearl.
- **خروجی‌ها:** سند معماری، افزونهٔ فقط‌خواندنی، Google Sheets PoC (۲۵ ردیف، README، اعتبارسنجی، قالب شرطی، قفل ستون)، `program-state.json`، Linear LAK-31…LAK-39 با برچسب «متادیتا»، Notion A-31، به‌روزرسانی چهار فایل حافظه.
- **دام‌های ثبت‌شده برای نشست بعد:** خواندن >۱۵۰ ردیف Sheet برش می‌خورد → بازهٔ ۱۲۰تایی؛ `per_page` وردپرس ≤۱۰۰؛ `200 OK` اثبات ذخیرهٔ متا نیست → verify؛ `register_post_meta` بدون `show_in_rest`/`auth_callback` نوشتن را بی‌صدا دور می‌ریزد؛ منبع سئو `sa_*` است نه `rank_math_*`.
- **نوشتن زنده:** صفر. تا تأیید مالک، `apply` ممنوع.

# انتشار زندهٔ سمیرم (اصفهان) طبق فرمول سایت — ۲۰۲۶-۱۲-۱۰

- **دستور مالک:** «این شهرستان سمیرم اصفهتن رو طبق فرمول سایت منتشر کن» با الزام رعایت ۱۰ تلهٔ ممنوعه `SESSION-STATE.md`، ممنوعیت `gh run watch` و به‌روزرسانی هم‌زمان `.memory/` و `SESSION-STATE.md`.
- **کار انجام‌شده:** ساخت `replace_src/data/semirom.json` از مقالهٔ مالک در قالب تمپلیت منتخب (هفت بخش اجباری + `food`، ۲٬۲۶۳ واژه، دو منبع مستقل، پیوند یک‌بار به استان اصفهان و دو شهرستان هم‌مرز)، بریف `briefs/semirom.md`، بیلد با `county_page.py`، جاب `jobs/20261210-w27-semirom.json`.
- **گیت‌ها:** `check_template` ۱/۱ OK · `selected_template_filter` PASS (تکی و با پیکرهٔ زنده) · `voice_strip --check` = ۰. رفع‌ها: استناد درون‌متنی («در گزارش‌های…»)، «لازم است»، «باید»، پیوند تکراری `/city/shahreza/`، حذف خط ویکی‌پدیا.
- **انتشار:** PR #424 merge → Build gates `48608997021` success → `wp-agent` `48609854326` success → backup `7828` → probe `/city/semirom/` `200`. نتیجه: `results/20261210-w27-semirom.json`.
- **شمارنده:** ۳۴۶/۴۸۳ (`w27` ۱۱/۲۰). گام بعد: ۹ شهرستان باقی‌ماندهٔ `w27` و ارتقای `minudasht`.

# ادامهٔ نوشتن مقالات شهرستان — موج `w27` دستهٔ ۱ منتشر شد — ۲۰۲۶-۱۲-۰۹

- **دستور مالک:** «ادامه نوشتن مقالات شهرستان» + تأیید انتشار («چرا منتشر نکردی...؟»). خواندن اجباری انجام شد: `SESSION-STATE.md`، `.memory/wiki/hot.md`، `.memory/wiki/roadmap.md` (+ `AGENTS.md`).
- **۵ شهرستان دستهٔ ۱ `w27` منتشر شد:** `khalkhal` (`145`/`7784`, اردبیل)، `khormoj`/دشتی (`204`/`7786`, بوشهر)، `ramian` (`445`/`7788`, گلستان)، `sib-va-suran` (`313`/`7790`, سیستان و بلوچستان)، `kavar` (`337`/`7792`, فارس).
- **کارهای انجام‌شده:** ساخت/بازنویسی `replace_src/data/<slug>.json`؛ ارتقای `ramian` از پیش‌نویس قدیمی (حذف استناد درون‌متنی/کلید source در پاراگراف‌ها، افزودن `modern/food/food_list`، تکمیل متا، اصلاح مختصات/جمعیت شهری)؛ ساخت بریف‌های `docs/live-site/briefs/{khalkhal,khormoj,ramian,sib-va-suran,kavar}.md`؛ ساخت outbox با `county_page.py`؛ جاب `tools/wp-agent/jobs/20261209-w27-batch-1.json`.
- **گیت‌ها:** build 5/5 PASS؛ `check_template.py` 5/5 PASS؛ `voice_strip --check` = 0 باقی‌مانده برای هر ۵؛ `selected_template_filter.py` بدون FAIL (NOTE نرم)؛ هم‌پوشانی شینگل ۸واژه‌ای درون‌دسته ۰.
- **رفع‌های حین گیت:** حذف حرف عربی «ة» در منبع `cgie_khormoj` (khormoj)؛ حذف عبارت جای‌نگهدار «انجام شود» (kavar)؛ بازنویسی ۲ جمله برای حذف هم‌پوشانی شینگل (khormoj/kavar).
- **انتشار:** PR #416 merge → Build gates main `48408957856` سبز → `wp-agent` run `48409743103` **success** → cache-purge + probe **۵/۵ HTTP 200**. نتیجه `tools/wp-agent/results/20261209-w27-batch-1.json`.
- **شمارندهٔ زنده:** **۳۴۰/۴۸۳** (`w27` تا این لحظه ۵/۲۰).
- **گام بعد:** دستهٔ ۲ `w27` (`takab`, `divandarreh`*، `garmsar`, `germi`, `ahram`)؛ ارتقای `divandarreh`/`minudasht` پیش از انتشار.

# نسخهٔ `2.46.0` قالب فرزند (فاز ۵): یکپارچه‌سازی سه‌بعدی ۴ هاب مادر، منوی همبرگری شیشه‌ای مات و رفع باگ اپرا با `/iran-map/` — ۲۰۲۶-۱۲-۰۸

- **رفع دائمی مشکل «نقشه تعاملی» در اپرا (`inc/dashboard.php`, `inc/guide-hub.php`, `inc/seo.php`, `template-dashboard.php`, `front-page.php`, `template-tarin-ha.php`):** افزودن مسیرهای مجازی `/iran-map/` و `/interactive-map/` (`sa_iran_map=1`) با پاسخ `200`، کانونیکال به `/dashboard/`، تابع `sa_dashboard_nav_url()` و بازنویسی خودکار منوی دیتابیس (`wp_nav_menu_objects`) برای عبور از ریدایرکت ۳۰۱ کش‌شدهٔ قدیمی در اپرا.
- **منوی همبرگری شیشه‌ای مات و تکمیل هدر/فوتر (`header.php`, `footer.php`, `inc/design-2026.php`, `assets/css/child.css`, `assets/js/sa-2026.js`):** طراحی پنل موبایل Frosted-Glass با دکمهٔ متحرک سه‌خطی به ضربدر، جست‌وجوی سریع، کارت‌های ۷ بخش اصلی و لینک‌های اعتماد تأییدشده (`sa_seeded_page_link()` شامل `privacy` و `/city-contrib/`).
- **بازطراحی سه‌بعدی ۴ هاب اصلی و تک‌صفحهٔ راهنما (`archive-province.php`, `archive-city.php`, `archive-attraction.php`, `legacy/archive-{province,city}.php`, `inc/guide-hub.php`, `template-parts/2026/guide-hub.php`, `template-parts/content-single-post.php`, `inc/seo.php`):** اطلس ۳۱ استان با فیلتر ۵ پهنه و فهرست متنی قابل‌خزش؛ هاب یکپارچه و بدون‌تکرار شهرستان‌ها به تفکیک استان با عنوان سئوی `شهرستان‌های ایران`؛ جست‌وجوی `sa_q` و حذف تکرار `شهرستان شهرستان` در گنجینهٔ دیدنی‌ها؛ و هدر سه‌بعدی و عنوان «مهارت‌های طبیعت‌گردی، کمپینگ و سفر» در `/travel-guide/` و صفحات تکی راهنما.

# نسخهٔ `2.45.1` قالب فرزند: بازطراحی صفحهٔ نخست (`/`)، پالایش نقشهٔ تعاملی (`/dashboard/`)، رفع فیلتر زمانی «ترین‌ها» (`/tarin-ha/`) و درگاه واحد `SESSION-STATE.md` — ۲۰۲۶-۱۲-۰۸

- **صفحهٔ نخست (`front-page.php`, `inc/home-sections.php`, `inc/design-2026.php`, `inc/schema.php`, `data/attractions.php`, `assets/css/child.css`, `assets/css/sa-2026.css`):** افزودن قاب بصری هیرو (`fetchpriority="high"`) و گسترش ایندکس جست‌وجوی آنی به راهنماهای سفر؛ چیدمان ۶ نماد میراث جهانی/ژئوپارک از ۶ استان متمایز در صدر `data/attractions.php` با نگاشت `aliases` نامک‌های زندهٔ وردپرس؛ افزودن کاوشگر ۵پهنه‌ای ۳۱ استان (`sa_home_province_regions()`) و ویترین ۴ راهنمای سفر (`sa_home_featured_guides()`) با کاور WebP؛ اصلاح پیوند مقالات اخیر به `/city/` و افزودن نود `CollectionPage` (`hasPart`) در JSON-LD.
- **نقشهٔ تعاملی (`template-dashboard.php`, `assets/css/dashboard.css`, `assets/js/dashboard.js`, `inc/seo.php`):** حذف تکرار لوگو و دکمهٔ بازگشت در حالت قاب‌دار (`body.sa-dash--framed`)، افزودن پیوند متقابل به `/tarin-ha/` و آرشیوهای استان/شهر، حذف پسوندهای انگلیسی زائد در تب‌ها و رفع نشت CSS در توضیح متای سئو.
- **ترین‌های سرزمین آریان (`inc/tarin-ha.php`, `template-tarin-ha.php`, `assets/css/tarin-ha.css`, `tests/test-tarin-ha.php`, `inc/seo.php`):** افزودن `sa_tarin_ha_resolve_era()` تا هر ۱۳۶ چهره به‌طور قطعی در `pre` (`۲۶`) یا `post` (`۱۱۰`) قرار بگیرند (`pre + post === 136`)، ارتقای هدر ویترینی با ۴ شاخص کلیدی و پیوند مستقیم به `/dashboard/` و افزودن توضیح متای اختصاصی سئو.
- **حافظهٔ عملیاتی (`SESSION-STATE.md`, `AGENTS.md`, `.memory/`):** تثبیت `SESSION-STATE.md` به‌عنوان درگاه کانونی شروع نشست برای پرامپت ثابت مالک؛ تولید مقالهٔ جدید فعلاً در نقطهٔ **۳۳۵/۴۸۳** به دستور مالک متوقف است.

# فاز ۳ — پژوهش، نگارش، یکتاسازی و انتشار زندهٔ ۱۵ شهرستان باقی‌ماندهٔ موج `w26` (۲۰/۲۰ زنده → ۳۳۵/۴۸۳) — ۲۰۲۶-۱۲-۰۸

- **ممیزی و پژوهش مستند (`docs/live-site/briefs/*.md`):** ممیزی هر ۲۰ شهرستان موج `w26` نشان داد ۵ شهرستان (`tuyserkan`, `asadabad`, `kahnuj`, `astara`, `rigan`) از پیش زنده و `PASS` هستند، ۵ شهرستان پیش‌نویس خام داشتند و ۱۰ شهرستان فاقد داده بودند. برای هر ۱۵ شهرستان، بریف پژوهشی مستند با URLهای عمیق (صفر منبع ویکی‌پدیا و صفر URL ریشهٔ دامنه) و بررسی اسلاگ‌های مجاز همسایه در `data/counties.php` تدوین شد.
- **ساخت، یکتاسازی و عبور ۲۰/۲۰ از گیت‌ها (PR #409 → `3929f48`):** هر ۱۵ فایل `tools/wp-agent/replace_src/data/<slug>.json` و بسته‌های `outbox/20261117-replace-<slug>/` با `county_page.py` کامپایل شدند؛ با متنوع‌سازی جملات سرشماری `intro[1]` و سوخت‌گیری `stay`، خروجی `wave_overlap.py w26` از `9` جفت بالای ۴ به **`0` جفت بالای ۴** رسید (`selected_template_filter` ۲۰/۲۰ `PASS`، `voice_strip --check` = `0`).
- **انتشار زنده در سه دستهٔ ۵تایی (`wp-agent.yml` مسیر A):**
  - دستهٔ ۱ (`20261208-w26-batch-1.json`، run `48289690781` → `e12eaae`): `bagh-e-malek` `276`/`7747`, `aran-bidgol` `167`/`7749`, `ganaveh` `203`/`7751`, `abadeh` `333`/`7753`, `mahmudabad` `537`/`7755` — پروب ۵/۵ `200`.
  - دستهٔ ۲ (`20261208-w26-batch-2.json`، run `48290213646` → `0234c1b`): `konarak` `312`/`7757`, `bavi` `277`/`7759`, `bostanabad` `108`/`7761`, `damghan` `298`/`7763`, `omidiyeh` `272`/`7765` — پروب ۵/۵ `200`.
  - دستهٔ ۳ (`20261208-w26-batch-3.json`، run `48291344762` → `1f3e70c`): `eqlid` `334`/`7767`, `shahin-dezh` `136`/`7769`, `lamerd` `335`/`7771`, `sepidan` `336`/`7773`, `bijar` `397`/`7775` — پروب ۵/۵ `200`.
- **همگام‌سازی کاتالوگ و Linear:** `tools/catalog/build_catalog.py` با `W26_LIVE_SLUGS` به‌روز شد و `content-catalog/` شمار جدید **۳۳۵ زنده / ۱۴۸ مانده** را ثبت کرد؛ ایشو `LAK-27` به `Done` منتقل شد.

# تکمیل کامل عملیات اول (فاز ۱ + فاز ۲): قالب `2.44.0`، مهاجرت ۶۷ راهنمای کمپینگ، بستن ۲۰/۲۰ موج `w25` و ارتقای CTR سرچ کنسول — ۲۰۲۶-۱۲-۰۸

- **فاز ۱ — ارتقای استاندارد ۲۰۲۶ و مهاجرت راهنماها (`48222579920`، کامیت `5292031`):**
  - انتشار و نصب نسخهٔ `2.44.0` قالب فرزند `sarzaminaryan-child` (PRهای #403 و #404؛ حذف اسکیمای بازنشستهٔ `FAQPage` می ۲۰۲۶ از تمام صفحات با حفظ نمایش آکاردئونی پرسش‌ها).
  - مهاجرت کامل **۶۷/۶۷** مقالهٔ کمپینگ و بقا به پست‌تایپ مستقل `guide` (`migrated_count: 67`, `pending_count: 0`, پشتیبان `guides-20261120-201223.json`)؛ حذف `wp-sitemap-posts-post-1.xml` از `/wp-sitemap.xml` و رفع ایندکس دوگانهٔ سرچ کنسول.
- **فاز ۲ — تکمیل موج `w25` و جهش CTR صفحهٔ اول گوگل (`48223050804`, `48224828504`, `48225487159`):**
  - بازنویسی ضدتکرار و انتشار ۷ شهرستان دستهٔ ت موج `w25` (`firuzabad` `330`/`7709`, `esfarayen` `72`/`7711`, `sardasht` `134`/`7713`, `qayenat` `243`/`7715`, `malekan` `115`/`7717`, `azarshahr` `106`/`7719`, `astaneh-ye-ashrafiyeh` `460`/`7721`) با کاهش هم‌پوشانی شینگل ۸واژه‌ای موج `w25` از `88` به **`0`**، به‌همراه پاک‌سازی ۵ صفحهٔ دیگر موج `w25` (`buin-zahra` `355`/`7723`, `naqadeh` `139`/`7725`, `sarab` `112`/`7727`, `ramhormoz` `285`/`7729`, `masjed-soleyman` `292`/`7731`) و پروب ۱۲/۱۲ `200`.
  - بازنویسی و انتشار متای سئوی ۷ شهرستان پرنمایش صفحهٔ اول گوگل با CTR پایین (`baharestan` `220`/`7733`, `andimeshk` `274`/`7735`, `shahreza` `164`/`7737`, `karun` `289`/`7739`, `roshtkhar` `1309`/`7741`, `raz-jargalan` `77`/`7743`, `miandoab` `138`/`7745`) و پروب ۷/۷ `200`.
- **رفع باگ‌های زیرساختی `wp-agent` (PRهای #405، #406، #407):**
  - `[BUG-20261208-06]`: بازآزمایی ۳نوبتهٔ TCP در `probe_url()` و مکث ۸ثانیه‌ای استقرار کارگرهای LiteSpeed پس از `cache-purge` کامل در `theme-update` + ذخیرهٔ رسید خطای سطح بالای `refused`.
  - `[BUG-20261208-07]`: پاک‌سازی `active['intent']` بین گام‌های پیاپی `update` در `job_state.py` و شکار `TimeoutError`/`OSError` در `Client.call()` + قابلیت `acknowledge_reconciled_job`.
- **به‌روزرسانی کاتالوگ و شمارنده‌ها:** `content-catalog/` و `docs/live-site/wave-plan-w25-plus.md` بازتولید شدند؛ شمار شهرستان‌های زنده **۳۱۹ از ۴۸۳** و باقی‌مانده **۱۶۴** (`۶۰` پیش‌نویس موجود، `۱۰۴` بدون متن).

# استقرار کاتالوگ جامع ۴بخشی (`content-catalog/`)، اتصال شیت سرچ کنسول ۲۰۲۶-۱۲-۰۸ و سبک‌سازی ایمن مخزن — ۲۰۲۶-۱۲-۰۸

- پژوهش کامل استانداردهای ۲۰۲۶ گوگل (E-E-A-T مقاصد سفر، GEO، بازنشستگی ریچ‌ریزالت `FAQPage` از ۷ می ۲۰۲۶ و الزام هم‌خوانی ۱۰۰٪ متن با JSON-LD) انجام شد.
- شیت سرچ کنسول `1qoV_r3Z7IU-gtDc0YcrqTxrZG246Lc0eo0LSyNnKSvY` خوانده شد و در `content-catalog/data/gsc-2026-12-08.json` ذخیره گردید (شناسایی ۲۵ مقالهٔ کمپینگ با ایندکس دوگانهٔ `/<slug>/` و `/travel-guide/<slug>/` که طبق قانون ایمنی بدون دست‌زدن به سایت زنده برای تصمیم مالک گزارش شد، به علاوهٔ فهرست شهرستان‌های پرنمایش با CTR پایین در صفحهٔ اول گوگل).
- ابزار `tools/catalog/build_catalog.py` + `tools/catalog/test_catalog.py` نوشته شد و ۶ سند کاتالوگ مرجع در `content-catalog/` تولید گردید.
- حدود ۲۱ مگابایت فایل منسوخ و بی‌ارجاع (`reports/cleanup/`, `backups/cleanup-20261018-180852/`, `piano_laxpartem/`, `attachments/`, `samples/` و ۱۸ مورد یتیم در `outbox/` و `results/`) با حفظ کامل قفل `jobs↔results` حذف شد. تله‌های پلتفرم در `[LEARN-20261208-02]` و `SESSION-STATE.md` ثبت شدند.

# راه‌اندازی نقش هماهنگ‌کنندهٔ محتوا، راستی‌آزمایی کانکتورها و ساخت `SESSION-STATE.md` — ۲۰۲۶-۱۲-۰۸

- پروتکل شروع نشست کامل اجرا شد؛ `SESSION-STATE.md` در ریشهٔ مخزن ساخته شد؛ اتصال زندهٔ `Supabase` (`articles`, `sources`, `embeddings`, `vector`), `Linear` (`LAK`), `Notion` و `Google Docs/Drive` بررسی و تأیید شد. شمارندهٔ زنده بدون تغییر: **۳۱۲ از ۴۸۳** شهرستان.

# انتشار پاک‌سازی صدا (۸ صفحهٔ زندهٔ w25) — ۲۰۲۶-۱۲-۰۸

- دو PR: `#400` (قاعده + گارد + ابزار + پاک‌سازی w25) و `#401` (پاک‌سازی همهٔ ۳۷۴ پیش‌نویس: ۲۰۷ جمله خودکار، ۴۷ دستی، `left_for_hands=0`) — هر دو squash-merge شدند.
- انتشار: run `48004458163` → ۸ صفحه `update` + `cache-purge` + `probe 8/8 = 200`؛ پشتیبان‌ها `7682`–`7696`.
- ۱۳ پیش‌نویس نسل قبل (بدون بخش `modern`) در `replace_src/voice_manual_fixes.json` به‌عنوان `legacy_drafts_pending_rewrite` ثبت شده‌اند و هنگام بازنویسی پاک می‌شوند.

# ممنوعیت استناد درون‌متنی + پاک‌سازی موج ۲۵ — ۲۰۲۶-۱۲-۰۸

- **دستور مالک:** دیگر هیچ متنی با «به گفتهٔ …»، «به گزارش …»، «به معرفی …»، «همان منبع»، «به نقل از»، «به روایت» یا نام خبرگزاری نوشته نمی‌شود؛ منابع فقط در پایان صفحه.
- **زیرساخت:** §۹٫۱ در `county-selected-template.md` + قانون ۱۴ در `AGENTS.md`؛ گارد `check_voice()` در `check_template.py` (FAIL) با تست؛ ابزار `voice_strip.py` (تشخیص/اصلاح خودکار، حفظ تورفتگی فایل، نگه‌داشتن تاریخ‌ها).
- **نتیجهٔ پاک‌سازی:** ۴۵۱ مورد در بدنهٔ ۱۳۳ فایل؛ ۱۴۹ جمله خودکار + ۴۹ جمله w25 دستی + ۵۹ بازنویسی دستی از پیش انجام‌شده؛ w25 صفر مورد. باقی: ۴۹ جمله در پیش‌نویس‌های w26–w34 (گارد جدید مانع انتشارشان می‌شود).
- **انتشار:** `jobs/20261208-w25-voice-clean.json` (۸ صفحهٔ زنده) — منتظر اجرا.

# انتشار دستهٔ ب موج ۲۵ + رفع قفل دروازهٔ گیت — ۲۰۲۶-۱۲-۰۸

- **دستهٔ ب (۵ شهرستان):** `jobs/20261208-w25-batch-b-tidy.json`، اجرای `47996138343`، `ok: true` — بناب `109`/`7664`، کبودرآهنگ `1926`/`7666`، دماوند `216`/`7668`، سراب `112`/`7670`، بوئین‌زهرا `355`/`7672`؛ `cache-purge [109,1926,216,112,355]`؛ `probe` ۵/۵ `200` + `index, follow` + `h1=1` + `og:image 200`. شمار زنده: ۳۰۸.
- **دستهٔ پ (۴ شهرستان):** تلاش اول `47996323780` در گام «Verify build gates» شکست (`BUG-20261208-04`)؛ پس از رفع دروازه (PR #398) اجرای `47997374932` موفق شد: دشت آزادگان `283`/`7674`، رودبار جنوب `1858`/`7676`، رامهرمز `285`/`7678`، مسجدسلیمان `292`/`7680`؛ `cache-purge` ۴ شناسه؛ `probe` ۴/۴ `200` + `index, follow` + `h1=1` + `og:image`. **شمار زنده: ۳۱۲**.

# موج `w25` — ضدتکرار و آماده‌سازی دستهٔ ب و پ، نقشهٔ موج‌به‌موج — ۲۰۲۶-۱۲-۰۸

- **وضعیت صف:** ۳۰۳/۴۸۳ زنده، ۱۸۰ مانده؛ ۱۶ شهرستان موج `w25` باقی است و همه پیش‌نویس دارند.
- **گیت‌های ۱۶ شهرستان:** همه با `county_page.py` بازسازی شدند؛ فیلتر منتخب ابتدا ۴ FAIL داشت (فیروزآباد، اسفراین، ملکان، آستانه اشرفیه — تکرار مفهوم `modern` با `history`/`introduction`) که با بازنویسی/حذف همان پاراگراف رفع شد؛ گارد نثر بوئین‌زهرا یک ایراد داشت (۷ جمله با آغاز «معرفی سایت») که متنوع شد.
- **ضدتکرار:** سنجهٔ `wave_overlap w25` پس از بازسازی نشان داد بیشترین تداخل موج، پاراگراف‌های قالبی مشترک است (فیروزآباد↔اسفراین ۸۸، قائنات↔آذرشهر ۶۰، سردشت↔آستانه ۴۳). دستهٔ ب و پ با بازنویسی ۱۰ پاراگراف قالبی، هم‌پوشانی درون‌دسته را به **صفر** رساندند؛ دستهٔ ت (۷ شهرستان) در صف است.
- **کارها:** `jobs/20261208-w25-batch-b-tidy.json`، `jobs/20261208-w25-batch-c-tidy.json` (پرچم تأیید مالک false)؛ ابزار `replace_src/wave_dup_worklist.py`؛ سند `docs/live-site/wave-plan-w25-plus.md`.

# انتشار نسخهٔ مرتب‌شدهٔ دستهٔ الف `w25` + قاعدهٔ سه‌دقیقه‌ای انتظار CI — ۲۰۲۶-۱۲-۰۸

- **انتشار:** پس از PR #393 (ادغام `d3f506e`) و سبزشدن `Build gates` روی `main` (`47988059477`)، اجرای `wp-agent.yml` شمارهٔ `47988696385` کار `20261208-w25-batch-a-tidy.json` را در **۸۷ ثانیه** تمام کرد: ۴/۴ `update` (`aqqala`/`7656`, `naqadeh`/`7658`, `gachsaran`/`7660`, `kalaleh`/`7662`)، `cache-purge` ۴ شناسه، `probe` ۴/۴ `200` + `index, follow` + `h1=1` + `og:image=200`. نتیجه در `tools/wp-agent/results/20261208-w25-batch-a-tidy.json` (کمیت `b7c06a5`).
- **قاعدهٔ تازهٔ مالک:** انتظار برای CI حداکثر سه دقیقه؛ ابزار `tools/wp-agent/wait_run.py` + ممنوعیت `gh run watch`؛ باگ `[BUG-20261208-01]` و درس `[LEARN-20261208-01]` ثبت شد.
- **سرعت CI:** گام «Reciprocal county link counts» ۲m۴۲s بود؛ `render_contract_fixture.py` موازی شد (`--jobs 4`) + `test_render_fanout.py`؛ هدف: هیچ چک PR از سه دقیقه نگذرد (`BUG-20261208-03`).
- **ادغام PR #394** (`79a843b`, 2026-12-08): `Build gates` روی مرج success؛ چک lint از 3m21s به 2m39s، گام رندر قرارداد از 2m42s به ~1m49s؛ گام `protect` اکنون اعتبار YAML همهٔ گردش‌کارها را هم می‌سنجد.
- **صف:** ۲۹۹/۴۸۳ زنده، ۱۸۴ مانده؛ گام بعد رفع هم‌پوشانی ۱۶ شهرستان دیگر `w25` پیش از انتشار.

# پاس مرتب‌سازی چهار شهرستان دستهٔ الف موج ۲۵ (آق‌قلا/نقده/گچساران/کلاله) و انتشار نسخهٔ پاک‌سازی‌شده — ۲۰۲۶-۱۲-۰۸

- **یافته:** هر چهار صفحه در `02:21` UTC همان روز زنده شده بودند، اما متن منتشرشده سه ایراد داشت که گیت رباتیک نمی‌بیند: پاراگراف روش‌نگارش در `intro` سه صفحه، جمله‌های افشای شکاف پژوهشی، و دو خطای واقعی (مراوه‌تپه به‌عنوان بخش کلاله؛ مرکز گچساران به‌جای دوگنبدان). جزئیات: `docs/live-site/w25-batch-a-tidy-2026-12-08.md`.
- **تغییرها:** بازنویسی `intro`/`history`/`map`/`stay`/`economy`/`modern` و لیست‌ها در چهار `replace_src/data/<slug>.json`، بازسازی `outbox/20261117-replace-*` با `county_page.py`، پاک‌سازی عنوان منبع، و `sa_seo_description` تازه؛ `sa_facts_checked = 2026-12-08`.
- **گیت‌ها:** `selected_template_filter` ۴/۴ PASS (۱٬۴۷۵–۱٬۶۹۱ واژه)، `check_template` ۴/۴، `fa_lint` ۰، `prose_guard` ۴/۴ `score=0`، `wave_overlap w25` بدون جفت بالای ۴ میان این چهار.
- **سرعت CI:** گام «Reciprocal county link counts» ۲m۴۲s بود؛ `render_contract_fixture.py` موازی شد (`--jobs 4`) + `test_render_fanout.py`؛ هدف: هیچ چک PR از سه دقیقه نگذرد (`BUG-20261208-03`).
- **ادغام PR #394** (`79a843b`, 2026-12-08): `Build gates` روی مرج success؛ چک lint از 3m21s به 2m39s، گام رندر قرارداد از 2m42s به ~1m49s؛ گام `protect` اکنون اعتبار YAML همهٔ گردش‌کارها را هم می‌سنجد.
- **صف:** ۲۹۹ از ۴۸۳ زنده، ۱۸۴ مانده؛ موج بعدی `w25` بخش دوم.

# انتشار زندهٔ موج ۲۰عددی w22 (۲۳۶–۲۵۵ از ۴۸۳: خرم‌بید تا ابوموسی) — ۲۰۲۶-۱۲-۰۶

- **گیت و انتشار:** PR #375 (`add3097`) پس از سبزن‌شدن `Persian lint + county template + photo rules` (۴m۴۴s)، `Build county pages` و `check-protected-files` ادغام شد؛ `Build gates` روی `main` (`47646922365`) سبز شد و `wp-agent.yml` با کار `tools/wp-agent/jobs/20261206-w22-publish.json` در اجرای `47647364300` هر ۲۰ شهرستان را با مسیر A منتشر کرد (پشتیبان‌های `7360`–`7398`، `cache-purge` ۲۰ شناسه، `probe` ۲۰/۲۰ `200` + `index, follow`).
- **اصلاح گارد کهنه:** `tools/wp-agent/test_memory_protocol.py` شمار `delivered=215/remaining=268` را ثابت کرده بود (از PR موج `w21`) و با هر موج تازه می‌شکست؛ حالا به‌جای عدد ثابت، سازگاری درونی را می‌سنجد (`delivered+remaining=total` و `delivered` برابر شمار شهرستان‌های علامت‌خورده).
- **جمع تحویل زنده:** **۲۵۵ از ۴۸۳** (`w01`–`w22`)، مانده **۲۲۸**؛ موج بعدی `w23`.

# آماده‌سازی کامل موج ۲۰عددی w22 (شماره‌های ۲۳۶–۲۵۵ از ۴۸۳: خرم‌بید تا ابوموسی) + بازنویسی ضدتکرار سراسری — ۲۰۲۶-۱۲-۰۶

- **پژوهش، نگارش و کامپایل ۲۰ شهرستان `w22`:** بریف‌های مستند در `docs/live-site/briefs/`، داده‌های JSON در `tools/wp-agent/replace_src/data/` (تولیدشده با `w22_lib.py` + `w22_a/b/c.py`) و بسته‌های `tools/wp-agent/outbox/20261117-replace-<slug>/` برای `khorrambid` `344`, `bavanat` `345`, `mehdishahr` `300`, `farashband` `346`, `mirjaveh` `321`, `savadkuh` `543`, `taft` `1942`, `gologah` `544`, `bahmai` `434`, `saman` `231`, `firuzkuh` `217`, `boshruyeh` `248`, `savadkuh-shomali` `545`, `kelardasht` `546`, `landeh` `436`, `basht` `437`, `nir` `151`, `simorgh` `547`, `sarein` `142`, `abumusa` `641`. واژه‌ها ۱۴۳۱–۱۶۹۰؛ هر صفحه دست‌کم یک پیوند `/province/` و (برای `boshruyeh`) پیوند جاذبهٔ زنده.
- **بازنویسی ضدتکرار (دستاورد اصلی):** با سنجهٔ هم‌پوشانی ۸واژه‌ای پس از نرمال‌سازی ZWNJ/نشانه‌گذاری، بدترین جفت‌ها از `bahmai/landeh = 207`, `nir/sarein = 129`, `landeh/basht = 74`, `firuzkuh/kelardasht = 52` به حداکثر `6` رسید (سقف موج منتشرشدهٔ `w21` روی سایت = `4`؛ میانهٔ این موج = `1`). حدود ۷۰ بند مشترک — اقلیم، تاریخ صفوی/قاجار، موسیقی محلی، کوچ ایل، آبگرم و ایمنی، سفره و سوغات، اقامت، فرمول جمعیت و فهرست‌های غذا — با متن اختصاصی هر شهرستان جایگزین شد؛ همهٔ بندهای تکراری درون‌فایلی هم حذف شدند.
- **کنترل کیفیت:** `check_template.py` = ۲۰/۲۰ سازگار (۰ منبع ویکی‌پدیا) · `fa_lint.py` = ۶۰ فایل، ۰ ایراد · `prose_guard.py` = ۲۰/۲۰ `ok=True, score=0` · `selected_template_filter.py` = ۲۰/۲۰ PASS. پروندهٔ انتشار `tools/wp-agent/jobs/20261206-w22-publish.json` (`ping` + ۲۰ `update` + `cache-purge` + `probe`, `rollback_on_fail: true`, `retry_attempts: 5`) آماده و در شاخهٔ `arena/fd9d9d79-s-a-1` ثبت شد؛ هیچ نوشتن زنده‌ای در این نشست انجام نشد (شمار زنده = ۲۳۵/۴۸۳ پس از انتشار `w21`).

# آماده‌سازی کامل موج ۲۰عددی w21 (شماره‌های ۲۱۶–۲۳۵ از ۴۸۳: آبیک تا پارسیان) — ۲۰۲۶-۱۲-۰۶

- **پژوهش، نگارش و کامپایل ۲۰ شهرستان `w21`:** بریف‌های مستند در `docs/live-site/briefs/`، داده‌های JSON در `tools/wp-agent/replace_src/data/` (شامل بازنویسی کامل سه پروندهٔ قدیمی `ramsar`، `fahraj` و `abarkuh` به «تمپلیت منتخب شهرستان» با بخش `modern` ۱۴۰۴–۱۴۰۵) و خروجی‌های `tools/wp-agent/outbox/20261117-replace-<slug>/` برای هر ۲۰ شهرستان (`abyek` `356`, `fuman` `462`, `sarpol-e-zahab` `421`, `joybar` `538`, `selseleh` `520`, `ramsar` `539` با پیوند یکتا به ۳ جاذبهٔ زندهٔ جواهرآباد، جنگل دالخانی و تله‌کابین رامسر، `pol-e-dokhtar` `522`, `dalgan` `316`, `fahraj` `501`, `mehr` `341`, `freydunkenar` `540`, `jask` `642`, `khamir` `647`, `miandorud` `541`, `kharameh` `342`, `gerash` `343`, `abbasabad` `542`, `mehriz` `1939`, `abarkuh` `1940`, `parsian` `646`) تولید شدند.
- **کنترل کیفیت و پروندهٔ مسیر A:** هر ۲۰ صفحه از `check_template.py` (۲۰/۲۰ سازگار، ۰ منبع ویکی‌پدیا)، `selected_template_filter.py` روی خروجی زندهٔ سایت (`google_drive/live-articles-20261205-020324.json`، `fails=0`، `warns=0`، همپوشانی ۸واژه‌ای `<p>` = `0`) و `prose_guard.py` (`ok=True`) عبور کردند. پروندهٔ انتشار مستقیم `tools/wp-agent/jobs/20261206-w21-publish.json` با `rollback_on_fail: true`، بازآزمایی ۵ نوبته (`5→10→20→40`) و `expected_slug` دقیق آماده و در شاخهٔ `arena/fd9d9d79-s-a-1` ثبت شد (هنوز روی سایت زنده منتشر نشده؛ شمار زنده = ۲۱۵/۴۸۳).

# انتشار زندهٔ موج ۲۰عددی w20 + ریلیز county-wave-w20 و تکمیل ۲۱۵ شهرستان (۱۹۶–۲۱۵ از ۴۸۳) — ۲۰۲۶-۱۲-۰۴

- **پیش‌نیاز گیت و اجرا:** PR #368 (`7637dcd`) داده‌های v3، خروجی‌های `outbox/20261117-replace-*` و جاب `tools/wp-agent/jobs/20261204-w20-publish.json` را برای ۲۰ شهرستان موج بیستم روی `main` آورد و `Build gates` (`event == push`, run `47417869926`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47418937325` کار انتشار را در ۲ دقیقه و ۷ ثانیه بدون خطا به پایان رساند (`cad54d1`) و اجرای `county-wave-release.yml` شمارهٔ `47418941022` ریلیز گیت‌هاب `county-wave-w20` را با ۲۲ دارایی منتشر کرد.
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261204-w20-publish.json`):** هر ۲۰ شهرستان `w20` (`abhar` `83`, `delfan` `518`, `nik-shahr` `311`, `nowshahr` `532`, `aligudarz` `519`, `babolsar` `533`, `rudan` `643`, `borujen` `232`, `nur` `534`, `neka` `535`, `bahar` `1927`, `mamasani` `331`, `chalus` `536`, `neyriz` `332`, `khomeyn` `568`, `kamyaran` `403`, `meybod` `1937`, `azadshahr` `444`, `farsan` `234`, `rudbar` `461`) با پشتیبان‌های `7275`–`7313` منتشر، کش ۲۰ شناسه پاک، و `probe` زنده ۲۰/۲۰ وضعیت `200`، `index, follow`، یک `H1`، اسکیمای `FAQPage` و تصویر `og:image` سالم (`200`) تأیید شد. مجموع منتشرشده‌ها = ۲۱۵/۴۸۳، باقی‌مانده = ۲۶۸.

# بازچینی صف شهرستان‌ها به موج‌های بیست‌عددی (`w20`–`w34`) و اولویت سطل GSC `Discovered` — ۲۰۲۶-۱۲-۰۴

- **تحلیل سطل `Discovered – currently not indexed` (`Coverage-Drilldown-2026-11-24 (10).zip`):** از **۹۰** شهرستان این سطل (`92` در برآورد `2026-11-28`)، **۱۹** شهرستان در موج‌های `w01`–`w19` قبلاً با تمپلیت منتخب منتشر شده بودند و **۷۱** شهرستان در صف ۲۸۸تایی باقی‌مانده قرار داشتند.
- **ساختار جدید صف (`tools/wp-agent/data/county-waves.json` با `schema: sa-county-waves/1.2`, `wave_size: 20`):**
  - `w01`–`w19`: **۱۹۵** شهر تحویل‌شده (`w01`–`w18` هرکدام ۱۰ و `w19` شامل ۱۰ شهر اصلی + ۵ شهر پایانی فاز ۱ از `noindex-13`).
  - `w20`–`w23` (۴ موج × ۲۰ = ۸۰ شهر): کل **۷۱** شهر باقی‌ماندهٔ `GSC Discovered` به ترتیب جمعیت ۱۳۹۵ نزولی + **۹** شهر باقی‌ماندهٔ `second-100` (`rudsar`, `langarud`, `sonqor`, `harsin`, `javanrud`, `paveh`, `shaft`, `ravansar`, `siahkal`).
  - `w24` (۲۰ شهر): ۲۰ شهر پرجمعیت بعدی (`tonekabon` تا `shabestar`) — اتمام قطعی موارد فاز ۲ سطل `Discovered` در ۵ موج اول.
  - `w25`–`w34` (۱۸۸ شهر): ۹ موج ۲۰تایی + `w34` هشت‌تایی بر اساس جمعیت ۱۳۹۵ و تازه‌تأسیس‌ها.
- **به‌روزرسانی ابزارها و مستندات:** `tools/wp-agent/county_waves.py`، `tools/wp-agent/wave_report.py`، `.github/workflows/county-wave-release.yml` و `docs/live-site/county-rewrite-waves.md` به‌روز شدند.

# نسخهٔ ۲.۴۳.۱ قالب و استقلال `/city/bushehr/` (`ID=201`) طبق تصمیم `#30` — ۲۰۲۶-۱۲-۰۴

- **تغییرات قالب و داده (`PR #365` → `c53a4fd`):** ریدایرکت `'/city/bushehr/' => '/city/bushehr-county/'` از `wp-content/themes/sarzaminaryan-child/data/redirects.php` برداشته شد (`'/city/bushehr-city/'` باقی ماند)، تست‌های `test-seo-cleanup-v240.php` و `test-seo-coord-archive-fixes.php` به‌روز شدند، نسخه به `2.43.1` ارتقا یافت و در `tools/wp-agent/replace_src/data/bushehr-county.json` پیوند متقابل به `/city/bushehr/` افزوده شد.
- **انتشار و تأیید زنده (`47346347032` → `fddf6db`):** پس از سبز شدن `release-child-theme` (`47345513525`) و `Build gates` (`47345513553`)، جاب `tools/wp-agent/jobs/20261204-theme-2.43.1-bushehr.json` قالب را به `2.43.1` ارتقا داد، پست `211` (`bushehr-county`, پشتیبان `7269`) را به‌روز و کل کش را پاک کرد. `probe` زنده روی `/city/bushehr/` و `/city/bushehr-county/` هر دو `200`, `index, follow`, `canonical` خودشان، `h1=1` و `index-gate` نتیجهٔ `count: 0` (`by_reason: {}`) برگرداند.

# فاز ۱ پاک‌سازی کامل ۱۳ صفحه `noindex` سایت زنده (`noindex = 0`؛ ۱۹۵/۴۸۳) — ۲۰۲۶-۱۲-۰۴

- **پیش‌نیاز گیت و انتشار مسیر A:** PR #362 (`c21b349`, ادغام `2dade6b`) داده‌ها، خروجی‌های `outbox/20261117-replace-*` و جاب `tools/wp-agent/jobs/20261204-noindex-13-publish.json` را روی `main` آورد و `Build gates` (`47338201407`) سبز شد. اجرای `wp-agent.yml` شمارهٔ `47339037591` (کمیت نتیجه `b6a92cf`) هر ۱۳ `update` (`mirabad` `140`/`7243`, `chaharborj` `133`/`7245`, `aslanduz` `149`/`7247`, `angut` `152`/`7249`, `chaharbagh` `186`/`7251`, `eshqabad` `251`/`7253`, `saleh-abad` `1313`/`7255`, `mian-jolgeh` `1317`/`7257`, `golbahar` `1321`/`7259`, `haftkel` `293`/`7261`, `dargazin` `1298`/`7263`, `margoun` `485`/`7265`, `bushehr` `201`/`7267`) و `cache-purge` را با موفقیت انجام داد.
- **یافتهٔ `bushehr` (`ID=201`) و راستی‌آزمایی نهایی:** در مرحلهٔ `probe` جاب اصلی، هر ۱۲ شهرستان `200` و `index, follow` گرفتند اما `/city/bushehr/` به‌علت ریدایرکت ۳۰۱ تعریف‌شده در `wp-content/themes/sarzaminaryan-child/data/redirects.php` (نسخهٔ `v2.40.0`: `'/city/bushehr/' => '/city/bushehr-county/'`) کد `301` داد. برای اجرای `index-gate`، جاب فقط‌خواندنی `tools/wp-agent/jobs/20261204-noindex-13-verify.json` با PR #363 (`3cccbbf` → `2d66b66`, `Build gates` `47341079641`) ثبت و در `wp-agent.yml` شمارهٔ `47341623751` (کمیت `6918567`) اجرا شد: هر ۱۳ نشانی (`12` شهرستان + `/city/bushehr-county/`) وضعیت `200`, `index, follow`, `h1=1`, `og:image=200` گرفتند و `index-gate` زنده با نتیجهٔ `count: 0`, `by_reason: {}` تأیید کرد که هیچ شهرستانی در سایت زنده در حالت `noindex` باقی نمانده است. مجموع تحویل صف = ۱۹۵/۴۸۳، باقی‌مانده = ۲۸۸.

# انتشار زندهٔ موج‌های w17–w18 و بخش اول w19 و تکمیل ۱۸۳ شهرستان (۱۶۱–۱۸۳ از ۴۸۳) — ۲۰۲۶-۱۲-۰۴

- **پیش‌نیاز گیت و اجرا:** PR #360 (`a7e3e0e`, ادغام `fef0dba`) داده‌ها، خروجی‌های `outbox`، گراف پیوند و پروندهٔ مسیر A را روی `main` آورد و `Build gates` (`event == push`, run `47268116667`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47268765724` کار `tools/wp-agent/jobs/20261204-w17-w19-publish.json` را در ۲ دقیقه و ۱۳ ثانیه بدون خطا به پایان رساند (`21ad76f`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261204-w17-w19-publish.json`):** هر ۲۳ شهرستان `w17` (`khondab` `571`, `darmiyan` `246`, `varzaqan` `117`, `khalilabad` `1304`, `nehbandan` `244`, `mahvelat` `1316`, `fereydan` `170`, `joghatai` `1302`, `chaypareh` `132`, `bandar-e-gaz` `452`), `w18` (`chaldoran` `125`, `sarvabad` `400`, `darreh-shahr` `194`, `poldasht` `130`, `eshtehard` `187`, `firuzeh` `1315`, `kalat` `1319`, `salas-e-babajani` `483`, `deylam` `210`, `mehran` `190`) و ۳ شهرستان اول `w19` (`farahan` `574`, `torkamanchay` `1299`, `hurand` `120`) با پشتیبان‌های `7197`–`7241` منتشر، کش ۲۳ شناسه پاک، و `probe` زنده ۲۳/۲۳ وضعیت `200`، `index, follow`، یک `H1`، `map_iframe` با مختصات و تصویر `og:image` سالم (`200`) تأیید شد. مجموع منتشرشده‌ها = ۱۸۳/۴۸۳، باقی‌مانده = ۳۰۰.

# انتشار زندهٔ موج‌های w14–w16 و تکمیل ۱۶۰ شهرستان (w01–w16، موج‌های ۳ تا ۵ از ۱۰۰ اولویت‌دار دوم) — ۲۰۲۶-۱۲-۰۴

- **پیش‌نیاز گیت و اجرا:** PR #358 (`9b2cb8b`, ادغام `ccd45d8`) داده‌ها، خروجی‌های `outbox`، گراف پیوند `--wave w12..w16` و پروندهٔ مسیر A را روی `main` آورد و `Build gates` (`event == push`, run `47259735528`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47260331153` کار `tools/wp-agent/jobs/20261204-w14-w16-publish.json` را در ۲ دقیقه و ۲۸ ثانیه بدون خطا به پایان رساند (`ef1c5cd`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261204-w14-w16-publish.json`):** هر ۳۰ شهرستان `w14` (`aliabad` `1872`, `sowme-eh-sara` `1832`, `borkhar` `166`, `shazand` `567`, `taybad` `1263`, `kangan` `205`, `razan` `1928`, `karun` `289`, `samalqan` `76`, `fariman` `1314`), `w15` (`ardakan` `1938`, `sarakhs` `1311`, `maku` `126`, `gonabad` `70`, `pishva` `223`, `bastak` `645`, `torkaman` `1877`, `qaleh-ganj` `500`, `bardaskan` `1260`, `oshnavieh` `127`) و `w16` (`rezvanshahr` `464`, `binalud` `1322`, `hajjiabad` `1892`, `heris` `118`, `zaveh` `1310`, `roshtkhar` `1309`, `raz-jargalan` `77`, `hashtrud` `119`, `gilan-e-gharb` `484`, `bakharz` `1254`) با پشتیبان‌های `7137`–`7195` منتشر، کش ۳۰ شناسه پاک، و `probe` زنده ۳۰/۳۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات و تصویر `og:image` سالم (`200`) تأیید شد. مجموع منتشرشده‌های شانزده موج = ۱۶۰/۴۸۳، باقی‌مانده = ۳۲۳.

# انتشار زندهٔ موج w13 و تکمیل ۱۳۰ شهرستان (w01–w13، موج ۲ از ۱۰۰ اولویت‌دار دوم) — ۲۰۲۶-۱۲-۰۴

- **پیش‌نیاز گیت و اجرا:** PR #356 (`27374ca`, ادغام `be33d84`) داده‌ها، خروجی‌های `outbox`، گراف پیوند `--wave w13` و پروندهٔ مسیر A را روی `main` آورد و `Build gates` (`event == push`, run `47245969510`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47246685899` کار `tools/wp-agent/jobs/20261204-w13-publish.json` را در ۱ دقیقه و ۳۸ ثانیه بدون خطا به پایان رساند (`8a3633c`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261204-w13-publish.json`):** هر ۱۰ شهرستان `w13` (`narmashir` `505`, `ravar` `506`, `ardestan` `171`, `arzuiyeh` `507`, `rabor` `509`, `shahr-e-babak` `495`, `baft` `497`, `kangavar` `425`, `chenaran` `1318`, `nazarabad` `185`) با پشتیبان‌های `7117`–`7135` منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات و تصویر `og:image` سالم (`county-<slug>.webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` برای `w13` در کل ۱۳۰ صفحهٔ `w01`–`w13` = `0`. مجموع منتشرشده‌های سیزده موج = ۱۳۰/۴۸۳، باقی‌مانده = ۳۵۳.

# انتشار زندهٔ موج w12 و تکمیل ۱۲۰ شهرستان (w01–w12، آغاز ۱۰۰ اولویت‌دار دوم) — ۲۰۲۶-۱۲-۰۴

- **بازچینی ۱۰۰ شهرستان دوم و پیش‌نیاز گیت:** صف `w12`–`w21` در `tools/wp-agent/data/county-waves.json` و `docs/live-site/second-100-priority-waves.md` به ۱۰۰ شهرستان اولویت‌دار (`۸۵` `noindex`/کم‌واژه/`no_places`/دروازه + `۱۵` مرزی `۷۰۵–۷۴۹` واژه) بازچینی شد. PR #354 (`91d834d`, ادغام `1014353`) داده‌ها، خروجی‌های `outbox`، گراف پیوند `--wave w12` و پروندهٔ مسیر A را روی `main` آورد و `Build gates` (`event == push`, run `47237561255`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47238936846` کار `tools/wp-agent/jobs/20261203-w12-publish.json` را بدون خطا به پایان رساند (`60bcc2d`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w12-publish.json`):** هر ۱۰ شهرستان `w12` (`maneh` `74`, `anar` `508`, `buin-miandasht` `178`, `harand` `180`, `kohgiluyeh` `431`, `golpayegan` `168`, `anbarabad` `498`, `bardsir` `499`, `tiran-karvan` `169`, `manujan` `502`) با پشتیبان‌های `7097`–`7115` منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` برای `w12` در کل ۱۲۰ صفحهٔ `w01`–`w12` = `0`. مجموع منتشرشده‌های دوازده موج = ۱۲۰/۴۸۳، باقی‌مانده = ۳۶۳.

# انتشار زندهٔ موج w11 و تکمیل ۱۱۰ شهرستان (w01–w11) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #346 (`e3daebc`, ادغام `dfe492c`, ۱۰ شهرستان `w11` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، داده‌های بازنویسی‌شده، خروجی‌های `outbox`، گراف پیوند `--wave w11` و پروندهٔ مسیر A) روی `main` ادغام و `Build gates` (`event == push`, run `47175228619`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47176275938` کار `tools/wp-agent/jobs/20261203-w11-publish.json` را در ۱ دقیقه و ۳۰ ثانیه بدون خطا به پایان رساند (`3e2b781`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w11-publish.json`):** هر ۱۰ شهرستان `w11` (`quchan` `68`, `khash` `309`, `takestan` `353`, `andimeshk` `274`, `khorramshahr` `281`, `pardis` `222`, `behshahr` `530`, `kashmar` `69`, `lahijan` `455`, `kuhdasht` `517`) با پشتیبان‌های `7076`–`7094` (و snapshotهای `wp-agent-backups-47176275938`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` برای `w11` در کل ۱۱۰ صفحهٔ `w01`–`w11` = `0`. مجموع منتشرشده‌های یازده موج = ۱۱۰/۴۸۳، باقی‌مانده = ۳۷۳.

# انتشار زندهٔ موج w10 و تکمیل ۱۰۰ شهرستان (w01–w10) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #344 (`a9f0341`, ۱۰ شهرستان `w10` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، بازنویسی داده‌ها، خروجی‌های `outbox`، گراف پیوند `--wave w10` و پروندهٔ مسیر A) روی `main` ادغام و `Build gates` (`event == push`, run `47154751834`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47155454081` کار `tools/wp-agent/jobs/20261203-w10-publish.json` را بدون خطا به پایان رساند (`764aacb`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w10-publish.json`):** هر ۱۰ شهرستان `w10` (`salmas` `135`, `marivan` `404`, `shushtar` `288`, `saravan` `307`, `sarbaz` `308`, `mianeh` `116`, `behbahan` `279`, `nahavand` `1925`, `parsabad` `144`, `dorud` `516`) با پشتیبان‌های `7056`–`7074` (و snapshotهای `wp-agent-backups-47155454081`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` با مختصات و تصویر `og:image` سالم (`200`) تأیید شد (`dorud` فاقد تصویر شاخص سفارشی است و از `sa-og/city-516-859afff924.jpg` استفاده کرد). همپوشانی ۸واژه‌ای `<p>` برای `w10` در کل ۱۰۰ صفحهٔ `w01`–`w10` = `0`. مجموع منتشرشده‌های ده موج = ۱۰۰/۴۸۳، باقی‌مانده = ۳۸۳.

# انتشار زندهٔ موج w09 و تکمیل ۹۰ شهرستان (w01–w09) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #342 (`3d0b50a`, ۱۰ شهرستان `w09` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، بازنویسی داده‌ها و خروجی‌های `outbox` و پروندهٔ مسیر A) روی `main` ادغام و `Build gates` (`event == push`, run `47146882675`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47147927600` کار `tools/wp-agent/jobs/20261203-w09-publish.json` را در ۱ دقیقه و ۲۶ ثانیه بدون خطا به پایان رساند (`36add60`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w09-publish.json`):** هر ۱۰ شهرستان `w09` (`saqqez` `401`, `torbat-heydarieh` `66`, `shahrud` `297`, `larestan` `327`, `lordegan` `233`, `shush` `287`, `fasa` `328`, `darab` `329`, `talesh` `454`, `izeh` `275`) با پشتیبان‌های `7036`–`7054` (و snapshotهای `wp-agent-backups-47147927600`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، دو `map_iframe` با مختصات و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` برای `w09` در کل ۹۰ صفحهٔ `w01`–`w09` = `0`. مجموع منتشرشده‌های نه موج = ۹۰/۴۸۳، باقی‌مانده = ۳۹۳.

# انتشار زندهٔ موج w08 و تکمیل ۸۰ شهرستان (w01–w08) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #340 (`5f08b85`, ۱۰ شهرستان `w08` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، بازنویسی داده‌ها و خروجی‌های `outbox` و پروندهٔ مسیر A) روی `main` ادغام و `Build gates` (`event == push`, run `47133497222`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47134589589` کار `tools/wp-agent/jobs/20261203-w08-publish.json` را در ۱ دقیقه و ۳۱ ثانیه بدون خطا به پایان رساند (`3c8b78b`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w08-publish.json`):** هر ۱۰ شهرستان `w08` (`iranshahr` `306`, `dashtestan` `212`, `bukan` `129`, `falavarjan` `162`, `marand` `102`, `alborz-qazvin` `354`, `mahabad` `123`, `shahin-shahr-meymeh` `163`, `jahrom` `326`, `bam` `493`) با پشتیبان‌های `7016`–`7034` (و snapshotهای `wp-agent-backups-47134589589`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` برای `w08` در کل ۸۰ صفحهٔ `w01`–`w08` = `0`. مجموع منتشرشده‌های هشت موج = ۸۰/۴۸۳، باقی‌مانده = ۴۰۳.

# انتشار زندهٔ موج w07 و تکمیل ۷۰ شهرستان (w01–w07) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #338 (`baecb44`, ۱۰ شهرستان `w07` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، بازنویسی داده‌ها و خروجی‌های `outbox` و پروندهٔ مسیر A و صف اصلاح پیوندهای گراف سایت) روی `main` ادغام و `Build gates` (`event == push`, run `47116437357`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47117269819` کار `tools/wp-agent/jobs/20261203-w07-publish.json` را در ۱ دقیقه و ۵۱ ثانیه بدون خطا به پایان رساند (`9ff1d28`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w07-publish.json`):** هر ۱۰ شهرستان `w07` (`chabahar` `305`, `miandoab` `138`, `fardis` `183`, `qarchak` `227`, `torbatjam` `67`, `kazerun` `325`, `lenjan` `161`, `maragheh` `101`, `savojablogh` `184`, `minab` `639`) با پشتیبان‌های `6996`–`7014` (و snapshotهای `wp-agent-backups-47117269819`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` در ۷۰ صفحهٔ `w01`–`w07` = `0`. مجموع منتشرشده‌های هفت موج = ۷۰/۴۸۳، باقی‌مانده = ۴۱۳.

# انتشار زندهٔ موج w06 و تکمیل ۶۰ شهرستان (w01–w06) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #335 (`e937805`, ۱۰ شهرستان `w06` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، بازنویسی داده‌ها و خروجی‌های `outbox` و پروندهٔ مسیر A) روی `main` ادغام و `Build gates` (`event == push`, run `47095863583`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47096680674` کار `tools/wp-agent/jobs/20261203-w06-publish.json` را در ۱ دقیقه و ۴۴ ثانیه بدون خطا به پایان رساند (`65b648e`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w06-publish.json`):** هر ۱۰ شهرستان `w06` (`qaemshahr` `529`, `jiroft` `492`, `sabzevar` `65`, `boyer-ahmad` `430`, `abadan` `269`, `mahshahr` `278`, `robat-karim` `224`, `malayer` `1924`, `varamin` `218`, `saveh` `566`) با پشتیبان‌های `6976`–`6994` (و snapshotهای `wp-agent-backups-47096680674`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` در ۶۰ صفحهٔ `w01`–`w06` = `0`. مجموع منتشرشده‌های شش موج = ۶۰/۴۸۳، باقی‌مانده = ۴۲۳.

# انتشار زندهٔ موج w05 و تکمیل ۵۰ شهرستان (w01–w05) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #333 (`0702b41`, ۱۰ شهرستان `w05` به‌همراه ۱۰ بریف در `docs/live-site/briefs/`، بازنویسی داده‌ها و خروجی‌های `outbox` و پروندهٔ مسیر A) روی `main` ادغام و `Build gates` (`event == push`, run `47087821935`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47088583767` کار `tools/wp-agent/jobs/20261203-w05-publish.json` را در ۱ دقیقه و ۲۷ ثانیه بدون خطا به پایان رساند (`8919081`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w05-publish.json`):** هر ۱۰ شهرستان `w05` (`rey` `214`, `gonbad-e-kavus` `440`, `khoy` `122`, `borujerd` `515`, `sirjan` `490`, `marvdasht` `324`, `khomeyni-shahr` `159`, `najafabad` `160`, `qods` `226`, `rafsanjan` `491`) با پشتیبان‌های `6956`–`6974` (و snapshotهای `wp-agent-backups-47088583767`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` و تصویر `og:image` سالم (`200`, `image/webp`) تأیید شد. همپوشانی ۸واژه‌ای `<p>` در ۵۰ صفحهٔ `w01`–`w05` = `0`. مجموع منتشرشده‌های پنج موج = ۵۰/۴۸۳، باقی‌مانده = ۴۳۳.

# انتشار زندهٔ موج w04 و تکمیل ۴۰ شهرستان (w01 + w02 + w03 + w04) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #331 (`0dbba0f`, ۱۰ شهرستان `w04` به‌همراه ۱۰ بریف در `docs/live-site/briefs/` و پروندهٔ مسیر A) روی `main` ادغام (`1a28bed`) و `Build gates` (`event == push`, run `47080107169`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47080663857` کار `tools/wp-agent/jobs/20261203-w04-publish.json` را در ۱ دقیقه و ۴۳ ثانیه بدون خطا به پایان رساند (`ad2d92d`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w04-publish.json`):** هر ۱۰ شهرستان `w04` (`shahriar` `225`, `baharestan` `220`, `neyshabur` `64`, `dezful` `282`, `amol` `528`, `malard` `228`, `kashan` `154`, `pakdasht` `221`, `kerman` `489`, `qazvin` `352`) با پشتیبان‌های `6936`–`6954` (و snapshotهای `wp-agent-backups-47080663857`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` و تصویر `og:image` سالم تأیید شد. همپوشانی ۸واژه‌ای `<p>` در ۴۰ صفحهٔ `w01`–`w04` = `0`. مجموع منتشرشده‌های چهار موج = ۴۰/۴۸۳، باقی‌مانده = ۴۴۳.

# انتشار زندهٔ موج w03 و تکمیل ۳۰ شهرستان (w01 + w02 + w03) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** PR #329 (`5e847af`, ۱۰ شهرستان `w03` به‌همراه سند درس‌آموخته‌های مسیر A در `docs/live-site/path-a-runbook-lessons-2026-12-03.md`) روی `main` ادغام (`14b45d6`) و `Build gates` (`event == push`, run `47071919936`) سبز شد. سپس اجرای `wp-agent.yml` شمارهٔ `47072694706` کار `tools/wp-agent/jobs/20261203-w03-publish.json` را در ۱ دقیقه و ۲۸ ثانیه بدون خطا به پایان رساند (`0d473bc`).
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w03-publish.json`):** هر ۱۰ شهرستان `w03` (`khorramabad` `514`, `sari` `526`, `sanandaj` `395`, `gorgan` `439`, `bojnord` `71`, `sharekurd` `1899`, `bushehr-county` `211`, `birjand` `241`, `ilam` `189`, `semnan` `296`) با پشتیبان‌های `6916`–`6934` (و snapshotهای `wp-agent-backups-47072694706`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1`، دو `map_iframe` و تصویر `og:image` سالم (`200`) تأیید شد. همپوشانی ۸واژه‌ای در ۳۰ صفحهٔ `w01`+`w02`+`w03` = `0`. مجموع منتشرشده‌های سه موج = ۳۰/۴۸۳، باقی‌مانده = ۴۵۳.

# انتشار زندهٔ موج w01 و تکمیل تحویل ۲۰ شهرستان (w01 + w02) — ۲۰۲۶-۱۲-۰۳

- **پیش‌نیاز گیت و اجرا:** پس از PR #327 و سبز شدن `Build gates` روی `main` (`47026981440` برای کمیت `96e8399`)، اجرای `wp-agent.yml` شمارهٔ `47027702894` کار `tools/wp-agent/jobs/20261203-w01-publish.json` را در ۱ دقیقه و ۳۵ ثانیه بدون خطا و با صفر بازآزمایی به پایان رساند.
- **نتیجهٔ ثبت‌شده (`tools/wp-agent/results/20261203-w01-publish.json`):** هر ۱۰ شهرستان `w01` (`tehran`..`urmia`) با پشتیبان‌های `6896`–`6914` (و snapshotهای `wp-agent-backups-47027702894`) منتشر، کش ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1` و نقشهٔ باز (`2` iframe) تأیید شد. مجموع منتشرشده‌های دو موج = ۲۰/۲۰ سبز.

# انتشار زندهٔ موج w02 و رفع خطای sync_ready_article — ۲۰۲۶-۱۲-۰۳

- **تشخیص و رفع خطای اجرای `47024378804`:** تنظیم `sync_ready_article: true` در `20261203-w02-updates.json` باعث ارجاع به `sa_agent_resolve_ready_sync_args` در `agent-bridge.php` و جست‌وجو در `ready-articles` قالب به‌جای داده‌های `outbox` شد (۴۰۴ `sa_agent_no_ready_article`). در کارهای تازهٔ `20261203-w02-publish.json` و `20261203-w01-publish.json` فیلد `sync_ready_article` حذف و `excerpt` صریح درج شد (PR #326، `Build gates` `47025514073` سبز).
- **انتشار موفق موج `w02` (`47025938088`, `1m40s`):** هر ۱۰ شهرستان با پشتیبان‌های `6876`–`6894` (بدون نیاز به بازآزمایی و با ذخیرهٔ snapshotهای پیش از نوشتن در `wp-agent-backups-47025938088`) منتشر، کش هر ۱۰ شناسه پاک، و `probe` زنده ۱۰/۱۰ وضعیت `200`، `index, follow`، یک `H1` و نقشهٔ باز (`2` iframe) تأیید شد.

# سیاست دو-مسیره و آماده‌سازی موج w02 — ۲۰۲۶-۱۲-۰۳

- **اجرای حکم ادغام PR #324:** PR #324 (`w01`) روی `main` ادغام (`672baf3`) و ریلیز `county-wave-w01` منتشر شد.
- **سیاست دو-مسیره (۱۴۰۵/۰۹/۱۲):** `docs/live-site/publish-policy-2026-12-03.md`، `.github/workflows/wp-agent.yml` (`path-a-direct-publish`)، `tools/wp-agent/test_live_write_policy.py` (`TwoTrackPublishPolicyTest`)، `--expected-slug` و بازآزمایی ۵ نوبته (`5s → 10s → 20s → 40s`) در `wp_agent.py` و آزمون‌های `test_wp_agent_jobs.py` تکمیل و سبز شدند.
- **موج w02 (۱۰ شهرستان رشت تا زنجان):** ۶ پروندهٔ موجود (`rasht`, `hamedan`, `yazd`, `ardabil`, `eslamshahr`, `zanjan`) ارتقا یافتند و ۴ پروندهٔ تازه (`zahedan`, `bandar-e-abbas`, `arak`, `babol`) همراه با ۱۰ بریف در `docs/live-site/briefs/` و پژوهش ۱۴۰۴–۱۴۰۵ ساخته شدند؛ `sa_schema_sameas` نادرست زنده در زاهدان، اسلامشهر و بابل اصلاح شد.
- **اعتبارسنجی w02:** `county_page.py`, `check_template.py`, `selected_template_filter.py --meta --corpus google_drive/live-articles-20261202-220740.json` **۱۰/۱۰ PASS**؛ `fa_lint.py` روی ۱۰ HTML **۰ خطا**؛ همپوشانی ۸واژه‌ای بین ۱۰ صفحه = **۰**. بدون تولید ZIP مسیر B، کار `tools/wp-agent/jobs/20261203-w02-updates.json` آمادهٔ اجرا در مسیر A روی `main` شد.

# موج w01 — ۱۰ شهرستان نخست (تهران تا ارومیه) — ۲۰۲۶-۱۲-۰۳

- خروجی زندهٔ سایت (`google_drive/live-articles-20261202-220740.json`, ۴۸۴ شهرستان و ۹۳ جاذبه، خارج از git) برای بررسی ۸ اختلاف اسلاگ زنده/رجیستری، فهرست جاذبه‌های منتشرشده و سنجش تکرار ۸واژه‌ای واکاوی شد.
- **تطبیق اسلاگ دوگانه و گردش‌کار:** `county_waves.py`, `make_county_zip.py`, `wave_report.py` برای خواندن و بسته‌بندی هر دو نامک (`tehran`/`tehran-city`, `ahvaz`/`ahvaz-city`, `qom`/`qom-city` و همتایان) به‌روز شدند؛ `.github/workflows/county-wave-release.yml` با `--meta` اصلاح شد.
- **تولید و بازنویسی ۱۰ شهرستان `w01`:** داده‌های `tehran`, `mashhad`, `karaj`, `shiraz`, `tabriz`, `ahvaz`, `qom` بازنویسی و بخش `modern` با داده‌های ۱۴۰۴–۱۴۰۵، ۲–۳ منبع غیرریشه/غیر‌ویکی، پیوند استان و جاذبه‌های زنده تکمیل شد؛ `isfahan-city`, `kermanshah`, `urmia` از نو در `tools/wp-agent/replace_src/data/` ساخته و بریف‌های ۱۰گانه در `docs/live-site/briefs/` ثبت شدند.
- **صحت‌سنجی:** `check_template.py` ۱۰/۱۰ سبز؛ `make_county_zip.py` ۱۰/۱۰ PASS هم با `--corpus` و هم بدون `--corpus`؛ همپوشانی ۸واژه‌ای بین ۱۰ صفحهٔ `w01` = ۰؛ `wave_report.py --wave w01` → `10/10` (`10/483` انجام‌شده، `473` مانده). آزمون‌های پایتونِ `tools/wp-agent/test_*.py` و `test_memory_protocol.py` سبز. هیچ نوشتن زنده‌ای به سایت انجام نشد.

# درخواست ۶ مالک — پیوند درونی، صف موجی، تحویل ده‌تایی — ۲۰۲۶-۱۲-۰۳

- ممیزی پیوند داخلی (رندر قالب + CI) انجام شد؛ قانون §۷٫۵ به تمپلیت افزوده شد (پیوند استان + پیوند جاذبه‌های منتشرشده در متن).
- فیلتر: `URL_IN_TEXT` فقط بیرونی؛ `INTERNAL_LINK`، `check_internal_links`، `load_links_index`، `province_of` (fallback `counties.php`)؛ `run(links=)`؛ `page.relations` از رجیستری. خودآزمون: ۴ مورد تازه، ۲۴ ok.
- درون‌ریز PHP: پیوند استان اجباری، لینک بیرونی فقط غیرهم‌میزبان؛ تست سه مورد تازه، سبز با php-wasm.
- صف موجی: `county_waves.py` (۴۸۳/۴۹ موج/۰ تحویل)، `wave_report.py` (REPORT.md + manifest.json)، گردش‌کار `county-wave-release.yml` (Release `county-wave-wNN`)، سند `county-rewrite-waves.md`.
- پرامپت نشست بعد، CHANGELOG ۲.۳۹.۰ و حافظه به‌روز شد. دادهٔ جمعیت ۱۳۹۵ از مخزن jalilian/iran2016census (GPL-3.0) در `tools/wp-agent/data/county-population-1395.csv`.
- بازخورد مالک (۳ آذر): ۹۳ جاذبهٔ زنده (اصلاح ۳۹) → NOTE فهرست کهنه در فیلتر + مستندات؛ بررسی ۶ نام شهرستان (بدون تغییر فایل)؛ دستور مرج کامل PR #۳۲۳ → مرج شد.
- یادداشت sandbox: در ابتدای این نشست مخزن روی base (`89cb661`) بازکلون شده بود؛ با `fetch` + `reset --hard origin/arena/c4b278b7-s-a-1` بازیابی شد (بدون force-push).

# درون‌ریز ZIP شهرستان — ۲۰۲۶-۱۲-۰۲

- نمونهٔ درون‌ریز در قالب `inc/draft-zip-import.php` ساخته شد: فقط مدیر، nonce، ZIP شهرستان‌های موجود، بدون استخراج، پیش‌نویس جدا و ارجاع به مقصد؛ نسخهٔ قالب ۲.۳۸.۲. هیچ تغییر یا انتشار سایت زنده‌ای انجام نشده است.
- آزمون محلی PHP/WASM با شبیه‌ساز توابع وردپرس و ZIP بازساختهٔ ۱۰تایی A3 موفق بود؛ بستهٔ Release قبلی واکشی نشده است. تست واقعی وردپرس، افزونه‌ها و هاست و CI هنوز انجام نشده؛ مسیر را آمادهٔ نصب یا قابل استفاده در سایت اعلام نکنید. مسیر و محدودیت‌ها: `docs/live-site/draft-zip-import-guide.md`.
- گام بعد: آزمون یکپارچهٔ وردپرس و ایمنی ثبت پیش‌نویس و متا، کنترل محدودیت‌های ZIP و تداخل افزونه‌ها، CI سبز و سپس بررسی/ادغام مجاز؛ نصب قالب به عهدهٔ مالک. سایر انواع مقاله و شهرستان جدید پشتیبانی نمی‌شوند. کار ۳۹ شهرستان همچنان باز است.

# وضعیت پروندهٔ ۳۹ شهرستان — ۲۰۲۶-۱۲-۰۲

- تطبیق نقشهٔ راه انجام شد: ۲۸ بازنویسی در A4/A5/A6 (۱۰/۱۰/۸) و موج چهارم شامل پنج ثبت جای دیدنی و شش درخواست ایندکس؛ جدول ۳۹ شناسه و وضعیت باز در `docs/live-site/thin-39-four-wave-plan-2026-12-02.md`.
- سنقر صرفاً متن آزمایشی قرنطینه است، **آمادهٔ درون‌ریزی نیست**: ادعاها و منابع نیازمند بررسی، بازدید اول‌شخص اثبات‌نشده، نویسهٔ چینی، ارجاع همسایهٔ نادرست و بررسی‌نشدن وضعیت زنده/سئو. گارد قالب پس از علامت قرنطینه عمداً رد می‌شود. هیچ مورد از ۳۹ مورد تکمیل یا بسته‌بندی نشده و هیچ نوشتن زنده‌ای انجام نشده است.
- گام بعد: تحقیق واقعی و تطبیق فقط‌خواندنی صفحهٔ موجود، بازنویسی سنقر و منابع دقیق، سپس همهٔ گاردها و کنترل دستی؛ اجرای ۳۸ مورد دیگر طبق برنامه. ثبت جای دیدنی و درخواست ایندکس را جدا از بازنویسی دنبال کن.

## 2026-12-02 (night) — A3 delivered; Release immutability fixed

- تشخیص علت واقعی خرابی Release: مخزن immutable releases دارد؛ `gh release delete --cleanup-tag` + `create` همیشه شکست می‌خورد و بارگذاری روی Release منتشرشده ۴۲۲ می‌دهد.
- `drafts-bundle.yml`: ورودی اختیاری `release_tag`؛ الگوی draft → upload → publish؛ تلاش مجدد ۳ بار؛ ثبت خطا با `::error::`.
- تحویل نهایی: `drafts-a3-v3` / `sarzaminaryan-drafts-a3.zip` (۱۶۲٬۰۲۸ بایت، run 46963175371). بازسازی محلی تأیید کرد: ۱۰ item، «شهرستان …» ×۱۰، ۳۴۸ متا.
- `drafts-a2-sample-v2` با عنوان‌های درست دوباره ساخته شد.

- **۲۰۲۶-۱۲-۰۲ (۱۴۰۵/۰۹/۱۱): موج A3 به‌صورت پیش‌نویس.** ده شهرستان (اردکان، خمام، رودسر، اشکذر، لنگرود، فامنین، املش، پاوه، سیاهکل، دالاهو) با قالب هفت‌بخشی نوشته شد؛ ۱۲٬۲۲۹ واژه، ۱۰/۱۰ سبز در `check_template.py`. بستهٔ `drafts-a3` (run `46960107900`) روی Release گیت‌هاب. رفع باگ: عنوان WXR از نامک به «شهرستان <name>» تغییر کرد. هیچ تماسی با سایت زنده انجام نشد.
- **۲۰۲۶-۱۲-۰۲ (۱۴۰۵/۰۹/۱۲):** اولین بستهٔ پیش‌نویس با مسیر تازه: Release `drafts-a2-sample` (run `46949634317`) — WXR ۱٫۲ با دو `draft` + HTML/متا/JSON. قفل `wp-agent.yml` و تست‌های `test_draft_bundle.py`/`test_live_write_policy.py` در PR #316 merge شد (`8a93317`). نکتهٔ عملیاتی: از ~۱۸:۵۹ UTC pushها workflow run نمی‌سازند؛ `gh workflow run build-gates.yml --ref <branch>` راه درست ساختن گیت است.
- **۲۰۲۶-۱۲-۰۲ (۱۴۰۵/۰۹/۱۲): تغییر سیاست — توقف کامل نوشتن زنده.** به دستور مالک، از این پس فقط پیش‌نویس تحویل می‌شود: `build_draft_bundle.py` (WXR ۱٫۲ با وضعیت `draft` + HTML/متا در ZIP) و گردش‌کار `drafts-bundle.yml` برای انتشار ZIP به‌صورت Release گیت‌هاب. `wp-agent.yml` با ورودی اجباری `live_write_ack` قفل شد (پیش‌فرض: توقف)، به‌همراه تست `test_live_write_policy.py` در Build gates. دلیل: حادثهٔ «Too many connections» (۱۰۴۰) روی هاست اشتراکی در ۱۹:۲۶ UTC، حدود ۵۵ دقیقه پس از آخرین تماس موفق ما (۱۸:۳۱ UTC)؛ سایت خودبه‌خود برگشت. تحلیل: `docs/live-site/no-live-writes-policy-2026-12-02.md`.
- **۲۰۲۶-۱۲-۰۲ (۱۴۰۵/۰۹/۱۲):** انتشار زندهٔ موج A2 — فهرج (۵۰۱) و بهمئی (۴۳۴) با نسخهٔ v3 (۱٬۲۱۵ و ۱٬۲۰۸ واژه؛ `2/2` سبز). پیش‌پرواز `46935399932`، کار `20261202-wave-a2-updates.json` (run `46941094249`)، پشتیبان‌های ۶۸۱۹ و ۶۸۲۱، هر دو `200` و `index, follow`. اصلاح مختصات بهمئی از متای زنده (۳۰٫۸۹۴۹/۵۰٫۱۱۶۱) و `sa_province_id` ۴۱۰. مانع: ممنوعیت واژهٔ «باید» در قالب؛ گیت `cancelled` با `gh run rerun` جبران شد. باقی‌ماندهٔ ۶۳: **۴۹**.
- **۲۰۲۶-۱۲-۰۲ (۱۴۰۵/۰۹/۱۱):** انتشار زندهٔ موج A1 — ۱۲ شهرستان کم‌متن (زرند ۴۹۴، کهنوج ۱۸۵۰، صحنه ۴۲۳، ریگان ۵۰۳، رودبار جنوب ۱۸۵۸، جازموریان ۱۸۶۰، دهاقان ۱۷۴، فاریاب ۵۱۰، چادگان ۱۷۶، کوهپایه ۱۷۹، گنبکی ۵۱۳، کوهبنان ۵۱۱) با نسخهٔ v3 (۱۲۰۱–۱۴۶۸ واژه، ۱۲/۱۲ سبز در `check_template.py`). کار `20261202-wave-a1-updates.json` (run `46934222832`)، پیش‌پرواز `46933503408`، پشتیبان‌های ۶۷۹۵–۶۸۱۷. همهٔ ۱۲ نشانی `200` و `index, follow`. باقی‌ماندهٔ ۶۳ شهرستان: **۵۱**. رفع مانع: بازنویسی خواندن runها در `check_build_gate.py` (فیلتر سرور خالی برمی‌گشت) + متای مختصات/`sa_province_id`.
# نشست ۲۰۲۶-۱۲-۰۲ (عصر) — قالب ۲.۳۸.۱: ریسپانسیوِ «چهار دیدنی دیگر»، شش گنجینه، کادر سفیدِ «ترین‌ها» (فقط مخزنی)

- درخواست مالک: «مقالات نازکِ بازنویسی‌نشده را لیست کن» → فهرست ۹۷ شهرستان (از ۱۱۷؛ ۲۰ done) از `tools/wp-agent/thin_rewrite_queue.json` در `docs/live-site/thin-rewrite-todo-2026-12-02.md` (گروه‌بندی استانی + جدول rank/slug/gap). بررسی: هیچ پیش‌نویس/bستهٔ شهرستانی برای این ۹۷ مورد در مخزن نیست؛ شمارندهٔ ۲۰/۱۱۷ معتبر.
- مالک پوشهٔ Drive با خروجی زندهٔ ۲۲:۰۷ UTC را داد؛ تطبیق: ۴۸ مورد از ۹۷ از ۲۸ نوامبر تا امشب بازنویسی شده (۳۴ در ۱۲-۰۱، ۱۴ موج A1/A2 امروز)، ۴۹ دست‌نخورده که فقط **۱۵** زیر گیت ۷۰۰ است؛ ۳۴ مرزی ۷۰۰–۷۵۰ + ۸ مرزی خارج از صف؛ ۹ مورد no_places. تفاوت روش شمارش افزونهٔ ممیزی (توکن فاصله) با گیت قالب (`\p{L}+`) عامل «۵۰ در برابر ۱۵» است؛ الگوریتم گیت روی محتوای JSON خروجی بازشاخت و با `index-gate` ±۴ هم‌خوان شد. `thin_rewrite_queue.json` عمداً همگام نشد (نشست‌های موازی فعال). سند بازنویسی‌شده: `docs/live-site/thin-rewrite-todo-2026-12-02.md`.
- درخواست مالک: سنجش تمپلیت اصلی در برابر قدیمی روی همهٔ شهرستان‌ها → `tools/wp-agent/template_census.py` + `docs/live-site/template-census-2026-12-02.md` (v3 ۴۴ · v2 ۸۱ · قدیمی ۳۵۹). پیگیری مالک: تعریف «تمپلیت منتخب» (شش اجباری + modern/food/notables شرطی) → پیش‌نویس ۱ (`county-master-template-selected.md`)، فیلتر ۱ عبور/۱۲۲ ایراد کوچک/۳۶۱ ساخت.
- **دستور نهایی مالک (همان شب):** روش نوشتن (پژوهش محلی/استانی + نظر مردم در گوگل‌مپ/شبکه‌های اجتماعی + تحولات و کمبودهای اخیر + هشدارها + هتل/اقامتگاه/بیمارستان/اورژانس + چالش‌ها) در بخش `modern` با واژهٔ آزاد؛ راوی اول‌شخص مؤدبانه؛ برداشت‌های خودم؛ فیلتر رباتیک با محل خطا؛ **حذف کامل تمپلیت‌های قبلی — فقط یک تمپلیت: «تمپلیت منتخب شهرستان»** (`docs/live-site/county-selected-template.md`)؛ بازنویسی روی همان اسلاگ؛ بدون عدد ریز؛ منابع ۲–۳ خط «اسم صفحه نه سایت»؛ هدف: تکمیل ساختار همهٔ شهرستان‌ها؛ پرامپت نشست بعد با تأکید بر روش نوشتن و فیلتر؛ مسیر ZIP در پیشخوان (انتشار/پیش‌نویس، تکی/گروهی)؛ یک ZIP برای هر شهرستان. تحویل: فیلتر مستقل + `make_county_zip.py` + قالب ۲.۳۹.۰ (`inc/county-import.php`) + پرامپت بازنویسی‌شده + حافظه پاک‌سازی‌شده. فیلتر روی ۴۸۴: PASS ۰ · ردِ نشانگر‌دار ۱۲۵ · بدون نشانگر ۳۵۹. **CI:** چهار دور اصلاح تا سبز شدن Build gates — نگهبان آرایه (`$m`)، برخورد نام `sa_county_import_apply` با `inc/geo-import.php` در fixture رندر واقعی وردپرس (→ پیشوند `sa_county_zip_*`)، closureهای تست بدون `use ($titles/$filler)`؛ wrapper `run_shown` در `build-gates.yml` خروجی شکست را annotation می‌کند؛ `tools/dev/php-wasm-runner.mjs` تست‌های PHP را محلی اجرا می‌کند. **ادغام main (۲.۳۸.۲):** مخزن shallow بود → `git fetch --unshallow`؛ نسخه ۲.۳۹.۰ حفظ؛ درون‌ریز آزمایشی ZIP پیش‌نویس از includes بیرون گرفته شد (تنها مسیر = «ورود مقالات شهرستان (ZIP)»). PR #۳۲۳ برای مالک.
- اسکرین‌شات مالک: فایرفاکس اندروید با «سایت دسکتاپ» (≈ ۹۸۰px) روی صفحهٔ یک جاذبه در مشهد؛ «چهار دیدنی دیگر برای دیدن» چهار ستونِ تنگ با متنِ یک‌کلمه‌در‌خط.
- تحویل: `child.css` (`.sa-rand__list` ۲×۲ پایه / ۴ ستون از 72rem؛ `.sa-pop-grid` ۳×۲ از 64rem؛ `.sa-dashcard__tarin` سفید/قرمز/سایهٔ عمیق با `:active`)، `front-page.php` (کلاس‌های لینک، `popular_treasures( 6 )`، زیرتیتر)، `inc/home-sections.php` (پیش‌فرض ۶)، تست‌ها (`test-random-attractions` ۶b، `test-home-rails`، `test-tarin-ha` ۱۸j–۱۸l)، نسخه ۲.۳۸.۱ در سه فایل + pin + CHANGELOG.
- اعتبارسنجی محلی: PHP نبود؛ regexهای تست با پایتون روی فایل‌های واقعی شبیه‌سازی شد (همه سبز)، ۱۲ کلاس Tailwindِ نشانه‌گذاری جدید در `sa-2026.css` کامپایل‌شده موجودند (بدون rebuild)، tree-sitter-php همهٔ فایل‌های PHP را بدون خطا parse کرد، آکولادهای child.css متوازن.
- PR **#307** (شامل commit حافظهٔ قبلی `c9c585a`) بعد از Build gates سبز merge شد (`99ee959`)؛ workflow «Release child theme» سبز → `sarzaminaryan-child-v2.38.1` (ZIP ۲۷.۸MB + sha256). لینک دانلود به مالک داده شد.
- sandbox در ابتدای نشست دوباره clone شده بود (HEAD روی `89cb661`)؛ با `git reset origin/arena/c4b278b7-s-a-1` (بدون force) هم‌تراز شد.

# نشست ۲۰۲۶-۱۲-۰۲ — صفحهٔ اول ۲.۳۸.۰ + افزونهٔ یک‌بارمصرف پانویس‌ها/جدول‌ها (فقط مخزنی، بدون تماس زنده)

- درخواست مالک با سه اسکرین‌شات موبایل: حذف کادر «شناسنامهٔ چهره‌ها» و تبدیلش به یک لینک قرمز زیر «ورود به داشبورد تعاملی» (جای «کاوش در فهرست استان‌ها»)؛ حذف متن اضافهٔ زیر «مقالات اخیر دانشنامه»؛ پاک‌سازی «اعداد ریزی» (نشانگرهای پانویس) و همهٔ جدول‌های مقالات از کل سایت با یک افزونهٔ یک‌بارمصرف.
- تحویل قالب ۲.۳۸.۰: `front-page.php` (حذف `#tarin-section`، لینک `sa-dashcard__tarin` قرمز با fallback، حذف دو یادداشت چیدمان)، `inc/tarin-ha.php` + `tarin-ha.css` (حذف CSS مردهٔ کارت و enqueue صفحهٔ اول)، نسخه در سه فایل، CHANGELOG، تست‌های `test-tarin-ha.php`/`test-home-rails.php` هم‌راستا.
- تحویل افزونه `sa-refs-tables-fix` ۱.۰.۰: موتور مستقل از وردپرس (حذف `<sup>` فقط‌رقمی شامل نمونهٔ escape‌شده، لینک بیرونیِ آزاد → متن با محافظت از figcaption/license/source-boxes، جدول → فهرست گلوله‌ای یا حذف + تیتر خالی)، لایهٔ اجرا با پیش‌نمایش/پشتیبان/گزارش/بازگردانی، `readme.txt`، `uninstall.php`، ۱۴ فیکسچر + `test-engine.php`، گام CI، workflow انتشار، سازندهٔ ZIP. موتور پیش از پورت PHP با آینهٔ موقت روی ۳۹۲ HTML واقعی سنجیده شد (۶٬۷۸۰/۲۲۲/۲۴۶؛ صفر باقی‌مانده؛ صفر نشتی نگهبان).
- اعتبارسنجی محلی: PHP در دسترس نبود؛ همهٔ فایل‌های PHP تغییرکرده با tree-sitter-php بدون خطا parse شدند؛ تست واقعی در CI.
- هیچ نوشتن زنده‌ای انجام نشد؛ افزونه روی سایت نصب نیست. گام بعد: نصب قالب و افزونه توسط مالک، اجرای پیش‌نمایش → اعمال → راستی‌آزمایی موبایل → حذف افزونه. ثبت تصمیم: `DEC-20261202-01/02`. push شد؛ Build gates سبز؛ Release `refs-tables-fix-v1.0.0` (ZIP+sha256) خودکار منتشر شد؛ PR **#305** باز شد؛ به دستور مالک merge شد (`1e1124a`). workflow «Release child theme» روی pin سخت‌کدِ نسخه در `tests/test-seo-coord-archive-fixes.php:617-618` (`2.37.1`) شکست خورد → pin به `2.38.0` به‌روز شد (PR بعدی) و ریلیز `sarzaminaryan-child-v2.38.0` ساخته شد. **درس:** با هر bump نسخه، همین pin هم باید عوض شود. PR **#306** (pin) merge شد (`0182394`)؛ ریلیز قالب `sarzaminaryan-child-v2.38.0` (ZIP ۲۷.۸MB + sha256) و ریلیز افزونه `refs-tables-fix-v1.0.0` هر دو منتشر و لینک مستقیم به مالک داده شد.

# نشست ۲۰۲۶-۱۲-۰۱ — بانک سؤال «حدس شهر ایران» (کار محتوایی، بدون تماس زنده)

- درخواست مالک: بانک سؤال قابل‌راستی‌آزمایی با منبع برای صفحهٔ معمای شهر؛ منبع‌یابی وب تأیید شد.
- تحویل: `tools/question-bank/iran_city_quiz_bank.json` (۵۲ کارت: ۳۷ آمادهٔ انتشار، ۴ دارای اختلاف منبع، ۱۱ فقط قالب)، گارد `validate_bank.py` (اجباری‌کردن تعریف محدوده، سال، منبع خوانده‌شده با یادداشت، ارقام فارسی و فیلتر `fa_lint`)، تست `test_question_bank.py` (۲۸ تست)، سند راهنما `docs/content/iran-city-guess-question-bank.md` با جدول‌های خودکار (`--emit-doc`/`--check-doc`) و فهرست ۶۲ قالب `docs/content/iran-city-quiz-templates.md`.
- دروازهٔ CI: گام تازه در `build-gates.yml` (job guards) + تست پوشش در `tools/wp-agent/test_ci_coverage.py`.
- یافته‌های داده: مرتفع‌ترین شهر فریدونشهر (۲۴۹۰ و ۲۵۳۰ متر، اختلاف منابع)؛ پربارش‌ترین ایستگاه بندرانزلی ۱۶۶۲ میلی‌متر (میانگین ۱۹۹۱–۲۰۱۵) در برابر روایت رایج «رشت»؛ رکورد گرما اهواز ۵۳ تا ۵۳٫۷ درجه ۲۰۱۷ با رقیب آبادان ۵۳ درجه ۲۰۲۲؛ جمعیت ۱۳۹۵ تهران/مشهد/اصفهان/کرج/تبریز و رتبهٔ هشتم اهواز؛ ثبت یزد ۲۰۱۷، هگمتانه ۲۰۲۴، باغ فین و شوشتر؛ رشت شهر خلاق خوراک‌شناسی ۲۰۱۵.
- اصلاح‌های کیفیت: کارت C-006 (سرنخ نادرست «بیش از یک میلیون») بازنویسی و منبع‌دار شد؛ K-013 و M-002 که منبع نادرست داشتند به «فقط قالب» برگشتند و در سند ثبت شد.
- هیچ نوشتن زنده، انتشار وردپرس، تغییر دادهٔ شهرستان یا شمارندهٔ خوشه انجام نشد؛ شمارنده‌های `done` دست‌نخورده‌اند. وضعیت production و safe-lock تغییر نکرد.
- گام بعد: پرکردن ۱۱ کارت قالب (عکس/صدای مجوزدار، مجموعهٔ مختصات یکسان، جدول سال مترو)، رفع ۴ اختلاف منبع، افزودن کارت‌های سرانه با دادهٔ سالانه، و اتصال کارت‌ها به خوشهٔ استان مربوط.

---

# به‌روزرسانی لاگ — ۲۰۲۶-۱۱-۳۰ — تهران v6

- job فقط‌خواندنی `20261201-tehran-v6-county-diff-preflight.json` در run `46447486496` موفق و نتیجه در `tools/wp-agent/results/20261201-tehran-v6-county-diff-preflight.json` ثبت شد: اسلامشهر `219` و پاکدشت `221` publish، probe هر دو 200؛ live متن‌ها با v6 تفاوت داشتند (0.2691 و 0.1543 similarity). thumbnail فعلی 4462 و 4468؛ مجوز/manifest در این اجرا تأیید نشد.
- job دو جایگزینی `tools/wp-agent/jobs/20261201-tehran-v6-county-updates.json` اضافه شد. PR #252 merge شد، SHA `948acb7799b9a610e55464cca562802902b65e08`; Build gates `46449071265` موفق. Probe PR skipped.
- **Dispatch نوشتنی intentionally انجام نشد**: `.agent/RULES.md` صریحاً hosted runner بدون state/journal پایدار را fail-closed می‌کند؛ DEC-20261130-02 این مانع را لغو نکرد. GitHub API برای خواندن repository variable دسترسی نداد (403). هیچ write یا rollback اجرا نشد. تصمیم نهایی فعلاً safe-lock است.
- محلی: قالب شهرستان 8/8، fa_lint بسته v6: 56 فایل/0 مورد؛ test_wp_agent_jobs و test_job_state_recovery سبز؛ diff-check سبز. شمارنده `done` تغییر ندارد.

---

# نشست ۲۰۲۶-۱۱-۳۰ (سوم، پایان) — تأیید کامل مالک برای انتشار؛ handoff برای نشست بعد

- مالک پس از دریافت گزارش PR #247 (ادغام‌شده `17c3f4e`) نوشت: «مرج کن و پیام برای نشست بعد رو اماده کن و بفرست که اجازه کامل داره موارد بدون مشکل رو منتشر کنه، تایید من رو کامل داره»
- ثبت تصمیم: `DEC-20261130-01` (محدودهٔ تأیید = موارد «بدون مشکل» با شرط‌های گیت/عکس/بدون ابهام/غیرمذهبی/غیرمنسوخ/شناسهٔ قطعی؛ مستثنا: اماکن مذهبی، جمکران، batch7) و `DEC-20261130-02` (مسیر مجاز = runner میزبانی‌شده با dispatch دستی از `main` پس از gate، `rollback_on_fail`، موج ≤۱۰؛ پیشنهاد پانویس تاریخ‌دار روی `.agent/RULES.md`).
- پیام نشست بعد ساخته شد: `docs/live-site/NEXT-SESSION-PROMPT-2026-11-30.md` (۷ موج اجرایی به ترتیب + شروع/پایان نشست). به گزارش یک به‌روزرسانی بالای فایل افزوده شد.
- حافظه (`hot`, `roadmap`, `decisions`, `STATUS`, `session/current`) همگام شد. **هیچ نوشتن زنده‌ای انجام نشد.**

---

# نشست ۲۰۲۶-۱۱-۳۰ (سوم) — گزارش پیش‌نویس‌های منتشرنشده، مقایسه با سایت زنده و موانع انتشار

- نقشهٔ سایت زنده (attraction/city/province) گرفته و با `docs/live-site/attraction-drafts/` و `outbox/` مقایسه شد: ۹۳ جاذبهٔ زنده؛ ۶۲ پیش‌نویس تازهٔ منتشرنشده؛ ۵۷ جایگزین منتشرنشده (۳۱ live-replacements + ۸ اصفهان + ۱۸ v6 تهران)؛ v6 تهران (۸ شهرستان + هاب ۴۳) و ۳۵ بستهٔ بازنویسی شهرستان ۱۵–۱۹ نوامبر هرگز زنده نشده‌اند (شاهد: `lastmod` زنده قدیمی‌تر از بسته؛ هفتکل/دزفول/طبس بازبینی مستقیم). صف نازک ۹۷ مانده، بدون پیش‌نویس.
- job فقط‌خواندنی `20261201-isfahan-three-attractions-preflight.json` از `main` اجرا شد (run `46422022637`، `ok: true`): قالب ۲.۲۷.۰؛ اصفهان ۳۴۲۹ = ۱۹۸۸ واژه/۰ عکس؛ نجف‌آباد ۱۶۰ = ۹۲۵ واژه/۴ عکس (۴۷۰۲ مجاز برای ارگ)؛ خوانسار ۱۷۵ = ۷۱۰ واژه/۱ عکس نامتناسب؛ سه جاذبهٔ هدف ۴۰۴. هیچ نوشتنی انجام نشد.
- `chain.py` روی ۹۳ پیش‌نویس: ۴ زرد / ۸۹ قرمز؛ قرمزها مکانیکی (جدول ۳۱، URL برهنه/لاتین ۵۶، جای‌نگهدار ۴، FAQ، `sa_city_id` کیش ۶، طول). گزارش‌های `tools/attraction-pipeline/out/<slug>/` تولید شد.
- یافته‌های زنده: ۳۷ جاذبه `lastmod=-0001`؛ `tabas-attractions` → `/city/tabas/`؛ artifact جدول/`\\|`/«پیش‌نویس پژوهشی» روی شهرستان‌های زنده؛ `HTTP 500` گذرا روی `/city/isfahan-city/`.
- تحویل: `docs/live-site/unpublished-drafts-report-2026-11-30.md` (گزارش کامل + موانع/راه‌حل + «قابل انتشار همین الان» + ۲۶ بند باقی‌ماندهٔ کار + پیوست زنجیره) و `docs/live-site/briefs/live-sitemap-{attraction,city}-2026-11-30.txt`. حافظه (`hot`, `roadmap`, `log`, `.agent/STATUS.md`, لاگ دسته) به‌روز شد. شمارنده‌های خوشه/نازک دست‌نخورده.

---

# ادامهٔ نشست ۲۰۲۶-۱۱-۳۰ — شمارنده‌ها و ادغام PR #245

- شمارش مستقیم: `topic_clusters_100.json` = ۶ خوشه done، ۲ in_progress، ۹۲ todo؛ شاخه‌ها ۱۸ done، ۲۲ موجود زنده نیازمند ممیزی، ۱۹۹ todo. `thin_rewrite_queue.json` = ۲۰ done از ۱۱۷، ۹۷ باقی‌مانده. کاتالوگ جاذبهٔ ۲۸ نوامبر = ۵۷ زنده، ۹۹ پیش‌نویس تازه، ۵۷ پیش‌نویس جایگزین.
- PRهای #242–#244 قبلاً ادغام شده بودند؛ PR #245 (`Prepare Isfahan attraction preflight and correct city links`) نیز در ۲۰۲۶-۱۱-۳۰ ادغام شد، merge commit `72429dddf71c9cd56db673aed3bed938acc36696`. Build gates، Protect Critical Files و county build پاس شدند؛ Site probe عمداً skipped ماند. شاخهٔ فعال با main همگام و پاک است.
- تست محلی با `.venv`: ۲۳ pytest پاس؛ تست‌های attraction chain، Farsi lint، prose, county template/run، memory/cluster, wp-agent jobs/safety/recovery/reconciliation, photo import، py_compile و `git diff --check` پاس. PHP در محیط محلی موجود نبود؛ CI کامل گیت‌هاب سبز شد به‌جز Site probe که skipped بود.
- هیچ عملیات زندهٔ وردپرس، انتشار، عکس-import یا probe انجام نشد.
- paired rewrite county+attraction برای اصفهان/خوانسار/نجف‌آباد هنوز تکمیل نشده؛ این بدهی در hot/roadmap ثبت شد و شمارنده‌ها حفظ شدند.

---

# نشست ۲۰۲۶-۱۱-۳۰ — سه تصویر ارسالی مالک: بازبینی محلی، preflight و انتشار انجام نشد

- `chain.py` روی ناژوان، خوانسار و ارگ دوباره اجرا شد: هر سه زرد/بدون قرمز؛ تعداد واژه‌ها ۱۱۷۱، ۱۲۱۲، ۱۱۸۲. جزئیات هشدارهای Hazm/AI/lint و قیدهای عمومی در `docs/live-site/briefs/isfahan-owner-submitted-review-2026-11-30.md`.
- مشاهدهٔ مستقیم تصاویر: ناژوان تصویر نوشته‌دار و کلاژی است؛ خوانسار دو نما را در یک قاب ترکیب می‌کند؛ برای محل دقیق هر دو نما شاهد مستقل نیافتیم. alt/noteهای manifest اصلاح شد؛ alt ارگ هم توصیفی‌تر شد.
- منابع: مهر چشمهٔ «مرزنگوش» پارک سرچشمه را ذکر می‌کند، اما وصل آن به دشت/عکس را ثابت نمی‌کند. منابع ارگ دربارهٔ عصر صفوی و قاجار متعارض‌اند؛ frontmatter و meta سن بنا به «نامشخص» تغییر کرد.
- HTML سه مقاله در outbox دوباره ساخت؛ JSON meta ناژوان و ارگ همگام شد. آزمون واردساز تصویر و ایمنی job + `git diff --check` موفق.
- job فقط‌خواندنی روی شاخهٔ فعال است، نه main؛ workflow main-only است و runner بدون journal/storage پایدار production مجاز نیست. هیچ job/درخواست زنده‌ای اجرا نشد؛ عکس import و مقاله‌ها publish نشده‌اند؛ هیچ live id/receipt/status تازه‌ای نداریم.
- شمارنده‌ها تغییر نکردند. گام بعد: بستن بدهی مکان/منابع و کیفیت محتوا؛ تأمین runner پایدار؛ اجرای مجاز preflight فقط‌خواندنی از main؛ سپس تصمیم انتشار و راستی‌آزمایی طبق قاعدهٔ سه گیت.

---

# نشست ۲۰۲۶-۱۱-۳۰ — پیش‌پرواز استان ۳ اصفهان (زنده مسدود)

- شناسهٔ شهرستان اصفهان در دادهٔ مرجع، رودمپ و پیش‌نویس‌های مربوط از `153` به `3429` و مسیر به `/city/isfahan-city/` اصلاح شد.
- مانیفست پنج‌عکسی photo-first ساخته شد؛ هنوز import نشده است. هشت مقالهٔ موجود به‌عنوان جانشینی با شناسهٔ زنده علامت خوردند.
- `chain.py` روی ۱۶ فایل اجرا شد: ۴ زرد، ۱۲ قرمز؛ مقاله‌ها برای انتشار آماده نیستند. هیچ job یا عملیات زنده اجرا نشد؛ runner پایدار مشترک فراهم نیست.
- گزارش: `docs/live-site/briefs/isfahan-preflight-2026-11-30.md`. شمارنده‌ها تغییر نکردند.

---

## ۲۰۲۶-۱۱-۲۹ (قالب فرزند ۲.۲۶.۰ — داشبورد روشن‌تر + «یکان»؛ + اصلاح‌های پس‌انتشار ۲.۲۵.۰)

**نتیجهٔ انتشار (اقتدار مخزن):** PR **`#238`** (CI سبز: Protect Critical Files، Persian lint/Build gates، County build) ادغام شد (`b66a683`)؛ گردش‌کار `Release child theme` → **ریلیز `sarzaminaryan-child-v2.26.0` منتشر شد** (`sarzaminaryan-child-v2.26.0.zip` + `.sha256`؛ ۲۰۲۶-۱۱-۲۹T18:13Z؛ run `46293926931`). همهٔ ۴۰ گارد قالب و تست‌های افزونه‌ها زیر `@php-wasm/cli` سبز بودند. **هیچ نصب زنده‌ای انجام نشد** — منتظر پشتیبان تازهٔ UpdraftPlus مالک (OWNER-NOTES §4-b).

**درخواست مالک:** داشبورد «روشن‌تر، سرخ‌تر، خلوت‌تر» + اتمام مسیر انتشار تا ریلیز.

**کار انجام‌شده:**
1. داشبورد: پس‌زمینهٔ سرمه‌ایِ روشن‌تر `#24304C` (سطوح `#2D3A58`/`#364366`/`#414F78`؛ شیار `#1E2742`)، گرید ۳۲px پررنگ‌تر؛ دو اسکن‌لاین قرمز کالابریا `#F03F2B` بالا→پایین (گسترهٔ «slow» ۱۴s و «erratic» ۹s؛ زیر `prefers-reduced-motion: reduce` خاموش)؛ فونت «یکان» (B Yekan، MIT، `yekan-font@1.0.0`) آفلاین و فقط در داشبورد.
2. حذف همهٔ تله‌متری/کدهای EN داشبورد (`SYS.*`/`KPI.*`/`CHART.*`/`Stage`/`HUD`/`RADAR`/نام‌های EN دریاها و استان‌ها)؛ ارقام فارسی؛ CSV → `iran-provinces.csv`؛ پاک‌سازی قواعد CSS بلااستفاده و `letter-spacing`.
3. اصلاح‌های پس‌انتشار ۲.۲۵.۰ (c7d14e9): `--sa-canvas: 250 249 245` اکنون از منبع `theme.css` کامپایل می‌شود (`build.sh`، بی‌تفاوتِ artifact)، سایه‌های عمیق‌تر کارت‌ها، تیترهای بخش قرمز بی‌برش، چیپ `.sa-toc__count` قرمز، TOC موبایلی کوچک‌تر، حذف خط اعتبار `sa-archive`.
4. نسخه‌ها = **2.26.0** هم‌زمان در `style.css` / `SA_CHILD_VERSION` / `Stable tag` / CHANGELOG ریشه و قالب / `readme.txt` / `OWNER-NOTES.md` §۴ و §4-b / گارد `test-seo-coord-archive-fixes.php`.
5. گاردها در CI و زیر `@php-wasm/cli` سبز. **هیچ نصب زنده‌ای انجام نشد**؛ دروازهٔ نصب زنده = پشتیبان تازهٔ UpdraftPlus → تگ `sarzaminaryan-child-v2.26.0` → تأیید پس از نصب؛ بازگشت فوری با سوئیچ `sa_2026_design` (ROLLBACK §۱).

---

## ۲۰۲۶-۱۱-۲۹ (قالب فرزند ۲.۲۵.۰ — پالت ۶۰·۳۰·۱۰ در کل سایت)

**نتیجهٔ انتشار (اقتدار مخزن):** PRهای `#234` (کد+مستندات، CI سبز)، `#235` و `#236` (رفع دو پین کهنهٔ گارد county-insights که دروازهٔ انتشار گرفت — هالهٔ `rgba(244,63,94→240,63,43` و برچسب `rgba(16,54,120→42,66,98`)) همگی ادغام شدند. گردش‌کار `Release child theme` → **ریلیز `sarzaminaryan-child-v2.25.0` منتشر شد** (ZIP ‎27,625,065 بایت + SHA-256؛ ۲۰۲۶-۱۱-۲۹T17:14Z). همهٔ ۴۰ گارد قالب و تست‌های افزونه‌ها زیر `@php-wasm/cli` سبز بودند. **هیچ نصب زنده‌ای انجام نشد** — منتظر پشتیبان تازهٔ UpdraftPlus مالک (OWNER-NOTES §4-b).

**درخواست مالک:** «پالت کل سایت» — اعمال پالت ۶۰·۳۰·۱۰ (کرم `#F4F0E6` / سرمه‌ای `#2A4262` / قرمز کالابریا `#F03F2B`) روی کل سایت و مرج کار نشست قبلی. کار نشست قبل در مخزن موجود نبود؛ بازپیاده‌سازی کامل از صفر انجام شد.

**کار انجام‌شده:**
1. بازنویسی `tools/design/2026-refresh/src/theme.css` (یک بلاک توکن واحد برای `:root` و هر دو دامنهٔ alias؛ `--sa-accent: 240 63 43`) و کامپایل مجدد `sa-2026.css`؛ `child.css` بازیابی شد و با نگاشت هدفمند (شش پاس + اصلاح پس از census: سایهٔ نرم، خط‌چین رنگ‌ها، گچِ اتکریم) طبق «سندیس رنگ» بازچینش شد؛ پنج استایل دیگر (`landing`, `gallery`, `city-contrib`, `dashboard`, `ready-articles`) هم به همان بدل شدند.
2. یکپارچه‌سازی «شناسنامه»ها (استان/شهرستان/جاذبه) روی یک بلاک ۶۰·۳۰·۱۰ در `child.css`؛ دشبورد تیره حفظ ولی نئون/فوکوس/مرز/تله‌متری به `#FF6B4A`/کرم تغییر کرد؛ رنگ‌های درون PHP و JS (`entity-bars.php` `sa_bar_colors()`، `og-card.php`، `county-fallback-card.php`، `seo.php` theme-color، `geo-counties.php`، `gallery.php`، `admin.php`، `education.php`، `ready-articles.php`، `card-entity.php` (۱۲ اکسنت → ۳ اکسنت کالابریا)، `dashboard.js` (COUNTRY_COLORS/DONUT_COLORS/lerpColor)، `ready-articles.js`) همگام شدند.
3. گاردها به نسخه و پالت تازه هم‌تراز: `test-article-cards.php` (رمپ سرمه‌ای + `var(--sa-ink,#2a4262)`)، `test-design-2026.php` (`#fce3df` + `.sa-license-credit #6B7280` حفظ)، `test-fallback-card.php` (سرمه‌ای/قرمز)، `test-seo-coord-archive-fixes.php` (نسخه ۲.۲۵.۰). معنایی سبز/قرمز فرم‌ها، کهربایی «در انتظار»، وضعیت‌های هستهٔ WP و `legacy/` عمداً دست‌نخورده؛ گاردهای `#111827`/`#6B7280` سر جای خود.
4. مستندات: `CHANGELOG.md` (ریشه)، `wp-content/themes/sarzaminaryan-child/CHANGELOG.md` (`## 2.25.0`)، `readme.txt` (`= 2.25.0 =` + `Stable tag: 2.25.0`)، `style.css` (`Version: 2.25.0`)، `functions.php` (`SA_CHILD_VERSION = 2.25.0`)، `docs/design/2026-11-refresh/OWNER-NOTES.md` **§۴** (جدول نگاشت قبل→بعد) و **§4-b** (دروازهٔ نصب پس از پشتیبان UpdraftPlus)، `docs/design/2026-11-refresh/README.md`، `.memory/{hot,roadmap,log}.md`.
5. PHP محلی در دسترس نبود؛ گاردها در CI اجرا می‌شوند. **هیچ نصب زنده‌ای انجام نشد**؛ دروازهٔ نصب زنده = پشتیبان تازهٔ UpdraftPlus → تگ `sarzaminaryan-child-v2.25.0` → تأیید پس از نصب؛ بازگشت فوری با سوئیچ `sa_2026_design` (ROLLBACK §۱).

---

## ۲۰۲۶-۱۱-۲۹ (تکمیل ۱۰۰٪ شاخه‌های گیلان `21/21` و خراسان رضوی `10/10` — واردسازی ۴ عکس WebP + انتشار ۴ جاذبهٔ ماسال و مشهد)

**درخواست مالک:** ارسال ۳ عکس اختصاصی برای **غار آویشو ماسال**، **پارک طبیعی هفت‌حوض مشهد** و **سرزمین موج‌های آبی مشهد** + دستور صریح نگارش و انتشار **حرم امام رضا در مشهد** صرفاً از نظر مکانی و رفاهی (ساختار و شکل فضایی، رفت‌وآمد، اسکان، رفاهیات، کمبودها، راه‌کارهای پیش روی مسافران و هشدارهای مهم — بدون هیچ سخن دربارهٔ مقدس بودن، اسلام یا آرامش معنوی).

**کار انجام‌شده:**
1. تبدیل ۳ تصویر ارسالی مالک به WebP چهار‌به‌سه زیر ۱۰۰ کیلوبایت در `tools/photos/files/` (`sa-archive`) + راستی‌آزمایی تصویر آزاد ویکی‌انبار `File:Imam_Reza_shrine.jpg` (`CC BY-SA 3.0`، عکاس `mohammad hosein tabatabaeian`)؛ واردسازی هر ۴ تصویر در اجرای `46274954529` (PR `#230`) با شناسه‌های **`5848`** تا **`5851`** (`refused: []`, `failed: []`).
2. تدوین مقالات کامل بالای ۱۲۰۰ واژه برای `avishu-cave-masal` (۱۵۳۴ واژه) و `imam-reza-shrine` (۲۰۵۳ واژه، صرفاً مکانی و رفاهی با صفر واژهٔ مذهبی/تبلیغی) در کنار مقالات آمادهٔ `water-waves-land` (۱۴۱۶ واژه) و `haft-hooz-park` (۱۳۴۳ واژه)؛ عبور از `chain.py`، `fa_lint` و `prose_guard`.
3. کامپایل HTML/meta در `tools/wp-agent/outbox/20261129-mashhad-masal/` با `_thumbnail_id` متصل (`5848..5851`) و اجرای انتشار زنده در PRهای `#231` و `#232` (اجراهای `46275967264` و `46277663622`، `ok: true`): انتشار زندهٔ پست‌های **`5852`** (`water-waves-land`)، **`5855`** (`haft-hooz-park`)، **`5858`** (`avishu-cave-masal`) و **`5861`** (`imam-reza-shrine`)؛ به‌روزرسانی لینک‌سازی ۴لایه در `414`, `50`, `5753`, `5828`, `5825`؛ پاک‌سازی کش `[50, 63, 64, 414, 466]` و تأیید `HTTP 200` در هر ۱۱ نشانی `probe`. هر **۲۱ از ۲۱ شاخهٔ گیلان** و **۱۰ از ۱۰ شاخهٔ خراسان رضوی** کامل شد و کل جاذبه‌های منتشرشدهٔ سایت به **`93`** رسید؛ شمارنده‌های چرخهٔ خوشه‌ای (`0/31` استان، `6/100` خوشه، `18/239` شاخه) دست‌نخورده ماندند.

---

## ۲۰۲۶-۱۱-۲۹ (استان ۲ خراسان رضوی — واردسازی ۷ عکس WebP + انتشار زندهٔ ۷ جاذبهٔ مشهد و نیشابور + تکمیل خوشهٔ `#34` نیشابور)

**درخواست مالک:** «استان بعدی به ترتیب اولویت کامل به همین شکل جلو برو تا آخر هر جا تصویر شاخص مناسب یا آزاد نبود اسم جاذبه را به فارسی بنویس من در پیام بعدی عکس رو می‌فرستم».

**کار انجام‌شده:**
1. بررسی هر ۱۰ شاخهٔ استان ۲ (**خراسان رضوی**، `wp_id=50`: خوشهٔ `#2` مشهد با ۷ شاخه و خوشهٔ `#34` نیشابور با ۳ شاخه)؛ راستی‌آزمایی و ثبت ۷ عکس آزاد ویکی‌انبار در `tools/photos/20261129-razavi-khorasan-photos.json` و واردسازی چهار‌به‌سه WebP زیر ۱۰۰ کیلوبایت پیش از انتشار در اجرای `46269540750` (PR `#227`) با شناسه‌های `5818` تا `5824` (`refused: []`, `failed: []`).
2. تدوین ۹ مقالهٔ کامل بالای ۱۲۰۰ واژه با لحن یکدست «تو»، منابع غیرویکی‌پدیایی و خوانایی `45..57` در `docs/live-site/attraction-drafts/razavi-khorasan/` (شامل ۲ مقالهٔ بدون عکس آزاد مشهد: `water-waves-land` و `haft-hooz-park` بدون هیچ لینک ورودی زنده)؛ نگه‌داشتن `imam-reza-shrine` تا تصمیم مالک بر پایهٔ قاعدهٔ اماکن مذهبی.
3. کامپایل بسته‌های HTML/meta در `tools/wp-agent/outbox/20261129-razavi-khorasan/` با `_thumbnail_id` متصل (`5818..5824`) و لینک‌سازی ۴لایهٔ `target="_self"`، به‌روزرسانی صفحهٔ `/province/razavi-khorasan/` (`50`)، ادغام PR `#228`، سبز شدن `Build gates` (`46270173224`) و اجرای ۱۹گامی `wp-agent` (`46270627824`, `ok: true`): انتشار زندهٔ پست‌های **`5825`** (`ferdowsi-tomb`), **`5828`** (`koohsangi-park`), **`5831`** (`torqabeh`), **`5834`** (`shandiz`), **`5837`** (`khayyam-tomb`), **`5840`** (`attar-tomb`) و **`5843`** (`wooden-village-neyshabur`)؛ پاک‌سازی کش `[50, 63, 64]` و تأیید `HTTP 200` در هر ۱۱ نشانی `probe`. خوشهٔ `#34` نیشابور ۳ از ۳ کامل شد و کل جاذبه‌های منتشرشدهٔ سایت به **`89`** رسید؛ شمارنده‌های چرخهٔ خوشه‌ای (`0/31` استان، `6/100` خوشه، `18/239` شاخه) دست‌نخورده ماندند.

---

## ۲۰۲۶-۱۱-۲۹ (ادامهٔ نشست جاذبه‌ها — موج ۲ گیلان + تکمیل لینک‌سازی متقابل ۴لایه در سراسر گیلان)

**درخواست مالک:** «ادامه بده و لینک‌سازی متقابل هم انجام بده»؛ سپس تأیید `publish_4_and_reciprocal_links` (انتشار ۴ جاذبهٔ موج ۲ گیلان با عکس مجوزدار WebP، نگه‌داشتن `talesh-rail-sled` تا دریافت عکس مجوزدار، به‌روزرسانی لینک‌سازی ۴لایهٔ گیلان و پاک‌سازی کش ۸ شهرستان).

**کار انجام‌شده:**
1. بررسی ویکی‌انبار و منابع آزاد برای ۵ جاذبهٔ تالش و رودبار؛ تأیید پیوست موجود `5653` برای داماش رودبار و یافتن ۳ عکس آزاد ویکی‌انبار برای سوباتان تالش (`File:سوباتان.JPG`, `CC BY-SA 3.0`)، ساحل و جنگل گیسوم (`CC BY 3.0`) و دریاچه ویستان بره‌سر (`CC BY-SA 4.0`) با تنظیم `"preserve_thumbnail": true` در `tools/photos/20261129-gilan-wave2-photos.json`؛ توقف `talesh-rail-sled` در مرحلهٔ ۲ به‌علت نبود هیچ عکس آزاد؛ واردسازی/بهینه‌سازی WebP در اجرای `46259942479` (PR `#221`) با شناسه‌های `4785` (بازاستفادهٔ WebP)، `5762` و `5763` (`refused: []`, `failed: []`).
2. بازنویسی کامل‌الجملهٔ هر ۵ مقالهٔ موج ۲ گیلان (۱۲۰۴–۱۳۲۸ واژه، خوانایی ۶۶–۷۰، لحن «تو»، منابع معتبر غیرویکی‌پدیایی، صفر خطای `fa_lint`/`prose_guard`) و تکمیل لینک‌سازی متقابل ۴لایه (`target="_self"`, بدون تکرار مقصد، حداکثر ۳ لینک در هر بند) روی صفحهٔ استان گیلان (`414` با لینک به هر ۱۹ جاذبهٔ زندهٔ گیلان) و هر ۱۸ جاذبهٔ مخزن‌محور گیلان بدون تغییر بدنهٔ شهرستان‌ها (کارت‌های خودکار `data-sa-relation` قالب مسئول لینک شهرستان ← جاذبه‌اند).
3. ادغام PR `#222`، سبز شدن `Build gates` (`46260842687`) و اجرای ۲۷گامی `wp-agent` (`46261296051`, `ok: true`): انتشار `5764` (`subatan-talesh`)، `5767` (`gisoum-beach-talesh`)، `5770` (`damash-rudbar`) و `5773` (`vistan-lake-rudbar`)؛ به‌روزرسانی `414` و ۱۴ جاذبهٔ زنده (`2331, 5689, 5692, 5695, 5732..5759`؛ پشتیبان‌های `5765..5804`)؛ پاک‌سازی کش LiteSpeed روی `[414, 453, 454, 455, 458, 461, 462, 463, 466, 2630]`.
4. بلافاصله پس از ارسال عکس اختصاصی مالک برای `talesh-rail-sled` (`tools/photos/files/talesh-rail-sled.webp`, ۵۸۰×۴۳۵ WebP با حجم ۹۴٫۴ کیلوبایت، کد `sa-archive`): واردسازی پیوست `5806` در اجرای `46264017334` (PR `#224`) و انتشار پست **`5807`** (`talesh-rail-sled`, پشتیبان `5808`) همراه به‌روزرسانی لینک‌سازی ۴لایهٔ `414, 5764, 5767, 5750` و پاک‌سازی کش `[414, 454, 455]` در اجرای `46264960065` (PR `#225`, `ok: true`, هر ۶ آدرس `probe` کد `200`). اکنون **۲۰ از ۲۱ شاخهٔ گیلان** زنده است و کل جاذبه‌های منتشرشدهٔ سایت به **`82`** رسید؛ شمارنده‌های چرخهٔ خوشه‌ای (`0/31` استان، `6/100` خوشه، `18/239` شاخه) دست‌نخورده ماندند.

---

## ۲۰۲۶-۱۱-۲۹ (نشست جاذبه‌ها — موج ۱ گیلان: ۱۰ جاذبه با تصویر شاخص مجوزدار پیش از انتشار)

**درخواست مالک:** ادامهٔ انتشار جاذبه‌ها طبق `docs/live-site/attraction-publish-law.md`؛ انتخاب مالک: «گیلان — ۱۰ تای اول از ۱۸ مانده»، سپس تأیید `approve_all_10` (وارد کردن ۲ عکس آزاد جدید و انتشار هر ۱۰ جاذبه با تصویر شاخص؛ نگه‌داشتن غار آویشو به‌علت نبود عکس آزاد).

**کار انجام‌شده:**
1. بررسی هر ۸ شهرستان گیلان و بسته‌های عکس واردشده (`20261127-attractions-featured-c` با شناسه‌های `5651..5663`)؛ یافتن و راستی‌آزمایی ۲ عکس آزاد ویکی‌انبار برای `lahijan-ahrar-cable-car` (`CC BY 3.0`, `Nikpay`) و `olsablangah-masal` (`CC BY-SA 4.0`, `Rasool abbasi17`)؛ ثبت `tools/photos/20261129-gilan-wave1-photos.json` و وارد کردن آن‌ها پیش از انتشار در اجرای `46249763616` (PR `#218`) با پیوست‌های `5730` و `5731` (`failed: []`, `refused: []`).
2. بازنویسی کامل‌الجملهٔ هر ۱۰ مقالهٔ موج ۱ گیلان در `docs/live-site/attraction-drafts/gilan/` (۱۲۴۰–۱۲۸۸ واژه، خوانایی ۶۶–۷۰، لحن یکدست «تو»، بدون جدول و بدون سال میلادی/اعشار چهاررقمی `۱۹../۲۰..` در متن فارسی، عبور کامل از `chain.py` مراحل ۱–۶ و ۹ و `fa_lint`/`prose_guard`).
3. ساخت بستهٔ `tools/wp-agent/outbox/20261129-gilan-wave1/` با اتصال مستقیم `_thumbnail_id` در `.meta.json` هر ۱۰ جاذبه پیش از انتشار، ادغام PR `#219`، سبز شدن `Build gates` (`46250349263`) و اجرای `wp-agent` (`46250801665`): انتشار موفق هر ۱۰ پست (`5732, 5735, 5738, 5741, 5744, 5747, 5750, 5753, 5756, 5759`؛ پشتیبان‌ها `5733..5760`) و تأیید `probe` زنده (`200`, `index, follow`, `h1=1`, WebP `<100KB`). کل جاذبه‌های زندهٔ سایت به `77` رسید؛ شمارنده‌های خوشه‌ای (`0/31` استان، `6/100` خوشه، `18/239` شاخه) دست‌نخورده ماندند.

---

## ۲۰۲۶-۱۱-۲۹ (نشست جاذبه‌ها — انتشار موج ۱ و ۲ + تصاویر شاخص + قانون دائمی)

**درخواست مالک:** انتشار انبوه جاذبه‌ها (۱۲ جاذبه)، سپس «تصاویر شاخص برایشان بگیر»، سپس «سند قانون مو به مو بنویس و مرج کن و پیام نشست بعد را توی کدباکس بگذار».

**کار انجام‌شده:** تالاب انزلی (۲۳۳۱) منتشر و تأیید شد؛ موج‌های ۱ و ۲ با `sa_agent_publish_draft` منتشر شدند (پست‌های ۵۶۷۴ تا ۵۷۰۷ + زندهٔ جانشینی ۲۳۵۴ و ۲۳۲۵)؛ jamkaran به‌دستور مالک trash باقی ماند؛ تصاویر شاخص برای ۱۰ پست با manifestهای `tools/photos/*.json` و `featured-photo-set` تنظیم شد (runهای 46219789801 از 46217912190 که روی jamkaran شکست خورد)؛ PRهای این دورهٔ جاذبه‌ها مرج شدند؛ آخرین‌ها #214 (job retry)، #215 (لاگ نهایی) و #216 (تصمیم‌های مالک) — main tip = `63d7a39`.
**تازه ثبت‌شده:** قانون انتشار جاذبه‌ها `docs/live-site/attraction-publish-law.md` + ارجاع در `AGENTS.md` بند ۱۳، `AGENT_RULES.md` و `.agent/RULES.md` و `CLAUDE.md` + پیام نشست بعد `docs/live-site/NEXT-SESSION-PROMPT-2026-11-29.md` (کدباکس).

## ۲۰۲۶-۱۱-۲۸ (نشست GSC) — تحلیل شش‌گروهی پوشش سرچ‌کنسول و ارتقای ابزار کاوش

**درخواست مالک:** پوشهٔ Drive با شش خروجی Coverage-Drilldown؛ «خطاهای سایت را بررسی، تقسیم‌بندی، دلیل و راه‌حل بده و خودت هم پیشنهاد بده».

**کار انجام‌شده:**
1. تجزیه و تطبیق کامل ۴۲۹ ردیف (404=۴۹، noindex=۱۴۷، redirect=۲۱، crawled=۳۲، duplicate=۷۰، discovered=۱۱۰) با دادهٔ زندهٔ
   دروازهٔ ایندکس (`tools/wp-agent/results/20261124-thin-gate-verify.json`)، رجیستری ۶۲۲ مقاله و کد قالب.
2. گزارش تحلیلی `docs/live-site/gsc-coverage-2026-11-28.md` (۱۲ بخش: خلاصهٔ اجرایی، تبصرهٔ کهنگی داده، شش گروه با دلیل
   فایل:خط و راه‌حل، باگ‌های تازه، بخش «کهنه/خطا نیست»، ۱۰ پیشنهاد اولویت‌دار).
3. **ارتقای `tools/ops/probe_urls.py`:** استخراج متای `robots` و `canonical`، یازده نمونهٔ تازه از خانواده‌های همین گزارش،
   و چاپ آن‌ها در جدول و annotationهای Actions — تا «منبع noindex» (قالب یا بیرون از مخزن) پیش از هر تغییر روشن شود.
4. **گارد `tools/ops/test_probe_urls.py`** (۹ تست، سبز محلی) + ثبت به‌عنوان step در job `guards` فایل `build-gates.yml`.

**تشخیص‌های تازه:** صفحه‌بندی فصل/دسته هیچ نگهبان ۳۰۱ ندارد (۲۹ ردیف ۴۰۴) · ۷۰ نسخهٔ `?city` بدون کنونیکال (خزش زنده ۲۲–۲۵ نوامبر) ·
`lastmod -0001-11-30` برای ۱۸ دیدنی و همان ۱۷ ردیف crawled · دستهٔ کمپینگ «۶۷ راهنما» با فهرست خالی (`post_type=post`) ·
مختصات با جداکنندهٔ اعشار فارسی در `single-city.php:317` و `single-attraction.php:110` · `bushehr` مادر خوشه خودش noindex.

5. **راستی‌آزمایی زنده از رانر:** `site-probe` run `46158517398` (۳۶ آدرس). سه فرض رد شد (فصل/برچسب/نویسنده همه `index, follow` — ردیف‌های
   GSC کهنه‌اند) و دو باگ تأیید شد: کنونیکال غلط `/city-contrib/` → `/blog/`، و نبود کنونیکال در آرشیو نویسنده.
   در اجرای نخست (`46158353326`) سقف ۱۰ annotation گیت‌هاب شانزده آدرس را حذف کرد؛ با `ANNOTATION_CHUNK=6` + تست تازه رفع شد.

**انجام نشد (عمدی):** هیچ نوشتن زنده، هیچ استقرار، هیچ درخواست ایندکس، و هیچ تغییر رفتاری در `inc/seo.php`/`inc/entity-bars.php`/`inc/guide-hub.php`
(پچ‌ها دقیق مستند شدند تا در نشست بعد با گارد PHP و در یک PR جدا اعمال شوند).

---

## ۲۰۲۶-۱۱-۲۸ — تشخیص و رفع ۴۰۴ شدن مسیرهای موجودیت (PR #186)

**گزارش مالک:** «چک کن دوباره سایت بازم کار نمی‌کنه! صفحات داخلی هم مثلا استان‌ها و یکی از جاذبه هارو تست کن الان»

**کار انجام‌شده:**
1. ساخت `tools/ops/probe_urls.py` — کاوش فقط‌خواندنی با کد وضعیت واقعی (چون سندباکس به IPهای ایرانی دسترسی ندارد و `fetch_page` کد وضعیت نمی‌دهد).
2. ساخت `.github/workflows/site-probe.yml` — اجرای دستی روی رانر GitHub؛ نتایج از طریق annotation خوانده می‌شود (لاگ و artifact از این شبکه با EOF شکست می‌خورند).
3. تشخیص: صفحه‌های ساده ۲۰۰، همهٔ مسیرهای CPT ۴۰۴، و `‎/?province=tehran` ۲۰۰ → `rewrite_rules` کهنه، نه خرابی PHP.
4. ابطال فرضیهٔ ۴۰۳: `r.jina.ai` برای همهٔ آدرس‌ها (حتی صفحهٔ اصلی) ۴۰۳ می‌دهد؛ مربوط به خود jina است.
5. ساخت `inc/rewrite-heal.php` (v2.24.23) + آزمون ۱۱ سنجه‌ای + گزارش `docs/ops/REWRITE-404-OUTAGE-2026-11-28.md`.
6. سه باگ در حین کار که CI گرفت: کلید rewrite بدون `^` ذخیره می‌شود؛ flush بی‌اثر نباید در هر درخواست تکرار شود (transient یک‌ساعته)؛ `HOUR_IN_SECONDS` در آزمون مستقل تعریف نیست.

**وضعیت:** PR #186، هر سه چک سبز، ریشه در قالب رفع شد؛ رفع فوری دستی هم به مالک داده شد.

---

# گزارش کوتاه نشست‌ها (Session Log)

- **۲۰۲۶-۱۱-۲۷ (ادامه — رفع باگ `changed_counties.py` در برابر force-push):** هنگام ادغام PR #185، گام «Build county pages changed in this push» قرمز شد و علتش این بود: `github.event.before` بعد از rebase/force-push به کامیتی اشاره می‌کرد که دیگر در مخزن نیست، `git diff` خطا می‌داد و اسکریپت — که عمداً fail-closed نوشته شده بود — با کد ۱ می‌مرد (در حالی که هیچ فایل شهرستانی تغییر نکرده بود). اصلاح: `commit_exists()` با `git cat-file -e` و تابع `fallback_base()` که به‌ترتیب `origin/main` ← `origin/master` ← `HEAD~1` را امتحان می‌کند و فقط اگر هیچ مبنایی نبود کل درخت را بررسی می‌کند. تست `test_changed_counties.py` هم به‌روز شد (انتظار قبلی «خطا بدهد» به «با والدِ head کار کند» تغییر کرد). آموزش: **fail-closed در این اسکریپت به‌معنای «نمی‌توانم فایل‌های تغییریافته را تشخیص دهم» بود، نه «محتوا مشکوک است»** — و rebase عادی همین حالت را می‌سازد.
- **۲۰۲۶-۱۱-۲۷ (نشست سوم — تأیید بازیابی سایت و ثبت نتیجه):** مالک گزارش داد «کلا از داخل هاست تغییر دامنه دادم، به دامنهٔ اصلی و قدیمی» و اسکرین phpMyAdmin را فرستاد که در آن `siteurl` و `home` هر دو `https://sarzaminaryan.ir` شده‌اند (ردیف‌های ۲ و ۳). سنجش از بیرون: **صفحهٔ اصلی کامل با HTTP 200 باز شد** — عنوان «سرزمین آریان | دانشنامه ایران عزیز از نمای متفاوت»، `wp-json` هم `url` و `home` را `https://sarzaminaryan.ir` برمی‌گرداند و namespaceهای `sa-agent/v1` و `cc/v1` و `litespeed/v3` حاضرند. شمارنده‌های صفحهٔ اصلی با دادهٔ ۲۵ نوامبر هم‌خوان: استان ۳۱ / شهرستان ۴۸۳ / دیدنی ۵۶ / راهنما ۶۷. آدرس تصاویر و OG هم همه `sarzaminaryan.ir` شده‌اند. **نکتهٔ مهم:** `tools/ops/site_health.py` از این سندباکس همچنان `down` می‌دهد ولی این نشانهٔ خرابی نیست — خروجی مستقیم HTTP/TLS به IPهای ایرانی از این محیط بسته می‌شود (empty reply / TLS EOF) در حالی که پروکسی بیرونی همان دامنه را کامل باز می‌کند. تحویل: سند `docs/ops/SITE-RESTORED-2026-11-27.md` + بستهٔ `domain-typo-fix.sql` برای ۲۰۱ نوشتهٔ باقی‌مانده. شمارنده‌ها دست‌نخورده: `0/31` استان، `6/100` خوشه، `18/239` شاخه.

- **۲۰۲۶-۱۱-۲۷ (نشست دوم — کشف ریشهٔ واقعی: تایپوی دامنه در `wp_options`):** مالک تصریح کرد «خطای تایپی بوده، دامنهٔ جدیدی نداشتیم؛ فقط `sarzaminaryan.ir` هست». با این سرنخ، دادهٔ ۲۵ نوامبر دوباره بازخوانی شد و ریشه پیدا شد: `IR_options` ردیف‌های ۲ و ۳ (`siteurl`, `home`) مقدار **`https://sarzaminyaran.ir`** دارند — یک **y** اضافه؛ آن دامنه `NXDOMAIN` است. یعنی وردپرس هر بازدید را به آدرس مرده ریدایرکت می‌کرد. **تشخیص قبلی («سند/دامنه به vhost وصل نیست») باطل شد** و هر سه سند قبلی با هدر «تصحیح» علامت‌گذاری شدند. محدودهٔ کامل تایپو با پیمایش همهٔ جدول‌ها: `options` ۷ ردیف (۲ بحرانی + litespeed crawler-sitemap + googlesiteskit + ۳ گزارش افزونه)، `posts.post_content` ۲۰۱ ردیف (آدرس **تصویر** در جاذبه ۳۱/راهنما ۶۷/صفحه ۵/ناوبری ۱/پیوست ۳/بازبینی ۹۴)، `postmeta` ۱۰۵، `users.user_url` ۱، `iaa_reports` ۱۰۷، `clarity` ۴۶٬۷۵۴. **`guid` پاک است (۰ مورد)** → هیچ مهاجرت لینک دائمی لازم نیست؛ هیچ لینک داخلی متنی آسیب ندیده (فقط آدرس تصویرها). تحویل: `tools/ops/domain_typo_fix.py` + SQL آمادهٔ `docs/ops/sql/domain-typo-fix.sql` (پشتیبان → پیش‌شمارش → `REPLACE` محدود → راستی‌آزمایی → دستور بازگردانی) + سند `docs/ops/DOMAIN-TYPO-FIX-2026-11-27.md` + ۷ تست `tools/ops/test_domain_typo_fix.py` در CI. **اعتبارسنجی واقعی:** SQL روی کپی پایگاه‌داده اجرا شد؛ هر ۵ شمارنده صفر، `siteurl`/`home` = `https://sarzaminaryan.ir`، و مقدار سریالایز Site Kit با `s:25` همچنان ۲۵ نویسه (جایگزینی ۱۳→۱۳ هم‌طول است، پس سریالایز نمی‌شکند). **هیچ نوشتن زنده‌ای انجام نشد**؛ اجرا در phpMyAdmin با تصمیم مالک است.

- **۲۰۲۶-۱۱-۲۷ (ادامه — رفع قرمزی دروازهٔ بیلد و سبزشدن کامل CI):** در جریان این نشست معلوم شد گردش‌کار `build-gates` **از کامیت `68c1142` حتی اجرا نمی‌شد** (YAML نامعتبر: گام `- name: Site health tool (... vs down vs ok)` بدون گیومه، و کل فایل خطای «mapping values are not allowed here» می‌داد؛ runها با ۰ job فوراً fail می‌شدند). گیومه‌گذاری شد و گردش‌کار از نو اجرا شد؛ سپس **دلیل قرمزی قدیمی‌تر روی `main`** هم پیدا شد: قاعدهٔ تازهٔ `fa_lint` (دستور مالک، ممنوعیت عبارت‌های دیوانی مثل «بررسی شود/استعلام شود/بررسی گردد») با پیش‌نویس قدیمی `tools/wp-agent/outbox/20261121-editorial-pilot/dorud-516.html` تعارض داشت و `test_audit_remediation.py` را می‌شکست؛ سه جمله با لحن مستقیم بازنویسی شد («پیش از رفتن از محیط‌زیست محلی … را بپرسید»، «پیش از حرکت از راهنمای محلی بپرسید»، «برای یک برنامهٔ کوتاه در دسترس است») بدون تغییر معنا یا ادعای تازه. نتیجه: هر دو job گردش‌کار `build-gates` (گاردها با ۳۰ گام + بیلد صفحات شهرستان) **سبز** شدند — اولین اجرای کامل و موفق از ۲۰۲۶-۱۱-۲۵. آموزش: «قرمز بودن CI می‌تواند از خودِ فایل workflow باشد، نه از تست‌ها»؛ پیش از بررسی تست‌ها، اعتبار YAML را با `yaml.safe_load` بسنج. تحویل در PR #182.

- **۲۰۲۶-۱۱-۲۷ (۱۴۰۵/۰۹/۰۶ — تحلیل کامل پوشهٔ Drive، ساخت نقشهٔ سایت از داده و تحویل گزارش ساده):** به دستور مالک «اطلاعات پوشه را کامل آنالیز کن، ساختار کلی را مطابق اسکرین و فایل‌های سایت درست کن و در گیت‌هاب بگذار»، پوشهٔ Drive کامل‌تر خوانده شد. **کشف مهم:** فایل `localhost.csv` (۵۴٫۵MB) یک جدول نیست، بلکه **خروجی کامل phpMyAdmin از ۳۰+ جدول** (`IR_*`، ۲۸۶ سربرگ، ۱۹۶٬۱۲۲ ردیف) و **تازه‌تر از دامپ اکتبر** (تا ۲۰۲۶-۱۱-۲۵). این snapshot اعداد پیشین را به‌روز کرد: استان ۳۱ / شهرستان ۴۸۴ منتشر + ۱۴ پیش‌نویس / جاذبه ۵۶ / **راهنمای سفر ۶۷** (CPT تازه، در دامپ اکتبر صفر) / region ۵۹ / ۴۰۰ پشتیبان خصوصی `sa_agent_backup`. اعداد مرجع دامپ اکتبر (که ابزار روی آن اجرا شد): استان ۳۱ / شهرستان ۴۸۷ / جاذبه ۲۲ / صفحه ۵. تحویل‌ها: ابزار تازهٔ **`tools/ops/site_structure.py`** (بدون وابستگی، دامپ را در SQLite موقت بار می‌کند و فقط عدد می‌دهد: شمارش نوع‌محتوا، بودجهٔ واژه، پوشش متا، توزیع استانی، تاکسونومی، وضعیت `iaa_*`، دامنه/SSL) + ۴ تست آفلاین `tools/ops/test_site_structure.py` (هر ۴ سبز؛ به `build-gates.yml` اضافه شد) + **`docs/live-site/SITE-MAP.md`** (نقشهٔ کامل ۱۲ بخشی: URL map، تاکسونومی، توزیع ۳۱ استان، آناتومی ۱۴ بخشی صفحهٔ شهرستان از روی `template-parts/county/*`، موتور ممیزی، دامنه/SSL) + خروجی ماشینی `docs/live-site/SITE-STRUCTURE.{md,json}` + **`docs/live-site/OWNER-SUMMARY-2026-11-27.md`** (گزارش سادهٔ فارسی برای مالک). **سه یافتهٔ تازه که فرض قبلی مخزن را باطل کرد:** (۱) موتور ممیزی `iaa_*` **ساخته شده و اجرا شده است** (۱۰۷ گزارش، ۲٬۴۸۸ ایراد، ۱٬۲۰۲ ادعای تأییدشده، میانگین ۶۷٫۷) در حالی که `docs/gap-report.md` آن را «پیاده‌سازی‌نشده» می‌دانست؛ (۲) SEO واقعی سایت از متای اختصاصی قالب (`sa_seo_title/description/sources/faq`، پوشش ۱۰۰٪) می‌آید نه Rank Math (فقط ۶ نوشته متای `rank_math*` دارند) و Rank Math رایگان و Pro هم‌زمان نصب‌اند؛ (۳) گزینهٔ `active_plugins` خالی (`a:0:{}`) است ولی LiteSpeed (۲۰۳ گزینه) و Rank Math نصب و فعال‌اند — باید با `wp plugin list` روشن شود. **هیچ نوشتن زنده، هیچ تغییر هاست/پایگاه‌داده و هیچ شغلی اجرا نشد**؛ شمارنده‌ها دست‌نخورده: `0 / 31` استان، `6 / 100` خوشه، `18 / 239` شاخه.

- **۲۰۲۶-۱۱-۲۷ (۱۴۰۵/۰۹/۰۶ — قطعی دامنهٔ زنده: تشخیص فقط‌خواندنی، بدون هیچ تغییر روی سایت):** مالک گزارش کرد دامنه در هاست به حالت Addon Domain منتقل شده و «ارتباط سایت کاملاً قطع شده» است. سنجش دومسیره انجام شد: `python3 tools/ops/site_health.py` (ابزار تازهٔ همین نشست) و fetcher بیرونی. یافته‌ها: DNS سالم (`A 88.135.68.12`، `www` CNAME همان، NS `dns1..4.mizbanfadns.net`، MX/SPF سالم = ایمیل برقرار)، **پورت ۸۰ صفحهٔ پیش‌فرض cPanel** (`/cgi-sys/defaultwebpage.cgi`) و **پورت ۴۴۳ قطع TLS با EOF و بدون گواهی**؛ `/wp-json/` از بیرون در دسترس نیست. آخرین گواهی ثبت‌شده در crt.sh: Let's Encrypt، ۷ اکتبر ۲۰۲۶ (اعتبار تا ۵ ژانویه ۲۰۲۷) یعنی vhost و SSL تا پیش از تغییر دامنه برقرار بوده. تشخیص: **دامنه روی سرور vhost/Document Root و گواهی ندارد**؛ مشکل لایهٔ هاست/دامنه است، نه وردپرس/مخزن. تحویل: سند `docs/ops/DOMAIN-DOWN-2026-11-27.md` (ریشه‌های محتمل + دستور کار ۸ گامی cPanel با SQL اصلاح `home`/`siteurl` و `.htaccess` اضطراری)، ابزار `tools/ops/site_health.py` + تست آفلاین `tools/ops/test_site_health.py`، ثبت `BUG-20261127-01` در `bugs.md` و `LEARN-20261127-01` در `learnings.md`. **هیچ نوشتن زنده، هیچ تغییر هاست، هیچ کامیت محتوایی و هیچ تغییر شمارنده‌ای رخ نداد**؛ شمارنده‌ها همچنان `0/31` استان، `6/100` خوشه، `18/239` شاخه.

- **۲۰۲۶-۱۱-۲۵ (۱۴۰۵/۰۹/۰۴ — ادغام مخزنی و پیام نشست بعد، به دستور «مرج کن و نشست بعدی رو پیام بده»):** شاخهٔ `arena/37309193-s-a-1` که سه کامیت محلی `c53a745` (همگامسازی حافظه + ممیزی تمپلیت مستر + پیشنویسهای تهران v6)، `f469d0c` (تصحیح «شهر سوم = اصفهان #3» و قفل سه رتبهٔ نخست) و `7abd5cb` (انتقال درخت کامل ۱۰۰ خوشه / ۲۳۹ شاخه به `.memory/wiki/cluster-tree.md` + گارد CI) را بالاتر از پایهٔ `71336b3` داشت، به `origin` پوش و **درخواست ادغام شمارهٔ ۱۷۸** (`https://github.com/sarzaminaryan-arch/S.A.1/pull/178`، پایه `main`) گشوده شد. پیام آغاز نشست بعد در `docs/live-site/NEXT-SESSION-PROMPT-2026-11-25.md` نگاشته و همراه بهروزرسانی پایاننشست `.memory/wiki/{hot,roadmap,log}.md`، `.memory/session/current.md` و `.agent/STATUS.md` به همان PR افزوده شد. ادغام مخزنی مشروط به سبزشدن ۱۰۰٪ چکهای CI است و هیچ نگهبان/قفلی دور زده نشد؛ نتیجه و شناسهٔ کامیت را با `gh pr view 178` و `git log -1 origin/main` بسنج. **هیچ نوشتن زندهای، شغل انتشار، استقرار یا تغییر شمارندهای رخ نداد:** شمارندهها همچنان `0 / 31` استان، `6 / 100` خوشه منتشرشده، `2 / 100` پیشنویس محلی، `18 / 239` شاخه و `18 / 18` تصویر شاخص تهران. پایان عملیات مخزنی تهران / آغاز عملیات بعدی (شهر دوم مشهد «استان ۲» سپس شهر سوم اصفهان «استان ۳») اعلام شد.
- **۲۰۲۶-۱۱-۲۵ (۱۴۰۵/۰۹/۰۴ — ثبت پیشرفت، ممیزی تمپلیت مستر شهرستان، بازنویسی و لینکسازی ۴ لایهٔ استان تهران؛ نشست بسته شد):** شاخهٔ `arena/37309193-s-a-1`. نخست رکوردهای عقبمانده همگام شد: شغل `20261124-tehran-attraction-featured-apply` (`ok: true`, `23:50 UTC` روز قبل) با `photos-import` بیخطا و ۱۸ `featured-photo-set`، ممیزی نهایی `has_featured=32 / suppressed=24 / no_featured=0` یعنی **تصاویر ۱۸ جاذبهٔ خوشهٔ تهران کامل شد** (یادداشت کهنهٔ «هیچ batch اجرا نشد» اصلاح گردید)؛ همچنین ۱۰ پیشنویس محلی جاذبهٔ خراسان رضوی و شغل بدون نتیجهٔ `20261124-razavi-khorasan-cluster-publish` بهعنوان «آمادهٔ شروع، اجرا نشده» ثبت شد. سپس ابزارهای `tools/wp-agent/cluster_ops.py` و `build_pakdasht.py` ساخته شد: **مقالهٔ مادر تازهٔ #60 پاکدشت (`221`, ۱۵۸۹ واژه)** از شواهد ازپیشتأییدشدهٔ مخزن (`county-experiences.php`, `registry/live-articles.json`, `region-facts.php`) بدون پژوهش وب تازه، اصلاح بستهٔ SEO هشت شهرستان (عنوان <۶۰ و توضیح ۱۴۰–۱۵۵ کاراکتر)، افزودن `sa_province_id` به اسلامشهر، گسترش سه صفحهٔ زیر بودجهٔ واژه (شهریار/ورامین/فیروزکوه)، و نرمالسازی لینکهای داخلی طبق §۵ سند مستر (استان ↔ شهرستان، شهرستان ↔ جاذبه، جاذبه ↔ شهرستان، جاذبه ↔ جاذبهٔ هممسیر؛ `_self`، یک لینک به هر مقصد، انکر طبیعی). خروجی `outbox/20261125-tehran-cluster-v6/` = ۲۷ صفحه/۵۶ فایل؛ ممیزی `tools/wp-agent/results/20261125-cluster-template-audit.json` و `docs/live-site/cluster-template-audit-2026-11-25.md`: **پیش از نشست ۲۴ فایل/۳۸ ایراد ← پس از نشست ۲۷ از ۲۷ سالم**؛ `fa_lint` ۰ مسئله و `check_template.py guard` = `8/8`. `topic_clusters_100.json` از حالت «همه `todo`» به `6 done` خوشه + `18 done` شاخه + `2 draft_local` همگام شد؛ `hot.md`, `roadmap.md`, `stack.md`, `session/current.md`, `.agent/{STATUS,ROADMAP}.md` و `docs/live-site/topic-cluster-roadmap.md` بهروز شدند؛ دو تصمیم (تفاوت سند مستر/کد، قفل انتشار) و یک آموزش/باگ در `decisions.md`, `learnings.md`, `bugs.md` ثبت گردید. سند `docs/live-site/HANDOFF-2026-11-25.md` **پایان عملیات تهران (مخزنی) و آغاز عملیات استان ۲ خراسان رضوی** را اعلام کرد. طبق `.agent/RULES.md` (runner fail-closed) **هیچ نوشتن زندهای، job اجراشده یا PR انجام نشد**؛ شمارندهٔ استان همچنان `0 / 31` و خوشهها `6 / 100` است. عبارت پایانی «شهر شوم» در همان نشست بعداً توسط مالک به «شهر سوم = اصفهان» تصحیح شد؛ یادداشت تصحیح در سطر بعد ثبت گردید.
- **۲۰۲۶-۱۱-۲۵ (تصحیح همان نشست — خوانش «شهر سوم» و ترتیب رودمپ):** مالک تصریح کرد «اصفهان شماره 3 بود با 7 شاخه جاذبه… اولی تهران بود و 8 شاخه و دوم مشهد بود 7 شاخه جاذبه». تفسیر اشتباه «شهر شوم ← شوش / خوزستان» از `.memory/wiki/{hot,roadmap,session/current}.md`، `.agent/{STATUS,ROADMAP}.md`، `docs/live-site/HANDOFF-2026-11-25.md` و `docs/live-site/topic-cluster-roadmap.md` حذف شد. ترتیب قفلشده از `tools/wp-agent/topic_clusters_100.json`: **#1 تهران ۸ شاخه (استان ۱ `43`)** ⬅️ **#2 مشهد ۷ شاخه (استان ۲ `50`)** ⬅️ **#3 اصفهان ۷ شاخه (استان ۳ `35`)**؛ استان ۳ = ۶ خوشه / ۱۵ شاخه با هاب `35`. گارد تازهٔ `test_memory_protocol.py::test_first_three_clusters_and_province_order` مانع تکرار این خطا در CI شد. هیچ انتشار زندهای و هیچ تغییر ترتیب ۳۱ استانی رخ نداد؛ اصفهان «شهر سوم / در نوبت» است، نه «عملیات شروعشده».
- **۲۰۲۶-۱۱-۲۵ (پاسخ به «مگه این لیست رو نداری توی حافظه؟» — درخت کامل به `.memory/` منتقل شد):** مالک متن کامل راهبرد «روش دوم / انتشار خوشهای» و فهرست درختی ۱۰۰ شهرستان / ۲۳۹ شاخهٔ جاذبه را بازفرستاد. راستیآزمایی شد که همان لیست از پیش در `tools/wp-agent/topic_clusters_100.json` (`100` خوشه، `239` شاخه، صفرشاخهها `[35,58,60,75,80]`) و `docs/live-site/topic-cluster-roadmap.md` وجود دارد و راهبرد در `DEC-20261124-01` + `.agent/RULES.md` §دامنه مصوب است؛ اشکال این بود که `.memory/` فقط به آن ارجاع میداد. اینک `.memory/wiki/cluster-tree.md` با همان JSON تولید شد (شامل `#1 تهران 8` / `#2 مشهد 7` / `#3 اصفهان 7`، قانون خوشه، Topical Authority و قانون شهرهای بدون شاخه) و `test_memory_protocol.py` وجود ۱۰۰ رتبه، ۲۳۹ عنوان و ۵ تمرکز صفرشاخه را در CI قفل کرد. `hot.md`, `roadmap.md`, `session/current.md`, `.agent/STATUS.md`, `HANDOFF-2026-11-25.md` و `topic-cluster-roadmap.md` به فایل تازه ارجاع دادند. **هیچ ترتیب، وضعیت خوشه یا انتشار زندهای تغییر نکرد.**
- **۲۰۲۶-۱۱-۲۴ (۱۴۰۵/۰۹/۰۳ — ممیزی تصویر شاخص جاذبه‌ها، تحویل فهرست به مالک و تحلیل noindex؛ نشست بسته شد):** شغل فقط‌خواندنی `20261124-attraction-featured-audit` (PR `#174`) تأیید کرد: از ۵۶ جاذبهٔ منتشرشده ۱۴ تا تصویر شاخص دارند، ۲۴ تا توسط مالک مخفی شده و **۱۸ جاذبهٔ خوشهٔ تهران (5468 تا 5519) بدون تصویر شاخص‌اند**؛ فهرست شناسه/نامک/عنوان فارسی + نام انگلیسی هر ۱۸ تا مستقیم به مالک تحویل شد و مالک تصمیم گرفت جست‌وجو/دانلود/جایگذاری تصاویر مجوزدار را خودش انجام دهد (هیچ batch وارداتی نوشته یا اجرا نشد؛ مسیر `tools/photos` + `photos-import` فقط بازبینی شد). سپس تحلیل زندهٔ `index-gate` از `results/20261124-thin-gate-verify.json`: **۱۳۰ noindex = ۳۳ صفحه زیر ۷۰۰ واژه (۱۷ `low_depth` + ۱۶ `no_places`) + ۹۷ صفحهٔ ≥۷۰۰ فقط `no_places`**؛ فهرست شماره‌گذاری‌شدهٔ ۳۳ تایی به مالک داده شد؛ تقاطع با `topic_clusters_100` و `season-priority-1405` نشان داد **هیچ‌کدام از ۳۳ تا پرجسجو نیستند**، اما **۸ شهرستان پرجسجو noindex** (بوشهر، مهران، بم، ماکو، بانه، مریوان، ترکمن، علی‌آباد کتول) همه با متن ≥۷۰۰ و فقط `no_places`‌اند — ارزان‌ترین برد: بوشهر با ثبتِ یک جای دیدنی. تأکید مالک: دستیار از این پس فقط روی متن مقالات تمرکز دارد. همهٔ کارها merge شد و `main` تمیز است (`5e3b5eb`، بدون PR باز).
- **۲۰۲۶-۱۱-۲۴ (۱۴۰۵/۰۹/۰۳ — دروازهٔ ۷۰۰ واژه تا استقرار زنده + ادامهٔ خوشهٔ تهران):** تصمیم قطعی مالک (آستانهٔ ۷۰۰ واژه، `noindex, follow`، بدون 410/301، بدون Disallow، خزش باز) در قالب `2.24.22` پیاده شد (`SA_COUNTY_MIN_INDEX_WORDS` در `inc/helpers.php`، زنجیرهٔ manual←thin_text←no_places←low_depth، تست‌های `tests/test-index-gate.php` با فیکسچرهای 720/695/700)؛ PR `#168` ادغام، ریلیز `sarzaminaryan-child-v2.24.22` منتشر، شغل‌های `20261124-theme-2.24.22-update` (run 45474497639) و `20261124-thin-gate-verify` (run 45476053933) با موفقیت اجرا شد: **۴۸۴ شهر = ۳۵۴ index / ۱۱۳ no_places / ۱۷ low_depth، صفر نقض زیر ۷۰۰، robots و سایت‌مپ راستی‌آزمایی شد**؛ نتیجه در سند طرح §۸ (PR `#170`) ثبت شد (تخمین registry ≈۲۰۴ باطل — آینده از `index-gate` زنده). سپس چرخهٔ خوشهٔ تهران ادامه یافت: شغل `v5` در ping شکست خورد (گذرا، نتیجه ثبت شد)، `v5b` (PR `#171/172`) کش را پاک و ۹ صفحهٔ تغییریافته (استان + تهران + ۵ شهرستان + ۲ جاذبه) را `200/h1=1/index` probe کرد؛ ۶ خوشه از ۸ خوشهٔ تهران و هر ۱۸ شاخه منتشر و به‌روز شد (`.memory/wiki/*` و `.agent/ROADMAP.md` به‌روز؛ شناسه‌های کهنه اصلاح شد). باقی‌مانده: اسلامشهر (219) و پاکدشت (221) سپس نهایی‌سازی استان.
- **۲۰۲۶-۱۱-۲۴ (۱۴۰۵/۰۹/۰۳ — یکپارچه‌سازی کامل سیستم خوشه‌ای، پرامپت‌ها، قالب `v2.24.20` و چرخهٔ اجرای استانی):** در شاخهٔ `arena/948ec92c-s-a-1` تمام ۶ فرمان معماری مالک در سند جامع `docs/live-site/CLUSTER-SYSTEM-MASTER.md` و نسخهٔ `2.24.20` قالب فرزند یکپارچه شد: (۱) ترکیب فرمول صفحه‌آرایی جدید شهرستان با `single-city.php` با اولویت چیدمان جدید (مسیر صفحه + تاریخ به‌روزرسانی ⬅️ `H1` + باکس `TL;DR` + تصویر شاخص واقعی WebP با ابعاد صریح و بدون SVG خام ⬅️ همسایه‌ها و شناسنامه با ردیف تقسیمات کشوری ⬅️ راهنمای جامع و نقشه ⬅️ آب‌وهوای ۴ فصل ⬅️ جاذبه‌ها و گالری مجوزدار)؛ (۲) بازآرایی `single-attraction.php` با قرار دادن «کارت اطلاعات سریع بازدید» بلافاصله زیر تصویر شاخص، ستون متنی `76ch` و کارت‌های هم‌مسیر `sa-stretched-link`؛ (۳) افزودن تبصرهٔ ظریف سرشماری رسمی ۱۳۹۵ (`sa_2026_census_note`) در `single-city.php` و `single-province.php` و کریدیت بسیار ظریف و کوچک طوسی (`#6B7280`, `.sa-license-credit`) زیر تصاویر مجوزدار + پشتیبانی نقشهٔ تعاملی بدون قفل اسکرول موبایل در `city` و `attraction` (`inc/county-map.php`)؛ (۴) افزودن مسیر نگهبان‌دار `sa_agent_publish_draft` (`POST /sa-agent/v1/post/<id>/publish` و `wp_agent.py publish-draft`) برای چرخهٔ «پیش‌نویس خوشه ⬅️ انتشار هم‌زمان خوشه ⬅️ نهایی‌سازی استان»؛ (۵) ثبت ۳ تصمیم ویژه (`#10 کیش` ⬅️ `/city/kish/`, `#30 بوشهر` ⬅️ `/city/bushehr/` `201`, `#41 یاسوج` ⬅️ `/city/boyer-ahmad/` `430`) و صف اجرایی ۳۱ استان در `topic_clusters_100.json` و `topic-cluster-roadmap.md`.
- **۲۰۲۶-۱۱-۲۴ (۱۴۰۵/۰۹/۰۳ — تصویب استراتژی انتشار خوشه‌ای ۱۰۰ شهرستان + الزامی‌شدن ثبت حافظهٔ پایان نشست):** در شاخهٔ `arena/948ec92c-s-a-1` نقشهٔ راه جدید مالک (**Topic Cluster Strategy**: ۱۰۰ شهرستان پرجستجو + ۲۳۹ شاخهٔ جاذبهٔ پرجستجو با لینک‌سازی داخلی دوطرفه و تمرکز ویژه روی ۵ شهر بدون شاخه) در `docs/live-site/topic-cluster-roadmap.md`، `tools/wp-agent/topic_clusters_100.json` و `.memory/wiki/roadmap.md` ثبت شد؛ قانون اجباری ثبت پیشرفت کار در `.memory/` در پایان هر نشست در تمام اسناد ورودی ایجنت (`AGENTS.md`, `.agent/RULES.md`, `CLAUDE.md`, `AGENT_RULES.md`) یکپارچه شد؛ گارد رگرسیون `tools/wp-agent/test_memory_protocol.py` به CI افزوده شد و باگ ایزوله‌نبودن `test_county_run.py` برطرف گردید.
- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۳ — همگام‌سازی رویدادهای `PR #137` تا `PR #151`):** انتشار نسخهٔ `2.24.19` قالب فرزند و بازسازی ۱۴ استان پایانی (تکمیل **۳۱ از ۳۱ استان** روی سایت زنده در کار `20261123-06`)؛ آزادسازی نمایش تصاویر شاخص در سراسر سایت به‌جز `/province/` و `/city/` و تأیید سلامت با `featured-audit` (`20261123-09` و `11`)؛ بازسازی و انتشار زندهٔ ۵ شهرستان با قالب `v3` (`اهواز 271`، `خرم‌آباد 514`، `دشت آزادگان 283`، `بندر ماهشهر 278`، `کرخه 593`) و ثبت پیش‌نویس‌های محلی ۱۷ شهرستان خوزستان برای بازبینی در `PR #151`.
- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۲ — فاز ۱ رفع باگ‌های بوشهر و اصفهان):** در شاخهٔ `arena/a2d1e561-s-a-1` نسخهٔ `2.24.18` قالب فرزند تدوین شد: رفع باگ مرز نیم‌فاصله در `sa_autolink_fragment()` (`inc/internal-links.php`) تا «شهرستان کوهپایه‌ای جم» در بوشهر به `/city/kuhpayeh/` پیوند نخورد، به‌روزرسانی `county_count` اصفهان از `28` به `29` در `data/province-profiles.json` و افزودن `meymeh-vazvan` به `data/region-facts.php`، افزودن تست‌های رگرسیون در `tests/test-internal-links.php` و `tests/test-province-county-links.php` و ایجاد جاب `tools/wp-agent/jobs/20261123-04-theme-22418-zwnj-isfahan-count.json`.
- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۲):** ادغام PR `#135` در `main` (`bc426f1`) و اجرای موفق جاب تجمیعی `20261123-03-provinces-batch-12-rebuild.json` (`wp-agent` run `45102324636`, کامیت نتیجه `6a66322`, کدهای پشتیبان `5393..5415`) با راستی‌آزمایی زندهٔ همهٔ ۱۲ استان (`?sa_verify=28`).
- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۲):** ادغام PR `#134` در `main` (`1cd9092`, گیت `45099207145`) و اجرای موفق جاب `20261123-02` بازسازی استان البرز (`wp_id=37`, `backup_id=5391`, اجرای `45099712805`, کامیت نتیجه `6f4a3e3`) همراه راستی‌آزمایی زندهٔ `/province/alborz/?sa_verify=27`؛ سپس در شاخهٔ `arena/a3de905b-s-a-1`، ۱۲ جاب منفرد `03` تا `14` در جاب واحد `20261123-03-provinces-batch-12-rebuild.json` تجمیع شدند تا با یک `wp-agent.yml` هر ۱۲ استان باقی‌مانده منتشر شوند.
- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۲):** بازسازی کامل ۱۳ استان (`37` البرز، `47` خراسان جنوبی، `41` بوشهر، `257` خوزستان، `259` سمنان، `35` اصفهان، `45` چهارمحال و بختیاری، `265` قزوین، `52` خراسان شمالی، `33` اردبیل، `261` سیستان و بلوچستان، `31` آذربایجان غربی و `412` گلستان) در شاخهٔ `arena/be31ae89-s-a-1` (جاب‌های `20261123-02` تا `20261123-14`): الگوی ۱۰ بخشی یکپارچه، پوشش تراز جمعیتی تمام شهرستان‌های فعلی و تفکیک‌شدهٔ ۱۳۹۷–۱۴۰۳ بر پایهٔ سرشماری ۱۳۹۵، محافظت `.sa-autolink-off` برای نام استان‌های هم‌مرز و شهرستان‌ها، پیوند مستقیم جاذبه‌های زنده، ۵ پرسش پرتکرار و ۷ منبع یکتای `200 OK` برای هر استان؛ پاک‌سازی کامل یادداشت جاب‌ها و عبور تمام ۳۹ فایل خروجی از `fa_lint.py --spacing` و `test_wp_agent_jobs.py`.
- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۲):** ادغام PR مربوط به نسخهٔ `2.24.17` قالب فرزند (`c75e4e0` روی `main`) و اجرای موفق جاب `20261123-01-theme-22417-card-anchor-text.json` (`wp-agent` run `45095302150`) همراه راستی‌آزمایی زندهٔ `.sa-card-linked` / `.sa-stretched-link`.

- **۲۰۲۶-۱۱-۲۳ (۱۴۰۵/۰۹/۰۲):** اصلاح انکر تکست کارت‌های لینک‌دار در نسخهٔ `2.24.17` قالب فرزند (شاخهٔ `arena/d4d14c45-s-a-1`): تبدیل کارت‌های شهرستان در `single-province.php`، کارت‌های شهرستان‌های هم‌استانی در `single-city.php` و کارت‌های استان/تازه‌ترین‌ها در `front-page.php` به `<article class="sa-card-linked">` با `<a class="sa-stretched-link">` صرفاً روی عنوان و پوشش کلیک‌پذیر کل کارت با `::after` در `assets/css/child.css`، افزودن گاردهای بخش ۶ در `tests/test-design-2026.php` و ایجاد جاب `20261123-01-theme-22417-card-anchor-text.json`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۲):** ادغام PR `#132` و اجرای موفق جاب `20261122-21` بازسازی استان کردستان (`wp_id=393`, run `45092748328`, `e278249`) همراه با راستی‌آزمایی زندهٔ `/province/kurdistan/`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۲):** بازسازی صفحهٔ استان کردستان (`393`) با الگوی ۱۰ بخشی لرستان، همدان و زنجان در شاخهٔ `arena/7b589faf-s-a-1`: جایگزینی بخش‌ها و جدول‌های تکراری، پاورقی‌های شکسته و لینک اشتباه اصفهان با ۱۰ بخش استاندارد، نثر سه‌بندی ۱۰ شهرستان (`۱٬۶۰۳٬۰۱۱` نفر سرشماری ۱۳۹۵) با `sa-autolink-off`، محافظت `sa-autolink-off` برای ۴ استان هم‌مرز، ۵ آکاردئون FAQ و ۷ منبع مستقیم `200 OK` (`whc.unesco.org` پرونده‌های `1647` و `6193`، `unesco.ir`، ایرانیکا، CGIE، استانداری کردستان، ویزیت ایران) و جاب `20261122-21-province-kurdistan-rebuild.json`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۲):** ادغام PR `#131` (`30b089b`) و اجرای موفق جاب `20261122-20` بازسازی استان زنجان (`wp_id=54`, `backup_id=5385`, run `45085657888`, `8c00634`) همراه با راستی‌آزمایی زندهٔ `/province/zanjan/`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۱):** بازسازی صفحهٔ استان زنجان (`54`) با الگوی ۱۰ بخشی لرستان و همدان در شاخهٔ `arena/199b4d7d-s-a-1`: جایگزینی ۴۱ تیتر شلوغ، ۴٬۲۲۷ کلمه و ۱۵۲ پاورقی با ۱۰ بخش کوتاه، نثر سه‌بندی ۸ شهرستان (`۱٬۰۵۷٬۴۶۱` نفر سرشماری ۱۳۹۵) با `sa-autolink-off`، حفاظت `sa-autolink-off` برای ۷ استان هم‌مرز، ۵ آکاردئون FAQ و ۷ منبع مستقیم `200 OK` (`whc.unesco.org` پرونده‌های `1188` و `6198`، بریتانیکا، ایرانیکا، CGIE، ویزیت ایران، مهر) و جاب `20261122-20-province-zanjan-rebuild.json`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۱):** ادغام PR `#130` (`d1061d2`) و اجرای موفق جاب `20261122-19` بازسازی استان همدان (`wp_id=628`, `backup_id=5383`, run `45082598383`, `5893c9d`) همراه با راستی‌آزمایی زندهٔ `/province/hamadan/`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۱):** بازسازی صفحهٔ استان همدان (`628`) بر پایهٔ فرمول ۱۰ بخشی لرستان در شاخهٔ `arena/76314a55-s-a-1`: رفع تناقض «۹ شهرستان» به «۱۰ شهرستان» (پس از تفکیک درگزین از رزن در اسفند ۱۳۹۷ و هم‌تراز با `province-profiles.json` و ۱۰ شهرستان منتشرشدهٔ سایت)، تدوین `hamadan-628.html` و `hamadan-628.meta.json` (۰ خطای `fa_lint.py`، نثر ۳بندی شهرستان‌ها با `sa-autolink-off`، محافظت ۶ استان هم‌مرز، پیوندهای راستی‌آزمایی‌شده شامل `/attraction/ali-sadr-cave-hamedan-guide/`، ۵ آکاردئون FAQ و ۷ منبع معتبر مستقیم `200 OK`) و ساخت جاب `20261122-19-province-hamadan-rebuild.json`.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۱):** ادغام PR `#129` (`8485e5a`)، انتشار ریلیز `v2.24.16` قالب فرزند و اجرای کامل جاب `20261122-18` لرستان (`782cb91`, `backup_id=5381`) همراه با راستی‌آزمایی زندهٔ `/province/lorestan/` و `/province/kermanshah/` (همه HTTP `200`).
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۱):** اصلاح صفحهٔ استان لرستان (`478`) و انتشار نسخهٔ `2.24.16` قالب فرزند: جایگزینی `remove_attribute('href')` در `sa_2026_relation_content()` با `sa_2026_unwrap_relation_links()`، حذف ۱۲ باکس تکراری شهرستان از بخش ۴ لرستان و جایگزینی با نثر جمعیت‌شناختی سه‌پهنه، حذف لینک‌های استان‌های هم‌مرز از متن با `sa-autolink-off`، حذف برچسب «لینک‌سازی افقی» در `single-province.php`، کوتاه‌سازی ۱۰ تیتر بخش و افزودن استایل `body.sa-2026` در `child.css` (خط زیرین خوانای فارسی با `text-underline-offset: 6px` و تیترهای تک‌خطی سبز روشن `#E7F5EC`)؛ همهٔ گاردهای آفلاین و `build-gates` (`45078857776`) سبز شد.
- **۲۰۲۶-۱۱-۲۲ (۱۴۰۵/۰۹/۰۱):** ایجاد ساختار حافظهٔ پایدار `.memory/` (`wiki/` و `session/current.md`) و تکمیل `AGENTS.md` با پروتکل شروع/پایان نشست، قانون ضد تکرار، الگوی باگ/آموزش، و الزامات فنی RTL/CWV/SEO؛ ثبت وضعیت پشتهٔ فعلی `sarzaminaryan-child` `2.24.15` در `stack.md`، الگوها/تصمیم‌ها/باگ‌ها/آموزش‌های مستند مخزن، و جستجوی هدفمند گیت‌هاب همراه ثبت ۵ مرجع کلیدی (`benchmarkstudios/barebones`, `gregsullivan/_tw`, `rastikerdar/vazirmatn`, `carlosuhart/seo-audit-skills`, `flyntwp/flynt`) در `github-refs.md`.
- **۲۰۲۶-۱۲-۰۶ (نشست چهارم — موج `w23` ساخته شد؛ ۲۷۵/۴۸۳):** در شاخهٔ `arena/fd9d9d79-s-a-1` بیست شهرستان `rask`…`siahkal` (ردیف‌های ۲۵۶–۲۷۵) ساخته و از هر چهار نگهبان آفلاین گذشتند (فیلتر ۲۰/۲۰ PASS، قالب ۲۰/۲۰، `fa_lint` ۰ ایراد، `prose_guard` ۲۰/۲۰؛ واژه‌ها ۱۳۹۱–۱۷۷۸). **دستاورد اصلی:** سنجهٔ تکرار ۸واژه‌ای بین‌صفحه‌ای از ۶۱۸ جمله در ۲۱۱ خوشه به صفر رسید و هیچ جفتی بالای ۴ نیست — با چهار پاس ابزار یکتاسازی (`w23_uniq.py` + `w23u_a/b/c/d.py`، حدود ۶۰۰ بازنویسی، هر کدام با `MISS`-sweep) و یکتاسازی آیتم‌های `people_list/economy_list/stay_list/food_list` که در بدنه رندر می‌شوند و شینگل می‌سازند. چهار درس تازه در `docs/live-site/RUNBOOK-w23-plus-2026-12-06.md` بخش ۱۷ ثبت شد: بازنویسی در سطح پاراگراف نه جمله؛ کوتیشن درون JSON با بک‌اسلش سه‌گانه؛ الگوی «در <شهر>،» سقف ۸٪ `prose_guard` را می‌شکند؛ کف واژه‌ها با بازنویسی افت می‌کند. ابزار تازه `tools/wp-agent/replace_src/wave_overlap.py` ساخته شد. پروندهٔ انتشار `tools/wp-agent/jobs/20261206-w23-publish.json` آماده است. `county-waves.json` به `w23.status=delivered` / `delivered=275` / مانده `208` رسید. هنوز هیچ نوشتن زنده‌ای اجرا نشده است.
- **۲۰۲۶-۱۲-۰۶ (نشست چهارم — انتشار زندهٔ `w23`؛ ۲۷۵/۴۸۳):** PR #376 (`3bde7df`) → `Build gates` روی `main` (`47654115168`) → اجرای `47654628523` کار `20261206-w23-publish.json`: ۲۰/۲۰ `status: publish` (راسک `1327` … سیاهکل `468`)، پشتیبان‌های `7400`–`7438`. **خطای واقعی:** در پروندهٔ انتشار گام‌های `cache-purge` و `probe` جا افتاده بود؛ افزودنشان (PR #377) بی‌اثر ماند چون `wp_agent.py` با `Result already exists; do not rerun the job` هر اجرای دوبارهٔ همان نام کار را رد می‌کند — پس کار جداگانهٔ `20261206-w23-verify.json` (PR #378) ساخته شد و در اجرای `47657136883` `cache-purge` ۲۰ شناسه + `probe` ۲۰/۲۰ `200` با `index, follow` و `h1=1` را تأیید کرد. ریلیز `county-wave-w23` با ۲۲ دارایی منتشر شد. شمار زنده **۲۷۵/۴۸۳**، مانده **۲۰۸**.
- **۲۰۲۶-۱۲-۰۶ (نشست چهارم، ادامه — ساخت و انتشار زندهٔ `w24`؛ ۲۹۵/۴۸۳):** بیست شهرستان تنکابن (`531`) تا شبستر (`113`)، ردیف‌های ۲۷۶–۲۹۵، از صفر ساخته شدند (`replace_src/w24_a.py` … `w24_h.py` + پرکردن‌های `w24_fill1..8.py`). هر چهار نگهبان آفلاین سبز: فیلتر ۲۰/۲۰ PASS، `check_template` ۲۰/۲۰، `fa_lint` ۰ ایراد، واژه‌ها ۱٬۳۷۶–۱٬۶۷۶. **کار اصلی این موج رسیدن به هم‌پوشانی صفر بود:** سنجهٔ `wave_overlap.py w24` در آغاز ۸۸ جفت بالای ۴ نشان می‌داد؛ سه لایه بازنویسی لازم شد — (۱) ابزار تازهٔ `replace_src/w24_unique.py` با دیکشنری `NEW{(slug, section, index)}` روی ۱۰۵ خط، (۲) بازنویسی متن‌هایی که سنجه نمی‌بیند (`modern`, `meta.sa_faq`, `meta.sa_cty_climate/language`) با پیمایش بازگشتی JSON، (۳) صیقل جمله‌های کوتاه `stay/people/food/economy` و چهار الگوی چرخشی برای جملهٔ جمعیت در `intro[1]` با حفظ پیوند استان. نتیجه: **۰ جفت بالای ۴**. انتشار: PR #382 (`0eeafb6`) → `Build gates` روی `main` (`47666320589`) → اجرای `47667260244` کار `20261206-w24-publish.json` (۲۳ گام): ۲۰/۲۰ `status: publish`، پشتیبان‌ها `7440`–`7478`، `cache-purge` ۲۰ شناسه، `probe` ۲۰/۲۰ `200`. کار جداگانهٔ `20261206-w24-verify.json` (PR #383 → `eaa24ed`، اجرای `47668883516`) همان ۲۰/۲۰ `200` را با `index, follow` و `h1=1` تأیید کرد. **دو درس عملیاتی تازه:** ورودی `job` در `wp-agent.yml` باید مسیر کامل `tools/wp-agent/jobs/<name>.json` باشد (اجرای `47666913036` با نام کوتاه رد شد)؛ و گام «Verify build gates» تا سبز شدن `build-gates.yml` روی SHA **مرج** انتشار را قفل می‌کند (اجراهای `47666339714` و `47668238735`). `county-waves.json` به `w24.status=delivered`، `delivered=295`، `remaining=188` رسید.
- **۲۰۲۶-۱۲-۱۲ (شب — نوبت ۲ درون‌ریزی شهرستان‌ها):** ۶ شهرستان گروه B (گتوند/رامشیر/اندیکا/هویزه/هندیجان/آغاجاری) با موتور `build_batch2.py`+`batch2_data.py` وصله و بسته‌بندی شدند؛ همه سبز (۱٬۰۲۲–۱٬۰۷۳ واژه)، کنترل شنگل ۵تایی بدنه بین ۲۲ مقاله (جدید+منتشره) به صفر رسید (۴ دور FINAL_FIX). `batch2-counties.zip` در پوشهٔ import-ready بارگذاری شد (`16yq4GO0lkckAEHyGQ4g2fPHmBIeOFALg`) — طبق قانون مالک فقط زیپ ترکیبی ارسال شد.
- ۲۰۲۶-۱۲-۱۲ — نوبت ۳ (۱۲ شهرستان بازسازی ساختاری نیمهٔ اول) ساخته و تحویل شد: همه سبز (۱٬۲۷۱–۱٬۴۲۷ واژه)، شنگل ۵تایی ۰/۰ در همهٔ جهات، `batch3-counties.zip` → `1dHScCTSSrRBpnDN8jPgZ4qvSjLWd2ryi`. ابزار: batch3_data.py/batch3_fix.py/build_batch3.py.
- ۲۰۲۶-۱۲-۱۲ (شب-۴) — نوبت‌های ۴ و ۵ و ۶ پیش‌تر تحویل شدند (batch4=`1vXyqFWdyUBgYBlzQTuFvNg6CpLMBPWkM`، batch5=`11mEjy80HsLn82p9tddMzQsTvAoBDn0n5`، batch6=`1X113w5FjAk_0TbgxE8k9_UZqPIjJeGfk`). نوبت ۷ (۱۴ شهر: rostam…sarvestan) هم ساخته و تحویل شد: همه سبز (BAD: 0؛ ۱٬۰۰۲–۱٬۰۱۴ واژه)، شنگل ۶تایی ۰/۰ (B7×corpus و B7×B7؛ حذف h2/h3 قالبی) در ۴ دور replace هدفمند، `batch7-counties.zip` → `1SMU9t_ErNIk00WJAX4chtphMgzOz6qvD` + ۱۴ زیپ تکی در پوشهٔ import-ready. ابزار: batch7_data*.py/batch7_extra.py/build_batch7.py/run_shingle7.py. بعدی: نوبت ۸ (۱۱ شهر: khoshab…pasargad).
- ۲۰۲۶-۱۲-۱۲ (پایان نشست) — به دستور مالک، «برگهٔ روش مو به موی نوبت ۸» نوشته شد: `docs/live-site/county-import-runbook-batch8.md` (گام ۱–۱۲ عین مسیر نوبت ۷ + جدول REG_POP آمادهٔ ۱۱ شهر + جدول دام‌های اثبات‌شده)؛ در SOP (`county-import-sop-remaining-101.md` تیک نوبت ۷ + اشاره‌گر نوبت ۸)، `SESSION-STATE.md` §۰ و `hot.md` گره خورد. نشست بعد نوبت ۸ (khoshab…pasargad) را مو به مو اجرا می‌کند.

- **نوبت ۸ تحویل شد (۲۰۲۶-۱۲-۱۳)** — ۱۱ شهرستان، [batch8-counties.zip](https://drive.google.com/file/d/1fOwbcQ_nn0_WiS7gZ5LndZVdCHE2cQip/view) و ۱۱ زیپ تکی در import-ready. آزمون PHP: ۱۱/۱۱؛ شنگل و امضای مشترک با نوبت‌های ۱–۷ و درون ۸: صفر. انتشار انجام نشد. بعدی: نوبت ۹؛ §۶.۹ سند تحویل.

### ۲۰۲۶-۱۲-۱۳ — فرزند GeneratePress ۲.۴۶.۳
[درس‌ها و وضعیت V01–V39](../../docs/live-site/gp-2.46.3.md) · [بستهٔ مستقل و قرارداد ZIP](../../tools/gp-release/README.md). کد و آزمون محلی با نصب روی دامنه یکی نیست؛ پس از تأیید سایت سراغ جاذبه‌ها بروید.

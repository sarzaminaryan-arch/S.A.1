# برنامهٔ اختصاصی جاذبه‌ها — قالب واحد و ۳ پایلوت (۲۰۲۶-۱۲-۱۴)

> **وضعیت:** فقط پژوهش، تصمیم‌گیری و ذخیرهٔ دانش. **هیچ تغییر سایت، قالب، محتوا، خروجی یا انتشاری انجام نشد.** این سند مرجع «از اینجا ادامه بده» برای نشست بعد است و جای [منشور](editorial-law.md) و [الگوی بازدید](visit-template.md) را نمی‌گیرد؛ مکمل آن‌هاست.

## ۱. تصمیم‌های مالک (دامنهٔ باریک‌شدهٔ این دور)

| موضوع | تصمیم مالک |
|---|---|
| نقشه | **شماتیک تمام‌خودکار**؛ مسیر سبز خودرو، مسیر پیادهٔ خط‌چین، نشان سایت، مقیاس تقریبی. ورودی‌ها: مقصد، پارکینگ، نزدیک‌ترین شهر و مختصات تأییدشده. **بدون ادعای مسیر دقیق** (نقشه «از کدام راه برویم؟» است نه مسیریاب). |
| خروجی دانلود نقشه | **SVG** (کنار تصویر، بیرون قاب — طبق منشور «دانلود آبی بیرون تصویر»). |
| دامنهٔ این دور | **قالب واحد + ۳ پایلوت** برای تأیید مالک؛ بعد از تأیید، گسترش به **۶۰** مقصد صف. هیچ انتشار زنده‌ای در این مرحله نیست. |
| امتیاز محورها | **یک نمرهٔ واحد در هر محور** از دادهٔ وب + خوانش تحریریه از نظرها؛ نه میانگین نمایشی چندسایتی، نه فرمول قابل مشاهده. |
| متن دلیل امتیاز | بدون نام بردن منبع: «پس از پژوهش از سطح اینترنت و نظرات مردم در سایت‌های مختلف…، به ترتیب این‌گونه گزارش شده». پنل سفر همین دلیل را **عیناً** چاپ می‌کند. |
| منابع | فقط در `report.sources`؛ پنل سفر فقط «منابع:» + ۴ برچسب اول را نشان می‌دهد و با «؛» می‌بُرد. متن نمایان بدون فرمول، نام سایت، شمارهٔ ارجاع؛ حداکثر ۴ نام منبع. |

## ۲. پایلوت‌ها (از `queue.csv`، تطبیق‌شده با `live.csv`)

| # | نامک | عنوان پیش‌نویس | شهرستان (شناسه) | استان (شناسه) | پیش‌نویس قدیمی |
|---|---|---|---|---|---|
| ۱ | `ahvaz-karun-riverfront` | رودخانه کارون و ساحلی اهواز؛ قلب تپندهٔ شهر | اهواز (۲۷۱) | خوزستان (۲۵۷) | `attraction-drafts/khuzestan/ahvaz-karun-riverfront.md` (۱۵۴ سطر؛ جملهٔ تکراری، «تجربهٔ میدانی من»، تیترهای «X؛ چرا؟»، مختصات قدیمی ۳۱٫۳۲۱۰/۴۸٫۶۶۸۰) |
| ۲ | `fandoqlu-forest-ardabil` | جنگل فندقلو اردبیل | نمین (۱۴۶) | اردبیل (۳۳) | `attraction-drafts/ardabil/fandoqlu-forest-ardabil.md` (۲۱۰ سطر) |
| ۳ | `shorabil-lake-ardabil` | دریاچهٔ شورابیل اردبیل | اردبیل (۱۴۱) | اردبیل (۳۳) | `attraction-drafts/ardabil/shorabil-lake-ardabil.md` (۱۹۰ سطر؛ ۱۸۰ هکتار، ۸–۲۴) |

- هر سه در `live.csv` نیستند و نامک‌شان با ۹۳ ردیف زندهٔ جاذبه‌ها تداخل ندارد (نامک‌های ممنوع زنده: `tabiat-bridge`, `khaju-bridge`, `veresk-bridge`, `chitgar-lake`, `gahar-lake-dorud`, `heyran-pass-astara`, `sheikh-safi-ardabil`, `hara-forest-qeshm`).
- `article-index.csv` (ممیزی ۲۰۲۶-۱۲-۱۳) نامک‌های زنده را تأیید می‌کند: `/province/ardabil/` = `33`، `/province/khuzestan/` = `257`، `/city/ardabil/` = `141`، `/city/namin/` = `146`، `/city/ahvaz/` = `271`.
- `schema.jsonld` قدیمی `tools/attraction-pipeline/out/<slug>/` مختصات تقریبی و تاریخ ۲۰۲۶-۱۱-۳۰ دارد؛ مرجع مختصات این برنامه بخش ۶ است.

## ۳. وضعیت قالب و مسیر فنی (بدون تغییر در این نشست)

- قالب فعال GP: **`sa-gp-child` 2.46.10** (مستقل از `sarzaminaryan-child`)؛ خروجی از `tools/gp-release/build.py` → `deliverables/sa-gp-child-2.46.10.zip` + `baselines/2.46.10.json` (۵۷۵ فایل). هر تغییر قالب فقط از مسیر `tools/gp-release/files/` + `theme.patch` و با ارتقای نسخه (`VERSION`، `functions.php`، `style.css`). `gp-release`/`visit-lab`/`attraction-lab` گیت‌های CI ندارند؛ هر گردش‌کار تازه باید `test_check_workflows_yaml.py` را پاس کند.
- قالب فرزند «سایت قدیم» (`sarzaminaryan-child`) با تست‌ها روی **2.46.1** قفل است؛ نسخه‌های GP جای دیگری‌اند. `test-visit.php` (مستقل، همه استاب) باید سبز بماند.
- مسیر انتشار بستهٔ جاذبه: ZIP با `article.json` (`schema: sa-trip-draft/1`), `content.html`, `cover.jpg`, `filter-report.json` → «سرزمین آریان ← ورود مقاله (ZIP)».
- حقایق تأییدشدهٔ `article-zip.php` که ساخت پایلوت‌ها باید رعایت کند:
  - `sa-trip-draft/1` فقط برای `attraction` در وضعیت **draft** و `_sa_visit_layout != original` پذیرفته می‌شود؛ پس روی پیش‌نویس موجود (نه منتشرشده) وارد شود.
  - `content_html` روی `<!--sa-trip-summary-->` می‌شکند و فقط `trim(parts[0])` را نگه می‌دارد؛ هر چیزی بعد از نشانگر دور ریخته می‌شود.
  - ثبت `_sa_trip_report` + `_sa_visit_layout=compact`؛ `filter-report.json` ≤ ۶۵۵۳۶ بایت؛ `sa_gp_trip_json` نیازمند `intro`/`method`/`date` غیرخالی، `sources` ۱–۵۰ با `[label, https-url]`، `scores` دقیقاً ۸ محور `sa_trip_axes` با مقدار ۱–۵، `reason`، `refs` عددی و اختیاری `note`.
  - `scores` در `sa-trip-draft/1`: `report.scores` دیکشنری ۸ محور → `[score, reason, refs]` (مانند `tools/visit-lab/jolfa.json`).
  - کاور: نیازمند `upload_files`، JPEG، ≤ ۱۲ مگاپیکسل، dedupe با `_sa_cover_sha256`.
  - متادیتای مجاز (whitelist): `seo{title,description,keyword,og_title,og_description,canonical,noindex}`، `sa_facts_checked` (تاریخ `YYYY-MM-DD`)، `sa_sources` (ردیف‌ها فقط `{title,org,url,date,accessed_on}` → «title | org | url | date»)، `sa_schema_sameas`، `sa_schema_contained_in`، `sa_google_map_url`، `sa_map_zoom`، `lat`/`lng`، `sa_faq` (حداقل ۳). نوع فیلدهای `sa_sanitize_field`: integer/number/url/boolean/time/date/textarea/list/sources/reference/متن.
  - `sa_gp_apply`: نیازمند `manage_options` + `edit_post`، snapshot، یک `wp_update_post`؛ HTML با **KSES** پاک‌سازی می‌شود.
- «شناسنامه» جاذبه (entities-config): `sa_english_name`, `sa_attraction_age`, `sa_attraction_area`, `sa_elevation`, `sa_access_level`, `sa_trail_note`, `sa_safety_note`, `sa_latitude`, `sa_longitude`, `sa_address`, `sa_opening_hours`, `sa_ticket_price`, `sa_visit_duration`, `sa_official_website`, `sa_last_verified_date`؛ روابط `sa_province_id`, `sa_city_id`, `sa_related_attraction_ids`؛ تاکسونومی‌ها `attraction_type`, `travel_season`؛ حداقل‌های محتوا: FAQ ۳، پیوند داخلی ۳، مختصات true، منابع ۰ (اما `sa_sources` برای گزارش امتیاز لازم است). `sa_map_url` = `sa_google_map_url` وگرنه URL جست‌وجوی مختصات.
- زنجیرهٔ اعتبار عکس: `sa_attraction_hero_media` → `sa_2026_attachment_credit_caption`؛ اگر `license === 'sa-archive'` خط اعتبار چاپ نمی‌شود؛ وگرنه «تصویر: author · label» لینک‌دار با `rel="license nofollow noopener"`. `sa_photo_allowed_hosts` فقط `upload.wikimedia.org` و `thumb.wikimedia.org` (https). مجوزهای مجاز شامل `sa-archive` («بایگانی سرزمین آریان (ارسالی مالک)»).
- قالب نمایش `visit-guide.php`: breadcrumb → (jolfa.svg فقط برای نامک `jolfa` بدون هیرو) → h1 → lead → hero → `dl.visit-facts` → هشدار → `a.visit-map` → `.sa-2026-prose` → «پرسش‌های مسافران» → `sa_trip_panel` → فوتر → «منبع تصویر شاخص» → `sa_sources_section`. پنل سفر ۸ کاشی و ۴۰ رادیو؛ `trip.js` در نبود `data-endpoint` حالت دمو دارد.
- `jolfa.svg` (viewBox `0 0 950 218`) رفرنس بصری نقشه؛ `trip-art.php` نمادهای `trip-land/tree/appeal/view/family/comfort/effort/risk/camp/history` را دارد.

## ۴. نقشهٔ شماتیک — ورودی‌ها و قواعد

- **قواعد:** فقط شماتیک؛ هندسه از فاصلهٔ خط راست/سمت بین لنگرهای تأییدشده (مقصد، پارکینگ، نزدیک‌ترین شهر/گره راه) ساخته می‌شود؛ مقیاس تقریبی با نوار فاصله؛ هیچ‌جا «مسیر دقیق» یا شمارهٔ راه/پمپ ادعا نمی‌شود؛ در صورت نبود پارکینگ تأییدشده، نشانهٔ پارکینگ ساخته نمی‌شود.
- **خروجی‌ها:** `map.svg` (برای دانلود، بیرون قاب تصویر) + نسخهٔ درون‌نما.
- **هشدار KSES:** `<svg>` درون `content_html` ممکن است در `wp_kses_post` نابود شود؛ راه امن: میزبانی فایل SVG در قالب (`assets/img/...`، الگوی موجود `SA_CHILD_URI.'assets/img/jolfa.svg'`) و ارجاع با `<img src="...">`، یا `a.visit-map` با URL فایل؛ پیش از قطعی‌شدن باید با php-wasm/تست کپی سنجیده شود.
- **سلکتور CSS:** در `trip.css`/پیش‌نمایش، `.sa-visit .sa-2026-prose a.visit-map` هست، ولی خروجی قالب (`visit-guide.php`) لینک نقشه را با کلاس دیگری می‌سازد (کاندید ۲.۴۶.۱۱). پیش از انتشار پایلوت در سایت باید هم‌تراز شود.

## ۵. امتیازدهی و متن

- هشت محور `sa_trip_axes`: `appeal` رضایت از بازدید، `view` زیبایی منظره، `family` مناسب خانواده، `comfort` امکانات رفاهی، `effort` سختی مسیر، `risk` میزان خطر، `camp` مناسب کمپ، `history` جذابیت تاریخی. در `effort` و `risk` **عدد بالاتر یعنی بدتر/احتیاط بیشتر** (`warn` در پنل).
- منشور: متن هر کارت یک دلیل عملی؛ مبنای پژوهشی از آرای واقعی سایت جدا؛ عدد ۱–۵ با `refs` به منابع گزارش (شماره‌گذاری ۱..N)؛ هیچ فرمول یا نام سایت در متن نمایان؛ حداکثر ۴ نام لینک‌دار منبع در انتهای صفحه (پنل خودش ۴ برچسب اول را با «؛» نشان می‌دهد).
- جملهٔ راهنمای دلیل: «پس از پژوهش از سطح اینترنت و نظرات مردم در سایت‌های مختلف…، به ترتیب این‌گونه گزارش شده» (بدون نام بردن منبع در متن دلیل).
- گزارش `jolfa.json` الگوی ساختار است: `{slug, city, province, title, lead, lead_refs, map, sections[[label, title, [[text, [refs]], ...], flags?]], report{date, intro, method, scores{}, sources[{label,url}], alt}}`. در پایلوت‌ها `intro` = «ارزیابی سرزمین آریان»، `method` = «عدد بالاتر یعنی احتیاط بیشتر».

## ۶. مختصات و لنگرهای تأییدشده (فقط Nominatim/OSM؛ Overpass در دسترس نیست)

**اهواز (کارون):** شهر اهواز ۳۱٫۳۲۳۱/۴۸٫۶۷۹۳؛ پل سفید way 158245943 → ۳۱٫۳۲۴۰۶/۴۸٫۶۷۵۱۶؛ پل سیاه → ۳۱٫۳۳۲۴۵/۴۸٫۶۸۱۵۱؛ پل هفتم → ۳۱٫۳۳۵۶۷/۴۸٫۶۸۶۹۹؛ پل طبیعت (Nature Bridge، پارک لاله) way 421621637 → ۳۱٫۳۵۲۷۵/۴۸٫۷۰۱۳۴؛ پارک جزیره → ۳۱٫۳۲۷۴/۴۸٫۶۷۵۲؛ پارک لاله → ۳۱٫۲۹۴۹۴/۴۸٫۷۲۵۶۹؛ بلوار ساحلی ۳۱٫۳۵۶۹۱/۴۸٫۶۹۸۷۵ و ۳۱٫۳۱۸۵۷/۴۸٫۶۷۷۵۱؛ ساحلی غربی کیانپارس ۳۱٫۳۴۱۸/۴۸٫۶۹۰۵؛ امانیه ۳۱٫۳۱۴۳/۴۸٫۶۶۸۶؛ کمپ ساحلی ۳۱٫۳۴۷۷/۴۸٫۶۹۵۱؛ اسکله ۳۱٫۳۵۰۵۴۴/۴۸٫۶۹۹۴۶۲. **پارکینگ‌های ساحلی (Nominatim):** اول ۳۱٫۳۳۷۶۵/۴۸٫۶۸۶۶۹ · دوم ۳۱٫۳۳۹۷۳/۴۸٫۶۸۹۲۰ · سوم ۳۱٫۳۴۵۴۹/۴۸٫۶۹۳۷۹ · چهارم ۳۱٫۳۴۹۷۷/۴۸٫۶۹۶۸۳ (بلوار ساحلی غربی) · شهدا ۳۱٫۳۲۳۷۱/۴۸٫۶۷۸۲۷. balad پارک ساحلی کیانپارس ۴٫۰ (۱۱ نظر).

**شورابیل:** دریاچه way 23098666 → ۳۸٫۲۱۲۵۶/۴۸٫۲۸۱۹۸ (bbox ۳۸٫۲۰۶۱–۳۸٫۲۱۹۲، ۴۸٫۲۶۹۹–۴۸٫۲۹۴۵)؛ پارکینگ ۳۸٫۲۱۹۴۰/۴۸٫۲۹۲۲۳.

**فندقلو:** پارک جنگلی فندقلو relation 9709958 → ۳۸٫۳۹۵۷۳/۴۸٫۵۵۷۵۴ (bbox ۳۸٫۳۴۳۲–۳۸٫۴۵۰۰، ۴۸٫۵۲۵۳–۴۸٫۶۱۳۰)؛ جنگل فندقلو (locality) ۳۸٫۳۹۲۹۰/۴۸٫۵۵۲۱۸؛ جاده تله‌کابین فندقلو ۳۸٫۴۱۰۸۷/۴۸٫۵۶۹۴۱؛ خانقاه–فندقلو ۳۸٫۳۹۵۰۳/۴۸٫۵۳۲۶۰؛ شهر نمین ۳۸٫۴۲۴۰/۴۸٫۴۸۴۰؛ آرپاتپه ۳۸٫۳۸۷۳/۴۸٫۵۱۵۸؛ خانقاه سفلی ۳۸٫۴۰۱۶/۴۸٫۵۰۸۹؛ تله‌کابین حیران (gondola) way 447684919 → ۳۸٫۴۱۷۳۵/۴۸٫۵۷۷۲۵ (شهرستان آستارا). **پارکینگ فندقلو در OSM ثبت نیست** (پرس‌وجوی bounded «پارکینگ» در کادر ۴۸٫۴۵–۴۸٫۶۳ / ۳۸٫۳۵–۳۸٫۴۴ خالی بود). «فندقلو» بدون کادر محدود به روستای شهرستان میانه می‌افتد — همیشه `viewbox`+`bounded=1`.

**نکات مسیر (برای متن):** اهواز ۳۱٫۳۲ متر ارتفاع؛ فندقلو ~۱۸۵۰ متر، ۳۰ کیلومتر شرق اردبیل، ۱۰ کیلومتر جنوب نمین، از خانقاه سفلی ~۵ کیلومتر تا پارکینگ (علی‌بابا) / از آرپاتپه ~۴ کیلومتر سمت چپ (کجارو)؛ فندقلو بزرگ و کوچک ~۷۰۰ متر فاصله؛ کوه سنگر ۲۱۲۰ متر؛ تله‌کابین حیران ۱۷۵۲ متر، اختلاف ~۵۰۰ متر، ۳۳ کابین، ۱۳۵۰ نفر/ساعت، ۶ متر/ثانیه، ساخت ۱۳۹۰؛ شورابیل ~۲ کیلومتر جنوب‌شرق اردبیل در جادهٔ اردبیل–خلخال، ۱۸۰ هکتار، تنها دریاچهٔ طبیعی درون‌شهری ایران، گاهی یخ می‌بندد؛ زیپ‌لاین شورابیل ۱۳۹۷، ۴۷۵ متر یک‌طرفه (~۹۶۰ رفت‌وبرگشت طبق یک منبع؛ تعارض ۹۲۰/۵۰۰)، ۶ متر/ثانیه.

## ۷. کاور و مجوز عکس‌ها

| پایلوت | وضعیت کاور | گزینه‌های تأییدشده |
|---|---|---|
| شورابیل | **آماده** | `image-search/shorabil-lake-panorama-…-1.jpg` ۴۹۲۸×۳۲۶۴ = Commons `File:Ardabil - Shourabil Lake - panoramio.jpg`، Alireza Javaheri، **CC BY 3.0** (تأیید API، panoramio 105158580). موارد دیگر: `File:Shorabil Lake View.jpg` ۴۱۲۸×۲۳۲۲، MAF70، **CC BY-SA 4.0**؛ `File:Shorabil-Lake-Panorama.jpg` ۱۱۱۵۲×۱۶۳۲، Hosseinronaghi، CC BY-SA 4.0 (پانورامای بسیار پهن؛ برش ۴:۳ بخش زیادی را می‌بُرد)؛ `File:Shourabil lake.jpg` ۳۰۹۶×۲۳۲۲، Amir، CC BY-SA 4.0. |
| فندقلو | **نیاز به انتخاب/فایل مالک** | `File:Fandoghlu, Namin, Iran Panorama.JPG` ۱۲۴۷۲×۲۷۷۰، Arashk rp2، CC BY-SA 3.0 (پانورامای بسیار پهن؛ برش ۴:۳ بیشتر قاب را می‌بُرد). گزینه‌های تازه: `File:Ardebil.jpg` ۴۰۳۲×۳۰۲۴، IranMinaEbrahimi، **CC BY-SA 4.0** (توضیح «Fandogh Lou Jungle, Ardabil, Iran»)؛ سری `File:Autumn in the Namin Forest 1–12 (Mehr, 2025).jpg` ۱۲۸۰×۸۵۳، Mohammad Dashti، **CC BY 4.0** (گالری mehrnews 6689093). توجه: `image-search/fandoghlu-namin-…-ara-1.jpg` در واقع عکس دریاچه/افق شهر در غروب است (برچسب نادرست) و `results-1..5` از اسپلی/تبناک بدون مجوزند. |
| کارون | **باز — کاور تأییدشده با ابعاد کافی نیست** | `File:Karun River hosting migratory birds 01.jpg` ۱۰۰۰×۶۶۷، Mehdi Pedramkhoo، **CC BY 4.0** (کاندید ≈ `image-search/karun-river-hosting-migratory-birds-ahva-2.jpg` ۱۰۰۰×۶۶۷ ۱۵۱٬۹۱۶ بایت)؛ `File:Karun 20190216 15.jpg` ۱۰۰۰×۶۶۲، Fatemeh Rahimavian، CC BY 4.0. هیچ فایل ۱۲۸۰+ کارون پیدا نشد؛ تصاویر mehrnews/tehrantimes/kojaro بدون مجوز آزادند (فقط ۶۲۰×۴۶۵). گزینه‌ها: فایل مالک با `sa-archive`، یا گردش‌کار دانلود اصل Commons (اسکریپت `tools/photos/review_originals.py` هست ولی گردش‌کار GitHub آن پیدا نشد)، یا همان ۱۰۰۰×۶۶۷ با کیفیت پایین‌تر. |

- قرارداد `tools/photos/import_photos.py`: `city_id`, `place`, `kind` (`heritage|fun|nature|modern`), `url` یا `file` ≤۳ مگابایت، `author` اجباری، `license` از فهرست مجاز یا `sa-archive`، `license_url`, `source_page`, `alt`, `note`, `points`, `highlight`, `tag`؛ تبدیل محلی ۴:۳ → ۸۰۰×۶۰۰ Lanczos → WebP کیفیت ۸۴ → تا ۶۰ نسخه ≤۹۹٬۰۰۰ بایت.
- منیفست‌های موجود `tools/photos/20261127-attractions-featured-{b,d}.json`: فندقلو `Fandoghlu,_Namin,_Iran_Panorama.JPG` (Arashk rp2، CC BY-SA 3.0)؛ شورابیل `Shorabil-Lake-Panorama.jpg` (Hosseinronaghi، CC BY-SA 4.0)؛ پل‌های سفید/سیاه `Pol_Sefid_8.JPG` (درفش کاویانی، CC BY-SA 3.0)؛ **برای `ahvaz-karun-riverfront` هیچ ردیفی نیست**.

## ۸. تعارض‌های عددی (فقط محافظه‌کارانه نقل شوند)

عمق شورابیل ۱۱–۱۵ / ۴–۱۸ / ~۳۰ متر — مساحت ۱۰۸ / ۱۸۰ هکتار؛ پل سیاه ۱۰۵۰ / 1150 متر (ثبتشده ۱۳۰۸، ۵۲ پایه، ۲ خط ریل + پیاده‌رو)؛ پل سفید ۵۰۱٫۲×۹٫۸×۱۳ متر، دهانه‌های ۱۳۶/۱۳۰، گشایش ۱۵ آبان ۱۳۱۵، ثبت ۲۴۹۳، یک‌طرفه (فلکه شهدا → بیمارستان رازی)؛ پل طبیعت ۵۰۰×۵ متر، گشایش ۲۰ اسفند ۱۳۹۲، ۳۰ میلیارد تومان، لاله ↔ ساحلی کیانپارس، ۲۴ ساعته؛ مساحت فندقلو ۸۵ / ۴۰۰۰ / ۱۶۰۰۰ / ۴۰۶۲ (جنگل ۱۱۰۸) هکتار؛ تله‌کابین حیران ایستگاه بالا ۱۷۲۰ / ۱۷۳۰ متر؛ سال‌های گشایش ۱۳۹۰ و زیپ‌لاین ۱۳۹۷؛ فاصلهٔ زیپ‌لاین ۹۲۰ / ۹۶۰ / ۵۰۰ متر؛ شمار نظرات/امتیازهای مردمی در منابع مختلف متفاوت است (بالاد ۴٫۶ از ۸۰ برای فندقلو، ۴٫۸ از ۱۶ برای مشه سویی؛ کارناوال ۴٫۳ فندقلو و ۴٫۴/۳٫۸ شورابیل). هر عدد با مبدأ و بدون جمع‌زدن منابع متناقض بیاید.

## ۹. یافته‌های محیطی و ابزاری (برای نشست بعد)

- **PHP:** نصب PHP ممکن نیست (apt مسدود؛ shivammathur curl rc=35؛ static-php-cli فقط ابزار بیلد). راه‌حل اثبات‌شده: `@php-wasm/node@3.1.54` + `@php-wasm/universal` + `@resvg/resvg-js@2.6.2` در `/tmp/maptest` (غیرماندگار؛ هر نشست نصب شود)؛ `loadNodeRuntime('8.3',{emscriptenOptions:{processId:1}})`، خروج با `process.exit(out.exitCode)`؛ **در wasm از `STDERR` استفاده نشود**؛ `PHP_SAPI === 'wasm'`.
- **باگ گارد SAPI:** `tools/visit-lab/preview.php` با `if ('cli' !== PHP_SAPI) exit;` زیر php-wasm بی‌صدا ۰ بایت و rc=0 می‌دهد. رفع: پذیرش `cli` و `wasm` یا هارنس مستقل. (`/tmp/dbg.php` اثبات کرد: خروجی درست ۱۳٬۴۵۷ بایت، ۴۰ رادیو.)
- **کتابخانه‌های پایتون:** `pip install --break-system-packages pillow uharfbuzz fonttools`؛ نصب‌ها ماندگار نیستند؛ فونت Vazirmatn فقط در قالب والد (`sarzaminaryan/assets/fonts/fa`، woff2)؛ resvg به `fontFiles` صریح نیاز دارد؛ ImageMagick نمی‌تواند SVG را رستر کند.
- **شبکه:** `curl` مستقیم به `upload.wikimedia.org` / `commons.wikimedia.org` از سندباکس شکست می‌خورد (rc=35/000)؛ **API ویکی‌انبار فقط با `fetch_page`** کار می‌کند (`action=query&titles=File:…&prop=imageinfo&iiprop=url|extmetadata|size`). `image_search` نمی‌تواند نام دقیق فایل را هدف بگیرد (۴ بار «No images found») ولی گاهی فایل کامل Commons را برمی‌گرداند (مثل عکس شورابیل).
- **Overpass API در دسترس نیست:** overpass-api.de («Failed to fetch page»)، overpass.kumi.systems و overpass.private.coffee (خطای OSM3S). فقط Nominatim (`search?format=jsonv2&viewbox=…&bounded=1`) و `lookup` با `osm_ids=W…`. پرس‌وجوهای خالی/غلط: «پارکینگ دولت اهواز»، «Ahvaz bridge Karun»، «پارک صفویه»، «پارکینگ فندقلو»، `parking Shorabil`، «فندقلو» بدون کادر.
- **fa_lint / prose_guard:** `fa_lint.py` (CLI، `--text`، `--fix`) سخت‌گیرتر از prose_guard است: `LATIN_TOKEN_RE` در برابر فهرست مجاز کوچک → متن نمایان پایلوت‌ها عملاً بدون لاتین نوشته شود. ممنوع‌های `prose_guard` (STUB_RE: «انجام شود»، «بررسی شود»، «نامشخص»، TBD/TODO/Lorem؛ باقی‌ماندهٔ junk؛ `**bold**`؛ HTML خام؛ جدول و `|`) و phraseهای fa_lint («در این مقاله»، «لازم به ذکر است»، «به‌طور کلی»، «امیدوارم»، «بررسی شود»). `check()` روی متن نمایانِ سرهم‌شده اجرا شود.
- **محتوای HTML:** `<svg>` داخل `content_html` در معرض KSES است؛ `wp_kses_post` ممکن است آن را حذف/تغییر دهد — با php-wasm یا تست کپی بسنجید؛ راهنمای منشور: نقشه با نشان سایت، مسیر سبز، تفکیک پیاده و خودرو، دانلود آبی بیرون تصویر.
- **deliverables:** پوشهٔ `deliverables/` الان وجود ندارد؛ `*.zip` در `.gitignore` است؛ خروجی پایلوت‌ها طبق روال `tools/visit-lab` در `deliverables/` ساخته می‌شود ولی در گیت ذخیره نمی‌شود (یا سند/JSON متنی جای مناسبش).

## ۱۰. پرچم‌های باز

- (الف) فهرست مجاز متا حل شد (بخش ۳).
- (ب) `theme.patch` تمیز اعمال می‌شود (۱۹ فایل؛ جای‌نگهدارهای `"` اضافه از قبل در 2.46.10 هستند)؛ `header.php:152` و `front-page.php:131` سالم‌اند.
- (ج) `<svg>` درون `content_html` و KSES — آزمون نشده؛ راه امن `<img src="./img/x.svg">` یا دارایی قالب.
- (د) سلکتور `trip.css`: `.sa-visit .sa-2026-prose a.visit-map` با پیوند قالب هم‌خوان نیست → کاندید ۲.۴۶.۱۱.
- (ه) `sa_gp_plan` پیش از `<!--sa-trip-summary-->` فقط `trim(parts[0])` را نگه می‌دارد.
- (و) کاور: `upload_files`، JPEG ≤ ۱۲ مگاپیکسل، dedupe `_sa_cover_sha256`.
- (ز) کاور فندقلو/کارون هنوز انتخاب/فایل مالک ندارد (بخش ۷).

## ۱۱. گام‌های بعدی (به ترتیب)

0. **تعیین‌تکلیف کاور با مالک:** فندقلو (پانوراما CC BY-SA 3.0، یا `Ardebil.jpg` CC BY-SA 4.0، یا سری نمین CC BY 4.0، یا فایل مالک)؛ کارون (فایل مالک `sa-archive`، یا همان ۱۰۰۰×۶۶۷ CC BY 4.0، یا گردش‌کار اصل Commons).
1. وصلهٔ گارد SAPI در `tools/visit-lab/preview.php` (پذیرش `wasm` در کنار `cli`).
2. ساخت `tools/attraction-lab/`: سازندهٔ ۳ بستهٔ پایلوت → `article.json` + `content.html` + `cover.jpg` + `filter-report.json` (`sa-trip-draft/1`) + `map.svg` شماتیک + پیش‌نمایش آفلاین HTML؛ عبور `fa_lint` (فهرست لاتین سخت‌گیر) و `prose_guard.check()` روی متن نمایان.
3. رندر ۳ بستهٔ پایلوت → تأیید مالک → دستهٔ ۶۰. **هیچ انتشار زنده یا تغییر قالب بدون تأیید صریح مالک.**

## ۱۲. مراجع

- [منشور لازم‌الاجرای جاذبه‌ها](editorial-law.md) · [الگوی بازدید](visit-template.md) · [پروندهٔ بازبینی جلفا](jolfa-review.md) · [پیام شروع نشست](NEXT.md) · [صف](queue.csv) · [فهرست زنده](live.csv) · [تکراری‌ها](duplicates.csv)
- ابزارها: `tools/visit-lab/` (نمونهٔ `jolfa.json`, `build.py`, `preview.php`) · `tools/gp-release/` (قالب 2.46.10، `test-visit.php`, `smoke.php`) · `tools/photos/` · `tools/wp-agent/replace_src/fa_lint.py` · `tools/wp-agent/prose_guard.py` · `tools/attraction-pipeline/out/<slug>/`
- قالب مرجع: `wp-content/themes/sarzaminaryan-child/inc/{citations,template-tags,county-media,design-2026,ready-articles,entities-config,publish-gate}.php`

# لاگ دسته‌های انتشار جاذبه‌ها — ۲۰۲۶-۱۱

## ۲۰۲۶-۱۱-۲۸/۲۹ — تالاب بین‌المللی انزلی (نمونهٔ مرجع)
- «anzali-international-wetland-guide» (۲۳۳۱) — بازنویسی کامل مقالهٔ زنده با نسخهٔ تاییدشدهٔ مالک؛ تصویر شاخص پیوست ۵۶۷۰ (CC BY ۴.۰، عکاس Behnam Yousefi)؛ workflow run ۴۶۲۱۰۰۵۳۲۸۵؛ پشتیبان ۵۶۷۲؛ probe سالم.

## ۲۰۲۶-۱۱-۲۹ — موج ۱ از ۲: ده جاذبهٔ ≥۱۲۰۰ واژه (تأیید مالک: «هر ۱۲ را پشت سر هم منتشر کن»)
منتشر شد در یک کار (`tools/wp-agent/jobs/20261129-cohort-wave1-publish.json`، run 46215032471، نتایج: `tools/wp-agent/results/20261129-cohort-wave1-publish.json`):

- «abyaneh-red-village-natanz» (۵۶۷۴)
- «ali-qapu-palace-isfahan» (۵۶۷۷)
- «chehel-sotoon-palace-isfahan» (۵۶۸۰)
- «chaloos-road-karaj-dam» (۵۶۸۳)
- «jamkaran-mosque-qom» (۵۶۸۶)
- «heyran-pass-astara» (۵۶۸۹)
- «anzali-aquarium» (۵۶۹۲)
- «lahijan-estakhr» (۵۶۹۵)
- «sheikh-safi-ardabil» (۵۶۹۸)
- «alvarez-ski-resort-sareyn» (۵۷۰۱)

## ۲۰۲۶-۱۱-۲۹ — موج ۲ از ۲ (تأیید مالک)
منتشر شد (`tools/wp-agent/jobs/20261129-cohort-wave2-publish.json`، run 46216141647):
- «hara-forest-qeshm» (۵۷۰۴)
- «portuguese-castle-qeshm» (۵۷۰۷)

## ۲۰۲۶-۱۱-۲۹ — جانشینی صفحات زنده (گام ۱ از ۲)
- «naqsh-e-jahan-square-isfahan» (۲۳۵۴): جانشین شد ✔ — backup 5710؛ workflow run 46216941588؛ probe اجرا نشد چون گام قشم قبل از probe شکست خورد (GET /post/1506 ← 404 «نوع مجاز نیست»؛ شناسهٔ زندهٔ دره ستارگان قشم ۲۳۲۵ است نه ۱۵۰۶؛ فهرست سیاههٔ اصلی اصلاح شد).
- «qeshm-stars-valley-geopark» (۲۳۲۵): تکرار با شناسهٔ درست — job: 20261129-qeshm-live-replace.json (rollback_on_fail + تصویر شاخص 5717 + probe هر دو URL).
- import عکس‌ها: ✔ ok — 5712 آلوارس · 5713 شیخ صفی · 5714 جمکران · 5715 حرا · 5716 قلعه پرتغالی‌ها · 5717 دره ستارگان · reused 5643 ابیانه.

## ۲۰۲۶-۱۱-۲۹ — وضعیت نهایی بسته (پس از تشخیص)
- جانشینی‌های زنده (job 20261129-qeshm-live-replace.json، run 46217909937): «qeshm-stars-valley-geopark» ۲۳۲۵ ✔ — backup 5718 (متن) و 5720 (تصویر شاخص 5717)؛ probe هر دو URL: naqsh 200 با عنوان جدید · qeshm-stars-valley-geopark 200 با عنوان جدید. (ناقش ۲۳۵۴ در run 46216941588 با backup 5710 جانشین و امروز probe 200 تأیید شد.)
- تصویر شاخص تنظیم‌شده: abyaneh 5674 ← 5643 (backup 5721) · chaloos 5683 ← 5665 (backup 5722) · qeshm 2325 ← 5717 (backup 5720).
- تشخیص (job 20261129-cohort-diagnose.json، run 46218905699): 11/۱۲ جاذبه probe 200 و status publish ✔؛ **jamkaran-mosque-qom 5686: پست trash شده** (modified 02:29:18؛ slug «jamkaran-mosque-qom__trashed»)؛ 404 عمومی. انتشار مجدد نیازمند تصمیم مالک است؛ پیوست 5714 بدون تخصیص ماند.
- تصویر شاخص باقی‌مانده (۷ جاذبه): job 20261129-cohort-featured-retry.json.
- اصفهان trio (ali-qapu 5677، chehel-sotoon 5680، naqsh 2354): import عکسی با city_id=153 رد شد («شهرستان نامعتبر») — بدون پیوست مانده‌اند؛ نیازمند شناسهٔ صحیح شهرستان اصفهان (یا آپلود دستی مالک).

## ۲۰۲۶-۱۱-۲۹ — تصویر شاخص، بخش پایانی (run 46219789801)
- 7 جاذبه تنظیم شد ✔ (backup‌ها 5723–5729): heyran 5689 ← 5654 · anzali-aquarium 5692 ← 5650 · lahijan 5695 ← 5655 · sheikh-safi 5698 ← 5713 · alvarez 5701 ← 5712 · hara 5704 ← 5715 · portuguese-castle 5707 ← 5716.
- جمع تنظیم‌شده: ۳ (موج قبلی: 5674/5683/2325) + این ۷ = ۱۰ جاذبهٔ تازه + صفحهٔ زندهٔ قشم.
- بازمانده: jamkaran 5686 (trash — نیازمند تصمیم مالک) · اصفهان trio (ali-qapu 5677، chehel-sotoon 5680، naqsh 2354 — بدون پیوست؛ city_id 153 نامعتبر شناخته شد).

## ۲۰۲۶-۱۱-۲۹ — تصمیم مالک (پاسخ به پیگیری‌ها)
- **جمکران:** مالک خودش پست 5686 را trash کرد چون نمی‌خواهد «مکان مذهبی تبلیغ بشه تو سایت» — انتشار مجدد یا بازگردانی انجام نمی‌شود؛ پیوست 5714 بدون تخصیص می‌ماند.
- **اصفهان trio** (ali-qapu 5677، chehel-sotoon 5680، naqsh 2354): بدون پیوست تصویری می‌مانند (مالک: «نادیده بگیر»)؛ import با city_id=153 در /photos/import رد شد.
- «سایر مکان‌های مذهبی»: مالک هنوز تصمیم نگرفته؛ هیچ اتصاف اضافی لمس نشد (از جمله sheikh-safi-ardabil 5698 که فقط تصویر شاخصش تنظیم شده است).

## ۲۰۲۶-۱۱-۲۹ — موج ۱ جاذبه‌های گیلان (۱۰ جاذبهٔ جدید با تصویر شاخص مجوزدار پیش از انتشار)
- **تأیید مالک (`approve_all_10`):** وارد کردن ۲ عکس آزاد جدید از ویکی‌انبار پیش از انتشار، انتشار هر ۱۰ جاذبهٔ موج ۱ گیلان با تصویر شاخص اختصاصی، و نگه‌داشتن `avishu-cave-masal` تا پیدا شدن عکس با مجوز آزاد (شمارهٔ ۱۰ موج به `rudkhan-castle-fuman` رسید).
- **گام ۱ — وارد کردن عکس‌های مجوزدار جدید** (`tools/photos/20261129-gilan-wave1-photos.json` ← کار `tools/wp-agent/jobs/20261129-gilan-wave1-photos-import.json`، PR `#218`، اجرای `46249763616`، نتیجه: `tools/photos/results/20261129-gilan-wave1-photos.json`):
  - `lahijan-ahrar-cable-car` («تله‌کابین احرار لاهیجان»، شهرستان `455`) ← پیوست **`5730`** (`CC BY 3.0`، عکاس `Nikpay`)
  - `olsablangah-masal` («ییلاق اولسبلنگاه ماسال»، شهرستان `466`) ← پیوست **`5731`** (`CC BY-SA 4.0`، عکاس `Rasool abbasi17`)
  - `refused: []` · `failed: []` (۸ تصویر دیگر از پیش در بستهٔ تمیز `20261127-attractions-featured-c` وارد شده بودند: `5651, 5656, 5658, 5659, 5660, 5661, 5662, 5663`).
- **گام ۲ — انتشار زندهٔ هر ۱۰ جاذبه با `_thumbnail_id` متصل در پیش‌نویس** (بستهٔ `tools/wp-agent/outbox/20261129-gilan-wave1/`، کار `tools/wp-agent/jobs/20261129-gilan-wave1-publish.json`، PR `#219`، اجرای `46250801665`، نتیجه: `tools/wp-agent/results/20261129-gilan-wave1-publish.json`، `ok: true`):
  1. `rasht-municipality-square` — پست **`5732`** · پشتیبان `5733` · تصویر شاخص `5659` · probe `200` (`index, follow`, WebP `27.5 KB`)
  2. `saravan-forest-park-rasht` — پست **`5735`** · پشتیبان `5736` · تصویر شاخص `5662` · probe `200` (`index, follow`, WebP `97.5 KB`)
  3. `saqalaksar-lake-rasht` — پست **`5738`** · پشتیبان `5739` · تصویر شاخص `5661` · probe `200` (`index, follow`, WebP `37.2 KB`)
  4. `rasht-grand-bazaar` — پست **`5741`** · پشتیبان `5742` · تصویر شاخص `5658` · probe `200` (`index, follow`, WebP `88.3 KB`)
  5. `anzali-palace-military-museum` — پست **`5744`** · پشتیبان `5745` · تصویر شاخص `5651` · probe `200` (`index, follow`, WebP `99.0 KB`)
  6. `sheytan-kooh-lahijan` — پست **`5747`** · پشتیبان `5748` · تصویر شاخص `5663` · probe `200` (`index, follow`, WebP `87.7 KB`)
  7. `lahijan-ahrar-cable-car` — پست **`5750`** · پشتیبان `5751` · تصویر شاخص `5730` · probe `200` (`index, follow`, WebP `25.5 KB`)
  8. `olsablangah-masal` — پست **`5753`** · پشتیبان `5754` · تصویر شاخص `5731` · probe `200` (`index, follow`, WebP `61.4 KB`)
  9. `laton-waterfall-astara` — پست **`5756`** · پشتیبان `5757` · تصویر شاخص `5656` · probe `200` (`index, follow`, WebP `96.1 KB`)
  10. `rudkhan-castle-fuman` — پست **`5759`** · پشتیبان `5760` · تصویر شاخص `5660` · probe `200` (`index, follow`, WebP `91.1 KB`)
- **وضعیت کل گیلان پس از موج ۱:** ۱۵ جاذبهٔ گیلان روی سایت زنده است (`2331, 5689, 5692, 5695` + صفحهٔ قدیمی `masouleh` + ده پست `5732..5759`)؛ کل جاذبه‌های منتشرشدهٔ سایت به **`77`** رسید. از پیش‌نویس‌های گیلان `avishu-cave-masal` به‌علت نبود عکس آزاد متوقف است و ۵ پیش‌نویس دیگر (`subatan-talesh`, `gisoum-beach-talesh`, `talesh-rail-sled`, `damash-rudbar`, `vistan-lake-rudbar`) برای موج ۲ گیلان آماده‌اند.

## ۲۰۲۶-۱۱-۲۹ — موج ۲ جاذبه‌های گیلان + تکمیل لینک‌سازی متقابل ۴لایه در سراسر گیلان
- **تأیید مالک (`publish_4_and_reciprocal_links`):** واردسازی و بهینه‌سازی WebP برای ۳ عکس مجوزدار ویکی‌انبار، انتشار ۴ جاذبهٔ موج ۲ گیلان در تالش (`454`) و رودبار (`461`)، نگه‌داشتن `talesh-rail-sled` تا تأمین عکس مجوزدار (`sa-archive` یا مجوز آزاد)، به‌روزرسانی لینک‌سازی متقابل ۴لایه (`province ↔ county ↔ attraction ↔ sibling`) در صفحهٔ استان گیلان (`414`) و ۱۴ جاذبهٔ زندهٔ گیلان، و پاک‌سازی کش LiteSpeed هر ۸ شهرستان گیلان.
- **گام ۱ — واردسازی و بهینه‌سازی عکس‌های WebP پیش از انتشار** (`tools/photos/20261129-gilan-wave2-photos.json` با `"preserve_thumbnail": true` ← کار `tools/wp-agent/jobs/20261129-gilan-wave2-photos-import.json`، PR `#221`، اجرای `46259942479`، نتیجه: `tools/photos/results/20261129-gilan-wave2-photos.json`):
  - `subatan-talesh` («ییلاق سوباتان»، شهرستان `454`) ← بازاستفاده و بهینه‌سازی درجا به WebP پیوست **`4785`** (`CC BY-SA 3.0`، عکاس `آرش روحی پور`)
  - `gisoum-beach-talesh` («ساحل و جنگل گیسوم تالش»، شهرستان `454`) ← پیوست جدید **`5762`** (`CC BY 3.0`، عکاس `Hamid Hajihusseini`)
  - `vistan-lake-rudbar` («دریاچه ویستان بره‌سر رودبار»، شهرستان `461`) ← پیوست جدید **`5763`** (`CC BY-SA 4.0`، عکاس `Manazari`)
  - `damash-rudbar` («روستای داماش رودبار»، شهرستان `461`) ← پیوست موجود **`5653`** (WebP واردشده در دستهٔ `20261127-attractions-featured-c`)
  - `refused: []` · `failed: []`.
- **گام ۲ — انتشار ۴ جاذبهٔ موج ۲ + به‌روزرسانی ۴لایهٔ ۱۵ صفحهٔ زنده + پاک‌سازی کش** (`tools/wp-agent/jobs/20261129-gilan-wave2-publish.json`، PR `#222`، اجرای `46261296051`، نتیجه: `tools/wp-agent/results/20261129-gilan-wave2-publish.json`، `ok: true` در هر ۲۷ گام):
  1. `subatan-talesh` — پست **`5764`** · پشتیبان `5765` · تصویر شاخص `4785` · probe `200` (`h1=1`, WebP)
  2. `gisoum-beach-talesh` — پست **`5767`** · پشتیبان `5768` · تصویر شاخص `5762` · probe `200` (`h1=1`, WebP)
  3. `damash-rudbar` — پست **`5770`** · پشتیبان `5771` · تصویر شاخص `5653` · probe `200` (`h1=1`, WebP)
  4. `vistan-lake-rudbar` — پست **`5773`** · پشتیبان `5774` · تصویر شاخص `5763` · probe `200` (`h1=1`, WebP)
  - **به‌روزرسانی لینک‌سازی متقابل ۴لایه (`target="_self"`, بدون تکرار مقصد):** صفحهٔ `/province/gilan/` (`414` · پشتیبان `5776` · لینک یکتا به هر ۱۹ جاذبهٔ زندهٔ گیلان) + ۱۴ جاذبهٔ زندهٔ گیلان (`2331` پشتیبان `5778` · `5689` پشتیبان `5780` · `5692` پشتیبان `5782` · `5695` پشتیبان `5784` · `5732..5759` پشتیبان‌های `5786..5804` زوج).
  - **پاک‌سازی کش LiteSpeed (`cache-purge`):** شناسه‌های `[414, 453, 454, 455, 458, 461, 462, 463, 466, 2630]` برای بازسازی کارت‌های خودکار جاذبه‌ها در هر ۸ شهرستان گیلان؛ تأیید HTTP `200` و `h1=1` در هر ۱۶ آدرس `probe`.
- **وضعیت کل پس از موج ۲ گیلان:** ۱۹ شاخه از ۲۱ شاخهٔ گیلان روی سایت زنده است (شامل `masouleh` قدیمی در صف جانشینی) و ۲ شاخه (`avishu-cave-masal`, `talesh-rail-sled`) بدون هیچ لینک ورودی تا دریافت عکس مجوزدار متوقف‌اند؛ کل جاذبه‌های منتشرشدهٔ سایت به **`81`** رسید.

## ۲۰۲۶-۱۱-۲۹ — انتشار سورتمه ریلی تالش با عکس اختصاصی مالک (`sa-archive`) + تکمیل خوشهٔ `#97` تالش
- **دستور و پیوست مالک:** ارسال نمای هوایی اختصاصی سورتمه در جنگل سیاهداران (`tools/photos/files/talesh-rail-sled.webp` — کادر چهار‌به‌سه ۵۸۰×۴۳۵ WebP با حجم ۹۴٬۴۴۶ بایت، کد مجوز `sa-archive`، عکاس «سرزمین آریان») و دستور صریح انتشار.
- **گام ۱ — واردسازی پیوست WebP پیش از انتشار** (`tools/photos/20261129-talesh-rail-sled-photo.json` ← کار `tools/wp-agent/jobs/20261129-talesh-rail-sled-photo-import.json`، PR `#224`، اجرای `46264017334`، نتیجه: `tools/photos/results/20261129-talesh-rail-sled-photo.json`): پیوست **`5806`** (`refused: []`, `failed: []`).
- **گام ۲ — انتشار زنده + لینک‌سازی متقابل ۴لایه + پاک‌سازی کش** (`tools/wp-agent/jobs/20261129-talesh-rail-sled-publish.json`، PR `#225`، اجرای `46264960065`، نتیجه: `tools/wp-agent/results/20261129-talesh-rail-sled-publish.json`، `ok: true` در هر ۱۰ گام):
  - `talesh-rail-sled` — پست **`5807`** · پشتیبان `5808` · تصویر شاخص `5806` · probe `200` (`h1=1`, WebP)
  - به‌روزرسانی لینک‌سازی ۴لایه روی `/province/gilan/` (`414` · پشتیبان `5810` · اکنون دارای پیوند یکتا به هر ۲۰ جاذبهٔ زندهٔ گیلان)، `subatan-talesh` (`5764` · پشتیبان `5812`)، `gisoum-beach-talesh` (`5767` · پشتیبان `5814`) و `lahijan-ahrar-cable-car` (`5750` · پشتیبان `5816`) + `cache-purge` روی `[414, 454, 455]` و تأیید HTTP `200` در هر ۶ آدرس `probe`.
- **وضعیت کل پس از تکمیل تالش:** **۲۰ شاخه از ۲۱ شاخهٔ گیلان زنده است** (خوشهٔ `#97` تالش ۳ از ۳ کامل شد؛ تنها `avishu-cave-masal` منتظر عکس است و `masouleh` `2630` در صف جانشینی زنده قرار دارد)؛ کل جاذبه‌های منتشرشدهٔ سایت به **`82`** رسید.

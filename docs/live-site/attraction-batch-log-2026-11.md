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

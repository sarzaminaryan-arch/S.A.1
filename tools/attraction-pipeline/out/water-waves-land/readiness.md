# گزارش آمادگی — water-waves-land

تاریخ: 2026-11-29

## 🟢 مرحلهٔ ۱ — خوانش و اعتبارسنجی پرونده

واژه‌ها: ۱۳۴۷ · نوع: پیش‌نویس تازه

## 🔴 مرحلهٔ ۲ — تصویر شاخص (حداقل یک عکس مجوزدار)

هیچ تصویری برای این slug ثبت نشده است.
راه‌حل آماده:
  ۱) از https://commons.wikimedia.org/w/index.php?search=water+waves+land&title=Special:Search  یک عکس با مجوز آزاد (CC BY / CC BY-SA / CC0 / مالکیت عمومی) بردار
  ۲) tools/photos/<تاریخ>-water-waves-land.json بساز با کلیدهای city_id, place, kind, alt, url, author, license, license_url, source_page, note("attraction-featured … slug=water-waves-land")
  ۳) گردش‌کار photo-import.yml (یا wp-agent jobs) را با همان فایل اجرا کن؛ فایل به کتابخانهٔ رسانهٔ محلی کپی می‌شود (hotlink نمی‌شود)
  ۴) این مرحله را دوباره اجرا کن

## 🟢 مرحلهٔ ۳ — اسکیما (TouristAttraction + FAQPage)

۵ پرسش معتبر · TouristAttraction + FAQPage + BreadcrumbList ساخته شد
پیش‌نمایش: tools/attraction-pipeline/out/water-waves-land/schema.jsonld

## 🟢 مرحلهٔ ۴ — فیلتر محتوا + ۲۶ الگوی AI + نگهبان نثر

فیلتر محتوا: ۰ یادداشت خانوادهٔ M · ۴۷ مورد T/R/S نامربوط به قالب جاذبه — نادیده گرفته شد
۲۶ الگوی AI: بدون نشانه
نگهبان نثر: تمیز است

## 🔴 مرحلهٔ ۵ — خوانایی فارسی (Hazm)

امتیاز خوانایی: ۳۲ — سنگین؛ ساده‌سازی توصیه می‌شود
جملات: ۵۵ · میانگین طول جمله: 24.49 واژه · جمله‌های بالای ۲۵ واژه: 45٪

## 🟢 مرحلهٔ ۶ — گزارش آمادگی

در پایان زنجیره کامل در همین مسیر نوشته می‌شود: tools/attraction-pipeline/out/<slug>/readiness.md

## 🟡 مرحلهٔ ۷ — دستهٔ ۱۰تایی + پشتیبان + پاک‌سازی کش

این مرحله «آماده‌سازی دسته» است؛ هیچ انتشاری انجام نمی‌دهد.
الگوی دسته: ۱۰ مقاله در هر نوبت، با پشتیبان کامل پیش از هر تغییر و بازیابی خودکار.
انتشار واقعی هر مقاله فقط با «منتشر کن» صریح مالک (owner_approved_publish / publish-draft) انجام می‌شود.
(برای تولید فایل‌های کار: --emit-job بزنید)

## 🟡 مرحلهٔ ۸ — دیده‌بانی GSC (افت > ۲۰٪ = توقف)

هنوز CSV خروجی GSC داده نشده؛ دیده‌بانی هفتگی فعال نیست.
راه‌حل آماده: هر هفته از Search Console → Performance → Export → CSV بگیرید و اجرا کنید:
  python3 tools/attraction-pipeline/gsc_watch.py gsc-export.csv
افت بیش از ۲۰٪ کلیک یا از دست‌رفتن جایگاه > ۳۰٪ صفحه‌ها → خروج با کد ۲ و چاپ «STOP BATCH»؛
دستهٔ بعدی نباید شروع شود و صفحه‌های کم‌کیفیت باید ادغام/بازنویسی شوند.

## 🟢 مرحلهٔ ۹ — جایگزینی به‌جای کلون

نامک تازه است و در فهرست صفحات زنده نیست

## 🟡 مرحلهٔ ۱۰ — ثبت لاگ دسته

هنوز چیزی ثبت نشده؛ برای ثبت: --log-batch "توضیح دسته" (فایل: docs/live-site/attraction-batch-log-2026-11.md)

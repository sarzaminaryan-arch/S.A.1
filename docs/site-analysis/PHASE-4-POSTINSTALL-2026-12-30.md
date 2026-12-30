# تأیید پس از نصب ۲٫۵۵٫۴۵ و آماده‌سازی ادغام PR572

## مجوز و وضعیت
- مالک نصب/پاک‌سازی کش را اعلام کرد و سپس صریحاً دستور ادغام و هم‌ترازی مخزن/سایت داد.
- PR572 از Draft خارج شد؛ هدف main است. هیچ نصب دوباره/نوشتن وردپرس یا DB انجام نشد؛ فقط GET عمومی از runner با robots-aware و TLS استاندارد.
- بستهٔ ۲٫۵۵٫۴۵ در سورس و baseline همان بستهٔ تحویلی است؛ از 50ba325 تا دادهٔ کاوش1a51e88 هیچ فایل محصول/ابزار بیلد تغییر نکرده است.

## شاهد عمومی پس از نصب
- workflow فقط‌خواندنی **52851926718 = success**، ورودی3fa7c80، خروجی1a51e88.
- بازهٔ workflow: `2026-12-30T22:20:43Z` تا `22:21:54Z`. collected_at همهٔ ردیف‌ها `22:20:58Z` است؛ این مهر آغاز collector است، نه زمان مستقل واکشی هر صفحه.
- ۳۳URL، خطای درخواست صفر؛۳۱پاسخ200 و دو404 شناخته‌شدهٔ صفحه‌بندی ناموجود nature/historical. خطای تازه‌ای مشاهده نشد.
- هر چهار صفحهٔ منبع و پنج مقصد مستقیم:200 بدون redirect، canonical خودارجاع، H1=۱ و index/follow.
- هر **پنج href** با anchor سابق در ناحیهٔ main به مقصد مستقیم دیده شد؛ href ریشه‌ای قبلی در کل لینک‌های DOM همان مبدأ دیگر وجود ندارد.
- title، meta description، canonical، robots و متن/تعدادH1 هر چهار مبدأ با snapshot پیش از نصب برابر است. صفحه‌بندی واقعی attraction/page/2 و3 همچنان self-canonical/index است.

| منبع | مقصد مستقیم تأییدشده |
|---|---|
| water-safety-children | travel-guide/unconscious-drowning-cpr |
| outdoor-cooking-minimal | travel-guide/emergency-water-purification |
| diy-hammock-trees | travel-guide/ground-insulation-sleeping |
| diy-hammock-trees | travel-guide/build-shelter-branches |
| leg-fracture-first-aid | travel-guide/rescue-signaling-guide |

فایل ردیفی و هش شواهد: `data/site-audit/phase4/postinstall/{faq-link-verification.csv,summary.json}`؛ خام در `live_inventory.p4installed.csv` و `crawl_meta.p4installed.json`. snapshot جدید overlay خودکار A2 نیست؛ تاریخچهٔ A2 حفظ شده است.

## تطبیق بیلد و دامنهٔ «همسانی»
- بیلد مجدد GP **۱۰۴۱ فایل** و SHA-256 بستهٔ کامل `359c40047679da31acd27ae730d51f4a5cb2cab01a32224320ddc4f2be811c5a` دقیقاً با baseline۲٫۵۵٫۴۵/تحویل برابر است.
- درخت سورس قالب فرزند: `a599871bb277c4327f45445b2827513843acf02e`؛ پس از merge باید در main هم همین درخت باشد. ابزار GP تبدیل لازم به پوشهٔ نصب‌شدهsa-gp-child و GeneratePress را انجام می‌دهد؛ سورس فرزند قدیمی و بستهٔ GP خام یک پوشهٔ یکسان نیستند.
- ۴۵ آزمون Python در محیط تازه PASS؛ native CI کامل بسته/111e0d7 قبلاً موفق، گیت دقیق آخرین HEAD پیش از merge جدا بررسی می‌شود.
- همسانیِ قابل اثبات: **main حاوی سورس و baseline همان نسخهٔ نصب‌شده + رفتار عمومی پنج پیوند تأییدشده**. snapshot همهٔ فایل‌های خصوصی هاست/DB گرفته نشده؛ برابری بیت‌به‌بیت کل هاست یا برابری DB با Git ادعا نمی‌شود.
- **ادغام نهایی موفق:** PR572 در`2026-12-30T22:30:06Z` بهmain باSHA`7c5a3ddfd78bffff9ccaae7f240c26a591e98d70` ادغام شد؛fetchmain وstate=MERGED تأیید شد. درخت کاملmain باHEADتأییدشده برابر است؛ قالب/ابزارGP با50ba325اختلاف ندارد.
- CI دقیقHEADپیش‌ازادغام:52852452613و52852445564هر دوموفق + protectedcheckموفق؛ CIتکراریmain52853393257درزمانثبت تازه آغاز شده وسبز فرض نمی‌شود.
- این ثبت نهایی بعدازmerge روی همان شاخهٔ نشست ذخیره می‌شود؛ فقط گزارش/حافظه است وبه نصب/تغییرکدسایت نیازندارد.

## بدهی‌ها
شش عنوان، سه href بدنه، پاک‌سازی دائمی متا،۲۰بازنویسی،۱۱مطالعه و GSC/D-21 همچنان طبق PHASE-4-DEFERRED معوق‌اند. موفقیت نصب و merge به‌معنی رفع بدهی محتوایی/اثبات اثر SEO نیست.

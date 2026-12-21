# مخازن و فایل‌های مرجع گیت‌هاب (GitHub Refs)

> **پروتکل:** پیش از هر جستجوی جدید در گیت‌هاب، اول این فایل را بخوان. هر منبع مفید تازه را با همین قالب ثبت کن.

[WordPress/WordPress@6.4 — REST reference]
· لینک: https://github.com/WordPress/WordPress/tree/6.4
· مسیر فایل کلیدی: `wp-includes/rest-api.php`, `wp-includes/rest-api/class-wp-rest-server.php`, `wp-includes/rest-api/class-wp-rest-request.php`, `wp-includes/user.php`
· چه چیزی از آن یاد گرفتیم: ترتیب validation/sanitization و permission، تبدیل `WP_Error` پیش از `rest_post_dispatch`, هدرهای response و قلاب `rest_pre_serve_request` برای خروجی خام؛ Application Passwordها از Basic Auth/core و cookie dashboard از nonce `wp_rest` استفاده می‌کنند.
· مربوط به کدام بخش سایت است: `wp-persian-extractor/includes/rest/` و `docs/rest-api.md`
· تاریخ کشف: ۲۰۲۶-۱۲-۲۰

[benchmarkstudios/barebones]
· لینک: https://github.com/benchmarkstudios/barebones
· مسیر فایل کلیدی: `includes/setup.php`, `includes/loaders.php`
· چه چیزی از آن یاد گرفتیم: پاک‌سازی مینیمال `wp_head` (حذف emoji، `rsd_link`, `wlwmanifest_link`, `wp_shortlink_wp_head`, `wp_generator` در `after_setup_theme`) و الگوی سادهٔ `bb_get_asset_data()` برای cache-busting با `filemtime()` همراه بارگذاری اسکریپت با `strategy => 'defer'` و `in_footer => true`.
· مربوط به کدام بخش سایت است: `functions.php` (`sa_child_asset_version`), `inc/performance.php`
· تاریخ کشف: ۲۰۲۶-۱۱-۲۲

[gregsullivan/_tw]
· لینک: https://github.com/gregsullivan/_tw
· مسیر فایل کلیدی: `tailwind/tailwind-typography.css`, `tailwind/custom/fonts.css`
· چه چیزی از آن یاد گرفتیم: تنظیم ساختار تایپوگرافی مقاله (`prose`) روی متغیرهای CSS پویای پروژه بدون بارگذاری Tailwind runtime در زمان اجرا، و مدیریت وزن‌های محدود فونت (به‌جای بارگذاری همهٔ وزن‌های ۴۰۰ تا ۹۰۰ در صورت استفاده از فونت‌های غیرمتغیر).
· مربوط به کدام بخش سایت است: `assets/css/sa-2026.css`, `assets/css/child.css` (قواعد `.sa-2026-prose`)
· تاریخ کشف: ۲۰۲۶-۱۱-۲۲

[rastikerdar/vazirmatn]
· لینک: https://github.com/rastikerdar/vazirmatn
· مسیر فایل کلیدی: `Vazirmatn-font-face.css`, `fonts/webfonts/`
· چه چیزی از آن یاد گرفتیم: تعریف استاندارد `@font-face` محلی فقط با فرمت فشردهٔ `woff2` و `font-display: swap` برای تایپوگرافی استاندارد فارسی بدون نیاز به درخواست شبکه به CDNهای خارجی.
· مربوط به کدام بخش سایت است: `wp-content/themes/sarzaminaryan/assets/css/fonts.css`, `functions.php` (`sa_child_preload_bold_font()`), `assets/css/child.css` (`Vazirmatn Fallback`)
· تاریخ کشف: ۲۰۲۶-۱۱-۲۲

[carlosuhart/seo-audit-skills]
· لینک: https://github.com/carlosuhart/seo-audit-skills
· مسیر فایل کلیدی: `skills/core-web-vitals/SKILL.md`, `skills/canonical/SKILL.md`, `skills/cache-headers/SKILL.md`
· چه چیزی از آن یاد گرفتیم: چارچوب تشخیص فنی Core Web Vitals برای وردپرس بر مبنای داده‌های میدانی CrUX (آستانه‌های LCP ≤ 2.5s، CLS ≤ 0.1، INP ≤ 200ms، TTFB ≤ 800ms) و ممیزی تگ‌های canonical و هدرهای کش.
· مربوط به کدام بخش سایت است: `inc/performance.php`, `inc/seo.php`, `inc/schema.php`, `tools/wp-agent/wp_agent.py` (`probe`)
· تاریخ کشف: ۲۰۲۶-۱۱-۲۲

[flyntwp/flynt]
· لینک: https://github.com/flyntwp/flynt
· مسیر فایل کلیدی: `inc/cleanHead.php`, `inc/assets.php`, `Components/`
· چه چیزی از آن یاد گرفتیم: معماری کامپوننت‌محور در قالب‌های PHP مدرن وردپرس (`stars: 808`, `topic:wordpress` + `language:PHP`)، پاک‌سازی کامل تگ‌های اضافی `wp_head` از جمله لینک‌های oEmbed و REST و استایل‌های هاردکد وردپرس برای کاهش حجم HTML اولیه.
· مربوط به کدام بخش سایت است: `inc/performance.php`, `inc/county-sections.php`, `template-parts/`
· تاریخ کشف: ۲۰۲۶-۱۱-۲۲

[PHPOffice/PhpSpreadsheet]
· لینک: https://github.com/PHPOffice/PhpSpreadsheet
· مسیر فایل کلیدی: `src/PhpSpreadsheet/Writer/Xlsx.php`, `src/PhpSpreadsheet/Worksheet/Worksheet.php`
· چه چیزی از آن یاد گرفتیم: نگارش XLSX با RTL، قالب‌بندی header، explicit string values و read-back؛ نسخهٔ پین‌شدهٔ افزونه `2.4.10` و منبع commit `9be81b8a70f5a1e6f6269706f53dece65070e7d3` است. اعتبار autosize با XML سنجیده شد چون getter بعد از reload لزوماً آن را گزارش نمی‌کند.
· مربوط به کدام بخش سایت است: `wp-persian-extractor/includes/exporters/class-xlsx-exporter.php`
· تاریخ کشف: ۲۰۲۶-۱۲-۲۰

[tecnickcom/TCPDF]
· لینک: https://github.com/tecnickcom/TCPDF
· مسیر فایل کلیدی: `tcpdf.php`, `include/tcpdf_fonts.php`, `fonts/`
· چه چیزی از آن یاد گرفتیم: تولید PDF چندصفحه‌ای RTL، افزودن فونت Unicode و متریک‌ها و fallback bundled؛ نسخهٔ پین‌شده `6.11.4` و commit `fbbaf14cfae8fe646f154f7c530d15ec25764040`. بسته upstream abandoned-warning دارد و این warning در مستندات افشا شده است.
· مربوط به کدام بخش سایت است: `wp-persian-extractor/includes/exporters/class-pdf-exporter.php`, `wp-persian-extractor/assets/fonts/`
· تاریخ کشف: ۲۰۲۶-۱۲-۲۰

[rastikerdar/vazirmatn — پین Stage 4]
· لینک: https://github.com/rastikerdar/vazirmatn/tree/6e553e33489a8f9dfaccc76860a2e3f3c1e66de7
· مسیر فایل کلیدی: `fonts/ttf/Vazirmatn-Regular.ttf`, `fonts/ttf/Vazirmatn-Bold.ttf`, `OFL.txt`
· چه چیزی از آن یاد گرفتیم: فایل رسمی TTF و لایسنس SIL OFL برای embedding در PDF؛ متریک‌های TCPDF به‌صورت محلی تولید و هش فایل‌های اصلی ثبت شد. binary/font metadata جای بررسی visual shaping را نمی‌گیرد.
· مربوط به کدام بخش سایت است: `wp-persian-extractor/assets/fonts/`
· تاریخ کشف: ۲۰۲۶-۱۲-۲۰

[sarzaminaryan-arch/S.A.1 — PR #515]
· لینک: https://github.com/sarzaminaryan-arch/S.A.1/pull/515
· مسیر فایل کلیدی: `wp-persian-extractor/`, `.gitignore`, `wp-persian-extractor/composer.lock`
· چه چیزی ثبت شد: تحویل Stage 1–4 با commit محصول `5c06a47916f73e05d429071a57e66173cc0a0ef3` و merge commit `5c060f089f44471d60b1ba3a4c021cf0ece09f1c`؛ وضعیت `MERGED` و CI شمارهٔ `50818597339` و `50818706486` هر دو `success`.
· مربوط به کدام بخش سایت است: افزونهٔ اختصاصی `WP Persian Extractor` نسخهٔ `1.0.0`؛ ۳۸ فایل محصول در `main` و vendor تنها در ZIP نصبی.
· تحویل خصوصی مالک: ZIP `1RK_3k78XqreuPXTcAVTaMDiGnqvdaNh5` · checksum ZIP `1utJL48nPYe5tN8xda6tE-1gDyqGrQtfA` · منبع ۳۲فایلی `1y1oZgvcPGQhe_J0FcchCQBl5abFnPPi3` · checksum منبع `1pHpOANPBUlZ3RcxnICBCY4QvsB15dDHM`.
· تاریخ ثبت: ۲۰۲۶-۱۲-۲۰

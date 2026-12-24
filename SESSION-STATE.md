## ۲۰۲۶-۱۲-۲۴ | **هاب رتبه‌بندی ۲.۵۳.۰ زنده است — هشت برگهٔ فرزند منتشر شد**

- نسخهٔ زنده **۲.۵۳.۰** (دلتای پشتیبان ۲.۵۲.۱→۲.۵۳.۰ نصب شد). PR ‏#532 (هاب) و PR ‏#533 (اصلاح نگهبان شورت‌کد) ادغام شدند؛ شغل r2 (run ‏51468329411) موفق شد: هشت برگهٔ فرزند `/rankings/{unemployment,indicators,compare,unesco,finder,seasonal,quiz,directory}/` منتشر (شناسه‌های ۸۲۶۲…۸۲۸۳)، کش پاک، هر ۱۱ پروب ‏200 + یک H1 + قابل‌فهرست. نتیجه: ‏`680033a` روی main.
- لینک‌های هاب/ناوبری/نوار هاب حالا به برگه‌های فرزند می‌روند؛ لینک‌های داخلی LFS عمداً روی هاب مانده‌اند.

## ۲۰۲۶-۱۲-۲۴ | **هاب رتبه‌بندی ۲.۵۳.۰ آمادهٔ نصب دستی (هر بخش یک برگهٔ جدا)**

- دلتا از **۲.۵۲.۲** (۸ فایل، ۱۳۰٬۴۷۸ بایت، SHA-256 ‏`34f05c271b4dafc48883740d8bde6b340c0fe22e603b49473cbbf3d49da2db9f`) و دلتای پشتیبان از **۲.۵۲.۱** ‏(۲۴ فایل، ۸۴۸٬۰۰۹ بایت، ‏`5f7820abc5055f74cdc52fb914c229955e369dd8bcfd409196be4048eae52925`) ساخته شد؛ ZIP کامل ۲.۵۳.۰ ‏(۲۸٬۷۵۹٬۷۶۵ بایت، ‏`50681973fbb1ad781a294a245413cc6890c19f7de653b1655680e0f9a02b8ee3`) و baseline ‏`2.53.0.json`. زنده فعلاً **۲.۵۲.۱** است و ۲.۵۲.۲ هنوز نصب نشده.
- مالک نصب می‌کند: پیشخوان ← سرزمین آریان ← به‌روزرسانی پوسته ← دلتا + هش ← پیش‌نمایش ← نصب. پس از نصب و سبز شدن گیت‌های همان کامیت روی main، جاب `tools/wp-agent/jobs/20261224-rankings-hub-sections-2.53.0.json` دیسپچ می‌شود (انتشار هشت برگهٔ فرزند `/rankings/<بخش>/` با `owner_approved_publish` + کش + پروب).
- کد: `inc/rankings-hub.php` تازه؛ `inc/rankings.php` (کارت‌های هاب + دارایی/رباتس روی برگه‌های بخش)؛ `inc/design-2026.php` (رتبه‌بندی = بخش پنجم ناوبری)؛ `inc/activation.php` (پیش‌نویس برگه‌های فرزند)؛ `page.php` (تمام‌عرض)؛ تست `tests/test-rankings-hub.php` در CI. نوار هاب هر برگه به همهٔ بخش‌ها لینک می‌دهد و کارت‌های هاب پیش از انتشار برگهٔ فرزند به لنگر قدیمی برمی‌گردند.

## ۲۰۲۶-۱۲-۲۳ | **هم‌گام‌سازی child.min.css مخزن با منبع ۲.۵۲.۲؛ انتشار و جاب اسکن در صف**

- انتشار خودکار ۲.۵۲.۲ (run ‏51337006559) روی تست «css-min sync» رد شد چون ویرایش‌های CSS روی منبع بود و `child.min.css` مخزن بازسازی نشده بود (داخل ZIP دلتا درست بود؛ فقط انتشار گیت‌هاب بلوکه شد). با `python3 tools/dev/minify-css.py` بازسازی و `--check` سبز شد.
- دیسپچ زودهنگام جاب `20261223-06` (run ‏51337019689) روی گیت ناتمام همان کامیت مردود شد — قاعدهٔ exact-commit؛ جاب نتیجه ندارد و پس از سبز شدن گیت HEAD دوباره دیسپچ می‌شود. **درس: اول `gh run list` گیتِ HEAD، بعد دیسپچ.**

## ۲۰۲۶-۱۲-۲۳ | **بچ دوم ممیزی رتبه‌بندی‌محور در قالب ۲.۵۲.۲ ساخته و تحویل شد؛ در انتظار نصب دستی**

- **تصمیم‌های مالک (همین نشست):** برچسب سطح شاخص‌ها (پیشنهاد اول)، حذف/تبدیل همهٔ «هجری قمری» به شمسی، و «ادامهٔ کار با خودت؛ فایل بفرست دانلود و نصب کنم».
- **۲.۵۲.۲** (دلتا از ۲.۵۲.۱، ۱۹ فایل، ۸۰۲٬۷۰۷ بایت، SHA-256 ‏`d0c198ee41b7654de9c8a5a17c6af7a390872302b60ee971c91af09bf34e5056`؛ ZIP کامل ۲۸٬۷۵۴٬۱۴۸ بایت، SHA ‏`3ca2939fed595061d195f82d40594b908698efb931c03f2899aa1fe8f62f0a49`): P0.3 ‏LFS پیش‌فرض، P0.4 برچسب سطح، P0.5 یادداشت ۴۲۹، ‏P1 (°C با LRM، سردترین ماه خنثی، تیکر موبایل حذف، آیکن واحد FAQ، تاریخ نام ماه، حذف متن فنی، دکمهٔ بالا)، قمری←شمسی در بذرها (۱۸ مورد). درایو: دلتا `1NyuV5gOK2pZPVXbeI2ZSEA5ReIM_I-e7`، کامل `1azoaW-LJz4Ke8Cazvz-C9NqqtDY6GYWp` (پوشهٔ `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`).
- **هشدار فرآیندی:** ویرایش موازیِ هم‌فایل با چند فراخوانی edit در یک پیام، فایل‌ها را خراب کرد (template-tags و child.css و rankings)؛ همه از HEAD برگردانده و با یک اسکریپت ترتیبی واحد دوباره اعمال شدند و parse/diff تأیید شد. **قاعده: هرگز چند edit هم‌فایل را موازی نفرست.**
- پچ GP برای خطوط نسخه/زمینهٔ تاریخ به‌روز شد؛ بیلد سبز و محتوای ZIP راستی‌آزمایی شد.
- **جاب اسکن قمری** `20261223-06-qamari-scan.json` روی برنچ آماده است (list استان/جاذبه + get ‏8227)؛ پس از ادغام و سبز شدن گیت‌ها دیسپچ می‌شود، سپس `get`/`update` پست‌ها با پشتیبان (بکاپ تازهٔ امروز روی سرور هست).
- زنده فعلاً **۲.۵۲.۱**؛ پس از نصب دستی مالک، جاب تأیید تازه لازم است (جاب‌های `-01`…`-05` نتیجه دارند).

## ۲۰۲۶-۱۲-۲۳ | **تم ۲.۵۲.۱ روی زنده تأیید شد؛ ممیزی رتبه‌بندی‌محور با شواهد زنده به‌روز شد**

- **تأیید زنده:** مالک دلتای 2.52.1 را دستی نصب کرد («قالب جدید نصب کردم»)؛ جاب فقط‌خواندنی `20261223-05` (run ‏51335002180، گیت‌های همان کامیت main سبز بود) ← ping: **theme=2.52.1**؛ پروب‌های `/`، `/rankings/`، `/city/isfahan-city/` هر سه **200**. فایل نتیجه روی main: `tools/wp-agent/results/20261223-05-theme-2.52.1-verify.json`.
- **ممیزی بازچینش رتبه‌بندی‌محور** در `docs/ranking-first-audit-2026-12-23.md` (PR #526) با بخش «به‌روزرسانی تأیید زنده» کامل شد:
  - P0.4 حل‌شده با شمارش از هر سه لایهٔ داده: کل **۴۴** شاخص (۱۴+۲۹+۱)، استان **۴۳** (فقط `distance_to_capital_km` شهرستانی است)، شهرستان **۲۵**. سه عدد روی سایت (فوتر ۴۴، کارت تهران ۴۳، متای رتبه‌بندی ۲۵) هر یک زیر تعریف خودش درست‌اند؛ نیازمند برچسب سطح — منتظر تصمیم مالک.
  - تأیید زنده از اسکرین‌شات موبایل (`/tmp/arena-coding-uploads/Screenshot_2026-12-23-13-28/29-*`): P0.6 متن «۱۱۶۴ خورشیدی (۱۱۷۸ هجری قمری)» در مقالهٔ تهران هست (درستش ۱۱۹۹–۱۲۰۰ ق)؛ P0.7 هر دو عدد هست ولی ۱۸٬۸۱۴ با قید «در اسناد پیشین» برچسب خورده؛ P0.3 کارت بیکاری ۱۳۹۵ ‏۱۱٪ رتبهٔ ۴؛ P1 آیکن مضاعف FAQ، تاریخ عددی ۱۴۰۵/۰۹/۰۳، تیکر بریده، دکمهٔ بالا روی فوتر؛ تیترهای میانی مقالهٔ تهران نامرئی به نظر می‌رسند (نیازمند چک استیجینگ).
  - عنوان زندهٔ صفحهٔ اصلی: «سرزمین آریان | رتبه‌بندی و مقایسهٔ شهرهای ایران» (بدون «و استان‌های ایران»).
- **قدم بعدی:** منتظر تأیید مالک روی ممیزی؛ سپس بچ P0/P1 کدی (بدون دیتابیس) و برای اصلاح محتوای دیتابیس پشتیبان تازه + تأیید صریح. جاب‌های `-01`…`-05` نتیجه دارند؛ هرگز دوباره دیسپچ نشوند.

## ۲۰۲۶-۱۲-۲۳ | **درس تأکیدی مالک (دائمی): لینک دانلود فقط Drive/GitHub + هش در کدباکس**

- لینک دانلود هر تحویل همیشه از Google Drive (یا GitHub Release) باشد؛ لینک sandbox برای مالک کار نمی‌کند و تحویل نیست. هش SHA-256 همیشه در کدباکسِ جدا کنار لینک بیاید. مالک: «هر بار دارم میگم اینو» — قاعده در هر نشست و هر تحویل تکرار شود.
- ثبت‌شده به‌عنوان تلهٔ ۱۱ در همین فایل (§۲) و `[LEARN-20261223-01]` در `.memory/wiki/learnings.md`.

## ۲۰۲۶-۱۲-۲۳ | **نصب ایجنتی روی بیلد GP ناممکن ساختاری است؛ دلتای 2.52.1 آمادهٔ نصب دستی از صفحهٔ پوسته**

- **یافتهٔ ساختاری:** مسیر `theme-update` ایجنت روی سایت زنده جواب نمی‌دهد، چون `theme.patch` خط `'inc/github-updater.php'` را از بیلد GP حذف کرده و کلاس `SA_GitHub_Theme_Updater` هرگز بار نمی‌شود (`sa_agent_no_updater`، همان خطای ۱۵ و ۱۷ دسامبر). مسیر رسمی GP صفحهٔ «به‌روزرسانی پوسته» (`admin.php?page=sa-gp-delta`، کلاس `SA_GP_Delta`) است: آپلود دلتا + SHA-256 ← پیش‌نمایش ← نصب با پشتیبان فایل‌های تعویض‌شده و دکمهٔ بازگشت. این مسیر دستی/ادمین است.
- **سه تلاش نصب (هر سه بی‌تغییر روی سایت ماندند):** ‏-01 مکث ۹۰ ثانیه‌ای میزبان روی GET وضعیت؛ ‏-03 پشتیبان ابری در ۱۵۰۰ ثانیه تمام نشد و کار پیش از لمس قالب ایستاد (run ‏51321919481)؛ آن پشتیبان روی سرور ادامه یافت و کامل شد، چنان‌که تلاش -04 از دروازهٔ پشتیبان رد شد و به `sa_agent_no_updater` خورد. **نتیجه: پشتیبان کامل موفق تازه روی سرور موجود است.**
- **نسخهٔ 2.52.1** (روی 2.52.0 + تاریخ جلالی ویجت پیش‌نویس در `inc/setup.php` + مخرج امتیاز آزمونک در `inc/rankings-tourism.php:825`؛ baseline ‏`2.52.1.json` ‏۶۰۳ فایل): دلتا از 2.51.1 فقط ۵ فایل (236,909 بایت، SHA-256 ‏`9d09946dad92da0c6aff66b99a225cbc2aee23ac64350a8388f5dd248979a8d8`) و ZIP کامل (28,751,248 بایت، SHA-256 ‏`c019e7245c5360985567a9ce87b5863301d93ab225afd2db3e1baa0`) در پوشهٔ درایو `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`: دلتا `1hc1ad_v97k4kyImi1Rz3NkCJG-b0TA0A`، ZIP ‏`1AnE2WsHbGboMby-gCtOguA4itnJsDqkW` (+ فایل‌های `.sha256`). Release ‏`sarzaminaryan-child-v2.52.1` منتشر شد. PR ‏#523 ادغام (‏`0819f748`).
- **قدم بعدی (تنها گام دستی):** مالک در پیشخوان ← سرزمین آریان ← به‌روزرسانی پوسته: فایل `sa-delta-2.51.1-to-2.52.1.zip` + هش بالا ← «بررسی و نمایش تغییرات» ← «پشتیبان‌گیری و نصب اصلاحیه». بازگشت: همان صفحه ← «بازگردانی فایل‌ها». پس از نصب، جاب تأیید `20261223-05-theme-2.52.1-verify.json` (ping + probe، فقط‌خواندنی) دیسپچ و نتیجه خوانده می‌شود؛ سپس سطر CHANGELOG زنده و گزارش عملکرد. جاب‌های `-01` تا `-04` نتیجه دارند و هرگز دوباره دیسپچ نشوند.
- **ممیزی فرانت‌اند:** ۳۷ اسکرین‌شات (۱۳:۰۹ تا ۱۳:۳۹) دیده شد؛ ایراد بحرانی نبود. یافته‌های جزئی در پیوست `docs/visual-audit/WORK-MAP-2026-12-23.md` (چسبیدن دو پیوند در حریم خصوصی، مخرج آزمونک — در 2.52.1 اصلاح شد — راهنمای رنگ نقشه).

## ۲۰۲۶-۱۲-۲۳ | **timeout نصب 2.52.0 روی میزبان + اصلاح کلاینت wp-agent + جاب تلاش مجدد**

- **رخداد:** در run ‏51318471334 اولین درخواست نصب (`GET /theme-update` وضعیت) بیش از ۹۰ ثانیه روی میزبان مشترک مکث کرد و کلاینت قطع شد؛ **هیچ تغییری روی سایت انجام نشد**. کار وضعیت‌خوانی ‏`20261223-02` ‏(run ‏51320224211) ثابت کرد: نسخهٔ زنده **2.51.1**، هر سه probe ‏200 با عنوان. یعنی سرور هرگز وارد نصب نشد (نه خطای PHP قالب، نه نصب نیمه‌کاره).
- **PRهای ادغام‌شده به main:** ‏#519 (‏`c5750db`، قالب 2.52.0) ← Release ‏`sarzaminaryan-child-v2.52.0` منتشر شد (ZIP ‏28,881,930 بایت + هش) و گیت‌های ساخت همان کامیت سبز شدند؛ #520 (‏`cf934fa`، جاب وضعیت)؛ #521 (‏`1359ada`، اصلاح کلاینت + جاب تلاش مجدد).
- **اصلاح `tools/wp-agent/wp_agent.py`** (کامیت `dd4db08`): ‏`Client.call` پارامتر `timeout` گرفت (پیش‌فرض ۹۰ ثابت)؛ GET وضعیت پیش از نصب ۳۰۰ ثانیه؛ POST نصب ‏`THEME_INSTALL_TIMEOUT_SECONDS=900`؛ پس از خطای شبکه روی POST، آشتی خودکار: هر ۳۰ ثانیه `GET /ping` تا نسخهٔ برابر `expected` شود یا بودجهٔ ۶۰۰ ثانیه تمام شود. `JournalledClient` هم timeout را عبور می‌دهد. دابل‌های تست در `test_wp_agent_jobs.py` به‌روز شدند؛ هر سه فایل تست wp-agent محلی سبز.
- **درس دیسپچ:** گیت «build gates for this exact commit» تا سبز شدن گیت‌های همان کامیت ادغام روی main پاسخ red می‌دهد — دیسپچ نصب فقط بعد از سبز بودن گیت همان SHA (رخداد run ‏51319679463).
- **قدم بعدی:** سبز شدن گیت‌های ‏`1359ada` ← دیسپچ `tools/wp-agent/jobs/20261223-03-theme-2.52.0-console-retry.json` (پشتیبان کامل ← نصب 2.52.0 ← کش ← probe ← بازگشت 2.50.32) ← خواندن `results/20261223-03…json` و تأیید ping ‏`theme=2.52.0` ← خط CHANGELOG زنده + گزارش عملکرد. جاب‌های ‏`-01` و `-02` نتیجه دارند و هرگز نباید دوباره دیسپچ شوند.

## ۲۰۲۶-۱۲-۲۳ | **نقشهٔ کار ممیزی بصری و قالب 2.52.0 کنسول مدیریت پیشخوان؛ دلتا با هش در درایو**

- **نقشهٔ کار:** `docs/visual-audit/WORK-MAP-2026-12-23.md` — ترتیب فازها از پیشخوان تا صفحات سایت، روال ثابت «اول پشتیبان کامل، بعد تغییر با نسخهٔ بالاتر، قابل بازگشت با دلتا و هش»، و اینکه بخش‌های اصلی وردپرس دست‌نخورده می‌مانند. اجازهٔ مالک (همین نشست): تغییر استانداردِ تأییدشده با پژوهش پس از پشتیبان بدون پرسش تکمیلی انجام و گزارش عملکرد تحویل شود.
- **قالب 2.52.0** (در `inc/setup.php`، بدون دستکاری هسته و فایل‌های محافظت‌شده): چهار ویجت پیشخوان (وضعیت محتوا و تازه‌ترین پیش‌نویس‌ها با تاریخ جلالی، رده‌بندی‌ها و دسته‌ها با شمار زنده، مشارکت مردمی در انتظار بررسی، ابزارهای نگهداری)؛ منوی «سرزمین آریان» با حذف سلامت محتوا، پوشش شهرستان‌ها، بازیابی تصاویر، شبکه‌های اجتماعی، ربات تلگرام و مهاجرت راهنماها از منو (صفحه‌ها فعال‌اند، پیوند در ویجت ابزارها)؛ صفحهٔ تازهٔ «رده‌بندی‌ها و دسته‌ها» (`sa-taxonomies`)؛ ستون «مادر» و اقدام «افزودن زیردسته» در فهرست دسته‌ها. ویجت‌های اختصاصی پنهان‌شده فقط برای شناسه‌های همین کنسول، «قالب و مخزن» و گزارش رشد دوباره نمایان می‌شوند.
- **تاکسونومی‌های زنده:** `province_tax` ‏۳۱ سلسله‌مراتبی (ویرایش فقط مدیر کل)، `attraction_type` ‏پیکربندی ۱۲ و زنده ۱۷ سلسله‌مراتبی، `travel_season` ‏۴ و `travel_budget` ‏۳ و `travel_duration` ‏۴ تخت، `accommodation_type` رزرو و ثبت‌نشده. زیردسته فقط در دو تاکسونومی سلسله‌مراتبی ممکن است.
- **بسته و هش:** ZIP کامل `sa-gp-child-2.52.0.zip` (28,750,953 بایت، SHA-256 `86c9e6ce809dba8b55cbb0077d6cc7ad16aae99ec814b64d924732a8134a215b`)، دلتا از 2.51.1 فقط ۴ فایل (225,345 بایت، SHA-256 `42420d2193a27c9f93c9b160b30d5ad3bcad7acdd86c2ce28923e54456f8f603`)؛ baseline ‏`2.52.0.json` ‏(۶۰۳ فایل)، baseline ‏2.51.1 دست‌نخورده. در درایو پوشهٔ تحویل‌ها: دلتا `1VykmFCseeOa4CoPz9E9BfSe9aDv1e2-6`، ZIP کامل `1f1drqzw6jgyRCIa3HdtrMY_plQXOcWwl` (MD5 هر دو کنار فایل‌ها با `.sha256`).
- **آزمون:** build و `test_v01_and_build` سبز (V01/V02 و تطابق baseline ‏۶۰۳ فایل)، سینتکس PHP با parser سبز، `check_new_goals.py` و `build_topics.py --check` سبز. `test-delta.py` در این محیط به‌خاطر نبود ZIP آرشیوی قدیمی اجرا نشد (محیطی، ربطی به این تغییر ندارد).
- **گیت:** کامیت‌های `f6cbb0f` (نقشه)، `1de88e5` (قالب 2.52.0)، `8c11ee0` (کار نصب) روی PR ‏#519 پوش شد. کار نصب آماده در `tools/wp-agent/jobs/20261223-01-theme-2.52.0-console.json`: پشتیبان کامل UpdraftPlus ← نصب Release ‏2.52.0 ← کش ← probe ‏`/` و `/rankings/` و `/city/isfahan-city/` ← بازگشت به 2.50.32 در خرابی (بازگشت اصلی با دلتای آرشیوی 2.51.1).
- **قدم بعدی:** سبز شدن CI ‏PR #519 ← ادغام ← ساخت Release ‏2.52.0 ← dispatch کار نصب از main ← گزارش نتیجه از `results/`. روی سایت هنوز چیزی نصب نشده است.
- **فازهای باقی‌مانده:** هدف‌های جدید ۴ فاز (۳ تا ۶)؛ ممیزی بصری در فاز ۱ (پیشخوان) در حال استقرار است و بقیهٔ صفحه‌ها به ترتیب نقشه کار می‌آیند.

## ۲۰۲۶-۱۲-۲۳ | **باندل هدف‌های جدید پوش شد (PR #519) و پیش‌نویس هفت مقالهٔ فاز ۲ آماده شد**

- **باندل:** فایل `new-goals-foundation.bundle` از پوشهٔ `qwe` در درایو دانلود شد؛ SHA-256 آن (`07b05e916b…e30e`) و `git bundle verify` تأیید شد. هر ۱۰ کامیت روی پایهٔ `d3d126a` بدون squash، بدون بازنویسی تاریخچه و بدون force با fast-forward وارد شد و HEAD باندل دقیقاً `e82394d` ماند. چون نشست روی شاخهٔ `arena/7da9c44c-s-a-1` قفل است، همان شاخه پوش شد و PR #519 به `main` باز شد. **ادغام با مالک است** و ادغام، انتشار پوسته را هم اجرا می‌کند.
- **CI باندل:** هر سه چک اصلی PR سبز شدند: `Persian lint + county template + photo rules` (۲m۱۴s)، `check-protected-files` و `Build county pages`؛ دو چک site probe طبق روال skip شدند. چهار آزمون محیطی قبلی (`font-loading`، `guide-hub`، `internal-links`، `og-card`) در همین گیت سبز یا در دامنهٔ آن پوشش داده شدند و خطای واقعی تازه‌ای در CI نبود.
- **فاز ۲:** هفت پیش‌نویس تازه در `docs/new-goals/articles/` ساخته شد (موضوع‌های ۱، ۲، ۳، ۲۴، ۴۱، ۴۹، ۵۰)؛ همهٔ عددها از `content-catalog/new-goals/province-data.csv` و `football-clubs.csv` آمده‌اند. مقالهٔ ۲۴ با بیکاری تابستان ۱۴۰۵ بازنویسی شد (نه بهار ۱۴۰۴)، مقالهٔ ۴۱ تناقض مس سرچشمه، بهمن کرج و ملوان را با جای درست هر باشگاه رفع کرد و مقاله‌های ۴۹ و ۵۰ با بیکاری تابستان ۱۴۰۵ به‌روز شدند. وضعیت این هفت موضوع در `topics.csv` از `ready` به `draft` رفت و در `docs/new-goals/ROADMAP.md` فاز ۲ «پیش‌نویس‌ها آماده؛ درون‌ریزی و انتشار با مالک» ثبت شد. **هیچ مقاله‌ای روی سایت نرفته و `wp-agent` اجرا نشده است.**
- **بررسی فاز ۲:** `check_new_goals.py` و `build_topics.py --check` سبز؛ ابزار WXR هر ۱۳ پیش‌نویس را می‌خواند؛ لینک داخلی تکراری و عبارت ممنوع در بدنهٔ هفت متن تازه صفر است.
- **محدودیت باز:** منابع مقالهٔ ۴۱ (فوتبال) در پایان پیش‌نویس فقط نام منبع آمده و لینک کامل مقاله‌ای ندارد؛ پیش از انتشار، مالک آن‌ها را تکمیل و بازبینی می‌کند.
- **قدم بعدی:** مالک PR #519 را ادغام کند و پیش‌نویس‌های مقاله‌ها را بازبینی و درون‌ریزی کند؛ سپس فاز ۳ (فوتبال و ورزش).
- **فازهای باقی‌مانده از هدف‌های جدید:** ۴ فاز (۳ تا ۶)؛ نوشتن فاز ۲ تمام شد و درون‌ریزی و انتشارش با مالک است.

## ۲۰۲۶-۱۲-۲۳ | **پوستهٔ 2.51.1 روی سایت زنده نصب شد؛ پوشهٔ `qwe` در درایو ساخته شد**

- **گواه نصب:** تصویر پیشخوان مالک در ۲۰۲۶-۱۲-۲۳ ساعت ۱۳:۵۶، پیام «نسخهٔ 2.51.1 نصب شد». نسخهٔ قبلی سایت `2.50.32` بود. عبارت «نسخهٔ بارگذاری‌شده: 2.50.32» در همان صفحه از درخواست پیش از جایگزینی است و با باز کردن دوبارهٔ صفحه باید `2.51.1` شود.
- **تأییدنشده:** پاک‌شدن کش LiteSpeed و ظاهر صفحه‌ها پس از نصب.
- **مقاله‌ها:** به درخواست مالک پوشهٔ `qwe` در درایو ساخته شد (`1pQN6za_KEm9U5AeYzBylgpUVjx3auW1S`). سند یکپارچهٔ وضعیت، مقاله‌های ۶۱ تا ۶۶، `articles-61-66.xml` و `new-goals-foundation.bundle` (برای ارسال این شاخه به GitHub) در آن است. روی سایت هنوز مقاله‌ای وارد نشده است.
- **مبنای دلتای بعدی:** `tools/gp-release/baselines/2.51.1.json`.
- **قدم بعدی:** درون‌ریزی پیش‌نویس‌ها و بازبینی مالک، ارسال شاخهٔ `arena/new-goals-foundation-s-a-1` به GitHub، سپس فاز ۲.
- **فازهای باقی‌مانده از هدف‌های جدید:** ۵ فاز (۲ تا ۶).

## ۲۰۲۶-۱۲-۲۲ | **تحویل دلتای 2.51.1 و پیش‌نویس مقاله‌های ۶۱ تا ۶۶**

- **درخواست مالک:** دلتای قابل نصب با هش در Drive، ثبت کار در حافظهٔ گیت‌هاب، آغاز نوشتن مقاله‌ها.
- **تحویل:** دو دلتا به `2.51.1` (از `2.50.32` و از `2.50.31`) و ZIP کامل؛ شناسه‌ها، هش‌ها و روش نصب: `docs/live-site/theme-2.51.1-articles-61-66-delivery-2026-12-22.md`.
- **نوشته‌شده:** شش پیش‌نویس در `docs/new-goals/articles/`؛ `tools/new_goals_wxr.py` از آن‌ها فایل درون‌ریزی وردپرس می‌سازد (`DEC-20261222-05`). پوسته تغییری نکرد.
- **تأییدنشده:** نسخهٔ نصب‌شده روی سایت و نصب `2.51.1`. هیچ مقاله‌ای روی سایت نیست.
- **قدم بعدی:** نصب دلتا، درون‌ریزی پیش‌نویس‌ها و بازبینی مالک؛ سپس فاز ۲ (به‌روزرسانی ۷ مقالهٔ آماده).
- **فازهای باقی‌مانده از هدف‌های جدید:** ۵ فاز (۲ تا ۶)؛ نوشتن فاز ۱ تمام شد و انتشارش با اجازهٔ مالک است.

## ۲۰۲۶-۱۲-۲۲ | **هدف‌های جدید: دسته با انتشار مقاله، ثروت و فقر شهرها، پزشک و درمان (پوستهٔ 2.51.1)**

- **درخواست مالک:** دسته فقط با انتشار مقاله ساخته شود؛ دادهٔ شهرها و استان‌های ثروتمند و کم‌درآمد، شهرهای درمانی، پزشک، تولید سرانه و سپرده؛ بستن ابهام باشگاه‌ها.
- **انجام‌شده:** مدل v1.5 و پوستهٔ `2.51.1`؛ `county-welfare.csv` (۴۲۸ شهرستان)، `medical-cities.csv`، ۶ ستون تازه در `province-data.csv`؛ موضوع‌های ۶۱ تا ۶۷؛ هر ۲۱ ابهام فوتبال بسته شد. نقشهٔ راه: `docs/new-goals/ROADMAP.md`.
- **محدودیت داده:** اطلس رفاه برای شهرستان و سال‌های ۱۳۹۵ تا ۱۳۹۷ است؛ سپردهٔ بانکی، درآمد خانوار و تخت بیمارستان ۳۱ استان را کامل ندارند.
- **روی سایت زنده چیزی نصب یا منتشر نشده است.** قدم بعدی: ادغام شاخه، نصب `2.51.1`، سپس فاز ۱ (مقاله‌های ۶۱ تا ۶۶ به‌صورت پیش‌نویس).
- **بسته‌شده:** بیکاری، تورم، مساحت و اطلاعات پایه؛ دوباره پیگیری نشود.

## ۲۰۲۶-۱۲-۲۲ | **پایهٔ هدف‌های جدید: دسته‌های رتبه‌بندی، ورزش و فوتبال + دادهٔ ۳۱ استان (پوستهٔ 2.51.0)**

- **درخواست مالک:** پایهٔ هدف‌های جدید (داده، نقشهٔ راه، دسته‌ها) آماده شود؛ مقاله‌ها بعداً نوشته شوند. قاعدهٔ تاریخ: دوره‌ای که منبعش هر ۳۱ استان را دارد (`DEC-20261222-01`).
- **انجام‌شده:** ۲ دستهٔ مادر و ۹ زیردسته (مدل v1.4، `inc/topics.php`، `topic-hub.php`)؛ بیکاری تابستان ۱۴۰۵؛ `content-catalog/new-goals/` شامل دادهٔ ۳۱ استان، منابع، ۶۰ موضوع و ۶۵ باشگاه؛ نقشهٔ راه `docs/new-goals/ROADMAP.md`؛ پوستهٔ `2.51.0`.
- **آزمون محلی:** `validate`، ۶۷ آزمون `irangeo`، `check_new_goals.py`، بیلد پوسته و ۵۳ از ۵۷ آزمون PHP سبز. چهار آزمون (`font-loading`، `guide-hub`، `internal-links`، `og-card`) پیش از این تغییرها هم در این محیط (php-wasm) اجرا نمی‌شدند؛ نتیجهٔ آن‌ها با CI است.
- **روی سایت زنده چیزی نصب یا منتشر نشده است.** قدم بعدی: بازبینی و ادغام PR، نصب `2.51.0`، سپس فاز ۱ (به‌روزرسانی ۷ مقالهٔ آماده به‌صورت پیش‌نویس).
- **فازهای باقی‌مانده از هدف‌های جدید:** ۶ فاز (۱ تا ۶).

## ۲026-12-20 | WP Persian Extractor Stage 1–4 مرج و بستهٔ به‌روزرسانی 1.0.0 تحویل شد؛ آمادهٔ دریافت Stage 5

- **Git نهایی:** checkout محلی shallow روی پایهٔ `3a781e5` بود ولی remote همان شاخه Stage 1 را در `ba2d761e6c2c1855d2fa8547c47e51bd3bc6d2a7` داشت. پس از fetch و اثبات ancestry، ref/index هم‌تراز شد؛ SHA-256 پیش/پس ۹۴۸ فایل کاری یکسان ماند. commit محصول `5c06a47916f73e05d429071a57e66173cc0a0ef3` پوش شد و PR #515 با merge commit `5c060f089f44471d60b1ba3a4c021cf0ece09f1c` در `main` مرج شد. هم‌اکنون ۳۸ فایل محصول در `main` tracked است.
- **انحراف فرآیند ثبت‌شده:** برای هم‌ترازسازی ref/index از `git reset --mixed` غیرمخرب استفاده شد، در حالی که ترجیح ثبت‌شده «بدون reset» بود. پیش از آن backup موقت گرفته و بعد از آن byte/hash همهٔ ۹۴۸ فایل کاری تطبیق شد؛ هیچ `clean` یا حذف فایل کاری انجام نشد. این deviation پنهان نمی‌شود و در نشست‌های بعد باید روش سازگار با محدودیت مالک انتخاب شود.
- **CI نهایی:** اجرای `50818597339` و اجرای تکراری `50818706486` هر دو با نتیجهٔ `success` تکمیل شدند؛ `check-protected-files` سبز و دو site probe skipped بودند. انتظار اولیه با سقف ۱۸۰ ثانیه به timeout رسید، ولی بررسی‌های بعدی تا completion سبز شدند؛ `gh run watch` استفاده نشد.
- **بستهٔ نصبی:** [wp-persian-extractor-1.0.0.zip](https://drive.google.com/file/d/1RK_3k78XqreuPXTcAVTaMDiGnqvdaNh5/view?usp=drivesdk)، Drive ID `1RK_3k78XqreuPXTcAVTaMDiGnqvdaNh5`، checksum ID `1utJL48nPYe5tN8xda6tE-1gDyqGrQtfA`؛ ۹۳۴ فایل، `17,058,077` بایت، SHA-256 `75bae5a8c1351a71208e8cf15176143c3404ee01a594ba7ca262262ffb071950` و MD5 `b663d7cde27afe6868f77a2f996a9b11`. visibility `PRIVATE` و owner حساب متصل مالک است؛ size/MD5 و checksum دانلودشده تطبیق شد.
- **محتوای بسته/QA:** ZIP ریشهٔ استاندارد `wp-persian-extractor/`، portable `vendor/`، فونت‌های Vazirmatn و متریک‌های TCPDF دارد. CRC و تطابق byte-to-byte همهٔ ورودی‌ها با منبع سبز بود. package smoke از ZIP استخراج‌شده با `package_smoke_rc=0` پذیرش ۷۱۵ فایل PHP، XLSX دو شیت `8,074` بایتی، PDF `56,601` بایتی و نبود fallback فونت را تأیید کرد. suite قبلی Stage 2/3/4 با `suite_rc=0` پاس شده بود؛ اسکریپت موقت آن در sandbox تازه نبود و اجرای مجدد آن ادعا نمی‌شود.
- **منبع کامل:** `deliverables/wp-persian-extractor-stage4-source.md` با ۳۲/۳۲ code block exact، `234,687` بایت و SHA-256 `1fe04d91ba7260661466bd066acb20536adc01285fde5bbc24d6319078f44252` بازتولید شد. Drive ID سند `1y1oZgvcPGQhe_J0FcchCQBl5abFnPPi3` و checksum `1pHpOANPBUlZ3RcxnICBCY4QvsB15dDHM` است؛ هر دو private و MD5 منطبق‌اند.
- **تفکیک Git/ZIP:** درخت تولیدی `vendor/` و آرتیفکت‌های `deliverables/` با `.gitignore` خارج از Git هستند؛ `composer.lock` برای بازسازی vendor در مخزن است و vendor کامل فقط داخل ZIP نصبی تحویل شده است. راهنمای نصب این تفاوت را صریح می‌کند.
- **مرز گواه:** نتایج stub/PHP-WASM و package smoke جای فعال‌سازی WordPress واقعی، دانلود مرورگر، rendering Excel، visual shaping فارسی PDF و `error_log` سایت را نمی‌گیرند. نصب روی سایت انجام نشده و این موارد هنوز verify نشده‌اند.
- **قدم بعدی:** مالک پیش از نصب پشتیبان بگیرد و ZIP کامل را با گزینهٔ جایگزینی آپلود کند؛ افزونهٔ 0.1.0 را پیش از جایگزینی حذف نکند چون `uninstall.php` می‌تواند تنظیمات/لاگ را حذف کند. سپس پرامپت **Stage 5 (REST API/امنیت)** را بفرستد. Stage 5/6 شروع نشده و **دو مرحله باقی مانده است**.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor: `4/6` مرج و بسته‌بندی‌شده، **۲ مرحله باقی‌مانده (5 و 6)** و integration واقعی وردپرس هنوز باز.

## ۲026-12-20 | مرحله ۴ «WP Persian Extractor» از نظر کد و QA محلی کامل شد؛ تحویل بسته و integration واقعی هنوز باز است

- **دامنهٔ انجام‌شده:** XLSX با PhpSpreadsheet، PDF با TCPDF و Vazirmatn، helper مشترک، fallback فونت، پیش‌نمایش تحلیل در همان صفحه، دانلود JSON تحلیل، داشبورد ۱۱کارت، Composer portable، فونت/متریک، readme و کاتالوگ فارسی تکمیل شد. قرارداد list-based `get_fields()` interface و هفت extractor به baseline مراحل ۲/۳ بازگشت و تطبیق exact آن تأیید شد.
- **رفتار نهایی:** چهار فرمت CSV/JSON/XLSX/PDF و دو action تحلیل با nonce/capability کار می‌کنند. فیلدهای لازم analyzer خودکار merge می‌شوند؛ حتی انتخاب فقط `post_id,title` باعث صفر/خالی کاذب در content، categories، links یا SEO نمی‌شود. فیلدها/فیلترهای تب فعال حفظ و سایر نوع‌ها با حداقل فیلد لازم استخراج می‌شوند و انتخاب خالی نوع‌ها به تب فعال با همان merge fallback می‌کند. داشبورد هر ۱۱ metric از جمله `posts_without_category` را نمایش می‌دهد.
- **QA نهایی با `suite_rc=0`:** PHP 8.1.34 token parser هر ۷۱۵ فایل شامل vendor و parser مستقل ۲۳ فایل دست‌نویس را پذیرفت؛ Stage 2 `posts=10 pages=1 meta=2 links=3 multi_types=7` و Stage 3 `json_types=7 csv_rows=3 summary_keys=11 multi_csv_rows=3` سبز ماند. XLSX `15645` بایت/۸ شیت، PDF `87155` بایت/۱۵ صفحه/۱۲۱ نوشته با chunks `50/50/21`، fallback `128609` بایت، preview با ۱۱ metric و بدون raw transient، analysis JSON `1654` بایت، dashboard `cards=11 formats=4 analysis_buttons=2` و دانلودهای admin XLSX `8121`/PDF `56283` بایت همگی سبز بودند؛ error log هر harness خالی بود.
- **بستهٔ وابستگی/ترجمه:** هفت package portable با content-hash `7eae54478a27dd2d2d2d5fafd0708fce`؛ vendor smoke، `composer validate` و install dry-run موفق با warningهای غیرمسدودکننده. PO شامل ۱۵۶ occurrence و ۱۲۴ msgid یکتا با پوشش کامل است. `git diff --check`، JS syntax، ساختار هشت‌شیت XLSX، هش فونت‌ها و نبود مسیر موقت در metadata سبز است.
- **تحویل منبع:** `deliverables/wp-persian-extractor-stage4-source.md` شامل ۳۲ code block کامل و exact از همهٔ فایل‌های متنی خارج از vendor است؛ حجم `232698` بایت و SHA-256 `6d8e1b5a9508cdf8b3c91e8f7758dea541e41734a12a123049a7ca77b574cf6a`. `vendor/` و باینری‌های فونت در workspace هستند و در سند متنی تکثیر نشده‌اند.
- **مرز گواه:** این نتایج stub/PHP-WASM هستند. WordPress واقعی، فعال‌سازی، دانلود واقعی مرورگر، rendering واقعی Excel، visual shaping فارسی PDF و `error_log` سایت هنوز verify نشده‌اند؛ بنابراین delivery-ready اعلام نمی‌شود.
- **وضعیت گیت/قدم بعدی:** HEAD همچنان `ba2d761` روی `arena/4faa0c39-s-a-1` است؛ Stage 1 پوش‌شده و Stage 2/3/4 **uncommitted/unpushed** هستند. هیچ Stage 5، commit/push تازه، ZIP، Drive، tag/release، workflow یا live-site action انجام نشده است. قدم بعدی فقط با دستور صریح مالک: Stage 5 (REST API/امنیت)، سپس Stage 6 (تست/مستندسازی/بسته‌بندی).
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor: `4/6` از نظر کد و QA محلی، **۲ مرحله باقی‌مانده (5 و 6)** و integration واقعی وردپرس هنوز باز.

## ۲026-12-20 | مرحله ۳ «WP Persian Extractor» پیاده‌سازی و از نظر محلی آزموده شد؛ کد کامل تحویل شد، بدون commit و بدون شروع مرحله ۴

- **دامنهٔ انجام‌شده:** پنج فایل جدید `includes/exporters/interface-exporter.php`، `class-csv-exporter.php`، `class-json-exporter.php`، `includes/class-analyzer.php` و `includes/class-export-handler.php`؛ همچنین نسخهٔ کامل هفت فایل integration/UI/metadata شامل `class-plugin.php`، `class-admin-settings.php`، `admin/views/settings-page.php`، `admin/css/admin.css`، bootstrap، `readme.txt` و فایل ترجمه. نسخهٔ افزونه و `meta.version` اکنون `1.0.0` است.
- **رفتار:** CSV با BOM UTF-8، جداکنندهٔ ذخیره‌شونده `,`/`;`، هدر فارسی، `fputcsv` با escape خالی، join آرایه‌ها با `|`، خنثی‌سازی formula injection و ستون `_type` با union فیلدها برای چندنوع. JSON دقیقاً `meta/summary/selections/data` دارد. Analyzer هر ۱۱ کلید عددی را همیشه برمی‌گرداند و میانگین `strlen` محتوای نوشته‌ها و برگه‌های دارای `content` را محاسبه می‌کند. Handler نوع تکی، لیست نوع‌ها و selections انجمن‌شده را پشتیبانی می‌کند؛ single از `manager.extract` و multi از `extract_multi` استفاده می‌کند.
- **UI و امنیت:** هر هفت تب checkboxهای واقعی فیلد و فیلترهای مرتبط دارند؛ دکمه‌های «استخراج و دانلود CSV/JSON» فرم استاندارد `admin-post.php` هستند و به JavaScript وابسته نیستند. `manage_options`، nonce تنظیمات و nonce مستقل export، sanitize/escape، `sanitize_file_name`، هدرهای attachment/nosniff/noindex و `exit` پیاده شد. sanitize خروجی format-aware است تا ساختار CSV/JSON خراب نشود.
- **QA موفق نهایی:** `php-parser` و `token_get_all(..., TOKEN_PARSE)` در PHP `8.1.34` هر ۱۹ فایل PHP را پذیرفتند؛ `git diff --check` و guard `ABSPATH` برای ۱۹/۱۹ سبز. Behavioral harness: `ALL TESTS PASSED` با `json_types=7 csv_rows=3 summary_keys=11 multi_csv_rows=3`؛ رندر هر هفت تب، bootstrap/auto-loading/getter/hook، دانلود مستقیم و admin-post کامل همگی `ALL TESTS PASSED` داشتند؛ رگرسیون مرحله ۲ نیز `posts=10 pages=1 meta=2 links=3 multi_types=7` بود. پس از هر اجرا `error_log` همان harness خالی بود. نمونهٔ واقعی CSV دارای BOM و دقیقاً ۳ خط و نمونهٔ JSON دارای چهار بخش و ۱۱ metric عددی است.
- **باگ یافت و رفع‌شده:** regex اعتبارسنجی MIME به‌دلیل delimiter `#` و `#` داخل character-class warning تولید می‌کرد؛ تست دانلود آن را گرفت و با delimiter `~` رفع شد. جزئیات در `BUG-20261220-02`.
- **مرز گواه:** این‌ها آزمون stub/PHP-WASM هستند. نصب و فعال‌سازی واقعی وردپرس، بازکردن واقعی در Excel فارسی، کلیک واقعی مرورگر و `error_log` سایت هنوز بررسی نشده‌اند و از نتایج harness استنتاج نمی‌شوند.
- **وضعیت گیت/تحویل:** مرحله ۱ در `ba2d761` پوش شده؛ مراحل ۲ و ۳ روی `arena/4faa0c39-s-a-1` **uncommitted/unpushed** هستند. هیچ ZIP/Drive upload، tag، release، workflow یا تغییر سایت زنده انجام نشده است. کد کامل ۱۲ فایل جدید/تغییریافتهٔ مرحله ۳ + نمونه JSON و CSV سه‌خطی در پاسخ نهایی همین نوبت تحویل شد.
- **قدم بعدی:** انتظار تأیید صریح مالک؛ مرحله ۴ شروع نشده و بدون دستور تازه مجاز نیست.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor: `3/6` از نظر کد و QA محلی، با ۳ مرحلهٔ باقی‌مانده و integration واقعی وردپرس هنوز باز.

## ۲026-12-20 | مرحله ۲ «WP Persian Extractor» پیاده‌سازی و از نظر محلی آزموده شد؛ کد کامل تحویل شد، بدون commit و بدون شروع مرحله ۳

- **دامنهٔ انجام‌شده:** دقیقاً interface، هفت extractor و `WP_PE_Extract_Manager`؛ نه فایل جدید/تغییریافته شامل `includes/class-plugin.php` در درخت کاری شاخهٔ `arena/4faa0c39-s-a-1` موجود است. داده فقط در حافظه برگردانده می‌شود؛ هیچ CSV/JSON/XLSX/PDF، ZIP مرحله ۲، UI تازه، extraction hook، REST/AJAX endpoint، آپلود Drive، release/tag/workflow یا تغییر سایت زنده ساخته نشده است.
- **رفتار:** فیلدها و فیلترهای درخواست‌شده برای posts/pages/postmeta/users/comments/links/seo؛ `meta_keys` اجباری با رشتهٔ comma-separated یا آرایه؛ canonical key `postmeta` با alias `meta`؛ `fields=[]` یعنی همهٔ فیلدها؛ `extract_multi` نتایج را با کلید نوع داده برمی‌گرداند. برای Users فیلتر `search` و برای SEO فیلترهای `post_type`، `post_id` و `source_plugin` نیز پوشش داده شد. افزودن extractor اکنون فقط class تازه + ثبت در manager لازم دارد؛ `class-plugin.php` فایل‌های `includes/extractors/class-*.php` را خودکار بار می‌کند.
- **QA موفق:** PHP `8.1.34` WASM با DOM؛ parser خود PHP (`TOKEN_PARSE`) و `php-parser` مستقل هر ۱۴ فایل PHP را قبول کردند؛ `git diff --check` سبز. harness رفتاری با stubs و تبدیل warning/notice به exception خروجی `ALL TESTS PASSED` و `posts=10 pages=1 meta=2 links=3 multi_types=7` داد؛ همهٔ فیلترها، alias، fallback/Yoast/Rank Math و هر هفت نوع در یک `extract_multi` پوشش یافت. smoke-test بارگذاری واقعی `class-plugin.php` و auto-loader/getter نیز `ALL TESTS PASSED` داد و `error_log` تولیدشده در هر دو harness خالی بود. آرگومان‌های query با منبع رسمی WordPress 6.4 (`WP_Query`, `WP_User_Query`, `WP_Comment_Query`) تطبیق شد.
- **مرز گواه:** این‌ها آزمون stub/PHP-WASM هستند، نه integration test روی نصب واقعی وردپرس. فعال‌سازی واقعی، رفتار با داده و افزونه‌های واقعی و `error_log` واقعی سایت هنوز تأیید نشده‌اند و نباید از نتیجهٔ harness استنتاج شوند. استخراج «ده نوشته» نیز در fixture ده‌تایی stubs تأیید شد.
- **وضعیت گیت/تحویل:** مرحله ۱ در `ba2d761` پوش شده؛ مرحله ۲ **commit/push نشده** و مجوز تازه‌ای برای آن گرفته نشده است. کد کامل ده فایل در کدباکس‌های جدا + نمونهٔ PHP manager در پاسخ نهایی همین نوبت تحویل شد. قدم بعدی صرفاً انتظار تأیید صریح مالک است؛ مرحله ۳ شروع نشده و بدون دستور تازه انجام نمی‌شود.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor: `2/6` از نظر کد و QA محلی، با ۴ مرحلهٔ باقی‌مانده و integration واقعی وردپرس هنوز باز.

## ۲۰۲۶-۱۲-۲۰ | ZIP مرحله ۱ «WP Persian Extractor» در گوگل درایو تحویل شد

- کامیت `ba2d761` شامل ۹ فایل افزونه و حافظه روی `arena/4faa0c39-s-a-1` پوش شد. آپلود release asset گیتهاب با `EOF` ناموفق ماند؛ هیچ ریلیز عمومی یا تگی ساخته نشد، draft خالی `490070075` باقی است و workflow جایگزین هرگز ساخته نشد. سپس مالک مسیر تحویل را به گوگل درایو تغییر داد.
- **تحویل نهایی Drive:** `wp-persian-extractor-0.1.0.zip`، شناسه `1z6WRXcanSXeTjy-KNz0ZTL3pLm0Neu7o`؛ [دانلود مستقیم](https://drive.google.com/uc?id=1z6WRXcanSXeTjy-KNz0ZTL3pLm0Neu7o&export=download) · [نمایش فایل](https://drive.google.com/file/d/1z6WRXcanSXeTjy-KNz0ZTL3pLm0Neu7o/view?usp=drivesdk). فایل ۹ فایل افزونه، ۸٬۲۳۲ بایت، SHA-256 `8c4f507328a4ff131d830485ae9959d4012ffff3103c9c8621a60b953d0900d4` و MD5 `add03df429c098eaee44c29d95a3b120` دارد؛ حجم و MD5 پس از آپلود با متادیتای Drive تطبیق شد.
- دسترسی فایل `PRIVATE` و مالک آن حساب متصل مالک است؛ دسترسی عمومی اضافه نشد. کپی محلی در `deliverables/` با `.gitignore` مستثنا شده و ZIP کامیت نشده است. مرحله ۲ شروع نشده و سایت زنده تغییر نکرده است؛ قدم بعدی انتظار دستور مالک است.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ WP Persian Extractor همچنان `1/6` تحویل‌شده.

## ۲۰۲۶-۱۲-۲۰ | مرحله ۱ «WP Persian Extractor» تحویل شد؛ اسکلت افزونه، منو و تنظیمات RTL (منتظر تأیید مالک)

- پیاده‌سازی مرحله ۱ در پوشهٔ `wp-persian-extractor/` (۹ فایل): فایل اصلی با هدر استاندارد، ثابت‌های `WP_PE_VERSION`/`WP_PE_PATH`/`WP_PE_URL`، محافظت `ABSPATH`، فعال‌سازی با `dbDelta` برای جدول `wp_pe_logs` (`id, user_id, action, payload, created_at`)، بارگذاری text domain در `init`؛ کلاس singleton با `admin_menu` و capability `manage_options`؛ صفحهٔ تنظیمات با آیکون `dashicons-database` و عنوان «استخراج داده‌های سایت»، ۷ تب (نوشته‌ها، برگه‌ها، فیلدهای سفارشی، کاربران، دیدگاه‌ها، لینک‌ها، سئو) با placeholder «این بخش در مرحله بعد پیاده‌سازی می‌شود»، ذخیرهٔ فقط تب فعال در `wp_pe_settings` با Settings API و `sanitize_callback`؛ `admin.css` فقط با خصوصیات منطقی، `dir="rtl"` و کلاس `rtl` روی body؛ `uninstall.php` حذف option و جدول؛ فایل `.po` فارسی، `readme.txt` و `admin.js` Vanilla.
- امنیت: `if (!defined('ABSPATH')) exit;` در همهٔ فایل‌ها، nonce از طریق `settings_fields()`، escape با `esc_html`/`esc_attr`/`esc_url`، sanitize با `sanitize_text_field`/`sanitize_key`/`wp_unslash`؛ سازگار با PHP 8.1 و وردپرس 6.4+؛ بدون `gh run watch` و بدون اسکن اضافه.
- بازبینی نهایی: callback فیلتر `admin_body_class` به نوع رشته‌ای وردپرس اصلاح و کلاس‌های `rtl`/`wp-pe-rtl` فقط به صفحهٔ افزونه محدود شد؛ بررسی `manage_options` در render و فرمت `PRIMARY KEY  (id)` برای `dbDelta` نیز اعمال شد.
- PHP CLI در سندباکس نیست (`php: command not found`) پس `php -l` اجرا نشد؛ سینتکس هر ۵ فایل PHP با `php-parser` خارج از مخزن بررسی و همه موفق بودند. تست runtime/فعال‌سازی وردپرس در این محیط انجام نشده است. هیچ استخراج داده‌ای پیاده‌سازی نشد (طبق دامنهٔ مرحله ۱).
- قدم بعدی: انتظار تأیید مالک؛ مرحله ۲ فقط پس از تأیید و ارسال پرامپت مرحله ۲ شروع می‌شود.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ پروژهٔ WP Persian Extractor: مرحله ۱ تحویل شد، ۵ مرحله باقی است.

## ۲۰۲۶-۱۲-۲۰ | معرفی پروژهٔ جدید «WP Persian Extractor» دریافت شد؛ بدون کد، منتظر مرحله ۱

- دستور مالک: خوانش `SESSION-STATE.md` → `.memory/wiki/hot.md` → `.memory/wiki/roadmap.md` + رعایت کامل `AGENTS.md` (۱۰ تلهٔ ممنوعه، ممنوعیت `gh run watch`، به‌روزرسانی هم‌زمان `.memory/` و `SESSION-STATE.md`)؛ بدون اسکن اضافه و بدون تولید مقاله؛ اجرای دقیق پرامپت معرفی پروژه.
- پروژهٔ معرفی‌شده: افزونهٔ اختصاصی وردپرس «WP Persian Extractor» با رابط فارسی/RTL، استخراج نوشته/برگه/postmeta/کاربر/دیدگاه/لینک/سئو، فیلتر و داشبورد تحلیل، خروجی CSV/JSON/XLSX/PDF، REST API و لاگ؛ ۶ مرحله به‌ترتیب (۱ اسکلت/منو/تنظیمات RTL، ۲ موتور استخراج، ۳ CSV/JSON/summary، ۴ XLSX/PDF/داشبورد، ۵ REST API/امنیت، ۶ تست/مستندسازی/بسته‌بندی).
- اقدام این نشست: هیچ کد افزونه‌ای نوشته نشد؛ فقط تأیید کوتاه فارسی طبق «وظیفهٔ فعلی» ارسال شد و منتظر ارسال مرحله ۱ از سوی مالک است. هیچ `gh run watch`، هیچ `git add -A` و هیچ تغییر سایت زنده‌ای انجام نشد.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` بسته)؛ پروژهٔ جدید WP Persian Extractor هنوز در مرحلهٔ ۰ (منتظر مرحله ۱) است.

## ۲۰۲۶-۱۲-۲۰ | نسخهٔ 2.50.30 و دلتا تحویل شد؛ مالک نصب زنده را گزارش کرده (پروب مستقل باز)

- درخواست: بازطراحی مینیمال هیروهای اصلی به‌جز رتبه‌بندی؛ حدود ۷۰٪ سفید، خاکستری روشن، کهربایی و سرمه‌ای.
- **تحویل:** دلتا از نسخهٔ نصب‌شدهٔ `2.50.29`: `deliverables/sa-delta-2.50.29-to-2.50.30.zip` (۸ فایل، 342,614 بایت، SHA-256 `a10186cebeaf935569a8fbd36162ea1d44971549ae05a33ec5c4958bb7e91633`) و فایل `.sha256`؛ هر دو در پوشهٔ Drive `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz` آپلود شدند. [دانلود ZIP](https://drive.google.com/file/d/1vTjiqkKG-X-RBsQbCleyUXwur4nA7nyw/view) · [فایل SHA-256](https://drive.google.com/file/d/1eDdNzYzaRK4zwrHitvEU4t_NzDydCjfe/view).
- ZIP کامل QA: `deliverables/sa-gp-child-2.50.30.zip`, SHA-256 `b21f4ca5e2b03f658699b34c04e6f5c673a25650ba4565dace10d95935bf5a0d`; baseline `tools/gp-release/baselines/2.50.30.json` (۶۰۰ فایل).
- `test_v01_and_build.py`, minifier `--check` و `git diff --check` موفق‌اند. PHP CLI و مرورگر اجرا نشدند؛ runtime و visual QA تأیید نشده‌اند.
- وضعیت به‌روز بر اساس گزارش مالک در همین نشست: `2.50.30` روی سایت زنده نصب شده است؛ نسخه/ظاهر پس از نصب از این نشست مستقلاً پروب نشده. گزارش: `docs/live-site/theme-2.50.30-live-status-2026-12-20.md`.

## ۲۰۲۶-۱۲-۲۰ | **انتشار رسمی `sa-gp-child` `2.50.28 → 2.50.29` تکمیل شد**

- **نسخه:** `2.50.29` هماهنگ در `style.css`، `functions.php`، `tools/gp-release/build.py`، دو سمت version hunk در `theme.patch` و نگهبان نسخهٔ آزمون.
- **ZIP تولیدی:** `deliverables/sa-gp-child-2.50.29.zip` — ۶۰۰ فایل، 28,730,066 B، SHA-256 `e345473eee8da9fb84a3761b75efd4eda41355cd767a922c2a2ab8b6c52a6a05`، MD5 `5015f29ecfb8c43ba61a8c3e12d208f5`.
- **دلتا از نسخهٔ فعال 2.50.28:** `deliverables/sa-delta-2.50.28-to-2.50.29.zip` — ۹ فایل، 359,055 B، SHA-256 `30bb4ee811285e097b5009b2dec86e616df81aa8bcb63906024ec40be87e6b48`، MD5 `f239e8bc9dabbfdf283ddd08d4abce2e`. فایل‌ها: `CHANGELOG.md`, `assets/css/child.css`, `assets/css/child.min.css`, `assets/css/m3.css`, `assets/css/m3.min.css`, `functions.php`, `inc/accessibility.php`, `inc/template-tags.php`, `style.css`.
- **Baseline:** `tools/gp-release/baselines/2.50.29.json` — ۶۰۰ فایل، SHA-256 `e4e457adcb04388f8aee5260758d8fac459b966fcf3a6f8905ea28f2573a5310`؛ baseline نسخهٔ قبلی دست‌نخورده.
- **QA انتشار:** `python tools/gp-release/build.py` موفق؛ `test_v01_and_build.py` با baseline جدید سبز (۶۰۰ فایل)، V01/V02 static و `minify-css.py --check` سبز. PHP CLI نصب نیست؛ آزمون‌های runtime PHP به همین دلیل اجرا نشدند. `build.sh` لازم نبود چون منبع 2026 تغییر نکرد.
- **منابع/اسناد:** changelog ریشه و changelog خود پوسته به‌روز شدند. نسخهٔ QA موقت 2.50.28 پیش از انتشار محفوظ/بی‌اثر است؛ فقط بستهٔ `2.50.29` و دلتا خروجی‌های رسمی‌اند.

## ۲۰۲۶-۱۲-۱۹ | **چیپ‌های کلمه‌ای شهرستان‌ها به‌جای کارت‌های کادردار + نسخه `2.50.27 → 2.50.28` تحویل‌شده (نشست `arena/e34f795e`)**

- **درخواست مالک (۳ اسکرین‌شات):** «نام شهرستان‌های هم‌استانی و لیست شهرستان‌ها که هر نام در کادر است، به صورت کوچک و کلمه‌ای تغییر کند — نمونهٔ همین مدل در سایت هست؛ کادردارهای ستونی → کلمه‌ای.» (اسکرین‌شات ۳ = چیپ‌های فیلتر صفحهٔ استان = مرجع.)
- **`single-city.php`:** بخش `#neighbor-counties-section` — گرید `sm:grid-cols-2 lg:grid-cols-4` با `<article sa-card-linked sa-reveal>` + زیرنویس + `sa-stretched-link` حذف → `<ul class="flex flex-wrap gap-2 list-none">` با چیپ‌های `inline-flex items-center px-3 py-1.5 rounded-lg bg-surface border border-line text-sm font-bold text-ink hover:bg-petrolSoft hover:text-petrol hover:border-petrol transition-colors` (کلاس‌های عین چیپ‌های v2.50.1)؛ پیشوند «شهرستان » با regex حذف؛ توضیح حذف؛ `data-sa-relation` + شناسهٔ بخش برای لینک پرش پابرجا.
- **`archive-city.php`:** کارت‌های `sa-city-hub-chip` (`__title/__sub/__arrow`) → `<div flex flex-wrap gap-2>` با `<a sa-city-hub-chip inline-flex ...>` فقط نام خام (`$sa_citem['name']`)؛ **۴ `data-sa-hub-*` حفظ** (JS `sa-2026.js:452+` با textContent+keywords کار می‌کند)؛ زیرنویس قدیمی → `title` آنکر؛ `is-capital` با `border-color rgb(var(--sa-brand)/.45)` + رنگ برند + وزن ۸۰۰.
- **`child.css`:** بلوک `.sa-city-hub-chip` → فقط `min-inline-size/overflow-wrap/text-decoration` + اکسنت `is-capital` (رنگ/فاصله از utility های `sa-2026.css` = لایهٔ ۲۱)؛ حذف گرادیان/سایه/`__main/__title/__sub/__arrow`؛ reduced-motion سر جایش؛ `child.min.css` بازتولید.
- **نگهبان:** `test-design-2026.php` — assert قدیمی stretched-link با دو assert تازه (چیپ‌های single-city با `aria-label="<?php echo esc_attr(...)` عیناً + چیپ‌های archive-city با `data-sa-hub-keywords` و بدون `__sub`) جایگزین شد؛ **درس:** اولین اجرا FAIL چون assert متن echo داخل attr را لیترال گرفته بود. ۵۲ PHP-WASM سبز / ۴ محیطیِ از پیش موجود؛ `minify --check`، `test_v01_and_build`، `git apply --check` سبز؛ php-wasm وسط نشست دوباره پاک شد → نصب مجدد.
- **دست‌نخورده:** «شهرهای هم‌استانی» بالای منابع (`template-tags.php` + test-sources-last)، آکاردئون بخش‌های شهرستان (test-county-sections)، `archive-province` (کلاس چیپ ندارد).
- **نسخه/ساخت:** `2.50.28` در پنج نقطهٔ نگهبان + هر ۴ رشتهٔ `theme.patch`؛ CHANGELOG تم (`## 2.50.28`) و ریشه؛ `baselines/2.50.28.json` (`599` فایل).
- **تحویل:** دلتا `deliverables/sa-delta-2.50.27-to-2.50.28.zip` (**۷ فایل**: `CHANGELOG.md`, `archive-city.php`, `assets/css/child.css`, `assets/css/child.min.css`, `functions.php`, `single-city.php`, `style.css`؛ **`328,834` B**، MD5 **`e00777e42ef4cd246d79b87cb57642c8`**، SHA-256 **`cfd00042e0fea9992fa9f011b3433d6570c28741465f0fd7b044d56dd8979999`**) در درایو **`1a8rxaqRQ5T65jbVCD34NfmjVwuCZl2oT`** آپلود و MD5-تأیید شد (`.sha256` `1NtRNgVEhqLEBOq0La6Oyzm5esDhz32pi`، `.md5` `1u2YmVyxsPkOEst8PCw-sjfCZQWpn7M2k`)؛ ZIP کامل `sa-gp-child-2.50.28.zip` (`28,726,251` B، SHA-256 **`a2dee40b66e606067ded00faab37c2a54f155915c928da97c95f26190d1c5df0`**، MD5 `26ea6a45f8e2a1a49331ff84859d051e`) درایو `18hYIlUzAv7NzzfE2PzL3-hb8dxWFO6ZI`؛ پوشهٔ دلتاها `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`.
- **نکات ادامه:** اگر دلتای 2.50.27 نصب نشده هر دو لازم است (m3 + inc/toc.php)؛ PR از `arena/e34f795e-s-a-1` (از `e50e574`) به `main`.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **فهرست مطالب: پوستهٔ inline در `inc/toc.php` برای سرورِ دارای CSS کهنه + نسخه `2.50.26 → 2.50.27` تحویل‌شده (نشست `arena/aff94a9f`)**

- **بازخورد مالک (اسکرین‌شات ۱۸:۵۹):** «فهرست فقط مونده... بقیه درست شدند» — کارت شناسنامه حذف‌شده ✓ ولی TOC هنوز قرص قرمز/نوار تیرهٔ قدیمی.
- **ریشه‌یابی (مستند):** کد مخزن صفر قانون قرمز/تیره برای TOC دارد؛ `sa_child_asset_version` = `filemtime` (cache-bust)؛ `<style>` داخلی در PHP نیست ⇒ **CSSِ سرور کهنه مانده** — نصب دستیِ مالک `single-province.php` را اعمال کرده ولی `m3.min.css`/`child.css` قدیمی‌اند (یا CDN کوئری‌استرینگ را نادیده می‌گیرد)؛ HTML تازه است چون کارت رفته.
- **راه‌حل (2.50.27):** `inc/toc.php` — `sa_toc_head_skin()` روی `add_action( 'wp_head', ..., 30 )` → `<style id="sa-toc-skin">` با تعریف‌های بلوک «۱۹» **+ `!important`** (کانتینر قاب `2px solid #14161a` + `background:#fff` + `overflow:hidden` + `border-radius:14px`، summary سفید/خط `#d4d4d8`/`border-radius:0`، تیتر بدون قرص، badge/هار `#f4f4f5`، آیکون `background:none`، لیست سفید، لینک و شماره مشکی، فوکوس outline مشکی) — با همان فرایند نصبِ `single-province.php` می‌رسد و روی هر CSS کهنه‌ای می‌نشیند. گیت: `is_singular` + `sa_toc_enabled` + بدون `_sa_no_toc` + `sa_toc_post_types` (شامل guide). کامنت بلوک «۱۹» m3 به این تزریق اشاره می‌کند.
- **نگهبان:** بند ۸ `test-toc` چهار assert تازه (`id="sa-toc-skin"`، `border:2px solid #14161a!important`، `background:#fff!important`، ثبت `add_action( 'wp_head', 'sa_toc_head_skin', 30 )`)؛ ۵۲ PHP-WASM سبز / ۴ محیطیِ از پیش موجود؛ `minify --check`، `test_v01_and_build`، `git apply --check` سبز؛ php-wasm سندباکس جدید پاک بود → نصب مجدد `@php-wasm/node`.
- **نسخه/ساخت:** `2.50.27` در پنج نقطهٔ نگهبان + هر ۴ رشتهٔ `theme.patch`؛ CHANGELOG تم (`## 2.50.27`) و ریشه؛ `baselines/2.50.27.json` (`599` فایل).
- **تحویل:** دلتا `deliverables/sa-delta-2.50.26-to-2.50.27.zip` (**۶ فایل**: `CHANGELOG.md`, `assets/css/m3.css`, `assets/css/m3.min.css`, `functions.php`, `inc/toc.php`, `style.css`؛ **`240,792` B**، MD5 **`9584e525fa026d63eece6fef31ae9c70`**، SHA-256 **`286ab9192ef4ad63b8e6845d38944b148fea1d67a0d32a4cc9aaaae2795a024e`**) در درایو **`18WUSEJ8m6ILK248fQTZTo5upVAn4GRBT`** آپلود و MD5-تأیید شد (`.sha256` `187asXwa8UyQ_-_wF58ZSPuHY6pbBkhrP`، `.md5` `11ke9_RUBpejP5PKorz_4McM58y752alU`)؛ ZIP کامل `sa-gp-child-2.50.27.zip` (`28,725,426` B، SHA-256 **`f026643f3856f3607a3abd70be86e9efa5becc75b8932efe59745d48e43a4f55`**، MD5 `b07d31ba3cf24bd2df26fcd3eb070a4e`) درایو `1530IBeO8WbR90QGJKCM33LjTsx-ALacI`؛ پوشهٔ دلتاها `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`.
- **نکات ادامه:** پاسخ = ریشهٔ مشکل + نصب دلتا + refresh سخت/پاک‌سازی CDN + جایگزینی `m3.min.css` هم در دلتا؛ PR از `arena/aff94a9f-s-a-1` (از `6875661`) به `main`.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **فهرست مطالب: قاب مشکی/طوسی مینیمال + حذف کارت شناسنامهٔ ۳۱ استان + نسخه `2.50.25 → 2.50.26` تحویل‌شده (نشست `arena/9e5acc4c`)**

- **درخواست مالک:** فهرست مطالب ساده/سبک/سفید/مینیمال با ناحیهٔ دورِ واضح («قاب‌بندی مشکی و طوسی»)؛ و حذف بخش «شناسنامه و داده‌های کلیدی استان» از هر ۳۱ استان چون اطلاعات کلیدی تمیز زیر تیتر می‌آید. اسکرین‌شات‌ها ظاهر قدیمیِ سایت زنده (نوار تیره + قرص قرمز) را نشان می‌دهند — کد از 2.50.25 سفید بود و اکنون قاب مشکی/طوسی گرفت.
- **فایکس TOC:** بلوک «۱۹» انتهای `assets/css/m3.css` — بازتعریف `--sa-toc-amber: #14161a`، `-soft/-hover: #f4f4f5` + کانتینر `border: 2px solid #14161a` (شعاع ۱۴ و سایهٔ طوسی)، نوار خلاصه سفید با خط `#d4d4d8`، تیتر بدون قرص، چیپ سرفصل/شماره/هار `#f4f4f5`، فوکوس `outline: 3px solid #14161a`؛ فونت آکاردئون/۴8px/`overflow-wrap` دست‌نخورده؛ `m3.min.css` بازتولید (`--check` سبز).
- **حذف کارت شناسنامه:** `single-province.php` — div `lg:col-span-5` (هدر + `dl`، خطوط ۱۲۴–۱۹۹) با assert عمق div حذف شد؛ ستون محتوا `lg:col-span-7` ← `lg:col-span-12`؛ **یادداشت سرشماری زیر نوار رتبه جابه‌جا شد** (`sa_2026_census_note( sa_fa_digits( (string) $sa_pop_year ), true )`) تا پین‌های `test-rankings.php:832` و `test-design-2026.php:251` بدون تغییر تست سبز بمانند.
- **`theme.patch`:** پچ در کپی موقتِ build اعمال می‌شود (`copytree` ← `git apply`) و سمت قدیمش باید با درخت کاری یکی باشد؛ دو هنک `@@ -157`/`@@ -166` داخل کارت حذف‌شده بودند → **۱۷ خط از پچ حذف شد** (هنک `@@ -89` «به‌روزرسانی: <time>» ماند)؛ `git apply --check` سبز. php-wasm سندباکس جدید پاک بود → نصب مجدد `npm install --prefix /tmp/phpwasm @php-wasm/node`.
- **تست/نسخه/ساخت:** بند ۸ `test-toc` به‌روز (قاب مشکی، خط طوسی، چیپ خاکستری، نبودِ کارت شناسنامه، بودِ census note)؛ ۵۲ PHP-WASM سبز / ۴ شکست محیطیِ از پیش موجود؛ `minify --check`، `test_v01_and_build`، پروتکل ۷/۷؛ `2.50.26` در پنج نقطهٔ نگهبان + هر ۴ رشتهٔ پچ؛ CHANGELOG تم/ریشه؛ `baselines/2.50.26.json` (`599` فایل).
- **تحویل:** دلتا **`sa-delta-2.50.25-to-2.50.26.zip`** (**۶ فایل**: `CHANGELOG.md`, `assets/css/m3.css`, `assets/css/m3.min.css`, `functions.php`, `single-province.php`, `style.css`؛ `239,255` B، MD5 **`445372e17eb97f5608cd9f0ffdecd1c8`**، SHA-256 **`8b0f41f59b2ff9c0e4a391694b8a5a64e0574bcc24de748c5f25242f77d976b2`**) در درایو **`1zYRpv5XhKT_O6AKh3aUgNb1UX1URjp2z`** آپلود و MD5-تأیید شد (`.sha256` `1whQc-1jibEgtr9osCwiU0MJPjbv28siD`، `.md5` `1G02WErwFdvYpbuTTQql010OqtH-MhF1e`)؛ ZIP کامل `sa-gp-child-2.50.26.zip` (`28,723,804` B، SHA-256 **`1fbb8685a2672e94a5876809ca492e3649eb6533563b46c89fb4d64f4f170388`**، MD5 `c4089431d537b8a6e4c98e4f5a51d220`) درایو `1J-DsM3J6HHpIYTpcqUoPHh7g8PPRDyKc`؛ پوشهٔ دلتاها `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`.
- **نکات ادامه:** سایت زنده تا نصب دستی مالک؛ PR شاخه ← `main` برای CI واقعی؛ با هر جابه‌جایی خط بالای `single-province.php:89` هنک `@@ -89` پچ باید دوباره چک شود.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **فهرست مطالب سفید/کهربایی (PR #506) + «راهنمای برگزیده» + نسخه `2.50.25` و دلتا تحویل‌شده (نشست `arena/bd906444`)**

- **مرور PR #506 (به دستور مالک):** PR از قبل MERGED (`e0e1da3`) و دستور را کامل پوشش می‌داد — پوستهٔ یکپارچهٔ سفید/کهربایی `#sa-toc` در همهٔ قالب‌ها (`m3.css` لایهٔ آخر)، بدون تغییر اندازهٔ متن آکاردئون و هدف لمسی ۴8px (بند ۸ `test-toc` نگهبان)، kicker «روایت تحریریه» ← «راهنمای برگزیده» (تنها محل: `single-province.php`). **گلوگاه: دو ورک‌فلوی main قرمز بودند** (Build gates + Release child theme؛ روی `9e42053` سبز) — ریشهٔ محتمل: تغییر فایلِ تم بدون bump نسخه → `baselines/2.50.23.json` ناهمخوان → شکست `test_v01_and_build.py` در هر دو؛ لاگ blob از سندباکس در دسترس نیست (EOF).
- **ادغام/حل:** `origin/main` ← شاخه؛ تنها تعارض دُم `m3.css` (بلوک‌های ۱۶–۱۸ شاخه حفظ + پوستهٔ PR به‌عنوان لایهٔ آخر فایل)؛ `m3.min.css` با `minify-css.py` بازتولید (`--check` سبز). بازبینی تداخل: مارکاپ TOC = `__summary`/`__badge` ← سازگار؛ رگه‌های `child.css` (num سرمه‌ای، هاور `#ede9dd`، `__count` بدون المان) زیر m3 بازنده‌اند — دوباره‌کاری لازم نیست.
- **نسخه/ساخت/تست:** `2.50.25` در پنج نقطهٔ نگهبان + `theme.patch` (هر ۴ رشته)؛ CHANGELOG تم/ریشه؛ `baselines/2.50.25.json` (`599` فایل). ۵۲ PHP-WASM سبز / ۴ شکست محیطیِ از پیش موجود؛ `test-toc` با ادعاهای جدید PASS (۱۰۵ مقاله)؛ `minify --check`، `test_v01_and_build`، پروتکل ۷/۷ سبز.
- **تحویل:** دلتا **`sa-delta-2.50.24-to-2.50.25.zip`** (**۶ فایل**: `CHANGELOG.md`, `assets/css/m3.css`, `assets/css/m3.min.css`, `functions.php`, `single-province.php`, `style.css`؛ `238,838` B، MD5 **`589e2b009ba06ea713d77ea07652f15c`**، SHA-256 **`2656c62a7c58c31ef131d56ffa38291dbed39cd264f0545a4bc32e5d05aff808`**) در درایو **`1h4Z70p50KSprH7UXpR7_ISwM_uRut2AG`** آپلود و MD5-تأیید شد (`.sha256` `1eYu8yeiNQLCsl_vNkh2qA7TxQWqceh99`، `.md5` `1SBhkVODoD61fGiNftaEy1pM7UDXBtZ6Y`)؛ ZIP کامل `sa-gp-child-2.50.25.zip` (`28,723,388` B، SHA-256 **`0ff4b2ffce1eb3015538260f7a140a0c70ad7429a1780ce7786dd6b86cba48db`**، MD5 `28c919042f1831a00feb092991e282ef`) درایو `1o596O-NBAZevPO-fz9PaBb6ljYbTnHqo`؛ پوشهٔ دلتاها `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`.
- **نکات ادامه:** سایت زنده تا نصب دستی مالک؛ PR شاخه ← `main` برای سبزشدن CI واقعی (php) و بستن قرمزی main؛ درس: تغییر فایلِ تم روی main بدون bump+baseline = قرمزی هر دو ورک‌فلوی release.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **رفع باگ منوی همبرگری + نسخه `2.50.24` و دلتا تحویل‌شده (نشست `arena/bd906444`)**

- **باگ/ریشه:** «همبرگری کلاً نمایش داده نمی‌شد» (۳ اسکرین‌شات مالک: fp و `/rankings/`، دکمه به ✕ ولی پنل بدون رندر). ریشه spec‌محور: `#sa-mobile-nav` داخل `<header … backdrop-blur-md …>` بود و `backdrop-filter` ≠ `none` طبق CSS Filter Effects 2 برای فرزندان `position: fixed` بلاکِ containing می‌سازد → `top:4rem;bottom:0` = ارتفاع صفر → پنل/بک‌دپ/شیت رسم نمی‌شدند؛ `initNav()` سالم بود. باگ از کوچِ fp به هدر استاندارد در 2.50.23 آشکار شد.
- **فایکس:** انتقال بلوک کامل پنل (با کامنت `v2.50.24 (۱۴۰۵/۰۹/۲۹)`) به سطح `body` بلافاصله بعد از `</header>` — `header.php` ۲۰۰ خط (`</header>` :137، پنل :147→انتها، input :160)؛ `theme.patch` هدر `@@ -159,7 +159,7 @@`؛ fixture آینه‌ای هم منتقل شد. ظاهر شیشه‌ای هدر دست‌نخورده.
- **نسخه/ساخت/تست:** `2.50.24` در `style.css:8` + `functions.php:17` + `build.py:19` + هر ۴ رشتهٔ `theme.patch` + نگهبان `test-seo-coord-archive-fixes.php:617`؛ CHANGELOG تم/ریشه ثبت شد؛ `baselines/2.50.24.json` (`599` فایل)؛ ۵۲ PHP-WASM سبز / ۴ شکست محیطیِ از پیش موجود؛ `minify --check`، `test_v01_and_build` و پروتکل حافظه سبز.
- **تحویل:** دلتا **`sa-delta-2.50.23-to-2.50.24.zip`** (**۴ فایل**: `CHANGELOG.md`, `functions.php`, `header.php`, `style.css`؛ `216,754` B، MD5 **`b01879160d760da7f83355f4319e4665`**، SHA-256 **`ca7ec4095f20ac107421b985fcd716dad1096bcb9f8723cdaf4df277296fee3e`**) در درایو **`1PR7gtRJs4HWGMzkvKUrDYsTjGiHMJOs3`** آپلود و MD5-تأیید شد (`.sha256` `1I5dyFok8RgpOyyRlrKggwbVl9vfb2N0b`، `.md5` `1u3gHWaY_Y_98VH-d92lZnjxnVi-M6s2u`)؛ ZIP کامل `sa-gp-child-2.50.24.zip` (`28,721,944` B، SHA-256 **`5fa218c70b7eaa782cafedc0f7690c65821d5d36281f99362e4ee969aa7da2cc`**، MD5 `ada40a07c189eb8544be99e6bdcd9e95`) درایو `1PGlTKAqpgz2OOJunWf4fxBm5C-isiaDd`؛ پوشهٔ دلتاها `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz`. لینک در پاسخ نهایی.
- **نکات ادامه:** سایت زنده تا نصب دستی مالک؛ `delta.py` پوزیشنال‌هایش PATH است؛ بررسی پچ از داخل پوشهٔ تم؛ هیچ تستی به داخل‌بودن پنل در header گیر نمی‌دهد؛ `tests/` داخل zip کامل نیست.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **بازطراحی سراسری مالک + نسخه `2.50.23` و دلتا تحویل‌شده (نشست `arena/bd906444`)**

- **بازطراحی (بلوک «۱۸» `m3.css` + ویرایش `child.css`):** پالت ۸۰٪ سفید (`--sa-canvas`/`--sa-surface` = `255 255 255` برای همهٔ پالت‌ها + `--sa-line: 201 209 224`)، خط آبی `4px` با `currentColor` و تیتر `800` بجای کادرِ بژ در همهٔ عناوین داخل مقالات/بخش‌ها (`entry-content h2`، `faq/sources/footnotes`، هدر آرشیو/مقاله/بخش، `single-attraction`، `.sa-2026-prose h2/h3/h4`، `main h2.font-extrabold`)؛ **استثناهای دست‌نخوردهٔ مالک:** `:not([id="story-heading"])` («داستان») و `:not(.font-bold)` (شناسنامهٔ شهرستان). تیترهای تک‌خطی با بیضی (`.sa-section__title`/`.sa-card__title`/`.sa-card-linked h3`)؛ فهرست مطالب = کارت سفید اِلِواتِد با چیپ کهربایی (`#fdf3d7`) و حلقهٔ `#fbbf24`؛ `.sa-2026-prose` با `16px`/رنگ کامل؛ فیلدهای فرم موبایل `≥16px` (ضد زوم iOS)؛ `.sa-rank__tile-label` بولد.
- **گنجینهٔ دیدنی‌ها:** هیروی `archive-attraction.php` سفید (`bg-white text-ink border-line`) + چیپ فعال `bg-petrol` + دکمهٔ «ثبت تجربه» سرمه‌ای؛ `single-attraction` با پالت سفیدِ سراسری هم‌رنگ شد (CTA سرمه‌ای مانند city حفظ شد).
- **صفحهٔ نخست:** `front-page.php` ← `get_header()`/`get_footer()` استاندارد + `<main id="primary" tabindex="-1">` (هدر/فوتر `home` دیگر بارگذاری نمی‌شوند).
- **نسخه/تحویل:** `2.50.23` در `style.css`+`functions.php`+`build.py`+`theme.patch` (هر۴ سطر) + نگهبان نسخهٔ `test-seo-coord-archive-fixes.php`؛ `baselines/2.50.23.json` (`599` فایل) ساخته شد و `test_v01_and_build.py` سبز. دلتا **`sa-delta-2.50.22-to-2.50.23.zip`** (`14` فایل، `363,529` B، MD5 **`ec279b7146615361956e02d19c234585`**، SHA-256 **`d3fa6b845a487a91de411e0a443f57ac87ec26b9f90f83a7062a4a1e0ca9f391`**) در درایو **`1ZhCPJ77e5bTDwsW018sxXakxwiles2Ku`** آپلود و MD5-تأیید شد؛ ZIP کامل `b450928d…f3995bb` در `deliverables/`. سایت زنده تا نصب دستی مالک روی `2.50.22` می‌ماند.
- **تست:** ۵۲ PHP-WASM سبز / ۴ شکست محیطیِ از پیش موجود؛ `minify --check` و `test_memory_protocol` ۷/۷ سبز.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۹ | **درخواست طراحی مالک (نشست `arena/bd906444`): فوتر آبی تیره + نقطهٔ کهربایی + ستون سمت راستِ منوی همبرگری (در `2.50.23` بسته‌بندی شد)**

- **فوتر:** `footer.php` ← کلاس `sa-footer-dark` و لاک‌آپ سفید (`sa_brand_logo_url('light', 480)`)؛ پس‌زمینه `rgb(var(--sa-brand-dark))` (#1D2D44)؛ دایرهٔ ۷px زرد کهربایی `#fbbf24` با `::before` جلوی هر `li > a` و `li > button`؛ رنگ‌های متن/سرعنوان/حاشیه/hover روشن و کهربایی — بلوک «۱۶» انتهای `assets/css/m3.css` + بازتولید `m3.min.css`. `footer-home.php` (لاک‌آپ سفید `light,480`) و `home.css` همین را برای فوتر صفحهٔ نخست با نقطهٔ کهربایی داخل چیپ‌ها اجرا می‌کنند.
- **منوی همبرگری:** `sa-mobile-glass__sheet` ← ستون سفید `right:0` با `width: min(86vw, 21rem)`، تک‌ستونه، تیتر `0.83rem/800`، بدون سرریز افقی (اسکرول عمودی داخل ستون) — بلوک «۱۷» انتهای `m3.css`. صفحهٔ نخست: `sa-fp-nav` زیر ۶۴۰px ستون سفید سمت راست (لینک‌های `13px` بولد) + بستن با کلیک بیرون در `home.js`.
- **تست/پیش‌نمایش:** `tests/test-brand-logo.php` با لاک‌آپ سفید فوتر هم‌سان شد؛ **۵۱ تست PHP-WASM سبز** (۴ شکست محیطی از پیش موجود: `test-font-loading`, `test-guide-hub` — قالب والد؛ `test-internal-links`, `test-og-card` — `STDOUT`/`STDERR` runner)؛ `minify-css.py --check`، `node --check home.js` و `test_memory_protocol.py` سبز. `docs/audit/responsive-fixture.html` مارکاپ دقیق فوتر + هر دو منو و لینک‌های `m3.css`/`home.css` را گرفت و روی پورت `8093` سرو می‌شود.
- **بدون انتشار:** نسخه/دلتا/`tools/gp-release` تغییری نکرد؛ تغییرات از اسکلت مشترک با بستهٔ بعدی `sa-gp-child` به سایت می‌رسد.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

## ۲۰۲۶-۱۲-۱۶ | وضعیت کانونی پس از تکمیل برنامهٔ ۴فازی (بدون تغییر سایت زنده)

> **نقطهٔ مرجع واحد (۲۰۲۶-۱۲-۱۶):** بندهای تاریخ‌دار پایین‌تر پیشینهٔ تاریخی هستند و ممکن است شمارنده‌های قدیمی (مانند `۳۴۶/۴۸۳`، `۲.۴۶.۱۱`، `۲.۵۰.۲` یا «فاز ۱/۲ در جریان») داشته باشند.

- **فاز ۱ — رتبه‌بندی ملی `2.50.3` ✅ (ادغام و تأیید زنده):** PR #471 (`534dc854`) ادغام و ریلیز `sarzaminaryan-child-v2.50.3` منتشر شد (`49919385310`). بررسی فقط‌خواندنی زنده در ۲۰۲۶-۱۲-۱۶ روی `/rankings/` (مقایسهٔ ۲–۳ شهرستان + فهرست ۳۱ استان/۴۸۳ شهرستان) و `/city/bileh-savar/` (نوار بالای «رتبه در ایران» + عددهای گردشده مانند `۴۶٪`، `۱۶٪`، `۳۱ سال`) تأیید کرد که **`sa-gp-child 2.50.3` هم‌اکنون روی سایت زنده نصب است** (`TD-07` بسته شد). هش بستهٔ کامل: `78424a9c9a08ec00624cdc40f7679c7da7c780768821a19992505f6a87057631` (۵۸۹ فایل، منطبق با `baselines/2.50.3.json`).
- **فاز ۲ — جمع‌آورندهٔ آنالیتیکس ✅ (ادغام و آزموده‌شده روی رانر):** PR #472 (`8dde0fec`) `scripts/collect.py` و `.github/workflows/collect.yml` را مقاوم‌سازی کرد و `Build gates` روی `main` سبز شد (`49921675947`). اجرای دستی فقط‌خواندنی `collect.yml` (`49921692965`) بدون خطای Artifact و با انتشار `GITHUB_STEP_SUMMARY` تأیید کرد که فعلاً **۰ از ۵ Secret** در GitHub Actions تنظیم شده است. راهنما: `docs/ops/ANALYTICS-COLLECT-SETUP.md`.
- **فاز ۳ — `V01`، `V02` و جلفا ✅ (ادغام‌شده در PR #473 / `06cd3ee`):**
  - `V01` (`inc/telegram-bot.php`): در قالب فعال زنده **`sa-gp-child`** از `2.46.3` داخل `tools/gp-release/theme.patch` رفع شده است؛ آزمون رگرسیون واقعی `tools/gp-release/test-v01-telegram-bot.php` (شامل شبیه‌سازی double-sanitize `#21989`) + `tools/gp-release/test_v01_and_build.py` به `build-gates.yml` افزوده شد. هم‌ترازی قالب پایهٔ قدیمی `sarzaminaryan-child/inc/telegram-bot.php` برای bump بعدی (`2.50.4`) در `TD-08` ثبت شد تا نسخهٔ `2.50.3` بی‌دلیل از سایت زنده جدا نشود.
  - `V02` (نمایش خطای PHP): صفر فراخوانی نمایش خطا در کد قالب/gp-release و صفر فایل تصویری خصوصی (`S80`) در مخزن؛ گارد CI افزوده و چک‌لیست سمت میزبان در `docs/ops/V02-PHP-ERROR-DISPLAY-CHECKLIST.md` ثبت شد (همراه یادداشت لاگ `WP_DEBUG` در `class-cc-otp.php:11`).
  - **جلفا (`asiab-kharabe-waterfall-jolfa`):** بررسی فقط‌خواندنی زنده تأیید کرد نوشته با شناسهٔ **`8086`** در وضعیت **`publish`** است و هنوز نسخهٔ قدیمی HTML ایستا (بدون عکس شاخص واقعی، تنها OG `sa-og/attraction-8086-2de9aa2990.jpg`، ارجاع‌های `[۱]–[۹]` و دو فهرست منابع) را نمایش می‌دهد. علت: `sa_gp_plan()` در `article-zip.php:189–190` بستهٔ `sa-trip-draft/1` را روی `publish` رد می‌کند و `visit-guide.php:8–10` حتی با برگرداندن دستی به `draft` متای `_sa_visit_layout = 'original'` می‌گذارد. جزئیات در بالای `docs/live-site/attraction-tracker/NEXT.md`.
- **فاز ۴ — مستندات و تریاژ ✅:** `docs/ops/TRIAGE-2026-12-16.md` (تریاژ ۷ PR باز، ۵ Issue باز و شاخهٔ `arena/dfebbd05-s-a-1` بدون بستن/حذف خودسرانه)، به‌روزرسانی `docs/ops/TECH-DEBT.md` (`TD-01`–`TD-08`)، `PROJECT_STATUS.md`، `tools/gp-release/README.md` (`2.50.3`)، `docs/live-site/rankings-2.50.3-status.md` و فایل‌های حافظه.
- **توضیح یکدستی شمارنده‌های شهرستان‌ها:** پروندهٔ `tools/wp-agent/data/county-waves.json` روی اسنپ‌شات `2026-12-06` (`299/483`) مانده، موج `w27` تا `2026-12-10` به `346/483` رسید، و صف تحویل نهایی ۱۱نوبتی (`135/135`) در `2026-12-13` بسته شد (`docs/live-site/county-import-delivery-process.md`).
- **وضعیت صف گیت‌هاب و بدهی فنی (۲۰۲۶-۱۲-۱۶):** به دستور مالک، **PR #473** (`06cd3ee`) و **PR #474** (ثبت بدهی) ادغام و تمام **۷ PR بازِ پیشین** (`#446/#423/#421/#389/#373/#304/#179`) و تمام **۵ Issue باز** (`#426/#427/#429/#432/#433`) بسته شدند (**۰ PR باز، ۰ Issue باز**). تمامی موارد باقی‌مانده در `docs/ops/TECH-DEBT.md` (`TD-01` تا `TD-13`) ثبت شده و کار تازه تا دستور بعدی مالک متوقف است.

---

## ۲۰۲۶-۱۲-۱۴ | برنامهٔ اختصاصی الگوی جاذبه‌ها — تصمیم مالک، ۳ پایلوت و پژوهش لنگرها (بدون تغییر سایت)

- **دامنهٔ مالک:** قالب واحد + ۳ پایلوت برای تأیید، بعد گسترش به ۶۰؛ نقشه «شماتیک تمام‌خودکار» از مقصد/پارکینگ/شهر نزدیک/مختصات تأییدشده (سبز خودرو، خط‌چین پیاده، نشان سایت، مقیاس تقریبی؛ بدون ادعای مسیر دقیق) و دانلود SVG؛ امتیاز هر محور یک نمرهٔ واحد از دادهٔ وب + خوانش نظرها، با جملهٔ «پس از پژوهش از سطح اینترنت و نظرات مردم در سایت‌های مختلف…، به ترتیب این‌گونه گزارش شده» و بدون نام منبع در متن نمایان؛ منابع فقط در `report.sources` (پنل «منابع:» + ۴ برچسب اول با «؛»).
- **پایلوت‌ها (از `queue.csv`، نه در `live.csv`):** `ahvaz-karun-riverfront` (اهواز ۲۷۱ / خوزستان ۲۵۷) · `fandoqlu-forest-ardabil` (نمین ۱۴۶ / اردبیل ۳۳) · `shorabil-lake-ardabil` (اردبیل ۱۴۱ / اردبیل ۳۳). پیش‌نویس‌های قدیمی در `docs/live-site/attraction-drafts/{khuzestan,ardabil}/` باید بازنویسی شوند (جملهٔ تکراری، «تجربهٔ میدانی من»، مختصات قدیمی).
- **سند کامل:** `docs/live-site/attraction-tracker/PLAN-2026-12-14-template-3-pilots.md` — تصمیم‌ها، قواعد `sa-trip-draft/1` و whitelist متا، زنجیرهٔ اعتبار عکس، قواعد نقشه و KSES، ۸ محور `sa_trip_axes`، لنگرهای مختصات، وضعیت کاورها، تعارض‌های عددی، پرچم‌های باز و گام‌ها.
- **لنگرهای تازه (فقط Nominatim؛ Overpass در دسترس نیست):** فندقلو relation 9709958 → ۳۸٫۳۹۵۷۳/۴۸٫۵۵۷۵۴ (پارکینگ در OSM ثبت نیست؛ «پارکینگ» در کادر فندقلو خالی)؛ نمین ۳۸٫۴۲۴۰/۴۸٫۴۸۴۰؛ تله‌کابین حیران way 447684919 → ۳۸٫۴۱۷۳۵/۴۸٫۵۷۷۲۵؛ جاده تله‌کابین فندقلو ۳۸٫۴۱۰۸۷/۴۸٫۵۶۹۴۱؛ خانقاه–فندقلو ۳۸٫۳۹۵۰۳/۴۸٫۵۳۲۶۰. اهواز، شورابیل و پل‌ها/پارکینگ‌های ساحلی از قبل ثبت‌اند (سند بخش ۶).
- **کاور:** شورابیل آماده (panoramio، Alireza Javaheri، CC BY 3.0، ۴۹۲۸×۳۲۶۴؛ جایگزین‌ها CC BY-SA 4.0). فندقلو: گزینه‌های تازهٔ تأییدشده `File:Ardebil.jpg` (۴۰۳۲×۳۰۲۴، IranMinaEbrahimi، CC BY-SA 4.0) و سری `Autumn in the Namin Forest 1–12 (Mehr, 2025)` (۱۲۸۰×۸۵۳، Mohammad Dashti، CC BY 4.0) در برابر پانوراما ۱۲۴۷۲×۲۷۷۰. کارون: کاور تأییدشدهٔ با ابعاد کافی **ندارد** (فقط ۱۰۰۰×۶۶۷ «Karun River hosting migratory birds 01» و ۱۰۰۰×۶۶۲، هر دو CC BY 4.0) → نیازمند فایل مالک (`sa-archive`)، اصل Commons یا همان کیفیت پایین.
- **ابزار:** زیر php-wasm گارد `if ('cli' !== PHP_SAPI) exit;` در `tools/visit-lab/preview.php` بی‌صدا ۰ بایت می‌دهد (`PHP_SAPI === 'wasm'`)؛ رفع: پذیرش `cli`+`wasm`. API ویکی‌انبار فقط با `fetch_page`؛ `curl` مستقیم rc=35/000؛ `image_search` نام دقیق فایل را هدف نمی‌گیرد؛ Nominatim همیشه `viewbox`+`bounded=1`.
- **انجام‌نشده (عمدی):** هیچ فایل کد/قالب/دادهٔ پایلوت ساخته یا تغییر نکرد و هیچ انتشار/تغییر زنده‌ای نیست. قدم بعد: تعیین کاور فندقلو/کارون با مالک ← وصلهٔ گارد SAPI ← ساخت `tools/attraction-lab/` و ۳ بستهٔ پایلوت ← تأیید مالک ← دستهٔ ۶۰.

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

## اولویت فعلی | پایان نشست ۲۰۲۶-۱۲-۱۵

**بازسازی بخش «آموزش و مهارت کمپینگ» روی سایت انجام شد (۲۰۲۶-۱۲-۱۵، job 02، run 49510096706):** قالب زنده sa-gp-child ۲.۴۶.۱۱، ۶۷ راهنما با پشتیبان همگام شد (همه فقط `post_content`)، راهنمای تازهٔ `backpack-packing-guide` با ID **8224** منتشر، کش پاک، ۴ پروب ۲۰۰. نتیجه: `tools/wp-agent/results/20261215-guides-rebuild-02.json`. گام بعدی پیشنهادی: بررسی چشمی چند راهنما و GSC پس از یک هفته. (متن قدیمی این بند، پیش از نصب دلتا:) نصب اصلاحیهٔ `sa-delta-2.46.10-to-2.46.11.zip` از پوشهٔ تحویل‌های درایو (سرزمین آریان ← به‌روزرسانی پوسته؛ SHA-256 `7fbc517441714b1f2038c85489a14915df79e4c372982409998d12130f5d8cdb`) و پاک‌سازی کش. سپس: `gh workflow run wp-agent.yml --ref main -f job=tools/wp-agent/jobs/20261215-guides-rebuild-02.json -f live_write_ack=owner-explicit-approval` (گام ping با `require_theme` نسخهٔ ۲.۴۶.۱۱ را لازم دارد؛ بدون آن هیچ نوشتنی انجام نمی‌شود). پس از اجرا: `tools/wp-agent/results/20261215-guides-rebuild-02.json`، ثبت ID مقالهٔ تازه در `content-catalog/04-camping-guides.md`، پروب `/travel-guide/backpack-packing-guide/`.

- انجام‌شده: ۶۸ مقالهٔ `docs/camping-education/articles/` بدون رد ماشینی (لینت ۰ هشدار)، مقالهٔ تازهٔ «چیدمان اصولی کوله‌پشتی کوهنوردی» + ۳ کارت WebP، `ready-guides.php` ۶۸، قالب قدیمی ۲.۴۶.۲ منتشر (PR #449/#450)، افزونهٔ ممیزی ۱.۲.۳، بستهٔ GP ۲.۴۶.۱۱ ساخته و دلتا به درایو رفت (PR #451).
- job ۰۱ (`results/20261215-guides-rebuild-01.json`) در گام `theme-update` ایستاد: قالب زندهٔ sa-gp-child به‌روزرسان گیت‌هاب ندارد (`sa_agent_no_updater`)؛ هیچ مقاله‌ای نوشته نشد. مسیر درست برای قالب GP فقط دلتای پیشخوان است.
- پروندهٔ جلفا (نمایش قدیمی و نبود عکس) همچنان باز و دست‌نخورده.

## اولویت قبلی | پایان نشست ۲۰۲۶-۱۲-۱۳

[از اینجا شروع کن: جاذبه‌ها و لحن جدید](docs/live-site/attraction-tracker/NEXT.md). فقط پروندهٔ جلفا باز است: قالب ۲.۴۶.۱۰ فعال، نمایش قدیمی و نبود عکس حل نشده. پیش از مقصد بعدی، بررسی همان صفحه و تأیید مالک. دستورهای تاریخی پایین اولویت فعلی نیستند.

# وضعیت نشست و حافظهٔ عملیاتی (SESSION-STATE)

## ۲۰۲۶-۱۲-۱۳ | پایان بازنویسی شهرستان‌ها ← ممیزی کل سایت

- [x] بازنویسی ۴۸۳ شهرستان بسته شد؛ صف نهایی ۱۳۵/۱۳۵ در ۱۱ نوبت، باقی‌مانده صفر. متن HTML، عنوان سئوی ذخیره‌شده و FAQ این ۱۳۵ مورد با بسته‌ها تطبیق داشت. این نتیجه تأیید تمام فیلدها یا داده‌های جغرافیایی نیست.
- [x] استخراج محتوای خام و ممیزی ساختاری ۶۷۴ مقاله (۴۸۳ شهرستان، ۳۱ استان، ۹۳ جاذبه، ۶۷ راهنما) و بررسی جداگانهٔ ۸ مسیر ورودی. [نتایج و شناسنامهٔ منابع](docs/live-site/audit-2026-12-13/extraction/)
- [x] ثبت تصویری پس از تغییر قالب: ۸۲ قاب یکتا، ۳۹ موضوع باز (۲ فوری، ۱۲ اولویت یک، ۱۶ اولویت دو، ۹ اولویت سه). فرزند ۲.۴۶.۲ در تصاویر S21 و S56 فعال است؛ [دفتر شواهد](docs/live-site/audit-2026-12-13/visual/). فعلاً بدون اصلاح، انتشار، درون‌ریزی یا تغییر تنظیمات.
- [ ] تحلیل سراسری ادامه دارد: ابتدا بررسی خطای مدیریت ربات و نمایش خطا، سپس آزمون مهمان و موارد دسترسی؛ رفع هیچ موردی در این مرحله تأیید نشده است.

> تاریخچه و صف‌های پیشین در ادامه، مبنای وضعیت جاری نیستند.


> **نقش این فایل (درگاه کانونی شروع هر نشست جدید):** این فایل نقطهٔ ورود سریع، خودکفا و منبع فوری حقیقت برای آغاز هر نشست جدید ایجنت است. با خواندن این فایل و سپس `.memory/wiki/hot.md` و `.memory/wiki/roadmap.md`، ایجنت بدون اسکن کور مخزن و بدون اتلاف توکن، آخرین نسخهٔ زنده، شمارنده‌ها، قوانین فعال مالک، کانکتورهای مصوب و تمام تله‌های ممنوعه را در اختیار دارد.

---

## ۰. خلاصهٔ اجرایی فوری برای شروع نشست جدید (۲۰۲۶-۱۲-۱۳ / ۱۴۰۵/۰۹/۲۲)

### ✅ اتمام تحویل شهرستان‌ها (v2)

**پایان صف تحویل شهرستان‌ها: ۱۳۵/۱۳۵، باقی‌مانده صفر (۲۰۲۶-۱۲-۱۳).** با دستور مالک ترتیب حفظ و دو نوبت آخر ۹+۹ شد.

- نوبت ۱۰: [batch10-counties.zip](https://drive.google.com/file/d/1e9G_FhCgDHJ2wVkZshRJKwpInHdBGYvL/view) و ۹ تکی در import-ready؛ 12006 واژه بدنه، PHP ۹/۹، شنگل شش‌تایی و امضا درون دسته و مقابل 117 متن قبلی صفر. MD5 هر ده فایل مطابق نسخه محلی.
- نوبت ۱۱: [batch11-counties.zip](https://drive.google.com/file/d/16zBBhKMWqrpt3FXiR_i0lgWEVMzhTBsF/view) و ۹ تکی در import-ready؛ 12069 واژه بدنه، PHP ۹/۹، شنگل شش‌تایی و امضا درون دسته و مقابل 126 متن قبلی صفر. MD5 هر ده فایل مطابق نسخه محلی.

فقط بسته‌های درون‌ریزی تحویل شد؛ این دو نوبت روی سایت درون‌ریزی یا منتشر نشدند. شناسه‌ها و مبنای داده‌ها در `docs/live-site/county-import-delivery-process.md` §۶.۱۱ و §۶.۱۲.

#### سوابق قدیمی تحویل (نه صف فعلی)

- **مالک:** «نوبت بعدی رو انجام بده.» نوبت ۳ (۱۲ شهرستان بازسازی ساختاری: minudasht…khatam) **تحویل شد** — `batch3-counties.zip` (۱۲ زیپ کامل) در پوشهٔ import-ready `1Ik3x0MCOzI8SkrXAmEngmBgfOsPWM0zg` با شناسهٔ `1dHScCTSSrRBpnDN8jPgZ4qvSjLWd2ryi`. همه سبز (۱٬۲۷۱–۱٬۴۲۷ واژه)؛ شنگل ۵تایی بدنه در همهٔ جهات: صفر (مقابل corpus نوبت ۱+۲ و درون خود نوبت ۳).
- **ابزار:** `tools/wp-agent/batch3_data.py` (PROVINCE/K3/DATA/REPL/MODERN_FIX) + `tools/wp-agent/batch3_fix.py` (FINAL3) + `tools/wp-agent/build_batch3.py` (موتور نوبت ۳ — خروجی هر شهرستان = `<slug>.zip` با article.json/content.html/filter-report.md، اسکیمای دقیق نوبت ۲: schema/registry_slug/post_type/excerpt/meta۲۸کلیدی/seo/sources/faq). موتورهای قبلی: `build_batch1.py` + `build_batch2.py`.
- **قانون تحویل (مالک):** هر نوبت = یک زیپ ترکیبی حاوی زیپ‌های کامل شهرستانی → پوشهٔ import-ready → مالک با افزونهٔ v2 درون‌ریزی می‌کند. نوبت ۱ (A16) منتشرشده، نوبت ۲ (B6) تحویل‌شده، نوبت ۳ تحویل‌شده. **نوبت بعدی: نوبت ۴ = ۱۱ شهرستان بازسازی ساختاری نیمهٔ دوم (bashagard…zarach)** — جزئیات در `docs/live-site/county-import-delivery-process.md` §6.
- **سند روش اجرایی تا آخرین شهر:** `docs/live-site/county-import-sop-remaining-101.md` — روش کامل گام‌به‌گام، فهرست ۱۰۱ شهر باقی‌مانده (نوبت ۴ تا ۱۱)، قالب «برگهٔ داده» برای نوبت‌های از صفر، و چک‌لیست بعد از هر نوبت. هر نشست جدید همین سند را اجرا می‌کند؛ نوبت ۴ (بازسازی ساختاری، ۱۱ شهر، پیش‌نویس آماده) بی‌درنگ قابل شروع است.
- **تله‌های نوبت ۳ (تکرار نشود):** (۱) توکن تغییریافته باید **داخل ۵ توکن نخست پنجرهٔ مشترک** باشد؛ تغییر بعد از پنجره گرام را نمی‌کشد. (۲) گرام می‌تواند **از مرز تیتر/پاراگراف/آیتم لیست** بگذرد (برچسب‌ها قبل از gramming حذف می‌شوند) — grep خام HTML این‌ها را نشان نمی‌دهد. (۳) دادن **یک واریانت مشترک به ۲ شهرستان** دوباره گرام می‌سازد. (۴) واریانت نقطه‌گذاری («است.»↔«است؛») شکننده است؛ تغییر واژگانی درون پنجره مطمئن‌تر است. (۵) متن‌های `modern` خودِ فایل داده هم منبع تکرارند (مثل متن هسته). (۶) اصلاح‌ها باید بعد از هر بازسازی **دوباره با شنگل ۵تایی راستی‌آزمایی** شوند. سقف آپلود درایو ≈ ۵ فایل/دور — فقط زیپ ترکیبی.

### فاز ۳ — ممیزی سئو (پایان‌یافته در همین نشست)

- **منبع سئو تأیید شد:** هیچ افزونهٔ سئویی نیست؛ همه در `sa_*` و کد قالب فرزند. گیت انتشار (`inc/publish-gate.php:84`) سه فیلد `sa_seo_title`/`sa_seo_description`/`sa_focus_keyword` را الزامی می‌کند — به همین دلیل پوشش **۶۷۴/۶۷۴** است و صفر عنوان/توضیح تکراری.
- **چهار یافتهٔ اولیه غلط بود** و تصحیح شد (مرجع: `tools/content-metadata/runs/db-truth.json`):
  یتیم ۱۵۴→**۴۲** · H1 تکراری ۱۲۲→**۰** در HTML نهایی · لینک شکسته ۱۰۰→**۵** · بدون تصویر ۵۸۹→**۵۴** · نازک ۲۵۷→**۴۴**.
  علت: رجیستری زنده (`live-articles.json`، ۶۲۲ رکورد، اسنپ‌شات ۱۱-۱۱) **۵۵ جاذبهٔ تازه‌منتشرشده را ندارد** و `internal_links[]` آن فقط لینک بدنه است، نه لینک‌های قالب.
- **قاعدهٔ روش (الزامی):** هیچ یافته‌ای به گزارش نمی‌رسد مگر با پاسخ **HTTP زنده** یا **دامپ کامل دیتابیس** تأیید شود. گراف رجیستری فقط مشکوک علامت می‌زند.
- **دو مسئلهٔ واقعی باقی‌مانده:**
  1. **۱۰ جاذبهٔ شاخص نازک‌ترین صفحه‌های سایت‌اند** (شاهچراغ ۴۴۵ … پاسارگاد ۵۳۷؛ میانهٔ سایت ۱٬۵۱۹) — GitHub #429، Linear LAK-40.
  2. **۲۸ شهرستان واقعاً بدون لینک ورودی** (تصحیح‌شده از «۳۹/۴۲») — GitHub #430، Linear LAK-41.
     تفکیک دقیق ۴۸۳ شهر: **۴۴۳** لینک حل‌شده · **۱۲** لینک `/city/<slug>/` در بدنه هست ولی `target_wp_id` خالی (۶۱ لینک) · **۲۸** واقعاً بدون لینک.
     **ادعای «نامک `-city`» غلط بود** — ۴۷۳ از ۴۸۳ نامک بدون پسوند، و `sa_province_profile_county_entries()` (`inc/province-profile.php` L296–317) همین حالا fallback دارد. **هیچ تغییر کدی لازم نیست.**
     اثبات زنده: `/city/tehran/` صفحهٔ «شهرستان تهران» را درست برمی‌گرداند ⇒ ۱۲ مورد **باگ ثبت داده** است، نه کمبود محتوا.
- **تسک‌های ثبت‌شده:** GitHub #429 (P1) · #430 (P1) · #432 (P2، ۸۲ اصلاح طول متا) · #433 (P2، ۵ لینک)؛ #431 بسته شد (OG — قالب جایگزین دارد). Linear LAK-40/41/42.
- **تحویل‌ها:** `docs/live-site/seo-roadmap.md`، `tools/content-metadata/seo_audit.py`، `runs/seo-audit.json`، `runs/db-truth.json`، `registry/page-paths.txt`؛ برگهٔ SEO داشبورد بازنویسی شد.

### صندوق ابزار v1.0 — فهرست یگانهٔ همهٔ ابزارها (۲۰۲۶-۱۲-۱۱)

- **دستور مالک:** «صندوق ابزار رو بساز» → `docs/TOOLBOX.md` (۱۲ بخش) و `tools/toolbox/build_toolbox.py` به‌عنوان **منبع یکتا**.
- **شمارش:** ۱۰۸ ابزار + ۴۵ آیتم Drive + ۱۱ شیت + ۲۵ ردیف Supabase + ۱۵ Linear + ۲ Notion = **۲۰۶ ردیف** در ۶ CSV (`docs/toolbox/`).
- **شیت** `1VgdnSoflpzhtMs8RRHkjN7kB6jvl6FD7KplmowjmJCo` (۷ برگ) · **سند Drive** `1tG2WP1TjFDZ-8_2jfXaF0FEPA1GNfIjgCjwIxIQMivM` · هر دو در پوشهٔ «اطلاعات اولیه شهرستان‌ها» `1U3UdLclK…` و ستاره‌دار.
- **قاعدهٔ نگهداری:** هیچ ردیفی حذف نمی‌شود؛ ابزار بدون استفاده `status="بازنشسته"` می‌گیرد. افزودن ردیف ⇒ ویرایش `build_toolbox.py` ⇒ اجرا ⇒ چسباندن CSV در شیت.
- **`db-truth.json` از این پس ردیابی می‌شود** (در `.gitignore` بود و تصحیح اعداد مرجع در گیت گم می‌شد).
- **PR #435** `154c8156` (صندوق) · **PR #436** `63abf48e` (تصحیح یتیم + ردیابی db-truth).

- **فاز ۲ محتوامتادیتا (تازه، کامل‌شده در این نشست):** اسنپ‌شات پایگاه دادهٔ وردپرس (`IR_posts.csv`، ۱۳٬۳۰۱٬۷۲۱ بایت، md5 `2ded469a…`) از Drive خوانده و **۶۸۱ ردیف** در پروژهٔ Supabase `yesseutgyatmxsaswghb` (جداول `cm_*`) بالا آمد. جزئیات کامل در `docs/live-site/content-metadata-pipeline-plan.md` §۱۳.
- **نتیجهٔ سنجش:** city ۴۸۳، attraction ۹۳، guide ۶۷، province ۳۱، page ۷؛ میانگین ۱٬۴۹۰ واژه؛ ۴٬۳۳۰ لینک (۹۲۵ مقصد یکتا)؛ **۵ لینک شکستهٔ داخلی واقعی** (نامک اشتباه)؛ **۰ محتوای تکراری ≥۷۰٪** (بالاترین شباهت ۰٫۴۶ بین شهرستان‌های هم‌استان).
- **داشبورد:** Google Sheets با شناسهٔ `1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg` — برگه‌های OVERVIEW، BROKEN_LINKS، DUPLICATES، POST_TYPES، SEO، README.
- **امنیت داده:** ورود داده فقط از راه RPCهای `security definer` و پشت «پنجرهٔ موقت» `cm_config.ingest_open` + سقف `ingest_budget`. RLS روی همهٔ جدول‌ها فعال و بی‌policy است؛ کلید عمومی هیچ دسترسی مستقیمی ندارد. پنجره در پایان بسته شد (`ingest_open=off`).
- **دسترسی Drive:** `IR_posts.csv` فقط موقتاً anyoneWithLink شد و **پس از واردکردن دوباره خصوصی شد**.
- **یادآوری مهم:** ستون‌های yoast/rank در اسنپ‌شات تقریباً خالی‌اند؛ منبع رسمی سئو همان `sa_seo_*` روی سایت است. تصمیم فاز ۱ (ننوشتن `rank_math_*`/`_yoast_*`) تغییر نکرده.

### (بایگانی) خلاصهٔ اجرایی فوری برای شروع نشست جدید (۲۰۲۶-۱۲-۱۰ / ۱۴۰۵/۰۹/۱۹)

- **نسخهٔ قالب فرزند (`sarzaminaryan-child`):** **`2.46.0`** زنده روی سایت (یکپارچه‌سازی سه‌بعدی ۴ هاب اصلی `/province/`، `/city/`، `/attraction/` و `/travel-guide/` + تک‌صفحهٔ راهنما؛ منوی همبرگری شیشه‌ای مات Frosted-Glass با جست‌وجو و کل بخش‌های معتبر سایت؛ و مسیر بدون‌کش `/iran-map/` برای رفع قطعی کش ۳۰۱ مرورگر اپرا روی نقشهٔ تعاملی در کنار `/dashboard/` و `/tarin-ha/`).
- **وضعیت تولید محتوا:** شمارندهٔ **زندهٔ منتشرشده روی سایت اکنون ۳۴۶ از ۴۸۳ شهرستان** است (`w01`–`w26` کامل ۲۰/۲۰ + `w27` تا این لحظه ۱۱/۲۰؛ ۱۳۷ مانده)، **۳۱/۳۱ استان**، **۹۴ جاذبهٔ زنده** و **۶۷/۶۷ راهنمای سفر** در پست‌تایپ مستقل `guide` (`/travel-guide/`). آخرین انتشار تک‌شهرستانی: **`semirom`/سمیرم (اصفهان)** در نشست ۲۰۲۶-۱۲-۱۰.
- **پیشرفت نشست ۲۰۲۶-۱۲-۰۹ (منتشرشده):** دستهٔ ۱ موج `w27` (۵ شهرستان) نوشته/بازسازی، گیت‌گذرانده و روی سایت زنده جایگزین شد: `khalkhal` (`145`/backup `7784`), `khormoj`/دشتی (`204`/`7786`), `ramian` (`445`/`7788`، ارتقا از پیش‌نویس قدیمی به استاندارد فعلی + حذف استناد درون‌متنی + افزودن `modern/food`)، `sib-va-suran` (`313`/`7790`), `kavar` (`337`/`7792`). PR #416 → merge به `main`، Build gates `48408957856` سبز، `wp-agent` run `48409743103` موفق، cache-purge + probe **۵/۵ HTTP 200**. نتیجه: `tools/wp-agent/results/20261209-w27-batch-1.json`.
- **آخرین تحویل (۲۰۲۶-۱۲-۱۰):** `semirom`/سمیرم (`wp_id 156`/backup `7828`، اصفهان)؛ دادهٔ `replace_src/data/semirom.json` + بریف `docs/live-site/briefs/semirom.md` + outbox `20261117-replace-semirom/` + جاب `jobs/20261210-w27-semirom.json`؛ گیت‌ها ۱/۱ PASS (`check_template`)، `selected_template_filter` PASS با پیکرهٔ زندهٔ ۶۲۲ رکوردی (بدون FAIL)، `voice_strip --check` = ۰؛ PR #424 → merge `main` → Build gates `48608997021` سبز → `wp-agent` `48609854326` موفق → probe `/city/semirom/` = `200` (`index, follow`).
- **مسیر ادامهٔ کار در نشست بعد:** دستهٔ ۲ موج `w27` (۵ شهرستان: `takab`, `divandarreh`، `garmsar`, `germi`, `ahram` — در نشست ۲۰۲۶-۱۲-۰۹ منتشر شد)، سپس دستهٔ ۳ و ۴ از ۹ شهرستان باقی‌ماندهٔ `w27`؛ همان مسیر A. `minudasht` (پیش‌نویس قدیمی) پیش از انتشار باید به استاندارد فعلی ارتقا یابد.

---

## ۱. وضعیت کلان بانک اطلاعاتی و پیشرفت پروژه (۲۰۲۶-۱۲-۰۸ / ۱۴۰۵/۰۹/۱۸)

- **شهرستان‌ها (`483` شهرستان یکتا در `/city/<slug>/`):**
  - **۳۴۶ از ۴۸۳ زنده** با «تمپلیت منتخب شهرستان» (موج‌های `w01` تا **`w26` کاملاً تمام‌شده ۲۰/۲۰** و `w27` تا این لحظه ۱۱/۲۰؛ دستهٔ ۱ در `48409743103` با پشتیبان‌های `7784`–`7792`، دستهٔ ۲ در `48461111245` و `semirom` در `48609854326` با پشتیبان `7828`، پروب تکی `200`).
  - **۱۳۷ شهرستان مانده (`w27` ادامه + `w28` تا `w34`):** ۴۷ شهرستان دارای پیش‌نویس محلی آمادهٔ مرتب‌سازی/ضدتکرار و ۹۰ شهرستان نیازمند نگارش از صفر (۱۱ مورد `w27` تا این نشست منتشر شد).
  - **صف بعدی شهرستان‌ها:** ادامهٔ موج `w27` (۹ شهرستان باقی‌مانده از ۲۰؛ دستهٔ ۲ با `takab`, `divandarreh`, `garmsar`, `germi`, `ahram` در نشست ۲۰۲۶-۱۲-۰۹ منتشر شد و `semirom` در ۲۰۲۶-۱۲-۱۰). `minudasht` همچنان پیش‌نویس قدیمی دارد و پیش از انتشار باید به استاندارد فعلی (بدون استناد درون‌متنی + `modern/food` + متای کامل) ارتقا یابد.
- **استان‌ها (`31` استان در `/province/<slug>/`):** ۳۱ از ۳۱ پایه زنده؛ همگام‌سازی خوشه‌ای استان‌به‌استان در جریان است.
- **جاذبه‌ها (`97` جاذبه در بانک هدف / ۹۴ زنده روی سایت در `/attraction/<slug>/`):** اجرای خوشه‌ای طبق `docs/live-site/attraction-publish-law.md` (عکس مجوزدار پیش از انتشار + کامل‌الجمله).
- **آموزش و راهنمای سفر/کمپینگ (`67` راهنما در `/travel-guide/<slug>/`):** **۶۷ از ۶۷ مقاله کاملاً به پست‌تایپ مستقل `guide` مهاجرت داده شدند** (فاز ۱ در run `48222579920`، پشتیبان `guides-20261120-201223.json`، قالب فرزند نسخهٔ **`2.44.0`** با بازنشستگی ریچ‌ریزالت `FAQPage` می ۲۰۲۶، ریدایرکت ۳۰۱ مسیرهای قدیمی `/<slug>/` و حذف کامل `wp-sitemap-posts-post-1.xml` از `/wp-sitemap.xml`).
- **وضعیت کانکتورها و غربال‌گری عملیاتی (Connector Triage):**
  - **ابزارهای مصوب و پربازده (Active):**
    1. **GitHub + CLI مخزن:** هستهٔ اصلی کنترل نسخه، اجرای گیت‌های آفلاین و کاتالوگ جامع [`content-catalog/README.md`](./content-catalog/README.md).
    2. **Google Sheets (`1qoV_r3Z7IU-gtDc0YcrqTxrZG246Lc0eo0LSyNnKSvY`):** خروجی زندهٔ Google Search Console (`2026-12-08`) شامل تب‌های `Queries` و `Pages` (ذخیره‌شده در `content-catalog/data/gsc-2026-12-08.json`).
    3. **Supabase (`yesseutgyatmxsaswghb`):** فعال (`articles=19` پیش‌نویس، `sources=204` منبع و URL رسمی، `embeddings=0`).
    4. **Linear (`LAK` — تیم `7bc2d589-4fbc-4533-b9f4-15989df69f7b`):** ردیابی دسته‌های ۵تایی (پروژه‌های `fd564438-a3d2-4ecd-91f9-ad9c9267cd03` و `d1854308-5fcb-48d6-aef8-fd4b925ed60c`).
    5. **Notion:** دیتابیس `SEO Findings Register — Sarzamin Aryan` (`fd266d34-d94c-441f-b354-aab492dac51a`، منبع داده `4a707cb7-3115-4e7e-920b-7108de8edc24`) و سند متدولوژی `3fb31fb0-22c0-81bd-a7cd-e0ba41fdb612`.
    6. **Google Drive / Docs:** مخزن پیش‌نویس‌های خام و اسناد مرجع تحریریه.
  - **ابزارهای کنارگذاشته‌شده (Low-Value / Ignored برای تولید محتوا و سئو):** `Gmail`، `Google Calendar` و `Google Slides` (صفر ارزش افزوده در پایپلاین جغرافیایی/سئو؛ برای جلوگیری از اتلاف توکن و زمان فراخوانی نمی‌شوند).

---

## ۲. فهرست تله‌های ممنوعه (هرگز تکرار نشود!)

1. **ممنوعیت استناد درون‌متنی (`[BUG-20261208-05]` / قانون ۱۴ `AGENTS.md`):** هرگز عبارات «به گفتهٔ …»، «به گزارش …»، «به معرفی …»، «بر پایهٔ گزارش …»، «همان منبع/معرفی»، «به نقل از …» یا نام خبرگزاری‌ها را در بدنهٔ مقاله ننویس. راوی خودش مطالعه کرده و با صدای اول‌شخص مؤدبانه روایت می‌کند؛ منابع فقط در پایان صفحه (`sa_sources`) ثبت می‌شوند.
2. **ممنوعیت `gh run watch` و انتظار بیش از ۳ دقیقه (`[BUG-20261208-01]`):** هرگز از `gh run watch` استفاده نکن (در محیط غیرتعاملی بی‌خروجی معلق می‌ماند). فقط از `python3 tools/wp-agent/wait_run.py <RUN_ID>` (سقف ۱۵۰ ثانیه) یا `timeout 180 gh pr checks <PR> --watch --interval 10` استفاده کن.
3. **ممنوعیت عدد ریز، جدول و «باید» در متن شهرستان:** هیچ پانویس شماره‌دار (`<sup>` یا `[۱]`)، لینک بیرونی در بدنه، جدول (`<table>` یا Markdown table)، کلمهٔ «باید»، عبارت تکراری «راستش / راستش را بخواهید» و اصطلاحات هوش مصنوعی («بازبینی انسانی») در متن مجاز نیست.
4. **ممنوعیت پروژه‌های افتتاح‌نشده به عنوان امکان موجود (قانون ۱۰):** پروژه‌های در حال ساخت یا مصوب هرگز به عنوان امکان فعال معرفی نشوند؛ فقط با برچسب وضعیت مجاز یا حذف کامل.
5. **تک‌لینکی داخلی و پیوند استان/جاذبه (§۷٫۵ تمپلیت منتخب):** هر لینک داخلی در مقاله فقط **یک بار** بیاید؛ پیوند به `/province/<استان>/` و پیوند به هر جاذبهٔ زندهٔ آن شهرستان در بدنه الزامی است.
6. **تلهٔ شینگل ۸واژه‌ای و پاراگراف‌های قالبی (`wave_overlap.py`):** تغییر یک جمله در پاراگراف مشترک، شینگل‌های مرزی را پاک نمی‌کند؛ کل پاراگراف مشترک باید اختصاصی بازنویسی شود تا هم‌پوشانی جفتی زیر سقف مجاز (`≤ 4`) بماند.
7. **تلهٔ `sync_ready_article` و نام تکراری Job در `wp-agent` (`[BUG-20261203-01]`):** در جاب‌های مستقیم `outbox` هرگز `"sync_ready_article": true` نگذار؛ مسیر فایل `job` را کامل بده (`tools/wp-agent/jobs/<name>.json`) و برای هر اجرا نام فایل یکتای تازه بساز.
8. **تلهٔ `git add -A` و فایل‌های حجیم:** هرگز `git add -A` نزن و فایل‌های دانلودی `google_drive/`، `reports/` یا آرشیوهای `.zip` را کامیت نکن (در `.gitignore` هستند).
9. **تلهٔ دوگانگی قالب خروجی (YAML Markdown در برابر پایپلاین وردپرس):**
   - خروجی تحلیلی/آرشیوی مارک‌داون با متادیتای YAML بالای فایل (Frontmatter) برای تحلیل مستقیم و یکپارچگی گیت‌هاب تولید می‌شود.
   - برای استقرار زنده روی سایت وردپرس (`sarzaminaryan.ir`)، دادهٔ ساختاریافتهٔ تمپلیت منتخب شهرستان (`replace_src/data/<slug>.json` → کامپایل با `county_page.py` به HTML نشانگر‌دار `<!-- sa:sec:... -->` + متا) و گیت‌های `selected_template_filter.py`، `check_template.py` و `fa_lint.py` نیز باید هم‌زمان رعایت شوند تا هیچ خطایی در رندر قالب فرزند (`sarzaminaryan-child`) رخ ندهد.
10. **قانون پایان نشست (دستور قطعی مالک):** هیچ نشستی بدون به‌روزرسانی هم‌زمان `.memory/wiki/hot.md`، `.memory/wiki/roadmap.md`، `.memory/wiki/log.md` و همین فایل `SESSION-STATE.md` بسته نمی‌شود.
11. **تلهٔ لینک دانلود تحویل از sandbox (دستور تأکیدی و دائمی مالک، ۲۳ دسامبر ۲۰۲۶):** لینک دانلود هر فایل تحویلی (دلتا، ZIP قالب، هر آرتیفکت) **همیشه** از Google Drive (لینک مستقیم `uc?id=<FILE_ID>&export=download` یا صفحهٔ فایل درایو) یا GitHub Release باشد؛ لینک sandbox/محلی برای مالک دانلود نمی‌شود و تحویل محسوب نمی‌شود. هش SHA-256 فایل **همیشه** در کدباکسِ جداگانه کنار لینک دانلود بیاید. مالک این را بارها و بارها تکرار کرده است: در هر تحویل و هر نشست، بی‌استثنا.

---

## ۳. ثبت تجربیات جدید این نشست (۲۰۲۶-۱۲-۱۰)

- **`[STATE-20261210-01]` گیت «Verify build gates for this exact commit» پیش از سبز شدن گیتِ `push` روی `main` می‌شکند:** اگر `wp-agent` بلافاصله پس از merge اجرا شود، گام بررسی، runِ `build-gates` همان کامیت را «سبز نشده» می‌بیند و run با `failure` تمام می‌شود (بدون اجرای هیچ گام نوشتنی، بدون فایل نتیجه). ترتیب درست: merge → `gh run list --workflow=build-gates.yml --branch main --limit 1` → پایان یافتن آن run (گیت «Persian lint + county template + photo rules» حدود ۲ تا ۳ دقیقه طول می‌کشد؛ در بودجهٔ ۱۵۰ ثانیه‌ای `wait_run.py` جا نمی‌شود و یک بار تمدید مجاز است) → بعد `gh workflow run wp-agent.yml`. چون در شکستِ گیت هیچ فایل `results/` ساخته نمی‌شود، همان نام جاب را می‌توان دوباره اجرا کرد و نیازی به فایل `-b` نیست.
- **`[STATE-20261210-02]` انتشار `semirom` (اصفهان):** ۲٬۲۶۳ واژه، هفت بخش اجباری + `food`، دو منبع مستقل (بدون ویکی‌پدیا چون فیلتر دامنهٔ `fa.wikipedia.org` را FAIL می‌دهد حتی در فهرست منابع)، پیوند یک‌بار به `/province/isfahan/` و دو شهرستان هم‌مرز. عبارت‌های «لازم است» و «در گزارش‌های محلی» هر دو در فیلتر/`voice_strip` رد می‌شوند و پیش از بیلد حذف شدند.

- **`[STATE-20261208-01]` ایجاد `SESSION-STATE.md` و اتصال کامل کانکتورها:**

- **`[STATE-20261208-01]` ایجاد `SESSION-STATE.md` و اتصال کامل کانکتورها:** در ابتدای این نشست فایل `SESSION-STATE.md` در ریشهٔ مخزن وجود نداشت؛ بر اساس خلاصهٔ کامل `.memory/wiki/*` و `AGENTS.md` ایجاد شد تا حلقهٔ حافظهٔ سریع تکمیل شود.
- **`[STATE-20261208-02]` تله‌های پلتفرم Arena در فراخوانی کانکتورها (ثبت برای جلوگیری از خطا و اتلاف وقت):**
  1. **پاکت اجباری `{"input": {...}}` و فیلدهای `null`:** تقریباً تمام ابزارهای کانکتور (`supabase`, `linear`, `notion`, `google_sheets`) در Arena پارامترها را درون کلید `arguments: {"input": {...}}` با `additionalProperties: false` می‌پذیرند و فیلدهای `required` که مقدار ندارند باید صریحاً `null` فرستاده شوند (حذف کلید خطای اعتبارسنجی می‌دهد). همچنین در `google_sheets:get_values` نام پارامتر بازه، `range` است نه `table_range`، و در `supabase:execute_query` نام پارامتر شناسه، `project_ref` است نه `project_id`.
  2. **تلهٔ مالکیت در `google_sheets:list_spreadsheets`:** ارسال `owned_by_me: true` خروجی خالی (`0`) برمی‌گرداند چون شیت‌های پروژه با اکانت متصل به اشتراک گذاشته شده‌اند؛ باید `owned_by_me: null` داد یا مستقیماً `spreadsheet_id` را از `google_drive:list_files` خواند و به `get_spreadsheet` / `get_values` داد.
  3. **تلهٔ برش میانی خروجی (`truncated: true`):** خواندن بیش از ~۱۵۰ ردیف در `google_sheets:get_values` یا فراخوانی بدون فیلتر در `notion:search` و `linear:get_issues` باعث برش میانهٔ JSON می‌شود؛ همیشه بازه‌های ۱۲۰تایی (`A1:E120`, `A121:E240`) یا فیلتر دقیق به کار ببر.
  4. **مسیرهای حذف‌شونده در اسنپ‌شات Arena:** پوشه‌هایی با نام `out`, `build`, `dist`, `target` در اسنپ‌شات پایان نوبت ذخیره نمی‌شوند؛ هیچ خروجی ماندگاری را در این نام‌ها قرار نده (کاتالوگ در `content-catalog/` و ابزارش در `tools/catalog/` ساخته شد).
- **`[STATE-20261208-03]` محافظت از قفل یک‌باراجرای `wp-agent.yml` در پاک‌سازی مخزن:** هر فایل `tools/wp-agent/jobs/<name>.json` برای جلوگیری از تکرار اجرا روی سایت زنده به وجود هم‌نامش در `tools/wp-agent/results/<name>.json` وابسته است؛ بنابراین در سبک‌سازی مخزن فقط رسیدها و پوشه‌های واقعاً یتیم (`reports/cleanup/`, `backups/cleanup-*`, `piano_laxpartem/`, `attachments/`, `samples/` و ۱۸ فایل/پوشهٔ یتیم در `outbox/` و `results/`، جمعاً ~۲۱ مگابایت) حذف شدند و جفت‌های `jobs↔results` و بستهٔ `ai_cleaner/` (تست‌شده در `pytest -q`) دست‌نخورده ماندند.
- **`[STATE-20261208-04]` اجرای کامل فاز ۱ و فاز ۲ (استاندارد ۲۰۲۶ گوگل، مهاجرت ۶۷ راهنمای کمپینگ، تکمیل موج `w25` و ارتقای CTR سرچ کنسول):**
  - **فاز ۱ (`48222579920`، کامیت `5292031`):** ارتقای قالب فرزند به `2.44.0` (حذف اسکیمای منسوخ `FAQPage` از تمام خروجی‌های JSON-LD و هم‌خوانی ۱۰۰٪ متن و متا)، مهاجرت هر ۶۷/۶۷ راهنمای کمپینگ به پست‌تایپ `guide` (`/travel-guide/<slug>/`) و حذف سایت‌مپ قدیمی `posts-post-1` از `/wp-sitemap.xml`.
  - **فاز ۲ (`48223050804` + `48224828504` + `48225487159`، کامیت‌های `0303e73`، `01f7299` و `a158346`):** بازنویسی ضدتکرار و انتشار زندهٔ هر ۷ شهرستان دستهٔ ت (`firuzabad` 330، `esfarayen` 72، `sardasht` 134، `qayenat` 243، `malekan` 115، `azarshahr` 106، `astaneh-ye-ashrafiyeh` 460؛ تداخل شینگل `w25` = `0`)، پاک‌سازی ۵ صفحهٔ دیگر `w25` (`buin-zahra` 355، `naqadeh` 139، `sarab` 112، `ramhormoz` 285، `masjed-soleyman` 292)، و ارتقای متای CTR هفت شهرستان صفحهٔ اول سرچ کنسول (`baharestan` 220، `andimeshk` 274، `shahreza` 164، `karun` 289، `roshtkhar` 1309، `raz-jargalan` 77، `miandoab` 138) با پروب `200` روی تمام صفحات.
  - **رفع باگ‌های پایداری `wp-agent` (`[BUG-20261208-06]` و `[BUG-20261208-07]`):** افزودن بازآزمایی TCP و مکث استقرار کارگرهای LiteSpeed پس از پاک‌سازی کل کش در `theme-update`، پاک‌سازی `active['intent']` بین گام‌های پیاپی `update` در `job_state.py`، و شکار `TimeoutError`/`OSError` در `Client.call()` تا تایم‌اوت خواندن سوکت پیش از نوشتن به‌صورت خودکار بازآزمایی شود.
- **`[STATE-20261208-05]` اجرای کامل فاز ۳ — تکمیل موج `w26` (۲۰/۲۰ زنده → ۳۳۵/۴۸۳) و تلهٔ پرانتز در `sa_seo_title`:**
  - پژوهش، نگارش بریف (`docs/live-site/briefs/*.md`)، دادهٔ ساختاریافته (`tools/wp-agent/replace_src/data/*.json`) و انتشار زندهٔ هر ۱۵ شهرستان باقی‌ماندهٔ موج `w26` در سه دستهٔ ۵تایی (`20261208-w26-batch-{1,2,3}.json`، runهای `48289690781`، `48290213646`، `48291344762`، پشتیبان‌های `7747`–`7775`، پروب ۱۵/۱۵ `200`، `wave_overlap.py w26 = 0`، ایشو Linear `LAK-27`).
  - **تلهٔ جدید کشف‌شده در `selected_template_filter.py`:** قرار دادن نام مرکز در پرانتز ابتدای `sa_seo_title` (مثل `شهرستان باوی (ملاثانی)؛ ...` یا `شهرستان بیجار (گروس)؛ ...`) باعث می‌شود فیلتر رباتیک نام شهرستان را همراه با پرانتز استخراج کند و تمام بخش‌ها را به خطا رد کند؛ همیشه الگوی `شهرستان <نام>؛ راهنمای <مرکز>، ...` را بدون پرانتز در بخش نام به‌کار ببر.
- **`[STATE-20261209-01]` ادامهٔ تولید مقالات شهرستان — دستهٔ ۱ موج `w27` نوشته و منتشر شد (۵/۲۰، زنده):** به دستور مستقیم مالک («ادامه نوشتن مقالات شهرستان» + تأیید انتشار)، ۵ شهرستان اول موج `w27` آماده و منتشر شدند: `khalkhal` (`145`/`7784`)، `khormoj`/دشتی (`204`/`7786`)، `ramian` (`445`/`7788`، ارتقای پیش‌نویس قدیمی: حذف کلیدهای `sources` درون پاراگراف، حذف لحن/ارجاع ممنوع، افزودن `modern/food/food_list` و متای کامل)، `sib-va-suran` (`313`/`7790`) و `kavar` (`337`/`7792`). بریف‌ها در `docs/live-site/briefs/`، داده‌ها در `replace_src/data/`، outbox در `tools/wp-agent/outbox/20261117-replace-<slug>/`. گیت‌ها: build 5/5، `check_template` 5/5، `voice_strip` 0 باقی‌مانده، `selected_template_filter` بدون FAIL (فقط NOTE نرم)، هم‌پوشانی شینگل ۸واژه‌ای درون‌دسته ۰. انتشار: PR #416 → merge main → Build gates `48408957856` سبز → `wp-agent` `48409743103` موفق → cache-purge + probe ۵/۵ `200`. **شمارندهٔ زنده: ۳۴۰/۴۸۳.**
- **`[STATE-20261208-06]` بازطراحی و ارتقای ۳ برگهٔ ویترینی در نسخهٔ `2.45.0` (توقف موقت تولید مقاله به دستور مالک):**
  1. **صفحهٔ نخست (`/` — `front-page.php`, `inc/home-sections.php`, `inc/design-2026.php`, `inc/schema.php`, `data/attractions.php`, `assets/css/child.css`):** هیرو دوقلو با قاب منظرهٔ ایران (`fetchpriority="high"`) و جست‌وجوی فراگیر (شامل ۶۷ راهنمای سفر)، تنوع ملی در ۶ گنجینهٔ شاخص از ۶ استان متمایز (فارس، اصفهان، تهران، کرمان، خوزستان، آذربایجان شرقی)، کاوشگر ۵پهنه‌ای ۳۱ استان با لینک‌های قابل‌خزش، ویترین ۴ راهنمای سفر با کاور WebP داخلی، اصلاح دکمهٔ مقالات اخیر به `/city/` و افزودن اسکیمای `CollectionPage` (`hasPart`).
  2. **نقشهٔ تعاملی (`/dashboard/` — `template-dashboard.php`, `assets/css/dashboard.css`, `assets/js/dashboard.js`):** حذف تکرار لوگو و دکمه‌های بازگشت در حالت قاب‌دار (`body.sa-dash--framed`) با حفظ حالت مستقل، افزودن پیوند متقابل به `/tarin-ha/` و آرشیوهای استان/شهر و پالایش فارسی‌سازی تب‌ها و لیست‌ها.
  3. **مشاهیر و مفاخر (`/tarin-ha/` — `inc/tarin-ha.php`, `template-tarin-ha.php`, `assets/css/tarin-ha.css`):** افزودن `sa_tarin_ha_resolve_era()` تا ۸۲ رکورد بدون دوره به‌صورت قطعی به `pre` یا `post` نگاشت شوند (`pre + post === 136`) و ارتقای هدر ویترینی با ۴ شاخص کلیدی و پیوند مستقیم به `/dashboard/`.

---

## وضعیت جاری — خط تولید لایه‌ای متادیتا (۲۰۲۶-۱۲-۱۱)

- **دستور مالک:** «اطلاعاتمهم و به‌تدریج کل مقالات سایت… افزونه‌ای که هر بار بخشی از اطلاعات را استخراج کند… لایه‌لایه: اول استخراج، بعد ویرایش، بعد جایگزاری؛ اول تحقیق، سپس بهترین روش.»
- **میز کار:** Google Sheets `1qYfzP2KKvxnMQJ1tCyRTyy3siluvr64j6Pzsh2HXPEg` — تب `README` و `L2_SEO_TITLE` (نمونهٔ ۲۵ ردیفی)؛ ستون‌های `A:I` محافظت‌شده، فقط `J:L` قابل ویرایش، اعتبارسنجی `K` با لیست وضعیت.
- **سند کامل:** `docs/live-site/content-metadata-pipeline-plan.md` (تحقیق گوگل/وردپرس/GitHub + معماری + پروتکل ایمنی + نقشهٔ راه).
- **افزونهٔ تازه:** `wp-content/plugins/sa-content-metadata` v0.1.0 — فقط‌خواندنی؛ `GET /wp-json/sa-meta/v1/status` و `GET /wp-json/sa-meta/v1/export?layer=L0..L5&page=1&per_page=100` (Application Password + `permission_callback=current_user_can('edit_posts')`، `base_hash` در هر ردیف).
- **انتشار:** ZIP نصب‌شدنی روی [Release `content-metadata-v0.1.0`](https://github.com/sarzaminaryan-arch/S.A.1/releases/tag/content-metadata-v0.1.0) (`.zip` + `.sha256`)؛ گردش‌کار `Release content metadata plugin` سبز.
- **استخراج‌گر قابل اجرا:** `tools/content-metadata/extract.py` + `test_extract.py` (سرور جعلی ۲۰۵ ردیفی) + گردش‌کار `Content metadata extract` (dispatch؛ artifact ۳۰ روز؛ بدون رمز در گیت). در Build gates commit `1492a95` هر دو مرحله سبز.
- **مانع فاز ۱:** افزونه هنوز روی سایت نصب نیست و سندباکس به سایت دسترسی ندارد → یا مالک ZIP را نصب می‌کند، یا اجرای گردش‌کار استخراج با همان سه Secret `wp-agent` را تأیید می‌کند.
- **State ماشینی:** `tools/content-metadata/program-state.json` + `tools/content-metadata/README.md`.
- **Linear:** والد `LAK-31` و لایه‌ها `LAK-32` تا `LAK-39`، برچسب تازهٔ `متادیتا` (`85598386-c90a-4da3-a1e9-85b32b04d553`).
- **Notion:** `A-31 · خط تولید لایه‌ای متادیتا (۶۲۲ رکورد)` در دیتابیس `SEO Findings Register`.
- **مبنا:** ۶۲۲ رکورد زنده (۴۸۵ شهرستان، ۶۷ نوشته، ۳۹ جاذبه، ۳۱ استان)، منبع سئو `sa_*`؛ `rank_math_*` فقط گزارش؛ `post_title` فقط در فاز بعد از L2 و بدون تغییر نامک.
- **هیچ نوشتن زنده‌ای انجام نشده و نمی‌شود** تا `dry-run` + پشتیبان + `base_hash` + تأیید صریح مالک.
- **گام بعد:** استقرار افزونه → `GET /status` و `GET /export?layer=L0` → پر کردن ۶۲۲ ردیف در ۶ بچ ۱۰۰تایی → تأیید → `/preview` → `/apply` ≤۵۰ ردیف → `/verify` → `cache-purge` → probe.

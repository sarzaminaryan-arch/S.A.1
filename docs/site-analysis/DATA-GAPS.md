# شکاف‌های داده (Data Gaps) + روش پرکردن و ارسال

هر شکاف: چه چیزی کم است، چرا مهم است، دقیقاً چطور پر می‌شود، خروجی چه فرمتی است، و چطور به من برسد.

---

## G-01 — خزش زندهٔ سایت ✅ دریافت و کامل شد (۲۰۲۶-۱۲-۳۰)

**دریافت شد:** خزش HTML کاملِ جهان قطعی (seed + URLهای نقشهٔ سایت) به‌صورت سگمنت‌های کوتاه موازی اجرا و ادغام شد: **۷۶۴ از ۷۶۴ URL، همه HTTP 200، صفر خطا** (`live/live_inventory.csv`؛ پارت‌ها: `live_inventory.seg600/seg696.csv` + جزئیِ اجرای قبلی؛ ابزار ادغام: `tools/site-audit/merge_crawl_parts.py`). خروجی‌های همراه: `live_sitemaps.csv`، `live_robots.txt`، `site_tree.json`، `crawl_meta.json` (complete=true).

> **به‌روزرسانی ۲۰۲۶-۱۲-۳۰:** robots.txt زنده (۵۹۳ بایت) و فهرست ۸ نقشهٔ sitemap از اسکرین‌شات‌ها استخراج و در `live/live_robots_txt_2026-12-30.txt` و `live/live_sitemap_index_2026-12-30.txt` ثبت شد. آنچه هنوز نداریم **HTML خود صفحه‌ها** است.
>
> **به‌روزرسانی ۲۰۲۶-۱۲-۳۰ (دریافت خروجی دیتابیس):** مالک خروجی افزونهٔ `sa-live-article-audit` روی خود سایت (۷۴۵ قلم publish + گزارش ممیزی قالب) را در Drive گذاشت؛ دانلود و ورود شد (`live/live_wp_export_inventory.csv`). این خروجی سطح دیتابیس است و خزش HTML را جایگزین نمی‌کند: وضعیت HTTP/ریدایرکت، عنوان/متا/کنونیکال/schema **رندرشده** و لینک‌های قالب هنوز فقط از خزش می‌آید. خزش محدود روی هر ۷۶۵ URL نقشهٔ سایت در GitHub Actions در جریان است (run ‏`52688568222`).

**موجود در خزش:** وضعیت HTTP/final_url/ریدایرکت، عنوان و متا دیسکریپشن رندرشده، تیترها، canonical و خودکنونیکال‌بودن، robots meta، schemaهای JSON-LD، شمارش لینک داخلی/خارجی و تصاویر (با alt) برای هر ۷۶۴ URL.
**چرا:** بدون آن «وضعیت فعلی» وجود ندارد و مقایسهٔ legacy↔live ممکن نیست.
**چرا من نمی‌توانم:** سندباکس من فقط به چند دامنهٔ مشخص (github/npm/pypi) دسترسی دارد؛ اتصال TLS به `sarzaminaryan.ir` بسته است (کد ۰۰۰).
**روش پرکردن (گزینهٔ الف — پیشنهادی، ۵ دقیقه):** روی کامپیوتر خودتان (یا هر سرور با دسترسی):

```bash
git clone https://github.com/sarzaminaryan-arch/S.A.1 && cd S.A.1
python3 -m pip install --upgrade requests beautifulsoup4 lxml   # اختیاری؛ اسکریپت با کتابخانهٔ استاندارد هم کار می‌کند
python3 tools/site-audit/crawl_site.py --max-pages 25 --delay 2 --out data/site-audit/live   # اجرای آزمایشی
python3 tools/site-audit/crawl_site.py --max-pages 0 --delay 1.5 --out data/site-audit/live   # اجرای کامل
```
خروجی: `live_inventory.csv` + `site_tree.json` + `live_sitemaps.csv` + `live_robots.txt` + `crawl_meta.json` را zip کنید و بفرستید.

**گزینهٔ ب — GitHub Action (بدون کامپیوتر):** یک workflow با `workflow_dispatch` که همان دستور را اجرا و پوشه را به‌عنوان artifact آپلود کند (اجازه بدهید بسازم؛ ۱۰ خط YAML است).
**گزینهٔ ج — افزونهٔ مرورگر (اگر خزش وردپرس را کند می‌کند):** مثلاً Screaming Frog (حالت List Mode با ورودی sitemap) یا Sitebulb: خروجی CSV با ستون‌های URL, Status Code, Title 1, Meta Description 1, H1-1, H2-1, Canonical, Indexability, Word Count, Inlinks, Outlinks, Images, Images Missing Alt. حداقل همین ستون‌ها را لازم دارم؛ بقیه اختیاری.
**فرمت تحویل:** ZIP یا لینک Drive. حجم معمول برای ~۷۰۰ صفحه: ۵–۱۵ مگابایت.

---

## G-02 — فهرست زیردامنه‌ها و دارایی‌های خارج از دامنهٔ اصلی

**کم است:** آیا `www.`، زیردامنهٔ مستقل، یا دامنهٔ دیگری (مثل نسخهٔ انگلیسی/فروشگاه) دارید؟
**روش:** یک پیام کوتاه با فهرست دامنه‌ها/زیردامنه‌ها. اگر نمی‌دانید، از هاستینگ/Cloudflare فهرست DNS را بگیرید.

---

## G-03 — Google Search Console ✅ دریافت شد (۲۰۲۶-۱۲-۳۰)

**دریافت شد:** ۴۴ فایل از پوشهٔ Drive «اسکرین صفحات سایت برای انالیز» → ۵۵ جدول نرمال‌شده (۸٬۵۳۷ سطر):
Performance (۳ و ۶ ماه، Queries/Pages/Countries/Devices)، Generative AI performance، Page indexing + ۴ drilldown + فهرست URLهای ایندکس‌شده، Crawl stats (خلاصه/Discovery/Host status)، Breadcrumbs، Subscribed Content.
خروجی: `data/site-audit/live/gsc_*.csv` · جزئیات: `PHASE-1-LIVE-BATCH2.md`.

**آنچه هنوز از GSC کم است (اختیاری):** دادهٔ بیش از ۱٬۰۰۰ ردیف اول هر جدول، بازهٔ ۱۶ ماهه، و Sitemaps report. برای این‌ها یا exportهای بیشتر بفرستید یا G-11 را فعال کنید.
> **به‌روزرسانی ۲۰۲۶-۱۲-۳۰:** Drilldownهای Coverage (redirect ‏۵۲، ‏404 ‏۴۸، ‏crawled ‏۷ + ‏Validation ‏404 با ۴۵ ‏Pending و ۳ ‏Failed) از پوشهٔ «ممیزی» درایو رسید و در `phase1/gsc_coverage_2026-12-30/` ثبت و با کاوش زندهٔ دور سوم تطبیق خورد (منبع `SRC-GSC-COVERAGE-20261230`). هنوز **داده ندارم**: فهرست تازهٔ Duplicate/noindex/Discovered، گزارش Sitemaps به‌ازای هر زیرنقشه و Links.

---

## G-04 — مشاهدهٔ کامل Google Docs

**کم است:** فهرست کامل اسناد (صفحهٔ اول ۶۰ سند بود، ادامه دارد) و تاریخ آخرین ویرایش هر سند.
**روش:** یا اجازه بدهید صفحه‌به‌صفحه بخوانم (چند فراخوانی، بدون هزینهٔ شما)، یا خودتان یک فهرست CSV (name, id, modifiedTime) از Drive export کنید.

---

## G-05 — فهرست کامل ایشوهای Linear

**کم است:** تعداد و وضعیت ایشوهای پروژهٔ `SEO Masterplan` (۳۰ وظیفه اعلام شده، شمارش تأییدنشده).
**روش:** اجازه بدهید صفحه‌بندی کنم و همه را در `legacy_linear_notion.csv` ثبت کنم؛ یا export CSV از Linear.

---

## G-06 — ردیف‌های کامل Notion

**کم است:** همهٔ ردیف‌های `SEO Findings Register` (نمونه: `A-20` با وضعیت Unverified).
**روش:** اجازه بدهید `query_database` بزنم (فقط-خواندنی) و جدول کامل را در `legacy/` ثبت کنم.

---

## G-07 — تاریخ دادهٔ اسناد قدیمی legacy

**کم است:** برای بعضی اسناد Drive تاریخ واقعی داده معلوم نیست (تاریخ ایجاد فایل ≠ تاریخ داده).
**روش:** فعلاً `data_date: unknown` ثبت شده و در `LEGACY-QUALITY.md` فهرست می‌شود. اگر خودتان می‌دانید کدام سند مال کدام دوره است، بگویید تا ثبت شود.

---

## G-08 — دسترسی فقط-خواندنی CMS ✅ دریافت شد (۲۰۲۶-۱۲-۳۰)

**دریافت شد:** خروجی JSON افزونهٔ `sa-live-article-audit` (روی خود سایت، نسخهٔ 2.1.0) — ۷۴۵ قلم publish از ۶ نوع محتوا با محتوا/هش، متاها، تاکسونومی، لینک، تصویر و FAQ (از XML اکسپورت کامل‌تر است). تطبیق قطعی با legacy از مسیر `wp_id` انجام شد: ۶۱۸ از ۶۲۲ رکورد (۵۵۱ کلید دقیق + ۶۷ تغییر نوع `post→guide`)؛ ۴ رکورد بدون همتای زنده در یادداشت `SRC-WP-LIVE-EXPORT` فهرست شده‌اند.
**روش:** کاربر اپلیکیشن با نقش فقط-خواندنی (Application Password) در GitHub Secrets، یا خروجی XML از Tools → Export. این کار جای خزش را نمی‌گیرد؛ مکمل آن است.

---

## G-09 — robots.txt و sitemap فعلی ✅ دریافت شد (۲۰۲۶-۱۲-۳۰)

**دریافت شد:** robots.txt زنده و فهرست کامل URLهای نقشهٔ سایت (`live/live_sitemaps.csv`، ‏۷۶۴ URL از خزش آزمایشی ۲۵ صفحه‌ای در ساعت 02:35 UTC). تطبیق با خروجی دیتابیس دقیق است: ۷۴۵ قلم منتشرشده + ۱۹ آرشیو تاکسونومی (۱۷ attraction_type + ۲ category) = ۷۶۴؛ هیچ قلم منتشرشده‌ای بیرون نقشهٔ سایت نیست.

---

## G-10 — تاریخچهٔ نسخه‌های قالب و تغییرات اخیر

**وضعیت:** تا حد زیادی از GitHub در دسترس است (۹۰ شاخه، ریلیزها، ۲۸۶۶ کامیت). اگر نسخه‌ای خارج از Git روی سایت نصب شده (مثل `2.55.20`–`2.55.40` که فقط از Drive نصب می‌شوند)، فهرست آن نسخه‌ها + تاریخ نصب را بدهید تا `data_date` دقیق شود.

---

## G-11 — GSC API با سرویس‌اکانت (اختیاری، جایگزین کامل export)

**یافته:** در GSC یک سرویس‌اکانت با نقش Owner وجود دارد: `gsc-arian-bot@site-audit-reporting-q.iam.gserviceaccount.com`.
**چرا مهم:** با آن می‌توان بدون سقف ۱٬۰۰۰ ردیف و روزانه دادهٔ Performance/Indexing را خودکار کشید.
**روش:** کلید JSON سرویس‌اکانت را در GitHub Secrets بگذارید (`GSC_SA_KEY`) — کلید را در چت نفرستید. بعد از آن من اسکریپت `tools/site-audit/fetch_gsc_api.py` را می‌سازم و اجرا می‌کنم.

---

## G-12 — گزارش‌های امنیتی/سلامت وردپرس ✅ بخش سلامت سایت دریافت شد (۲۰۲۶-۱۲-۳۰)

**دریافت شد:** اسکرین‌شات زبانهٔ Status سلامت سایت (وضعیت **Good/خوب** + ‏۴ پیشنهاد بهبود) و متن کپی‌شدهٔ زبانهٔ Info از مالک رسید و ثبت شد: `data/site-audit/phase1/wp-site-health-status-2026-12-30.jpg`، `wp-site-health-info_2026-12-30.txt` و جدول ساخت‌یافتهٔ `phase1_wp_site_health_2026-12-30.csv` (۵۸ ردیف)؛ منبع: `SRC-WP-SITE-HEALTH-20261230` در `live/live_source_inventory.csv`.
**یافته‌های اصلی:** قالب فعال `sa-gp-child 2.55.40`؛ افزونه‌های فعال: LiteSpeed Cache ‏۷٫۹٫۶، UpdraftPlus ‏۱٫۲۶٫۱۷، «ممیزی مقالات زنده» ‏۲٫۱٫۰؛ افزونهٔ غیرفعال: Perfmatters ‏۲٫۶٫۴؛ mu-plugins: Mizbanfa One-Click Login ‏۲٫۰٫۰، حذف بخش‌های اضافی/هاب رتبه‌بندی ‏۱٫۲٫۰، WP Toolkit ‏۶٫۱۲٫۰-۱۱۰۳۹؛ سرور LiteSpeed/PHP ‏۸٫۴٫۲۹ و MariaDB ‏۱۱٫۴٫۱۴؛ ‏`WP_CACHE=true`؛ رویداد ازموعدگذشتهٔ `sa_social_bulk_event` و نبود آبجکت‌کش دائمی از پیشنهادهای Status هستند.
**هنوز کم است:** اندازهٔ مسیرها/دیتابیس در متن Info `loading...` مانده (**داده ندارم**، نه صفر)؛ دادهٔ ریسک امنیتی ویجت WP Toolkit جداگانه نیامده؛ نسخهٔ والد در Info ‏۳٫۶٫۱ است ولی در snapshot قبلی ۳٫۱ ثبت شده بود (`needs-review`).

---

## G-13 — GA4 تاریخچهٔ بلندمدت و دسترسی API/اکسپورت

**دریافت شد (۲۰۲۶-۱۲-۳۰، جزئی):** گزارش PDF مالک → ۶ روز GA4 (۲۰۲۶-۱۲-۲۴ تا ۱۲-۲۹) برای `properties/570202014`. در `live/report_ga4_*.csv`.
**هنوز کم است:** بازهٔ بلندمدت (۳ تا ۱۲ ماه)، Compare با سال قبل، مسیر کاربر (Path exploration)، و دادهٔ رویدادهای سفارشی با پارامتر.
**روش:** در GA4 → Reports → Engagement/Life cycle، بازهٔ ۱۲ ماه، دکمهٔ Share/Export → Download CSV (یا `Export to Google Sheets`) و همان ۶ جدول (Overview, Pages, Landing pages, Channels, Source/Medium, Device) را بفرستید. اگر دسترسی API بدهید (همان سرویس‌اکانت با نقش Viewer روی پراپرتی) من خودکار می‌کشم.

---

## G-14 — دادهٔ Search Console از مسیر API (تکمیل اعداد ایمیلی)

**یافتهٔ تازه:** گزارش نشان می‌دهد عدد ۲۸ روزهٔ GSC در ایمیل‌ها ۲٫۱K و در ایمیل ۲۰۲۶-۱۲-۲۴ برابر ۱٫۲K است، در حالی که export ما برای ۳ ماه ۳٬۲۰۹ کلیک نشان می‌دهد. برای رفع این تناقض، دادهٔ API لازم است.
**روش:** همان G-11 (`GSC_SA_KEY` در GitHub Secrets).

---

## اولویت درخواست

0. **G-13/G-14** (GA4 بلندمدت + GSC از API) — با گزارش PDF بخشی حل شد؛ تکمیل اختیاری.
1. ~~**G-01** (خزش HTML رندرشده)~~ ✅ کامل شد (۷۶۴/۷۶۴). قدم بعدیِ فاز ۱: Mapping نهایی legacy↔live (۱-د) ← آمار بدون قضاوت (۱-ه).
2. G-05، G-06، G-04 — تکمیل legacy (Linear/Notion/Docs).
3. G-11 (اختیاری) — برای دادهٔ کامل GSC بدون سقف ۱۰۰۰ ردیف.
4. G-02، G-10 — تکمیل قطعیت (G-08 ✅ بسته شد؛ G-12 سلامت سایت ✅، فقط اندازهٔ مسیرها و دادهٔ ریسک امنیتی WP Toolkit داده ندارم).
5. ~~G-03~~ ✅ دریافت و استخراج شد.

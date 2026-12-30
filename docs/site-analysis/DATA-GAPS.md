# شکاف‌های داده (Data Gaps) + روش پرکردن و ارسال

هر شکاف: چه چیزی کم است، چرا مهم است، دقیقاً چطور پر می‌شود، خروجی چه فرمتی است، و چطور به من برسد.

---

## G-01 — خزش زندهٔ سایت (بحرانی)

**کم است:** وضعیت HTTP، عنوان/متا/تیترهای واقعیِ امروز، canonical، robots meta، schema، لینک‌ها، تصاویر، عمق و والدِ هر صفحه.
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

## G-03 — Google Search Console (بحرانی برای فاز ۳)

**کم است:** Performance (Queries/Pages/Countries/Devices، بازهٔ ۱۶ ماه) + Pages/Indexing + Sitemaps.
**روش (ساده‌ترین):** در GSC → Performance → دکمهٔ Export → هر چهار تب را CSV کنید، یا «Bulk Export» به BigQuery/Sheets. برای Indexing: Pages → Export.
**فرمت:** CSV خام همان‌طور که GSC می‌دهد (من خودم به قالب استاندارد و `epoch=live` تبدیل می‌کنم). اگر دسترسی مستقیم API بدهید (`Search Console API` با سرویس‌اکانت فقط-خواندنی)، خودم می‌کشم؛ رمز را در چت نفرستید — در GitHub Secrets بگذارید.
**قالب مقصد:** `data/site-audit/live/gsc_query_page_TEMPLATE.csv` و `gsc_page_query_TEMPLATE.csv`.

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

## G-08 — دسترسی فقط-خواندنی CMS (اختیاری ولی مفید)

**کم است:** تطبیق قطعی صفحه‌ها با دیتابیس، مستقل از HTML.
**روش:** کاربر اپلیکیشن با نقش فقط-خواندنی (Application Password) در GitHub Secrets، یا خروجی XML از Tools → Export. این کار جای خزش را نمی‌گیرد؛ مکمل آن است.

---

## G-09 — robots.txt و sitemap فعلی

**کم است:** نسخهٔ امروز. (فایل `robots.txt` در ریپو تولید می‌شود ولی نسخهٔ زنده باید تأیید شود.)
**روش:** خودکار با اجرای G-01 پر می‌شود (`live_robots.txt` + `live_sitemaps.csv`).

---

## G-10 — تاریخچهٔ نسخه‌های قالب و تغییرات اخیر

**وضعیت:** تا حد زیادی از GitHub در دسترس است (۹۰ شاخه، ریلیزها، ۲۸۶۶ کامیت). اگر نسخه‌ای خارج از Git روی سایت نصب شده (مثل `2.55.20`–`2.55.40` که فقط از Drive نصب می‌شوند)، فهرست آن نسخه‌ها + تاریخ نصب را بدهید تا `data_date` دقیق شود.

---

## اولویت درخواست

1. **G-01** (خزش) — بدون آن فاز ۱-ب متوقف است.
2. **G-03** (GSC) — بدون آن فاز ۳ نمی‌تواند اولویت‌بندی کند.
3. G-05، G-06، G-04 — تکمیل legacy.
4. G-02، G-08، G-10 — تکمیل قطعیت.

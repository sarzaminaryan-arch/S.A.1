# فاز ۱ — سند اجرا (فقط خواندنی؛ شروع: ۲۰۲۶-۱۲-۳۰)

> فاز ۱ = ممیزی و تکمیل داده. **هیچ تغییری روی سایت انجام نمی‌شود.** ورود به فاز ۲ فقط پس از تأیید مالک.
> گزارش ممیزی: `PHASE-1-SEO-AUDIT-2026-12-30.md` · فازبندی: `PHASE-PLAN-2026-12-30.md`

## ۱. کاری که خودکار انجام شد / می‌شود (بدون نیاز به مالک)

| گام | کار | خروجی | وضعیت |
|---|---|---|---|
| ۱-الف | فهرست تست URLها از داده‌های موجود ساخته شد: اشتراک GSC ‏Top1000 و ایندکس‌شده‌های خارج از خزش + نمونه‌های 404 و Crawled-not-indexed در GSC = **۱۶۳ URL** (۶۵ تای آن‌ها همتای زندهٔ مشخص دارند: راهنماها و `/city/isfahan/`) | `data/site-audit/phase1/phase1_url_testlist.csv` | 🟢 انجام شد |
| ۱-ب | کاوش زندهٔ همان ۱۶۳ URL با GitHub Actions (GET فقط‌خواندنی، ثبت زنجیرهٔ ریدایرکت + وضعیت نهایی + title/robots/canonical نهایی) — سندباکس به دامنه دسترسی ندارد (TLS خطا، PIT-11) | `data/site-audit/phase1/phase1_probe_results.csv` (پس از اجرا کامیت می‌شود) | 🟢 در حال اجرا |
| ۱-ج | جدول تصمیم پیش‌نویس فاز ۱ از روی نتیجهٔ کاوش (هر ردیف: مشکل و شاهد، اولویت، اقدام پیشنهادی، مقصد 301، اطمینان، وضعیت تأیید مالک=در انتظار) | `data/site-audit/phase1/PHASE-1-DECISION-TABLE.csv` (پس از کاوش ساخته می‌شود) | 🟡 پس از ۱-ب |

یافتهٔ ثبت‌شده پیش از کاوش: دو URL نمونهٔ «404» در GSC (`/attraction/vank-cathedral/` و `/attraction/shah-cheragh/`، آخرین خزش گوگل اکتبر) در خزش ۳۰ دسامبر **200** هستند؛ کاوش زنده وضعیت امروز را قطعی می‌کند. هیچ تصمیمی قبل از کاوش گرفته نمی‌شود.

## ۲. کاری که فقط مالک/سرور می‌تواند انجام دهد (دقیق، گام‌به‌گام)

### ۲-۱) Re-export کامل از Search Console (برای بستن تناقض noindex و فهرست کامل ۴۸/۵۲/۸۵)
1. https://search.google.com/search-console › پراپرتی `https://sarzaminaryan.ir/`
2. **Page indexing** (منوی Indexing › Pages): برش «All known pages» و برش فیلتر `wp-sitemap.xml` را جدا انتخاب کنید؛ برای هر دلیل (Not found 404، Excluded by ‘noindex’ tag، Duplicate without user-selected canonical، Page with redirect، Discovered/Crawled – currently not indexed) دکمهٔ **Export** (بالای جدول) › فایل ZIP را در پوشهٔ Drive منبع آپلود کنید.
3. **Sitemaps** (منوی Indexing › Sitemaps): روی `wp-sitemap.xml` کلیک › برای هر ۸ زیرنقشه اسکرین‌شات/Export از «Discovered / Indexed» بگیرید.
4. **Links** (منوی Links › External links): دکمهٔ **Export** › آپلود همان ZIP (بک‌لینک فعلاً «داده ندارم» است).

### ۲-۲) اسکرین‌شات سلامت سایت + PSI (برای بستن «داده ندارم» افزونه‌ها و CWV)
1. پیشخوان وردپرس › **ابزارها › سلامت سایت › زبانهٔ Info**: از بخش‌های WordPress، PHP، Plugins و Theme اسکرین‌شات بگیرید (فهرست افزونه‌ها و نسخه‌ها دقیقاً همین‌جاست).
2. https://pagespeed.web.dev برای هر URL زیر، حالت **Mobile**، نتیجه (LCP/INP/CLS) را ثبت کنید:
   `https://sarzaminaryan.ir/` · `/city/baharestan/` · `/travel-guide/trash-bag-emergency-raincoat/` · `/attraction/bisheh-waterfall-dorud/` · `/attraction-type/nature/` · `/rankings/`
   (اگر API key دارید، در GitHub Secrets با نام `PSI_API_KEY` بگذارید تا خودکار کشیده شود؛ کلید را در چت نفرستید.)

### ۲-۳) بررسی پلاکت Query × Page (اثبات قطعی cannibalization) — ۳ نمونه
GSC › **Performance** › در نوار جستجو کوئری را بنویسید (مثلاً `اندیمشک کجاست`) › تب **Pages**: URLهایی که برای همان کوئری نمایش دارند را ثبت کنید. برای ۳ کوئری «اندیمشک کجاست»، «ملارد کجاست»، «گراز» کافی است.

## ۳. معیار بستن فاز ۱

- [ ] نتایج کاوش ۱۶۳ URL ثبت و جدول تصمیم پیش‌نویس ساخته شود (۱-ب و ۱-ج)
- [ ] خروجی‌های ۲-۱، ۲-۲، ۲-۳ مالک دریافت شود یا رسماً «فعلاً لازم نیست» ثبت شود
- [ ] مالک جدول تصمیم را ردیف‌به‌ردیف تأیید کند (301 با مقصد / 410 / بماند)
- [ ] **تأیید صریح مالک برای ورود به فاز ۲** ثبت شود

تا آن زمان: فاز ۲ شروع نمی‌شود و هیچ ریدایرکت/حذفی روی سایت انجام نمی‌شود.

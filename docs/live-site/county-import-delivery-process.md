# سازوکار رسمی تولید و تحویل فایل درون‌ریزی شهرستان‌ها (قانون اجرایی)

تاریخ: 2026-12-12 · وضعیت: **ملاک عمل** — هر مقاله تا زمانی که بستهٔ کامل ZIP آن در پوشهٔ تحویل درایو ننشیند، «تحویل‌شده» حساب نمی‌شود.

---

## ۱) قاعدهٔ کلی (یک خط)

هر مقالهٔ شهرستان = **یک بستهٔ ZIP کامل** به نام `<slug>.zip` شامل `article.json` (با همهٔ موارد سئو) + `content.html` + `filter-report.md` → بارگذاری در **پوشهٔ «بسته‌های آمادهٔ درون‌ریزی»** در درایو → مالک دانلود می‌کند و با افزونهٔ «درون‌ریزی شهرستان‌ها» **جایگزین همان صفحه** می‌کند (بدون تغییر اسلاگ و عکس شاخص).

## ۲) دستور ساخت گام‌به‌گام (برای نویسنده/تیم تولید)

1. **برگهٔ دادهٔ شهرستان** را از مالک بگیرید (فکت‌ها/منابع را مالک می‌دهد؛ نویسنده بدون داده نمی‌نویسد).
2. متن را طبق **سند «راهنمای نگارش — قانون ۱٬۵۰۰»** بنویسید (۱٬۰۰۰–۱٬۵۰۰ واژه، هدف ≈۱٬۵۰۰؛ تمرکز: زیرساخت اخیر، وعده‌ها با ✓/◐/✕، مشکلات، خواسته‌های مردم).
3. **`article.json`** را بسازید — همهٔ موارد سئو **اجباری**:

| گروه | فیلدها | قاعده |
|---|---|---|
| هویت | `schema` (`sa-county-article/1.0`)، `slug`، `name`، `excerpt` | `slug` = اسلاگ موجود شهرستان؛ هرگز تغییر نمی‌کند |
| سئو | `seo.title`، `seo.description`، `seo.keyword`، `seo.og_title`، `seo.og_description` | **هر ۵ فیلد پر شود** |
| منابع | `sources` (آرایهٔ `{title, org, url, date}`) | **دقیقاً ۲ یا ۳**؛ عنوانِ دقیقِ صفحه (نه نام سایت)؛ نشانیِ دقیقِ همان صفحه؛ ≥۲ دامنه؛ ویکی ≤۱؛ منبعِ تاریخ‌دار برای وعده/پروژه/مشکل |
| پرسش‌ها | `faq` (آرایهٔ `{q, a}`) | **حداقل ۳** |
| متا | `meta`: `sa_city_slug`، `lat`/`lng` (در صورت وجود)، `sa_google_map_url`، `sa_cty_promises`، `sa_cty_problems`، `sa_cty_needs` | متاهای هویتی (`sa_city_id`، `sa_province_id`، …) هرگز نوشته نشوند |

4. **`content.html`** را بسازید: بلوک‌های گوتنبرگ + مارکرهای `<!-- sa:sec:KEY -->`؛ تیترهای h2 مو‌به‌موی الگو (فقط نام شهرستان جایگزین می‌شود)؛ **ترتیب بخش‌ها: `intro` → `map` → [`history`] → [`people`] → `economy` → [`stay`] → `modern`** (modern همیشه آخر)؛ داخل modern چهار زیربخش h3 با متن دقیق:
   - «زیرساخت‌های ۱۰ سال اخیر»
   - «وعده‌ها و پروژه‌های رفاهی: چه شد؟» (با نشان ✓/◐/✕ + رضایت مردم)
   - «مشکلات امروز شهرستان»
   - «مردم چه می‌خواهند؟»
   ممنوعات: H1، جدول، `sup`/پاورقی عددی، واژهٔ «باید»، جای‌نگه‌دار، لینک بیرونی در بدنه. لازم: **دقیقاً یک** پیوند به `/province/<استان>/` در intro یا map (حداکثر یک‌بار به هر مقصد).
5. **`filter-report.md`** را ضمیمه کنید (گزارش فیلتر؛ باید **PASS** باشد).
6. هر سه فایل را **در ریشهٔ** یک ZIP به نام `<slug>.zip` بگذارید (بدون پوشهٔ اضافه).
7. چک‌لیست §۵ را بگذرانید و تحویل دهید.

## ۳) تحویل به درایو (سازوکار رسمی)

- **پوشهٔ رسمی تحویل:** «بسته‌های آمادهٔ درون‌ریزی (import-ready)» — زیرپوشهٔ پوشهٔ تحویل دائمی (`19Ya2y8a80JIHK4LfbSSoZCvOldGwnakN`). لینک پوشه ثابت است.
- هر شهرستان = **یک فایل** `<slug>.zip`. نام فایل فقط اسلاگ لاتین (`jolfa.zip` — نه «جلفا.zip»، نه `jolfa-final.zip`).
- **نسخه‌بندی ممنوع** (v2، final، تاریخ و … نگذارید)؛ برای اصلاح، **همان نام فایل** را جایگزین کنید.
- مقاله‌ای که ZIP آن در پوشه نیست، تحویل‌نشده است. فایل ZIP بدون `article.json`/`content.html` تحویل‌شده نیست.

## ۴) به‌روزرسانی مالک (یک مسیر — همیشه همین)

1. ZIP را از پوشهٔ درایو دانلود کنید.
2. پیشخوان ← ابزارها ← «درون‌ریزی شهرستان‌ها» ← «بارگذاری و افزودن به فهرست».
3. رنگ سلامت هر ردیف را بخوانید: ✅ = تیک و اجرا · ⚠️ = «جزئیات و بررسی» را ببینید (قابل تأیید) · ❌ = فایل را برای اصلاح برگردانید.
4. تیک ردیف‌های تأییدشده ← «اجرای درون‌ریزی موارد تأییدشده».
5. تضمین‌ها: اسلاگ تغییر نمی‌کند · عکس شاخص دست نمی‌خورد · وضعیت انتشار حفظ می‌شود · متن قبلی در `_sa_import_backup_content` محفوظ است · اجرای دوباره بی‌خطر است.

## ۵) چک‌لیست تحویل (گیت‌های سخت — همه باید ✓ باشند)

- [ ] نام ZIP = `<slug>.zip` و سه فایل در ریشه.
- [ ] `article.json`: هر ۵ فیلد seo پر · دقیقاً ۲–۳ منبع با نشانی دقیق صفحه · ≥۳ پرسش · متای کامل.
- [ ] `content.html`: ترتیب و تیترهای دقیق · ۴ زیربخش h3 مدرن · بدون H1/جدول/sup/«باید»/جای‌نگه‌دار/لینک بیرونی · دقیقاً یک پیوند استان.
- [ ] ۱٬۰۰۰–۱٬۵۰۰ واژه.
- [ ] `filter-report.md` نشان PASS.
- [ ] در پوشهٔ «بسته‌های آمادهٔ درون‌ریزی» بارگذاری شده.

## ۶) نوبت‌بندی شهرستان‌ها — ۱۳۵ باقی‌مانده در ۱۱ نوبت

> فردوس و نطنز انجام‌شده‌اند (پیش‌نویس روی سایت، ۱۳۷ − ۲ = ۱۳۵). نوبت‌ها به ترتیب اجرا می‌شوند؛ هر نوبت = یک تا دو نشست کاری.

### نوبت ۱ — بسته‌بندی متن آماده (۱۶) — ✅ تحویل و منتشرشده (۲۰۲۶-۱۲-۱۲)
صحنه `sahneh` · ماسال `masal` · شمیرانات `shemiranat` · املش `amlash` · فامنین `famenin` · دالاهو `dalahu` · دهاقان `dehaqan` · فاریاب `faryab` · اشکذر `ashkezar` · چادگان `chadegan` · کوهبنان `kuhbanan` · کوهپایه `kuhpayeh` · کرخه `karkheh` · جازموریان `jazmurian` · گنبکی `gonbaki` · خمام `khomam`
> متن این‌ها آماده است؛ فقط بستهٔ ZIP کامل (با سئو) ساخته می‌شود. متون بالای ۱٬۵۰۰ واژه را کوتاه‌سازی توصیه می‌شود (⚠️ قابل تأیید است ولی بهتر است اصلاح شود).

### نوبت ۲ — وصلهٔ متن (۶) — ✅ تحویل‌شده (۲۰۲۶-۱۲-۱۲)
گتوند `gotvand` · رامشیر `ramshir` · اندیکا `andika` · هویزه `hoveyzeh` · هندیجان `hendijan` · آغاجاری `aghajari`
> کار: افزودن/تکمیل `modern`، رفع جمله‌های تکراری، پیوند استان + بسته‌بندی.
> تحویل: `batch2-counties.zip` (شامل ۶ زیپ کامل) در پوشهٔ آمادهٔ درون‌ریزی — شناسهٔ فایل `16yq4GO0lkckAEHyGQ4g2fPHmBIeOFALg` — هر ۶ سبز (۱٬۰۲۲–۱٬۰۷۳ واژه)، کنترل شنگل ۵تایی بین همهٔ ۲۲ مقالهٔ منتشره/جدید: صفر برخورد.

### نوبت ۳ — بازسازی ساختاری، نیمهٔ اول (۱۲) — ✅ تحویل‌شده (۲۰۲۶-۱۲-۱۲)
مینودشت `minudasht` · جم `jam` · گمیشان `gomishan` · دهلران `dehloran` · دهگلان `dehgolan` · جلفا `jolfa` · مراوه‌تپه `maraveh-tappeh` · چرداول `chardavol` · حمیدیه `hamidiyeh` · بافق `bafq` · لالی `lali` · خاتم `khatam`
> تحویل: `batch3-counties.zip` (شامل ۱۲ زیپ کامل) در پوشهٔ آمادهٔ درون‌ریزی — شناسهٔ فایل `1dHScCTSSrRBpnDN8jPgZ4qvSjLWd2ryi` — هر ۱۲ سبز (۱٬۲۷۱–۱٬۴۲۷ واژه)، کنترل شنگل ۵تایی بین همهٔ ۳۴ مقالهٔ منتشره/جدید: صفر برخورد. ساختار: `modern` (۴ زیربخش H3) افزوده شد، `sa-cite` وجود نداشت (بدون تغییر)، منابع دقیق از ریجستری متا (۳ منبع، ≥۲ دامنه، اول amar)، پیوند استان دقیقاً ۱. موتور: `tools/wp-agent/batch3_data.py` + `batch3_fix.py` + `build_batch3.py`.

### نوبت ۴ — بازسازی ساختاری، نیمهٔ دوم (۱۱)
بشاگرد `bashagard` · چرام `choram` · قصر شیرین `qasr-e-shirin` · بهاباد `behabad` · بدره `badreh` · سیروان `sirvan` · جرقویه `jarqavieh` · میمه و وزوان `meymeh-vazvan` · چوار `chavar` · فرخ‌شهر `farrokhshahr` · زارچ `zarach`
> نوبت‌های ۳–۴: افزودن بخش `modern` + حذف نشانگرهای `sa-cite` + نشانی دقیق منابع + پیوند استان + بسته‌بندی.

### نوبت ۵ — نگارش از صفر (۱۹) — باقی‌ماندهٔ w27 + w28
ازنا `azna` · زهک `zehak` · عسلویه `asaluyeh` · زرین‌دشت `zarrin-dasht` · طبس `tabas` · درگز `dargaz` · کردکوی `kordkuy` · قیر و کارزین `qir-va-karzin` · عجب‌شیر `ajabshir` · مهرستان `mehrestan` · استهبان `estahban` · خرمدره `kharadere` · هیرمند `hirmand` · زرندیه `zarandieh` · گالیکش `galikash` · قصرقند `qasr-e-qand` · نمین `namin` · دیر `deyr` · شوط `showt`

### نوبت ۶ — نگارش از صفر (۱۴) — w29
محلات `mahallat` · جوین `jovein` · دلیجان `delijan` · بیله‌سوار `bileh-savar` · کیار `kiar` · ایوان `eyvan` · فاروج `faruj` · فنوج `fanuj` · اردل `ardal` · نیمروز `nimruz` · آبدانان `abdanan` · طارم `tarom` · کلیبر `kaleybar` · سیریک `sirik`

### نوبت ۷ — نگارش از صفر (۱۴) — باقی‌ماندهٔ w30
رستم `rostam` · آوج `avaj` · ارسنجان `arsanjan` · دنا `dena` · کوهرنگ `kuhrang` · خنج `khonj` · هامون `hamun` · سربیشه `sarbisheh` · زیرکوه `zirkuh` · ماهنشان `mahneshan` · نایین `nain` · رومشکان `rumeshkan` · میامی `meyami` · سروستان `sarvestan`

### نوبت ۸ — نگارش از صفر (۱۱) — w31 — ✅ تحویل شد (§۶.۹)
خوشاب `khoshab` · جاجرم `jajarm` · ایجرود `ejrud` · کمیجان `komijan` · فریدونشهر `fereydunshahr` · سرایان `sarayan` · خوانسار `khansar` · خداآفرین `khoda-afarin` · بجستان `bajestan` · چاراویماق `charoymaq` · پاسارگاد `pasargad`

### نوبت ۹ — نگارش از صفر (۱۴) — w32 ✅ تحویل شد (§۶.۱۰)
سلطانیه `soltaniyeh` · بن `ben` · خوسف `khusf` · گرمه `garmeh` · تفرش `tafresh` · کوثر `givi` · داورزن `davarzan` · ملکشاهی `malekshahi` · خور و بیابانک `khur-biabanak` · طالقان `taleghan` · آشتیان `ashtian` · سرخه `sorkheh` · آرادان `aradan` · باروق `baruq`

### نوبت ۱۰ — نگارش از صفر (۹) — w33 ✅ تحویل شد (§۶.۱۱ سند تحویل)
ورزنه `varzaneh` · هلیلان `halilan` · زبرخان `zebarkhan` · ششتمد `sheshtamad` · کوهسرخ `kuhsorkh` · بام و صفی‌آباد `bam-and-safiabad` · دزپارت `dezpart` · بمپور `bampur` · تفتان `taftan`

### نوبت ۱۱ — نگارش از صفر (۹) — w33 + w34 ✅ تحویل شد (§۶.۱۲ سند تحویل)
دشتیاری `dashtiari` · زرآباد `zarabad` · لاشار `lashar` · گلشن `golshan` · اوز `evaz` · بیضا `beyza` · زرقان `zarghan` · فلارد `falard` · مروست `marvast`

**جمع: ۱۶ + ۶ + ۱۲ + ۱۱ + ۱۹ + ۱۴ + ۱۴ + ۱۱ + ۱۴ + ۹ + ۹ = ۱۳۵ شهرستان.**

### ۶.۵ نوبت ۴ (۱۱ شهرستانِ نیمهٔ دوم — سه‌شنبه ۲۴/۹/۱۴۰۵)

- **دامنه:** bashagard, choram, qasr-e-shirin, behabad, badreh, sirvan, jarqavieh, meymeh-vazvan, chavar, farrokhshahr, zarach — بازسازی ساختاری از پیش‌نویس‌های مالک (هستهٔ ۹۹۲–۱٬۱۹۷ واژه) + مدرن ۴×H3 و شواهد منبع‌دار؛ **بدون بخش غذا** (مالک نداشت).
- **روش:** engine ترکیبی `tools/wp-agent/build_batch4.py` (الگوی نوبت ۳)؛ برش K4؛ متای ۲۸ کلیدی با intهای درست (نگاشت استان از `meta.sa_schema_contained_in`: farrokhshahr→chaharmahal-bakhtiari نه isfahan)؛ `tabnak_ghazvin` ناسازگار → از pick_sources حذف؛ badreh فقط ۲ منبع (حداقل قابل قبول).
- **ضدتکرار:** `tools/wp-agent/batch4_fix.py` در ۳ دور (۱+۴۲+۷ رشتهٔ اصلاحی) — شنگل ۵تایی نهایی: **B4×corpus = 0 و B4×B4 = 0**.
- **نتیجه:** هر ۱۱ سبز، ۱٬۳۲۳–۱٬۴۲۱ واژه؛ لینک استان دقیقاً ۱؛ h2 ساده (`wp:heading -->`) مطابق کورپوس نوبت‌های ۱–۳.
- **زیپ‌های تکی:** `deliverables/county-import/batch4/<slug>.zip` (article.json + content.html + filter-report.md).
- **زیپ ترکیبی:** `batch4-counties.zip` (۸۱ KB، ۱۱ فایل) — Drive **`1vXyqFWdyUBgYBlzQTuFvNg6CpLMBPWkM`** (در پوشهٔ درون‌ریزی `1Ik3x0MCOzI8SkrXAmEngmBgfOsPWM0zg`).
- **درنگ مالکیتی:** نوبت ۵+ (۹۰ شهر بدون پیش‌نویس) طبق «مبدأ داده» فقط با «برگهٔ دادهٔ مالک» نوشته می‌شود.

### ۶.۶ نوبت ۵ (۱۹ شهرستان — جمعه ۲۸/۹/۱۴۰۵)

- **دامنه:** azna, asaluyeh, zehak, zarrin-dasht, tabas, kordkuy, dargaz, qir-va-karzin, ajabshir, mehrestan, estahban, kharadere, hirmand, galikash, zarandieh, qasr-e-qand, namin, deyr, showt — برگهٔ دادهٔ مالک یافت نشد؛ طبق استثنای «مبدأ داده»، نگارش پژوهش‌محور با منابع دست‌رس‌پذیر (ویکی فارسی + خبرگزاری‌ها + منابع رسمی استانی؛ URL کامل در sa_sources هر شهر) انجام شد.
- **روش:** engine `tools/wp-agent/build_batch5.py` (الگوی نوبت ۴؛ مکمل‌های EXTRA5/EXTRA5B/EXTRA5C/EXTRA5D)؛ متای ۲۸ کلیدی از `master-catalog.json` (جمعیت از REG_POP؛ اختلاف ویکی↔رجیستری با قید در filter-report)؛ فاصلهٔ تا مرکز استانِ بدون منبع برای ۶ شهر (asaluyeh, zarrin-dasht, kordkuy, dargaz, qir-va-karzin, ajabshir) تخمینی و قیددار؛ مختصات مدلیِ ۸ شهر با قید «راستی‌آزمایی در نقشه».
- **ضدتکرار:** `tools/wp-agent/batch5_fix.py` در ۴ دور (≈ ۱۹۰ رشتهٔ اصلاحی) — شنگل ۵تایی نهایی: **B5×corpus (batch1–4) = 0 و B5×B5 = 0**.
- **نتیجه:** هر ۱۹ سبز (BAD: 0)، ۱٬۰۰۰–۱٬۱۷۹ واژه؛ بدون placeholder ممنوع افزونه؛ لینک استان دقیقاً ۱؛ h2 ساده (`wp:heading -->`) مطابق کورپوس.
- **زیپ‌های تکی:** `deliverables/county-import/batch5/<slug>.zip` (article.json + content.html + filter-report.md؛ همان‌ها در `tools/wp-agent/out/b5/`).
- **زیپ ترکیبی:** `batch5-counties.zip` (۱۱۹ KB، ۱۹ فایل) — Drive **`11mEjy80HsLn82p9tddMzQsTvAoBDn0n5`** (در پوشهٔ درون‌ریزی `1Ik3x0MCOzI8SkrXAmEngmBgfOsPWM0zg`).

### ۶.۷ نوبت ۶ (۱۴ شهرستان — جمعه ۲۱/۹/۱۴۰۵)

- **دامنه:** mahallat, jovein, delijan, bileh-savar, kiar, eyvan, faruj, fanuj, ardal, nimruz, abdanan, tarom, kaleybar, sirik — برگهٔ دادهٔ مالک یافت نشد؛ طبق استثنای «مبدأ داده» (مجوز پژوهش‌محور مالک)، نگارش پژوهش‌محور با منابع دست‌رس‌پذیر (ویکی فارسی + خبرگزاری‌ها + منابع رسمی؛ URL کامل در sa_sources هر شهر).
- **روش:** engine `tools/wp-agent/build_batch6.py` (الگوی نوبت ۵؛ داده در `batch6_data.py` تا `batch6_data5.py` و مکمل‌های `batch6_extra.py`)؛ متای ۲۸ کلیدی از `master-catalog.json` (جمعیت از REG_POP؛ اختلاف ویکی↔رجیستری برای ۶ شهر — kaleybar, fanuj, ardal, eyvan, jovein, tarom — با قید در filter-report)؛ فاصلهٔ تا مرکز استانِ بدون منبع/متعارض برای ۱۱ شهر تخمینی یا میانه‌گزینی و قیددار؛ مختصات مدلیِ ۹ شهر با قید «راستی‌آزمایی در نقشه».
- **ضدتکرار:** `tools/wp-agent/batch6_fix.py` در ۳ دور (۹۳ رشتهٔ اصلاحی) — شنگل ۶تایی نهایی (حذف h2/h3 قالبی پیش از شمارش؛ معیار نوبت ۵): **B6×corpus (batch1–5) = 0 و B6×B6 = 0** (گزارش: `tools/wp-agent/out/b6-shingle.txt`).
- **نتیجه:** هر ۱۴ سبز (BAD: 0)، ۱٬۰۰۰–۱٬۰۹۰ واژه؛ بدون placeholder ممنوع افزونه؛ لینک استان دقیقاً ۱؛ h2 ساده (`wp:heading -->`) و ۴ H3 مدرن اجباری مطابق کورپوس.
- **زیپ‌های تکی:** `deliverables/county-import/batch6/<slug>.zip` (article.json + content.html + filter-report.md؛ همان‌ها در `tools/wp-agent/out/b6/`).
- **زیپ ترکیبی:** `batch6-counties.zip` (۸۷ KB، ۱۴ فایل) — Drive **`1X113w5FjAk_0TbgxE8k9_UZqPIjJeGfk`** (در پوشهٔ درون‌ریزی `1Ik3x0MCOzI8SkrXAmEngmBgfOsPWM0zg`).

### ۶.۸ نوبت ۷ (۱۴ شهرستان — چهارشنبه ۲۰/۹/۱۴۰۵)

- **دامنه:** rostam, avaj, arsanjan, dena, kuhrang, khonj, hamun, sarbisheh, zirkuh, mahneshan, nain, rumeshkan, meyami, sarvestan — برگهٔ دادهٔ مالک یافت نشد؛ طبق استثنای «مبدأ داده» (مجوز پژوهش‌محور مالک)، نگارش پژوهش‌محور با منابع دست‌رس‌پذیر (ویکی فارسی + خبرگزاری‌ها + منابع رسمی؛ URL کامل در sa_sources هر شهر).
- **روش:** engine `tools/wp-agent/build_batch7.py` (الگوی نوبت ۶؛ داده در `batch7_data.py` تا `batch7_data5.py` و مکمل‌های `batch7_extra.py`)؛ متای ۲۸ کلیدی از `master-catalog.json` (جمعیت از REG_POP؛ اختلاف ویکی/منابع↔رجیستری برای ۹ شهر — zirkuh, rumeshkan, arsanjan, rostam, avaj, dena, sarvestan, meyami, hamun — با قید در filter-report)؛ فاصلهٔ تا مرکز استانِ بدون منبع/متعارض برای ۱۰ شهر تخمینی یا میانه‌گزینی و قیددار؛ مختصات مدلیِ ۱۳ شهر با قید «راستی‌آزمایی در نقشه» (COORD_FLAGS).
- **ضدتکرار:** رفع گرام با جایگزینی‌های هدفمند روی `batch7_data*.py`/`batch7_extra.py` (۴ دور، ≈۱۴۰ رشته؛ `batch7_fix.py` بدون استفاده ماند) — شنگل ۶تایی نهایی (حذف h2/h3 قالبی پیش از شمارش؛ معیار نوبت ۵): **B7×corpus (batch1–6) = 0 و B7×B7 = 0** (گزارش: `tools/wp-agent/out/b7-shingle.txt`).
- **نتیجه:** هر ۱۴ سبز (BAD: 0)، ۱٬۰۰۲–۱٬۰۱۴ واژه؛ بدون placeholder ممنوع افزونه؛ لینک استان دقیقاً ۱؛ h2 ساده (`wp:heading -->`) و ۴ H3 مدرن اجباری مطابق کورپوس.
- **زیپ‌های تکی:** `deliverables/county-import/batch7/<slug>.zip` (article.json + content.html + filter-report.md؛ همان‌ها در `tools/wp-agent/out/b7/`).
- **زیپ ترکیبی:** `batch7-counties.zip` (۸۴ KB، ۱۴ فایل) — Drive **`1SMU9t_ErNIk00WJAX4chtphMgzOz6qvD`** (در پوشهٔ درون‌ریزی `1Ik3x0MCOzI8SkrXAmEngmBgfOsPWM0zg`).

### ۶.۹ نوبت ۸ — ۲۰۲۶-۱۲-۱۳

**نوبت ۸ تحویل شد (۲۰۲۶-۱۲-۱۳)** — ۱۱ شهرستان، [batch8-counties.zip](https://drive.google.com/file/d/1fOwbcQ_nn0_WiS7gZ5LndZVdCHE2cQip/view) و ۱۱ زیپ تکی در import-ready. آزمون PHP: ۱۱/۱۱؛ شنگل و امضای مشترک با نوبت‌های ۱–۷ و درون ۸: صفر. انتشار انجام نشد.

- حجم فایل ترکیبی ۸۱٬۸۲۶ بایت؛ MD5: `4c056c750ee474b779588a937d8ad3fa`؛ هر ۱۲ checksum پاسخ درایو با نسخه محلی برابر بود. برای افزونه مخزن، ZIP بیرونی را باز و ۱۱ زیپ داخلی را انتخاب کنید.
- ۲۸ کلید متا پیش از نرمال‌سازی، سه منبع در حداقل دو دامنه، پنج پرسش، پنج فیلد سئو و یک پیوند نسبی استان برای هر مقاله. قیدهای عددی در `filter-report.md` هر زیپ است. بررسی محلی با انتشار یا سنجش رضایت مردم فرق دارد.
- **بازتولید:** هفت فایل اصلی `batch1-counties.zip` تا `batch7-counties.zip` را از پوشه تحویل به `google_drive/` در ریشه بگیرید. از ریشه `python3 tools/wp-agent/build_batch8.py` سپس `python3 tools/wp-agent/run_shingle8.py` و `php tools/wp-agent/verify_batch8.php` (PHP با zip و mbstring). منبع متن `tools/wp-agent/batch8/*.mdx`، داده و مأخذ `batch8_data.py` و `batch8_geo.py`، خروجی `deliverables/county-import/batch8/` است. بایگانی‌ها وارد Git نمی‌شوند.
- ماژول مشترک `build_batch1.py` از روی HTML تحویلی بازسازی شد؛ HTML هر ۱۴ خروجی نوبت ۷ با اصل یکسان بود. بررسی جدید دامنه‌ها سخت‌گیرتر است. مبنای ضدتکرار نسخه‌های واقعی تحویل است، نه ساخت مجدد.

| شهرستان | بسته | واژه بدون تیتر | شناسه درایو |
|---|---|---:|---|
| خوشاب | `khoshab.zip` | 1346 | `1oBgzwz2KQe5DXFDp_wTIh4x2o05hnefp` |
| جاجرم | `jajarm.zip` | 1372 | `1_srnQKjt8PACIYsCXdOgxdhQQ7zpU4Hb` |
| ایجرود | `ejrud.zip` | 1327 | `1XfQS3sXW-6ZsQ8pECTPeqvZoYQ5wqOAE` |
| کمیجان | `komijan.zip` | 1352 | `1P2SNXk0DQ6A_VZeVHYS3sdYFc-e6Mi0J` |
| فریدونشهر | `fereydunshahr.zip` | 1312 | `1GT4mM7Lte6vvmFERBmhjwuSXWOlius-0` |
| سرایان | `sarayan.zip` | 1338 | `1ejAF5mUcbJGpFH0D4mut716sKvElndll` |
| خوانسار | `khansar.zip` | 1328 | `1JT43cfkyIW2ykjhQz7-F1q9U4Sgrnqlg` |
| خداآفرین | `khoda-afarin.zip` | 1313 | `13FBiXliQcLQgShQCwlRtokTiLePgtseB` |
| بجستان | `bajestan.zip` | 1334 | `15bJSPDb44idc0ABpwgnwdjaaMuRMF-GI` |
| چاراویماق | `charoymaq.zip` | 1310 | `1X08l8R96bOVTSWsk6Lkg7kt3EweX5eGD` |
| پاسارگاد | `pasargad.zip` | 1357 | `1sLdy6knnGbe8Pbn8_e7ZuKJ9lKO22Com` |

### ۶.۱۰ نوبت ۹ (w32) — ۲۰۲۶-۱۲-۱۳

**نوبت ۹ تحویل شد (۲۰۲۶-۱۲-۱۳)** — [batch9-counties.zip](https://drive.google.com/file/d/1tCXx7RXm6HEaeGCxy4-bJ4hMZ3OJ_8te/view) و ۱۴ زیپ تکی در import-ready، تطبیق MD5 هر ۱۵ فایل. PHP: ۱۴/۱۴، شنگل شش‌تایی و امضا درون نوبت و نسبت به ۱۰۳ متن پیشین: صفر. بدون انتشار در سایت.

- تجمیعی ۱۰۱٬۳۸۲ بایت؛ MD5 `892f81c5ffb28cc2a848a1ec01aa83d5`. سه گروه پنج‌تایی. هر تکی: ۲۸ متای خام، ۵ FAQ، ۵ فیلد SEO، ۳ منبع، ۱ پیوند استان. مجموع بدنه ۱۸٬۴۱۰ واژه بدون تیتر.
- بازتولید از ریشه با `google_drive/batch{1..8}-counties.zip`: ابتدا `python tools/wp-agent/build_batch9.py` سپس `python tools/wp-agent/run_shingle8.py 9` و `php tools/wp-agent/verify_batch8.php 9` (اینجا php-wasm-cli با ZipArchive). پیش‌فرض دو ابزار آخر ۸ است؛ بازسازی ۸ همان MD5 قبلی را داد.
- مراجع پژوهشی تکمیلی فقط در `batch9_data.py`، نه در فهرست عمومی. مختصات تقریبی مراکز؛ از جمله خور که کلید مستقیم نداشت. جمعیت خالی باروق با مجموع ۱۵۸۰۰ و ۶۵۸۵ در مرز کنونی (بخش سابق میاندوآب در ۱۳۹۵) جایگزین شد، نه آمار مستقل شهرستان در آن زمان؛ قید در متن، FAQ و گزارش. کاتالوگ تغییر نکرد. اختلاف آمار پروژه لاسجرد در گزارش سرخه ثبت شد.

| شهرستان | فایل | واژه بدنه | Drive ID |
|---|---|---:|---|
| سلطانیه | `soltaniyeh.zip` | 1345 | `1p4n-deM3UmXZlbB5GghNIbh7LQxlJeF8` |
| بن | `ben.zip` | 1319 | `1ur6EEz7JwFFbcTS32LaTZ9h2wi0QELFZ` |
| خوسف | `khusf.zip` | 1305 | `10TXKb57Lx760XJ-emkKHsZvMbL7ICGH5` |
| گرمه | `garmeh.zip` | 1303 | `11Pw3HNXp6x1hCXZIQfNE_4vkaK422wVR` |
| تفرش | `tafresh.zip` | 1327 | `1uuJe2RAKafNDYowxvpqLyUbGDOoygci6` |
| کوثر | `givi.zip` | 1320 | `1QMHQCaD3mHr-c-m30ku5JLKZq9ryJnog` |
| داورزن | `davarzan.zip` | 1292 | `1qheZiggd9r5gEt1iz8k3amJrxZFQEoOg` |
| ملکشاهی | `malekshahi.zip` | 1297 | `1LsOuRwV4SmH8zwX7AqIPPVpuQo5_M8cL` |
| خور و بیابانک | `khur-biabanak.zip` | 1321 | `10c052QcA9XOBBFAn1TotX9owmXamctiJ` |
| طالقان | `taleghan.zip` | 1305 | `1PI0E_jnjT8GZ-L0OqdY3TnCSeF7WXcjf` |
| آشتیان | `ashtian.zip` | 1311 | `1IQmbyiA-Ogu6jKj4bncQBzZlXSMuw8TE` |
| سرخه | `sorkheh.zip` | 1303 | `1_gH4uYZAra4dBIjrESI0JQTN2YAtsrYY` |
| آرادان | `aradan.zip` | 1324 | `1B5BssbuS4IlIvab80OXATw_9KQdK4e-L` |
| باروق | `baruq.zip` | 1338 | `1xlNM_VN6rsfe_z_Kf0X85zbFZqy7fIVq` |

### ۶.۱۱ — ✅ تحویل نوبت ۱۰ (۲۰۲۶-۱۲-۱۳)

نوبت ۱۰: [batch10-counties.zip](https://drive.google.com/file/d/1e9G_FhCgDHJ2wVkZshRJKwpInHdBGYvL/view) و ۹ تکی در import-ready؛ 12006 واژه بدنه، PHP ۹/۹، شنگل شش‌تایی و امضا درون دسته و مقابل 117 متن قبلی صفر. MD5 هر ده فایل مطابق نسخه محلی.

تجمیعی 66548 بایت، MD5 `81b47d4130916ffcb167c72c700d0507`.

| شهرستان | فایل | واژه بدنه | جمعیت ۱۳۹۵ و اجزا | Drive ID |
|---|---|---:|---|---|
| [ورزنه](https://fa.wikipedia.org/wiki/شهرستان_ورزنه) | `varzaneh.zip` | 1336 | 27102 (18028 + 9074) | `1bv3i0q01wjuKK5Unmlja2yBKuovbiULZ` |
| [هلیلان](https://fa.wikipedia.org/wiki/شهرستان_هلیلان) | `halilan.zip` | 1323 | 15276 (9447 + 5829) | `1ewgf34j5BM3zKzY3Ok1bkh8YEcznS5U7` |
| [زبرخان](https://fa.wikipedia.org/wiki/شهرستان_زبرخان) | `zebarkhan.zip` | 1333 | 56635 (45401 + 11234) | `1qhqJZAA2aay1atTkDI6TLtCbidsOSObr` |
| [ششتمد](https://en.wikipedia.org/wiki/Sheshtamad_District) | `sheshtamad.zip` | 1350 | 24261 (6871 + 4385 + 5771 + 4126 + 3108) | `1DR6-ya7WUJhYbrOXHRJM-9Vb9J_rtal8` |
| [کوهسرخ](https://fa.wikipedia.org/wiki/شهرستان_کوهسرخ) | `kuhsorkh.zip` | 1342 | 25014 (17044 + 7970) | `1zENcUCNuU_vlgX6enY_YcVRwD0NSIzTQ` |
| [بام و صفی‌آباد](https://fa.wikipedia.org/wiki/شهرستان_بام_و_صفی‌آباد) | `bam-and-safiabad.zip` | 1338 | 16887 (9985 + 6902) | `1VzfCXxCJMQFmJYv82QUqXCOt68F1wCMf` |
| [دزپارت](https://fa.wikipedia.org/wiki/شهرستان_دزپارت) | `dezpart.zip` | 1329 | 19351 (13040 + 6311) | `1EQQhVrUL_cYGnKNDf8FV-StBx9ZX_aHw` |
| [بمپور](https://fa.wikipedia.org/wiki/شهرستان_بمپور) | `bampur.zip` | 1324 | 60557 (43763 + 16794) | `1BAgl4Sy0M4b3Cb_157U-C-VGhB--PLJF` |
| [تفتان](https://fa.wikipedia.org/wiki/شهرستان_تفتان) | `taftan.zip` | 1331 | 44176 (44176) | `1LBG_Al8JnJLZCrKvmaj9JO6vHQ6GdDs1` |

### ۶.۱۲ — ✅ تحویل نوبت ۱۱ (۲۰۲۶-۱۲-۱۳)

نوبت ۱۱: [batch11-counties.zip](https://drive.google.com/file/d/16zBBhKMWqrpt3FXiR_i0lgWEVMzhTBsF/view) و ۹ تکی در import-ready؛ 12069 واژه بدنه، PHP ۹/۹، شنگل شش‌تایی و امضا درون دسته و مقابل 126 متن قبلی صفر. MD5 هر ده فایل مطابق نسخه محلی.

تجمیعی 65984 بایت، MD5 `ae7e03d4517a91457d7ffc7319024c1b`.

| شهرستان | فایل | واژه بدنه | جمعیت ۱۳۹۵ و اجزا | Drive ID |
|---|---|---:|---|---|
| [دشتیاری](https://fa.wikipedia.org/wiki/شهرستان_دشتیاری) | `dashtiari.zip` | 1357 | 79911 (45163 + 34748) | `1kCRFnAQxnharxYQX59ltNNv0igeC4q6C` |
| [زرآباد](https://fa.wikipedia.org/wiki/شهرستان_زرآباد) | `zarabad.zip` | 1351 | 20344 (11361 + 8983) | `10JdTOEeA4sT-VQBjYjEiGfPwmuVbFicx` |
| [لاشار](https://fa.wikipedia.org/wiki/شهرستان_لاشار) | `lashar.zip` | 1344 | 35307 (19101 + 16206) | `1TJ1tJXkjwSrddjFLZ1gDiiz9rw-YPda0` |
| [گلشن](https://fa.wikipedia.org/wiki/شهرستان_گلشن) | `golshan.zip` | 1343 | 29056 (22094 + 6962) | `1Eb-2T1NV3waXjE1S5PmpTaqvD9Vl10t8` |
| [اوز](https://fa.wikipedia.org/wiki/شهرستان_اوز) | `evaz.zip` | 1331 | 40731 (29207 + 11524) | `1rdANVGuEg6M4PF8a7p-Atlwwv9jtWImy` |
| [بیضا](https://en.wikipedia.org/wiki/Beyza_District) | `beyza.zip` | 1339 | 39883 (28471 + 11412) | `1Szyt4qScAElkxeYLqR0V9uFGaJAqCP2B` |
| [زرقان](https://en.wikipedia.org/wiki/Zarqan_District) | `zarghan.zip` | 1336 | 56104 (7554 + 6212 + 1092 + 8985 + 32261) | `1dv0bmrhoxvIy0vgzGIICkeuH68XpKM3p` |
| [فلارد](https://fa.wikipedia.org/wiki/شهرستان_فلارد) | `falard.zip` | 1332 | 33023 (23942 + 9081) | `1U-XusDSftBuvVs5dycqDz0bqPg04xnpG` |
| [مروست](https://en.wikipedia.org/wiki/Marvast_District) | `marvast.zip` | 1336 | 15150 (12626 + 2524) | `1_ep0nZ_8-9XMm18LZL6BmJvAC7fHJs5p` |

**یادداشت پژوهش دو نوبت:** جمعیت هر ۱۸ ردیف کاتالوگ خالی بود. پیوندهای جدول صرفاً مرجع داخلی محاسبه‌اند و در `sa_sources` درج نشده‌اند. آمار بازسازی محدوده از جداول بخش‌ها یا آمار بخش سابق است، نه سرشماری مستقل شهرستان جدید یا برآورد امروز. برای زرقان ملاک بخش سابق شیراز (۵۶۱۰۴) است نه جمع بازتخصیص‌یافتهٔ مرکزی و رحمت‌آباد (۵۵۳۹۹)؛ برای مروست مجموع شهر و دو دهستان قدیمی نیز ۱۵۱۵۰ است. قید محدوده در FAQ و گزارش بسته‌ها آمده و کاتالوگ عوض نشده است. در `final_geo.py` مبنای فاصله مستقیم، ارتفاع تقریبی ETOPO2 و مساحت مرزی OSM ثبت شده؛ مساحت بام و صفی‌آباد از گزارش محلی است. آزمون دامنهٔ منابع به معنی آزمون زندهٔ دسترسی همهٔ نشانی‌ها نیست.

**بازتولید:** آرشیوهای قبلی تحویل‌شده را در `google_drive/` بگذارید. برای N برابر 10 و سپس 11 از ریشه `python tools/wp-agent/build_final.py N`، `python tools/wp-agent/run_shingle8.py N` و `php tools/wp-agent/verify_batch8.php N` را اجرا کنید. نوبت ۱۱ به آرشیو قطعی نوبت ۱۰ نیاز دارد. اعتبارسنجی محلی با php-wasm-cli و ZipArchive انجام شد. هر بسته ۲۸ کلید متا، ۵ سوال، ۳ منبع و پیوند استان دارد.

**پایان تحویل: ۱۳۵/۱۳۵. هیچ درون‌ریزی یا انتشار زنده‌ای برای دو نوبت نهایی انجام نشد.**

## ۷) مبدأ داده

فکت‌ها و برگهٔ دادهٔ هر شهرستان را **مالک** می‌دهد («مطالب ضروری»). نویسنده بدون دادهٔ مالک نمی‌نویسد؛ هر ادعا (وعده، پروژه، مشکل) باید منبعِ تاریخ‌دار داشته باشد. نمونهٔ کامل و معتبر: `jolfa-sample.zip` در همان پوشهٔ تحویل.

---

### پیوندها
- قاعدهٔ کلی ساخت فایل: `docs/live-site/county-import-rule-sa-county-article-1-0.md` (Google Doc «قاعدهٔ کلی ساخت فایل درون‌ریزی»)
- راهنمای نگارش (قانون ۱٬۵۰۰): `docs/live-site/county-writing-spec-v4-1500.md`
- افزونه: `sarzaminaryan-county-importer.zip` (v2.0.1) در پوشهٔ تحویل درایو

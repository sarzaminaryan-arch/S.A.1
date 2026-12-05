# سند اصلی روند کار — تکمیل ۴۸۳ مقالهٔ شهرستان با «تمپلیت منتخب»

> **این سند، سند اصلیِ روند کار است.** هر نشست تازه، پیش از هر کار دیگر این فایل را می‌خواند و دقیقاً از همان‌جایی ادامه می‌دهد که «وضعیت لحظه‌ای» می‌گوید. هدف نهایی: **همهٔ ۴۸۳ مقالهٔ شهرستان** با تمپلیت منتخب بازنویسی، از فیلتر رباتیک PASS، و روی سایت زنده منتشر شوند. کار تا رسیدن به `۲۶۸ = ۰` ادامه دارد.
>
> **تاریخ تدوین:** ۲۰۲۶-۱۲-۰۵ · **شاخهٔ تدوین:** `arena/581a2f44-s-a-1` · **نسخهٔ سند:** ۱٫۰
>
> **پیوند با اسناد دیگر (همه لازم، هیچ‌کدام جایگزین دیگری نیست):**
> — `docs/live-site/county-selected-template.md` = «چه می‌نویسیم» (تنها تمپلیت مجاز)
> — `docs/live-site/county-rewrite-waves.md` = «به چه ترتیبی» (صف رسمی موج‌ها)
> — `docs/live-site/county-remaining-268.md` = «چه چیزی مانده» (فهرست ۲۶۸ ردیفی نام‌دار)
> — `docs/live-site/publish-policy-2026-12-03.md` = «چطور منتشر می‌شود» (مسیر A پیش‌فرض)
> — `docs/live-site/w21-research.md` و `docs/live-site/wNN-research.md` = پروندهٔ پژوهش هر موج

---

## ۰. وضعیت لحظه‌ای (این بلوک در پایان هر نشست به‌روز می‌شود — اولین چیزی که نشست بعدی می‌خواند)

| شاخص | مقدار | منبع راستی‌آزمایی |
|---|---|---|
| شهرستان‌های بازنویسی‌شده و زنده | **۲۱۵ از ۴۸۳** | `tools/wp-agent/data/county-waves.json` → `delivered: 215` |
| شهرستان‌های مانده | **۲۶۸** | همان فایل → `remaining: 268` · فهرست نام‌دار: `county-remaining-268.md` |
| موج‌های تحویل‌شده | `w01`–`w20` | `docs/live-site/county-rewrite-waves.md` |
| موج در دست اجرا | **`w21`** (ردیف ۱–۲۰: آبیک تا پارسیان) | `docs/live-site/w21-research.md` |
| موج بعدی پس از `w21` | `w22` (ردیف ۲۱–۴۰) | `county-waves.json` |
| سیاست انتشار | مسیر A — انتشار مستقیم با `wp-agent.yml` پس از سبز شدن `Build gates` روی `main` | `publish-policy-2026-12-03.md` |

**قدم بعدی مشخص برای نشست تازه:** موج `w21` کامل شد؛ ۲۰/۲۰ فایل داده، بیلد و PASS گرفته‌اند (کامیت `61cf26b`) و job تجمیعی `tools/wp-agent/jobs/20261205-w21-publish.json` آماده است. آن را از `main` اجرا کن؛ پس از تأیید زنده، `delivered` را از ۲۱۵ به ۲۳۵ ببر و `w22` (ردیف ۲۱–۴۰) را شروع کن.

---

## ۱. قانون طلایی: هیچ نشستی از صفر شروع نمی‌کند

ترتیب خواندن در شروع هر نشست — بدون استثنا:

1. **همین سند** (§۰ وضعیت لحظه‌ای، §۲ چرخهٔ هر شهرستان، §۴ تله‌های شناخته‌شده).
2. `docs/live-site/county-selected-template.md` (تنها تمپلیت؛ اگر جایی v2/v3/شش‌بخشی دیدی، کهنه است).
3. `docs/live-site/county-rewrite-waves.md` (صف) + `docs/live-site/county-remaining-268.md` (مانده‌ها).
4. `docs/live-site/w<NN>-research.md` برای موج جاری (پروندهٔ پژوهش + دروازهٔ تحویل).
5. `.memory/wiki/hot.md` و `.memory/wiki/log.md` (آخرین ثبت‌ها) و `tools/wp-agent/data/county-waves.json`.
6. صحت شمارش را با `python3 tools/wp-agent/county_waves.py` بسنج؛ خروجی باید بدون `diff` بازتولید شود.

**ممنوع:** تغییر ترتیب موج‌ها، ساختن اسلاگ تازه، کار روی `main`، نوشتن زنده بیش از ۲۰ شهرستان در یک job، و اعلام «انجام شد» پیش از PASS فیلتر + انتشار زنده + ثبت در صف.

---

## ۲. چرخهٔ استاندارد یک شهرستان (۱۰ گام؛ همه اجباری)

هر شهرستان دقیقاً همین مسیر را می‌رود. هیچ گامی جای‌گزین ندارد.

| گام | کار | فرمان / ابزار | شرط عبور |
|---:|---|---|---|
| ۱ | **پژوهش** | `docs/live-site/wNN-research.md` + جست‌وجوی وب: رسانهٔ استانی (ایرنا/ایسنا/مهر/برنا/تسنیم)، فرمانداری/شهرداری/میراث، سالنامهٔ آماری | ۲–۳ منبع مستقل با نشانی دقیقِ صفحه؛ بریف `briefs/<slug>.md` |
| ۲ | **فایل داده** | `tools/wp-agent/replace_src/data/<slug>.json` | `id`, `slug`, `name`, `tagline`, هفت بخش اجباری + اختیاری‌ها، `sources`, `meta` |
| ۳ | **بیلد** | `python3 tools/wp-agent/replace_src/county_page.py <slug>` | `OK ... (n words)` و نوشتن سه فایل در `outbox/20261117-replace-<slug>/` |
| ۴ | **فیلتر رباتیک** | `python3 tools/wp-agent/selected_template_filter.py --html tools/wp-agent/outbox/20261117-replace-<slug>/<slug>-<id>.html --meta … --corpus <export>` | `PASS` با صفر FAIL (حداکثر دو دور اصلاح) |
| ۵ | **گارد قالب** | `python3 tools/wp-agent/replace_src/check_template.py tools/wp-agent/outbox/20261117-replace-<slug>` | صفر problem (Build gates همین را روی PR اجرا می‌کند) |
| ۶ | **کامیت در شاخهٔ کاری** | `git add` → `git commit -m "feat(counties/wNN): ..."` | ترجیحاً یک کامیت برای هر موج یا هر ۵ شهرستان |
| ۷ | **PR به `main`** | `gh pr create` → منتظر `Build gates` | CI سبز؛ PR ادغام می‌شود (فقط مالک یا ادغام مجاز) |
| ۸ | **job انتشار (مسیر A)** | `tools/wp-agent/jobs/<date>-wNN-publish.json` با `update` روی `expected_slug` همان شهرستان + `cache-purge` + `probe` | پس از سبز شدن Build gates روی `main`: `gh workflow run wp-agent.yml -f job=tools/wp-agent/jobs/<date>-wNN-publish.json -f live_write_ack=path-a-direct-publish` |
| ۹ | **راستی‌آزمایی زنده** | فایل `tools/wp-agent/results/<date>-wNN-publish.json` | هر ۲۰ نشانی `200`, `index, follow`, `h1=1`, `FAQPage`, `og:image=200`، صفر منبع ویکی‌پدیا |
| ۱۰ | **ثبت در صف و حافظه** | `delivered`/`remaining` در `county-waves.json`، `county-rewrite-waves.md`، `.memory/wiki/{hot,log,roadmap}.md`، و همین سند §۰ | ✅ هر ده گام؛ بعد موج بعدی |

### دستورهای کوتاه (کپی-اجرا)

```bash
# بیلد یک شهرستان
python3 tools/wp-agent/replace_src/county_page.py <slug>

# فیلتر روی فایل ساخته‌شده
python3 tools/wp-agent/selected_template_filter.py \
  --html tools/wp-agent/outbox/20261117-replace-<slug>/<slug>-<id>.html \
  --meta  tools/wp-agent/outbox/20261117-replace-<slug>/<slug>-<id>.meta.json

# گارد قالب (همان چیزی که Build gates اجرا می‌کند)
python3 tools/wp-agent/replace_src/check_template.py tools/wp-agent/outbox/20261117-replace-<slug>

# اجرای job انتشار پس از ادغام در main
gh workflow run wp-agent.yml \
  -f job=tools/wp-agent/jobs/<date>-wNN-publish.json \
  -f live_write_ack=path-a-direct-publish

# پس از پایان: بازتولید صف و بررسی شمارش
python3 tools/wp-agent/county_waves.py
```

**نکتهٔ اجرای job:** فقط مسیر کامل فایل job پذیرفته می‌شود (`tools/wp-agent/jobs/…json`)، نه نام کوتاه. هر job **یک بار** اجرا می‌شود: اگر `results/<name>.json` وجود داشته باشد، اجرای تازه بی‌صدا رد می‌شود — برای تلاش دوم، job را با نام تازه بساز.

---

## ۳. قالب مقاله — چکیدهٔ اجرایی (مرجع کامل: `county-selected-template.md`)

**هفت بخش اجباری با تیتر مو‌به‌مو، داخل نشانگرهای `<!-- sa:sec:id --> … <!-- /sa:sec:id -->`، به همین ترتیب:**

| # | id | تیتر (فقط `{نام}` جای‌گذاری می‌شود) | کف واژه |
|---:|---|---|---:|
| ۱ | `intro` | «{نام}؛ {توصیف کوتاه}» | ۱۵۰ |
| ۲ | `map` | «شهرستان {نام} کجاست؟ موقعیت، جغرافیا و همسایه‌ها» | ۲۰۰ |
| ۳ | `history` | «تاریخچه، پیشینه و میراث تاریخی {نام}» | ۲۴۰ |
| ۴ | `people` | «مردم، زبان، فرهنگ و هنرهای بومی» | ۲۰۰ |
| ۵ | `economy` | «اقتصاد، مشاغل و محصولات شاخص {نام}» | ۲۰۰ |
| ۶ | `stay` | «راهنمای سفر به {نام}؛ مسیرها، اقامت و نکات ایمنی» | ۲۶۰ |
| ۷ | `modern` | «{نام} امروز؛ زیرساخت، تحولات و چهرهٔ معاصر» | آزاد (اجباری) |

- اختیاری فقط با دادهٔ تأییدشده: `food` («غذاها و سوغات {نام}»)، `notables` («آنچه در {نام} می‌بینید و تجربه می‌کنید»).
- **بازنشسته/حذف‌شده:** `climate`, `sights`, `tips`, `card`, `request` — هرگز نوشته نمی‌شوند.
- **پیوند درونی اجباری:** یک پیوند `<a href="/province/<استان>/">استان …</a>` در `intro` یا `map`؛ و برای هر جاذبهٔ منتشرشدهٔ همان شهرستان یک پیوند `/attraction/<slug>/` در `notables` یا `stay`.
- **منابع:** ۲–۳ خط `عنوانِ همان صفحه | سازمان | https://… | تاریخ` در `sa_sources`؛ عنوان ≠ نام سایت؛ ≥۲ دامنه؛ ویکی ≤۱؛ بدون گوگل‌مپ.
- **ممنوع:** عدد ریز/پانویس، لینک بیرونی در بدنه، جدول، «باید»، عبارت جای‌نگهدار، نام ماه/سال میلادی، ارقام لاتین در متن، «شهر » در ابتدای `sa_seo_title`.
- **اسلاگ = همان `slug` زنده در `county-waves.json`**؛ پسوند `-county` ممنوع؛ تصویر شاخص دست نمی‌خورد.
- **صدا:** اول‌شخص مؤدبانه؛ واقعیت با منبع، برداشت با زبانِ تحلیل؛ هر واقعیت یک بار.

---

## ۴. تله‌های شناسایی‌شده (از اجرای واقعی موج‌ها — تکرارشان خطای حرفه‌ای است)

1. **واژهٔ «باید»** در متن، تیتر منبع یا `sa_faq` کل صفحه را رد می‌کند. جملهٔ خبری بنویس: «بلیت را از پیش بخرید» ✅ / «باید از پیش بخرید» ❌. پیش از بیلد: `grep -n "باید" data/<slug>.json`.
2. **دامنه‌های ممنوع منبع:** `seeiran.ir`, `kojaro.com`, `beytoote.com`, `bartarinha.ir`, `visitiran`-style aggregators check `theme_sources.py`; wikipedia in **body** citations is rejected (only in `sa_sources`, max one line).
3. **`sa_faq` اجباری و ≥۳ پرسش**؛ پاسخ‌ها بدون «مشخص نیست / تأیید نمی‌شود».
4. **اسلاگ همسایه‌ها را حدس نزن** — از `wp-content/themes/sarzaminaryan-child/data/counties.php` بگیر (`'slug' => '…'` کنار نام استان)؛ اگر کوچک‌ترین شک داری، از `data/counties.php` ببین:
   `grep "'province' => 'gilan'" -B0 -A0 …` یا فهرست §۵ همین سند.
5. **`neighbors_text` = «slug - جهت»**؛ گارد موضوعی نام‌های همسایه در متن `map` بیشتر از ۲ نام = رد — نام‌ها را به چیپ‌های شناسنامه بسپار.
6. **شماره پانویس، الگوی ماشینی جعلی می‌سازد** — پایگهٔ پروژه این را در `prose_guard` حل کرده؛ اگر خودت `<sup>` دستی ساختی، حذفش کن.
7. **جمعیت:** ۱۳۹۵ با سال؛ در `county-waves.json` برای ۴۰ شهرستان تازه‌تأسیس `null` است — در متن از «شهرستان تازه‌تأسیس» استفاده کن، نه عدد حدسی.
8. **`wave_published` در `site-link-graph.json` هیچ‌وقت معتبر نیست** (از دامپ ۲۶۰۲-۱۲-۰۲ ساخته شده). مرجع تحویل فقط `delivered` در `county-waves.json` + فایل‌های `results/*-publish.json`.
9. **`ramsar`, `fahraj`, `abarkuh`** در `replace_src/data/` پیش‌نویس قدیمی دارند؛ بیلدِ فعلیِ آن‌ها با گاردهای تازه ممکن است FAIL شود — این‌ها را تا بازنویسی کامل، «تحویل‌شده» نشمار.
10. **یک job = یک اجرا.** برای تلاش دوم، نام job تازه بساز و نتیجهٔ کهنه را پاک نکن (شاهد است).
11. **فاصله/زمان تقریبی** با ذکر مبدأ؛ ادعای ترافیک زنده، قیمت یا ساعتِ بدون منبع ممنوع.
12. **استان در `sa_province_id`**: شناسهٔ زنده (جدول §۵)، نه حدس از شمارهٔ استان.

---

## ۵. جدول موج `w21` — وضعیت ریز (نسخهٔ سند: ۲۰۲۶-۱۲-۰۵)

| # | شهرستان | اسلاگ زنده | استان | `sa_province_id` | جمعیت ۱۳۹۵ | WP ID | فایل داده | وضعیت |
|---:|---|---|---|---:|---:|---:|---|---|
| ۱ | آبیک | `abyek` | قزوین | ۲۶۵ | ۹۴٬۵۳۶ | ۳۵۶ | بله | ✅ PASS |
| ۲ | فومن | `fuman` | گیلان | ۴۱۴ | ۹۲٬۳۱۰ | ۴۶۲ | بله | ✅ PASS |
| ۳ | سرپل ذهاب | `sarpol-e-zahab` | کرمانشاه | ۴۰۸ | ۸۵٬۳۴۲ | ۴۲۱ | بله | ✅ PASS |
| ۴ | جویبار | `joybar` | مازندران | ۴۸۰ | ۷۷٬۵۷۶ | ۵۳۸ | بله | ✅ PASS |
| ۵ | سلسله | `selseleh` | لرستان | ۴۷۸ | ۷۵٬۵۵۹ | ۵۲۰ | بله | ✅ PASS |
| ۶ | رامسر | `ramsar` | مازندران | ۴۸۰ | ۷۴٬۱۷۹ | ۵۳۹ | بله | ✅ PASS |
| ۷ | پلدختر | `pol-e-dokhtar` | لرستان | ۴۷۸ | ۷۳٬۷۴۴ | ۵۲۲ | بله | ✅ PASS |
| ۸ | دلگان | `dalgan` | سیستان و بلوچستان | ۲۶۱ | ۶۷٬۸۵۷ | ۳۱۶ | بله | ✅ PASS |
| ۹ | فهرج | `fahraj` | کرمان | ۴۷۶ | ۶۷٬۰۹۶ | ۵۰۱ | بله | ✅ PASS |
| ۱۰ | مهر | `mehr` | فارس | ۲۶۳ | ۶۴٬۸۲۷ | ۳۴۱ | بله | ✅ PASS |
| ۱۱ | فریدونکنار | `freydunkenar` | مازندران | ۴۸۰ | ۶۰٬۰۳۱ | ۵۴۰ | بله | ✅ PASS |
| ۱۲ | جاسک | `jask` | هرمزگان | ۶۲۶ | ۵۸٬۸۸۴ | ۶۴۲ | بله | ✅ PASS |
| ۱۳ | خمیر | `khamir` | هرمزگان | ۶۲۶ | ۵۶٬۱۴۸ | ۶۴۷ | بله | ✅ PASS |
| ۱۴ | میاندورود | `miandorud` | مازندران | ۴۸۰ | ۵۵٬۰۵۳ | ۵۴۱ | بله | ✅ PASS |
| ۱۵ | خرامه | `kharameh` | فارس | ۲۶۳ | ۵۴٬۸۶۴ | ۳۴۲ | بله | ✅ PASS |
| ۱۶ | گراش | `gerash` | فارس | ۲۶۳ | ۵۳٬۹۰۷ | ۳۴۳ | بله | ✅ PASS |
| ۱۷ | عباس‌آباد | `abbasabad` | مازندران | ۴۸۰ | ۵۲٬۸۳۲ | ۵۴۲ | بله | ✅ PASS |
| ۱۸ | مهریز | `mehriz` | یزد | ۶۳۳ | ۵۱٬۷۳۳ | ۱۹۳۹ | بله | ✅ PASS |
| ۱۹ | ابرکوه | `abarkuh` | یزد | ۶۳۳ | ۵۱٬۵۵۲ | ۱۹۴۰ | بله | ✅ PASS |
| ۲۰ | پارسیان | `parsian` | هرمزگان | ۶۲۶ | ۵۰٬۵۹۶ | ۶۴۶ | بله | ✅ PASS |

> **نکته:** WP ID هر شهرستان را پیش از ساختن job از `docs/live-site/site-link-graph.json` (گرهٔ `/city/<slug>/` → `wp_id`) یا خروجی زنده دوباره تطبیق بده — جدول بالا از دامپ ۲۰۲۶-۱۲-۰۲ است.

**اسلاگ همسایه‌های هر استان (برای `neighbors_text`):** از `data/counties.php` و همان استان، مثلاً گلستان: `azadshahr, aqqala, torkaman, ramian, aliabad, maraveh-tappeh, minudasht, kordkuy, kalaleh, galikash, gorgan, bandar-e-gaz, gomishan, gonbad-e-kavus`. برای هر شهرستان، دو تا شش همسایه با جهت (شمال/جنوب/شرق/غرب/شمال‌شرق/…) بنویس.

---

## ۶. پیوست: فایل‌های کلیدی و مقصد گزارش‌ها

| نیاز | فایل |
|---|---|
| صف رسمی ۴۸۳ شهرستان | `tools/wp-agent/data/county-waves.json` (بازتولید: `county_waves.py`) |
| فهرست مانده‌ها (۲۶۸) | `docs/live-site/county-remaining-268.md` |
| تمپلیت منتخب | `docs/live-site/county-selected-template.md` |
| پروندهٔ پژوهش موج جاری | `docs/live-site/w<NN>-research.md` |
| فایل داده | `tools/wp-agent/replace_src/data/<slug>.json` |
| خروجی بیلد | `tools/wp-agent/outbox/20261117-replace-<slug>/` |
| job انتشار | `tools/wp-agent/jobs/<date>-w<NN>-publish.json` |
| نتیجهٔ انتشار | `tools/wp-agent/results/<date>-w<NN>-publish.json` |
| حافظهٔ پایان نشست | `.memory/wiki/hot.md` · `.memory/wiki/log.md` · `.memory/wiki/roadmap.md` |
| همین سند | `docs/live-site/county-workflow-master.md` |

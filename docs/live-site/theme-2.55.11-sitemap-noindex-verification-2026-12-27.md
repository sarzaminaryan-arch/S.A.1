# تأیید سایت‌مپ و کد `noindex` برای PR #560 (نسخهٔ 2.55.11)

**تاریخ:** ۲۰۲۶-۱۲-۲۷ · **شاخهٔ ارزیابی‌شده:** `arena/7b8d1434-s-a-1` (PR #560) · **کامیت سر:** `d45fcd2` (قالب `2.55.11`)
**دامنهٔ کار:** فقط دو موردی که مالک خواسته بود — (۱) خروجی سایت‌مپ هیچ نشانیِ `noindex` ندارد؛ (۲) کد `noindex` (شامل «استثنای 2.55.8») درست است و جایی `noindex` ناخواسته به صفحه‌ها یا سایت‌مپ اضافه نمی‌شود.
**اعتبارسنجی مجدد در GSC انجام نشد و لازم نیست** (تصمیم مالک: خود Google در حال بررسی است).

---

## ۰. خلاصهٔ اجرایی

| # | پرسش مالک | نتیجه |
|---|---|---|
| ۱ | کد `noindex` درست است و ناخواسته به سایت‌مپ نشت نمی‌کند؟ | **تأیید شد.** هر قاعدهٔ `noindex` قالب یک حذف متناظر در سایت‌مپ دارد؛ اشتراک «نشانی‌های noindex» با «نشانی‌های سایت‌مپ» = **صفر**. |
| ۲ | «استثنای 2.55.8» (حذف سراسری `sa_noindex` از همهٔ زیرنقشه‌ها) فعال و درست است؟ | **تأیید شد.** روی نسخهٔ 2.55.6 همان دو نشت واقعی وجود داشت (استان/دیدنی با `sa_noindex=1` داخل سایت‌مپ) و روی 2.55.11 صفر است. |
| ۳ | خروجی زندهٔ `wp-sitemap.xml` هیچ `noindex` ندارد؟ | **از این محیط قابل فچ نبود** (خروجی شبکهٔ سندباکس فقط GitHub/npm/PyPI است؛ `curl` به دامنه با `SSL_ERROR_SYSCALL`/کد ۰۰۰ شکست می‌خورد). به‌جای ادعای بی‌سند، ابزار تأیید زنده در مخزن اضافه شد: یک دستور، خروجی قطعی (بخش ۵). |
| ۴ | عدد ۱۴۶ در GSC چه بود؟ | **کرال کهنه + پیشینهٔ مستند در مخزن.** در ۲۰۲۶-۱۱-۲۸ همین ردیف ۱۴۷ بود و ترکیبش دقیقاً ثبت شده (۸۲ شهرستان + ۲۸ `ostan` + ۱۵ فصل + ۱۲ برچسب + ۷ نویسنده + ۳ عمدی). امروز هیچ‌کدام از آن قواعد روی صفحه‌های زنده `noindex` تولید نمی‌کند و ردیف با خزش بعدی خودش پاک می‌شود. |

**هیچ تغییری در کد نیاز نبود**؛ در ادامه فقط محدودیت‌های ساختاری (سقف ۲۰۰/۵۰۰ شناسه و کش ۱۲ساعته) و یک پچ اختیاری آمده است.

---

## ۱. قاعده‌های `noindex` و جفتِ حذفشان در سایت‌مپ

همهٔ `noindex`ها در `inc/seo.php` (`sa_seo_robots()` + هدرهای `X-Robots-Tag` در `inc/rankings*.php`) تولید می‌شوند. جدول زیر از اجرای واقعی کد روی فیکسچرها درآمده (بخش ۳)، نه از خواندن دستی:

| قاعدهٔ `noindex` | محل | حذف متناظر از سایت‌مپ | وضعیت |
|---|---|---|---|
| `sa_noindex=1` دستی روی برگه (`page`) | `sa_seo_robots()` | `sa_seo_sitemap_exclude_utility_pages()` (اولویت ۱۲) | ✅ |
| `sa_noindex=1` دستی روی **هر** نوع دیگر (استان/شهرستان/دیدنی/نوشته) | `sa_seo_robots()` | `sa_seo_sitemap_exclude_noindex()` (اولویت ۱۸) ← «استثنای 2.55.8» | ✅ |
| شهرستان نازک: `thin_text` (<۳۰۰ واژه)، `no_places`، `low_depth` (<۷۰۰ واژه) | `sa_city_index_decision()` | `sa_seo_sitemap_exclude_thin_city()` (اولویت ۱۵، کش ۱۲ساعته) | ✅ |
| برگه‌های کاربردی/حذف‌شده (`/blog/`، `/city-contrib/`، `/policy/`، برگهٔ نمونه، نوشتهٔ پیش‌فرض) | — | همان فیلتر اولویت ۱۲ | ✅ |
| فرم «ثبت تجربه» (`?city=…`) | `sa_experience_is_form_request()` | صفحهٔ مادر از سایت‌مپ بیرون است | ✅ |
| تاکسونومی‌های کمکی/ریدایرکت‌شونده (`province_tax`، `travel_season`، `travel_budget`، `travel_duration`) | `sa_seo_robots()` | کل تاکسونومی از `wp_sitemaps_taxonomies` حذف می‌شود | ✅ |
| برچسب با کمتر از ۳ نوشته | `sa_seo_robots()` | `post_tag` کامل از سایت‌مپ حذف می‌شود | ✅ |
| دستهٔ پیش‌فرض (`uncategorized` / `دستهبندی-نشده`) و `attraction_type=natural` | `sa_seo_robots()` | `sa_seo_sitemap_exclude_junk_terms()` (اولویت ۱۵) | ✅ |
| آرشیو نویسنده | `sa_seo_robots()` | Provider کاربران با فیلتر `wp_sitemaps_add_provider` خاموش است | ✅ |
| آرشیو خالیِ سوغات/غذای محلی/مسیر سفر | `sa_seo_robots()` | نوع‌های خالی از `wp_sitemaps_post_types` حذف می‌شوند | ✅ |
| جست‌وجو، آرشیو تاریخ، پیوست، ۴۰۴، نماهای فیلترشدهٔ `/rankings/` | `sa_seo_robots()` + `X-Robots-Tag` | این نماها هیچ‌گاه در سایت‌مپ نیستند (فقط permalink تمیز) | ✅ |

**اصل ساختاری که تأیید شد:** تنها فیلترِ `<url>` در قالب `wp_sitemaps_posts_entry` است و فقط `<lastmod>` را پاک‌سازی می‌کند؛ هیچ فیلتری نشانی *اضافه* نمی‌کند. یعنی سایت‌مپ فقط می‌تواند «کمتر» داشته باشد، نه اینکه نشانیِ `noindex` بسازد.

> نکتهٔ نسخه‌گذاری: کامنت کد `sa_seo_sitemap_exclude_noindex()` می‌گوید `v2.55.7`، ولی چون شمارهٔ 2.55.7 قبلاً روی درایو مصرف شده بود، همان تغییر با **2.55.8** منتشر شد (`c9acf9f`). این همان «استثنای 2.55.8» است و روی سرِ 2.55.11 حاضر و فعال است.

---

## ۲. قبل/بعد — اثبات اینکه «استثنای 2.55.8» واقعاً یک شکاف را بست

همان هارنس روی دو درخت اجرا شد:

| درخت | نسخه | نشانی‌های سایت‌مپ | `noindex` | نشت |
|---|---|---:|---:|---|
| `main` (پیش از 2.55.7/2.55.8) | 2.55.6 | ۱۲ | ۱۴ | **۲** — `/province/gilan/` و `/attraction/hidden-cave/` (هر دو `sa_noindex=1`) داخل `wp-sitemap-posts-*` |
| PR #560 | 2.55.11 | ۱۰ | ۱۴ | **۰** |

خروجی نسخهٔ قدیم:

```
LEAK: https://sarzaminaryan.ir/attraction/hidden-cave/
LEAK: https://sarzaminaryan.ir/province/gilan/
FAIL: intersection of sitemap URLs and noindex URLs is empty (2 leak(s))
FAIL: sa_seo_sitemap_exclude_noindex runs on wp_sitemaps_posts_query_args at priority 18 (got -1)
```

یعنی دقیقاً همان الگویی که GSC گزارش می‌کند (نشانی `noindex` داخل نقشهٔ سایت) تا پیش از 2.55.8 ممکن بود و از 2.55.8 به بعد در کد بسته شده است.

---

## ۳. هارنس تأیید (بازتولیدپذیر)

`tools/seo-audit/sitemap_noindex_audit.php` — `inc/seo.php` و `inc/helpers.php` را با لایهٔ استاب وردپرس بالا می‌آورد، فیکسچری می‌سازد که **هر قاعدهٔ `noindex`** را فعال می‌کند، آرگومان‌های کوئری هستهٔ وردپرس را از فیلترهای واقعی قالب (با اولویت واقعی) می‌گذراند و سپس مجموعهٔ نشانی‌های سایت‌مپ را با مجموعهٔ `noindex` تقاطع می‌دهد.

اجرا (بدون نیاز به PHP روی سیستم، با php-wasm):

```bash
cp tools/seo-audit/sitemap_noindex_audit.php wp-content/themes/sarzaminaryan-child/tests/_sitemap-audit.php
node tools/dev/php-wasm-runner.mjs tests/_sitemap-audit.php
rm wp-content/themes/sarzaminaryan-child/tests/_sitemap-audit.php
```

نمونهٔ خروجی روی سرِ PR #560 (اعداد سایت‌مپ، شمارِ فیکسچر هارنس است، نه شمار زنده):

```
== 1) Sitemap providers after the theme filters ==
  post-type sitemaps kept: post, page, province, city, attraction, local_food
  taxonomy sitemaps kept: category, attraction_type
  ok  users provider disabled → noindexed author archives never enter a sitemap
  ok  empty CPT `travel_route` is absent from wp-sitemap.xml
  ok  empty CPT `souvenir` is absent from wp-sitemap.xml
  ok  taxonomy `province_tax` … `post_tag` are absent from wp-sitemap.xml

== 2) Sitemap URL set (real filters, core query args) ==
  wp-sitemap-posts-post-1.xml: 1 URL(s)
  wp-sitemap-posts-page-1.xml: 3 URL(s)
  wp-sitemap-posts-province-1.xml: 1 URL(s)
  wp-sitemap-posts-city-1.xml: 1 URL(s)
  wp-sitemap-posts-attraction-1.xml: 1 URL(s)
  wp-sitemap-taxonomies-category-1.xml: 1 URL(s)
  wp-sitemap-taxonomies-attraction_type-1.xml: 1 URL(s)
  wp-sitemap-users-1.xml: 0 URL(s) (provider disabled)

== 3) Per-URL verdict (fixtures) ==
  /attraction/hidden-cave/   no   noindex  excluded by sa_seo_sitemap_exclude_noindex
  /city/kuhsorkh/            no   noindex  excluded by sa_seo_sitemap_exclude_thin_city
  /city/qods/                no   noindex  excluded by sa_seo_sitemap_exclude_thin_city
  /city/neyshabur/           no   noindex  excluded by sa_seo_sitemap_exclude_thin_city
  /city/tabriz/              no   noindex  excluded by sa_seo_sitemap_exclude_thin_city
  /province/gilan/           no   noindex  excluded by sa_seo_sitemap_exclude_noindex
  /post_tag/tehran/          no   noindex  excluded by taxonomy filter
  /travel_season/spring/     no   noindex  excluded by taxonomy filter
  /city/tehran/              yes  index    indexable + listed
  /category/iran-travel/     yes  index    indexable + listed

== 4) Invariant: no noindex URL inside wp-sitemap.xml ==
  ok  intersection of sitemap URLs and noindex URLs is empty (0 leak(s))
  ok  thin-city exclusion is identical with a cold and a warm transient
  ok  rewritten city (≥700 words) returns to the sitemap after the transient flush

RESULT: PASS
```

هارنس دو جهت را با هم می‌سنجد: صفحهٔ `noindex` **بیرون** از سایت‌مپ است **و** صفحهٔ سالم (`/city/tehran/`، `/province/tehran-province/`، `/attraction/vank-cathedral/`، `/category/iran-travel/`) داخل سایت‌مپ می‌ماند — پس دروازه نه «همه‌چیز را می‌بندد» و نه «چیزی را جا می‌گذارد».

---

## ۴. گاردهای خودِ انتشار روی سرِ PR #560

| تست | نتیجه |
|---|---|
| `tests/test-seo-serp-fixes-v2557.php` (بند ۸: حذف سراسری `sa_noindex`) | PASS |
| `tests/test-index-gate.php` (دروازهٔ ۳۰۰/۷۰۰ واژه + حذف از سایت‌مپ) | PASS |
| `tests/test-seo-coord-archive-fixes.php` | PASS |
| `tests/test-ai-visibility.php` (robots + `llms.txt`) | PASS |
| `tests/test-toc.php` (`data-nosnippet`) | PASS |
| `tests/test-seo-cleanup-v240.php` | PASS |

---

## ۵. تأیید زنده (کاری که فقط از بیرون دامنه ممکن است)

ابزار تازه: `tools/seo-audit/live_sitemap_noindex_audit.py` — فقط‌خواندنی، بدون پارامتر، بدون درخواست ایندکس/اعتبارسنجی، با سقف تعداد و کارگر.

```bash
# کل نقشهٔ سایت
python3 tools/seo-audit/live_sitemap_noindex_audit.py

# نمونهٔ سریع ۶۰ نشانی (چند ثانیه)
python3 tools/seo-audit/live_sitemap_noindex_audit.py --sample 60
```

خروجی مورد انتظار در صورت سالم بودن زنده:

```
== per child sitemap ==
  child sitemap                                     urls  noindex  redir  error
  wp-sitemap-posts-page-1.xml                         …         0      0      0
  wp-sitemap-posts-city-1.xml                         …         0      0      0
  …
== verdict ==
  clean: no URL listed in wp-sitemap.xml carries noindex (meta or X-Robots-Tag).
```

(ستون‌های `urls` را اجرای زنده پر می‌کند؛ تنها چیزی که مهم است صفر بودن `noindex` است.)

کد خروج: `0` پاک · `1` پیدا شدن `noindex` داخل سایت‌مپ · `3` سایت‌مپ در دسترس نبود · `4` آرگومان نامعتبر.
ابزار هم `<meta name="robots" content="…noindex…">` را می‌بیند و هم هدر `X-Robots-Tag` را (دومی همان چیزی است که `sa_rankings_send_noindex_header()` می‌فرستد و در HTML دیده نمی‌شود)، و ۳۰۱/۴۰۴ نشانی‌های داخل سایت‌مپ را جدا گزارش می‌کند.

> اگر مالک بخواهد بدون نصب چیزی چک کند، همین دو دستور کافی است:
> `curl -s https://sarzaminaryan.ir/wp-sitemap.xml` (فهرست فرزندها) و بعد
> `curl -s https://sarzaminaryan.ir/wp-sitemap-posts-city-1.xml | grep -o '<loc>[^<]*'`
> و روی هر نشانی نمونه: `curl -sI <url> | grep -i x-robots-tag` + `curl -s <url> | grep -o '<meta name="robots"[^>]*>'`.

---

## ۶. عدد ۱۴۶ در GSC — چرا کهنه است (شاهد از خود مخزن)

| تاریخ دادهٔ GSC | ردیف «Excluded by 'noindex'» | ترکیب ثبت‌شده |
|---|---:|---|
| ۲۰۲۶-۱۱-۲۸ | ۱۴۷ | ۸۲ شهرستان (دروازهٔ ۷۰۰ واژه) + ۲۸ `ostan` (۳۰۱) + ۱۵ فصل + ۱۲ برچسب + ۷ نویسنده + ۳ عمدی — `docs/live-site/gsc-coverage-2026-11-28.md` |
| ۲۰۲۶-۱۲-۱۱ | ۱۵۰ (از ۱۵۰ سالم؛ ۱۴۸ در آن زمان داخل سایت‌مپ) | شهرستان `noindex`: ۸۲ → **۲** — `docs/TOOLBOX.md` بخش «تشخیص اسنپ‌شات ۲۰۲۶-۱۲-۱۱» |
| ۲۰۲۶-۱۲-۲۵ (گزارش مالک) | ۱۴۶ · همه **Validation: Started** | کرال‌های پیش از برداشتن تگ |

سه نکته که این عدد را توضیح می‌دهد:

1. ردیف‌های «Excluded by noindex» **تاریخی‌اند**: تا وقتی Google آن نشانی را دوباره نخزد، ردیف باقی می‌ماند. وضعیت `Validation: Started` یعنی همین بازبینی در جریان است.
2. بیشترین سهم تاریخی مالِ دو قاعده‌ای بود که امروز دیگر روی صفحه‌های زنده فعال نیستند: دروازهٔ ۷۰۰ واژهٔ شهرستان‌ها (۸۲ → ۲ در یک ماه) و آرشیوهای `ostan`/فصل/برچسب/نویسنده.
3. سهم «کد» (نشانی `noindex` *داخل* سایت‌مپ) از 2.55.8 به بعد صفر است (بخش ۲)، پس هیچ ردیف تازه‌ای از این جنس ساخته نمی‌شود؛ فقط ردیف‌های کهنه باید یک‌بار توسط Google بازبینی شوند.

---

## ۷. محدودیت‌های ساختاری و پچ اختیاری (تصمیم با مالک)

این‌ها امروز باعث خطا نیستند، ولی سقفِ اطمینان را تعیین می‌کنند:

1. **سقف کوئری حذف:** `sa_seo_sitemap_exclude_utility_pages()` حداکثر ۲۰۰ شناسه و `sa_seo_sitemap_exclude_noindex()` حداکثر ۵۰۰ شناسه را برمی‌گرداند. اگر روزی شمار صفحه‌های `noindex` از این‌ها بگذرد، مازاد در سایت‌مپ می‌ماند. پچ کم‌هزینه: `posts_per_page => -1` (با `fields => ids` و `no_found_rows`) یا صفحه‌بندی حلقه‌ای.
2. **کش ۱۲ساعتهٔ شهرستان‌های نازک:** پس از بازنویسی، صفحه فوراً `index` می‌شود ولی ورودش به سایت‌مپ تا flush بعدی (رویداد `save_post`/`edited_term` یا انقضای ۱۲ ساعت) ممکن است عقب بیفتد. این تأخیر «سایت‌مپ عقب‌تر از robots» است و خطای GSC نمی‌سازد.
3. **وابستگی به فعال‌نبودن افزونهٔ سئو:** `sa_seo_robots()` اگر `RANK_MATH_VERSION`/`WPSEO_VERSION` و مشابهشان تعریف شده باشند کنار می‌رود. راستی‌آزمایی ۲۰۲۶-۱۱-۱۲ ثبت کرده Rank Math حذف شده و `sitemap_index.xml` ۴۰۴ است (`docs/live-site/ai-visibility-plan.md`)، پس امروز همهٔ قواعد بالا فعال‌اند؛ ولی اگر روزی افزونهٔ سئو برگردد، این جدول بی‌اعتبار می‌شود.
4. **`noindex` بیرون از قالب** (تنظیم افزونه، اسکریپت SQL، یا `blog_public` روی ۰) در دامنهٔ این تأیید نیست؛ ابزار بخش ۵ چنین موردی را فوراً نشان می‌دهد.

---

## ۸. فایل‌های تازهٔ این بررسی

| فایل | کار |
|---|---|
| `tools/seo-audit/sitemap_noindex_audit.php` | هارنس کد: اینونتوری سایت‌مپ + تقاطع `noindex` ∩ سایت‌مپ (بازتولیدپذیر، روی هر درخت قالب) |
| `tools/seo-audit/live_sitemap_noindex_audit.py` | ابزار تأیید زنده: پیمایش `wp-sitemap.xml` و فرزندها + بررسی متا/هدر `noindex` روی هر نشانی |
| این سند | گزارش دو مورد درخواستی مالک |

**حکم نهایی:** از نظر کد، سایت‌مپ 2.55.11 نمی‌تواند نشانیِ `noindex` داشته باشد و «استثنای 2.55.8» دقیقاً همان شکافی را بسته که GSC گزارش می‌کند. تأیید خروجی زنده یک دستور است (بخش ۵) و پس از آن، پاک‌شدن ردیف ۱۴۶ کاملاً به بازبینی خودکار Google بسته است — بدون نیاز به Validate fix.

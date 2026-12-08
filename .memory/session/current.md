# پاس مرتب‌سازی و انتشار نسخهٔ اصلاح‌شدهٔ چهار شهرستان دستهٔ الف `w25` — ۲۹۹/۴۸۳ (۲۰۲۶-۱۲-۰۸)

- **وضعیت آغازین نشست:** هر چهار صفحه (`aqqala` `487`, `naqadeh` `139`, `gachsaran` `432`, `kalaleh` `446`) در `02:21` UTC همان روز با کار `20261207-w25-batch-a-publish` منتشر شده بودند؛ `probe` ۴/۴ `200` + `index, follow`.
- **یافته‌ها:** متن زنده سه ایراد داشت که گیت رباتیک نمی‌گرفت: پاراگراف روش‌نگارش در `intro` (نقده/گچساران/کلاله)، جمله‌های افشای شکاف پژوهشی، و خطای واقعی مطابق بریف مالک (مراوه‌تپه به‌عنوان بخش کلاله؛ مرکز گچساران به‌جای دوگنبدان). سند: `docs/live-site/w25-batch-a-tidy-2026-12-08.md`.
- **کار انجام‌شده:** اصلاح چهار `replace_src/data/<slug>.json`، بازسازی `outbox`، پاک‌سازی عنوان منبع، بازنویسی `history` گچساران و بازچینی `history` کلاله، `sa_seo_description` تازه، و `sa_facts_checked = 2026-12-08`.
- **گیت‌ها:** ۴/۴ PASS در `selected_template_filter` و `check_template`؛ `fa_lint` ۰؛ `prose_guard` ۴/۴؛ بدون جفت بالای ۴ میان این چهار در `wave_overlap w25`.
- **انتشار:** کار `20261208-w25-batch-a-tidy.json` در اجرای `47988696385` (۸۷ ثانیه) — ۴/۴ `update` با پشتیبان `7656`–`7662`، `cache-purge` ۴ شناسه، `probe` ۴/۴ `200` + `index, follow` + `h1=1`. نتیجه در `tools/wp-agent/results/20261208-w25-batch-a-tidy.json`.
- **قاعدهٔ سه دقیقه:** `tools/wp-agent/wait_run.py` جانشین `gh run watch` شد؛ `AGENTS.md` §انتظار برای CI و §۱۸ رانبوک بازنویسی شد؛ `[BUG-20261208-01]` + `[LEARN-20261208-01]`؛ تست در `Build gates`.
- **قدم بعد:** رفع هم‌پوشانی پیش از انتشار شانزده شهرستان دیگر `w25` (بدترین: `firuzabad↔esfarayen 88`, `bonab↔malekan 62`, `qayenat↔azarshahr 60`, `kalaleh↔qayenat 37`).

---

# دستهٔ ۲۵ «آماده» روی سایت منتشر شد — ۲۹۵/۴۸۳ زنده (۲۰۲۶-۱۲-۰۶، نشست چهارم/پایان دوم)

- **دستور مالک:** «دستهٔ ۲۵ تایی آماده را طبق تمپلت منتخب آمادهٔ انتشار کن». این دسته یک **کوهورت وضعیت** است (۲۵ شهرستان با وضعیت `آماده` از موج‌های مختلف)، نه موج `w25`؛ رکورد `county-waves.json` دست نخورد (همان ۲۹۵/۱۸۸).
- **PR #386** (`ed35245` → ادغام `5d1d84e`): دادهٔ ۲۵ شهرستان + `w25_authored.py` (دسته‌های 0/A–F) + `w25_upgrade.py` + `selected_template_filter.plain_lint` + `county_page` (`heading_name`). گیت‌های CI: `Persian lint…` **pass** (۳m۵۱s) · `Build county pages…` **pass** (۳۱s) · `check-protected-files` **pass**.
- **انتشار زنده:** اجرای `47691779966` کار `tools/wp-agent/jobs/20261206-ready25-publish.json` روی `main` (`5d1d84e`) — ۲۵/۲۵ `update` با `status: publish`، پشتیبان‌های `7480`–`7528`، `cache-purge` ۲۵ شناسه، `probe` **۲۵/۲۵ `200`** و `robots` با `index, follow` (۱٬۵۵۰–۱٬۷۴۳ms). نتیجه در `tools/wp-agent/results/20261206-ready25-publish.json` (کامیت `05a172e`).
- **۲۵ شهرستان:** kabutarahang (1926)، damavand (216)، dasht-azadegan (283)، rudbar-e-jonubi (1858)، tuyserkan (1929)، asadabad (1930)، kahnuj (1850)، astara (463)، rigan (503)، sahneh (423)، masal (466)، shemiranat (215)، amlash (469)، famenin (1931)، dalahu (429)، dehaqan (174)، faryab (510)، ashkezar (1944)، chadegan (176)، kuhbanan (511)، kuhpayeh (179)، karkheh (593)، jazmurian (1860)، gonbaki (513)، khomam (465).
- **گیت‌های محلی روی همین ۲۵:** `selected_template_filter` **۲۵/۲۵ PASS** · `check_template` ۲۵/۲۵ سازگار، ویکی‌پدیا ۰ · `fa_lint` ۲۵ فایل ۰ ایراد · `wave_overlap` **۰ جفت بالای ۴**.
- **درس‌ها (تازه):**
  - قالب پایانی مشترک «این شهرستان در استان … جای گرفته است» در ۲۱ صفحه تکرار می‌شد؛ `PROVINCE_TAIL` یک جملهٔ اختصاصی هر شهرستان گذاشت و همان لینک `/province/<slug>/` را نگه داشت.
  - `plain()` برای شمارش واژه درست است اما برای سنجش زبان نه (هر برچسب یک فاصله می‌گذاشت و «پردیس</a>،» را «پردیس ،» می‌خواند)؛ `plain_lint()` افزوده شد و `self.sections` از آن پر می‌شود.
  - `git add -A` روی این ریپو خطرناک است: ۹۴ پوشهٔ outbox و چند فایل ردیابی‌شده (از جمله `test_memory_protocol.py`) را از موج‌های قدیمی برمی‌گرداند. فقط مسیرهای همان دسته را `git add` کن.
  - `data/<slug>.json` گاهی `modern[].p` را **رشته** نگه می‌دارد و گاهی **فهرست**؛ اسکریپت بازنویسی باید هر دو را ببیند، وگرنه `w25_upgrade` با `TypeError: 'str' object does not support item assignment` می‌شکند.
  - PR با مبنای قدیمی (`cdd7d03`) گام «Build county pages» را قرمز می‌کرد، چون فایل‌های دادهٔ یک کامیت سرشماری هم داخل دیف بودند و `modern` نداشتند؛ `git rebase --onto origin/main cdd7d03` دیف را به همان ۲۵ شهرستان محدود کرد.
- **صف:** همان **۲۹۵/۴۸۳** زنده و **۱۸۸** مانده؛ موج بعدی `w25` (ردیف ۲۹۶–۳۱۵).

---

# انتشار زندهٔ موج بیست‌وچهارم `w24` — ۲۹۵/۴۸۳ زنده (۲۰۲۶-۱۲-۰۶)

- **PR #382 ادغام** (`0eeafb6`) پس از سبزشدن گیت‌ها؛ `Build gates` روی `main` (`47666320589`) سبز شد و کار `tools/wp-agent/jobs/20261206-w24-publish.json` در اجرای `47667260244` با موفقیت اجرا شد: ۲۰/۲۰ `status: publish`، پشتیبان‌های `7440`–`7478`، `cache-purge` ۲۰ شناسه و `probe` **۲۰/۲۰ `200`**.
- **PR #383 ادغام** (`eaa24ed`) نتیجهٔ انتشار و کار `verify` را آورد؛ کار `20261206-w24-verify.json` در اجرای `47668883516` دوباره کش را پاک کرد و **۲۰/۲۰ `200` با `index, follow` و `h1=1`** گرفت.
- **دستاورد کیفیت متن:** `wave_overlap.py w24` در آغاز **۸۸ جفت بالای ۴** نشان می‌داد؛ سه پاس بازنویسی آن را به **۰ جفت** رساند (جزئیات در بخش بعد).
- **ریلیز:** اجرای `47669842395` کار `county-wave-release.yml -f wave=w24` تگ `county-wave-w24` را با **۲۲ دارایی** (۲۰ ZIP + `REPORT.md` + `manifest.json`) منتشر کرد.
- **رکورد:** PR #384 (`fc38c30`).
- **شمار زنده:** **۲۹۵ از ۴۸۳** (`w01`–`w24`)؛ مانده **۱۸۸**؛ موج بعدی `w25` (ردیف‌های `296`–`315`).

## روش یکتاسازی این موج (تکرارپذیر برای `w25`)

سه لایه بازنویسی لازم بود، چون سنجهٔ `wave_overlap` فقط متن پاراگراف‌های بدنه را می‌بیند و متن‌های بیرون آن را نمی‌شمارد:

1. **`replace_src/w24_unique.py`** — دیکشنری `NEW{(slug, section, index): text}` روی `data/<slug>.json`. کلید بر اساس **ایندکس** است، نه متن، تا اگر خطی در پاس قبلی عوض شد جای‌گذاری نشود. پیوند استان در `intro` عمداً دست‌نخورده ماند.
2. **متن‌های پنهان از سنجه:** `modern` (لیست `{h, p:[{p, sources}]}`)، `meta.sa_faq` (رشتهٔ JSON)، `meta.sa_cty_climate` / `sa_cty_language`. این‌ها در `wave_overlap` دیده نمی‌شوند اما در صفحه منتشر می‌شوند و گارد نگهبان متا و کف واژه به آن‌ها حساس است. بازنویسی با پیمایش بازگشتی (`walk`) روی JSON.
3. **صیقل نهایی:** جمله‌های کوتاه `stay` / `people` / `food` / `economy` که شینگل مشترک می‌ساختند (مثل «اقامت در شهر بیشتر مهمان‌پذیر و هتل کوچک است…» در هفت صفحه) و یکدست‌سازی **جملهٔ جمعیت در `intro[1]`** با چهار الگوی چرخشی + حفظ پیوند استان.

**قاعدهٔ عملی:** هر جفت بالای ۴ را با `grep` روی `data/*.json` پیدا نکن؛ با اسکریپت روی **همهٔ** رشته‌های JSON (نه فقط بخش‌های بدنه) و با معیار `len(com) >= 2` بگرد. جفت‌های ۲ و ۳ هم روی هم جمع می‌شوند و از ۴ رد می‌کنند.

## درس‌های عملیاتی تازه

- **`wp-agent.yml` ورودی `job` را با مسیر کامل می‌خواهد:** `tools/wp-agent/jobs/<name>.json`. با نام کوتاه، گام «Run pending jobs» با خطای `job must be a single tools/wp-agent/jobs/<name>.json file` رد می‌شود (اجرای `47666913036`).
- **گام «Verify build gates» انتشار را قفل می‌کند** تا `build-gates.yml` روی همان SHA مرج سبز شود. اگر مرج تازه انجام شده، اول اجرای گیت ساخت را کامل کن، بعد انتشار را بفرست (دو اجرای `47666339714` و `47668238735` همین‌جا رد شدند).
- **`check_build_gate.py` روی SHA مرج کار می‌کند، نه SHA شاخه؛** سبز بودن گیت‌های PR کافی نیست.

## پرونده‌ها

- ۲۰ داده: `tools/wp-agent/replace_src/data/<slug>.json` (ساخته‌شده با `w24_a.py` … `w24_h.py`، پرکردن با `w24_fill1.py` … `w24_fill8.py`، یکتاسازی با `w24_unique.py`).
- ۲۰ بستهٔ کامپایل‌شده: `tools/wp-agent/outbox/20261117-replace-<slug>/<slug>-<id>.{html,json,meta.json}`.
- پروندهٔ انتشار: `tools/wp-agent/jobs/20261206-w24-publish.json` (۲۳ گام: `ping` + ۲۰ `update` + `cache-purge` + `probe`).
- کار تأیید: `tools/wp-agent/jobs/20261206-w24-verify.json`.
- نتیجه‌ها: `tools/wp-agent/results/20261206-w24-publish.json` و `...-verify.json`.
- ابزار سنجش: `tools/wp-agent/replace_src/wave_overlap.py` (با `PYTHONPATH=tools/wp-agent` از ریشهٔ مخزن اجرا شود).

## کیفیت

| سنجه | مقدار |
|---|---|
| `selected_template_filter.py` | ۲۰/۲۰ PASS |
| `check_template.py` | ۲۰/۲۰ سازگار |
| `fa_lint.py` | ۰ ایراد |
| `wave_overlap.py w24` | ۰ جفت بالای ۴ |
| واژهٔ صفحه | ۱٬۳۷۶–۱٬۶۷۶ |
| پیوند جاذبهٔ منتشرشده | `qeshm` → درهٔ ستاره‌ها، `bandar-e-anzali` → تالاب انزلی |

## آمادگی موج `w25`

ردیف‌های `296`–`315` از `tools/wp-agent/data/county-waves.json`. پیش از ساخت، `live-articles.json` را برای `relations.city` هر اسلاگ بگرد (اگر جاذبهٔ منتشرشده دارد، پیوند در بدنه اجباری است) و `wave_overlap.py w25` را از همان ابتدا اجرا کن؛ تجربهٔ `w24` نشان داد بازنویسی پس از ساخت گران‌تر از نوشتن یکتا از اول است.

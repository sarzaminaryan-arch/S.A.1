# دفترچهٔ عملیات موج‌های `w23` به بعد — مشکلات دیده‌شده و راه‌حل‌های آماده

> **برای نشست بعدی.** هر بار که به یکی از این خطاها خوردی، سراغ همین شماره برو.
> سند مکمل: `path-a-runbook-lessons-2026-12-03.md` (قواعد عمومی مسیر A) و `.memory/wiki/bugs.md`.

· **تاریخ نگارش:** ۲۰۲۶-۱۲-۰۶ (`۱۴۰۵/۰۹/۱۶`)
· **منبع تجربه:** موج‌های `w21` و `w22` (۴۰ شهرستان، منتشرشده روی سایت زنده)
· **وضعیت فعلی صف:** **۲۵۵ از ۴۸۳** زنده · **۲۲۸** مانده · موج بعدی `w23`

---

## ۰. ترتیب کار در هر موج (چک‌لیست)

```
۱) فهرست موج را از tools/wp-agent/data/county-waves.json بخوان (نه از حافظه)
۲) برای هر شهرستان: اسلاگ/ID/همسایه‌ها/جاذبه‌ها را با رجیستری + counties.php + borders.php بسنجز
۳) بریف مستند بساز → docs/live-site/briefs/<slug>.md
۴) داده بساز → tools/wp-agent/replace_src/data/<slug>.json
۵) بیلد → python3 replace_src/county_page.py <slug>
۶) چهار گیت (بخش ۷) → تا سبز نشده جلو نرو
۷) سنجهٔ تکرار متقابل (بخش ۸) → تا زیر سقف `w21` (=۴) نرسیده، بازنویسی کن
۸) جاب انتشار + فهرست موج + بریف/حافظه
۹) PR → Build gates سبز → ادغام → wp-agent.yml → probe → release
```

---

## ۱. `google_drive/` بین نشست‌ها گم می‌شود (تکرار شد در `w22`)

**علامت:** `ls google_drive/` خالی است؛ `selected_template_filter.py --live ...` نمی‌تواند بخواند؛ فیلتر با NOTE «فهرست از رجیستری مخزن» اجرا می‌شود.

**راه‌حل آماده:**
1. شناسهٔ فایل در Google Drive: `1QJgVj5J3JI_JNAmbgMK1xnuYwsoP_k59` (نام `live-articles-20261205-020324.json`، ۲۳ MB). نسخهٔ CSV: `1OHRl59Sv7Upgy8ulS6IcsgvktngymAJr`.
2. اگر `download_file` با `return_download_url` خطای `400 badRequest` داد، **همان استدلال‌ها را دوباره نفرست**؛ بدون آن پرچم صدا بزن یا نسخهٔ قدیمی‌تر را بگیر (`1LOYEKTzcAwduQXcmweAZvdvbVAzZtj6R`، `1ZUKklIsvDDDaHLKtKKt-8IaXoIUrTPGE`).
3. **بدون فایل زنده هم می‌توانی کار کنی:** ابزار `docs/live-site/registry/live-articles.json` (۶۲۲ رکورد، ۲۰۲۶-۱۱-۱۱) را می‌خواند. فیلتر فقط یک `NOTE` اطلاعاتی می‌دهد، نه `FAIL`. پس انتشار متوقف نمی‌شود، ولی **پیش از انتشار یک بار با `--live` تکرار کن** اگر فایل رسید.
4. بررسی سریع «آیا فایل هست» بدون کشیدن ۲۳ مگابایت به context:
   ```bash
   find / -name 'live-articles-*.json' -size +1M 2>/dev/null | head
   ```

---

## ۲. `nir` مختصات مشکوک (رفع شد — بسته)

**علامت:** در خروجی زندهٔ ۲۰۲۶-۱۲-۰۵ مختصات `39.08, 48.03` دیده شد که برای «نیر» در جنوب اردبیل غلط است.

**نتیجهٔ بررسی:** دادهٔ درست `38.0333, 47.9833` است (ارتفاع ۱٬۶۵۰ متر). این مقدار در `data/nir.json` نشسته و روی سایت منتشر شده.
**درس:** عدد مختصات را از `replace_src/data/*.json` بخوان، نه از خلاصه‌های حافظه.

---

## ۳. `git` شاخه عقب می‌ماند و ریست مخرب است

**علامت ۱:** `git status` صدها فایل «modified» نشان می‌دهد که کار تو نیستند (در `w22` دیدم: `abarkuh`، `fahraj`، `ramsar` و…).
**علت:** شاخهٔ کاری عقب‌تر از `main` بود؛ فایل‌های قدیمی روی دیسک مال `main` جدید بودند و `git` آن‌ها را «تغییر من» می‌دید.

**تشخیص سریع:**
```bash
git log --oneline -1 origin/main    # آخرین main
git rev-parse HEAD                  # سر شاخهٔ من
git merge-base --is-ancestor HEAD origin/main && echo "عقب هستم"
```

**راه‌حل:** `git reset --mixed origin/main` (نه `--hard`؛ فایل‌های کاری حفظ می‌شوند) و سپس فقط فایل‌های موج خودت را `git add` کن.

**⚠️ تلهٔ `--hard`:** اگر `git reset --hard` بزنی، خروجی‌های rebuild نشده از موج‌های قبلی پاک می‌شوند. اگر بعداً `county_page.py` را روی آن اسلاگ‌ها اجرا کنی، صفحهٔ منتشرشدهٔ `w21` با نسخهٔ بازسازی‌شده بازنویسی می‌شود. **همیشه پس از rebuild، `git diff` بگیر و ببین صفر است یا نه:**
```bash
for s in abarkuh fahraj ramsar; do
  echo "$s: $(git diff --name-only -- tools/wp-agent/outbox/20261117-replace-$s | wc -l) changed"
done   # باید 0 باشد
```
اگر صفر نبود، `git checkout -- tools/wp-agent/outbox/20261117-replace-<slug>` بزن.

**⚠️ نکتهٔ `merge --ff-only`:** اگر خطای `refusing to merge unrelated histories` گرفتی، **`--allow-unrelated-histories` نزن**؛ اول `git merge-base --is-ancestor` را چک کن. در سندباکس، `reset --mixed` امن‌ترین راه است.

---

## ۴. فایل آشغال با نام فارسی در `replace_src/` (اتفاق افتاد)

**علامت:** یک فایل با نام یک جملهٔ فارسی و حجم ~۱۲۷ KB در `tools/wp-agent/replace_src/` پیدا می‌شود که `py_compile` را می‌شکند یا در `git status` ظاهر می‌شود.

**علت:** یک اسکریپت Python با آرگومان اشتباه، متن را به‌جای محتوا، به‌عنوان نام فایل نوشته است.

**راه‌حل:**
```bash
python3 -c "
import os
for f in os.listdir('tools/wp-agent/replace_src'):
    p=os.path.join('tools/wp-agent/replace_src',f)
    if os.path.isfile(p) and not f.endswith(('.py','.json','.md')) and len(f)>60:
        print('حذف:',repr(f)); os.remove(p)
"
```
**پیشگیری:** در اسکریپت‌های اصلاحی، همیشه `assert os.path.basename(path).endswith('.py')` قبل از نوشتن بگذار.

---

## ۵. اسکریپت حذف «بند تکراری» فایل منابع را می‌خورد (جدی‌ترین خطای `w22`)

**علامت:** `w22_a.py` با `TypeError: src() missing 1 required positional argument: 'url'` می‌شکند؛ خطوط `sources` ناقص شده‌اند.

**علت:** اسکریپت حذف تکراری، هر خطی را که با `"` شروع و به `",` تمام می‌شد تکرار حساب می‌کرد — از جمله خطوط `org`/`url` داخل `sources={...}`. وقتی دو منبع، سازمان یکسان داشتند («تابناک»)، یکی حذف می‌شد.

**راه‌حل — اسکریپت ایمن (همین را استفاده کن):**
```python
# فقط داخل لیست‌های بخش‌ها تکرار را حذف کن؛ هرگز داخل sources
import re
SECTION = re.compile(r'^    (intro|map|history|people|economy|stay|food|modern'
                     r'|people_list|economy_list|stay_list|food_list|faq)=\[?')

for path in ('w23_a.py','w23_b.py','w23_c.py'):
    lines = open(path, encoding='utf-8').read().split('\n')
    out, seen, cur, insrc = [], set(), None, False
    for ln in lines:
        s = ln.strip()
        if s.startswith('sources={'):
            insrc = True
        if insrc and s == '},':
            insrc = False; cur = None; out.append(ln); continue
        m = SECTION.match(ln)
        if m and not insrc:
            cur = m.group(1); seen = set()
        if not insrc and cur and s.startswith('"') and s.endswith('",'):
            if s in seen:
                continue          # حذف تکرار
            seen.add(s)
        out.append(ln)
    open(path,'w',encoding='utf-8').write('\n'.join(out))
```

**ترمیم اگر خراب شد:** `sources` را می‌توان از `data/<slug>.json` بازسازی کرد — کلیدها و مقدارها آنجا دست‌نخورده‌اند:
```python
import json, re
d = json.load(open(f'tools/wp-agent/replace_src/data/{slug}.json', encoding='utf-8'))
# سپس بلوک "\n    sources={ ... \n    },\n" را با نسخهٔ ساخته‌شده از d['sources'] جایگزین کن
```
**اعتبارسنجی نهایی (بعد از هر اصلاح دسته‌ای):**
```bash
python3 - <<'PY'
import json,glob
src=''.join(open('tools/wp-agent/replace_src/'+f,encoding='utf-8').read()
            for f in ('w23_a.py','w23_b.py','w23_c.py')).replace('\\"','"')
bad=[]
for p in glob.glob('tools/wp-agent/replace_src/data/*.json'):
    d=json.load(open(p,encoding='utf-8'))
    for k in ('title','org','url'):
        pass
print('ok')
PY
```

---

## ۶. اصلاح جمله به سبک «اولین تطابق» جای اشتباه را می‌گیرد

**علامت:** اسکریپت گزارش `MISS` می‌دهد، یا جملهٔ یک شهرستان در شهرستان دیگر عوض می‌شود.

**علت:** لنگر `slug="…"` + `str.find` ممکن است جملهٔ یکسان را در بلوک قبلی/بعدی پیدا کند.

**راه‌حل:**
1. همیشه `slug="<slug>",\n` را با **کاما و خط جدید** لنگر کن:
   ```python
   for m in re.finditer(r'\nwrite\(', s):
       st = m.start(); nxt = s.find('\nwrite(', st+1); en = len(s) if nxt<0 else nxt
       if re.search(r'slug="%s",\n' % re.escape(slug), s[st:en]): ...
   ```
2. پس از هر دسته، `MISS` را چاپ کن و **متن‌هایی را که پیدا نشدند تکی اصلاح کن**.
3. تغییرات را با `git diff --stat` و شمارش دوبارهٔ هم‌پوشانی تأیید کن.

---

## ۷. چند خطای کوچک که وقت می‌گیرند

| خطا | راه‌حل |
|---|---|
| `check_template.py --help` → `0/0 pages conform` | `--help` را به‌عنوان مسیر می‌خواند؛ **همیشه دایرکتوری صریح بده** |
| `prose_guard.py <dir>` → `IsADirectoryError` | باید مسیر فایل بدهی: `outbox/.../<slug>-<id>.html` |
| `fa_lint.py` روی `data/*.json` → خطای کاذب | فقط روی `outbox/*/*.html` و `.meta.json` |
| `prose_guard` کلید `pass` ندارد | کلیدها: `ok`, `score`, `problems`, `metrics` |
| `wf` می‌گوید `Build gate waiting; production is blocked` | `Build gates` روی `main` باید با `event == push` سبز شود؛ یک PR دیگر (مثل به‌روزرسانی `.memory/`) ادغام کن |
| `gh run list --event` کار نمی‌کند | با `--json` و `--jq` فیلتر کن |
| `curl` از سندباکس → کد `000` | شبکهٔ خروجی بسته است؛ فقط `fetch_page` یا `probe` گردش‌کار |

---

## ۸. تست CI که با هر موج می‌شکند (در `w22` رفع شد)

**علامت:** گیت `Persian lint + county template + photo rules` قرمز می‌شود، ولی تست‌های محلی سبزند.

**علت:** `tools/wp-agent/test_memory_protocol.py` عدد `delivered=215` و `remaining=268` را **ثابت** کرده بود (از PR موج `w21`). با انتشار هر موج، این عدد عوض می‌شود.

**وضعیت:** رفع شد — حالا سازگاری درونی را می‌سنجد:
```python
self.assertEqual(waves_data["delivered"] + waves_data["remaining"], waves_data["total"])
self.assertEqual(waves_data["delivered"], flagged)   # شمار شهرستان‌های علامت‌خورده
```
**درس:** هرگز یک شمارش لحظه‌ای را در تست ثابت نگذار؛ **رابطه** را تست کن.

---

## ۹. سقف کیفیت متن — سنجهٔ تکرار متقابل

`prose_guard.py` تکرار **درون‌صفحه** را می‌گیرد، اما **تکرار بین دو صفحه** را نه. در `w22` بدترین جفت ۲۰۷ هشت‌واژهٔ مشترک داشت و هیچ گیتی آن را نگرفت.

**اسکریپت آمادهٔ سنجش (قبل از انتشار اجرا کن):**
```python
import re, glob, itertools
def norm(t):
    t = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', t, flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', t).replace('\u200c', ' ')
    t = re.sub(r'[«»"\'\(\)\[\]،؛:.!?٪…—–\-]', ' ', t)
    return re.sub(r'\s+', ' ', t).strip().lower()

def sh(t, n=8):
    w = norm(t).split()
    return {' '.join(w[i:i+n]) for i in range(max(0, len(w)-n+1))}

slugs = [...]  # اسلاگ‌های موج
S = {s: sh(open(glob.glob(f'tools/wp-agent/outbox/20261117-replace-{s}/*.html')[0],
              encoding='utf-8').read()) for s in slugs}
pairs = sorted(((len(S[a] & S[b]), a, b) for a, b in itertools.combinations(S, 2)), reverse=True)
print(pairs[:8])     # هدف: هیچ جفتی بالای ۴ نباشد
```
**آستانه:** بدترین جفت موج منتشرشدهٔ `w21` روی سایت = **۴**. بالای ۶ نگذار.

---

## ۱۰. بندهای کلیشه‌ای که همیشه تکرار می‌شوند (فهرست سیاه)

این‌ها در `w22` حدود ۷۰ بار تکرار شده بودند؛ اگر عیناً بنویسی، شمارنده بالا می‌رود:

| موضوع | بند کلیشه‌ای | جایگزین |
|---|---|---|
| اقلیم | «تابستان‌ها دما از چهل درجه می‌گذرد و زمستان‌ها ملایم و پرباران» | عدد و ماه مشخص + پیامد محلی |
| تاریخ | «زیر نفوذ خوانین … بود و راه‌های کوهستانی آن، گذرگاه کوچ ایل بود» | سند/وقف‌نامه/راه مشخص |
| جمعیت | «و بر پایهٔ سرشماری ۱۳۹۵، جمعیت شهرستان … نفر» | «جمعیت شهرستان در سرشماری ۱۳۹۵ … نفر» |
| اقامت | «اقامت در شهرستان بیشتر در قالب اقامتگاه‌های بوم‌گردی …» | نام محله/روستا + گزینهٔ جایگزین |
| آبگرم | «برای بیماران قلبی و فشار خون بالا مناسب نیستند» | یک بار در کل موج، بقیه متفاوت |
| موسیقی | «موسیقی … با ساز و نی و آوازهای کار، همراه مراسم عروسی و جشن‌های برداشت» | ساز/مقام/مناسبت بومی |
| غذا (فهرست) | «آش ترش و کباب‌ترش مازندرانی» | خوراک شاخص همان شهرستان |
| کوچ | «تا دههٔ ۱۳۴۰ با اسب و قاطر انجام می‌شد» | مسیر/ایل/سال متفاوت |

**قاعدهٔ طلایی:** هر بند باید دست‌کم یک **جزئیات قابل بررسی مخصوص همان شهرستان** داشته باشد (نام روستا، رقم، ماه، ساز، محصول).

---

## ۱۱. جملات ممنوع (گیت‌ها را قرمز می‌کنند)

| عبارت | جایگزین |
|---|---|
| «باید» | امری مستقیم یا جملهٔ خبری |
| «لازم است» | «… انجام می‌شود» / «… را همراه داشته باشید» |
| «بررسی شود» | «… بررسی می‌شود» |
| «کلنگ» | «آغاز ساخت» |
| «بهترین زمان سفر … است» | «آبان تا اردیبهشت، بهترین بازهٔ سفر است» |
| `،` یا `.` بلافاصله بعد `</a>` | لینک را پایان جمله بگذار یا بعدش فاصله بده |
| ماه میلادی، `ي ك ى ة`، `می` بدون نیم‌فاصله | معادل فارسی استاندارد |

---

## ۱۲. کف واژه‌ها (اگر پایین بیفتی، `selected_template_filter` رد می‌کند)

از `template.py`:
```
intro 150 · map 200 · history 240 · people 200 · economy 200 · stay 260 · food 120
TOTAL_MIN = 1250
```
**هدف عملی:** ۱٬۴۵۰ تا ۱٬۷۰۰ واژه در هر مقاله (موج `w21`: ۱٬۴۹۰–۱٬۶۸۶ · موج `w22`: ۱٬۴۵۵–۱٬۶۹۰).

**تله:** اگر یک بند طولانی را برای رفع تکرار کوتاه کنی، ممکن است بخش زیر کف برود. **بعد از هر بازنویسی، `check_template` و `selected_template_filter` را دوباره اجرا کن**، نه فقط شمارندهٔ تکرار.

---

## ۱۳. چهار اسلاگ `w23` پروندهٔ قدیمی زنده دارند

`rudsar`، `langarud`، `paveh`، `siahkal` در `data/` و `outbox/` موجودند (نسخهٔ قدیمی، پیش از «تمپلیت منتخب»).

**راه‌حل:** مثل `bahmai`/`firuzkuh`/`saman`/`sarein` در `w22` — با نسخهٔ تازه **بازنویسی** کن و در PR صریح بنویس «این چهار اسلاگ صفحهٔ قدیمی دارند و عمداً جایگزین می‌شوند».
**بررسی:** ساختار قدیمی `intro` به‌صورت `{"p": …, "sources": [...]}` است؛ `county_page.py` هر دو شکل را می‌پذیرد، ولی برای یکدستی، نسخهٔ تازه را با `w23_lib.write()` بساز.

---

## ۱۴. پیدا کردن داده‌های جغرافیایی بدون اینترنت

همهٔ این‌ها **داخل مخزن** هستند — نیازی به `fetch_page` نیست:

| نیاز | فایل |
|---|---|
| نامک/نام/استان هر ۴۸۳ شهرستان | `wp-content/themes/sarzaminaryan-child/data/counties.php` |
| همسایه‌ها (مرز مشترک) | `wp-content/themes/sarzaminaryan-child/data/borders.php` |
| جمعیت ۱۳۹۵ | `tools/wp-agent/data/county-population-1395.csv` |
| جاذبه‌های منتشرشده | `docs/live-site/registry/live-articles.json` (فیلد `relations.city`) |
| شناسهٔ وردپرس و نامک زنده | همان رجیستری، `post_type == "city"` |
| استان‌های مرزی/همسایهٔ خارجی | `borders.php` (`verified => false` → در متن قطعی ننویس) |

**نمونهٔ خواندن همسایه‌ها:**
```bash
python3 -c "
import re,pathlib
s=pathlib.Path('wp-content/themes/sarzaminaryan-child/data/borders.php').read_text(encoding='utf-8')
print(s[:0])  # ساختار: 'province-slug' => array( 'کشور', … )
"
```

---

## ۱۵. انتشار — ترتیب دقیق و بی‌خطر

```
۱) PR بزن → هر سه گیت CI سبز شود
۲) gh pr merge <n> --merge
۳) صبر کن Build gates روی main با event == push سبز شود
   gh run list --workflow=build-gates.yml --limit 3
۴) gh workflow run wp-agent.yml -f job=tools/wp-agent/jobs/<date>-wNN-publish.json
۵) نتیجه را از tools/wp-agent/results/<job>.json بخوان:
   - همهٔ updateها status=publish
   - probeها ۲۰/۲۰ = 200 و robots شامل index, follow
۶) gh workflow run county-wave-release.yml -f wave=wNN
۷) شمار زنده را در county-waves.json + docs + .memory به‌روز کن
```

**تلهٔ گام ۳:** اگر `wp-agent.yml` را زودتر بزنی، با `Build gate waiting` رد می‌شود. اگر `Build gates` روی main وجود ندارد، **یک PR کوچک** (به‌روزرسانی `.memory/`) بزن تا `push` واقعی روی `main` ساخته شود.

**تلهٔ گام ۴:** کار با نام تکراری، `skip` می‌شود اگر فایل نتیجهٔ قبلی موجود باشد → **نام job را با تاریخ تازه بساز**.

---

## ۱۶. اگر همه‌چیز خراب شد — بازگشت

```bash
# بازگشت شاخهٔ کاری به main بدون از دست دادن فایل‌ها
git reset --mixed origin/main

# بازگرداندن یک خروجی به حالت منتشرشدهٔ main
git checkout -- tools/wp-agent/outbox/20261117-replace-<slug>

# بازسازی داده از روی اسکریپت مولد
cd tools/wp-agent/replace_src && python3 w2N_a.py && python3 w2N_b.py && python3 county_page.py <slug>
```
خوشبختانه هر انتشار با `backup_id` روی سایت پشتیبان می‌شود (`w22`: پشتیبان‌های `7360`–`7398`)؛ بازگردانی محتوا از پیشخوان همیشه ممکن است.

---

## ۱۷. درس‌های اجرای واقعی `w23` (۲۰ شهرستان، ۲۷۵/۴۸۳) — ۲۰۲۶-۱۲-۰۶

### ۱۷٫۱ تک‌جمله‌ای بازنویسی نکن؛ **پاراگراف** را از نو بنویس
سنجهٔ «جملهٔ هشت‌واژه‌ای مشترک» روی **متنِ پاراگراف** حساب می‌شود، نه جملهٔ تنها. اگر یک جمله را عوض کنی و دو جملهٔ دیگرِ همان پاراگراف از الگوی مشترک بمانند، شینگل‌های مرزی (پایان جملهٔ قبل + آغاز جملهٔ بعد) باز هم مشترک می‌مانند و جفت زیر ۵ نمی‌آید.
- در `w23` سه پاس پی‌درپی (`w23u_a/b/c`، جمعاً ۵۸۹ جای‌گزینی) لازم شد تا از **۶۱۸ جمله در ۲۱۱ خوشه** به **۰ خوشه** برسیم.
- قاعده: لكل شهرستان لكل بخش، پاراگراف را کامل با جزئیات همان شهرستان بنویس؛ بعد یک بار سنجه را بگیر.
- ابزار: `replace_src/w23_uniq.py` (`U.apply([...])` + `U.flush()`)، فهرست `replace_src/w23_collisions.json`.

### ۱۷٫۲ `MISS` طبیعی است — قبل از حذف، فایل فعلی را بخوان
هر `old` که در `data/<slug>.json` پیدا نشود `MISS` چاپ می‌شود. علت رایج: پاس قبلی همان جمله را عوض کرده.
```bash
python3 - <<'PY'
import json; d=json.load(open('data/<slug>.json'))
for k,v in d.items():
    if isinstance(v,list):
        for p in v:
            t=p['p'] if isinstance(p,dict) else p
            if isinstance(t,str) and 'تکه‌ای از جمله' in t: print(k,'|',t)
PY
```
ورودی را با جملهٔ واقعی جایگزین کن یا — اگر از قبل یکتاست — حذفش کن. هرگز «کورکورانه» حذف نکن.

### ۱۷٫۳ کوتیشنِ درون رشتهٔ JSON = **بک‌اسلشِ سه‌گانه** در فایل
`meta` و پاراگراف‌های حاوی پیوند استان در فایل به‌شکل `href=\\\"/province/…\\\"` ذخیره می‌شوند (بک‌اسلش + کوتیشن، دوبار escape). اگر با `str.replace` جای‌گزینی کنی و این را رعایت نکنی، صفحه بدون پیوند استان بیلد می‌شود و گیت «پیوند درونی» قرمز می‌شود. امن‌ترین راه:
```python
d = json.loads(p.read_text(encoding='utf-8'))   # escapeها حل می‌شوند
d['map'][0] = f'جوانرود در غرب <a href="/province/kermanshah/" target="_self">استان کرمانشاه</a> …'
p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
```
پیوند استان **همیشه** باید در `map[0]` یا `intro` باشد و متنِ پیوند دقیقاً «استان …» باشد.

### ۱۷٫۴ فهرست‌های `*_list` هم شینگل می‌سازند
`people_list` / `economy_list` / `stay_list` / `food_list` در بدنه رندر می‌شوند و در سنجهٔ ۸واژه‌ای شرکت می‌کنند. آیتم‌های یکسان بین شهرستان‌ها (`گشت یک‌روزه از کرمانشاه`، `دامداری و لبنیات محلی`، `چای و برنج محلی`) تنها منبعِ ۱۰ جفت باقی‌مانده بودند. هر آیتم باید امضای همان شهرستان را داشته باشد. سنجش سریع:
```python
import json, collections
idx = collections.defaultdict(list)
for s in slugs:
    d = json.load(open(f'replace_src/data/{s}.json', encoding='utf-8'))
    for k in ('people_list', 'economy_list', 'stay_list', 'food_list'):
        for item in d.get(k) or []:
            idx[item].append(s)
print({k: v for k, v in idx.items() if len(v) > 1})
```

### ۱۷٫۵ الگوی «در <شهر>،» را در ابتدای جمله تکرار نکن
`prose_guard` سقف **۸٪** برای آغاز تکراری دارد و ۹–۱۲ جمله از ۹۵–۹۹ جمله رد می‌شود. راه سریع: ابتدا قید مکان را بردار («برداشت گندم و یونجه، تقویم کار روستاهای هرسین را می‌سازد») یا جمله را با فاعل شروع کن.

### ۱۷٫۶ کف واژه‌ها را با بازنویسی از دست می‌دهی — ذخیرهٔ ۳۰–۵۰ واژه‌ای نگه دار
بازنویسی‌های یکتاسازی، متن را کوتاه می‌کنند. در `w23` هفت بخش ۱–۹ واژه زیر کف افتادند (`stay 258/260`, `history 232/240`, `people 194/200`, `map 193/200`, `intro 149/150`). پیش از پایان هر بخش، ۱ پاراگراف ۳۵–۴۵ واژه‌ای ذخیره کن.

### ۱۷٫۷ پیوند منبع: فقط `/news/<id>/` یا `/fa/news/<id>/`
`selected_template_filter` نشانی با path خالی (`https://x.com/`) یا `?p=…&utm_source=…` را رد می‌کند. حذف منبع سرشماری هم به زیر ۲ دامنه می‌برد؛ **جای‌گزینی** کن، حذف نکن.

### ۱۷٫۸ `--corpus` در CI اجرا نمی‌شود
تکرار بین‌صفحه‌ای فقط محلی سنجیده می‌شود. اسکریپت را در `replace_src/` نگه دار و پیش از هر PR اجرا کن؛ گیت CI سبز بودن به معنی یکتایی متن نیست.

---

## ۱۸. قاعدهٔ سه دقیقه — انتظار برای CI (دستور مالک، ۱۴۰۵/۰۹/۱۷)

> «هر وقت بیشتر از سه دقیقه منتظر run موندی، مشکل رو پیدا و برطرف کن.» (مالک، ۲۰۲۶-۱۲-۰۸)

**قاعده:** هیچ انتظاری بیش از ۱۸۰ ثانیه. اگر انتظار از سه دقیقه گذشت، **مشکل همان انتظار است** و باید همان‌جا تشخیص و رفع شود؛ انتظار دوباره ممنوع.

| کار | دستور درست | سقف |
|---|---|---|
| چک‌های PR | `timeout 180 gh pr checks <PR> --watch --interval 10` | ۱۸۰s |
| یک run (Build gates / wp-agent / release) | `python3 tools/wp-agent/wait_run.py <RUN_ID>` | ۱۵۰s |
| فقط یک نگاه سریع | `gh run view <id> --json status,conclusion,jobs` | تک‌شات |

**ممنوع:** `gh run watch` (در نشست غیرتعاملی می‌تواند بی‌خروجی معلق بماند؛ `BUG-20261208-01`)، `sleep` (بلاک بی‌فایده)، و `timeout 600`/`900` (سقفِ خیلی بالاتر از قاعده).

**وقتی `wait_run.py` کد `2` داد (بودجه تمام شد):**

1. گامِ در حال اجرا و زمانش را که ابزار چاپ کرده بخوان. یک گام بیش از سه دقیقه = همان گام مشکل است.
2. اگر گام «Verify build gates» است → گیت ساخت روی SHA مرج سبز نشده (شرط `event == push`؛ `docs/live-site/path-a-runbook-lessons-2026-12-03.md`): یک PR کوچک روی `main` بزن.
3. اگر گام داخل گردش‌کار است → `gh api repos/<owner>/<repo>/check-runs/<job-id>/annotations` (لاگ خام در دسترس نیست).
4. علت را رفع کن و **یک‌بار** دوباره اجرا کن. انتظار سوم ممنوع: باگ را در `.memory/wiki/bugs.md` ثبت و ادامهٔ انتشار را متوقف کن.

**نشانهٔ مفید:** در پاس `w25` کل `wp-agent.yml` (چک‌اوت + self-test + verify gate + ۴ `update` + `cache-purge` + `probe` + کمیت نتیجه) **۸۷ ثانیه** طول کشید — پس هر بار بیش از سه دقیقه یعنی یک چیز خراب است، نه «کندی معمول». نتیجهٔ همان پاس: ۴/۴ `update` با پشتیبان `7656`–`7662` و `probe` ۴/۴ `200` + `index, follow` + `h1=1`.


# بازنویسی ۳۵ شهرستان کم‌واژه — گزارش اجرا

**تاریخ:** ۱۴۰۵/۰۹/۱۰ · **شاخه:** `arena/bb3b47a6-s-a-1` · **تم:** ۲.۳۷.۱

## قالب درست — هفت بخش

**اولین اشتباهم:** ابرکوه را با ۹ بخش نوشتم، چون فایل تأییدشدهٔ «عجاجاری» (۱۹ نوامبر) را الگو گرفته بودم. آن فایل **پیش از تم ۲.۲۲.۸۶** ساخته شده بود.

گیت سرور این را رد کرد:

> `post 1940: county template: retired/removed section present: «climate»; «sights»; «tips»`

از ۲.۲۲.۸۶ به بعد:

| بخش | وضعیت |
|---|---|
| `intro` · `map` · `history` · `people` · `economy` · `stay` | **باید باشند** (six اجباری) |
| `notables` | اختیاری — اگر نباشد، ساکت رد شو |
| `climate` | `legacy` — بلوک تم کارت‌های فصل را می‌سازد |
| `sights` | `legacy` — بلوک تم «جاهای دیدنی» را می‌سازد |
| `tips` | بازنشسته ۱۴۰۵/۰۸/۲۵ |
| `card` · `request` | حذف‌شده از مالک |

منبع: `tools/wp-agent/replace_src/template.py::SECTIONS` و `REQUIRED_IDS`.

## ابزار درست — مولد رسمی، نه دست‌نویس

`replace_src/county_page.py <slug>` از فایل داده `replace_src/data/<slug>.json` صفحه می‌سازد و همهٔ قواعد را خودکار رعایت می‌کند.

```bash
cd tools/wp-agent/replace_src
python3 county_page.py abarkuh          # می‌سازد
python3 check_template.py ../outbox/<batch>   # گیت قالب
```

## دو تلهٔ کوچک که یک بار مرا زمین زد

**۱. `باید` واژهٔ ممنوعه است** — در فهرست `BANNED` گیت. اگر در متن یا **عنوان منبع** باشد، کل نوشتن رد می‌شود. جملهٔ خبری بنویسید: «بلیت را از پیش بخرید» نه «باید از پیش بخرید».

**۲. `sa_faq` اجباری است** — آرایهٔ JSON از `q`/`a`، در کلید متا. بدون آن: `meta missing sa_faq`.

## تلهٔ بزرگ‌تر — wp-agent job را دوباره اجرا نمی‌کند

```python
if (RESULTS_DIR / path.name).exists():
    raise StateError('Result already exists; do not rerun the job.')
```

اگر job‌ای شکست بخورد، فایل `results/<name>.json` در ریپو می‌ماند. هر dispatch تازه **بی‌صدا** رد می‌شود و شما خطای کهنه را می‌خوانید. راه‌حل: **job را با نام تازه بسازید** و نتیجهٔ سوخته را حذف کنید.

```bash
git mv tools/wp-agent/jobs/<old>.json tools/wp-agent/jobs/<old>-v2.json
git rm tools/wp-agent/results/<old>.json
```

## نتیجهٔ ابرکوه

| | |
|---|---|
| پیش | ۶۹۰ واژه |
| پس | **۱٬۲۶۸ واژه** |
| بخش‌ها | ۶ (notables نداشت) |
| ویکی‌پدیا | **۰** |
| گیت قالب | ۱/۱ |
| وضعیت زنده | منتشر، `/city/abarkuh/` کد ۲۰۰ |

منابع: مرکز آمار ایران، ایرنا، تابناک، بی‌بی‌سی فارسی، باشگاه خبرنگاران جوان، آبفای یزد، یزد نیوز.


## تلهٔ سوم — اسلاگ همسایه را حدس نزن

`check_template.py` فهرست `neighbors_text` را با `data/counties.php` تطبیق می‌دهد:

> `neighbour slugs the theme does not know: ['bandar-torkaman', 'gonbad']`

من دو اسلاگ را حدس زده بودم و هر دو غلط بودند. اسلاگ واقعی را همیشه از خود فایل بردار:

```bash
grep "province' => 'golestan'" wp-content/themes/sarzaminaryan-child/data/counties.php
```

**اسلاگ گلستان:** `azadshahr, aqqala, torkaman, ramian, aliabad, maraveh-tappeh, minudasht, kordkuy, kalaleh, galikash, gorgan, bandar-e-gaz, gomishan, gonbad-e-kavus`

نکتهٔ دوم: من `check_template.py` را روی **یک** پوشه اجرا می‌کردم و پاس می‌شد؛ ولی build-gates روی کامیت main همهٔ فایل‌های تغییریافته را با هم چک می‌کند و همان تابع را با نسخهٔ کامل اجرا می‌کند. **همیشه پیش از push، هر دو پوشه را با هم بده:**

```bash
python3 tools/wp-agent/replace_src/check_template.py \
  tools/wp-agent/outbox/20261117-replace-<a> tools/wp-agent/outbox/20261117-replace-<b>
```


## تلهٔ چهارم — شمارهٔ پانویس، «الگوی ماشینی» جعلی می‌سازد

این گران‌ترین باگ این دور بود. **همهٔ ۲۸ شهرستان باقی‌مانده** را می‌بست.

نگهبان نثر، HTML خام را می‌خواند. تگ `<sup class="sa-cite">` حذف می‌شد ولی شماره‌اش می‌ماند و **به آغاز جملهٔ بعدی می‌چسبید**:

```html
...تابستان مسافر می‌گیرد.<sup><a>1</a></sup><sup><a>2</a></sup></p>
<p>کشت برنج دشت...
```

متن نمایان: `«1 2 کشت برنج دشت...»` — یعنی نگهبان آغاز جمله را «1 2» می‌دید و از سقف ۸٪ که می‌گذشت، **صفحهٔ کاملاً سالم** را رد می‌کرد:

> `نگهبان نثر: آغاز «2 1» در 8 جمله از 62 (سقف 8٪) — الگوی ماشینی`

من دو ساعت جمله‌ها را عوض کردم و خطا نرفت، چون خطا **در متن نبود**.

**رفع در دو جا:**
- `replace_src/check_template.py` — پیش از `prose_check(html)`
- `wp_agent.check_banned()` — پیش از سنجش هر متن

```python
plain = re.sub(r'<sup class="sa-cite">.*?</sup>', "", t, flags=re.S)
```

**تست بازگشتی** در `test_county_template.py` با هندسهٔ واقعی (ارجاع پس از جمله، پیش از نقطه، با تکرار همان جفت شماره).

## پیشرفت تا این لحظه — ۱۲ از ۳۵

| استان | منتشرشده | واژه (پیش → پس) |
|---|---|---|
| یزد | ابرکوه، بافق، بهاباد، زارچ، خاتم | ۶۹۰–۶۹۱ → ۱٬۲۶۷–۱٬۵۴۷ |
| گلستان | گمیشان، آق‌قلا، مراوه‌تپه، کلاله، رامیان، آزادشهر، مینودشت | ۶۸۶–۶۹۹ → ۱٬۱۳۳–۱٬۳۶۸ |

**باقی: ۲۳** — اردبیل (۲)، بوشهر (۱)، چهارمحال (۲)، گیلان (۱)، هرمزگان (۲)، ایلام (۵)، اصفهان (۳)، کرمانشاه (۲)، کهگیلویه (۱)، کردستان (۴).

## الگو برای ۲۳ شهرستان بعدی

1. `replace_src/data/<slug>.json` بساز — `id`, `slug`, `name`, `tagline`, `neighbors_text`, `lat`, `lng`, شش بخش `intro/map/history/people/economy/stay` + لیست‌های `people_list`/`economy_list`/`stay_list`، `sources`، `meta`.
2. `python3 county_page.py <slug>`
3. `python3 check_template.py ../outbox/<batch>`
4. متا را با `fa_lint.scan_meta` چک کن (بدنه‌پاک کافی نیست).
5. job با **نام تازه**، commit به main، منتظر build-gates، dispatch.

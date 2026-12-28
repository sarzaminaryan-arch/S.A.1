# راهنمای کامل اجرای دوئل‌های استانی (`DEBT-23` Playbook & Tool Reference)

> **نسخه:** `1.0` · **تاریخ ثبت:** `2026-12-27` (`۱۴۰۵/۱۰/۰۶`) · **وضعیت کمپین:** **`۳۵` دوئل تحویل‌شده / `۳۱/۳۱` استان ایران همگی ۱۰۰٪ در قالب GoT v3 (`268` WebP)**  
> **دامنه:** این سند دستورالعمل مرجع برای تولید هر بچ جدید از دوئل‌های استانی (مانند فصل ۵+ اَبَردربی‌ها یا بازسازی دوئل‌های اولیه) است و تمام فایل‌ها، ابزارها، فرمان‌ها، پالت‌ها، قوانین داده و IDهای خارجی را یکجا ثبت می‌کند.

---

## ۱. نقشهٔ کامل پایپ‌لاین (از داده تا انتشار)

```text
[1] انتخاب ۳ تقابل ۴–۳ بدون تساوی (از استان‌های دارای دادهٔ تأییدشده)
        ↓
[2] حسابرسی منابع بیرونی (حداقل ۲ منبع مستقل) → content-catalog/external-verified/versus-batchN-sources.json
        ↓
[3] ساخت اسکریپت و JSON داده → tools/infographics/versus_v3_batchN_data.py → versus-v3-batchN-data.json
        ↓
[4] (فقط در صورت نیاز) افزودن نشان هِرالدیک به tools/infographics/render_versus_v3.mjs
        ↓
[5] رندر با Sharp + فونت‌های Cinzel-Black / Vazirmatn-Bold → ۲۴ فایل WebP + ۶ فایل PNG پیش‌نمایش
        ↓
[6] بسته‌بندی ZIP + بررسی بودجهٔ حجم + ثبت SHA-256
        ↓
[7] بازبینی دیداری هر ۶ PNG پیش‌نمایش با ابزار read_file (بدون بریدگی یا هم‌پوشانی)
        ↓
[8] آپلود ۷/۷ فایل (ZIP + ۶ PNG) در پوشهٔ جدید Google Drive (زیر پوشهٔ والد کمپین)
        ↓
[9] به‌روزرسانی Google Sheet دفترکل بدهی سئو (ردیف ۳۱: DEBT-23)
        ↓
[10] به‌روزرسانی VERSUS-CAMPAIGN-ROADMAP.md + SESSION-STATE.md + .memory/wiki/{hot,log}.md
        ↓
[11] git add / commit / push روی شاخهٔ فعال (بدون کامیت‌کردن فایل‌های WebP و ZIP)
        ↓
[12] ارائهٔ پوستر شاخص با present_file + گزارش فارسی همراه لینک‌های Drive
```

---

## ۲. قرارداد ثابت کمپین (داده و طراحی)

### ۲.۱. ۷ شاخص ثابت یکپارچه (`FIXED_7_KEYS`)

به دستور مالک (`2026-12-27`)، شاخص **`تنوع رشته‌های ورزشی` (`sports_diversity`)** جایگزین `اصالت و دیرینگی` (`antiquity`) شد تا تمام **`۳۱/۳۱` استان ایران** ۱۰۰٪ دادهٔ واقعی و بدون مقدار `None` داشته باشند:

```python
FIXED_7_KEYS = ["heritage", "roads", "education", "health", "library", "sports", "hdi"]
```

| # | کلید (`key`) | آیکون (`icon`) | برچسب وسط (`label`) | منبع مرجع |
|---:|---|---|---|---|
| ۱ | `heritage` | `star` | `میراث و آثار جهانی` | `irangeo/data/out/world_honors_total_province.json` |
| ۲ | `roads` | `road` | `آزادراه و بزرگراه (کیلومتر)` | جمع آزادراه + بزرگراه از منابع رسمی RMTO (ثبت در `versus-batch*-sources.json`) |
| ۳ | `education` | `grad` | `نرخ سواد (درصد)` | `content-catalog/new-goals/province-data.csv` → ستون `literacy_10_49_1400` (`۱` رقم اعشار) |
| ۴ | `health` | `heart` | `پزشک (در ۱۰ هزار نفر)` | `content-catalog/new-goals/province-data.csv` → ستون `doctors_per_10k_1405` (`۱` رقم اعشار) |
| ۵ | `library` | `book` | `کتابخانه عمومی (ثابت)` | جمع نهادی + مشارکتی + مستقل نهاد کتابخانه‌های عمومی (ثبت در `versus-batch*-sources.json`) |
| ۶ | `sports` | `trophy` | `تنوع رشته‌های ورزشی` | `Counter(r["province_slug"])` روی `content-catalog/sports/county-sports.csv` |
| ۷ | `hdi` | `chart` | `شاخص توسعه انسانی` | `content-catalog/new-goals/province-data.csv` → ستون `hdi_2023` (`۳` رقم اعشار) |

> **دلیل کنارگذاشتن `antiquity` برای پوشش کامل ۳۱/۳۱:** در `irangeo/data/out/antiquity_province.json` دقیقاً **۱۰ استان مقدار `None` دارند** (`اردبیل، چهارمحال و بختیاری، کرمانشاه، کهگیلویه و بویراحمد، کردستان، مازندران، خراسان شمالی، قزوین، قم، خراسان جنوبی`). جعل یا تخمین عدد اکیداً ممنوع است؛ بنابراین فقط بچ‌های ۴–۶ (`VS-10..18`) که هر دو طرف مقدار داشتند شامل `antiquity` شدند و از بچ ۷ (`VS-19`) به بعد تمامی دوئل‌ها با **`sports`** یکپارچه هستند.

### ۲.۲. تله‌های شناخته‌شدهٔ داده (تکرار نشود!)

1. **خطای کپی‌پیست ویکی‌پدیا روی راه‌های `خراسان جنوبی` (`south-khorasan`):** جدول ژوئن ۲۰۲۶ `fa.wikipedia.org` دقیقاً اعداد `چهارمحال و بختیاری` (`0/276/631/1671/1731`) را در سطر خراسان جنوبی کپی کرده است. **مقدار صحیح راستی‌آزمایی‌شده:** `0` آزادراه + **`849` کیلومتر بزرگراه** (`RMTO 1403` از `amarfact.com`، تأییدشده توسط گزارش IRNA 1401 با `768` کیلومتر).
2. **کتابخانه‌های `کردستان` (`kurdistan`):** عدد `218` در `irib-news.ir/fa/news/5963696` ترکیب واحدهای شهری/روستایی/مطالعاتی است. **مقدار صحیح کتابخانهٔ ثابت:** **`81`** (`56` نهادی + `25` مشارکتی از دو گزارش مستقل `mehrnews.com`).
3. **به‌روزرسانی کتابخانه‌های بچ ۲ در بچ ۶:** در `versus-v2-data.json` (بچ ۲) `آذربایجان غربی = 102` و `گلستان = 77` ثبت شده بود؛ در حسابرسی دقیق‌تر بچ ۶ (`versus-batch6-sources.json`) این دو به **`107`** و **`74`** اصلاح شدند. برای هر دوئل جدید همیشه آخرین دادهٔ تأییدشده از `versus-v3-batch*-data.json` خوانده شود.

### ۲.۳. استاندارد بصری تأییدشده (`GoT v3`)

- **اسلاید ۱ (`poster`):** پرچم‌های نبرد مستطیلی با حاشیهٔ مشکی ضخیم، میله و حلقهٔ فلزی فوقانی، لبهٔ پایینی شعله‌ای/سوخته، نشان هِرالدیک خطی بومی هر استان، دو شمشیر فولادی متقاطع و نشان شش‌ضلعی `VS`.
- **تایپوگرافی:** نام فارسی با `Vazirmatn-Bold` + نام انگلیسی سنگین با `Cinzel-Black 900` (برای نام‌های طولانی دوخطی مثل `WEST\nAZERBAIJAN` از `\n` استفاده شود).
- **اسلاید ۲ (`stats`):** دقیقاً **۷ شاخص**؛ **اعداد خالص بولد فارسی** (واحد فقط داخل برچسب وسط نوشته می‌شود، هرگز کنار عدد ننویسید)؛ برجسته‌سازی ردیف بهتر با سبز زمردی **`#34d399`** + تیک + نوار سبز + لبهٔ عمودی سبز؛ برچسب خنثی `تساوی` در ردیف برابر؛ **بدون جمع امتیاز کل، بدون تاج برنده و بدون CTA داخل تصویر**.
- **سایزها و بودجهٔ حجم WebP (`quality: 84, effort: 5` در `render_versus_v3.mjs`):**

| کلید سایز | ابعاد (`px`) | سقف حجم مجاز | کاربرد |
|---|---:|---:|---|
| `featured` | `1200×675` | `≤ 140 KB` | تصویر شاخص مقالهٔ سایت و پیش‌نمایش Drive |
| `instagram` | `1080×1350` | `≤ 160 KB` | کاروسل ۲ اسلایدهٔ اینستاگرام (`4:5`) |
| `shorts` | `1080×1920` | `≤ 190 KB` | استوری، ریلز و شورتس (`9:16`) |
| `serp_thumb` | `600×450` | `≤ 55 KB` | کارت‌ها و تامبنیل نتایج جستجو (`4:3`) |

هر بچ شامل: **`3 دوئل × 2 اسلاید × 4 سایز = 24 فایل WebP`** (+ ۶ PNG پیش‌نمایش در `/tmp/`).

---

## ۳. جدول مرجع خاندان‌های رنگی GoT v3

| خاندان (`house`) | `b1` (بالا) | `b2` (پایین) | `ink` (متن) | `accent` | `textShadow` | `glow` |
|---|---|---|---|---|:---:|---|
| `targaryen` | `#2d3138` | `#12151a` | `#f8fafc` | `#dc2626` | `true` | `#dc2626` |
| `tyrell` | `#1f8a4c` | `#0d4b26` | `#fff8e7` | `#e9d44d` | `true` | `#22c55e` |
| `martell` | `#e87500` | `#9c3800` | `#180a02` | `#7f1d1d` | `false` | `#f97316` |
| `arryn` | `#1668c7` | `#0a3470` | `#f8fafc` | `#ffffff` | `true` | `#3b82f6` |
| `baratheon` | `#f4c400` | `#b58300` | `#0c0a05` | `#111827` | `false` | `#eab308` |
| `lannister` | `#b3191f` | `#5d090e` | `#fff8e1` | `#f6c945` | `true` | `#ef4444` |
| `stark` | `#e2e8f0` | `#94a3b8` | `#0f172a` | `#1e293b` | `false` | `#cbd5e1` |

> **قاعدهٔ کنتراست:** در هر بچ، حتی‌الامکان از **۶ خاندان متمایز** استفاده کنید و رنگ‌های گرم (`martell`/`lannister`) را مقابل سرد (`arryn`/`tyrell`/`targaryen`) یا روشن (`baratheon`) بچینید.

---

## ۴. نقشهٔ کامل `۳۱/۳۱` استان ایران ← نشان (`sigil`) در `render_versus_v3.mjs`

| اسلاگ استان (`slug`) | نام فارسی | `sigil` | آزادراه+بزرگراه (`km`) | کتابخانه ثابت |
|---|---|---|---:|---:|
| `alborz` | البرز | `alborz` | `236` | `78` |
| `ardabil` | اردبیل | `sabalan` | `336` | `79` |
| `bushehr` | بوشهر | `dhow` | `695` | `80` |
| `chaharmahal-bakhtiari` | چهارمحال و بختیاری | `chb` | `276` | `68` |
| `east-azerbaijan` | آذربایجان شرقی | `east_az` | `905` | `154` |
| `fars` | فارس | `fars` | `2,191` | `270` |
| `gilan` | گیلان | `gilan` | `551` | `104` |
| `golestan` | گلستان | `golestan` | `308` | `74` |
| `hamadan` | همدان | `avicenna` | `747` | `123` |
| `hormozgan` | هرمزگان | `hormoz` | `879` | `92` |
| `ilam` | ایلام | `ilam` | `180` | `53` |
| `isfahan` | اصفهان | `isfahan` | `2,500` | `289` |
| `kerman` | کرمان | `kerman` | `2,075` | `135` |
| `kermanshah` | کرمانشاه | `kermanshah` *(طاق‌بستان)* | `452` | `108` |
| `khuzestan` | خوزستان | `ziggurat` | `1,476` | `215` |
| `kohgiluyeh-boyer-ahmad` | کهگیلویه و بویراحمد | `kba` | `235` | `70` |
| `kurdistan` | کردستان | `kurdistan` | `337` | `81` |
| `lorestan` | لرستان | `lorestan` | `788` | `60` |
| `markazi` | مرکزی | `markazi` | `826` | `87` |
| `mazandaran` | مازندران | `damavand` | `856` | `94` |
| `north-khorasan` | خراسان شمالی | `north_kh` | `219` | `71` |
| `qazvin` | قزوین | `qazvin` | `656` | `60` |
| `qom` | قم | `qom` | `445` | `35` |
| `razavi-khorasan` | خراسان رضوی | `razavi` | `1,302` | `239` |
| `semnan` | سمنان | `semnan` | `723` | `79` |
| `sistan-baluchestan` | سیستان و بلوچستان | `sistan` | `639` | `88` |
| `south-khorasan` | خراسان جنوبی | `south_kh` | `849` | `83` |
| `tehran` | تهران | `tehran` | `775` | `341` |
| `west-azerbaijan` | آذربایجان غربی | `west_az` | `474` | `107` |
| `yazd` | یزد | `yazd` | `814` | `111` |
| `zanjan` | زنجان | `zanjan` | `360` | `94` |

*(نکتهٔ املایی: اسلاگ همدان **`hamadan`** است، نه `hamedan`!)*

---

## ۵. پیش‌نیازهای محیط اجرا (Runtime)

اسکریپت `tools/infographics/render_versus_v3.mjs` به این دو مسیر نیاز دارد:

1. **فونت‌ها در `/tmp/sa-fonts/`:**
   - `Cinzel-Black.ttf` (برای نام انگلیسی جنگی)
   - `Vazirmatn-Bold.ttf` و `Vazirmatn-Regular.ttf` (برای فارسی)
   - `fonts.conf` که داخل اسکریپت با `process.env.FONTCONFIG_FILE = "/tmp/sa-fonts/fonts.conf"` تنظیم می‌شود.
2. **کتابخانهٔ تصویرسازی Sharp در `/tmp/sh/node_modules/sharp`:**
   - `render_versus_v3.mjs` مستقیماً از `/tmp/sh/node_modules/sharp` بارگذاری می‌کند.
3. **لوگوی سفید قالب:** `wp-content/themes/sarzaminaryan-child/assets/img/logo-light-480.webp` (داخل مخزن موجود است).

> **اگر در محیط/سندباکس تازه بودید:** بررسی کنید این مسیرها وجود دارند:
> ```bash
> ls -lh /tmp/sa-fonts/Cinzel-Black.ttf /tmp/sa-fonts/Vazirmatn-Bold.ttf /tmp/sa-fonts/fonts.conf /tmp/sh/node_modules/sharp/package.json
> ```

---

## ۶. دستورالعمل گام‌به‌گام تولید یک بچ جدید (مثلاً بچ ۱۲ = فصل ۵)

### گام ۱ — یافتن تقابل‌های استفاده‌نشدهٔ `۴–۳` بدون تساوی

```bash
python3 - <<'PY'
import csv, json
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

def r_dec(val, places=1):
    q = Decimal("1") if places == 0 else Decimal("1." + "0" * places)
    return float(Decimal(str(val)).quantize(q, rounding=ROUND_HALF_UP))

# همهٔ دوئل‌های قبلی (بچ‌های ۱ و ۲ + کل JSONهای v3)
played = {
    tuple(sorted(['tehran', 'isfahan'])),
    tuple(sorted(['fars', 'razavi-khorasan'])),
    tuple(sorted(['yazd', 'kerman'])),
    tuple(sorted(['lorestan', 'kermanshah'])),
    tuple(sorted(['east-azerbaijan', 'west-azerbaijan'])),
    tuple(sorted(['gilan', 'golestan'])),
}
roads, libs = {}, {}
for fn in sorted(Path('tools/infographics').glob('versus-v3-batch*-data.json')):
    for m in json.loads(fn.read_text(encoding='utf-8'))['matchups']:
        a, b = m['provA']['slug'], m['provB']['slug']
        played.add(tuple(sorted([a, b])))
        for met in m['metrics']:
            if met['key'] == 'roads': roads[a], roads[b] = int(met['a']), int(met['b'])
            if met['key'] == 'library': libs[a], libs[b] = int(met['a']), int(met['b'])

provs = {r['slug']: r for r in csv.DictReader(open('content-catalog/new-goals/province-data.csv', encoding='utf-8'))}
wh = {r['province_slug']: int(r['value']) for r in json.loads(Path('irangeo/data/out/world_honors_total_province.json').read_text(encoding='utf-8'))['rows']}
cs = Counter(r['province_slug'] for r in csv.DictReader(open('content-catalog/sports/county-sports.csv', encoding='utf-8')))

slugs = sorted(provs.keys())
found = []
for i, a in enumerate(slugs):
    for b in slugs[i+1:]:
        if (a, b) in played: continue
        vals = [
            (wh[a], wh[b]), (roads[a], roads[b]),
            (r_dec(provs[a]['literacy_10_49_1400'], 1), r_dec(provs[b]['literacy_10_49_1400'], 1)),
            (r_dec(provs[a]['doctors_per_10k_1405'], 1), r_dec(provs[b]['doctors_per_10k_1405'], 1)),
            (libs[a], libs[b]), (cs[a], cs[b]),
            (r_dec(provs[a]['hdi_2023'], 3), r_dec(provs[b]['hdi_2023'], 3)),
        ]
        wa = sum(1 for x, y in vals if x > y)
        wb = sum(1 for x, y in vals if y > x)
        ti = sum(1 for x, y in vals if x == y)
        if ti == 0 and {wa, wb} == {4, 3}:
            found.append((a, b, wa, wb))

print(f"Unused 4-3 zero-tie matchups: {len(found)}")
for item in found[:25]:
    print(" ", item)
PY
```

### گام ۲ — ثبت فایل حسابرسی منابع

از `content-catalog/external-verified/versus-batch11-sources.json` کپی بگیرید و برای `batch12` ذخیره کنید. اگر منبع بیرونی تازه (جاده یا کتابخانه) اضافه می‌کنید، حداقل **۲ لینک مستقل** با ابزارهای `web_search` / `fetch_page` راستی‌آزمایی و ثبت کنید.

### گام ۳ — ساخت اسکریپت داده (`versus_v3_batch12_data.py`)

از `tools/infographics/versus_v3_batch11_data.py` کپی بگیرید و فقط این موارد را تغییر دهید:
- نام `OUT` → `versus-v3-batch12-data.json`
- شماره `batch` → `12`
- لیست `roads_km` و `libs_fixed` فقط برای ۶ استان جدید
- آرایهٔ `matchups` با کدهای `VS-36`, `VS-37`, `VS-38` و `badge: "اَبَردربی استانی سرزمین آریان"`

> **قانون ایمنی:** `assert [m["key"] for m in metrics] == FIXED_7_KEYS` و `assert ti == 0 and {wa, wb} == {4, 3}` در انتهای اسکریپت باقی بماند تا خطای انسانی بلافاصله متوقف شود.

### گام ۴ — اجرای رندر، بسته‌بندی ZIP و بررسی بودجه

```bash
python3 tools/infographics/versus_v3_batch12_data.py && \
node tools/infographics/render_versus_v3.mjs \
  --data=tools/infographics/versus-v3-batch12-data.json \
  --out=deliverables/ranking-infographics/versus-batch-12 \
  --tmp=/tmp/sa-info-versus-batch-12 && \
rm -f deliverables/ranking-infographics/sarzaminaryan-infographics-versus-batch-12.zip && \
(cd deliverables/ranking-infographics && zip -rq sarzaminaryan-infographics-versus-batch-12.zip versus-batch-12) && \
stat -c%s deliverables/ranking-infographics/sarzaminaryan-infographics-versus-batch-12.zip && \
sha256sum deliverables/ranking-infographics/sarzaminaryan-infographics-versus-batch-12.zip
```

خروجی سالم باید دقیقاً **`DONE: 24 WebPs rendered, budget_fails=[]`** چاپ کند.

### گام ۵ — بازبینی دیداری (اجباری پیش از آپلود)

با ابزار `read_file` هر **۶ فایل PNG** در `/tmp/sa-info-versus-batch-12/` را باز کرده و بررسی کنید:
- نام فارسی و `Cinzel Black` انگلیسی بدون بریدگی/خروج از حاشیهٔ پرچم باشد.
- کنتراست متن روی زمینهٔ پرچم خوانا باشد.
- در اسلاید `stats`، تمام ۷ عدد بدون واحد اضافه باشند، تیک سبز روی سمت بزرگ‌تر باشد، و هیچ تاج برنده / جمع امتیاز / CTA در تصویر نباشد.

### گام ۶ — آپلود در Google Drive و به‌روزرسانی Google Sheet

1. **ساخت پوشهٔ بچ در Drive** (`call_connector_tool` → `google_drive.create_file`):
   - `mime_type`: `application/vnd.google-apps.folder`
   - `parents`: `["1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz"]` *(پوشهٔ والد ثابت کل کمپین)*
   - `name`: `VS-Batch-12-Super-Derbies-S5-VS36-VS38`
2. **آپلود ۷ فایل** (`google_drive.upload_file`، حداکثر ۴ فراخوانی موازی در هر موج):
   - `sarzaminaryan-infographics-versus-batch-12.zip` (`application/zip`)
   - `01-VS-36-poster-<a-b>-1200x675.png` .. `06-VS-38-stats-<a-b>-1200x675.png` (`image/png`)
3. **به‌روزرسانی Google Sheet** (`google_sheets.update_values`):
   - `spreadsheet_id`: **`1QB3A-D_b7iStQreyAO04Pptl-8n3TcRHMC33YZc3Ofs`**
   - `range`: **`دفترکل_بدهی_سئو!A31:J31`** *(ردیف ثابت `DEBT-23`)*

### گام ۷ — ثبت در Git و ارائه به کاربر

1. یک پوستر شاخص (مثلاً `VS-36-poster-featured.png`) را به `deliverables/ranking-infographics/versus-batch-12/` کپی کنید (پوشهٔ `deliverables/` در `.gitignore` است و کامیت نمی‌شود).
2. فایل‌های متنی زیر را به‌روزرسانی کنید:
   - `content-catalog/ranking-articles/VERSUS-CAMPAIGN-ROADMAP.md`
   - `SESSION-STATE.md`
   - `.memory/wiki/hot.md` و `.memory/wiki/log.md`
3. فقط فایل‌های منبع/اسناد را کامیت و پوش کنید:
   ```bash
   git add content-catalog/external-verified/versus-batch12-sources.json \
     content-catalog/ranking-articles/VERSUS-CAMPAIGN-ROADMAP.md \
     tools/infographics/versus_v3_batch12_data.py \
     tools/infographics/versus-v3-batch12-data.json \
     SESSION-STATE.md .memory/wiki/hot.md .memory/wiki/log.md && \
   git commit -m "versus(batch-12): Super-Derbies S5 VS-36..VS-38" && \
   git push origin arena/54c52ce5-s-a-1
   ```
4. با `present_file` پوستر شاخص بچ را باز کنید و خلاصهٔ نتایج + لینک‌های Drive را به فارسی ارائه دهید.

---

## ۷. فهرست ابزارها و کانکتورهای استفاده‌شده در این کمپین

| ابزار / کانکتور | نقش در پایپ‌لاین دوئل | نکتهٔ مهم استفاده |
|---|---|---|
| `bash` | اجرای اسکریپت‌های Python/Node، فشرده‌سازی ZIP، `sha256sum`، و `git add/commit/push` | برای هر فراخوانی جدید تغییرات `cd` ماندگار نیست؛ از `cwd` استفاده کنید |
| `web_search` / `fetch_page` | راستی‌آزمایی دومنبعی داده‌های بیرونی (آزادراه+بزرگراه، کتابخانه‌های ثابت) | حتماً دو منبع مستقل (RMTO، IranPL، Mehr، IRNA، YJC، ...) ثبت شود |
| `write_file` / `edit_file` | ساخت `versus-batchN-sources.json`، `versus_v3_batchN_data.py` و به‌روزرسانی اسناد/ویکی | تغییر نشان (`sigil`) در `render_versus_v3.mjs` با `edit_file` انجام می‌شود |
| `read_file` | بازبینی دیداری هر ۶ PNG پیش‌نمایش در `/tmp/sa-info-versus-batch-N/` | پیش از آپلود Drive الزامی است |
| `google_drive` (`create_file`, `upload_file`) | ساخت پوشهٔ بچ و آپلود ZIP + ۶ PNG | پوشهٔ والد ثابت: `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz` |
| `google_sheets` (`update_values`) | به‌روزرسانی وضعیت و آمار کل `DEBT-23` | شیت: `1QB3A-D_b7iStQreyAO04Pptl-8n3TcRHMC33YZc3Ofs`، محدوده: `دفترکل_بدهی_سئو!A31:J31` |
| `present_file` | نمایش پوستر شاخص یا سند تحویل نهایی در نمایشگر کاربر | همواره در پایان کار فایل اصلی را باز کنید |

---

## ۸. شناسهٔ پوشه‌ها و فایل‌های کلیدی کمپین (بچ ۱ تا ۱۱)

| بچ | محتوا | کد دوئل‌ها | تعداد WebP | Drive Folder ID | ZIP File ID |
|---|---|---|---:|---|---|
| ۱ | `v1` شروع کمپین | `VS-01..VS-03` | ۲۴ | `1H_zrCASfotgmGXN7OvHgFsXGCQ1TaIfl` | — |
| ۲ | `v2` بی‌طرف + نمونه GoT | `VS-04..VS-06` | ۲۴ (+نمونه) | `1Ub32bKYzj3U7rIuseG5Qn2GoW8NXWaQX` | نمونه: `17rK8PC_lsoSTs7yjNmeaLwGQrS-RkqZU` |
| ۳ | `GoT v3` نخستین بچ | `VS-07..VS-09` | ۲۴ | `1cwOtkdy7XxQfh9cWLxt4V3Rkn5rHQswM` | `1VrDpjuJ-RTMhChGrV-l5ZxKz_4JwID6Q` |
| ۴ | `GoT v3` (با اصالت) | `VS-10..VS-12` | ۲۴ | `13ii6ZruNi8VM3g-moAlKEQZ692bYOCXz` | `1oc5XGaalRnkTmnUUANgePwLCyAKPTUow` |
| ۵ | `GoT v3` تمام‌ستاره | `VS-13..VS-15` | ۲۴ | `1oP7WhDmHjVfTpUFIgvh3-eSqeQ_4tGVN` | `13XLeXeHBIkls7Y8qxz1pctsPbj6w-hOD` |
| ۶ | `GoT v3` تکمیل استان‌ها | `VS-16..VS-18` | ۲۴ | `1ZQDID-sn-a6SCWxS-bkdhgKUf2knXKty` | `1GPXj8M01ipUmc64NvY6APchYhETf5ShA` |
| ۷ | فینال **`۳۱/۳۱`** استان | `VS-19..VS-23` | ۴۰ | `148M7IfF4VcxNMcHtO3AMCk_y6dp0raHh` | `1vjxuMc-hJxCET0P58o894GQv_4AkdfJn` |
| ۸ | اَبَردربی فصل ۱ | `VS-24..VS-26` | ۲۴ | `17Qw5rTfauFtoLFKgvo8QT6tN7HAuz5S3` | `1Z3zKZ77w-FAr7YeEHAXROUzUXbikYodb` |
| ۹ | اَبَردربی فصل ۲ | `VS-27..VS-29` | ۲۴ | `11WVezm6z0_F7yPXJDcx8hSS_RCuW-N3j` | `19_mm9tx10fttH7eHxCL8U_GDZySvVUnA` |
| ۱۰ | اَبَردربی فصل ۳ (**`۳۱/۳۱` در GoT v3!**) | `VS-30..VS-32` | ۲۴ | `1nGrtkW7vsoPGzcys1g3PWRZ54G9fkBYl` | `1iHNCUIBCe0_BF-kuz77IeOFCi5f4J2As` |
| ۱۱ | اَبَردربی فصل ۴ | `VS-33..VS-35` | ۲۴ | `1gUtM4BGqah_GQvVK-vAGw05kQnNRVQhp` | `1jlF65NCxrNqCkwreueGORceyqwhx5HTj` |

- **مستند مرتبط تقویم و کپشن انتشار:** `content-catalog/ranking-articles/VERSUS-PUBLISH-CALENDAR-AND-CAPTIONS.md`
- **نقشهٔ راه و وضعیت کل:** `content-catalog/ranking-articles/VERSUS-CAMPAIGN-ROADMAP.md`

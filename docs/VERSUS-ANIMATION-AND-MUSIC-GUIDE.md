# پژوهش ابزارهای انیمیشن دوئل‌های استانی + راهنمای موسیقی مجاز سبک Game of Thrones

> **پایلوت آمادهٔ بازبینی:** `VS-33` (**تهران vs مازندران** — `1080×1920`, `24fps`, `15.0s`, H.264 MP4, `2.22 MB`)  
> **موتور اجرا:** `tools/infographics/render_versus_v3_anim.mjs` (بازاستفادهٔ خودکار از تمام `۳۱/۳۱` نشان هِرالدیک در `render_versus_v3.mjs`)

---

## ۱. مقایسهٔ ابزارهای تولید انیمیشن از روی دوئل‌های استانی

| ابزار / روش | تایپ دقیق فارسی (`RTL`) | موج واقعی پرچم | انیمیشن شمارنده و نمودار | هزینه / لایسنس | جمع‌بندی برای سرزمین آریان |
|---|:---:|:---:|:---:|---|---|
| **SVG + Sharp + FFmpeg** *(موتور همین پایلوت)* | **۱۰۰٪ عالی** *(برش `clipPath` بدون شکستن اتصال حروف)* | **عالی** *(موج سینوسی پارچه + بازتاب نور متحرک)* | **۱۰۰٪ برنامه‌ای و دقیق** | **رایگان (`$0`)** | **✅ بهترین گزینه برای تولید انبوه تمام ۳۵ دوئل!** بدون خطای هوش مصنوعی، کاملاً هماهنگ با `render_versus_v3.mjs` |
| **HTML/CSS + Playwright + FFmpeg** | عالی (موتور مرورگر Chromium) | بسیار عالی (CSS/SVG/WebGL) | عالی | رایگان (Apache-2.0) | مناسب اگر در آینده بخواهید فیلترهای WebGL/سه‌بعدی واقعی اضافه کنید |
| **HyperFrames** (متن‌باز HeyGen) | عالی (HTML + GSAP) | بسیار عالی | عالی | رایگان (Apache-2.0) | گزینهٔ قوی برای تایم‌لاین‌های پیچیدهٔ HTML/GSAP با پیش‌نمایش استودیویی |
| **Remotion** (React → MP4) | عالی | عالی | عالی | رایگان برای افراد/تیم ≤ ۳ نفر؛ شرکتی پولی (`$25/seat`) | مناسب اگر کل ویدیوسازی به اکوسیستم React منتقل شود |
| **Motion Canvas / Revideo** | متوسط/خوب | خوب | بسیار عالی | متن‌باز | مناسب ویدیوهای آموزشی/ریاضی‌تر از بنرهای حماسی |
| **After Effects / Lottie** | عالی (نیاز به کار دستی) | عالی | عالی | اشتراک پولی Adobe | زمان‌بر برای ۳۵+ دوئل؛ بیشتر مناسب تک‌تیزر |
| **AI Video (Runway / Kling / Veo)** | **ضعیف** *(تحریف حروف و اعداد فارسی!)* | فوق‌العاده سینمایی | **غیرقابل اعتماد برای آمار** | اشتراک پولی | **❌ برای جدول آمار و تایپ فارسی پیشنهاد نمی‌شود** (فقط برای پس‌زمینهٔ خام بدون متن کاربرد دارد) |

---

## ۲. معماری تایم‌لاین پایلوت (`VS-33`, ۱۵ ثانیه — `360` فریم)

| بازهٔ زمانی | اتفاق در انیمیشن | هم‌زمانی پیشنهادی با ضرب موسیقی (`Sync Cue`) |
|---|---|---|
| `0.0s – 1.5s` | ظهور ذرات اخگر، تایپ `اَبَردربی استانی سرزمین آریان`، فرود دو پرچم درحال موج‌زدن | شروع آرام ویولنسل / درام کم‌صدا |
| `1.5s – 3.3s` | تایپ RTL نام فارسی (`مازندران` / `تهران`) + تایپ LTR انگلیسی `Cinzel Black` با نشانگر | اوج‌گرفتن ریتم |
| **`3.35s – 4.0s`** | **برخورد دو شمشیر فولادی + فلاش نور + ظاهرشدن نشان شش‌ضلعی `VS`** | **ضربهٔ اصلی طبل / Impact Hit** |
| `4.0s – 6.2s` | موج‌زدن مداوم پرچم‌ها و ذرات اخگر برای ساخت تعلیق | تنش حماسی |
| **`6.15s – 6.85s`** | **ترنزیشن زوم/محو به تابلوی آمار ۷ شاخص** | **ورود ملودی اصلی / Drop** |
| `6.85s – 11.8s` | ظاهرشدن ترتیبی هر ۷ شاخص (تایپ عنوان + رشد نوارها + شمارش اعداد فارسی + روشن‌شدن `#34d399` و پرش تیک سبز) | ریتم تند با سازهای کوبه‌ای |
| `12.0s – 15.0s` | مکث پایانی شفاف با کل ۷ شاخص (بدون امتیاز کل، بدون تاج، بدون CTA) | پایان نرم یا Fade-out |

---

## ۳. موسیقی مجاز و ایمن برای اینستاگرام (تم/سبک Game of Thrones)

### الف) استفاده از موسیقی اصلی **Ramin Djawadi** داخل اپ Instagram
> **نکتهٔ مهم کپی‌رایت:** ترک‌های اصلی سریال *Game of Thrones* متعلق به **HBO / WaterTower Music** هستند و **نباید فایل MP3 آن‌ها را روی ویدیو بچسبانید**. فقط می‌توانید در **حالت Personal یا Creator** مستقیماً از داخل کتابخانهٔ **Instagram Music** هنگام انتشار Reels انتخابشان کنید *(برای پیج‌های Business/تجاری یا اجرای تبلیغ Ad، متا معمولاً این ترک‌ها را محدود می‌کند).*

پیشنهاد جست‌وجو داخل بخش **Audio** در Instagram Reels:
1. **`Game of Thrones - Main Title`** — *Ramin Djawadi*
2. **`Light of the Seven`** — *Ramin Djawadi* *(شروع آرام پیانو/ارگ عالی برای ثانیهٔ `0–6`!)*
3. **`The Rains of Castamere`** — *Ramin Djawadi*
4. **`The Winds of Winter`** — *Ramin Djawadi* *(برای ورود حماسی به آمار)*
5. **`A Lannister Always Pays His Debts`** — *Ramin Djawadi*

### ب) گزینه‌های **۱۰۰٪ مجاز و بدون ریسک کپی‌رایت** (مناسب پیج بیزینس، یوتیوب شورتس، تلگرام و سایت!)

| # | نام ترک | آهنگساز / منبع | لایسنس | مدت / BPM | لینک دانلود / دریافت |
|---:|---|---|---|---:|---|
| ۱ | **`The Great Battle`** | Alexander Nakarada (*CreatorChords*) | **CC BY 4.0** *(با ذکر نام)* | `3:17` / `56` | [Chosic](https://www.chosic.com/download-audio/26012/) |
| ۲ | **`Inflection`** | Scott Buckley | **CC BY 4.0** *(با ذکر نام)* | `3:51` / `73` | [free-stock-music.com](https://www.free-stock-music.com/scott-buckley-inflection.html) |
| ۳ | **`Discovery`** | Scott Buckley | **CC BY 4.0** *(با ذکر نام)* | `3:55` / `60` | [free-stock-music.com](https://www.free-stock-music.com/scott-buckley-discovery.html) |
| ۴ | **`Goliath`** | Scott Buckley | **CC BY** *(با ذکر نام)* | ~`6:00` | [YouTube](https://www.youtube.com/watch?v=qYTJ8hDj_Hc) |
| ۵ | **`War of the Crown`** / **`Triumph of the Seven`** | JoelFazhari / VasilYatsevich (*Pixabay*) | **Pixabay Content License** *(بدون نیاز به Attribution)* | `1:42` / `2:28` | [Pixabay GoT Search](https://pixabay.com/music/search/game%20of%20thrones/) |
| ۶ | **`Art Of War`** / **`Dauntless`** / **`Man Of War`** / **`The East Wind`** | StudioKolomna / Benjamin Botkin / Aaron Paul Low / Simon Folwar (*Uppbeat*) | **Uppbeat Free/Creator License** *(کد اعتبار یا اشتراک)* | متنوع | [Uppbeat GoT Collection](https://uppbeat.io/music/collection/inspired-by-game-of-thrones) |
| ۷ | **`Blood and Iron Sky`** / **`Crown of Ash and Iron`** / **`War Born From Sorrow`** | AssetSmithy (*Medieval Battle Sampler*) | **Royalty-Free / بدون Content-ID** | `3:25` / `3:03` / `2:55` | [itch.io](https://assetsmithy.itch.io/3-free-medieval-battle-music-epic-orchestral-tracks) |

**خط آمادهٔ کپی برای کپشن در صورت استفاده از `CC BY 4.0`:**
```text
Music: "The Great Battle" by Alexander Nakarada (creatorchords.com) — Licensed under CC BY 4.0 (creativecommons.org/licenses/by/4.0)
```
یا برای `Scott Buckley`:
```text
Music: "Inflection" by Scott Buckley (scottbuckley.com.au) — Licensed under CC BY 4.0 (creativecommons.org/licenses/by/4.0)
```

---

## ۴. اجرای انیمیشن روی دوئل‌های بعدی (پس از تأیید پایلوت)

```bash
node tools/infographics/render_versus_v3_anim.mjs \
  --data=tools/infographics/versus-v3-batch11-data.json \
  --id=VS-34 \
  --format=shorts \
  --out=deliverables/ranking-infographics/versus-anim/VS-34-reel-1080x1920.mp4 \
  --tmp=/tmp/sa-anim-vs34
```
- **سایزهای پشتیبانی‌شده:** `--format=shorts` (`1080×1920`) · `--format=instagram` (`1080×1350`) · `--format=featured` (`1200×675`).
- **پیش‌نیاز:** `/tmp/pyff/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2` (یا هر `ffmpeg` سیستمی با `--ffmpeg=$(which ffmpeg)`).
- **افزودن خودکار موسیقی MP3 (اختیاری):** پس از دانلود فایل ترک مجاز مورد نظرتان، با این دستور یک خطی روی ویدیو میکس می‌شود:
  ```bash
  ffmpeg -i VS-33-reel-1080x1920.mp4 -i track.mp3 -shortest \
    -filter_complex "[1:a]afade=t=in:st=0:d=0.6,afade=t=out:st=13.5:d=1.5,volume=0.85[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k VS-33-reel-with-music.mp4
  ```

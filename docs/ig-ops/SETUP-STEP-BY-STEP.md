# اتصال اینستاگرام — راهنمای گام‌به‌گام از صفر تا انتشار

> هدف: به‌رسمیت‌شناختن حساب اینستاگرام **سرزمین آریان** از راه **Instagram Graph API رسمی**،
> تحلیل ۹۰ روز، تقویم محتوایی، انتشار با تأیید تو، و مدیریت کامنت.
>
> تاریخ تهیه: ۲۰۲۶-۱۲-۰۴ · شاخه: `arena/ac70770d-s-a-1` · ابزارها: `tools/ig-ops/`

---

## ۰. اول این را بدان: چرا من مستقیم وصل نمی‌شوم

سندباکسی که من در آن کار می‌کنم **مسیر شبکه‌ای به `graph.facebook.com` و `graph.instagram.com` ندارد.**
تست عملی (نه حدس):

```
DNS   graph.facebook.com → 57.144.26.141        ✅ resolve می‌شود
TCP   Connected to graph.facebook.com:443        ✅ باز می‌شود
TLS   OpenSSL SSL_connect: SSL_ERROR_SYSCALL     ❌ بسته می‌شود
```

فقط `github.com`، `api.github.com`، `registry.npmjs.org` و `pypi.org` باز هستند.
(`supabase.co` و `docs.google.com` هم مستقیم بسته‌اند — ولی کانکتورهای Supabase / Google Docs /
Google Drive از سمت پلتفرم کار می‌کنند.)

### نتیجهٔ معماری

| کار | کجا اجرا می‌شود | چرا |
|---|---|---|
| فراخوانی زندهٔ Graph API | **GitHub Actions** ( `.github/workflows/ig-ops.yml` ) | رانرهای گیت‌هاب اینترنت آزاد دارند |
| تحلیل، تقویم، گزارش | همان جا + سندباکس من | کد در `tools/ig-ops/` تست‌شده است |
| ذخیرهٔ داده | **Supabase** `yesseutgyatmxsaswghb` | من با کانکتور می‌خوانم/می‌نویسم |
| تأییدها و انتشار | تو → من | هیچ نوشتنی بدون `approved` تو |

**من می‌توانم** workflow را با `gh workflow run` اجرا کنم، artifact را با `gh run download` بخوانم،
کوئری SQL در Supabase بزنم و کد را در همین شاخه بنویسم.
**تو فقط دو کار داری:** توکن و شناسه‌ها را در GitHub secrets بذاری، و تأییدیه‌ها را بدهی.

---

### گام ۰ — یک پیش‌نیاز گیت‌هابی (یک‌بار برای همیشه)

`workflow_dispatch` فقط از **شاخهٔ پیش‌فرض (`main`)** کار می‌کند. این ابزارها الان روی
شاخهٔ `arena/ac70770d-s-a-1` هستند و بنابراین هنوز در لیست workflow ها ثبت نشده‌اند
(تست شد: `gh workflow view ig-ops.yml` → `404`).

پس اول باید این شاخه به `main` ادغام شود:

```bash
gh pr create --base main --head arena/ac70770d-s-a-1 --fill   # یا بگو «PR بزن» تا من بزنم
gh pr merge <number> --merge
```

بعد از ادغام، `ig-ops` در منوی `Actions` ظاهر می‌شود و قابل dispatch است.

---

## ۱. پیش‌نیازها (حدود ۱۰ دقیقه)

- [ ] **P1 — حساب اینستاگرام حرفه‌ای باشد.**
  اپ اینستاگرام → `Settings` → `Account type and tools` → `Switch to professional account` →
  **Business** (یا Creator). حساب شخصی هیچ دسترسی API ندارد.
- [ ] **P2 — یک حساب Meta (Facebook) داشته باش.** برای *ساختن App* لازم است، حتی اگر
  Facebook Page نمی‌خواهی.
- [ ] **P3 — مسیر را انتخاب کن:**

| | **مسیر A: Instagram Login** | **مسیر B: Facebook Login** |
|---|---|---|
| میزبان | `graph.instagram.com` | `graph.facebook.com` |
| Facebook Page لازم؟ | **خیر** | **بله** (الزامی) |
| ورود با | نام کاربری/رمز **اینستاگرام** | نام کاربری/رمز **فیسبوک** |
| scope ها | `instagram_business_*` | `instagram_*` + `pages_*` |
| جست‌وجوی هشتگ | ❌ | ✅ |
| فیلدهای `saved_count` / `shares_count` | ❌ (فقط از طریق metric) | ✅ |
| انتشار، insights، کامنت | ✅ | ✅ |
| ماژول موجود در وردپرس تو | — | ✅ `inc/social-publish.php` (v21.0) |

**توصیهٔ من: مسیر A** — کمترین مرحله، بدون نیاز به Page. تحلیل هشتگ را هم از دست نمی‌دهی،
چون هشتگ‌های خودمان را از کپشن پست‌ها استخراج می‌کنیم (`analyze.py`)، نه از جست‌وجوی هشتگ Meta.
اگر بعداً خواستی تبلیغات/کراس‌پست فیسبوکی داشته باشی، مسیر B را اضافه می‌کنیم.

---

## ۲. مسیر A — Instagram Login (پیشنهاد من)

### A1. ساخت App
1. مرورگر → <https://developers.facebook.com/apps>
2. `Create App` → نوع **Business** → نام: `sarzaminaryan-ig-ops` →
   Email و Business Account خود را انتخاب کن → `Create app`.

### A2. افزودن محصول Instagram
1. در داشبورد App، از منوی چپ `Add products and services` → **Instagram** → `Set up`.
2. مسیر: `Instagram` → **`API setup with Instagram login`** → بخش
   **`Business login settings`** (یا `Set up Instagram business login`).

### A3. کپی کردن شناسه‌ها و ثبت Redirect URI
در همان صفحهٔ `Business login settings`:
- [ ] **Instagram App ID** را کپی کن → همین را در GitHub secret با نام `IG_APP_ID` بگذار.
      (دقت: این با App ID عددی معمولی App فرق دارد؛ مخصوص Instagram Login است.)
- [ ] **Instagram App Secret** را کپی کن (روی `Show` بزن) → secret با نام `IG_APP_SECRET`.
- [ ] در `Redirect URIs` این نشانی را ثبت کن:
      `https://sarzaminaryan.ir/ig-callback`
      (لازم نیست این صفحه واقعاً وجود داشته باشد؛ فقط باید ثبت شده باشد.)
- [ ] اگر کلید `Token Generation` یا `Allow Instagram login` وجود دارد، روشنش کن.

### A4. گرفتن کد دسترسی (authorisation)
این URL را در مرورگری که با **حساب اینستاگرام** خود لاگین نیستی باز کن
(یا از حالت ناشناس/incognito استفاده کن تا مطمئن شوی با همان حساب لاگین می‌شوی).
جاهای `<...>` را پر کن:

```
https://www.instagram.com/oauth/authorize
  ?client_id=<IG_APP_ID>
  &redirect_uri=https%3A%2F%2Fsarzaminaryan.ir%2Fig-callback
  &response_type=code
  &scope=instagram_business_basic,instagram_business_content_publish,instagram_business_manage_comments,instagram_business_manage_insights
  &state=sa1
  &force_reauth=true
```

- با **نام کاربری و رمز اینستاگرام** لاگین کن (نه فیسبوک).
- چهار دسترسی را `Allow` کن.
- مرورگر به `https://sarzaminaryan.ir/ig-callback?code=...&state=sa1` می‌رود.
  آن صفحه ۴۰۴ هم بدهد مهم نیست — **از نوار آدرس، مقدار `code=` را کپی کن.**
- اگر یکی از scope ها رد شد: همان scope را از لیست کم کن و دوباره اجرا کن؛
  در گزارش `check` می‌فهمیم کدام دسترسی واقعاً فعال است.

### A5. تبدیل کد به توکن کوتاه‌مدت (۱ ساعت)
این POST را با `curl` بزن (در ترمینال خودت یا هر جا که اینترنت آزاد دارد):

```bash
curl -s -X POST "https://api.instagram.com/oauth/access_token" \
  -d "client_id=<IG_APP_ID>" \
  -d "client_secret=<IG_APP_SECRET>" \
  -d "grant_type=authorization_code" \
  -d "redirect_uri=https://sarzaminaryan.ir/ig-callback" \
  -d "code=<CODE>"
```

خروجی چیزی شبیه این است — **دو چیزش را نگه دار:**

```json
{"access_token":"IGQVJ...","user_id":17841400000000000,"permissions":[...]}
```

- `access_token` → توکن کوتاه‌مدت (فقط ۱ ساعت اعتبار)
- **`user_id` → همین «IG Business Account ID» توست.** این عدد را برای من بفرست.

### A6. تبدیل به توکن بلندمدت (۶۰ روز)
```bash
curl -s "https://graph.instagram.com/access_token?grant_type=ig_exchange_token&client_secret=<IG_APP_SECRET>&access_token=<SHORT_TOKEN>"
```

خروجی: `{"access_token":"...","token_type":"bearer","expires_in":5184000}`
`5184000` ثانیه = **۶۰ روز**. این توکن را برای همیشه استفاده کن.

> اگر خطا دادی: `grant_type=ig_exchange_token` مخصوص این مسیر است.
> `fb_exchange_token` فقط برای مسیر B (فیسبوک) کار می‌کند.

### A7. تمدید قبل از انقضا (هر ۵۰ روز یک‌بار)
```bash
curl -s "https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=<LONG_TOKEN>"
```
شرط تمدید: توکن **حداقل ۲۴ ساعت** از عمرش گذشته باشد و **هنوز معتبر** باشد.
اگر ۶۰ روز بدون تمدید بگذرد، باید از A4 شروع کنی.

### A8. تست سریع (اختیاری)
```bash
curl -s "https://graph.instagram.com/v21.0/me?fields=user_id,username&access_token=<LONG_TOKEN>"
```
باید `username` حساب خودت را برگرداند.

---

## ۳. مسیر B — Facebook Login (اگر Page داری یا می‌سازی)

> این همان مسیری است که ماژول وردپرس `inc/social-publish.php` هم استفاده می‌کند
> (`https://graph.facebook.com/v21.0/...`).

- [ ] **B1 — Page:** <https://www.facebook.com/pages/create> → نام «سرزمین آریان» → Category: `Tourist Information Center` یا `Blog`.
- [ ] **B2 — لینک کردن IG به Page:**
  اپ اینستاگرام → `Settings` → `Account Center` → `Connected experiences` → انتخاب Page.
  یا: `Meta Business Suite` → `Settings` → `Accounts` → `Connect account` → Instagram.
- [ ] **B3 — App با Facebook Login:**
  <https://developers.facebook.com/apps> → `Create App` (Business) →
  `Add products and services` → **Facebook Login** → `Settings` →
  در `Valid OAuth Redirect URIs` بنویس: `https://sarzaminaryan.ir/ig-callback` →
  در `Settings → Basic` مقدار **App ID** و **App Secret** را کپی کن.
- [ ] **B4 — دسترسی‌ها:** در `App Review → Permissions & Features` این‌ها را ببین:
  `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`,
  `instagram_manage_insights`, `pages_show_list`, `pages_read_engagement`.
  برای **حساب خودت** نیازی به App Review نیست (Standard Access کافی است) —
  فقط باید role ادمین/توسعه‌دهنده روی App داشته باشی (که خودت داری).
- [ ] **B5 — کد دسترسی:**
```
https://www.facebook.com/v21.0/dialog/oauth
  ?client_id=<APP_ID>
  &redirect_uri=https%3A%2F%2Fsarzaminaryan.ir%2Fig-callback
  &response_type=code
  &scope=instagram_basic,instagram_content_publish,instagram_manage_comments,instagram_manage_insights,pages_show_list,pages_read_engagement
  &state=sa1
```
- [ ] **B6 — توکن کوتاه‌مدت:**
```bash
curl -s "https://graph.facebook.com/v21.0/oauth/access_token?client_id=<APP_ID>&redirect_uri=https://sarzaminaryan.ir/ig-callback&client_secret=<APP_SECRET>&code=<CODE>"
```
- [ ] **B7 — توکن بلندمدت (۶۰ روز):**
```bash
curl -s "https://graph.facebook.com/v21.0/oauth/access_token?grant_type=fb_exchange_token&client_id=<APP_ID>&client_secret=<APP_SECRET>&fb_exchange_token=<SHORT_TOKEN>"
```
- [ ] **B8 — گرفتن Page ID و IG User ID:**
```bash
curl -s "https://graph.facebook.com/v21.0/me/accounts?access_token=<LONG_TOKEN>"
# → data[0].id  =  Facebook Page ID   |   data[0].access_token = Page token
curl -s "https://graph.facebook.com/v21.0/<PAGE_ID>?fields=instagram_business_account&access_token=<PAGE_TOKEN>"
# → instagram_business_account.id  =  IG User ID
```
- [ ] **B9 — بررسی permission ها:**
```bash
curl -s "https://graph.facebook.com/v21.0/debug_token?input_token=<LONG_TOKEN>&access_token=<APP_ID>|<APP_SECRET>"
# → data.scopes، data.expires_at، data.is_valid
```
- **میان‌بر تست سریع:** <https://developers.facebook.com/tools/explorer/> →
  انتخاب App → `Get Page Access Token` → `users/me/accounts`. توکنش فقط ۱–۲ ساعت اعتبار دارد
  (برای تست خوب است، برای خودکارسازی نه).

---

## ۴. کجا توکن را بگذاری (مهم‌ترین بخش امنیتی)

### ❌ هرگز
- در چت با من ننویس.
- در فایل‌های مخزن کامیت نکن (`.gitignore` پوشش `.env` را دارد، ولی کافی نیست).
- در دیتابیس وردپرس یا جدول عمومی Supabase نگذار.

### ✅ بله — GitHub repository secret
مسیر: <https://github.com/sarzaminaryan-arch/S.A.1/settings/secrets/actions> →
`New repository secret`

| نام secret | اجباری | مقدار |
|---|---|---|
| `IG_ACCESS_TOKEN` | ✅ | توکن بلندمدت (A6 یا B7) |
| `IG_USER_ID` | ✅ | عدد `user_id` (A5) یا `instagram_business_account.id` (B8) |
| `IG_API_MODE` | — | `instagram` (مسیر A) یا `facebook` (مسیر B) — پیش‌فرض `facebook` |
| `IG_APP_ID` | — | برای `/debug_token` و فهرست دقیق permission ها |
| `IG_APP_SECRET` | — | همان |
| `SUPABASE_URL` | — | `https://yesseutgyatmxsaswghb.supabase.co` |
| `SUPABASE_SERVICE_ROLE_KEY` | — | برای sync خودکار داده + شمارشگر ۲۴ ساعتهٔ انتشار |

یا با CLI از ترمینال خودت (توکن در تاریخ shell نمی‌ماند اگر با `--stdin` بزنی):
```bash
gh secret set IG_ACCESS_TOKEN     # then paste, then Ctrl-D / Enter
gh secret set IG_USER_ID --body "17841400000000000"
gh secret set IG_API_MODE  --body "instagram"
```

### 🔁 یادآوری انقضا
توکن **۶۰ روز** اعتبار دارد. یک یادآور بگذار روی روز ۵۰.
هر وقت من در `check` خطای `code 190` دیدم، یعنی توکن مرده و باید A6/B7 دوباره اجرا شود.

---

## ۵. ترتیب اجرا — از اتصال تا انتشار

همهٔ دستورات از طریق workflow `ig-ops` اجرا می‌شوند:
`Actions` → `ig-ops` → `Run workflow` → ورودی‌ها را پر کن.
**یا فقط به من بگو «اجرا کن» — خودم با `gh workflow run` صداش می‌زنم و artifact را می‌خوانم.**

| # | command | ورودی‌ها | چه می‌دهد | نوشتن در اینستاگرام؟ |
|---:|---|---|---|---|
| 1 | `check` | `mode` | اتصال + فهرست permission ها + چه metric هایی هست/نیست | ❌ فقط خواندن |
| 2 | `pull` | `days=90` | ۹۰ روز media + insights + دموگرافی → `data/ig/raw.json` | ❌ فقط خواندن |
| 3 | `analyze` | — | ER، رشد، فرمت برنده، روز/ساعت، top10/bottom10، هشتگ، دموگرافی → گزارش مارک‌داون | ❌ |
| 4 | `calendar` | `days=30` | تقویم ۳۰ روزه (موضوع، فرمت، کپشن، هشتگ، ساعت) → `data/ig/calendar.{json,md}` | ❌ |
| 5 | `publish` | `day_index=N`, `approve=APPROVE` | **یک** پست: container → status → `media_publish` | ✅ با تأیید تو |
| 6 | `comments` | `media_id` یا `recent`, `category`, `approve=APPROVE` | دسته‌بندی کامنت + پیش‌نویس پاسخ (پیش‌فرض فقط خواندن) | ✅ فقط با `APPROVE` |
| 7 | `weekly` | `days=21` | گزارش هفتهٔ جاری در برابر هفتهٔ قبل | ❌ |

سدهای امنیتی که از قبل ساخته شده:
- بدون `approve=APPROVE` دستور `publish`/`comments` **قبل از هر فراخوانی نوشتنی** متوقف می‌شود
  (exit code 2 و فقط پیش‌نمایش).
- سقف **۱۰۰ پست در ۲۴ ساعت** از جدول `ig_tasks` می‌آید (نه از لاگ محلی)، پس بین اجراها گم نمی‌شود.
- هر انتشار/خطا در `ig_tasks` ثبت می‌شود.
- هیچ حذف پست/کامنت یا تغییر تنظیمات حسابی در این ابزارها وجود ندارد.

---

## ۶. permission ها — اگر نبود چه کار کنی

| permission (مسیر A) | permission (مسیر B) | چه باز می‌کند | اگر نبود |
|---|---|---|---|
| `instagram_business_basic` | `instagram_basic` + `pages_show_list` + `pages_read_engagement` | profile، فهرست media | دوباره authorize کن با scope کامل |
| `instagram_business_manage_insights` | `instagram_manage_insights` | account + media insights | `reach`/`views` برنمی‌گردد → ER محاسبه نمی‌شود |
| `instagram_business_content_publish` | `instagram_content_publish` | container + `media_publish` | انتشار ناممکن (کد 200) |
| `instagram_business_manage_comments` | `instagram_manage_comments` | خواندن/پاسخ/پنهان‌کردن کامنت | triage ناممکن |

اگر `check` گفت «missing»، راه‌حل همیشه یکی از این دو است:
1. scope را در لینک A4/B5 اضافه کن و دوباره authorize → توکن جدید بگیر.
2. اگر App در حالت Development است و کاربری role روی App ندارد →
   `App roles` → آن کاربر را `Admin` یا `Tester` کن.

---

## ۷. خطاهای پرتکرار و معنی‌شان

| کد | معنی | راه‌حل |
|---:|---|---|
| `190` | توکن نامعتبر/منقضی | A6/B7 را دوباره بزن؛ secret را جایگزین کن |
| `10` / `100` | پارامتر یا metric اشتباه | metric مربوط به آن نوع media نیست (مثلاً Story لایک/کامنت/سیو ندارد) |
| `200` / `12` | permission ندارد یا مالک نیستی | authorize دوباره با scope کامل |
| `4` / `17` / `32` / `613` | rate limit | خودکار backoff می‌زنیم؛ پنجره را کوچک‌تر کن |
| `368` | مسدودی موقت (تشخیص اتوماسیون) | انتشار را چند روز متوقف کن |
| `9007` | تعداد فراخوانی زیاد | صبر کن، دسته‌ها را کوچک‌تر کن |
| `404` | آبجکت پیدا نشد | `IG_USER_ID` یا media id اشتباه است |
| `10` روی Story | Story با کمتر از ۵ بازدید | Story های کم‌بازدید insight ندارند |

`ig_api.py` همهٔ این‌ها را به یک `GraphError` نرمال تبدیل می‌کند + `hint` فارسی/انگلیسی می‌دهد.

---

## ۸. چیزهایی که از قبل می‌دانیم و «ساز» نمی‌شویم

| مورد | واقعیت |
|---|---|
| `impressions` | برای media ساخته‌شده بعد از **۲۰۲۴-۰۷-۰۲** منسوخ است و خطا می‌دهد → از `views` استفاده می‌کنیم. ستون `impressions` در جدول می‌ماند و `NULL` می‌خورد مگر API هنوز مقدار بدهد. |
| insights هر اسلاید کاروسل | وجود ندارد — فقط خود آلبوم. تحلیل «کدام اسلاید بهتر بود» ممکن نیست. |
| دموگرافی (سن/جنسیت/شهر/کشور) | `follower_demographics` فقط با **۱۰۰+ فالوور** و حداکثر **۴۵ ورودی برتر**. اگر برنگردد، در گزارش می‌نویسیم «در دسترس نیست». |
| تأخیر داده | تا **۴۸ ساعت**. دو روز آخر در گزارش هفتگی حذف می‌شود. |
| پنجرهٔ درخواست | حداکثر **۹۰ روز** در هر فراخوانی → `pull_insights.py` خودکار تکه‌تکه می‌کند (۸۰ روز). |
| ماندگاری داده | ۲ سال. |
| Story | insight فقط ۲۴ ساعت بعد از انقضا؛ کمتر از ۵ بازدید → خطا. |
| جست‌وجوی هشتگ | فقط مسیر B. در مسیر A از هشتگ خودِ کپشن‌ها استفاده می‌کنیم. |
| انتشار | سقف ۱۰۰ پست/۲۴ ساعت (قانون تو) — هر اجرا فقط **یک** پست. |

---

## ۹. چک‌لیست تحویل به من

وقتی این ۵ مورد را دادی، من بلافاصله `check → pull → analyze → گزارش` را اجرا می‌کنم:

1. [ ] **مسیر انتخابی:** A (Instagram Login) یا B (Facebook Login)
2. [ ] **`IG_USER_ID`:** عدد `user_id` (در A5) یا `instagram_business_account.id` (در B8)
3. [ ] **تأیید secrets:** «secret ها را در GitHub گذاشتم» (نام‌ها را بنویس)
4. [ ] **تأیید ساخت جدول‌های Supabase:** «approved» — SQL آماده در
      `tools/ig-ops/sql/001_ig_tables.sql` (چهار جدول: `ig_posts`، `ig_daily_stats`،
      `ig_tasks`، `ig_calendar` + ایندکس + RLS). با کانکتور Supabase اجراش می‌کنم.
5. [ ] **تأیید برند:** `tools/ig-ops/brand.json` را از
      `tools/instagram/RULES.md` پر کرده‌ام (نیش، مخاطب، لحن «آیا می‌دانستید؟»،
      کپشن فارسی، منبع فقط `sarzaminaryan.ir`، فهرست ممنوعه‌ها).
      اگر چیزی عوض شده، بگو.

---

## ۱۰. اگر نخواهی از GitHub استفاده کنی (اجرای محلی)

```bash
cd S.A.1
export IG_ACCESS_TOKEN='<توکن بلندمدت>'
export IG_USER_ID='17841400000000000'
export IG_API_MODE='instagram'          # یا facebook

python3 tools/ig-ops/check_access.py --json /tmp/check.json
python3 tools/ig-ops/pull_insights.py --days 90 --out /tmp/raw.json --emit-sql /tmp/upsert.sql
python3 tools/ig-ops/analyze.py --in /tmp/raw.json --out /tmp/analysis.md --json-out /tmp/analysis.json
python3 tools/ig-ops/content_calendar.py --analysis /tmp/analysis.json --days 30
```

- `.env` در `.gitignore` است؛ توکن را فقط در متغیر محیطی یا `--token-file` بده.
- هیچ اسکریپتی توکن را چاپ، لاگ یا فایل نمی‌کند (`ig_api.redact()` هم هر URL حاوی
  `access_token=` را قبل از چاپ پاک می‌کند).
- تست‌های بدون اینترنت: `python3 tools/ig-ops/tests/test_analyze.py` → ۱۶ تست، همه سبز.

---

## ۱۱. نقشهٔ فایل‌ها

```
tools/ig-ops/
├── ig_api.py              کلاینت Graph API — retry/backoff، rate limit، redact توکن
├── check_access.py        گام ۲ و ۳: تست اتصال + ممیزی permission ها
├── pull_insights.py       کشش ۹۰ روز media + insights + دموگرافی
├── analyze.py             ER، رشد، فرمت/روز/ساعت برنده، top10، هشتگ، دموگرافی، گزارش
├── weekly.py              گزارش هفتهٔ جاری در برابر هفتهٔ قبل
├── content_calendar.py    تقویم ۳۰ روزه از بانک موضوعات + نتیجهٔ تحلیل
├── publish.py             container → status → media_publish ( gated با --approve )
├── comments.py            فراخوانی/دسته‌بندی/پیش‌نویس پاسخ ( gated با --approve )
├── supabase_sync.py       upsert در ig_posts / ig_daily_stats / ig_tasks
├── brand.json             لحن و قوانین برند (از tools/instagram/RULES.md)
├── sql/001_ig_tables.sql  ساخت جدول‌های Supabase
└── tests/test_analyze.py  ۱۶ تست بدون اینترنت

.github/workflows/ig-ops.yml   اجراکنندهٔ همهٔ دستورات در رانر گیت‌هاب
docs/ig-ops/SETUP-STEP-BY-STEP.md   همین سند
```

# OpenRouter — دسترسی به صدها مدل با یک کلید (`tools/openrouter`)

**چه چیزی اضافه شد:** کلاینت رسمی OpenRouter (`openrouter` — همان `@openrouter/sdk`) با
یک درخواست کامل و آزمایش‌شده، خواندن کلید از محیط، خطاهای خوانا و آزمون آفلاین.
مستندات رسمی: [quickstart](https://openrouter.ai/docs/quickstart) · فهرست مدل‌ها:
[openrouter.ai/models](https://openrouter.ai/models).

## Quick start (English)

```sh
# 1) key: https://openrouter.ai/keys — put it in .env, never in git or chat
printf 'OPENROUTER_API_KEY=%s\n' 'sk-or-v1-...' >> .env

# 2) install the official SDK
python3 -m pip install -r tools/openrouter/requirements.txt

# 3) one real request end to end
python3 tools/openrouter/sa_openrouter.py check
python3 tools/openrouter/sa_openrouter.py ask "یک جملهٔ کوتاه دربارهٔ ریوش بنویس"
python3 tools/openrouter/sa_openrouter.py models --query claude --limit 10

# 4) offline self-test (fake local server, no key needed, no network)
python3 tools/openrouter/test_sa_openrouter.py
```

Exit codes: `0` success, `3` configuration problem (no key / bad prompt),
`4` OpenRouter request failed (message explains 401/402/404/429/5xx).

---

## ۱. کلید (یک‌بار، حدود ۱ دقیقه)

1. برو به <https://openrouter.ai/keys> و **Create Key** را بزن.
2. کلید را فقط در `.env` ریشهٔ مخزن بگذار (این فایل در `.gitignore` است):

   ```sh
   cp .env.example .env        # اگر .env نداری
   # بعد در .env:  OPENROUTER_API_KEY=sk-or-v1-...
   ```

3. کلید را **هرگز** در چت، در کد، در کامیت، در شیت یا در مستندات نگذار. ابزار فقط
   `OPENROUTER_API_KEY` را از محیط یا `.env` می‌خواند و در خروجی هم آن را ماسک می‌کند
   (`sk-or-…bced`).

## ۲. نصب

```sh
python3 -m pip install -r tools/openrouter/requirements.txt
# یا: python3 -m pip install '.[openrouter]'
```

SDK رسمی به `https://openrouter.ai/api/v1` وصل می‌شود؛ نیازی به تنظیم آدرس نیست.
اگر روزی مسیر EU یا یک درگاه واسط لازم شد: `OPENROUTER_BASE_URL=https://eu.openrouter.ai/api/v1`.

## ۳. اجرا

```sh
# آزمون ارزان کل مسیر (کلید + شبکه + اسلاگ مدل)
python3 tools/openrouter/sa_openrouter.py check

# یک پرسش؛ خروجی متن روی stdout و آمار روی stderr
python3 tools/openrouter/sa_openrouter.py ask "یک جمله دربارهٔ ریوش بنویس"

# انتخاب مدل با اسلاگ (فهرست کامل: https://openrouter.ai/models)
python3 tools/openrouter/sa_openrouter.py ask --model anthropic/claude-opus-5.5 "…"

# پرامپت سیستمی، سقف توکن، دما، خروجی JSON کامل
python3 tools/openrouter/sa_openrouter.py ask --system "فارسی و کوتاه بنویس" \
  --max-tokens 200 --temperature 0.2 --json "ریوش را در یک جمله معرفی کن"

# پیدا کردن اسلاگ‌ها (بدون حدس زدن)
python3 tools/openrouter/sa_openrouter.py models --query opus --limit 10
```

## ۴. استفاده از کد

```python
import sys
sys.path.insert(0, "tools/openrouter")
from sa_openrouter import ask, chat, OpenRouterRequestError

try:
    answer = ask("سلام", model="anthropic/claude-opus-5.5", max_tokens=200)
    print(answer.text, answer.cost_usd, answer.usage.get("total_tokens"))
except OpenRouterRequestError as exc:          # 401/402/404/429/5xx/شبکه
    print(exc.status_code, exc.retryable, exc)
```

`chat(messages, …)` برای گفتگوی چندنوبتی است (`messages=[{"role": "user", …}, …]`).
هر پاسخ `Answer` است: `text`, `model` (مدل واقعی که پاسخ داد), `requested_model`,
`usage`, `cost_usd`, `latency_ms`, `finish_reason`, `response_id`.

## ۵. متغیرهای محیط

| نام | پیش‌فرض | کار |
|---|---|---|
| `OPENROUTER_API_KEY` | — (اجباری) | کلید؛ فقط از محیط یا `.env` |
| `OPENROUTER_MODEL` | `anthropic/claude-opus-5.5` | اسلاگ پیش‌فرض |
| `OPENROUTER_BASE_URL` | `https://openrouter.ai/api/v1` | مسیر EU / درگاه واسط / سرور آزمایشی |
| `OPENROUTER_TIMEOUT_MS` | `120000` | سقف زمان هر درخواست |
| `OPENROUTER_MAX_RETRIES` | `2` | تلاش دوباره فقط برای خطاهای گذرا (429/5xx/timeout) |

## ۶. خطاها — چه می‌بینی و چه کن

| وضعیت | پیام ابزار | کار |
|---|---|---|
| کلید نبود | `OPENROUTER_API_KEY is not set…` (کد خروج ۳) | کلید بساز: <https://openrouter.ai/keys> |
| 401 | کلید رد شد | کلید تازه بساز و در `.env` عوض کن |
| 402 | اعتبار حساب تمام شده است | <https://openrouter.ai/credits> |
| 404 | اسلاگ مدل نیست | `models --query …` یا <https://openrouter.ai/models> |
| 429 | محدودیت نرخ | چند ثانیه صبر؛ ابزار خودش تا ۲ بار تلاش می‌کند |
| 5xx | خطای OpenRouter/ارائه‌دهنده | تلاش دوبارهٔ خودکار؛ اگر ادامه داشت اسلاگ دیگر |
| شبکه/timeout | `Could not reach OpenRouter` / `timed out` | شبکه یا `OPENROUTER_TIMEOUT_MS` |

خطاهای 401/402/404 هیچ‌وقت بی‌دلیل تکرار نمی‌شوند؛ فقط خطاهای گذرا تلاش دوباره دارند
و تعدادش با `--max-retries` محدود است.

## ۷. تست آفلاین (بدون کلید، بدون شبکه)

```sh
python3 tools/openrouter/test_sa_openrouter.py     # ۲۱ تست
python3 -m pytest -q tools/openrouter/test_sa_openrouter.py
```

تست‌ها یک سرور قلابی محلی بالا می‌آورند و همهٔ حالت‌ها را می‌سنجند: نبود کلید،
`.env`، تقدم محیط بر `.env`، پاسخ درست، 401/402/404/429/503، تلاش دوبارهٔ محدود،
پیام خالی، فهرست مدل‌ها، ماسک‌شدن کلید و اینکه کلید در خروجی/فایل نوشته نمی‌شود.
همین تست در Build gates هم اجرا می‌شود (`OpenRouter client (offline fake-server test)`).

## ۸. هزینه

هر پاسخ، `cost_usd` و شمار توکن را برمی‌گرداند (از فیلد `usage` خود OpenRouter).
مدل پیش‌فرض `anthropic/claude-opus-5.5` گران است؛ برای کارهای تکراری یا آزمون،
اسلاگ ارزان‌تر از <https://openrouter.ai/models> انتخاب و با `--model` بده.

## ۹. وضعیت

- سیم‌کشی و همهٔ مسیرهای خطا با سرور قلابی آزمایش شده‌اند.
- **درخواست واقعی به OpenRouter تا وقتی کلید در `.env` نباشد اجرا نشده است**؛
  پس از گذاشتن کلید، `check` را بزن (کم‌هزینه‌ترین آزمون سرتاسری).

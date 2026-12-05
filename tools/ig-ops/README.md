# `tools/ig-ops` — عملیات و تحلیل اینستاگرام سرزمین آریان

فقط **Instagram Graph API رسمی**. بدون اسکرپینگ، بدون کتابخانهٔ غیررسمی، بدون ربات انبوه‌گیری/لایک/DM.
فقط stdlib پایتون ۳.۱۱ — بدون نیاز به `pip install`.

> راهنمای کامل اتصال و اجرا: [`docs/ig-ops/SETUP-STEP-BY-STEP.md`](../../docs/ig-ops/SETUP-STEP-BY-STEP.md)

## چرا از طریق GitHub Actions؟

سندباکس این ایجنت مسیر شبکه‌ای به `graph.facebook.com` / `graph.instagram.com` ندارد
(TLS handshake بسته می‌شود). بنابراین فراخوانی‌های زنده در
[`.github/workflows/ig-ops.yml`](../../.github/workflows/ig-ops.yml) اجرا می‌شوند و
نتیجه در Supabase (`yesseutgyatmxsaswghb`) + artifact گیت‌هاب می‌نشیند.

## دستورات

| دستور | کار | نوشتن در IG؟ |
|---|---|---|
| `check_access.py` | تست اتصال + ممیزی permission/metric ها | ❌ |
| `pull_insights.py` | کشش N روز media + insights + دموگرافی | ❌ |
| `analyze.py` | ER، رشد، فرمت/روز/ساعت برنده، top10/bottom10، هشتگ، الگو، گزارش | ❌ |
| `weekly.py` | گزارش هفتهٔ جاری در برابر هفتهٔ قبل | ❌ |
| `content_calendar.py` | تقویم ۳۰ روزه از بانک موضوعات + تحلیل | ❌ |
| `publish.py` | container → status → `media_publish` (یک پست در هر اجرا) | ✅ فقط با `--approve` |
| `comments.py` | دسته‌بندی کامنت + پیش‌نویس پاسخ در لحن برند | ✅ فقط با `--approve` |
| `supabase_sync.py` | upsert در `ig_posts` / `ig_daily_stats` / `ig_tasks` | — |

## قانون‌های سخت (در کد hard-code شده‌اند)

1. **توکن هرگز چاپ/لاگ/ذخیره نمی‌شود.** فقط طولش و `expires_at` از `/debug_token` نشان داده می‌شود.
   `ig_api.redact()` هر `access_token=...` را قبل از چاپ پاک می‌کند.
2. **بدون `--approve` هیچ endpoint نوشتنی صدا زده نمی‌شود** — `publish.py` و `comments.py`
   فقط پیش‌نمایش می‌دهند و با کد ۲ خارج می‌شوند.
3. **سقف ۱۰۰ پست در ۲۴ ساعت** از جدول `ig_tasks` خوانده می‌شود (نه لاگ محلی)، پس بین
   اجراهای CI گم نمی‌شود. هشدار در ۵۰٪.
4. **داده‌ای که API برنمی‌گرداند `NULL` می‌ماند و در گزارش «داده نبود» چاپ می‌شود.**
   هیچ عددی ساز نمی‌شود.
5. **هیچ کنش تخریبی وجود ندارد:** حذف پست، حذف کامنت (به‌جز `hide` با تأیید)،
   یا تغییر تنظیمات حساب در این ابزارها پیاده نشده است.

## فرمول‌ها

```
engagement_rate = (likes + comments + saves + shares) / reach
growth_rate     = (followers_end - followers_start) / followers_start
best hour/day   = میانهٔ ER به وقت مخاطب (پیش‌فرض UTC+3:30 — Iran)
```

`impressions` برای media ساخته‌شده بعد از ۲۰۲۴-۰۷-۰۲ منسوخ است؛ از `views` استفاده می‌شود
و ستون `impressions` فقط وقتی پر می‌شود که API واقعاً مقدار بدهد.

## اجرا محلی

```bash
export IG_ACCESS_TOKEN='...'      # یا --token-file
export IG_USER_ID='17841400000000000'
export IG_API_MODE='instagram'    # یا facebook

python3 tools/ig-ops/check_access.py --json /tmp/check.json
python3 tools/ig-ops/pull_insights.py --days 90 --out /tmp/raw.json --emit-sql /tmp/upsert.sql
python3 tools/ig-ops/analyze.py --in /tmp/raw.json --out /tmp/analysis.md --json-out /tmp/analysis.json
python3 tools/ig-ops/content_calendar.py --analysis /tmp/analysis.json --days 30
python3 tools/ig-ops/tests/test_analyze.py     # ۱۶ تست، بدون اینترنت
```

## ساختار داده (Supabase)

`tools/ig-ops/sql/001_ig_tables.sql` — چهار جدول با RLS فعال و بدون policy
(فقط service role دسترسی دارد):

- `ig_posts` — هر پست + متریک‌ها (`id` کلید اصلی، upsert)
- `ig_daily_stats` — سری روزانه (`date` کلید اصلی)
- `ig_tasks` — ممیزی هر عملیات (`check|pull|analyze|publish|comment_reply|weekly_report`)
- `ig_calendar` — تقویم ۳۰ روزه با `status: draft` تا تأیید مالک

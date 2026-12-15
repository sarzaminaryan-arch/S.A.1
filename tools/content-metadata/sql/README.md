# توابع و viewهای فاز ۲ در Supabase

این پوشه فقط سند است؛ منبع حقیقت خود دیتابیس پروژهٔ `yesseutgyatmxsaswghb` است.

| نام | نوع | نقش |
|---|---|---|
| `cm_config` | جدول | `ingest_open` (on/off) و `ingest_budget` — پنجرهٔ نوشتن موقت |
| `cm_imports` | جدول | دفتر هر ورود داده: فایل، md5، تعداد، وضعیت |
| `cm_posts` | جدول | متن هر مقاله (html + text + hash + word_count) |
| `cm_post_meta` | جدول | yoast/rank title & description |
| `cm_link_targets` | جدول | هر URL یکتا + کد وضعیت HTTP |
| `cm_links` | جدول | لینک‌های درون هر مقاله (داخلی/خارجی) |
| `cm_dup_pairs` | جدول | جفت‌های تکراری/مشابه با method و similarity |
| `cm_ingest_csv` | تابع RPC | دریافت دسته‌ای ردیف‌ها (فقط وقتی `ingest_open='on'`) |
| `cm_ingest_links` | تابع RPC | ثبت لینک‌ها و کدهای وضعیت |
| `cm_ingest_dups` | تابع RPC | ثبت جفت‌های تکراری محاسبه‌شده در پایتون |
| `cm_compute_dups` | تابع RPC | جفت‌های **دقیقاً یکسان** با PostgreSQL + ثبت در `cm_dup_pairs` |
| `cm_compute_dups_trgm` | تابع RPC | جفت‌های با شباهت ≥ آستانه با `pg_trgm` (هم‌رده‌وزن) |
| `cm_auth_secret` | تابع RPC | فقط می‌گوید کلید ingest تنظیم شده یا نه (بدون افشای مقدار) |
| `cm_close_ingest` | تابع RPC | پنجره را می‌بندد و importهای running را complete می‌کند (فقط service_role) |
| `cm_overview` | view | شمارش کلی برای داشبورد |
| `cm_dup_report` | view | جفت‌های تکراری با عنوان و نوع و طول |

## امنیت (تصمیم ۲۰۲۶-۱۲-۱۱)

- RLS روی همهٔ جدول‌ها روشن و **هیچ policy** ندارد ⇒ کلید عمومی (`sb_publishable…`) فقط از طریق تابع `security definer` و فقط در پنجرهٔ `ingest_open='on'` می‌تواند بنویسد.
- نوشتن با کلید عمومی فقط وقتی ممکن است که پنجره باز باشد؛ بودجهٔ `ingest_budget` هم اندازهٔ کل ورود را می‌سنجد.
- توابع محاسبهٔ تکراری فقط می‌خوانند و در `cm_dup_pairs` ثبت می‌کنند؛ `cm_close_ingest` برای anon/authenticated اجرا نمی‌شود.
- کلید `service_role` فقط در Secrets GitHub و فقط برای `cm_close_ingest` استفاده می‌شود (در صورت لزوم).

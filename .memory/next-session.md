# پیام نشست بعدی — فاز ۰-الف رتبه‌بندی (`2.50.8` آمادهٔ نصب) ← فاز `0` (`irangeo/`)

**تاریخ:** ۲۰۲۶-۱۲-۱۷ · **شاخه:** `arena/f8510eb2-s-a-1` · **وضعیت:** `sa-gp-child 2.50.8` ساخته شد (فاز `0-الف`)؛ منتظر نصب دستی دلتا توسط مالک در `wp-admin/admin.php?page=sa-gp-delta`

---

## تصمیم‌های ثبت‌شده (`DEC-20261217-07` و `DEC-20261217-08`)

1. **معماری بدون پلاگین:** کل نقشهٔ راه (`docs/iran-city-ranking/03-ROADMAP.md`) بدون `sz-rank` و روی تک‌صفحهٔ `/rankings/` درون `sa-gp-child` ادامه می‌یابد.
2. **امنیت استقرار قالب:** مسیر `POST /sa-agent/v1/theme-delta` روی Application Passwords ساخته **نمی‌شود** (خطر ارتقای نشت کلید به RCE، برخلاف اصل `DISALLOW_FILE_MODS`). استقرار قالب با `SA_GP_Delta` (SHA-256 دستی) می‌ماند؛ مسیر خودکار استاندارد در صورت فعال‌شدن SSH هاست، `rsync` با کلید محدود `ed25519` روی شاخهٔ `main` است.
3. **سئوی `/rankings/`:** نماهای فیلترشده قابل خزش اما `noindex, follow` (نه `robots.txt`) همراه با canonical `/rankings/`. اسکیمای `Dataset` JSON-LD طبق راهنمای گوگل (ویژهٔ Google Dataset Search) فقط روی نشانی پاک `/rankings/` منتشر می‌شود.
4. **شمارهٔ نسخهٔ `2.50.7` رها شد:** `2.50.8` مستقیم روی `2.50.6` (`main`) ساخته شد و مبنای `2.50.7` هرگز در مخزن کامیت نمی‌شود.

## گام فوری بعدی

1. پس از اعلام مالک مبنی بر نصب `2.50.8` (از دلتای یک‌ضرب `2.50.7→2.50.8` یا پس از Restore از `2.50.6→2.50.8`)، اجرای `wp-agent.yml` روی `main` با کار آمادهٔ `tools/wp-agent/jobs/20261217-r0-verify-2.50.8.json` (`live_write_ack: path-a-direct-publish`).
2. بررسی خروجی پروب: `theme=2.50.8`، حذف ۳ فایل اضافی `2.50.7` (`404`)، جدول تکی ۳۱ استان روی `/rankings/`، وجود `Dataset` JSON-LD فقط روی `/rankings/`، `follow, noindex` خالص روی فیلترها، CSV پاک، و `(۱۳۹۵)` بدون ویرگول در `/province/fars/`.
3. بستن فاز `0-الف` و ورود به **فاز `0` (`irangeo/`)** و سپس فازهای `1` و `3–7` (`docs/iran-city-ranking/03-ROADMAP.md` بدون پلاگین).

## قوانین ثابت (بدون استثنا)

- قالب فعال زنده `sa-gp-child` است، نه `sarzaminaryan-child`.
- `POST /theme-update` روی `sa-gp-child` همیشه `sa_agent_no_updater` می‌دهد — تکرار نشود.
- هیچ فازی بدون تست سبز بسته نمی‌شود؛ سقف انتظار CI = ۳ دقیقه (`wait_run.py` / `timeout 180 gh pr checks`).
- کارهای `wp-agent` فقط روی `refs/heads/main` و پس از سبز شدن `Build gates` (`push`) روی همان SHA (یا جد ≤۵ کامیت با diff محدود به `results/`).

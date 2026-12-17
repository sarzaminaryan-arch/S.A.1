# چک‌لیست سمت میزبان برای `V02` (عدم نمایش رد اجرای PHP و مسیرهای داخلی)

> مرجع: `docs/live-site/audit-2026-12-13/visual/issues.csv` (ردیف `V02`، اولویت `P0`) و `docs/live-site/gp-2.46.3.md`  
> ⚠️ **هشدار محرمانگی:** قاب تصویری `S80` حاوی مسیرهای داخلی سرور است؛ هرگز در مخزن عمومی، Issue یا PR بارگذاری نشود (در مخزن بررسی شد و وجود ندارد).

---

## ۱. وضعیت سمت کد مخزن (بررسی‌شده در ۲۰۲۶-۱۲-۱۶)

- در `wp-content/themes/sarzaminaryan-child/` و `tools/gp-release/files/` **هیچ** فراخوانی `display_errors`، `ini_set`، `error_reporting`، `debug_backtrace` یا `getTrace` وجود ندارد (تضمین دائمی با `tools/gp-release/test_v01_and_build.py` در CI).
- **نکتهٔ مهم در `WP_DEBUG`:** فایل `wp-content/themes/sarzaminaryan-child/inc/city-contrib/includes/class-cc-otp.php` (خط ۱۱) در صورت روشن‌بودن `WP_DEBUG` و خالی‌بودن `cc_sms_endpoint`، شماره تلفن و کد OTP را با `error_log(...)` ثبت می‌کند. بنابراین روی محیط تولید، `WP_DEBUG` باید `false` باشد و مسیر لاگ خطا هرگز نباید از وب در دسترس باشد.
- فایل‌های `wp-config.php` و `.htaccess` در مخزن محافظت‌شده‌اند و تنظیمات نمایش خطای PHP روی **هاست (cPanel / LiteSpeed)** قرار دارد، نه داخل قالب.

---

## ۲. تنظیمات پیشنهادی سمت سرور (با مالک / پس از پشتیبان)

### الف) در `wp-config.php` (فقط روی هاست، پیش از خط `/* That's all, stop editing! */`)
```php
define( 'WP_DEBUG', false );
define( 'WP_DEBUG_DISPLAY', false );
define( 'WP_DEBUG_LOG', '/home/<cpanel-user>/logs/wp-debug.log' ); // بیرون از public_html
@ini_set( 'display_errors', '0' );
```
> اگر به عیب‌یابی موقت نیاز شد، فقط `WP_DEBUG` را موقتاً `true` کنید و `WP_DEBUG_DISPLAY` را **همیشه `false`** نگه دارید؛ پس از بررسی، `WP_DEBUG` را دوباره به `false` برگردانید.

### ب) در cPanel → Select PHP Version / MultiPHP INI Editor
- `display_errors = Off`
- `display_startup_errors = Off`
- `log_errors = On`
- `error_log` → مسیری بیرون از `public_html` (یا محافظت‌شده با دسترسی `640` و مسدود در `.htaccess`).
- `expose_php = Off` (توصیه‌شده).

### پ) اطمینان از عدم دسترسی وب به `debug.log` (اگر قبلاً داخل `wp-content/` بوده)
- بررسی کنید `https://sarzaminaryan.ir/wp-content/debug.log` وضعیت `403` یا `404` برگرداند (در صورت وجود فایل قدیمی، پس از دانلود امن آن را حذف کنید).

---

## ۳. راستی‌آزمایی بدون تغییر داده یا ارسال پیام

1. در **پنجرهٔ ناشناس (مهمان)** و در **حساب مدیر**، برگه‌های اصلی و **پیشخوان ← سرزمین آریان ← ربات تلگرام** را فقط **باز** کنید (**هیچ‌گاه** دکمهٔ ارسال پیام تست یا صف ارسال انبوه را نزنید).
2. در **ابزارها ← سلامت سایت ← اطلاعات ← مدیریت سرور و ثابت‌های وردپرس** تأیید کنید `WP_DEBUG = false` و `WP_DEBUG_DISPLAY = false` و `display_errors = Off` است.
3. پس از ثبت نتیجه توسط مالک، وضعیت `V02` در پروندهٔ ممیزی بسته شود.

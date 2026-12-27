# تحویل پوستهٔ 2.55.11 — سپر ربات‌های `/rankings/` — ۲۷ دسامبر ۲۰۲۶

## وضعیت

- دلتا در Google Drive تحویل شد؛ **منتظر نصب مالک ⏳** (روی سایت زنده آزموده نشده است).
- شاخه: `arena/7b8d1434-s-a-1`، کامیت نسخهٔ قالب: `f1e398c` (با شمارهٔ اولیهٔ 2.55.7؛ هنگام تحویل به 2.55.11 ارتقا یافت — پایین را ببینید).
- مبنای دلتا نسخهٔ **2.55.6** است (`tools/gp-release/baselines/2.55.6.json`). اگر فایل‌های نسخهٔ فعال سایت با این مبنا نخوانند، به‌روزرسان دلتا آن را رد می‌کند و چیزی تغییر نمی‌دهد.

## هشدار برخورد نسخه (مهم)

در پوشهٔ تحویل درایو **دو فایل دیگر هم‌نام** `sa-delta-2.55.6-to-2.55.7.zip` وجود دارد که متعلق به نشست‌های موازی‌اند و **این تغییرات را ندارند**:

| فایل درایو | شناسه | تغییر |
|---|---|---|
| SERP fixes (‏2026-12-26) | `1UB-_Ic38Lb7Oe4TODgZPVC-aT-X-i8cZ` | SHA-256‏ `d07b3132968154f4bb3b827de3b9982fa50c5fc51ff347f9388f0649a3352950` — اصلاحات SERP موبایل |
| Tarin-ha (‏2026-12-25) | `1llXjR6KnqvH4kGxbg_2z37PjojPSS6vh` | MD5‏ `e6c3e6193b71c65ff26e0e39a3368fbc` — افزودن ۱۸۳ نفر به Tarin-ha |

زنجیرهٔ موازی SERP تا 2.55.10 ادامه یافته است (PR ‏#559). برای جلوگیری از نصب فایل اشتباه، این انتشار با شمارهٔ آزاد بعدی **2.55.11** تحویل شد. **فقط ردیف جدول پایین را نصب کنید و همان SHA-256 را وارد کنید.**

## فایل‌ها

پوشهٔ تحویل‌ها: `1ZD_h8UrW1bfmoG41h9eWRHrF7XXgToFz` («رتبه بندی شهرهای ایران»)

| فایل | اندازه | SHA-256 |
|---|---|---|
| [`sa-delta-2.55.6-to-2.55.11.zip`](https://drive.google.com/file/d/1231_F0kKe335TgU1NSUeXkE0Mq2ZLFfH/view) | ۸ فایل، 354,284 B | `7c2888f61d16500d0f209f3c97afa08c792a5eb202fb84a627cea1e163350f21` |
| [`sa-delta-2.55.6-to-2.55.11.zip.sha256`](https://drive.google.com/file/d/18mzZtUrTYolygH6BDoyD6KE4vSguMvaG/view) | 97 B | محتوای فایل: همان SHA-256 بالا + نام فایل |

MD5 دلتا: `bd5897daf527148fdabc773c6b8c9cec` (با `md5Checksum` درایو و حجم فایل تطابق کامل تأیید شد). ZIP کامل `sa-gp-child-2.55.11.zip` (28,844,146 B، SHA-256‏ `9d2d7f0f305545a98650ebe91c966ee9f84d90368c0547787a53794e252bd063`، ۶۰۹ فایل؛ baseline در `tools/gp-release/baselines/2.55.11.json`) فقط محلی ساخته شد و در درایو آپلود نشده است.

محتوای دلتا (۸ فایل): `CHANGELOG.md`، `assets/js/rankings.js`، `functions.php`، `inc/rankings-lfs.php`، `inc/rankings-tourism.php`، `inc/rankings.php`، `inc/seo.php`، `style.css`.

## تغییرات نسخه

- `robots.txt` مجازی (`sa_ai_robots_txt`): بستن `/rankings/?*` برای `User-agent: *` و بازماندن آن برای `Googlebot` و `Bingbot`؛ گروه‌های AI و Sitemap دست‌نخورده، بدون تکرار قانون، رفتار غیرعمومی/افزونهٔ سئو مثل قبل.
- `nofollow` روی لینک‌های پارامتری باقی‌مانده: لینک‌های رتبه، «جدول کامل رتبه‌بندی شهرستان‌ها»، «حذف این انتخاب» (فقط پارامتری)، پیشنهادهای `?lfs=`، لینک‌های آزمونک پارامتری (و هم‌گام‌سازی `rel` در JS آزمونک) و CSV پویای `lfsCardHtml`. آدرس‌های تمیز (`/rankings/`، روش‌شناسی، `/rankings/unemployment`، استان/شهرستان) بدون nofollow ماندند.
- شرح کامل: مدخل 2.55.11 در `wp-content/themes/sarzaminaryan-child/CHANGELOG.md`.

## نصب

1. پشتیبان کامل از پرونده‌ها و پایگاه داده (UpdraftPlus).
2. پیشخوان ← سرزمین آریان ← به‌روزرسانی پوسته؛ نسخهٔ بالای صفحه خوانده شود (باید 2.55.6 باشد؛ اگر نسخهٔ دیگری است این دلتا رد می‌شود).
3. فایل `sa-delta-2.55.6-to-2.55.11.zip` انتخاب و SHA-256 بالا (`7c2888f6…350f21`) وارد شود ← «بررسی و نمایش تغییرات» ← تأیید تا ۱۵ دقیقه.
4. پس از نصب، کش LiteSpeed پاک شود (ارتقای نسخه در `sa_maybe_upgrade` خودش `litespeed_purge_all` را اجرا می‌کند) و نسخهٔ 2.55.11 و robots.txt زنده بررسی شود. بازگشت از همان صفحه ممکن است.

## آزمون‌ها

- اعمال دلتا روی baseline ‏2.55.6: هر ۶۰۹ فایل 2.55.11 از نظر هش و حجم عیناً بازسازی شد.
- `tools/gp-release/test_v01_and_build.py`: بیلد GP با `baselines/2.55.11.json` منطبق (۶۰۹ فایل).
- تست‌های قالب با PHP 8.3 (php-wasm): `test-rankings`، `test-rankings-lfs`، `test-rankings-hub`، `test-ai-visibility`، `test-topics`، `test-index-gate`، `test-seo-coord-archive-fixes` — همه پاس.
- `tools/gp-release/test-delta.py` روی آرشیو قدیمی `sa-gp-child-2.46.8.zip` (در گیت نیست) سوار است و در این محیط قابل اجرا نبود؛ رفتار نصب روی سایت زنده آزموده نشده است.

# دستور کار ایجنت گیت‌هاب (GitHub Agent Task)

## ۱. معرفی پروژه

**کوتاهی مو بانوان (WomenHaircut)** — اپلیکیشن آموزشی آفلاین اندروید با Flutter (MVVM + Riverpod).
این ZIP شامل `lib/`، `assets/`، `test/`، `docs/`، `pubspec.yaml` و Workflow است و **پوشه `android/` ندارد**.

### اعتبارات (متن ثابت — تغییر ممنوع)

> کوتاهی مو بانوان
> توسعه‌دهنده: mohamadrezalak
> تحت نظارت تیم طراحی و توسعه laxpartem
> این اپلیکیشن به درخواست استاد خانم حسن پور نوشته و انجام شده است.

### سیاست مجوز و امضا

- کد و اپ: Proprietary — All Rights Reserved (`LICENSE`)
- محتوای اورجینال: CC BY-NC-ND 4.0 (`LICENSE-CONTENT.md`)
- فونت: SIL OFL 1.1 (`assets/fonts/OFL.txt`)
- پکیج‌ها: `THIRD_PARTY_LICENSES.md`
- امضای اثر: `SIGNATURE.md`؛ امضای فنی اندروید: `docs/SIGNING.md`
- هر فایل Dart با دو خط هدر کپی‌رایت شروع می‌شود و باید همین‌طور بماند.

## ۲. مراحل

1. **استخراج ZIP** در ریشه مخزن (بدون ساخت زیرپوشه اضافه).
2. **تولید پوشه android** بدون بازنویسی فایل‌های پروژه:
   ```bash
   flutter create --platforms=android --org com.laxpartem --project-name womenhaircut .
   git checkout -- lib assets test pubspec.yaml analysis_options.yaml   # اگر چیزی بازنویسی شد
   rm -f test/widget_test.dart                                           # اگر flutter create ساخته بود
   ```
3. **پیکربندی اندروید** با اسکریپت آماده (idempotent):
   ```bash
   python3 tools/configure_android.py
   ```
   این اسکریپت minSdk را ۲۶ می‌کند، نام فارسی «کوتاهی مو بانوان» را در `strings.xml` می‌گذارد، آیکون لانچر می‌سازد، فقط مجوزهای `POST_NOTIFICATIONS` و `RECEIVE_BOOT_COMPLETED` را اضافه می‌کند، desugaring را فعال می‌کند (لازم برای `flutter_local_notifications`) و `signingConfigs.release` را از `android/key.properties` می‌خواند. اگر قالب Gradle نسخه Flutter متفاوت بود، تغییرات را دستی و معادل اعمال کنید.
4. `flutter pub get` — اگر نسخه‌ای پین‌شده حل نشد، **کمترین تغییر ممکن** را بدهید و در PR توضیح دهید.
5. `flutter analyze --no-fatal-infos` و `flutter test` باید بدون خطا باشند.
6. **رفع خطاهای Build بدون حذف هیچ قابلیتی.**
7. ساخت `flutter build apk --debug`، `flutter build apk --release` و `flutter build appbundle --release`.
8. `android/` تولیدشده را کامیت کنید؛ `android/key.properties`، `*.jks` و `*.keystore` هرگز.

## ۳. Workflow — `.github/workflows/android-build.yml`

- راه‌اندازی Java 17 و Flutter 3.24.5
- `pub get`، `analyze`، `test`
- ساخت APK (Debug/Release) و AAB
- ساخت `android/key.properties` از Secrets (فقط در صورت وجود همه چهار مقدار) و امضای Release
- تولید `checksums.txt` (SHA-256) و آپلود Artifact
- اگر Secrets تنظیم نشده باشد Build نمی‌شکند؛ Release با کلید Debug و با هشدار واضح ساخته می‌شود.

نام Secrets (فقط نام؛ مقدار هرگز در مخزن نباشد):

| Secret | کاربرد |
| --- | --- |
| `ANDROID_KEYSTORE_BASE64` | Keystore به‌صورت Base64 |
| `ANDROID_KEYSTORE_PASSWORD` | رمز Keystore |
| `ANDROID_KEY_ALIAS` | نام کلید |
| `ANDROID_KEY_PASSWORD` | رمز کلید |

## ۴. معیارهای پذیرش

- [ ] اپ بدون اینترنت اجرا می‌شود (هیچ درخواست شبکه‌ای وجود ندارد)
- [ ] پنج تب ناوبری کار می‌کند (خانه، کوتاهی مو، بهداشت مو، آرایش و سلامت با دو زیرتب، پیشرفت من)
- [ ] انیمیشن (پخش، توقف، عقب، تکرار، فریم‌به‌فریم، سرعت) و زاویه‌سنج درست اجرا می‌شوند
- [ ] متن «درباره اپ» دقیقاً طبق متن ثابت است و بلوک «مجوز و امضای اثر» جدا زیر آن نمایش داده می‌شود
- [ ] اصطلاحات با قالب «معادل فارسی (English)» در اولین استفاده هر صفحه نمایش داده می‌شوند
- [ ] کارت «نکات کلیدی این بخش» در پایان مراحل، زیردسته‌ها و شاخه‌ها نمایش داده می‌شود
- [ ] ضمیر «من» در هیچ‌یک از متن‌های آموزشی نیست و `content_tone_lint_test` موفق است
- [ ] صفحه مجوزها (`showLicensePage`) کار می‌کند
- [ ] هدر کپی‌رایت در همه فایل‌های Dart هست
- [ ] RTL درست است
- [ ] همه دکمه‌ها حداقل ۴۸dp هستند

## ۵. ممنوعات

- تغییر متن اعتبارات یا مجوزها
- تغییر لحن متن‌ها یا افزودن ضمیر «من»
- حذف منابع یا ادعای «تأیید شده توسط…»
- افزودن SDK تبلیغاتی یا ردیاب
- افزودن دسترسی غیرضروری (اینترنت، مکان و …)
- قرار دادن Keystore یا رمز در مخزن
- تغییر Application ID پس از اولین انتشار

## جمع‌بندی

- ابتدا `android/` را تولید و با `tools/configure_android.py` پیکربندی کنید، سپس analyze و test را اجرا کنید.
- متن اعتبارات، لحن محتوا و مجوزها تغییر نمی‌کنند.
- Build بدون Secrets هم باید موفق شود.
- فقط دو مجوز اندروید (اعلان و راه‌اندازی مجدد) مجاز است.

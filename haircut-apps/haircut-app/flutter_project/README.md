# کوتاهی مو بانوان (WomenHaircut)

اپلیکیشن اندروید آموزشی و **کاملاً آفلاین** برای یادگیری کوتاهی، بهداشت، آرایش و سلامت مو؛ با تصاویر گرافیکی اورجینال، انیمیشن مرحله‌ای، زاویه‌سنج تعاملی، واژه‌نامه و پیگیری پیشرفت.

## اعتبارات (متن ثابت — بدون تغییر)

> کوتاهی مو بانوان
> توسعه‌دهنده: mohamadrezalak
> تحت نظارت تیم طراحی و توسعه laxpartem
> این اپلیکیشن به درخواست استاد خانم حسن پور نوشته و انجام شده است.

## سیاست مجوز و امضا

| لایه | مجوز | فایل |
| --- | --- | --- |
| کد منبع و اپ | Proprietary — All Rights Reserved (mohamadrezalak و laxpartem) | `LICENSE` |
| محتوای اورجینال (متن، SVG، Lottie) | CC BY-NC-ND 4.0 | `LICENSE-CONTENT.md` |
| فونت Vazirmatn | SIL OFL 1.1 | `assets/fonts/OFL.txt` |
| پکیج‌های Dart/Flutter | مجوز اختصاصی هر پکیج | `THIRD_PARTY_LICENSES.md` + `showLicensePage` |

- استفاده شخصی و آموزشی کاربران از اپ آزاد است. تکثیر، تغییر، انتشار مجدد و فروش نسخه‌های مشتق‌شده بدون اجازه کتبی مالکان ممنوع است.
- در صورت نیاز، مالکان می‌توانند مجوز کد را با MIT یا Apache-2.0 جایگزین کنند (فقط با تصمیم صریح مالکان).
- متن‌های حقوقی از قالب‌های استاندارد گرفته شده‌اند و جعل نشده‌اند؛ **بازبینی حقوقی نهایی بر عهده مالکان است.**
- امضای اثر: `SIGNATURE.md`؛ امضای فنی انتشار اندروید: `docs/SIGNING.md`. هیچ Keystore یا رمزی در مخزن وجود ندارد.

## فرض‌های پروژه

- Application ID: `com.laxpartem.womenhaircut` (پس از اولین انتشار تغییر نکند)
- سال کپی‌رایت: ۲۰۲۶
- Flutter 3.24.5 (Dart ≥ 3.5)؛ نسخه همه پکیج‌ها در `pubspec.yaml` پین شده است. اولین `flutter pub get` باید روی ماشین ایجنت تأیید شود.
- فونت Vazirmatn به‌صورت لوکال در `assets/fonts` است.
- منطقه زمانی یادآورها: `Asia/Tehran` (در `lib/data/notification_service.dart` قابل تغییر).

## ساختار

```
lib/        core · data · domain · presentation · widgets · l10n
assets/     content (JSON) · images (SVG) · animations (Lottie) · fonts
test/       filter فارسی · زاویه‌سنج · پیشرفت · قالب اصطلاحات · تست لحن
docs/       architecture · content_schema · wireframes · roadmap · SIGNING
tools/      generate_svgs.py · configure_android.py
.github/    workflows/android-build.yml
```

پوشه `android/` عمداً در ZIP نیست؛ ایجنت آن را تولید و با `tools/configure_android.py` پیکربندی می‌کند (جزئیات: `GITHUB_AGENT_TASK.md`).

## نحوه اجرا

```bash
flutter create --platforms=android --org com.laxpartem --project-name womenhaircut .
# lib/، assets/، test/ و pubspec.yaml را بازنویسی نکنید (در صورت نیاز با git checkout برگردانید)
python3 tools/configure_android.py
flutter pub get
flutter analyze --no-fatal-infos
flutter test
flutter run            # یا: flutter build apk --release
```

## ویژگی‌ها

- چهار شاخه: کوتاهی مو، بهداشت مو، آرایش و استایلینگ، سلامت مو
- ۷ مرحله کامل در کوتاهی مو و ۳ مرحله کامل در هر شاخه دیگر؛ بقیه `needs_review` یا `draft`
- کارت «نکات کلیدی این بخش» در پایان هر مرحله، زیردسته و شاخه + دکمه «مرور کردم»
- فیلتر فارسی: ارقام فارسی، ی/ک فارسی، نیم‌فاصله، قالب «معادل فارسی (English)» در اولین استفاده هر صفحه
- انیمیشن با پخش، توقف، عقب‌رفتن، تکرار، فریم‌به‌فریم و تغییر سرعت
- زاویه‌سنج با Snap به ۰، ۴۵، ۹۰ و ۱۳۵ درجه (آستانه قابل تنظیم)
- حالت تاریک، اندازه فونت، یادآور محلی، بدون تبلیغ و ردیاب، بدون مجوز اینترنت

## سلب مسئولیت

محتوای این اپ آموزشی است و جایگزین مشاوره پزشک یا متخصص نیست.

## جمع‌بندی

- پروژه آفلاین است و فقط به دو مجوز اعلان و راه‌اندازی مجدد یادآور نیاز دارد.
- متن «درباره اپ» و اعتبارات ثابت است و نباید تغییر کند.
- محتوا بازنویسی‌شده است؛ پیش از انتشار نهایی، `CONTENT_REVIEW.md` را با متخصص مرور کنید.
- Keystore و رمزها هرگز وارد مخزن نمی‌شوند.

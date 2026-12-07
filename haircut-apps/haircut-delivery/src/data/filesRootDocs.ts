import type { FileEntry } from "./types";

export const rootDocs: FileEntry[] = [
  {
    path: "README.md",
    lang: "markdown",
    content: `# کوتاهی مو بانوان — WomenHaircut

اپلیکیشن آموزشی اندروید برای بانوان: کوتاهی مو، بهداشت مو، آرایش و استایلینگ و سلامت مو —
مرحله‌به‌مرحله، با تصویر تشریحی، انیمیشن و ابزار زاویه‌سنج تعاملی. کاملاً آفلاین.

- نام فارسی: کوتاهی مو بانوان
- نام فنی / شناسه: WomenHaircut
- Application ID (پیشنهادی): com.laxpartem.womenhaircut
- نسخه: 1.0.0+1
- پلتفرم: Android 8.0 (API 26) به بالا، Flutter Stable
- معماری: MVVM + Riverpod، دیتابیس محلی Hive، اعلان محلی flutter_local_notifications
- زبان رابط: فارسی با جهت RTL

## اعتبارات (متن ثابت — بدون تغییر)

    کوتاهی مو بانوان
    توسعه‌دهنده: mohamadrezalak
    تحت نظارت تیم طراحی و توسعه laxpartem
    این اپلیکیشن به درخواست خانم حسن پور تهیه شده است.

همین اطلاعات در README.md، pubspec.yaml (description و maintainer)، صفحه Splash،
LICENSE، NOTICE، CREDITS.md، SIGNATURE.md و متادیتای اندروید (strings.xml) درج شده است.

## پیش‌نیازها

- Flutter Stable (نسخهٔ مطابق با channel stable)
- JDK 17
- Android SDK با minSdk 26
- دسترسی به خط فرمان برای flutter create

## اجرا

    flutter create --platforms=android --org com.laxpartem --project-name womenhaircut .
    flutter pub get
    flutter analyze
    flutter test
    flutter run

نکته: دستور بالا فقط پوشه android/ (و در صورت نیاز ios/) را تولید می‌کند و
lib/ ، assets/ و pubspec.yaml را بازنویسی نمی‌کند.

## ساختار مخزن

    lib/
      main.dart، app.dart
      core/      theme، constants، persian_text_filter، rtl utils
      data/      models، local (Hive)، repositories، content loader
      domain/    entities، usecases
      presentation/  home، branch، step_detail، angle_tool، progress، settings،
                     about، glossary، sources، licenses
      widgets/   scissors_painter، angle_arc_painter، animation_controls، key_points_card
    assets/
      content/   hair_cutting.json، hair_hygiene.json، hair_styling.json،
                 hair_health.json، glossary.json، sources.json
      images/    SVG به تفکیک شاخه
      animations/ Lottie JSON
      fonts/     Vazirmatn + OFL.txt
    test/        واحد: فیلتر فارسی، زاویه‌سنج، اندازه‌گیری پیشرفت، قالب اصطلاحات، Content Tone Lint
    docs/        architecture، content_schema، wireframes، roadmap، SIGNING

## سیاست مجوز (چندلایه)

1. کد منبع و اپ: مجوز اختصاصی «همه حقوق محفوظ» (Proprietary — All Rights Reserved).
   مالکان حق نشر: mohamadrezalak و تیم laxpartem.
   استفاده شخصی و آموزشی کاربران از اپ آزاد است؛ تکثیر، تغییر، انتشار مجدد و فروش
   نسخه‌های مشتق‌شده بدون اجازه کتبی مالکان ممنوع است. متن کامل در فایل LICENSE.
   یادداشت: در صورت نیاز، مالکان می‌توانند این مجوز را با MIT یا Apache-2.0 جایگزین کنند.
2. محتوای اورجینال (متن‌های آموزشی، تصاویر SVG، انیمیشن‌ها): CC BY-NC-ND 4.0 —
   متن در LICENSE-CONTENT.md و مرجع رسمی در همان فایل آمده است.
3. فونت Vazirmatn: SIL Open Font License 1.1 — فایل اصلی در assets/fonts/OFL.txt.
4. پکیج‌های Flutter/Dart: هر کدام با مجوز خودشان — THIRD_PARTY_LICENSES.md
   و نمایش خودکار از طریق showLicensePage در «تنظیمات ← درباره اپ ← مجوزها».
5. منابع و برندها: نام‌هایی مثل Milady، Pivot Point، Vidal Sassoon، Wella و L'Oréal
   متعلق به صاحبان آن‌هاست و فقط به‌عنوان منبع ذکر می‌شوند؛ هیچ وابستگی یا تأییدیه‌ای را القا نمی‌کند.

نکتهٔ حقوقی: متن حقوقی این پروژه از متن‌های استاندارد و شناخته‌شده استفاده کرده و
بازبینی حقوقی نهایی بر عهده مالکان است.

## کیفیت محتوا

- هر مرحله فیلدهای sources و status (ready | needs_review | draft) دارد.
- موارد نیازمند بازبینی متخصص در CONTENT_REVIEW.md فهرست شده‌اند.
- در متن‌ها ادعای «تأیید شده توسط…» نیامده است.
- در شاخهٔ سلامت مو هیچ تجویز دارویی یا درمانی وجود ندارد و کاربر به پزشک ارجاع داده می‌شود.

## جمع‌بندی

- بستهٔ کامل شامل کد، محتوا، تست، مستندات و Workflow انتشار است.
- پوشه android/ با دستور flutter create توسط ایجنت تولید می‌شود.
- هیچ Keystore، رمز یا کلیدی در مخزن نیست.
- متن اعتبارات و سیاست مجوز ثابت است و نباید تغییر کند.
`,
  },
  {
    path: "GITHUB_AGENT_TASK.md",
    lang: "markdown",
    content: `# دستور کار ایجنت گیت‌هاب — WomenHaircut

این سند خطاب به ایجنت مخزن (GitHub Agent / Copilot coding agent) نوشته شده است.
هدف: تبدیل محتوای این ZIP به پروژهٔ اندروید قابل Build (APK/AAB) بدون سؤال اضافه.

## ۱. معرفی، اعتبارات و مجوز

- نام اپ: «کوتاهی مو بانوان» — شناسه فنی WomenHaircut — Application ID: com.laxpartem.womenhaircut
- توسعه‌دهنده: mohamadrezalak — تحت نظارت تیم laxpartem — درخواست‌دهنده: خانم حسن پور
- متن ثابت «درباره اپ» را بدون هیچ تغییری در lib/presentation/about/about_screen.dart قرار بده.
- سیاست مجوز را از README.md و LICENSE پیروی کن؛ مجوزها را تغییر نده.

## ۲. مراحل اجرا

1. فایل‌های ZIP را در ریشهٔ مخزن استخراج کن (رونویسی روی فایل‌های موجودِ lib/، assets/، test/، docs/ ممنوع است).
2. پوشهٔ android/ را دستی و ناقص نساز. اجرا کن:

       flutter create --platforms=android --org com.laxpartem --project-name womenhaircut .

   این دستور android/ را می‌سازد و lib/، assets/ و pubspec.yaml را بازنویسی نمی‌کند.
3. flutter pub get
4. flutter analyze — خطاهای analyzer را رفع کن بدون حذف قابلیت‌ها.
5. flutter test — همهٔ تست‌ها باید سبز باشند، به‌ویژه test/content_tone_lint_test.dart.
6. در android/app/build.gradle:
   - minSdk 26 و targetSdk مطابق با Flutter stable
   - applicationId com.laxpartem.womenhaircut
   - از key.properties برای signingConfigs.release استفاده کن (طبق docs/SIGNING.md)
7. در android/app/src/main/AndroidManifest.xml:
   - نام اپ فارسی از @string/app_name (android/app/src/main/res/values/strings.xml)
   - مجوز POST_NOTIFICATIONS برای اعلان‌های محلی
   - هیچ دسترسی اضافه‌ای (INTERNET، ACCESS_FINE_LOCATION و…) اضافه نکن
8. آیکون اپ را از assets/images/app_icon.png با flutter_launcher_icons پیکربندی کن.
9. در صورت خطای Build، مشکل را رفع کن؛ قابلیت‌ها را حذف نکن.
10. خروجی بساز:

       flutter build apk --debug
       flutter build apk --release
       flutter build appbundle --release

## ۳. Workflow

فایل .github/workflows/android-build.yml از قبل موجود است و شامل:

- نصب JDK 17 و Flutter stable
- flutter pub get، flutter analyze، flutter test
- ساخت key.properties از GitHub Secrets (در صورت وجود) و امضای Release
- flutter build apk و flutter build appbundle
- تولید checksums.txt با SHA-256 همهٔ خروجی‌ها
- آپلود Artifact (شامل APK، AAB و checksums.txt)

نام Secrets ها (مقدار واقعی هرگز در مخزن نباشد):

- ANDROID_KEYSTORE_BASE64
- ANDROID_KEYSTORE_PASSWORD
- ANDROID_KEY_ALIAS
- ANDROID_KEY_PASSWORD

اگر Secrets تنظیم نشده باشد، Build نباید خراب شود؛ نسخهٔ Debug یا Unsigned با یک
هشدار واضح در لاگ ساخته شود.

## ۴. معیارهای پذیرش

- [ ] اپ بدون اینترنت اجرا می‌شود (content از assets بارگذاری می‌شود).
- [ ] پنج تب ناوبری کار می‌کند: خانه، کوتاهی مو، بهداشت مو، آرایش و سلامت مو (دو زیرتب)، پیشرفت من.
- [ ] انیمیشن مرحله‌ای و زاویه‌سنج تعاملی درست اجرا می‌شوند (Snap به ۰، ۴۵، ۹۰، ۱۳۵ درجه).
- [ ] متن «درباره اپ» دقیقاً طبق بخش اعتبارات است و بلوک «مجوز و امضای اثر» زیر آن نمایش داده می‌شود.
- [ ] اصطلاحات با قالب «معادل فارسی (English)» نمایش داده می‌شوند و تکرار دوم فقط فارسی است.
- [ ] کارت «نکات کلیدی این بخش» در پایان هر مرحله، زیردسته و شاخه با دکمهٔ «مرور کردم» دیده می‌شود.
- [ ] ضمیر «من» در هیچ‌یک از متن‌های آموزشی نیست و تست content_tone_lint موفق است.
- [ ] صفحهٔ مجوزها با showLicensePage کار می‌کند.
- [ ] هدر کپی‌رایت در همهٔ فایل‌های Dart وجود دارد.
- [ ] RTL درست است و ارقام فارسی نمایش داده می‌شوند.
- [ ] همهٔ دکمه‌ها حداقل ۴۸dp ارتفاع دارند.

## ۵. ممنوعات

- تغییر متن اعتبارات یا سیاست مجوز
- تغییر لحن متن‌ها یا افزودن ضمیر «من» به متن‌های آموزشی
- حذف یا کوتاه‌کردن منابع علمی (sources)
- اضافه‌کردن SDK تبلیغاتی یا ردیاب
- اضافه‌کردن دسترسی غیرضروری مثل اینترنت یا مکان
- قرار دادن Keystore، رمز یا secret در مخزن

## جمع‌بندی

- ابتدا ZIP را استخراج کن، سپس android/ را با flutter create بساز.
- analyze و test را قبل از build اجرا کن؛ خطاهای محتوایی را با حذف متن رفع نکن.
- امضای Release را فقط از Secrets بساز و در صورت نبود آن، Build را متوقف نکن.
- معیارهای پذیرش بالا را قبل از ارسال Pull Request تیک بزن.
`,
  },
  {
    path: "CONTENT_REVIEW.md",
    lang: "markdown",
    content: `# CONTENT_REVIEW — محتوای نیازمند بازبینی متخصص

این فایل فهرست مراحل و مواردی است که با status برابر needs_review یا draft ثبت شده‌اند
و پیش از انتشار باید توسط متخصص پیرایش و سلامت مو بازبینی شوند.

| شناسه | شاخه | عنوان | وضعیت | دلیل |
|---|---|---|---|---|
| cut-007 | کوتاهی مو | تغییر زاویهٔ برش روی موهای فر | needs_review | نیاز به تأیید زاویه‌های پیشنهادی برای بافت فر |
| cut-008 | کوتاهی مو | اصلاح نامتقارنی پس از خشک شدن | needs_review | ترتیب گام‌ها باید توسط مربی بازبینی شود |
| cut-011 | کوتاهی مو | پلکانی (Graduation) با تیغ | needs_review | نکات ایمنی تیغ نیازمند بازبینی ایمنی است |
| hyg-004 | بهداشت مو | فاصلهٔ شست‌وشو بر اساس نوع پوست سر | needs_review | اعداد بازه باید با منابع بهداشتی تطبیق یابد |
| hyg-006 | بهداشت مو | ضدعفونی ابزار در خانه | needs_review | فهرست مادهٔ ضدعفونی‌کننده نیازمند تأیید دارد |
| stl-005 | آرایش و استایلینگ | دمای اتو بر اساس نوع مو | needs_review | جدول دما باید بازبینی شود |
| stl-008 | آرایش و استایلینگ | شینیون مجلسی مرحله‌به‌مرحله | draft | متن اولیه؛ تصویر ندارد |
| hlt-004 | سلامت مو | ارتباط خواب و استرس با ریزش مو | needs_review | نیازمند ارجاع دقیق به منابع بهداشتی |
| hlt-006 | سلامت مو | ماسک و روغن‌درمانی خانگی | needs_review | باید بدون ادعای درمانی بازنویسی شود |
| hlt-009 | سلامت مو | ریزش فصلی | needs_review | متن باید محتاطانه‌تر و بدون تعمیم شود |

## قواعد بازبینی

- متن بازنویسی‌شده و خلاصه‌شده باشد؛ کپی مستقیم متن، عکس یا ویدیو ممنوع است.
- هر مرحله فیلد sources با نام منبع، عنوان و سال/نسخه داشته باشد.
- در متن ادعای «تأیید شده توسط…» نیاید مگر اینکه واقعاً تأیید شده باشد.
- در شاخهٔ سلامت مو: بدون تجویز دارو، بدون دوز مشخص مکمل، بدون ادعای درمان بیماری.
- پس از بازبینی، status را به ready تغییر دهید و این ردیف را از جدول حذف کنید.

## جمع‌بندی

- ده مورد در انتظار بازبینی است که همگی در جدول بالا فهرست شده‌اند.
- مراحل آمادهٔ MVP بدون تغییر قابل انتشار هستند.
- بازبینی متخصص پیش از انتشار در فروشگاه الزامی است.
`,
  },
  {
    path: "LICENSE",
    lang: "text",
    content: `WomenHaircut — کوتاهی مو بانوان
Proprietary License — All Rights Reserved
Copyright (C) 2026 mohamadrezalak and the laxpartem design & development team.

IMPORTANT: This is a draft license notice prepared for the project owners.
Final legal review rests with the owners.

1. Definitions
   "Work" means this software application named "کوتاهی مو بانوان" (WomenHaircut),
   including its source code, assets, documentation, images, animations and content files.
   "Owners" means mohamadrezalak and the laxpartem design & development team.
   "Personal and educational use" means non-commercial use by an end user for learning.

2. Grant
   The Owners grant each end user a personal, non-exclusive, non-transferable,
   royalty-free licence to install and use the Work on their own devices for
   personal and educational purposes.

3. Restrictions
   Except with the prior written permission of the Owners, you may not:
   a) copy, reproduce or redistribute the Work or any part of it;
   b) modify, adapt, translate or create derivative works of the Work;
   c) publish, sublicense, sell, rent or otherwise commercialise the Work;
   d) remove or alter any copyright, trademark or attribution notice.

4. Ownership
   The Work is protected by copyright and related rights. All rights not expressly
   granted are reserved by the Owners. Attribution of the Owners must be preserved
   in any permitted copy.

5. No Warranty
   THE WORK IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
   INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A
   PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE OWNERS BE LIABLE
   FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY ARISING FROM THE USE OF THE WORK.

6. Termination
   This licence terminates automatically if you breach any of its terms. Upon
   termination you must cease all use and destroy any copies in your possession.

7. Separate Components
   Third-party packages, fonts and content remain under their own licences as
   listed in THIRD_PARTY_LICENSES.md, NOTICE and assets/fonts/OFL.txt. This licence
   does not grant any right to third-party works.

Note for the owners: this notice may be replaced by an MIT or Apache-2.0 licence
at the owners' discretion. In that case update LICENSE, README.md, NOTICE,
SIGNATURE.md and the About screen together.
`,
  },
  {
    path: "LICENSE-CONTENT.md",
    lang: "markdown",
    content: `# مجوز محتوای اورجینال — Original Content Licence

## پوشش

این مجوز برای محتوای اورجینال پروژه اعمال می‌شود:

- متن‌های آموزشی فارسی در assets/content/*.json (فیلدهای text_raw، key_points، section_summary)
- تصاویر برداری (SVG) و تصاویر تولیدشده در assets/images
- انیمیشن‌های Lottie در assets/animations
- ترسیم‌های CustomPainter در lib/widgets

کد منبع با مجوز جداگانه در فایل LICENSE پوشش داده می‌شود.

## مجوز

Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0)

مرجع رسمی متن مجوز:
https://creativecommons.org/licenses/by-nd/4.0/

خلاصهٔ غیرالزام‌آور (به زبان ساده):

- شما می‌توانید محتوا را برای مقاصد غیرتجاری کپی و توزیع کنید، به شرطی که
  نام «mohamadrezalak · laxpartem» و لینک مجوز حفظ شود.
- تغییر، اقتباس، تولید اثر مشتق‌شده و استفادهٔ تجاری بدون اجازهٔ کتبی مالکان ممنوع است.

متن کامل و الزام‌آور مجوز از نشانی بالا قابل دریافت است. این پروژه متن را
از خود ابداع نکرده و از متن استاندارد Creative Commons استفاده کرده است.

## استثنائات

- فونت Vazirmatn: مجوز SIL Open Font License 1.1 (assets/fonts/OFL.txt)
- پکیج‌های Flutter/Dart: مجوز خودشان (THIRD_PARTY_LICENSES.md)
- منابع علمی و نام برندها: متعلق به صاحبان آن‌هاست و فقط ارجاع داده شده‌اند (NOTICE)

## جمع‌بندی

- محتوای اورجینال با CC BY-NC-ND 4.0 عرضه می‌شود.
- فونت و پکیج‌ها مجوزهای مستقل خود را دارند.
- بازبینی حقوقی نهایی بر عهدهٔ مالکان است.
`,
  },
  {
    path: "THIRD_PARTY_LICENSES.md",
    lang: "markdown",
    content: `# THIRD PARTY LICENSES — وابستگی‌های Flutter و Dart

پکیج‌های زیر در pubspec.yaml استفاده شده‌اند. مجوز هر پکیج متعلق به صاحبان آن است.
ستون مجوز بر اساس مخزن رسمی هر پکیج ثبت شده و پیش از انتشار باید با خروجی
flutter pub deps بازبینی شود.

| پکیج | کاربرد | مجوز |
|---|---|---|
| flutter_riverpod | لایهٔ state management و MVVM | MIT |
| hive / hive_flutter | دیتابیس محلی پیشرفت، علاقه‌مندی و چک‌لیست | Apache-2.0 |
| path_provider | مسیر فایل‌های Hive | BSD-3-Clause |
| flutter_local_notifications | یادآور محلی مراقبت از مو | BSD-3-Clause |
| flutter_svg | رندر تصاویر برداری آموزشی | MIT |
| lottie | رندر انیمیشن‌های مرحله‌ای | MIT |
| shared_preferences | تنظیمات (تم، اندازهٔ فونت، یادآور) | BSD-3-Clause |
| intl | قالب‌بندی متن و اعداد فارسی | BSD-3-Clause |
| cupertino_icons | آیکون‌های پایه | MIT |
| Vazirmatn | فونت رابط فارسی | SIL Open Font License 1.1 |
| flutter_lints (dev) | قواعد تحلیل کد | BSD-3-Clause |
| hive_generator / build_runner (dev) | تولید کد TypeAdapter | MIT / BSD-3-Clause |

## نمایش در اپ

در «تنظیمات ← درباره اپ ← مجوزها» از showLicensePage استفاده می‌شود که فهرست
خودکار مجوزهای وابستگی‌های Flutter را نمایش می‌دهد. متن این فایل صرفاً مکمل
اطلاعات کاربردی است.

## فونت

فایل مجوز فونت Vazirmatn کنار خود فونت در assets/fonts/OFL.txt قرار دارد و
در بستهٔ انتشار همراه آن کپی می‌شود.

## جمع‌بندی

- هر وابستگی مجوز مستقل خود را دارد و در اپ هم نمایش داده می‌شود.
- متن این فایل پیش از انتشار با flutter pub deps بازبینی می‌شود.
- مجوز محتوای اورجینال و کد منبع جداگانه ثبت شده است.
`,
  },
  {
    path: "NOTICE",
    lang: "text",
    content: `WomenHaircut — کوتاهی مو بانوان
Copyright (C) 2026 mohamadrezalak and the laxpartem design & development team.

This application was written and produced at the request of Ms. Hassanpour
(خانم حسن پور).

TRADEMARKS AND REFERENCES
Names such as Milady, Pivot Point, Vidal Sassoon, Wella and L'Oréal belong to
their respective owners. They appear here only as educational references and do
not imply any affiliation, sponsorship or endorsement by those parties.

CONTENT AND HEALTH NOTICE
The content of this application is educational. It is not a substitute for
medical or specialist advice. No medication, dosage or treatment is prescribed
in this application. In cases of severe hair loss or scalp problems, consulting
a physician is recommended.

LICENCES
Source code: proprietary — all rights reserved (see LICENSE).
Original content: CC BY-NC-ND 4.0 (see LICENSE-CONTENT.md).
Font Vazirmatn: SIL Open Font License 1.1 (see assets/fonts/OFL.txt).
Third-party packages: see THIRD_PARTY_LICENSES.md.

SIGNATURE
© 2026 mohamadrezalak · laxpartem — all rights reserved.
`,
  },
  {
    path: "CREDITS.md",
    lang: "markdown",
    content: `# CREDITS — اعتبارات پروژه

## اثر

- نام فارسی: کوتاهی مو بانوان
- نام فنی: WomenHaircut
- نسخه: 1.0.0+1
- سال: ۲۰۲۶

## اشخاص و تیم

| نقش | نام |
|---|---|
| توسعه‌دهنده | mohamadrezalak |
| تحت نظارت تیم طراحی و توسعه | laxpartem |
| درخواست‌دهنده | خانم حسن پور |

متن ثابت:

    کوتاهی مو بانوان
    توسعه‌دهنده: mohamadrezalak
    تحت نظارت تیم طراحی و توسعه laxpartem
    این اپلیکیشن به درخواست خانم حسن پور تهیه شده است.

## منابع علمی و آموزشی ارجاع‌شده

- Milady Standard Cosmetology — منبع درسی استاندارد پیرایش
- Pivot Point Fundamentals — منبع آموزشی تکنیک‌های کوتاهی
- Vidal Sassoon Academy — منبع آموزشی لایه‌بندی و هندسهٔ کوتاهی
- Wella Education — منبع آموزشی رنگ و مراقبت
- L'Oréal Professionnel Education — منبع آموزشی مراقبت و استایلینگ
- American Academy of Dermatology (AAD) — منبع بهداشت و سلامت پوست و مو
- NHS — منبع بهداشت عمومی
- MedlinePlus (NIH) — منبع اطلاعات سلامت
- Mayo Clinic — منبع اطلاعات سلامت

نام این مراجع متعلق به صاحبان آن‌هاست و هیچ وابستگی یا تأییدیه‌ای را القا نمی‌کند.

## فونت

- Vazirmatn — طراحی فونت فارسی، مجوز SIL Open Font License 1.1

## وابستگی‌های فنی

فهرست کامل در THIRD_PARTY_LICENSES.md.

## جمع‌بندی

- اعتبارات اثر مشخص و ثابت است: mohamadrezalak · laxpartem · خانم حسن پور.
- منابع علمی فقط به‌عنوان ارجاع ذکر شده‌اند.
- مجوز فونت و پکیج‌ها جداگانه ثبت شده است.
`,
  },
  {
    path: "SIGNATURE.md",
    lang: "markdown",
    content: `# SIGNATURE — امضای اثر و امضای انتشار

## ۱. مشخصات اثر

| فیلد | مقدار |
|---|---|
| نام اثر | کوتاهی مو بانوان (WomenHaircut) |
| توسعه‌دهنده | mohamadrezalak |
| تیم ناظر | laxpartem |
| درخواست‌دهنده | خانم حسن پور |
| نسخه | 1.0.0+1 |
| Application ID | com.laxpartem.womenhaircut |
| سال | ۲۰۲۶ |

## ۲. امضای اثر در فایل‌ها

هدر هر فایل Dart و فایل اسکریپت:

    // © 2026 mohamadrezalak · laxpartem. All rights reserved.
    // WomenHaircut — see LICENSE for terms.

بلوک «مجوز و امضای اثر» در صفحهٔ «درباره اپ»، زیر متن ثابت اعتبارات:

    © ۲۰۲۶ mohamadrezalak · laxpartem — همه حقوق محفوظ است. جزئیات در بخش مجوزها.

## ۳. جدول SHA-256 فایل‌های انتشار

این مقادیر هنگام Release توسط Workflow روی خروجی‌ها محاسبه و در فایل checksums.txt
ثبت می‌شوند؛ سپس در این جدول کپی می‌شوند. هیچ مقدار دستی یا حدسی ثبت نکنید.

| فایل | نسخه | SHA-256 | تاریخ |
|---|---|---|---|
| app-release.apk | 1.0.0+1 | _(توسط Workflow)_ | |
| app-release.aab | 1.0.0+1 | _(توسط Workflow)_ | |

نمونهٔ دستور محاسبه:

    sha256sum app-release.apk app-release.aab > checksums.txt

Workflow مسیر .github/workflows/android-build.yml فایل checksums.txt را به‌عنوان
Artifact آپلود می‌کند.

## ۴. امضای فنی انتشار

- هیچ Keystore، رمز یا مقدار واقعی داخل مخزن نیست.
- مراحل ساخت و نگهداری Keystore در docs/SIGNING.md آمده است.
- پس از اولین انتشار، Application ID و Keystore نباید تغییر کنند.

## جمع‌بندی

- هویت اثر و امضاکنندگان ثبت شده است.
- جدول SHA-256 فقط با مقدار تولیدشده توسط Workflow پر می‌شود.
- امضای فنی انتشار بدون هیچ secret داخل مخزن تعریف شده است.
`,
  },
];

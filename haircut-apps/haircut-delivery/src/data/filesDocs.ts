import type { FileEntry } from "./types";

export const docs: FileEntry[] = [
  {
    path: "docs/architecture.md",
    lang: "markdown",
    content: `# معماری فنی — WomenHaircut

## جریان داده (Mermaid)

    flowchart TD
      UI[Presentation: screens و widgets] --> UC[Domain: usecases]
      UC --> RP[Data: repositories]
      RP --> CL[ContentRepository: بارگذاری JSON از assets]
      RP --> HV[HiveService: پیشرفت، علاقه‌مندی، چک‌لیست]
      RP --> SP[SharedPreferences: تم و اندازهٔ فونت]
      CL --> AS[assets/content/*.json]
      UI --> PF[PersianTextFilter: ارقام، ی/ک، نیم‌فاصله، قالب اصطلاح]
      PF --> GL[assets/content/glossary.json]
      UI --> AN[AngleUtils + CustomPainter: زاویه‌سنج]

## ساختار پوشه‌ها

    lib/
      main.dart                  راه‌اندازی Hive و اجرای اپ
      app.dart                   MaterialApp، RTL، تب‌ها، Provider های تم
      core/
        constants/app_constants.dart   متن ثابت، زاویه‌های استاندارد
        theme/app_theme.dart           پالت کاغذ/مرکب، تایپوگرافی
        utils/persian_text_filter.dart فیلتر فارسی و قالب اصطلاح
        utils/angle_utils.dart         منطق خالص Snap و atan2
      data/
        models/                     مدل‌های Branch، Subcategory، Step، Progress
        local/hive_service.dart     باکس‌های Hive
        repositories/               بارگذاری محتوا و اندازه‌گیری پیشرفت
      domain/
        entities/learning_progress.dart
        usecases/usecases.dart      پیشرفت، نشان، درصد کلی
      presentation/
        home/ branch/ step/ angle/ progress/ settings/ about/ glossary/ sources/ licenses/
      widgets/
        scissors_painter.dart       ترسیم مو، خط برش، قیچی
        angle_arc_painter.dart      قوس درجه‌نما و Snap
        animation_controls.dart     پخش/توقف/تکرار/سرعت/قدم
        key_points_card.dart        کارت «نکات کلیدی این بخش»

## الگوی معماری

- MVVM: هر صفحه یک ConsumerWidget/State با ViewModel از نوع Riverpod Provider.
- State با Riverpod مدیریت می‌شود؛ Hive پشت Repository پنهان است.
- منطق خالص (محاسبهٔ پیشرفت، Snap زاویه، فیلتر فارسی) در کلاس‌های بدون وابستگی به UI
  قرار دارد تا با flutter test قابل پوشش باشد.

## فهرست پکیج‌ها با کاربرد و مجوز

| پکیج | کاربرد | مجوز |
|---|---|---|
| flutter_riverpod | مدیریت وضعیت و MVVM | MIT |
| hive / hive_flutter | ذخیرهٔ پیشرفت و چک‌لیست | Apache-2.0 |
| path_provider | مسیر فایل‌های Hive | BSD-3-Clause |
| flutter_local_notifications | یادآور محلی | BSD-3-Clause |
| flutter_svg | رندر SVG آموزشی | MIT |
| lottie | رندر انیمیشن مرحله‌ای | MIT |
| shared_preferences | تنظیمات | BSD-3-Clause |
| intl | قالب متن و اعداد | BSD-3-Clause |

## کاملاً آفلاین

هیچ فراخوانی شبکه‌ای در مسیر نمایش محتوا وجود ندارد؛ متن، تصویر و انیمیشن از
assets بارگذاری می‌شود. مجوز دسترسی اینترنت در AndroidManifest قرار نمی‌گیرد.

## جمع‌بندی

- لایه‌ها از هم جدا هستند و منطق خالص قابل تست است.
- داده فقط از assets و Hive می‌آید؛ بنابراین اپ آفلاین است.
- فیلتر فارسی در لایهٔ محتوا اعمال می‌شود نه در رشتهٔ خام JSON.
`,
  },
  {
    path: "docs/content_schema.md",
    lang: "markdown",
    content: `# شمای JSON محتوا — Content Schema

## سلسله‌مراتب

شاخه (Branch) ← زیردسته (Subcategory) ← مرحله (Step)

## فیلدهای شاخه

| فیلد | نوع | توضیح |
|---|---|---|
| id | string | شناسه انگلیسی مانند hair_cutting |
| title | string | عنوان فارسی شاخه |
| subtitle | string | توضیح کوتاه |
| thumbnail | string | مسیر SVG شاخه |
| section_summary | string[] | جمع‌بندی پایان شاخه، ۳ تا ۵ بند |
| subcategories | Subcategory[] | زیردسته‌ها |

## فیلدهای زیردسته

| فیلد | نوع | توضیح |
|---|---|---|
| id | string | شناسه |
| title | string | عنوان |
| section_summary | string[] | جمع‌بندی پایان زیردسته |
| steps | Step[] | مراحل |

## فیلدهای مرحله

| فیلد | نوع | توضیح |
|---|---|---|
| id | string | مانند cut-004 |
| title | string | عنوان فارسی |
| text_raw | string | متن خام با نشانه‌گذاری {{term:key}} |
| level | string | beginner یا professional |
| duration_sec | number | زمان تقریبی مرحله |
| media | string[] | مسیر svg یا lottie |
| angles | number[] | زوایای کلیدی مرحله |
| tags | string[] | برچسب‌ها |
| terms | {fa, en}[] | اصطلاحات مرحله |
| key_points | string[] | ۳ تا ۵ نکتهٔ کلیدی |
| sources | {name, title, year?}[] | منابع |
| status | string | ready یا needs_review یا draft |

## نمونهٔ کامل یک مرحله

    {
      "id": "cut-004",
      "title": "زاویه‌های برش: ۰، ۴۵، ۹۰ و ۱۳۵ درجه",
      "text_raw": "زاویهٔ قیچی را نسبت به خط افق بسنجید: {{term:one_length}} ...",
      "level": "beginner",
      "duration_sec": 300,
      "media": [
        "assets/images/hair_cutting/cut-004.svg",
        "assets/animations/cut-004.json"
      ],
      "angles": [0, 45, 90, 135],
      "tags": ["زاویه", "لایه‌بندی"],
      "terms": [
        {"fa": "لایه‌بندی", "en": "Layering"},
        {"fa": "پلکانی", "en": "Graduation"}
      ],
      "key_points": [
        "صفر درجه برای یک‌طول (One-Length) است.",
        "چهل‌وپنج درجه حجم ملایم پلکانی (Graduation) می‌سازد.",
        "پیش از برش، زاویه را روی زاویه‌سنج قفل کنید."
      ],
      "sources": [
        {"name": "Pivot Point", "title": "Fundamentals — Angles of the Head"}
      ],
      "status": "ready"
    }

## قواعد تولید text_display

1. جایگزینی {{term:key}} با «معادل فارسی (English)» از glossary.json
2. تبدیل ارقام لاتین به فارسی
3. تبدیل ی/ک عربی به فارسی
4. اعمال نیم‌فاصله
5. جداسازی عبارت انگلیسی با Unicode Isolate (U+2066 تا U+2069)

## وضعیت محتوا

- ready: بازبینی شده و قابل انتشار
- needs_review: نیازمند بازبینی متخصص (فهرست در CONTENT_REVIEW.md)
- draft: متن اولیه بدون تصویر کامل

## جمع‌بندی

- شمای سه‌سطحی شاخه ← زیردسته ← مرحله ثابت است.
- متن خام و متن نمایشی از هم جداست.
- هر مرحله منبع و وضعیت دارد تا بازبینی قابل پیگیری باشد.
`,
  },
  {
    path: "docs/wireframes.md",
    lang: "markdown",
    content: `# Wireframe توصیفی صفحه‌ها

## ۱. خانه (Home)

- بالا: نام اپ + آیکون تنظیمات (حداقل ۴۸dp)
- کارت تیرهٔ «ادامه یادگیری» با دکمهٔ «ادامه»
- فهرست چهار شاخه با آیکون دایره‌ای رنگی، عنوان، زیرعنوان و تعداد مرحله
- کارت «راهنمای رنگ‌ها»: قرمز = خط برش، آبی = جهت دست، سبز = راهنما

ویجت پیشنهادی: Scaffold، ListView، Card، ListTile، FilledButton، NavigationBar

## ۲. شاخه (Branch)

- AppBar با عنوان شاخه
- مقدمهٔ شاخه
- برای هر زیردسته: عنوان، کارت‌های شماره‌دار مرحله با دایرهٔ شماره و وضعیت
- در پایان هر زیردسته: کارت «نکات کلیدی این بخش»
- در پایان شاخه: کارت جمع‌بندی شاخه

ویجت پیشنهادی: ListView، Card، ClipRRect، LinearProgressIndicator

## ۳. جزئیات مرحله (Step Detail)

- پلاک تصویری ۲۴۰ پیکسلی با Legend رنگ‌ها گوشهٔ بالا
- نوار کنترل انیمیشن: پخش/توقف، تکرار، سرعت، قدم قبلی/بعدی
- متن راهنما (text_display)
- چیپ اصطلاحات با قالب «معادل فارسی (English)»
- دکمهٔ «تمرین با زاویه‌سنج»
- کارت «نکات کلیدی این بخش» با دکمهٔ «مرور کردم»
- فهرست منابع
- دکمه‌های «مرحله قبل» و «مرحله بعد» + ثبت تکمیل + علاقه‌مندی

ویجت پیشنهادی: AppBar، ListView، SvgPicture/Lottie، AnimationControls، KeyPointsCard، Chip

## ۴. زاویه‌سنج (Angle Tool)

- بدنهٔ تمام‌صفحه با GestureDetector
- بوم: خطوط راهنمای سبز، دستهٔ مو، خط برش قرمز، قیچی، فلش آبی جهت دست
- عدد زاویه به رقم فارسی + پیام وضعیت Snap
- چیپ‌های ۰، ۴۵، ۹۰، ۱۳۵
- متن راهنمای پایین صفحه

ویجت پیشنهادی: GestureDetector، CustomPaint، ActionChip، LayoutBuilder

## ۵. پیشرفت من (Progress)

- کارت تیرهٔ «نشان‌ها»
- برای هر شاخه: درصد + LinearProgressIndicator
- چک‌لیست روزانه با CheckboxListTile
- کارت هشدار سلب مسئولیت

ویجت پیشنهادی: Card، LinearProgressIndicator، CheckboxListTile

## ۶. تنظیمات

- کلید حالت تاریک
- اسلایدر اندازهٔ فونت
- ردیف‌ها: یادآورها، واژه‌نامه، منابع علمی، سلب مسئولیت، مجوزها، درباره اپ

ویجت پیشنهادی: SwitchListTile، Slider، ListTile، BottomSheet، showDialog

## ۷. درباره اپ و مجوزها

- متن ثابت اعتبارات
- بلوک تیرهٔ «مجوز و امضای اثر» جدا از متن
- ردیف نسخه، توضیح هدف
- دکمه‌ها: منابع علمی، سلب مسئولیت آموزشی، مجوزها، واژه‌نامه
- بخش اعتبارات
- مجوزها: showLicensePage

## جمع‌بندی

- هر صفحه بر یک پلاک تصویری و یک کارت جمع‌بندی تکیه دارد.
- همهٔ دکمه‌ها حداقل ۴۸dp ارتفاع دارند.
- چیدمان راست‌به‌چپ و متن‌ها با مقیاس فونت قابل تنظیم.
`,
  },
  {
    path: "docs/roadmap.md",
    lang: "markdown",
    content: `# نقشه راه — WomenHaircut

## فاز ۱ — MVP (در حال حاضر)

| آیتم | اولویت | وضعیت |
|---|---|---|
| ساختار کامل چهار شاخه در JSON | بالا | انجام شده |
| ۶ مرحلهٔ کامل کوتاهی مو با تصویر و انیمیشن | بالا | انجام شده |
| ۳ مرحلهٔ کامل در هر یک از سه شاخهٔ دیگر | بالا | انجام شده |
| زاویه‌سنج تعاملی با Snap | بالا | انجام شده |
| پیشرفت، علاقه‌مندی، چک‌لیست روزانه | بالا | انجام شده |
| واژه‌نامه، منابع، مجوزها، درباره اپ | بالا | انجام شده |
| حالت تاریک و اندازهٔ فونت | متوسط | انجام شده |
| اعلان محلی یادآور مراقبت | متوسط | پیاده‌سازی پایه |

## فاز ۲ — نسخهٔ کامل

| آیتم | اولویت |
|---|---|
| تکمیل مراحل needs_review و draft با بازبینی متخصص | بالا |
| تولید SVG و Lottie برای همهٔ مراحل | بالا |
| جست‌وجوی سراسری محتوا | متوسط |
| مسیر یادگیری شخصی‌سازی‌شده | متوسط |
| خروجی PDF خلاصهٔ هر شاخه | پایین |
| l10n برای انگلیسی | پایین |

## فاز ۳ — بعدی

| آیتم | اولویت | ریسک |
|---|---|---|
| مدل سه‌بعدی سر و مو | متوسط | حجم بسته و پیچیدگی رندر |
| بازخورد صوتی مرحله‌به‌مرحله | پایین | کیفیت تولید صدا |
| حالت آفلاین پیشرفته با پیش‌بارگذاری | پایین | محدودیت فضای دستگاه |

## ریسک‌ها

- ریسک محتوا: مراحل needs_review بدون بازبینی منتشر نشوند.
- ریسک حقوقی: بازبینی LICENSE توسط مالکان پیش از انتشار.
- ریسک امضای انتشار: Keystore گم نشود؛ Play App Signing فعال شود.
- ریسک کیفیت: شکست test/content_tone_lint_test نباید با حذف متن رفع شود.

## جمع‌بندی

- MVP با محتوای کامل چهار شاخه و ابزار تعاملی آماده است.
- فاز ۲ روی تکمیل محتوا و بازبینی متخصص تمرکز دارد.
- مدل سه‌بعدی در فاز بعدی و با اولویت متوسط دیده شده است.
`,
  },
  {
    path: "docs/SIGNING.md",
    lang: "markdown",
    content: `# راهنمای امضا و انتشار — Android App Signing

## ۱. قواعد کلی

- هیچ Keystore، رمز یا مقدار واقعی داخل مخزن یا ZIP قرار نمی‌گیرد.
- فایل‌های key.properties، *.jks، *.keystore و local.properties در .gitignore هستند.
- پس از اولین انتشار، Application ID و Keystore نباید تغییر کنند؛
  تغییر آن‌ها باعث می‌شود کاربران نتوانند اپ را به‌روزرسانی کنند.

## ۲. ساخت Keystore توسط مالک پروژه (روی سیستم خود مالک)

    keytool -genkey -v -keystore upload-keystore.jks -keyalg RSA -keysize 2048 -validity 10000 -alias upload

رمز و نام alias را در جای امنی نگه دارید.

## ۳. هشدار نگهداری

- Keystore و رمز آن را در دو مکان مجزا و امن نگه دارید.
- گم شدن Keystore یعنی عدم امکان به‌روزرسانی اپ با همان شناسه.
- پشتیبان‌گیری دوره‌ای و آزمون بازیابی را فراموش نکنید.

## ۴. دریافت اثر انگشت

    keytool -list -v -keystore upload-keystore.jks -alias upload

بخش SHA1 و SHA256 خروجی برای ثبت در فروشگاه و سرویس‌ها استفاده می‌شود.

## ۵. تبدیل Keystore به Base64 برای GitHub Secrets

لینوکس و macOS:

    base64 -w 0 upload-keystore.jks

ویندوز PowerShell:

    [Convert]::ToBase64String([IO.File]::ReadAllBytes("upload-keystore.jks"))

خروجی را در Secret زیر قرار دهید.

## ۶. نام Secrets ها (مقدار واقعی هرگز در مخزن نباشد)

| Secret | محتوا |
|---|---|
| ANDROID_KEYSTORE_BASE64 | محتوای base64 فایل Keystore |
| ANDROID_KEYSTORE_PASSWORD | رمز Keystore |
| ANDROID_KEY_ALIAS | نام alias (مثلاً upload) |
| ANDROID_KEY_PASSWORD | رمز کلید |

## ۷. رفتار Workflow

- در حضور Secrets: فایل android/key.properties ساخته می‌شود و
  android/app/build.gradle از آن برای signingConfigs.release استفاده می‌کند.
- در نبود Secrets: Build نمی‌شکند؛ خروجی Debug یا Unsigned با هشدار واضح در لاگ ساخته می‌شود.

## ۸. توصیهٔ فروشگاه

هنگام انتشار در Google Play از Play App Signing استفاده کنید تا مدیریت کلید
در اختیار فروشگاه باشد و خطر گم شدن کلید کاهش یابد.

## ۹. چک‌لیست انتشار

- [ ] Application ID برابر com.laxpartem.womenhaircut است و تغییر نکرده
- [ ] Keystore خارج از مخزن و در جای امن است
- [ ] Secrets در GitHub تنظیم شده‌اند
- [ ] flutter build apk --release و flutter build appbundle --release موفق بوده
- [ ] فایل checksums.txt تولید و به‌عنوان Artifact آپلود شده
- [ ] جدول SHA-256 در SIGNATURE.md با مقدار واقعی پر شده

## جمع‌بندی

- امضای انتشار فقط با Secrets انجام می‌شود و هیچ کلیدی در مخزن نیست.
- نبود Secrets باعث شکست Build نمی‌شود.
- پس از اولین انتشار، شناسه و Keystore ثابت می‌مانند.
`,
  },
];

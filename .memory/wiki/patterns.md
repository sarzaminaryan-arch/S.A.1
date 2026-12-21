# الگوهای تأییدشده کد و طراحی (Patterns)

> **قاعدهٔ استفاده:** پیش از نوشتن کد تازه در قالب فرزند، اول الگوهای زیر را بررسی و از همان ساختار تأییدشده استفاده کن.

## ۱. محافظت قطعه‌های HTML سفارشی در برابر فیلترهای `the_content`
- **کاربرد:** هرگاه در محتوای مقاله یا خروجی بلوکی لینک بیرونی یا ساختار حساسی وجود دارد که نباید توسط `sa_citations_filter()` (اولویت ۱۳) به پانویس `#sa-ref-N` تبدیل شود یا توسط `sa_autolink_content()` بازنویسی شود.
- **الگو (`inc/citations.php`, `inc/template-tags.php`):**
  1. روی کانتینر کلاس `sa-autolink-off` (یا `data-sa-autolink="off"`) بگذار تا `sa_autolink_content()` آن بخش را نادیده بگیرد.
  2. ساختار داخلی المان محافظت‌شده را تک‌لایه (بدون `<div>` تو در تو) طراحی کن و با `sa_protect_source_boxes()` (مشابه `sa_protect_photo_credit_captions()`) موقتاً با کلید placeholder (`<!--SA_SOURCE_BOXES_N-->`) پیش از اجرای فیلتر جایگزین و پس از اتمام بازگردانی کن.
  3. در محتوای بلوک گوتنبرگ از `<!-- wp:html -->...<!-- /wp:html -->` استفاده کن و المان‌های فرزند را تک‌خطی بنویس تا `wpautop` تگ `<p>` و `<br>` ناخواسته اضافه نکند.

## ۲. غلبه بر استایل `.sa-2026-prose a` بدون `!important`
- **کاربرد:** لینک‌ها یا دکمه‌های کارتی درون بدنهٔ `.sa-2026-prose` که نباید خط‌زیر متنی یا رنگ پیش‌فرض لینک مقاله را بگیرند.
- **الگو (`assets/css/child.css`):**
  - برای پشتیبانی هم‌زمان از نمای ۱۴۰۵ و نمای کلاسیک، سلکتور را دوگانه با اختصاصیت حداقل `(0,2,1)` یا `(0,3,1)` بنویس:
```css
.sa-2026-prose .sa-source-boxes a.sa-source-box,
.sa-source-boxes a.sa-source-box {
	text-decoration: none;
}
```

## ۳. چیدمان RTL-Safe با CSS Grid/Flex بومی و Logical Properties
- **کاربرد:** کارت‌های شهرستان‌ها، گرید شناسنامه، آکاردئون پرسش‌ها و منوهای چسبان.
- **الگو:**
  - به‌جای `left`/`right` و `margin-left`/`padding-right` از `inset-inline-start/end`، `padding-inline-start`، `margin-inline-start` و `border-inline-start` استفاده کن.
  - برای کارت‌های هم‌عرض و بدون نیاز به فریم‌ورک، از گرید واکنش‌گرا (`grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4` در نمای ۱۴۰۵ همراه قوانین fallback با متغیرهای `--sa-*` در `child.css`) استفاده کن تا در صورت خاموش‌بودن کلاس‌های utility هم چیدمان سالم بماند.
  - آکاردئون‌ها بدون JS اضافه با `<details class="sa-faq-item">` (اولین مورد `open`) و پنهان‌سازی نشانگر مرورگر (`::-webkit-details-marker` و `::marker`) همراه چرخش آیکون در `[open]` پیاده شوند.

## ۴. فونت محلی و پیش‌بارگذاری بدون افت CLS
- **کاربرد:** حفظ LCP و CLS در صفحات فارسی.
- **الگو (`functions.php`, `assets/css/child.css`, `tests/test-font-loading.php`):**
  - تنها فایل‌های `woff2` محلی داخل قالب بارگذاری شوند (`font-display: swap`).
  - هر وزن حیاتی بالای صفحه (در اینجا `Bold`) در `wp_head` اولویت پایین (`2`) با `<link rel="preload" as="font" type="font/woff2" crossorigin>` پیش‌بارگذاری شود.
  - فونت جایگزین سیستم با `@font-face` هم‌متریک (`size-adjust`, `ascent-override`, `descent-override`, `line-gap-override`) به ابتدای `--font-family-body` بعد از فونت اصلی متصل شود.

## ۵. بارگذاری شرطی دارایی‌ها و Vanilla JS
- **کاربرد:** جلوگیری از افزایش حجم JS/CSS در صفحاتی که به آن ماژول نیاز ندارند.
- **الگو (`functions.php`, `inc/design-2026.php`):**
  - اسکریپت‌ها در فوتر و با `'strategy' => 'defer'` و بدون وابستگی به `jquery` ثبت شوند.

## ۶. قرارداد دقیق لینک‌های ساختاری یکتا، تبصرهٔ سرشماری ۱۳۹۵ و کریدیت ظریف طوسی تصاویر (`v2.24.20`)
- **تک‌لینکی مقصدهای ساختاری (`check_relation_html.py` / `render_contract_fixture.py`):** هر مقصد در قرارداد جغرافیایی (`province` ↔ `city` ↔ `attraction`) باید دقیقاً **۱ بار** با `data-sa-relation` و **۱ بار** در محدودهٔ `<main>` / `data-sa-relation` لینک شود؛ لینک‌های تکراری درون بدنه به مقصدهای رزروشده توسط `sa_2026_relation_content( $urls )` بدون شکستن متن به innerHTML ساده بازگردانی می‌شوند.
- **تبصرهٔ سرشماری ۱۳۹۵:** همیشه از `sa_2026_census_note( $year, $rounded )` در `inc/design-2026.php` استفاده کن تا هم عبارت الزامی «آخرین آمار رسمی منتشرشده (سرشماری رسمی جدیدتری منتشر نشده است)» نمایش یابد و هم زیررشته‌های گارد تست (`مبنای جمعیت` و `سرشماری رسمی ۱۳۹۵`) پایدار بمانند.
- **کریدیت تصاویر مجوزدار:** هر تصویر واقعی WebP با ابعاد صریح `width` و `height` رندر شود و اطلاعات عکاس/مجوز از طریق `sa_2026_attachment_credit_caption()` در `<figcaption class="sa-license-credit">` با رنگ طوسی ملایم (`#6B7280`, `11px`) در زیر تصویر قرار گیرد (بدون هیچ جایگزین SVG خام).
  - استایل‌ها/اسکریپت‌های تخصصی با شرط‌های دقیق وردپرس (`is_singular( array( 'province', 'city' ) )`, `is_page_template(...)`) enqueue شوند و نسخهٔ کش با `sa_child_asset_version()` (`filemtime`) تنظیم گردد.
  - برای جستجو و فیلتر فارسی در سمت کاربر، از تابع `normalize()` (`ی/ک` عربی و نیم‌فاصله) استفاده شود.

## ۶. تغییر ایمن در قالب فرزند و همگام‌سازی نسخه
- **الگو:**
  1. نسخه در هر دو فایل `wp-content/themes/sarzaminaryan-child/style.css` (`Version: X.Y.Z`) و `functions.php` (`define( 'SA_CHILD_VERSION', 'X.Y.Z' );`) هم‌زمان به‌روز شود.
  2. تست PHP مرتبط در `tests/test-*.php` افزوده یا به‌روزرسانی و همراه با کل مجموعهٔ `build-gates` اجرا شود.
  3. کلید بازگشت فوری (`sa_2026_render_legacy()` یا `rollback_to` در جاب `wp-agent`) برای تغییرات ظاهر/ساختار محفوظ بماند.

## ۷. جداسازی پیوندهای تکراری و استایل‌دهی بر `sa-2026.css`
- **الگو (`inc/design-2026.php`, `assets/css/child.css`):**
  1. در `sa_2026_relation_content()` به‌جای حذف صفت `href`، تگ `<a ...>...</a>` منطبق با `$keys` باید با `sa_2026_unwrap_relation_links()` به‌کلی باز شود و فقط محتوای درونی بماند (با محافظت از بلوک‌های کد/اسکریپت و حفظ `<img>`/`<svg>`).
  2. چون `sa-2026.css` پس از `child.css` بارگذاری می‌شود، هر override روی نمای ۱۴۰۵ در `child.css` با پیشوند `body.sa-2026` نوشته شود.
  3. خط زیرین لینک‌های فارسی درون `.sa-2026-prose` فقط برای `a[href]:not([href=""]):not(.sa-source-box)` همراه با `text-decoration-skip-ink: none; text-underline-offset: 6px; text-decoration-thickness: 1px` و تیترهای بخش‌ها با کلاس `.sa-section-heading` به‌صورت تک‌خطی موبایل و پس‌زمینهٔ سبز روشن `#E7F5EC` (به استثنای CTAهای پس‌زمینهٔ تیره) اعمال شود.

## ۸. انکر تکست متمرکز روی عنوان کارت‌ها (Stretched Link)
- **الگو (`single-province.php`, `single-city.php`, `front-page.php`, `assets/css/child.css`):**
  1. هر کارت لینک‌دار با کانتینر `<article class="sa-card-linked ...">` رندر شود (و در صورت نیاز صفحه‌ای مثل `data-sa-county-card` روی `<article>` بماند).
  2. تگ `<a href="..." class="sa-stretched-link">` فقط عنوان کوتاه (`<h3>` یا `<strong>`) را در بر بگیرد تا انکر تکست برای گوگل و صفحه‌خوان‌ها دقیق و کوتاه بماند و متن توضیحی یا دکمهٔ تزیینیِ کارت با `aria-hidden="true"` بیرون `<a>` بماند.
  3. با `body.sa-2026 .sa-card-linked { position: relative; isolation: isolate; }` و `body.sa-2026 .sa-card-linked a.sa-stretched-link::after { content: ''; position: absolute; inset: 0; z-index: 2; }` کل کارت بدون تغییر ظاهر کلیک‌پذیر نگه داشته شود.

## ۹. WP Persian Extractor — تحلیل و خروجی‌های باینری
- **الگوی required-field analysis:** فیلدهای لازم هر metric را در handler با selection کاربر merge کنید؛ فیلدهای نمایشی و filters تب فعال را حفظ کنید و با یک انتخاب حداقلی ناقص و نیز `analysis_types=[]` regression بگیرید. کلیدهای analyzer و کارت‌های dashboard باید آزمون شمارش/ترتیب/مقدار مشترک داشته باشند.
- **الگوی exporter:** CSV/JSON sanitize format-aware دارند؛ XLSX مقادیر متن explicit و summary عددی می‌گیرد و ساختار RTL/header با XML + read-back سنجیده می‌شود. PDF فونت محلی و fallback صریح دارد؛ signature و metadata گواه visual shaping نیستند.
- **الگوی دانلود و وابستگی:** capability قبل از nonce و extraction، نام/MIME/length امن و آزمون isolated برای `exit` لازم است. vendor portable نباید مسیر موقت build داشته باشد؛ نبود library باید خطای فارسی قابل‌فهم بدهد، نه fatal.
- **الگوی REST Stage 5:** validation/sanitization را در args و permission را مستقل نگه دارید؛ JSON را به‌عنوان response ساختاریافته و CSV/XLSX/PDF را با `rest_pre_serve_request` و headers مشترک handler ارسال کنید. لاگ فقط metadata محدودشده بگیرد، rate-limit به‌ازای user باشد و بایت‌های NUL/HTML، خطای 500، truncation UTF-8 و independence کاربران جدا تست شوند.

## ۱۰. WP Persian Extractor — تفکیک مخزن، ZIP نصبی و به‌روزرسانی backup-safe
- **الگوی وابستگی:** `composer.json` و `composer.lock` را tracked نگه دارید؛ درخت تولیدی `vendor/` را با ignore از Git خارج کنید ولی همان درخت portable را کامل داخل ZIP نصبی بگذارید. نصب از Git را با Composer و نصب ZIP رسمی را بدون Composer مستند کنید.
- **الگوی گواه بسته:** بعد از ساخت ZIP آزمون CRC و تطابق byte-to-byte با محصول را اجرا کنید؛ سپس autoload/exporter/font smoke را از مسیر استخراج‌شدهٔ همان ZIP انجام دهید، نه فقط از درخت کاری. SHA-256 محلی، MD5/size درایو و checksum دانلودشده را تطبیق دهید.
- **الگوی update:** پیش از جایگزینی نسخهٔ نصب‌شده پشتیبان بگیرید و ZIP کامل را با گزینهٔ replace آپلود کنید. تا وقتی جایگزینی سالم انجام نشده افزونهٔ قدیمی را حذف نکنید؛ اجرای `uninstall.php` می‌تواند optionها و جدول لاگ را حذف کند.

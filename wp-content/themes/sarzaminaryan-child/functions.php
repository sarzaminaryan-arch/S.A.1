<?php
/**
 * Sarzamin Aryan Child — bootstrap.
 *
 * Everything project-specific lives in this child theme (no plugins):
 * entity CPTs from the Master Data Model, taxonomies, meta boxes, publish gate,
 * SEO + JSON-LD, breadcrumbs, Jalali dates, security & performance hardening.
 *
 * @package Sarzaminaryan_Child
 * @author  محمدرضا لک
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'SA_CHILD_VERSION', '2.55.47' );
define( 'SA_CHILD_DIR', trailingslashit( get_stylesheet_directory() ) );
define( 'SA_CHILD_URI', trailingslashit( get_stylesheet_directory_uri() ) );
define( 'SA_MODEL_VERSION', '1.6' );

// Accommodation entity is RESERVED in the data model (v1.0). Flip to true when v1.1 activates it.
if ( ! defined( 'SA_ENABLE_ACCOMMODATION' ) ) {
	define( 'SA_ENABLE_ACCOMMODATION', false );
}

$sa_child_includes = array(
	'inc/entities-config.php',   // generated from data-model.yaml
	'inc/helpers.php',
	'inc/provinces.php', // v2.28.0: فهرست یکتای ۳۱ استان (منبعِ واحدِ نوار بالای سایت)
	'inc/ticker.php', // v2.28.0: نوار خبری استان‌ها بالای هدر (wp_body_open)
	'inc/home-sections.php', // v2.31.0: ریل‌های صفحهٔ اول — محبوب‌ترین گنجینه‌ها، مقالات اخیر، دیدن همه
	'inc/system-diagnostics.php', // نگهبانِ REST (جلوگیری از خطای ۵۰۰ کالبکِ خصوصی) + گزارشِ تعارضِ نسخه
	'inc/setup.php',
	'inc/accessibility.php', // تضمین نام iframeهای تعبیه‌شده و رسانه‌های واکنش‌گرا
	'inc/post-types.php',
	'inc/taxonomies.php',
	'inc/topics.php', // v2.51.0: دسته‌های مقاله — رتبه‌بندی، ورزش و فوتبال ایران (داده در data/topics.php)
	'inc/meta-fields.php',
	'inc/relations.php',
	'inc/publish-gate.php',
	'inc/jalali.php',
	'inc/seo.php',
	'inc/citations.php',
	'inc/redirects.php', // تغییر مسیر ۳۰۱ صفحه‌های تکراری (ادغام‌های تأییدشدهٔ مالک)
	'inc/internal-links.php', // لینک‌سازی داخلی خودکارِ یکتا: استان / شهرستان / دیدنی
	'inc/region-map.php',
	'inc/schema.php',
	'inc/breadcrumbs.php',
	'inc/template-tags.php',
	'inc/featured-images.php', // v2.15.0: کلید «نمایش تصویر شاخص» + جای‌گزین تصویرهای گمشدهٔ داخل متن
	'inc/toc.php', // v2.18.17: «فهرست مطالب» ابتدای همهٔ مقاله‌ها (سرفصل‌های بدنه + بخش‌های قالب)
	'inc/education.php', // بخش «آموزش‌ها» (دستهٔ کمپینگ و بقا) کنار استان/شهرستان/دیدنی در منو، صفحهٔ اول و فوتر
	'inc/entity-bars.php', // v2.13.3: فهرست ۳۱ استان + نوارهای مینیمال استان/شهرستان برای آرشیوها (و نقشهٔ هیرو)
	'inc/county-fallback-card.php', // v2.22.144: کارت جایگزین موقت برای نوشته‌های بی‌عکس (نه شهرستان)
	'inc/county-sections.php', // v2.22.145: رجیستری واحد سکشن‌های صفحهٔ شهرستان (ترتیب، فعال/غیرفعال، شرط نمایش)
	'inc/county-sections-loader.php', // v2.22.145: تبدیل هر سکشن به رشته از template-parts/county/ + کش هم‌استانی
	'inc/gallery.php', // گالری آلبومی استان/شهرستان + تبدیل خودکار WebP
	'inc/county-media.php', // v2.22.98: تصاویر مجاز مکان‌ها (مجوز + نام عکاس)؛ v2.22.116: گالری اسلایدری شهرستان + WebP ۴:۳ زیر ۱۰۰ کیلوبایت
	'inc/county-photos-admin.php', // v2.22.116: پنل کامل گالری شهرستان در صفحهٔ ویرایش — افزودن، تعویض، ترتیب، بهینه‌سازی و زباله‌دان (دستور مالک)
	'inc/geo-counties.php',
	'inc/county-profile.php', // شناسنامهٔ شهرستان: کلیدهای استاندارد + کارت county-identity
	'inc/county-map.php', // v2.22.87: نقشهٔ داخل بخش «کجاست؟» — facade + لودر تنبل، هرگز داخل post_content
	'inc/province-profile.php',
	'inc/geo-import.php',
	'inc/security.php',
	'inc/og-card.php', // v2.22.74: کارت یکتای اشتراک‌گذاری (og:image ۱۲۰۰×۶۳۰) برای صفحه‌های بی‌تصویر شاخص
	'inc/share.php', // v2.50.15: تک‌دکمهٔ اشتراک‌گذاری زرد با شیت همهٔ شبکه‌های اجتماعی (بدون تکرار)
	'inc/agent-bridge.php', // v2.22.72: پل ایجنت — خواندن/نوشتن مستقیم (فقط پیش‌نویس؛ پشتیبان پیش از هر تغییر)
	'inc/agent-ops.php', // v2.22.75: دروازهٔ ایندکس، پشتیبان UpdraftPlus و به‌روزرسانی/بازگشت قالب از پل ایجنت
	'inc/performance.php',
	'inc/analytics.php', // v2.55.1: GA4 gtag.js — روش الف، کد مستقیم با G-VVY5879ZFG (بدون GTM؛ دستور مالک ۲۴ دسامبر ۲۰۲۶)
	'inc/customizer.php',
	'inc/admin.php',
	'inc/content-health.php',
	'inc/content-repair.php', // تعمیر مکانیکیِ محتوای منتشرشده (H1 بدنه → H2) — پیش‌نمایش + اعمال با nonce
	'inc/site-cleanup.php', // پاک‌سازی صفحه‌های خالیِ شهرستان + یکسان‌سازی نامِ «دیدنی‌ها» در متن
	'inc/dashboard.php', // داشبورد جامع گردشگری ایران (قالب صفحه‌ی جدا)
	'inc/tarin-ha.php', // v2.33.0: «ترین‌های سرزمین آریان» — کارت شناسنامهٔ چهره‌ها به تفکیک استان و شهرستان
	'inc/rankings.php', // v2.50.0: رتبه‌بندی ملی استان‌ها و شهرستان‌ها (سرشماری ۱۳۹۵) — گجت، جدول و صفحهٔ رتبه‌بندی
	'inc/county-radar-card.php', // v2.55.20: کارت راداری آمادهٔ اشتراک‌گذاری شهرستان (۱۰۸۰×۱۰۸۰ WebP) + fallback هوشمند og:image
	'inc/rankings-lfs.php', // v2.50.4: بخش نرخ بیکاری استان‌ها (طرح نیروی کار) — جست‌وجو، کارت، نقشه، فهرست، CSV، بازخورد
	'inc/rankings-tourism.php', // v2.50.18: فاز ۹ — جایگاه جهانی یونسکو ۲۰۲۶، افتخارات ۳۱ استان، تقاضای فصلی (B) و یابندهٔ مقصد
	// 'inc/draft-zip-import.php' — درون‌ریز آزمایشی ۲.۳۸.۲ (ساختِ پیش‌نویسِ تازه) بارگذاری نمی‌شود؛ تنها مسیر ورود ZIP
	// «ورود مقالات شهرستان (ZIP)» در inc/county-import.php است (دستور مالک: بازنویسی روی همان اسلاگ، یک مسیر).
	'inc/ready-articles.php', // مقالات آمادهٔ دیدنی‌ها — درج فقط پیش‌نویس + کارت سفید تصویر شاخص
	'inc/media-restore.php', // v2.15.0: گزارش و بازگردانی فایل‌های تصویریِ گمشدهٔ پوشهٔ رسانه (منبع/قالب/پشتیبان)
	'inc/county-import.php', // v2.39.0: ورود مقالات شهرستان از ZIP (تمپلیت منتخب) — بازنویسی روی همان اسلاگ، انتشار/پیش‌نویس، تکی/گروهی
	'inc/city-contrib.php', // مشارکت مردمی «شهر من» — داخلی قالب، بدون نیاز به افزونه
	'inc/contact-form.php', // فرم تماس داخلی قالب (ارسال به ایمیل تماس سایت)
	'inc/social-publish.php', // انتشار خودکار در تلگرام و اینستاگرام — داخلی قالب، بدون افزونه
	'inc/telegram-bot.php',   // ربات راهنمای تلگرام (استان ← شهر ← دیدنی) — داخلی قالب، بدون افزونه
	'inc/github-updater.php',
	'inc/design-2026.php', // v2.23.0: بازطراحی ۱۴۰۵ — پالت، دارایی‌ها و دادهٔ قالب‌های تازه
	'inc/content-2026.php', // v2.23.3: جدول‌های بدنه → فهرست متن (درخواست مالک ۲۹ آبان) + عکس واقعی به‌جای کاور تکراری
	'inc/experience-form.php', // v2.23.3: صفحهٔ واقعی «ثبت تجربه» به‌جای ۴۰۴ — متن + عکس → پیشخوان
	'inc/comments-2026.php', // v2.23.3: فعال‌سازی دیدگاه‌ها با بلوک جمع‌وجور .sa-comments
	'inc/guide-cpt.php', // v2.24.0: نوع‌محتوای مستقل «راهنمای سفر» با آرشیو /travel-guide/ + ۳۰۱ آدرس‌های قدیمی
	'inc/guide-hub.php', // v2.23.4: بخش «آموزش سفر» — مسیر /travel-guide/ به‌جای ۴۰۴ + فهرست به سبک ۱۴۰۵
	'inc/guide-migrate.php', // v2.24.0: مهاجرت ۶۷ نوشته به نوع «راهنمای سفر» — پشتیبان اجباری + بازگشت
	'inc/activation.php',
	'inc/rewrite-heal.php', // v2.24.23: خودترمیمیِ قاعده‌های بازنویسی — پایان ۴۰۴ شدن صفحات استان/شهرستان/جاذبه پس از تغییر دامنه
);

foreach ( $sa_child_includes as $sa_child_file ) {
	require_once SA_CHILD_DIR . $sa_child_file;
}
unset( $sa_child_includes, $sa_child_file );

/**
 * Add the default Phase 1 background texture class to <body>.
 *
 * The variant filter accepts only: dots, grid or lines. The default is dots;
 * a project-specific setting can switch it without touching the CSS:
 *
 * add_filter( 'sa_child_background_variant', function () {
 *     return 'grid';
 * } );
 *
 * @param string[] $classes Existing body classes.
 * @return string[]
 */
function sa_child_background_class( $classes ) {
	$classes = array_diff( $classes, array( 'bg-dots', 'bg-grid', 'bg-lines' ) );

	$variant = apply_filters( 'sa_child_background_variant', 'dots' );
	$variant = is_string( $variant ) ? sanitize_key( $variant ) : 'dots';
	$variant = preg_replace( '/^bg-/', '', $variant );

	if ( ! in_array( $variant, array( 'dots', 'grid', 'lines' ), true ) ) {
		$variant = 'dots';
	}

	$classes[] = 'bg-' . $variant;
	return array_values( array_unique( $classes ) );
}
add_filter( 'body_class', 'sa_child_background_class', 20 );

/**
 * Return a cache-busting version for a child-theme asset.
 *
 * @param string $relative_path Path relative to the child-theme directory.
 * @return int|string
 */
function sa_child_asset_version( $relative_path ) {
	$relative_path = ltrim( (string) $relative_path, '/' );
	$asset_path    = SA_CHILD_DIR . $relative_path;
	$asset_mtime   = file_exists( $asset_path ) ? filemtime( $asset_path ) : false;

	return false !== $asset_mtime ? $asset_mtime : SA_CHILD_VERSION;
}

/**
 * Enqueue the child stylesheet after the parent stylesheet and load front-end
 * scripts only where their templates need them.
 */
/**
 * فاز ۶ (Core Web Vitals): اگر نسخهٔ مینیفای هم‌گام (`*.min.css` با سرآیند source-sha256
 * برابر با SHA منبع) موجود باشد، همان بارگذاری می‌شود؛ با SCRIPT_DEBUG یا فایل کهنه، منبع.
 * نتیجهٔ مقایسه در transient با کلید mtime نگه داشته می‌شود تا هر درخواست فایل ۲۹۰KB را نخواند.
 *
 * @param string $relative مسیر نسبی برگهٔ منبع، مثل assets/css/child.css
 * @return string مسیر نسبی برگه‌ای که باید enqueue شود.
 */
function sa_child_css_path( $relative ) {
	if ( ( defined( 'SCRIPT_DEBUG' ) && SCRIPT_DEBUG ) || substr( $relative, -4 ) !== '.css' ) {
		return $relative;
	}
	$min = substr( $relative, 0, -4 ) . '.min.css';
	$src_file = SA_CHILD_DIR . $relative;
	$min_file = SA_CHILD_DIR . $min;
	if ( ! file_exists( $min_file ) || ! file_exists( $src_file ) ) {
		return $relative;
	}
	$key    = 'sa_cssmin_' . md5( $relative . '|' . filemtime( $src_file ) . '|' . filemtime( $min_file ) );
	$cached = get_transient( $key );
	if ( false === $cached ) {
		$head   = (string) file_get_contents( $min_file, false, null, 0, 120 );
		$cached = ( preg_match( '/source-sha256:([0-9a-f]{64})/', $head, $m ) && hash_file( 'sha256', $src_file ) === $m[1] ) ? 'min' : 'src';
		set_transient( $key, $cached, DAY_IN_SECONDS );
	}
	return 'min' === $cached ? $min : $relative;
}

/**
 * v2.55.46 (دستور مالک ۲۰۲۶-۱۲-۳۱، بخش TTFB) — آیا این نما جدول دارد؟
 *
 * `assets/js/sa-table-fit.js` تا نسخهٔ ۲٫۵۵٫۴۵ روی همهٔ صفحات بار می‌شد. اکنون فقط
 * جاهایی بار می‌شود که جدول واقعی رندر می‌شود: صفحهٔ شهرستان/استان (جدول داده)،
 * آرشیو شهرستان/استان، صفحه‌های رتبه‌بندی و متدولوژی و برگه‌های فرزند، ورزش، ترین‌ها،
 * داشبورد و هر نوشته‌ای که در بدنه‌اش `<table` دارد. فیلتر `sa_table_fit_needed`
 * برای استثناها باز است.
 *
 * @since 2.55.46
 * @return bool
 */
function sa_table_fit_needed() {
	$needed = false;

	if ( function_exists( 'is_singular' ) && is_singular() ) {
		if ( is_singular( array( 'city', 'province' ) ) ) {
			$needed = true;
		} else {
			$sa_post = function_exists( 'get_post' ) ? get_post() : null;
			if ( $sa_post && isset( $sa_post->post_content ) && false !== strpos( (string) $sa_post->post_content, '<table' ) ) {
				$needed = true;
			}
		}
	}

	if ( function_exists( 'is_post_type_archive' ) && is_post_type_archive( array( 'city', 'province' ) ) ) {
		$needed = true;
	}

	foreach ( array( 'template-rankings.php', 'template-tarin-ha.php', 'template-dashboard.php', 'page-sports.php' ) as $sa_tpl ) {
		if ( function_exists( 'is_page_template' ) && is_page_template( $sa_tpl ) ) {
			$needed = true;
		}
	}

	if ( function_exists( 'sa_rankings_is_page' ) && function_exists( 'is_page' ) && is_page() && sa_rankings_is_page() ) {
		$needed = true;
	}
	if ( function_exists( 'sa_rankings_is_methodology_page' ) && function_exists( 'is_page' ) && is_page() && sa_rankings_is_methodology_page() ) {
		$needed = true;
	}
	if ( function_exists( 'sa_rankings_is_section_page' ) && function_exists( 'is_page' ) && is_page() && sa_rankings_is_section_page() ) {
		$needed = true;
	}

	return (bool) apply_filters( 'sa_table_fit_needed', $needed );
}

function sa_child_assets() {
	$sa_child_css = sa_child_css_path( 'assets/css/child.css' );
	wp_enqueue_style(
		'sarzaminaryan-child',
		SA_CHILD_URI . $sa_child_css,
		array( 'sarzaminaryan-style' ),
		sa_child_asset_version( $sa_child_css )
	);
	wp_enqueue_script(
		'sarzaminaryan-child',
		SA_CHILD_URI . 'assets/js/child.js',
		array( 'sarzaminaryan-main' ),
		sa_child_asset_version( 'assets/js/child.js' ),
		array( 'in_footer' => true, 'strategy' => 'defer' )
	);

	/*
	 * v2.28.0 — visual polish (reveal, reading progress, back-to-top, sticky
	 * header shadow). Deferred, dependency-free, and every effect inside it
	 * returns early when `prefers-reduced-motion: reduce` is set, so the file
	 * is never a reason for the page to feel heavier.
	 */
	wp_enqueue_script(
		'sarzaminaryan-motion',
		SA_CHILD_URI . 'assets/js/motion.js',
		array(),
		sa_child_asset_version( 'assets/js/motion.js' ),
		array( 'in_footer' => true, 'strategy' => 'defer' )
	);

	/*
	 * v2.55.31 — قانون نهایی جدول‌ها (docs/TABLES-STANDARD.md): هیچ کلمه‌ای نشکند،
	 * هیچ اسکرول افقی‌ای نباشد؛ اگر جدول در قاب جا نشد فونت خانه‌ها خودکار کوچک
	 * می‌شود تا کامل در یک خطِ ستون جا بگیرد.
	 */
	if ( sa_table_fit_needed() ) {
		wp_enqueue_script(
			'sa-table-fit',
			SA_CHILD_URI . 'assets/js/sa-table-fit.js',
			array(),
			sa_child_asset_version( 'assets/js/sa-table-fit.js' ),
			array( 'in_footer' => true, 'strategy' => 'defer' )
		);
	}

	// 2026 refresh: the front page now uses the 2026 template (assets/css/sa-2026.css),
	// so the legacy landing stylesheet only loads where the old page template is used.
	$sa_legacy_design = function_exists( 'sa_2026_design_enabled' ) && ! sa_2026_design_enabled();
	if ( is_page_template( 'template-home.php' ) || ( $sa_legacy_design && is_front_page() ) ) {
		wp_enqueue_style(
			'sarzaminaryan-landing',
			SA_CHILD_URI . 'assets/css/landing.css',
			array( 'sarzaminaryan-child' ),
			sa_child_asset_version( 'assets/css/landing.css' )
		);
	}

	if ( is_singular( array( 'province', 'city' ) ) ) {
		wp_enqueue_style(
			'sarzaminaryan-gallery',
			SA_CHILD_URI . 'assets/css/gallery.css',
			array( 'sarzaminaryan-child' ),
			sa_child_asset_version( 'assets/css/gallery.css' )
		);
		wp_enqueue_script(
			'sarzaminaryan-gallery',
			SA_CHILD_URI . 'assets/js/gallery.js',
			array(),
			sa_child_asset_version( 'assets/js/gallery.js' ),
			array( 'in_footer' => true, 'strategy' => 'defer' )
		);
	}
}
add_action( 'wp_enqueue_scripts', 'sa_child_assets', 20 );

/**
 * 2.47.0 — لایهٔ Material Design 3 (استاندارد گوگل) روی همهٔ صفحات؛ آخر از همه
 * بار می‌شود تا روی child.css و sa-2026.css بنشیند (تصمیم مالک ۲۴ آذر ۱۴۰۵).
 */
function sa_child_m3_assets() {
	if ( is_admin() ) {
		return;
	}
	$sa_m3_css = sa_child_css_path( 'assets/css/m3.css' );
	wp_enqueue_style(
		'sarzaminaryan-m3',
		SA_CHILD_URI . $sa_m3_css,
		wp_style_is( 'sa-2026', 'enqueued' ) ? array( 'sarzaminaryan-child', 'sa-2026' ) : array( 'sarzaminaryan-child' ),
		sa_child_asset_version( $sa_m3_css )
	);
}
add_action( 'wp_enqueue_scripts', 'sa_child_m3_assets', 30 );

/**
 * فاز ۲ M3 — طرح رنگ روی <html>: "light" (پیش‌فرض)، "auto" (پیروی از سیستم)
 * یا "dark". توکن‌های تاریک در assets/css/m3.css فقط با این ویژگی فعال می‌شوند؛
 * برای روشن‌کردن: add_filter( 'sa_m3_color_scheme', fn() => 'auto' );
 */
function sa_child_m3_color_scheme() {
	$scheme = apply_filters( 'sa_m3_color_scheme', 'light' );
	return in_array( $scheme, array( 'light', 'auto', 'dark' ), true ) ? $scheme : 'light';
}

function sa_child_m3_language_attributes( $output ) {
	if ( is_admin() ) {
		return $output;
	}
	return $output . ' data-sa-color-scheme="' . esc_attr( sa_child_m3_color_scheme() ) . '"';
}
add_filter( 'language_attributes', 'sa_child_m3_language_attributes', 20 );


/**
 * Preload the Bold Vazirmatn face on every front-end page.
 *
 * The parent theme preloads only the Regular face, but page and hero titles
 * render in Bold, so the Bold file used to be discovered late through the
 * stylesheet and its swap could shift the layout (performance track P3,
 * 2026-11-11; the matching metric-matched local fallback lives in
 * assets/css/child.css). Headings exist on every template, so this preload
 * is not limited to the front page. Priority 2 keeps it right after the
 * parent's Regular preload (priority 1).
 */
function sa_child_preload_bold_font() {
	// فاز ۴ M3 (2.47.4): اگر قلم متغیر در قالب فرزند هست، فقط همان یک فایل preload می‌شود
	// (همهٔ وزن‌ها در یک درخواست)؛ وگرنه رفتار قدیمی: Bold والد.
	$variable = 'assets/fonts/fa/Vazirmatn-Variable.woff2';
	if ( file_exists( SA_CHILD_DIR . $variable ) ) {
		printf(
			'<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>' . "\n",
			esc_url( SA_CHILD_URI . $variable )
		);
		return;
	}
	printf(
		'<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>' . "\n",
		esc_url( get_template_directory_uri() . '/assets/fonts/fa/Vazirmatn-Bold.woff2' )
	);
}
add_action( 'wp_head', 'sa_child_preload_bold_font', 2 );

/**
 * 2.49.2 — صفحهٔ نخست مینیمال (مشخصات مالک ۲۵ آذر ۱۴۰۵).
 * فقط روی صفحهٔ نخست: assets/home.css (بعد از generate-style اگر ثبت باشد، وگرنه بعد از
 * آخرین برگهٔ فرزند) و assets/home.js (defer، بدون jQuery). نسخه = filemtime.
 */
function sa_home_front_assets() {
	if ( ! is_front_page() || is_admin() ) {
		return;
	}
	if ( function_exists( 'sa_2026_design_enabled' ) && ! sa_2026_design_enabled() ) {
		return;
	}
	$css  = SA_CHILD_DIR . 'assets/home.css';
	$js   = SA_CHILD_DIR . 'assets/home.js';
	$deps = array();
	foreach ( array( 'generate-style', 'sarzaminaryan-child', 'sarzaminaryan-m3' ) as $handle ) {
		if ( wp_style_is( $handle, 'registered' ) || wp_style_is( $handle, 'enqueued' ) ) {
			$deps[] = $handle;
		}
	}
	if ( file_exists( $css ) ) {
		wp_enqueue_style( 'sa-home', SA_CHILD_URI . 'assets/home.css', $deps, (string) filemtime( $css ) );
	}
	if ( file_exists( $js ) ) {
		wp_enqueue_script( 'sa-home', SA_CHILD_URI . 'assets/home.js', array(), (string) filemtime( $js ), array( 'strategy' => 'defer', 'in_footer' => true ) );
	}
}
add_action( 'wp_enqueue_scripts', 'sa_home_front_assets', 40 );

/**
 * GeneratePress (رایگان، ۳.۵.x) — نام hookها از سورس قالب تأیید شده‌اند:
 * inc/structure/header.php → add_action( 'generate_header', 'generate_construct_header' )
 * inc/structure/navigation.php → add_action( 'generate_after_header', 'generate_add_navigation_after_header', 5 )
 * inc/structure/footer.php → add_action( 'generate_footer', 'generate_construct_footer' ),
 *                            add_action( 'generate_credits', 'generate_add_footer_info' ), filter generate_copyright
 * inc/theme-functions.php → apply_filters( 'generate_sidebar_layout', $layout )
 * اعتبار قالب در کل سایت حذف می‌شود؛ هدر/ناوبری/فوتر GP فقط روی صفحهٔ نخست برداشته می‌شوند
 * (این فرزند header.php/footer.php خودش را دارد، پس این‌ها لایهٔ ایمنی‌اند).
 */
function sa_home_strip_gp_credits() {
	remove_action( 'generate_credits', 'generate_add_footer_info' );
	add_filter( 'generate_copyright', '__return_empty_string' );
}
add_action( 'after_setup_theme', 'sa_home_strip_gp_credits', 20 );

function sa_home_strip_gp_chrome() {
	if ( ! is_front_page() || is_admin() ) {
		return;
	}
	remove_action( 'generate_header', 'generate_construct_header' );
	remove_action( 'generate_after_header', 'generate_add_navigation_after_header', 5 );
	remove_action( 'generate_footer', 'generate_construct_footer' );
	remove_action( 'generate_footer', 'generate_construct_footer_widgets', 5 );
}
add_action( 'wp', 'sa_home_strip_gp_chrome' );

function sa_home_sidebar_layout( $layout ) {
	return is_front_page() ? 'no-sidebar' : $layout;
}
add_filter( 'generate_sidebar_layout', 'sa_home_sidebar_layout' );

/**
 * فاز ۴ M3: برگهٔ قلم خودِ فرزند (assets/css/fonts.css — Vazirmatn متغیر) جایگزین برگهٔ قلم والد می‌شود
 * تا سه فایل ایستا بارگذاری نشوند. روی GeneratePress، gp-bridge همین برگه را مستقیم enqueue می‌کند.
 */
function sa_child_variable_font_style() {
	if ( is_admin() || ! file_exists( SA_CHILD_DIR . 'assets/css/fonts.css' ) ) {
		return;
	}
	if ( wp_style_is( 'sarzaminaryan-fonts', 'registered' ) ) {
		wp_deregister_style( 'sarzaminaryan-fonts' );
	}
	wp_register_style( 'sarzaminaryan-fonts', SA_CHILD_URI . 'assets/css/fonts.css', array(), sa_child_asset_version( 'assets/css/fonts.css' ) );
	wp_enqueue_style( 'sarzaminaryan-fonts' );
}
add_action( 'wp_enqueue_scripts', 'sa_child_variable_font_style', 11 );

/**
 * Add the shared profile-page scope only to province, county and attraction
 * single templates. These are CPT singles, so is_singular() is the correct
 * conditional rather than a page-template check.
 *
 * @param string[] $classes Existing body classes.
 * @return string[]
 */
function sa_child_profile_body_class( $classes ) {
	if ( is_singular( 'province' ) || is_singular( 'city' ) || is_singular( 'attraction' ) ) {
		$classes[] = 'profile-page';
	}

	return array_values( array_unique( $classes ) );
}
add_filter( 'body_class', 'sa_child_profile_body_class', 20 );

/**
 * Rankings hub (v2.53.0): dedicated child page per rankings section —
 * loaded last so it can build on inc/rankings*.php without touching the
 * include list that tools/gp-release/theme.patch patches.
 */
require_once SA_CHILD_DIR . 'inc/rankings-hub.php';

/**
 * Sports hub (v2.55.0): one dedicated child page per province — loaded last,
 * same rule as rankings-hub.
 */
require_once SA_CHILD_DIR . 'inc/sports-hub.php';

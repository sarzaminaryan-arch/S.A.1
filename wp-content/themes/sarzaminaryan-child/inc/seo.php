<?php
/**
 * Built-in SEO (Level 5) + Phase 7 county rules: document title, meta description, canonical, robots, Open Graph / Twitter.
 * Steps aside automatically if a dedicated SEO plugin is ever activated.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Brand name — single source of truth for Phase 7 §6.
 *
 * @return string
 */
function sa_brand_name() {
	return 'سرزمین آریان';
}

/**
 * Home tagline — single source for the site-title suffix, the header
 * tagline, the mobile-nav sub and the home meta description (v2.50.32:
 * repositioned as the city/province ranking & comparison platform).
 *
 * @return string
 */
function sa_home_tagline() {
	return 'رتبه‌بندی و مقایسهٔ شهرهای ایران';
}

/**
 * v2.55.47 — یک‌خط معرفی سایت، تک‌منبع برای داده ساخت‌یافته و متن هویت.
 *
 * گوگل نام سایت را از `WebSite`/`og:site_name`/عنوان/سرخط‌های صفحهٔ نخست می‌سازد
 * و می‌گوید این منابع باید یک چیز بگویند. این تابع همان یک چیز است: برند +
 * معرفی کوتاه مالک («رتبه‌بندی شهرهای ایران») + گسترهٔ پوشش.
 *
 * @since 2.55.47
 * @return string
 */
function sa_site_identity_description() {
	$desc = sa_brand_name() . '؛ ' . sa_home_tagline() . ' در ۴۴ شاخص (۴۳ استانی، ۲۵ شهرستانی) همراه با شناسنامهٔ استان‌ها، شهرستان‌ها، مفاخر و ورزش ایران.';

	return trim( (string) apply_filters( 'sa_site_identity_description', $desc ) );
}

/**
 * Official bundled brand logo — the single source used by the header,
 * footer, Organization schema and the WordPress site icon.
 *
 * The files are intentionally kept inside the theme so a media-library
 * custom-logo or site-icon selection cannot leave an older logo in one
 * part of the site.
 *
 * The owner supplied the new wide lockup on 2026-11-12 ("Sarzamin
 * aryan" lettering beside the dotted Iran map). The artwork is a
 * single-colour mark on a fully transparent background, ratio 2.398:1,
 * so the theme ships two renderings of the same artwork:
 *
 *  - 'light' — white artwork for dark surfaces (header, footer)
 *  - 'dark'  — near-black artwork for light surfaces (schema)
 *
 * Square site icons cannot hold the wide lockup, so 'icon' variants use
 * the Iran map itself, cropped from the same artwork.
 *
 * @param string $variant 'light', 'dark' or 'icon'.
 * @param int    $size    Light: 960 or 480 wide. Dark: 1200 or 600
 *                        wide. Icon: 512, 192 or 96 square. Unknown
 *                        sizes fall back to the largest of the family.
 * @return array{url:string,width:int,height:int}
 */
function sa_brand_logo( $variant = 'light', $size = 0 ) {
	$logos = array(
		'light' => array(
			960 => array( 'file' => 'logo-light-960.webp', 'width' => 960, 'height' => 400 ),
			480 => array( 'file' => 'logo-light-480.webp', 'width' => 480, 'height' => 200 ),
		),
		'dark'  => array(
			1200 => array( 'file' => 'logo-dark-1200.webp', 'width' => 1200, 'height' => 500 ),
			600  => array( 'file' => 'logo-dark-600.webp', 'width' => 600, 'height' => 250 ),
		),
		'icon'  => array(
			512 => array( 'file' => 'icon-dark-512.webp', 'width' => 512, 'height' => 512 ),
			192 => array( 'file' => 'icon-dark-192.webp', 'width' => 192, 'height' => 192 ),
			96  => array( 'file' => 'icon-dark-96.webp', 'width' => 96, 'height' => 96 ),
		),
	);
	if ( ! isset( $logos[ $variant ] ) ) {
		$variant = 'light';
	}
	$set = $logos[ $variant ];
	if ( ! isset( $set[ $size ] ) ) {
		$size = max( array_keys( $set ) );
	}
	$logo = $set[ $size ];
	return array(
		'url'    => SA_CHILD_URI . 'assets/img/' . $logo['file'],
		'width'  => $logo['width'],
		'height' => $logo['height'],
	);
}

/**
 * URL of one official brand-logo variant.
 *
 * @param string $variant 'light', 'dark' or 'icon'.
 * @param int    $size    Variant size (see sa_brand_logo()).
 * @return string
 */
function sa_brand_logo_url( $variant = 'light', $size = 0 ) {
	$logo = sa_brand_logo( $variant, $size );
	return $logo['url'];
}

/**
 * White map icon for dark UI chrome (e.g. the WordPress admin bar).
 *
 * @param int $size 512, 192 or 96.
 * @return string
 */
function sa_brand_icon_light_url( $size = 192 ) {
	$files = array(
		512 => 'icon-light-512.webp',
		192 => 'icon-light-192.webp',
		96  => 'icon-light-96.webp',
	);
	if ( ! isset( $files[ $size ] ) ) {
		$size = 192;
	}
	return SA_CHILD_URI . 'assets/img/' . $files[ $size ];
}

/**
 * Always expose the bundled official logo as the site icon.
 *
 * This also covers the browser favicon, Apple touch icon, admin-bar site
 * icon and REST `site_icon_url` consumers, even when an older site icon
 * is still stored in the WordPress options. Site icons are square, so
 * they use the map-only icon cropped from the lockup artwork.
 *
 * @param string $url     Existing site-icon URL.
 * @param int    $size    Requested icon size.
 * @param int    $blog_id Blog ID (unused; the brand asset is site-wide).
 * @return string
 */
function sa_brand_site_icon_url( $url, $size = 512, $blog_id = 0 ) {
	unset( $url, $blog_id );
	if ( $size >= 256 ) {
		return sa_brand_logo_url( 'icon', 512 );
	}
	if ( $size >= 128 ) {
		return sa_brand_logo_url( 'icon', 192 );
	}
	return sa_brand_logo_url( 'icon', 96 );
}
add_filter( 'site_icon_url', 'sa_brand_site_icon_url', 20, 3 );

/**
 * Print the bundled site-icon tags when WordPress has no stored site icon.
 *
 * When a site icon is stored, core prints its own tags and the
 * site_icon_url filter above points them at the same bundled logo.
 */
function sa_brand_site_icon_fallback() {
	if ( get_option( 'site_icon' ) || ( function_exists( 'is_customize_preview' ) && is_customize_preview() ) ) {
		return;
	}
	printf( '<link rel="icon" href="%s" sizes="32x32">' . "\n", esc_url( sa_brand_logo_url( 'icon', 96 ) ) );
	printf( '<link rel="icon" href="%s" sizes="192x192">' . "\n", esc_url( sa_brand_logo_url( 'icon', 192 ) ) );
	printf( '<link rel="apple-touch-icon" href="%s">' . "\n", esc_url( sa_brand_logo_url( 'icon', 192 ) ) );
	printf( '<meta name="msapplication-TileImage" content="%s">' . "\n", esc_url( sa_brand_logo_url( 'icon', 512 ) ) );
}
add_action( 'wp_head', 'sa_brand_site_icon_fallback', 99 );
add_action( 'admin_head', 'sa_brand_site_icon_fallback', 99 );

/**
 * Ensure site title (blogname) and logo alt use the unified brand.
 * Filters option and bloginfo display.
 */
function sa_brand_filter_blogname( $value ) {
	// Only enforce when value is the old variant or empty; otherwise return unified brand
	// to guarantee consistency across title, logo alt, and Organization schema.
	if ( is_string( $value ) && '' !== trim( $value ) ) {
		// Normalize both old and new variants to canonical.
		$norm = trim( $value );
		// If value contains old brand with "ها" or raw domain name, replace.
		if ( false !== mb_strpos( $norm, 'سرزمین آریایی' ) || preg_match( '~^(?:www\.)?sarzaminaryan\.ir$~i', $norm ) ) {
			return sa_brand_name();
		}
	}
	return $value;
}
add_filter( 'pre_option_blogname', 'sa_brand_filter_blogname' );
add_filter( 'option_blogname', 'sa_brand_filter_blogname' );

/**
 * Another SEO plugin active?
 *
 * @return bool
 */
function sa_seo_plugin_active() {
	return defined( 'WPSEO_VERSION' ) || defined( 'RANK_MATH_VERSION' ) || defined( 'AIOSEO_VERSION' ) || defined( 'SEOPRESS_VERSION' ) || class_exists( 'The_SEO_Framework\\Load' );
}

/**
 * v2.55.9 — Convert ASCII digits to Persian digits inside SEO ranking hooks.
 *
 * @param string|int $val Value to format.
 * @return string
 */
function sa_seo_fa_digits( $val ) {
	if ( function_exists( 'sa_digits' ) ) {
		return sa_digits( (string) $val );
	}
	return str_replace(
		array( '0', '1', '2', '3', '4', '5', '6', '7', '8', '9' ),
		array( '۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹' ),
		(string) $val
	);
}

/**
 * v2.55.9 — Compute verified competitive ranking hooks (population rank,
 * intra-province rank, and top standout indicators) for a county or province
 * strictly from `inc/rankings.php` (never guesses or fabricates numbers).
 *
 * @param string $level `county` or `province`.
 * @param string $slug  Post slug (`post_name`).
 * @return array|null Ranking summary array, or null when unavailable.
 */
/*
 * v2.55.46 (دستور مالک ۲۰۲۶-۱۲-۳۱، بخش TTFB) — نتیجهٔ قلاب رتبه‌بندی حافظه‌ای می‌شود.
 *
 * هر صفحهٔ شهرستان این قلاب را دست‌کم دو بار صدا می‌زند (عنوان و توضیح متا) و هر بار
 * ۷ تا ۱۲ شاخص روی ۴۸۳ ردیف مرتب می‌شد. اکنون نتیجه یک‌بار در هر درخواست (static)
 * و برای درخواست‌های بعدی در کش شیء/ترنزینت نسخه‌دار نگه داشته می‌شود؛ با تغییر
 * `SA_RANKINGS_DATA_UPDATED` کلید عوض می‌شود و دادهٔ کهنه سرو نمی‌شود.
 *
 * @since 2.55.46
 * @param string $level `county` یا `province`.
 * @param string $slug  اسلاگ صفحه یا رکورد.
 * @return array|null
 */
function sa_seo_ranking_hook( $level, $slug ) {
	static $memo = array();

	$level = ( 'province' === $level ) ? 'province' : 'county';
	$slug  = trim( (string) $slug );
	if ( '' === $slug ) {
		return null;
	}

	$memo_key = $level . '|' . $slug;
	if ( array_key_exists( $memo_key, $memo ) ) {
		return $memo[ $memo_key ];
	}

	$version  = defined( 'SA_RANKINGS_DATA_UPDATED' ) ? (string) SA_RANKINGS_DATA_UPDATED : '1';
	$cache_key = 'sa_seo_rh_' . md5( $level . '|' . $slug . '|' . $version );

	$found  = false;
	$cached = null;
	if ( function_exists( 'wp_cache_get' ) ) {
		$cached = wp_cache_get( $cache_key, 'sa_seo_rankhook' );
		$found  = ( false !== $cached );
	}
	if ( ! $found && function_exists( 'get_transient' ) ) {
		$cached = get_transient( $cache_key );
		$found  = ( false !== $cached );
	}
	if ( $found ) {
		$value = ( is_array( $cached ) && ! empty( $cached ) ) ? $cached : null;
		$memo[ $memo_key ] = $value;

		return $value;
	}

	$value = sa_seo_ranking_hook_uncached( $level, $slug );
	$memo[ $memo_key ] = $value;
	if ( function_exists( 'wp_cache_set' ) ) {
		wp_cache_set( $cache_key, null === $value ? array() : $value, 'sa_seo_rankhook', 12 * 3600 );
	}
	if ( function_exists( 'set_transient' ) ) {
		set_transient( $cache_key, null === $value ? array() : $value, 12 * 3600 );
	}

	return $value;
}

/**
 * v2.55.9 — محاسبهٔ خام قلاب رتبه‌بندی (بدون کش). فقط از طریق `sa_seo_ranking_hook()`
 * صدا زده می‌شود تا نتیجه یک‌بار محاسبه و کش شود.
 *
 * @since 2.55.9
 * @param string $level `county` or `province`.
 * @param string $slug  Post slug (`post_name`).
 * @return array|null
 */
function sa_seo_ranking_hook_uncached( $level, $slug ) {
	$level = ( 'province' === $level ) ? 'province' : 'county';
	$slug  = trim( (string) $slug );
	if ( '' === $slug ) {
		return null;
	}
	if ( ! function_exists( 'sa_rankings_dataset_slug' ) || ! function_exists( 'sa_rankings_rank' ) ) {
		return null;
	}
	if ( function_exists( 'sa_rankings_enabled' ) && ! sa_rankings_enabled() ) {
		return null;
	}

	$dataset_slug = (string) sa_rankings_dataset_slug( $level, $slug );
	if ( '' === $dataset_slug ) {
		return null;
	}

	if ( 'province' === $level ) {
		$specs = array(
			'population'             => array( 'short' => 'جمعیت', 'top1' => 'پرجمعیت‌ترین استان', 'dir' => 'desc' ),
			'area_km2'               => array( 'short' => 'مساحت', 'top1' => 'پهناورترین استان', 'dir' => 'desc' ),
			'annual_mean_temp_c'     => array( 'short' => 'گرما', 'top1' => 'گرم‌ترین استان ایران', 'dir' => 'desc' ),
			'annual_precip_mm'       => array( 'short' => 'بارندگی', 'top1' => 'پرباران‌ترین استان', 'dir' => 'desc' ),
			'literacy_rate'          => array( 'short' => 'باسوادی', 'top1' => 'باسوادترین استان', 'dir' => 'desc' ),
			'higher_education_share' => array( 'short' => 'تحصیلات عالی', 'top1' => 'تحصیل‌کرده‌ترین استان', 'dir' => 'desc' ),
			'unemployment_rate'      => array( 'short' => 'کم‌بیکاری', 'top1' => 'کم‌بیکاری‌ترین استان', 'dir' => 'asc' ),
			'lfs_unemployment'       => array( 'short' => 'کم‌بیکاری', 'top1' => 'کم‌بیکاری‌ترین استان', 'dir' => 'asc' ),
			'world_honors_total'     => array( 'short' => 'افتخارات جهانی', 'top1' => 'پرافتخارترین استان', 'dir' => 'desc' ),
			'antiquity'              => array( 'short' => 'اصالت', 'top1' => 'قدیمی‌ترین استان', 'dir' => 'desc' ),
			'annual_solar_kwh_m2'    => array( 'short' => 'تابش آفتاب', 'top1' => 'آفتابی‌ترین استان', 'dir' => 'desc' ),
			'sis'                    => array( 'short' => 'شاخص سرزمین', 'top1' => 'برترین استان ایران', 'dir' => 'desc' ),
		);
	} else {
		$specs = array(
			'population'             => array( 'short' => 'جمعیت', 'top1' => 'پرجمعیت‌ترین شهرستان ایران', 'dir' => 'desc' ),
			'literacy_rate'          => array( 'short' => 'باسوادی', 'top1' => 'باسوادترین شهرستان ایران', 'dir' => 'desc' ),
			'higher_education_share' => array( 'short' => 'تحصیلات عالی', 'top1' => 'تحصیل‌کرده‌ترین شهرستان ایران', 'dir' => 'desc' ),
			'urban_share'            => array( 'short' => 'شهرنشینی', 'top1' => 'شهری‌ترین شهرستان ایران', 'dir' => 'desc' ),
			'unemployment_rate'      => array( 'short' => 'کم‌بیکاری', 'top1' => 'کم‌بیکاری‌ترین شهرستان ایران', 'dir' => 'asc' ),
			'antiquity'              => array( 'short' => 'اصالت', 'top1' => 'قدیمی‌ترین شهرستان ایران', 'dir' => 'desc' ),
			'sis'                    => array( 'short' => 'شاخص سرزمین', 'top1' => 'برترین شهرستان ایران', 'dir' => 'desc' ),
		);
	}

	$ranked = array();
	foreach ( $specs as $key => $meta ) {
		$dir = function_exists( 'sa_rankings_indicator_direction' )
			? (string) sa_rankings_indicator_direction( $key )
			: $meta['dir'];
		if ( 'asc' !== $dir && 'desc' !== $dir ) {
			$dir = $meta['dir'];
		}
		$r = sa_rankings_rank( $level, $dataset_slug, $key, $dir );
		if ( is_array( $r ) && ! empty( $r['rank'] ) && ! empty( $r['total'] ) ) {
			$ranked[ $key ] = array(
				'key'   => $key,
				'rank'  => (int) $r['rank'],
				'total' => (int) $r['total'],
				'short' => $meta['short'],
				'top1'  => $meta['top1'],
			);
		}
	}

	if ( empty( $ranked ) ) {
		return null;
	}

	$pop       = isset( $ranked['population'] ) ? $ranked['population'] : null;
	$prov_pop  = null;
	if ( 'county' === $level && $pop && function_exists( 'sa_rankings_province_rank' ) ) {
		$pr = sa_rankings_province_rank( $dataset_slug, 'population', 'desc' );
		if ( is_array( $pr ) && ! empty( $pr['rank'] ) && ! empty( $pr['total'] ) ) {
			$prov_pop = array(
				'rank'  => (int) $pr['rank'],
				'total' => (int) $pr['total'],
			);
		}
	}

	$spotlights = array_values( $ranked );
	usort(
		$spotlights,
		static function ( $a, $b ) {
			if ( $a['rank'] === $b['rank'] ) {
				// Prefer broader coverage (e.g. 429 counties over 98) and population on ties.
				if ( 'population' === $a['key'] ) {
					return -1;
				}
				if ( 'population' === $b['key'] ) {
					return 1;
				}
				return $b['total'] <=> $a['total'];
			}
			return $a['rank'] <=> $b['rank'];
		}
	);

	// Prefer a non-population standout for the secondary hook so the title/meta shows two distinct angles.
	$non_pop = array_values(
		array_filter(
			$spotlights,
			static function ( $item ) {
				return 'population' !== $item['key'];
			}
		)
	);

	return array(
		'level'      => $level,
		'slug'       => $dataset_slug,
		'pop'        => $pop,
		'prov_pop'   => $prov_pop,
		'best'       => $spotlights[0],
		'best_alt'   => isset( $non_pop[0] ) ? $non_pop[0] : null,
		'second_alt' => isset( $non_pop[1] ) ? $non_pop[1] : null,
		'indicators' => 'province' === $level ? 43 : 25,
	);
}

/**
 * v2.55.46 (دستور مالک ۲۰۲۶-۱۲-۳۱) — سقف نویسهٔ عنوان الگو.
 *
 * سقف قبلی ۷۲ بود و در خزش زندهٔ ۲۰۲۶-۱۲-۳۰ روی ۷۶۴ صفحه، ۵۰۵ عنوان بلندتر از
 * ۶۰ نویسه و ۶ عنوان بلندتر از ۷۲ نویسه دیده شد. سقف با فیلتر قابل تغییر است تا
 * اگر مالک روزی عدد دیگری خواست، فقط یک فیلتر عوض شود.
 *
 * @since 2.55.46
 * @return int
 */
function sa_seo_title_limit() {
	$limit = function_exists( 'apply_filters' ) ? (int) apply_filters( 'sa_seo_title_limit', 60 ) : 60;

	return $limit > 0 ? $limit : 60;
}

/**
 * v2.55.46 — کوتاه‌کردن عنوان به سقف نویسه، بدون شکستن کلمه.
 *
 * اگر عنوان از سقف بلندتر باشد، در نزدیک‌ترین مرز کلمه پیش از سقف بریده می‌شود و
 * نشانه‌ها/حروف ربط دنباله («،»، «؛»، «|»، «-»، «–»، «و»، «در»، «با»، «از»، «به»، «بر»)
 * پاک می‌شوند تا عنوان نیمه‌کاره و بی‌معنا نماند.
 *
 * @since 2.55.46
 * @param string   $title عنوان ورودی.
 * @param int|null $max   سقف نویسه (پیش‌فرض: sa_seo_title_limit()).
 * @return string
 */
function sa_seo_trim_title( $title, $max = null ) {
	$title = trim( (string) preg_replace( '/[ \t\x{00A0}]{2,}/u', ' ', (string) $title ) );
	$max   = null === $max ? sa_seo_title_limit() : (int) $max;
	if ( '' === $title || $max < 1 || mb_strlen( $title, 'UTF-8' ) <= $max ) {
		return $title;
	}

	$cut = mb_substr( $title, 0, $max, 'UTF-8' );
	$pos = mb_strrpos( $cut, ' ', 0, 'UTF-8' );
	if ( false !== $pos && $pos > 10 ) {
		$cut = mb_substr( $cut, 0, $pos, 'UTF-8' );
	}

	$cut = (string) preg_replace( '~[\s،؛,;|\-–—:/]+$~u', '', $cut );
	// حروف ربط/حروف اضافهٔ دنباله که جمله را نیمه‌کاره می‌گذارند.
	$cut = (string) preg_replace( '~\s+(?:و|یا|در|با|از|به|بر|که|تا|برای)$~u', '', $cut );
	$cut = (string) preg_replace( '~[\s،؛,;|\-–—:/]+$~u', '', $cut );

	return '' !== $cut ? $cut : mb_substr( $title, 0, $max, 'UTF-8' );
}

/**
 * v2.55.46 — عنوان دست‌نویس برای ۱۲ موردی که در خزش زنده بلندترین‌ها بودند.
 *
 * کلید = slug نوشته، مقدار = عنوان نهایی ≤۶۰ نویسه (بدون نام سایت). این نقشه فقط
 * عنوان‌هایی را جایگزین می‌کند که متای `sa_seo_title` آن‌ها از سقف بلندتر است؛ وقتی
 * متای نوشته در پیشخوان کوتاه شد، همان مقدار دست می‌دهد و این ردیف بی‌اثر می‌شود.
 *
 * @since 2.55.46
 * @return array<string,string>
 */
function sa_seo_title_overrides() {
	$map = array(
		'veresk-bridge'            => 'پل ورسک؛ تاریخچه مهندسی و بهترین نقطه عکاسی',
		'tangeh-vashi'             => 'تنگه واشی فیروزکوه؛ مسیر، کتیبه و فصل بازدید',
		'varamin-jameh-mosque'     => 'مسجد جامع ورامین؛ معماری ایلخانی و ساعت بازدید',
		'afjeh-carrot-plain'       => 'افجه و دشت هویج لواسان؛ مسیر پیاده‌روی و آبشار',
		'tabiat-bridge'            => 'پل طبیعت تهران؛ دسترسی با مترو و ساعت کاری',
		'chitgar-lake'             => 'دریاچه چیتگر تهران؛ بام‌لند، دوچرخه و مترو',
		'abali-ski-resort'         => 'پیست اسکی آبعلی؛ مسیر جاده هراز و امکانات',
		'joughin-mound-shahriari'  => 'تپه جوقین شهریار؛ قلعه ساسانی و فصل شکوفه',
		'azadi-tower'              => 'برج آزادی تهران؛ معماری، موزه و مسیر مترو',
		'tehran-grand-bazaar'      => 'بازار بزرگ تهران؛ راسته‌ها، تیمچه و مترو',
		'darband-darakeh'          => 'دربند و درکه تهران؛ مقایسه مسیر و کوهپیمایی',
		'tar-havir-lakes'          => 'دریاچه تار و هویر دماوند؛ جاده، فصل و کمپینگ',
	);

	return (array) apply_filters( 'sa_seo_title_overrides', $map );
}

/**
 * v2.41.0 + v2.55.9 + v2.55.46 — Build CTR-optimized county <title> matching real Iranian Search
 * Console intents («کجاست؟») while leading with a verified national ranking & comparison
 * hook when `$ranking` is provided (keeping ≤ 72 chars overall).
 *
 * When `$ranking` is null/empty (e.g. county missing census row or standalone legacy
 * checks), falls back to the classic intent-matched title format.
 *
 * @param string     $county_name   County display name without leading «شهرستان».
 * @param string     $province_name Province display name without leading «استان».
 * @param string     $site          Brand name (defaults to sa_brand_name()).
 * @param array|null $ranking       Optional output of sa_seo_ranking_hook( 'county', $slug ).
 * @return string
 */
function sa_seo_city_title( $county_name, $province_name, $site = '', $ranking = null ) {
	$county_name   = trim( (string) preg_replace( '~^شهرستان[\s\x{200C}]+~u', '', trim( (string) $county_name ) ) );
	$province_name = trim( (string) preg_replace( '~^استان[\s\x{200C}]+~u', '', trim( (string) $province_name ) ) );
	$site          = '' !== trim( (string) $site ) ? trim( (string) $site ) : sa_brand_name();

	if ( '' === $county_name ) {
		return $site;
	}

	$max = sa_seo_title_limit();
	$candidates = array();

	if ( is_array( $ranking ) && ( ! empty( $ranking['best'] ) || ! empty( $ranking['pop'] ) ) ) {
		$ind_fa   = sa_seo_fa_digits( isset( $ranking['indicators'] ) ? (int) $ranking['indicators'] : 25 );
		$pop      = isset( $ranking['pop'] ) && is_array( $ranking['pop'] ) ? $ranking['pop'] : null;
		$best     = isset( $ranking['best'] ) && is_array( $ranking['best'] ) ? $ranking['best'] : null;
		$best_alt = isset( $ranking['best_alt'] ) && is_array( $ranking['best_alt'] ) ? $ranking['best_alt'] : null;

		// v2.55.46 — نام سایت از عنوان شهرستان حذف شد و سقف ۶۰ نویسه است.
		if ( $best && 1 === (int) $best['rank'] && ! empty( $best['top1'] ) ) {
			$candidates[] = sprintf( '%s کجاست؟ %s و مقایسه %s شاخص', $county_name, $best['top1'], $ind_fa );
			$candidates[] = sprintf( '%s کجاست؟ %s', $county_name, $best['top1'] );
		}

		if ( $pop && $best_alt && (int) $best_alt['rank'] < (int) $pop['rank'] && (int) $best_alt['rank'] <= 25 ) {
			$pr           = sa_seo_fa_digits( (int) $pop['rank'] );
			$br           = sa_seo_fa_digits( (int) $best_alt['rank'] );
			$candidates[] = sprintf( 'شهرستان %s کجاست؟ رتبه %s جمعیت و %s %s', $county_name, $pr, $br, $best_alt['short'] );
			$candidates[] = sprintf( '%s کجاست؟ رتبه %s جمعیت، %s %s', $county_name, $pr, $br, $best_alt['short'] );
			$candidates[] = sprintf( '%s کجاست؟ رتبه %s %s کشور', $county_name, $br, $best_alt['short'] );
		}

		if ( $pop ) {
			$pr           = sa_seo_fa_digits( (int) $pop['rank'] );
			$candidates[] = sprintf( '%s کجاست؟ رتبه %s کشور در جمعیت و مقایسه %s شاخص', $county_name, $pr, $ind_fa );
			$candidates[] = sprintf( '%s کجاست؟ رتبه %s جمعیت و مقایسه %s شاخص', $county_name, $pr, $ind_fa );
			$candidates[] = sprintf( '%s کجاست؟ رتبه %s کشور در جمعیت', $county_name, $pr );
		} elseif ( $best ) {
			$br           = sa_seo_fa_digits( (int) $best['rank'] );
			$candidates[] = sprintf( '%s کجاست؟ رتبه %s %s', $county_name, $br, $best['short'] );
		}
	}

	$same_as_province = ( '' === $province_name || 'ایران' === $province_name || $county_name === $province_name );

	if ( $same_as_province ) {
		$candidates[] = sprintf( 'شهرستان %s کجاست؟ جمعیت، نقشه و جاهای دیدنی', $county_name );
		$candidates[] = sprintf( 'شهرستان %s کجاست؟ نقشه، جمعیت و دیدنی‌ها', $county_name );
	} else {
		$candidates[] = sprintf( 'شهرستان %s کجاست؟ جمعیت، نقشه و جاهای دیدنی (%s)', $county_name, $province_name );
		$candidates[] = sprintf( 'شهرستان %s کجاست؟ جمعیت و جاهای دیدنی (%s)', $county_name, $province_name );
		$candidates[] = sprintf( 'شهرستان %s کجاست؟ جمعیت، نقشه و جاهای دیدنی', $county_name );
		$candidates[] = sprintf( 'شهرستان %s کجاست؟ نقشه، جمعیت و دیدنی‌ها', $county_name );
	}

	foreach ( $candidates as $cand ) {
		$cand = trim( (string) $cand );
		if ( '' !== $cand && mb_strlen( $cand, 'UTF-8' ) <= $max ) {
			return $cand;
		}
	}

	// آخرین چاره: کوتاه‌ترین نامزدی که ساخته شد، تا سقف نویسه بریده می‌شود.
	$shortest = (string) end( $candidates );

	return '' !== $shortest ? sa_seo_trim_title( $shortest, $max ) : $site;
}

/**
 * v2.55.7 + v2.55.9 — Build CTR-optimized province <title> matching «کجاست؟» intent
 * and leading with a verified national ranking/comparison hook when `$ranking` is
 * supplied (keeping ≤ 72 chars and preserving the `|` separator and brand name).
 *
 * @param string     $province_name Province display name without leading «استان».
 * @param string     $site          Brand name (defaults to sa_brand_name()).
 * @param array|null $ranking       Optional output of sa_seo_ranking_hook( 'province', $slug ).
 * @return string
 */
function sa_seo_province_title( $province_name, $site = '', $ranking = null ) {
	$province_name = trim( (string) preg_replace( '~^استان[\s\x{200C}]+~u', '', trim( (string) $province_name ) ) );
	$site          = '' !== trim( (string) $site ) ? trim( (string) $site ) : sa_brand_name();

	if ( '' === $province_name ) {
		return $site;
	}

	$max        = sa_seo_title_limit();
	$candidates = array();

	if ( is_array( $ranking ) && ( ! empty( $ranking['best'] ) || ! empty( $ranking['pop'] ) ) ) {
		$ind_fa   = sa_seo_fa_digits( isset( $ranking['indicators'] ) ? (int) $ranking['indicators'] : 43 );
		$pop      = isset( $ranking['pop'] ) && is_array( $ranking['pop'] ) ? $ranking['pop'] : null;
		$best     = isset( $ranking['best'] ) && is_array( $ranking['best'] ) ? $ranking['best'] : null;
		$best_alt = isset( $ranking['best_alt'] ) && is_array( $ranking['best_alt'] ) ? $ranking['best_alt'] : null;

		// v2.55.46 — نام سایت از عنوان استان هم حذف شد و سقف ۶۰ نویسه است.
		if ( $best && 1 === (int) $best['rank'] && ! empty( $best['top1'] ) ) {
			if ( $pop && 'population' !== $best['key'] ) {
				$pr           = sa_seo_fa_digits( (int) $pop['rank'] );
				$candidates[] = sprintf( 'استان %s کجاست؟ %s، رتبه %s جمعیت', $province_name, $best['top1'], $pr );
			}
			$candidates[] = sprintf( 'استان %s کجاست؟ %s', $province_name, $best['top1'] );
		}

		if ( $best_alt && (int) $best_alt['rank'] <= 15 ) {
			$br           = sa_seo_fa_digits( (int) $best_alt['rank'] );
			$candidates[] = sprintf( 'استان %s کجاست؟ رتبه %s %s کشور', $province_name, $br, $best_alt['short'] );
		}

		if ( $pop ) {
			$pr           = sa_seo_fa_digits( (int) $pop['rank'] );
			$candidates[] = sprintf( 'استان %s کجاست؟ رتبه %s جمعیت و مقایسه %s شاخص', $province_name, $pr, $ind_fa );
			$candidates[] = sprintf( 'استان %s کجاست؟ رتبه %s جمعیت', $province_name, $pr );
		}
	}

	$candidates[] = sprintf( 'استان %s کجاست؟ نقشه، شهرستان‌ها و جاهای دیدنی', $province_name );
	$candidates[] = sprintf( 'استان %s کجاست؟ نقشه، شهرها و دیدنی‌ها', $province_name );
	$candidates[] = sprintf( 'استان %s کجاست؟ نقشه و دیدنی‌ها', $province_name );

	foreach ( $candidates as $cand ) {
		$cand = trim( (string) $cand );
		if ( '' !== $cand && mb_strlen( $cand, 'UTF-8' ) <= $max ) {
			return $cand;
		}
	}

	$shortest = (string) end( $candidates );

	return '' !== $shortest ? sa_seo_trim_title( $shortest, $max ) : $site;
}

/**
 * Compute the SEO title for the current view.
 *
 * @return string
 */
function sa_seo_title() {
	$site = sa_brand_name();
	// v2.55.47 — نام سایت تک‌منبع است؛ عنوان سایت وردپرس («سرزمین ایرانی ها» در خوراک
	// و پوستهٔ قدیم) هرگز به عنوان/برند نشت نمی‌کند.
	if ( '' === $site ) {
		$site = get_bloginfo( 'name' );
	}
	if ( is_front_page() ) {
		$custom = is_singular() ? get_post_meta( get_queried_object_id(), 'sa_seo_title', true ) : '';
		if ( $custom ) {
			return $custom;
		}
		$desc = function_exists( 'sa_home_tagline' ) ? sa_home_tagline() : get_bloginfo( 'description' );
		return $desc ? $site . ' | ' . $desc : $site;
	}
	if ( function_exists( 'sa_is_dashboard_request' ) && sa_is_dashboard_request() && ! is_singular() ) {
		return 'داشبورد جامع گردشگری و نقشه تعاملی ایران | ' . $site;
	}
	if ( is_singular() ) {
		$id   = get_queried_object_id();
		$post = get_queried_object();
		// v2.55.46 (دستور مالک ۲۰۲۶-۱۲-۳۱) — عنوان دست‌نویس ۱۲ مورد بلند (خزش ۲۰۲۶-۱۲-۳۰).
		if ( $post && ! empty( $post->post_name ) && function_exists( 'sa_seo_title_overrides' ) ) {
			$sa_overrides = sa_seo_title_overrides();
			if ( isset( $sa_overrides[ (string) $post->post_name ] ) ) {
				$sa_override = trim( (string) $sa_overrides[ (string) $post->post_name ] );
				if ( '' !== $sa_override ) {
					return sa_seo_trim_title( $sa_override );
				}
			}
		}
		// v2.55.5: dedicated sports-hub / province titles (helper returns
		// '' for every other page, so archive/city behaviour is untouched).
		if ( function_exists( 'sa_sports_seo_title' ) ) {
			$sports_title = sa_sports_seo_title( $post );
			if ( '' !== $sports_title ) {
				return $sports_title . ' | ' . $site;
			}
		}
		// v2.55.13: dedicated rankings hub and 9 child-page titles.
		if ( function_exists( 'sa_rankings_seo_title' ) ) {
			$rankings_title = sa_rankings_seo_title( $post );
			if ( '' !== $rankings_title ) {
				return $rankings_title . ' | ' . $site;
			}
		}
		// Phase 7 §3 + v2.41.0 + v2.55.9: intent-matched county title with verified ranking hook.
		if ( $post && 'city' === $post->post_type ) {
			$county_name = function_exists( 'sa_county_name' ) ? sa_county_name( $post->ID, false ) : get_the_title( $post );
			$county_name = trim( (string) $county_name );
			if ( '' === $county_name ) {
				$county_name = get_the_title( $post );
			}
			$province      = sa_get_parent( $post->ID, 'province' );
			$province_name = '';
			if ( $province ) {
				$province_name = function_exists( 'sa_province_name_for_post' ) ? sa_province_name_for_post( $province, false ) : get_the_title( $province );
				$province_name = trim( (string) $province_name );
			}
			if ( '' === $province_name ) {
				$province_name = 'ایران';
			}
			$city_slug = isset( $post->post_name ) ? (string) $post->post_name : '';
			$ranking   = sa_seo_ranking_hook( 'county', $city_slug );
			return sa_seo_city_title( $county_name, $province_name, $site, $ranking );
		}
		$custom = get_post_meta( $id, 'sa_seo_title', true );
		if ( $custom ) {
			return sa_seo_dedupe_brand_title( (string) $custom, $site );
		}
		// v2.55.7 + v2.55.9: عنوان پیش‌فرض استان‌ها با نیت «کجاست؟» و قلاب رتبه‌بندی واقعی.
		if ( $post && 'province' === $post->post_type ) {
			$province_name = function_exists( 'sa_province_name_for_post' ) ? sa_province_name_for_post( $post, false ) : get_the_title( $post );
			$province_name = trim( (string) $province_name );
			if ( '' === $province_name ) {
				$province_name = get_the_title( $post );
			}
			$prov_slug = isset( $post->post_name ) ? (string) $post->post_name : '';
			$ranking   = sa_seo_ranking_hook( 'province', $prov_slug );
			return sa_seo_province_title( $province_name, $site, $ranking );
		}
		$name = sa_seo_strip_trailing_brand( (string) get_the_title( $post ), $site );
		if ( sa_is_entity( $post ) ) {
			$parent = null;
			if ( 'city' === $post->post_type ) {
				$parent = sa_get_parent( $post->ID, 'province' );
			} elseif ( in_array( $post->post_type, array( 'attraction', 'local_food', 'souvenir', 'accommodation' ), true ) ) {
				$parent = sa_get_parent( $post->ID, 'city' );
			}
			$type_word = array(
				'province'     => 'راهنمای سفر به استان',
				'city'         => 'راهنمای سفر به',
				'attraction'   => '',
				'travel_route' => 'مسیر سفر',
				'local_food'   => 'غذای محلی',
				'souvenir'     => 'سوغات',
			);
			$prefix    = isset( $type_word[ $post->post_type ] ) ? $type_word[ $post->post_type ] : '';
			$title     = trim( $prefix . ' ' . $name );
			if ( $parent ) {
				$title .= ' | ' . get_the_title( $parent );
			}
			return sa_seo_dedupe_brand_title( $title . ' | ' . $site, $site );
		}
		return sa_seo_dedupe_brand_title( $name . ' | ' . $site, $site );
	}
	if ( is_home() ) {
		$blog = (int) get_option( 'page_for_posts' );
		return ( $blog ? get_the_title( $blog ) : 'وبلاگ' ) . ' | ' . $site;
	}
	if ( is_post_type_archive() ) {
		$archive_label = trim( (string) post_type_archive_title( '', false ) );
		if ( is_post_type_archive( 'attraction' ) ) {
			return 'گنجینه دیدنی‌ها و جاذبه‌های گردشگری ایران | ' . $site;
		}
		if ( is_post_type_archive( 'province' ) ) {
			return 'رتبه‌بندی و مقایسه ۳۱ استان ایران در ۴۳ شاخص رسمی | ' . $site;
		}
		if ( is_post_type_archive( 'city' ) ) {
			return 'رتبه‌بندی و مقایسه ۴۸۳ شهرستان ایران در ۲۵ شاخص | ' . $site;
		}
		$archive_label = (string) preg_replace( '/ها$/u', 'های', $archive_label );
		return $archive_label . ' ایران | ' . $site;
	}
	if ( is_tax( 'province_tax' ) ) {
		return 'راهنمای سفر به استان ' . single_term_title( '', false ) . ' | ' . $site;
	}
	if ( is_archive() ) {
		return wp_strip_all_tags( get_the_archive_title() ) . ' | ' . $site;
	}
	if ( is_search() ) {
		return 'جست‌وجو: ' . get_search_query() . ' | ' . $site;
	}
	if ( is_404() ) {
		return 'صفحه پیدا نشد | ' . $site;
	}
	if ( is_author() ) {
		return 'نوشته‌های ' . get_the_author() . ' | ' . $site;
	}
	if ( is_date() ) {
		return wp_strip_all_tags( get_the_archive_title() ) . ' | ' . $site;
	}
	return ''; // unknown view → let core build the title (must NOT call wp_get_document_title() here).
}

/**
 * Lead text for a city post (for meta description, Phase 7 §3).
 *
 * @param int $post_id Post ID.
 * @return string
 */
function sa_get_city_lead( $post_id ) {
	$post_id = (int) $post_id;
	// Prefer excerpt (lead paragraph in county profile)
	if ( has_excerpt( $post_id ) ) {
		$ex = get_the_excerpt( $post_id );
		$ex = wp_strip_all_tags( strip_shortcodes( $ex ), true );
		$ex = trim( (string) $ex );
		if ( '' !== $ex && ( ! function_exists( 'sa_is_css_leak_text' ) || ! sa_is_css_leak_text( $ex ) ) ) {
			return $ex;
		}
	}
	$content = (string) get_post_field( 'post_content', $post_id );
	if ( '' === trim( $content ) ) {
		return '';
	}
	$content = (string) preg_replace( '@<(style|script|svg)\b[^>]*>.*?</\1>@si', ' ', $content );
	$text    = strip_shortcodes( $content );
	$text    = wp_strip_all_tags( $text, true );
	$text    = html_entity_decode( $text, ENT_QUOTES, 'UTF-8' );
	$text    = trim( preg_replace( '/\s+/u', ' ', $text ) );
	if ( function_exists( 'sa_is_css_leak_text' ) && sa_is_css_leak_text( $text ) ) {
		return '';
	}
	return $text;
}

/**
 * Truncate to 155 chars with word boundary (Phase 7 §3).
 *
 * @param string $text Text.
 * @return string
 */
function sa_truncate_to_155( $text ) {
	$text = trim( (string) $text );
	if ( '' === $text ) {
		return '';
	}
	// Normalize whitespace
	$text = preg_replace( '/\s+/u', ' ', $text );
	if ( mb_strlen( $text ) <= 155 ) {
		return $text;
	}
	$cut = mb_substr( $text, 0, 155 );
	// Try to cut at last space to avoid half-word
	$last_space = mb_strrpos( $cut, ' ' );
	if ( false !== $last_space && $last_space > 100 ) {
		$cut = mb_substr( $cut, 0, $last_space );
	}
	return trim( $cut );
}

/**
 * v2.22.76 — آیا متن جای خالیِ داده دارد؟ (مثل «مساحت — کیلومتر مربع» در توضیح‌های
 * قالبی‌ای که داده‌شان نبود). چنین توضیحی کنار گذاشته می‌شود و نامزد بعدی می‌آید.
 * خط تیرهٔ نگارشی عادی (مثل «بکنی — راهنمای») جای خالی نیست.
 *
 * @param string $text متن.
 * @return bool
 */
function sa_seo_has_placeholder( $text ) {
	$text = (string) $text;
	if ( preg_match( '/(?:مساحت|جمعیت|تأسیس|تاسیس|ارتفاع|فاصله)\s*[—–]/u', $text ) ) {
		return true;
	}
	return (bool) preg_match( '/(?:^|\s)[—–]\s*(?:کیلومتر|نفر|متر|سال|،|\.|$)/u', $text );
}

/**
 * v2.22.75 — نخستین توضیحِ کامل از میان نامزدها (هر کدام به ۱۵۵ نویسه بریده می‌شود).
 * «کامل» یعنی دست‌کم ۷۰ نویسه؛ اگر هیچ‌کدام نبود، نخستین نامزد ناخالی.
 *
 * @param string[] $candidates نامزدها به ترتیب اولویت.
 * @return string
 */
function sa_seo_city_pick_description( array $candidates ) {
	$first = '';
	foreach ( $candidates as $c ) {
		$c = trim( (string) sa_truncate_to_155( trim( wp_strip_all_tags( (string) $c ) ) ) );
		if ( '' === $c || sa_seo_has_placeholder( $c ) ) {
			continue;
		}
		if ( mb_strlen( $c, 'UTF-8' ) >= 70 ) {
			return $c;
		}
		if ( '' === $first ) {
			$first = $c;
		}
	}
	return $first;
}

/**
 * v2.41.0 — Detect generic low-CTR boilerplate county descriptions
 * (e.g. «یکی از شهرستان‌های X با جغرافیای ویژه است») so fact-packed
 * structured descriptions can replace them automatically.
 *
 * @param string $text Candidate description text.
 * @return bool
 */
function sa_seo_is_boilerplate_city_desc( $text ) {
	$text = trim( wp_strip_all_tags( (string) $text ) );
	if ( '' === $text ) {
		return false;
	}
	if ( preg_match( '/یکی از شهرستان‌های\s+.+?\s+با\s+(?:پیشینه و\s+)?جغرافیای ویژه/u', $text ) ) {
		return true;
	}
	if ( false !== mb_strpos( $text, 'راهنمای سفر، دیدنی‌ها، سوغات، مسیر دسترسی و اطلاعات جمعیتی با تمرکز بر مرکز شهرستان' ) ) {
		return true;
	}
	return false;
}

/**
 * v2.55.9 — Build a ≤ 155-char ranking & comparison meta description for a county
 * from verified `sa_seo_ranking_hook()` data (population rank in Iran + province,
 * top standout indicators, and 25-indicator comparison hook).
 *
 * @param string $name     County display name without leading «شهرستان».
 * @param string $province Province display name without leading «استان».
 * @param array  $ranking  Output of sa_seo_ranking_hook( 'county', $slug ).
 * @return string
 */
function sa_seo_city_rank_description( $name, $province, array $ranking ) {
	$name     = trim( (string) preg_replace( '~^شهرستان[\s\x{200C}]+~u', '', (string) $name ) );
	$province = trim( (string) preg_replace( '~^استان[\s\x{200C}]+~u', '', (string) $province ) );
	if ( '' === $name ) {
		return '';
	}

	$ind_fa   = sa_seo_fa_digits( isset( $ranking['indicators'] ) ? (int) $ranking['indicators'] : 25 );
	$pop      = isset( $ranking['pop'] ) && is_array( $ranking['pop'] ) ? $ranking['pop'] : null;
	$prov_pop = isset( $ranking['prov_pop'] ) && is_array( $ranking['prov_pop'] ) ? $ranking['prov_pop'] : null;
	$best_alt = isset( $ranking['best_alt'] ) && is_array( $ranking['best_alt'] ) ? $ranking['best_alt'] : null;
	$sec_alt  = isset( $ranking['second_alt'] ) && is_array( $ranking['second_alt'] ) ? $ranking['second_alt'] : null;

	$lead = '' !== $province
		? sprintf( 'شهرستان %s در استان %s', $name, $province )
		: sprintf( 'شهرستان %s', $name );

	$facts = array();
	if ( $pop ) {
		$pr = sa_seo_fa_digits( (int) $pop['rank'] );
		$pt = sa_seo_fa_digits( (int) $pop['total'] );
		if ( $prov_pop ) {
			$facts[] = sprintf( 'رتبه %s جمعیت در %s شهرستان ایران (%s استان)', $pr, $pt, sa_seo_fa_digits( (int) $prov_pop['rank'] ) );
		} else {
			$facts[] = sprintf( 'رتبه %s جمعیت در %s شهرستان ایران', $pr, $pt );
		}
	}

	$alts = array();
	if ( $best_alt ) {
		$alts[] = sprintf( '%s %s', sa_seo_fa_digits( (int) $best_alt['rank'] ), $best_alt['short'] );
	}
	if ( $sec_alt ) {
		$alts[] = sprintf( '%s %s', sa_seo_fa_digits( (int) $sec_alt['rank'] ), $sec_alt['short'] );
	}
	if ( ! empty( $alts ) ) {
		$facts[] = 'رتبه ' . implode( ' و ', $alts );
	}

	if ( empty( $facts ) ) {
		return '';
	}

	$core = $lead . '؛ ' . implode( '، ', $facts );
	$ctas = array(
		sprintf( '. مقایسه با شهرهای دیگر در %s شاخص رسمی و نقشه.', $ind_fa ),
		sprintf( '. مقایسه در %s شاخص رسمی و نقشه.', $ind_fa ),
		sprintf( '. مقایسه در %s شاخص رسمی.', $ind_fa ),
		'. مقایسهٔ شهرها و نقشه.',
	);
	foreach ( $ctas as $cta ) {
		if ( mb_strlen( $core . $cta, 'UTF-8' ) <= 155 ) {
			return $core . $cta;
		}
	}

	// Trim secondary stat before truncating hard.
	if ( count( $facts ) > 1 ) {
		$short_core = $lead . '؛ ' . $facts[0];
		foreach ( $ctas as $cta ) {
			if ( mb_strlen( $short_core . $cta, 'UTF-8' ) <= 155 ) {
				return $short_core . $cta;
			}
		}
	}

	return sa_truncate_to_155( $core . '.' );
}

/**
 * v2.55.9 — Build a ≤ 155-char ranking & comparison meta description for a province
 * from verified `sa_seo_ranking_hook()` data.
 *
 * @param string $province Province display name without leading «استان».
 * @param array  $ranking  Output of sa_seo_ranking_hook( 'province', $slug ).
 * @return string
 */
function sa_seo_province_rank_description( $province, array $ranking ) {
	$province = trim( (string) preg_replace( '~^استان[\s\x{200C}]+~u', '', (string) $province ) );
	if ( '' === $province ) {
		return '';
	}

	$ind_fa   = sa_seo_fa_digits( isset( $ranking['indicators'] ) ? (int) $ranking['indicators'] : 43 );
	$pop      = isset( $ranking['pop'] ) && is_array( $ranking['pop'] ) ? $ranking['pop'] : null;
	$best     = isset( $ranking['best'] ) && is_array( $ranking['best'] ) ? $ranking['best'] : null;
	$best_alt = isset( $ranking['best_alt'] ) && is_array( $ranking['best_alt'] ) ? $ranking['best_alt'] : null;
	$sec_alt  = isset( $ranking['second_alt'] ) && is_array( $ranking['second_alt'] ) ? $ranking['second_alt'] : null;

	$parts = array();
	if ( $best && 1 === (int) $best['rank'] && ! empty( $best['top1'] ) ) {
		$parts[] = $best['top1'];
		if ( $sec_alt && $best_alt && 'population' !== $best['key'] && $sec_alt['key'] !== $best['key'] ) {
			$parts[] = sprintf( 'رتبه %s %s', sa_seo_fa_digits( (int) $sec_alt['rank'] ), $sec_alt['short'] );
		}
	} else {
		if ( $best_alt ) {
			$parts[] = sprintf( 'رتبه %s %s', sa_seo_fa_digits( (int) $best_alt['rank'] ), $best_alt['short'] );
		}
		if ( $sec_alt ) {
			$parts[] = sprintf( '%s %s', sa_seo_fa_digits( (int) $sec_alt['rank'] ), $sec_alt['short'] );
		}
	}

	$pop_bit = $pop
		? sprintf( ' (%s جمعیت در %s استان)', sa_seo_fa_digits( (int) $pop['rank'] ), sa_seo_fa_digits( (int) $pop['total'] ) )
		: '';

	if ( empty( $parts ) && '' === $pop_bit ) {
		return '';
	}

	$body = sprintf( 'استان %s کجاست؟ ', $province ) . ( ! empty( $parts ) ? implode( ' و ', $parts ) : 'رتبه‌بندی ملی' ) . $pop_bit;
	$ctas = array(
		sprintf( '. مقایسه با همهٔ استان‌ها در %s شاخص رسمی، شهرستان‌ها و نقشه.', $ind_fa ),
		sprintf( '. مقایسه در %s شاخص رسمی، شهرستان‌ها و نقشه.', $ind_fa ),
		sprintf( '. مقایسه در %s شاخص رسمی و نقشه.', $ind_fa ),
	);
	foreach ( $ctas as $cta ) {
		if ( mb_strlen( $body . $cta, 'UTF-8' ) <= 155 ) {
			return $body . $cta;
		}
	}

	return sa_truncate_to_155( $body . '.' );
}

/**
 * v2.41.0 + v2.55.9 — Build structured, fact-packed meta description for a county
 * (≤ 155 chars, no truncation mid-sentence, verified numbers only).
 *
 * When real ranking data is available from `inc/rankings.php`, prefers the competitive
 * ranking & comparison description so every county stands out in mobile SERPs.
 *
 * @param int $id City post ID.
 * @return string
 */
function sa_seo_city_data_description( $id ) {
	$id = (int) $id;
	if ( $id <= 0 ) {
		return '';
	}

	$data = function_exists( 'sa_county_profile_data' ) ? sa_county_profile_data( $id ) : array();
	$data = is_array( $data ) ? $data : array();

	$raw_name = function_exists( 'sa_county_name' ) ? sa_county_name( $id, false ) : get_the_title( $id );
	$name     = trim( (string) preg_replace( '~^شهرستان[\s\x{200C}]+~u', '', (string) $raw_name ) );
	if ( '' === $name ) {
		return '';
	}

	$province = '';
	if ( ! empty( $data['province_name'] ) ) {
		$province = trim( (string) preg_replace( '~^استان[\s\x{200C}]+~u', '', (string) $data['province_name'] ) );
	} else {
		$pid = function_exists( 'sa_gallery_city_province_id' ) ? (int) sa_gallery_city_province_id( $id ) : 0;
		if ( $pid && function_exists( 'sa_province_name_for_post' ) ) {
			$province = trim( (string) preg_replace( '~^استان[\s\x{200C}]+~u', '', (string) sa_province_name_for_post( $pid ) ) );
		}
	}

	// v2.55.9: Prefer live ranking & comparison hook when verified rankings exist.
	$post_obj = function_exists( 'get_post' ) ? get_post( $id ) : null;
	$slug     = ( $post_obj && isset( $post_obj->post_name ) ) ? (string) $post_obj->post_name : '';
	if ( '' !== $slug ) {
		$ranking = sa_seo_ranking_hook( 'county', $slug );
		if ( is_array( $ranking ) ) {
			$rank_desc = sa_seo_city_rank_description( $name, $province, $ranking );
			if ( '' !== $rank_desc ) {
				return $rank_desc;
			}
		}
	}

	$center = '';
	if ( ! empty( $data['center_fa'] ) ) {
		$center = trim( (string) $data['center_fa'] );
	} elseif ( ! empty( $data['main_city'] ) ) {
		$center = trim( (string) $data['main_city'] );
	}
	$center = trim( (string) preg_replace( '~^شهر[\s\x{200C}]+~u', '', $center ) );

	$raw_dist = isset( $data['distance_km'] ) ? (string) $data['distance_km'] : '';
	if ( function_exists( 'sa_en_digits' ) ) {
		$raw_dist = sa_en_digits( $raw_dist );
	} else {
		$raw_dist = str_replace(
			array( '۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹', '٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩' ),
			array( '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9' ),
			$raw_dist
		);
	}
	$dist_num = (int) preg_replace( '/[^0-9]/', '', $raw_dist );
	$fmt_num  = function ( $val ) {
		return function_exists( 'sa_2026_num' ) ? sa_2026_num( $val ) : (string) $val;
	};

	// Core location lead answering «کجاست؟».
	$lead = '' !== $province
		? sprintf( 'شهرستان %s در استان %s', $name, $province )
		: sprintf( 'شهرستان %s', $name );

	// Parenthetical center + positive distance to province capital.
	$loc_bits = array();
	if ( '' !== $center && $center !== $name ) {
		$loc_bits[] = 'مرکز: ' . $center;
	}
	if ( $dist_num > 0 ) {
		$loc_bits[] = $fmt_num( $dist_num ) . ' کیلومتری مرکز استان';
	}
	if ( ! empty( $loc_bits ) ) {
		$lead .= ' (' . implode( '، ', $loc_bits ) . ')';
	}

	// Verified census population answering «جمعیت».
	$pop_bit = '';
	if ( ! empty( $data['population_shown'] ) && ! empty( $data['population'] ) && ! empty( $data['population_year'] ) ) {
		if ( function_exists( 'sa_2026_census_label' ) ) {
			$census = sa_2026_census_label( $data['population'], $data['population_year'] );
			if ( is_array( $census ) && ! empty( $census['number'] ) && ! empty( $census['year'] ) ) {
				$pop_bit = sprintf( ' با جمعیت %s نفر (سرشماری %s)', $census['number'], $census['year'] );
			}
		} else {
			$year_str = function_exists( 'sa_digits' ) ? sa_digits( (string) $data['population_year'] ) : (string) $data['population_year'];
			$pop_bit  = sprintf( ' با جمعیت %s نفر (سرشماری %s)', $fmt_num( $data['population'] ), $year_str );
		}
	}

	$body = $lead . $pop_bit;

	// Clean, non-truncated travel CTA suffixes ordered from richest to most compact.
	$best_season = ! empty( $data['best_season'] ) ? trim( (string) $data['best_season'] ) : '';
	$ctas        = array();
	if ( '' !== $best_season && mb_strlen( $best_season, 'UTF-8' ) <= 22 ) {
		$ctas[] = sprintf( '؛ بهترین فصل سفر: %s. نقشه، مسیر دسترسی و جاهای دیدنی.', $best_season );
	}
	$ctas[] = '؛ نقشه، مسیر دسترسی، بهترین فصل سفر و جاهای دیدنی را ببینید.';
	$ctas[] = '؛ نقشه، مسیر دسترسی و جاهای دیدنی.';
	$ctas[] = '؛ نقشه و جاهای دیدنی.';

	foreach ( $ctas as $cta ) {
		if ( mb_strlen( $body . $cta, 'UTF-8' ) <= 155 ) {
			return $body . $cta;
		}
	}

	// If $body itself plus the shortest CTA exceeded 155 chars, drop parenthetical bits before truncating.
	$compact = ( '' !== $province ? sprintf( 'شهرستان %s در استان %s', $name, $province ) : sprintf( 'شهرستان %s', $name ) ) . $pop_bit;
	foreach ( array( '؛ نقشه، مسیر دسترسی و جاهای دیدنی.', '؛ نقشه و جاهای دیدنی.' ) as $cta ) {
		if ( mb_strlen( $compact . $cta, 'UTF-8' ) <= 155 ) {
			return $compact . $cta;
		}
	}

	return sa_truncate_to_155( $compact . '.' );
}

/**
 * Meta description for the current view.
 *
 * @return string
 */
function sa_seo_description() {
	if ( is_front_page() ) {
		$custom = is_singular() ? get_post_meta( get_queried_object_id(), 'sa_seo_description', true ) : '';
		if ( $custom ) {
			// Enforce 155 max even on front
			$custom = sa_truncate_to_155( $custom );
			if ( '' !== $custom ) {
				return $custom;
			}
		}
		$sa_home_desc = (string) get_theme_mod( 'sa_home_description', 'سرزمین آریان؛ رقابت شهرها و استان‌های ایران در ۴۴ شاخص (۴۳ استانی، ۲۵ شهرستانی): اصالت، بیکاری، تحصیلات، جمعیت و اقتصاد — مقایسه، چالش و رتبه‌بندی با دادهٔ رسمی.' );
		// v2.55.47 — متن دست‌مالک گاهی فاصلهٔ دوتایی/خط تازه دارد؛ همان‌جا تمیز می‌شود
		// (شاهد زندهٔ ۲۰۲۷-۰۱-۰۱: «رتبه بندی  استان‌ها…» با دو فاصله در نتایج گوگل).
		$sa_home_desc = trim( (string) preg_replace( '/\s{2,}/u', ' ', $sa_home_desc ) );

		return sa_truncate_to_155( $sa_home_desc );
	}
	if ( function_exists( 'sa_is_dashboard_request' ) && sa_is_dashboard_request() && ! is_singular() ) {
		return 'داشبورد و نقشهٔ تعاملی ۳۱ استان و ۴۸۳ شهرستان ایران در سرزمین آریان؛ مقایسهٔ جمعیت، مساحت، تراکم، مرزها و جاذبه‌های گردشگری.';
	}
	if ( is_singular() ) {
		$id   = get_queried_object_id();
		$post = get_queried_object();
		// v2.22.75 + v2.41.0 + v2.55.9 CTR upgrade:
		// 1) When verified ranking data exists for the county, prioritize the competitive
		//    ranking & comparison meta description (our unique differentiator vs travel blogs).
		// 2) Otherwise keep strong editorial custom meta descriptions (≥70 chars) or structured
		//    distance/population facts.
		if ( $post && 'city' === $post->post_type ) {
			$city_slug   = isset( $post->post_name ) ? (string) $post->post_name : '';
			$has_ranking = null !== sa_seo_ranking_hook( 'county', $city_slug );
			$custom_desc = trim( (string) get_post_meta( $id, 'sa_seo_description', true ) );
			if ( sa_seo_is_boilerplate_city_desc( $custom_desc ) ) {
				$custom_desc = '';
			}
			$lead_desc = trim( (string) sa_get_city_lead( $id ) );
			if ( sa_seo_is_boilerplate_city_desc( $lead_desc ) ) {
				$lead_desc = '';
			}
			$data_desc  = sa_seo_city_data_description( $id );
			$candidates = $has_ranking
				? array( $data_desc, $custom_desc, $lead_desc, (string) sa_summary( $id, 28 ) )
				: array( $custom_desc, $data_desc, $lead_desc, (string) sa_summary( $id, 28 ) );
			$pick       = sa_seo_city_pick_description( $candidates );
			return '' !== $pick ? $pick : sa_seo_city_fallback_description( $id );
		}
		if ( $post && 'province' === $post->post_type ) {
			$prov_slug = isset( $post->post_name ) ? (string) $post->post_name : '';
			$ranking   = sa_seo_ranking_hook( 'province', $prov_slug );
			if ( is_array( $ranking ) ) {
				$prov_name = function_exists( 'sa_province_name_for_post' ) ? sa_province_name_for_post( $post, false ) : get_the_title( $post );
				$rank_desc = sa_seo_province_rank_description( $prov_name, $ranking );
				if ( '' !== $rank_desc ) {
					return $rank_desc;
				}
			}
		}
		$custom = get_post_meta( $id, 'sa_seo_description', true );
		if ( $custom && false === strpos( (string) $custom, ':root{' ) && false === strpos( (string) $custom, '--navy-' ) ) {
			return sa_truncate_to_155( $custom );
		}
		if ( $post && 'page' === $post->post_type ) {
			$slug = isset( $post->post_name ) ? (string) $post->post_name : '';
			$tpl  = (string) get_post_meta( $id, '_wp_page_template', true );
			// v2.55.5: dedicated sports-hub / province descriptions.
			if ( function_exists( 'sa_sports_seo_description' ) ) {
				$sports_desc = sa_sports_seo_description( $post );
				if ( '' !== $sports_desc ) {
					return sa_truncate_to_155( $sports_desc );
				}
			}
			// v2.55.13: dedicated rankings hub and 9 child-page descriptions.
			if ( function_exists( 'sa_rankings_seo_description' ) ) {
				$rankings_desc = sa_rankings_seo_description( $post );
				if ( '' !== $rankings_desc ) {
					return sa_truncate_to_155( $rankings_desc );
				}
			}
			if ( 'dashboard' === $slug || 'template-dashboard.php' === $tpl ) {
				return 'داشبورد و نقشهٔ تعاملی ۳۱ استان و ۴۸۳ شهرستان ایران در سرزمین آریان؛ مقایسهٔ جمعیت، مساحت، تراکم، مرزها و جاذبه‌های گردشگری.';
			}
			if ( 'tarin-ha' === $slug || 'template-tarin-ha.php' === $tpl ) {
				return 'ترین‌های سرزمین آریان؛ دانشنامهٔ چهره‌های شاخص فوتبال، سینما، ورزش و فرهنگ ایران به تفکیک استان، شهرستان زادگاه و دورهٔ زمانی.';
			}
		}
		$summary = sa_summary( $id, 28 );
		if ( false !== strpos( (string) $summary, ':root{' ) || false !== strpos( (string) $summary, '--navy-' ) ) {
			$summary = '';
		}
		return sa_truncate_to_155( $summary );
	}
	if ( is_home() && ! is_front_page() ) {
		$blog = (int) get_option( 'page_for_posts' );
		$text = $blog ? sa_summary( $blog, 28 ) : '';
		return $text ? sa_truncate_to_155( $text ) : 'تازه‌ترین راهنماها، نکات سفر و اخبار گردشگری ایران در وبلاگ ' . sa_brand_name() . '.';
	}
	if ( is_front_page() ) {
		return get_theme_mod( 'sa_home_description', 'سرزمین آریان؛ رقابت شهرها و استان‌های ایران در ۴۴ شاخص (۴۳ استانی، ۲۵ شهرستانی): اصالت، بیکاری، تحصیلات، جمعیت و اقتصاد — مقایسه، چالش و رتبه‌بندی با دادهٔ رسمی.' );
	}
	if ( is_tax() || is_category() || is_tag() ) {
		$term = get_queried_object();
		if ( $term && $term->description ) {
			return sa_truncate_to_155( wp_trim_words( wp_strip_all_tags( $term->description ), 28, '…' ) );
		}
		if ( is_tax( 'province_tax' ) ) {
			return sprintf( 'همه‌چیز درباره‌ی سفر به استان %s: شهرها، دیدنی‌ها، تصاویر و راهنمای به‌روز.', $term->name );
		}
		// v2.55.41 (Phase-1 SEO-06): attraction_type and category archives shipped
		// with no meta description at all (live crawl 2026-12-30: all 17
		// attraction_type archives + the camping category). A named fallback
		// beats an empty tag; a real term description above still wins.
		if ( $term && is_tax( 'attraction_type' ) ) {
			return sa_truncate_to_155( sprintf( 'فهرست دیدنی‌های ایران با نوع «%s» در سرزمین آریان، همراه با راهنمای بازدید و اطلاعات هر جاذبه.', $term->name ) );
		}
		if ( $term && is_category() ) {
			return sa_truncate_to_155( sprintf( 'راهنماها و مطالب دستهٔ «%s» در سرزمین آریان؛ نکات سفر، تجهیزات و تجربه‌های میدانی.', $term->name ) );
		}
	}
	if ( is_post_type_archive() ) {
		$obj   = get_queried_object();
		$label = ( $obj && isset( $obj->labels->name ) ) ? trim( (string) $obj->labels->name ) : '';
		$label = (string) preg_replace( '/ها$/u', 'های', $label );
		return sprintf( 'فهرست کامل %s ایران در سرزمین آریان، همراه با اطلاعات کلیدی و راهنمای بازدید.', $label );
	}
	return '';
}

/**
 * v2.22.73 — توضیحِ متای جانشین برای شهرستانی که نه پیش‌درآمد دارد، نه توضیحِ
 * سفارشی، نه متن (مثلاً صفحه‌ای که همهٔ محتوایش از شناسنامه و «از تجربهٔ مسافرها» است).
 *
 * @param int $id City post ID.
 * @return string
 */
function sa_seo_city_fallback_description( $id ) {
	$data_desc = sa_seo_city_data_description( $id );
	if ( '' !== $data_desc ) {
		return $data_desc;
	}
	$name     = trim( (string) preg_replace( '~^شهرستان[\s\x{200C}]+~u', '', (string) get_the_title( $id ) ) );
	$province = '';
	$pid      = function_exists( 'sa_gallery_city_province_id' ) ? (int) sa_gallery_city_province_id( $id ) : 0;
	if ( $pid && function_exists( 'sa_province_name_for_post' ) ) {
		$province = (string) sa_province_name_for_post( $pid );
	}
	if ( '' === $name ) {
		return '';
	}
	$text = '' !== $province
		? sprintf( 'راهنمای سفر شهرستان %1$s در استان %2$s: شناسنامهٔ شهرستان، بهترین فصل سفر، وضعیت جاده و پارکینگ و جاهایی که مسافرها زیاد می‌روند.', $name, $province )
		: sprintf( 'راهنمای سفر شهرستان %s: شناسنامهٔ شهرستان، بهترین فصل سفر، وضعیت جاده و پارکینگ و جاهایی که مسافرها زیاد می‌روند.', $name );
	return sa_truncate_to_155( $text );
}

/**
 * Canonical URL.
 *
 * @return string
 */
function sa_seo_canonical() {
	/*
	 * v2.24.26 — the virtual «ثبت تجربه» route comes first, before `is_home()`.
	 *
	 * `/city-contrib/` has no post object, so core parses it as the posts page and
	 * `is_home()` is true. Three consequences seen live (probe run 46158517398):
	 *   • its canonical pointed at `/blog/` (the posts page) — the page told Google
	 *     the wrong original;
	 *   • every `?city=<name>` variant carried no canonical at all, which is exactly
	 *     the 70-row «Duplicate without user-selected canonical» bucket of the
	 *     2026-11-28 GSC report.
	 * The route is one page for every city, so one canonical wins: the route itself,
	 * without the prefill parameter. The `?sa_exp=` PRG flash is a redirect after
	 * POST and never a canonical, so it is unaffected.
	 */
	if ( function_exists( 'get_query_var' ) && get_query_var( 'sa_experience_form' ) ) {
		return home_url( '/city-contrib/' );
	}
	if ( function_exists( 'sa_experience_is_form_request' ) && sa_experience_is_form_request() ) {
		return function_exists( 'sa_experience_form_url' ) ? sa_experience_form_url() : home_url( '/city-contrib/' );
	}
	if ( function_exists( 'get_query_var' ) && get_query_var( 'sa_iran_map' ) ) {
		$dash_canon = function_exists( 'sa_dashboard_page_url' ) ? sa_dashboard_page_url() : '';
		return '' !== $dash_canon ? $dash_canon : home_url( '/iran-map/' );
	}
	if ( is_singular() ) {
		$custom = get_post_meta( get_queried_object_id(), 'sa_canonical_url', true );
		if ( $custom ) {
			return $custom;
		}
		return get_permalink( get_queried_object_id() );
	}
	if ( is_front_page() ) {
		return home_url( '/' );
	}
	if ( is_home() ) {
		$blog = (int) get_option( 'page_for_posts' );
		$url  = $blog ? get_permalink( $blog ) : home_url( '/' );
	} elseif ( is_author() ) {
		// v2.24.26 — an author archive used to fall through to `return ''` and print
		// no canonical at all (6 of the 7 author rows in the 2026-11-28 GSC report).
		$author = (int) get_query_var( 'author' );
		$url    = $author > 0 && function_exists( 'get_author_posts_url' ) ? get_author_posts_url( $author ) : '';
	} elseif ( is_post_type_archive() ) {
		$url = get_post_type_archive_link( get_query_var( 'post_type' ) );
	} elseif ( is_tax() || is_category() || is_tag() ) {
		$url = get_term_link( get_queried_object() );
	} else {
		return '';
	}
	if ( is_wp_error( $url ) ) {
		return '';
	}
	$paged = max( 1, (int) get_query_var( 'paged' ) );
	return $paged > 1 ? trailingslashit( $url ) . user_trailingslashit( 'page/' . $paged, 'paged' ) : $url;
}

/**
 * Strip a trailing "| Brand" suffix so we never double-append the brand name.
 *
 * @param string $title Raw title.
 * @param string $site  Brand name.
 * @return string
 */
function sa_seo_strip_trailing_brand( $title, $site ) {
	$title = trim( (string) $title );
	$site  = trim( (string) $site );
	if ( '' === $title || '' === $site ) {
		return $title;
	}
	$quoted = preg_quote( $site, '~' );
	return trim( (string) preg_replace( '~(?:\s*[\|\-–—]\s*' . $quoted . ')+$~u', '', $title ) );
}

/**
 * Collapse repeated trailing "| Brand | Brand" suffixes (v2.40.0 fix for /editorial-policy/).
 *
 * @param string $title Computed document title.
 * @param string $site  Brand name.
 * @return string
 */
function sa_seo_dedupe_brand_title( $title, $site = '' ) {
	$title = trim( (string) preg_replace( '/[ \t\x{00A0}]{2,}/u', ' ', (string) $title ) );
	if ( '' === $site ) {
		$site = sa_brand_name();
	}
	$site = trim( (string) $site );
	if ( '' === $title || '' === $site ) {
		return $title;
	}
	$quoted = preg_quote( $site, '~' );
	return (string) preg_replace( '~(\s*[\|\-–—]\s*' . $quoted . '){2,}$~u', ' | ' . $site, $title );
}

/**
 * Print the title.
 *
 * @param string $title Title.
 * @return string
 */
function sa_seo_document_title( $title ) {
	if ( sa_seo_plugin_active() || is_admin() ) {
		return $title;
	}
	$t = sa_seo_title();
	$t = $t ? $t : $title;
	// v2.22.73 — فاصله‌های تکراری (مثلاً در «توضیح کوتاه» تنظیمات) در عنوان یکی می‌شوند.
	// v2.40.0 — جلوگیری از تکرار نام برند در انتهای عنوان («| سرزمین آریان | سرزمین آریان»).
	// v2.55.46 — سقف ۶۰ نویسه روی همهٔ خروجی‌ها (دستور مالک ۲۰۲۶-۱۲-۳۱).
	return sa_seo_trim_title( sa_seo_dedupe_brand_title( (string) $t, sa_brand_name() ) );
}
add_filter( 'pre_get_document_title', 'sa_seo_document_title', 20 );

/**
 * Head output.
 */
function sa_seo_head() {
	if ( sa_seo_plugin_active() ) {
		return;
	}
	$desc  = sa_seo_description();
	$canon = sa_seo_canonical();
	$title = sa_seo_title();
	if ( '' === $title ) {
		$title = wp_get_document_title();
	}
	$title = trim( (string) preg_replace( '/[ \t\x{00A0}]{2,}/u', ' ', (string) $title ) );

	if ( $desc ) {
		echo '<meta name="description" content="' . esc_attr( wp_strip_all_tags( $desc ) ) . '">' . "\n";
		echo '<meta name="keywords" content="' . esc_attr( 'رتبه‌بندی شهرهای ایران، مقایسه شهرهای ایران، رتبه‌بندی استان‌های ایران، کدام شهر ایران بهتر است، اصالت شهرها، قدمت شهرهای ایران، نرخ بیکاری استان‌ها، تحصیلات استان‌ها، جمعیت شهرستان‌ها، شاخص ترکیبی سرزمین، دانشنامه شهرهای ایران، جاذبه‌های گردشگری ایران' ) . '">' . "\n";
	}
	if ( $canon ) {
		echo '<link rel="canonical" href="' . esc_url( $canon ) . '">' . "\n";
	}

	// Open Graph / Twitter.
	$og_title = $title;
	$og_desc  = $desc;
	$og_image = get_theme_mod( 'sa_default_og_image', '' );
	$og_w     = 0;
	$og_h     = 0;
	$og_card  = false;
	$og_type  = 'website';
	if ( is_singular() ) {
		$id       = get_queried_object_id();
		$og_title = get_post_meta( $id, 'sa_og_title', true ) ? get_post_meta( $id, 'sa_og_title', true ) : $og_title;
		$og_desc  = get_post_meta( $id, 'sa_og_description', true ) ? get_post_meta( $id, 'sa_og_description', true ) : $og_desc;
		$og_type  = 'post' === get_post_type( $id ) || sa_is_guide_type( get_post_type( $id ) ) ? 'article' : ( sa_is_entity( $id ) ? 'place' : 'website' );
		// v2.15.0: تصویری که فایلش روی سرور نیست در og:image نمی‌آید (اشتراک‌گذاری تصویر شکسته).
		$sa_thumb_id = get_post_thumbnail_id( $id );
		$sa_thumb_ok = $sa_thumb_id && ( ! function_exists( 'sa_media_attachment_missing' ) || ! sa_media_attachment_missing( $sa_thumb_id ) );
		$img = $sa_thumb_ok ? wp_get_attachment_image_src( $sa_thumb_id, function_exists( 'sa_cover_image_size' ) ? sa_cover_image_size( $id ) : 'sa-hero' ) : false;
		if ( $img ) {
			$og_image = $img[0];
			$og_w     = isset( $img[1] ) ? (int) $img[1] : 0;
			$og_h     = isset( $img[2] ) ? (int) $img[2] : 0;
		} elseif ( function_exists( 'sa_county_radar_card_info' ) && ( $sa_radar = sa_county_radar_card_info( $id ) ) ) {
			// v2.55.20: شهرستان بی‌تصویر شاخص → کارت راداری باکیفیت ۱۰۸۰×۱۰۸۰ (WebP) با دادهٔ واقعی SIS.
			$og_image = $sa_radar['url'];
			$og_w     = (int) $sa_radar['width'];
			$og_h     = (int) $sa_radar['height'];
		} elseif ( function_exists( 'sa_og_card_url' ) ) {
			// v2.22.74: بی‌تصویر شاخص → کارت یکتای همین صفحه (۱۲۰۰×۶۳۰)، نه لوگوی عمومی.
			$sa_card = sa_og_card_url( $id );
			if ( '' !== $sa_card ) {
				$og_image = $sa_card;
				$og_card  = true;
			}
		}
	} elseif ( '' === (string) $og_image && function_exists( 'sa_og_site_card_url' ) ) {
		// v2.22.74: صفحهٔ اول و آرشیوها، وقتی تصویر پیش‌فرض در سفارشی‌ساز انتخاب نشده.
		$sa_card = sa_og_site_card_url();
		if ( '' !== $sa_card ) {
			$og_image = $sa_card;
			$og_card  = true;
		}
	}
	if ( $og_card ) {
		$og_w = 1200;
		$og_h = 630;
	}
	echo '<meta property="og:locale" content="fa_IR">' . "\n";
	echo '<meta property="og:type" content="' . esc_attr( $og_type ) . '">' . "\n";
	echo '<meta property="og:site_name" content="' . esc_attr( sa_brand_name() ) . '">' . "\n";
	echo '<meta property="og:title" content="' . esc_attr( $og_title ) . '">' . "\n";
	if ( $og_desc ) {
		echo '<meta property="og:description" content="' . esc_attr( wp_strip_all_tags( $og_desc ) ) . '">' . "\n";
	}
	if ( $canon ) {
		echo '<meta property="og:url" content="' . esc_url( $canon ) . '">' . "\n";
	}
	if ( $og_image ) {
		echo '<meta property="og:image" content="' . esc_url( $og_image ) . '">' . "\n";
		if ( $og_w && $og_h ) {
			echo '<meta property="og:image:width" content="' . (int) $og_w . '">' . "\n";
			echo '<meta property="og:image:height" content="' . (int) $og_h . '">' . "\n";
		}
		if ( $og_card ) {
			echo '<meta property="og:image:type" content="image/jpeg">' . "\n";
		} else {
			$og_path = (string) wp_parse_url( (string) $og_image, PHP_URL_PATH );
			$og_ext  = strtolower( (string) pathinfo( $og_path, PATHINFO_EXTENSION ) );
			$og_mime = array(
				'webp' => 'image/webp',
				'jpg'  => 'image/jpeg',
				'jpeg' => 'image/jpeg',
				'png'  => 'image/png',
			);
			if ( isset( $og_mime[ $og_ext ] ) ) {
				echo '<meta property="og:image:type" content="' . esc_attr( $og_mime[ $og_ext ] ) . '">' . "\n";
			}
		}
		echo '<meta property="og:image:alt" content="' . esc_attr( wp_strip_all_tags( $og_title ) ) . '">' . "\n";
		echo '<meta name="twitter:card" content="summary_large_image">' . "\n";
	} else {
		echo '<meta name="twitter:card" content="summary">' . "\n";
	}
	echo '<meta name="twitter:title" content="' . esc_attr( $og_title ) . '">' . "\n";
	if ( $og_desc ) {
		echo '<meta name="twitter:description" content="' . esc_attr( wp_strip_all_tags( $og_desc ) ) . '">' . "\n";
	}
	if ( $og_image ) {
		echo '<meta name="twitter:image" content="' . esc_url( $og_image ) . '">' . "\n";
	}
	if ( is_singular( 'post' ) || ( function_exists( 'sa_guide_types' ) && is_singular( sa_guide_types() ) ) ) {
		echo '<meta property="article:published_time" content="' . esc_attr( get_the_date( 'c' ) ) . '">' . "\n";
		echo '<meta property="article:modified_time" content="' . esc_attr( get_the_modified_date( 'c' ) ) . '">' . "\n";
	}
	// فاز ۷ (2.47.7): رنگ نوار مرورگر = سطح M3 (md.sys.color.surface)، هماهنگ با هدر روشن سایت؛
	// در حالت تاریک (وقتی sa_m3_color_scheme به auto/dark برود) سطح تاریک.
	$sa_scheme = function_exists( 'sa_child_m3_color_scheme' ) ? sa_child_m3_color_scheme() : 'light';
	if ( 'dark' === $sa_scheme ) {
		echo '<meta name="theme-color" content="#1a1c1e">' . "\n";
	} else {
		echo '<meta name="theme-color" content="#faf9fd">' . "\n";
		if ( 'auto' === $sa_scheme ) {
			echo '<meta name="theme-color" content="#1a1c1e" media="(prefers-color-scheme: dark)">' . "\n";
		}
	}
	echo '<meta name="color-scheme" content="' . ( 'auto' === $sa_scheme ? 'light dark' : $sa_scheme ) . '">' . "\n";
}
add_action( 'wp_head', 'sa_seo_head', 2 );

/**
 * Remove core canonical (we print our own) and keep head lean.
 */
function sa_seo_head_cleanup() {
	if ( ! sa_seo_plugin_active() ) {
		remove_action( 'wp_head', 'rel_canonical' );
	}
}
add_action( 'init', 'sa_seo_head_cleanup' );

/**
 * v2.55.46 — آرشیوهای فرعی (دسته، برچسب، تاریخ، نویسنده) هرگز ایندکس نمی‌شوند.
 *
 * دستور مالک (۲۰۲۶-۱۲-۳۱): «آرشیو دسته، تاریخ، برچسب و نویسنده با noindex بسته شوند؛
 * فقط صفحه‌های اصلی بمانند.» پیش از این، آرشیو دستهٔ صفحهٔ ۱ و برچسب‌های دارای ۳ نوشته
 * یا بیشتر `index, follow` می‌گرفتند و `/category/camping-survival/` با همان حالت در
 * خزش زندهٔ ۲۰۲۶-۱۲-۳۰ دیده شد. صفحه‌های اصلی (صفحهٔ نخست، نوشته، برگه، شهر، استان،
 * جاذبه، راهنما و آرشیو نوع‌های اصلی) از این قاعده بیرون‌اند.
 *
 * @since 2.55.46
 * @return bool
 */
function sa_seo_is_secondary_archive() {
	$secondary = false;

	if ( function_exists( 'is_category' ) && is_category() ) {
		$secondary = true;
	}
	if ( function_exists( 'is_tag' ) && is_tag() ) {
		$secondary = true;
	}
	if ( function_exists( 'is_date' ) && is_date() ) {
		$secondary = true;
	}
	if ( function_exists( 'is_author' ) && is_author() ) {
		$secondary = true;
	}
	/*
	 * v2.55.47 (دستور مالک ۲۰۲۷-۰۱-۰۱) — آرشیو همهٔ تاکسونومی‌ها هم بسته شد.
	 *
	 * شاهد زندهٔ ۲۰۲۷-۰۱-۰۱: `/attraction-type/forest/` و `/attraction-type/village/`
	 * با `index, follow` پاسخ ۲۰۰ می‌دادند و در گوگل زیر عنوان‌های «جنگلی» و «روستایی»
	 * دیده می‌شدند؛ مالک این‌ها را «دسته‌بندی‌های کهنه» می‌داند. از این نسخه فقط هاب‌ها
	 * (آرشیو CPT: شهر، استان، جاذبه، راهنما) و صفحه‌های تک index می‌مانند.
	 * فهرست سفید با فیلتر `sa_seo_indexable_taxonomies` قابل بازگردانی است.
	 */
	if ( function_exists( 'is_tax' ) && is_tax() ) {
		$white = (array) apply_filters( 'sa_seo_indexable_taxonomies', array() );
		$term  = function_exists( 'get_queried_object' ) ? get_queried_object() : null;
		$tax   = ( $term && isset( $term->taxonomy ) ) ? (string) $term->taxonomy : '';
		if ( '' === $tax || ! in_array( $tax, array_map( 'strval', $white ), true ) ) {
			$secondary = true;
		}
	}

	return (bool) apply_filters( 'sa_seo_is_secondary_archive', $secondary );
}

/**
 * v2.55.46 — تاکسونومی‌هایی که آرشیوشان noindex است (دسته، برچسب و تاکسونومی‌های کمکی).
 *
 * نقشهٔ سایت با همین تابع هم‌گام می‌شود تا هیچ زیرنقشه‌ای از یک آرشیو noindex در
 * `wp-sitemap.xml` نماند. `attraction_type` عمداً در فهرست نیست (نوع اصلی گردشگری).
 *
 * @since 2.55.46
 * @param string $taxonomy نام تاکسونومی.
 * @return bool
 */
function sa_seo_is_noindex_taxonomy( $taxonomy ) {
	// v2.55.47 — تاکسونومی‌هایی که آرشیوشان دیگر index نمی‌شود، از نقشهٔ سایت هم بیرون می‌روند.
	$list = array( 'category', 'post_tag', 'province_tax', 'travel_season', 'travel_budget', 'travel_duration', 'attraction_type', 'ostan' );
	$list = (array) apply_filters( 'sa_seo_noindex_taxonomies', $list );

	return in_array( (string) $taxonomy, array_map( 'strval', $list ), true );
}

/**
 * Robots directives.
 *
 * @param array $robots Robots.
 * @return array
 */
function sa_seo_robots( $robots ) {
	if ( sa_seo_plugin_active() ) {
		return $robots;
	}
	$noindex = false;
	if ( is_search() || is_attachment() || is_date() || is_404() ) {
		$noindex = true;
	}
	if ( is_author() ) {
		$noindex = true;
	}
	// v2.55.46 (دستور مالک ۲۰۲۶-۱۲-۳۱) — آرشیو دسته/برچسب/تاریخ/نویسنده کامل بسته می‌شود؛
	// تنها صفحه‌های اصلی (خانه، نوشته، برگه، شهر، استان، جاذبه، راهنما و آرشیو نوع اصلی) index می‌مانند.
	if ( function_exists( 'sa_seo_is_secondary_archive' ) && sa_seo_is_secondary_archive() ) {
		$noindex = true;
	}
	// v2.40.0 — فرم مشارکت «ثبت تجربه» (/city-contrib/ و پارامترهای ?city=...)
	// صفحهٔ کاربردی/فرم است و نباید ایندکس یا تکراری شود.
	if ( ( function_exists( 'get_query_var' ) && get_query_var( 'sa_experience_form' ) )
		|| ( function_exists( 'sa_experience_is_form_request' ) && sa_experience_is_form_request() ) ) {
		$noindex = true;
	}
	// v2.40.0 — تاکسونومی‌های کمکی و ریدایرکت‌شونده (/season/* و صفحه‌بندی آن، بودجه، مدت، /ostan/*)
	// نباید ایندکس شوند (حذف ۵۹ صفحهٔ Index Bloat فصل‌ها از ایندکس گوگل).
	if ( function_exists( 'is_tax' ) && is_tax( array( 'travel_season', 'travel_budget', 'travel_duration', 'province_tax' ) ) ) {
		$noindex = true;
	}
	// v2.40.0 — اسلاگ تکراری natural در attraction_type.
	// v2.55.46 — شرط دستهٔ بی‌نام (v2.40.0) زیر چتر sa_seo_is_secondary_archive() رفت؛
	// کل آرشیو دسته noindex است، پس این شرط جداگانه حذف شد.
	if ( function_exists( 'is_tax' ) && is_tax( 'attraction_type', 'natural' ) ) {
		$noindex = true;
	}
	// v2.55.46 — قاعدهٔ دستهٔ صفحه‌بندی‌شده (v2.55.41) هم زیر چتر
	// sa_seo_is_secondary_archive() رفت: همهٔ آرشیوهای دسته noindex شده‌اند.
	// v2.55.42 (Phase-2 index cleanup): paged front-page views (/page/4/) serve
	// the homepage again (canonical already points home) yet stayed
	// index,follow and entered GSC as separate impressions (2 clicks / 11
	// impressions in 3m). Same alignment as paged categories: noindex,follow.
	if ( function_exists( 'is_paged' ) && is_paged() && function_exists( 'is_front_page' ) && is_front_page() ) {
		$noindex = true;
	}
	// v2.22.50: آرشیوِ خالیِ موجودیت‌ها (سوغات/غذای محلی/مسیر سفر تا وقتی نوشته‌ای
	// منتشر نشده) ایندکس نمی‌شود؛ با اولین انتشار، خودش برمی‌گردد. این همان
	// تصمیم «بخش سوغات می‌ماند ولی پر می‌شود» است، بدون صفحهٔ خالیِ قابل ایندکس.
	if ( function_exists( 'is_post_type_archive' ) && is_post_type_archive( array( 'souvenir', 'local_food', 'travel_route' ) ) ) {
		$sa_pt = get_query_var( 'post_type' );
		$sa_pt = is_array( $sa_pt ) ? (string) reset( $sa_pt ) : (string) $sa_pt;
		if ( '' !== $sa_pt && function_exists( 'wp_count_posts' ) ) {
			$sa_counts = wp_count_posts( $sa_pt );
			if ( $sa_counts && 0 === (int) $sa_counts->publish ) {
				$noindex = true;
			}
		}
	}
	// v2.55.46 — برچسب با هر تعداد نوشته ایندکس نمی‌شود؛ قاعدهٔ کامل در
	// sa_seo_is_secondary_archive() است (شرط «کمتر از ۳ نوشته» حذف شد).
	if ( is_singular() && '1' === get_post_meta( get_queried_object_id(), 'sa_noindex', true ) ) {
		$noindex = true;
	}
	// Phase 7 §5 + v2.24.22: auto noindex for thin county pages (thin_text / no_places / low_depth).
	// خروجی همیشه `noindex, follow` است؛ صفحه خزش‌پذیر می‌ماند و robots.txt هیچ
	// Disallow روی /city/ نمی‌گذارد (تصمیم نهایی مالک ۲۰۲۶-۱۱-۲۴).
	if ( is_singular( 'city' ) ) {
		$pid = get_queried_object_id();
		if ( $pid && function_exists( 'sa_city_is_thin' ) && sa_city_is_thin( $pid ) ) {
			$noindex = true;
		}
	}
	if ( $noindex ) {
		$robots['noindex'] = true;
		$robots['follow']  = true;
		unset( $robots['max-image-preview'] );
	} else {
		$robots['index']             = true;
		$robots['follow']            = true;
		$robots['max-image-preview'] = 'large';
		$robots['max-snippet']       = '-1';
		$robots['max-video-preview'] = '-1';
	}
	return $robots;
}
add_filter( 'wp_robots', 'sa_seo_robots', 20 );

/**
 * Emit `X-Robots-Tag: noindex, follow` HTTP header on internal WordPress search results
 * (`/?s=`, `/search/...`) so search views never enter Google's index even if cached or linked (v2.50.15).
 *
 * @since 2.50.15
 * @return void
 */
function sa_seo_send_search_noindex_header() {
	if ( headers_sent() || ! function_exists( 'is_search' ) ) {
		return;
	}
	if ( is_search() ) {
		header( 'X-Robots-Tag: noindex, follow', true );
		return;
	}
	// v2.55.46 (دستور مالک ۲۰۲۶-۱۲-۳۱) — هدر برای آرشیو دسته/برچسب/تاریخ/نویسنده هم
	// فرستاده می‌شود، نه فقط متای <head>؛ اگر نسخهٔ کش‌شدهٔ کهنه بدون متا سرو شود،
	// خزنده بازهم سیگنال noindex را از هدر می‌گیرد.
	if ( function_exists( 'sa_seo_is_secondary_archive' ) && sa_seo_is_secondary_archive() && ! sa_seo_plugin_active() ) {
		header( 'X-Robots-Tag: noindex, follow', true );
	}
}
add_action( 'template_redirect', 'sa_seo_send_search_noindex_header', 4 );

/**
 * Legacy WordPress sample content → 410 Gone (v2.55.42, Phase-2 index cleanup).
 *
 * The installer sample post/page (`/hello-world/`, `/sample-page/`,
 * `/برگه-نمونه/`) was deleted on the live site, so it answers 404 and GSC keeps
 * re-reporting it in Coverage. These URLs are gone for good and have no
 * meaningful counterpart, so 410 (not a 301 to home) is the honest answer and
 * makes Google drop them faster. Only fires on an already-404 main query whose
 * entire request path is exactly one of the sample slugs — a real page that
 * happens to reuse a slug would 200 and never reach this branch.
 *
 * @since 2.55.42
 * @return void
 */
function sa_seo_send_sample_gone_header() {
	if ( headers_sent() || ! function_exists( 'is_404' ) || ! is_404() ) {
		return;
	}
	$path = function_exists( 'sa_request_path' ) ? sa_request_path() : '/';
	$slug = trim( (string) $path, '/' );
	// urldecode so the Persian slug matches however the request was encoded.
	$slug = function_exists( 'wpurldecode' ) ? wpurldecode( $slug ) : urldecode( $slug );
	if ( ! in_array( $slug, array( 'hello-world', 'sample-page', 'برگه-نمونه' ), true ) ) {
		return;
	}
	if ( function_exists( 'status_header' ) ) {
		status_header( 410 );
	}
}
add_action( 'template_redirect', 'sa_seo_send_sample_gone_header', 5 );

/**
 * Sitemaps: drop thin helper taxonomies, redirecting province_tax (/ostan/*), retired empty CPTs and users.
 *
 * v2.40.0: removing `province_tax` eliminates all 31 redirecting /ostan/* URLs from /wp-sitemap.xml.
 */
add_filter(
	'wp_sitemaps_taxonomies',
	function ( $taxonomies ) {
		unset(
			$taxonomies['province_tax'],
			$taxonomies['travel_season'],
			$taxonomies['travel_budget'],
			$taxonomies['travel_duration'],
			$taxonomies['post_tag']
		);
		// v2.55.46 (دستور مالک ۲۰۲۶-۱۲-۳۱) — نقشهٔ سایت فقط «نوع‌های اصلی» را نشان دهد:
		// زیرنقشهٔ دسته‌ها حذف می‌شود چون آرشیو دسته دیگر ایندکس نمی‌شود.
		// v2.55.47 (دستور مالک ۲۰۲۷-۰۱-۰۱) — attraction_type هم که در گوگل با عنوان‌های
		// «جنگلی/روستایی/زمستان» دیده می‌شد از نقشه بیرون رفت؛ فقط آرشیو CPT می‌ماند.
		unset( $taxonomies['category'], $taxonomies['attraction_type'], $taxonomies['ostan'] );
		if ( function_exists( 'sa_seo_is_noindex_taxonomy' ) ) {
			foreach ( array_keys( (array) $taxonomies ) as $sa_tax ) {
				if ( sa_seo_is_noindex_taxonomy( (string) $sa_tax ) ) {
					unset( $taxonomies[ $sa_tax ] );
				}
			}
		}
		return $taxonomies;
	}
);
add_filter(
	'wp_sitemaps_post_types',
	function ( $post_types ) {
		// v2.40.0 — بخش‌های حذف‌شده/خالی (سوغات، غذای محلی، مسیر سفر) و نوشته‌های خالی در سایت‌مپ نمی‌آیند.
		foreach ( array( 'souvenir', 'local_food', 'travel_route', 'post' ) as $retired_pt ) {
			if ( ! isset( $post_types[ $retired_pt ] ) ) {
				continue;
			}
			if ( ! function_exists( 'sa_type_has_published' ) || ! sa_type_has_published( $retired_pt ) ) {
				unset( $post_types[ $retired_pt ] );
				continue;
			}
			// v2.44.0 — اگر تنها نوشته‌های باقی‌مانده در `post` همان نوشتهٔ پیش‌فرض (/سلام-دنیا/ یا /hello-world/) باشند،
			// کل زیرنقشهٔ wp-sitemap-posts-post-1.xml حذف می‌شود تا زیرنقشهٔ خالی تولید نشود.
			if ( 'post' === $retired_pt && function_exists( 'get_posts' ) ) {
				$default_ids = sa_seo_default_post_ids();
				$real_posts  = get_posts(
					array(
						'post_type'      => 'post',
						'post_status'    => 'publish',
						'posts_per_page' => 1,
						'fields'         => 'ids',
						'post__not_in'   => $default_ids,
						'no_found_rows'  => true,
					)
				);
				if ( empty( $real_posts ) ) {
					unset( $post_types['post'] );
				}
			}
		}
		return $post_types;
	}
);
add_filter(
	'wp_sitemaps_add_provider',
	function ( $provider, $name ) {
		return 'users' === $name ? false : $provider;
	},
	10,
	2
);

/**
 * v2.44.0: شناسه‌های نوشتهٔ پیش‌فرض وردپرس (/سلام-دنیا/ و /hello-world/) برای حذف از نقشهٔ سایت.
 *
 * @return int[]
 */
function sa_seo_default_post_ids() {
	$post_exclude = array();
	if ( function_exists( 'get_page_by_path' ) ) {
		foreach ( array( 'hello-world', 'سلام-دنیا', '%d8%b3%d9%84%d8%a7%d9%85-%d8%af%d9%86%db%8c%d8%a7' ) as $default_slug ) {
			$default_post = get_page_by_path( $default_slug, OBJECT, 'post' );
			if ( $default_post && isset( $default_post->ID ) ) {
				$post_exclude[] = (int) $default_post->ID;
			}
		}
	}
	return array_values( array_unique( array_filter( $post_exclude ) ) );
}

/**
 * v2.40.0: exclude deleted/utility/noindex pages from wp-sitemap-posts-page-1.xml.
 *
 * /blog/ was removed by the owner; /city-contrib/ (and aliases) is a non-indexable
 * form page; /policy/ is an obsolete draft stub superseded by /editorial-policy/.
 * /dashboard/ is intentionally kept untouched per owner instruction.
 *
 * @param array  $args      Query args.
 * @param string $post_type Post type.
 * @return array
 */
function sa_seo_sitemap_exclude_utility_pages( $args, $post_type ) {
	if ( 'post' === (string) $post_type ) {
		// v2.44.0 — حذف نوشتهٔ پیش‌فرض وردپرس (/سلام-دنیا/ و /hello-world/) از نقشهٔ سایت نوشته‌ها.
		$post_exclude = sa_seo_default_post_ids();
		if ( $post_exclude ) {
			$args['post__not_in'] = array_merge( isset( $args['post__not_in'] ) ? (array) $args['post__not_in'] : array(), $post_exclude );
		}
		return $args;
	}
	if ( 'page' !== (string) $post_type ) {
		return $args;
	}
	$exclude = array();
	$slugs   = array( 'blog', 'city-contrib', 'contribute', 'submit-experience', 'policy', 'sample-page', 'برگه-نمونه' );
	if ( function_exists( 'get_page_by_path' ) ) {
		foreach ( $slugs as $slug ) {
			$page = get_page_by_path( $slug, OBJECT, 'page' );
			if ( $page && isset( $page->ID ) ) {
				$exclude[] = (int) $page->ID;
			}
		}
	}
	if ( function_exists( 'get_posts' ) ) {
		$noindex_pages = get_posts(
			array(
				'post_type'      => 'page',
				'post_status'    => 'publish',
				'posts_per_page' => 200,
				'fields'         => 'ids',
				'meta_key'       => 'sa_noindex',
				'meta_value'     => '1',
				'no_found_rows'  => true,
			)
		);
		foreach ( (array) $noindex_pages as $pid ) {
			$exclude[] = (int) $pid;
		}
	}
	$exclude = array_values( array_unique( array_filter( $exclude ) ) );
	if ( $exclude ) {
		$args['post__not_in'] = array_merge( isset( $args['post__not_in'] ) ? (array) $args['post__not_in'] : array(), $exclude );
	}
	return $args;
}
add_filter( 'wp_sitemaps_posts_query_args', 'sa_seo_sitemap_exclude_utility_pages', 12, 2 );

/**
 * v2.55.7: exclude any published post/entity carrying manual `sa_noindex=1`
 * from ALL XML sitemaps (not just `page`), closing the DEBT-03 sitemap/noindex gap.
 *
 * @param array  $args      Query args.
 * @param string $post_type Post type.
 * @return array
 */
function sa_seo_sitemap_exclude_noindex( $args, $post_type ) {
	$post_type = (string) $post_type;
	if ( '' === $post_type || 'page' === $post_type ) {
		return $args;
	}
	if ( ! function_exists( 'get_posts' ) ) {
		return $args;
	}
	$exclude = get_posts(
		array(
			'post_type'      => $post_type,
			'post_status'    => 'publish',
			'posts_per_page' => 500,
			'fields'         => 'ids',
			'meta_key'       => 'sa_noindex',
			'meta_value'     => '1',
			'no_found_rows'  => true,
		)
	);
	$exclude = array_values( array_unique( array_filter( array_map( 'intval', (array) $exclude ) ) ) );
	if ( $exclude ) {
		$existing             = isset( $args['post__not_in'] ) ? array_map( 'intval', (array) $args['post__not_in'] ) : array();
		$args['post__not_in'] = array_values( array_unique( array_merge( $existing, $exclude ) ) );
	}
	return $args;
}
add_filter( 'wp_sitemaps_posts_query_args', 'sa_seo_sitemap_exclude_noindex', 18, 2 );

/**
 * v2.40.0: exclude uncategorized, unused legacy categories and duplicate attraction_type terms from taxonomy sitemaps.
 *
 * @param array  $args     Query args.
 * @param string $taxonomy Taxonomy name.
 * @return array
 */
function sa_seo_sitemap_exclude_junk_terms( $args, $taxonomy ) {
	$exclude_slugs = array();
	if ( 'category' === (string) $taxonomy ) {
		$exclude_slugs = array( 'uncategorized', 'دستهبندی-نشده', 'travel-guide', 'tourism-news', 'culture', 'travel-tips' );
	} elseif ( 'attraction_type' === (string) $taxonomy ) {
		// Duplicate slug: canonical term is `nature`.
		$exclude_slugs = array( 'natural' );
	}
	if ( ! $exclude_slugs || ! function_exists( 'get_term_by' ) ) {
		return $args;
	}
	$exclude_ids = array();
	foreach ( $exclude_slugs as $slug ) {
		$term = get_term_by( 'slug', $slug, (string) $taxonomy );
		if ( $term && isset( $term->term_id ) ) {
			$exclude_ids[] = (int) $term->term_id;
		}
	}
	if ( $exclude_ids ) {
		$existing        = isset( $args['exclude'] ) ? (array) $args['exclude'] : array();
		$args['exclude'] = array_values( array_unique( array_merge( $existing, $exclude_ids ) ) );
	}
	return $args;
}
add_filter( 'wp_sitemaps_taxonomies_query_args', 'sa_seo_sitemap_exclude_junk_terms', 15, 2 );

/**
 * v2.40.0: never emit invalid/negative XML sitemap <lastmod> timestamps (e.g. -0001-11-30 from 0000-00-00 DB dates).
 *
 * @param array   $entry     Sitemap entry.
 * @param WP_Post $post      Post object.
 * @param string  $post_type Post type.
 * @return array
 */
function sa_seo_sitemap_sanitize_lastmod( $entry, $post, $post_type ) {
	unset( $post_type );
	if ( ! is_array( $entry ) || ! isset( $entry['lastmod'] ) ) {
		return $entry;
	}
	$lm = trim( (string) $entry['lastmod'] );
	if ( '' !== $lm && 0 !== strpos( $lm, '-' ) && 0 !== strpos( $lm, '0000' ) ) {
		return $entry;
	}
	$fallback = '';
	if ( is_object( $post ) ) {
		foreach ( array( 'post_modified_gmt', 'post_date_gmt', 'post_modified', 'post_date' ) as $field ) {
			if ( ! empty( $post->$field ) && 0 !== strpos( (string) $post->$field, '0000-00-00' ) ) {
				$ts = strtotime( (string) $post->$field . ' UTC' );
				if ( $ts && $ts > 946684800 ) { // > 2000-01-01
					$fallback = gmdate( DATE_W3C, $ts );
					break;
				}
			}
		}
	}
	if ( '' !== $fallback ) {
		$entry['lastmod'] = $fallback;
	} else {
		unset( $entry['lastmod'] );
	}
	return $entry;
}
add_filter( 'wp_sitemaps_posts_entry', 'sa_seo_sitemap_sanitize_lastmod', 20, 3 );

/**
 * Phase 7 §5: exclude thin county pages from sitemap
 *
 * @param array  $args      Query args.
 * @param string $post_type Post type.
 * @return array
 */
function sa_seo_sitemap_exclude_thin_city( $args, $post_type ) {
	if ( 'city' !== $post_type ) {
		return $args;
	}
	// Build list of thin city IDs to exclude. Query all city IDs and filter.
	// Use transient to avoid heavy query on every sitemap request.
	$exclude = get_transient( 'sa_sitemap_thin_city' );
	if ( false === $exclude ) {
		$exclude = array();
		$q = new WP_Query(
			array(
				'post_type'      => 'city',
				'post_status'    => 'publish',
				'posts_per_page' => 2000,
				'fields'         => 'ids',
				'no_found_rows'  => true,
			)
		);
		foreach ( (array) $q->posts as $pid ) {
			// v2.22.75: هر صفحهٔ noindex (دستی یا خودکار) از نقشهٔ سایت بیرون می‌ماند.
			if ( function_exists( 'sa_city_noindex_reason' ) ? '' !== sa_city_noindex_reason( $pid ) : ( function_exists( 'sa_city_is_thin' ) && sa_city_is_thin( $pid ) ) ) {
				$exclude[] = (int) $pid;
			}
		}
		set_transient( 'sa_sitemap_thin_city', $exclude, 12 * HOUR_IN_SECONDS );
	}
	if ( $exclude ) {
		$args['post__not_in'] = array_merge( isset( $args['post__not_in'] ) ? (array) $args['post__not_in'] : array(), $exclude );
	}
	return $args;
}
add_filter( 'wp_sitemaps_posts_query_args', 'sa_seo_sitemap_exclude_thin_city', 15, 2 );

/**
 * Flush sitemap thin cache on city save.
 */
function sa_sitemap_thin_flush_cache() {
	delete_transient( 'sa_sitemap_thin_city' );
}
add_action( 'save_post', 'sa_sitemap_thin_flush_cache' );
add_action( 'deleted_post', 'sa_sitemap_thin_flush_cache' );
add_action( 'transition_post_status', 'sa_sitemap_thin_flush_cache' );
add_action( 'edited_term', 'sa_sitemap_thin_flush_cache' );

/**
 * Image alt fallback: use the post title when an editor forgot the alt text (never empty alt on content images).
 *
 * @param array $attr Attributes.
 * @param WP_Post $attachment Attachment.
 * @return array
 */
function sa_seo_thumbnail_alt( $attr, $attachment ) {
	// v2.55.43 (Phase-3 SEO-10): the live crawl found 1,156 rendered <img> with
	// empty alt (32% of 3,605) although the export shows content images are
	// alted — the gaps were theme/parent render paths outside the loop (cards,
	// heroes) and 40 featured attachments whose alt meta is empty. Widen the
	// fallback chain: caption → attachment title → loop title → queried title.
	// Explicitly decorative images keep their empty alt.
	if ( ! empty( $attr['alt'] ) ) {
		return $attr;
	}
	if ( ( isset( $attr['role'] ) && 'presentation' === $attr['role'] )
		|| ( ! empty( $attr['aria-hidden'] ) && 'true' === (string) $attr['aria-hidden'] ) ) {
		return $attr;
	}
	$alt = '';
	if ( $attachment instanceof WP_Post ) {
		$alt = trim( wp_strip_all_tags( (string) $attachment->post_excerpt ) );
		if ( '' === $alt ) {
			$alt = trim( wp_strip_all_tags( (string) $attachment->post_title ) );
		}
	}
	if ( '' === $alt && function_exists( 'in_the_loop' ) && in_the_loop() ) {
		$alt = trim( (string) get_the_title() );
	}
	if ( '' === $alt && function_exists( 'is_singular' ) && is_singular() && function_exists( 'get_queried_object_id' ) ) {
		$alt = trim( (string) get_the_title( get_queried_object_id() ) );
	}
	if ( '' !== $alt ) {
		$attr['alt'] = $alt;
	}
	return $attr;
}
add_filter( 'wp_get_attachment_image_attributes', 'sa_seo_thumbnail_alt', 10, 2 );

/*
 * -------------------------------------------------------------------------
 * AI visibility (v2.22.48; AI-1 + AI-5 in docs/live-site/ai-visibility-plan.md)
 *
 * The theme is the single SEO source, so crawler policy lives here too:
 *
 *  - OAI-SearchBot (ChatGPT search) and ChatGPT-User (user-triggered fetch)
 *    are explicitly allowed, so the site can be found and cited in AI answers.
 *  - GPTBot (model-training crawler) is blocked — the owner's decision of
 *    2026-11-12 (AI-2). Search visibility does not depend on it.
 *  - The core sitemap URL (built by WordPress, pruned by this theme) is
 *    advertised explicitly.
 *
 * Like the rest of this file, everything steps aside when a dedicated SEO
 * plugin is active, so directives are never duplicated or in conflict.
 * -------------------------------------------------------------------------
 */

/**
 * Append the AI-crawler rules to the virtual robots.txt.
 *
 * Existing rules are preserved verbatim; only the extra groups and the
 * Sitemap line are appended. When the site is not public, core's blanket
 * "Disallow: /" is left untouched.
 *
 * @param string $output Existing robots.txt text.
 * @param bool   $public Whether the site is public (blog_public).
 * @return string
 */
function sa_ai_robots_txt( $output, $public ) {
	if ( ! $public || sa_seo_plugin_active() ) {
		return $output;
	}
	$sa_output = (string) $output;
	$blocks    = array();
	if ( false === strpos( $sa_output, 'OAI-SearchBot' ) ) {
		$blocks[] = "User-agent: OAI-SearchBot\n"
			. "Allow: /\n"
			. "\n"
			. "User-agent: ChatGPT-User\n"
			. "Allow: /\n"
			. "\n"
			. "User-agent: GPTBot\n"
			. 'Disallow: /';
	}
	// v2.55.11 + v2.55.13: block parameterized crawl traps on /rankings/ AND all child pages (/rankings/<slug>/?*)
	// for generic crawlers/bots while keeping Googlebot & Bingbot free to discover clean and filtered views.
	if ( false === strpos( $sa_output, 'Disallow: /rankings/*/?*' ) ) {
		$blocks[] = "User-agent: *\n"
			. "Disallow: /rankings/?*\n"
			. 'Disallow: /rankings/*/?*';
	}
	if ( false === strpos( $sa_output, 'User-agent: Googlebot' ) ) {
		$blocks[] = "User-agent: Googlebot\n"
			. "Allow: /rankings/\n"
			. "Allow: /rankings/?*\n"
			. "Allow: /rankings/*/\n"
			. "Allow: /rankings/*/?*\n"
			. "Disallow: /wp-admin/\n"
			. 'Allow: /wp-admin/admin-ajax.php';
	}
	if ( false === strpos( $sa_output, 'User-agent: Bingbot' ) ) {
		$blocks[] = "User-agent: Bingbot\n"
			. "Allow: /rankings/\n"
			. "Allow: /rankings/?*\n"
			. "Allow: /rankings/*/\n"
			. "Allow: /rankings/*/?*\n"
			. "Disallow: /wp-admin/\n"
			. 'Allow: /wp-admin/admin-ajax.php';
	}
	// v2.22.75: هسته خودش «Sitemap:» را می‌نویسد؛ فقط اگر نبود اضافه می‌کنیم (تکراری نشود).
	if ( false === stripos( $sa_output, 'Sitemap:' ) ) {
		$blocks[] = 'Sitemap: ' . home_url( '/wp-sitemap.xml' );
	}
	if ( ! $blocks ) {
		return $output;
	}
	$sa_joined = implode( "\n\n", $blocks );
	return '' === trim( $sa_output )
		? $sa_joined . "\n"
		: rtrim( $sa_output ) . "\n\n" . $sa_joined . "\n";
}
add_filter( 'robots_txt', 'sa_ai_robots_txt', 20, 2 );

/**
 * v2.22.76 — فاصله‌های اضافهٔ «معرفی کوتاه» سایت (blogdescription) در خروجی یکی می‌شوند
 * (عنوان صفحهٔ اول، og:description و اسکیما). مقدار ذخیره‌شده دست نمی‌خورد.
 *
 * @param mixed $value مقدار گزینه.
 * @return mixed
 */
function sa_normalize_blogdescription( $value ) {
	if ( ! is_string( $value ) || '' === $value ) {
		return $value;
	}
	return trim( (string) preg_replace( '/[ \t\x{00A0}]{2,}/u', ' ', $value ) );
}
add_filter( 'option_blogdescription', 'sa_normalize_blogdescription' );

/**
 * Markdown body of /llms.txt — a structured site introduction for AI tools.
 *
 * Kept deliberately small and factual: what the site is, its language, the
 * main sections with their real archive URLs, and the sitemap. Entity counts
 * are not hard-coded here because they change with every publish.
 *
 * @return string
 */
function sa_llms_txt_content() {
	$brand = sa_brand_name();
	$archive = function ( $type, $fallback ) {
		return function_exists( 'sa_archive_url' ) ? sa_archive_url( $type ) : home_url( $fallback );
	};
	$lines = array(
		'# ' . $brand . ' (Sarzamin Aryan)',
		'',
		'> رتبه‌بندی، مقایسه و رقابت شهرها و استان‌های ایران در ۴۴ شاخص (۴۳ شاخص استانی و ۲۵ شاخص شهرستانی؛ اصالت، بیکاری، تحصیلات، جمعیت و اقتصاد)؛ در کنار راهنمای فارسی استان‌ها، شهرستان‌ها و دیدنی‌ها با شناسنامهٔ جغرافیایی هر شهرستان.',
		'',
		'- زبان: فارسی (fa-IR)',
		'- نشانی: ' . home_url( '/' ),
		'',
		'## بخش‌های اصلی',
		'',
		'- [استان‌های ایران](' . $archive( 'province', '/province/' ) . '): مرور هر ۳۱ استان با نقشه، تقسیمات کشوری و دیدنی‌ها.',
		'- [شهرستان‌های ایران](' . $archive( 'city', '/city/' ) . '): شناسنامه و راهنمای سفر شهرستان‌ها.',
		'- [دیدنی‌های ایران](' . $archive( 'attraction', '/attraction/' ) . '): جاذبه‌های طبیعی، تاریخی و فرهنگی.',
	);
	if ( function_exists( 'sa_rankings_enabled' ) && sa_rankings_enabled() && function_exists( 'sa_rankings_page_url' ) ) {
		$rank_url = (string) sa_rankings_page_url();
		if ( '' !== $rank_url ) {
			$lines[] = '- [رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران](' . $rank_url . '): جدول، نقشه و خروجی CSV شاخص‌های رسمی جمعیت، مساحت، تراکم، رشد، اشتغال و سواد (مرکز آمار ایران).';
		}
		if ( function_exists( 'sa_rankings_methodology_page_url' ) ) {
			$method_url = (string) sa_rankings_methodology_page_url();
			if ( '' !== $method_url ) {
				$lines[] = '- [روش‌شناسی و منابع رتبه‌بندی](' . $method_url . '): فرمول‌های امتیازدهی، روش تساوی، هم‌ترازی مرزها، درجه‌های اطمینان و پروانهٔ داده‌ها.';
			}
		}
	}
	// v2.22.73 — بخشی که هنوز هیچ محتوای منتشرشده‌ای ندارد معرفی نمی‌شود (پیوند به صفحهٔ خالی نه).
	foreach ( array(
		array( 'travel_route', '/route/', 'مسیرهای سفر', 'مسیرهای پیشنهادی سفر در ایران.' ),
		array( 'local_food', '/food/', 'غذاهای محلی', 'غذاهای بومی استان‌ها و شهرستان‌ها.' ),
		array( 'souvenir', '/souvenir/', 'سوغات', 'سوغات و صنایع‌دستی هر منطقه.' ),
	) as $sa_sec ) {
		if ( function_exists( 'sa_type_has_published' ) && ! sa_type_has_published( $sa_sec[0] ) ) {
			continue;
		}
		$lines[] = '- [' . $sa_sec[2] . '](' . $archive( $sa_sec[0], $sa_sec[1] ) . '): ' . $sa_sec[3];
	}
	$edu = function_exists( 'sa_2026_guide_url' ) && function_exists( 'sa_guide_count' ) && sa_guide_count() > 0
		? (string) sa_2026_guide_url()
		: ( function_exists( 'sa_education_url' ) ? (string) sa_education_url() : '' );
	if ( '' !== $edu ) {
		$lines[] = '- [آموزش طبیعت‌گردی و بقا](' . $edu . '): راهنماهای کاربردی کمپینگ، بقا و سفر مسئولانه.';
	}
	$lines[] = '';
	$lines[] = '## نقشهٔ سایت';
	$lines[] = '';
	$lines[] = '- [نقشهٔ سایت XML](' . home_url( '/wp-sitemap.xml' ) . ')';
	$lines[] = '';
	return implode( "\n", $lines );
}

/**
 * Route /llms.txt to the theme (virtual file; nothing is written to disk).
 *
 * A top rewrite rule is registered on init — theme updates flush rewrite
 * rules via inc/activation.php — and the template_redirect fallback below
 * also matches the raw request path, so the URL works even before a flush.
 */
function sa_llms_txt_rewrite_rule() {
	add_rewrite_rule( '^llms\.txt$', 'index.php?sa_llms_txt=1', 'top' );
}
add_action( 'init', 'sa_llms_txt_rewrite_rule' );

/**
 * @param string[] $vars Query vars.
 * @return string[]
 */
function sa_llms_txt_query_vars( $vars ) {
	$vars[] = 'sa_llms_txt';
	return $vars;
}
add_filter( 'query_vars', 'sa_llms_txt_query_vars' );

/**
 * Serve /llms.txt as plain text and stop.
 */
function sa_llms_txt_serve() {
	if ( sa_seo_plugin_active() ) {
		return; // A dedicated SEO plugin owns crawler-facing endpoints.
	}
	$serve = (bool) get_query_var( 'sa_llms_txt' );
	if ( ! $serve && isset( $_SERVER['REQUEST_URI'] ) ) {
		$path  = (string) wp_parse_url( esc_url_raw( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotValidated -- path compared to a constant only.
		$serve = ( 'llms.txt' === trim( $path, '/' ) || 'llms.txt' === basename( $path ) );
	}
	if ( ! $serve ) {
		return;
	}
	status_header( 200 );
	header( 'Content-Type: text/plain; charset=utf-8' );
	echo sa_llms_txt_content(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- plain-text file, built from escaped URLs and fixed strings.
	exit;
}
add_action( 'template_redirect', 'sa_llms_txt_serve', 1 );

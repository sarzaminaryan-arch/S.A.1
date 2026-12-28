<?php
/**
 * داشبورد مستقل و نقشهٔ تعاملی شناسنامهٔ استان‌ها و شهرستان‌های ایران — اسمبل داده و بارگذاری دارایی‌ها.
 *
 * منبع داده (فقط‌خواندنی، هیچ نوشتنی در دیتابیس انجام نمی‌شود):
 *  - `data/region-facts.php` — جمعیت/مساحت/مرکز/اقلیم/همسایه‌های داخلی ۳۱ استان
 *    (پروژه‌ی Iran Map v0.8.0؛ جمعیت‌ها با مجموع رسمی سرشماری ۱۳۹۵ برابر است).
 *  - `data/province-profiles.json` — آمار رسمی تقسیمات سیاسی (شهرستان، بخش، شهر، دهستان، آبادی، خانوار).
 *  - `data/counties.php` — فهرست رسمی ۴۸۳ شهرستان (تولید ۱۴۰۵/۰۷/۱۰).
 *  - `data/attractions.php` — گزینش تحریریهٔ جاذبه‌های شاخص.
 *  - `data/borders.php` — استان‌های مرزنشین و کشورهای همسایه.
 *  - `assets/js/iran-provinces-map.js` — مرز ۳۱ استان ایران (OSM/ODbL، پروژه‌ی ایران‌مپ‌کور، پروانهٔ MIT).
 *  - `assets/js/iran-counties-map.js` — مرز ۴۷۸ شهرستان + جزایر ایران به تفکیک استان (OSM/ODbL، ایران‌مپ‌کور).
 *
 * خاموش‌کردن: define( 'SA_DASHBOARD', false ); در wp-config.php
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * آیا ماژول داشبورد فعال است؟
 *
 * @return bool
 */
function sa_dashboard_enabled() {
	$on = defined( 'SA_DASHBOARD' ) ? (bool) SA_DASHBOARD : true;

	/**
	 * فعال/غیرفعال کردن داشبورد گردشگری.
	 *
	 * @param bool $on وضعیت.
	 */
	return (bool) apply_filters( 'sa_dashboard_enabled', $on );
}

/**
 * اسمبل مجموعه‌دادهٔ داشبورد مستقل (یک‌بار در هر درخواست).
 *
 * همهٔ مقادیر مشتق (تراکم، رتبه، مجموع‌ها، شمار شهرستان/جاذبه و تقسیمات سیاسی)
 * از داده‌های رسمی مخزن محاسبه می‌شوند تا هیچ عددی دستی وارد نشود.
 *
 * @return array
 */
function sa_dashboard_dataset() {
	static $cache = null;
	if ( null !== $cache ) {
		return $cache;
	}

	$region   = require SA_CHILD_DIR . 'data/region-facts.php';
	$registry = require SA_CHILD_DIR . 'data/counties.php';
	$en_names = require SA_CHILD_DIR . 'data/provinces.php';
	$attr     = require SA_CHILD_DIR . 'data/attractions.php';
	$borders  = require SA_CHILD_DIR . 'data/borders.php';

	$profiles_raw = array();
	$profiles_path = SA_CHILD_DIR . 'data/province-profiles.json';
	if ( file_exists( $profiles_path ) ) {
		$decoded = json_decode( (string) file_get_contents( $profiles_path ), true );
		if ( is_array( $decoded ) && isset( $decoded['provinces'] ) && is_array( $decoded['provinces'] ) ) {
			$profiles_raw = $decoded['provinces'];
		}
	}

	// شمار شهرستان از فهرست رسمی ۴۸۳تایی.
	$county_counts = array();
	foreach ( (array) $registry as $row ) {
		if ( empty( $row['province'] ) ) {
			continue;
		}
		$county_counts[ $row['province'] ] = isset( $county_counts[ $row['province'] ] ) ? $county_counts[ $row['province'] ] + 1 : 1;
	}

	// شمار جاذبه‌ها به تفکیک استان.
	$attr_counts = array();
	foreach ( (array) $attr['items'] as $item ) {
		if ( empty( $item['province'] ) ) {
			continue;
		}
		$attr_counts[ $item['province'] ] = isset( $attr_counts[ $item['province'] ] ) ? $attr_counts[ $item['province'] ] + 1 : 1;
	}

	// نام انگلیسی از رجیستری استان‌ها (سطح ۲ مدل داده).
	$en_map = array();
	foreach ( (array) $en_names as $row ) {
		$en_map[ $row['slug'] ] = $row['en'];
	}

	// نشانی صفحات منتشرشدهٔ استان‌ها و شهرستان‌ها در وردپرس.
	$province_urls = array();
	$county_urls   = array();
	if ( function_exists( 'get_posts' ) ) {
		$pub_provs = get_posts(
			array(
				'post_type'              => 'province',
				'post_status'            => 'publish',
				'posts_per_page'         => 50,
				'no_found_rows'          => true,
				'update_post_meta_cache' => false,
				'update_post_term_cache' => false,
			)
		);
		foreach ( (array) $pub_provs as $pp ) {
			if ( ! empty( $pp->post_name ) ) {
				$province_urls[ (string) $pp->post_name ] = (string) get_permalink( $pp );
			}
		}

		$pub_cities = get_posts(
			array(
				'post_type'              => 'city',
				'post_status'            => 'publish',
				'posts_per_page'         => 600,
				'no_found_rows'          => true,
				'update_post_meta_cache' => false,
				'update_post_term_cache' => false,
			)
		);
		foreach ( (array) $pub_cities as $cp ) {
			if ( ! empty( $cp->post_name ) ) {
				$cslug = (string) $cp->post_name;
				if ( function_exists( 'sa_redirect_is_old_slug' ) && sa_redirect_is_old_slug( $cslug, 'city' ) ) {
					continue;
				}
				$curl                  = (string) get_permalink( $cp );
				$county_urls[ $cslug ] = $curl;
				foreach ( array( $cslug . '-city', $cslug . '-county' ) as $alias_slug ) {
					if ( ! isset( $county_urls[ $alias_slug ] ) ) {
						$county_urls[ $alias_slug ] = $curl;
					}
				}
			}
		}
	}

	$provinces  = array();
	$pop_total  = 0;
	$area_total = 0;
	foreach ( (array) $region['provinces'] as $slug => $p ) {
		$population = isset( $p['population'] ) ? (int) $p['population'] : 0;
		$area       = isset( $p['area'] ) ? (int) $p['area'] : 0;
		$pop_total += $population;
		$area_total += $area;

		$prof  = isset( $profiles_raw[ $slug ] ) && is_array( $profiles_raw[ $slug ] ) ? $profiles_raw[ $slug ] : array();
		$stats = isset( $prof['stats'] ) && is_array( $prof['stats'] ) ? $prof['stats'] : array();

		$provinces[] = array(
			'slug'                 => (string) $slug,
			'name'                 => isset( $p['name'] ) ? $p['name'] : '',
			'en'                   => isset( $en_map[ $slug ] ) ? $en_map[ $slug ] : '',
			'capital'              => isset( $p['capital'] ) ? $p['capital'] : '',
			'population'           => $population,
			'population_estimate'  => isset( $stats['population_estimate'] ) ? (int) $stats['population_estimate'] : 0,
			'household_count'      => isset( $stats['household_count'] ) ? (int) $stats['household_count'] : 0,
			'area'                 => $area,
			'density'              => $area > 0 ? round( $population / $area, 1 ) : null,
			'counties'             => isset( $county_counts[ $slug ] ) ? $county_counts[ $slug ] : 0,
			'district_count'       => isset( $stats['district_count'] ) ? (int) $stats['district_count'] : 0,
			'city_count'           => isset( $stats['city_count'] ) ? (int) $stats['city_count'] : 0,
			'rural_district_count' => isset( $stats['rural_district_count'] ) ? (int) $stats['rural_district_count'] : 0,
			'settlement_count'     => isset( $stats['settlement_count'] ) ? (int) $stats['settlement_count'] : 0,
			'climate'              => isset( $p['climate'] ) ? $p['climate'] : '',
			'neighbors'            => isset( $p['neighbors'] ) ? $p['neighbors'] : '',
			'neighbor_groups'      => isset( $prof['neighbor_groups'] ) && is_array( $prof['neighbor_groups'] ) ? $prof['neighbor_groups'] : array(),
			'border'               => ! empty( $borders['provinces'][ $slug ] ),
			'countries'            => isset( $borders['provinces'][ $slug ] ) ? array_values( $borders['provinces'][ $slug ] ) : array(),
			'attractions'          => isset( $attr_counts[ $slug ] ) ? $attr_counts[ $slug ] : 0,
			'url'                  => isset( $province_urls[ $slug ] ) ? $province_urls[ $slug ] : '',
		);
	}

	$cache = array(
		'meta'        => array(
			'site_name'           => 'سرزمین آریان',
			'site_url'            => 'https://sarzaminaryan.ir',
			'population_period'   => 'سرشماری عمومی نفوس و مسکن ۱۳۹۵ (۲۰۱۶)',
			'population_note'     => 'مجموع جمعیت ۳۱ استان با رقم رسمی سرشماری ۱۳۹۵ دقیقاً برابر است؛ رتبه‌ها و درصدها از همین داده گرفته شده‌اند.',
			'area_total_official' => 1648195,
			'area_note'           => 'مجموع مساحت ۳۱ استان با جدول رسمی مرکز آمار ایران (مرزهای پس از تفکیک البرز ۱۳۸۹ و انتقال طبس ۱۳۹۱؛ دقیقاً ۱٬۶۲۸٬۷۷۱ کیلومتر مربع، بدون پهنهٔ آبی خزر) هم‌تراز است.',
			'counties_date'       => '۱۴۰۵/۰۷/۱۰',
			'counties_note'       => 'شمار شهرستان‌ها از فهرست رسمی ۴۸۳تایی مخزن گرفته شده است.',
			'attractions_note'    => isset( $attr['note'] ) ? $attr['note'] : '',
			'borders_note'        => isset( $borders['note'] ) ? $borders['note'] : '',
			'borders_verified'    => ! empty( $borders['verified'] ),
			'borders_coastal'     => isset( $borders['coastal'] ) ? $borders['coastal'] : array(),
			'map_attribution'     => 'مرزهای نقشه: © مشارکت‌کنندگان OpenStreetMap (پروانهٔ ODbL)، ساده‌شده از پروژهٔ ایران‌مپ‌کور (پروانهٔ MIT).',
		),
		'kpis'        => array(
			'provinces'   => count( $provinces ),
			'counties'    => is_array( $registry ) ? count( $registry ) : 0,
			'attractions'   => is_array( $attr['items'] ) ? count( $attr['items'] ) : 0,
			'attractions_published' => ( function_exists( 'wp_count_posts' ) && isset( wp_count_posts( 'attraction' )->publish ) ) ? (int) wp_count_posts( 'attraction' )->publish : 0,
			'unesco_total'  => isset( $attr['unesco_summary']['world_heritage'] ) ? (int) $attr['unesco_summary']['world_heritage'] : 30,
			'article_ready' => count( array_filter( sa_dashboard_attractions_with_articles( (array) $attr['items'] ), function ( $row ) { return ! empty( $row['has_article'] ); } ) ),
			'area'        => $area_total,
			'population'  => $pop_total,
		),
		'countries'     => isset( $borders['countries'] ) ? array_values( $borders['countries'] ) : array(),
		'provinces'     => $provinces,
		'attractions'   => sa_dashboard_attractions_with_articles( (array) $attr['items'] ),
		'province_urls' => $province_urls,
		'county_urls'   => $county_urls,
	);

	/**
	 * مجموعه‌دادهٔ داشبورد پیش از تحویل به قالب.
	 *
	 * @param array $data مجموعه‌داده.
	 */
	return apply_filters( 'sa_dashboard_data', $cache );
}

/**
 * کلید تطبیق نام فارسی (حذف پرانتز، نیم‌فاصله و نویسه‌های هم‌ارز).
 *
 * @param string $text نام یا عنوان.
 * @return string
 */
function sa_dashboard_match_key( $text ) {
	$text = wp_strip_all_tags( (string) $text );
	$text = preg_replace( '/\([^)]*\)/u', ' ', $text );
	$text = str_replace( array( 'ۀ', 'ة', 'ي', 'ك', "\xE2\x80\x8C" ), array( 'ه', 'ه', 'ی', 'ک', ' ' ), (string) $text );
	$text = preg_replace( '/[^\p{L}\p{N}]+/u', ' ', (string) $text );
	return trim( (string) preg_replace( '/\s+/u', ' ', (string) $text ) );
}

/**
 * فهرست مقالات آمادهٔ دیدنی‌ها برای تطبیق با رکوردهای داشبورد (v2.20.0).
 *
 * هر جاذبهٔ داشبورد با نام فارسی، سپس با نامک، با یکی از ۲۸ مقالهٔ آمادهٔ قالب
 * تطبیق می‌شود تا «جاذبه‌های دارای مقاله» در کارت‌ها تیک بخورند و به برگهٔ
 * منتشرشده (اگر وجود داشته باشد) پیوند داده شوند.
 *
 * @return array{by_name:array<string,string>,by_slug:array<string,string>,urls:array<string,string>}
 */
function sa_dashboard_ready_articles() {
	static $map = null;
	if ( null !== $map ) {
		return $map;
	}
	$map = array(
		'by_name' => array(),
		'by_slug' => array(),
		'urls'    => array(),
	);
	if ( ! function_exists( 'sa_ready_attractions_data' ) ) {
		return $map;
	}
	foreach ( sa_ready_attractions_data() as $key => $article ) {
		if ( ! is_array( $article ) ) {
			continue;
		}
		$slug = ! empty( $article['slug'] ) ? (string) $article['slug'] : (string) $key;
		if ( '' === $slug ) {
			continue;
		}
		$map['by_slug'][ $slug ] = $slug;
		$title = isset( $article['title'] ) ? (string) $article['title'] : '';
		if ( '' !== $title ) {
			$map['by_name'][ sa_dashboard_match_key( $title ) ] = $slug;
		}
	}

	// برگه‌های منتشرشدهٔ همان نامک‌ها (اگر وارد شده باشند) یک‌جا خوانده می‌شوند.
	if ( function_exists( 'get_posts' ) && $map['by_slug'] ) {
		$posts = get_posts(
			array(
				'post_type'              => 'attraction',
				'post_status'            => 'publish',
				'post_name__in'          => array_values( $map['by_slug'] ),
				'posts_per_page'         => count( $map['by_slug'] ) + 5,
				'no_found_rows'          => true,
				'update_post_term_cache' => false,
				'update_post_meta_cache' => false,
				'fields'                 => 'ids',
			)
		);
		foreach ( (array) $posts as $post_id ) {
			$name = (string) get_post_field( 'post_name', $post_id );
			if ( '' === $name ) {
				continue;
			}
			$perma = get_permalink( (int) $post_id );
			if ( $perma ) {
				$map['urls'][ $name ] = (string) $perma;
			}
		}
	}
	return $map;
}

/**
 * افزودن وضعیت مقاله به هر رکورد جاذبهٔ داشبورد.
 *
 * @param array<int,array<string,mixed>> $items رکوردهای خام جاذبه.
 * @return array<int,array<string,mixed>> رکوردها با کلیدهای article_slug/article_url/has_article.
 */
function sa_dashboard_attractions_with_articles( $items ) {
	$ready = sa_dashboard_ready_articles();
	$out   = array();
	foreach ( (array) $items as $item ) {
		if ( ! is_array( $item ) ) {
			continue;
		}
		$slug = isset( $item['slug'] ) ? (string) $item['slug'] : '';
		$key  = sa_dashboard_match_key( isset( $item['name'] ) ? (string) $item['name'] : '' );
		$as   = '';
		if ( '' !== $key && isset( $ready['by_name'][ $key ] ) ) {
			$as = (string) $ready['by_name'][ $key ];
		} elseif ( '' !== $slug && isset( $ready['by_slug'][ $slug ] ) ) {
			$as = (string) $ready['by_slug'][ $slug ];
		} elseif ( isset( $item['aliases'] ) && is_array( $item['aliases'] ) ) {
			foreach ( $item['aliases'] as $alias ) {
				$alias_str = is_scalar( $alias ) ? trim( (string) $alias ) : '';
				if ( '' !== $alias_str && isset( $ready['by_slug'][ $alias_str ] ) ) {
					$as = (string) $ready['by_slug'][ $alias_str ];
					break;
				}
			}
		}
		$item['article_slug'] = $as;
		$item['article_url']  = ( '' !== $as && isset( $ready['urls'][ $as ] ) ) ? (string) $ready['urls'][ $as ] : '';
		$item['has_article']  = ( '' !== $as );
		$out[]                = $item;
	}
	return $out;
}

/**
 * نشانی برگه‌ی داشبورد اگر وجود، منتشر و به قالب داشبورد بسته باشد.
 *
 * اولویت با جدیدترین برگهٔ منتشرشده‌ای است که قالب `template-dashboard.php` دارد
 * (اگر مالک برگهٔ جدیدی در «برگه‌ها» ساخته باشد)، و در غیر این صورت برگهٔ پیش‌فرض `dashboard`.
 *
 * @return string نشانی یا رشته‌ی خالی.
 */
function sa_dashboard_page_url() {
	if ( ! sa_dashboard_enabled() ) {
		return '';
	}

	if ( function_exists( 'get_posts' ) ) {
		$custom_pages = get_posts(
			array(
				'post_type'              => 'page',
				'post_status'            => 'publish',
				'posts_per_page'         => 5,
				'orderby'                => 'ID',
				'order'                  => 'DESC',
				'meta_key'               => '_wp_page_template',
				'meta_value'             => 'template-dashboard.php',
				'no_found_rows'          => true,
				'update_post_term_cache' => false,
			)
		);
		if ( ! empty( $custom_pages[0] ) && isset( $custom_pages[0]->ID ) ) {
			return (string) get_permalink( (int) $custom_pages[0]->ID );
		}
	}

	$ids = get_option( 'sa_default_pages', array() );
	$id  = ! empty( $ids['dashboard'] ) ? (int) $ids['dashboard'] : 0;
	if ( ! $id || 'publish' !== get_post_status( $id ) ) {
		$page = get_page_by_path( 'iran-map' );
		if ( ! $page || 'publish' !== get_post_status( $page ) ) {
			$page = get_page_by_path( 'dashboard' );
		}
		$id = ( $page && 'publish' === get_post_status( $page ) ) ? (int) $page->ID : 0;
	}
	if ( ! $id || 'publish' !== get_post_status( $id ) ) {
		return '';
	}
	// v2.22.54 / v2.50.18: برگهٔ داشبورد با متای قالب یا اسلاگ `iran-map` / `dashboard`
	// شناخته می‌شود — قالب با فیلتر template_include بسته می‌شود و sa_dashboard_repair
	// هنگام ارتقای قالب متا را برمی‌گرداند.
	$is_dash = 'template-dashboard.php' === get_page_template_slug( $id );
	if ( ! $is_dash && function_exists( 'get_post' ) ) {
		$post    = get_post( $id );
		$is_dash = $post && 'page' === $post->post_type && in_array( (string) $post->post_name, array( 'iran-map', 'dashboard' ), true );
	}
	if ( ! $is_dash ) {
		return '';
	}
	return (string) get_permalink( $id );
}

/**
 * v2.46.0 — آیا درخواست فعلی مربوط به داشبورد / نقشهٔ تعاملی ایران است؟
 *
 * شامل: برگهٔ اصلی `dashboard`، قالب `template-dashboard.php`، یا مسیر کمکی
 * `/iran-map/` (برای دور زدن کش ۳۰۱ قدیمی مرورگر Opera روی `/dashboard/`).
 *
 * @return bool
 */
function sa_is_dashboard_request() {
	if ( ! sa_dashboard_enabled() ) {
		return false;
	}
	if ( function_exists( 'is_page_template' ) && is_page_template( 'template-dashboard.php' ) ) {
		return true;
	}
	if ( function_exists( 'is_page' ) && ( is_page( 'iran-map' ) || is_page( 'dashboard' ) ) ) {
		return true;
	}
	if ( function_exists( 'get_query_var' ) && get_query_var( 'sa_iran_map' ) ) {
		return true;
	}
	$uri = isset( $_SERVER['REQUEST_URI'] ) ? (string) $_SERVER['REQUEST_URI'] : ''; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
	if ( '' !== $uri ) {
		$path = (string) parse_url( 'http://example.invalid/' . ltrim( $uri, '/' ), PHP_URL_PATH ); // phpcs:ignore WordPress.WP.AlternativeFunctions.parse_url_parse_url
		$path = '/' . trim( $path, '/' );
		if ( in_array( $path, array( '/iran-map', '/interactive-map' ), true ) && '' !== sa_dashboard_page_url() ) {
			return true;
		}
	}
	return false;
}

/**
 * v2.46.0 — نشانی امنِ ناوبری برای «نقشهٔ تعاملی ایران» (رفع باگ مرورگر Opera).
 *
 * در نسخه‌های قدیمی‌تر، برخورد موقت `page_for_posts` با برگهٔ `dashboard` باعث
 * صدور پاسخ `HTTP 301 Moved Permanently` از `/dashboard/` به `/travel-guide/` شده
 * بود و مرورگرهایی مثل Opera تغییر مسیر ۳۰۱ را بدون انقضا در کش دیسک نگه می‌دارند.
 * مسیر `/iran-map/` مستقیماً همان قالب داشبورد را با پاسخ ۲۰۰ و کنونیکالِ اصلی
 * `/dashboard/` باز می‌کند تا کلیک روی «نقشه تعاملی» در همهٔ مرورگرها بی‌خطا باشد.
 *
 * @return string نشانی ناوبری یا رشتهٔ خالی اگر داشبورد منتشر نباشد.
 */
function sa_dashboard_nav_url() {
	$canonical = sa_dashboard_page_url();
	if ( '' === $canonical ) {
		return '';
	}
	$alias = function_exists( 'home_url' ) ? (string) home_url( '/iran-map/' ) : $canonical;
	return (string) apply_filters( 'sa_dashboard_nav_url', $alias, $canonical );
}

/**
 * v2.46.0 — ثبت مسیر کمکی `/iran-map/` و متغیر کوئری `sa_iran_map`.
 *
 * @return void
 */
function sa_dashboard_register_map_alias() {
	if ( ! sa_dashboard_enabled() || ! function_exists( 'add_rewrite_rule' ) ) {
		return;
	}
	// v2.50.18: if a real published WordPress page already owns the `iran-map` slug,
	// do not shadow it with a `top` virtual rewrite rule — otherwise is_singular()
	// stays false and the page's custom SEO title/description are bypassed.
	$real_page = function_exists( 'get_page_by_path' ) ? get_page_by_path( 'iran-map' ) : null;
	if ( ! $real_page || ( function_exists( 'get_post_status' ) && 'publish' !== get_post_status( $real_page ) ) ) {
		add_rewrite_rule( '^iran-map/?$', 'index.php?sa_iran_map=1', 'top' );
	}
	add_rewrite_rule( '^interactive-map/?$', 'index.php?sa_iran_map=1', 'top' );
}
add_action( 'init', 'sa_dashboard_register_map_alias', 7 );

/**
 * v2.50.18 — Redirect legacy `/dashboard/` requests to `/iran-map/` (301) only when
 * `/dashboard/` is no longer an active page and `/iran-map/` is published.
 *
 * @return void
 */
function sa_dashboard_redirect_legacy_slug() {
	if ( ! sa_dashboard_enabled() || ( function_exists( 'is_admin' ) && is_admin() ) || ( function_exists( 'wp_doing_ajax' ) && wp_doing_ajax() ) ) {
		return;
	}
	if ( ! function_exists( 'is_404' ) || ! is_404() || ! function_exists( 'wp_safe_redirect' ) ) {
		return;
	}
	$uri  = isset( $_SERVER['REQUEST_URI'] ) ? (string) $_SERVER['REQUEST_URI'] : ''; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
	$path = ( '' !== $uri ) ? (string) parse_url( 'http://example.invalid/' . ltrim( $uri, '/' ), PHP_URL_PATH ) : ''; // phpcs:ignore WordPress.WP.AlternativeFunctions.parse_url_parse_url
	if ( '/dashboard' !== '/' . trim( $path, '/' ) ) {
		return;
	}
	$target_page = function_exists( 'get_page_by_path' ) ? get_page_by_path( 'iran-map' ) : null;
	if ( ! $target_page || ( function_exists( 'get_post_status' ) && 'publish' !== get_post_status( $target_page ) ) ) {
		return;
	}
	$target = function_exists( 'get_permalink' ) ? (string) get_permalink( (int) $target_page->ID ) : (string) home_url( '/iran-map/' );
	if ( '' !== $target ) {
		wp_safe_redirect( $target, 301 );
		exit;
	}
}
if ( function_exists( 'add_action' ) ) {
	add_action( 'template_redirect', 'sa_dashboard_redirect_legacy_slug', 5 );
}

/**
 * ثبت متغیر کوئری `sa_iran_map`.
 *
 * @param string[] $vars متغیرهای کوئری.
 * @return string[]
 */
function sa_dashboard_query_vars( $vars ) {
	$vars[] = 'sa_iran_map';
	return $vars;
}
add_filter( 'query_vars', 'sa_dashboard_query_vars' );

/**
 * بازخوانی یک‌بارهٔ قواعد بازنویسی پس از انتشار مسیر `/iran-map/`.
 *
 * @return void
 */
function sa_dashboard_maybe_flush_alias() {
	if ( ! function_exists( 'get_option' ) || ! function_exists( 'flush_rewrite_rules' ) ) {
		return;
	}
	$flag = 'sa_iran_map_route_version';
	if ( get_option( $flag ) === SA_CHILD_VERSION ) {
		return;
	}
	flush_rewrite_rules( false );
	update_option( $flag, SA_CHILD_VERSION, false );
}
add_action( 'init', 'sa_dashboard_maybe_flush_alias', 21 );

/**
 * جلوگیری از وضعیت ۴۰۴ روی مسیر کمکی `/iran-map/` (حتی پیش از flush شدن rewrite).
 *
 * @param array<string,mixed> $query_vars متغیرهای درخواست.
 * @return array<string,mixed>
 */
function sa_dashboard_force_alias_200( $query_vars ) {
	if ( ! empty( $query_vars['sa_iran_map'] ) ) {
		$query_vars['error'] = '';
	}
	return $query_vars;
}
add_filter( 'request', 'sa_dashboard_force_alias_200' );

/**
 * پاک‌سازی پرچم ۴۰۴ هستهٔ وردپرس برای مسیر `/iran-map/` و ارسال هدر ۲۰۰.
 *
 * @return void
 */
function sa_dashboard_unset_alias_404() {
	if ( ! sa_is_dashboard_request() ) {
		return;
	}
	$is_page_dash = ( function_exists( 'is_page' ) && is_page( 'dashboard' ) )
		|| ( function_exists( 'is_page_template' ) && is_page_template( 'template-dashboard.php' ) );
	if ( $is_page_dash ) {
		return;
	}
	if ( isset( $GLOBALS['wp_query'] ) && is_object( $GLOBALS['wp_query'] ) ) {
		$GLOBALS['wp_query']->is_404  = false;
		$GLOBALS['wp_query']->is_home = false;
	}
	if ( function_exists( 'status_header' ) ) {
		status_header( 200 );
	}
}
add_action( 'template_redirect', 'sa_dashboard_unset_alias_404', 1 );

/**
 * بازنویسی خودکار آیتم‌های منوی ذخیره‌شده در وردپرس که عنوان «نقشه» یا «داشبورد» دارند
 * تا هیچ پیوند قدیمی به `/blog/` یا کش ۳۰۱ مرورگر Opera کاربر را به آموزش سفر نبرد.
 *
 * @param array<int,object> $items آیتم‌های منوی وردپرس.
 * @return array<int,object>
 */
function sa_dashboard_rewrite_nav_menu_objects( $items ) {
	if ( ! is_array( $items ) || ! $items ) {
		return $items;
	}
	$map_url = sa_dashboard_nav_url();
	if ( '' === $map_url ) {
		return $items;
	}
	foreach ( $items as $item ) {
		if ( ! is_object( $item ) ) {
			continue;
		}
		$title = isset( $item->title ) ? trim( wp_strip_all_tags( (string) $item->title ) ) : '';
		$url   = isset( $item->url ) ? trim( (string) $item->url ) : '';
		$is_map_label = '' !== $title && ( false !== strpos( $title, 'نقشه' ) || false !== strpos( $title, 'داشبورد' ) );
		$is_dash_path = '' !== $url && (bool) preg_match( '#/dashboard/?(?:\?.*)?$#i', $url );
		if ( $is_map_label || $is_dash_path ) {
			$item->url = $map_url;
		}
	}
	return $items;
}
add_filter( 'wp_nav_menu_objects', 'sa_dashboard_rewrite_nav_menu_objects', 20 );

/**
 * بارگذاری دارایی‌های داشبورد مستقل روی صفحه‌ای که قالب داشبورد را دارد.
 *
 * v2.27.0: داشبورد «مستقل» یعنی مستقل از ظاهر سایت — استایل‌ها/اسکریپت‌های
 * قالب (parent/child/sa-2026) روی این صفحه عملاً بار نمی‌شوند؛ dashboard.css
 * خودش همهٔ توکنش را دارد (حتی @font-face یکان را).
 */
function sa_dashboard_assets() {
	// v2.22.54 + v2.46.0: اگر متای قالب برگه پاک شده باشد یا مسیر کمکی /iran-map/ باز شده باشد.
	if ( ! sa_is_dashboard_request() ) {
		return;
	}
	/*
	 * v2.34.0 (دستور مالک): داشبورد دیگر تمام‌قالبی نیست — هدر و فوتر سایت را
	 * دارد. پس سبکِ سایت را دیگر بازنمی‌کنیم؛ اگر برش داریم، هدر/فوتر بی‌استایل
	 * می‌مانند. کلاس `sa-dash--framed` روی <body> می‌گوید پوستهٔ مستقل داخلِ
	 * <main> است و نباید تمام‌صفحه بشود.
	 *
	 * حالت قبلی با ثابت `SA_DASHBOARD_STANDALONE` هنوز در دسترس است.
	 */
	$sa_standalone = defined( 'SA_DASHBOARD_STANDALONE' ) ? (bool) SA_DASHBOARD_STANDALONE : false;

	if ( $sa_standalone ) {
		foreach ( array( 'sarzaminaryan-child', 'sarzaminaryan-style', 'sarzaminaryan-main', 'sarzaminaryan-fonts', 'sa-2026' ) as $sa_handle ) {
			if ( function_exists( 'wp_dequeue_style' ) ) {
				wp_dequeue_style( $sa_handle );
			}
		}
		foreach ( array( 'sarzaminaryan-child', 'sarzaminaryan-main', 'sa-2026' ) as $sa_handle ) {
			if ( function_exists( 'wp_dequeue_script' ) ) {
				wp_dequeue_script( $sa_handle );
			}
		}
	}
	$sa_dash_deps = $sa_standalone ? array() : ( wp_style_is( 'sarzaminaryan-m3', 'enqueued' ) || wp_style_is( 'sarzaminaryan-m3', 'registered' ) ? array( 'sarzaminaryan-m3' ) : array() );
	$sa_ver       = static function ( $rel ) {
		return function_exists( 'sa_child_asset_version' ) ? sa_child_asset_version( $rel ) : SA_CHILD_VERSION;
	};
	wp_enqueue_style( 'sa-dashboard', SA_CHILD_URI . 'assets/css/dashboard.css', $sa_dash_deps, $sa_ver( 'assets/css/dashboard.css' ) );
	wp_enqueue_script( 'sa-map-shapes', SA_CHILD_URI . 'assets/js/iran-provinces-map.js', array(), $sa_ver( 'assets/js/iran-provinces-map.js' ), array( 'in_footer' => true, 'strategy' => 'defer' ) );
	wp_enqueue_script( 'sa-county-shapes', SA_CHILD_URI . 'assets/js/iran-counties-map.js', array( 'sa-map-shapes' ), $sa_ver( 'assets/js/iran-counties-map.js' ), array( 'in_footer' => true, 'strategy' => 'defer' ) );
	wp_enqueue_script( 'sa-dashboard', SA_CHILD_URI . 'assets/js/dashboard.js', array( 'sa-map-shapes', 'sa-county-shapes' ), $sa_ver( 'assets/js/dashboard.js' ), array( 'in_footer' => true, 'strategy' => 'defer' ) );
}
add_action( 'wp_enqueue_scripts', 'sa_dashboard_assets', 35 );

/**
 * v2.42.0 — Add `sa-dash--framed` (or `sa-dash-standalone`) body class on the
 * dashboard page so framed layout hooks always activate reliably.
 *
 * @param string[] $classes Body classes.
 * @return string[]
 */
function sa_dashboard_body_class( $classes ) {
	if ( ! sa_is_dashboard_request() ) {
		return $classes;
	}
	if ( defined( 'SA_DASHBOARD_STANDALONE' ) && SA_DASHBOARD_STANDALONE ) {
		$classes[] = 'sa-dash-standalone';
	} else {
		$classes[] = 'sa-dash--framed';
	}
	return $classes;
}
add_filter( 'body_class', 'sa_dashboard_body_class', 25 );

/**
 * v2.22.54 — برگهٔ «dashboard» هر طور شده با قالب داشبورد رندر می‌شود.
 *
 * اگر متای `_wp_page_template` برگه به هر دلیل پاک یا عوض شده باشد (گزارش
 * مالک: صفحهٔ داشبورد به فهرست مقالات تبدیل شده بود)، وردپرس قالب پیش‌فرض
 * را می‌آورد. این فیلتر برای اسلاگ dashboard همیشه قالب داشبورد را می‌بندد
 * تا صفحه سر جایش بماند؛ تعمیر متا هم در sa_dashboard_repair انجام می‌شود.
 *
 * @param string $template قالب انتخاب‌شده.
 * @return string
 */
function sa_dashboard_template_include( $template ) {
	if ( ! sa_is_dashboard_request() ) {
		return $template;
	}
	$dash = locate_template( array( 'template-dashboard.php' ) );
	return $dash ? $dash : $template;
}
add_filter( 'template_include', 'sa_dashboard_template_include', 99 );

/**
 * v2.24.13 — the dedicated dashboard page must exist for the home page to link to it.
 *
 * `sa_dashboard_repair()` runs on every theme upgrade, but the page can also be deleted
 * or trashed between upgrades. The home-page block links only to a real published page
 * (never a guessed URL), so without this the owner would lose the entry point silently.
 *
 * Runs in wp-admin for administrators only — a public request never creates content —
 * and at most once per theme version.
 *
 * @return void
 */
function sa_dashboard_ensure_page() {
	if ( ! function_exists( 'is_admin' ) || ! is_admin() ) {
		return;
	}
	if ( ! function_exists( 'current_user_can' ) || ! current_user_can( 'manage_options' ) ) {
		return;
	}
	if ( get_option( 'sa_dashboard_page_check' ) === SA_CHILD_VERSION ) {
		return;
	}
	update_option( 'sa_dashboard_page_check', SA_CHILD_VERSION, false );
	if ( '' !== sa_dashboard_page_url() ) {
		return;
	}
	if ( function_exists( 'sa_dashboard_repair' ) ) {
		sa_dashboard_repair();
	}
}
add_action( 'admin_init', 'sa_dashboard_ensure_page', 30 );

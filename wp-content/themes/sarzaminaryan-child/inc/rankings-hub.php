<?php
/**
 * Rankings hub (v2.53.0): one dedicated child page per rankings section.
 *
 * The `/rankings/` page used to be a single mega-page: the league table, the
 * comparison tool, the LFS unemployment spotlight, the UNESCO global section,
 * the destination finder, seasonal demand, the quiz, the directory and the
 * methodology all lived behind in-page anchors. Owner directive 2026-12-24:
 * rankings is the fifth encyclopedia section (after provinces, counties,
 * attractions and nature-tourism skills) and a hub in its own right — every
 * section gets its own page, its own URL and internal links to every other
 * section.
 *
 * Each section is a child page of the rankings page (`/rankings/<slug>/`),
 * exactly like the standalone methodology page (`/rankings/methodology/`).
 * A child page carries the shortcode `[sa_rankings_section slug="..."]`
 * (created as a draft by `sa_rankings_repair()` and published by the
 * wp-agent job `20261224-rankings-hub-sections-2.53.0.json`); if the
 * shortcode is ever removed, the `the_content` filter below re-attaches the
 * section so an empty child page never renders blank.
 *
 * Links never guess a 404: `sa_rankings_section_url()` returns the published
 * child page when it exists and falls back to the in-page anchor on
 * `/rankings/` otherwise (same rule as `sa_rankings_methodology_url()`).
 *
 * @package Sarzaminaryan_Child
 * @since   2.53.0
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Registry of the rankings hub sections, in hub order.
 *
 * `render` selects the existing block renderer; no section markup lives here.
 *
 * @since 2.53.0
 * @return array<int,array{key:string,slug:string,title:string,desc:string,badge:string,anchor:string,render:string}>
 */
function sa_rankings_sections() {
	return array(
		array(
			'key'    => 'unemployment',
			'slug'   => 'unemployment',
			'title'  => 'نرخ بیکاری و بازار کار استان‌ها',
			'desc'   => 'جدول، نقشه و جست‌وجوی سریع ۳۱ استان',
			'badge'  => 'طرح نیروی کار',
			'anchor' => '#sa-lfs-hero-title',
			'render' => 'lfs',
		),
		array(
			'key'    => 'indicators',
			'slug'   => 'indicators',
			'title'  => 'جدول شاخص‌ها و رتبه‌بندی',
			'desc'   => 'جدول لیگ ۴۴ شاخص استان‌ها و شهرستان‌ها',
			'badge'  => '۴۴ شاخص',
			'anchor' => '#sa-rank-table',
			'render' => 'table',
		),
		array(
			'key'    => 'compare',
			'slug'   => 'compare',
			'title'  => 'مقایسهٔ دو یا سه شهرستان',
			'desc'   => 'رقابت رودررو در همهٔ شاخص‌ها',
			'badge'  => 'دو یا سه شهر',
			'anchor' => '#sa-rank-compare',
			'render' => 'compare',
		),
		array(
			'key'    => 'unesco',
			'slug'   => 'unesco',
			'title'  => 'جایگاه جهانی ایران و یونسکو',
			'desc'   => '۱۰ کشور برتر، همسایگان و افتخارات ۳۱ استان',
			'badge'  => 'یونسکو ۲۰۲۶',
			'anchor' => '#sa-rank-global',
			'render' => 'unesco',
		),
		array(
			'key'    => 'finder',
			'slug'   => 'finder',
			'title'  => 'کجا و کِی برویم؟',
			'desc'   => 'فیلتر با فصل، اقلیم، فاصله و افتخار جهانی',
			'badge'  => '۴۸۳ شهرستان',
			'anchor' => '#sa-rank-finder',
			'render' => 'finder',
		),
		array(
			'key'    => 'seasonal',
			'slug'   => 'seasonal',
			'title'  => 'تقاضای فصلی سفر',
			'desc'   => '۳۸ شهرستان پرتقاضا و ۱۰ استان مرکز آمار',
			'badge'  => 'درجهٔ B',
			'anchor' => '#sa-rank-seasonal',
			'render' => 'seasonal',
		),
		array(
			'key'    => 'quiz',
			'slug'   => 'quiz',
			'title'  => 'ایران‌شناسی سریع',
			'desc'   => '۲۴ سؤال ۴گزینه‌ای از داده‌های رسمی و یونسکو',
			'badge'  => 'آزمونک',
			'anchor' => '#sa-rank-quiz',
			'render' => 'quiz',
		),
		array(
			'key'    => 'directory',
			'slug'   => 'directory',
			'title'  => 'فهرست استان‌ها و شهرستان‌ها',
			'desc'   => 'پیوند مستقیم به همهٔ استان‌ها و شهرستان‌ها',
			'badge'  => '۳۱ استان · ۴۸۳ شهرستان',
			'anchor' => '#sa-rank-directory',
			'render' => 'directory',
		),
		array(
			'key'    => 'methodology',
			'slug'   => 'methodology',
			'title'  => 'روش‌شناسی و استناد',
			'desc'   => 'فرمول‌ها، مالکیت روش و منابع رسمی',
			'badge'  => 'مرجع رسمی',
			'anchor' => '#sa-rank-method',
			'render' => 'methodology',
		),
	);
}

/**
 * One registry entry by section key.
 *
 * @since 2.53.0
 * @param string $key Section key (`unemployment`, `indicators`, …).
 * @return array|null Registry entry or null for an unknown key.
 */
function sa_rankings_section( $key ) {
	foreach ( sa_rankings_sections() as $section ) {
		if ( $section['key'] === $key ) {
			return $section;
		}
	}
	return null;
}

/**
 * Section key for a child-page slug (`/rankings/<slug>/`).
 *
 * @since 2.53.0
 * @param string $slug Child-page slug.
 * @return string Section key or empty string.
 */
function sa_rankings_section_key_by_slug( $slug ) {
	foreach ( sa_rankings_sections() as $section ) {
		if ( $section['slug'] === $slug ) {
			return $section['key'];
		}
	}
	return '';
}

/**
 * Permalink of a published rankings section child page, or '' when the page
 * has not been published yet (never guesses a 404).
 *
 * @since 2.53.0
 * @param string $key Section key.
 * @return string
 */
function sa_rankings_section_page_url( $key ) {
	$section = sa_rankings_section( $key );
	if ( ! $section || ! function_exists( 'get_page_by_path' ) || ! function_exists( 'get_permalink' ) ) {
		return '';
	}
	$page = get_page_by_path( 'rankings/' . $section['slug'], OBJECT, 'page' );
	if ( ! $page || ! isset( $page->post_status ) || 'publish' !== $page->post_status ) {
		return '';
	}
	$parent_id = isset( $page->post_parent ) ? (int) $page->post_parent : 0;
	if ( $parent_id <= 0 || ! function_exists( 'sa_rankings_is_page' ) || ! sa_rankings_is_page( $parent_id ) ) {
		return '';
	}
	return (string) get_permalink( $page );
}

/**
 * Best public URL for a rankings section: its dedicated child page when
 * published, otherwise the in-page anchor on the hub (`/rankings/`).
 *
 * @since 2.53.0
 * @param string $key Section key.
 * @return string
 */
function sa_rankings_section_url( $key ) {
	$published = sa_rankings_section_page_url( $key );
	if ( '' !== $published ) {
		return $published;
	}
	$section = sa_rankings_section( $key );
	if ( ! $section || ! function_exists( 'sa_rankings_page_url' ) ) {
		return '';
	}
	$base = sa_rankings_page_url();
	return '' !== $base ? $base . $section['anchor'] : '';
}

/**
 * Whether a post is a rankings section child page (`/rankings/<slug>/`).
 *
 * @since 2.53.0
 * @param int $post_id Post ID (0 = the queried object).
 * @return bool
 */
function sa_rankings_is_section_page( $post_id = 0 ) {
	if ( ! function_exists( 'get_post' ) || ! function_exists( 'get_queried_object_id' ) ) {
		return false;
	}
	$post_id = $post_id ? (int) $post_id : (int) get_queried_object_id();
	if ( $post_id <= 0 ) {
		return false;
	}
	$post = get_post( $post_id );
	if ( ! $post || ! isset( $post->post_type, $post->post_name ) || 'page' !== $post->post_type ) {
		return false;
	}
	if ( '' === sa_rankings_section_key_by_slug( (string) $post->post_name ) ) {
		return false;
	}
	$parent_id = isset( $post->post_parent ) ? (int) $post->post_parent : 0;
	return $parent_id > 0 && function_exists( 'sa_rankings_is_page' ) && sa_rankings_is_page( $parent_id );
}

/**
 * Render one hub section with its existing block renderer.
 *
 * @since 2.53.0
 * @param string $key Section key.
 * @return string HTML ('' when the renderer is unavailable or disabled).
 */
function sa_rankings_render_section( $key ) {
	if ( ! function_exists( 'sa_rankings_enabled' ) || ! sa_rankings_enabled() ) {
		return '';
	}
	$section = sa_rankings_section( $key );
	if ( ! $section ) {
		return '';
	}
	$own_url = sa_rankings_section_page_url( $key );
	if ( '' === $own_url && function_exists( 'get_the_ID' ) && function_exists( 'get_permalink' ) && (int) get_the_ID() > 0 ) {
		$own_url = (string) get_permalink( (int) get_the_ID() );
	}

	switch ( $section['render'] ) {
		case 'lfs':
			if ( ! function_exists( 'sa_rankings_lfs_sections_html' ) || ! function_exists( 'sa_rankings_lfs_resolve' ) ) {
				return '';
			}
			return sa_rankings_lfs_sections_html( sa_rankings_lfs_resolve() );

		case 'table':
			if ( ! function_exists( 'sa_rankings_table_html' ) || ! function_exists( 'sa_rankings_request_args' ) ) {
				return '';
			}
			$args = sa_rankings_request_args();
			return sa_rankings_table_html(
				array_merge(
					$args,
					array(
						'base_url'    => $own_url,
						'jump'        => true,
						'show_table'  => true,
					)
				)
			);

		case 'compare':
			if ( ! function_exists( 'sa_rankings_compare_html' ) || ! function_exists( 'sa_rankings_request_args' ) ) {
				return '';
			}
			return sa_rankings_compare_html( sa_rankings_request_args(), $own_url );

		case 'unesco':
			if ( ! function_exists( 'sa_rankings_global_unesco_html' ) ) {
				return '';
			}
			// The UNESCO block's "نقشهٔ افتخارات" link targets a filtered
			// table view, so it stays on the hub parent (its own child page
			// renders this section only, like the main template does).
			$base = function_exists( 'sa_rankings_page_url' ) ? sa_rankings_page_url() : $own_url;
			return sa_rankings_global_unesco_html( $base );

		case 'finder':
			if ( ! function_exists( 'sa_rankings_destination_finder_html' ) ) {
				return '';
			}
			return sa_rankings_destination_finder_html( $own_url );

		case 'seasonal':
			if ( ! function_exists( 'sa_rankings_seasonal_html' ) ) {
				return '';
			}
			return sa_rankings_seasonal_html();

		case 'quiz':
			if ( ! function_exists( 'sa_rankings_quiz_html' ) ) {
				return '';
			}
			return sa_rankings_quiz_html();

		case 'directory':
			if ( ! function_exists( 'sa_rankings_directory_html' ) ) {
				return '';
			}
			return sa_rankings_directory_html();

		case 'methodology':
			if ( ! function_exists( 'sa_rankings_methodology_page_html' ) ) {
				return '';
			}
			return sa_rankings_methodology_page_html();
	}

	return '';
}

/**
 * Cross-linking strip shown on every section child page: the hub parent plus
 * every other section, so each section page reaches all the others.
 *
 * @since 2.53.0
 * @param string $current_key Section key of the page being rendered ('' on the hub).
 * @return string
 */
function sa_rankings_hub_strip_html( $current_key = '' ) {
	$hub_url = function_exists( 'sa_rankings_page_url' ) ? sa_rankings_page_url() : '';
	if ( '' === $hub_url ) {
		return '';
	}
	$out = '<nav class="sa-rank-hub-strip" aria-label="بخش‌های رتبه‌بندی ایران">';
	if ( '' === $current_key ) {
		// Active item renders as <span> (not self-link <a>) so no self-link filter or plugin can unwrap it into bare flex text (v2.55.19).
		$out .= '<span class="sa-rank-hub-strip__hub is-active" aria-current="page">همهٔ رتبه‌بندی‌ها</span>';
	} else {
		$out .= '<a class="sa-rank-hub-strip__hub" href="' . esc_url( $hub_url ) . '">همهٔ رتبه‌بندی‌ها</a>';
	}
	foreach ( sa_rankings_sections() as $section ) {
		$url = sa_rankings_section_url( $section['key'] );
		if ( '' === $url ) {
			continue;
		}
		$active = ( $section['key'] === $current_key );
		if ( $active ) {
			$out .= '<span class="sa-rank-hub-strip__link is-active" aria-current="page" data-sa-url="' . esc_url( $url ) . '">' . esc_html( $section['title'] ) . '</span>';
		} else {
			$out .= '<a class="sa-rank-hub-strip__link" href="' . esc_url( $url ) . '">' . esc_html( $section['title'] ) . '</a>';
		}
	}
	$rank100_url = function_exists( 'sa_topic_url' ) ? (string) sa_topic_url( '100-rankings' ) : '';
	if ( '' === $rank100_url ) {
		$rank100_url = rtrim( (string) $hub_url, '/' ) . '#sa-100-rankings';
	}
	$out .= '<a class="sa-rank-hub-strip__link" href="' . esc_url( $rank100_url ) . '">۱۰۰ رنکینگ</a>';
	$out .= '</nav>';
	return $out;
}

/**
 * Related encyclopedia hubs linked cleanly from /rankings/ and its children.
 *
 * @since 2.55.13
 * @return array<int,array{label:string,desc:string,url:string}>
 */
function sa_rankings_related_hubs() {
	$items = array();
	$map   = function_exists( 'sa_dashboard_page_url' ) ? (string) sa_dashboard_page_url() : '';
	if ( '' === $map ) {
		$map = home_url( '/iran-map/' );
	}
	$items[] = array(
		'label' => 'اطلس و نقشه تعاملی ایران',
		'desc'  => 'نقشهٔ ۳۱ استان و ۴۸۳ شهرستان + ۶ نمودار تحلیلی',
		'url'   => $map,
	);
	$sports = get_page_by_path( 'sports' );
	if ( $sports && isset( $sports->post_status ) && 'publish' === $sports->post_status ) {
		$items[] = array(
			'label' => 'ورزش ایران و رتبه‌بندی ورزشی استان‌ها',
			'desc'  => 'باشگاه‌ها، فوتبالیست‌ها و قهرمانان جهانی ۳۱ استان',
			'url'   => (string) get_permalink( $sports ),
		);
	}
	$tarin = function_exists( 'sa_tarin_ha_page_url' ) ? (string) sa_tarin_ha_page_url() : '';
	if ( '' !== $tarin ) {
		$items[] = array(
			'label' => 'ترین‌ها و مفاخر ایران',
			'desc'  => 'شناسنامهٔ چهره‌های نامدار ۳۱ استان',
			'url'   => $tarin,
		);
	}
	$items[] = array(
		'label' => 'راهنمای ۳۱ استان',
		'desc'  => 'پروندهٔ کامل هر استان',
		'url'   => function_exists( 'sa_archive_url' ) ? sa_archive_url( 'province' ) : home_url( '/province/' ),
	);
	$items[] = array(
		'label' => 'فهرست ۴۸۳ شهرستان',
		'desc'  => 'آرشیو شهرستان‌های ایران',
		'url'   => function_exists( 'sa_archive_url' ) ? sa_archive_url( 'city' ) : home_url( '/city/' ),
	);
	return $items;
}

/**
 * Compact HTML bar of related encyclopedia hubs (rankings ↔ iran-map ↔ sports ↔ tarin-ha).
 *
 * @since 2.55.13
 * @return string
 */
function sa_rankings_related_hubs_html() {
	$items = sa_rankings_related_hubs();
	if ( ! $items ) {
		return '';
	}
	$out  = '<section class="sa-rank-related-hubs" aria-label="بخش‌های مرتبط دانشنامه">';
	$out .= '<h2 class="sa-rank-related-hubs__title">بخش‌های مرتبط سرزمین آریان</h2>';
	$out .= '<div class="sa-rank-related-hubs__grid">';
	foreach ( $items as $item ) {
		$out .= '<a class="sa-rank-related-hubs__card" href="' . esc_url( $item['url'] ) . '">';
		$out .= '<strong>' . esc_html( $item['label'] ) . '</strong>';
		$out .= '<span>' . esc_html( $item['desc'] ) . '</span>';
		$out .= '</a>';
	}
	$out .= '</div></section>';
	return $out;
}

/**
 * Crisp inline stroke SVG icon (20×20) for each rankings hub section card.
 *
 * Zero extra HTTP requests; decorative (`aria-hidden="true"`).
 *
 * @since 2.55.15
 * @param string $key Section key.
 * @return string
 */
function sa_rankings_section_icon_svg( $key ) {
	$paths = array(
		'unemployment' => '<path d="M3 17l5-5 4 3 6-7"/><path d="M14 8h4v4"/>',
		'indicators'   => '<path d="M4 19h16"/><rect x="6" y="10" width="3" height="6" rx="1"/><rect x="11" y="6" width="3" height="10" rx="1"/><rect x="16" y="12" width="3" height="4" rx="1"/>',
		'compare'      => '<path d="M12 4v16"/><path d="M5 9h4M5 13h4M5 17h4"/><path d="M15 7h4M15 11h4M15 15h4"/>',
		'unesco'       => '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
		'finder'       => '<circle cx="12" cy="10" r="3"/><path d="M12 2a8 8 0 0 0-8 8c0 5.5 8 12 8 12s8-6.5 8-12a8 8 0 0 0-8-8Z"/>',
		'seasonal'     => '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M8 3v4M16 3v4M4 10h16"/><path d="M9 15l2 2 4-4"/>',
		'quiz'         => '<circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 0 1 5 .5c0 1.8-2.5 2-2.5 4"/><circle cx="12" cy="17" r="0.8" fill="currentColor" stroke="none"/>',
		'directory'    => '<path d="M4 6l5-2 6 2 5-2v14l-5 2-6-2-5 2Z"/><path d="M9 4v14M15 6v14"/>',
		'methodology'  => '<path d="M12 3l7 3v6c0 4.5-3 7.8-7 9-4-1.2-7-4.5-7-9V6l7-3Z"/><path d="M9 12l2 2 4-4"/>',
	);
	$body  = isset( $paths[ $key ] ) ? $paths[ $key ] : $paths['indicators'];
	return '<svg class="sa-rank-light-hub__svg" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' . $body . '</svg>';
}

/**
 * Compact 4-item KPI strip rendered on the clean /rankings/ hub landing page.
 *
 * Uses live LFS metadata when available; falls back safely in unit tests.
 *
 * @since 2.55.15
 * @return string
 */
function sa_rankings_hub_kpi_strip_html() {
	$fmt_num = static function ( $n ) {
		return function_exists( 'sa_rankings_number' ) ? sa_rankings_number( $n ) : (string) $n;
	};
	$lfs_key  = function_exists( 'sa_rankings_lfs_indicator_key' ) ? (string) sa_rankings_lfs_indicator_key() : '';
	$national = null;
	if ( '' !== $lfs_key && function_exists( 'sa_rankings_national' ) ) {
		$nat = sa_rankings_national();
		if ( isset( $nat[ $lfs_key ] ) && is_numeric( $nat[ $lfs_key ] ) ) {
			$national = (float) $nat[ $lfs_key ];
		}
	}
	$period = function_exists( 'sa_rankings_lfs_period_label' ) ? (string) sa_rankings_lfs_period_label() : '';

	$out  = '<ul class="sa-rank-hub-kpis" aria-label="خلاصهٔ آمار پایگاه داده رتبه‌بندی">';
	$out .= '<li class="sa-rank-hub-kpis__item"><strong>' . esc_html( $fmt_num( 31 ) ) . '</strong><span>استان کشور</span></li>';
	$out .= '<li class="sa-rank-hub-kpis__item"><strong>' . esc_html( $fmt_num( 483 ) ) . '</strong><span>شهرستان</span></li>';
	$out .= '<li class="sa-rank-hub-kpis__item"><strong>' . esc_html( $fmt_num( 44 ) ) . '</strong><span>شاخص (رسمی و محاسبه‌شده)</span></li>';
	if ( null !== $national && function_exists( 'sa_rankings_value_label' ) ) {
		$nat_label = sa_rankings_value_label( $lfs_key, $national );
		$sub       = '' !== $period ? 'نرخ بیکاری کشور (' . $period . ')' : 'میانگین نرخ بیکاری کشور';
		$out      .= '<li class="sa-rank-hub-kpis__item sa-rank-hub-kpis__item--accent"><strong>' . esc_html( $nat_label ) . '</strong><span>' . esc_html( $sub ) . '</span></li>';
	} else {
		$out .= '<li class="sa-rank-hub-kpis__item sa-rank-hub-kpis__item--accent"><strong>' . esc_html( $fmt_num( 9 ) ) . '</strong><span>ابزار تخصصی</span></li>';
	}
	$out .= '</ul>';
	return $out;
}

/**
 * Sticky live-data sidebar shown on the clean /rankings/ hub (desktop 2-col + sidebar).
 *
 * Includes:
 *   1. Plain GET quick-search form (`?lfs=...`, zero JS required, no crawl-trap links);
 *   2. Top 5 provinces with the lowest unemployment rate + progress bars;
 *   3. Mini inline SVG bar chart across all 31 provinces + dashed national line;
 *   4. Quick links to primary child tools (clean URLs only).
 *
 * @since 2.55.15
 * @return string
 */
function sa_rankings_hub_sidebar_html() {
	$hub_url  = function_exists( 'sa_rankings_page_url' ) ? (string) sa_rankings_page_url() : home_url( '/rankings/' );
	$lfs_url  = sa_rankings_section_url( 'unemployment' );
	$lfs_key  = function_exists( 'sa_rankings_lfs_indicator_key' ) ? (string) sa_rankings_lfs_indicator_key() : '';
	$lfs_rows = function_exists( 'sa_rankings_lfs_full' ) ? (array) sa_rankings_lfs_full() : array();
	$period   = function_exists( 'sa_rankings_lfs_period_label' ) ? (string) sa_rankings_lfs_period_label() : '';
	$national = null;
	if ( '' !== $lfs_key && function_exists( 'sa_rankings_national' ) ) {
		$nat = sa_rankings_national();
		if ( isset( $nat[ $lfs_key ] ) && is_numeric( $nat[ $lfs_key ] ) ) {
			$national = (float) $nat[ $lfs_key ];
		}
	}
	$fmt_val = static function ( $val ) use ( $lfs_key ) {
		if ( '' !== $lfs_key && function_exists( 'sa_rankings_value_label' ) ) {
			return sa_rankings_value_label( $lfs_key, $val );
		}
		return number_format( (float) $val, 1 ) . '٪';
	};
	$fmt_num = static function ( $n ) {
		return function_exists( 'sa_rankings_number' ) ? sa_rankings_number( $n ) : (string) $n;
	};

	$out = '<aside class="sa-rank-hub-side" aria-label="جست‌وجوی سریع و پیش‌نمایش داده">';

	// 1. Quick search form (routes straight to focused v2.55.14 compact lookup).
	$out .= '<section class="sa-rank-hub-panel sa-rank-hub-search">';
	$out .= '<h2 class="sa-rank-hub-panel__title">جست‌وجوی سریع استان یا شهر</h2>';
	$out .= '<form method="get" action="' . esc_url( $hub_url ) . '" class="sa-rank-hub-search__form" role="search">';
	$out .= '<label class="sa-rank-hub-search__label" for="sa-hub-lfs-q">نام استان یا مرکز شهرستان را بنویسید:</label>';
	$out .= '<div class="sa-rank-hub-search__row">';
	$out .= '<input id="sa-hub-lfs-q" name="lfs" type="search" class="sa-rank-hub-search__input" placeholder="مثلاً: شیراز، تبریز، فارس…" autocomplete="off">';
	$out .= '<button type="submit" class="sa-rank-hub-search__btn">یافتن رتبه</button>';
	$out .= '</div></form>';
	$out .= '<p class="sa-rank-hub-search__hint">نمایش فوری رتبه و مقایسه با میانگین کشوری بدون بارگذاری سنگین صفحه.</p>';
	$out .= '</section>';

	// 2. Top 5 + 3. 31-province mini inline SVG bar chart.
	if ( $lfs_rows ) {
		$max_val = 0.0;
		foreach ( $lfs_rows as $r ) {
			$v = isset( $r['value'] ) ? (float) $r['value'] : 0.0;
			if ( $v > $max_val ) {
				$max_val = $v;
			}
		}
		if ( $max_val <= 0.0 ) {
			$max_val = 12.0;
		}
		$top5  = array_slice( $lfs_rows, 0, 5 );
		$title = '' !== $period ? '۵ استان برتر با کمترین بیکاری (' . $period . ')' : '۵ استان برتر با کمترین بیکاری';

		$out .= '<section class="sa-rank-hub-panel sa-rank-hub-preview">';
		$out .= '<h2 class="sa-rank-hub-panel__title">' . esc_html( $title ) . '</h2>';
		$out .= '<ol class="sa-rank-hub-top5">';
		foreach ( $top5 as $item ) {
			$val = isset( $item['value'] ) ? (float) $item['value'] : 0.0;
			$pct = min( 100, max( 6, (int) round( ( $val / $max_val ) * 100 ) ) );
			$rnk = isset( $item['rank'] ) ? (int) $item['rank'] : 0;
			$nm  = isset( $item['name'] ) ? (string) $item['name'] : '';
			$out .= '<li class="sa-rank-hub-top5__row">';
			$out .= '<div class="sa-rank-hub-top5__meta">';
			$out .= '<span class="sa-rank-hub-top5__rank">' . esc_html( $fmt_num( $rnk ) ) . '</span>';
			$out .= '<span class="sa-rank-hub-top5__name">' . esc_html( $nm ) . '</span>';
			$out .= '<strong class="sa-rank-hub-top5__val">' . esc_html( $fmt_val( $val ) ) . '</strong>';
			$out .= '</div>';
			$out .= '<div class="sa-rank-hub-top5__bar" aria-hidden="true"><span style="width:' . $pct . '%"></span></div>';
			$out .= '</li>';
		}
		$out .= '</ol>';

		// 3. Mini 31-province SVG sparkline/bar chart.
		$svg_w   = 310;
		$svg_h   = 74;
		$count   = count( $lfs_rows );
		$slot    = $count > 0 ? ( $svg_w / $count ) : 10;
		$bar_w   = max( 4.0, round( $slot - 2.2, 2 ) );
		$chart_h = 62;
		$nat_lbl = null !== $national ? $fmt_val( $national ) : '';
		$aria    = 'نمودار میله‌ای نرخ بیکاری ' . $fmt_num( $count ) . ' استان ایران از کمترین تا بیشترین' . ( '' !== $nat_lbl ? '؛ خط‌چین میانگین کشوری ' . $nat_lbl : '' );

		$out .= '<div class="sa-rank-hub-spark">';
		$out .= '<div class="sa-rank-hub-spark__head"><span>توزیع ' . esc_html( $fmt_num( $count ) ) . ' استان (کمترین ← بیشترین)</span>';
		if ( '' !== $nat_lbl ) {
			$out .= '<span class="sa-rank-hub-spark__nat">کشور: ' . esc_html( $nat_lbl ) . '</span>';
		}
		$out .= '</div>';
		$out .= '<svg class="sa-rank-hub-spark__svg" viewBox="0 0 ' . $svg_w . ' ' . $svg_h . '" role="img" aria-label="' . esc_attr( $aria ) . '">';
		foreach ( $lfs_rows as $idx => $item ) {
			$val  = isset( $item['value'] ) ? (float) $item['value'] : 0.0;
			$nm   = isset( $item['name'] ) ? (string) $item['name'] : '';
			$rnk  = isset( $item['rank'] ) ? (int) $item['rank'] : ( $idx + 1 );
			$bh   = max( 4.0, round( ( $val / $max_val ) * $chart_h, 1 ) );
			$bx   = round( $idx * $slot + 1.0, 2 );
			$by   = round( $svg_h - 6 - $bh, 1 );
			$tier = 'sa-rank-hub-spark__bar--mid';
			if ( null !== $national ) {
				if ( $val < $national - 0.5 ) {
					$tier = 'sa-rank-hub-spark__bar--low';
				} elseif ( $val > $national + 0.5 ) {
					$tier = 'sa-rank-hub-spark__bar--high';
				}
			}
			$tip  = $fmt_num( $rnk ) . '. ' . $nm . ': ' . $fmt_val( $val );
			$out .= '<rect class="sa-rank-hub-spark__bar ' . $tier . '" x="' . $bx . '" y="' . $by . '" width="' . $bar_w . '" height="' . $bh . '" rx="2"><title>' . esc_html( $tip ) . '</title></rect>';
		}
		if ( null !== $national ) {
			$ny   = round( $svg_h - 6 - ( ( $national / $max_val ) * $chart_h ), 1 );
			$out .= '<line class="sa-rank-hub-spark__line" x1="0" y1="' . $ny . '" x2="' . $svg_w . '" y2="' . $ny . '"/>';
		}
		$out .= '</svg>';
		$out .= '</div>';

		if ( '' !== $lfs_url ) {
			$out .= '<a class="sa-rank-hub-preview__more" href="' . esc_url( $lfs_url ) . '">مشاهده نقشه و جدول کامل ۳۱ استان ←</a>';
		}
		$out .= '</section>';
	}

	// 4. Clean quick links to primary child pages.
	$quick = array(
		'indicators'  => 'جدول کامل ۴۴ شاخص (رسمی و محاسبه‌شده)',
		'compare'     => 'مقایسه رودرروی شهرستان‌ها',
		'finder'      => 'پیشنهاد مقصد سفر (۴۸۳ شهر)',
		'methodology' => 'منابع و روش‌شناسی رسمی',
	);
	$out .= '<section class="sa-rank-hub-panel sa-rank-hub-quick">';
	$out .= '<h2 class="sa-rank-hub-panel__title">ابزارهای پرکاربرد</h2>';
	$out .= '<ul class="sa-rank-hub-quick__list">';
	foreach ( $quick as $q_key => $q_label ) {
		$q_url = sa_rankings_section_url( $q_key );
		if ( '' === $q_url ) {
			continue;
		}
		$out .= '<li><a href="' . esc_url( $q_url ) . '">' . esc_html( $q_label ) . '<span aria-hidden="true">←</span></a></li>';
	}
	$out .= '</ul></section>';

	$out .= '</aside>';
	return $out;
}

/**
 * Clean 9-card Hub grid rendered on the lightweight /rankings/ landing page.
 *
 * v2.55.15: When `$with_sidebar` is true (clean /rankings/ landing page only),
 * switches to a richer desktop 2-column grid + sticky live-data sidebar
 * (quick search, Top 5 provinces, 31-province inline SVG sparkline chart,
 * KPI chips, inline SVG icons and sticky top quick-jump strip) while keeping
 * zero extra HTTP requests and strict Light Hub offloading intact.
 *
 * @since 2.55.13
 * @param bool $with_sidebar Include sticky strip, KPI bar and live-data sidebar.
 * @return string
 */
function sa_rankings_hub_cards_html( $with_sidebar = false ) {
	$cards = '<div class="sa-rank-light-hub__grid">';
	foreach ( sa_rankings_sections() as $section ) {
		$url = sa_rankings_section_url( $section['key'] );
		if ( '' === $url ) {
			continue;
		}
		$cards .= '<a class="sa-rank-light-hub__card" href="' . esc_url( $url ) . '">';
		$cards .= '<div class="sa-rank-light-hub__head">';
		$cards .= '<span class="sa-rank-light-hub__icon" aria-hidden="true">' . sa_rankings_section_icon_svg( $section['key'] ) . '</span>';
		$cards .= '<span class="sa-rank-light-hub__badge">' . esc_html( $section['badge'] ) . '</span>';
		$cards .= '</div>';
		$cards .= '<h2 class="sa-rank-light-hub__title">' . esc_html( $section['title'] ) . '</h2>';
		$cards .= '<p class="sa-rank-light-hub__desc">' . esc_html( $section['desc'] ) . '</p>';
		$cards .= '<span class="sa-rank-light-hub__cta" aria-hidden="true">مشاهده بخش ←</span>';
		$cards .= '</a>';
	}
	$rank100_card_url = function_exists( 'sa_topic_url' ) ? (string) sa_topic_url( '100-rankings' ) : '';
	if ( '' === $rank100_card_url ) {
		$rank100_card_url = '#sa-100-rankings';
	}
	$cards .= '<a class="sa-rank-light-hub__card sa-rank-light-hub__card--100" href="' . esc_url( $rank100_card_url ) . '">';
	$cards .= '<div class="sa-rank-light-hub__head">';
	$cards .= '<span class="sa-rank-light-hub__icon" aria-hidden="true">' . sa_rankings_section_icon_svg( 'indicators' ) . '</span>';
	$cards .= '<span class="sa-rank-light-hub__badge">۱۰۰ مقاله</span>';
	$cards .= '</div>';
	$cards .= '<h2 class="sa-rank-light-hub__title">۱۰۰ رنکینگ</h2>';
	$cards .= '<p class="sa-rank-light-hub__desc">مجموعهٔ صد مقالهٔ رقابتی رتبه‌بندی استان‌ها و شهرستان‌های ایران بر پایهٔ آمار رسمی</p>';
	$cards .= '<span class="sa-rank-light-hub__cta" aria-hidden="true">مشاهده مجموعه ←</span>';
	$cards .= '</a>';
	$cards .= '</div>';

	if ( ! $with_sidebar ) {
		$out  = '<section class="sa-rank-light-hub" id="sa-100-rankings" aria-label="بخش‌های تخصصی رتبه‌بندی ایران">';
		$out .= '<p class="sa-rank-light-hub__intro">این صفحه دروازهٔ مرکزی ۹ ابزار و گزارش تخصصی رتبه‌بندی ایران است. برای مقایسهٔ سریع‌تر و بارگذاری سبک، هر بخش در صفحهٔ اختصاصی خود قرار دارد:</p>';
		$out .= $cards;
		$out .= '</section>';
		return $out;
	}

	$out  = '<section class="sa-rank-light-hub sa-rank-light-hub--split" id="sa-100-rankings" aria-label="بخش‌های تخصصی رتبه‌بندی ایران">';
	$out .= sa_rankings_hub_strip_html( '' );
	$out .= sa_rankings_hub_kpi_strip_html();
	$out .= '<p class="sa-rank-light-hub__intro">دروازهٔ مرکزی ۹ ابزار و گزارش تخصصی رتبه‌بندی ایران؛ برای مقایسهٔ سریع‌تر، پیش‌نمایش داده در کنار شماست و هر بخش کامل در صفحهٔ اختصاصی خود باز می‌شود:</p>';
	$out .= '<div class="sa-rank-light-hub__layout">';
	$out .= '<div class="sa-rank-light-hub__main">' . $cards . '</div>';
	$out .= sa_rankings_hub_sidebar_html();
	$out .= '</div></section>';
	return $out;
}

/**
 * Whether a given section should be omitted from `/rankings/` because its
 * dedicated child page is already published.
 *
 * v2.55.14: Keep offloaded sections closed on province/county search & filter
 * URLs too (no more 1,000-link leak when checking e.g. Lorestan!). Only an
 * explicit `?sa_legacy=1` query flag re-enables the full mega-page stack.
 *
 * @since 2.55.13
 * @param string $key        Section key (`indicators`, `directory`, …).
 * @param bool   $has_filter Whether the current request carries query filters.
 * @return bool
 */
function sa_rankings_section_offloaded( $key, $has_filter = false ) {
	$force_legacy = isset( $_GET['sa_legacy'] ) && '1' === (string) wp_unslash( $_GET['sa_legacy'] ); // phpcs:ignore WordPress.Security.NonceVerification.Recommended
	if ( $force_legacy ) {
		return false;
	}
	$enabled = apply_filters( 'sa_rankings_light_hub', true, $key, $has_filter );
	if ( ! $enabled ) {
		return false;
	}
	return '' !== sa_rankings_section_page_url( $key );
}

/**
 * Dedicated SEO title (without site suffix) for /rankings/ and its 9 child pages.
 *
 * @since 2.55.13
 * @param object|null $post Post object.
 * @return string
 */
function sa_rankings_seo_title( $post ) {
	if ( ! $post || ! isset( $post->ID, $post->post_type ) || 'page' !== $post->post_type ) {
		return '';
	}
	$id = (int) $post->ID;
	if ( function_exists( 'sa_rankings_is_page' ) && sa_rankings_is_page( $id ) ) {
		return 'رتبه‌بندی استان‌ها و شهرستان‌های ایران؛ هاب ۹ ابزار رسمی';
	}
	if ( ! sa_rankings_is_section_page( $id ) ) {
		return '';
	}
	$key    = sa_rankings_section_key_by_slug( (string) $post->post_name );
	$titles = array(
		'unemployment' => 'رتبه‌بندی نرخ بیکاری ۳۱ استان ایران (طرح نیروی کار)',
		'indicators'   => 'جدول شاخص‌ها و رتبه‌بندی ۳۱ استان و ۴۸۳ شهرستان',
		'compare'      => 'مقایسهٔ دو یا سه شهرستان ایران در ۲۵ شاخص رسمی',
		'unesco'       => 'جایگاه جهانی ایران و میراث یونسکو ۲۰۲۶',
		'finder'       => 'کجا و کِی سفر کنیم؟ یابندهٔ مقصد ۴۸۳ شهرستان',
		'seasonal'     => 'تقاضای فصلی سفر ایران؛ شهرستان‌ها و استان‌های پرتقاضا',
		'quiz'         => 'آزمونک ایران‌شناسی سریع (۲۴ سؤال رسمی)',
		'directory'    => 'فهرست کامل ۳۱ استان و ۴۸۳ شهرستان ایران',
		'methodology'  => 'روش‌شناسی، فرمول‌ها و منابع رتبه‌بندی ایران',
	);
	return isset( $titles[ $key ] ) ? $titles[ $key ] : '';
}

/**
 * Dedicated meta description (≤ 155 chars) for /rankings/ and its 9 child pages.
 *
 * @since 2.55.13
 * @param object|null $post Post object.
 * @return string
 */
function sa_rankings_seo_description( $post ) {
	if ( ! $post || ! isset( $post->ID, $post->post_type ) || 'page' !== $post->post_type ) {
		return '';
	}
	$id = (int) $post->ID;
	if ( function_exists( 'sa_rankings_is_page' ) && sa_rankings_is_page( $id ) ) {
		return 'دروازهٔ رتبه‌بندی ۳۱ استان و ۴۸۳ شهرستان ایران: نرخ بیکاری، جدول ۴۴ شاخص، مقایسهٔ شهرها، یونسکو، تقاضای فصلی و روش‌شناسی.';
	}
	if ( ! sa_rankings_is_section_page( $id ) ) {
		return '';
	}
	$key   = sa_rankings_section_key_by_slug( (string) $post->post_name );
	$descs = array(
		'unemployment' => 'نقشه و جدول رسمی نرخ بیکاری و بازار کار ۳۱ استان ایران بر پایهٔ طرح آمارگیری نیروی کار مرکز آمار با دانلود CSV.',
		'indicators'   => 'جدول لیگ قابل فیلتر و مرتب‌سازی ۴۴ شاخص (رسمی و محاسبه‌شده) برای ۳۱ استان و ۴۸۳ شهرستان ایران: جمعیت، باسوادی، شهرنشینی و اقلیم.',
		'compare'      => 'مقایسهٔ رودررو و هم‌زمان دو یا سه شهرستان ایران در شاخص‌های جمعیت، باسوادی، اقلیم، مسافت و افتخارات جهانی.',
		'unesco'       => 'رتبهٔ جهانی ایران در میراث یونسکو ۲۰۲۶، مقایسه با ۱۰ کشور برتر و همسایگان و شمار افتخارات جهانی هر یک از ۳۱ استان.',
		'finder'       => 'فیلتر هوشمند ۴۸۳ شهرستان ایران بر اساس فصل سفر، اقلیم، فاصله از تهران و ثبت جهانی یونسکو برای انتخاب مقصد.',
		'seasonal'     => 'بررسی تقاضای فصلی سفر در ۳۸ شهرستان پرتقاضا و ۱۰ استان برتر کشور بر پایهٔ داده‌های گردشگری مرکز آمار ایران.',
		'quiz'         => '۲۴ سؤال چهارگزینه‌ای و جذاب ایران‌شناسی بر پایهٔ داده‌های رسمی مرکز آمار و فهرست میراث جهانی یونسکو ۲۰۲۶.',
		'directory'    => 'دسترسی سریع و مستقیم به پروندهٔ کامل هر ۳۱ استان و ۴۸۳ شهرستان ایران به‌تفکیک استان، بدون جست‌وجوی پیچیده.',
		'methodology'  => 'توضیح شفاف فرمول‌های نرمال‌سازی، وزن‌دهی شاخص ترکیبی SIS، منابع رسمی داده و شیوهٔ استناد به رتبه‌بندی‌های سرزمین آریان.',
	);
	return isset( $descs[ $key ] ) ? $descs[ $key ] : '';
}

/**
 * JSON-LD schema node for /rankings/ (CollectionPage + ItemList + Dataset) and
 * each of its 9 child pages (CollectionPage/WebPage + isPartOf + optional Dataset).
 *
 * @since 2.55.13
 * @param object|null $post Post object.
 * @return array<string,mixed>|null
 */
function sa_rankings_schema_node( $post ) {
	if ( ! $post || ! isset( $post->ID, $post->post_type ) || 'page' !== $post->post_type || ! function_exists( 'get_permalink' ) ) {
		return null;
	}
	$id  = (int) $post->ID;
	$url = (string) get_permalink( $post );

	if ( function_exists( 'sa_rankings_is_page' ) && sa_rankings_is_page( $id ) ) {
		$items = array();
		$pos   = 1;
		foreach ( sa_rankings_sections() as $section ) {
			$s_url = sa_rankings_section_url( $section['key'] );
			if ( '' === $s_url ) {
				continue;
			}
			$items[] = array(
				'@type'    => 'ListItem',
				'position' => $pos++,
				'name'     => $section['title'],
				'url'      => $s_url,
			);
		}
		return array(
			'@type'       => 'CollectionPage',
			'@id'         => $url . '#webpage',
			'url'         => $url,
			'name'        => sa_rankings_seo_title( $post ),
			'description' => sa_rankings_seo_description( $post ),
			'inLanguage'  => 'fa-IR',
			'isPartOf'    => array( '@id' => home_url( '/#website' ) ),
			'about'       => array(
				'@type'       => 'Dataset',
				'name'        => 'پایگاه داده رتبه‌بندی استان‌ها و شهرستان‌های ایران',
				'description' => '۴۴ شاخص استانی و ۲۵ شاخص شهرستانی برای ۳۱ استان و ۴۸۳ شهرستان ایران.',
				'inLanguage'  => 'fa-IR',
				'creator'     => array( '@id' => home_url( '/#organization' ) ),
			),
			'hasPart'     => array(
				array(
					'@type'           => 'ItemList',
					'name'            => '۹ بخش تخصصی رتبه‌بندی ایران',
					'numberOfItems'   => count( $items ),
					'itemListElement' => $items,
				),
			),
			'relatedLink' => array_map(
				static function ( $r ) {
					return $r['url'];
				},
				sa_rankings_related_hubs()
			),
		);
	}

	if ( ! sa_rankings_is_section_page( $id ) ) {
		return null;
	}
	$key     = sa_rankings_section_key_by_slug( (string) $post->post_name );
	$hub_url = function_exists( 'sa_rankings_page_url' ) ? (string) sa_rankings_page_url() : home_url( '/rankings/' );
	$is_col  = in_array( $key, array( 'directory', 'indicators', 'unesco', 'seasonal' ), true );
	$node    = array(
		'@type'       => $is_col ? 'CollectionPage' : 'WebPage',
		'@id'         => $url . '#webpage',
		'url'         => $url,
		'name'        => sa_rankings_seo_title( $post ),
		'description' => sa_rankings_seo_description( $post ),
		'inLanguage'  => 'fa-IR',
		'isPartOf'    => array( '@id' => $hub_url . '#webpage' ),
	);
	if ( in_array( $key, array( 'unemployment', 'indicators', 'unesco', 'seasonal', 'finder' ), true ) ) {
		$node['about'] = array(
			'@type'       => 'Dataset',
			'name'        => sa_rankings_seo_title( $post ),
			'description' => sa_rankings_seo_description( $post ),
			'inLanguage'  => 'fa-IR',
			'creator'     => array( '@id' => home_url( '/#organization' ) ),
		);
	}
	return $node;
}

/**
 * `[sa_rankings_section slug="indicators"]` — renders the hub strip plus one
 * section on a child page (or any page the owner places it on).
 *
 * @since 2.53.0
 * @param array|string $atts Shortcode attributes.
 * @return string
 */
function sa_rankings_section_shortcode( $atts ) {
	$atts = shortcode_atts(
		array( 'slug' => '' ),
		is_array( $atts ) ? $atts : array(),
		'sa_rankings_section'
	);
	$key = sa_rankings_section_key_by_slug( sanitize_text_field( (string) $atts['slug'] ) );
	if ( '' === $key ) {
		return '';
	}
	$html = sa_rankings_hub_strip_html( $key );
	$html .= '<div class="sa-rank-page sa-rank-page--embed" dir="rtl">' . sa_rankings_render_section( $key ) . '</div>';
	$html .= sa_rankings_related_hubs_html();
	return $html;
}
add_shortcode( 'sa_rankings_section', 'sa_rankings_section_shortcode' );

/**
 * Re-attach the section block to a rankings section child page whose content
 * lost the `[sa_rankings_section]` shortcode (same safety net as the
 * methodology page filter). Runs before `do_shortcode` so a shortcode that
 * is still present is left to render the strip and the section itself.
 *
 * @since 2.53.0
 * @param string $content Post content.
 * @return string
 */
function sa_rankings_section_page_content( $content ) {
	static $done = false;

	if ( ! function_exists( 'sa_rankings_enabled' ) || ! sa_rankings_enabled() ) {
		return $content;
	}
	if ( ! function_exists( 'is_singular' ) || ! function_exists( 'in_the_loop' ) || ! function_exists( 'is_main_query' ) ) {
		return $content;
	}
	if ( ! is_singular( 'page' ) || ! in_the_loop() || ! is_main_query() ) {
		return $content;
	}
	$post_id = (int) get_the_ID();
	if ( ! sa_rankings_is_section_page( $post_id ) ) {
		return $content;
	}
	// The methodology child page has its own dedicated filter.
	if ( function_exists( 'sa_rankings_is_methodology_page' ) && sa_rankings_is_methodology_page( $post_id ) ) {
		return $content;
	}
	// A page still carrying the shortcode is left to the shortcode (it
	// renders the strip + section itself); check before the once-only flag.
	if ( function_exists( 'has_shortcode' ) && has_shortcode( (string) $content, 'sa_rankings_section' ) ) {
		return $content;
	}
	if ( $done ) {
		return $content;
	}

	$key = sa_rankings_section_key_by_slug( (string) get_post_field( 'post_name', $post_id ) );
	if ( '' === $key ) {
		return $content;
	}

	$done = true;
	$out  = sa_rankings_hub_strip_html( $key );
	$out .= '<div class="sa-rank-page sa-rank-page--embed" dir="rtl">' . sa_rankings_render_section( $key ) . '</div>';
	$out .= sa_rankings_related_hubs_html();
	return $content . $out;
}
add_filter( 'the_content', 'sa_rankings_section_page_content', 10 );

/**
 * Load the rankings stylesheet and script on section child pages too.
 *
 * @since 2.53.0
 * @return void
 */
function sa_rankings_hub_assets() {
	if ( ! function_exists( 'sa_rankings_enabled' ) || ! sa_rankings_enabled() ) {
		return;
	}
	if ( ! function_exists( 'is_page' ) || ! is_page() || ! sa_rankings_is_section_page() ) {
		return;
	}
	if ( function_exists( 'wp_style_is' ) && wp_style_is( 'sa-rankings', 'registered' ) ) {
		wp_enqueue_style( 'sa-rankings' );
	}
	if ( function_exists( 'wp_script_is' ) && wp_script_is( 'sa-rankings', 'registered' ) ) {
		wp_enqueue_script( 'sa-rankings' );
	}
}
add_action( 'wp_enqueue_scripts', 'sa_rankings_hub_assets', 28 );

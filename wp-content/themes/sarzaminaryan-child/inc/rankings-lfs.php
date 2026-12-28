<?php
/**
 * رتبه‌بندی نرخ بیکاری استان‌ها (v0.1) — جست‌وجوی بزرگ، کارت نتیجه، نقشهٔ ۳۱ استان،
 * فهرست کامل، خروجی CSV و بازخوردِ ناشناس؛ همهٔ این‌ها یک بخشِ همان صفحهٔ رتبه‌بندی‌اند
 * (هیچ صفحهٔ دومی ساخته نمی‌شود و هیچ تغییرمسیری اضافه نمی‌شود).
 *
 * داده تماماً از `data/rankings-lfs.php` می‌آید (ادغام‌شده در sa_rankings_data)؛
 * شاخص با `lfs_unemployment` شناسایی می‌شود و غیبتش همهٔ این بخش‌ها را بی‌اثر می‌کند.
 *
 * بدون جاوااسکریپت: فرم جست‌وجو با GET کار می‌کند (نام استان یا شهر → resolve سمت سرور)،
 * کارت و فهرست و نقشه همه سروری‌اند؛ JS فقط تکمیل خودکار و به‌روزرسانی بی‌درنگ اضافه می‌کند.
 *
 * @package Sarzaminaryan_Child
 * @since   2.50.4
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/* -------------------------------------------------------------------------
 * داده.
 * ---------------------------------------------------------------------- */

/**
 * کلید شاخص نرخ بیکاری در لایهٔ داده، یا رشتهٔ خالی وقتی شاخص موجود نیست.
 *
 * @return string
 */
function sa_rankings_lfs_indicator_key() {
	$key = 'lfs_unemployment';

	return sa_rankings_indicator( $key ) ? $key : '';
}

/**
 * متادیتای دوره و منبع (کلیدهای lfs_* در meta).
 *
 * @return array
 */
function sa_rankings_lfs_meta() {
	$meta = sa_rankings_meta();
	$out  = array();
	foreach ( (array) $meta as $key => $value ) {
		if ( 0 === strpos( (string) $key, 'lfs_' ) ) {
			$out[ $key ] = $value;
		}
	}

	return $out;
}

/**
 * رتبه‌بندی کامل استان‌ها برای شاخص نرخ بیکاری (کمترین = رتبهٔ ۱)، کش‌شده.
 *
 * @return array[] فهرست ردیف‌های sa_rankings_full_ranking.
 */
function sa_rankings_lfs_full() {
	$key = sa_rankings_lfs_indicator_key();
	if ( '' === $key ) {
		return array();
	}

	return sa_rankings_full_ranking( 'province', $key, 'asc' );
}

/**
 * اطلاعات یک استان در رتبه‌بندی نرخ بیکاری.
 *
 * @param string $slug نامک استان.
 * @return array|null `rank`, `total`, `value`, `name`, `better` (تعداد استان‌هایی که وضعش
 *                    از آن‌ها بهتر است)، `peers` (نام استان‌های هم‌ارز).
 */
function sa_rankings_lfs_province( $slug ) {
	$key = sa_rankings_lfs_indicator_key();
	if ( '' === $key ) {
		return null;
	}
	$found = sa_rankings_rank( 'province', $slug, $key, 'asc' );
	if ( ! $found ) {
		return null;
	}

	$peers = array();
	foreach ( sa_rankings_lfs_full() as $item ) {
		if ( $item['slug'] !== $slug && $item['value'] == $found['value'] ) { // phpcs:ignore Universal.Operators.StrictComparisons.LooseEqual -- numeric values.
			$peers[] = $item['name'];
		}
	}

	return array(
		'slug'    => (string) $slug,
		'name'    => sa_rankings_province_name( $slug ),
		'rank'    => (int) $found['rank'],
		'total'   => (int) $found['total'],
		'value'   => $found['value'],
		'better'  => max( 0, (int) $found['total'] - (int) $found['rank'] - count( $peers ) ),
		'peers'   => $peers,
	);
}

/**
 * دادهٔ نقشه (viewBox + مسیرهای ۳۱ استان) یا آرایهٔ خالی.
 *
 * @return array
 */
function sa_rankings_lfs_map_data() {
	static $map = null;

	if ( null !== $map ) {
		return $map;
	}

	$map   = array();
	$file  = SA_CHILD_DIR . 'data/rankings-map.php';
	if ( is_readable( $file ) ) {
		$loaded = include $file;
		if ( is_array( $loaded ) ) {
			$map = $loaded;
		}
	}

	return $map;
}

/**
 * متن واردشدهٔ پارامتر `lfs` — نامک یا هر نام استان/شهر؛ خروجی پس از resolve.
 *
 * `resolve` سه حالت دارد: `slug` (یک استان پیدا شد)، `matches` (چند نامزد) یا
 * `typed` (چیزی نوشته شده ولی پیدا نشده). بدون پارامتر هر سه خالی‌اند.
 *
 * @return array `slug`, `matches`, `typed`, `via`.
 */
function sa_rankings_lfs_resolve() {
	static $resolved = null;

	if ( null !== $resolved ) {
		return $resolved;
	}

	$resolved = array( 'slug' => '', 'matches' => array(), 'typed' => '', 'via' => '' );
	$get      = ( isset( $_GET ) && is_array( $_GET ) ) ? $_GET : array(); // phpcs:ignore WordPress.Security.NonceVerification.Recommended
	if ( ! isset( $get['lfs'] ) ) {
		return $resolved;
	}

	$typed = sanitize_text_field( wp_unslash( $get['lfs'] ) );
	$typed = trim( (string) $typed );
	if ( '' === $typed ) {
		return $resolved;
	}
	$resolved['typed'] = $typed;

	$slug = sa_rankings_clean_slug( $typed );
	if ( '' !== $slug && sa_rankings_row( 'province', $slug ) ) {
		$resolved['slug'] = $slug;
		$resolved['via']  = 'slug';

		return $resolved;
	}

	$found = sa_rankings_find_province( $typed );
	$resolved['slug']    = (string) $found['slug'];
	$resolved['matches'] = (array) $found['matches'];
	$resolved['via']     = (string) $found['via'];

	return $resolved;
}

/**
 * نتیجهٔ جست‌وجوی نام استان/شهر: نامک استان، نامزدها و روش پیدا شدن.
 *
 * ترتیب: نامک → نام دقیق استان → نام بخشی استان → نام دقیق شهرستان → نام بخشی شهرستان.
 * «شیراز» شهرستان است و به «فارس» می‌رسد؛ «آذربایجان» دو نامزد و «خراسان» سه نامزد
 * برمی‌گرداند تا کاربر خودش انتخاب کند.
 *
 * @param string $text متن خام کاربر.
 * @return array `slug` (خالی وقتی حل‌نشده)، `matches` (نامک استان‌ها)، `via`.
 */
function sa_rankings_find_province( $text ) {
	$text = trim( (string) $text );
	if ( '' === $text ) {
		return array( 'slug' => '', 'matches' => array(), 'via' => '' );
	}

	$slug = sa_rankings_clean_slug( $text );
	if ( '' !== $slug && sa_rankings_row( 'province', $slug ) ) {
		return array( 'slug' => $slug, 'matches' => array(), 'via' => 'slug' );
	}

	$name  = sa_rankings_search_key( $text );
	$exact = array();
	$part  = array();
	foreach ( sa_rankings_rows( 'province' ) as $province_slug => $row ) {
		$key = sa_rankings_search_key( isset( $row['name'] ) ? $row['name'] : '' );
		if ( '' === $key ) {
			continue;
		}
		if ( $key === $name ) {
			$exact[] = $province_slug;
			continue;
		}
		if ( false !== strpos( $key, $name ) ) {
			$part[] = $province_slug;
		}
	}
	$matches = $exact ? $exact : $part;
	if ( 1 === count( $matches ) ) {
		return array( 'slug' => $matches[0], 'matches' => array(), 'via' => 'name' );
	}
	if ( count( $matches ) > 1 ) {
		return array( 'slug' => '', 'matches' => array_slice( array_values( array_unique( $matches ) ), 0, 8 ), 'via' => 'name' );
	}

	// شهرستان‌ها: نام شهر → استانش (مثلاً «شیراز» ← «فارس»).
	$county = sa_rankings_find_county( $text );
	if ( '' !== $county['slug'] ) {
		$row = sa_rankings_row( 'county', $county['slug'] );
		if ( $row && ! empty( $row['province'] ) && sa_rankings_row( 'province', $row['province'] ) ) {
			return array( 'slug' => $row['province'], 'matches' => array(), 'via' => 'county' );
		}
	}
	$province_matches = array();
	foreach ( (array) $county['matches'] as $county_slug ) {
		$row = sa_rankings_row( 'county', $county_slug );
		if ( $row && ! empty( $row['province'] ) ) {
			$province_matches[ $row['province'] ] = true;
		}
	}
	if ( $province_matches ) {
		return array( 'slug' => '', 'matches' => array_slice( array_keys( $province_matches ), 0, 8 ), 'via' => 'county' );
	}

	return array( 'slug' => '', 'matches' => array(), 'via' => '' );
}

/**
 * دادهٔ جاسازی‌شده برای جاوااسکریپت: هر ۳۱ استان (نام، رتبه، مقدار، لینک) + فهرست
 * نام‌های استان و شهرستان‌ها برای تکمیل خودکار. حجم تقریبی ۱۲ کیلوبایت.
 *
 * @return array
 */
function sa_rankings_lfs_payload() {
	$key = sa_rankings_lfs_indicator_key();
	if ( '' === $key ) {
		return array();
	}

	$provinces  = array();
	$sa_lfs_all = sa_rankings_lfs_full();
	$sa_lfs_tot = count( $sa_lfs_all );
	$val_counts = array();
	foreach ( $sa_lfs_all as $item ) {
		$vk                = number_format( (float) $item['value'], 4, '.', '' );
		$val_counts[ $vk ] = isset( $val_counts[ $vk ] ) ? $val_counts[ $vk ] + 1 : 1;
	}
	foreach ( $sa_lfs_all as $item ) {
		$vk    = number_format( (float) $item['value'], 4, '.', '' );
		$peers = max( 0, $val_counts[ $vk ] - 1 );
		$provinces[ $item['slug'] ] = array(
			$item['name'],
			(int) $item['rank'],
			$item['value'] + 0,
			max( 0, $sa_lfs_tot - (int) $item['rank'] - $peers ),
			sa_rankings_entity_url( $item['slug'], 'province' ),
		);
	}

	$places = array();
	foreach ( sa_rankings_rows( 'province' ) as $slug => $row ) {
		$places[] = array( isset( $row['name'] ) ? (string) $row['name'] : '', (string) $slug );
	}
	foreach ( sa_rankings_rows( 'county' ) as $row ) {
		if ( ! empty( $row['province'] ) && isset( $row['name'] ) ) {
			$places[] = array( (string) $row['name'], (string) $row['province'] );
		}
	}

	$meta = sa_rankings_lfs_meta();

	return array(
		'indicator' => $key,
		'period'    => isset( $meta['lfs_period'] ) ? $meta['lfs_period'] : '',
		'national'  => isset( sa_rankings_national()[ $key ] ) ? sa_rankings_national()[ $key ] + 0 : 0,
		'page'      => sa_rankings_page_url(),
		'csv'       => sa_rankings_lfs_csv_url(),
		'ajax'      => function_exists( 'admin_url' ) ? admin_url( 'admin-ajax.php' ) : '/wp-admin/admin-ajax.php',
		'provinces' => $provinces,
		'places'    => $places,
	);
}

/* -------------------------------------------------------------------------
 * بخش‌های صفحه.
 * ---------------------------------------------------------------------- */

/**
 * جست‌وجوی بزرگ بالای صفحه: یک فرم GET که بدون JS هم کار می‌کند.
 *
 * @param array $resolve خروجی sa_rankings_lfs_resolve.
 * @return string
 */
function sa_rankings_lfs_hero_html( array $resolve, $compact = false ) {
	$key = sa_rankings_lfs_indicator_key();
	if ( '' === $key ) {
		return '';
	}

	$base   = sa_rankings_page_url();
	$typed  = isset( $resolve['typed'] ) ? (string) $resolve['typed'] : '';
	$out    = '<section class="sa-lfs__hero" aria-labelledby="sa-lfs-hero-title">';
	$out   .= '<h2 id="sa-lfs-hero-title" class="sa-lfs__hero-title">رتبهٔ استانت را پیدا کن</h2>';
	$out   .= '<p class="sa-lfs__hero-sub">نام استان یا شهرتان را بنویسید؛ رتبهٔ آن از نظر نرخ بیکاری را همان‌جا می‌بینید.</p>';
	$out   .= '<form class="sa-lfs__search" method="get" action="' . esc_url( $base ) . '">';
	$out   .= '<label class="screen-reader-text" for="sa-lfs-q">نام استان یا شهر</label>';
	$out   .= '<input type="search" id="sa-lfs-q" name="lfs" value="' . esc_attr( $typed ) . '" placeholder="مثلاً: فارس، شیراز، تهران…" autocomplete="off" spellcheck="false" data-sa-lfs-search aria-controls="sa-lfs-suggest" aria-expanded="false">';
	$out   .= '<button type="submit" class="sa-lfs__submit">رتبه را نشان بده</button>';
	$out   .= '<ul id="sa-lfs-suggest" class="sa-lfs__suggest" role="listbox" hidden data-sa-lfs-suggest></ul>';
	$out   .= '</form>';

	$out .= '<p class="sa-lfs__hero-hint">';
	if ( $compact ) {
		$lfs_hub = function_exists( 'sa_rankings_section_url' ) ? sa_rankings_section_url( 'unemployment' ) : $base;
		$out    .= 'برای دیدن نقشه و جدول کامل ۳۱ استان، <a href="' . esc_url( $lfs_hub ) . '">صفحهٔ تخصصی نرخ بیکاری استان‌ها</a> را باز کنید.';
	} else {
		$out .= esc_html(
			sprintf(
				'همهٔ %s استان در فهرست پایین صفحه هستند؛ یا مستقیم از نقشه انتخاب کنید.',
				sa_rankings_number( count( sa_rankings_lfs_full() ) )
			)
		);
	}
	$out .= '</p>';
	$out .= '</section>';

	return $out;
}

/**
 * پیام برای ورودیِ مبهم یا ناموجود (وقتی کارت ساخته نمی‌شود).
 *
 * @param array $resolve خروجی sa_rankings_lfs_resolve.
 * @return string
 */
function sa_rankings_lfs_message_html( array $resolve ) {
	$typed = isset( $resolve['typed'] ) ? (string) $resolve['typed'] : '';
	if ( '' === $typed || '' !== $resolve['slug'] ) {
		return '';
	}

	$out = '<div class="sa-lfs__message">';
	if ( $resolve['matches'] ) {
		$out .= '<p>چند استان با این نام پیدا شد؛ یکی را انتخاب کنید:</p><ul class="sa-lfs__suggest-static">';
		foreach ( $resolve['matches'] as $slug ) {
			$name = sa_rankings_province_name( $slug );
			if ( '' === $name ) {
				continue;
			}
			$url = sa_rankings_page_url( array( 'lfs' => $slug ) ) . '#sa-lfs-card';
			// v2.55.11: suggestion links are parametric («?lfs=…») → nofollow.
			$out .= '<li><a href="' . esc_url( $url ) . '" rel="nofollow">' . esc_html( $name ) . '</a></li>';
		}
		$out .= '</ul>';
	} else {
		$out .= '<p>استانی با نام «' . esc_html( $typed ) . '» پیدا نشد. نام استان (مثل «فارس») یا شهرستان اصلی‌اش (مثل «شیراز») را کامل‌تر بنویسید.</p>';
	}
	$out .= '</div>';

	return $out;
}

/**
 * کارت نتیجه: «استان X: رتبهٔ N از T» + جملهٔ وضعیت + رقم و منبع.
 *
 * @param string $slug نامک استانِ انتخاب‌شده (خالی = بدون کارت).
 * @return string
 */
function sa_rankings_lfs_card_html( $slug ) {
	$key = sa_rankings_lfs_indicator_key();
	if ( '' === $key || '' === (string) $slug ) {
		return '';
	}
	$info = sa_rankings_lfs_province( $slug );
	if ( ! $info ) {
		return '';
	}

	$meta     = sa_rankings_lfs_meta();
	$national = isset( sa_rankings_national()[ $key ] ) ? sa_rankings_national()[ $key ] : null;
	$period   = isset( $meta['lfs_period'] ) ? $meta['lfs_period'] : '';
	$value    = sa_rankings_value_label( $key, $info['value'] );
	$better   = (int) $info['better'];
	$total    = (int) $info['total'];

	$better_sentence = $better > 0
		? sprintf( 'وضعش از %s استان دیگر بهتر است.', sa_rankings_number( $better ) )
		: 'از هیچ استان دیگری بهتر نیست — آخرین رتبهٔ فهرست است.';
	$peer_sentence = '';
	if ( $info['peers'] ) {
		$peer_sentence = ' با ' . implode( '، ', array_map( 'esc_html', $info['peers'] ) ) . ' هم‌رتبه است.';
	}

	$out  = '<section id="sa-lfs-card" class="sa-lfs__card is-selected" data-sa-lfs-card data-province="' . esc_attr( $slug ) . '">';
	$out .= '<p class="sa-lfs__card-kicker">رتبهٔ استان شما · ' . esc_html( $period ) . ( function_exists( 'sa_rankings_lfs_confidence_badge_html' ) ? ' ' . sa_rankings_lfs_confidence_badge_html() : '' ) . '</p>';
	$out .= '<h2 class="sa-lfs__card-title">استان ' . esc_html( $info['name'] ) . ': رتبهٔ ' . esc_html( sa_rankings_number( $info['rank'] ) ) . ' از ' . esc_html( sa_rankings_number( $total ) ) . '</h2>';
	$out .= '<p class="sa-lfs__card-sentence">نرخ بیکاری ' . esc_html( $info['name'] ) . ' ' . esc_html( $value ) . ' است؛ ' . esc_html( $better_sentence ) . $peer_sentence . '</p>';
	$out .= '<dl class="sa-lfs__card-facts">';
	$out .= '<div><dt>رتبه</dt><dd>' . esc_html( sa_rankings_number( $info['rank'] ) ) . ' از ' . esc_html( sa_rankings_number( $total ) ) . '</dd></div>';
	$out .= '<div><dt>نرخ بیکاری استان</dt><dd>' . esc_html( $value ) . '</dd></div>';
	if ( null !== $national ) {
		$nat_text = sa_rankings_value_label( $key, $national );
		$prev_p   = isset( $meta['lfs_prev_period'] ) ? (string) $meta['lfs_prev_period'] : '';
		$prev_n   = isset( $meta['lfs_prev_national'] ) ? $meta['lfs_prev_national'] : null;
		if ( '' !== $prev_p && null !== $prev_n && is_numeric( $prev_n ) ) {
			$diff_pp   = round( (float) $national - (float) $prev_n, 1 );
			$sign      = $diff_pp > 0 ? '+' : ( $diff_pp < 0 ? '−' : '' );
			$nat_text .= sprintf( ' (%s%s نسبت به %s)', $sign, sa_rankings_number( abs( $diff_pp ), 1 ), $prev_p );
		}
		$out .= '<div><dt>رقم کشوری</dt><dd>' . esc_html( $nat_text ) . '</dd></div>';
	}
	$out .= '<div><dt>دوره</dt><dd>' . esc_html( $period ) . '</dd></div>';
	$out .= '</dl>';

	$links = '';
	$url   = sa_rankings_entity_url( $slug, 'province' );
	if ( $url ) {
		$links .= '<a class="sa-lfs__card-link" href="' . esc_url( $url ) . '">صفحهٔ استان ' . esc_html( $info['name'] ) . '</a>';
	}
	$csv = sa_rankings_lfs_csv_url();
	if ( $csv ) {
		$links .= '<a class="sa-lfs__card-link" href="' . esc_url( $csv ) . '" download rel="nofollow">دانلود جدول کامل (CSV)</a>';
	}
	$clear = sa_rankings_page_url() . '#sa-lfs-hero-title';
	$links .= '<a class="sa-lfs__card-link sa-lfs__card-link--clear" href="' . esc_url( $clear ) . '">جست‌وجوی دیگر</a>';
	$out   .= '<p class="sa-lfs__card-links">' . $links . '</p>';
	$out   .= '</section>';

	return $out;
}

/**
 * نقشهٔ SVG با رنگ‌آمیزی شاخص (کمترین نرخ = سبز، بیشترین = قرمز) + راهنمای رنگ.
 *
 * @param string $slug استانِ انتخاب‌شده (برای هایلایت).
 * @return string
 */
function sa_rankings_lfs_map_html( $slug ) {
	$key = sa_rankings_lfs_indicator_key();
	$map = sa_rankings_lfs_map_data();
	if ( '' === $key || empty( $map['groups'] ) || empty( $map['viewBox'] ) ) {
		return '';
	}

	// مرزهای پله‌ای برای رنگ‌آمیزی (واحدها: درصد).
	$breaks = array( 5.5, 6.5, 7.5, 8.5, 9.5 );
	$classes = array(
		'q0' => 'کمتر از ۵٫۵٪',
		'q1' => '۵٫۵ تا ۶٫۵٪',
		'q2' => '۶٫۵ تا ۷٫۵٪',
		'q3' => '۷٫۵ تا ۸٫۵٪',
		'q4' => '۸٫۵ تا ۹٫۵٪',
		'q5' => '۹٫۵٪ و بیشتر',
	);
	$bucket = static function ( $value ) use ( $breaks ) {
		$n = 0;
		foreach ( $breaks as $limit ) {
			if ( $value < $limit ) {
				return 'q' . $n;
			}
			++$n;
		}

		return 'q5';
	};

	$full = array();
	foreach ( sa_rankings_lfs_full() as $item ) {
		$full[ $item['slug'] ] = $item;
	}
	$total  = count( $full );
	$period = function_exists( 'sa_rankings_lfs_period_label' ) ? sa_rankings_lfs_period_label() : 'آخرین دوره';

	$out  = '<section class="sa-lfs__map" aria-labelledby="sa-lfs-map-title">';
	$out .= '<h2 id="sa-lfs-map-title" class="sa-lfs__section-title">نقشهٔ استان‌ها — رنگ از نرخ بیکاری</h2>';
	$out .= '<div class="sa-lfs__map-frame">';
	$out .= '<svg class="sa-lfs__svg" viewBox="' . esc_attr( $map['viewBox'] ) . '" role="img" aria-label="' . esc_attr( 'نقشهٔ ۳۱ استان ایران، رنگ‌آمیزی بر پایهٔ نرخ بیکاری ' . $period ) . '">';
	foreach ( $map['groups'] as $group_slug => $d ) {
		if ( ! isset( $full[ $group_slug ] ) ) {
			continue;
		}
		$item   = $full[ $group_slug ];
		$q      = $bucket( $item['value'] );
		$sel    = ( $group_slug === $slug ) ? ' is-selected' : '';
		$label  = sprintf(
			'استان %s — نرخ بیکاری %s، رتبهٔ %s از %s',
			$item['name'],
			sa_rankings_value_label( $key, $item['value'] ),
			sa_rankings_number( $item['rank'] ),
			sa_rankings_number( $total )
		);
		$out .= '<g class="sa-lfs__p sa-lfs__' . esc_attr( $q ) . $sel . '" data-province="' . esc_attr( $group_slug ) . '" role="button" tabindex="0" aria-label="' . esc_attr( $label ) . '">';
		$out .= '<title>' . esc_html( $label ) . '</title>';
		$out .= '<path d="' . esc_attr( $d ) . '"></path>';
		$out .= '</g>';
	}
	$out .= '</svg>';
	$out .= '</div>';

	$out .= '<ul class="sa-lfs__legend">';
	foreach ( $classes as $q => $label ) {
		$out .= '<li class="sa-lfs__' . esc_attr( $q ) . '"><span class="sa-lfs__swatch" aria-hidden="true"></span>' . esc_html( $label ) . '</li>';
	}
	$out .= '</ul>';
	$out .= '<p class="sa-lfs__attrib">مرزهای نقشه: © مشارکت‌کنندگان OpenStreetMap (پروانهٔ ODbL).</p>';
	$out .= '</section>';

	return $out;
}

/**
 * فهرست کامل ۳۱ استان: رتبه، نام، رقم و نوار مقایسه — بدون صفحه‌بندی.
 *
 * @param string $slug استانِ انتخاب‌شده (برای هایلایت ردیف).
 * @return string
 */
function sa_rankings_lfs_list_html( $slug ) {
	$key = sa_rankings_lfs_indicator_key();
	$full = sa_rankings_lfs_full();
	if ( '' === $key || ! $full ) {
		return '';
	}
	$meta   = sa_rankings_lfs_meta();
	$period = isset( $meta['lfs_period'] ) ? $meta['lfs_period'] : '';
	$max    = 0.0;
	foreach ( $full as $item ) {
		$max = max( $max, (float) $item['value'] );
	}

	$out  = '<section id="sa-lfs-list" class="sa-lfs__list" aria-labelledby="sa-lfs-list-title">';
	$out .= '<div class="sa-lfs__list-head">';
	$out .= '<h2 id="sa-lfs-list-title" class="sa-lfs__section-title">همهٔ ' . esc_html( sa_rankings_number( count( $full ) ) ) . ' استان — ' . esc_html( $period ) . '</h2>';
	$csv  = sa_rankings_lfs_csv_url();
	if ( $csv ) {
		$out .= '<a class="sa-lfs__csv" href="' . esc_url( $csv ) . '" download rel="nofollow">دانلود CSV</a>';
	}
	$out .= '</div>';
	$out .= '<div class="sa-lfs__table-wrap"><table class="sa-lfs__table">';
	$out .= '<thead><tr><th scope="col" class="sa-lfs__col-rank">رتبه</th><th scope="col">استان</th><th scope="col">نرخ بیکاری (٪)</th><th scope="col" class="sa-lfs__col-bar"><span class="screen-reader-text">نمودار</span></th></tr></thead><tbody>';
	foreach ( $full as $item ) {
		$row_slug = $item['slug'];
		$url      = sa_rankings_entity_url( $row_slug, 'province' );
		$name     = $url
			? '<a href="' . esc_url( $url ) . '">' . esc_html( $item['name'] ) . '</a>'
			: '<span>' . esc_html( $item['name'] ) . '</span>';
		$is_sel   = ( $row_slug === $slug ) ? ' is-selected' : '';
		$width    = ( $max > 0 ) ? number_format( max( 0.0, min( 100.0, (float) $item['value'] / $max * 100 ) ), 1, '.', '' ) : '0.0';
		$out     .= '<tr id="sa-lfs-row-' . esc_attr( $row_slug ) . '" class="sa-lfs__row' . $is_sel . '" data-province="' . esc_attr( $row_slug ) . '">';
		$out     .= '<td class="sa-lfs__col-rank">' . esc_html( sa_rankings_number( $item['rank'] ) ) . '</td>';
		$out     .= '<th scope="row">' . $name . '</th>';
		$out     .= '<td>' . esc_html( sa_rankings_value_label( $key, $item['value'] ) ) . '</td>';
		$out     .= '<td class="sa-lfs__col-bar" aria-hidden="true"><span class="sa-rank__bar"><i style="width:' . esc_attr( $width ) . '%"></i></span></td>';
		$out     .= '</tr>';
	}
	$out .= '</tbody></table></div>';
	if ( function_exists( 'sa_rankings_export_footer_html' ) ) {
		$out .= sa_rankings_export_footer_html( 'province', $key, '', 'asc', sa_rankings_page_url(), '', $csv );
	}
	$out .= sa_rankings_source_html( $key );
	$out .= '</section>';

	return $out;
}

/**
 * بازخورد ناشناس: بله/خیر + دکمهٔ گزارش خطا (بدون هیچ اطلاعات هویتی).
 *
 * @return string
 */
function sa_rankings_lfs_feedback_html() {
	$key = sa_rankings_lfs_indicator_key();
	if ( '' === $key ) {
		return '';
	}
	$nonce = function_exists( 'wp_create_nonce' ) ? wp_create_nonce( 'sa_lfs_feedback' ) : '';

	$out  = '<section class="sa-lfs__feedback" aria-labelledby="sa-lfs-feedback-title" data-sa-lfs-feedback>';
	$out .= '<div class="sa-lfs__feedback-main">';
	$out .= '<h2 id="sa-lfs-feedback-title" class="sa-lfs__feedback-title">این صفحه به درد شما خورد؟</h2>';
	$out .= '<div class="sa-lfs__feedback-buttons">';
	$out .= '<button type="button" class="sa-lfs__vote" data-sa-lfs-vote="yes">بله</button>';
	$out .= '<button type="button" class="sa-lfs__vote" data-sa-lfs-vote="no">خیر</button>';
	$out .= '<button type="button" class="sa-lfs__report-open" data-sa-lfs-report-open>گزارش خطا</button>';
	$out .= '</div>';
	$out .= '<p class="sa-lfs__feedback-status" role="status" aria-live="polite" hidden data-sa-lfs-status></p>';
	$out .= '</div>';
	$out .= '<form class="sa-lfs__report" hidden data-sa-lfs-report-form>';
	$out .= '<label for="sa-lfs-report-text">چه چیزی اشتباه است؟ (اختیاری، حداکثر ۵۰۰ نویسه)</label>';
	$out .= '<textarea id="sa-lfs-report-text" name="msg" rows="3" maxlength="500" data-sa-lfs-report-text></textarea>';
	$out .= '<div class="sa-lfs__report-actions">';
	$out .= '<button type="submit" class="sa-lfs__submit">ارسال گزارش</button>';
	$out .= '<button type="button" class="sa-lfs__vote" data-sa-lfs-report-cancel>انصراف</button>';
	$out .= '</div>';
	$out .= '</form>';
	$out .= '<script type="application/json" id="sa-lfs-nonce">' . wp_json_encode( array( 'nonce' => $nonce ) ) . '</script>';
	$out .= '</section>';

	return $out;
}

/**
 * جاسازی دادهٔ JSON برای جاوااسکریپت (یک بار، فقط وقتی بخش‌های LFS چاپ شده‌اند).
 *
 * @return string
 */
function sa_rankings_lfs_embed_html() {
	static $printed = false;
	if ( $printed || '' === sa_rankings_lfs_indicator_key() ) {
		return '';
	}
	$printed = true;
	$payload = sa_rankings_lfs_payload();
	if ( ! $payload ) {
		return '';
	}

	return '<script type="application/json" id="sa-lfs-data">' . wp_json_encode( $payload ) . '</script>';
}

/* -------------------------------------------------------------------------
 * CSV — همان تابع‌های رتبه‌بندی که صفحه با آن‌ها رندر می‌شود؛ پایتون/صفحه/CSV یکی‌اند.
 * ---------------------------------------------------------------------- */

/**
 * نشانی خروجی CSV برای شاخص نرخ بیکاری.
 *
 * @return string
 */
function sa_rankings_lfs_csv_url() {
	return sa_rankings_page_url( array( 'sa_lfs_csv' => 1 ) );
}

/**
 * سطرهای خروجی CSV — همان رتبه‌بندیِ صفحه، اعشار نقطه (ماشین‌خوان)، بدون BOM/هدر.
 * جدا از ارسال پاسخ تا تست‌ها بتوانند همان داده را با صفحه تطبیق دهند.
 *
 * @return array[]
 */
function sa_rankings_lfs_csv_rows() {
	$key  = sa_rankings_lfs_indicator_key();
	$full = sa_rankings_lfs_full();
	if ( '' === $key || ! $full ) {
		return array();
	}
	$meta   = sa_rankings_lfs_meta();
	$period = isset( $meta['lfs_period'] ) ? $meta['lfs_period'] : '';
	$org    = isset( $meta['lfs_source_org'] ) ? $meta['lfs_source_org'] : '';

	$rows = array();
	foreach ( $full as $item ) {
		$rows[] = array(
			(int) $item['rank'],
			$item['slug'],
			$item['name'],
			number_format( (float) $item['value'], 1, '.', '' ),
			'نرخ بیکاری استان‌ها',
			$period,
			$org,
		);
	}

	return $rows;
}

/**
 * پاسخ CSV (UTF-8 با BOM، اعشار نقطه، ردیف‌ها در ترتیب رتبه) و پایان درخواست.
 *
 * @return void
 */
function sa_rankings_lfs_maybe_csv() {
	$get = ( isset( $_GET ) && is_array( $_GET ) ) ? $_GET : array(); // phpcs:ignore WordPress.Security.NonceVerification.Recommended
	if ( ! isset( $get['sa_lfs_csv'] ) || '1' !== (string) $get['sa_lfs_csv'] ) {
		return;
	}
	$rows = sa_rankings_lfs_csv_rows();
	if ( ! $rows ) {
		return;
	}

	if ( ! defined( 'DONOTCACHEPAGE' ) ) {
		define( 'DONOTCACHEPAGE', true ); // phpcs:ignore WordPress.NamingConventions.PrefixAllGlobals.NonPrefixedConstantFound
	}
	if ( function_exists( 'do_action' ) ) {
		do_action( 'litespeed_control_set_nocache', 'sa_lfs_csv' );
	}

	if ( ! headers_sent() ) {
		header( 'Content-Type: text/csv; charset=utf-8' );
		header( 'Content-Disposition: attachment; filename="iran-province-unemployment.csv"' );
		header( 'Cache-Control: no-store, no-cache, must-revalidate' );
		header( 'X-Robots-Tag: noindex, nofollow', true );
	}

	$out = fopen( 'php://output', 'w' );
	if ( false === $out ) {
		return;
	}
	// BOM — تا اکسل فارسی را درست بخواند.
	fwrite( $out, "\xEF\xBB\xBF" );
	// v2.50.5: explicit $escape parameter prevents PHP 8.4 deprecation notices inside the CSV.
	fputcsv( $out, array( 'رتبه', 'نامک', 'استان', 'نرخ بیکاری (٪)', 'شاخص', 'دوره', 'منبع' ), ',', '"', '' );
	foreach ( $rows as $row ) {
		fputcsv( $out, $row, ',', '"', '' );
	}
	fclose( $out );
	exit;
}
add_action( 'template_redirect', 'sa_rankings_lfs_maybe_csv', 1 );

/* -------------------------------------------------------------------------
 * بازخورد (admin-ajax، ناشناس، بدون هویت).
 * ---------------------------------------------------------------------- */

/**
 * رأی بله/خیر — فقط شمارنده در یک گزینه؛ بدون IP، بدون کوکی، بدون هویت.
 *
 * @return void
 */
function sa_rankings_lfs_ajax_vote() {
	if ( ! check_ajax_referer( 'sa_lfs_feedback', 'nonce', false ) ) {
		wp_send_json_error( array( 'message' => 'nonce' ), 403 );
	}
	$vote = isset( $_POST['vote'] ) ? sanitize_key( wp_unslash( $_POST['vote'] ) ) : '';
	if ( ! in_array( $vote, array( 'yes', 'no' ), true ) ) {
		wp_send_json_error( array( 'message' => 'vote' ), 400 );
	}
	$votes = get_option( 'sa_lfs_votes', array( 'yes' => 0, 'no' => 0 ) );
	$votes = is_array( $votes ) ? $votes : array( 'yes' => 0, 'no' => 0 );
	foreach ( array( 'yes', 'no' ) as $side ) {
		if ( ! isset( $votes[ $side ] ) || ! is_numeric( $votes[ $side ] ) ) {
			$votes[ $side ] = 0;
		}
	}
	$votes[ $vote ] = (int) $votes[ $vote ] + 1;
	update_option( 'sa_lfs_votes', $votes, false );

	wp_send_json_success( array( 'ok' => true ) );
}
add_action( 'wp_ajax_sa_lfs_vote', 'sa_rankings_lfs_ajax_vote' );
add_action( 'wp_ajax_nopriv_sa_lfs_vote', 'sa_rankings_lfs_ajax_vote' );

/**
 * گزارش خطا — متن کوتاه، پاک‌شده، حداکثر ۱۰۰ مورد در گزینه؛ فرستنده ناشناس می‌ماند.
 *
 * @return void
 */
function sa_rankings_lfs_ajax_report() {
	if ( ! check_ajax_referer( 'sa_lfs_feedback', 'nonce', false ) ) {
		wp_send_json_error( array( 'message' => 'nonce' ), 403 );
	}
	$msg = isset( $_POST['msg'] ) ? sanitize_textarea_field( wp_unslash( $_POST['msg'] ) ) : '';
	$msg = mb_substr( (string) $msg, 0, 500 );
	if ( '' === $msg ) {
		wp_send_json_error( array( 'message' => 'empty' ), 400 );
	}
	$reports   = get_option( 'sa_lfs_reports', array() );
	$reports   = is_array( $reports ) ? $reports : array();
	$reports[] = array( 't' => time(), 'msg' => $msg );
	if ( count( $reports ) > 100 ) {
		$reports = array_slice( $reports, -100 );
	}
	update_option( 'sa_lfs_reports', $reports, false );

	wp_send_json_success( array( 'ok' => true ) );
}
add_action( 'wp_ajax_sa_lfs_report', 'sa_rankings_lfs_ajax_report' );
add_action( 'wp_ajax_nopriv_sa_lfs_report', 'sa_rankings_lfs_ajax_report' );

/* -------------------------------------------------------------------------
 * جمع‌بندی بخش‌ها برای قالب.
 * ---------------------------------------------------------------------- */

/**
 * کل بلوک v0.1 در یک رشته: کارت/پیام (+ در حالت کامل: نقشه + فهرست + بازخورد).
 *
 * v2.55.14: پارامتر `$compact = true` برای نمایش جست‌وجوی سبک روی /rankings/?lfs=…
 * تا با جست‌وجوی یک استان، کل نقشه و جدول ۳۱ استان و بقیه برگه روی صفحه نریزد.
 *
 * @param array $resolve خروجی sa_rankings_lfs_resolve.
 * @param bool  $compact فقط کادر جست‌وجو + کارت/پیام نتیجه بدون نقشه و فهرست سنگین.
 * @return string
 */
function sa_rankings_lfs_sections_html( array $resolve, $compact = false ) {
	$key = sa_rankings_lfs_indicator_key();
	if ( '' === $key ) {
		return '';
	}

	$slug    = isset( $resolve['slug'] ) ? (string) $resolve['slug'] : '';
	$out     = sa_rankings_lfs_hero_html( $resolve, $compact );
	$out    .= '' !== $slug ? sa_rankings_lfs_card_html( $slug ) : sa_rankings_lfs_message_html( $resolve );
	if ( ! $compact ) {
		$out .= sa_rankings_lfs_map_html( $slug );
		$out .= sa_rankings_lfs_list_html( $slug );
		$out .= sa_rankings_lfs_feedback_html();
		$out .= sa_rankings_lfs_embed_html();
	}

	return $out;
}

<?php
/**
 * Sports hub (v2.55.0): one dedicated child page per province.
 *
 * The sports catalog lives in `content-catalog/sports/provinces/*` (verified
 * rows only) and is rendered here from the generated `data/sports.php`.
 * Each province gets its own page, its own URL and internal links to every
 * other province — exactly like the rankings hub (v2.53.0).
 *
 * Each province is a child page of the sports page (`/sports/<slug>/`),
 * created as a draft by `sa_sports_repair()` and published by the wp-agent
 * job `20261223-02-sports-publish.json`; if the shortcode is ever removed,
 * the `the_content` filter below re-attaches the province block so an empty
 * child page never renders blank.
 *
 * Links never guess a 404: `sa_sports_province_url()` returns the published
 * child page when it exists and falls back to the in-page anchor on
 * `/sports/` otherwise.
 *
 * @package Sarzaminaryan_Child
 * @since   2.55.0
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Sports data (generated): province slug => name, clubs, born, athletes.
 *
 * @since 2.55.0
 * @return array<string,array<string,mixed>>
 */
function sa_sports_data() {
	static $data = null;
	if ( null === $data ) {
		$path = SA_CHILD_DIR . 'data/sports.php';
		$data = file_exists( $path ) ? (array) require $path : array();
	}
	return $data;
}

/**
 * Province registry, in data-file order.
 *
 * @since 2.55.0
 * @return array<int,array{slug:string,name:string,clubs:int,born:int,athletes:int}>
 */
function sa_sports_provinces() {
	$out = array();
	foreach ( sa_sports_data() as $slug => $province ) {
		$out[] = array(
			'slug'     => $slug,
			'name'     => isset( $province['name'] ) ? (string) $province['name'] : $slug,
			'clubs'    => isset( $province['clubs'] ) ? count( (array) $province['clubs'] ) : 0,
			'born'     => isset( $province['born'] ) ? count( (array) $province['born'] ) : 0,
			'athletes' => isset( $province['athletes'] ) ? count( (array) $province['athletes'] ) : 0,
		);
	}
	return $out;
}

/**
 * One province's data by slug.
 *
 * @since 2.55.0
 * @param string $slug Province slug.
 * @return array<string,mixed>|null
 */
function sa_sports_province( $slug ) {
	$data = sa_sports_data();
	return isset( $data[ $slug ] ) && is_array( $data[ $slug ] ) ? $data[ $slug ] : null;
}

/**
 * Is this a child page of the sports hub?
 *
 * @since 2.55.0
 * @param int $post_id Post ID.
 * @return bool
 */
function sa_sports_is_child_page( $post_id ) {
	$post = get_post( $post_id );
	if ( ! $post || 'page' !== $post->post_type || ! $post->post_parent ) {
		return false;
	}
	$parent = get_post( (int) $post->post_parent );
	return $parent && 'sports' === $parent->post_name;
}

/**
 * Published child page URL, falling back to the hub anchor.
 *
 * @since 2.55.0
 * @param string $slug Province slug.
 * @return string
 */
function sa_sports_province_url( $slug ) {
	$page = get_page_by_path( 'sports/' . $slug );
	if ( $page && 'publish' === $page->post_status ) {
		return (string) get_permalink( $page );
	}
	$hub = get_page_by_path( 'sports' );
	if ( $hub ) {
		return (string) get_permalink( $hub ) . '#sa-sports-' . $slug;
	}
	return home_url( '/sports/#sa-sports-' . $slug );
}

/**
 * Per-county sports honors data (verified rows only, grouped by county slug).
 *
 * @since 2.55.3
 * @return array<string,array<string,mixed>>
 */
function sa_sports_counties() {
	static $counties = null;
	if ( null === $counties ) {
		$file     = SA_CHILD_DIR . 'data/sports-counties.php';
		$counties = is_file( $file ) ? (array) require $file : array();
	}
	return $counties;
}

/**
 * Published county (city post) URL for a catalog county slug.
 *
 * Tries the raw slug plus the -city / -county variants and returns '' when no
 * published county page exists, so links never guess a 404.
 *
 * @since 2.55.3
 * @param string $county_slug Catalog county slug.
 * @return string
 */
function sa_sports_county_url( $county_slug ) {
	$slug = (string) $county_slug;
	if ( '' === $slug ) {
		return '';
	}
	$tries = array( $slug );
	$tries[] = ( '-city' === substr( $slug, -5 ) ) ? substr( $slug, 0, -5 ) : $slug . '-city';
	$tries[] = ( '-county' === substr( $slug, -7 ) ) ? substr( $slug, 0, -7 ) : $slug . '-county';
	foreach ( array_unique( $tries ) as $try ) {
		$post = get_page_by_path( $try, OBJECT, 'city' );
		if ( $post && isset( $post->post_status ) && 'publish' === $post->post_status ) {
			return (string) get_permalink( $post );
		}
	}
	return '';
}

/**
 County name rendered as a link when the county page is published, plain
 * text otherwise (never a guessed 404).
 *
 * @since 2.55.3
 * @param array<string,string> $item Entry carrying county / county_slug.
 * @return string
 */
function sa_sports_county_meta_html( $item ) {
	if ( empty( $item['county'] ) ) {
		return '';
	}
	$label = 'شهرستان ' . esc_html( $item['county'] );
	if ( ! empty( $item['county_slug'] ) ) {
		$url = sa_sports_county_url( $item['county_slug'] );
		if ( '' !== $url ) {
			return '<a class="sa-sports-county-link" href="' . esc_url( $url ) . '">' . $label . '</a>';
		}
	}
	return '<span>' . $label . '</span>';
}

/**
 * Render one club row.
 *
 * @since 2.55.0
 * @param array<string,string> $club Club entry.
 * @return string
 */
function sa_sports_club_html( $club ) {
	$html = '<article class="sa-sports-club">';
	$html .= '<h3 class="sa-sports-club__name">' . esc_html( $club['name'] ) . '</h3>';
	$html .= '<p class="sa-sports-club__meta"><span class="sa-sports-league">' . esc_html( $club['league'] ) . '</span>';
	$html .= sa_sports_county_meta_html( $club );
	if ( ! empty( $club['stadium'] ) ) {
		$html .= '<span>' . esc_html( $club['stadium'] ) . '</span>';
	}
	$html .= '</p>';
	if ( ! empty( $club['status'] ) ) {
		$html .= '<p class="sa-sports-club__status">' . esc_html( $club['status'] ) . '</p>';
	}
	if ( ! empty( $club['intro'] ) ) {
		$html .= '<p>' . esc_html( $club['intro'] ) . '</p>';
	}
	if ( ! empty( $club['players'] ) ) {
		$html .= '<p class="sa-sports-club__players"><strong>بازیکنان شاخص:</strong> ' . esc_html( $club['players'] ) . '</p>';
	}
	$html .= '</article>';
	return $html;
}

/**
 * Render one born-footballer card.
 *
 * @since 2.55.0
 * @param array<string,string> $person Person entry.
 * @return string
 */
function sa_sports_born_html( $person ) {
	$html = '<article class="sa-sports-person">';
	$html .= '<h3 class="sa-sports-person__name">' . esc_html( $person['name'] ) . '</h3>';
	$html .= '<p class="sa-sports-person__meta">';
	if ( ! empty( $person['born'] ) ) {
		$html .= '<span>متولد ' . esc_html( $person['born'] ) . '</span>';
	}
	$html .= sa_sports_county_meta_html( $person );
	$html .= '</p>';
	if ( ! empty( $person['clubs'] ) ) {
		$html .= '<p><strong>باشگاه‌ها:</strong> ' . esc_html( $person['clubs'] ) . '</p>';
	}
	if ( ! empty( $person['honours'] ) ) {
		$html .= '<p><strong>افتخارات:</strong> ' . esc_html( $person['honours'] ) . '</p>';
	}
	$html .= '</article>';
	return $html;
}

/**
 * Render one world-level athlete card.
 *
 * @since 2.55.0
 * @param array<string,string> $athlete Athlete entry.
 * @return string
 */
function sa_sports_athlete_html( $athlete ) {
	$html = '<article class="sa-sports-person">';
	$html .= '<h3 class="sa-sports-person__name">' . esc_html( $athlete['name'] ) . '</h3>';
	$html .= '<p class="sa-sports-person__meta">';
	if ( ! empty( $athlete['sport'] ) ) {
		$html .= '<span>' . esc_html( $athlete['sport'] ) . '</span>';
	}
	$html .= sa_sports_county_meta_html( $athlete );
	$html .= '</p>';
	if ( ! empty( $athlete['achievement'] ) ) {
		$html .= '<p><strong>افتخار جهانی:</strong> ' . esc_html( $athlete['achievement'] ) . '</p>';
	}
	if ( ! empty( $athlete['intro'] ) ) {
		$html .= '<p>' . esc_html( $athlete['intro'] ) . '</p>';
	}
	$html .= '</article>';
	return $html;
}

/**
 * Render one province's sports block.
 *
 * @since 2.55.0
 * @param string $slug Province slug.
 * @return string
 */
function sa_sports_province_html( $slug ) {
	$province = sa_sports_province( $slug );
	if ( ! $province ) {
		return '';
	}
	$html = '<section class="sa-sports-province" id="sa-sports-' . esc_attr( $slug ) . '">';
	$html .= '<h2 class="sa-sports-province__title">ورزش ' . esc_html( $province['name'] ) . ' (فصل ۱۴۰۵–۱۴۰۶)</h2>';
	if ( ! empty( $province['clubs'] ) ) {
		$html .= '<h3>باشگاه‌های فوتبال</h3><div class="sa-sports-grid">';
		foreach ( $province['clubs'] as $club ) {
			$html .= sa_sports_club_html( $club );
		}
		$html .= '</div>';
	}
	if ( ! empty( $province['born'] ) ) {
		$html .= '<h3>فوتبالیست‌های متولد استان</h3><div class="sa-sports-grid">';
		foreach ( $province['born'] as $person ) {
			$html .= sa_sports_born_html( $person );
		}
		$html .= '</div>';
	}
	if ( ! empty( $province['athletes'] ) ) {
		$html .= '<h3>ورزشکاران جهانی و سطح استان</h3><div class="sa-sports-grid">';
		foreach ( $province['athletes'] as $athlete ) {
			$html .= sa_sports_athlete_html( $athlete );
		}
		$html .= '</div>';
	}
	$html .= '</section>';
	return $html;
}

/**
 * Render the hub index: every province with live counts.
 *
 * @since 2.55.0
 * @return string
 */
function sa_sports_hub_html() {
	$html = '<section class="sa-sports-hub">';
	$html .= '<h2 class="sa-sports-hub__title">ورزش ایران — ۳۱ استان (فصل ۱۴۰۵–۱۴۰۶)</h2>';
	$html .= '<p>باشگاه‌های فوتبال، فوتبالیست‌های متولد هر استان و ورزشکاران جهانیِ زادهٔ شهرستان‌ها؛ فقط ردیف‌های راستی‌آزمایی‌شده.</p>';
	$html .= '<div class="sa-sports-hub__grid">';
	foreach ( sa_sports_provinces() as $province ) {
		$html .= '<article class="sa-sports-hub__card">';
		$html .= '<h3><a href="' . esc_url( sa_sports_province_url( $province['slug'] ) ) . '">' . esc_html( $province['name'] ) . '</a></h3>';
		$html .= '<p>' . $province['clubs'] . ' باشگاه · ' . $province['born'] . ' فوتبالیست متولد استان · ' . $province['athletes'] . ' ورزشکار جهانی</p>';
		$html .= '</article>';
	}
	$html .= '</div></section>';
	return $html;
}

/**
 * `[sa_sports]` shortcode.
 *
 * `[sa_sports]` renders the hub index; `[sa_sports province="tehran"]`
 * renders one province's block.
 *
 * @since 2.55.0
 * @param array<string,mixed> $atts Shortcode attributes.
 * @return string
 */
function sa_sports_shortcode( $atts ) {
	$atts = shortcode_atts( array( 'province' => '' ), $atts, 'sa_sports' );
	if ( '' !== $atts['province'] && sa_sports_province( $atts['province'] ) ) {
		return sa_sports_province_html( $atts['province'] );
	}
	return sa_sports_hub_html();
}
add_shortcode( 'sa_sports', 'sa_sports_shortcode' );

/**
 * Safety net: a sports child page that lost its shortcode gets its province
 * block re-attached, so it never renders blank.
 *
 * @since 2.55.0
 * @param string $content Post content.
 * @return string
 */
function sa_sports_page_content( $content ) {
	if ( ! in_the_loop() || ! is_singular( 'page' ) ) {
		return $content;
	}
	$post_id = get_the_ID();
	if ( ! sa_sports_is_child_page( $post_id ) ) {
		return $content;
	}
	$post = get_post( $post_id );
	if ( $post && false !== strpos( $post->post_content, '[sa_sports' ) ) {
		return $content;
	}
	return $content . sa_sports_province_html( $post ? $post->post_name : '' );
}
add_filter( 'the_content', 'sa_sports_page_content', 9 );


/**
 * «افتخارات ورزشی» box for one county page (v2.55.3 — owner request,
 * ۲۵ دی ۱۴۰۵). Verified rows only; the sports-section link is printed only
 * when the province child page is really published, so nothing 404s while
 * the sports hub is still a draft.
 *
 * @since 2.55.3
 * @param string[] $county_slugs Candidate county slugs for the current post.
 * @return string
 */
function sa_sports_county_honors_html( $county_slugs ) {
	$counties = sa_sports_counties();
	$entry    = null;
	foreach ( (array) $county_slugs as $slug ) {
		$slug = (string) $slug;
		if ( isset( $counties[ $slug ] ) && is_array( $counties[ $slug ] ) ) {
			$entry = $counties[ $slug ];
			break;
		}
	}
	if ( ! $entry ) {
		return '';
	}
	$html = '<section class="sa-sports-honors" id="sa-sports-honors">';
	$html .= '<h2 class="sa-sports-honors__title">افتخارات ورزشی ' . esc_html( (string) $entry['name'] ) . '</h2>';
	if ( ! empty( $entry['athletes'] ) ) {
		$html .= '<h3>تیم‌ها و ورزشکاران سرشناس</h3><div class="sa-sports-grid">';
		foreach ( (array) $entry['athletes'] as $athlete ) {
			$html .= sa_sports_athlete_html( $athlete );
		}
		$html .= '</div>';
	}
	if ( ! empty( $entry['born'] ) ) {
		$html .= '<h3>فوتبالیست‌های متولد این شهرستان</h3><div class="sa-sports-grid">';
		foreach ( (array) $entry['born'] as $person ) {
			$html .= sa_sports_born_html( $person );
		}
		$html .= '</div>';
	}
	if ( ! empty( $entry['clubs'] ) ) {
		$html .= '<h3>باشگاه‌های فوتبال شهرستان</h3><div class="sa-sports-grid">';
		foreach ( (array) $entry['clubs'] as $club ) {
			$html .= sa_sports_club_html( $club );
		}
		$html .= '</div>';
	}
	if ( ! empty( $entry['province'] ) ) {
		$page = get_page_by_path( 'sports/' . (string) $entry['province'] );
		if ( $page && isset( $page->post_status ) && 'publish' === $page->post_status ) {
			$html .= '<p class="sa-sports-honors__more"><a href="' . esc_url( (string) get_permalink( $page ) ) . '">بخش کامل ورزش ' . esc_html( (string) $entry['province_name'] ) . '</a></p>';
		}
	}
	$html .= '</section>';
	return $html;
}

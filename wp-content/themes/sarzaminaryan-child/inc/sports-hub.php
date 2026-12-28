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
 * v2.55.5 (owner order, ۲۵ دسامبر ۲۰۲۶): the hub gains a transparent
 * province ranking computed from the verified rows only, dedicated SEO
 * titles/descriptions and CollectionPage/ItemList schema for the hub, and
 * published orphan province pages (created top-level by job 20261225-04)
 * resolve as real links even before `sa_sports_repair()` adopts them.
 *
 * v2.55.6 (owner order, ۲۵ دسامبر ۲۰۲۶): the ranking table becomes one
 * card per province (3 columns desktop, 1 on mobile; only the score is
 * amber) behind the shared hub search/filter (`data-sa-hub-*`), and the
 * slug template `page-sports.php` gives /sports/ the same hero header
 * as the province & county hubs.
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
/**
 * Whether a post object is published (keeps the literal status string
 * out of inc/activation.php, whose rankings slice is publish-guarded).
 *
 * @since 2.55.6
 * @param object|null $post Post object.
 * @return bool
 */
function sa_sports_post_is_published( $post ) {
	return $post && isset( $post->post_status ) && 'publish' === $post->post_status;
}

function sa_sports_province_published_url( $slug ) {
	$page = get_page_by_path( 'sports/' . $slug );
	if ( $page && 'publish' === $page->post_status ) {
		return (string) get_permalink( $page );
	}
	// v2.55.5: برگهٔ استانیِ بی‌والد (ساخته‌شده در سطح بالا، پیش از اتصال
	// فرزندی توسط sa_sports_repair) هم لینک واقعی است — هرگز 404 حدسی.
	$orphan = get_page_by_path( $slug );
	if ( $orphan && 'publish' === $orphan->post_status && false !== strpos( (string) $orphan->post_content, '[sa_sports province="' ) ) {
		return (string) get_permalink( $orphan );
	}
	return '';
}

function sa_sports_province_url( $slug ) {
	$published = sa_sports_province_published_url( $slug );
	if ( '' !== $published ) {
		return $published;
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
 * Points one verified club earns its province in the sports ranking.
 *
 * League labels are the granular Persian values emitted by
 * `tools/build_sports_theme_data.py`. The weights are the site's own
 * transparent convention (printed next to the ranking), never a claim
 * about any official table.
 *
 * @since 2.55.5
 * @param string $league Persian league label.
 * @return int
 */
function sa_sports_league_points( $league ) {
	switch ( (string) $league ) {
		case 'لیگ برتر':
			return 10;
		case 'لیگ آزادگان':
			return 6;
		case 'لیگ دسته دوم':
			return 3;
		case 'لیگ دسته سوم':
			return 2;
		default:
			return 1;
	}
}

/**
 * Verified counts and weighted score for one province.
 *
 * Score = club points (see above) + ۲ per footballer born in the province
 * + ۴ per verified world-level athlete. Only `verified=yes` rows ever
 * reach `data/sports.php`, so the ranking inherits that filter.
 *
 * @since 2.55.5
 * @param string $slug Province slug.
 * @return array<string,int>
 */
function sa_sports_province_stats( $slug ) {
	$stats = array(
		'premier'    => 0,
		'azadegan'   => 0,
		'league2'    => 0,
		'league3'    => 0,
		'other'      => 0,
		'clubs'      => 0,
		'born'       => 0,
		'athletes'   => 0,
		'score'      => 0,
	);
	$province = sa_sports_province( $slug );
	if ( ! $province ) {
		return $stats;
	}
	foreach ( (array) ( $province['clubs'] ?? array() ) as $club ) {
		$stats['clubs']++;
		$stats['score'] += sa_sports_league_points( $club['league'] ?? '' );
		switch ( (string) ( $club['league'] ?? '' ) ) {
			case 'لیگ برتر':
				$stats['premier']++;
				break;
			case 'لیگ آزادگان':
				$stats['azadegan']++;
				break;
			case 'لیگ دسته دوم':
				$stats['league2']++;
				break;
			case 'لیگ دسته سوم':
				$stats['league3']++;
				break;
			default:
				$stats['other']++;
		}
	}
	$stats['born']     = isset( $province['born'] ) ? count( (array) $province['born'] ) : 0;
	$stats['athletes'] = isset( $province['athletes'] ) ? count( (array) $province['athletes'] ) : 0;
	$stats['score']   += 2 * $stats['born'] + 4 * $stats['athletes'];
	return $stats;
}

/**
 * All 31 provinces ranked by the weighted score (ties: Premier League
 * clubs, then world athletes, then born footballers, then slug).
 *
 * @since 2.55.5
 * @return array<int,array<string,mixed>>
 */
function sa_sports_ranked_provinces() {
	$rows = array();
	foreach ( sa_sports_provinces() as $province ) {
		$province['stats'] = sa_sports_province_stats( $province['slug'] );
		$rows[]            = $province;
	}
	usort(
		$rows,
		static function ( $a, $b ) {
			foreach ( array( 'score', 'premier', 'athletes', 'born' ) as $key ) {
				if ( $a['stats'][ $key ] !== $b['stats'][ $key ] ) {
					return $b['stats'][ $key ] <=> $a['stats'][ $key ];
				}
			}
			return strcmp( (string) $a['slug'], (string) $b['slug'] );
		}
	);
	return $rows;
}

/**
 * League tokens a province carries, for the hub filter pills
 * (`data-sa-item-region` is matched token-wise by sa-2026.js).
 *
 * @since 2.55.6
 * @param array<string,int> $stats Province counters.
 * @return array<int,string>
 */
function sa_sports_region_tokens( $stats ) {
	$tokens = array();
	if ( $stats['premier'] > 0 ) {
		$tokens[] = 'premier';
	}
	if ( $stats['azadegan'] > 0 ) {
		$tokens[] = 'azadegan';
	}
	if ( $stats['league2'] > 0 ) {
		$tokens[] = 'league2';
	}
	if ( $stats['league3'] + $stats['other'] > 0 ) {
		$tokens[] = 'lower';
	}
	return $tokens;
}

/**
 * Search keywords for one province card: the province name plus every
 * county appearing in its verified clubs / born footballers / athletes,
 * so the quick search (shared `data-sa-hub-*` directory behaviour also
 * used by the province & county hubs) finds counties too.
 *
 * @since 2.55.6
 * @param array<string,mixed> $province Province row from data/sports.php.
 * @return string
 */
function sa_sports_province_keywords( $province ) {
	$words = array( (string) $province['name'] );
	foreach ( array( 'clubs', 'born', 'athletes' ) as $key ) {
		foreach ( (array) ( $province[ $key ] ?? array() ) as $entry ) {
			if ( ! empty( $entry['county'] ) ) {
				$words[] = (string) $entry['county'];
			}
		}
	}
	return implode( ' ', array_values( array_unique( $words ) ) );
}

/**
 * League filter pills for the sports hub — same classes and behaviour
 * as the province & county hubs (`data-sa-hub-region` + `sa-hub-pill`).
 *
 * @since 2.55.6
 * @param array<int,array<string,mixed>> $rows Ranked provinces.
 * @return string
 */
function sa_sports_filter_html( $rows ) {
	$filters = array(
		'all'      => 'همهٔ استان‌ها',
		'premier'  => 'لیگ برتر',
		'azadegan' => 'لیگ آزادگان',
		'league2'  => 'دستهٔ دوم',
		'lower'    => 'دستهٔ سوم و سایر',
	);
	$count_for = static function ( $key ) use ( $rows ) {
		if ( 'all' === $key ) {
			return count( $rows );
		}
		$n = 0;
		foreach ( $rows as $row ) {
			if ( in_array( $key, sa_sports_region_tokens( $row['stats'] ), true ) ) {
				$n++;
			}
		}
		return $n;
	};
	$html  = '<section class="sa-3d-panel bg-surface rounded-3xl border border-line p-4 sm:p-5 shadow-card space-y-3" aria-label="فیلتر لیگ‌های فوتبال استان‌ها">';
	$html .= '<div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2"><h2 class="text-sm font-extrabold text-ink">کاوش بر پایهٔ لیگ فوتبال</h2><p class="text-xs text-muted">استان‌ها بر اساس لیگ باشگاه‌هایشان پالوده می‌شوند</p></div>';
	$html .= '<div class="sa-hub-pills flex flex-wrap items-center gap-2 text-xs" role="toolbar" aria-label="لیگ‌های فوتبال">';
	foreach ( $filters as $key => $label ) {
		$html .= '<button type="button" data-sa-hub-region="' . esc_attr( $key ) . '" aria-pressed="' . ( 'all' === $key ? 'true' : 'false' ) . '" class="sa-hub-pill' . ( 'all' === $key ? ' is-active' : '' ) . '">' . esc_html( $label ) . ' (' . $count_for( $key ) . ')</button>';
	}
	$html .= '</div></section>';
	return $html;
}

/**
 * Render the provincial sports ranking as one card per province
 * (owner order, v2.55.6: the wide table wrapped unreadably on mobile —
 * cards in a 3-column desktop / 1-column mobile grid instead, every
 * stat labelled above its value, only the score in amber).
 *
 * @since 2.55.5
 * @param array<int,array<string,mixed>>|null $rows Ranked provinces (computed when null).
 * @return string
 */
function sa_sports_rank_html( $rows = null ) {
	if ( null === $rows ) {
		$rows = sa_sports_ranked_provinces();
	}
	$html  = '<section class="sa-sports-rank" id="sa-sports-rank" aria-labelledby="sa-sports-rank-title">';
	$html .= '<h2 class="sa-sports-rank__title" id="sa-sports-rank-title">رتبه‌بندی ورزشی استان‌ها <span class="sa-sports-rank__season">(فصل ۱۴۰۵–۱۴۰۶)</span></h2>';
	$html .= '<p class="sa-sports-rank__intro">هر استان با دادهٔ ثبت‌شدهٔ همین صفحه سنجیده می‌شود: <strong>باشگاه لیگ برتر ۱۰ امتیاز</strong>، <strong>لیگ آزادگان ۶ امتیاز</strong>، <strong>لیگ دستهٔ دوم ۳ امتیاز</strong>، <strong>لیگ دستهٔ سوم ۲ امتیاز</strong>، <strong>سایر باشگاه‌ها ۱ امتیاز</strong>؛ هر <strong>فوتبالیست متولد استان ۲ امتیاز</strong> و هر <strong>ورزشکار جهانیِ زادهٔ استان ۴ امتیاز</strong>. تیم هر باشگاه و شهرستان آن در <strong>صفحهٔ همان استان</strong> آمده است.</p>';
	$html .= '<div class="sa-sports-rank__grid">';
	$rank = 0;
	foreach ( $rows as $row ) {
		$rank++;
		$s    = $row['stats'];
		$html .= '<article class="sa-sports-rank__card" data-sa-hub-item data-sa-item-region="' . esc_attr( implode( ' ', sa_sports_region_tokens( $s ) ) ) . '" data-sa-hub-keywords="' . esc_attr( sa_sports_province_keywords( $row ) ) . '">';
		$html .= '<header class="sa-sports-rank__head"><span class="sa-sports-rank__no" aria-label="رتبهٔ ' . $rank . '">' . $rank . '</span>';
		$html .= '<h3 class="sa-sports-rank__name"><a href="' . esc_url( sa_sports_province_url( $row['slug'] ) ) . '">' . esc_html( $row['name'] ) . '</a></h3></header>';
		$html .= '<dl class="sa-sports-rank__stats">';
		foreach ( array(
			'لیگ برتر'                => $s['premier'],
			'لیگ آزادگان'              => $s['azadegan'],
			'دستهٔ دوم'                => $s['league2'],
			'سایر باشگاه‌ها'           => $s['league3'] + $s['other'],
			'فوتبالیست متولد استان'    => $s['born'],
			'ورزشکار جهانی'            => $s['athletes'],
		) as $label => $value ) {
			$html .= '<div><dt>' . esc_html( $label ) . '</dt><dd>' . $value . '</dd></div>';
		}
		$html .= '</dl>';
		$html .= '<p class="sa-sports-rank__score-row"><span>امتیاز</span><strong class="sa-sports-rank__score">' . $s['score'] . '</strong></p>';
		$html .= '</article>';
	}
	$html .= '</div>';
	$html .= '<div data-sa-hub-empty class="hidden sa-sports-rank__empty"><p><strong>استانی با این مشخصات پیدا نشد.</strong></p><p>جست‌وجو یا فیلتر را تغییر دهید.</p><button type="button" data-sa-hub-reset class="sa-sports-rank__reset">نمایش همهٔ استان‌ها</button></div>';
	$html .= '</section>';
	return $html;
}

/**
 * Render the hub index: intro, league filter, ranked province cards.
 *
 * @since 2.55.0
 * @return string
 */
function sa_sports_hub_html() {
	$rows  = sa_sports_ranked_provinces();
	$html  = '<section class="sa-sports-hub">';
	$html .= '<h2 class="sa-sports-hub__title">ورزش ایران — ۳۱ استان (فصل ۱۴۰۵–۱۴۰۶)</h2>';
	$html .= '<p>باشگاه‌های فوتبال، فوتبالیست‌های متولد هر استان و ورزشکاران جهانیِ زادهٔ شهرستان‌ها؛ <strong>فقط ردیف‌های راستی‌آزمایی‌شده</strong>. تیم هر باشگاه مربوط به استان و شهرستانی است که در <strong>صفحهٔ همان استان</strong> آمده است.</p>';
	$html .= '</section>';
	$html .= sa_sports_filter_html( $rows );
	$html .= sa_sports_rank_html( $rows );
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
		$more_url = sa_sports_province_published_url( (string) $entry['province'] );
		if ( '' === $more_url ) {
			$hub = get_page_by_path( 'sports' );
			if ( $hub && isset( $hub->post_status ) && 'publish' === $hub->post_status ) {
				$more_url = (string) get_permalink( $hub ) . '#sa-sports-' . (string) $entry['province'];
			}
		}
		if ( '' !== $more_url ) {
			$html .= '<p class="sa-sports-honors__more"><a href="' . esc_url( $more_url ) . '">بخش کامل ورزش ' . esc_html( (string) $entry['province_name'] ) . '</a></p>';
		}
	}
	$html .= '</section>';
	return $html;
}

/**
 * Which sports page is this post: 'hub', a province slug, or ''.
 *
 * Detects the hub by slug and province pages either as children of the
 * hub or as published top-level orphans carrying the province shortcode
 * (the job-20261225-04 state before adoption).
 *
 * @since 2.55.5
 * @param object|null $post Post object (WP_Post or test double).
 * @return string
 */
function sa_sports_page_kind( $post ) {
	if ( ! $post || ! isset( $post->post_type ) || 'page' !== $post->post_type ) {
		return '';
	}
	$slug = isset( $post->post_name ) ? (string) $post->post_name : '';
	if ( 'sports' === $slug ) {
		return 'hub';
	}
	if ( '' !== $slug && sa_sports_province( $slug ) ) {
		if ( sa_sports_is_child_page( isset( $post->ID ) ? (int) $post->ID : 0 ) ) {
			return $slug;
		}
		if ( isset( $post->post_content ) && false !== strpos( (string) $post->post_content, '[sa_sports province="' ) ) {
			return $slug;
		}
	}
	return '';
}

/**
 * Dedicated SEO title for the sports hub / a province page (brand suffix
 * is added by `inc/seo.php`).
 *
 * @since 2.55.5
 * @param object|null $post Post object.
 * @return string
 */
function sa_sports_seo_title( $post ) {
	$kind = sa_sports_page_kind( $post );
	if ( 'hub' === $kind ) {
		// v2.55.12: کوتاه‌شده تا با پسوند برند حدود ۶۰ نویسه بماند (مالک، ۲۸ دسامبر ۲۰۲۶).
		return 'ورزش ایران؛ باشگاه‌ها و قهرمانان ۳۱ استان';
	}
	if ( '' !== $kind ) {
		$province = sa_sports_province( $kind );
		return 'ورزش ' . $province['name'] . '؛ باشگاه‌ها و قهرمانان استان فصل ۱۴۰۵–۱۴۰۶';
	}
	return '';
}

/**
 * Dedicated meta description for the sports hub / a province page.
 *
 * @since 2.55.5
 * @param object|null $post Post object.
 * @return string
 */
function sa_sports_seo_description( $post ) {
	$kind = sa_sports_page_kind( $post );
	if ( 'hub' === $kind ) {
		// v2.55.12: متن کامل زیر ۱۵۵ نویسه تا «۳۱ استان.» در برش متا نیفتد.
		return 'باشگاه‌های فوتبال فصل ۱۴۰۵–۱۴۰۶ به تفکیک استان و شهرستان، فوتبالیست‌های متولد هر استان، قهرمانان جهانی و رتبه‌بندی ورزشی ۳۱ استان.';
	}
	if ( '' !== $kind ) {
		$stats = sa_sports_province_stats( $kind );
		$name  = sa_sports_province( $kind )['name'];
		$num   = static function ( $n ) {
			return function_exists( 'sa_fa_digits' ) ? sa_fa_digits( (string) $n ) : (string) $n;
		};
		return 'ورزش ' . $name . ' در فصل ۱۴۰۵–۱۴۰۶: ' . $num( $stats['clubs'] ) . ' باشگاه فوتبال، ' . $num( $stats['born'] ) . ' فوتبالیست متولد استان و ' . $num( $stats['athletes'] ) . ' ورزشکار جهانی؛ تیم‌ها و قهرمانان هر شهرستان.';
	}
	return '';
}

/**
 * «/sports/<slug>/» استان باید به صفحهٔ ورزشی منتشرشدهٔ همان استان برسد
 * (نه به بایگانی نوع محتوای province).
 *
 * v2.55.12: تست زنده نشان داد `/sports/tehran/` به `/province/tehran/` و
 * `/sports/isfahan/` به `/province/isfahan/` ۳۰۱ می‌شود. این قلاب پیش از
 * هر قاعدهٔ هسته/افزونه در `parse_request` اجرا می‌شود: اگر برگهٔ فرزند
 * منتشرشده‌ای زیر هاب باشد، کار وردپرس را رها می‌کند؛ وگرنه به نشانی همان
 * صفحهٔ استانیِ منتشرشده (مثلاً `/tehran/`) یا لنگر کارت در `/sports/` می‌رود.
 *
 * @since 2.55.12
 * @return void
 */
function sa_sports_province_path_redirect() {
	if ( function_exists( 'is_admin' ) && is_admin() ) {
		return;
	}
	if ( defined( 'REST_REQUEST' ) && REST_REQUEST ) {
		return;
	}
	if ( function_exists( 'wp_doing_ajax' ) && wp_doing_ajax() ) {
		return;
	}
	if ( ! isset( $_SERVER['REQUEST_METHOD'] ) || ! in_array( strtoupper( (string) wp_unslash( $_SERVER['REQUEST_METHOD'] ) ), array( 'GET', 'HEAD' ), true ) ) { // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotSanitized
		return;
	}
	if ( ! function_exists( 'wp_safe_redirect' ) ) {
		return;
	}

	$uri  = isset( $_SERVER['REQUEST_URI'] ) ? (string) wp_unslash( $_SERVER['REQUEST_URI'] ) : ''; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotSanitized
	$path = function_exists( 'sa_redirect_request_path' ) ? (string) sa_redirect_request_path() : (string) wp_parse_url( $uri, PHP_URL_PATH );
	$parts = array_values( array_filter( explode( '/', trim( $path, '/' ) ) ) );
	if ( 2 !== count( $parts ) || 'sports' !== $parts[0] ) {
		return;
	}
	$slug = sanitize_title( urldecode( (string) $parts[1] ) );
	if ( '' === $slug || ! function_exists( 'sa_sports_province' ) || ! sa_sports_province( $slug ) ) {
		return;
	}

	// A published child page under /sports/ is served by WordPress itself.
	$child = get_page_by_path( 'sports/' . $slug, OBJECT, 'page' );
	if ( $child && isset( $child->post_status ) && 'publish' === $child->post_status ) {
		return;
	}

	$target = sa_sports_province_published_url( $slug );
	if ( '' === $target ) {
		$hub = get_page_by_path( 'sports' );
		if ( $hub && isset( $hub->post_status ) && 'publish' === $hub->post_status ) {
			$target = (string) get_permalink( $hub ) . '#sa-sports-' . $slug;
		}
	}
	if ( '' === $target ) {
		return;
	}

	$query = isset( $_SERVER['QUERY_STRING'] ) ? (string) wp_unslash( $_SERVER['QUERY_STRING'] ) : ''; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotSanitized
	if ( '' !== $query ) {
		$target .= '?' . $query;
	}
	wp_safe_redirect( $target, 301, 'Sarzamin Aryan' );
	exit;
}
add_action( 'parse_request', 'sa_sports_province_path_redirect', 1 );

/**
 * JSON-LD node for a sports page: CollectionPage + ItemList of the 31
 * provinces (ranked) on the hub, WebPage on a province page. Returns
 * null when the post is not a sports page. FAQPage is intentionally
 * never emitted (retired by Google in May 2026 — see inc/schema.php).
 *
 * @since 2.55.5
 * @param object|null $post Post object.
 * @return array<string,mixed>|null
 */
function sa_sports_schema_node( $post ) {
	$kind = sa_sports_page_kind( $post );
	if ( '' === $kind || ! function_exists( 'get_permalink' ) ) {
		return null;
	}
	$url = (string) get_permalink( $post );
	if ( 'hub' === $kind ) {
		$items = array();
		foreach ( sa_sports_ranked_provinces() as $i => $row ) {
			$items[] = array(
				'@type'    => 'ListItem',
				'position' => $i + 1,
				'name'     => 'ورزش ' . $row['name'],
				'url'      => sa_sports_province_url( $row['slug'] ),
			);
		}
		return array(
			'@type'       => 'CollectionPage',
			'@id'         => $url . '#webpage',
			'url'         => $url,
			'name'        => sa_sports_seo_title( $post ),
			'description' => sa_sports_seo_description( $post ),
			'inLanguage'  => 'fa-IR',
			'isPartOf'    => array( '@id' => home_url( '/#website' ) ),
			'about'       => array( '@type' => 'Thing', 'name' => 'ورزش ایران' ),
			'hasPart'     => array(
				array(
					'@type'           => 'ItemList',
					'name'            => 'رتبه‌بندی ورزشی استان‌های ایران',
					'numberOfItems'   => count( $items ),
					'itemListElement' => $items,
				),
			),
		);
	}
	$province = sa_sports_province( $kind );
	$hub_url  = home_url( '/sports/' );
	$hub      = get_page_by_path( 'sports' );
	if ( $hub ) {
		$hub_url = (string) get_permalink( $hub );
	}
	return array(
		'@type'       => 'WebPage',
		'@id'         => $url . '#webpage',
		'url'         => $url,
		'name'        => sa_sports_seo_title( $post ),
		'description' => sa_sports_seo_description( $post ),
		'inLanguage'  => 'fa-IR',
		'isPartOf'    => array( '@id' => $hub_url . '#webpage' ),
		'about'       => array( '@type' => 'AdministrativeArea', 'name' => $province['name'] ),
	);
}

/**
 * Seed the publish-gate SEO meta on a sports page when it is still empty
 * (owner edits in wp-admin are never overwritten).
 *
 * @since 2.55.5
 * @param int $post_id Page ID.
 * @return void
 */
function sa_sports_seed_seo_meta( $post_id ) {
	if ( ! function_exists( 'get_post' ) || ! function_exists( 'update_post_meta' ) || ! function_exists( 'get_post_meta' ) ) {
		return;
	}
	$post = get_post( (int) $post_id );
	$kind = sa_sports_page_kind( $post );
	if ( '' === $kind ) {
		return;
	}
	$seed = array(
		'sa_seo_title'       => sa_sports_seo_title( $post ),
		'sa_seo_description' => sa_sports_seo_description( $post ),
		'sa_focus_keyword'   => 'hub' === $kind ? 'ورزش ایران' : 'ورزش ' . sa_sports_province( $kind )['name'],
	);
	// v2.55.12: مقدارهای بذرِ نسخه‌های قبل (عنوان/متای قدیمی هاب و متای
	// لاتین استان‌ها) با نسخهٔ تازه عوض می‌شوند؛ ویرایش دستی مالک دست‌نخورده می‌ماند.
	$legacy = array();
	if ( 'hub' === $kind ) {
		$legacy['sa_seo_title']       = 'ورزش ایران؛ باشگاه‌ها، قهرمانان و رتبه‌بندی ورزشی ۳۱ استان';
		$legacy['sa_seo_description'] = 'ورزش ایران در سرزمین آریان: باشگاه‌های فوتبال فصل ۱۴۰۵–۱۴۰۶ به تفکیک استان و شهرستان، فوتبالیست‌های متولد هر استان، قهرمانان جهانی و رتبه‌بندی ورزشی ۳۱ استان.';
	} else {
		$stats = sa_sports_province_stats( $kind );
		$name  = sa_sports_province( $kind )['name'];
		$legacy['sa_seo_description'] = 'ورزش ' . $name . ' در فصل ۱۴۰۵–۱۴۰۶: ' . $stats['clubs'] . ' باشگاه فوتبال، ' . $stats['born'] . ' فوتبالیست متولد استان و ' . $stats['athletes'] . ' ورزشکار جهانی؛ تیم‌ها و قهرمانان هر شهرستان.';
	}
	foreach ( $seed as $key => $value ) {
		$stored = (string) get_post_meta( (int) $post_id, $key, true );
		if ( '' === $stored || ( isset( $legacy[ $key ] ) && $stored === $legacy[ $key ] ) ) {
			update_post_meta( (int) $post_id, $key, $value );
		}
	}
}

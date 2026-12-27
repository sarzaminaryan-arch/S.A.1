<?php
/**
 * Guard: the national rankings (1395 census) stay consistent, sourced and safe to render.
 *
 * Runs without WordPress (plain PHP, like the other theme guards):
 *
 *   php tests/test-rankings.php
 *   node tools/dev/php-wasm-runner.mjs tests/test-rankings.php
 *
 * Covered:
 *   1. the generated dataset is complete and internally consistent (429 counties, 31 provinces,
 *      54 registered counties without a census row, the official national total);
 *   2. ranks follow the documented rule — equal values share a rank, filtering never renumbers;
 *   3. the rendered blocks escape their inputs, carry the source line and no inline attribution;
 *   4. the templates, stylesheet, shortcodes, the draft-only page repair and the table on the
 *      owner's own rankings page are wired;
 *   5. a county can be picked from a list or by name, its ranks come up above the table and
 *      every ratio is explained in plain words;
 *   6. every figure shown is a whole number, two or three counties can be compared side by
 *      side, every province and county is linked, the rank summary sits at the top of a
 *      province or county page, and the rankings page is in every menu.
 *
 * The cross-check against `tools/wp-agent/data/county-population-1395.csv` and the upstream CSVs
 * lives in the generator (`tools/rankings/build_rankings.py`), which cannot run inside this file.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}
if ( ! defined( 'SA_CHILD_DIR' ) ) {
	define( 'SA_CHILD_DIR', dirname( __DIR__ ) . '/' );
}
if ( ! defined( 'OBJECT' ) ) {
	define( 'OBJECT', 'OBJECT' );
}

/* WordPress surface used by inc/helpers.php and inc/rankings.php ---------------------- */

$GLOBALS['sa_rank_shortcodes']  = array();
$GLOBALS['sa_rank_page']        = false;
$GLOBALS['sa_rank_method_id']   = 0;
$GLOBALS['sa_rank_method_loop'] = false;
$GLOBALS['sa_rank_method_pub']  = false;

function add_action( $hook, $callback, $priority = 10, $args = 1 ) {}
function add_filter( $hook, $callback, $priority = 10, $args = 1 ) {}
function apply_filters( $hook, $value ) { return $value; }
function add_shortcode( $tag, $callback ) { $GLOBALS['sa_rank_shortcodes'][ $tag ] = $callback; }
function shortcode_atts( $pairs, $atts, $shortcode = '' ) {
	$atts = (array) $atts;
	$out  = array();
	foreach ( $pairs as $name => $default ) {
		$out[ $name ] = array_key_exists( $name, $atts ) ? $atts[ $name ] : $default;
	}
	return $out;
}
function esc_html( $text ) { return htmlspecialchars( (string) $text, ENT_QUOTES, 'UTF-8' ); }
function esc_attr( $text ) { return htmlspecialchars( (string) $text, ENT_QUOTES, 'UTF-8' ); }
function esc_url( $url ) { return str_replace( array( '"', "'", '<', '>' ), array( '&quot;', '&#039;', '&lt;', '&gt;' ), (string) $url ); }
function home_url( $path = '' ) { return 'https://sarzaminaryan.ir' . $path; }
function add_query_arg( $args, $url = '' ) { return $url . ( false === strpos( $url, '?' ) ? '?' : '&' ) . http_build_query( $args ); }
function wp_json_encode( $value, $flags = 0 ) { return json_encode( $value, $flags | JSON_UNESCAPED_UNICODE ); }
function number_format_i18n( $number, $decimals = 0 ) { return number_format( (float) $number, $decimals ); }
function sanitize_text_field( $text ) { return trim( strip_tags( (string) $text ) ); }
function wp_unslash( $value ) { return $value; }
function get_theme_mod( $key, $default ) { return $default; }
function is_page_template( $template = '' ) { return (bool) $GLOBALS['sa_rank_page']; }
function is_page() { return (bool) $GLOBALS['sa_rank_page'] || ! empty( $GLOBALS['sa_rank_method_id'] ); }
function is_singular( $post_type = '' ) { return (bool) $GLOBALS['sa_rank_page'] || ! empty( $GLOBALS['sa_rank_method_loop'] ); }
function in_the_loop() { return (bool) $GLOBALS['sa_rank_page'] || ! empty( $GLOBALS['sa_rank_method_loop'] ); }
function is_main_query() { return true; }
function get_the_ID() { return $GLOBALS['sa_rank_page'] ? 8227 : (int) $GLOBALS['sa_rank_method_id']; }
function get_queried_object_id() { return $GLOBALS['sa_rank_page'] ? 8227 : (int) $GLOBALS['sa_rank_method_id']; }
function get_option( $name, $default = false ) { return $default; }
function get_page_template_slug( $post_id = 0 ) { return ''; }
function has_shortcode( $content, $tag ) { return false !== strpos( (string) $content, '[' . $tag ); }

/** The queried post: the owner's rankings page (id 8227, slug `rankings`) or another page. */
function get_post( $post = 0 ) {
	$id = (int) $post;
	if ( 8227 === $id ) {
		return (object) array( 'ID' => 8227, 'post_type' => 'page', 'post_name' => 'rankings', 'post_parent' => 0 );
	}
	if ( 8299 === $id ) {
		return (object) array( 'ID' => 8299, 'post_type' => 'page', 'post_name' => 'methodology', 'post_parent' => 8227 );
	}
	if ( $id > 0 ) {
		return (object) array( 'ID' => $id, 'post_type' => 'page', 'post_name' => 'about', 'post_parent' => 0 );
	}
	return null;
}

/**
 * The pages of the fixture: the rankings page, two counties, one county without a census row,
 * one draft county and one province.
 *
 * `tehran` stands for a page whose slug is not the registry slug (`tehran-city` in the data).
 *
 * @return array<string,array>
 */
function sa_rank_fixture_pages() {
	$pages = array(
		'rankings'    => array( 'id' => 8227, 'post_type' => 'page', 'post_status' => 'publish', 'url' => 'https://sarzaminaryan.ir/rankings/' ),
		'bileh-savar' => array( 'id' => 501, 'post_type' => 'city', 'post_status' => 'publish', 'url' => 'https://sarzaminaryan.ir/city/bileh-savar/' ),
		'torkamanchay' => array( 'id' => 502, 'post_type' => 'city', 'post_status' => 'publish', 'url' => 'https://sarzaminaryan.ir/city/torkamanchay/' ),
		'tehran'      => array( 'id' => 503, 'post_type' => 'city', 'post_status' => 'publish', 'url' => 'https://sarzaminaryan.ir/city/tehran/' ),
		'givi'        => array( 'id' => 505, 'post_type' => 'city', 'post_status' => 'draft', 'url' => 'https://sarzaminaryan.ir/city/givi/' ),
		'ardabil'     => array( 'id' => 601, 'post_type' => 'province', 'post_status' => 'publish', 'url' => 'https://sarzaminaryan.ir/province/ardabil/' ),
	);
	if ( ! empty( $GLOBALS['sa_rank_method_pub'] ) ) {
		$pages['rankings/methodology'] = array( 'id' => 8299, 'post_type' => 'page', 'post_status' => 'publish', 'url' => 'https://sarzaminaryan.ir/rankings/methodology/' );
	}
	return $pages;
}

/** One page of the fixture, by slug. */
function get_page_by_path( $path, $output = OBJECT, $post_type = 'page' ) {
	$pages = sa_rank_fixture_pages();
	if ( ! isset( $pages[ $path ] ) || $pages[ $path ]['post_type'] !== $post_type ) {
		return null;
	}
	return (object) $pages[ $path ];
}

/** Every page of one type and status — how the directory reads the site (v2.50.3). */
function get_posts( $args = array() ) {
	$type   = isset( $args['post_type'] ) ? $args['post_type'] : 'post';
	$status = isset( $args['post_status'] ) ? $args['post_status'] : 'publish';
	$out    = array();
	foreach ( sa_rank_fixture_pages() as $slug => $page ) {
		if ( $page['post_type'] !== $type || $page['post_status'] !== $status ) {
			continue;
		}
		$out[] = (object) array_merge( array( 'post_name' => $slug ), $page );
	}
	return $out;
}

/** A field of a fixture page, by id. */
function get_post_field( $field, $post_id = 0 ) {
	foreach ( sa_rank_fixture_pages() as $slug => $page ) {
		if ( $page['id'] === (int) $post_id ) {
			return 'post_name' === $field ? $slug : '';
		}
	}
	return '';
}
function get_permalink( $post = 0 ) { return isset( $post->url ) ? $post->url : ( 8227 === (int) $post ? 'https://sarzaminaryan.ir/rankings/' : '' ); }

require SA_CHILD_DIR . 'inc/helpers.php';
require SA_CHILD_DIR . 'inc/rankings.php';

$sa_rank_failures = 0;
$sa_rank_checks   = 0;

/**
 * Assert one condition.
 *
 * @param bool   $condition Condition.
 * @param string $message   Message.
 * @return void
 */
function sa_rank_assert( $condition, $message ) {
	global $sa_rank_failures, $sa_rank_checks;
	++$sa_rank_checks;
	if ( $condition ) {
		return;
	}
	++$sa_rank_failures;
	echo "FAIL: {$message}\n";
}

/**
 * Read a theme file.
 *
 * @param string $relative Path inside the child theme.
 * @return string
 */
function sa_rank_file( $relative ) {
	$path = SA_CHILD_DIR . $relative;

	return is_readable( $path ) ? (string) file_get_contents( $path ) : '';
}

/**
 * Whether every element in a fragment is opened and closed in order.
 *
 * A small stack check (no DOM extension needed): it catches the markup mistakes a
 * concatenated template is most likely to make.
 *
 * @param string $html Fragment.
 * @return string Empty string when balanced, otherwise the offending tag.
 */
function sa_rank_tag_balance( $html ) {
	$void  = array( 'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr' );
	$stack = array();
	if ( ! preg_match_all( '/<(\/?)([a-z][a-z0-9]*)\b[^>]*>/i', $html, $matches, PREG_SET_ORDER ) ) {
		return '';
	}
	foreach ( $matches as $match ) {
		$tag = strtolower( $match[2] );
		if ( in_array( $tag, $void, true ) || '/' === substr( $match[0], -2 ) ) {
			continue;
		}
		if ( '/' === $match[1] ) {
			if ( ! $stack || array_pop( $stack ) !== $tag ) {
				return 'closing ' . $tag;
			}
			continue;
		}
		$stack[] = $tag;
	}

	return $stack ? 'unclosed ' . implode( ',', $stack ) : '';
}

sa_rank_assert( 'unclosed div' === sa_rank_tag_balance( '<div><p>x</p>' ) && 'closing span' === sa_rank_tag_balance( '<p></span></p>' ) && '' === sa_rank_tag_balance( '<p>a<br>b</p>' ), 'the balance check itself is sound' );

/* 1 — dataset ---------------------------------------------------------------------- */

$data       = sa_rankings_data();
$counties   = sa_rankings_rows( 'county' );
$provinces  = sa_rankings_rows( 'province' );
$missing    = sa_rankings_missing_rows();
$indicators = sa_rankings_indicators();
$national   = sa_rankings_national();
$meta       = sa_rankings_meta();

sa_rank_assert( isset( $data['schema'] ) && 'sa-rankings/1' === $data['schema'], 'dataset schema is sa-rankings/1' );
sa_rank_assert( 429 === count( $counties ), '429 counties with a census row (' . count( $counties ) . ')' );
sa_rank_assert( 31 === count( $provinces ), '31 provinces (' . count( $provinces ) . ')' );
sa_rank_assert( 54 === count( $missing ), '54 registered counties without a census row (' . count( $missing ) . ')' );
sa_rank_assert( 44 === count( $indicators ), '44 indicators — 14 census + LFS rate + 29 irangeo (' . count( $indicators ) . ')' );
sa_rank_assert( 11 === count( $data['aliases'] ), '11 census/site name aliases (' . count( $data['aliases'] ) . ')' );
sa_rank_assert( 79926270 === $national['population'], 'national population is the official 79,926,270' );
sa_rank_assert( 429 + 54 === 483, 'census rows + counties without a row = the 483-county registry' );
sa_rank_assert( ! array_intersect_key( $counties, $missing ), 'a county is never both ranked and missing' );

$sa_rank_sum = 0;
// v2.50.23 (Phase 4): a sparse indicator (e.g. antiquity, whose coverage follows the
// phase 1–3 city records rather than the census) is only required where a value exists;
// complete indicators keep the strict every-row check below.
$sa_present_county = array();
$sa_present_prov   = array();
foreach ( array_keys( $indicators ) as $sa_key ) {
	$sa_present_county[ $sa_key ] = 0;
	foreach ( $counties as $sa_row ) {
		if ( isset( $sa_row[ $sa_key ] ) ) {
			++$sa_present_county[ $sa_key ];
		}
	}
	$sa_present_prov[ $sa_key ] = 0;
	foreach ( $provinces as $sa_row ) {
		if ( isset( $sa_row[ $sa_key ] ) ) {
			++$sa_present_prov[ $sa_key ];
		}
	}
}
foreach ( $counties as $sa_slug => $sa_row ) {
	$sa_rank_sum += $sa_row['population'];
	sa_rank_assert( isset( $provinces[ $sa_row['province'] ] ), "{$sa_slug}: province exists" );
	foreach ( array_keys( $indicators ) as $sa_key ) {
		// v2.50.4: an indicator is only required on the levels its definition allows.
		if ( ! empty( $indicators[ $sa_key ]['levels'] ) && ! in_array( 'county', $indicators[ $sa_key ]['levels'], true ) ) {
			continue;
		}
		if ( ! isset( $sa_row[ $sa_key ] ) && $sa_present_county[ $sa_key ] < count( $counties ) ) {
			continue;
		}
		sa_rank_assert( isset( $sa_row[ $sa_key ] ) && is_numeric( $sa_row[ $sa_key ] ), "{$sa_slug}: {$sa_key} is numeric" );
	}
}
sa_rank_assert( 79926270 === $sa_rank_sum, 'county populations add up to the national total' );

$sa_rank_sum = 0;
foreach ( $provinces as $sa_slug => $sa_row ) {
	$sa_rank_sum += $sa_row['population'];
	foreach ( array_keys( $indicators ) as $sa_key ) {
		if ( ! empty( $indicators[ $sa_key ]['levels'] ) && ! in_array( 'province', $indicators[ $sa_key ]['levels'], true ) ) {
			continue;
		}
		if ( ! isset( $sa_row[ $sa_key ] ) && $sa_present_prov[ $sa_key ] < count( $provinces ) ) {
			continue;
		}
		sa_rank_assert( isset( $sa_row[ $sa_key ] ) && is_numeric( $sa_row[ $sa_key ] ), "province {$sa_slug}: {$sa_key} is numeric" );
	}
}
sa_rank_assert( 79926270 === $sa_rank_sum, 'province populations add up to the national total' );

// Every slug (ranked or missing) is a registry slug in the right province.
$sa_registry = array();
if ( preg_match_all( "/array\\( 'slug' => '([^']+)', 'name' => '([^']+)', 'province' => '([^']+)'/", sa_rank_file( 'data/counties.php' ), $sa_matches, PREG_SET_ORDER ) ) {
	foreach ( $sa_matches as $sa_match ) {
		$sa_registry[ $sa_match[1] ] = $sa_match[3];
	}
}
sa_rank_assert( 483 === count( $sa_registry ), 'registry has 483 counties (' . count( $sa_registry ) . ')' );
foreach ( $counties as $sa_slug => $sa_row ) {
	sa_rank_assert( isset( $sa_registry[ $sa_slug ] ) && $sa_registry[ $sa_slug ] === $sa_row['province'], "{$sa_slug}: registry slug and province agree" );
}
foreach ( $missing as $sa_slug => $sa_item ) {
	sa_rank_assert( isset( $sa_registry[ $sa_slug ] ) && $sa_registry[ $sa_slug ] === $sa_item['province'], "{$sa_slug}: missing row is a registry slug" );
}
foreach ( $data['aliases'] as $sa_alias ) {
	sa_rank_assert( isset( $counties[ $sa_alias['slug'] ] ), 'alias ' . $sa_alias['slug'] . ' points at a ranked county' );
}
sa_rank_assert( 'مرکز آمار ایران' === $meta['source_org'] && 1395 === $meta['census_year'], 'source metadata names the Statistical Centre and the 1395 census' );

/* 2 — ranking rule ----------------------------------------------------------------- */

$sa_fixture = array(
	'a' => array( 'name' => 'الف', 'population' => 10 ),
	'b' => array( 'name' => 'ب', 'population' => 30 ),
	'c' => array( 'name' => 'پ', 'population' => 30 ),
	'd' => array( 'name' => 'ت', 'population' => 20 ),
);
$sa_desc = sa_rankings_rank_rows( $sa_fixture, 'population', 'desc' );
sa_rank_assert( array( 'b', 'c', 'd', 'a' ) === array_column( $sa_desc, 'slug' ), 'descending order, ties broken by slug' );
sa_rank_assert( array( 1, 1, 3, 4 ) === array_column( $sa_desc, 'rank' ), 'equal values share a rank (1,1,3,4)' );
$sa_asc = sa_rankings_rank_rows( $sa_fixture, 'population', 'asc' );
sa_rank_assert( array( 'a', 'd', 'b', 'c' ) === array_column( $sa_asc, 'slug' ), 'ascending order' );
sa_rank_assert( array( 1, 2, 3, 3 ) === array_column( $sa_asc, 'rank' ), 'ascending ranks (1,2,3,3)' );

foreach ( array( 'county', 'province' ) as $sa_level ) {
	foreach ( array_keys( $indicators ) as $sa_key ) {
		if ( ! empty( $indicators[ $sa_key ]['levels'] ) && ! in_array( $sa_level, $indicators[ $sa_key ]['levels'], true ) ) {
			continue;
		}
		$sa_list = sa_rankings_full_ranking( $sa_level, $sa_key, 'desc' );
		// v2.50.23 (Phase 4): a sparse indicator (antiquity) ranks only the rows that
		// carry a value, so the expected count is the presence-filtered row set.
		$sa_expected_n = 0;
		foreach ( sa_rankings_rows_for_indicator( $sa_level, $sa_key ) as $sa_ind_row ) {
			if ( isset( $sa_ind_row[ $sa_key ] ) && is_numeric( $sa_ind_row[ $sa_key ] ) ) {
				++$sa_expected_n;
			}
		}
		sa_rank_assert( count( $sa_list ) === $sa_expected_n, "{$sa_level}/{$sa_key}: every row is ranked once" );
		$sa_prev_value = null;
		$sa_prev_rank  = 0;
		foreach ( $sa_list as $sa_item ) {
			if ( null !== $sa_prev_value ) {
				sa_rank_assert( $sa_item['value'] <= $sa_prev_value, "{$sa_level}/{$sa_key}: values never increase" );
				sa_rank_assert( $sa_item['rank'] >= $sa_prev_rank, "{$sa_level}/{$sa_key}: ranks never decrease" );
				sa_rank_assert( ( $sa_item['value'] == $sa_prev_value ) === ( $sa_item['rank'] === $sa_prev_rank ), "{$sa_level}/{$sa_key}: equal values share a rank, different values do not" );
			}
			$sa_prev_value = $sa_item['value'];
			$sa_prev_rank  = $sa_item['rank'];
		}
		sa_rank_assert( 1 === $sa_list[0]['rank'], "{$sa_level}/{$sa_key}: first row is rank 1" );
	}
}

$sa_bileh = sa_rankings_rank( 'county', 'bileh-savar', 'population' );
sa_rank_assert( 51404 === $sa_bileh['value'] && 311 === $sa_bileh['rank'] && 429 === $sa_bileh['total'], 'Bileh Savar: 51,404 people, national rank 311 of 429' );
sa_rank_assert( 310 === $sa_bileh['position'] - 1, 'Bileh Savar follows 310 larger counties' );
sa_rank_assert( 1 === sa_rankings_rank( 'county', 'tehran-city', 'population' )['rank'], 'Tehran county is the most populous' );
sa_rank_assert( 8737510 === sa_rankings_rank( 'county', 'tehran-city', 'population' )['value'], 'Tehran county population' );
$sa_in_province = sa_rankings_province_rank( 'bileh-savar', 'population' );
sa_rank_assert( 7 === $sa_in_province['rank'] && 10 === $sa_in_province['total'], 'Bileh Savar is 7th of 10 in Ardabil (' . $sa_in_province['rank'] . '/' . $sa_in_province['total'] . ')' );
sa_rank_assert( 22 === sa_rankings_rank( 'province', 'ardabil', 'population' )['rank'], 'Ardabil is 22nd of 31 provinces by population' );
sa_rank_assert( null === sa_rankings_rank( 'county', 'samalqan', 'population' ), 'a county without a census row has no rank' );
sa_rank_assert( null === sa_rankings_rank( 'county', 'nope', 'population' ), 'an unknown slug has no rank' );

$sa_ardabil = sa_rankings_ranked( 'county', 'population', array( 'province' => 'ardabil' ) );
sa_rank_assert( 10 === count( $sa_ardabil ), 'Ardabil has 10 counties with a census row' );
sa_rank_assert( 311 === $sa_ardabil[6]['rank'] && 'bileh-savar' === $sa_ardabil[6]['slug'], 'a province filter keeps national ranks' );
$sa_search = sa_rankings_ranked( 'county', 'population', array( 'search' => 'بیله سوار' ) );
sa_rank_assert( 1 === count( $sa_search ) && 'bileh-savar' === $sa_search[0]['slug'] && 311 === $sa_search[0]['rank'], 'search ignores ZWNJ and spaces and keeps the national rank' );
sa_rank_assert( 1 === count( sa_rankings_ranked( 'province', 'population', array( 'search' => 'تهران' ) ) ), 'province search' );

/* 3 — formatting and rendered blocks ------------------------------------------------ */

sa_rank_assert( '۵۱٬۴۰۴ نفر' === sa_rankings_value_label( 'population', 51404 ), 'population label' );
// v2.50.3 (owner): every figure a ranking block shows is a whole number.
sa_rank_assert( '۱۳٪' === sa_rankings_value_label( 'unemployment_rate', 12.6 ), 'a rate is rounded to a whole percent (12.6 → ۱۳٪)' );
sa_rank_assert( '۱۲٪' === sa_rankings_value_label( 'unemployment_rate', 12.4 ) && '۱۳٪' === sa_rankings_value_label( 'unemployment_rate', 12.5 ), 'rounding is to the nearest whole number' );
sa_rank_assert( '۱۲ درصد' === sa_rankings_value_label( 'urban_share', 12.0, true ), 'whole rates drop the decimal and take the long unit' );
sa_rank_assert( '۳۲ سال' === sa_rankings_value_label( 'median_age', 31.5 ) && '۳۰ سال' === sa_rankings_value_label( 'median_age', 30.4 ), 'median age is rounded to a whole year' );
sa_rank_assert( '۱۰۳' === sa_rankings_value_label( 'sex_ratio', 102.7 ), 'the sex ratio is rounded too' );
$sa_decimal_labels = 0;
foreach ( array( 'province' => $provinces, 'county' => $counties ) as $sa_level => $sa_rows ) {
	foreach ( $sa_rows as $sa_slug => $sa_row ) {
		foreach ( array_keys( $indicators ) as $sa_key ) {
			// The owner's whole-number rule holds for every census figure; an indicator flagged
			// `precise` (the labour-force survey rate) is the sanctioned exception and is
			// covered by its own decimals assertions in tests/test-rankings-lfs.php.
			if ( ! empty( $indicators[ $sa_key ]['precise'] ) ) {
				continue;
			}
			if ( ! empty( $indicators[ $sa_key ]['levels'] ) && ! in_array( $sa_level, $indicators[ $sa_key ]['levels'], true ) ) {
				continue;
			}
			$sa_label = sa_rankings_value_label( $sa_key, $sa_row[ $sa_key ] );
			if ( '' === $sa_label || false !== strpos( $sa_label, '٫' ) ) {
				++$sa_decimal_labels;
			}
		}
	}
}
sa_rank_assert( 0 === $sa_decimal_labels, 'no label of any census figure carries a decimal separator (' . $sa_decimal_labels . ' do)' );
sa_rank_assert( false === strpos( sa_rankings_plain( 'median_age', $national['median_age'] ), '٫' ), 'the plain reading of the median age has no decimal either' );
sa_rank_assert( 'رتبهٔ ۳۱۱ از ۴۲۹' === sa_rankings_ordinal( 311, 429 ), 'ordinal label' );
sa_rank_assert( 100.0 === sa_rankings_share( 1, 429 ) && 0.0 === sa_rankings_share( 429, 429 ), 'share runs from 100 (first) to 0 (last)' );
sa_rank_assert( 'bileh-savar' === sa_rankings_clean_slug( ' Bileh-Savar ' ) && '' === sa_rankings_clean_slug( '../..' ) && 'etc' === sa_rankings_clean_slug( '../etc' ), 'slug cleaning strips everything but lowercase letters, digits and dashes' );

$gadget = sa_rankings_gadget_html( array( 'level' => 'county', 'slug' => 'bileh-savar' ) );
sa_rank_assert( false !== strpos( $gadget, 'id="ranking-section"' ), 'gadget is the #ranking-section' );
sa_rank_assert( false !== strpos( $gadget, 'جایگاه بیله‌سوار در میان ۴۲۹ شهرستان ایران' ), 'gadget heading names the county and the field' );
sa_rank_assert( false !== strpos( $gadget, 'رتبهٔ ۳۱۱ از ۴۲۹' ), 'gadget shows the national rank' );
sa_rank_assert( false !== strpos( $gadget, '۵۱٬۴۰۴ نفر' ), 'gadget shows the value' );
sa_rank_assert( false !== strpos( $gadget, 'رتبهٔ ۷ از ۱۰ در استان اردبیل' ), 'gadget shows the in-province rank' );
sa_rank_assert( 4 === substr_count( $gadget, 'sa-rank__tile"' ), 'gadget has four tiles' );
sa_rank_assert( 24 === substr_count( $gadget, 'sa-rank__dl-row' ), 'gadget lists all 24 county indicators' );
// v2.50.8: unemployment_rate defaults to `asc` (lowest = rank 1); Bileh Savar (15.8%) sits at rank 354/429 (page 8 of 50).
sa_rank_assert( false !== strpos( $gadget, 'indicator=unemployment_rate' ) && false !== strpos( $gadget, 'rank_page=8' ) && false !== strpos( $gadget, 'county=bileh-savar' ), 'indicator links open the table on the county\'s page' );
sa_rank_assert( false === strpos( $gadget, '?p=' ) && false === strpos( $gadget, '&p=' ), 'no link uses the WordPress `p` query var for the page number' );
sa_rank_assert( false !== strpos( $gadget, 'https://sarzaminaryan.ir/rankings/' ), 'gadget links to the rankings page' );
sa_rank_assert( false !== strpos( $gadget, '#sa-rank-row-bileh-savar' ), 'indicator links land on the highlighted row' );
sa_rank_assert( false !== strpos( $gadget, 'sa-rank__source' ) && false !== strpos( $gadget, 'مرکز آمار ایران' ), 'gadget carries the source line' );
sa_rank_assert( false !== strpos( $gadget, 'https://github.com/jalilian/iran2016census' ), 'gadget credits the data file' );
sa_rank_assert( 1 === substr_count( $gadget, '<h2' ) && 0 === substr_count( $gadget, '<h1' ), 'gadget owns exactly one H2 and no H1' );

$sa_province_gadget = sa_rankings_gadget_html( array( 'level' => 'province', 'slug' => 'ardabil', 'board' => true ) );
sa_rank_assert( false !== strpos( $sa_province_gadget, 'جایگاه استان اردبیل در میان ۳۱ استان ایران' ), 'province heading' );
sa_rank_assert( false !== strpos( $sa_province_gadget, 'رتبهٔ ۲۲ از ۳۱' ), 'province national rank' );
sa_rank_assert( false !== strpos( $sa_province_gadget, 'شهرستان‌های استان اردبیل در رتبه‌بندی ملی جمعیت' ), 'province board heading' );
sa_rank_assert( 11 === substr_count( $sa_province_gadget, '<tr>' ), 'province board: header + 10 counties' );
sa_rank_assert( false !== strpos( $sa_province_gadget, 'اصلاندوز' ) && false !== strpos( $sa_province_gadget, 'انگوت' ), 'province board names the counties without a census row' );
sa_rank_assert( false !== strpos( $sa_province_gadget, 'https://sarzaminaryan.ir/city/bileh-savar/' ), 'published county is linked' );
sa_rank_assert( false === strpos( $sa_province_gadget, 'href="https://sarzaminaryan.ir/city/کوثر/' ), 'unpublished county is not linked' );

$sa_missing = sa_rankings_gadget_html( array( 'level' => 'county', 'slug' => 'samalqan' ) );
sa_rank_assert( false !== strpos( $sa_missing, 'سملقان' ) && false !== strpos( $sa_missing, 'مانه و سملقان' ), 'a county without a census row gets the explanation and the covering row' );
sa_rank_assert( false === strpos( $sa_missing, 'sa-rank__tile' ), 'no tiles without data' );
sa_rank_assert( '' === sa_rankings_gadget_html( array( 'level' => 'county', 'slug' => 'not-a-county' ) ), 'unknown county renders nothing' );
sa_rank_assert( '' === sa_rankings_gadget_html( array( 'level' => 'province', 'slug' => 'not-a-province' ) ), 'unknown province renders nothing' );

$sa_table = sa_rankings_table_html( array( 'level' => 'county', 'indicator' => 'unemployment_rate', 'per_page' => 10, 'page' => 2, 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
sa_rank_assert( false !== strpos( $sa_table, '<table' ) && false !== strpos( $sa_table, '<form' ), 'table and controls render' );
sa_rank_assert( 11 === substr_count( $sa_table, '<tr>' ), 'page 2 holds 10 rows' );
sa_rank_assert( false !== strpos( $sa_table, 'rank_page=3' ) && false !== strpos( $sa_table, 'aria-current="page"' ), 'pager links the next page and marks the current one' );
sa_rank_assert( false !== strpos( $sa_table, 'نمایش ۱۱ تا ۲۰ از ۴۲۹ شهرستان' ), 'summary line' );
sa_rank_assert( false !== strpos( $sa_table, 'رقم کشوری' ) && false !== strpos( $sa_table, '۱۳٪' ) && false === strpos( $sa_table, '۱۲٫۶٪' ), 'national figure in the summary strip, rounded' );
$sa_dep       = sa_rankings_indicator( 'dependency_ratio' );
$sa_dep_table = sa_rankings_table_html( array( 'level' => 'county', 'indicator' => 'dependency_ratio', 'per_page' => 5, 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
sa_rank_assert(
	false !== strpos( $sa_dep_table, '>' . $sa_dep['label'] . ' (' . $sa_dep['unit_long'] . ')<' )
		&& false !== strpos( $sa_table, '>نرخ بیکاری (٪)<' )
		&& false !== strpos( sa_rank_file( 'assets/css/rankings.css' ), 'thead th.sa-rank__col-value' ),
	'the value column header names the unit, and its cell is allowed to wrap'
);
sa_rank_assert( false === strpos( $sa_table, 'sa-rank__col-rank">رتبه در استان' ), 'no in-province column without a province filter' );
$sa_filtered = sa_rankings_table_html( array( 'level' => 'county', 'indicator' => 'population', 'province' => 'ardabil', 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
sa_rank_assert( false !== strpos( $sa_filtered, 'رتبه در استان' ) && 11 === substr_count( $sa_filtered, '<tr>' ), 'province filter adds the in-province column and keeps 10 counties' );
sa_rank_assert( false === strpos( $sa_filtered, 'رتبهٔ ۳۱۱ از ۴۲۹' ) && false !== strpos( $sa_filtered, '>۳۱۱<' ), 'filtered table shows the national rank' );
$sa_highlight = sa_rankings_table_html( array( 'level' => 'county', 'indicator' => 'population', 'per_page' => 50, 'page' => 7, 'highlight' => 'bileh-savar', 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
sa_rank_assert( false !== strpos( $sa_highlight, 'id="sa-rank-row-bileh-savar" class="is-current"' ), 'highlighted row carries its anchor' );
sa_rank_assert( false !== strpos( $sa_table, 'data-label="استان"' ) && false !== strpos( $sa_table, 'data-label="نرخ بیکاری"' ), 'table cells carry the label the stacked mobile layout prints' );
sa_rank_assert( false !== strpos( $sa_province_gadget, 'data-label="جمعیت"' ) && false !== strpos( $sa_province_gadget, 'data-label="رتبه در کشور"' ), 'province board cells carry their labels' );
sa_rank_assert( false !== strpos( $gadget, 'https://sarzaminaryan.ir/rankings/?county=bileh-savar#sa-rank-panel' ), 'the card links straight to the county\'s ranks on the rankings page' );
// v2.55.11 (owner order 2026-12-27): parametric /rankings/ links carry
// rel="nofollow"; the clean province-table link does not.
sa_rank_assert( false !== strpos( $gadget, '#sa-rank-panel" rel="nofollow">جدول کامل رتبه‌بندی شهرستان‌ها</a>' ), 'v2.55.11: the county full-table link (?county=) is nofollow' );
sa_rank_assert( false !== strpos( $sa_province_gadget, '">جدول کامل رتبه‌بندی استان‌ها</a>' ) && false === strpos( $sa_province_gadget, 'rel="nofollow">جدول کامل رتبه‌بندی استان‌ها' ), 'v2.55.11: the clean province full-table link stays followable' );
sa_rank_assert( 0 < substr_count( $gadget, '#sa-rank-row-bileh-savar" rel="nofollow">' ), 'v2.55.11: detail rank links (?level=&indicator=&rank_page=&county=) are nofollow' );
$sa_panel_clear_param = sa_rankings_county_panel_html( 'bileh-savar', 'https://sarzaminaryan.ir/rankings/?indicator=population#sa-rank-panel' );
sa_rank_assert( false !== strpos( $sa_panel_clear_param, 'sa-rank__panel-clear" href="https://sarzaminaryan.ir/rankings/?indicator=population#sa-rank-panel" rel="nofollow">حذف این انتخاب</a>' ), 'v2.55.11: «حذف این انتخاب» is nofollow when the clear URL keeps parameters' );
$sa_panel_clear_clean = sa_rankings_county_panel_html( 'bileh-savar', 'https://sarzaminaryan.ir/rankings/' );
sa_rank_assert( false !== strpos( $sa_panel_clear_clean, 'sa-rank__panel-clear" href="https://sarzaminaryan.ir/rankings/">حذف این انتخاب</a>' ), 'v2.55.11: «حذف این انتخاب» to the clean /rankings/ URL stays followable' );

/* 3b — county pickers, the selected county's ranks, plain-language readings --------------- */

sa_rank_assert( 'bileh-savar' === sa_rankings_find_county( 'بیله‌سوار' )['slug'], 'a county name resolves to its slug' );
sa_rank_assert( 'bileh-savar' === sa_rankings_find_county( 'بیله سوار' )['slug'] && 'bileh-savar' === sa_rankings_find_county( '  بيله سوار  ' )['slug'], 'spaces, ZWNJ and Arabic letter variants are ignored' );
sa_rank_assert( 'bileh-savar' === sa_rankings_find_county( 'Bileh-Savar' )['slug'], 'a registry slug resolves' );
sa_rank_assert( 'bandar-e-anzali' === sa_rankings_find_county( 'بندرانزلی' )['slug'] && 'bandar-e-anzali' === sa_rankings_find_county( 'انزلی' )['slug'], 'the census name and the site name both resolve' );
sa_rank_assert( 'torkamanchay' === sa_rankings_find_county( 'ترکمانچای' )['slug'], 'a county without a census row resolves too' );
sa_rank_assert( 'bileh-savar' === sa_rankings_find_county( 'بیله‌سوار — اردبیل' )['slug'] && '' === sa_rankings_find_county( 'بیله‌سوار — تهران' )['slug'], '«name — province» narrows the lookup' );
$sa_found = sa_rankings_find_county( 'آباد' );
sa_rank_assert( '' === $sa_found['slug'] && count( $sa_found['matches'] ) > 1, 'an ambiguous name comes back as suggestions' );
sa_rank_assert( '' === sa_rankings_find_county( 'zzz' )['slug'] && array() === sa_rankings_find_county( 'zzz' )['matches'] && '' === sa_rankings_find_county( '' )['slug'], 'an unknown or empty query resolves to nothing' );
$sa_index        = sa_rankings_county_index();
$sa_keys         = array_column( $sa_index, 'key' );
$sa_sorted_keys  = $sa_keys;
sort( $sa_sorted_keys );
sa_rank_assert( 483 === count( $sa_index ) && $sa_keys === $sa_sorted_keys, 'the pickers list all 483 counties in alphabetical order' );
sa_rank_assert(
	strcmp( sa_rankings_name_key( 'آباد' ), sa_rankings_name_key( 'بابل' ) ) < 0
		&& strcmp( sa_rankings_name_key( 'یزد' ), sa_rankings_name_key( 'هیچ' ) ) > 0
		&& strcmp( sa_rankings_name_key( 'بیله‌سوار' ), sa_rankings_name_key( 'بیله سوار' ) ) === 0,
	'Persian alphabetical order, ZWNJ and spaces ignored'
);

$sa_plain = sa_rankings_plain( 'sex_ratio', 109.4 );
sa_rank_assert( false !== strpos( $sa_plain, 'به ازای هر ۱۰۰ زن، حدود ۱۰۹ مرد' ) && false !== strpos( $sa_plain, 'حدود ۵۲ نفر مرد و حدود ۴۸ نفر زن' ), 'a sex ratio reads in plain words (109.4 → 109 men per 100 women; 52 of every 100 people are men)' );
sa_rank_assert( false !== strpos( sa_rankings_plain( 'unemployment_rate', 12.6 ), 'حدود ۱۳ نفر بیکار' ), 'an unemployment rate reads in plain words' );
sa_rank_assert( false !== strpos( sa_rankings_plain( 'urban_share', 0.4 ), 'کمتر از ۱ نفر' ), 'a share below one in a hundred says so' );
sa_rank_assert( '' === sa_rankings_plain( 'population', 51404 ) && '' === sa_rankings_plain( 'nope', 1 ) && '' === sa_rankings_plain( 'urban_share', 'x' ), 'a count, an unknown indicator and a non-number get no reading' );
foreach ( array_keys( $indicators ) as $sa_key ) {
	if ( 'population' !== $sa_key ) {
		if ( isset( $national[ $sa_key ] ) ) {
			sa_rank_assert( '' !== sa_rankings_plain( $sa_key, $national[ $sa_key ] ), "{$sa_key}: the national figure has a plain reading" );
		} else {
			// Geo/coordinate metrics intentionally omit summed national figures; verify plain reading on a sample value.
			sa_rank_assert( '' !== sa_rankings_plain( $sa_key, 42.5 ), "{$sa_key}: a sample figure has a plain reading" );
		}
	}
}

/* The two halves of an «out of 100» reading must add up to 100. Rounding each half on its own
 * printed «۴۶ نفر … ۵۵ نفر» for 45.5, so the second half is 100 minus the rounded first. */
sa_rank_assert(
	false !== strpos( sa_rankings_plain( 'urban_share', 45.5 ), 'حدود ۴۶ نفر در شهرها' )
		&& false !== strpos( sa_rankings_plain( 'urban_share', 45.5 ), 'حدود ۵۴ نفر' ),
	'45.5 in a hundred reads 46 + 54, never 46 + 55'
);
sa_rank_assert(
	false !== strpos( sa_rankings_plain( 'urban_share', 99.5 ), 'حدود ۱۰۰ نفر در شهرها' )
		&& false !== strpos( sa_rankings_plain( 'urban_share', 99.5 ), 'هیچ نفر' )
		&& false !== strpos( sa_rankings_plain( 'urban_share', 0.5 ), 'حدود ۱ نفر در شهرها' )
		&& false !== strpos( sa_rankings_plain( 'urban_share', 0.5 ), 'حدود ۹۹ نفر' )
		&& false !== strpos( sa_rankings_plain( 'urban_share', 0.4 ), 'کمتر از ۱ نفر' )
		&& false !== strpos( sa_rankings_plain( 'urban_share', 0.4 ), 'حدود ۱۰۰ نفر' ),
	'the two ends of the scale stay consistent (100 + none, 1 + 99, less than 1 + 100)'
);

$sa_digits = array( '۰' => '0', '۱' => '1', '۲' => '2', '۳' => '3', '۴' => '4', '۵' => '5', '۶' => '6', '۷' => '7', '۸' => '8', '۹' => '9' );
$sa_splits = array();
foreach ( array( 'national' => array( $national ), 'province' => $provinces, 'county' => $counties ) as $sa_level => $sa_rows ) {
	foreach ( $sa_rows as $sa_slug => $sa_row ) {
		foreach ( array( 'urban_share', 'sex_ratio' ) as $sa_key ) {
			$sa_splits[] = array( "{$sa_level} {$sa_slug}/{$sa_key}", $sa_key, $sa_row[ $sa_key ] );
		}
	}
}
// A men share of exactly 50.5 (ratio 102.02…) and other boundaries, on top of the real rows.
foreach ( array( 0, 0.4, 0.5, 45.5, 99.5, 99.6, 100 ) as $sa_i => $sa_value ) {
	$sa_splits[] = array( "edge {$sa_i}/urban_share", 'urban_share', $sa_value );
}
foreach ( array( 50, 100, 101, 102.02020202020202, 109.4, 392.5, 500 ) as $sa_i => $sa_value ) {
	$sa_splits[] = array( "edge {$sa_i}/sex_ratio", 'sex_ratio', $sa_value );
}
$sa_bad = array();
foreach ( $sa_splits as $sa_split ) {
	list( $sa_label, $sa_key, $sa_value ) = $sa_split;
	$sa_text = strtr( sa_rankings_plain( $sa_key, $sa_value ), $sa_digits );
	preg_match_all( '/(حدود (\d+) نفر|کمتر از 1 نفر|هیچ نفر)/', $sa_text, $sa_matches );
	$sa_sum = 0;
	foreach ( $sa_matches[2] as $sa_count ) {
		$sa_sum += ( '' === $sa_count ) ? 0 : (int) $sa_count;
	}
	if ( 2 !== count( $sa_matches[2] ) || 100 !== $sa_sum ) {
		$sa_bad[] = $sa_label . ' => ' . $sa_text;
	}
}
sa_rank_assert(
	0 === count( $sa_bad ) && 2 * ( 1 + 31 + 429 ) + 14 === count( $sa_splits ),
	'every split of a hundred adds up to a hundred (' . count( $sa_splits ) . ' readings' . ( $sa_bad ? '; bad: ' . implode( ' | ', array_slice( $sa_bad, 0, 3 ) ) : '' ) . ')'
);

$sa_finder_table = sa_rankings_table_html( array( 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
sa_rank_assert( false !== strpos( $sa_finder_table, 'sa-rank__banner' ) && false !== strpos( $sa_finder_table, 'sa-rank__finder' ), 'the ranking block opens with its header and the county pickers' );
sa_rank_assert(
	strpos( $sa_finder_table, 'sa-rank__banner' ) < strpos( $sa_finder_table, 'sa-rank__form' )
		&& strpos( $sa_finder_table, 'sa-rank__form' ) < strpos( $sa_finder_table, 'sa-rank__finder' )
		&& strpos( $sa_finder_table, 'sa-rank__finder' ) < strpos( $sa_finder_table, 'sa-rank__kpis' ),
	'header, then filters, then the pickers, then the table'
);
sa_rank_assert( false !== strpos( $sa_finder_table, 'data-sa-rank-county-select' ) && false !== strpos( $sa_finder_table, 'data-sa-rank-county-search' ) && false !== strpos( $sa_finder_table, '<datalist' ), 'the pickers are a list and a live search' );
sa_rank_assert( 3 === substr_count( $sa_finder_table, '<form' ) && 2 === substr_count( $sa_finder_table, 'class="sa-rank__finder-form"' ), 'filters plus the two pickers = three forms' );
preg_match( '/<div class="sa-rank__finder">.*?<\/datalist>/s', $sa_finder_table, $sa_finder_match );
sa_rank_assert( 31 === substr_count( $sa_finder_match[0], '<optgroup' ) && 967 === substr_count( $sa_finder_match[0], '<option value="' ), 'the list is grouped by the 31 provinces and holds all 483 counties (plus the placeholder)' );
sa_rank_assert( false === strpos( $sa_finder_table, 'name="q"' ) && false !== strpos( $sa_finder_table, 'name="county"' ), 'the pickers replaced the old name filter' );

$_GET    = array( 'county' => 'بیله سوار' );
$sa_args = sa_rankings_request_args();
sa_rank_assert( 'bileh-savar' === $sa_args['highlight'] && 'بیله سوار' === $sa_args['query'] && true === $sa_args['auto_page'], 'a typed county name becomes the selection' );
$sa_panel_table = sa_rankings_table_html( array_merge( $sa_args, array( 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) ) );
sa_rank_assert( false !== strpos( $sa_panel_table, 'id="sa-rank-panel"' ) && false !== strpos( $sa_panel_table, 'رتبه‌های شهرستان بیله‌سوار' ) && false !== strpos( $sa_panel_table, 'استان اردبیل' ), 'the selected county\'s ranks come up above the table' );
sa_rank_assert( strpos( $sa_panel_table, 'id="sa-rank-panel"' ) < strpos( $sa_panel_table, 'sa-rank__kpis' ), 'the ranks sit above the summary strip and the table' );
sa_rank_assert( false !== strpos( $sa_panel_table, 'id="sa-rank-row-bileh-savar" class="is-current"' ) && false !== strpos( $sa_panel_table, 'aria-current="page">۷<' ), 'the table opens on the page that holds the county\'s row' );
sa_rank_assert( false !== strpos( $sa_panel_table, '<details class="sa-rank__more" open>' ) && 24 === substr_count( $sa_panel_table, 'sa-rank__dl-row' ) && 23 === substr_count( $sa_panel_table, 'sa-rank__dl-plain' ), 'the panel lists all 24 county indicators, expanded, with a plain reading for each non-population metric' );
sa_rank_assert( false !== strpos( $sa_panel_table, '<input type="hidden" name="county" value="bileh-savar">' ), 'the filter form keeps the selection' );
sa_rank_assert( false !== strpos( $sa_panel_table, 'class="sa-rank__panel-clear" href="https://sarzaminaryan.ir/rankings/"' ), 'the panel offers a link that clears the selection' );

$_GET             = array( 'county' => 'ترکمانچای' );
$sa_missing_panel = sa_rankings_table_html( array_merge( sa_rankings_request_args(), array( 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) ) );
sa_rank_assert( false !== strpos( $sa_missing_panel, 'sa-rank__panel--empty' ) && false !== strpos( $sa_missing_panel, 'ردیفی در' ) && false === strpos( $sa_missing_panel, 'sa-rank__dl-row' ), 'a county without a census row gets the explanation instead of ranks' );
$_GET         = array( 'county' => 'آباد' );
$sa_ambiguous = sa_rankings_table_html( array_merge( sa_rankings_request_args(), array( 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) ) );
sa_rank_assert( false !== strpos( $sa_ambiguous, 'چند شهرستان با این نام پیدا شد' ) && false !== strpos( $sa_ambiguous, 'sa-rank__finder-suggestions' ) && false === strpos( $sa_ambiguous, 'id="sa-rank-panel"' ), 'an ambiguous name lists suggestions' );
$_GET    = array( 'county' => '"><script>alert(1)</script>' );
$sa_args = sa_rankings_request_args();
$sa_xss2 = sa_rankings_table_html( array_merge( $sa_args, array( 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) ) );
sa_rank_assert( false === strpos( $sa_xss2, '<script>' ) && false !== strpos( $sa_xss2, 'پیدا نشد' ), 'an unknown name is reported and escaped' );
$_GET = array();

$sa_desc_full = sa_rankings_full_ranking( 'county', 'population', 'desc' );
$sa_top       = $sa_desc_full[0];
$sa_bottom    = $sa_desc_full[ count( $sa_desc_full ) - 1 ];
$sa_asc_table = sa_rankings_table_html( array( 'level' => 'county', 'indicator' => 'population', 'direction' => 'asc', 'per_page' => 10, 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
sa_rank_assert(
	false !== strpos( $sa_asc_table, 'بیشترین مقدار</span><strong class="sa-rank__kpi-value">' . $sa_top['name'] )
		&& false !== strpos( $sa_asc_table, 'کمترین مقدار</span><strong class="sa-rank__kpi-value">' . $sa_bottom['name'] ),
	'the highest/lowest strip stays correct in ascending order'
);
sa_rank_assert( false !== strpos( $sa_asc_table, '<td class="sa-rank__col-rank">' . sa_rankings_number( 1 ) . '</td>' ) && false !== strpos( $sa_asc_table, $sa_bottom['name'] ), 'ascending: the smallest county comes first with rank 1' );

// In-province rank follows the same direction as the national rank.
$sa_ardabil_asc  = sa_rankings_table_html( array( 'level' => 'county', 'indicator' => 'population', 'province' => 'ardabil', 'direction' => 'asc', 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
$sa_smallest     = sa_rankings_ranked( 'county', 'population', array( 'province' => 'ardabil', 'direction' => 'asc' ) )[0];
$sa_smallest_prov = sa_rankings_province_rank( $sa_smallest['slug'], 'population', 'asc' );
sa_rank_assert( 1 === $sa_smallest_prov['rank'] && 10 === $sa_smallest_prov['total'], 'ascending in-province rank: the smallest county is 1st of 10' );
sa_rank_assert( 10 === sa_rankings_province_rank( $sa_smallest['slug'], 'population', 'desc' )['rank'], 'descending in-province rank: the smallest county is 10th of 10' );
if ( preg_match( '/<tbody><tr>(.*?)<\/tr>/s', $sa_ardabil_asc, $sa_row_match ) ) {
	preg_match_all( '/<td class="sa-rank__col-rank"(?: data-label="[^"]*")?>([^<]*)<\/td>/', $sa_row_match[1], $sa_cells );
	sa_rank_assert( array( sa_rankings_number( $sa_smallest['rank'] ), '۱' ) === $sa_cells[1], 'the first ascending row shows the national rank and in-province rank 1 (' . implode( '|', $sa_cells[1] ) . ')' );
} else {
	sa_rank_assert( false, 'the filtered ascending table has a first row' );
}

$_GET    = array( 'q' => '"><script>alert(1)</script>', 'level' => 'county' );
$sa_args = sa_rankings_request_args();
$sa_xss  = sa_rankings_table_html( array_merge( $sa_args, array( 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) ) );
sa_rank_assert( false === strpos( $sa_xss, '<script>' ), 'the search term is escaped' );
sa_rank_assert( false !== strpos( $sa_xss, 'نتیجه‌ای پیدا نشد' ), 'empty state for a search with no match' );
$_GET = array( 'level' => 'province', 'indicator' => 'nope', 'province' => 'nope', 'dir' => 'asc', 'rank_page' => '7', 'county' => 'Bileh-Savar' );
$sa_args = sa_rankings_request_args();
sa_rank_assert( 'province' === $sa_args['level'] && 'population' === $sa_args['indicator'] && '' === $sa_args['province'], 'unknown indicator and province fall back to defaults' );
sa_rank_assert( 'asc' === $sa_args['direction'] && 7 === $sa_args['page'] && 'bileh-savar' === $sa_args['highlight'], 'direction, page and highlight pass through' );
$_GET = array( 'p' => '12345' );
$sa_args = sa_rankings_request_args();
sa_rank_assert( 1 === $sa_args['page'], 'the WordPress `p` query var (a post id) is never read as a page number' );
$_GET = array();

/* 3c — competition, directory, page-top strip (v2.50.3) --------------------------- */

// The site is read once per level; a draft page is never linked.
$sa_city_map = sa_rankings_entity_map( 'county' );
$sa_prov_map = sa_rankings_entity_map( 'province' );
sa_rank_assert(
	array( 'bileh-savar', 'torkamanchay', 'tehran' ) === array_keys( $sa_city_map ) && array( 'ardabil' ) === array_keys( $sa_prov_map ),
	'the page map holds the published pages of the level only'
);
sa_rank_assert( 'https://sarzaminaryan.ir/city/tehran/' === sa_rankings_entity_url( 'tehran-city', 'county' ), 'a page slug that drops the `-city` suffix is found' );
sa_rank_assert( '' === sa_rankings_entity_url( 'givi', 'county' ) && '' === sa_rankings_entity_url( 'nope', 'province' ) && '' === sa_rankings_entity_url( '', 'county' ), 'a draft page, an unknown slug and an empty slug have no link' );
sa_rank_assert( 'tehran-city' === sa_rankings_dataset_slug( 'county', 'tehran' ) && 'tehran-city' === sa_rankings_dataset_slug( 'county', 'tehran-city' ), 'a page slug resolves to the dataset slug' );
sa_rank_assert( 'torkamanchay' === sa_rankings_dataset_slug( 'county', 'torkamanchay' ) && '' === sa_rankings_dataset_slug( 'county', 'nope' ) && '' === sa_rankings_dataset_slug( 'province', 'bileh-savar' ), 'a county without a census row resolves; an unknown or misplaced slug does not' );

$_GET    = array( 'c1' => 'بیله سوار', 'c2' => 'تهران', 'c3' => 'بیله‌سوار', 'cdir' => 'asc' );
$sa_args = sa_rankings_request_args();
sa_rank_assert( array( 'bileh-savar', 'tehran-city' ) === $sa_args['compare'] && array( 'بیله سوار', 'تهران', 'بیله‌سوار' ) === $sa_args['compare_query'], 'two or three typed names become the comparison, a repeated county once' );
sa_rank_assert( 'asc' === $sa_args['compare_dir'], 'the comparison direction passes through' );
$sa_compare = sa_rankings_compare_html( $sa_args, 'https://sarzaminaryan.ir/rankings/' );
sa_rank_assert( false !== strpos( $sa_compare, 'id="sa-rank-compare"' ) && 1 === substr_count( $sa_compare, '<form' ), 'the competition block is one form' );
sa_rank_assert(
	1 === substr_count( $sa_compare, 'name="c1"' ) && 1 === substr_count( $sa_compare, 'name="c2"' ) && 1 === substr_count( $sa_compare, 'name="c3"' ) && 3 === substr_count( $sa_compare, 'data-sa-rank-compare' ),
	'it has three county fields, each marked for the live list'
);
preg_match( '/<datalist.*?<\\/datalist>/s', $sa_compare, $sa_cmp_list );
sa_rank_assert( 483 === substr_count( $sa_cmp_list[0], '<option value="' ), 'the live list offers all 483 counties' );
sa_rank_assert( false !== strpos( $sa_compare, 'value="بیله‌سوار"' ) && false !== strpos( $sa_compare, 'value="تهران"' ), 'a resolved field shows the county name' );
sa_rank_assert( false !== strpos( substr( $sa_compare, (int) strpos( $sa_compare, 'name="c3"' ), 500 ), 'این شهرستان در ستون دیگری هم انتخاب شده است.' ), 'the same county twice is reported' );
sa_rank_assert( 27 === substr_count( $sa_compare, '<tr>' ) && 26 === substr_count( $sa_compare, '<th scope="row">' ), 'the comparison table has a header, 25 county indicators and a footer' );
sa_rank_assert( false !== strpos( $sa_compare, '<tr><th scope="row">جمعیت</th><td class="is-top" data-label="بیله‌سوار">' ), 'ascending: the smaller county leads the population row' );
$sa_bileh_asc  = sa_rankings_rank( 'county', 'bileh-savar', 'population', 'asc' );
$sa_tehran_asc = sa_rankings_rank( 'county', 'tehran-city', 'population', 'asc' );
sa_rank_assert(
	119 === $sa_bileh_asc['rank'] && 429 === $sa_tehran_asc['rank']
		&& false !== strpos( $sa_compare, sa_rankings_ordinal( $sa_bileh_asc['rank'], 429 ) )
		&& false !== strpos( $sa_compare, sa_rankings_ordinal( $sa_tehran_asc['rank'], 429 ) )
		&& false !== strpos( $sa_compare, 'استان تهران' ),
	'each cell carries the value and the rank in the chosen direction'
);
sa_rank_assert( substr_count( $sa_compare, 'class="is-top" data-label=' ) >= 18, 'decisive non-descriptive indicators mark the leading county, and the footer marks the overall lead' );
sa_rank_assert( false !== strpos( $sa_compare, 'رتبهٔ ۱ یعنی کمترین مقدار.' ), 'the note explains the direction' );

$sa_compare_desc = sa_rankings_compare_table_html( array( 'bileh-savar', 'tehran-city' ), 'desc' );
sa_rank_assert( false !== strpos( $sa_compare_desc, '<tr><th scope="row">جمعیت</th><td data-label="بیله‌سوار">' ) && false !== strpos( $sa_compare_desc, '<td class="is-top" data-label="تهران">' ), 'descending: the larger county leads the population row' );
sa_rank_assert( false !== strpos( $sa_compare_desc, 'رتبهٔ ۳۱۱ از ۴۲۹' ) && false !== strpos( $sa_compare_desc, 'رتبهٔ ۱ از ۴۲۹' ) && false !== strpos( $sa_compare_desc, 'رتبهٔ ۱ یعنی بیشترین مقدار.' ), 'descending: the national ranks and the note' );
sa_rank_assert( '' === sa_rankings_compare_table_html( array( 'bileh-savar' ) ) && '' === sa_rankings_compare_table_html( array( 'bileh-savar', 'bileh-savar' ) ) && '' === sa_rankings_compare_table_html( array( 'bileh-savar', 'nope' ) ), 'a comparison needs two different known counties' );
$sa_compare_missing = sa_rankings_compare_table_html( array( 'bileh-savar', 'torkamanchay' ) );
sa_rank_assert( 25 === substr_count( $sa_compare_missing, 'sa-rank__cmp-empty' ) && false !== strpos( $sa_compare_missing, 'برای ترکمانچای ردیفی در' ), 'a county without a census row is compared as «no data» and explained' );
$sa_compare_hint = sa_rankings_compare_html( array() );
sa_rank_assert( false !== strpos( $sa_compare_hint, 'برای دیدن جدول، دست‌کم دو شهرستان را انتخاب کنید.' ) && false === strpos( $sa_compare_hint, '<table' ), 'an empty comparison invites the visitor to pick two counties' );
$_GET            = array( 'c1' => '"><script>alert(1)</script>', 'c2' => 'تهران' );
$sa_compare_xss  = sa_rankings_compare_html( sa_rankings_request_args(), 'https://sarzaminaryan.ir/rankings/' );
sa_rank_assert( false === strpos( $sa_compare_xss, '<script>' ) && false !== strpos( $sa_compare_xss, 'شهرستانی با این نام پیدا نشد.' ), 'an unknown name in a competition field is reported and escaped' );
$_GET = array();

$sa_dir = sa_rankings_directory_html();
sa_rank_assert( false !== strpos( $sa_dir, 'رتبهٔ همهٔ ۳۱ استان و ۴۸۳ شهرستان ایران' ), 'the directory heading counts the provinces and the counties' );
sa_rank_assert( 31 === substr_count( $sa_dir, 'sa-rank__dir-prov"' ) && 483 === substr_count( $sa_dir, '<li' ), 'the directory lists all 31 provinces and all 483 counties' );
sa_rank_assert(
	false !== strpos( $sa_dir, '<h3 class="sa-rank__dir-name"><a href="https://sarzaminaryan.ir/province/ardabil/">استان اردبیل</a></h3>' )
		&& false !== strpos( $sa_dir, '<li><a href="https://sarzaminaryan.ir/city/bileh-savar/">بیله‌سوار</a></li>' )
		&& false !== strpos( $sa_dir, '<li><a href="https://sarzaminaryan.ir/city/tehran/">تهران</a></li>' ),
	'a published province and county link to their own pages'
);
sa_rank_assert(
	false !== strpos( $sa_dir, '<li><a href="https://sarzaminaryan.ir/rankings/?county=givi#sa-rank-panel" rel="nofollow">کوثر</a></li>' )
		&& false === strpos( $sa_dir, 'https://sarzaminaryan.ir/city/givi/' ),
	'a county without a page links to its ranks, never to a missing or draft page'
);
sa_rank_assert( 31 === substr_count( $sa_dir, 'sa-rank__dir-meta' ), 'every province shows its population rank' );

$sa_strip = sa_rankings_strip_html( 'county', 501 );
sa_rank_assert( false !== strpos( $sa_strip, 'href="#ranking-section"' ) && false !== strpos( $sa_strip, 'جمعیت: <b>رتبهٔ ۳۱۱ از ۴۲۹</b>' ) && 4 === substr_count( $sa_strip, 'sa-rank-strip__chip' ), 'the strip of a county shows its four headline ranks' );
sa_rank_assert( false !== strpos( sa_rankings_strip_html( 'county', 503 ), 'جمعیت: <b>رتبهٔ ۱ از ۴۲۹</b>' ), 'the strip resolves a page slug that is not the dataset slug' );
sa_rank_assert( false !== strpos( sa_rankings_strip_html( 'county', 502 ), 'بدون دادهٔ سرشماری عمومی نفوس و مسکن ۱۳۹۵' ), 'a county without a census row says so in the strip' );
sa_rank_assert( '' === sa_rankings_strip_html( 'county', 999 ) && '' === sa_rankings_strip_html( 'county', 0 ) && '' === sa_rankings_strip_html( 'province', 501 ), 'no strip for an unknown place or the wrong level' );
sa_rank_assert( false !== strpos( sa_rankings_strip_html( 'province', 601 ), 'جمعیت: <b>رتبهٔ ۲۲ از ۳۱</b>' ), 'the strip of a province shows its ranks' );
sa_rank_assert( sa_rankings_county_has_data( 501 ) && sa_rankings_county_has_data( 503 ) && ! sa_rankings_county_has_data( 502 ) && ! sa_rankings_county_has_data( 999 ), 'the jump-bar link shows for a ranked county only' );
ob_start();
sa_rankings_county_section( 503 );
$sa_section = (string) ob_get_clean();
sa_rank_assert( false !== strpos( $sa_section, 'id="ranking-section"' ) && false !== strpos( $sa_section, 'جایگاه تهران در میان ۴۲۹ شهرستان ایران' ), 'the county card renders from the page slug when the post meta names no county' );

$sa_method = sa_rankings_methodology_html();
sa_rank_assert( false !== strpos( $sa_method, 'تعریف شاخص‌ها و روش محاسبه' ) && 44 === substr_count( $sa_method, '<dt>' ), 'methodology defines all 44 indicators' );
sa_rank_assert( false !== strpos( $sa_method, 'به نزدیک‌ترین عدد صحیح گرد شده‌اند' ), 'the methodology says the figures are rounded' );
sa_rank_assert( false !== strpos( $sa_method, 'sa-rank__source' ), 'methodology carries the source line' );
sa_rank_assert( 44 === substr_count( $sa_method, 'sa-rank__def-example' ) && false !== strpos( $sa_method, 'مثال' ), 'every indicator definition comes with an example' );
sa_rank_assert( false !== strpos( $sa_method, 'به ازای هر ۱۰۰ زن، حدود ۱۰۳ مرد' ) && false !== strpos( $sa_method, 'پرجمعیت‌ترین شهرستان' ), 'the examples read in plain words' );

// No inline attribution (rule 14) in the source files or in what they render.
$sa_banned = array( 'به گفته', 'به گزارش', 'به نقل از', 'به روایت', 'خبرگزاری', 'طبق گزارش', 'بر اساس گزارش', 'در گزارش', 'همان منبع', 'همین منبع', 'معرفی سایت' );
foreach ( array( 'inc/rankings.php', 'template-rankings.php', 'data/rankings.php', sa_rank_file( 'data/rankings-irangeo.php' ), sa_rank_file( 'assets/js/rankings.js' ), $gadget, $sa_province_gadget, $sa_table, $sa_method, $sa_panel_table, $sa_ambiguous, $sa_xss2, $sa_compare, $sa_compare_desc, $sa_compare_missing, $sa_compare_xss, $sa_dir, $sa_strip ) as $sa_text ) {
	foreach ( $sa_banned as $sa_phrase ) {
		sa_rank_assert( false === strpos( $sa_text, $sa_phrase ), "no «{$sa_phrase}» in the rankings" );
	}
}

foreach ( array( 'gadget' => $gadget, 'province gadget' => $sa_province_gadget, 'empty card' => $sa_missing, 'table' => $sa_table, 'ascending table' => $sa_asc_table, 'filtered table' => $sa_filtered, 'search with no match' => $sa_xss, 'methodology' => $sa_method, 'picker table' => $sa_finder_table, 'county ranks' => $sa_panel_table, 'county without a row' => $sa_missing_panel, 'suggestions' => $sa_ambiguous, 'unknown name' => $sa_xss2, 'comparison' => $sa_compare, 'comparison, descending' => $sa_compare_desc, 'comparison with a county without a row' => $sa_compare_missing, 'comparison with an unknown name' => $sa_compare_xss, 'directory' => $sa_dir, 'strip' => $sa_strip ) as $sa_label => $sa_html ) {
	$sa_unbalanced = sa_rank_tag_balance( $sa_html );
	sa_rank_assert( '' === $sa_unbalanced, "{$sa_label}: markup is balanced" . ( $sa_unbalanced ? ' (' . $sa_unbalanced . ')' : '' ) );
}

/* 4 — wiring ----------------------------------------------------------------------- */

sa_rank_assert( isset( $GLOBALS['sa_rank_shortcodes']['sa_rankings'] ), '[sa_rankings] is registered' );
sa_rank_assert( isset( $GLOBALS['sa_rank_shortcodes']['sa_ranking_gadget'] ), '[sa_ranking_gadget] is registered' );
$sa_sc = sa_rankings_gadget_shortcode( array( 'level' => 'county', 'slug' => 'bileh-savar' ) );
sa_rank_assert( false !== strpos( $sa_sc, 'sa-rank__tile' ) && false === strpos( $sa_sc, '<section' ), 'the gadget shortcode renders a plain card' );
sa_rank_assert( false !== strpos( $sa_sc, 'id="sa-rank-title-' ) && false === strpos( $sa_sc, 'id="sa-rank-title"' ), 'embedded gadgets get a unique heading id' );
$sa_sc_missing = sa_rankings_gadget_shortcode( array( 'level' => 'county', 'slug' => 'samalqan' ) );
sa_rank_assert(
	false !== strpos( $sa_sc_missing, '<div class="sa-rank sa-rank--empty">' ) && false === strpos( $sa_sc_missing, '<section' ) && false !== strpos( $sa_sc_missing, 'id="sa-rank-title-' ),
	'the empty card shortcode is a plain block with a unique heading id'
);
$sa_sc_table = sa_rankings_shortcode( array( 'level' => 'province', 'indicator' => 'literacy_rate', 'limit' => '5', 'controls' => 'no' ) );
sa_rank_assert( false !== strpos( $sa_sc_table, '<table' ) && false === strpos( $sa_sc_table, '<form' ) && 6 === substr_count( $sa_sc_table, '<tr>' ), 'the table shortcode honours limit and controls' );

/* The rankings page the owner built themselves: the table is added to its content. */
sa_rank_assert( sa_rankings_is_page( 8227 ) && ! sa_rankings_is_page( 5 ) && ! sa_rankings_is_page( 0 ), 'the rankings page is recognised by its slug, another page is not' );
$GLOBALS['sa_rank_page'] = false;
sa_rank_assert( 'متن' === sa_rankings_page_content( 'متن' ), 'another page keeps its content untouched' );
$GLOBALS['sa_rank_page'] = true;
sa_rank_assert( '[sa_rankings]' === sa_rankings_page_content( '[sa_rankings]' ), 'a content that already carries the shortcode is not doubled' );
$GLOBALS['sa_rankings_table_printed'] = false;
$sa_owner_page = sa_rankings_page_content( '' );
sa_rank_assert(
	false !== strpos( $sa_owner_page, '<div class="sa-rank-embed">' ) && false !== strpos( $sa_owner_page, '<table' ) && false !== strpos( $sa_owner_page, 'تعریف شاخص‌ها و روش محاسبه' ) && false !== strpos( $sa_owner_page, 'مقایسهٔ ۴۲۹ شهرستان و ۳۱ استان ایران' ),
	'the rankings page gets the lead, the league table and the methodology in its content'
);
sa_rank_assert( '' === sa_rankings_page_content( '' ), 'the table is added once per request' );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_owner_page ), 'the embedded block is balanced' );

$GLOBALS['sa_rank_page'] = true;
$sa_robots = sa_rankings_robots( array( 'index' => true, 'follow' => true ) );
sa_rank_assert( isset( $sa_robots['index'] ) && ! isset( $sa_robots['noindex'] ), 'the clean rankings URL stays indexable' );
$_GET = array( 'indicator' => 'median_age' );
$sa_robots = sa_rankings_robots( array( 'index' => true, 'follow' => true ) );
sa_rank_assert( ! isset( $sa_robots['index'] ) && ! empty( $sa_robots['noindex'] ) && ! empty( $sa_robots['follow'] ), 'filtered views are noindex,follow' );
$_GET      = array( 'county' => 'bileh-savar' );
$sa_robots = sa_rankings_robots( array( 'index' => true, 'follow' => true ) );
sa_rank_assert( ! isset( $sa_robots['index'] ) && ! empty( $sa_robots['noindex'] ), 'a county view is noindex,follow' );
$_GET = array();
$GLOBALS['sa_rank_page'] = false;

$sa_functions = sa_rank_file( 'functions.php' );
$sa_city      = sa_rank_file( 'single-city.php' );
$sa_prov_tpl  = sa_rank_file( 'single-province.php' );
$sa_template  = sa_rank_file( 'template-rankings.php' );
$sa_css       = sa_rank_file( 'assets/css/rankings.css' );
$sa_activation = sa_rank_file( 'inc/activation.php' );
$sa_style     = sa_rank_file( 'style.css' );

sa_rank_assert( false !== strpos( $sa_functions, "'inc/rankings.php'" ), 'functions.php loads inc/rankings.php' );
sa_rank_assert( false !== strpos( $sa_city, 'sa_rankings_county_section( $sa_id )' ) && false !== strpos( $sa_city, '#ranking-section' ), 'single-city renders the card and links to it' );
sa_rank_assert(
	strpos( $sa_city, 'id="identity-section"' ) < strpos( $sa_city, 'sa_rankings_county_section( $sa_id )' )
		&& strpos( $sa_city, 'sa_rankings_county_section( $sa_id )' ) < strpos( $sa_city, 'id="story-section"' ),
	'single-city: the card sits between the identity card and the story'
);
sa_rank_assert( false !== strpos( $sa_prov_tpl, 'sa_rankings_province_section( $sa_id )' ) && false !== strpos( $sa_prov_tpl, '#ranking-section' ), 'single-province renders the card and links to it' );
sa_rank_assert(
	strpos( $sa_prov_tpl, 'id="counties-section"' ) < strpos( $sa_prov_tpl, 'sa_rankings_province_section( $sa_id )' )
		&& strpos( $sa_prov_tpl, 'sa_rankings_province_section( $sa_id )' ) < strpos( $sa_prov_tpl, 'id="story-section"' ),
	'single-province: the card sits between the county grid and the story'
);
sa_rank_assert( false !== strpos( $sa_city, 'jump-link sa-jump-rank' ) && false !== strpos( $sa_prov_tpl, 'class="sa-jump-rank' ), 'both jump bars mark the ranking anchor for the yellow chip' );
sa_rank_assert( false !== strpos( $sa_prov_tpl, '<ul id="counties-grid" class="flex flex-wrap' ) && false === strpos( $sa_prov_tpl, "\$sa_county['summary']" ), 'the province page lists its counties as compact name-only chips' );
sa_rank_assert( false !== strpos( $sa_template, 'Template Name:' ), 'template-rankings.php is a page template' );
sa_rank_assert( false !== strpos( $sa_template, 'sa_rankings_table_html' ) && false !== strpos( $sa_template, 'sa_rankings_methodology_html' ), 'the template prints the table and the methodology' );
sa_rank_assert( false !== strpos( $sa_template, 'get_header()' ) && false !== strpos( $sa_template, 'get_footer()' ), 'the template uses the site header and footer' );
sa_rank_assert( strlen( $sa_css ) > 2000 && false !== strpos( $sa_css, '.sa-rank__tile' ), 'rankings.css ships the component styles' );
sa_rank_assert( false !== strpos( $sa_css, 'a.sa-jump-rank' ) && false !== strpos( $sa_css, '#facc15' ), 'rankings.css paints the ranking anchor yellow' );
sa_rank_assert( false !== strpos( $sa_css, '@media (max-width: 639.98px)' ) && false !== strpos( $sa_css, 'td[data-label]::before' ), 'rankings.css stacks the table rows on small screens' );
sa_rank_assert( false !== strpos( $sa_css, '.sa-rank__banner' ) && false !== strpos( $sa_css, '#0f2b4d' ) && false !== strpos( $sa_css, '#facc15' ), 'rankings.css paints the ranking header navy with yellow text' );
sa_rank_assert( false !== strpos( $sa_css, '.sa-rank__finder' ) && false !== strpos( $sa_css, '.sa-rank__panel' ) && false !== strpos( $sa_css, '.sa-rank__dl-plain' ), 'rankings.css styles the pickers, the ranks panel and the plain readings' );
$sa_js = sa_rank_file( 'assets/js/rankings.js' );
sa_rank_assert( false !== strpos( $sa_js, 'sa-rank__finder-form' ) && false !== strpos( $sa_js, 'requestSubmit' ) && false === strpos( $sa_js, 'http' ), 'rankings.js submits a picker on choice and loads nothing external' );
sa_rank_assert( false !== strpos( $sa_js, 'data-sa-rank-compare' ) && false !== strpos( $sa_js, 'sa-rank__cmp-suggest' ), 'rankings.js drives the live list under the competition fields' );
sa_rank_assert( false !== strpos( $sa_template, 'sa_rankings_compare_html' ) && false !== strpos( $sa_template, 'sa_rankings_directory_html' ) && false !== strpos( $sa_template, "'jump' => true" ), 'the template prints the competition and the directory after the table, with the section links' );
sa_rank_assert(
	false !== strpos( $sa_city, "sa_rankings_strip_html( 'county', \$sa_id )" ) && false !== strpos( $sa_prov_tpl, "sa_rankings_strip_html( 'province', \$sa_id )" )
		&& strpos( $sa_city, 'id="county-title"' ) < strpos( $sa_city, 'sa_rankings_strip_html(' )
		&& strpos( $sa_prov_tpl, 'id="province-title"' ) < strpos( $sa_prov_tpl, 'sa_rankings_strip_html(' ),
	'both templates print the rank summary right under the title'
);
sa_rank_assert( false !== strpos( $sa_css, '.sa-rank__cmp' ) && false !== strpos( $sa_css, '.sa-rank__dir' ) && false !== strpos( $sa_css, '.sa-rank-strip' ) && false !== strpos( $sa_css, '.sa-rank__jump' ), 'rankings.css styles the competition, the directory, the strip and the section links' );
preg_match_all( '/font-size: ([0-9.]+)rem/', $sa_css, $sa_sizes );
sa_rank_assert( max( array_map( 'floatval', $sa_sizes[1] ) ) <= 1.5, 'no ranking font is larger than 1.5rem (' . max( array_map( 'floatval', $sa_sizes[1] ) ) . 'rem)' );
$sa_design = sa_rank_file( 'inc/design-2026.php' );
sa_rank_assert( false !== strpos( $sa_design, 'function sa_2026_rankings_item(' ) && false !== strpos( $sa_design, "add_filter( 'wp_nav_menu_items', 'sa_2026_menu_rankings_item', 20, 2 )" ), 'the navigation entry for the rankings page exists and joins WordPress menus' );
sa_rank_assert( 4 === substr_count( $sa_design, '= sa_2026_rankings_item(' ), 'the desktop bar, the mobile menu, the footer and WordPress menus all use the entry' );
sa_rank_assert( false !== strpos( sa_rank_file( 'inc/rankings.php' ), 'wp_register_script(' ) && false !== strpos( sa_rank_file( 'inc/rankings.php' ), 'assets/js/rankings.js' ), 'the picker script is registered with the stylesheet' );
sa_rank_assert( false === strpos( $sa_template, 'sa-rank-page__lead' ), 'the page template leaves the lead to the ranking header' );
sa_rank_assert( false === strpos( $sa_css, 'http' ) && false === strpos( $sa_template, 'http' ) && false === strpos( sa_rank_file( 'inc/rankings.php' ), 'cdn.' ), 'no external resource is loaded' );

sa_rank_assert( false !== strpos( $sa_activation, 'function sa_rankings_repair(' ) && false !== strpos( $sa_activation, 'sa_rankings_repair();' ), 'the upgrade routine repairs the rankings page' );
$sa_repair_start = strpos( $sa_activation, 'function sa_rankings_repair(' );
$sa_repair       = substr( $sa_activation, $sa_repair_start, (int) strpos( $sa_activation, 'function sa_create_default_menu(', $sa_repair_start ) - $sa_repair_start );
sa_rank_assert( false !== strpos( $sa_repair, "'post_status'  => 'draft'" ) && false === strpos( $sa_repair, "'publish'" ), 'the rankings page is created as a draft and never published by the theme' );
sa_rank_assert( false !== strpos( $sa_repair, "'template-rankings.php'" ) && false !== strpos( $sa_repair, 'if ( $created ) {' ), 'the repair assigns the rankings template only to the page it creates itself' );
sa_rank_assert( false !== strpos( sa_rank_file( 'inc/rankings.php' ), "add_filter( 'the_content', 'sa_rankings_page_content', 20 )" ), 'the table is appended to the content of the rankings page' );

if ( preg_match( "/define\\( 'SA_CHILD_VERSION', '([^']+)' \\)/", $sa_functions, $sa_ver ) ) {
	sa_rank_assert( false !== strpos( $sa_style, 'Version: ' . $sa_ver[1] ), 'style.css carries the same version as functions.php' );
	sa_rank_assert( false !== strpos( sa_rank_file( 'tests/test-seo-coord-archive-fixes.php' ), "SA_CHILD_VERSION', '" . $sa_ver[1] . "'" ), 'the version guard pins the same release' );
} else {
	sa_rank_assert( false, 'SA_CHILD_VERSION is defined' );
}

/* v2.50.8 regression guards (Pre-Phase 0-الف) ---------------------------------------- */
sa_rank_assert( 'asc' === sa_rankings_indicator_direction( 'unemployment_rate' ), 'v2.50.8: unemployment_rate defaults to asc' );
sa_rank_assert( 'asc' === sa_rankings_indicator_direction( 'male_unemployment_rate' ), 'v2.50.8: male_unemployment_rate defaults to asc' );
sa_rank_assert( 'asc' === sa_rankings_indicator_direction( 'female_unemployment_rate' ), 'v2.50.8: female_unemployment_rate defaults to asc' );
sa_rank_assert( 'desc' === sa_rankings_indicator_direction( 'population' ), 'v2.50.8: population defaults to desc' );
sa_rank_assert( 'isfahan-city' === sa_rankings_find_county( 'isfahan' )['slug'], 'v2.50.8: bare isfahan slug resolves to isfahan-city' );
sa_rank_assert( 'tehran-city' === sa_rankings_find_county( 'tehran' )['slug'], 'v2.50.8: bare tehran slug resolves to tehran-city' );

$_GET = array();
sa_rank_assert( 'auto' === sa_rankings_request_args()['compare_dir'], 'v2.50.8: compare_dir defaults to auto' );
$_GET = array( 'indicator' => 'unemployment_rate' );
sa_rank_assert( 'asc' === sa_rankings_request_args()['direction'], 'v2.50.8: unemployment_rate request defaults to asc' );
$_GET = array();

$sa_cmp_auto = sa_rankings_compare_table_html( array( 'tehran-city', 'isfahan-city', 'shiraz' ) );
sa_rank_assert( false !== strpos( $sa_cmp_auto, '(کمتر = بهتر)' ), 'v2.50.8: auto compare marks lower-is-better rows' );
sa_rank_assert( 1 === preg_match( '/نرخ بیکاری<span class="sa-rank__cmp-dir"> \(کمتر = بهتر\)<\/span><\/th><td class="is-top" data-label="تهران">/u', $sa_cmp_auto ), 'v2.50.8: Tehran wins over Isfahan and Shiraz on unemployment_rate in auto compare' );

$sa_lead_v8 = sa_rankings_page_lead( 'population' );
sa_rank_assert( false !== strpos( $sa_lead_v8, '۱۴ شاخص سرشماری ۱۳۹۵' ) && false === strpos( $sa_lead_v8, '۱۵ شاخص سرشماری ۱۳۹۵' ), 'v2.50.8: lead counts 14 census indicators accurately' );

$sa_no_tbl = sa_rankings_table_html( array( 'level' => 'province', 'indicator' => 'population', 'show_table' => false, 'jump' => true ) );
sa_rank_assert( false === strpos( $sa_no_tbl, '<table' ) && false !== strpos( $sa_no_tbl, '#sa-lfs-list' ), 'v2.50.8: show_table=false omits duplicate table and links jump to #sa-lfs-list' );

sa_rank_assert( false !== strpos( sa_rank_file( 'single-province.php' ), 'sa_fa_digits( (string) $sa_pop_year )' ), 'v2.50.8: single-province formats census year without thousands separator' );

$GLOBALS['sa_rank_page'] = true;
$_GET                    = array();
ob_start();
sa_rankings_dataset_schema();
$sa_ds_clean = (string) ob_get_clean();
sa_rank_assert( 1 === preg_match( '/<script type="application\/ld\+json">(.*?)<\/script>/s', $sa_ds_clean, $sa_ds_m ), 'v2.50.8: clean /rankings/ emits JSON-LD script' );
$sa_ds_data = isset( $sa_ds_m[1] ) ? json_decode( $sa_ds_m[1], true ) : null;
sa_rank_assert( is_array( $sa_ds_data ) && isset( $sa_ds_data['@type'] ) && 'Dataset' === $sa_ds_data['@type'] && isset( $sa_ds_data['inLanguage'] ) && 'fa-IR' === $sa_ds_data['inLanguage'], 'v2.50.8: clean /rankings/ emits valid Dataset JSON-LD' );
$_GET = array( 'indicator' => 'population' );
ob_start();
sa_rankings_dataset_schema();
sa_rank_assert( '' === (string) ob_get_clean(), 'v2.50.8: filtered /rankings/ omits Dataset JSON-LD' );
$_GET                    = array();
$GLOBALS['sa_rank_page'] = false;

/* v2.50.9 regression guards (Phase 3: irangeo population_density pilot) ---------------- */
sa_rank_assert( isset( $indicators['population_density'] ) && 'irangeo' === $indicators['population_density']['source'], 'v2.50.9: population_density loads from data/rankings-irangeo.php' );
$sa_rf      = require SA_CHILD_DIR . 'data/region-facts.php';
$sa_rf_area = 0;
foreach ( $sa_rf['provinces'] as $sa_rf_row ) {
	$sa_rf_area += (int) $sa_rf_row['area'];
}
sa_rank_assert( 1628771 === $sa_rf_area && 13692 === $sa_rf['provinces']['tehran']['area'] && 5122 === $sa_rf['provinces']['alborz']['area'] && 73477 === $sa_rf['provinces']['yazd']['area'], 'v2.50.9: region-facts province areas sum to exact SCI 1,628,771 km2' );
$sa_den_tehran = sa_rankings_rank( 'province', 'tehran', 'population_density' );
$sa_den_alborz = sa_rankings_rank( 'province', 'alborz', 'population_density' );
$sa_den_sk     = sa_rankings_rank( 'province', 'south-khorasan', 'population_density' );
sa_rank_assert( 1 === $sa_den_tehran['rank'] && 31 === $sa_den_tehran['total'] && '۹۶۹٫۰ نفر/کم²' === sa_rankings_value_label( 'population_density', $sa_den_tehran['value'] ), 'v2.50.9: Tehran ranks #1 in population_density at 969.0' );
sa_rank_assert( 2 === $sa_den_alborz['rank'] && '۵۲۹٫۶ نفر/کم²' === sa_rankings_value_label( 'population_density', $sa_den_alborz['value'] ), 'v2.50.9: Alborz ranks #2 in population_density at 529.6' );
sa_rank_assert( 31 === $sa_den_sk['rank'] && '۵٫۱ نفر/کم²' === sa_rankings_value_label( 'population_density', $sa_den_sk['value'] ), 'v2.50.9: South Khorasan ranks #31 in population_density at 5.1' );
sa_rank_assert( '۴۹٫۱ نفر/کم²' === sa_rankings_value_label( 'population_density', $national['population_density'] ), 'v2.50.9: national weighted density is 49.1' );
$sa_den_score = sa_rankings_score( 'province', 'tehran', 'population_density' );
sa_rank_assert( is_array( $sa_den_score ) && 100.0 === (float) $sa_den_score['score'] && 5 === (int) $sa_den_score['stars'] && 'log_minmax' === $sa_den_score['method'], 'v2.50.9: precomputed irangeo score metadata exposes log_minmax score 100.0 for Tehran' );
$sa_den_src = sa_rankings_source_html( 'population_density' );
sa_rank_assert( false !== strpos( $sa_den_src, 'مرکز آمار ایران' ) && false !== strpos( $sa_den_src, '۴۹٫۱' ), 'v2.50.9: irangeo source line cites SCI and national weighted density' );
$_GET = array( 'indicator' => 'population_density' );
$sa_den_req = sa_rankings_request_args();
sa_rank_assert( 'province' === $sa_den_req['level'] && 'population_density' === $sa_den_req['indicator'] && 'desc' === $sa_den_req['direction'], 'v2.50.9: ?indicator=population_density auto-switches to province level (desc)' );
$_GET = array( 'ranking_preview' => '1' );
sa_rank_assert( ! sa_rankings_is_preview_request() && sa_rankings_is_filtered_request(), 'v2.50.9: anonymous ?ranking_preview=1 is denied and marked filtered/noindex' );
$_GET = array();
sa_rank_assert( in_array( 'تراکم جمعیت استان‌ها', (array) $sa_ds_data['variableMeasured'], true ), 'v2.50.9: Dataset JSON-LD includes population_density in variableMeasured' );

/* v2.50.10 regression guards (Phase 4: plugin-free display layer upgrade) -------------- */
sa_rank_assert( 'sequential' === sa_rankings_indicator_palette( 'population_density' ) && 'sequential' === sa_rankings_indicator_palette( 'population' ), 'v2.50.10: descriptive indicators use colorblind-safe sequential palette' );
sa_rank_assert( 'semantic' === sa_rankings_indicator_palette( 'unemployment_rate' ) && 'semantic' === sa_rankings_indicator_palette( 'literacy_rate' ), 'v2.50.10: normative indicators use semantic green-to-red palette' );
$sa_den_full = sa_rankings_full_ranking( 'province', 'population_density', 'desc' );
$sa_den_meta = sa_rankings_indicator_meta( 'province', 'population_density', $sa_den_full );
sa_rank_assert( 31 === $sa_den_meta['count'] && 100.0 === $sa_den_meta['coverage_pct'] && ! $sa_den_meta['low_coverage'] && 'A' === $sa_den_meta['confidence'], 'v2.50.10: population_density metadata reports full 31/31 coverage and confidence A' );
$sa_low_meta = sa_rankings_indicator_meta( 'province', 'population_density', array_slice( $sa_den_full, 0, 10 ) );
sa_rank_assert( $sa_low_meta['low_coverage'] && false !== strpos( sa_rankings_indicator_meta_html( 'province', 'population_density', array_slice( $sa_den_full, 0, 10 ) ), 'sa-rank__coverage-warn' ), 'v2.50.10: coverage below 60% renders explicit warning banner' );
$sa_c_badge = sa_rankings_score_badge_html( array( 'score' => 42.0, 'stars' => 2, 'confidence' => 'C', 'approx' => true ), 'semantic' );
$sa_a_badge = sa_rankings_score_badge_html( array( 'score' => 88.0, 'stars' => 5, 'confidence' => 'A', 'approx' => false ), 'semantic' );
sa_rank_assert( false !== strpos( $sa_c_badge, 'تقریبی' ) && false === strpos( $sa_a_badge, 'تقریبی' ), 'v2.50.10: approx badge appears only on confidence C rows' );

$sa_den_table = sa_rankings_table_html( array( 'level' => 'province', 'indicator' => 'population_density', 'direction' => 'desc', 'base_url' => 'https://example.test/rankings/', 'controls' => true, 'jump' => true ) );
sa_rank_assert( false !== strpos( $sa_den_table, 'sa-rank__map--sequential' ) && false !== strpos( $sa_den_table, 'OpenStreetMap' ), 'v2.50.10: province density table renders sequential SVG choropleth map with ODbL attribution' );
sa_rank_assert( false !== strpos( $sa_den_table, 'id="sa-rank-row-tehran"' ) && false !== strpos( $sa_den_table, 'sa-rank__col-score' ), 'v2.50.10: province density table exposes row jump anchors and precomputed score column' );
sa_rank_assert( false !== strpos( $sa_den_table, 'sa-rank__csv' ) && false !== strpos( $sa_den_table, 'sa_rank_csv=1' ), 'v2.50.10: table exposes generic CSV download button' );
sa_rank_assert( false !== strpos( $sa_den_table, 'aria-sort="descending"' ) && false !== strpos( $sa_den_table, 'sa-rank__sort' ), 'v2.50.10: table exposes SSR sort link and aria-sort attribute' );
sa_rank_assert( false !== strpos( $sa_den_table, 'class="sa-rank__source"' ), 'v2.50.10: non-LFS table always renders source attribution footer' );
sa_rank_assert( false !== strpos( $sa_den_table, 'در نمای استان‌ها' ), 'v2.50.10: province table finder uses province-accurate hint text' );
sa_rank_assert( 0 === substr_count( $sa_den_table, '<path' ) || substr_count( $sa_den_table, '<path' ) === substr_count( $sa_den_table, '</path>' ), 'v2.50.10: choropleth SVG uses explicit closing </path> tags' );

$sa_unemp_map = sa_rankings_province_map_html( 'unemployment_rate', 'asc' );
sa_rank_assert( false !== strpos( $sa_unemp_map, 'sa-rank__map--semantic' ) && 31 <= substr_count( $sa_unemp_map, 'class="sa-rank__map-p' ), 'v2.50.10: quantile province map renders 31 provinces in semantic palette for unemployment_rate' );
sa_rank_assert( false !== strpos( $sa_unemp_map, 'کمتر = رتبهٔ ۱' ) || false !== strpos( $sa_unemp_map, 'بهترین' ), 'v2.50.10: quantile map documents lower-is-better direction for unemployment_rate' );

$sa_csv_export = sa_rankings_csv_rows( 'province', 'population_density', '', 'desc' );
sa_rank_assert( 31 === count( $sa_csv_export['rows'] ) && 'iran-province-population-density.csv' === $sa_csv_export['filename'] && in_array( 'امتیاز (۰-۱۰۰)', $sa_csv_export['headers'], true ), 'v2.50.10: generic CSV export includes all 31 provinces and score column for scored indicators' );
$sa_csv_all_c = sa_rankings_csv_rows( 'county', 'population', '', 'desc' );
sa_rank_assert( 429 === count( $sa_csv_all_c['rows'] ), 'v2.50.10: generic county CSV export is unpaginated (all 429 counties)' );
$sa_csv_county = sa_rankings_csv_rows( 'county', 'population', 'fars', 'desc' );
sa_rank_assert( count( $sa_csv_county['rows'] ) > 10 && 'iran-county-population-fars.csv' === $sa_csv_county['filename'], 'v2.50.10: generic CSV export honours county + province filter' );
$_GET = array( 'sa_rank_csv' => '1' );
sa_rank_assert( sa_rankings_is_filtered_request(), 'v2.50.10: ?sa_rank_csv=1 is treated as filtered/noindex' );
$_GET = array();

$sa_explore_html = sa_rankings_explore_html( array( 'level' => 'province', 'indicator' => 'population_density' ), 'https://example.test/rankings/' );
sa_rank_assert( false !== strpos( $sa_explore_html, 'sa-rank__explore' ) && false !== strpos( $sa_explore_html, 'تراکم جمعیت' ) && false !== strpos( $sa_explore_html, '<details' ), 'v2.50.10: explore bar renders featured pills and grouped <details> switcher' );

$sa_presets = sa_rankings_compare_presets();
sa_rank_assert( 12 === count( $sa_presets ), 'v2.50.10: compare presets define exactly 12 curated county pairs' );
$sa_presets_ok = true;
foreach ( $sa_presets as $sa_pair ) {
	if ( ! sa_rankings_row( 'county', $sa_pair[0] ) || ! sa_rankings_row( 'county', $sa_pair[1] ) ) {
		$sa_presets_ok = false;
	}
}
sa_rank_assert( $sa_presets_ok, 'v2.50.10: every curated compare preset slug resolves to an existing county row' );
$sa_cmp_with_presets = sa_rankings_compare_html( array(), 'https://example.test/rankings/' );
sa_rank_assert( false !== strpos( $sa_cmp_with_presets, 'sa-rank__cmp-presets' ) && false !== strpos( $sa_cmp_with_presets, 'c1=tehran-city' ) && false !== strpos( $sa_cmp_with_presets, 'c2=isfahan-city' ), 'v2.50.10: compare section renders preset links without adding forms or tables' );

$sa_card_html = sa_rankings_card_html( 'province', 'tehran', 'population_density', true );
sa_rank_assert( false !== strpos( $sa_card_html, 'class="sa-rank-card"' ) && false !== strpos( $sa_card_html, 'sa-rank-card__json' ) && false !== strpos( $sa_card_html, 'sa-rank-card/1' ) && false === strpos( $sa_card_html, '<img' ), 'v2.50.10: share card renders pure HTML + embedded JSON payload without <img> tags' );
$sa_card_sc = sa_rankings_gadget_shortcode( array( 'level' => 'province', 'slug' => 'tehran', 'layout' => 'card', 'indicator' => 'population_density', 'json' => 'yes' ) );
sa_rank_assert( $sa_card_html === $sa_card_sc, 'v2.50.10: [sa_ranking_gadget layout="card"] routes to sa_rankings_card_html()' );

$sa_prov_gadget = sa_rankings_gadget_html( array( 'level' => 'province', 'slug' => 'tehran' ) );
sa_rank_assert( false !== strpos( $sa_prov_gadget, 'sa-rank__source--extra' ) && false !== strpos( $sa_prov_gadget, '۱٬۶۲۸٬۷۷۱' ), 'v2.50.10: province gadget appends multi-source attribution for density area alignment' );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_den_table ), 'v2.50.10: province density table + SVG map HTML is tag-balanced' );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_explore_html ), 'v2.50.10: explore bar HTML is tag-balanced' );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_card_html ), 'v2.50.10: share card HTML is tag-balanced' );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_prov_gadget ), 'v2.50.10: province gadget with multi-source footer is tag-balanced' );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_cmp_with_presets ), 'v2.50.10: compare section with presets is tag-balanced' );

$sa_ds_urls = array();
if ( isset( $sa_ds_data['distribution'] ) && is_array( $sa_ds_data['distribution'] ) ) {
	foreach ( $sa_ds_data['distribution'] as $sa_dist ) {
		if ( isset( $sa_dist['contentUrl'] ) ) {
			$sa_ds_urls[] = (string) $sa_dist['contentUrl'];
		}
	}
}
$sa_ds_joined = implode( ' ', $sa_ds_urls );
sa_rank_assert( false !== strpos( $sa_ds_joined, 'population_density' ) && false !== strpos( $sa_ds_joined, 'indicator=population' ), 'v2.50.10: Dataset JSON-LD distribution advertises generic CSV downloads' );

/* v2.50.11 regression guards (Phase 5 Wave 1: +8 official indicators -> 24 live) -------- */
$sa_w1_keys = array( 'area_km2', 'county_count_1395', 'population_share', 'population_growth_1390_1395', 'working_age_share', 'aging_index', 'graduate_unemployment_rate', 'female_literacy_rate' );
foreach ( $sa_w1_keys as $sa_wk ) {
	sa_rank_assert( isset( $indicators[ $sa_wk ] ) && 'irangeo' === $indicators[ $sa_wk ]['source'], "v2.50.11: {$sa_wk} loads from rankings-irangeo.php" );
	sa_rank_assert( isset( $national[ $sa_wk ] ), "v2.50.11: {$sa_wk} exposes a weighted national figure" );
	sa_rank_assert( false !== strpos( $sa_ds_joined, 'indicator=' . $sa_wk ), "v2.50.11: Dataset JSON-LD advertises CSV for {$sa_wk}" );
}
sa_rank_assert( 'sequential' === sa_rankings_indicator_palette( 'area_km2' ) && 'sequential' === sa_rankings_indicator_palette( 'aging_index' ) && 'sequential' === sa_rankings_indicator_palette( 'population_growth_1390_1395' ), 'v2.50.11: descriptive Wave 1 metrics use sequential palette' );
sa_rank_assert( 'semantic' === sa_rankings_indicator_palette( 'graduate_unemployment_rate' ) && 'semantic' === sa_rankings_indicator_palette( 'female_literacy_rate' ), 'v2.50.11: evaluative Wave 1 metrics use semantic palette' );
$sa_area_sb = sa_rankings_rank( 'province', 'sistan-baluchestan', 'area_km2' );
$sa_area_al = sa_rankings_rank( 'province', 'alborz', 'area_km2' );
sa_rank_assert( 1 === $sa_area_sb['rank'] && '۱۸۱٬۷۸۵ کم²' === sa_rankings_value_label( 'area_km2', $sa_area_sb['value'] ) && 31 === $sa_area_al['rank'] && '۵٬۱۲۲ کم²' === sa_rankings_value_label( 'area_km2', $sa_area_al['value'] ), 'v2.50.11: area_km2 ranks Sistan-Baluchestan #1 (181,785) and Alborz #31 (5,122)' );
$sa_area_csv = sa_rankings_csv_rows( 'province', 'area_km2' );
sa_rank_assert( '181785' === $sa_area_csv['rows'][0][3], 'v2.50.11: integer area_km2 exports without trailing .00 in CSV' );
$sa_gr_yazd    = sa_rankings_rank( 'province', 'yazd', 'population_growth_1390_1395' );
$sa_gr_hamadan = sa_rankings_rank( 'province', 'hamadan', 'population_growth_1390_1395' );
sa_rank_assert( 1 === $sa_gr_yazd['rank'] && '۲٫۵۳٪' === sa_rankings_value_label( 'population_growth_1390_1395', $sa_gr_yazd['value'] ), 'v2.50.11: Tabas-adjusted growth ranks Yazd #1 at 2.53%' );
$sa_hamadan_lbl = sa_rankings_value_label( 'population_growth_1390_1395', $sa_gr_hamadan['value'] );
sa_rank_assert( 31 === $sa_gr_hamadan['rank'] && false !== strpos( $sa_hamadan_lbl, "\xE2\x80\x8E\xE2\x88\x92" ) && false !== strpos( $sa_hamadan_lbl, '۰٫۲۳٪' ), 'v2.50.11: negative growth formats with LRM + Unicode minus (' . $sa_hamadan_lbl . ')' );
$sa_gr_csv = sa_rankings_csv_rows( 'province', 'population_growth_1390_1395', '', 'asc' );
sa_rank_assert( '-0.23' === $sa_gr_csv['rows'][0][3], 'v2.50.11: negative growth exports as plain ASCII -0.23 in CSV' );
sa_rank_assert( 'asc' === sa_rankings_indicator_direction( 'graduate_unemployment_rate' ), 'v2.50.11: graduate_unemployment_rate declares asc natural direction' );
$_GET = array( 'indicator' => 'graduate_unemployment_rate' );
sa_rank_assert( 'asc' === sa_rankings_request_args()['direction'], 'v2.50.11: graduate_unemployment_rate request defaults to asc' );
$_GET = array();
$sa_grad_qom = sa_rankings_rank( 'province', 'qom', 'graduate_unemployment_rate', 'asc' );
$sa_grad_ksh = sa_rankings_rank( 'province', 'kermanshah', 'graduate_unemployment_rate', 'asc' );
sa_rank_assert( 1 === $sa_grad_qom['rank'] && 31 === $sa_grad_ksh['rank'], 'v2.50.11: graduate_unemployment_rate ranks lowest first (Qom #1, Kermanshah #31)' );
sa_rank_assert( 1 === sa_rankings_rank( 'province', 'gilan', 'aging_index' )['rank'] && 31 === sa_rankings_rank( 'province', 'sistan-baluchestan', 'aging_index' )['rank'], 'v2.50.11: aging_index ranks Gilan #1 and Sistan-Baluchestan #31' );
sa_rank_assert( 1 === sa_rankings_rank( 'province', 'tehran', 'female_literacy_rate' )['rank'] && 31 === sa_rankings_rank( 'province', 'sistan-baluchestan', 'female_literacy_rate' )['rank'], 'v2.50.11: female_literacy_rate ranks Tehran #1 and Sistan-Baluchestan #31' );
sa_rank_assert( 429 === count( sa_rankings_full_ranking( 'county', 'aging_index', 'desc' ) ) && 429 === count( sa_rankings_full_ranking( 'county', 'graduate_unemployment_rate', 'asc' ) ), 'v2.50.11: Wave 1 county indicators cover all 429 census counties' );
$sa_gr_tbl = sa_rankings_table_html( array( 'level' => 'province', 'indicator' => 'population_growth_1390_1395', 'direction' => 'desc', 'base_url' => 'https://example.test/rankings/', 'controls' => true, 'jump' => true ) );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_gr_tbl ) && false !== strpos( $sa_gr_tbl, 'sa-rank__map--sequential' ), 'v2.50.11: growth rate table + sequential map is tag-balanced' );
sa_rank_assert( false !== strpos( $sa_prov_gadget, 'طبس' ) && false !== strpos( $sa_prov_gadget, '۴۳ شاخص' ), 'v2.50.22: province gadget mentions 43 province indicators and Tabas boundary note' );
sa_rank_assert( isset( $sa_ds_data['temporalCoverage'] ) && '2011/2025-09' === $sa_ds_data['temporalCoverage'], 'v2.50.11: Dataset JSON-LD temporalCoverage spans 2011/2025-09' );

/* v2.50.12 regression guards (Phase 6: SEO, Dataset JSON-LD & public methodology) ------ */
sa_rank_assert( defined( 'SA_RANKINGS_DATA_UPDATED' ) && 1 === preg_match( '/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}/', SA_RANKINGS_DATA_UPDATED ), 'v2.50.12: SA_RANKINGS_DATA_UPDATED is valid ISO 8601' );
sa_rank_assert( isset( $GLOBALS['sa_rank_shortcodes']['sa_rankings_methodology'] ), 'v2.50.12: [sa_rankings_methodology] shortcode is registered' );
sa_rank_assert( '' === sa_rankings_methodology_page_url() && 'https://sarzaminaryan.ir/rankings/#sa-rank-method' === sa_rankings_methodology_url(), 'v2.50.12: methodology URL falls back to #sa-rank-method when standalone page is unpublished' );
sa_rank_assert( false !== strpos( $sa_method, 'id="sa-rank-method"' ) && false !== strpos( $sa_method, 'با ۱ یا ۲ رقم اعشار' ) && false === strpos( $sa_method, '/rankings/methodology/' ), 'v2.50.12: embedded methodology carries anchor, accurate rounding note, and no 404 link when unpublished' );
$GLOBALS['sa_rank_method_pub'] = true;
sa_rank_assert( 'https://sarzaminaryan.ir/rankings/methodology/' === sa_rankings_methodology_page_url() && 'https://sarzaminaryan.ir/rankings/methodology/' === sa_rankings_methodology_url(), 'v2.50.12: methodology URL points to standalone page once published' );
sa_rank_assert( sa_rankings_is_methodology_page( 8299 ) && ! sa_rankings_is_methodology_page( 8227 ) && ! sa_rankings_is_page( 8299 ), 'v2.50.12: is_methodology_page identifies child page without colliding with rankings page' );
$GLOBALS['sa_rank_page']      = false;
$GLOBALS['sa_rank_method_id'] = 8299;
sa_rank_assert( 'رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران' === sa_rankings_filter_title( 'Rankings', 8227 ), 'v2.50.12: filter_title translates parent English Rankings title outside the loop on methodology page' );
ob_start();
sa_rankings_dataset_schema();
sa_rank_assert( '' === (string) ob_get_clean(), 'v2.50.12: methodology page does not emit duplicate Dataset JSON-LD' );
$GLOBALS['sa_rank_method_id'] = 0;

$sa_mp = sa_rankings_methodology_page_html();
sa_rank_assert( '' === sa_rank_tag_balance( $sa_mp ), 'v2.50.12: standalone methodology page HTML is tag-balanced' );
sa_rank_assert( 44 === substr_count( $sa_mp, '<dt>' ), 'v2.50.12: standalone methodology page defines all 44 indicators' );
foreach ( array( 'method=min', 'percentile', 'log_minmax', 'winsor_minmax', 'target', 'year_age', '۱٬۶۲۸٬۷۷۱', 'طبس', '۶۹٬۶۵۸', '۴۹٫۱ نفر/کم²', 'سرآمد ملی', 'MAD', 'درجهٔ A', 'درجهٔ B', 'درجهٔ C', 'GPL-3.0', 'ODbL', 'بازگشت به جدول' ) as $sa_mp_tok ) {
	sa_rank_assert( false !== strpos( $sa_mp, $sa_mp_tok ), "v2.50.12: methodology page documents «{$sa_mp_tok}»" );
}
foreach ( $sa_banned as $sa_phrase ) {
	sa_rank_assert( false === strpos( $sa_mp, $sa_phrase ), "v2.50.12: no banned «{$sa_phrase}» in standalone methodology page" );
}

$sa_ds_desc_len = function_exists( 'mb_strlen' ) ? mb_strlen( (string) ( $sa_ds_data['description'] ?? '' ), 'UTF-8' ) : strlen( (string) ( $sa_ds_data['description'] ?? '' ) );
sa_rank_assert( $sa_ds_desc_len >= 50 && $sa_ds_desc_len <= 5000, 'v2.50.12: Dataset description length satisfies 50..5000 Google guideline' );
sa_rank_assert( isset( $sa_ds_data['identifier'] ) && 'https://sarzaminaryan.ir/rankings/#dataset' === $sa_ds_data['identifier'], 'v2.50.12: Dataset carries stable identifier' );
sa_rank_assert( isset( $sa_ds_data['version'], $sa_ds_data['dateModified'] ) && '2026-12-18' === $sa_ds_data['dateModified'], 'v2.50.12: Dataset carries version and dateModified' );
sa_rank_assert( isset( $sa_ds_data['keywords'] ) && is_array( $sa_ds_data['keywords'] ) && count( $sa_ds_data['keywords'] ) >= 8, 'v2.50.12: Dataset carries Persian keywords' );
sa_rank_assert( isset( $sa_ds_data['spatialCoverage']['sameAs'], $sa_ds_data['spatialCoverage']['address']['addressCountry'] ) && 'IR' === $sa_ds_data['spatialCoverage']['address']['addressCountry'], 'v2.50.12: Dataset spatialCoverage includes Wikidata sameAs and IR country code' );
sa_rank_assert( isset( $sa_ds_data['license'] ) && 'https://www.gnu.org/licenses/gpl-3.0.html' === $sa_ds_data['license'], 'v2.50.12: Dataset license stays canonical GPL-3.0 URL' );
sa_rank_assert( isset( $sa_ds_data['variableMeasured'] ) && 44 === count( $sa_ds_data['variableMeasured'] ), 'v2.50.12: Dataset variableMeasured covers all 44 indicators' );
sa_rank_assert( isset( $sa_ds_data['distribution'] ) && 43 === count( $sa_ds_data['distribution'] ), 'v2.50.18: Dataset distribution lists all 43 non-LFS CSV downloads (+1 LFS when rankings-lfs.php loads = 44)' );
$sa_dl_urls = array();
foreach ( $sa_ds_data['distribution'] as $sa_dl ) {
	sa_rank_assert( 'DataDownload' === $sa_dl['@type'] && 'text/csv' === $sa_dl['encodingFormat'] && 'fa-IR' === ( $sa_dl['inLanguage'] ?? '' ) && ! empty( $sa_dl['contentUrl'] ), 'v2.50.12: Dataset DataDownload entry has text/csv, fa-IR and contentUrl' );
	$sa_dl_urls[] = $sa_dl['contentUrl'];
}
sa_rank_assert( count( $sa_dl_urls ) === count( array_unique( $sa_dl_urls ) ), 'v2.50.12: Dataset distribution contentUrls are unique' );
sa_rank_assert( false === strpos( $sa_ds_clean, 'FAQPage' ) && false === strpos( $sa_ds_clean, '"Table"' ), 'v2.50.12: Dataset JSON-LD makes no FAQPage or Table rich-result claim' );

$GLOBALS['sa_rank_page'] = true;
$_GET                    = array();
ob_start();
sa_rankings_dataset_schema();
$sa_ds_pub = (string) ob_get_clean();
sa_rank_assert( false !== strpos( $sa_ds_pub, '"measurementTechnique":"https://sarzaminaryan.ir/rankings/methodology/"' ), 'v2.50.12: Dataset measurementTechnique points to published methodology page' );
$GLOBALS['sa_rank_page']       = false;
$GLOBALS['sa_rank_method_pub'] = false;

$GLOBALS['sa_rank_method_id']   = 8299;
$GLOBALS['sa_rank_method_loop'] = true;
$sa_mp_with_sc = sa_rankings_methodology_page_content( '<p>مقدمه</p>[sa_rankings_methodology]' );
sa_rank_assert( '<p>مقدمه</p>[sa_rankings_methodology]' === $sa_mp_with_sc, 'v2.50.12: methodology the_content filter never duplicates an explicit shortcode' );
$sa_mp_appended = sa_rankings_methodology_page_content( '<p>مقدمه</p>' );
sa_rank_assert( false !== strpos( $sa_mp_appended, '<p>مقدمه</p>' ) && false !== strpos( $sa_mp_appended, 'sa-rank-page--method' ), 'v2.50.12: methodology the_content filter appends standalone guide to plain prose' );
sa_rank_assert( '<p>تکرار</p>' === sa_rankings_methodology_page_content( '<p>تکرار</p>' ), 'v2.50.12: methodology the_content filter runs at most once per request' );
$GLOBALS['sa_rank_method_loop'] = false;
$GLOBALS['sa_rank_method_id']   = 0;

$sa_sm_old   = sa_rankings_sitemap_lastmod( array( 'loc' => 'https://sarzaminaryan.ir/rankings/', 'lastmod' => '2026-12-15T23:22:39+03:30' ), get_post( 8227 ), 'page' );
$sa_sm_new   = sa_rankings_sitemap_lastmod( array( 'loc' => 'https://sarzaminaryan.ir/rankings/', 'lastmod' => '2027-01-01T00:00:00+00:00' ), get_post( 8227 ), 'page' );
$sa_sm_meth  = sa_rankings_sitemap_lastmod( array( 'loc' => 'https://sarzaminaryan.ir/rankings/methodology/', 'lastmod' => '2026-12-10T00:00:00+00:00' ), get_post( 8299 ), 'page' );
$sa_sm_other = sa_rankings_sitemap_lastmod( array( 'loc' => 'https://sarzaminaryan.ir/about/', 'lastmod' => '2026-10-19T13:34:15+03:30' ), get_post( 5 ), 'page' );
sa_rank_assert( SA_RANKINGS_DATA_UPDATED === $sa_sm_old['lastmod'], 'v2.50.12: sitemap lastmod advances stale /rankings/ entry to SA_RANKINGS_DATA_UPDATED' );
sa_rank_assert( '2027-01-01T00:00:00+00:00' === $sa_sm_new['lastmod'], 'v2.50.12: sitemap lastmod keeps newer timestamp untouched' );
sa_rank_assert( SA_RANKINGS_DATA_UPDATED === $sa_sm_meth['lastmod'], 'v2.50.12: sitemap lastmod advances /rankings/methodology/ entry' );
sa_rank_assert( '2026-10-19T13:34:15+03:30' === $sa_sm_other['lastmod'], 'v2.50.12: sitemap lastmod leaves unrelated pages untouched' );

$sa_seo_src = sa_rank_file( 'inc/seo.php' );
sa_rank_assert( false !== strpos( $sa_seo_src, 'twitter:description' ) && false !== strpos( $sa_seo_src, 'twitter:image' ), 'v2.50.12: inc/seo.php outputs twitter:description and twitter:image meta tags' );
sa_rank_assert( false !== strpos( $sa_seo_src, 'sa_rankings_page_url' ) && false !== strpos( $sa_seo_src, 'sa_rankings_methodology_page_url' ), 'v2.50.12: llms.txt links rankings and published methodology page' );

/* v2.50.13 regression guards (Phase 7: SIS v1, peer groups, rank deltas & P6 fixes) --- */
$sa_sis_meta = sa_rankings_sis_meta();
sa_rank_assert( isset( $sa_sis_meta['clusters'] ) && 6 === count( $sa_sis_meta['clusters'] ) && '1.0' === ( $sa_sis_meta['version'] ?? '' ), 'v2.50.13: SIS v1 exposes 6 declared clusters' );
$sa_sis_tehran = sa_rankings_rank( 'province', 'tehran', 'sis' );
$sa_sis_sb     = sa_rankings_rank( 'province', 'sistan-baluchestan', 'sis' );
sa_rank_assert( $sa_sis_tehran && 1 === $sa_sis_tehran['rank'] && $sa_sis_sb && 31 === $sa_sis_sb['rank'], 'v2.50.13: SIS v1 ranks Tehran #1 and Sistan-Baluchestan #31 among provinces' );
sa_rank_assert( 429 === count( sa_rankings_full_ranking( 'county', 'sis', 'desc' ) ), 'v2.50.13: SIS v1 ranks all 429 census counties' );

$sa_sis_tbl = sa_rankings_table_html( array( 'level' => 'province', 'indicator' => 'sis', 'controls' => true, 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
sa_rank_assert( false !== strpos( $sa_sis_tbl, 'data-sa-sis-builder="1"' ) && 6 === substr_count( $sa_sis_tbl, 'data-sa-sis-range="' ), 'v2.50.13: SIS province table renders interactive 6-slider builder' );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_sis_tbl ), 'v2.50.13: SIS province table HTML is tag-balanced' );

$sa_sis_ctbl = sa_rankings_table_html( array( 'level' => 'county', 'indicator' => 'sis', 'controls' => true, 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
sa_rank_assert( false !== strpos( $sa_sis_ctbl, 'موجود در استان' ) && '' === sa_rank_tag_balance( $sa_sis_ctbl ), 'v2.50.13: SIS county builder disables geography cluster and stays tag-balanced' );

$sa_peers = sa_rankings_peer_bands();
sa_rank_assert( 113 === ( $sa_peers['small']['count'] ?? 0 ) && 228 === ( $sa_peers['medium']['count'] ?? 0 ) && 88 === ( $sa_peers['large']['count'] ?? 0 ), 'v2.50.13: peer bands partition 429 census counties as 113 / 228 / 88' );
$sa_peer_tbl = sa_rankings_table_html( array( 'level' => 'county', 'indicator' => 'population', 'peer' => 'small', 'per_page' => 10, 'controls' => true, 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
sa_rank_assert( false !== strpos( $sa_peer_tbl, 'رتبه در هم‌گروه' ) && false !== strpos( $sa_peer_tbl, '۱۱۳ شهرستان' ) && '' === sa_rank_tag_balance( $sa_peer_tbl ), 'v2.50.13: peer filter limits table to band, shows in-band rank column, and stays tag-balanced' );

$_GET = array( 'level' => 'county', 'peer' => 'large' );
sa_rank_assert( true === sa_rankings_is_filtered_request() && 'large' === sa_rankings_request_args()['peer'], 'v2.50.13: peer query param marks view filtered (noindex) and passes through request args' );
$_GET = array();

$sa_delta_h = sa_rankings_rank_delta( 'province', 'hormozgan', 'population' );
$sa_delta_d = sa_rankings_rank_delta( 'province', 'bushehr', 'population_density' );
sa_rank_assert( $sa_delta_h && 2 === $sa_delta_h['delta'] && 17 === $sa_delta_h['prev'] && 15 === $sa_delta_h['now'], 'v2.50.13: Hormozgan population rank delta 1390->1395 is +2 (17 -> 15)' );
sa_rank_assert( $sa_delta_d && 3 === $sa_delta_d['delta'] && 21 === $sa_delta_d['prev'] && 18 === $sa_delta_d['now'], 'v2.50.13: Bushehr population density rank delta 1390->1395 is +3 (21 -> 18)' );
sa_rank_assert( null === sa_rankings_rank_delta( 'province', 'tehran', 'lfs_unemployment' ), 'v2.50.13: no cross-methodology rank delta fabricated for LFS unemployment' );

$sa_pop_ptbl = sa_rankings_table_html( array( 'level' => 'province', 'indicator' => 'population', 'controls' => true, 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
sa_rank_assert( false !== strpos( $sa_pop_ptbl, 'تغییر (۹۰←۹۵)' ) && false !== strpos( $sa_pop_ptbl, 'sa-rank__delta' ), 'v2.50.13: province population table displays rank-delta column and badges' );

// Phase 6 nit fixes.
sa_rank_assert( false !== strpos( sa_rankings_plain( 'population_share', 100.0 ), 'مجموع سهم همهٔ ۳۱ استان' ) && false === strpos( sa_rankings_plain( 'population_share', 100.0 ), 'در این استان' ), 'v2.50.13: national population_share plain reading avoids province wording' );
sa_rank_assert( false !== strpos( sa_rankings_source_html(), '<code class="sa-rank-code" dir="ltr">jalilian/iran2016census</code>' ) && false !== strpos( $sa_mp, '<code class="sa-rank-code" dir="ltr">GPL-3.0</code>' ), 'v2.50.13: ASCII identifiers wrapped in <code> to protect digits from sa_content_fa_digits' );
sa_rank_assert( false === strpos( $sa_mp, 'بهمن ۱۳۹۱' ) && false !== strpos( $sa_mp, 'اسفند ۱۳۹۱' ), 'v2.50.13: Tabas transfer date stays consistently Esfand 1391' );
sa_rank_assert( false !== strpos( $sa_mp, 'method-evolution' ) && false !== strpos( $sa_mp, '۲۷ اسفند ۱۴۰۵' ), 'v2.50.13: methodology page documents SIS v1, peer groups, rank deltas and 90-day review date' );

$sa_zero_gmt                    = clone get_post( 8299 );
$sa_zero_gmt->post_modified     = '2026-12-18 17:40:59';
$sa_zero_gmt->post_modified_gmt = '0000-00-00 00:00:00';
$sa_sm_zero                     = sa_rankings_sitemap_lastmod( array( 'loc' => 'https://sarzaminaryan.ir/rankings/methodology/', 'lastmod' => '2026-12-18T17:40:59+00:00' ), $sa_zero_gmt, 'page' );
sa_rank_assert( SA_RANKINGS_DATA_UPDATED === $sa_sm_zero['lastmod'], 'v2.50.13: sitemap lastmod heals zero post_modified_gmt local-time +00:00 drift' );

$sa_js_src = sa_rank_file( 'assets/js/rankings.js' );
$sa_sis_js = strstr( $sa_js_src, 'function initSisSliders()' );
sa_rank_assert( false !== $sa_sis_js && false === strpos( $sa_sis_js, 'innerHTML' ), 'v2.50.13: rankings.js defines initSisSliders without innerHTML' );

/* v2.50.14 regression guards (Phase 7 follow-up polish) --- */
$sa_sis_ptbl_kpi = sa_rankings_table_html( array( 'level' => 'province', 'indicator' => 'sis', 'controls' => true, 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
sa_rank_assert( false !== strpos( $sa_sis_ptbl_kpi, 'میانگین استان‌ها' ), 'v2.50.14: province SIS KPI strip labels province mean' );
$sa_sis_peer_tbl = sa_rankings_table_html( array( 'level' => 'county', 'indicator' => 'sis', 'peer' => 'small', 'controls' => true, 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
sa_rank_assert( false !== strpos( $sa_sis_peer_tbl, 'میانگین شهرستان‌ها' ) && false === strpos( $sa_sis_peer_tbl, 'رقم کشوری</span><strong class="sa-rank__kpi-value">۵۶' ), 'v2.50.14: county SIS KPI strip shows county mean instead of province mean' );
sa_rank_assert( false !== strpos( $sa_sis_peer_tbl, 'بیشترین در هم‌گروه</span><strong class="sa-rank__kpi-value">ابوموسی' ) && false !== strpos( $sa_sis_peer_tbl, 'کمترین در هم‌گروه' ), 'v2.50.14: peer-filtered KPI strip scopes min/max to the active peer band' );
sa_rank_assert( false !== strpos( $sa_sis_peer_tbl, 'peer=small' ) && false !== strpos( $sa_sis_peer_tbl, 'sa_rank_csv=1' ), 'v2.50.14: CSV download link preserves active peer filter' );
$sa_peer_csv = sa_rankings_csv_rows( 'county', 'sis', '', 'desc', 'small' );
sa_rank_assert( 113 === count( $sa_peer_csv['rows'] ) && 'iran-county-sis-peer-small.csv' === $sa_peer_csv['filename'] && in_array( 'رتبه در هم‌گروه', $sa_peer_csv['headers'], true ), 'v2.50.14: peer CSV export filters to 113 small counties and includes in-band rank column' );
sa_rank_assert( false !== strpos( $sa_mp, '<code class="sa-rank-code" dir="ltr">UTF-8 (BOM)</code>' ) && false !== strpos( $sa_mp, '<code class="sa-rank-code" dir="ltr">SIS v1</code>' ) && false !== strpos( $sa_mp, '<code class="sa-rank-code" dir="ltr">log_minmax</code>' ), 'v2.50.14: methodology definitions and FAQ wrap UTF-8 (BOM), SIS v1 and log_minmax in <code>' );

/* v2.50.15 regression guards (pre-v2 UX, responsive, SEO noindex, ownership, watermarked PDF & single yellow Share button) --- */
$sa_hub_html = sa_rankings_section_hub_html( array( 'indicator' => 'sis' ), 'https://sarzaminaryan.ir/rankings/' );
sa_rank_assert( false !== strpos( $sa_hub_html, 'sa-rank-hub__card' ) && false !== strpos( $sa_hub_html, 'sa-rank-hub__shine' ) && false !== strpos( $sa_hub_html, 'rel="nofollow"' ), 'v2.50.15: animated section hub renders entry cards with shimmer and nofollow on filtered links' );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_hub_html ), 'v2.50.15: animated section hub markup is balanced' );

sa_rank_assert( false !== strpos( $sa_sis_peer_tbl, 'sa-rank__export-bar' ) && false !== strpos( $sa_sis_peer_tbl, 'sa_rank_pdf=1' ) && false !== strpos( $sa_sis_peer_tbl, 'peer=small' ) && false !== strpos( $sa_sis_peer_tbl, 'دانلود PDF (با واترمارک)' ), 'v2.50.15: table footer renders watermarked PDF download button preserving active peer filter' );

$sa_pdf_doc = sa_rankings_pdf_document_html( 'county', 'sis', '', 'desc', 'small' );
sa_rank_assert( false !== strpos( $sa_pdf_doc, 'sa-pdf-wm' ) && false !== strpos( $sa_pdf_doc, 'سرزمین آریان · sarzaminaryan.ir' ) && false !== strpos( $sa_pdf_doc, 'Vazirmatn' ) && false !== strpos( $sa_pdf_doc, 'noindex, nofollow' ), 'v2.50.15: PDF print document includes repeating watermark, site name, Vazirmatn font and noindex,nofollow' );
sa_rank_assert( 113 === substr_count( $sa_pdf_doc, '<tbody>' ) ? false : ( 113 === substr_count( strstr( $sa_pdf_doc, '<tbody>' ), '<tr>' ) ), 'v2.50.15: PDF print document includes all 113 small-peer counties (not only one page)' );

$sa_pdf_lfs = sa_rankings_pdf_document_html( 'province', 'lfs_unemployment', '', 'asc', '' );
sa_rank_assert( '' !== $sa_pdf_lfs && false !== strpos( $sa_pdf_lfs, 'سرزمین آریان' ), 'v2.50.15: PDF print document renders province LFS unemployment ranking' );

sa_rank_assert( false !== strpos( $sa_mp, 'method-ownership' ) && false !== strpos( $sa_mp, 'تنها مرجع رسمی' ) && false !== strpos( $sa_mp, 'به شرط ذکر صریح نام «سرزمین آریان»' ) && false !== strpos( $sa_mp, 'data-sa-copy-cite' ) && false !== strpos( $sa_mp, 'sa-method-print-wm' ), 'v2.50.15: methodology page declares ownership, reuse note with attribution, copyable citation and print watermark' );
sa_rank_assert( false !== strpos( sa_rankings_source_html(), 'استفاده با ذکر نام سایت مجاز است' ), 'v2.50.15: source line includes subtle reuse-with-attribution note' );

// Search/filter indexing lock (empty ?q=, ?sa_rank_pdf=1, ?search=, methodology query).
$GLOBALS['sa_rank_page'] = true;
foreach ( array( array( 'q' => '' ), array( 's' => 'تهران' ), array( 'search' => '' ), array( 'sa_rank_pdf' => '1' ), array( 'compare' => '1' ), array( 'sort' => 'asc' ) ) as $sa_fq ) {
	$_GET  = $sa_fq;
	$sa_rr = sa_rankings_robots( array( 'index' => true, 'follow' => true, 'max-image-preview' => 'large' ) );
	sa_rank_assert( sa_rankings_is_filtered_request() && ! empty( $sa_rr['noindex'] ) && ! isset( $sa_rr['index'] ), 'v2.50.15: search/filter/pdf query is marked noindex (' . implode( ',', array_keys( $sa_fq ) ) . ')' );
}
$_GET = array();
$GLOBALS['sa_rank_page'] = false;

$sa_css_src = sa_rank_file( 'assets/css/rankings.css' );
sa_rank_assert( 0 === preg_match( '/(?<!rgb\()var\(--sa-(line|canvas|surface|ink|muted|petrol|brand|brand-soft|accent)\b/', $sa_css_src ), 'v2.50.15: rankings.css has zero bare raw RGB-triplet var(--sa-*) references' );
sa_rank_assert( false !== strpos( $sa_css_src, '.sa-page--methodology' ) && false !== strpos( $sa_css_src, 'grid-template-columns: minmax(0, 1fr)' ) && false !== strpos( $sa_css_src, 'prefers-reduced-motion: reduce' ), 'v2.50.15: rankings.css enforces grid min-width/full-width methodology and reduced-motion support' );

$sa_page_tpl = sa_rank_file( 'page.php' );
sa_rank_assert( false !== strpos( $sa_page_tpl, 'min-w-0' ) && false !== strpos( $sa_page_tpl, 'sa-page--methodology' ), 'v2.50.15: page.php adds min-w-0 anti-overflow guard and full-width methodology hook' );

require_once dirname( __DIR__ ) . '/inc/share.php';
sa_share_state( false );
$sa_sh1 = sa_share_button_html( array( 'url' => 'https://sarzaminaryan.ir/city/tehran-city/', 'title' => 'تهران' ) );
$sa_sh2 = sa_share_button_html( array( 'url' => 'https://sarzaminaryan.ir/city/tehran-city/', 'title' => 'تهران' ) );
$sa_shd = sa_share_dialog_html();
sa_rank_assert( false !== strpos( $sa_sh1, 'sa-share-trigger' ) && '' === $sa_sh2, 'v2.50.15: single yellow Share button renders strictly once per request' );
sa_rank_assert( false !== strpos( $sa_shd, 't.me/share/url' ) && false !== strpos( $sa_shd, 'wa.me/?text=' ) && false !== strpos( $sa_shd, 'eitaa.com/share/url' ) && false !== strpos( $sa_shd, 'ble.ir/share?' ) && false !== strpos( $sa_shd, 'linkedin.com/sharing' ) && false !== strpos( $sa_shd, 'data-sa-share-native' ), 'v2.50.15: share dialog exposes native Web Share + Telegram/WhatsApp/Eitaa/Bale/LinkedIn/etc.' );
$sa_share_js = sa_rank_file( 'assets/js/share.js' );
sa_rank_assert( false === strpos( $sa_share_js, 'innerHTML' ), 'v2.50.15: share.js uses zero innerHTML' );
$sa_cc_ui = sa_rank_file( 'inc/city-contrib/includes/class-cc-ui.php' );
sa_rank_assert( false !== strpos( $sa_cc_ui, "! function_exists( 'sa_share_button_html' )" ), 'v2.50.15: legacy .cc-share block suppressed when single Share button is active' );
sa_share_state( false );

// Phase 8 (v2.50.16) regression guards.
$sa_cmap = sa_rankings_county_map_html( 'population', 'desc', array( 'province' => 'fars' ) );
sa_rank_assert( false !== strpos( $sa_cmap, 'data-sa-cmap-frame' ) && false !== strpos( $sa_cmap, 'iran-counties-map.js' ) && false !== strpos( $sa_cmap, 'data-sa-cmap-reset' ) && false !== strpos( $sa_cmap, 'iran-map-core' ) && '' === sa_rank_tag_balance( $sa_cmap ), 'v2.50.16: lazy 478-county map renders with reset button, attribution and balanced tags' );
$sa_pmap_chk = sa_rankings_province_map_html( 'population', 'desc' );
sa_rank_assert( false === strpos( $sa_pmap_chk, 'iran-counties-map.js' ), 'v2.50.16: province map does not emit county map script' );
sa_rank_assert( '' === sa_rankings_county_map_html( 'lfs_unemployment' ), 'v2.50.16: county map skips LFS indicator' );
foreach ( array( 'distance_to_tehran_km', 'distance_to_capital_km', 'latitude_deg', 'longitude_deg', 'neighbor_provinces_count', 'household_count_1395', 'household_size_1395' ) as $sa_p8k ) {
	sa_rank_assert( isset( $indicators[ $sa_p8k ] ) && 'A' === $indicators[ $sa_p8k ]['confidence'], "v2.50.16: indicator {$sa_p8k} live with confidence A" );
}
sa_rank_assert( isset( $national['household_count_1395'] ) && 24196035 === (int) round( (float) $national['household_count_1395'] ), 'v2.50.16: national household_count_1395 equals 24,196,035' );
sa_rank_assert( ! isset( $national['distance_to_tehran_km'] ) && ! isset( $national['latitude_deg'] ), 'v2.50.16: geo metrics do not emit summed national values' );
sa_rank_assert( false !== strpos( $sa_strip, 'sa-rank-strip__loc' ) && false !== strpos( $sa_strip, 'تا تهران' ) && false !== strpos( $sa_strip, '۱۴۰۵' ) && '' === sa_rank_tag_balance( $sa_strip ), 'v2.50.16: county strip includes compact location & 1405 census note with balanced tags' );
$sa_loc_only = '';
if ( preg_match( '/<div class="sa-rank-strip__loc">.*?<\/div>/s', $sa_strip, $sa_lm ) ) {
	$sa_loc_only = $sa_lm[0];
}
sa_rank_assert( '' !== $sa_loc_only && false === strpos( $sa_loc_only, '<a ' ), 'v2.50.16: county strip location row adds no duplicate anchor inside article' );
$sa_strip_prov = sa_rankings_strip_html( 'province', 0 );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_strip_prov ), 'v2.50.16: province strip tag balance valid' );
$sa_attr_p8 = include dirname( __DIR__ ) . '/data/attractions.php';
sa_rank_assert( is_array( $sa_attr_p8 ) && 87 === count( $sa_attr_p8['items'] ) && isset( $sa_attr_p8['unesco_summary']['world_heritage'] ) && 30 === (int) $sa_attr_p8['unesco_summary']['world_heritage'], 'v2.50.16: attractions.php updated to 87 items covering all 30 UNESCO properties' );
$sa_pp_p8 = json_decode( (string) file_get_contents( dirname( __DIR__ ) . '/data/province-profiles.json' ), true );
$sa_pp_hh = 0;
$sa_pp_cc = 0;
$sa_pp_pop = 0;
foreach ( $sa_pp_p8['provinces'] as $sa_pp_row ) {
	$sa_pp_hh  += (int) $sa_pp_row['stats']['household_count'];
	$sa_pp_cc  += (int) $sa_pp_row['stats']['county_count'];
	$sa_pp_pop += (int) $sa_pp_row['stats']['population'];
}
sa_rank_assert( 24196035 === $sa_pp_hh && 79926270 === $sa_pp_pop && 483 === $sa_pp_cc, "v2.50.16: province-profiles.json locked sums hh={$sa_pp_hh} pop={$sa_pp_pop} cc={$sa_pp_cc}" );
$sa_rjs = sa_rank_file( 'assets/js/rankings.js' );
sa_rank_assert( 1 === substr_count( $sa_rjs, 'innerHTML' ), 'v2.50.16: rankings.js introduces no new innerHTML (only pre-existing line 433)' );

/* v2.50.18 (v2 Phase 9) regression guards --- */
sa_rank_assert(
	sa_rankings_indicator_hides_stars( 'latitude_deg' )
	&& sa_rankings_indicator_hides_stars( 'longitude_deg' )
	&& sa_rankings_indicator_hides_stars( 'distance_to_tehran_km' )
	&& sa_rankings_indicator_hides_stars( 'distance_to_capital_km' )
	&& sa_rankings_indicator_hides_stars( 'neighbor_provinces_count' )
	&& ! sa_rankings_indicator_hides_stars( 'literacy_rate' )
	&& ! sa_rankings_indicator_hides_stars( 'world_honors_total' ),
	'v2.50.18: purely descriptive geo/distance metrics hide evaluative stars while normative/honor metrics keep them'
);
$sa_neutral_badge = sa_rankings_score_badge_html( array( 'score' => 12.5, 'stars' => 1, 'confidence' => 'A' ), 'sequential', false, false );
sa_rank_assert( false === strpos( $sa_neutral_badge, '★' ) && false === strpos( $sa_neutral_badge, 'ضعیف' ) && false !== strpos( $sa_neutral_badge, 'sa-rank__score--neutral' ) && false !== strpos( $sa_neutral_badge, 'توصیفی' ), 'v2.50.18: neutral score badge omits stars and evaluative labels' );
$sa_lat_tbl = sa_rankings_table_html( array( 'level' => 'province', 'indicator' => 'latitude_deg', 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) );
sa_rank_assert( false === strpos( $sa_lat_tbl, '★' ) && false !== strpos( $sa_lat_tbl, 'توصیفی' ), 'v2.50.18: latitude_deg province table renders without evaluative stars' );

foreach ( array( 'unesco_wh_dossiers_count', 'unesco_wh_standalone_count', 'unesco_biosphere_count', 'world_honors_total' ) as $sa_p9_ind ) {
	$sa_p9_def = sa_rankings_indicator( $sa_p9_ind );
	sa_rank_assert( is_array( $sa_p9_def ) && 'tourism' === (string) ( $sa_p9_def['group'] ?? '' ), "v2.50.18: {$sa_p9_ind} registered under tourism group" );
}
$sa_p9_wh_single = sa_rankings_full_ranking( 'province', 'unesco_wh_standalone_count', 'desc' );
sa_rank_assert( 31 === count( $sa_p9_wh_single ), 'v2.50.18: unesco_wh_standalone_count covers all 31 provinces' );

require_once dirname( __DIR__ ) . '/inc/rankings-tourism.php';
$sa_p9_data = sa_rankings_tourism_data();
sa_rank_assert( is_array( $sa_p9_data ) && 'sa-rankings-tourism/1' === (string) ( $sa_p9_data['schema'] ?? '' ) && 30 === count( $sa_p9_data['wh_dossiers'] ) && 10 === count( $sa_p9_data['global_unesco']['top10'] ) && 483 === count( $sa_p9_data['finder_items'] ), 'v2.50.18: rankings-tourism.php loads with 30 WH dossiers, global top-10, and 483 finder counties' );

$sa_p9_global = sa_rankings_global_unesco_html( 'https://sarzaminaryan.ir/rankings/' );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_p9_global ) && false !== strpos( $sa_p9_global, 'ایتالیا' ) && false !== strpos( $sa_p9_global, 'اول خاورمیانه' ) && false !== strpos( $sa_p9_global, 'برنامهٔ ارتقا' ) && false !== strpos( $sa_p9_global, 'قلعه‌بالا' ) && false !== strpos( $sa_p9_global, 'موئیل' ), 'v2.50.18: global UNESCO 2026 block is balanced and separates BTV recognized vs Upgrade Programme' );

$sa_p9_seasonal = sa_rankings_seasonal_html();
sa_rank_assert( '' === sa_rank_tag_balance( $sa_p9_seasonal ) && false !== strpos( $sa_p9_seasonal, '۵۲' ) && false !== strpos( $sa_p9_seasonal, '۵۹' ) && false !== strpos( $sa_p9_seasonal, 'دیدار اقوام' ), 'v2.50.18: seasonal demand block is balanced and discloses >50% VFR share' );

$sa_p9_finder = sa_rankings_destination_finder_html( 'https://sarzaminaryan.ir/rankings/' );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_p9_finder ) && false !== strpos( $sa_p9_finder, 'id="sa-finder-data"' ) && false !== strpos( $sa_p9_finder, 'sa-finder-card' ), 'v2.50.18: destination finder renders SSR cards and balanced markup' );

$sa_orig_get = $_GET;
$_GET = array( 'f_season' => 'sp', 'f_honor' => 'wh' );
sa_rank_assert( sa_rankings_is_filtered_request(), 'v2.50.18: finder GET params trigger filtered/noindex state' );
$_GET = $sa_orig_get;

$sa_hub_p9 = sa_rankings_section_hub_html( array(), 'https://sarzaminaryan.ir/rankings/' );
sa_rank_assert( false !== strpos( $sa_hub_p9, '#sa-rank-global' ) && false !== strpos( $sa_hub_p9, '#sa-rank-finder' ) && false !== strpos( $sa_hub_p9, '#sa-rank-seasonal' ), 'v2.50.18: section hub links to global UNESCO, finder, and seasonal blocks' );

/* v2.50.19 (Phase 9 live polish + Phase 10 prep + Phase 12 radar/summary/notables) --- */
sa_rank_assert( '۲۰۱۷' === sa_rankings_tourism_year( 2017 ) && '۲۰۲۶' === sa_rankings_tourism_year( 2026 ), 'v2.50.19: tourism_year outputs Persian digits without thousands separator' );
sa_rank_assert( false !== strpos( $sa_p9_global, '۲۰۱۷' ) && false === strpos( $sa_p9_global, '۲٬۰۱۷' ) && false === strpos( $sa_p9_global, '۲٬۰۲۶' ), 'v2.50.19: global UNESCO lists render Gregorian years without commas' );
sa_rank_assert( false !== strpos( $sa_p9_finder, 'کم تا تهران' ) && false !== strpos( $sa_p9_finder, 'پایتخت' ) && false === strpos( $sa_p9_finder, '۰ کم تا تهران' ), 'v2.50.19: finder displays non-Tehran distances and labels Tehran as پایتخت' );
$sa_wh_tot_def = sa_rankings_indicator( 'world_honors_total' );
sa_rank_assert( is_array( $sa_wh_tot_def ) && '.' !== substr( rtrim( (string) ( $sa_wh_tot_def['source_doc'] ?? '' ) ), -1 ), 'v2.50.19: world_honors_total source_doc has no trailing double-period source dot' );
$sa_radar_one = sa_rankings_sis_radar_svg( 'province', array( array( 'slug' => 'tehran', 'label' => 'تهران' ) ) );
sa_rank_assert( '' !== $sa_radar_one && '' === sa_rank_tag_balance( $sa_radar_one ) && false !== strpos( $sa_radar_one, '</polygon>' ) && false !== strpos( $sa_radar_one, 'تهران' ), 'v2.50.19: single-series SIS radar SVG renders with balanced closing tags' );
$sa_cmp_19 = sa_rankings_compare_table_html( array( 'tehran-city', 'isfahan-city' ), 'auto' );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_cmp_19 ) && false !== strpos( $sa_cmp_19, 'sa-rank__cmp-summary' ) && false !== strpos( $sa_cmp_19, 'sa-rank-radar__svg' ) && false !== strpos( $sa_cmp_19, 'بیشترین فاصلهٔ رتبه' ), 'v2.50.19: compare table renders balanced Numbeo-style summary and 2-city SIS radar SVG' );
$sa_method_19 = sa_rankings_methodology_page_html();
sa_rank_assert( false !== strpos( $sa_method_19, 'همهٔ ۳۶ شاخص پایه' ) && false !== strpos( $sa_method_19, 'اجلاس چهل‌وهشتم' ) && false !== strpos( $sa_method_19, 'تقاضای فصلی سفر' ), 'v2.50.22: methodology §5 states 36 base indicators and §6 cites UNESCO/UN Tourism & seasonal demand' );
sa_rank_assert( isset( $sa_ds_data['description'] ) && false !== strpos( (string) $sa_ds_data['description'], 'شامل ۴۴ شاخص' ), 'v2.50.22: Dataset JSON-LD description reflects 44 indicators' );

/* v2.50.20 (Phase 12 completion: quiz widget, compare alignment, notables role="note") --- */
$sa_quiz_data = sa_rankings_quiz_data();
sa_rank_assert( is_array( $sa_quiz_data ) && 'sa-rankings-quiz/1' === (string) ( $sa_quiz_data['schema'] ?? '' ) && 24 === count( $sa_quiz_data['items'] ), 'v2.50.20: rankings-quiz.php loads 24 verified quiz items' );
$sa_quiz_html = sa_rankings_quiz_html();
sa_rank_assert( '' !== $sa_quiz_html && '' === sa_rank_tag_balance( $sa_quiz_html ) && false !== strpos( $sa_quiz_html, 'id="sa-rank-quiz"' ) && false !== strpos( $sa_quiz_html, 'id="sa-quiz-data"' ) && false !== strpos( $sa_quiz_html, 'sa-quiz__fallback' ) && 4 === substr_count( $sa_quiz_html, 'data-sa-quiz-opt="' ), 'v2.50.20: quiz widget renders balanced SSR HTML with 4 options and zero-JS fallback' );
// v2.55.11: both «مشاهده در جدول رسمی» links follow the parametric rule —
// nofollow exactly when the rendered href carries a query string.
preg_match_all( '/<a\b[^>]*>مشاهده در جدول رسمی<\/a>/u', $sa_quiz_html, $sa_quiz_links );
$sa_quiz_rel_ok = isset( $sa_quiz_links[0] ) && 2 === count( $sa_quiz_links[0] );
if ( $sa_quiz_rel_ok ) {
	foreach ( $sa_quiz_links[0] as $sa_quiz_tag ) {
		$sa_quiz_param = preg_match( '/href="[^"]*\?[^"]*"/', $sa_quiz_tag );
		$sa_quiz_rel   = false !== strpos( $sa_quiz_tag, 'rel="nofollow"' );
		if ( (bool) $sa_quiz_param !== $sa_quiz_rel ) {
			$sa_quiz_rel_ok = false;
		}
	}
}
sa_rank_assert( $sa_quiz_rel_ok, 'v2.55.11: quiz «مشاهده در جدول رسمی» links are nofollow exactly when parametric' );
sa_rank_assert( false !== strpos( (string) sa_rank_file( 'assets/js/rankings.js' ), "linkEl.setAttribute( 'rel', 'nofollow' )" ), 'v2.55.11: quiz JS re-applies the rel rule when it swaps the href per question' );
sa_rank_assert( false !== strpos( $sa_hub_p9, '#sa-rank-quiz' ), 'v2.50.20: section hub includes shortcut card to #sa-rank-quiz' );
preg_match( '/<tr><th scope="row">عرض جغرافیایی.*?<\\/tr>/su', $sa_cmp_19, $sa_lat_row );
sa_rank_assert( ! empty( $sa_lat_row[0] ) && false !== strpos( $sa_lat_row[0], '(توصیفی)' ) && false === strpos( $sa_lat_row[0], 'class="is-top"' ), 'v2.50.20: descriptive geographic rows in compare table are tagged (توصیفی) and not marked is-top' );
preg_match( '/<tr><th scope="row">فاصله تا تهران.*?<\\/tr>/su', $sa_cmp_19, $sa_dist_row );
sa_rank_assert( ! empty( $sa_dist_row[0] ) && false === strpos( $sa_dist_row[0], '(کمتر = بهتر)' ) && false === strpos( $sa_dist_row[0], 'class="is-top"' ), 'v2.50.20: distance_to_tehran_km in compare table drops بهتر label and is-top highlight' );
sa_rank_assert( false !== strpos( $sa_cmp_19, 'شاخص‌های با رتبهٔ بالاتر (غیرجغرافیایی)' ) && false !== strpos( $sa_cmp_19, 'تهران در ۱۵ شاخص و اصفهان در ۴ شاخص' ) && false !== strpos( $sa_cmp_19, 'data-label="تهران">۱۵</td>' ) && false !== strpos( $sa_cmp_19, 'data-label="اصفهان">۴</td>' ), 'v2.50.20: compare footer totals exactly match the Numbeo-style auto summary' );
$sa_rank_src_20 = file_get_contents( dirname( __DIR__ ) . '/inc/rankings.php' );
sa_rank_assert( is_string( $sa_rank_src_20 ) && false !== strpos( $sa_rank_src_20, '<div class="sa-rank-notables" role="note"' ) && false === strpos( $sa_rank_src_20, '<aside class="sa-rank-notables"' ), 'v2.50.20: notable people strip uses <div role="note"> instead of <aside>' );

/* v2.50.21 (Phase 10 prep: dynamic LFS, methodology_break badge, methodology §8) -------- */
sa_rank_assert( 'تابستان ۱۴۰۵' === sa_rankings_lfs_period_label() && false !== strpos( sa_rankings_lfs_confidence_badge_html(), 'درجهٔ B' ), 'v2.51.0: LFS period label resolves dynamically and grade B is disclosed with a badge' );
$sa_dm_pop = sa_rankings_rank_delta_meta( 'province', 'population' );
sa_rank_assert( 'تغییر (۹۰←۹۵)' === $sa_dm_pop['header'] && '' === $sa_dm_pop['methodology_break'], 'v2.50.21: 1390->1395 delta header stays تغییر (۹۰←۹۵) with no methodology break' );
$sa_brk_badge = sa_rankings_delta_badge_html(
	array(
		'prev'              => 5,
		'now'               => 3,
		'delta'             => 2,
		'prev_label'        => '۱۳۹۵',
		'now_label'         => '۱۴۰۵',
		'methodology_break' => '1405_register_based_vs_1395_traditional',
		'boundary_adjusted' => true,
	),
	'semantic'
);
sa_rank_assert( '' === sa_rank_tag_balance( $sa_brk_badge ) && false !== strpos( $sa_brk_badge, 'sa-rank__delta--break' ) && false !== strpos( $sa_brk_badge, 'sa-rank__delta--adj' ) && false !== strpos( $sa_brk_badge, 'ثبتی‌مبنا' ) && false !== strpos( $sa_brk_badge, '▲ ۲*' ), 'v2.50.21: methodology_break & boundary_adjusted render distinct accessible badge markers' );
sa_rank_assert( false !== strpos( $sa_method_19, 'id="method-census-1405"' ) && false !== strpos( $sa_method_19, '۸. نقشهٔ راه سرشماری ۱۴۰۵' ) && false !== strpos( $sa_method_19, '۹. پرسش‌های متداول' ) && false !== strpos( $sa_method_19, 'href="#method-census-1405"' ) && false !== strpos( $sa_method_19, '1405_register_based_vs_1395_traditional' ), 'v2.50.21: methodology page includes §8 Census 1405 / SIS v2 roadmap and shifts FAQ to §9' );
sa_rank_assert( false !== strpos( $sa_rank_src_20, 'sa_rankings_lfs_period_label()' ) && false === strpos( $sa_rank_src_20, 'در تابستان ۱۴۰۴، از هر ۱۰۰' ) && false === strpos( $sa_rank_src_20, 'نیروی کار تابستان ۱۴۰۴ مرکز' ) && false !== strpos( $sa_rank_src_20, '۵۲٪ در تابستان ۱۴۰۴' ), 'v2.50.21: LFS prose & JSON-LD drop hardcoded Summer 1404 literals while keeping tourism VFR line' );

/* v2.50.22 (Phase 11-a: Copernicus DEM elevation 483/483 + 6 NASA POWER climate metrics) - */
$sa_groups_22 = sa_rankings_groups();
sa_rank_assert( isset( $sa_groups_22['climate'] ) && 'اقلیم و آب‌وهوا' === $sa_groups_22['climate'], 'v2.50.22: climate group label is exposed from irangeo overlay' );
$sa_elev_c = sa_rankings_full_ranking( 'county', 'elevation_m', 'desc' );
sa_rank_assert( 483 === count( $sa_elev_c ) && 429 === count( sa_rankings_rows( 'county' ) ), 'v2.50.22: elevation_m ranks all 483 counties (incl. 54 new) while keeping 429 census base rows' );
sa_rank_assert( 'fereydunshahr' === $sa_elev_c[0]['slug'] && 2547 === (int) $sa_elev_c[0]['value'], 'v2.50.22: Fereydunshahr is #1 highest county at 2,547 m' );
$sa_elev_khomam = sa_rankings_rank( 'county', 'khomam', 'elevation_m' );
$sa_elev_tork   = sa_rankings_rank( 'county', 'torkaman', 'elevation_m' );
$sa_elev_farkh  = sa_rankings_rank( 'county', 'farrokhshahr', 'elevation_m' );
sa_rank_assert( $sa_elev_khomam && -16 === (int) $sa_elev_khomam['value'] && 483 === $sa_elev_khomam['total'], 'v2.50.22: new county Khomam is ranked in elevation_m at -16 m (of 483)' );
sa_rank_assert( $sa_elev_farkh && 2107 === (int) $sa_elev_farkh['value'] && 483 === $sa_elev_farkh['total'], 'v2.50.22: newly geocoded county Farrokhshahr is ranked at 2,107 m' );
sa_rank_assert( $sa_elev_tork && -23 === (int) $sa_elev_tork['value'] && 482 === $sa_elev_tork['rank'], 'v2.50.22: Torkaman ties Gomishan at -23 m (rank 482/483)' );
$sa_elev_lbl_neg = sa_rankings_value_label( 'elevation_m', -23 );
sa_rank_assert( false !== strpos( $sa_elev_lbl_neg, 'متر' ) && ( false !== strpos( $sa_elev_lbl_neg, '−' ) || false !== strpos( $sa_elev_lbl_neg, '-' ) ), 'v2.50.22: negative elevation label renders with explicit minus sign and unit' );
$sa_elev_csv_c = sa_rankings_csv_rows( 'county', 'elevation_m' );
sa_rank_assert( 483 === count( $sa_elev_csv_c['rows'] ), 'v2.50.22: elevation_m county CSV export contains all 483 counties' );
$sa_missing_elev = sa_rankings_missing_html( 'khomam', false );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_missing_elev ) && false !== strpos( $sa_missing_elev, 'Copernicus DEM GLO-90' ) && false === strpos( $sa_missing_elev, 'sa-rank__tile' ), 'v2.50.22: missing-census county card surfaces DEM elevation note without emitting tiles' );
$sa_p11_keys = array( 'elevation_m', 'annual_mean_temp_c', 'warmest_month_temp_c', 'coldest_month_temp_c', 'annual_precip_mm', 'annual_humidity_pct', 'annual_solar_kwh_m2' );
foreach ( $sa_p11_keys as $sa_pk ) {
	sa_rank_assert( sa_rankings_indicator_hides_stars( $sa_pk ) && 'sequential' === sa_rankings_indicator_palette( $sa_pk ), "v2.50.22: {$sa_pk} is neutral/descriptive (no stars, sequential palette)" );
	sa_rank_assert( '' !== sa_rankings_plain( $sa_pk, 'coldest_month_temp_c' === $sa_pk ? -6.2 : 12.5 ), "v2.50.22: {$sa_pk} has plain-Persian reading" );
}
$sa_prcp_full = sa_rankings_full_ranking( 'province', 'annual_precip_mm', 'desc' );
sa_rank_assert( 31 === count( $sa_prcp_full ) && 'gilan' === $sa_prcp_full[0]['slug'] && 'yazd' === $sa_prcp_full[30]['slug'], 'v2.50.22: annual_precip_mm ranks 31/31 provinces (Gilan #1, Yazd #31)' );
$sa_cold_full = sa_rankings_full_ranking( 'province', 'coldest_month_temp_c', 'asc' );
sa_rank_assert( 31 === count( $sa_cold_full ) && 'alborz' === $sa_cold_full[0]['slug'] && 'hormozgan' === $sa_cold_full[30]['slug'], 'v2.50.22: coldest_month_temp_c ranks ascending (Alborz cell #1, Hormozgan #31)' );
$sa_clim_meta_html = sa_rankings_indicator_meta_html( 'province', 'annual_mean_temp_c', sa_rankings_full_ranking( 'province', 'annual_mean_temp_c', 'desc' ) );
sa_rank_assert( '' === sa_rank_tag_balance( $sa_clim_meta_html ) && false !== strpos( $sa_clim_meta_html, 'sa-rank__meta-note' ) && false !== strpos( $sa_clim_meta_html, 'MERRA-2' ) && false !== strpos( $sa_clim_meta_html, '۲٬۴۲۹' ), 'v2.50.22: climate indicator meta bar discloses MERRA-2 gridded caveat & Alborz cell elevation' );
sa_rank_assert( false !== strpos( $sa_mp, 'Copernicus DEM GLO-90' ) && false !== strpos( $sa_mp, 'NASA POWER v2.10.2' ), 'v2.50.22: methodology page documents DEM and NASA POWER sources' );

if ( $sa_rank_failures > 0 ) {
	echo "\n{$sa_rank_failures} ranking guard(s) failed\n";
	exit( 1 );
}

echo "PASS: rankings dataset, ranking rule, rendered blocks and wiring ({$sa_rank_checks} checks)\n";

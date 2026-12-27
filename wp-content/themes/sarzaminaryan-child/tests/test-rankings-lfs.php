<?php
/**
 * Guard: the province unemployment ranking (v0.1, labour-force survey layer) stays wired,
 * sourced and safe — the data overlay, the finder, the card, the map, the list, the CSV,
 * the level rules and the noindex guard of the census page.
 *
 * Runs without WordPress (plain PHP, like the other theme guards):
 *
 *   php tests/test-rankings-lfs.php
 *   node tools/dev/php-wasm-runner.mjs tests/test-rankings-lfs.php
 *
 * Covered:
 *   1. data/rankings-lfs.php rides on the generated dataset (15 indicators, 31 values,
 *      national 7.8, the period and the source metadata) without touching the census;
 *   2. ascending ranks with ties (three provinces share rank 6), the «better than M»
 *      sentence and the exact one-decimal Persian labels;
 *   3. the finder resolves province and county names, returns candidates for ambiguous
 *      ones and normalises kashida/harakat;
 *   4. request_args keeps the clean census default (the robots guard), follows an
 *      indicator-only URL to the province level and honours an explicit dir;
 *   5. the sections render: hero form, card, 31-row list, 31-path map with six colour
 *      buckets, feedback block and the embedded JSON payload;
 *   6. CSV rows equal the page rows (rank, slug, one-decimal value), the template and
 *      functions.php are wired, and the new files stay inside the byte budget;
 *   7. a `hidden` indicator injected through the `sa_rankings_data` filter renders from
 *      the URL but never appears in the dropdown (data-file-only acceptance path).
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

/* WordPress surface used by inc/helpers.php, inc/rankings.php and inc/rankings-lfs.php -- */

$GLOBALS['sa_rank_shortcodes'] = array();
$GLOBALS['sa_rank_page']       = false;
$GLOBALS['sa_lfs_filters']     = array();

function add_action( $hook, $callback, $priority = 10, $args = 1 ) {}
function add_filter( $hook, $callback, $priority = 10, $args = 1 ) {}
function apply_filters( $hook, $value ) {
	if ( isset( $GLOBALS['sa_lfs_filters'][ $hook ] ) ) {
		foreach ( $GLOBALS['sa_lfs_filters'][ $hook ] as $cb ) {
			$value = call_user_func( $cb, $value );
		}
	}
	return $value;
}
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
function number_format_i18n( $number, $decimals = 0 ) { return number_format( (float) $number, $decimals ); }
function sanitize_text_field( $text ) { return trim( strip_tags( (string) $text ) ); }
function sanitize_key( $text ) { return preg_replace( '/[^a-z0-9_\-]/', '', strtolower( (string) $text ) ); }
function wp_unslash( $value ) { return $value; }
function wp_json_encode( $value ) { return json_encode( $value, JSON_UNESCAPED_UNICODE ); }
function wp_create_nonce( $action ) { return 'nonce-' . $action; }
function admin_url( $path = '' ) { return 'https://sarzaminaryan.ir/wp-admin/' . $path; }
function get_theme_mod( $key, $default ) { return $default; }
function is_page_template( $template = '' ) { return (bool) $GLOBALS['sa_rank_page']; }
function is_page() { return (bool) $GLOBALS['sa_rank_page']; }
function is_singular( $post_type = '' ) { return (bool) $GLOBALS['sa_rank_page']; }
function in_the_loop() { return (bool) $GLOBALS['sa_rank_page']; }
function is_main_query() { return true; }
function get_the_ID() { return $GLOBALS['sa_rank_page'] ? 8227 : 0; }
function get_queried_object_id() { return $GLOBALS['sa_rank_page'] ? 8227 : 0; }
function get_option( $name, $default = false ) { return $default; }
function get_page_template_slug( $post_id = 0 ) { return ''; }
function has_shortcode( $content, $tag ) { return false !== strpos( (string) $content, '[' . $tag ); }

/** The queried post: the owner's rankings page (id 8227, slug `rankings`) or another page. */
function get_post( $post = 0 ) {
	$id = (int) $post;
	if ( 8227 === $id ) {
		return (object) array( 'ID' => 8227, 'post_type' => 'page', 'post_name' => 'rankings' );
	}
	if ( $id > 0 ) {
		return (object) array( 'ID' => $id, 'post_type' => 'page', 'post_name' => 'about' );
	}
	return null;
}

/**
 * The pages of the fixture (same as tests/test-rankings.php): the rankings page plus
 * one published province, so entity links resolve.
 *
 * @return array<string,array>
 */
function sa_lfs_fixture_pages() {
	return array(
		'rankings' => array( 'id' => 8227, 'post_type' => 'page', 'post_status' => 'publish', 'url' => 'https://sarzaminaryan.ir/rankings/' ),
		'ardabil'  => array( 'id' => 601, 'post_type' => 'province', 'post_status' => 'publish', 'url' => 'https://sarzaminaryan.ir/province/ardabil/' ),
	);
}

/** One page of the fixture, by slug. */
function get_page_by_path( $path, $output = OBJECT, $post_type = 'page' ) {
	$pages = sa_lfs_fixture_pages();
	if ( ! isset( $pages[ $path ] ) || $pages[ $path ]['post_type'] !== $post_type ) {
		return null;
	}
	return (object) $pages[ $path ];
}

function get_permalink( $post = 0 ) { return isset( $post->url ) ? $post->url : ( 8227 === (int) $post ? 'https://sarzaminaryan.ir/rankings/' : '' ); }

/** Every page of one type and status. */
function get_posts( $args = array() ) {
	$type   = isset( $args['post_type'] ) ? $args['post_type'] : 'post';
	$status = isset( $args['post_status'] ) ? $args['post_status'] : 'publish';
	$out    = array();
	foreach ( sa_lfs_fixture_pages() as $page ) {
		if ( $page['post_type'] === $type && $page['post_status'] === $status ) {
			$out[] = (object) array( 'ID' => $page['id'], 'post_type' => $page['post_type'], 'post_name' => null, 'post_status' => $page['post_status'] );
		}
	}
	return $out;
}

require SA_CHILD_DIR . 'inc/helpers.php';
require SA_CHILD_DIR . 'inc/rankings.php';
require SA_CHILD_DIR . 'inc/rankings-lfs.php';

/* 7a — the hidden acceptance indicator must be registered before the first data() call,
 * because sa_rankings_data() caches its result (and runs the filter) once per request. */

$GLOBALS['sa_lfs_filters']['sa_rankings_data'][] = function ( $sa_data ) {
	$sa_data['indicators']['density'] = array(
		'label'      => 'تراکم',
		'title'      => 'تراکم جمعیت',
		'unit'       => 'نفر/کیلومتر مربع',
		'unit_long'  => 'نفر در هر کیلومتر مربع',
		'decimals'   => 1,
		'group'      => 'population',
		'levels'     => array( 'county' ),
		'hidden'     => true,
		'definition' => 'جمعیت تقسیم بر مساحت (در واحد پذیرش تست).',
	);
	foreach ( $sa_data['counties'] as $sa_slug => $sa_row ) {
		$sa_data['counties'][ $sa_slug ]['density'] = ( 'tehran-city' === $sa_slug ) ? 11800.0 : 50.0;
	}
	return $sa_data;
};

/* Harness ------------------------------------------------------------------------------ */

$sa_lfs_checks   = 0;
$sa_lfs_failures = 0;

function sa_lfs_assert( $condition, $message ) {
	global $sa_lfs_checks, $sa_lfs_failures;
	++$sa_lfs_checks;
	if ( $condition ) {
		return;
	}
	++$sa_lfs_failures;
	echo "FAIL: {$message}\n";
}

/** Raw file contents of the child theme. */
function sa_lfs_file( $relative ) {
	return (string) file_get_contents( SA_CHILD_DIR . $relative );
}

/* 1 — the overlay rides on the generated dataset ---------------------------------------- */

$_GET = array();

$data       = sa_rankings_data();
$indicators = sa_rankings_indicators();
$national   = sa_rankings_national();
$meta       = sa_rankings_meta();

sa_lfs_assert( 44 === count( array_diff_key( $indicators, array( 'density' => true ) ) ), 'the overlays yield 44 live indicators (plus the hidden test one: ' . count( $indicators ) . ')' );
sa_lfs_assert( isset( $indicators['density'] ), 'the hidden acceptance indicator reached the dataset through the filter' );
sa_lfs_assert( isset( $indicators['lfs_unemployment'] ), 'lfs_unemployment exists' );
sa_lfs_assert( isset( $indicators['unemployment_rate'] ), 'the census unemployment indicator is untouched' );
sa_lfs_assert( 'بازار کار — طرح آمارگیری نیروی کار' === sa_rankings_groups()['lfs'], 'the new group exists' );
sa_lfs_assert( 7.8 === $national['lfs_unemployment'], 'national unemployment is 7.8' );
sa_lfs_assert( 79926270 === $national['population'], 'the census national total is untouched' );
sa_lfs_assert( 'تابستان ۱۴۰۵' === $meta['lfs_period'], 'the period metadata is the summer 1405 quarter' );
sa_lfs_assert( false !== strpos( $meta['lfs_source_url'], 'amar.org.ir' ), 'the source URL points at the Statistical Centre PDF' );
sa_lfs_assert( 'lfs' === $indicators['lfs_unemployment']['source'] && true === $indicators['lfs_unemployment']['precise'] && 1 === $indicators['lfs_unemployment']['decimals'], 'the indicator is marked precise with one decimal' );
sa_lfs_assert( array( 'province' ) === $indicators['lfs_unemployment']['levels'], 'the indicator exists at province level only' );
sa_lfs_assert( 'asc' === $indicators['lfs_unemployment']['direction'], 'the indicator defaults to ascending (lowest rate first)' );

$sa_lfs_values = array(
	'east-azerbaijan'        => 7.6,
	'west-azerbaijan'        => 5.7,
	'ardabil'                => 6.3,
	'isfahan'                => 11.3,
	'alborz'                 => 11.6,
	'ilam'                   => 9.0,
	'bushehr'                => 8.8,
	'tehran'                 => 6.4,
	'chaharmahal-bakhtiari'  => 7.6,
	'south-khorasan'         => 3.8,
	'razavi-khorasan'        => 7.5,
	'north-khorasan'         => 5.3,
	'khuzestan'              => 11.1,
	'zanjan'                 => 6.3,
	'semnan'                 => 6.5,
	'sistan-baluchestan'     => 7.6,
	'fars'                   => 8.0,
	'qazvin'                 => 6.3,
	'qom'                    => 8.6,
	'kurdistan'              => 8.8,
	'kerman'                 => 7.7,
	'kermanshah'             => 8.3,
	'kohgiluyeh-boyer-ahmad' => 9.1,
	'golestan'               => 8.6,
	'gilan'                  => 7.0,
	'lorestan'               => 7.7,
	'mazandaran'             => 6.0,
	'markazi'                => 6.8,
	'hormozgan'              => 9.3,
	'hamadan'                => 4.7,
	'yazd'                   => 6.6,
);
sa_lfs_assert( 31 === count( $sa_lfs_values ), 'the fixture lists all 31 provinces' );
$sa_lfs_data_ok = true;
foreach ( $sa_lfs_values as $sa_slug => $sa_value ) {
	$row = sa_rankings_row( 'province', $sa_slug );
	if ( ! $row || ! isset( $row['lfs_unemployment'] ) || (float) $row['lfs_unemployment'] !== $sa_value ) {
		$sa_lfs_data_ok = false;
		echo "  mismatch: {$sa_slug}\n";
	}
}
sa_lfs_assert( $sa_lfs_data_ok, 'all 31 province values match the validated summer-1405 table' );

/* 2 — ranks, ties and labels ------------------------------------------------------------ */

$sa_full = sa_rankings_lfs_full();
sa_lfs_assert( 31 === count( $sa_full ), 'the ranking holds all 31 provinces' );
sa_lfs_assert( 'south-khorasan' === $sa_full[0]['slug'] && 1 === $sa_full[0]['rank'], 'the lowest rate ranks first (South Khorasan 3.8)' );
sa_lfs_assert( 'alborz' === $sa_full[30]['slug'] && 31 === $sa_full[30]['rank'], 'the highest rate ranks last (Alborz 11.6)' );
sa_lfs_assert( 3.8 === $sa_full[0]['value'] && 11.6 === $sa_full[30]['value'], 'values keep their decimals in the ranking' );

$sa_rank_rows = array();
foreach ( $sa_full as $sa_item ) {
	$sa_rank_rows[ $sa_item['slug'] ] = $sa_item['rank'];
}
sa_lfs_assert( 6 === $sa_rank_rows['ardabil'] && 6 === $sa_rank_rows['zanjan'] && 6 === $sa_rank_rows['qazvin'], 'the three 6.3 provinces share rank 6' );
sa_lfs_assert( 9 === $sa_rank_rows['tehran'], 'the next value (6.4) takes rank 9, not 7' );
sa_lfs_assert( 22 === $sa_rank_rows['qom'] && 22 === $sa_rank_rows['golestan'], 'the two 8.6 provinces share rank 22' );
sa_lfs_assert( 24 === $sa_rank_rows['bushehr'], 'the next value (8.8) takes rank 24' );

$sa_fars = sa_rankings_lfs_province( 'fars' );
sa_lfs_assert( 20 === $sa_fars['rank'] && 31 === $sa_fars['total'] && 8.0 === (float) $sa_fars['value'], 'Fars: rank 20 of 31 at 8.0' );
sa_lfs_assert( 11 === $sa_fars['better'], 'Fars is better than 11 provinces (31 − 20)' );
sa_lfs_assert( array() === $sa_fars['peers'], 'Fars has no tie at 8.0' );
$sa_tehran = sa_rankings_lfs_province( 'tehran' );
sa_lfs_assert( array() === $sa_tehran['peers'] && 22 === $sa_tehran['better'], 'Tehran (rank 9, untied) is better than 22 provinces (31 - 9)' );
$sa_ard = sa_rankings_lfs_province( 'ardabil' );
sa_lfs_assert( 2 === count( $sa_ard['peers'] ) && in_array( 'زنجان', $sa_ard['peers'], true ) && in_array( 'قزوین', $sa_ard['peers'], true ), 'Ardabil names its two 6.3 peers' );
sa_lfs_assert( 23 === $sa_ard['better'], 'Ardabil (rank 6, 2 peers) is strictly better than 23 provinces (31 - 6 - 2)' );
$sa_ea = sa_rankings_lfs_province( 'east-azerbaijan' );
sa_lfs_assert( 14 === $sa_ea['better'] && 2 === count( $sa_ea['peers'] ), 'East Azerbaijan (rank 15, 2 peers) is strictly better than 14 provinces' );
$sa_first = sa_rankings_lfs_province( 'south-khorasan' );
sa_lfs_assert( 30 === $sa_first['better'], 'South Khorasan (rank 1, untied) is better than 30 provinces' );
$sa_payload_check = sa_rankings_lfs_payload();
sa_lfs_assert( 23 === $sa_payload_check['provinces']['ardabil'][3] && 14 === $sa_payload_check['provinces']['east-azerbaijan'][3], 'JS payload `better` counts match PHP tie math' );
$sa_last = sa_rankings_lfs_province( 'alborz' );
sa_lfs_assert( 0 === $sa_last['better'] && 31 === $sa_last['rank'], 'Alborz is better than nobody (last rank)' );

sa_lfs_assert( '۱۰٫۶٪' === sa_rankings_value_label( 'lfs_unemployment', 10.6 ), 'the precise label keeps one decimal (۱۰٫۶٪)' );
sa_lfs_assert( '۶٫۰٪' === sa_rankings_value_label( 'lfs_unemployment', 6 ), 'an integer value still prints one decimal (۶٫۰٪)' );
sa_lfs_assert( '۷٫۴ درصد' === sa_rankings_value_label( 'lfs_unemployment', 7.4, true ), 'the long unit keeps the decimal too' );
sa_lfs_assert( '۱۳٪' === sa_rankings_value_label( 'unemployment_rate', 12.6 ), 'census rates still round to whole numbers' );
sa_lfs_assert( false !== strpos( sa_rankings_plain( 'lfs_unemployment', 7.4 ), 'بیکار' ), 'the plain reading explains the survey rate' );

/* 3 — the finder ------------------------------------------------------------------------ */

sa_lfs_assert( array( 'slug' => 'fars', 'matches' => array(), 'via' => 'county' ) === sa_rankings_find_province( 'شیراز' ), 'شیراز resolves to Fars through its county' );
sa_lfs_assert( 'tehran' === sa_rankings_find_province( 'تهران' )['slug'] && 'name' === sa_rankings_find_province( 'تهران' )['via'], 'تهران resolves as a province name' );
sa_lfs_assert( 'fars' === sa_rankings_find_province( 'فارس' )['slug'], 'فارس resolves as a province name' );
sa_lfs_assert( 'kerman' === sa_rankings_find_province( 'کرمان' )['slug'], 'کرمان resolves to the province, not the county' );
sa_lfs_assert( 'east-azerbaijan' === sa_rankings_find_province( 'تبریز' )['slug'] && 'county' === sa_rankings_find_province( 'تبریز' )['via'], 'تبریز resolves to East Azerbaijan through its county' );
sa_lfs_assert( 'lorestan' === sa_rankings_find_province( 'خرمآباد' )['slug'], 'خرمآباد resolves to Lorestan' );
sa_lfs_assert( 'south-khorasan' === sa_rankings_find_province( 'بیرجند' )['slug'], 'بیرجند resolves to South Khorasan' );
$sa_az = sa_rankings_find_province( 'آذربایجان' );
sa_lfs_assert( '' === $sa_az['slug'] && array( 'east-azerbaijan', 'west-azerbaijan' ) === $sa_az['matches'], 'آذربایجان offers both provinces as candidates' );
$sa_kh = sa_rankings_find_province( 'خراسان' );
sa_lfs_assert( '' === $sa_kh['slug'] && 3 === count( $sa_kh['matches'] ), 'خراسان offers the three Khorasan provinces' );
sa_lfs_assert( '' === sa_rankings_find_province( 'ززززز' )['slug'] && array() === sa_rankings_find_province( 'ززززز' )['matches'], 'an unknown name resolves to nothing' );

sa_lfs_assert( sa_rankings_search_key( 'کـُرمان' ) === sa_rankings_search_key( 'کرمان' ), 'kashida and harakat do not change the search key' );
sa_lfs_assert( sa_rankings_search_key( "شـِیراز\u{200c}" ) === sa_rankings_search_key( 'شیراز' ), 'kashida, kasra and ZWNJ are all ignored' );

/* 4 — request args: the census default, the level rule, the direction -------------------- */

$_GET = array();
$sa_args = sa_rankings_request_args();
sa_lfs_assert( 'county' === $sa_args['level'] && 'population' === $sa_args['indicator'] && 'desc' === $sa_args['direction'], 'the clean URL still asks for the census county table' );
sa_lfs_assert( ! array_key_exists( 'lfs', $sa_args ) && ! array_key_exists( 'sa_lfs_csv', $sa_args ), 'request_args carries no lfs key — the robots guard cannot see one' );
sa_lfs_assert( array( 'county', 'population', '', '', '', true ) === array( $sa_args['level'], $sa_args['indicator'], $sa_args['province'], $sa_args['query'], $sa_args['highlight'], $sa_args['auto_page'] ), 'the six fields the robots guard compares are unchanged' );

$_GET = array( 'indicator' => 'lfs_unemployment' );
$sa_args = sa_rankings_request_args();
sa_lfs_assert( 'province' === $sa_args['level'] && 'lfs_unemployment' === $sa_args['indicator'] && 'asc' === $sa_args['direction'], 'an indicator-only URL follows the indicator to the province level, ascending' );

$_GET = array( 'indicator' => 'lfs_unemployment', 'dir' => 'desc' );
$sa_args = sa_rankings_request_args();
sa_lfs_assert( 'desc' === $sa_args['direction'], 'an explicit dir wins over the indicator default' );

$_GET = array( 'level' => 'county', 'indicator' => 'lfs_unemployment' );
$sa_args = sa_rankings_request_args();
sa_lfs_assert( 'county' === $sa_args['level'] && 'population' === $sa_args['indicator'], 'a level that cannot hold the indicator falls back to the census default' );

$_GET = array( 'indicator' => 'nope' );
$sa_args = sa_rankings_request_args();
sa_lfs_assert( 'population' === $sa_args['indicator'] && 'county' === $sa_args['level'], 'an unknown indicator falls back safely' );

/* 5 — sections: hero, card, list, map, feedback, payload --------------------------------- */

$_GET = array( 'lfs' => 'شیراز' );
$sa_resolve = sa_rankings_lfs_resolve();
sa_lfs_assert( 'fars' === $sa_resolve['slug'] && 'county' === $sa_resolve['via'] && 'شیراز' === $sa_resolve['typed'], 'resolve() turns the typed city into the province' );

$sa_hero = sa_rankings_lfs_hero_html( $sa_resolve );
sa_lfs_assert( false !== strpos( $sa_hero, 'name="lfs"' ) && false !== strpos( $sa_hero, 'رتبه را نشان بده' ) && false !== strpos( $sa_hero, 'data-sa-lfs-search' ), 'the hero is a plain GET form with a submit button' );
sa_lfs_assert( false !== strpos( $sa_hero, 'value="شیراز"' ), 'the typed name comes back into the input' );

$sa_card = sa_rankings_lfs_card_html( 'fars' );
sa_lfs_assert( false !== strpos( $sa_card, 'استان فارس: رتبهٔ ۲۰ از ۳۱' ), 'the card states the rank in Persian digits' );
sa_lfs_assert( false !== strpos( $sa_card, 'نرخ بیکاری فارس ۸٫۰٪' ), 'the card states the rate with one decimal' );
sa_lfs_assert( false !== strpos( $sa_card, 'وضعش از ۱۱ استان دیگر بهتر است' ), 'the card says how many provinces are behind' );
sa_lfs_assert( false !== strpos( $sa_card, 'رقم کشوری' ) && false !== strpos( $sa_card, '۷٫۸٪ (+۰٫۴ نسبت به تابستان ۱۴۰۴)' ), 'the card shows the national figure and its change from the previous period' );
sa_lfs_assert( false !== strpos( $sa_card, 'دانلود جدول کامل (CSV)' ), 'the card links the CSV' );
$sa_card_last = sa_rankings_lfs_card_html( 'alborz' );
sa_lfs_assert( false !== strpos( $sa_card_last, 'از هیچ استان دیگری بهتر نیست' ), 'the last province gets the special sentence' );
sa_lfs_assert( '' === sa_rankings_lfs_card_html( 'nope' ) && '' === sa_rankings_lfs_card_html( '' ), 'an unknown or empty slug renders no card' );

$sa_message = sa_rankings_lfs_message_html( array( 'slug' => '', 'matches' => array( 'east-azerbaijan', 'west-azerbaijan' ), 'typed' => 'آذربایجان', 'via' => 'name' ) );
sa_lfs_assert( false !== strpos( $sa_message, 'چند استان با این نام پیدا شد' ) && false !== strpos( $sa_message, 'آذربایجان شرقی' ) && false !== strpos( $sa_message, 'آذربایجان غربی' ), 'ambiguity lists both candidates' );
$sa_message_empty = sa_rankings_lfs_message_html( array( 'slug' => '', 'matches' => array(), 'typed' => 'ززززز', 'via' => '' ) );
sa_lfs_assert( false !== strpos( $sa_message_empty, 'پیدا نشد' ), 'an unknown name gets a helpful message' );
sa_lfs_assert( '' === sa_rankings_lfs_message_html( array( 'slug' => 'fars', 'matches' => array(), 'typed' => 'شیراز', 'via' => 'county' ) ), 'no message once the card shows' );
// v2.55.11 (owner order 2026-12-27): the «?lfs=» suggestion links and the
// dynamic JS CSV link are nofollow, like the server-rendered CSV link.
sa_lfs_assert( 2 === substr_count( $sa_message, '?lfs=' ) && 2 === substr_count( $sa_message, '" rel="nofollow">' ), 'v2.55.11: LFS suggestion links (?lfs=) are nofollow' );
$sa_lfs_js = (string) file_get_contents( dirname( __DIR__ ) . '/assets/js/rankings.js' );
sa_lfs_assert( false !== strpos( $sa_lfs_js, '" download rel="nofollow">دانلود جدول کامل (CSV)</a>' ), 'v2.55.11: lfsCardHtml CSV link carries download + rel="nofollow"' );

$sa_list = sa_rankings_lfs_list_html( 'fars' );
sa_lfs_assert( 31 === substr_count( $sa_list, 'class="sa-lfs__row' ), 'the list holds all 31 rows' );
sa_lfs_assert( 31 === substr_count( $sa_list, 'data-province=' ), 'every row carries its province slug' );
sa_lfs_assert( false !== strpos( $sa_list, 'id="sa-lfs-row-fars" class="sa-lfs__row is-selected"' ), 'the selected row is marked' );
sa_lfs_assert( false !== strpos( $sa_list, 'همهٔ ۳۱ استان' ) && false !== strpos( $sa_list, 'دانلود CSV' ), 'the list header counts the provinces and offers the CSV' );
sa_lfs_assert( false !== strpos( $sa_list, 'amar.org.ir' ), 'the list carries the source line with the PDF link' );
sa_lfs_assert( false !== strpos( $sa_list, '<th scope="row">' ), 'row names are header cells for screen readers' );

$sa_map = sa_rankings_lfs_map_html( 'khuzestan' );
sa_lfs_assert( 31 === substr_count( $sa_map, 'class="sa-lfs__p' ), 'the map renders all 31 province paths' );
sa_lfs_assert( 31 === substr_count( $sa_map, '<title>' ), 'every province carries a tooltip title' );
sa_lfs_assert( 31 === substr_count( $sa_map, 'role="button" tabindex="0"' ), 'every province is keyboard-focusable' );
sa_lfs_assert( false !== strpos( $sa_map, 'data-province="khuzestan"' ) && false !== strpos( $sa_map, 'sa-lfs__q5' ) && false !== strpos( $sa_map, 'is-selected' ), 'Khuzestan sits in the worst bucket and is selected' );
sa_lfs_assert( false !== strpos( $sa_map, 'data-province="west-azerbaijan"' ) && false !== strpos( $sa_map, 'sa-lfs__q0' ), 'West Azerbaijan sits in the best bucket' );
sa_lfs_assert( 6 === substr_count( $sa_map, 'sa-lfs__swatch' ), 'the legend shows the six buckets' );
sa_lfs_assert( false !== strpos( $sa_map, 'viewBox="0 0 1404 1276"' ), 'the map keeps the built viewBox' );

$sa_feedback = sa_rankings_lfs_feedback_html();
sa_lfs_assert( false !== strpos( $sa_feedback, 'data-sa-lfs-vote="yes"' ) && false !== strpos( $sa_feedback, 'data-sa-lfs-vote="no"' ), 'the two vote buttons exist' );
sa_lfs_assert( false !== strpos( $sa_feedback, 'data-sa-lfs-report-open' ) && false !== strpos( $sa_feedback, 'maxlength="500"' ), 'the report form is capped at 500 characters' );
sa_lfs_assert( false !== strpos( $sa_feedback, 'nonce-sa_lfs_feedback' ), 'the feedback form carries a nonce' );

$sa_sections = sa_rankings_lfs_sections_html( array( 'slug' => 'fars', 'matches' => array(), 'typed' => 'شیراز', 'via' => 'county' ) );
sa_lfs_assert( 4 <= substr_count( $sa_sections, '<section' ), 'the sections block prints hero, card, map, list and feedback' );
sa_lfs_assert( 1 === substr_count( $sa_sections, 'id="sa-lfs-data"' ), 'the JSON payload is embedded once' );
$sa_sections_again = sa_rankings_lfs_sections_html( array( 'slug' => 'khuzestan', 'matches' => array(), 'typed' => 'اهواز', 'via' => 'county' ) );
sa_lfs_assert( 1 === substr_count( $sa_sections . $sa_sections_again, 'id="sa-lfs-data"' ), 'a second render does not embed the payload again' );

$sa_payload = array();
if ( preg_match( '/id="sa-lfs-data">(.*)<\/script>/s', $sa_sections, $sa_m ) ) {
	$sa_payload = json_decode( $sa_m[1], true );
}
sa_lfs_assert( is_array( $sa_payload ) && $sa_payload, 'the payload is valid JSON' );
sa_lfs_assert( 31 === count( $sa_payload['provinces'] ), 'the payload carries all 31 provinces' );
sa_lfs_assert( 460 <= count( $sa_payload['places'] ), 'the payload carries every province and county name (' . count( $sa_payload['places'] ) . ')' );
sa_lfs_assert( 7.8 === $sa_payload['national'] && 'lfs_unemployment' === $sa_payload['indicator'], 'the payload names the indicator and the national figure' );
sa_lfs_assert( false !== strpos( $sa_payload['csv'], 'sa_lfs_csv' ), 'the payload links the CSV endpoint' );
sa_lfs_assert( isset( $sa_payload['provinces']['fars'] ) && 20 === $sa_payload['provinces']['fars'][1] && 8.0 === (float) $sa_payload['provinces']['fars'][2] && 11 === $sa_payload['provinces']['fars'][3], 'the Fars card data matches the server card' );

/* 6 — CSV equals the page, sources, wiring, budget --------------------------------------- */

$sa_csv = sa_rankings_lfs_csv_rows();
sa_lfs_assert( 31 === count( $sa_csv ), 'the CSV has 31 data rows' );
sa_lfs_assert( array( 1, 'south-khorasan', 'خراسان جنوبی', '3.8' ) === array_slice( $sa_csv[0], 0, 4 ), 'the first CSV row is rank 1 with a dot decimal' );
sa_lfs_assert( array( 31, 'alborz', 'البرز', '11.6' ) === array_slice( $sa_csv[30], 0, 4 ), 'the last CSV row is Alborz 11.6' );
$sa_csv_match = true;
foreach ( $sa_csv as $i => $sa_row ) {
	if ( (int) $sa_row[0] !== (int) $sa_full[ $i ]['rank'] || $sa_row[1] !== $sa_full[ $i ]['slug'] || (float) $sa_row[3] !== (float) $sa_full[ $i ]['value'] ) {
		$sa_csv_match = false;
	}
}
sa_lfs_assert( $sa_csv_match, 'every CSV row equals the page row (rank, slug, value)' );
sa_lfs_assert( 'تابستان ۱۴۰۵' === $sa_csv[0][5] && 'مرکز آمار ایران' === $sa_csv[0][6], 'the CSV carries period and source' );

$sa_source = sa_rankings_source_html( 'lfs_unemployment' );
sa_lfs_assert( false !== strpos( $sa_source, 'amar.org.ir' ) && false !== strpos( $sa_source, 'تابستان ۱۴۰۵' ) && false !== strpos( $sa_source, '۷٫۸' ) && false === strpos( $sa_source, '..' ), 'the LFS source line names the PDF, the period and the national figure' );
sa_lfs_assert( false !== strpos( sa_rankings_source_html(), 'jalilian/iran2016census' ), 'the census source line is untouched' );
sa_lfs_assert( false !== strpos( sa_rankings_page_lead( 'lfs_unemployment' ), 'رتبهٔ ۳۱ استان' ), 'the LFS lead describes the ranking' );
sa_lfs_assert( false !== strpos( sa_rankings_page_lead(), 'سرشماری ۱۳۹۵' ), 'the census lead is untouched' );

$sa_lfs_inc = sa_lfs_file( 'inc/rankings-lfs.php' );
sa_lfs_assert( false !== strpos( $sa_lfs_inc, 'function sa_rankings_find_province(' ) && false !== strpos( $sa_lfs_inc, 'function sa_rankings_lfs_maybe_csv(' ) && false !== strpos( $sa_lfs_inc, "add_action( 'wp_ajax_nopriv_sa_lfs_vote'" ), 'the LFS include ships the finder, the CSV and the anonymous feedback handlers' );
$sa_functions = sa_lfs_file( 'functions.php' );
sa_lfs_assert( false !== strpos( $sa_functions, "'inc/rankings-lfs.php'" ), 'functions.php loads the LFS include' );
sa_lfs_assert( false !== strpos( sa_lfs_file( 'inc/rankings.php' ), 'sa_rankings_lfs_sections_html( sa_rankings_lfs_resolve() )' ), 'the content-filter fallback path prints the LFS sections too' );
$sa_template = sa_lfs_file( 'template-rankings.php' );
sa_lfs_assert( false !== strpos( $sa_template, 'sa_rankings_lfs_sections_html' ), 'the template prints the LFS sections' );
sa_lfs_assert( false !== strpos( $sa_template, "['indicator'] = \$sa_lfs_key" ), 'the template defaults the clean URL to the LFS indicator' );
sa_lfs_assert( false !== strpos( $sa_template, 'رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران' ), 'the template falls back to the broad Persian page title' );
$sa_js = sa_lfs_file( 'assets/js/rankings.js' );
sa_lfs_assert( false !== strpos( $sa_js, 'function initLfs(' ) && false !== strpos( $sa_js, 'sa-lfs-data' ) && false !== strpos( $sa_js, 'sa_lfs_vote' ), 'rankings.js drives the instant card, the suggestions and the feedback' );
sa_lfs_assert( false === strpos( $sa_js, 'http://' ) && false === strpos( $sa_js, 'https://' ), 'the script loads nothing external' );
$sa_css = sa_lfs_file( 'assets/css/rankings.css' );
sa_lfs_assert( false !== strpos( $sa_css, '.sa-lfs__card' ) && false !== strpos( $sa_css, '.sa-lfs__q5' ) && false !== strpos( $sa_css, '.sa-lfs__legend' ), 'the stylesheet styles the card, the map buckets and the legend' );

$sa_map_data = sa_lfs_file( 'data/rankings-map.php' );
sa_lfs_assert( 31 === substr_count( $sa_map_data, "' => 'M" ), 'the map data file holds 31 path groups' );
sa_lfs_assert( false !== strpos( $sa_map_data, 'ODbL' ), 'the map data file records the ODbL attribution obligation' );

$sa_budget = strlen( $sa_lfs_inc ) + strlen( $sa_map_data ) + strlen( sa_lfs_file( 'data/rankings-lfs.php' ) ) + strlen( $sa_js ) + strlen( $sa_css );
sa_lfs_assert( $sa_budget < 380 * 1024, 'the LFS code plus assets stay under 380 KB combined (' . round( $sa_budget / 1024 ) . ' KB)' );
sa_lfs_assert( strlen( $sa_map_data ) < 80 * 1024, 'the map data file stays under 80 KB (' . round( strlen( $sa_map_data ) / 1024 ) . ' KB)' );

/* 7 — a hidden indicator arrives through the data filter only ----------------------------- */
/* (registered before the first data() call — see the top of this file) */

$sa_ind = sa_rankings_indicators();
sa_lfs_assert( isset( $sa_ind['density'] ), 'the injected indicator reaches the dataset through the filter' );

$_GET = array();
$sa_select_county = sa_rankings_table_html( array_merge( sa_rankings_request_args(), array( 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) ) );
sa_lfs_assert( false === strpos( $sa_select_county, 'value="density"' ), 'a hidden indicator never appears in the dropdown' );
sa_lfs_assert( false === strpos( $sa_select_county, 'value="lfs_unemployment"' ), 'the county dropdown never offers the province-only rate' );

$_GET = array( 'indicator' => 'density' );
$sa_density_table = sa_rankings_table_html( array_merge( sa_rankings_request_args(), array( 'base_url' => 'https://sarzaminaryan.ir/rankings/', 'jump' => true ) ) );
sa_lfs_assert( false !== strpos( $sa_density_table, 'id="sa-rank-table"' ) && false !== strpos( $sa_density_table, 'tehran-city' ), 'the hidden indicator renders its rows from the URL alone' );

$_GET = array( 'indicator' => 'lfs_unemployment' );
$sa_lfs_table = sa_rankings_table_html( array_merge( sa_rankings_request_args(), array( 'base_url' => 'https://sarzaminaryan.ir/rankings/' ) ) );
sa_lfs_assert( false !== strpos( $sa_lfs_table, 'طرح آمارگیری نیروی کار · تابستان ۱۴۰۵' ), 'the LFS table banner carries the period as its kicker' );
sa_lfs_assert( false !== strpos( $sa_lfs_table, '۱۱٫۶٪' ) || false !== strpos( $sa_lfs_table, '۳٫۸٪' ), 'the table prints one-decimal rates' );
sa_lfs_assert( false !== strpos( $sa_lfs_table, 'amar.org.ir' ), 'the table carries the LFS source line' );

$_GET = array();

/* 8 — v2.50.5 F13 regressions & F15 front-page banner ----------------------------------- */

$sa_map_rendered = sa_rankings_lfs_map_html( '' );
sa_lfs_assert( false !== strpos( $sa_map_rendered, 'OpenStreetMap' ) && false !== strpos( $sa_map_rendered, 'ODbL' ), 'rendered map HTML prints the required OpenStreetMap ODbL attribution' );

$sa_card_tehran = sa_rankings_lfs_card_html( 'tehran' );
sa_lfs_assert( false !== strpos( $sa_card_tehran, '۲۲ استان دیگر' ) && false === strpos( $sa_card_tehran, '  با ' ), 'Tehran card prints ۲۲ with no double space before peer sentence' );

sa_lfs_assert( 2 === substr_count( $sa_lfs_inc, ", ',', '\"', '' )" ), 'both fputcsv() calls pass explicit empty $escape for PHP 8.4 safety' );
sa_lfs_assert( false !== strpos( $sa_lfs_inc, 'X-Robots-Tag: noindex, nofollow' ) && false !== strpos( $sa_lfs_inc, 'litespeed_control_set_nocache' ), 'CSV endpoint sets X-Robots-Tag and disables LiteSpeed caching' );

$sa_rankings_inc = sa_lfs_file( 'inc/rankings.php' );
sa_lfs_assert( false !== strpos( $sa_rankings_inc, 'sa-rank-page sa-rank-page--embed' ) && false !== strpos( $sa_rankings_inc, 'function sa_rankings_template_include(' ) && false !== strpos( $sa_rankings_inc, 'function sa_rankings_filter_title(' ), 'rankings.php wraps embedded LFS HTML, binds template-rankings for empty pages, and filters English Rankings title' );

$GLOBALS['sa_rank_page'] = true;
$_GET = array();
$sa_r_clean = sa_rankings_robots( array( 'index' => true, 'follow' => true ) );
sa_lfs_assert( ! empty( $sa_r_clean['index'] ) && empty( $sa_r_clean['noindex'] ), 'robots keeps clean /rankings/ indexable' );
foreach ( array( array( 'lfs' => 'fars' ), array( 'sa_lfs_csv' => '1' ), array( 'indicator' => 'population' ), array( 'lfs' => array( 'x' ) ) ) as $sa_q ) {
	$_GET   = $sa_q;
	$sa_rq  = sa_rankings_robots( array( 'index' => true, 'follow' => true, 'max-image-preview' => 'large', 'max-snippet' => '-1', 'max-video-preview' => '-1' ) );
	sa_lfs_assert( ! isset( $sa_rq['index'], $sa_rq['max-image-preview'], $sa_rq['max-snippet'], $sa_rq['max-video-preview'] ) && ! empty( $sa_rq['noindex'] ) && ! empty( $sa_rq['follow'] ), 'robots marks filtered/LFS URL as pure noindex,follow' );
}
sa_lfs_assert( false !== strpos( $sa_rankings_inc, "add_filter( 'wp_robots', 'sa_rankings_robots', 30 )" ), 'sa_rankings_robots runs at priority 30 after sa_seo_robots (20)' );
sa_lfs_assert( 'رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران' === sa_rankings_filter_title( 'Rankings', 8227 ), 'filter_title replaces legacy English Rankings heading on page 8227' );
sa_lfs_assert( 'درباره ما' === sa_rankings_filter_title( 'درباره ما', 5 ), 'filter_title leaves other pages untouched' );
$_GET = array();
$GLOBALS['sa_rank_page'] = false;

sa_lfs_assert( false !== strpos( $sa_js, "insertAdjacentHTML( 'afterend', html )" ), 'lfsSelect inserts the first card after .sa-lfs__hero instead of replacing it' );

$sa_front = sa_lfs_file( 'front-page.php' );
sa_lfs_assert( false !== strpos( $sa_front, 'class="sa-fp-rank-banner"' ) && false !== strpos( $sa_front, 'sa_rankings_page_url()' ) && false === strpos( $sa_front, '<img' ), 'F15 front-page banner links via helper, stays pure HTML/CSS with zero <img>' );
sa_lfs_assert( false === strpos( $sa_front, 'رتبه‌بندی نرخ بیکاری' ) && false !== strpos( $sa_front, 'رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران' ), 'front-page banner uses the broad multi-indicator title instead of unemployment-only' );
sa_lfs_assert( false === strpos( $sa_front, 'تابستان ۱۴۰۴' ) && false !== strpos( $sa_front, 'sa_rankings_lfs_period_label' ), 'v2.50.21: front-page banner reads LFS period dynamically instead of hardcoding Summer 1404' );
$sa_lfs_src_21 = sa_lfs_file( 'inc/rankings-lfs.php' );
$sa_tpl_src_21 = sa_lfs_file( 'template-rankings.php' );
sa_lfs_assert( false === strpos( $sa_lfs_src_21, 'summer-1404' ), 'v2.51.0: the CSV download name carries no hardcoded quarter' );
sa_lfs_assert( false === strpos( $sa_lfs_src_21, 'تابستان ۱۴۰۴' ) && false === strpos( $sa_tpl_src_21, 'تابستان ۱۴۰۴' ), 'v2.50.21: inc/rankings-lfs.php and template-rankings.php contain zero hardcoded Summer 1404 literals' );
$sa_lfs_meta_21 = sa_rankings_lfs_meta();
sa_lfs_assert( 'B' === (string) ( $sa_lfs_meta_21['lfs_confidence'] ?? '' ) && array_key_exists( 'lfs_prev_period', $sa_lfs_meta_21 ) && array_key_exists( 'lfs_prev_national', $sa_lfs_meta_21 ), 'v2.50.21: rankings-lfs.php exposes lfs_confidence=B (press table, PDF check pending) and optional prev_period/prev_national keys' );

/* v2.50.8: LFS disambiguation, lead accuracy, single table & Dataset distribution ------- */
$sa_fars_detail = sa_rankings_detail_html( 'province', 'fars', (array) sa_rankings_row( 'province', 'fars' ), true );
sa_lfs_assert( false !== strpos( $sa_fars_detail, '(سرشماری ۱۳۹۵)' ) && false !== strpos( $sa_fars_detail, '(تابستان ۱۴۰۵)' ), 'v2.50.8: province detail labels census vs LFS unemployment rows' );
$sa_lead_lfs = sa_rankings_page_lead( 'population' );
sa_lfs_assert( false !== strpos( $sa_lead_lfs, '۱۴ شاخص سرشماری ۱۳۹۵، ۱ شاخص طرح آمارگیری نیروی کار' ) && false !== strpos( $sa_lead_lfs, '۲۹ شاخص تکمیلی و محاسبه‌شده' ), 'v2.50.22: lead distinguishes 14 census + 1 LFS + 29 supplementary/computed irangeo indicators' );
$_GET                                 = array();
$GLOBALS['sa_rankings_table_printed'] = false;
$GLOBALS['sa_rank_page']              = true;
$sa_clean_page_out                    = sa_rankings_page_content( '' );
sa_lfs_assert( 1 === substr_count( $sa_clean_page_out, '<table' ), 'v2.50.8: clean fallback /rankings/ renders the 31-province LFS table only once' );
$GLOBALS['sa_rank_page']              = false;

/* Report -------------------------------------------------------------------------------- */

if ( $sa_lfs_failures > 0 ) {
	echo "\n{$sa_lfs_failures} LFS guard(s) failed\n";
	exit( 1 );
}

echo "PASS: labour-force survey overlay, finder, sections, CSV and wiring ({$sa_lfs_checks} checks)\n";

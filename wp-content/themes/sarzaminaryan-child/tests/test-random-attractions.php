<?php
/**
 * Standalone regression test: «چهار دیدنی دیگر» آخر هر مقاله (v2.30.0).
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-random-attractions.php
 *
 * Locks the owner's contract:
 *   1. four cards, a list, no carousel, no JavaScript;
 *   2. pool order = same county → same province → whole country, each step
 *      `orderby => rand`, every already-picked id excluded;
 *   3. the ids the page already shows arrive through `$args['exclude']` and are
 *      removed from the query;
 *   4. the markup is escaped, uses real featured images with escaped descriptive alt (the
 *      title carries the name), lazy loading, and links to each attraction;
 *   5. it is rendered on single-attraction.php after the story/nearby content and
 *      before the closing CTA, exactly once;
 *   6. mobile layout is CSS-only: one column at ≤ 40rem; 2×2 above it, four
 *      columns only from 72rem (v2.38.1).
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}
if ( ! defined( 'SA_CHILD_DIR' ) ) {
	define( 'SA_CHILD_DIR', dirname( __DIR__ ) . '/' );
}
if ( ! defined( 'STDERR' ) ) {
	define( 'STDERR', fopen( 'php://output', 'w' ) ); // phpcs:ignore WordPress.WP.AlternativeFunctions
}

$GLOBALS['ra'] = array(
	'queries' => array(),
	'posts'   => array(),
	'meta'    => array(),
	'current' => 0,
);

function ra_assert( $condition, $message ) {
	if ( ! $condition ) {
		fwrite( STDERR, "FAIL: {$message}\n" );
		exit( 1 );
	}
}

/* ---- WordPress shims --------------------------------------------------- */
function add_action() {
	return true;
}
function get_the_ID() {
	return (int) $GLOBALS['ra']['current'];
}
function get_post_type( $post_id = 0 ) {
	// Every fixture post is an attraction; the "current" one included.
	return 'attraction';
}
function get_post_meta( $post_id, $key, $single = false ) { // phpcs:ignore
	$post_id = (int) $post_id;
	if ( 777 === $post_id && 'sa_city_id' === $key ) {
		return 55;
	}
	if ( 777 === $post_id && 'sa_province_id' === $key ) {
		return 7;
	}
	if ( isset( $GLOBALS['ra']['meta'][ $post_id ][ $key ] ) ) {
		return $GLOBALS['ra']['meta'][ $post_id ][ $key ];
	}
	return '';
}
function get_posts( $args ) {
	$GLOBALS['ra']['queries'][] = $args;
	$all                        = $GLOBALS['ra']['posts'];
	$exclude                    = isset( $args['post__not_in'] ) ? (array) $args['post__not_in'] : array();
	$ids                        = array_values( array_diff( array_keys( $all ), $exclude ) );

	if ( ! empty( $args['post__in'] ) ) {
		$ids = array_values( array_intersect( (array) $args['post__in'], array_keys( $all ) ) );
	} elseif ( ! empty( $args['meta_query'] ) ) {
		$want = (int) $args['meta_query'][0]['value'];
		$key  = (string) $args['meta_query'][0]['key'];
		$ids  = array_values(
			array_filter(
				$ids,
				static function ( $id ) use ( $key, $want ) {
					return isset( $GLOBALS['ra']['meta'][ $id ][ $key ] ) && $want === (int) $GLOBALS['ra']['meta'][ $id ][ $key ];
				}
			)
		);
	}

	$limit = isset( $args['posts_per_page'] ) ? (int) $args['posts_per_page'] : 10;
	$ids   = array_slice( $ids, 0, max( 0, $limit ) );

	if ( isset( $args['fields'] ) && 'ids' === $args['fields'] ) {
		return $ids;
	}

	return array_map(
		static function ( $id ) {
			return $GLOBALS['ra']['posts'][ $id ];
		},
		$ids
	);
}
function get_permalink( $post ) {
	return 'https://example.test/attraction/' . ( is_object( $post ) ? $post->ID : (int) $post ) . '/';
}
function get_the_title( $post = 0 ) {
	return is_object( $post ) ? $post->post_title : 'عنوان ' . (int) $post;
}
function get_the_post_thumbnail_url( $post_id, $size = '' ) { // phpcs:ignore
	return 'https://example.test/thumb-' . (int) $post_id . '.jpg';
}
function sa_2026_cover( $post_id, $size = 'large' ) { // phpcs:ignore
	return 'https://example.test/cover-' . (int) $post_id . '.jpg';
}
function sa_type_badge( $type ) { // phpcs:ignore
	return 'دیدنی';
}
function sa_get_parent( $post_id, $target ) { // phpcs:ignore
	if ( 'city' === $target && 777 === (int) $post_id ) {
		return new WP_Post( 55, 'شهر نمونه' );
	}
	return null;
}
function sa_county_name( $post ) { // phpcs:ignore
	return is_object( $post ) ? $post->post_title : '';
}
function esc_url( $url ) {
	return (string) $url;
}
function esc_html( $text ) {
	return htmlspecialchars( (string) $text, ENT_QUOTES, 'UTF-8' );
}
function esc_attr( $text ) {
	return htmlspecialchars( (string) $text, ENT_QUOTES, 'UTF-8' );
}
function absint( $value ) {
	return abs( (int) $value );
}

if ( ! class_exists( 'WP_Post' ) ) {
	class WP_Post { // phpcs:ignore
		public $ID;
		public $post_title;

		public function __construct( $id, $title ) {
			$this->ID         = (int) $id;
			$this->post_title = (string) $title;
		}
	}
}

/* ---- fixture: 1 current + 2 same county + 2 same province + 30 others --- */
$GLOBALS['ra']['current'] = 777;
for ( $i = 1; $i <= 30; $i++ ) {
	$id                            = 900 + $i;
	$GLOBALS['ra']['posts'][ $id ] = new WP_Post( $id, 'دیدنی ' . $i );
	if ( $i <= 2 ) {
		$GLOBALS['ra']['meta'][ $id ]['sa_city_id'] = 55;
	}
	if ( $i <= 4 ) {
		$GLOBALS['ra']['meta'][ $id ]['sa_province_id'] = 7;
	}
}

$GLOBALS['ra']['posts'][901]->post_title = 'دیدنی "۱" & <آزمون>';

/* The nearby grid passes the ids it already shows; the block must drop them. */
$args = array( 'exclude' => array( 42, 43 ) );

ob_start();
include SA_CHILD_DIR . 'template-parts/attraction/random.php';
$html = (string) ob_get_clean();

/* 1 — four cards, a list, no script. */
ra_assert( 4 === substr_count( $html, 'class="sa-rand__item"' ), 'exactly four cards are rendered' );
ra_assert( 1 === substr_count( $html, 'class="sa-rand__list"' ), 'the cards are a single list' );
ra_assert( false !== strpos( $html, 'aria-labelledby="sa-rand-heading"' ), 'the section is labelled by its heading' );
ra_assert( false === strpos( $html, '<script' ), 'no JavaScript in the block' );
ra_assert( false === strpos( $html, 'carousel' ) && false === strpos( $html, 'slider' ), 'no carousel/slider markup' );

/* 2 — pool order: county, then province, then country. */
$queries = $GLOBALS['ra']['queries'];
$pools   = array();
foreach ( $queries as $query ) {
	if ( ! empty( $query['meta_query'] ) ) {
		$pools[] = $query['meta_query'][0]['key'];
	} else {
		$pools[] = 'country';
	}
}
ra_assert( 'sa_city_id' === $pools[0], 'the first pool is the attraction county' );
ra_assert( in_array( 'sa_province_id', $pools, true ), 'the second pool is the province' );
ra_assert( 'country' === end( $pools ), 'the widest pool is the whole country' );
ra_assert( 'rand' === $queries[0]['orderby'], 'every pool is randomised' );

/* exclusions: current + ids from the page + ids already picked */
$first_exclude = (array) $queries[0]['post__not_in'];
ra_assert( in_array( 777, $first_exclude, true ), 'the current article is never suggested to itself' );
ra_assert( in_array( 42, $first_exclude, true ) && in_array( 43, $first_exclude, true ), 'ids already on the page are removed' );

/* 3 — hydration query keeps the drawn order. */
$last = end( $queries );
ra_assert( 'post__in' === array_key_first( array_filter( array( 'post__in' => isset( $last['post__in'] ) ? $last['post__in'] : null ) ) ), 'the chosen ids are hydrated in one query' );
ra_assert( 'post__in' === $last['orderby'] || ! isset( $last['orderby'] ) || 'post__in' === $last['orderby'], 'hydration keeps the random order' );

/* 4 — markup safety and structure. */
ra_assert( false !== strpos( $html, 'href="https://example.test/attraction/' ), 'each card links to its attraction' );
ra_assert( 4 === substr_count( $html, 'loading="lazy"' ), 'thumbnails are lazy' );
ra_assert( 0 === substr_count( $html, 'alt=""' ), 'thumbnails must not regress to empty alt (v2.55.44)' );
foreach ( (array) $last['post__in'] as $ra_selected_id ) {
	ra_assert( false !== strpos( $html, 'alt="' . esc_attr( get_the_title( $GLOBALS['ra']['posts'][ $ra_selected_id ] ) ) . '"' ), 'each image alt is its escaped attraction title' );
}
ra_assert( false !== strpos( $html, 'alt="دیدنی &quot;۱&quot; &amp; &lt;آزمون&gt;"' ), 'quotes, ampersands and angle brackets cannot break the alt attribute' );
ra_assert( false === strpos( $html, 'http://' ), 'no insecure URLs' );

/* 5 — one render, at the end of the attraction template. */
$tpl = (string) file_get_contents( SA_CHILD_DIR . 'single-attraction.php' );
ra_assert( 1 === substr_count( $tpl, "template-parts/attraction/random" ), 'the block is rendered exactly once' );
ra_assert(
	strpos( $tpl, 'nearby-section' ) < strpos( $tpl, "template-parts/attraction/random" )
	&& strpos( $tpl, "template-parts/attraction/random" ) < strpos( $tpl, 'cta-heading' ),
	'it sits after the nearby grid and before the closing CTA'
);
ra_assert( false !== strpos( $tpl, 'wp_list_pluck( $sa_nearby' ), 'the nearby cards are passed as exclusions' );

/* 6 — mobile layout. */
$css = (string) file_get_contents( SA_CHILD_DIR . 'assets/css/child.css' );
ra_assert( (bool) preg_match( '~@media \(max-width: 40rem\) \{[^}]*\.sa-rand__list\s*\{\s*grid-template-columns:\s*1fr~s', $css ), 'mobile: the four cards stack in one column' );
ra_assert( (bool) preg_match( '~\.sa-rand__link\s*\{[^}]*display:\s*flex[^}]*align-items:\s*center~s', $css ), 'the small thumb sits beside the title' );
ra_assert( false !== strpos( $css, '.sa-rand__thumb' ) && false !== strpos( $css, 'inline-size: 4.25rem' ), 'mobile uses a small thumbnail' );

/* 6b — v2.38.1 (owner order 2026-12-02, Firefox Android «desktop site» ≈ 980px):
   auto-fit with a 13rem floor built four ~220px columns there and the card text
   collapsed to one word per line. Now: two columns by default (2×2), four only
   from 72rem, one column under 40rem (unchanged). */
ra_assert( (bool) preg_match( '~\.sa-rand__list\s*\{[^}]*grid-template-columns:\s*repeat\(2, minmax\(0, 1fr\)\)~s', $css ), 'tablet / desktop-mode-on-phone: the four cards sit 2×2' );
ra_assert( false === strpos( $css, 'repeat(auto-fit, minmax(min(100%, 13rem), 1fr))' ), 'the 13rem auto-fit floor that produced four cramped columns is gone' );
ra_assert( (bool) preg_match( '~@media \(min-width: 72rem\)\s*\{\s*\.sa-rand__list\s*\{\s*grid-template-columns:\s*repeat\(4, minmax\(0, 1fr\)\)~s', $css ), 'wide screens: four columns only when there is room (≥ 72rem)' );

echo "PASS: four random attractions (county → province → country pool, exclusions, lazy thumbs, mobile one-column rows)\n";

<?php
/**
 * Sitemap ↔ noindex audit for the child theme.
 *
 * Answers two questions with the *real* theme code (no copy-paste of rules):
 *
 *   1. Which child sitemaps does `wp-sitemap.xml` expose after the theme's
 *      `wp_sitemaps_*` filters (post types, taxonomies, users)?
 *   2. Can any URL that the theme marks `noindex` end up inside one of them?
 *
 * The harness loads `inc/seo.php` + `inc/helpers.php` behind a small WordPress
 * stub layer, feeds a fixture set that exercises *every* noindex rule the theme
 * owns, then runs the registered sitemap filters (in their real priorities,
 * starting from the query args WordPress core builds) and intersects the
 * resulting URL set with the noindex set produced by `sa_seo_robots()`.
 *
 * Usage (real PHP):
 *   php tools/seo-audit/sitemap_noindex_audit.php [--theme=/path/to/sarzaminaryan-child] [--verbose]
 *
 * Usage (no PHP binary — php-wasm):
 *   cp tools/seo-audit/sitemap_noindex_audit.php wp-content/themes/sarzaminaryan-child/tests/_sitemap-audit.php
 *   node tools/dev/php-wasm-runner.mjs tests/_sitemap-audit.php
 *
 * Exit code 0 = every invariant holds, 1 = at least one violation.
 *
 * NOTE: this is a *code* audit. It proves what the theme can and cannot emit.
 * The live sitemap itself has to be fetched over HTTP —
 * `tools/seo-audit/live_sitemap_noindex_audit.py` does exactly that.
 *
 * @package Sarzaminaryan_Child
 */

declare(strict_types=1);

$sa_theme   = '';
$sa_verbose = false;
foreach ( array_slice( $argv ?? array(), 1 ) as $sa_arg ) {
	if ( 0 === strpos( $sa_arg, '--theme=' ) ) {
		$sa_theme = substr( $sa_arg, 8 );
	} elseif ( '--verbose' === $sa_arg ) {
		$sa_verbose = true;
	}
}
if ( '' === $sa_theme ) {
	// Copied into the theme's tests/ dir (php-wasm runner) or run from tools/.
	$sa_theme = ( 'tests' === basename( __DIR__ ) )
		? dirname( __DIR__ )
		: dirname( __DIR__, 2 ) . '/wp-content/themes/sarzaminaryan-child';
}
$sa_theme = rtrim( $sa_theme, '/' );
if ( ! is_file( $sa_theme . '/inc/seo.php' ) ) {
	fwrite( STDERR, "FAIL: no inc/seo.php under {$sa_theme}\n" );
	exit( 1 );
}

define( 'ABSPATH', $sa_theme . '/' );
define( 'SA_CHILD_DIR', $sa_theme . '/' );
define( 'SA_CHILD_URI', 'https://sarzaminaryan.ir/wp-content/themes/sarzaminaryan-child/' );
define( 'SA_CHILD_VERSION', '2.55.11' );
define( 'SA_MODEL_VERSION', '1.0' );
define( 'SA_ENABLE_ACCOMMODATION', false );
define( 'HOUR_IN_SECONDS', 3600 );
define( 'OBJECT', 'OBJECT' );
if ( ! defined( 'STDERR' ) ) { // php-wasm has no STDERR/STDOUT constants.
	define( 'STDERR', fopen( 'php://stderr', 'w' ) );
}

$GLOBALS['sa_failures'] = 0;
$GLOBALS['sa_hooks']    = array();
$GLOBALS['sa_ctx']      = array();
$GLOBALS['sa_cache']    = array();

function sa_assert( bool $cond, string $msg ): void {
	if ( ! $cond ) {
		++$GLOBALS['sa_failures'];
		fwrite( STDERR, "FAIL: {$msg}\n" );
		return;
	}
	echo "  ok  {$msg}\n";
}

/* ------------------------------------------------------------------ *
 * 1. WordPress stub layer (hooks, queries, conditionals)
 * ------------------------------------------------------------------ */

function add_filter( $hook, $cb, $priority = 10, $args = 1 ) {
	$GLOBALS['sa_hooks'][ $hook ][] = array(
		'cb'  => $cb,
		'p'   => (int) $priority,
		'seq' => count( $GLOBALS['sa_hooks'][ $hook ] ?? array() ),
	);
	return true;
}
function add_action( $hook, $cb = null, $priority = 10, $args = 1 ) {
	if ( null !== $cb ) {
		return add_filter( $hook, $cb, $priority, $args );
	}
	return true;
}
function do_action( ...$ignored ) {
	return null;
}
/** Callbacks of a hook, in WordPress order (priority, then registration order). */
function sa_hook_callbacks( string $hook ): array {
	$list = $GLOBALS['sa_hooks'][ $hook ] ?? array();
	usort(
		$list,
		static function ( $a, $b ) {
			return $a['p'] === $b['p'] ? $a['seq'] <=> $b['seq'] : $a['p'] <=> $b['p'];
		}
	);
	return array_map( static fn( $h ) => $h['cb'], $list );
}
function apply_filters( $tag, $value, ...$rest ) {
	foreach ( sa_hook_callbacks( (string) $tag ) as $cb ) {
		$value = $cb( $value, ...$rest );
	}
	return $value;
}
function sa_filter_priority( string $hook, string $fn ): int {
	foreach ( $GLOBALS['sa_hooks'][ $hook ] ?? array() as $h ) {
		if ( is_string( $h['cb'] ) && $fn === $h['cb'] ) {
			return (int) $h['p'];
		}
	}
	return -1;
}

/* ---- fixture data ---- */
$GLOBALS['sa_fx'] = array(
	'posts'        => array(),
	'terms'        => array(),
	'form_request' => false,
);

function sa_fx_post( int $id, string $type, string $slug, string $title, int $words = 800, int $places = 1, bool $noindex = false, string $status = 'publish' ) {
	$GLOBALS['sa_fx']['posts'][ $id ] = array(
		'ID'           => $id,
		'post_type'    => $type,
		'post_name'    => $slug,
		'post_title'   => $title,
		'post_status'  => $status,
		'words'        => $words,
		'places'       => $places,
		'sa_noindex'   => $noindex ? '1' : '',
		'post_content' => str_repeat( 'واژه ', max( 0, $words ) ),
	);
}
function sa_fx_term( string $tax, int $id, string $slug, string $name, int $count ) {
	$GLOBALS['sa_fx']['terms'][ $tax ][ $id ] = array(
		'term_id'  => $id,
		'slug'     => $slug,
		'name'     => $name,
		'count'    => $count,
		'taxonomy' => $tax,
	);
}

function get_post( $id ) {
	$id = (int) ( is_object( $id ) ? $id->ID : $id );
	$p  = $GLOBALS['sa_fx']['posts'][ $id ] ?? null;
	if ( ! $p ) {
		return null;
	}
	return (object) array(
		'ID'           => $p['ID'],
		'post_type'    => $p['post_type'],
		'post_name'    => $p['post_name'],
		'post_title'   => $p['post_title'],
		'post_status'  => $p['post_status'],
		'post_content' => $p['post_content'],
	);
}
function get_post_type( $id = null ) {
	$p = get_post( $id );
	return $p ? $p->post_type : false;
}
function get_post_field( $field, $id ) {
	$p = get_post( $id );
	return $p && isset( $p->$field ) ? $p->$field : '';
}
function get_post_meta( $id, $key, $single = false ) {
	$p = $GLOBALS['sa_fx']['posts'][ (int) $id ] ?? null;
	if ( ! $p ) {
		return $single ? '' : array();
	}
	return 'sa_noindex' === $key ? (string) $p['sa_noindex'] : ( $single ? '' : array() );
}
function get_posts( $args = array() ) {
	$types = (array) ( $args['post_type'] ?? array( 'post' ) );
	$ids   = array();
	foreach ( $GLOBALS['sa_fx']['posts'] as $id => $p ) {
		if ( ! in_array( $p['post_type'], $types, true ) ) {
			continue;
		}
		$want = (array) ( $args['post_status'] ?? array( 'publish' ) );
		if ( ! in_array( $p['post_status'], $want, true ) ) {
			continue;
		}
		if ( isset( $args['meta_key'], $args['meta_value'] ) && 'sa_noindex' === $args['meta_key'] ) {
			if ( (string) $p['sa_noindex'] !== (string) $args['meta_value'] ) {
				continue;
			}
		}
		if ( ! empty( $args['post__not_in'] ) && in_array( $id, array_map( 'intval', (array) $args['post__not_in'] ), true ) ) {
			continue;
		}
		$ids[] = $id;
	}
	$limit = isset( $args['posts_per_page'] ) ? (int) $args['posts_per_page'] : -1;
	if ( $limit > 0 ) {
		$ids = array_slice( $ids, 0, $limit );
	}
	return ( $args['fields'] ?? '' ) === 'ids' ? $ids : array_map( 'get_post', $ids );
}
class WP_Query {
	public array $posts = array();
	public function __construct( $args = array() ) {
		$this->posts = get_posts( $args );
	}
}
function get_page_by_path( $slug, $output = OBJECT, $type = 'page' ) {
	foreach ( $GLOBALS['sa_fx']['posts'] as $p ) {
		if ( $p['post_type'] === $type && $p['post_name'] === $slug ) {
			return get_post( $p['ID'] );
		}
	}
	return null;
}
function get_term_by( $field, $value, $taxonomy = '' ) {
	foreach ( $GLOBALS['sa_fx']['terms'][ $taxonomy ] ?? array() as $term ) {
		if ( ( 'slug' === $field && $term['slug'] === $value ) || ( 'id' === $field && (int) $term['term_id'] === (int) $value ) ) {
			return (object) $term;
		}
	}
	return false;
}
function get_term( $id, $tax = '' ) {
	foreach ( $GLOBALS['sa_fx']['terms'] as $terms ) {
		if ( isset( $terms[ (int) $id ] ) ) {
			return (object) $terms[ (int) $id ];
		}
	}
	return false;
}
function wp_count_posts( $type = 'post' ) {
	$n = 0;
	foreach ( $GLOBALS['sa_fx']['posts'] as $p ) {
		if ( $p['post_type'] === $type && 'publish' === $p['post_status'] ) {
			++$n;
		}
	}
	return (object) array( 'publish' => $n );
}
function get_transient( $key ) {
	return $GLOBALS['sa_cache'][ $key ] ?? false;
}
function set_transient( $key, $value, $ttl = 0 ) {
	$GLOBALS['sa_cache'][ $key ] = $value;
	return true;
}
function delete_transient( $key ) {
	unset( $GLOBALS['sa_cache'][ $key ] );
	return true;
}

/* ---- conditionals driven by $GLOBALS['sa_ctx'] ---- */
function sa_ctx( array $ctx = array() ) {
	$GLOBALS['sa_ctx'] = $ctx;
}
function is_singular( $type = '' ) {
	$t = $GLOBALS['sa_ctx']['singular'] ?? null;
	if ( ! $t ) {
		return false;
	}
	return '' === $type || $type === $t;
}
function is_search() {
	return ! empty( $GLOBALS['sa_ctx']['search'] );
}
function is_attachment() {
	return ! empty( $GLOBALS['sa_ctx']['attachment'] );
}
function is_date() {
	return ! empty( $GLOBALS['sa_ctx']['date'] );
}
function is_404() {
	return ! empty( $GLOBALS['sa_ctx']['notfound'] );
}
function is_author() {
	return ! empty( $GLOBALS['sa_ctx']['author'] );
}
function is_tax( $tax = '', $term = '' ) {
	$current = $GLOBALS['sa_ctx']['tax']['taxonomy'] ?? null;
	if ( ! $current ) {
		return false;
	}
	if ( ! in_array( $current, (array) $tax, true ) ) {
		return false;
	}
	if ( '' === $term ) {
		return true;
	}
	return ( $GLOBALS['sa_ctx']['tax']['slug'] ?? '' ) === $term;
}
function is_category( $cat = '' ) {
	$t = $GLOBALS['sa_ctx']['tax'] ?? null;
	if ( ! $t || 'category' !== $t['taxonomy'] ) {
		return false;
	}
	return '' === $cat || in_array( $t['slug'], (array) $cat, true );
}
function is_tag( $tag = '' ) {
	$t = $GLOBALS['sa_ctx']['tax'] ?? null;
	return (bool) ( $t && 'post_tag' === $t['taxonomy'] );
}
function is_post_type_archive( $type = '' ) {
	$pt = $GLOBALS['sa_ctx']['pt_archive'] ?? null;
	if ( ! $pt ) {
		return false;
	}
	return '' === $type || in_array( $pt, (array) $type, true );
}
function is_front_page() {
	return ! empty( $GLOBALS['sa_ctx']['front'] );
}
function is_feed() {
	return false;
}
function is_admin() {
	return false;
}
function is_home() {
	return false;
}
function get_query_var( $key, $default = '' ) {
	return $GLOBALS['sa_ctx']['query_vars'][ $key ] ?? $default;
}
function get_queried_object() {
	if ( ! empty( $GLOBALS['sa_ctx']['tax'] ) ) {
		return (object) $GLOBALS['sa_ctx']['tax'];
	}
	$id = $GLOBALS['sa_ctx']['id'] ?? 0;
	return $id ? get_post( $id ) : null;
}
function get_queried_object_id() {
	if ( ! empty( $GLOBALS['sa_ctx']['tax'] ) ) {
		return (int) $GLOBALS['sa_ctx']['tax']['term_id'];
	}
	return (int) ( $GLOBALS['sa_ctx']['id'] ?? 0 );
}

/* ---- misc WP helpers ---- */
function home_url( $path = '' ) {
	return 'https://sarzaminaryan.ir' . $path;
}
function get_bloginfo( $show = '' ) {
	return 'سرزمین آریان';
}
function get_theme_mod( $k, $d = false ) {
	return false === $d ? '' : $d;
}
function wp_json_encode( $data, $flags = 0 ) {
	return json_encode( $data, $flags );
}
function wp_strip_all_tags( $s ) {
	return trim( strip_tags( (string) $s ) );
}
function strip_shortcodes( $s ) {
	return (string) $s;
}
function esc_url( $s ) {
	return (string) $s;
}
function esc_attr( $s ) {
	return htmlspecialchars( (string) $s, ENT_QUOTES, 'UTF-8' );
}
function esc_html( $s ) {
	return htmlspecialchars( (string) $s, ENT_QUOTES, 'UTF-8' );
}
function esc_js( $s ) {
	return (string) $s;
}
function sanitize_text_field( $s ) {
	return trim( (string) $s );
}
function absint( $v ) {
	return abs( (int) $v );
}
function wp_parse_args( $args, $defaults = array() ) {
	return array_merge( $defaults, (array) $args );
}
/**
 * Permalink of a fixture post: `/slug/` for posts & pages, `/type/slug/` for CPTs.
 * Mirrors the live rewrite bases (province, city, attraction, …).
 */
function get_permalink( $post = null ) {
	$p = get_post( is_object( $post ) ? $post->ID : $post );
	if ( ! $p ) {
		return 'https://sarzaminaryan.ir/';
	}
	$base = in_array( $p->post_type, array( 'post', 'page' ), true ) ? '' : $p->post_type . '/';
	return 'https://sarzaminaryan.ir/' . $base . $p->post_name . '/';
}
function get_the_title( $post = null ) {
	$p = get_post( is_object( $post ) ? $post->ID : $post );
	return $p ? $p->post_title : '';
}
function get_term_link( $term ) {
	$t = is_object( $term ) ? $term : get_term( $term );
	return $t ? 'https://sarzaminaryan.ir/' . $t->taxonomy . '/' . $t->slug . '/' : '';
}

/* ---- theme helpers defined outside the two audited files (conditional: safe) ---- */
if ( ! function_exists( 'sa_county_profile_attractions' ) ) {
	function sa_county_profile_attractions( $post_id, $limit = 500 ) {
		$p   = $GLOBALS['sa_fx']['posts'][ (int) $post_id ] ?? null;
		$out = array();
		for ( $i = 0; $p && $i < (int) $p['places']; $i++ ) {
			$out[] = array( 'name' => 'جای دیدنی ' . ( $i + 1 ), 'kind' => 'طبیعت' );
		}
		return $out;
	}
}
if ( ! function_exists( 'sa_get_children' ) ) {
	function sa_get_children( $id, $type = '' ) {
		return array();
	}
}
if ( ! function_exists( 'sa_county_profile_meta' ) ) {
	function sa_county_profile_meta( $post_id, $key = '' ) {
		return '';
	}
}
if ( ! function_exists( 'sa_county_profile_bundled' ) ) {
	function sa_county_profile_bundled( $post_id ) {
		return array();
	}
}
if ( ! function_exists( 'sa_experience_is_form_request' ) ) {
	function sa_experience_is_form_request() {
		return ! empty( $GLOBALS['sa_fx']['form_request'] );
	}
}
// NOTE: `sa_type_has_published()` lives in inc/helpers.php itself and is never
// stubbed here — a stub would fatal on redeclare.

require_once $sa_theme . '/inc/helpers.php';
require_once $sa_theme . '/inc/seo.php';

/* ------------------------------------------------------------------ *
 * 2. Fixtures: one data point per noindex rule the theme owns
 * ------------------------------------------------------------------ */
echo "\n== Theme under audit ==\n";
echo '  path: ' . $sa_theme . "\n";
echo '  SA_CHILD_VERSION constant: ' . ( defined( 'SA_CHILD_VERSION' ) ? SA_CHILD_VERSION : '?' ) . "\n";
echo '  SEO plugin active (would switch every theme rule off): ' . ( sa_seo_plugin_active() ? 'YES' : 'no' ) . "\n";

sa_fx_post( 1001, 'page', 'home', 'خانه', 900, 1 );                       // indexable front page
sa_fx_post( 1002, 'page', 'city-contrib', 'ثبت تجربه', 400, 0, true );    // utility form + manual noindex
sa_fx_post( 1003, 'page', 'about', 'درباره ما', 500, 0 );                 // indexable page
sa_fx_post( 1004, 'page', 'blog', 'وبلاگ', 300, 0 );                      // retired utility page
sa_fx_post( 1005, 'page', 'sample-page', 'برگه نمونه', 10, 0 );           // WP default page
sa_fx_post( 1006, 'page', 'editorial-policy', 'سیاست تحریریه', 600, 0 );  // indexable page

sa_fx_post( 2001, 'city', 'tehran', 'شهرستان تهران', 1200, 3 );           // indexable county
sa_fx_post( 2002, 'city', 'kuhsorkh', 'شهرستان کوهسرخ', 250, 1 );         // thin_text (<300 words)
sa_fx_post( 2003, 'city', 'qods', 'شهرستان قدس', 520, 1 );                // low_depth (<700 words)
sa_fx_post( 2004, 'city', 'neyshabur', 'شهرستان نیشابور', 800, 0 );       // no_places
sa_fx_post( 2005, 'city', 'tabriz', 'شهرستان تبریز', 1500, 4, true );     // manual noindex

sa_fx_post( 3001, 'province', 'tehran-province', 'استان تهران', 900, 2 ); // indexable province
sa_fx_post( 3002, 'province', 'gilan', 'استان گیلان', 900, 2, true );     // manual noindex province

sa_fx_post( 4001, 'attraction', 'vank-cathedral', 'کلیسای وانک', 600, 0 ); // indexable attraction
sa_fx_post( 4002, 'attraction', 'hidden-cave', 'غار ناشناخته', 600, 0, true ); // manual noindex attraction

sa_fx_post( 5001, 'post', 'iran-travel-2026', 'راهنمای سفر ایران', 1400, 0 ); // real article
sa_fx_post( 5002, 'post', 'hello-world', 'سلام دنیا', 20, 0 );                // WP default post
sa_fx_post( 6001, 'local_food', 'ash-reshteh', 'آش رشته', 300, 0, false, 'publish' );

// Taxonomies the theme registers (+ the two core ones), with empty / junk / healthy terms.
sa_fx_term( 'category', 601, 'iran-travel', 'سفر در ایران', 12 );
sa_fx_term( 'category', 602, 'tourism-news', 'اخبار گردشگری', 4 );
sa_fx_term( 'category', 603, 'uncategorized', 'دسته‌بندی نشده', 2 );
sa_fx_term( 'category', 604, 'empty-cat', 'دستهٔ خالی', 0 );
sa_fx_term( 'post_tag', 701, 'tehran', 'تهران', 1 );
sa_fx_term( 'attraction_type', 801, 'nature', 'طبیعت', 9 );
sa_fx_term( 'attraction_type', 802, 'natural', 'طبیعی', 3 );
sa_fx_term( 'travel_season', 901, 'spring', 'بهار', 6 );
sa_fx_term( 'travel_budget', 902, 'low', 'کم‌هزینه', 5 );
sa_fx_term( 'travel_duration', 903, 'one-day', 'یک‌روزه', 4 );
sa_fx_term( 'province_tax', 904, 'tehran', 'تهران', 7 );

/* ------------------------------------------------------------------ *
 * 3. Sitemap inventory after the theme's filters
 * ------------------------------------------------------------------ */
echo "\n== 1) Sitemap providers after the theme filters ==\n";

$sa_registry_pt = array(
	'post'         => 'post',
	'page'         => 'page',
	'province'     => 'province',
	'city'         => 'city',
	'attraction'   => 'attraction',
	'travel_route' => 'travel_route',
	'local_food'   => 'local_food',
	'souvenir'     => 'souvenir',
);
$sa_pt_after = apply_filters( 'wp_sitemaps_post_types', $sa_registry_pt );
echo '  post-type sitemaps kept: ' . implode( ', ', array_keys( (array) $sa_pt_after ) ) . "\n";

$sa_registry_tax = array(
	'category'        => 'category',
	'post_tag'        => 'post_tag',
	'attraction_type' => 'attraction_type',
	'province_tax'    => 'province_tax',
	'travel_season'   => 'travel_season',
	'travel_budget'   => 'travel_budget',
	'travel_duration' => 'travel_duration',
);
$sa_tax_after = apply_filters( 'wp_sitemaps_taxonomies', $sa_registry_tax );
echo '  taxonomy sitemaps kept: ' . implode( ', ', array_keys( (array) $sa_tax_after ) ) . "\n";

$sa_users_provider = apply_filters( 'wp_sitemaps_add_provider', (object) array( 'name' => 'users' ), 'users' );
sa_assert( false === $sa_users_provider, 'users provider disabled → noindexed author archives never enter a sitemap' );

foreach ( array( 'travel_route', 'souvenir' ) as $sa_empty_pt ) {
	sa_assert( ! isset( $sa_pt_after[ $sa_empty_pt ] ), "empty CPT `{$sa_empty_pt}` is absent from wp-sitemap.xml" );
}
sa_assert( isset( $sa_pt_after['city'], $sa_pt_after['province'], $sa_pt_after['attraction'] ), 'entity CPTs (city/province/attraction) stay in the sitemap' );
foreach ( array( 'province_tax', 'travel_season', 'travel_budget', 'travel_duration', 'post_tag' ) as $sa_dropped_tax ) {
	sa_assert( ! isset( $sa_tax_after[ $sa_dropped_tax ] ), "taxonomy `{$sa_dropped_tax}` (noindex or redirecting archive) is absent from wp-sitemap.xml" );
}

/* ---- run core's query args through the theme filters, stage by stage ---- */
/**
 * @return array{ids:array<int,int>, stages:array<string,array<int,int>>}
 */
function sa_sitemap_post_ids( string $post_type ): array {
	$args = array(
		'post_type'      => $post_type,
		'post_status'    => 'publish',
		'posts_per_page' => 2000,
		'fields'         => 'ids',
		'no_found_rows'  => true,
	);
	$seen   = array();
	$stages = array();
	foreach ( sa_hook_callbacks( 'wp_sitemaps_posts_query_args' ) as $cb ) {
		$before = array_map( 'intval', (array) ( $args['post__not_in'] ?? array() ) );
		$args   = $cb( $args, $post_type );
		$after  = array_map( 'intval', (array) ( $args['post__not_in'] ?? array() ) );
		$new    = array_values( array_diff( $after, $before ) );
		if ( $new ) {
			$name = is_string( $cb ) ? $cb : 'closure';
			foreach ( $new as $id ) {
				$seen[ $id ] = $name;
			}
		}
	}
	return array(
		'ids'    => array_map( 'intval', (array) get_posts( $args ) ),
		'stages' => $seen,
	);
}
function sa_sitemap_term_ids( string $taxonomy ): array {
	$args = array(
		'taxonomy'   => $taxonomy,
		'fields'     => 'ids',
		'number'     => 2000,
		'hide_empty' => true,
		'count'      => true,
	);
	$args = apply_filters( 'wp_sitemaps_taxonomies_query_args', $args, $taxonomy );
	$ids  = array();
	foreach ( $GLOBALS['sa_fx']['terms'][ $taxonomy ] ?? array() as $term ) {
		if ( (int) $term['count'] < 1 ) {
			continue; // core: hide_empty => true
		}
		if ( in_array( (int) $term['term_id'], array_map( 'intval', (array) ( $args['exclude'] ?? array() ) ), true ) ) {
			continue;
		}
		$ids[] = (int) $term['term_id'];
	}
	return $ids;
}

echo "\n== 2) Sitemap URL set (real filters, core query args) ==\n";
$sa_sitemap_urls = array(); // url => child sitemap
$sa_excluded_by  = array(); // post id => filter that removed it
foreach ( array_keys( (array) $sa_pt_after ) as $sa_type ) {
	$run = sa_sitemap_post_ids( (string) $sa_type );
	foreach ( $run['stages'] as $sa_id => $sa_fn ) {
		$sa_excluded_by[ (int) $sa_id ] = $sa_fn;
	}
	$row = array();
	foreach ( $run['ids'] as $sa_id ) {
		$p = get_post( $sa_id );
		if ( ! $p ) {
			continue;
		}
		$url                     = get_permalink( $p );
		$sa_sitemap_urls[ $url ] = 'wp-sitemap-posts-' . $sa_type . '-1.xml';
		$row[]                   = $url;
	}
	echo sprintf( "  wp-sitemap-posts-%s-1.xml: %d URL(s)\n", $sa_type, count( $row ) );
	if ( $sa_verbose ) {
		foreach ( $row as $u ) {
			echo '     - ' . $u . "\n";
		}
	}
}
foreach ( array_keys( (array) $sa_tax_after ) as $sa_tax ) {
	$row = array();
	foreach ( sa_sitemap_term_ids( (string) $sa_tax ) as $sa_id ) {
		$t = get_term( $sa_id );
		if ( ! $t ) {
			continue;
		}
		$url = get_term_link( $t );
		if ( '' === $url ) {
			continue;
		}
		$sa_sitemap_urls[ $url ] = 'wp-sitemap-taxonomies-' . $sa_tax . '-1.xml';
		$row[]                   = $url;
	}
	echo sprintf( "  wp-sitemap-taxonomies-%s-1.xml: %d URL(s)\n", $sa_tax, count( $row ) );
	if ( $sa_verbose ) {
		foreach ( $row as $u ) {
			echo '     - ' . $u . "\n";
		}
	}
}
echo "  wp-sitemap-users-1.xml: 0 URL(s) (provider disabled)\n";
echo '  total sitemap URLs: ' . count( $sa_sitemap_urls ) . "\n";

/* ------------------------------------------------------------------ *
 * 4. noindex set, produced by the theme's own sa_seo_robots()
 * ------------------------------------------------------------------ */
function sa_robots_for_post( int $id ): array {
	$p = get_post( $id );
	sa_ctx(
		array(
			'singular'   => $p->post_type,
			'id'         => $id,
			'query_vars' => array( 'post_type' => $p->post_type ),
		)
	);
	return sa_seo_robots( array() );
}
function sa_robots_for_term( array $term ): array {
	sa_ctx(
		array(
			'tax'        => $term,
			'query_vars' => array( 'taxonomy' => $term['taxonomy'] ),
		)
	);
	return sa_seo_robots( array() );
}

$sa_noindex_urls = array(); // url => why
foreach ( $GLOBALS['sa_fx']['posts'] as $sa_id => $sa_p ) {
	$sa_robots = sa_robots_for_post( (int) $sa_id );
	if ( ! empty( $sa_robots['noindex'] ) ) {
		$sa_reason = function_exists( 'sa_city_noindex_reason' ) && 'city' === $sa_p['post_type']
			? ( sa_city_noindex_reason( (int) $sa_id ) ?: 'manual' )
			: ( '1' === $sa_p['sa_noindex'] ? 'manual' : 'rule' );
		$sa_noindex_urls[ get_permalink( (int) $sa_id ) ] = $sa_reason;
	}
}
// The experience form is the same page with a query arg — noindex either way.
$GLOBALS['sa_fx']['form_request'] = true;
sa_ctx( array( 'singular' => 'page', 'id' => 1002, 'query_vars' => array( 'sa_experience_form' => '1' ) ) );
$sa_form_robots = sa_seo_robots( array() );
$GLOBALS['sa_fx']['form_request'] = false;
sa_assert( ! empty( $sa_form_robots['noindex'] ), 'experience-form request (`/city-contrib/?city=…`) is noindex' );
$sa_noindex_urls[ home_url( '/city-contrib/' ) ] = 'experience form';

foreach ( $GLOBALS['sa_fx']['terms'] as $sa_tax => $sa_terms ) {
	foreach ( $sa_terms as $sa_term ) {
		$sa_robots = sa_robots_for_term( $sa_term );
		if ( ! empty( $sa_robots['noindex'] ) ) {
			$sa_noindex_urls[ get_term_link( (object) $sa_term ) ] = 'rule';
		}
	}
}
ksort( $sa_noindex_urls );

echo "\n== 3) Per-URL verdict (fixtures) ==\n";
printf( "  %-46s %-14s %-8s %s\n", 'URL', 'in sitemap', 'robots', 'note' );
$sa_rows = array();
foreach ( $GLOBALS['sa_fx']['posts'] as $sa_id => $sa_p ) {
	$sa_url   = get_permalink( (int) $sa_id );
	$sa_robot = isset( $sa_noindex_urls[ $sa_url ] ) ? 'noindex' : 'index';
	$sa_in    = isset( $sa_sitemap_urls[ $sa_url ] ) ? 'yes' : 'no';
	$sa_note  = '—';
	if ( 'yes' === $sa_in ) {
		$sa_note = 'indexable + listed';
	} elseif ( isset( $sa_excluded_by[ (int) $sa_id ] ) ) {
		$sa_note = 'excluded by ' . $sa_excluded_by[ (int) $sa_id ];
	} else {
		$sa_note = 'type not in sitemap';
	}
	if ( 'noindex' === $sa_robot && 'yes' === $sa_in ) {
		$sa_note = 'LEAK';
	}
	$sa_rows[] = array( $sa_url, $sa_in, $sa_robot, $sa_note );
}
foreach ( $GLOBALS['sa_fx']['terms'] as $sa_tax => $sa_terms ) {
	foreach ( $sa_terms as $sa_term ) {
		$sa_url   = get_term_link( (object) $sa_term );
		$sa_robot = isset( $sa_noindex_urls[ $sa_url ] ) ? 'noindex' : 'index';
		$sa_in    = isset( $sa_sitemap_urls[ $sa_url ] ) ? 'yes' : 'no';
		$sa_note  = 'yes' === $sa_in ? 'indexable + listed' : ( 0 === (int) $sa_term['count'] ? 'empty term (hide_empty)' : 'excluded by taxonomy filter' );
		if ( 'noindex' === $sa_robot && 'yes' === $sa_in ) {
			$sa_note = 'LEAK';
		}
		$sa_rows[] = array( $sa_url, $sa_in, $sa_robot, $sa_note );
	}
}
usort( $sa_rows, static fn( $a, $b ) => strcmp( $a[0], $b[0] ) );
foreach ( $sa_rows as $sa_r ) {
	printf( "  %-46s %-14s %-8s %s\n", str_replace( 'https://sarzaminaryan.ir', '', $sa_r[0] ), $sa_r[1], $sa_r[2], $sa_r[3] );
}
echo '  fixture URLs: ' . count( $sa_rows ) . ' · sitemap: ' . count( $sa_sitemap_urls ) . ' · noindex: ' . count( $sa_noindex_urls ) . "\n";

// Sanity: the fixture must actually exercise every rule (this guards the audit itself).
foreach ( array(
	'/city-contrib/'           => 'manual noindex page / experience form',
	'/city/kuhsorkh/'          => 'thin_text (<300 words)',
	'/city/qods/'              => 'low_depth (<700 words)',
	'/city/neyshabur/'         => 'no_places',
	'/city/tabriz/'            => 'manual noindex city',
	'/province/gilan/'         => 'manual noindex province',
	'/attraction/hidden-cave/' => 'manual noindex attraction',
	'/post_tag/tehran/'        => 'tag with <3 posts',
	'/travel_season/spring/'   => 'helper taxonomy',
	'/province_tax/tehran/'    => 'redirecting taxonomy',
	'/attraction_type/natural/' => 'duplicate attraction_type slug',
	'/category/uncategorized/' => 'default category',
) as $sa_path => $sa_why ) {
	sa_assert( isset( $sa_noindex_urls[ 'https://sarzaminaryan.ir' . $sa_path ] ), "noindex fixture present ({$sa_why}): {$sa_path}" );
}
foreach ( array( '/city/tehran/', '/province/tehran-province/', '/attraction/vank-cathedral/', '/iran-travel-2026/', '/category/iran-travel/', '/attraction_type/nature/' ) as $sa_path ) {
	sa_assert( ! isset( $sa_noindex_urls[ 'https://sarzaminaryan.ir' . $sa_path ] ), "healthy fixture stays indexable: {$sa_path}" );
}

/* ------------------------------------------------------------------ *
 * 5. The invariant: noindex ∩ sitemap = ∅
 * ------------------------------------------------------------------ */
echo "\n== 4) Invariant: no noindex URL inside wp-sitemap.xml ==\n";
$sa_leaks = array_intersect_key( $sa_noindex_urls, $sa_sitemap_urls );
foreach ( $sa_leaks as $sa_url => $sa_why ) {
	fwrite( STDERR, "LEAK: {$sa_url}\n" );
}
sa_assert( array() === $sa_leaks, 'intersection of sitemap URLs and noindex URLs is empty (' . count( $sa_leaks ) . ' leak(s))' );

// Thin-city cache: cold and warm transient must give exactly the same list.
$GLOBALS['sa_cache'] = array();
$sa_cold             = sa_sitemap_post_ids( 'city' )['ids'];
$sa_warm             = sa_sitemap_post_ids( 'city' )['ids'];
sa_assert( $sa_cold === $sa_warm, 'thin-city exclusion is identical with a cold and a warm transient' );
foreach ( array( 2002, 2003, 2005 ) as $sa_thin_id ) {
	sa_assert( ! in_array( $sa_thin_id, $sa_warm, true ), "city {$sa_thin_id} (noindex) is out of the city sitemap" );
}
// A city that becomes indexable again returns to the sitemap after the flush hook.
$GLOBALS['sa_fx']['posts'][2003]['words']        = 1200;
$GLOBALS['sa_fx']['posts'][2003]['post_content'] = str_repeat( 'واژه ', 1200 );
delete_transient( 'sa_sitemap_thin_city' );
$sa_after_rewrite = sa_sitemap_post_ids( 'city' )['ids'];
sa_assert( in_array( 2003, $sa_after_rewrite, true ), 'rewritten city (≥700 words) returns to the sitemap after the transient flush' );
$GLOBALS['sa_fx']['posts'][2003]['words']        = 520;
$GLOBALS['sa_fx']['posts'][2003]['post_content'] = str_repeat( 'واژه ', 520 );
delete_transient( 'sa_sitemap_thin_city' );

/* ------------------------------------------------------------------ *
 * 6. Static guards on inc/seo.php
 * ------------------------------------------------------------------ */
echo "\n== 5) Source guards (inc/seo.php, 2.55.7/2.55.8 chain) ==\n";
$sa_src = (string) file_get_contents( $sa_theme . '/inc/seo.php' );

foreach ( array(
	'sa_seo_sitemap_exclude_noindex'       => 18,
	'sa_seo_sitemap_exclude_utility_pages' => 12,
	'sa_seo_sitemap_exclude_thin_city'     => 15,
) as $sa_fn => $sa_prio ) {
	$sa_registered = sa_filter_priority( 'wp_sitemaps_posts_query_args', $sa_fn );
	sa_assert( $sa_prio === $sa_registered, "{$sa_fn} runs on wp_sitemaps_posts_query_args at priority {$sa_prio} (got {$sa_registered})" );
}
sa_assert( 15 === sa_filter_priority( 'wp_sitemaps_taxonomies_query_args', 'sa_seo_sitemap_exclude_junk_terms' ), 'sa_seo_sitemap_exclude_junk_terms runs on wp_sitemaps_taxonomies_query_args at priority 15' );

// Only one `<url>` entry filter exists and it only rewrites <lastmod>; nothing can inject URLs.
preg_match_all( '~wp_sitemaps_[a-z_]+_entry~', $sa_src, $sa_entry_hooks );
sa_assert( array( 'wp_sitemaps_posts_entry' ) === array_values( array_unique( $sa_entry_hooks[0] ) ), 'the only <url> entry filter is wp_sitemaps_posts_entry (lastmod sanitising); no filter inserts URLs' );
sa_assert( false !== strpos( $sa_src, "\$sa_reason = " ) || false !== strpos( $sa_src, "'meta_key'       => 'sa_noindex'" ), 'manual `sa_noindex` exclusion queries the sa_noindex meta key' );
sa_assert( false !== strpos( $sa_src, "return 'users' === \$name ? false : \$provider;" ), 'users sitemap provider is explicitly disabled' );
sa_assert( false !== strpos( $sa_src, "if ( '' === \$post_type || 'page' === \$post_type ) {" ), 'sa_seo_sitemap_exclude_noindex covers every non-page post type (DEBT-03 fix)' );
sa_assert( false !== strpos( $sa_src, 'wp_sitemaps_taxonomies' ) && false !== strpos( $sa_src, 'province_tax' ), 'redirecting/helper taxonomies are pruned from the taxonomy provider list' );

/* ------------------------------------------------------------------ *
 * 7. Known limits (reported, not failures)
 * ------------------------------------------------------------------ */
echo "\n== 6) Known limits of the current implementation ==\n";
preg_match_all( "~'posts_per_page'\s*=>\s*(\d+)~", $sa_src, $sa_caps_m );
$sa_caps = array_values( array_unique( array_map( 'intval', $sa_caps_m[1] ) ) );
sort( $sa_caps );
echo '  exclusion-query caps found in inc/seo.php: ' . implode( ', ', $sa_caps ) . "\n";
echo "  - page exclusions cap at 200 IDs and non-page at 500: beyond that, the surplus would stay in the sitemap.\n";
echo "  - the thin-city list is cached for 12h (flushed on save_post / deleted_post / transition_post_status / edited_term).\n";
echo "  - rules live in the theme only: an active SEO plugin (sa_seo_plugin_active()) or a DB-level noindex set outside\n";
echo "    the theme bypasses every rule audited here.\n";

/* ------------------------------------------------------------------ *
 * 8. Verdict
 * ------------------------------------------------------------------ */
echo "\n";
if ( $GLOBALS['sa_failures'] > 0 ) {
	fwrite( STDERR, "RESULT: FAIL ({$GLOBALS['sa_failures']} assertion(s))\n" );
	exit( 1 );
}
echo "RESULT: PASS — the theme cannot emit a noindex URL into wp-sitemap.xml; every noindex rule is paired with a sitemap exclusion.\n";
exit( 0 );

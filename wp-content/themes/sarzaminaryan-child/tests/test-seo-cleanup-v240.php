<?php
/**
 * Standalone regression guard for the v2.40.0 technical SEO & GSC cleanup.
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-seo-cleanup-v240.php
 *
 * Verifies:
 *   1. Sitemaps exclude `province_tax` (/ostan/*), retired empty CPTs, utility pages
 *      (/blog/, /city-contrib/, /policy/), `uncategorized`, `natural`, and sanitize
 *      invalid `-0001-11-30` / `0000-00-00` `<lastmod>` timestamps.
 *   2. Robots rules emit `noindex, follow` for `/city-contrib/`, helper taxonomies
 *      (`travel_season`, `travel_budget`, `travel_duration`, `province_tax`),
 *      `uncategorized`, `attraction_type=natural`, and author archives.
 *   3. Brand title deduplication prevents `| سرزمین آریان | سرزمین آریان`.
 *   4. Contribution links never emit `<a href="/city-contrib/?city=...">` in templates
 *      and pass the place cleanly through `data-sa-contrib-go` / `sessionStorage`.
 *   5. Redirect map has zero chains, resolves `/policy/`, `/blog/`, plural archives,
 *      `/city/bushehr-county/` and `/city/bushehr-city/` -> `/city/bushehr/` (single canonical Bushehr county, ID=201),
 *      and `/attraction-type/natural/` -> `nature`.
 *   6. One-time DB cleanup `sa_seo_cleanup_v240()` is registered and leaves `/dashboard/`
 *      and county articles untouched.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}
if ( ! defined( 'SA_CHILD_DIR' ) ) {
	define( 'SA_CHILD_DIR', dirname( __DIR__ ) . '/' );
}
if ( ! defined( 'SA_CHILD_VERSION' ) ) {
	define( 'SA_CHILD_VERSION', '2.40.0' );
}
if ( ! defined( 'OBJECT' ) ) {
	define( 'OBJECT', 'OBJECT' );
}

$GLOBALS['sa_v240_failures'] = 0;

function sa_v240_assert( $condition, $message ) {
	if ( $condition ) {
		return;
	}
	++$GLOBALS['sa_v240_failures'];
	fwrite( STDERR, "FAIL: {$message}\n" );
}

function sa_v240_file( $relative ) {
	$path = SA_CHILD_DIR . $relative;
	return is_readable( $path ) ? (string) file_get_contents( $path ) : '';
}

/* --- 1. Static source guards --- */

$seo = sa_v240_file( 'inc/seo.php' );
sa_v240_assert( false !== strpos( $seo, "\$taxonomies['province_tax']" ), 'seo: province_tax is removed from wp_sitemaps_taxonomies' );
sa_v240_assert( false !== strpos( $seo, 'wp_sitemaps_post_types' ), 'seo: retired empty CPTs are filtered from wp_sitemaps_post_types' );
sa_v240_assert( false !== strpos( $seo, 'sa_seo_sitemap_exclude_utility_pages' ), 'seo: utility/deleted pages excluded from page sitemap' );
sa_v240_assert( false !== strpos( $seo, 'sa_seo_sitemap_exclude_junk_terms' ), 'seo: uncategorized and natural excluded from taxonomy sitemaps' );
sa_v240_assert( false !== strpos( $seo, 'sa_seo_sitemap_sanitize_lastmod' ), 'seo: invalid negative/zero sitemap lastmod sanitized' );
sa_v240_assert( false !== strpos( $seo, "array( 'travel_season', 'travel_budget', 'travel_duration', 'province_tax' )" ), 'seo: helper taxonomies are noindexed' );
sa_v240_assert( false !== strpos( $seo, 'sa_experience_is_form_request()' ), 'seo: /city-contrib/ form requests are noindexed' );
sa_v240_assert( false === strpos( $seo, "'dashboard'" ) || false === strpos( substr( $seo, strpos( $seo, 'sa_seo_sitemap_exclude_utility_pages' ), 700 ), "'dashboard'" ), 'seo: /dashboard/ is untouched per owner request' );

$modal = sa_v240_file( 'template-parts/2026/experience-modal.php' );
sa_v240_assert( false === strpos( $modal, 'add_query_arg' ), 'experience-modal: no ?city= query arg links generated' );
sa_v240_assert( false === strpos( $modal, '<a href=' ), 'experience-modal: no crawlable <a> link to /city-contrib/' );
sa_v240_assert( false !== strpos( $modal, 'data-sa-contrib-go=' ), 'experience-modal: uses crawl-free data-sa-contrib-go button' );

$footer = sa_v240_file( 'footer.php' );
$front  = sa_v240_file( 'front-page.php' );
sa_v240_assert( 0 === preg_match( '/<a\b[^>]*\$sa_contrib/', $footer ), 'footer: no crawlable <a> link to /city-contrib/' );
sa_v240_assert( 0 === preg_match( '/<a\b[^>]*\$sa_contrib/', $front ), 'front-page: no crawlable <a> link to /city-contrib/' );

$js = sa_v240_file( 'assets/js/sa-2026.js' );
sa_v240_assert( false !== strpos( $js, 'data-sa-contrib-go' ), 'sa-2026.js: handles data-sa-contrib-go navigation' );
sa_v240_assert( false !== strpos( $js, 'sa_exp_place' ), 'sa-2026.js: prefills #sa_exp_place via sessionStorage' );

$ttags = sa_v240_file( 'inc/template-tags.php' );
sa_v240_assert( false !== strpos( $ttags, "array( 'travel_season', 'travel_budget', 'travel_duration' )" ), 'template-tags: helper taxonomies render as plain text instead of /season/* links' );

$design = sa_v240_file( 'inc/design-2026.php' );
sa_v240_assert( false === strpos( $design, "'/provinces/'" ) && false === strpos( $design, "'/cities/'" ) && false === strpos( $design, "'/attractions/'" ), 'design-2026: fallback archive URLs use canonical singular slugs' );

$act = sa_v240_file( 'inc/activation.php' );
sa_v240_assert( false !== strpos( $act, 'function sa_seo_cleanup_v240()' ), 'activation: one-time v2.40.0 DB cleanup exists' );
sa_v240_assert( false !== strpos( $act, 'sa_seo_cleanup_v240();' ), 'activation: sa_maybe_upgrade invokes sa_seo_cleanup_v240' );
sa_v240_assert( false === strpos( substr( $act, strpos( $act, 'function sa_create_default_pages()' ), 900 ), "'blog'" ), 'activation: sa_create_default_pages no longer recreates /blog/' );

$tax = sa_v240_file( 'inc/taxonomies.php' );
sa_v240_assert( false === strpos( $tax, "'tourism-news'" ), 'taxonomies: unused legacy blog categories are no longer seeded' );

$pt = sa_v240_file( 'inc/post-types.php' );
sa_v240_assert( false !== strpos( $pt, 'function sa_redirect_retired_empty_archives()' ), 'post-types: empty retired CPT archives redirect cleanly' );

/* --- 2. Runtime stubs & behavior assertions --- */

if ( ! function_exists( 'add_action' ) ) {
	function add_action() { return true; }
}
if ( ! function_exists( 'add_filter' ) ) {
	function add_filter() { return true; }
}
if ( ! function_exists( 'apply_filters' ) ) {
	function apply_filters( $tag, $value = null ) { return $value; }
}
if ( ! function_exists( 'get_option' ) ) {
	function get_option( $k, $default = false ) { return $default; }
}
if ( ! function_exists( 'get_theme_mod' ) ) {
	function get_theme_mod( $k, $default = '' ) { return $default; }
}
if ( ! function_exists( 'get_bloginfo' ) ) {
	function get_bloginfo( $show = '' ) { return 'سرزمین آریان'; }
}
if ( ! function_exists( 'home_url' ) ) {
	function home_url( $path = '' ) { return 'https://sarzaminaryan.ir' . $path; }
}
if ( ! function_exists( 'get_page_by_path' ) ) {
	function get_page_by_path( $path, $output = 'OBJECT', $post_type = 'page' ) {
		if ( 'editorial-policy' === $path && 'page' === $post_type ) {
			return (object) array( 'ID' => 10, 'post_status' => 'publish', 'post_type' => 'page' );
		}
		if ( 'policy' === $path && 'page' === $post_type ) {
			return (object) array( 'ID' => 11, 'post_status' => 'draft', 'post_type' => 'page' );
		}
		if ( 'bushehr' === $path && 'city' === $post_type ) {
			return (object) array( 'ID' => 201, 'post_status' => 'publish', 'post_type' => 'city' );
		}
		if ( 'tehran' === $path && 'city' === $post_type ) {
			return (object) array( 'ID' => 213, 'post_status' => 'publish', 'post_type' => 'city' );
		}
		if ( 'isfahan-city' === $path && 'city' === $post_type ) {
			return (object) array( 'ID' => 3429, 'post_status' => 'publish', 'post_type' => 'city' );
		}
		if ( 'zanjan' === $path && 'province' === $post_type ) {
			return (object) array( 'ID' => 361, 'post_status' => 'publish', 'post_type' => 'province' );
		}
		if ( in_array( $path, array( 'hello-world', 'سلام-دنیا', '%d8%b3%d9%84%d8%a7%d9%85-%d8%af%d9%86%db%8c%d8%a7' ), true ) && 'post' === $post_type ) {
			return (object) array( 'ID' => 1, 'post_status' => 'publish', 'post_type' => 'post' );
		}
		if ( 'cpr-complete-guide' === $path && 'guide' === $post_type ) {
			return (object) array( 'ID' => 30, 'post_status' => 'publish', 'post_type' => 'guide' );
		}
		return null;
	}
}
if ( ! function_exists( 'get_term_by' ) ) {
	function get_term_by( $field, $value, $taxonomy ) {
		if ( 'slug' === $field && 'nature' === $value && 'attraction_type' === $taxonomy ) {
			return (object) array( 'term_id' => 5, 'slug' => 'nature' );
		}
		return false;
	}
}

require_once SA_CHILD_DIR . 'inc/seo.php';
require_once SA_CHILD_DIR . 'inc/redirects.php';

// Title brand deduplication (fixes /editorial-policy/).
sa_v240_assert(
	'سیاست تحریریه و انتشار محتوا | سرزمین آریان' === sa_seo_dedupe_brand_title( 'سیاست تحریریه و انتشار محتوا | سرزمین آریان | سرزمین آریان', 'سرزمین آریان' ),
	'title: duplicate trailing brand suffix is collapsed to one'
);
sa_v240_assert(
	'سیاست تحریریه و انتشار محتوا' === sa_seo_strip_trailing_brand( 'سیاست تحریریه و انتشار محتوا | سرزمین آریان', 'سرزمین آریان' ),
	'title: trailing brand suffix stripped cleanly before re-appending'
);

// Sitemap lastmod sanitizer (fixes 17 Tehran attractions with -0001-11-30).
$bad_post  = (object) array(
	'post_modified_gmt' => '0000-00-00 00:00:00',
	'post_date_gmt'     => '2026-11-12 08:00:00',
	'post_modified'     => '0000-00-00 00:00:00',
	'post_date'         => '2026-11-12 11:30:00',
);
$sanitized = sa_seo_sitemap_sanitize_lastmod(
	array( 'loc' => 'https://sarzaminaryan.ir/attraction/test/', 'lastmod' => '-0001-11-30T03:30:00+03:30' ),
	$bad_post,
	'attraction'
);
sa_v240_assert( isset( $sanitized['lastmod'] ) && 0 === strpos( $sanitized['lastmod'], '2026-11-12' ), 'sitemap: negative lastmod repaired from post_date_gmt' );

$zero_post = (object) array(
	'post_modified_gmt' => '0000-00-00 00:00:00',
	'post_date_gmt'     => '0000-00-00 00:00:00',
	'post_modified'     => '0000-00-00 00:00:00',
	'post_date'         => '0000-00-00 00:00:00',
);
$omitted = sa_seo_sitemap_sanitize_lastmod(
	array( 'loc' => 'https://sarzaminaryan.ir/attraction/test/', 'lastmod' => '-0001-11-30T03:30:00+03:30' ),
	$zero_post,
	'attraction'
);
sa_v240_assert( ! isset( $omitted['lastmod'] ), 'sitemap: unrecoverable zero lastmod is omitted instead of emitting invalid date' );

// Redirect map integrity & target validation.
$map = sa_redirect_map();
foreach ( $map as $src => $dst ) {
	sa_v240_assert( ! isset( $map[ $dst ] ), "redirects: no chain ({$src} -> {$dst})" );
	sa_v240_assert( '/policy/' !== $dst, "redirects: nothing redirects TO /policy/ ({$src})" );
}
sa_v240_assert( '/editorial-policy/' === sa_redirect_target_for_path( '/policy/' ), 'redirects: /policy/ -> /editorial-policy/' );
sa_v240_assert( '/travel-guide/' === sa_redirect_target_for_path( '/blog/' ), 'redirects: /blog/ -> /travel-guide/' );
sa_v240_assert( '/province/' === sa_redirect_target_for_path( '/provinces/' ), 'redirects: /provinces/ -> /province/' );
sa_v240_assert( '' === sa_redirect_target_for_path( '/city/bushehr/' ), 'redirects: /city/bushehr/ is the single canonical Bushehr county URL (no redirect)' );
sa_v240_assert( '/city/bushehr/' === sa_redirect_target_for_path( '/city/bushehr-county/' ), 'redirects: /city/bushehr-county/ -> /city/bushehr/' );
sa_v240_assert( '/city/bushehr/' === sa_redirect_target_for_path( '/city/bushehr-city/' ), 'redirects: /city/bushehr-city/ -> /city/bushehr/' );
sa_v240_assert( '/attraction-type/nature/' === sa_redirect_target_for_path( '/attraction-type/natural/' ), 'redirects: /attraction-type/natural/ -> /attraction-type/nature/' );
sa_v240_assert( '/travel-guide/cpr-complete-guide/' === sa_redirect_target_for_path( '/cpr-complete-guide-2/' ), 'redirects: /cpr-complete-guide-2/ goes directly to /travel-guide/cpr-complete-guide/' );

sa_v240_assert( true === sa_redirect_target_exists( '/editorial-policy/' ), 'target exists: published /editorial-policy/' );
sa_v240_assert( false === sa_redirect_target_exists( '/policy/' ), 'target exists: draft /policy/ rejected' );
sa_v240_assert( false === sa_redirect_target_exists( '/nothing-here/' ), 'target exists: missing slug rejected' );
sa_v240_assert( true === sa_redirect_target_exists( '/province/' ), 'target exists: active CPT archive /province/' );
sa_v240_assert( true === sa_redirect_target_exists( '/travel-guide/' ), 'target exists: active /travel-guide/ hub' );
sa_v240_assert( true === sa_redirect_target_exists( '/city/bushehr/' ), 'target exists: published /city/bushehr/' );
sa_v240_assert( true === sa_redirect_target_exists( '/attraction-type/nature/' ), 'target exists: valid attraction_type term nature' );
sa_v240_assert( true === sa_redirect_target_exists( '/travel-guide/cpr-complete-guide/' ), 'target exists: published guide cpr-complete-guide' );

// v2.44.0 — GSC 2026-12-08 plural subpath & duplicate/default slug redirects + post sitemap exclusion.
sa_v240_assert( '/city/isfahan-city/' === sa_redirect_target_for_path( '/city/isfahan/' ), 'redirects v244: /city/isfahan/ -> /city/isfahan-city/' );
sa_v240_assert( '/city/tehran/' === sa_redirect_target_for_path( '/city/tehran-city/' ), 'redirects v244: /city/tehran-city/ -> /city/tehran/' );
sa_v240_assert( '/' === sa_redirect_target_for_path( '/سلام-دنیا/' ), 'redirects v244: decoded /سلام-دنیا/ -> /' );
sa_v240_assert( '/' === sa_redirect_target_for_path( '/%D8%B3%D9%84%D8%A7%D9%85-%D8%AF%D9%86%DB%8C%D8%A7/' ), 'redirects v244: percent-encoded /سلام-دنیا/ -> /' );
sa_v240_assert( '/province/zanjan/' === sa_redirect_target_for_path( '/provinces/zanjan/' ), 'redirects v244: /provinces/zanjan/ -> /province/zanjan/' );
sa_v240_assert( '/city/tehran/' === sa_redirect_target_for_path( '/cities/tehran-city/' ), 'redirects v244: /cities/tehran-city/ collapses directly to /city/tehran/ without chain' );
sa_v240_assert( true === sa_redirect_target_exists( '/province/zanjan/' ), 'target exists v244: published /province/zanjan/' );
sa_v240_assert( false === sa_redirect_target_exists( '/province/no-such-province/' ), 'target exists v244: missing province does not redirect 404->404' );
$post_sitemap_args = sa_seo_sitemap_exclude_utility_pages( array(), 'post' );
sa_v240_assert( isset( $post_sitemap_args['post__not_in'] ) && in_array( 1, $post_sitemap_args['post__not_in'], true ), 'sitemap v244: default hello-world / سلام-دنیا post excluded from post sitemap' );

if ( $GLOBALS['sa_v240_failures'] > 0 ) {
	fwrite( STDERR, $GLOBALS['sa_v240_failures'] . " assertion(s) failed\n" );
	exit( 1 );
}

echo "ALL TESTS PASSED\n";

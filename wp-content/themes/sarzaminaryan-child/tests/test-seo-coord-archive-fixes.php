<?php
/**
 * Guard: the defects of the 2026-11-28 GSC coverage report stay fixed.
 *
 * Owner report (۷ آذر ۱۴۰۵): «تغییرات مورد نیاز رو در قالب ایجاد کن و ورژن جدید
 * همراه با رفع نواقص جهت دانلود برام بفرست». Every item below was seen on the live
 * site by the read-only probe (run 46158517398), not guessed:
 *
 *   1. Coordinates printed with the locale separator and Persian digits —
 *      `29,2700° N, 51,2189° E` — so the decimal point read as a thousands
 *      separator and the value could not be pasted into a map.
 *   2. `/season/{term}/page/N/` answered 404 for every N above the last page (26 rows).
 *   3. `/category/{slug}/page/N/` answered 404 the same way (3 rows).
 *   4. `/city-contrib/` carried canonical `/blog/`, and its 70 `?city=` variants
 *      carried no canonical at all.
 *   5. An author archive printed no canonical tag at all (6 rows).
 *   6. A neighbour county that is a redirect source (`borazjan`) printed as a bare
 *      Latin slug instead of its Persian name (`دشتستان`).
 *
 * The modules that need WordPress are exercised through their real code where that
 * is safe (`inc/helpers.php`, `inc/entity-bars.php`, `inc/geo-counties.php`,
 * `inc/redirects.php`) and through their source where loading them would need the
 * whole of core (`inc/seo.php`). Every assertion runs in both CI gates, so a later
 * edit that undoes a fix fails the build instead of the live site.
 *
 *   php wp-content/themes/sarzaminaryan-child/tests/test-seo-coord-archive-fixes.php
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}
if ( ! defined( 'OBJECT' ) ) {
	define( 'OBJECT', 'OBJECT' );
}
define( 'SA_SCAF_DIR', dirname( __DIR__ ) . '/' );
if ( ! defined( 'SA_CHILD_DIR' ) ) {
	define( 'SA_CHILD_DIR', SA_SCAF_DIR );
}

$GLOBALS['scaf'] = array(
	'failures' => 0,
	'query'    => array(),
	'mod'      => array( 'sa_fa_digits' => true ),
	'redirect' => '',
	'term'     => null,
	'cond'     => array(),
);

/**
 * Assert one condition.
 *
 * @param bool   $condition Condition.
 * @param string $message   Message.
 * @return void
 */
function scaf_assert( $condition, $message ) {
	if ( $condition ) {
		return;
	}
	++$GLOBALS['scaf']['failures'];
	fwrite( STDERR, "FAIL: {$message}\n" );
}

/**
 * Assert an exact value, printing both sides on failure.
 *
 * @param mixed  $expected Expected value.
 * @param mixed  $actual   Actual value.
 * @param string $message  Message.
 * @return void
 */
function scaf_eq( $expected, $actual, $message ) {
	if ( $expected === $actual ) {
		return;
	}
	++$GLOBALS['scaf']['failures'];
	fwrite( STDERR, "FAIL: {$message} (expected " . var_export( $expected, true ) . ', got ' . var_export( $actual, true ) . ")\n" );
}

/* =========================================================================
 * WordPress shims — only what the code under test touches.
 * ========================================================================= */

function add_action() {
	return true;
}
function add_filter() {
	return true;
}
function apply_filters( $tag, $value ) {
	return $value;
}
function get_theme_mod( $key, $default = false ) {
	return array_key_exists( $key, $GLOBALS['scaf']['mod'] ) ? $GLOBALS['scaf']['mod'][ $key ] : $default;
}
function is_admin() {
	return false;
}
function home_url( $path = '' ) {
	return 'https://sarzaminaryan.ir' . $path;
}
function get_option( $key, $default = false ) {
	return 'page_for_posts' === $key ? 42 : $default;
}
function get_permalink() {
	return 'https://sarzaminaryan.ir/blog/';
}
function get_the_title() {
	return 'شهرستان دشتستان';
}
function get_post( $id = 0 ) {
	return null;
}
function get_post_type() {
	return 'city';
}
function get_page_by_path( $path = '', $output = null, $type = 'page' ) {
	return null;
}
function get_post_meta() {
	return '';
}
function get_edit_post_link() {
	return '';
}
function get_query_var( $key ) {
	return isset( $GLOBALS['scaf']['query'][ $key ] ) ? $GLOBALS['scaf']['query'][ $key ] : '';
}
function get_author_posts_url( $id ) {
	return 'https://sarzaminaryan.ir/author/sarzaminaryan/';
}
function trailingslashit( $string ) {
	return rtrim( $string, '/' ) . '/';
}
function user_trailingslashit( $string ) {
	return trailingslashit( $string );
}
function is_wp_error( $thing ) {
	return false;
}
function get_term_link( $term ) {
	return 'https://sarzaminaryan.ir/' . $term->taxonomy . '/' . $term->slug . '/';
}
function get_post_type_archive_link( $type ) {
	return 'https://sarzaminaryan.ir/' . $type . '/';
}
function wp_safe_redirect( $url, $status = 302 ) {
	$GLOBALS['scaf']['redirect'] = array( (int) $status, $url );
	return true;
}
function wp_parse_url( $url, $component = -1 ) {
	return parse_url( $url, $component ); // phpcs:ignore WordPress.WP.AlternativeFunctions.parse_url_parse_url
}
function esc_html( $s ) {
	return htmlspecialchars( (string) $s, ENT_QUOTES, 'UTF-8' );
}
function esc_url( $s ) {
	return (string) $s;
}
function esc_attr( $s ) {
	return htmlspecialchars( (string) $s, ENT_QUOTES, 'UTF-8' );
}

/**
 * The queried object of the current scenario.
 *
 * @return WP_Term|null
 */
function get_queried_object() {
	return $GLOBALS['scaf']['term'];
}

class WP_Term { // phpcs:ignore Generic.Classes.OpeningBraceSameLine.ContentAfterBrace
	public $slug;
	public $taxonomy;
	public $count;
	public function __construct( $slug, $taxonomy, $count = 1 ) {
		$this->slug     = $slug;
		$this->taxonomy = $taxonomy;
		$this->count    = $count;
	}
}

class WP_Query { // phpcs:ignore Generic.Classes.OpeningBraceSameLine.ContentAfterBrace
	public $vars       = array();
	public $is_archive = false;
	public function __construct( $vars = array() ) {
		$this->vars = $vars;
	}
	public function get( $key ) {
		return isset( $this->vars[ $key ] ) ? $this->vars[ $key ] : '';
	}
	public function set( $key, $value ) {
		$this->vars[ $key ] = $value;
	}
	public function is_main_query() {
		return true;
	}
}

/* Conditional tags: each scenario switches one on, and a tag that takes an
   argument answers for the current term/type — exactly as core does. */
$GLOBALS['scaf']['tags'] = array(
	'is_singular',
	'is_front_page',
	'is_home',
	'is_author',
	'is_post_type_archive',
	'is_tax',
	'is_category',
	'is_tag',
	'is_paged',
	'is_404',
);
foreach ( $GLOBALS['scaf']['tags'] as $scaf_tag ) {
	$GLOBALS['scaf']['cond'][ $scaf_tag ] = false;
}
unset( $scaf_tag );

/**
 * Set the 404 state (kept out of the tags loop so it can be set alone).
 *
 * @param bool $flag Whether this request is a 404.
 * @return void
 */
function scaf_404( $flag ) {
	$flag = (bool) $flag;
	if ( $flag ) {
		/* WP_Query::set_404() -> init_query_flags(): every archive flag is cleared,
		   `is_404` becomes the only true one, and the queried object is gone. The
		   v2.24.27 guard forgot this and let a broken gate pass; the live probe
		   (46164477989) caught it. */
		foreach ( $GLOBALS['scaf']['tags'] as $scaf_key ) {
			$GLOBALS['scaf']['cond'][ $scaf_key ] = false;
		}
		$GLOBALS['scaf']['term'] = null;
	}
	$GLOBALS['scaf']['cond']['is_404'] = $flag;
}

/**
 * Turn every conditional tag off, then switch one on.
 *
 * @param string $tag Tag to enable ('' for none).
 * @return void
 */
function scaf_only( $tag ) {
	foreach ( $GLOBALS['scaf']['tags'] as $key ) {
		$GLOBALS['scaf']['cond'][ $key ] = false;
	}
	if ( '' !== $tag ) {
		$GLOBALS['scaf']['cond'][ $tag ] = true;
	}
}

function is_singular( $types = '' ) {
	return ! empty( $GLOBALS['scaf']['cond']['is_singular'] );
}
function is_front_page() {
	return ! empty( $GLOBALS['scaf']['cond']['is_front_page'] );
}
function is_home() {
	return ! empty( $GLOBALS['scaf']['cond']['is_home'] );
}
function is_author( $authors = '' ) {
	return ! empty( $GLOBALS['scaf']['cond']['is_author'] );
}
function is_tag( $tags = '' ) {
	return ! empty( $GLOBALS['scaf']['cond']['is_tag'] );
}
function is_paged() {
	return ! empty( $GLOBALS['scaf']['cond']['is_paged'] );
}
function is_404() {
	return ! empty( $GLOBALS['scaf']['cond']['is_404'] );
}
function get_category_by_path( $path = '', $full_match = true ) {
	$cats = isset( $GLOBALS['scaf']['categories'] ) ? (array) $GLOBALS['scaf']['categories'] : array();
	return isset( $cats[ $path ] ) ? $cats[ $path ] : null;
}
function is_category( $cat = '' ) {
	return ! empty( $GLOBALS['scaf']['cond']['is_category'] );
}
function get_term_by( $field, $value, $taxonomy ) {
	$terms = isset( $GLOBALS['scaf']['terms'] ) ? (array) $GLOBALS['scaf']['terms'] : array();
	$key   = $taxonomy . ':' . (string) $value;
	return isset( $terms[ $key ] ) ? $terms[ $key ] : false;
}

function is_post_type_archive( $types = '' ) {
	if ( empty( $GLOBALS['scaf']['cond']['is_post_type_archive'] ) ) {
		return false;
	}
	if ( '' === $types ) {
		return true;
	}
	$current = (string) get_query_var( 'post_type' );
	return in_array( $current, (array) $types, true );
}

function is_tax( $taxonomies = '', $terms = '' ) {
	if ( empty( $GLOBALS['scaf']['cond']['is_tax'] ) ) {
		return false;
	}
	if ( '' === $taxonomies ) {
		return true;
	}
	$term = $GLOBALS['scaf']['term'];
	return $term instanceof WP_Term && in_array( $term->taxonomy, (array) $taxonomies, true );
}

/**
 * Read one function body from a theme file without executing its neighbours.
 *
 * @param string $file Module path.
 * @param string $name Function name.
 * @return string Empty when the function is missing.
 */
function scaf_function_body( $file, $name ) {
	$src = (string) file_get_contents( SA_SCAF_DIR . $file );
	$at  = strpos( $src, 'function ' . $name . '(' );
	if ( false === $at ) {
		return '';
	}
	$open = strpos( $src, '{', $at );
	if ( false === $open ) {
		return '';
	}
	$depth = 0;
	$len   = strlen( $src );
	for ( $i = $open; $i < $len; $i++ ) {
		if ( '{' === $src[ $i ] ) {
			++$depth;
		} elseif ( '}' === $src[ $i ] ) {
			--$depth;
			if ( 0 === $depth ) {
				return substr( $src, $open, $i - $open + 1 );
			}
		}
	}
	return '';
}

/* =========================================================================
 * 1 — coordinates: ASCII digits, a dot, no trailing zeros, no locale marks.
 * ========================================================================= */

require SA_SCAF_DIR . 'inc/helpers.php';

$GLOBALS['scaf']['mod']['sa_fa_digits'] = true; // Persian digits are ON: coordinates must ignore that.

scaf_eq( '29.27', sa_coord_text( 29.2700 ), 'a coordinate drops trailing zeros (29.2700 → 29.27)' );
scaf_eq( '29.27', sa_coord_text( '29.2700' ), 'a stored string coordinate formats the same way' );
scaf_eq( '51.2189', sa_coord_text( 51.2189 ), 'four decimals are kept (≈11 m)' );
scaf_eq( '0', sa_coord_text( -0.00001 ), 'negative zero is printed as 0' );
scaf_eq( '', sa_coord_text( '' ), 'an empty coordinate prints nothing' );
scaf_eq( '', sa_coord_text( 'نامعلوم' ), 'a non-numeric coordinate prints nothing' );
scaf_assert( false === strpos( sa_coord_text( 29.2700 ), '٫' ), 'no Persian decimal separator in a coordinate' );
scaf_assert( false === strpos( sa_coord_text( 1234.5 ), ',' ), 'no thousands separator in a coordinate' );
scaf_assert( false === strpbrk( sa_coord_text( 29.27 ), '۰۱۲۳۴۵۶۷۸۹' ), 'no Persian digit survives in a coordinate' );
scaf_assert( false === strpbrk( sa_coord_text( -3.515 ), '۰۱۲۳۴۵۶۷۸۹' ), 'a negative coordinate is ASCII too' );
scaf_eq( '35.6892, 51.389', sa_coord_text( 35.6892 ) . ', ' . sa_coord_text( 51.3890 ), 'the «29,2700° N» bug cannot come back' );

scaf_eq( '29.27° N, 51.2189° E', sa_coord_pair_label( 29.2700, 51.2189 ), 'the pair prints exactly as a reader expects' );
scaf_eq( '', sa_coord_pair_label( 29.27, '' ), 'half a pair prints nothing' );
scaf_eq( '29.27° N, 51.2189° E', sa_coord_pair_label( '29.2700', '51.2189' ), 'string meta values survive and trim the same way' );

/* Every live surface of a coordinate must go through the helper. */
$surfaces = array(
	'single-city.php'                               => 'the city identity card',
	'single-attraction.php'                         => 'the attraction quick facts',
	'template-parts/county/section-identity.php'    => 'the county identity card',
	'template-parts/entity/province-identity.php'   => 'the province identity card',
	'template-parts/entity/identity-attraction.php' => 'the attraction identity card',
);
foreach ( $surfaces as $file => $label ) {
	$src = (string) file_get_contents( SA_SCAF_DIR . $file );
	scaf_assert( '' !== $src, "{$label} is readable ({$file})" );
	scaf_assert( false !== strpos( $src, 'sa_coord_pair_label(' ), "{$label} prints the pair through the helper ({$file})" );
}

$helpers_src = (string) file_get_contents( SA_SCAF_DIR . 'inc/helpers.php' );
scaf_assert( false !== strpos( $helpers_src, 'function sa_coord_text(' ), 'the coordinate formatter exists' );
scaf_assert( false !== strpos( $helpers_src, 'function sa_coord_pair_label(' ), 'the pair label exists' );

/* =========================================================================
 * 2 — /season/{term}/page/N/ and /category/{slug}/page/N/ redirect, never 404.
 * ========================================================================= */

require SA_SCAF_DIR . 'inc/entity-bars.php';

/* 2a — the old behaviour is kept: /province/page/2/ and /city/page/2/. */
scaf_only( 'is_post_type_archive' );
$GLOBALS['scaf']['cond']['is_paged'] = true;
$GLOBALS['scaf']['query']            = array( 'post_type' => 'province' );
scaf_eq(
	'https://sarzaminaryan.ir/province/',
	sa_entity_bars_paged_redirect_url(),
	'/province/page/2/ still points at the archive (v2.13.3 behaviour kept)'
);

/* 2b — page 1 does nothing at all. */
$GLOBALS['scaf']['cond']['is_paged'] = false;
scaf_eq( '', sa_entity_bars_paged_redirect_url(), 'page 1 of a province archive is left alone' );

/* 2c — a season page that WordPress says is missing (page 43 of 11).
   The 404 state also clears `is_paged` and the queried object, as core does. */
$GLOBALS['scaf']['terms'] = array( 'travel_season:spring' => new WP_Term( 'spring', 'travel_season' ) );
$_SERVER['REQUEST_URI']   = '/season/spring/page/43/';
scaf_404( true );
scaf_assert( false === is_paged(), 'a 404 really does clear `is_paged` (core set_404)' );
scaf_eq(
	'https://sarzaminaryan.ir/travel_season/spring/',
	sa_entity_bars_paged_redirect_url(),
	'/season/spring/page/43/ (the live 404) points at /season/spring/'
);

/* 2d — the live page 12 of the same season answers 200 and must NOT be redirected. */
scaf_404( false );
$_SERVER['REQUEST_URI'] = '/season/spring/page/12/';
scaf_eq( '', sa_entity_bars_paged_redirect_url(), '/season/spring/page/12/ answers 200 and is left alone' );

/* 2d-bis — the same URL, this time 404 (a page that later outlives its listing),
   still lands on the term: the path decides, not the flags. */
scaf_404( true );
scaf_eq(
	'https://sarzaminaryan.ir/travel_season/spring/',
	sa_entity_bars_paged_redirect_url(),
	'a paged season URL that has become a 404 still lands on the term'
);
scaf_404( false );

/* 2e — a missing category page (page 7 of 6). */
$GLOBALS['scaf']['categories'] = array( '/camping-survival' => new WP_Term( 'camping-survival', 'category' ) );
$_SERVER['REQUEST_URI']        = '/category/camping-survival/page/7/';
scaf_404( true );
scaf_eq(
	'https://sarzaminaryan.ir/category/camping-survival/',
	sa_entity_bars_paged_redirect_url(),
	'/category/camping-survival/page/7/ (the live 404) points at the category'
);

/* 2e-bis — a nested category resolves through its full path. */
$GLOBALS['scaf']['categories']['/camping-survival/gear'] = new WP_Term( 'gear', 'category' );
$_SERVER['REQUEST_URI'] = '/category/camping-survival/gear/page/4/';
scaf_eq(
	'https://sarzaminaryan.ir/category/gear/',
	sa_entity_bars_paged_redirect_url(),
	'a nested category page resolves through get_category_by_path()'
);

/* 2e-ter — a query string after the page number changes nothing. */
$_SERVER['REQUEST_URI'] = '/category/camping-survival/page/7/?utm_source=x';
scaf_eq(
	'https://sarzaminaryan.ir/category/camping-survival/',
	sa_entity_bars_paged_redirect_url(),
	'the query string is dropped before parsing'
);

/* 2e-quater — without the trailing slash the same URL still resolves. */
$_SERVER['REQUEST_URI'] = '/category/camping-survival/page/7';
scaf_eq(
	'https://sarzaminaryan.ir/category/camping-survival/',
	sa_entity_bars_paged_redirect_url(),
	'a missing trailing slash does not break the match'
);

/* 2f — a 404 that is not a paged archive is never redirected (keep real 404s). */
$_SERVER['REQUEST_URI'] = '/this-page-should-be-404-xyz/';
scaf_eq( '', sa_entity_bars_paged_redirect_url(), 'an ordinary 404 keeps its 404 — no soft redirects' );

$_SERVER['REQUEST_URI'] = '/policy/';
scaf_eq( '', sa_entity_bars_paged_redirect_url(), '/policy/ keeps its 404 (the real page is /editorial-policy/)' );

/* 2g — a missing page of an unrelated taxonomy keeps its status too. */
$_SERVER['REQUEST_URI'] = '/attraction-type/beach/page/9/';
scaf_eq( '', sa_entity_bars_paged_redirect_url(), 'attraction_type is not redirected (it has real pages)' );

/* 2h — `page/1/` is never redirected, and neither is an unknown season. */
$_SERVER['REQUEST_URI'] = '/season/spring/page/1/';
scaf_eq( '', sa_entity_bars_paged_redirect_url(), 'page/1/ of a season is not redirected' );

$_SERVER['REQUEST_URI'] = '/season/nowhere/page/9/';
scaf_eq( '', sa_entity_bars_paged_redirect_url(), 'an unknown season term has no target, so the 404 stays' );

/* 2h-bis — the parser itself, with no WordPress state at all. */
scaf_eq(
	array( 'family' => 'season', 'slug' => 'spring', 'page' => 43 ),
	sa_paged_404_parts( '/season/spring/page/43/' ),
	'the path parser is pure and reads the family, the slug and the page'
);
scaf_eq( array(), sa_paged_404_parts( '/season/spring/' ), 'an archive index is not a paged URL' );
scaf_eq( array(), sa_paged_404_parts( '/season/spring/page/0/' ), 'page zero is not a paged URL' );
scaf_eq(
	array( 'family' => 'category', 'slug' => 'a/b', 'page' => 3 ),
	sa_paged_404_parts( '/category/a/b/page/3/' ),
	'a nested category keeps its whole slug'
);

/* 2i — the wrapper sends a 301 and stops the request (the exit is real). */
$wrapper = scaf_function_body( 'inc/entity-bars.php', 'sa_entity_bars_redirect_paged' );
scaf_assert( '' !== $wrapper, 'the redirect wrapper is readable' );
scaf_assert( false !== strpos( $wrapper, 'sa_entity_bars_paged_redirect_url()' ), 'the wrapper asks the pure function for the target' );
scaf_assert( false !== strpos( $wrapper, 'wp_safe_redirect( $url, 301 )' ), 'the wrapper redirects permanently' );
scaf_assert( false !== strpos( $wrapper, 'exit;' ), 'the wrapper stops the request after the redirect' );
scaf_assert( false === strpos( $wrapper, 'get_queried_object' ), 'the decision logic lives in the pure function, not in the wrapper' );
$decision = scaf_function_body( 'inc/entity-bars.php', 'sa_entity_bars_paged_redirect_url' );
scaf_assert( false !== strpos( $decision, 'sa_redirect_request_path' ), 'the 404 branch reuses the theme path reader (the one behind the live /ostan/ 301s)' );
scaf_assert( false !== strpos( $decision, 'sa_paged_404_redirect_url( $path )' ), 'the 404 branch feeds the path to the pure decision' );
scaf_assert( false === strpos( $decision, 'get_queried_object' ), 'the 404 branch does not rely on a queried object that set_404() has thrown away' );
scaf_assert( false === strpos( $decision, "'category_name'" ), 'the 404 branch does not rely on a query var that set_404() has cleared' );
scaf_assert( false !== strpos( $decision, 'is_404()' ), 'a real 404 is still the gate — healthy pages are never redirected' );

/* =========================================================================
 * 3 — the canonical: /city-contrib/ and the author archive.
 * ========================================================================= */

$seo_src        = (string) file_get_contents( SA_SCAF_DIR . 'inc/seo.php' );
$canonical_body = scaf_function_body( 'inc/seo.php', 'sa_seo_canonical' );
scaf_assert( '' !== $canonical_body, 'sa_seo_canonical() is readable in inc/seo.php' );
scaf_assert( false !== strpos( $canonical_body, "get_query_var( 'sa_experience_form' )" ), 'the experience form is recognised in the canonical' );
scaf_assert( false !== strpos( $canonical_body, "home_url( '/city-contrib/' )" ), 'the experience-form canonical is /city-contrib/, without the prefill parameter' );
scaf_assert( false !== strpos( $canonical_body, 'is_author()' ), 'an author archive has a canonical branch' );
scaf_assert( false !== strpos( $canonical_body, 'get_author_posts_url' ), 'the author canonical is the author archive URL' );

/* The branch order, checked on code only: the docblock above the branch names
   `is_home()` in prose, so comments must be stripped before comparing positions. */
$canonical_code = (string) preg_replace( '#/\*.*?\*/|//[^\n]*#s', '', $canonical_body );
scaf_assert(
	strpos( $canonical_code, "get_query_var( 'sa_experience_form' )" ) < strpos( $canonical_code, 'is_home()' ),
	'the experience-form branch runs BEFORE is_home(), or the posts page wins the canonical'
);

/* Execute the real body: it is pure conditional logic, so the shims are enough. */
eval( 'function scaf_canonical() ' . $canonical_body ); // phpcs:ignore Squiz.PHP.Eval.Discouraged -- the body is read from the theme, not written here.

scaf_only( 'is_home' );
$GLOBALS['scaf']['query'] = array( 'sa_experience_form' => '1', 'city' => 'تهران' );
scaf_eq(
	'https://sarzaminaryan.ir/city-contrib/',
	scaf_canonical(),
	'/city-contrib/?city=تهران canonicalises to /city-contrib/ (is_home is true on that route)'
);

$GLOBALS['scaf']['query'] = array( 'sa_experience_form' => '1' );
scaf_eq( 'https://sarzaminaryan.ir/city-contrib/', scaf_canonical(), 'bare /city-contrib/ canonicalises to itself, not to the posts page' );

$GLOBALS['scaf']['query'] = array();
scaf_eq( 'https://sarzaminaryan.ir/blog/', scaf_canonical(), 'the real posts page keeps its own canonical' );

scaf_only( 'is_author' );
$GLOBALS['scaf']['query'] = array( 'author' => 7 );
scaf_eq( 'https://sarzaminaryan.ir/author/sarzaminaryan/', scaf_canonical(), 'an author archive now has a canonical at all' );

$GLOBALS['scaf']['query'] = array( 'author' => 7, 'paged' => 2 );
scaf_eq(
	'https://sarzaminaryan.ir/author/sarzaminaryan/page/2/',
	scaf_canonical(),
	'an author page 2 canonicalises to its own page, not to page 1'
);

/* =========================================================================
 * 4 — the guide category archive lists the section's own type as well.
 * ========================================================================= */

$hub = (string) file_get_contents( SA_SCAF_DIR . 'inc/guide-hub.php' );
scaf_assert( '' !== $hub, 'inc/guide-hub.php ships' );
scaf_assert( false !== strpos( $hub, '! empty( $query->is_category )' ), 'sa_guide_pre_get_posts() notices a guide category' );
scaf_assert( false !== strpos( $hub, 'array_values( array_diff( (array) sa_guide_types(), array( \'post\' ) ) )' ), 'the category branch takes the section types that are not `post`' );
scaf_assert( false !== strpos( $hub, 'array_merge( array( \'post\' ), $extra )' ), 'the category keeps `post` and adds the section types' );
scaf_assert( false !== strpos( $hub, "sa_guide_has_guides()" ), 'the widening only happens after the migration has landed' );

/* The category branch must return early: it may never re-set pagination. */
$pre = scaf_function_body( 'inc/guide-hub.php', 'sa_guide_pre_get_posts' );
$cat_block_start = strpos( $pre, '! empty( $query->is_category )' );
$cat_block_end   = strpos( $pre, 'if ( ! $archive && ! $on_hub )' );
scaf_assert( false !== $cat_block_start && false !== $cat_block_end, 'the category branch is delimited' );
if ( false !== $cat_block_start && false !== $cat_block_end ) {
	$cat_block = substr( $pre, $cat_block_start, $cat_block_end - $cat_block_start );
	scaf_assert( false === strpos( $cat_block, "posts_per_page" ), 'the category branch never changes the page size' );
	scaf_assert( false === strpos( $cat_block, 'post_status' ), 'the category branch never changes post status' );
	scaf_assert( false !== strpos( $cat_block, 'return;' ), 'the category branch returns before the hub re-configures the query' );
}

/* =========================================================================
 * 5 — a neighbour that is a redirect source keeps its Persian name.
 * ========================================================================= */

require SA_SCAF_DIR . 'inc/redirects.php';
require SA_SCAF_DIR . 'inc/geo-counties.php';

scaf_eq(
	'/city/dashtestan/',
	sa_redirect_target_for_path( '/city/borazjan/' ),
	'borazjan is still a redirect source for دشتستان'
);

$neighbour = sa_county_parse_neighbor( 'borazjan - شمال‌شرق' );
scaf_eq( 'دشتستان', $neighbour['label'], 'a neighbour given as a redirect source prints the Persian county name, not the Latin slug' );
scaf_eq( 'شمال‌شرق', $neighbour['dir'], 'the direction of the neighbour is kept' );
scaf_eq( '', $neighbour['url'], 'the redirect source is never linked as if it were a page' );

$known = sa_county_parse_neighbor( 'dashtestan - جنوب' );
scaf_eq( 'دشتستان', $known['label'], 'a normal registry neighbour still resolves' );

$unknown = sa_county_parse_neighbor( 'نامک-ناموجود - شمال' );
scaf_eq( 'نامک-ناموجود', $unknown['label'], 'an unknown neighbour still prints its own text' );

/* =========================================================================
 * 5b — Phase-1 SEO (2026-12-30): archive meta fallbacks + category
 * pagination noindex. The live crawl found all 17 attraction_type archives
 * and the camping category rendering with NO meta description, and camping
 * page/2..7 as the only index,follow paginated archive.
 * ========================================================================= */

/* sa_seo_description() cannot be slice-extracted: its body holds a ':root{'
 * string literal, which defeats the brace counter. Check the whole module
 * for the two fallback strings instead — they exist nowhere else. */
$seo_src = (string) file_get_contents( SA_SCAF_DIR . 'inc/seo.php' );
scaf_assert( false !== strpos( $seo_src, 'دیدنی‌های ایران با نوع' ), 'attraction_type archives get a named meta-description fallback (Phase-1 SEO-06)' );
scaf_assert( false !== strpos( $seo_src, 'راهنماها و مطالب دستهٔ' ), 'category archives get a named meta-description fallback (Phase-1 SEO-06)' );

$seo_robots = scaf_function_body( 'inc/seo.php', 'sa_seo_robots' );
/* v2.55.46 (دستور مالک ۲۰۲۶-۱۲-۳۱): به‌جای قاعدهٔ صفحه‌بندی‌شدهٔ دسته، «همهٔ آرشیوهای
 * فرعی» (دسته/برچسب/تاریخ/نویسنده) از یک تابع بسته می‌شوند و آرشیو دسته از نقشهٔ
 * سایت هم حذف می‌شود. گارد به خود تابع گره خورده است، نه به جزئیات بدنه. */
scaf_assert( false !== strpos( $seo_robots, 'sa_seo_is_secondary_archive()' ), 'sa_seo_robots() closes every secondary archive through sa_seo_is_secondary_archive() (v2.55.46)' );
$seo_secondary = scaf_function_body( 'inc/seo.php', 'sa_seo_is_secondary_archive' );
scaf_assert( false !== strpos( $seo_secondary, 'is_category()' ) && false !== strpos( $seo_secondary, 'is_tag()' ) && false !== strpos( $seo_secondary, 'is_date()' ) && false !== strpos( $seo_secondary, 'is_author()' ), 'secondary archives cover category, tag, date and author (v2.55.46)' );

/* =========================================================================
 * 5c — Phase-2 SEO (2026-12-30): front-page pagination noindex + WP sample
 * slugs answer 410 on 404. `is_front_page()` in the robots body and the 410
 * helper in the module (status_header call) are the two load-bearing facts.
 * ========================================================================= */

scaf_assert( false !== strpos( $seo_robots, 'is_front_page()' ), 'paged front-page views are noindex (Phase-2 index cleanup)' );
scaf_assert( false !== strpos( $seo_src, 'sa_seo_send_sample_gone_header' ) && false !== strpos( $seo_src, 'status_header( 410 )' ), 'deleted WP sample slugs answer 410 Gone (Phase-2 index cleanup)' );

/* =========================================================================
 * 5d — Phase-3 SEO (2026-12-30): image alt completion at render time. The
 * crawl counted 1,156 empty alts (32%) while content images are alted in the
 * export — the gaps were the card helper's hardcoded alt="" and the loop-only
 * thumbnail filter. Guard both load-bearing facts.
 * ========================================================================= */

$design_src = (string) file_get_contents( SA_SCAF_DIR . 'inc/design-2026.php' );
scaf_assert( false === strpos( $design_src, '" alt="" class="' ), 'card covers never hardcode an empty alt (Phase-3 SEO-10)' );
scaf_assert( false !== strpos( $design_src, '_wp_attachment_image_alt' ) && false !== strpos( $design_src, 'sa_2026_cover_markup' ), 'card cover alt falls back to attachment meta then post title (Phase-3 SEO-10)' );
scaf_assert( false !== strpos( $seo_src, 'post_excerpt' ) && false !== strpos( $seo_src, "role'] ) && 'presentation'" ), 'thumbnail alt filter falls back to caption/title outside the loop (Phase-3 SEO-10)' );
$sports_src = (string) file_get_contents( SA_SCAF_DIR . 'inc/sports-hub.php' );
scaf_assert( false !== strpos( $sports_src, 'mb_strlen( $probe' ) && false !== strpos( $sports_src, '<= 72' ), 'sports titles respect the 72-char cap (Phase-3 SEO-11)' );

/* =========================================================================
 * 5e — Phase-3 SEO round 2 (2026-12-30): the post-install crawl showed the
 * remaining empty alts were the header logo (1 per page) and the hard-coded
 * alt="" on random-attraction cards (4 per attraction page). Both now carry
 * meaningful alt text. Guard the exact templates.
 * ========================================================================= */

$random_src = (string) file_get_contents( SA_SCAF_DIR . 'template-parts/attraction/random.php' );
scaf_assert( false === strpos( $random_src, 'alt=""' ) && false !== strpos( $random_src, 'esc_attr( $sa_ran_title )' ), 'random attraction cards carry the attraction title as alt (Phase-3 SEO-10)' );
foreach ( array( 'header.php', 'header-home.php', 'footer-home.php' ) as $hdr_file ) {
	$hdr_src = (string) file_get_contents( SA_SCAF_DIR . $hdr_file );
	scaf_assert( false !== strpos( $hdr_src, 'esc_attr( $sa_brand )' ) && false === strpos( $hdr_src, 'alt="" width=' ) && false === strpos( $hdr_src, "alt=\"\"\n" ), $hdr_file . ' logo carries the brand name as alt (Phase-3 SEO-10)' );
}

/* =========================================================================
 * 6 — the release names itself, so this guard pins the build it protects.
 * ========================================================================= */

$functions = (string) file_get_contents( SA_SCAF_DIR . 'functions.php' );
$style     = (string) file_get_contents( SA_SCAF_DIR . 'style.css' );
scaf_assert( false !== strpos( $functions, "define( 'SA_CHILD_VERSION', '2.55.47' )" ), 'functions.php carries the current version' );
// The style.css version is read from functions.php, so the two pins cannot drift apart
// (the 2.50.1 bump updated only the first line and this guard went red unnoticed).
if ( preg_match( "/define\( 'SA_CHILD_VERSION', '([^']+)' \)/", $functions, $scaf_ver ) ) {
	scaf_assert( false !== strpos( $style, 'Version: ' . $scaf_ver[1] ), 'style.css carries the same version' );
} else {
	scaf_assert( false, 'functions.php defines SA_CHILD_VERSION' );
}

if ( $GLOBALS['scaf']['failures'] > 0 ) {
	fwrite( STDERR, $GLOBALS['scaf']['failures'] . " assertion(s) failed\n" );
	exit( 1 );
}

echo "ALL TESTS PASSED\n";

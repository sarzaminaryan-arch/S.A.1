<?php
/**
 * Regression test — v2.42.0:
 *   1. Dashboard 100% native mobile-first responsiveness (zero forced 1560px desktop zoom/scaling).
 *   2. Dashboard dual-theme luxury palette (Dark: obsidian + amber yellow + luxury gold; Light: minimal white + deep navy + amber yellow).
 *   3. Map interaction scroll discipline (no scroll-jump away from county map on county selection; centered map focus helper).
 *   4. Framed dashboard `body_class` filter (`sa-dash--framed` / `sa-dash-standalone`).
 *   5. Root homepage (`/`, `/index.php`) & detached `page_for_posts=0` immunity in `sa_guide_redirect_posts_page()` (fixes Opera `/` → `/travel-guide/`).
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-dashboard-v242.php
 *
 * @package Sarzaminaryan_Child
 */

declare(strict_types=1);

define( 'ABSPATH', '/tmp/' );
define( 'SA_CHILD_DIR', dirname( __DIR__ ) . '/' );
define( 'SA_CHILD_URI', 'https://example.test/wp-content/themes/sarzaminaryan-child/' );
define( 'SA_CHILD_VERSION', '2.42.0' );

$GLOBALS['t242'] = array(
	'is_admin'       => false,
	'is_home'        => false,
	'is_front_page'  => false,
	'is_page_dash'   => false,
	'options'        => array( 'page_for_posts' => 0 ),
	'query_vars'     => array(),
	'redirects'      => array(),
);

function add_action( $h, $c, $p = 10, $a = 1 ) {}
function add_filter( $h, $c, $p = 10, $a = 1 ) {}
function apply_filters( $tag, $value ) { return $value; }
function is_admin() { return ! empty( $GLOBALS['t242']['is_admin'] ); }
function is_home() { return ! empty( $GLOBALS['t242']['is_home'] ); }
function is_front_page() { return ! empty( $GLOBALS['t242']['is_front_page'] ); }
function is_page( $slug = '' ) { return 'dashboard' === $slug && ! empty( $GLOBALS['t242']['is_page_dash'] ); }
function is_page_template( $tpl = '' ) { return 'template-dashboard.php' === $tpl && ! empty( $GLOBALS['t242']['is_page_dash'] ); }
function get_option( $k, $default = false ) { return array_key_exists( $k, $GLOBALS['t242']['options'] ) ? $GLOBALS['t242']['options'][ $k ] : $default; }
function get_query_var( $k, $default = '' ) { return $GLOBALS['t242']['query_vars'][ $k ] ?? $default; }
function wp_unslash( $v ) { return is_string( $v ) ? stripslashes( $v ) : $v; }
function wp_parse_url( $url, $component = -1 ) { return parse_url( $url, $component ); }
function home_url( $path = '/' ) { return 'https://example.test' . $path; }
function wp_safe_redirect( $location, $status = 302 ) {
	$GLOBALS['t242']['redirects'][] = array( 'location' => $location, 'status' => $status );
	throw new RuntimeException( 'REDIRECT:' . $status . ':' . $location );
}

function sa_v242_assert( bool $cond, string $msg ): void {
	if ( ! $cond ) {
		fwrite( STDERR, "FAIL: {$msg}\n" );
		exit( 1 );
	}
}

/* -------------------------------------------------------------------------
 * 1) CSS checks: mobile-first responsive + Dark (Amber/Gold) + Light (White/Navy/Amber)
 * ------------------------------------------------------------------------- */
$css = (string) file_get_contents( SA_CHILD_DIR . 'assets/css/dashboard.css' );

sa_v242_assert( false === strpos( $css, 'width: 1560px' ), 'css: forced 1560px desktop width removed' );
sa_v242_assert( false === strpos( $css, 'max-width: 1560px' ), 'css: old 1560px desktop-scaling media query removed' );
sa_v242_assert( false !== strpos( $css, '@media (max-width: 1140px)' ), 'css: tablet/small-laptop responsive breakpoint present' );
sa_v242_assert( false !== strpos( $css, '@media (max-width: 900px)' ), 'css: portrait-tablet responsive breakpoint present' );
sa_v242_assert( false !== strpos( $css, '@media (max-width: 640px)' ), 'css: mobile responsive breakpoint present' );
sa_v242_assert( false !== strpos( $css, '--accent: #f59e0b;' ) && false !== strpos( $css, '--gold: #d4af37;' ), 'css: dark theme defines amber yellow + luxury gold palette' );
sa_v242_assert( false !== strpos( $css, ':root[data-theme="light"] .sa-app' ) && false !== strpos( $css, '--txt: #0f294a;' ) && false !== strpos( $css, '--panel: #ffffff;' ), 'css: light theme defines minimal white + deep navy + amber palette' );
sa_v242_assert( false !== strpos( $css, '.sa-county-quickbar' ), 'css: inline county quickbar styled for non-jumping map workflow' );
sa_v242_assert( false !== strpos( $css, 'vector-effect: non-scaling-stroke;' ), 'css: SVG map paths use non-scaling-stroke so small provinces & zoom never get thick strokes' );
sa_v242_assert( false === strpos( $css, 'filter: drop-shadow(' ), 'css: SVG map paths avoid filter: drop-shadow to prevent mobile Chrome GPU zoom artifacts' );
sa_v242_assert( false !== strpos( $css, '.sa-app svg path:focus' ) && false !== strpos( $css, 'outline: none !important;' ), 'css: SVG paths suppress thick rectangular focus outline box on tap' );
sa_v242_assert( false !== strpos( $css, '.sa-table tbody td.num' ) && false !== strpos( $css, 'white-space: nowrap;' ), 'css: matrix table keeps Persian numbers and city names unbroken' );

/* -------------------------------------------------------------------------
 * 2) JS checks: zero desktop zoom hack, non-jumping county map, live theme repaint
 * ------------------------------------------------------------------------- */
$js = (string) file_get_contents( SA_CHILD_DIR . 'assets/js/dashboard.js' );

sa_v242_assert( false === strpos( $js, 'DESIGN_WIDTH' ), 'js: forced desktop DESIGN_WIDTH scaling hack removed' );
sa_v242_assert( false === strpos( $js, 'app.style.zoom' ), 'js: app.style.zoom scaling removed' );
sa_v242_assert( false !== strpos( $js, 'function scrollIntoViewClean(' ), 'js: header-aware centered map scroll helper present' );
sa_v242_assert( false !== strpos( $js, 'selectCounty( provinceSlug, c.slug, false )' ), 'js: clicking a county on the county map does not jump scroll away from the map' );
sa_v242_assert( false !== strpos( $js, "selectCounty( provinceSlug, btn.getAttribute( 'data-county' ), false )" ), 'js: clicking a county chip does not jump scroll away from the map' );
sa_v242_assert( false !== strpos( $js, 'function renderCountyQuickbar(' ), 'js: inline county quickbar renderer present' );
sa_v242_assert( false !== strpos( $js, 'function recolorCountyMap(' ), 'js: live county map theme recolor helper present' );

/* -------------------------------------------------------------------------
 * 3) Template & PHP checks: framed header/footer + body class + quickbar hook
 * ------------------------------------------------------------------------- */
$tpl = (string) file_get_contents( SA_CHILD_DIR . 'template-dashboard.php' );
sa_v242_assert( false !== strpos( $tpl, 'get_header()' ) && false !== strpos( $tpl, 'get_footer()' ), 'template: keeps site header and footer' );
sa_v242_assert( false !== strpos( $tpl, 'id="sa-county-quickbar"' ), 'template: renders inline county quickbar below county map' );
sa_v242_assert( false !== strpos( $tpl, 'id="sa-theme-toggle"' ), 'template: keeps dark/light theme toggle button' );

require_once SA_CHILD_DIR . 'inc/dashboard.php';
$GLOBALS['t242']['is_page_dash'] = true;
$classes = sa_dashboard_body_class( array( 'page' ) );
sa_v242_assert( in_array( 'sa-dash--framed', $classes, true ), 'dashboard: adds sa-dash--framed body class on dashboard page' );
$GLOBALS['t242']['is_page_dash'] = false;
$other_classes = sa_dashboard_body_class( array( 'page' ) );
sa_v242_assert( ! in_array( 'sa-dash--framed', $other_classes, true ), 'dashboard: does not leak sa-dash--framed onto other pages' );

/* -------------------------------------------------------------------------
 * 4) Opera homepage → /travel-guide/ guard in sa_guide_redirect_posts_page()
 * ------------------------------------------------------------------------- */
require_once SA_CHILD_DIR . 'inc/guide-hub.php';

// 4a) Root `/` must NEVER redirect even if WP_Query flags is_home=true, is_front_page=false & page_for_posts > 0.
$GLOBALS['t242']['is_home']                  = true;
$GLOBALS['t242']['is_front_page']            = false;
$GLOBALS['t242']['options']['page_for_posts'] = 9;
$GLOBALS['t242']['redirects']                = array();
$_SERVER['REQUEST_URI']                      = '/';
sa_guide_redirect_posts_page();
sa_v242_assert( empty( $GLOBALS['t242']['redirects'] ), 'guide-hub: root `/` never redirects to /travel-guide/' );

// 4b) `/index.php` must NEVER redirect either.
$_SERVER['REQUEST_URI'] = '/index.php?utm_source=opera';
sa_guide_redirect_posts_page();
sa_v242_assert( empty( $GLOBALS['t242']['redirects'] ), 'guide-hub: `/index.php` never redirects to /travel-guide/' );

// 4c) When page_for_posts = 0 (detached since v2.40.0), sa_guide_redirect_posts_page() never fires.
$GLOBALS['t242']['options']['page_for_posts'] = 0;
$_SERVER['REQUEST_URI']                       = '/some-virtual-route/';
sa_guide_redirect_posts_page();
sa_v242_assert( empty( $GLOBALS['t242']['redirects'] ), 'guide-hub: detached page_for_posts=0 never redirects' );

// 4d) Explicit posts page (`/blog/`) still redirects when page_for_posts > 0.
$GLOBALS['t242']['options']['page_for_posts'] = 9;
$_SERVER['REQUEST_URI']                       = '/blog/';
$caught = false;
try {
	sa_guide_redirect_posts_page();
} catch ( RuntimeException $e ) {
	$caught = ( 0 === strpos( $e->getMessage(), 'REDIRECT:301:https://example.test/travel-guide/' ) );
}
sa_v242_assert( $caught, 'guide-hub: real /blog/ posts page still 301-redirects to /travel-guide/' );

echo "PASS: v2.42.0 dashboard mobile-first responsive, luxury dark/light themes, map scroll stability, and homepage redirect immunity\n";

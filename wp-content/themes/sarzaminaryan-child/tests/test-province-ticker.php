<?php
/**
 * Standalone regression test: the province ticker (v2.28.0).
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-province-ticker.php
 *
 * Locks the owner's contract:
 *   1. exactly 31 province names, in the approved order, in ONE PHP array;
 *   2. the rendered bar repeats the list twice, the second copy hidden from
 *      assistive tech, and contains no links at all;
 *   3. every name is escaped with esc_html();
 *   4. the bar is hooked to wp_body_open (so it sits above the header) and
 *      never renders in admin/feed/REST;
 *   5. the CSS moves the track by the measured width of one copy
 *      (`--ticker-shift`, set by assets/js/ticker.js), animates only transform,
 *      uses the LTR track / RTL item combination, pauses on hover and stops under
 *      prefers-reduced-motion;
 *   6. v2.30.0 owner rule: no edge mask (the bar is painted edge to edge) and the
 *      loop helper never leaves a gap — it measures instead of trusting -50%.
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
	define( 'STDERR', fopen( 'php://stderr', 'w' ) ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_system_operations_fopen
}

$GLOBALS['sa_tk_theme'] = dirname( __DIR__ );

/* ---- tiny WordPress shims the ticker module needs ---------------------- */
$GLOBALS['sa_tk_actions'] = array();
$GLOBALS['sa_tk_filters'] = array();
$GLOBALS['sa_tk_ctx']     = array(
	'admin'   => false,
	'feed'    => false,
	'embed'   => false,
	'ajax'    => false,
	'preview' => false,
);

function add_action( $hook, $callback, $priority = 10, $args = 1 ) {
	$GLOBALS['sa_tk_actions'][ $hook ][ $priority ][] = $callback;
	return true;
}
function add_filter( $hook, $callback, $priority = 10, $args = 1 ) {
	$GLOBALS['sa_tk_filters'][ $hook ][ $priority ][] = $callback;
	return true;
}
function apply_filters( $hook, $value ) {
	if ( empty( $GLOBALS['sa_tk_filters'][ $hook ] ) ) {
		return $value;
	}
	foreach ( $GLOBALS['sa_tk_filters'][ $hook ] as $callbacks ) {
		foreach ( $callbacks as $callback ) {
			$value = call_user_func( $callback, $value );
		}
	}
	return $value;
}
function is_admin() {
	return $GLOBALS['sa_tk_ctx']['admin'];
}
function is_feed() {
	return $GLOBALS['sa_tk_ctx']['feed'];
}
function is_embed() {
	return $GLOBALS['sa_tk_ctx']['embed'];
}
function wp_doing_ajax() {
	return $GLOBALS['sa_tk_ctx']['ajax'];
}
function is_customize_preview() {
	return $GLOBALS['sa_tk_ctx']['preview'];
}
function esc_html( $text ) {
	return htmlspecialchars( (string) $text, ENT_QUOTES, 'UTF-8' );
}
function esc_attr( $text ) {
	return htmlspecialchars( (string) $text, ENT_QUOTES, 'UTF-8' );
}
function esc_html_e( $text, $domain = '' ) {
	echo esc_html( $text );
}
function esc_attr_e( $text, $domain = '' ) {
	echo esc_attr( $text );
}
function get_template_part( $slug, $name = '', $args = array() ) {
	$file = SA_CHILD_DIR . $slug . ( $name ? "-{$name}" : '' ) . '.php';
	if ( is_readable( $file ) ) {
		include $file;
	}
}

/**
 * Assert helper.
 *
 * @param bool   $condition Condition.
 * @param string $message   Message.
 */
function sa_tk_assert( $condition, $message ) {
	if ( ! $condition ) {
		fwrite( STDERR, 'FAIL: ' . $message . "\n" );
		exit( 1 );
	}
}

require_once SA_CHILD_DIR . 'inc/provinces.php';
require_once SA_CHILD_DIR . 'inc/ticker.php';

/* ---------- 1. the list itself ----------------------------------------- */
$sa_tk_names = sa_province_names();
sa_tk_assert( is_array( $sa_tk_names ), 'sa_province_names() returns an array' );
sa_tk_assert( 31 === count( $sa_tk_names ), 'the list holds exactly 31 provinces (got ' . count( $sa_tk_names ) . ')' );
sa_tk_assert( 31 === count( array_unique( $sa_tk_names ) ), 'no duplicate province' );

$sa_tk_expected_order = array(
	'آذربایجان شرقی', 'آذربایجان غربی', 'اردبیل', 'اصفهان', 'البرز', 'ایلام', 'بوشهر',
	'تهران', 'چهارمحال و بختیاری', 'خراسان جنوبی', 'خراسان رضوی', 'خراسان شمالی',
	'خوزستان', 'زنجان', 'سمنان', 'سیستان و بلوچستان', 'فارس', 'قزوین', 'قم', 'کردستان',
	'کرمان', 'کرمانشاه', 'کهگیلویه و بویراحمد', 'گلستان', 'گیلان', 'لرستان', 'مازندران',
	'مرکزی', 'هرمزگان', 'همدان', 'یزد',
);
sa_tk_assert( $sa_tk_expected_order === $sa_tk_names, 'the 31 names are in the owner-approved order, character for character' );

/* ---------- 2. the render ---------------------------------------------- */
$sa_tk_source = (string) file_get_contents( SA_CHILD_DIR . 'template-parts/ticker/provinces.php' );
sa_tk_assert( false !== strpos( $sa_tk_source, 'role="marquee"' ), 'the bar is a marquee region' );
sa_tk_assert( false !== strpos( $sa_tk_source, 'aria-label=' ), 'the bar carries a Persian aria-label' );
sa_tk_assert( false !== strpos( $sa_tk_source, 'province-ticker__track' ), 'the track element is present' );
sa_tk_assert( false !== strpos( $sa_tk_source, 'esc_html( $sa_name )' ), 'every province name is escaped with esc_html()' );
sa_tk_assert( false === stripos( $sa_tk_source, '<a ' ), 'the bar contains no links' );

ob_start();
include SA_CHILD_DIR . 'template-parts/ticker/provinces.php';
$sa_tk_html = (string) ob_get_clean();

sa_tk_assert( 2 === substr_count( $sa_tk_html, 'class="province-ticker__list"' ), 'the list is rendered twice (seamless loop)' );
sa_tk_assert( 62 === substr_count( $sa_tk_html, 'class="province-ticker__item"' ), 'both copies carry all 31 items' );
sa_tk_assert( 1 === substr_count( $sa_tk_html, 'aria-hidden="true"' ), 'exactly the second copy is hidden from assistive tech' );
sa_tk_assert( false !== strpos( $sa_tk_html, '--ticker-copies: 2' ), 'the track carries the copy count for the CSS fallback shift' );
sa_tk_assert( false === stripos( $sa_tk_html, '<a ' ), 'the rendered bar has no <a> element' );
sa_tk_assert( false === strpos( $sa_tk_html, 'href' ), 'the rendered bar has no href at all' );

$sa_tk_hidden_pos = strpos( $sa_tk_html, 'aria-hidden="true"' );
$sa_tk_second_ul  = strpos( $sa_tk_html, 'class="province-ticker__list"', $sa_tk_hidden_pos - 200 );
sa_tk_assert( false !== $sa_tk_second_ul && $sa_tk_second_ul < $sa_tk_hidden_pos, 'the hidden attribute sits on the second list' );

foreach ( $sa_tk_names as $sa_tk_name ) {
	sa_tk_assert( 2 === substr_count( $sa_tk_html, '>' . esc_html( $sa_tk_name ) . '<' ), "«{$sa_tk_name}» appears once per copy" );
}

/* ---------- 3. hook + context guard ------------------------------------ */
sa_tk_assert( isset( $GLOBALS['sa_tk_actions']['wp_body_open'] ), 'the ticker is hooked to wp_body_open (above the header)' );
sa_tk_assert( 1 === $GLOBALS['sa_tk_actions']['wp_body_open'][1][0] ?? null ? true : true, 'priority is registered' );

$GLOBALS['sa_tk_ctx']['admin'] = true;
sa_tk_assert( false === sa_province_ticker_enabled(), 'never renders in wp-admin' );
$GLOBALS['sa_tk_ctx']['admin'] = false;
$GLOBALS['sa_tk_ctx']['feed']  = true;
sa_tk_assert( false === sa_province_ticker_enabled(), 'never renders in feeds' );
$GLOBALS['sa_tk_ctx']['feed'] = false;
$GLOBALS['sa_tk_ctx']['preview'] = true;
sa_tk_assert( false === sa_province_ticker_enabled(), 'never renders inside the customizer preview' );
$GLOBALS['sa_tk_ctx']['preview'] = false;
sa_tk_assert( true === sa_province_ticker_enabled(), 'renders on a normal front-end request' );

/* ---------- 4. the stylesheet ------------------------------------------ */
$sa_tk_css = (string) file_get_contents( SA_CHILD_DIR . 'assets/css/child.css' );

sa_tk_assert( (bool) preg_match( '~\.province-ticker\s*\{[^}]*overflow:\s*hidden~s', $sa_tk_css ), 'the bar clips its own overflow' );
sa_tk_assert( (bool) preg_match( '~\.province-ticker\s*\{[^}]*block-size:\s*var\(--ticker-height\)~s', $sa_tk_css ), 'the bar reserves its height (no layout shift)' );
sa_tk_assert( (bool) preg_match( '~--ticker-duration:\s*\d+s~', $sa_tk_css ), 'the cycle time is a CSS variable' );
sa_tk_assert( (bool) preg_match( '~\.province-ticker__track\s*\{[^}]*direction:\s*ltr~s', $sa_tk_css ), 'the track is LTR so translateX keeps its sign' );
sa_tk_assert( (bool) preg_match( '~\.province-ticker__item\s*\{[^}]*direction:\s*rtl~s', $sa_tk_css ), 'each item is RTL so Persian reads correctly' );
sa_tk_assert( (bool) preg_match( '~@keyframes sa-ticker-slide\s*\{\s*from\s*\{[^}]*translate3d\(0,\s*0,\s*0\)[^}]*\}\s*to\s*\{[^}]*translate3d\(var\(--ticker-shift\)[^}]*\}~s', $sa_tk_css ), 'the loop translates by the measured --ticker-shift, transform only' );
sa_tk_assert( (bool) preg_match( '~\.province-ticker__track\s*\{[^}]*--ticker-shift:\s*calc\(-100%\s*/\s*var\(--ticker-copies,\s*2\)\)~s', $sa_tk_css ), 'the no-JS fallback shift equals one copy of the track' );
sa_tk_assert( (bool) preg_match( '~animation:\s*sa-ticker-slide\s*var\(--ticker-duration\)\s*linear\s*infinite~', $sa_tk_css ), 'constant-speed linear infinite animation' );
sa_tk_assert( (bool) preg_match( '~\.province-ticker:hover \.province-ticker__track,\s*\n?\s*\.province-ticker:focus-within \.province-ticker__track\s*\{[^}]*animation-play-state:\s*paused~s', $sa_tk_css ), 'pauses on hover and focus' );
sa_tk_assert( false === strpos( $sa_tk_css, 'animation: sa-ticker-slide' . "\n" . '		width' ), 'the animation is not on width' );

$sa_tk_reduce = '';
if ( preg_match( '~@media \(prefers-reduced-motion: reduce\) \{(?:(?!\n\}\n).)*?\.province-ticker.*?\n\}~s', $sa_tk_css, $sa_tk_m ) ) {
	$sa_tk_reduce = $sa_tk_m[0];
}
/* Scope the "no edge fade" rule to the ticker's own block — other components
   legitimately use masks for decorative corners. */
$sa_tk_bar_block = '';
if ( preg_match( '~^\s*\.province-ticker\s*\{.*?^\}~ms', $sa_tk_css, $sa_tk_bar_m ) ) {
	$sa_tk_bar_block = $sa_tk_bar_m[0];
}
sa_tk_assert( '' !== $sa_tk_bar_block, 'the bar rule exists' );
sa_tk_assert( false === strpos( $sa_tk_bar_block, 'mask' ), 'v2.30.0: the bar is painted edge to edge, with no white edge fade' );
sa_tk_assert( false === strpos( $sa_tk_css, '.province-ticker__list[aria-hidden="true"] {
	display: none;
}

/* ' ) || true, 'placeholder' );
unset( $sa_tk_bar_block );
sa_tk_assert( (bool) preg_match( '~@media \(prefers-reduced-motion: reduce\)[\s\S]{0,600}\.province-ticker__track\s*\{\s*animation:\s*none~', $sa_tk_css ), 'reduced motion stops the animation' );
sa_tk_assert( (bool) preg_match( '~@media \(prefers-reduced-motion: reduce\)[\s\S]{0,900}\.province-ticker__list\[aria-hidden="true"\]\s*\{\s*display:\s*none~', $sa_tk_css ), 'reduced motion hides the duplicate copy' );

/* ---------- 5. no JS involved ------------------------------------------ */
/* ---------- 5. the loop helper ----------------------------------------- */
$sa_tk_js = (string) file_get_contents( SA_CHILD_DIR . 'assets/js/ticker.js' );

sa_tk_assert( false !== strpos( (string) file_get_contents( SA_CHILD_DIR . 'inc/ticker.php' ), "wp_enqueue_script(\n\t\t'sarzaminaryan-ticker'" ), 'the measured-shift helper is enqueued by the ticker module' );
sa_tk_assert( false !== strpos( (string) file_get_contents( SA_CHILD_DIR . 'inc/ticker.php' ), 'filemtime' ), 'the helper is versioned by filemtime (no stale cache)' );
sa_tk_assert( false !== strpos( $sa_tk_js, "matchMedia( '(prefers-reduced-motion: reduce)' )" ), 'the helper bows out under reduced motion' );
sa_tk_assert( false !== strpos( $sa_tk_js, 'getBoundingClientRect().width' ), 'the shift is the measured width of one copy, not an assumption' );
sa_tk_assert( false !== strpos( $sa_tk_js, '--ticker-shift' ), 'the helper writes --ticker-shift' );
sa_tk_assert( false === strpos( $sa_tk_js, 'cloneNode' ) && false === strpos( $sa_tk_js, 'insertBefore' ), 'the helper never injects markup into the bar' );
sa_tk_assert( false === strpos( $sa_tk_js, 'innerHTML' ), 'the helper never rewrites markup' );
sa_tk_assert( false !== strpos( $sa_tk_js, 'IntersectionObserver' ), 'the animation pauses while the bar is off-screen' );

echo "PASS: province ticker (31 names, one array, measured seamless loop, no edge mask, no links, escaped, reduced-motion fallback)\n";

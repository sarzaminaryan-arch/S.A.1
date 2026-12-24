<?php
/**
 * Guard: GA4 analytics tag (v2.55.1, روش الف — direct gtag.js).
 *
 * Runs without WordPress (plain PHP, like the other theme guards):
 *
 *   php wp-content/themes/sarzaminaryan-child/tests/test-analytics.php
 *
 * Covered (owner brief, 2026-12-24):
 *   1. inc/analytics.php is included from functions.php;
 *   2. the snippet prints exactly one measurement ID: G-VVY5879ZFG
 *      (property 570202014, stream 16559791346);
 *   3. the interfering container GTM-NQQNH38Z appears nowhere in the theme;
 *   4. no second install path exists: no GTM container snippet, no GTM
 *      noscript iframe, no google-analytics/analytics.js legacy loader;
 *   5. no legacy/old-property measurement IDs (UA-* or any other G-*) ship
 *      in the theme source;
 *   6. the tag hooks wp_head after the SEO meta block and fires on every
 *      page (no is_front_page() / is_admin() gating);
 *   7. wp_head() is reachable from both header variants.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' ); // Standalone run for the release gate.
}

$dir       = dirname( __DIR__ ) . '/';
$failures  = 0;

/**
 * Assert one condition.
 *
 * @param bool   $condition Condition.
 * @param string $message   Message.
 * @return void
 */
function sa_an_assert( $condition, $message ) {
	global $failures;
	if ( $condition ) {
		return;
	}
	$failures++;
	echo "FAIL: {$message}\n";
}

$analytics = file_get_contents( $dir . 'inc/analytics.php' );
$functions = file_get_contents( $dir . 'functions.php' );

/* 1. Wiring ----------------------------------------------------------------- */

sa_an_assert( false !== strpos( $functions, "'inc/analytics.php'" ), 'functions.php includes inc/analytics.php' );
sa_an_assert( false !== strpos( $analytics, "add_action( 'wp_head', 'sa_analytics_head'" ), 'snippet hooks wp_head' );

/* 2. One ID, the right one -------------------------------------------------- */

preg_match_all( '/G-[A-Z0-9]{6,12}/', $analytics, $sa_an_ids );
$sa_an_ids = array_values( array_unique( $sa_an_ids[0] ) );
sa_an_assert( array( 'G-VVY5879ZFG' ) === $sa_an_ids, 'inc/analytics.php carries exactly the GA4 ID G-VVY5879ZFG (got: ' . implode( ', ', $sa_an_ids ) . ')' );
sa_an_assert( false !== strpos( $analytics, "gtag('config', '" ), 'config call present (direct gtag.js, روش الف)' );
sa_an_assert( false !== strpos( $analytics, "https://www.googletagmanager.com/gtag/js?id=" ), 'gtag.js loader URL present' );

/* 3. The interfering container never ships ---------------------------------- */

$sa_an_all = '';
foreach ( array(
	'inc/analytics.php',
	'header.php',
	'header-home.php',
	'footer.php',
	'footer-home.php',
	'functions.php',
) as $sa_an_file ) {
	$sa_an_all .= file_get_contents( $dir . $sa_an_file );
}
sa_an_assert( false === strpos( $sa_an_all, 'GTM-NQQNH38Z' ), 'the interfering container GTM-NQQNH38Z appears nowhere in the theme' );

/* 4. No second install path (روش ب is forbidden alongside روش الف) ----------- */

sa_an_assert( false === strpos( $sa_an_all, "googletagmanager.com/gtm.js" ), 'no GTM container snippet (method ب stays off)' );
sa_an_assert( false === strpos( $sa_an_all, 'ns.html?id=GTM-' ), 'no GTM noscript iframe' );
sa_an_assert( false === strpos( $sa_an_all, 'google-analytics.com/analytics.js' ), 'no legacy analytics.js loader' );
sa_an_assert( false === strpos( $sa_an_all, 'googletagmanager.com/gtag/js?id=UA-' ), 'no UA property on the gtag loader' );

/* 5. No old-property IDs anywhere in the theme source ------------------------ */

$sa_an_hits = array();
$sa_an_it   = new RecursiveIteratorIterator( new RecursiveDirectoryIterator( $dir, FilesystemIterator::SKIP_DOTS ) );
foreach ( $sa_an_it as $sa_an_path => $sa_an_info ) {
	if ( ! $sa_an_info->isFile() || ! preg_match( '/\.(php|css|js|json|html)$/', $sa_an_info->getFilename() ) ) {
		continue;
	}
	// This guard names the forbidden IDs itself; exclude every tests/ subdirectory.
	$sa_an_dir = rtrim( $sa_an_info->getPath(), '/' ) . '/';
	if ( false !== strpos( $sa_an_dir, '/tests/' ) ) {
		continue;
	}
	$sa_an_text = file_get_contents( $sa_an_path );
	if ( preg_match_all( '/\b(?:GTM-[A-Z0-9]{4,12}|UA-\d{4,12}|G-(?!VVY5879ZFG)[A-Z0-9]{6,12})\b/', $sa_an_text, $sa_an_m ) ) {
		foreach ( $sa_an_m[0] as $sa_an_hit ) {
			$sa_an_hits[ $sa_an_hit ] = str_replace( $dir, '', $sa_an_path );
		}
	}
}
sa_an_assert( array() === $sa_an_hits, 'no legacy/old-property IDs in theme source (found: ' . implode( ', ', array_keys( $sa_an_hits ) ) . ')' );

/* 6. Fires on every page, after SEO meta ------------------------------------ */

sa_an_assert( false === strpos( $analytics, 'is_front_page' ) && false === strpos( $analytics, 'is_admin' ) && false === strpos( $analytics, 'is_user_logged_in' ), 'no conditional gating: tag fires on all pages for all visitors' );
$sa_an_seo = file_get_contents( $dir . 'inc/seo.php' );
preg_match( "/add_action\\( 'wp_head', 'sa_seo_head', (\\d+) \\)/", $sa_an_seo, $sa_an_m );
sa_an_assert( ! empty( $sa_an_m ) && 5 > (int) $sa_an_m[1], 'analytics priority 5 runs before the SEO meta block (priority ' . ( $sa_an_m[1] ?? '?' ) . ')' );

/* 7. wp_head reachable from both header variants ----------------------------- */

foreach ( array( 'header.php', 'header-home.php' ) as $sa_an_file ) {
	$sa_an_head = file_get_contents( $dir . $sa_an_file );
	sa_an_assert( false !== strpos( $sa_an_head, 'wp_head()' ) && false !== strpos( $sa_an_head, 'wp_body_open()' ), $sa_an_file . ' calls wp_head()/wp_body_open() (single hook covers all pages)' );
}

if ( $failures > 0 ) {
	echo "test-analytics: {$failures} failure(s)\n";
	exit( 1 );
}
echo "test-analytics: all assertions passed\n";

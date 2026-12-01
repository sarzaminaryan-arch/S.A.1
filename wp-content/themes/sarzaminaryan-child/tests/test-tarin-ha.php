<?php
/**
 * Standalone regression test: «ترین‌های سرزمین آریان» card contract.
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-tarin-ha.php
 *
 * A headless browser cannot run in this sandbox, so the *rules* the owner set
 * are pinned as assertions. Each one, if broken, brings back a defect that was
 * explicitly forbidden:
 *
 *   1. no field is shown when its data is missing — no «—», no «نامعلوم»,
 *      no empty row (the golden rule);
 *   2. a living person's card has no death row at all;
 *   3. a deceased person's card shows «born – died»;
 *   4. the city link comes from `data/counties.php`, never hand-written;
 *   5. a missing/unpublished city never produces a broken link;
 *   6. `tehran-city` (seed slug) resolves to the live `/city/tehran/`;
 *   7. the source sits at the bottom of the card, tiny and grey;
 *   8. a long source URL is wrapped in a box and cannot widen the card;
 *   9. the whole card is responsive, not just the grid;
 *  10. the page is registered, published and bound to its template.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}

if ( ! defined( 'STDERR' ) ) {
	define( 'STDERR', fopen( 'php://stderr', 'w' ) ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_system_operations_fopen
}

$GLOBALS['sa_th_theme'] = dirname( __DIR__ );
$GLOBALS['sa_th_fail']  = 0;
$GLOBALS['sa_th_pass']  = 0;

/**
 * Assert helper.
 *
 * @param bool   $condition Condition.
 * @param string $message   Message.
 */
function sa_th_assert( $condition, $message ) {
	if ( $condition ) {
		++$GLOBALS['sa_th_pass'];
		return;
	}
	++$GLOBALS['sa_th_fail'];
	fwrite( STDERR, "FAIL: {$message}\n" ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_system_operations_fwrite
}

$theme = $GLOBALS['sa_th_theme'];

$module = (string) file_get_contents( $theme . '/inc/tarin-ha.php' );
$tpl    = (string) file_get_contents( $theme . '/template-tarin-ha.php' );
$css    = (string) file_get_contents( $theme . '/assets/css/tarin-ha.css' );
$act    = (string) file_get_contents( $theme . '/inc/activation.php' );
$fn     = (string) file_get_contents( $theme . '/functions.php' );

/* 1 — the golden rule: every optional row is guarded by a non-empty check. */
sa_th_assert( false !== strpos( $tpl, "if ( ! empty( \$sa_th_p['died'] ) )" ), '1a: death row is conditional on data, not always printed' );
sa_th_assert( false !== strpos( $tpl, "if ( ! empty( \$sa_th_p['born'] ) )" ), '1b: year row is conditional on data' );
sa_th_assert( false === strpos( $tpl, 'نامعلوم' ), '1c: the template never prints «نامعلوم»' );
sa_th_assert( false === strpos( $tpl, "'—'" ), '1d: the template never prints a bare em-dash placeholder' );

/* 2 & 3 — living vs deceased. The fixture data must cover both cases. */
sa_th_assert( false !== strpos( $module, "'died'       => ''," ) || false !== strpos( $module, "'died'       => ''" ), '2a: a living person exists in the dataset (empty died)' );
sa_th_assert( preg_match( "/'died'\s*=>\s*'۱۳[۰-۹]{2}'/u", $module ) === 1, '3a: a deceased person exists with a death year' );
sa_th_assert( false !== strpos( $tpl, "' – '" ), '3b: deceased cards join the two years with « – »' );

/* 4 — city slugs come from the county table, never hand-written. */
sa_th_assert( false !== strpos( $module, "sa_tarin_ha_county_slugs()" ), '4a: county slugs are read from data/counties.php' );
sa_th_assert( false !== strpos( $module, "'/data/counties.php'" ), '4b: the county file path is explicit' );
sa_th_assert( false !== strpos( $module, "sa_tarin_ha_province_slugs()" ), '4c: province slugs are read from data/provinces.php' );

/* 5 — no broken links: when the page is not published, print plain text. */
sa_th_assert( false !== strpos( $module, "'publish' === \$found->post_status" ), '5a: only published pages become links' );
sa_th_assert( false !== strpos( $tpl, 'th-birth--plain' ), '5b: the plain-text fallback class exists' );
sa_th_assert( false !== strpos( $tpl, 'th-prov-link--plain' ), '5c: the province fallback class exists' );
sa_th_assert( false !== strpos( $tpl, "if ( ! empty( \$sa_th_p['city_url'] ) )" ), '5d: the city link is conditional' );

/* 6 — the seed slug `tehran-city` must still reach the live `/city/tehran/`. */
sa_th_assert( false !== strpos( $module, "'-city' === substr( \$post_name, -5 )" ), '6a: `-city` suffix is stripped when resolving' );
sa_th_assert( false !== strpos( $module, "\$post_name . '-city'" ), '6b: `-city` suffix is added when resolving' );
sa_th_assert( false !== strpos( $module, 'array_unique' ), '6c: candidate slugs are de-duplicated' );

/* 7 — the source lives at the bottom of the card, small and grey. */
sa_th_assert( false !== strpos( $tpl, 'class="th-src"' ), '7a: the card carries its own source block' );
sa_th_assert( preg_match( '/\.th-src\s*\{[^}]*font-size:\s*\.6rem/', $css ) === 1, '7b: source font-size is .6rem' );
sa_th_assert( preg_match( '/--src:\s*#9aa3b2/', $css ) === 1, '7c: source colour is the muted grey token' );
sa_th_assert( preg_match( '/\.th-src\s*\{[^}]*margin-block:\s*auto 0/s', $css ) === 1, '7d: source is pushed to the card bottom' );

/* 8 — a long URL is boxed so it cannot widen the card. */
sa_th_assert( false !== strpos( $tpl, 'th-src__box' ), '8a: the source URL sits inside a box' );
sa_th_assert( preg_match( '/\.th-src__box\s*\{[^}]*overflow:\s*hidden/s', $css ) === 1, '8b: the box clips its overflow' );
sa_th_assert( preg_match( '/\.th-src__box a\s*\{[^}]*word-break:\s*break-all/s', $css ) === 1, '8c: the long URL breaks inside the box' );
sa_th_assert( preg_match( '/\.th-src__box\s*\{[^}]*min-width:\s*0/s', $css ) === 1, '8d: the box may shrink to zero' );

/* 9 — the whole card is responsive, not just the grid. */
sa_th_assert( false !== strpos( $css, 'container-type: inline-size' ), '9a: the card is a size container' );
sa_th_assert( false !== strpos( $css, '@container (max-width: 250px)' ), '9b: 250px container breakpoint' );
sa_th_assert( false !== strpos( $css, '@container (max-width: 200px)' ), '9c: 200px container breakpoint' );
sa_th_assert( preg_match( '/@container \(max-width: 200px\)\s*\{\s*\.th-card__top/', $css ) === 1 || false !== strpos( $css, '.th-row__k { display: none; }' ), '9d: labels drop before data does' );
sa_th_assert( false !== strpos( $css, 'overflow-x: hidden' ), '9e: no horizontal overflow' );
sa_th_assert( false !== strpos( $css, 'min-width: 0' ), '9f: flex children may shrink' );
sa_th_assert( false !== strpos( $css, 'gap: 10px' ), '9g: cards sit close together' );
sa_th_assert( false !== strpos( $css, 'grid-template-columns: repeat(auto-fill' ), '9h: the grid is intrinsic' );
sa_th_assert( false !== strpos( $css, 'prefers-reduced-motion' ), '9i: reduced motion is respected' );

/* 10 — registration, publishing and template binding. */
sa_th_assert( false !== strpos( $tpl, 'Template Name: ترین‌های سرزمین آریان' ), '10a: the template declares its name' );
sa_th_assert( false !== strpos( $tpl, 'Template Post Type: page' ), '10b: the template targets pages' );
sa_th_assert( false !== strpos( $module, "defined( 'SA_TARIN_HA' )" ), '10c: kill switch SA_TARIN_HA exists' );
sa_th_assert( false !== strpos( $act, "'tarin-ha'" ), '10d: the page is seeded on activation' );
sa_th_assert( false !== strpos( $act, "template-tarin-ha.php" ), '10e: the template is bound' );
sa_th_assert( false !== strpos( $act, 'function sa_tarin_ha_repair' ), '10f: existing sites are repaired on upgrade' );
sa_th_assert( false !== strpos( $act, "'post_status'  => 'publish'" ) || false !== strpos( $act, "'post_status' => 'publish'" ), '10g: the page is published, not a draft' );
sa_th_assert( false !== strpos( $fn, "'inc/tarin-ha.php'" ), '10h: the module is loaded by functions.php' );

/* Style contract — pastel per field, one glyph per field. */
sa_th_assert( false !== strpos( $css, '.th-card--football' ), '11a: football has its own pastel theme' );
sa_th_assert( false !== strpos( $css, '.th-card--wrestling' ), '11b: wrestling has its own pastel theme' );
sa_th_assert( false !== strpos( $module, "'ball'" ) && false !== strpos( $module, "'medal'" ), '11c: glyphs are defined per field' );
sa_th_assert( false !== strpos( $module, "'atom'" ) && false !== strpos( $module, "'camera'" ), '11d: science and cinema glyphs are ready for growth' );

/* Data integrity — every figure needs a birthplace and a source. */
sa_th_assert( substr_count( $module, "'name'" ) === substr_count( $module, "'city'" ), '12a: every person has a city' );
sa_th_assert( substr_count( $module, "'source'     =>" ) === substr_count( $module, "'city'       =>" ), '12b: every person has a source name' );
sa_th_assert( substr_count( $module, "'source_url' =>" ) === substr_count( $module, "'city'       =>" ), '12c: every person has a source link' );

$total = $GLOBALS['sa_th_pass'] + $GLOBALS['sa_th_fail'];
echo "\n" . str_repeat( '-', 52 ) . "\n";
printf( "ترین‌های سرزمین آریان: %d/%d assertions passed\n", $GLOBALS['sa_th_pass'], $total );
if ( $GLOBALS['sa_th_fail'] > 0 ) {
	echo "❌ " . $GLOBALS['sa_th_fail'] . " failed\n";
	exit( 1 );
}
echo "✅ all passed\n";
exit( 0 );

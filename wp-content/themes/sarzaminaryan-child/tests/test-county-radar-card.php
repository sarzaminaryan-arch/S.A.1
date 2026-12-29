<?php
/**
 * Guard tests for shareable county radar cards (v2.55.20).
 *
 * Run: php wp-content/themes/sarzaminaryan-child/tests/test-county-radar-card.php
 */

define( 'ABSPATH', dirname( __DIR__ ) . '/' );

$sa_crc_dir      = dirname( __DIR__ ) . '/';
$sa_crc_failures = 0;

function sa_crc_assert( $cond, $label ) {
	global $sa_crc_failures;
	if ( $cond ) {
		echo "PASS: {$label}\n";
	} else {
		fwrite( STDERR, "FAIL: {$label}\n" );
		$sa_crc_failures++;
	}
}

$manifest_path = $sa_crc_dir . 'data/county-cards-manifest.php';
$manifest      = is_readable( $manifest_path ) ? include $manifest_path : array();
sa_crc_assert( is_array( $manifest ) && count( $manifest ) === 429, 'manifest contains all 429 SIS counties' );

$cards_dir = $sa_crc_dir . 'assets/img/county-cards/';
$missing   = 0;
foreach ( array_keys( $manifest ) as $slug ) {
	$p = $cards_dir . $slug . '.webp';
	if ( ! is_file( $p ) || filesize( $p ) < 10240 ) {
		$missing++;
	}
}
sa_crc_assert( 0 === $missing, 'every manifest county has a valid WebP card (>=10KB)' );

$functions = (string) file_get_contents( $sa_crc_dir . 'functions.php' );
$style     = (string) file_get_contents( $sa_crc_dir . 'style.css' );
$city_tpl  = (string) file_get_contents( $sa_crc_dir . 'single-city.php' );
$seo       = (string) file_get_contents( $sa_crc_dir . 'inc/seo.php' );

sa_crc_assert( false !== strpos( $functions, "'inc/county-radar-card.php'" ), 'functions.php loads inc/county-radar-card.php' );
sa_crc_assert( false !== strpos( $functions, "define( 'SA_CHILD_VERSION', '2.55.22' )" ) && false !== strpos( $style, 'Version: 2.55.22' ), 'version pinned to 2.55.22' );
sa_crc_assert( 1 === substr_count( $city_tpl, 'sa_share_render_button(' ), 'single-city.php keeps exactly ONE yellow page-share button' );
sa_crc_assert( 1 === substr_count( $city_tpl, 'sa_county_radar_card_section(' ), 'single-city.php renders county radar card section once' );

$i_thumb = strpos( $seo, 'if ( $img ) {' );
$i_radar = strpos( $seo, "function_exists( 'sa_county_radar_card_info' )" );
$i_og    = strpos( $seo, "function_exists( 'sa_og_card_url' )" );
sa_crc_assert( false !== $i_thumb && false !== $i_radar && false !== $i_og && $i_thumb < $i_radar && $i_radar < $i_og, 'inc/seo.php OG priority: featured -> radar card -> legacy GD' );

$gen = (string) file_get_contents( dirname( $sa_crc_dir, 3 ) . '/tools/county-cards/generate.mjs' );
sa_crc_assert( false === strpos( $gen, '#ef4444' ) && false === strpos( $gen, '#ff3d3d' ) && false === strpos( $gen, 'feGaussianBlur' ), 'generator uses zero red and zero neon blur' );

if ( $sa_crc_failures > 0 ) {
	fwrite( STDERR, "{$sa_crc_failures} assertion(s) failed\n" );
	exit( 1 );
}
echo "All county radar card assertions passed.\n";

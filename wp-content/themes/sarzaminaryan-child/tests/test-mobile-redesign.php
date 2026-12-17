<?php
/**
 * Static regression checks for the child-theme mobile redesign.
 * Run: php tests/test-mobile-redesign.php
 */

function sa_mobile_redesign_assert( $condition, $message ) {
	if ( ! $condition ) {
		fwrite( STDERR, "FAIL: {$message}\n" );
		exit( 1 );
	}
	echo "PASS: {$message}\n";
}

$theme_dir = dirname( __DIR__ );
$tokens    = file_get_contents( $theme_dir . '/assets/css/tokens.css' );
$base      = file_get_contents( $theme_dir . '/assets/css/base.css' );
$components = file_get_contents( $theme_dir . '/assets/css/components.css' );
$templates = file_get_contents( $theme_dir . '/assets/css/templates.css' );
$functions = file_get_contents( $theme_dir . '/functions.php' );
$province  = file_get_contents( $theme_dir . '/single-province.php' );
$motion    = file_get_contents( $theme_dir . '/assets/js/motion.js' );
$style     = file_get_contents( $theme_dir . '/style.css' );

foreach ( array( $tokens, $base, $components, $templates, $functions, $province, $motion, $style ) as $source ) {
	if ( false === $source ) {
		fwrite( STDERR, "FAIL: a required child-theme source file could not be read\n" );
		exit( 1 );
	}
}

sa_mobile_redesign_assert( false !== strpos( $tokens, '--bg: #F6F7F9' ), 'the requested light-gray canvas token is present' );
sa_mobile_redesign_assert( false !== strpos( $tokens, '--surface: #FFFFFF' ), 'the white surface token is present' );
sa_mobile_redesign_assert( false !== strpos( $tokens, '--shadow-1:' ) && false !== strpos( $tokens, '--shadow-3:' ), 'the three bounded shadow tokens are present' );
sa_mobile_redesign_assert( false !== strpos( $tokens, '--brand-blue:' ) && false !== strpos( $tokens, '--brand-red:' ) && false !== strpos( $tokens, '--brand-gold:' ), 'existing brand hues have named tokens' );
sa_mobile_redesign_assert( false !== strpos( $functions, "'assets/css/tokens.css'" ) && false !== strpos( $functions, "'assets/css/templates.css'" ), 'the four design layers are enqueued by the child theme' );
sa_mobile_redesign_assert( false !== strpos( $functions, 'filemtime( $absolute_path )' ), 'each design asset uses filemtime cache-busting' );
sa_mobile_redesign_assert( false !== strpos( $base, 'var(--page-gutter)' ) && false !== strpos( $base, 'text-size-adjust: 100%' ), 'mobile page gutters are tokenized and browser zoom remains enabled' );
sa_mobile_redesign_assert( false !== strpos( $components, '#sa-toc .sa-toc__summary' ) && false !== strpos( $components, 'min-block-size: var(--tap-size)' ), 'the TOC summary and links retain full-row touch targets' );
sa_mobile_redesign_assert( false !== strpos( $templates, 'max-inline-size: var(--reading-measure)' ) && false !== strpos( $templates, 'grid-template-columns: minmax(0, 1fr)' ), 'reading line length is bounded and narrow data cards become one column' );
sa_mobile_redesign_assert( false !== strpos( $province, 'sa_fa_digits( (string) $sa_pop_year )' ), 'the census year is rendered without thousands grouping' );
sa_mobile_redesign_assert( false === strpos( $province, 'sa_2026_num( $sa_pop_year )' ), 'the grouped-number formatter is not used for census years' );
sa_mobile_redesign_assert( false !== strpos( $motion, "'up' === scrollDirection" ), 'the back-to-top control appears only during upward scrolling' );
sa_mobile_redesign_assert( false !== strpos( $style, 'Template: sarzaminaryan' ), 'the child continues to reference its exact tracked parent folder' );

echo "All mobile redesign static checks passed.\n";

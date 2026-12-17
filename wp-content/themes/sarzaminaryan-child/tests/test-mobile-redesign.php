<?php
/**
 * Static checks for mobile typography/layout refinements.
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
$style     = file_get_contents( $theme_dir . '/style.css' );

foreach ( array( $tokens, $base, $components, $templates, $functions, $province, $style ) as $source ) {
	if ( false === $source ) {
		fwrite( STDERR, "FAIL: a required child-theme source file could not be read\n" );
		exit( 1 );
	}
}

sa_mobile_redesign_assert( false !== strpos( $tokens, '--sa-mobile-body-size: 1rem' ) && false !== strpos( $tokens, '--sa-mobile-body-line: 1.85' ), 'body text size and line-height tokens are defined' );
sa_mobile_redesign_assert( false !== strpos( $tokens, '--sa-mobile-h1-size:' ) && false !== strpos( $tokens, '--sa-mobile-h2-size:' ) && false !== strpos( $tokens, '--sa-mobile-h3-size:' ), 'a responsive heading scale is defined' );
sa_mobile_redesign_assert( false !== strpos( $base, 'max-inline-size: var(--sa-mobile-reading-measure)' ) && false !== strpos( $base, 'overflow-wrap: anywhere' ), 'reading measure and long-word wrapping prevent narrow-screen overflow' );
sa_mobile_redesign_assert( false !== strpos( $templates, '.site-main .entry-content ul' ) && false !== strpos( $templates, 'li + li' ), 'article lists receive consistent inline sizing and readable item spacing' );
sa_mobile_redesign_assert( false !== strpos( $templates, 'overflow-x: auto' ) && false !== strpos( $templates, '@media (max-width: 30rem)' ), 'article tables become horizontally scrollable on small screens' );
sa_mobile_redesign_assert( false !== strpos( $components, '#sa-toc .sa-toc__link' ) && false !== strpos( $components, 'min-block-size: var(--sa-mobile-tap-size)' ), 'TOC links use a consistent mobile touch target' );
sa_mobile_redesign_assert( false !== strpos( $components, '.sa-hf-searchbtn' ) && false !== strpos( $components, '[data-sa-toggle-nav]' ) && false !== strpos( $components, 'inline-size: var(--sa-mobile-tap-size)' ) && false !== strpos( $components, 'block-size: var(--sa-mobile-tap-size)' ), 'hamburger and search controls share identical 48px dimensions' );

$style_layers = $tokens . $base . $components . $templates;
$visual_properties = '/(?:^|[;{])\s*(?:color|background(?:-[a-z-]+)?|border(?:-[a-z-]+)?|box-shadow|border-radius)\s*:/mi';
sa_mobile_redesign_assert( 0 === preg_match( $visual_properties, $style_layers ), 'new layers do not override existing colors, backgrounds, borders, shadows, or corner shapes' );
sa_mobile_redesign_assert( false !== strpos( $functions, "'assets/css/tokens.css'" ) && false !== strpos( $functions, "'assets/css/templates.css'" ), 'the four typography/layout layers are enqueued by the child theme' );
sa_mobile_redesign_assert( false !== strpos( $functions, 'filemtime( $absolute_path )' ), 'each design asset uses filemtime cache-busting' );
sa_mobile_redesign_assert( false !== strpos( $province, 'sa_fa_digits( (string) $sa_pop_year )' ), 'the census year is rendered without thousands grouping' );
sa_mobile_redesign_assert( false === strpos( $province, 'sa_2026_num( $sa_pop_year )' ), 'the grouped-number formatter is not used for census years' );
sa_mobile_redesign_assert( false !== strpos( $style, 'Template: sarzaminaryan' ), 'the child continues to reference its exact tracked parent folder' );

echo "All mobile typography/layout static checks passed.\n";

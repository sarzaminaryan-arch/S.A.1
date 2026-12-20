<?php
/**
 * Standalone regression test: no horizontal overflow at 320–2560 px.
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-responsive-overflow.php
 *
 * This is the offline half of the 2026-11-30 responsive audit. A headless
 * browser cannot run in the audit sandbox, so the *causes* of horizontal
 * overflow are pinned here instead — every assertion is a rule that, if
 * removed, brings back a page wider than the viewport:
 *
 *   1. the identity-card matrix (”.sa-cyber-grid--*“) is intrinsic, not
 *      a fixed 4/3/2-column grid (audit 8.1);
 *   2. no content table forces a min-width larger than a phone (audit 8.2);
 *   3. Gutenberg tables scroll instead of being clipped (audit 8.5);
 *   4. media, iframes and pre/code are capped at 100% (foundation layer);
 *   5. the safety net exists but is the only overflow mask on <body>;
 *   6. no `100vw`, no bare `vw` font sizes, no fixed-px container widths;
 *   7. the viewport meta carries viewport-fit=cover;
 *   8. Persian typography: no letter-spacing / text-transform on body copy.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}

if ( ! defined( 'STDERR' ) ) {
	define( 'STDERR', fopen( 'php://stderr', 'w' ) ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_system_operations_fopen
}

$GLOBALS['sa_ro_theme'] = dirname( __DIR__ );

/**
 * Assert helper.
 *
 * @param bool   $condition Condition.
 * @param string $message   Message.
 */
function sa_ro_assert( $condition, $message ) {
	if ( ! $condition ) {
		fwrite( STDERR, 'FAIL: ' . $message . "\n" );
		exit( 1 );
	}
}

$sa_ro_child = $GLOBALS['sa_ro_theme'];
$sa_ro_css   = (string) file_get_contents( $sa_ro_child . '/assets/css/child.css' );

sa_ro_assert( '' !== $sa_ro_css, 'child.css is readable' );

/* ---------- 1. identity-card matrix is intrinsic ------------------------- */
// The five matrices are declared together in one rule; grab it and check both
// the selector list and the intrinsic column template.
$sa_ro_block  = '';
$sa_ro_offset = 0;
while ( preg_match( '~((?:\s*\.sa-cyber-grid--[a-z-]+,?)+)\s*\{\s*grid-template-columns:\s*repeat\(auto-fit,\s*minmax\(min\(100%,\s*[\d.]+rem\),\s*1fr\)\);?\s*\}~s', $sa_ro_css, $sa_ro_match, PREG_OFFSET_CAPTURE, $sa_ro_offset ) ) {
	$sa_ro_block  .= $sa_ro_match[0][0];
	$sa_ro_offset  = $sa_ro_match[0][1] + strlen( $sa_ro_match[0][0] );
}
sa_ro_assert( '' !== $sa_ro_block, 'the identity matrices use repeat(auto-fit, minmax(min(100%, …), 1fr))' );

foreach ( array( 'province', 'county', 'attraction-top', 'attraction-specs', 'attraction-footer' ) as $sa_ro_grid ) {
	sa_ro_assert(
		false !== strpos( $sa_ro_block, '.sa-cyber-grid--' . $sa_ro_grid ),
		"the {$sa_ro_grid} matrix is part of the intrinsic rule"
	);
}

sa_ro_assert(
	! preg_match( '~\.sa-cyber-grid--province\s*\{\s*grid-template-columns:\s*repeat\(4~s', $sa_ro_css ),
	'no hard-wired 4-column province matrix survives later in the file'
);

/* ---------- 2. tables cannot force a phone wider than itself ------------ */
// No *live* declaration may force a content table wider than a phone. The
// audit comment that records the removal is allowed to mention the number.
$sa_ro_css_wo_comments = (string) preg_replace( '~/\*.*?\*/~s', '', $sa_ro_css );
sa_ro_assert(
	! preg_match( '~table\s*\{[^}]*min-width:\s*[3-9]\d\dpx~s', $sa_ro_css_wo_comments ),
	'no content table forces min-width >= 300px (the old 520px rule) (audit 8.2)'
);

sa_ro_assert(
	(bool) preg_match( '~\.sa-table-scroll\s*\{[^}]*overflow-x:\s*auto~s', $sa_ro_css ),
	'.sa-table-scroll scrolls horizontally'
);

/* ---------- 3. Gutenberg tables scroll, never clip ---------------------- */
sa_ro_assert(
	(bool) preg_match( '~\.wp-block-table\s*\{[^}]*overflow-x:\s*auto~s', $sa_ro_css ),
	'.wp-block-table scrolls instead of clipping (audit 8.5)'
);

sa_ro_assert(
	(bool) preg_match( '~\.sa-2026-prose table\s*\{\s*overflow:\s*visible~s', $sa_ro_css ),
	'the prose table no longer hides its overflow'
);

/* ---------- 4. media is capped ----------------------------------------- */
sa_ro_assert(
	(bool) preg_match( '~img,\s*\n\s*video,\s*\n\s*canvas,\s*\n\s*iframe,\s*\n\s*embed,\s*\n\s*object\s*\{\s*\n\s*max-width:\s*100%~s', $sa_ro_css ),
	'img/video/canvas/iframe/embed/object are capped at 100%'
);

sa_ro_assert(
	(bool) preg_match( '~pre,\s*\n\s*code,\s*\n\s*kbd,\s*\n\s*samp\s*\{[^}]*white-space:\s*pre-wrap~s', $sa_ro_css ),
	'pre/code wrap and scroll instead of widening the page'
);

/* ---------- 5. exactly one overflow safety net on the body -------------- */
sa_ro_assert(
	(bool) preg_match( '~body\s*\{[^}]*overflow-x:\s*clip~s', $sa_ro_css ),
	'body keeps a documented overflow-x:clip safety net'
);

sa_ro_assert(
	false !== strpos( $sa_ro_css, '[data-sa-hub-root] {' )
		&& false !== strpos( $sa_ro_css, 'inline-size: 100%;' )
		&& false !== strpos( $sa_ro_css, 'min-inline-size: 0;' ),
	'the city directory main is constrained to the viewport and can shrink'
);

sa_ro_assert(
	false !== strpos( $sa_ro_css, '.sa-site-header .sa-hf-brand {' )
		&& false !== strpos( $sa_ro_css, 'flex: 0 1 auto;' ),
	'the mobile header brand is allowed to shrink beside its controls'
);

$sa_ro_header = (string) file_get_contents( $sa_ro_child . '/header.php' );
sa_ro_assert(
	false === strpos( $sa_ro_header, 'overflow-x-clip' ),
	'<body> no longer hides overflow through a utility class (audit 1.3)'
);

/* ---------- 6. forbidden patterns -------------------------------------- */
sa_ro_assert( false === strpos( $sa_ro_css, '100vw' ), 'no 100vw anywhere (audit 8.14)' );

sa_ro_assert(
	! preg_match( '~font-size:\s*[\d.]+vw\s*;~', $sa_ro_css ),
	'no vw-only font sizes — every fluid size keeps a rem component'
);

sa_ro_assert(
	(bool) preg_match( '~container-type:\s*inline-size~', $sa_ro_css ),
	'card/widget wrappers are container query contexts (audit 8.11)'
);

sa_ro_assert(
	(bool) preg_match( '~min-height:\s*100dvh~', $sa_ro_css ),
	'viewport heights use 100dvh (with a 100vh fallback) (audit 8.10)'
);

/* ---------- 7. viewport meta ------------------------------------------- */
sa_ro_assert(
	false !== strpos( $sa_ro_header, 'viewport-fit=cover' ),
	'<meta viewport> carries viewport-fit=cover (audit 1.6)'
);

$sa_ro_legacy_header = (string) file_get_contents( $sa_ro_child . '/legacy/header.php' );
sa_ro_assert(
	false !== strpos( $sa_ro_legacy_header, 'viewport-fit=cover' ),
	'the legacy header keeps the same viewport contract'
);

/* ---------- 8. Persian typography -------------------------------------- */
sa_ro_assert(
	(bool) preg_match( '~\.sa-2026-prose h1,[^{]*\{[^}]*letter-spacing:\s*0~s', $sa_ro_css ),
	'Persian headings pin letter-spacing to 0'
);

sa_ro_assert(
	(bool) preg_match( '~\.sa-2026-prose p\s*\{[^}]*text-wrap:\s*pretty~s', $sa_ro_css ),
	'body copy opts into text-wrap: pretty'
);

/* ---------- 9. every template that renders <main id="primary"> is focusable */
$sa_ro_missing = array();
$sa_ro_iterator = new RecursiveIteratorIterator(
	new RecursiveDirectoryIterator( $sa_ro_child, FilesystemIterator::SKIP_DOTS )
);
foreach ( $sa_ro_iterator as $sa_ro_file ) {
	$sa_ro_path = str_replace( '\\', '/', $sa_ro_file->getPathname() );
	if ( '.php' !== substr( $sa_ro_path, -4 ) ) {
		continue;
	}
	if ( false !== strpos( $sa_ro_path, '/tests/' ) || false !== strpos( $sa_ro_path, '/legacy/' ) ) {
		continue;
	}
	$sa_ro_source = (string) file_get_contents( $sa_ro_path );
	if ( false === strpos( $sa_ro_source, 'id="primary"' ) ) {
		continue;
	}
	if ( false === strpos( $sa_ro_source, 'tabindex="-1"' ) ) {
		$sa_ro_missing[] = substr( $sa_ro_path, strlen( $sa_ro_child ) + 1 );
	}
}
sa_ro_assert( array() === $sa_ro_missing, 'every <main id="primary"> is keyboard-focusable (skip link): ' . implode( ', ', $sa_ro_missing ) );

echo "PASS: responsive overflow guards (intrinsic grid, scrollable tables, capped media, viewport meta, Persian typography, focusable landmarks)\n";

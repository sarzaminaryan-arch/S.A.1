<?php
/**
 * FAQ integration regression: migrated guide links must resolve like body links.
 * No database writes, no network and no content migration. Uses real bundled FAQ
 * answers and both real templates with small WordPress presentation doubles.
 * Run: php wp-content/themes/sarzaminaryan-child/tests/test-faq-guide-links.php
 */
define( 'ABSPATH', __DIR__ . '/' );
define( 'OBJECT', 'OBJECT' );
$theme = dirname( __DIR__ );
$GLOBALS['sa_faq_test_migrated'] = false;
$GLOBALS['sa_faq_test_rows']     = array();
$GLOBALS['sa_faq_test_targets']  = array(
	'unconscious-drowning-cpr', 'emergency-water-purification',
	'ground-insulation-sleeping', 'build-shelter-branches', 'rescue-signaling-guide',
);
function add_action() {}
function add_filter() {}
function apply_filters( $hook, $value ) { return $value; }
function wp_count_posts( $type ) { return (object) array( 'publish' => $GLOBALS['sa_faq_test_migrated'] ? 67 : 0 ); }
function home_url( $path = '/' ) { return 'https://sarzaminaryan.ir' . $path; }
function wp_parse_url( $url, $component = -1 ) { return parse_url( $url, $component ); }
function sanitize_title( $title ) { return strtolower( trim( $title ) ); }
function get_page_by_path( $slug, $output, $type ) {
	if ( 'draft-guide' === $slug ) {
		return (object) array( 'post_status' => 'draft' );
	}
	return in_array( $slug, $GLOBALS['sa_faq_test_targets'], true )
		? (object) array( 'post_status' => 'publish' ) : null;
}
function sa_get_valid_faq( $id ) { return $GLOBALS['sa_faq_test_rows']; }
function get_the_ID() { return 2894; }
function sa_toc_register() {}
function esc_html( $value ) { return htmlspecialchars( $value, ENT_QUOTES, 'UTF-8' ); }
function sa_digits( $value ) { return $value; }
function wpautop( $value ) { return '<p>' . $value . '</p>'; }
function wp_kses_post( $value ) { return $value; } // Formatting double, not a sanitizer test.
function sa_render_markers( $value ) { return $value; }
function sa_faq_links_assert( $ok, $message ) {
	if ( ! $ok ) {
		fwrite( STDERR, "FAIL: $message\n" );
		exit( 1 );
	}
}
function sa_faq_links_render( $template ) {
	ob_start();
	require $template;
	return ob_get_clean();
}
require $theme . '/inc/guide-cpt.php';
$bundle = require $theme . '/data/ready-guides.php';
$cases  = array(
	'water-safety-children'    => array( 'unconscious-drowning-cpr' ),
	'outdoor-cooking-minimal' => array( 'emergency-water-purification' ),
	'diy-hammock-trees'       => array( 'ground-insulation-sleeping', 'build-shelter-branches' ),
	'leg-fracture-first-aid'  => array( 'rescue-signaling-guide' ),
);
$fixed = 0;
foreach ( $cases as $source => $targets ) {
	$rows = $bundle[ $source ]['faq'];
	sa_faq_links_assert( count( $rows ) >= 3, "$source retains its actual FAQ rows" );
	$GLOBALS['sa_faq_test_rows'] = $rows;
	foreach ( array( '/template-parts/entity/faq.php', '/template-parts/county/section-faq.php' ) as $part ) {
		$GLOBALS['sa_faq_test_migrated'] = false;
		$before = sa_faq_links_render( $theme . $part );
		$GLOBALS['sa_faq_test_migrated'] = true;
		$after = sa_faq_links_render( $theme . $part );
		$expected = $before;
		foreach ( $targets as $target ) {
			$old = 'href="/' . $target . '/"';
			$new = 'href="/travel-guide/' . $target . '/"';
			sa_faq_links_assert( 1 === substr_count( $before, $old ), "$source has the observed legacy FAQ href to $target" );
			$expected = str_replace( $old, $new, $expected );
		}
		sa_faq_links_assert( $expected === $after, "$source: only the reviewed hrefs change in $part" );
		sa_faq_links_assert( count( $rows ) === substr_count( $after, '<details ' ), "$source preserves every FAQ item" );
		sa_faq_links_assert( false === strpos( $after, 'application/ld+json' ), 'no FAQPage schema is introduced' );
	}
	$fixed += count( $targets );
	sa_faq_links_assert( $rows === $bundle[ $source ]['faq'], 'source FAQ data are unchanged' );
}
sa_faq_links_assert( 5 === $fixed, 'all five observed guide FAQ links are covered' );

// Unknown, unpublished, external and already-canonical destinations stay put.
$unchanged = '<a href="https://example.org/unconscious-drowning-cpr/">external</a>'
	. '<a href="/unknown-guide/">unknown</a><a href="/draft-guide/">draft</a>'
	. '<a href="/travel-guide/unconscious-drowning-cpr/">canonical</a>'
	. '<a href="#answer">fragment</a><a href="/city/ahvaz-city/">city alias</a>';
sa_faq_links_assert( $unchanged === sa_guide_canonicalize_body_links( $unchanged ), 'unrelated URLs remain byte-identical' );
$with_tail = '<a href="https://sarzaminaryan.ir/unconscious-drowning-cpr/?source=faq&amp;x=1#steps">read <strong>steps</strong></a>';
sa_faq_links_assert(
	str_replace( '.ir/unconscious-drowning-cpr/', '.ir/travel-guide/unconscious-drowning-cpr/', $with_tail ) === sa_guide_canonicalize_body_links( $with_tail ),
	'query, fragment, anchor text and inline markup are preserved'
);
sa_faq_links_assert( sa_guide_canonicalize_body_links( $with_tail ) === sa_guide_canonicalize_body_links( sa_guide_canonicalize_body_links( $with_tail ) ), 'link resolution is idempotent' );
$GLOBALS['sa_faq_test_migrated'] = false;
sa_faq_links_assert( $with_tail === sa_guide_canonicalize_body_links( $with_tail ), 'before migration no URL changes' );
$GLOBALS['sa_faq_test_rows'] = array();
sa_faq_links_assert( '' === sa_faq_links_render( $theme . '/template-parts/entity/faq.php' ), 'empty FAQ remains hidden' );
sa_faq_links_assert( '' === sa_faq_links_render( $theme . '/template-parts/county/section-faq.php' ), 'empty county FAQ remains hidden' );
echo "PASS: five guide FAQ links in both templates; only hrefs change, no stored data edits\n";

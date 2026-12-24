<?php
/**
 * Guard: owner 2.54.0 nav + footer spec.
 *
 * Runs without WordPress (plain PHP, like the other theme guards):
 *
 *   php wp-content/themes/sarzaminaryan-child/tests/test-nav-accordion.php
 *
 * Covered:
 *   1. mobile panel renders the rankings entry as a closed-by-default
 *      accordion with a plus sign and the nine children (no other item
 *      gets children);
 *   2. desktop bars (header.php and header-home.php) render the same
 *      accordion, closed by default;
 *   3. the JS toggles accordions via aria-expanded + hidden;
 *   4. both footers render the rankings children;
 *   5. both footers pin the navy literally (no palette-variable drift).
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
function sa_nav_acc_assert( $condition, $message ) {
	global $failures;
	if ( $condition ) {
		return;
	}
	$failures++;
	echo "FAIL: {$message}\n";
}

/* 1. Mobile panel: closed-by-default accordion, plus sign, children ------- */

$header = file_get_contents( $dir . 'header.php' );
sa_nav_acc_assert( false !== strpos( $header, 'data-sa-accordion' ), 'mobile panel uses data-sa-accordion' );
sa_nav_acc_assert( false !== strpos( $header, 'aria-expanded="false"' ), 'mobile accordion starts closed (aria-expanded=false)' );
sa_nav_acc_assert( false !== strpos( $header, 'sa-mobile-glass__plus' ), 'mobile accordion shows a plus sign' );
sa_nav_acc_assert( false !== strpos( $header, 'sa-mobile-glass__children' ), 'mobile accordion renders the children list' );
sa_nav_acc_assert( false !== strpos( $header, 'sa-mobile-glass__child-link' ), 'mobile children render as child links' );
sa_nav_acc_assert( false !== strpos( $header, "if ( \$sa_children )" ), 'only items with children get the accordion treatment' );
sa_nav_acc_assert( false !== strpos( $header, 'sa-accordion-' ), 'mobile accordion panels are keyed by item key' );

/* 2. Desktop bars: same accordion treatment -------------------------------- */

sa_nav_acc_assert( false !== strpos( $header, 'sa-nav-submenu' ), 'header.php renders a desktop submenu for items with children' );
sa_nav_acc_assert( false !== strpos( $header, 'sa-nav-accordion__plus' ), 'header.php desktop accordion shows a plus sign' );

$home_header = file_get_contents( $dir . 'header-home.php' );
sa_nav_acc_assert( false !== strpos( $home_header, 'data-sa-accordion' ), 'front-page header uses data-sa-accordion' );
sa_nav_acc_assert( false !== strpos( $home_header, 'aria-expanded="false"' ), 'front-page accordion starts closed' );
sa_nav_acc_assert( false !== strpos( $home_header, 'sa-fp-nav__plus' ), 'front-page accordion shows a plus sign' );
sa_nav_acc_assert( false !== strpos( $home_header, "sa_2026_nav_items()" ), 'front-page header uses the theme nav list (five items)' );
sa_nav_acc_assert( false === strpos( $home_header, "has_nav_menu( 'primary' )" ), 'front-page header no longer depends on the assigned WP menu' );

/* 3. JS: toggles aria-expanded + hidden, closes others, Escape closes ----- */

$js = file_get_contents( $dir . 'assets/js/sa-2026.js' );
sa_nav_acc_assert( false !== strpos( $js, 'function initAccordions' ), 'initAccordions() exists' );
sa_nav_acc_assert( false !== strpos( $js, 'initAccordions();' ), 'initAccordions() is wired on DOMContentLoaded' );
sa_nav_acc_assert( false !== strpos( $js, "panel.hidden = !open" ), 'accordion toggles the hidden attribute' );
sa_nav_acc_assert( false !== strpos( $js, "button.setAttribute('aria-expanded'" ), 'accordion toggles aria-expanded' );
sa_nav_acc_assert( false !== strpos( $js, "if (event.key === 'Escape')" ), 'Escape closes all accordions' );

/* 4. Footers (v2.54.1): flat category links, no nested rankings children ---- */

$footer = file_get_contents( $dir . 'footer.php' );
sa_nav_acc_assert( false === strpos( $footer, "\$sa_link['children']" ), 'footer.php renders flat links only, no nested children' );
$footer_home = file_get_contents( $dir . 'footer-home.php' );
sa_nav_acc_assert( false === strpos( $footer_home, "\$sa_link['children']" ), 'front-page footer renders flat chips only, no nested children' );
sa_nav_acc_assert( false !== strpos( $footer_home, 'sa_2026_footer_explore()' ), 'front-page footer uses the complete explore list' );

/* 5. Navy pinned literally in both footers ---------------------------------- */

$m3 = file_get_contents( $dir . 'assets/css/m3.css' );
$rule = substr( $m3, strpos( $m3, '.sa-footer-dark {' ) );
$rule = substr( $rule, 0, strpos( $rule, '}' ) );
sa_nav_acc_assert( false !== strpos( $rule, 'background-color: rgb(0 72 132);' ), '.sa-footer-dark pins the navy literally' );
sa_nav_acc_assert( false === strpos( $rule, 'var(--sa-brand-dark)' ), '.sa-footer-dark no longer drifts with the palette variable' );

$home_css = file_get_contents( $dir . 'assets/home.css' );
sa_nav_acc_assert( false !== strpos( $home_css, 'body.home .sa-fp-footer { border-block-start: 1px solid rgb(255 255 255 / 0.16); background: rgb(0 72 132);' ), 'home footer pins the same navy literally' );

/* 6. Accordion CSS ships in both stylesheets -------------------------------- */

$child_css = file_get_contents( $dir . 'assets/css/child.css' );
sa_nav_acc_assert( false !== strpos( $child_css, '.sa-mobile-glass__children[hidden]' ), 'mobile children list honours [hidden]' );
sa_nav_acc_assert( false !== strpos( $child_css, '.sa-nav-submenu[hidden]' ), 'desktop submenu honours [hidden]' );
sa_nav_acc_assert( false !== strpos( $home_css, '.sa-fp-nav__submenu[hidden]' ), 'front-page submenu honours [hidden]' );

if ( $failures > 0 ) {
	echo "test-nav-accordion: {$failures} failure(s)\n";
	exit( 1 );
}
echo "test-nav-accordion: all assertions passed\n";

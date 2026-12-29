<?php
/**
 * Guard: the rankings hub (v2.53.0) — every section on its own child page.
 *
 * Runs without WordPress (plain PHP, like the other theme guards):
 *
 *   php tests/test-rankings-hub.php
 *   node tools/dev/php-wasm-runner.mjs tests/test-rankings-hub.php
 *
 * Covered:
 *   1. the section registry is complete (9 sections, unique keys/slugs);
 *   2. section URLs never guess a 404 — published child page first, then the
 *      in-page anchor on /rankings/;
 *   3. section child pages are detected (child of the rankings page only);
 *   4. each section renders through its existing block renderer, and the
 *      indicators table keeps its filters on the child page's own URL;
 *   5. the hub strip cross-links every section page to every other one;
 *   6. the `[sa_rankings_section]` shortcode and the `the_content` safety
 *      net attach strip + section exactly once;
 *   7. rankings is the fifth encyclopedia section in both nav builders.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}
if ( ! defined( 'SA_CHILD_DIR' ) ) {
	define( 'SA_CHILD_DIR', dirname( __DIR__ ) . '/' );
}
if ( ! defined( 'OBJECT' ) ) {
	define( 'OBJECT', 'OBJECT' );
}

/* WordPress surface used by inc/rankings-hub.php ---------------------------- */

$GLOBALS['sa_hub_filters']    = array();
$GLOBALS['sa_hub_shortcodes'] = array();
$GLOBALS['sa_hub_pages']      = array(); // path => post object
$GLOBALS['sa_hub_posts']      = array(); // id => post object
$GLOBALS['sa_hub_current_id'] = 0;
$GLOBALS['sa_hub_in_loop']    = false;

function add_action( $hook, $callback, $priority = 10, $args = 1 ) {}
function add_filter( $hook, $callback, $priority = 10, $args = 1 ) {
	$GLOBALS['sa_hub_filters'][ $hook ][ $priority ] = $callback;
}
function apply_filters( $hook, $value ) {
	return $value;
}
function add_shortcode( $tag, $callback ) {
	$GLOBALS['sa_hub_shortcodes'][ $tag ] = $callback;
}
function shortcode_atts( $pairs, $atts, $shortcode = '' ) {
	$atts = (array) $atts;
	$out  = array();
	foreach ( $pairs as $name => $default ) {
		$out[ $name ] = array_key_exists( $name, $atts ) ? $atts[ $name ] : $default;
	}
	return $out;
}
function esc_html( $text ) {
	return htmlspecialchars( (string) $text, ENT_QUOTES, 'UTF-8' );
}
function esc_attr( $text ) {
	return htmlspecialchars( (string) $text, ENT_QUOTES, 'UTF-8' );
}
function esc_url( $url ) {
	return (string) $url;
}
function sanitize_text_field( $text ) {
	return trim( (string) $text );
}
function wp_unslash( $value ) {
	return $value;
}
function home_url( $path = '/' ) {
	return 'https://example.test' . $path;
}
function get_permalink( $id = 0 ) {
	if ( is_object( $id ) ) {
		$id = isset( $id->ID ) ? (int) $id->ID : 0;
	}
	$urls = array(
		8227 => 'https://example.test/rankings/',
		9001 => 'https://example.test/rankings/unemployment/',
		9002 => 'https://example.test/rankings/indicators/',
		9003 => 'https://example.test/rankings/compare/',
		9004 => 'https://example.test/rankings/unesco/',
		9005 => 'https://example.test/rankings/finder/',
		9006 => 'https://example.test/rankings/seasonal/',
		9007 => 'https://example.test/rankings/quiz/',
		9008 => 'https://example.test/rankings/directory/',
		8239 => 'https://example.test/rankings/methodology/',
	);
	return $urls[ (int) $id ] ?? '';
}
function get_page_by_path( $path, $output = 'OBJECT', $post_type = 'page' ) {
	return $GLOBALS['sa_hub_pages'][ $path ] ?? null;
}
function get_post( $id = 0 ) {
	return $GLOBALS['sa_hub_posts'][ (int) $id ] ?? null;
}
function get_queried_object_id() {
	return $GLOBALS['sa_hub_current_id'];
}
function get_the_ID() {
	return $GLOBALS['sa_hub_current_id'];
}
function get_post_field( $field, $id = 0 ) {
	$post = get_post( (int) $id );
	return $post && isset( $post->$field ) ? $post->$field : '';
}
function is_singular( $type = '' ) {
	return $GLOBALS['sa_hub_current_id'] > 0;
}
function in_the_loop() {
	return $GLOBALS['sa_hub_in_loop'];
}
function is_main_query() {
	return true;
}
function has_shortcode( $content, $tag ) {
	return false !== strpos( (string) $content, '[' . $tag );
}
function is_page() {
	return $GLOBALS['sa_hub_current_id'] > 0;
}
function wp_style_is( $handle, $list = 'registered' ) {
	return true;
}
function wp_script_is( $handle, $list = 'registered' ) {
	return true;
}
function wp_enqueue_style( $handle, $src = '', $deps = array(), $ver = false ) {}
function wp_enqueue_script( $handle, $src = '', $deps = array(), $ver = false ) {}

/* Rankings surface (real code in inc/rankings.php, stubbed here) ------------- */

function sa_rankings_enabled() {
	return true;
}
function sa_rankings_is_page( $post_id = 0 ) {
	return (int) $post_id === 8227;
}
function sa_rankings_page_url( $args = array() ) {
	$base = 'https://example.test/rankings/';
	if ( ! $args ) {
		return $base;
	}
	$qs = array();
	foreach ( $args as $k => $v ) {
		if ( '' !== $v && null !== $v ) {
			$qs[] = $k . '=' . $v;
		}
	}
	return $qs ? $base . '?' . implode( '&', $qs ) : $base;
}
function sa_rankings_request_args() {
	return array( 'level' => 'county', 'indicator' => 'population', 'direction' => 'desc' );
}
function sa_rankings_is_methodology_page( $post_id = 0 ) {
	return (int) $post_id === 8239;
}

/* Section renderers (real code in inc/rankings*.php, stubbed here) ---------- */

function sa_rankings_lfs_resolve() {
	return array( 'slug' => '' );
}
function sa_rankings_lfs_sections_html( $resolve ) {
	return '<section id="sa-lfs-hero-title">LFS</section>';
}
function sa_rankings_table_html( $args = array() ) {
	return '<section id="sa-rank-table">TABLE:' . ( $args['base_url'] ?? '' ) . '</section>';
}
function sa_rankings_compare_html( $args = array(), $base = '' ) {
	return '<section id="sa-rank-compare">COMPARE:' . $base . '</section>';
}
function sa_rankings_global_unesco_html( $base = '' ) {
	return '<section id="sa-rank-global">UNESCO:' . $base . '</section>';
}
function sa_rankings_destination_finder_html( $base = '' ) {
	return '<section id="sa-rank-finder">FINDER:' . $base . '</section>';
}
function sa_rankings_seasonal_html() {
	return '<section id="sa-rank-seasonal">SEASONAL</section>';
}
function sa_rankings_quiz_html() {
	return '<section id="sa-rank-quiz">QUIZ</section>';
}
function sa_rankings_directory_html() {
	return '<section id="sa-rank-directory">DIRECTORY</section>';
}
function sa_rankings_methodology_page_html() {
	return '<section id="sa-rank-method">METHOD</section>';
}

require SA_CHILD_DIR . 'inc/rankings-hub.php';

/* Assertions ----------------------------------------------------------------- */

$sa_hub_failures = 0;
function sa_hub_assert( $condition, $message ) {
	global $sa_hub_failures;
	if ( ! $condition ) {
		$sa_hub_failures++;
		echo "FAIL: {$message}\n";
	}
}
function sa_hub_post( $id, $name, $parent = 0, $status = 'publish', $type = 'page' ) {
	$post              = new stdClass();
	$post->ID          = $id;
	$post->post_name   = $name;
	$post->post_parent = $parent;
	$post->post_status = $status;
	$post->post_type   = $type;
	$GLOBALS['sa_hub_posts'][ $id ] = $post;
	return $post;
}

/* 1. Registry ---------------------------------------------------------------- */

$sections = sa_rankings_sections();
sa_hub_assert( 9 === count( $sections ), 'registry has 9 sections (' . count( $sections ) . ')' );
sa_hub_assert( 'unemployment' === $sections[0]['key'], 'first section is unemployment' );
sa_hub_assert( 'methodology' === $sections[ count( $sections ) - 1 ]['key'], 'last section is methodology' );
sa_hub_assert( 9 === count( array_unique( array_column( $sections, 'key' ) ) ), 'section keys are unique' );
sa_hub_assert( 9 === count( array_unique( array_column( $sections, 'slug' ) ) ), 'section slugs are unique' );
foreach ( $sections as $s ) {
	sa_hub_assert( '' !== $s['title'] && '' !== $s['desc'] && '' !== $s['anchor'], 'section ' . $s['key'] . ' has title, desc and anchor' );
	sa_hub_assert( $s === sa_rankings_section( $s['key'] ), 'sa_rankings_section() round-trips ' . $s['key'] );
	sa_hub_assert( $s['key'] === sa_rankings_section_key_by_slug( $s['slug'] ), 'slug resolves to key for ' . $s['slug'] );
}
sa_hub_assert( null === sa_rankings_section( 'nope' ), 'unknown section key returns null' );
sa_hub_assert( '' === sa_rankings_section_key_by_slug( 'nope' ), 'unknown slug returns empty key' );

/* 2. URLs: published page first, anchor fallback ------------------------------ */

$GLOBALS['sa_hub_pages']['rankings/unemployment'] = sa_hub_post( 9001, 'unemployment', 8227, 'publish' );
sa_hub_assert( 'https://example.test/rankings/unemployment/' === sa_rankings_section_page_url( 'unemployment' ), 'published child page URL is returned' );
sa_hub_assert( 'https://example.test/rankings/unemployment/' === sa_rankings_section_url( 'unemployment' ), 'section_url prefers the child page' );

$GLOBALS['sa_hub_pages']['rankings/indicators'] = sa_hub_post( 9002, 'indicators', 8227, 'draft' );
sa_hub_assert( '' === sa_rankings_section_page_url( 'indicators' ), 'draft child page is not linked' );
sa_hub_assert( 'https://example.test/rankings/#sa-rank-table' === sa_rankings_section_url( 'indicators' ), 'unpublished section falls back to the hub anchor' );

unset( $GLOBALS['sa_hub_pages']['rankings/indicators'] );
sa_hub_assert( '' === sa_rankings_section_page_url( 'indicators' ), 'missing child page returns empty URL' );
sa_hub_assert( 'https://example.test/rankings/#sa-rank-compare' === sa_rankings_section_url( 'compare' ), 'compare falls back to its anchor' );
sa_hub_assert( '' === sa_rankings_section_url( 'nope' ), 'unknown section has no URL' );

/* 3. Section page detection --------------------------------------------------- */

sa_hub_assert( sa_rankings_is_section_page( 9001 ), 'published child page is a section page' );
sa_hub_assert( ! sa_rankings_is_section_page( 8227 ), 'the hub itself is not a section page' );
sa_hub_post( 9100, 'about', 0, 'publish' );
sa_hub_assert( ! sa_rankings_is_section_page( 9100 ), 'unrelated top-level page is not a section page' );
sa_hub_post( 9101, 'indicators', 0, 'publish' );
sa_hub_assert( ! sa_rankings_is_section_page( 9101 ), 'matching slug without rankings parent is not a section page' );

/* 4. Rendering ----------------------------------------------------------------- */

$GLOBALS['sa_hub_current_id'] = 9001;
sa_hub_assert( false !== strpos( sa_rankings_render_section( 'unemployment' ), 'LFS' ), 'unemployment renders the LFS block' );
$GLOBALS['sa_hub_current_id'] = 9002;
$html = sa_rankings_render_section( 'indicators' );
sa_hub_assert( false !== strpos( $html, 'TABLE:https://example.test/rankings/indicators/' ), 'indicators table keeps filters on the child page URL' );
sa_hub_assert( false !== strpos( sa_rankings_render_section( 'compare' ), 'COMPARE:https://example.test/rankings/indicators/' ), 'compare renders on its own page URL' );
sa_hub_assert( false !== strpos( sa_rankings_render_section( 'unesco' ), 'UNESCO:https://example.test/rankings/' ), 'unesco keeps its indicator link on the hub parent' );
sa_hub_assert( false !== strpos( sa_rankings_render_section( 'finder' ), 'FINDER:' ), 'finder renders' );
sa_hub_assert( false !== strpos( sa_rankings_render_section( 'seasonal' ), 'SEASONAL' ), 'seasonal renders' );
sa_hub_assert( false !== strpos( sa_rankings_render_section( 'quiz' ), 'QUIZ' ), 'quiz renders' );
sa_hub_assert( false !== strpos( sa_rankings_render_section( 'directory' ), 'DIRECTORY' ), 'directory renders' );
sa_hub_assert( false !== strpos( sa_rankings_render_section( 'methodology' ), 'METHOD' ), 'methodology renders' );
sa_hub_assert( '' === sa_rankings_render_section( 'nope' ), 'unknown section renders empty' );

/* 5. Hub strip ------------------------------------------------------------------ */

$GLOBALS['sa_hub_pages']['rankings/compare'] = sa_hub_post( 9003, 'compare', 8227, 'publish' );
$strip = sa_rankings_hub_strip_html( 'unemployment' );
sa_hub_assert( false !== strpos( $strip, 'https://example.test/rankings/' ), 'strip links back to the hub' );
sa_hub_assert( false !== strpos( $strip, '<span class="sa-rank-hub-strip__link is-active" aria-current="page"' ) && false === strpos( $strip, 'href="https://example.test/rankings/unemployment/"' ), 'v2.55.19: active section renders as non-link <span> pill so no self-link filter can unwrap it' );
sa_hub_assert( false !== strpos( $strip, 'https://example.test/rankings/compare/' ), 'strip links other published child pages' );
sa_hub_assert( false !== strpos( $strip, 'https://example.test/rankings/#sa-rank-quiz' ), 'strip falls back to anchors for unpublished sections' );
sa_hub_assert( 1 === substr_count( $strip, 'aria-current="page"' ), 'strip marks exactly the current section' );
foreach ( $sections as $s ) {
	sa_hub_assert( false !== strpos( $strip, esc_html( $s['title'] ) ), 'strip names section ' . $s['key'] );
}
sa_hub_assert( false !== strpos( $strip, '۱۰۰ رنکینگ' ), 'v2.55.26: strip also carries the ۱۰۰ رنکینگ collection link' );

/* 6. Shortcode and the_content safety net -------------------------------------- */

sa_hub_assert( isset( $GLOBALS['sa_hub_shortcodes']['sa_rankings_section'] ), 'sa_rankings_section shortcode registered' );
$short = $GLOBALS['sa_hub_shortcodes']['sa_rankings_section']( array( 'slug' => 'quiz' ) );
sa_hub_assert( false !== strpos( $short, 'sa-rank-hub-strip' ) && false !== strpos( $short, 'QUIZ' ), 'shortcode renders strip + section' );
sa_hub_assert( '' === $GLOBALS['sa_hub_shortcodes']['sa_rankings_section']( array( 'slug' => 'nope' ) ), 'shortcode with unknown slug renders empty' );

$filter = $GLOBALS['sa_hub_filters']['the_content'][10] ?? null;
sa_hub_assert( $filter, 'the_content safety net registered at priority 10' );
$GLOBALS['sa_hub_current_id'] = 9001;
$GLOBALS['sa_hub_in_loop']     = true;
$out = $filter( '<p>intro</p>' );
sa_hub_assert( false !== strpos( $out, '<p>intro</p>' ) && false !== strpos( $out, 'LFS' ) && false !== strpos( $out, 'sa-rank-hub-strip' ), 'empty child page gains strip + section' );
$with_sc = $filter( '<p>[sa_rankings_section slug="unemployment"]</p>' );
sa_hub_assert( $with_sc === '<p>[sa_rankings_section slug="unemployment"]</p>', 'page with shortcode is left to the shortcode' );

/* 7. Nav (v2.54.0): desktop = five items with a rankings accordion;
      mobile = nine items in owner order, rankings (only) with children --- */

$design = file_get_contents( SA_CHILD_DIR . 'inc/design-2026.php' );
$nav_fn = substr( $design, strpos( $design, 'function sa_2026_nav_items()' ) );
$nav_fn = substr( $nav_fn, 0, strpos( $nav_fn, "apply_filters( 'sa_2026_nav_items'" ) );
sa_hub_assert( strpos( $nav_fn, "'label'  => 'خانه'" ) < strpos( $nav_fn, "'label'  => 'استان‌ها'" ), 'desktop nav starts with home' );
sa_hub_assert( strpos( $nav_fn, "'label'  => 'استان‌ها'" ) < strpos( $nav_fn, "'label'  => 'شهرستان‌ها'" ), 'desktop nav: provinces before counties' );
sa_hub_assert( strpos( $nav_fn, "'label'  => 'شهرستان‌ها'" ) < strpos( $nav_fn, "sa_2026_rankings_item( 'رتبه‌بندی ایران' )" ), 'desktop nav: counties before rankings' );
sa_hub_assert( strpos( $nav_fn, "sa_2026_rankings_item( 'رتبه‌بندی ایران' )" ) < strpos( $nav_fn, "'label'  => 'گنجینه دیدنی‌ها'" ), 'desktop nav: rankings before attractions' );
sa_hub_assert( false === strpos( $nav_fn, 'sa_topic_nav_item' ), 'desktop nav has no topic sport item' );
// v2.55.5 (owner order): «ورزش ایران» joins the desktop bar after
// attractions, only while the /sports/ hub page is published.
sa_hub_assert( false !== strpos( $nav_fn, "sa_topic_hub_url( 'sport-iran' )" ), 'v2.55.5: desktop nav carries the conditional sports item' );
sa_hub_assert( strpos( $nav_fn, "'label'  => 'گنجینه دیدنی‌ها'" ) < strpos( $nav_fn, "'label'  => 'ورزش ایران'" ), 'v2.55.5: desktop nav: attractions before sports' );
sa_hub_assert( false === strpos( $nav_fn, 'sa_dashboard_nav_url' ), 'desktop nav has no map item' );
sa_hub_assert( false === strpos( $nav_fn, 'sa_tarin_ha_page_url' ), 'desktop nav has no top-lists item' );
sa_hub_assert( false === strpos( $nav_fn, 'sa_2026_guide_url' ), 'desktop nav has no guide item' );
sa_hub_assert( false !== strpos( $nav_fn, "sa_rankings_nav_children( true )" ), 'desktop rankings item carries the nine section children' );
$mob_fn = substr( $design, strpos( $design, 'function sa_2026_mobile_nav_groups()' ) );
$mob_fn = substr( $mob_fn, 0, strpos( $mob_fn, '$secondary = array()' ) );
sa_hub_assert( strpos( $mob_fn, "'label'  => 'خانه'" ) < strpos( $mob_fn, "'label'  => 'استان‌های ایران'" ), 'mobile nav starts with home' );
sa_hub_assert( strpos( $mob_fn, "sa_2026_rankings_item( 'رتبه‌بندی ایران'" ) < strpos( $mob_fn, "'label'  => 'گنجینه دیدنی‌ها'" ), 'mobile nav puts rankings before attractions' );
sa_hub_assert( strpos( $mob_fn, "'label'  => 'گنجینه دیدنی‌ها'" ) < strpos( $mob_fn, "'label'  => 'مهارت‌های طبیعت‌گردی و سفر'" ), 'mobile nav: attractions before skills' );
sa_hub_assert( strpos( $mob_fn, "'label'  => 'مهارت‌های طبیعت‌گردی و سفر'" ) < strpos( $mob_fn, "'label'  => 'ترین‌های سرزمین آریان'" ), 'mobile nav: skills before top lists' );
sa_hub_assert( strpos( $mob_fn, "'label'  => 'ترین‌های سرزمین آریان'" ) < strpos( $mob_fn, "'label'  => 'نقشه تعاملی ایران'" ), 'mobile nav: top lists before interactive map' );
sa_hub_assert( strpos( $mob_fn, "'label'  => 'نقشه تعاملی ایران'" ) < strpos( $mob_fn, "sa_topic_nav_item( 'sport-iran' )" ), 'mobile nav: interactive map before sport' );
sa_hub_assert( false !== strpos( $mob_fn, "sa_rankings_nav_children( true )" ), 'mobile rankings item carries the nine section children' );
sa_hub_assert( false !== strpos( $design, 'function sa_rankings_nav_children' ), 'sa_rankings_nav_children() exists' );
sa_hub_assert( false !== strpos( $design, "'methodology' => 'روش‌شناسی'" ), 'methodology is a rankings child' );
sa_hub_assert( false !== strpos( $design, 'sa_rankings_section_url( $section[\'key\'] )' ), 'children resolve URLs via sa_rankings_section_url()' );
$foot_fn = substr( $design, strpos( $design, 'function sa_2026_footer_explore()' ) );
$foot_fn = substr( $foot_fn, 0, strpos( $foot_fn, 'function sa_2026_contrib_url()' ) );
sa_hub_assert( false === strpos( $foot_fn, 'sa_rankings_nav_children' ), 'v2.54.1: footer rankings item is a plain link, no children' );

/* 8. Wiring ---------------------------------------------------------------------- */

$rankings_src = file_get_contents( SA_CHILD_DIR . 'inc/rankings.php' );
sa_hub_assert( false !== strpos( $rankings_src, "\$section_url( 'unemployment'" ), 'hub cards link the unemployment child page' );
sa_hub_assert( false !== strpos( $rankings_src, "function_exists( 'sa_rankings_section_url' )" ), 'hub cards resolve child-page URLs via sa_rankings_section_url()' );
sa_hub_assert( false !== strpos( $rankings_src, "sa_rankings_section_page_url( 'indicators' )" ), 'indicator cards prefer the indicators child page' );
sa_hub_assert( false !== strpos( $rankings_src, "sa_rankings_is_section_page" ), 'robots/assets cover section child pages' );
$functions_src = file_get_contents( SA_CHILD_DIR . 'functions.php' );
sa_hub_assert( false !== strpos( $functions_src, "inc/rankings-hub.php" ), 'functions.php loads inc/rankings-hub.php' );
$activation_src = file_get_contents( SA_CHILD_DIR . 'inc/activation.php' );
sa_hub_assert( false !== strpos( $activation_src, 'sa_rankings_sections()' ) && false !== strpos( $activation_src, "'post_status'  => 'draft'" ), 'activation creates section child pages as drafts' );
$page_src = file_get_contents( SA_CHILD_DIR . 'page.php' );
sa_hub_assert( false !== strpos( $page_src, 'sa_rankings_is_section_page' ), 'page.php gives section pages the full-width layout' );

/* 9. v2.55.15 desktop engagement upgrade (light hub + sidebar + icons) -------- */

$compact_hub = sa_rankings_hub_cards_html( false );
sa_hub_assert( false !== strpos( $compact_hub, 'sa-rank-light-hub__icon' ) && false !== strpos( $compact_hub, '<svg ' ), 'v2.55.15: hub cards carry inline SVG icons' );
sa_hub_assert( false === strpos( $compact_hub, 'sa-rank-hub-side' ), 'v2.55.15: compact filtered hub omits the sidebar' );
sa_hub_assert( 10 === substr_count( $compact_hub, '<a class="sa-rank-light-hub__card' ), 'v2.55.15+v2.55.26: compact hub renders 9 section cards + the ۱۰۰ رنکینگ card' );

$split_hub = sa_rankings_hub_cards_html( true );
sa_hub_assert( false !== strpos( $split_hub, 'sa-rank-light-hub--split' ), 'v2.55.15: clean hub uses split 2-col + sidebar layout' );
sa_hub_assert( false !== strpos( $split_hub, 'sa-rank-hub-strip' ), 'v2.55.15: clean hub includes sticky quick-jump strip' );
sa_hub_assert( false !== strpos( $split_hub, 'sa-rank-hub-kpis' ), 'v2.55.15: clean hub includes KPI strip' );
sa_hub_assert( false !== strpos( $split_hub, 'name="lfs"' ) && false === strpos( $split_hub, '?lfs=' ), 'v2.55.15: sidebar search uses GET form with zero ?lfs= crawl-trap links' );
sa_hub_assert( false !== strpos( $split_hub, 'sa-rank-hub-quick' ), 'v2.55.15: sidebar renders clean quick links' );
sa_hub_assert( '' !== sa_rankings_section_icon_svg( 'unknown-key' ), 'v2.55.15: icon helper falls back safely for unknown keys' );

$tpl_rank_src = file_get_contents( SA_CHILD_DIR . 'template-rankings.php' );
sa_hub_assert( false !== strpos( $tpl_rank_src, 'sa_rankings_hub_cards_html( true )' ), 'v2.55.15: template-rankings passes true on clean landing URL only' );
$rank_css_src = file_get_contents( SA_CHILD_DIR . 'assets/css/rankings.css' );
sa_hub_assert( false !== strpos( $rank_css_src, 'position: sticky;' ) && false !== strpos( $rank_css_src, '.sa-rank-hub-side' ) && false !== strpos( $rank_css_src, 'prefers-reduced-motion: reduce' ), 'v2.55.15: rankings.css styles sticky strip, sidebar and reduced-motion' );

if ( $sa_hub_failures > 0 ) {
	echo "test-rankings-hub: {$sa_hub_failures} failure(s)\n";
	exit( 1 );
}
echo "test-rankings-hub: all assertions passed\n";

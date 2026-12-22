<?php
/**
 * Guard: article categories — rankings, sport and football of Iran (v2.51.0).
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-topics.php
 *
 * Covered: seeding creates 11 terms once and never touches an existing one; empty topics stay
 * out of the menus and are noindex, and both flip with the first article; a guide category is
 * not affected; breadcrumbs; the archive template renders without the travel-guide wording.
 *
 * @package Sarzaminaryan_Child
 */

define( 'ABSPATH', __DIR__ . '/' );
define( 'SA_CHILD_DIR', dirname( __DIR__ ) . '/' );

$failures = 0;
function sa_topic_assert( $condition, $message ) {
	global $failures;
	echo ( $condition ? 'ok: ' : 'FAIL: ' ) . $message . "\n";
	$failures += $condition ? 0 : 1;
}

/* WordPress shims ------------------------------------------------------------------------- */

$GLOBALS['t'] = array( 'terms' => array(), 'cats' => array(), 'category' => false, 'single' => false, 'object' => null, 'posts' => array(), 'rankings' => true );

function add_filter() {}
function add_action() {}
function taxonomy_exists( $tax ) { return 'category' === $tax; }
function term_exists( $slug ) { return isset( $GLOBALS['t']['terms'][ $slug ] ) ? array( 'term_id' => 1 ) : null; }
function get_term_by( $field, $value ) { return isset( $GLOBALS['t']['terms'][ $value ] ) ? $GLOBALS['t']['terms'][ $value ] : false; }
function wp_insert_term( $name, $tax, $args ) {
	$id = count( $GLOBALS['t']['terms'] ) + 1;
	$GLOBALS['t']['terms'][ $args['slug'] ] = (object) array( 'term_id' => $id, 'slug' => $args['slug'], 'name' => $name, 'description' => $args['description'], 'parent' => isset( $args['parent'] ) ? $args['parent'] : 0, 'count' => 0, 'taxonomy' => $tax );
	return array( 'term_id' => $id );
}
function is_wp_error() { return false; }
function get_term_link( $term ) { return 'https://sarzaminaryan.ir/category/' . $term->slug . '/'; }
function get_the_category( $id ) { return isset( $GLOBALS['t']['cats'][ $id ] ) ? $GLOBALS['t']['cats'][ $id ] : array(); }
function is_category() { return $GLOBALS['t']['category']; }
function is_singular( $type = '' ) { return $GLOBALS['t']['single'] && 'post' === $type; }
function get_queried_object() { return $GLOBALS['t']['object']; }
function get_queried_object_id() { return 7; }
function get_query_var() { return 0; }
function home_url( $path = '' ) { return 'https://sarzaminaryan.ir' . $path; }
function esc_html( $v ) { return htmlspecialchars( (string) $v, ENT_QUOTES, 'UTF-8' ); }
function esc_attr( $v ) { return esc_html( $v ); }
function esc_url( $v ) { return esc_html( $v ); }
function wp_strip_all_tags( $v ) { return strip_tags( $v ); }
function wp_kses_post( $v ) { return $v; }
function sa_2026_num( $v ) { return (string) $v; }
function sa_rankings_enabled() { return $GLOBALS['t']['rankings']; }
function sa_rankings_page_url() { return $GLOBALS['t']['rankings'] ? 'https://sarzaminaryan.ir/rankings/' : ''; }
function sa_rankings_url( $base, $args ) { return $base . '?' . http_build_query( $args ); }
function sa_rankings_indicator( $key ) {
	static $live = null;
	if ( null === $live ) {
		$live = array();
		foreach ( array( 'rankings', 'rankings-irangeo', 'rankings-lfs' ) as $file ) {
			$layer = include SA_CHILD_DIR . 'data/' . $file . '.php';
			$live += $layer['indicators'];
		}
	}
	return isset( $live[ $key ] ) ? $live[ $key ] : null;
}
function have_posts() { return (bool) $GLOBALS['t']['posts']; }
function the_post() { $GLOBALS['t']['post'] = array_shift( $GLOBALS['t']['posts'] ); }
function get_the_ID() { return $GLOBALS['t']['post']; }
function get_post() { return null; }
function the_permalink() { echo 'https://sarzaminaryan.ir/p/' . get_the_ID() . '/'; }
function the_title() { echo 'عنوان آزمایشی'; }
function get_the_date() { return '۱ دی ۱۴۰۵'; }
function paginate_links() { return array( '<a href="/2/">۲</a>' ); }

require SA_CHILD_DIR . 'inc/topics.php';

/* 1 — data and seeding -------------------------------------------------------------------- */

$data = sa_topics_data();
sa_topic_assert( 11 === count( $data ), 'the tree has 2 parents and 9 children' );
$missing = array();
foreach ( $data as $slug => $topic ) {
	foreach ( $topic['indicators'] as $key ) {
		if ( ! sa_rankings_indicator( $key ) ) {
			$missing[] = $slug . ':' . $key;
		}
	}
}
sa_topic_assert( array() === $missing, 'every linked indicator is live on the site ' . implode( ',', $missing ) );

wp_insert_term( 'نام مالک', 'category', array( 'slug' => 'iran-football', 'description' => 'متن مالک' ) );
sa_topic_assert( 10 === sa_topics_seed(), 'seeding creates the 10 missing terms' );
sa_topic_assert( 0 === sa_topics_seed(), 'a second run creates nothing' );
$terms = &$GLOBALS['t']['terms'];
sa_topic_assert( 'نام مالک' === $terms['iran-football']->name && 'متن مالک' === $terms['iran-football']->description, 'an existing term keeps the name and text of the owner' );
sa_topic_assert( $terms['economy-jobs']->parent === $terms['rankings-iran']->term_id && 0 === $terms['sport-iran']->parent, 'children hang under their parent' );
$terms['iran-football']->name = 'فوتبال ایران';

/* 2 — empty topics ------------------------------------------------------------------------- */

$GLOBALS['t']['category'] = true;
$GLOBALS['t']['object']   = $terms['sport-iran'];
$robots                   = sa_topics_robots( array( 'index' => true, 'max-image-preview' => 'large' ) );
sa_topic_assert( ! empty( $robots['noindex'] ) && ! empty( $robots['follow'] ) && ! isset( $robots['index'], $robots['max-image-preview'] ), 'an empty topic is noindex, follow' );
sa_topic_assert( array() === sa_topic_nav_item( 'sport-iran' ), 'an empty sport section has no menu entry' );
sa_topic_assert( '<li>x</li>' === sa_topics_menu_item( '<li>x</li>', (object) array( 'theme_location' => 'primary' ) ), 'the owner menu is unchanged while the section is empty' );

/* Render the archive template for the current queried object. */
function sa_topic_render( $posts, $pages = 1 ) {
	$GLOBALS['t']['posts']  = $posts;
	$GLOBALS['wp_query']    = (object) array( 'found_posts' => count( $posts ), 'max_num_pages' => $pages, 'post_count' => count( $posts ) );
	ob_start();
	include SA_CHILD_DIR . 'template-parts/2026/topic-hub.php';
	return (string) ob_get_clean();
}
$html = sa_topic_render( array() );
sa_topic_assert( false !== strpos( $html, 'هنوز مقاله‌ای در این دسته منتشر نشده است' ), 'the empty state is shown' );
sa_topic_assert( false === strpos( $html, 'راهنما' ) && false === strpos( $html, 'travel-guide' ), 'no travel-guide wording or link' );
sa_topic_assert( false === strpos( $html, '/category/iran-football/' ), 'an empty branch is not linked' );
sa_topic_assert( false === strpos( $html, 'جدول‌های زنده' ), 'sport has no ranking tables yet' );

/* 3 — first article ------------------------------------------------------------------------ */

$terms['iran-football']->count = 1;
$GLOBALS['t']['cats'][7]       = array( $terms['sport-iran'], $terms['iran-football'] );
$robots                        = sa_topics_robots( array( 'index' => true ) );
sa_topic_assert( ! empty( $robots['index'] ) && empty( $robots['noindex'] ), 'an article in a child lifts the noindex of the parent' );
$item = sa_topic_nav_item( 'sport-iran' );
sa_topic_assert( 'ورزش و فوتبال' === $item['label'] && true === $item['active'], 'the menu entry appears and is active on its archive' );
$menu = sa_topics_menu_item( '', (object) array( 'theme_location' => 'primary' ) );
sa_topic_assert( 1 === substr_count( $menu, '/category/sport-iran/' ) && $menu === sa_topics_menu_item( $menu, (object) array( 'theme_location' => 'primary' ) ), 'the owner menu gets the entry once' );
$html = sa_topic_render( array( 7 ), 2 );
sa_topic_assert( false !== strpos( $html, '/category/iran-football/' ) && false !== strpos( $html, 'فوتبال ایران</span>' ), 'the branch and the card label point to the child category' );
sa_topic_assert( false !== strpos( $html, 'aria-label="صفحه‌بندی مقاله‌ها"' ), 'a second page gets pagination' );
sa_topic_assert( 1 === substr_count( $html, '<h1' ) && 1 === substr_count( $html, '<main' ), 'one h1 and one main' );

$GLOBALS['t']['object'] = $terms['economy-jobs'];
$html                   = sa_topic_render( array() );
sa_topic_assert( false !== strpos( $html, 'indicator=lfs_unemployment' ) && false !== strpos( $html, 'رتبه‌بندی استان‌ها و شهرها</a>' ), 'an economy archive links its live tables and its parent' );
sa_topic_assert( 'rankings' === sa_topic_section(), 'a ranking category belongs to the rankings section' );
$GLOBALS['t']['rankings'] = false;
sa_topic_assert( array() === sa_topic_indicator_links( 'economy-jobs' ), 'no table link while the rankings page is not published' );
$GLOBALS['t']['rankings'] = true;

/* 4 — articles and guides ------------------------------------------------------------------- */

$GLOBALS['t']['category'] = false;
$GLOBALS['t']['single']   = true;
sa_topic_assert( 'iran-football' === sa_topic_current() && 'sport' === sa_topic_section(), 'the child category decides the topic of an article' );
$trail = sa_topic_trail( 'iran-football' );
sa_topic_assert( 'ورزش ایران' === $trail[0]['name'] && 'فوتبال ایران' === $trail[1]['name'], 'breadcrumb: parent, then child' );
$guide                   = (object) array( 'slug' => 'camping-survival', 'name' => 'کمپینگ', 'count' => 0 );
$GLOBALS['t']['cats'][7] = array( $guide );
sa_topic_assert( '' === sa_topic_current(), 'a guide post is not a topic' );
$GLOBALS['t']['single']   = false;
$GLOBALS['t']['category'] = true;
$GLOBALS['t']['object']   = $guide;
sa_topic_assert( '' === sa_topic_section() && array( 'index' => true ) === sa_topics_robots( array( 'index' => true ) ), 'a guide category keeps its section and robots' );

/* 5 — wiring --------------------------------------------------------------------------------- */

$read = static function ( $file ) { return (string) file_get_contents( SA_CHILD_DIR . $file ); };
sa_topic_assert( false !== strpos( $read( 'functions.php' ), "'inc/topics.php'" ), 'functions.php loads the module' );
sa_topic_assert( false !== strpos( $read( 'inc/taxonomies.php' ), 'sa_topics_seed()' ), 'the seeder runs with the other terms' );
sa_topic_assert( strpos( $read( 'category.php' ), '2026/topic-hub' ) < strrpos( $read( 'category.php' ), '2026/guide-hub' ), 'category.php picks the topic template first' );
sa_topic_assert( false !== strpos( $read( 'inc/guide-hub.php' ), "'' !== sa_topic_section()" ), 'the guide menu is not highlighted on a topic' );
sa_topic_assert( 2 === substr_count( $read( 'inc/breadcrumbs.php' ), 'sa_topic_trail(' ), 'breadcrumbs use the topic trail for archives and articles' );

echo $failures ? "\n{$failures} topic guard(s) failed\n" : "\nAll topic guards passed.\n";
exit( $failures ? 1 : 0 );

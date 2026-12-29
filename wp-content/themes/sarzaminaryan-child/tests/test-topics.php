<?php
/**
 * Guard: article categories — rankings, sport and football of Iran (v2.51.0).
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-topics.php
 *
 * Covered: the plan creates nothing; the first published article creates its category and the
 * parent; categories without an article are removed on upgrade; no noindex; a guide category is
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
function get_term_by( $field, $value ) { return isset( $GLOBALS['t']['terms'][ $value ] ) ? $GLOBALS['t']['terms'][ $value ] : false; }
function wp_insert_term( $name, $tax, $args ) {
	static $id = 100;
	$id++;
	$GLOBALS['t']['terms'][ $args['slug'] ] = (object) array( 'term_id' => $id, 'slug' => $args['slug'], 'name' => $name, 'description' => $args['description'], 'parent' => isset( $args['parent'] ) ? $args['parent'] : 0, 'count' => 0, 'taxonomy' => $tax );
	return array( 'term_id' => $id );
}
function is_wp_error() { return false; }
function get_option() { return 1; }
function wp_get_post_categories( $id ) { return isset( $GLOBALS['t']['post_cats'][ $id ] ) ? $GLOBALS['t']['post_cats'][ $id ] : array( 1 ); }
function wp_set_post_categories( $id, $cats ) { $GLOBALS['t']['post_cats'][ $id ] = array_values( $cats ); }
function get_posts( $args ) {
	if ( isset( $args['post_name__in'] ) && is_array( $args['post_name__in'] ) ) {
		$found = array();
		foreach ( $args['post_name__in'] as $slug ) {
			foreach ( isset( $GLOBALS['t']['find_posts'][ $slug ] ) ? $GLOBALS['t']['find_posts'][ $slug ] : array() as $post ) {
				$found[] = $post;
			}
		}
		return $found;
	}
	$name = isset( $args['name'] ) ? $args['name'] : '';
	return isset( $GLOBALS['t']['find_posts'][ $name ] ) ? $GLOBALS['t']['find_posts'][ $name ] : array();
}
function get_term( $id, $taxonomy = '' ) { foreach ( $GLOBALS['t']['terms'] as $term ) { if ( (int) $term->term_id === (int) $id ) { return $term; } } return null; }
function update_option( $key, $value ) { $GLOBALS['t']['options'][ $key ] = $value; return true; }
function get_objects_in_term( $id ) { return isset( $GLOBALS['t']['objects'][ $id ] ) ? $GLOBALS['t']['objects'][ $id ] : array(); }
function get_term_children( $id ) { return array_filter( $GLOBALS['t']['terms'], static function ( $term ) use ( $id ) { return $id === $term->parent; } ); }
function wp_delete_term( $id ) {
	foreach ( $GLOBALS['t']['terms'] as $slug => $term ) {
		if ( $id === $term->term_id ) {
			unset( $GLOBALS['t']['terms'][ $slug ] );
			return true;
		}
	}
	return false;
}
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

/* 1 — the plan creates nothing ------------------------------------------------------------- */

$data = sa_topics_data();
sa_topic_assert( 2 === count( array_filter( $data, static function ( $topic ) { return '' === $topic['parent']; } ) ), 'the plan has only two top-level categories' );
$missing = array();
$planned = array();
foreach ( $data as $slug => $topic ) {
	$planned = array_merge( $planned, $topic['articles'] );
	foreach ( $topic['indicators'] as $key ) {
		if ( ! sa_rankings_indicator( $key ) ) {
			$missing[] = $slug . ':' . $key;
		}
	}
}
sa_topic_assert( array() === $missing, 'every linked indicator is live on the site ' . implode( ',', $missing ) );
sa_topic_assert( count( $planned ) === count( array_unique( $planned ) ) && count( $planned ) > 50, 'every planned article has one category' );
sa_topic_assert( array() === $data['rankings-iran']['articles'] && array() === $data['sport-iran']['articles'], 'articles go to a child, not to the parent' );
sa_topic_assert(
	isset( $data['100-rankings'] )
	&& 'rankings-iran' === $data['100-rankings']['parent']
	&& '۱۰۰ رنکینگ' === $data['100-rankings']['name']
	&& 'rankings' === $data['100-rankings']['section']
	&& 100 === count( $data['100-rankings']['articles'] )
	&& 'top-10-most-populous-counties-iran' === $data['100-rankings']['articles'][0]
	&& 'best-province-to-live-in-iran-ranking' === $data['100-rankings']['articles'][99],
	'RNK-001..100 are planned in the 100-rankings child of rankings-iran'
);
sa_topic_assert(
	'100-rankings' === sa_topic_planned_for( 'top-10-most-populous-counties-iran' )
	&& '100-rankings' === sa_topic_planned_for( 'best-province-to-live-in-iran-ranking' ),
	'an RNK slug is planned for 100-rankings'
);
$terms = &$GLOBALS['t']['terms'];
sa_topic_assert( array() === $terms && '' === sa_topic_url( 'sport-iran' ), 'loading the module creates no category' );
sa_topic_assert( array() === sa_topic_nav_item( 'sport-iran' ), 'a planned section has no menu entry' );
sa_topic_assert( '<li>x</li>' === sa_topics_menu_item( '<li>x</li>', (object) array( 'theme_location' => 'primary' ) ), 'the owner menu is unchanged while the section is only planned' );

/* 2 — the first article creates its category --------------------------------------------------- */

$article = static function ( $name, $status = 'publish', $type = 'post' ) {
	return (object) array( 'post_type' => $type, 'post_status' => $status, 'post_name' => $name );
};
$draft = $article( 'richest-cities-iran', 'draft' );
sa_topics_file_article( 7, $draft, false, null );
sa_topics_file_article( 7, $article( 'richest-cities-iran', 'publish', 'page' ), false, null );
sa_topics_file_article( 7, $article( 'some-other-post' ), false, null );
sa_topics_file_article( 7, $article( 'richest-cities-iran' ), true, $article( 'richest-cities-iran' ) );
sa_topic_assert( array() === $terms, 'a draft, a page, an unplanned post and a later edit create nothing' );

$GLOBALS['t']['post_cats'][7] = array( 1, 40 );
sa_topics_file_article( 7, $article( 'richest-cities-iran' ), true, $draft );
sa_topic_assert( array( 'rankings-iran', 'economy-jobs' ) === array_keys( $terms ), 'the first article creates its category and the parent, nothing else' );
sa_topic_assert( $terms['economy-jobs']->parent === $terms['rankings-iran']->term_id && 0 === $terms['rankings-iran']->parent, 'the category hangs under its parent' );
sa_topic_assert( array( 40, $terms['economy-jobs']->term_id ) === $GLOBALS['t']['post_cats'][7], 'the default category is replaced, other categories stay' );
sa_topics_file_article( 8, $article( 'richest-provinces-iran' ), true, $draft );
sa_topic_assert( 2 === count( $terms ) && array( $terms['economy-jobs']->term_id ) === $GLOBALS['t']['post_cats'][8], 'the second article reuses the category' );

$GLOBALS['t']['cats'][9] = array( $terms['economy-jobs'] );
sa_topics_file_article( 9, $article( 'football-provinces-iran' ), true, $draft );
sa_topic_assert( ! isset( $terms['iran-football'], $GLOBALS['t']['post_cats'][9] ), 'a category chosen by the owner wins' );

/* 3 — categories that 2.51.0 created without an article ----------------------------------------- */

wp_insert_term( 'ورزش ایران', 'category', array( 'slug' => 'sport-iran', 'description' => '' ) );
wp_insert_term( 'ورزش استان‌ها', 'category', array( 'slug' => 'provinces-sport', 'description' => '', 'parent' => $terms['sport-iran']->term_id ) );
wp_insert_term( 'مسکن و معیشت', 'category', array( 'slug' => 'housing-living', 'description' => '', 'parent' => $terms['rankings-iran']->term_id ) );
wp_insert_term( 'راهنمای سفر', 'category', array( 'slug' => 'camping-survival', 'description' => '' ) );
$GLOBALS['t']['objects'] = array( $terms['economy-jobs']->term_id => array( 7 ) );
sa_topic_assert( 3 === sa_topics_remove_unused(), 'the three categories without an article are removed' );
sa_topic_assert( array( 'rankings-iran', 'economy-jobs', 'camping-survival' ) === array_keys( $terms ), 'a used category, its parent and every other category stay' );
unset( $terms['camping-survival'] );

wp_insert_term( 'نام مالک', 'category', array( 'slug' => 'sport-iran', 'description' => 'متن مالک' ) );
sa_topics_file_article( 10, $article( 'football-provinces-iran' ), true, $draft );
sa_topic_assert( 'نام مالک' === $terms['sport-iran']->name && 'متن مالک' === $terms['sport-iran']->description && $terms['iran-football']->parent === $terms['sport-iran']->term_id, 'an existing term keeps the name and text of the owner' );
$terms['sport-iran']->name = 'ورزش ایران';

$GLOBALS['t']['category'] = true;
$GLOBALS['t']['object']   = $terms['sport-iran'];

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

/* 4 — archive with an article ------------------------------------------------------------------------ */

$terms['iran-football']->count = 1;
$GLOBALS['t']['cats'][7]       = array( $terms['sport-iran'], $terms['iran-football'] );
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

/* 5 — articles and guides ------------------------------------------------------------------- */

$GLOBALS['t']['category'] = false;
$GLOBALS['t']['single']   = true;
sa_topic_assert( 'iran-football' === sa_topic_current() && 'sport' === sa_topic_section(), 'the child category decides the topic of an article' );
$trail = sa_topic_trail( 'iran-football' );
sa_topic_assert( 'ورزش ایران' === $trail[0]['name'] && 'فوتبال ایران' === $trail[1]['name'], 'breadcrumb: parent, then child' );
$trail_100 = sa_topic_trail( '100-rankings' );
sa_topic_assert( 'رتبه‌بندی استان‌ها و شهرها' === $trail_100[0]['name'] && '۱۰۰ رنکینگ' === $trail_100[1]['name'], 'breadcrumb for 100-rankings: rankings parent, then child' );
$guide                   = (object) array( 'slug' => 'camping-survival', 'name' => 'کمپینگ', 'count' => 0 );
$GLOBALS['t']['cats'][7] = array( $guide );
sa_topic_assert( '' === sa_topic_current(), 'a guide post is not a topic' );
$GLOBALS['t']['single']   = false;
$GLOBALS['t']['category'] = true;
$GLOBALS['t']['object']   = $guide;
sa_topic_assert( '' === sa_topic_section(), 'a guide category keeps its section' );

/* 6 — wiring --------------------------------------------------------------------------------- */

$read = static function ( $file ) { return (string) file_get_contents( SA_CHILD_DIR . $file ); };
sa_topic_assert( false !== strpos( $read( 'functions.php' ), "'inc/topics.php'" ), 'functions.php loads the module' );
sa_topic_assert( false === strpos( $read( 'inc/taxonomies.php' ), 'sa_topic' ) && false === stripos( $read( 'inc/topics.php' ), 'noindex' ), 'no bulk creation and no noindex' );
sa_topic_assert( false !== strpos( $read( 'inc/activation.php' ), 'sa_topics_remove_unused()' ) && false !== strpos( $read( 'inc/topics.php' ), "add_action( 'wp_after_insert_post', 'sa_topics_file_article', 10, 4 )" ), 'publishing and upgrading are wired' );
sa_topic_assert( strpos( $read( 'category.php' ), '2026/topic-hub' ) < strrpos( $read( 'category.php' ), '2026/guide-hub' ), 'category.php picks the topic template first' );
sa_topic_assert( false !== strpos( $read( 'inc/guide-hub.php' ), "'' !== sa_topic_section()" ), 'the guide menu is not highlighted on a topic' );
sa_topic_assert( 2 === substr_count( $read( 'inc/breadcrumbs.php' ), 'sa_topic_trail(' ), 'breadcrumbs use the topic trail for archives and articles' );

/* 7 — v2.55.27: existing RNK articles are re-filed under «۱۰۰ رنکینگ» ----------------------- */

$GLOBALS['t']['terms']['economy-jobs']                         = (object) array( 'term_id' => 55, 'slug' => 'economy-jobs', 'name' => 'اقتصاد و اشتغال', 'description' => '', 'parent' => 54, 'count' => 1, 'taxonomy' => 'category' );
$GLOBALS['t']['post_cats'][501]                                = array( 55 );
$GLOBALS['t']['find_posts']['top-10-most-populous-counties-iran'] = array( (object) array( 'ID' => 501, 'post_name' => 'top-10-most-populous-counties-iran', 'post_type' => 'post', 'post_status' => 'publish' ) );
sa_topic_assert( 1 === sa_topics_file_existing_rankings(), 'v2.55.27: one existing RNK article re-filed' );
sa_topic_assert( isset( $GLOBALS['t']['terms']['100-rankings'] ) && isset( $GLOBALS['t']['terms']['rankings-iran'] ), 'v2.55.27: parent then ۱۰۰ رنکینگ term created on demand' );
$cat100 = $GLOBALS['t']['terms']['100-rankings'];
sa_topic_assert( (int) $cat100->parent === (int) $GLOBALS['t']['terms']['rankings-iran']->term_id, 'v2.55.27: ۱۰۰ رنکینگ is a child of rankings-iran' );
sa_topic_assert( array( (int) $cat100->term_id ) === array_map( 'intval', $GLOBALS['t']['post_cats'][501] ), 'v2.55.27: transitional topic replaced by ۱۰۰ رنکینگ' );
sa_topic_assert( 0 === sa_topics_file_existing_rankings(), 'v2.55.27: second pass is a no-op' );

$GLOBALS['t']['cats'][502]      = array( $GLOBALS['t']['terms']['economy-jobs'] );
$GLOBALS['t']['post_cats'][502] = array( 55 );
$draft502                       = (object) array( 'ID' => 502, 'post_name' => 'top-10-most-populous-counties-iran', 'post_type' => 'post', 'post_status' => 'draft' );
$pub502                         = (object) array( 'ID' => 502, 'post_name' => 'top-10-most-populous-counties-iran', 'post_type' => 'post', 'post_status' => 'publish' );
sa_topics_file_article( 502, $pub502, true, $draft502 );
sa_topic_assert( array( (int) $cat100->term_id ) === array_map( 'intval', $GLOBALS['t']['post_cats'][502] ), 'v2.55.27: publishing an RNK article files it under ۱۰۰ رنکینگ even when the import package chose a transitional category' );

/* 8 — v2.55.28: already-published RNK articles are re-filed on any publish save ------------------ */

$GLOBALS['t']['cats'][503]      = array( $GLOBALS['t']['terms']['economy-jobs'] );
$GLOBALS['t']['post_cats'][503] = array( 55 );
$pub503a                        = (object) array( 'ID' => 503, 'post_name' => 'top-10-least-populous-counties-iran', 'post_type' => 'post', 'post_status' => 'publish' );
$pub503b                        = (object) array( 'ID' => 503, 'post_name' => 'top-10-least-populous-counties-iran', 'post_type' => 'post', 'post_status' => 'publish' );
sa_topics_file_article( 503, $pub503b, true, $pub503a );
sa_topic_assert( array( (int) $cat100->term_id ) === array_map( 'intval', $GLOBALS['t']['post_cats'][503] ), 'v2.55.28: publish-to-publish edit of an RNK article re-files it under ۱۰۰ رنکینگ (the 30-article owner report)' );

$GLOBALS['t']['cats'][504]      = array( $cat100 );
$GLOBALS['t']['post_cats'][504] = array( (int) $cat100->term_id );
sa_topics_file_article( 504, (object) array( 'ID' => 504, 'post_name' => 'top-10-least-populous-counties-iran', 'post_type' => 'post', 'post_status' => 'publish' ), true, $pub503a );
sa_topic_assert( array( (int) $cat100->term_id ) === array_map( 'intval', $GLOBALS['t']['post_cats'][504] ), 'v2.55.28: an already-clean RNK article is left unchanged' );

sa_topic_assert( false !== strpos( $read( 'inc/activation.php' ), 'sa_100rankings_filed_25528' ), 'v2.55.28: legacy upgrade path is latched by sa_100rankings_filed_25528' );

echo $failures ? "\n{$failures} topic guard(s) failed\n" : "\nAll topic guards passed.\n";
exit( $failures ? 1 : 0 );

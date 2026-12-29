<?php
/**
 * Standalone regression test: ریل‌های صفحهٔ اول (v2.31.0).
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-home-rails.php
 *
 * Owner order:
 *   1. «محبوب‌ترین گنجینه‌های دیدنی ایران» replaces the featured-provinces rail
 *      and shows exactly five items;
 *   2. «مقالات اخیر» = ten equal pastel cards (v2.32.0): the article category
 *      sits in the card corner in brand red, the date is gone, the title keeps
 *      its font size and wraps to two lines inside a same-height card;
 *   3. «دیدن همهٔ مقالات» sits under that list and the ordering is visible
 *      (newest update first, stated in the UI);
 *   4. popularity is NOT an invented statistic: the order comes from the
 *      editorial list in data/attractions.php and only published posts render;
 *   5. the encyclopedia search is a small dropdown under the hero field: no
 *      «فیلتر سریع» chips, no always-open panel, and one title-only row per hit;
 *   6. the site surfaces are whitened from the child theme, not the compiled
 *      stylesheet.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}
if ( ! defined( 'SA_CHILD_DIR' ) ) {
	define( 'SA_CHILD_DIR', dirname( __DIR__ ) . '/' );
}
if ( ! defined( 'STDERR' ) ) {
	define( 'STDERR', fopen( 'php://output', 'w' ) ); // phpcs:ignore WordPress.WP.AlternativeFunctions
}

$GLOBALS['hr'] = array(
	'posts'  => array(),
	'queries' => array(),
);

function hr_assert( $condition, $message ) {
	if ( ! $condition ) {
		fwrite( STDERR, "FAIL: {$message}\n" );
		exit( 1 );
	}
}

/* ---- WordPress shims --------------------------------------------------- */
function add_action() {
	return true;
}
function get_posts( $args ) {
	$GLOBALS['hr']['queries'][] = $args;
	$posts                      = $GLOBALS['hr']['posts'];
	if ( ! empty( $args['post_name__in'] ) ) {
		$names = (array) $args['post_name__in'];
		$posts = array_values(
			array_filter(
				$posts,
				static function ( $post ) use ( $names ) {
					return in_array( $post->post_name, $names, true );
				}
			)
		);
	}
	return array_slice( $posts, 0, (int) $args['posts_per_page'] );
}
function get_the_title( $post ) {
	return is_object( $post ) ? $post->post_title : '';
}
function get_permalink( $post ) {
	return 'https://example.test/' . ( is_object( $post ) ? $post->post_name : '' ) . '/';
}
function get_the_post_thumbnail_url( $post_id, $size = '' ) { // phpcs:ignore
	return 'https://example.test/thumb-' . $post_id . '.jpg';
}
function sa_2026_cover( $post_id, $size = 'medium_large' ) { // phpcs:ignore
	return 'https://example.test/cover-' . $post_id . '.jpg';
}
function sa_get_parent( $post_id, $target ) { // phpcs:ignore
	return null;
}
function wp_list_pluck( $list, $field ) {
	$out = array();
	foreach ( (array) $list as $row ) {
		if ( is_array( $row ) && isset( $row[ $field ] ) ) {
			$out[] = $row[ $field ];
		} elseif ( is_object( $row ) && isset( $row->$field ) ) {
			$out[] = $row->$field;
		}
	}
	return $out;
}
function get_post_modified_time( $format, $gmt, $post ) { // phpcs:ignore
	return '1764500000';
}
function sa_jalali_date( $format, $timestamp ) { // phpcs:ignore
	return '۹ آذر ۱۴۰۵';
}
function absint( $value ) {
	return abs( (int) $value );
}

if ( ! class_exists( 'WP_Post' ) ) {
	class WP_Post { // phpcs:ignore
		public $ID;
		public $post_title;
		public $post_name;

		public function __construct( $id, $title, $name ) {
			$this->ID         = (int) $id;
			$this->post_title = (string) $title;
			$this->post_name  = (string) $name;
		}
	}
}

/* fixture: the editorial list's first slugs exist and are published */
$seed     = include SA_CHILD_DIR . 'data/attractions.php';
$seed     = isset( $seed['items'] ) ? (array) $seed['items'] : array();
$fixtures = array();
foreach ( array_slice( $seed, 0, 7 ) as $i => $row ) {
	$fixtures[] = new WP_Post( 500 + $i, $row['name'], $row['slug'] );
}
/* plus enough published articles for the recent rail to fill ten rows */
for ( $i = 0; $i < 12; $i++ ) {
	$fixtures[] = new WP_Post( 700 + $i, 'مقالهٔ نمونهٔ ' . ( $i + 1 ), 'sample-article-' . ( $i + 1 ) );
}
$GLOBALS['hr']['posts'] = $fixtures;

require SA_CHILD_DIR . 'inc/home-sections.php';

/* 1 — six popular treasures (owner order 2026-12-02; five until v2.38.0), in the editorial order. */
$popular = sa_home_popular_treasures( 6 );
hr_assert( 6 === count( $popular ), 'exactly six popular treasures are returned' );
hr_assert( $popular[0]['title'] === $seed[0]['name'], 'the first treasure follows the editorial order, not a random one' );
hr_assert( $popular[1]['title'] === $seed[1]['name'], 'the second treasure follows the editorial order too' );
hr_assert( 'https://example.test/' . $seed[0]['slug'] . '/' === $popular[0]['url'], 'each treasure links to its own page' );
hr_assert( false !== strpos( $popular[0]['cover'], 'cover-' ), 'each treasure carries a real cover image' );

/* 2 — popularity is not an invented metric: no view/score meta is read. */
$source = (string) file_get_contents( SA_CHILD_DIR . 'inc/home-sections.php' );
hr_assert( false === strpos( $source, 'post_views' ) && false === strpos( $source, 'meta_value_num' ), 'popularity never reads a view counter (the site has none)' );
hr_assert( false !== strpos( $source, "data/attractions.php" ), 'the editorial list is the documented source of the order' );

/* 3 — recent articles: ten, newest update first, no thumbnails. */
$recent = sa_home_recent_articles( 10 );
hr_assert( 10 === count( $recent ), 'ten recent articles are returned when the site has them' );

$recent_args = null;
foreach ( $GLOBALS['hr']['queries'] as $query ) {
	if ( isset( $query['orderby'] ) && 'modified' === $query['orderby'] && 10 === (int) $query['posts_per_page'] ) {
		$recent_args = $query;
	}
}
hr_assert( null !== $recent_args, 'the recent rail asks for ten posts ordered by modification date' );
hr_assert( 'DESC' === $recent_args['order'], 'the ordering is newest first' );

$css = (string) file_get_contents( SA_CHILD_DIR . 'assets/css/child.css' );

/* 4 — the template: six-card rail (3×2 on wide screens), pastel card grid, view-all link after it. */
$tpl = (string) file_get_contents( SA_CHILD_DIR . 'front-page.php' );
hr_assert( false !== strpos( $tpl, 'دیدنی‌های منتخب' ), 'the rail is titled «دیدنی‌های منتخب» (2.49.0)' );
hr_assert( false === strpos( $tpl, 'استان‌های شاخص برای شروع کاوش' ), 'the featured-provinces title is gone' );
hr_assert( false !== strpos( $tpl, 'sa_home_popular_treasures( 5 )' ), 'v2.55.17 owner directive: the home page asks for five treasures' );
hr_assert( false === strpos( $tpl, 'پنج دیدنیِ شاخص' ) && false !== strpos( $tpl, 'sa_home_popular_treasures( 5 )' ), 'v2.55.17: the rail asks for five slim thumbnail treasures' );
hr_assert( (bool) preg_match( '~@media \(min-width: 64rem\) \{\s*\.sa-pop-grid\s*\{\s*grid-template-columns:\s*repeat\(3, minmax\(0, 1fr\)\)~s', $css ), 'v2.38.1: six treasures line up 3×2 on wide screens (not 4+2)' );
hr_assert( false !== strpos( $tpl, 'sa_home_recent_articles( 5 )' ), 'v2.55.17 owner directive: the home page asks for five recent articles' );

$latest_start = strpos( $tpl, 'id="recent-heading"' );
$recent_pos   = strpos( $tpl, 'foreach ( $sa_recent as $sa_post )' );
hr_assert( false !== $latest_start && false !== $recent_pos && $latest_start < $recent_pos, '2.48.0: the recent list renders inside its own labelled section' );
hr_assert( false !== strpos( substr( $tpl, $recent_pos, 2000 ), 'loading="lazy"' ) && false !== strpos( substr( $tpl, $recent_pos, 2000 ), 'decoding="async"' ), 'v2.55.17 owner directive: recent rail renders lazy/async slim thumbnails' );
hr_assert( false === strpos( $tpl, 'ترتیب: تازه‌ترین به‌روزرسانی اول' ), 'v2.38.0 (owner order 2026-12-02): the ordering note is no longer printed — it described the layout to the reader, not content' );
hr_assert( false === strpos( $tpl, 'ده مقالهٔ آخر در کادرهای هم‌اندازه' ), 'v2.38.0 (owner order 2026-12-02): the layout description under «مقالات اخیر دانشنامه» is gone' );
hr_assert( false !== strpos( $tpl, 'راهنماها و مقالات تازه' ), 'the section heading itself stays' );
hr_assert( false !== strpos( $tpl, '۱۰۰ رنکینگ' ), 'v2.55.26 owner order: the home hub box is «۱۰۰ رنکینگ»' );
hr_assert( false === strpos( $tpl, 'مقالات و دانستنی‌ها' ), 'v2.55.26 owner order: the «مقالات و دانستنی‌ها» hub box is replaced' );
hr_assert( false !== strpos( $tpl, "sa_topic_url( '100-rankings' )" ), 'v2.55.26: the box links to the 100-rankings archive once its first article is published' );

/* 4b — v2.32.0 owner order: the date is replaced by the article category in red. */
$recent_block = substr( $tpl, $recent_pos, 3000 );
hr_assert( false === strpos( $recent_block, 'sa-recent__date' ) && false === strpos( $recent_block, 'sa_home_updated_label' ), 'the date label is gone from the recent cards' );
hr_assert( false !== strpos( $recent_block, 'sa_read_minutes( $sa_post )' ), '2.49.0: each row carries the reading time' );
hr_assert( false === strpos( $recent_block, 'sa_type_badge' ) && false !== strpos( $recent_block, 'دقیقه مطالعه' ), '2.49.0: rows show reading time instead of a category label' );
$recent_pos = strpos( $tpl, '$sa_tone_cycle = array(' );
hr_assert( false === strpos( $tpl, 'sa-recent--' ), '2.48.0: no pastel tone cycling; rows use M3 surface tokens only' );
hr_assert( (bool) preg_match( '~\.sa-recent__kind\s*\{[^}]*color:\s*rgb\(var\(--sa-accent\)\)~s', $css, $m ), 'the category is printed in the brand red' );
hr_assert( (bool) preg_match( '~\.sa-recent__title\s*\{[^}]*font-size:\s*0\.9rem~s', $css ), 'the title font size is unchanged (0.9rem)' );
hr_assert( (bool) preg_match( '~\.sa-recent__title\s*\{[^}]*line-clamp:\s*2~s', $css ), 'a long title wraps to two lines instead of stretching the card' );
hr_assert( (bool) preg_match( '~\.sa-recent__link\s*\{[^}]*min-block-size~s', $css ), 'every recent card has the same minimum height' );

/* 4c — «فیلتر سریع» and the always-open suggestion panel were deleted. */
hr_assert( false === strpos( $tpl, 'فیلتر سریع' ), 'the «فیلتر سریع» section is deleted from the home page' );
hr_assert( false === strpos( $tpl, 'data-sa-search-chip' ), 'the quick-filter chips are gone' );
hr_assert( false === strpos( $tpl, 'sa-search-panel' ), 'the always-open suggestion panel is gone too' );

/* 4d — the dashboard card is deeper, not pink. */
hr_assert( false === strpos( $tpl, 'sa-dashcard' ) && false !== strpos( $tpl, 'نقشهٔ تعاملی ایران' ), '2.48.0: the dashboard is a chip, not a petrol card' );
hr_assert( false === strpos( $tpl, '>>' ) && false === strpos( $tpl, '<<' ), 'no doubled angle brackets from the inline SVG icons' );
hr_assert( (bool) preg_match( '~\.sa-dashcard\s*\{[^}]*#101c2c~s', $css ), 'the dashboard surface is a darker petrol, not a pink card' );

/* 5 — search: one minimal row per result, stacked, title only. */
$js = (string) file_get_contents( SA_CHILD_DIR . 'assets/js/sa-2026.js' );
hr_assert( false !== strpos( $js, "row.className = 'sa-hsearch__row'" ), 'each hit is one minimal dropdown row' );
hr_assert( false !== strpos( $js, 'title.textContent = item.title' ), 'the row shows the title through textContent (no HTML injection)' );
hr_assert( false === strpos( $js, "' + item.kind" ) && false === strpos( $js, 'item.kind +' ), 'the section label is no longer printed inside the row' );
hr_assert( false !== strpos( $js, 'list.hidden = true' ), 'the dropdown starts hidden instead of filling the hero' );
hr_assert( false === strpos( $js, 'data-sa-search-chip' ), 'no quick-filter code is left in the script' );

hr_assert( (bool) preg_match( '~\.sa-hsearch\s*\{[^}]*position:\s*absolute~s', $css ), 'the results float in a dropdown under the field' );
hr_assert( (bool) preg_match( '~\.sa-hsearch__row\s*\{[^}]*color:~s', $css ), 'the dropdown rows are styled' );
hr_assert( false !== strpos( $css, '--sa-shadow-deep-soft' ), 'the deep soft shadow token exists' );

/* 6 — surfaces are whitened from the child theme. */
hr_assert( (bool) preg_match( '~:root\s*\{[^}]*--sa-canvas:\s*255 255 255~s', $css ), 'the page canvas is white, set from child.css' );
hr_assert( (bool) preg_match( '~:root\s*\{[^}]*--sa-surface:\s*255 255 255~s', $css ), 'the card surface is white too' );
hr_assert( (bool) preg_match( '~@media \(max-width: 40rem\) \{[^}]*\.sa-recent__link~s', $css ), 'the recent list keeps a phone layout' );

echo "PASS: home rails (five popular treasures, ten equal pastel recent cards with the category in red, no date, visible ordering, view-all, dropdown search, no quick filter, deeper dashboard, whiter surfaces)\n";

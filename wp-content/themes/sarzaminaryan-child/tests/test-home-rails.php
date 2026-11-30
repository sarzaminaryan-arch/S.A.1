<?php
/**
 * Standalone regression test: ریل‌های صفحهٔ اول (v2.31.0).
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-home-rails.php
 *
 * Owner order:
 *   1. «محبوب‌ترین گنجینه‌های دیدنی ایران» replaces the featured-provinces rail
 *      and shows exactly five items;
 *   2. «مقالات اخیر» = ten items, title only (no image), stacked in one column;
 *   3. «دیدن همهٔ مقالات» sits under that list and the ordering is visible
 *      (newest update first, stated in the UI);
 *   4. popularity is NOT an invented statistic: the order comes from the
 *      editorial list in data/attractions.php and only published posts render;
 *   5. the encyclopedia search renders one minimal, title-only row per result,
 *      in white cards with a deep shadow, stacked (not a two-column grid);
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

/* 1 — five popular treasures, in the editorial order. */
$popular = sa_home_popular_treasures( 5 );
hr_assert( 5 === count( $popular ), 'exactly five popular treasures are returned' );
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

/* 4 — the template: five-card rail, title-only list, view-all link after it. */
$tpl = (string) file_get_contents( SA_CHILD_DIR . 'front-page.php' );
hr_assert( false !== strpos( $tpl, 'محبوب‌ترین گنجینه‌های دیدنی ایران' ), 'the rail is titled «محبوب‌ترین گنجینه‌های دیدنی ایران»' );
hr_assert( false === strpos( $tpl, 'استان‌های شاخص برای شروع کاوش' ), 'the featured-provinces title is gone' );
hr_assert( false !== strpos( $tpl, 'sa_home_popular_treasures( 5 )' ), 'the home page asks for five treasures' );
hr_assert( false !== strpos( $tpl, 'sa_home_recent_articles( 10 )' ), 'the home page asks for ten recent articles' );

$latest_start = strpos( $tpl, 'id="latest-section"' );
$recent_pos   = strpos( $tpl, 'class="sa-recent"' );
$viewall_pos  = strpos( $tpl, 'دیدن همهٔ مقالات' );
hr_assert( false !== $recent_pos && false !== $viewall_pos && $recent_pos < $viewall_pos, 'the view-all link sits under the list' );
hr_assert( $latest_start < $recent_pos, 'the recent rail renders inside its own section' );
hr_assert( false === strpos( substr( $tpl, $recent_pos, 1200 ), '<img' ), 'the recent rail renders no image at all' );
hr_assert( false !== strpos( $tpl, 'ترتیب: تازه‌ترین به‌روزرسانی اول' ), 'the ordering is stated in the UI' );

/* 5 — search: one minimal row per result, stacked, title only. */
$js = (string) file_get_contents( SA_CHILD_DIR . 'assets/js/sa-2026.js' );
hr_assert( false !== strpos( $js, "row.className = 'sa-search-result'" ), 'each result is a minimal row' );
hr_assert( false !== strpos( $js, "title.textContent = item.title" ), 'the row shows the title through textContent (no HTML injection)' );
hr_assert( false === strpos( $js, "' + item.kind" ) && false === strpos( $js, 'item.kind +' ), 'the section label is no longer printed inside the row' );
hr_assert( false !== strpos( $js, "results.appendChild(row)" ), 'rows are appended one by one' );

$css = (string) file_get_contents( SA_CHILD_DIR . 'assets/css/child.css' );
hr_assert( (bool) preg_match( '~\.sa-search-results\s*\{[^}]*grid-template-columns:\s*1fr~s', $css ), 'results are stacked in one column' );
hr_assert( (bool) preg_match( '~\.sa-search-result\s*\{[^}]*background:\s*#fff~s', $css ), 'each result is a white card' );
hr_assert( false !== strpos( $css, '--sa-shadow-deep-soft' ), 'the deep soft shadow token exists' );

/* 6 — surfaces are whitened from the child theme. */
hr_assert( (bool) preg_match( '~:root\s*\{[^}]*--sa-canvas:\s*255 255 255~s', $css ), 'the page canvas is white, set from child.css' );
hr_assert( (bool) preg_match( '~:root\s*\{[^}]*--sa-surface:\s*255 255 255~s', $css ), 'the card surface is white too' );
hr_assert( (bool) preg_match( '~@media \(max-width: 40rem\) \{[^}]*\.sa-recent__link~s', $css ), 'the recent list keeps a phone layout' );

echo "PASS: home rails (five popular treasures from the editorial order, ten title-only recent articles, visible ordering, view-all, minimal stacked search, whiter surfaces)\n";

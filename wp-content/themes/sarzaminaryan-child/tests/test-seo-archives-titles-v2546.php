<?php
/**
 * Standalone regression guard for v2.55.46 (دستور مالک ۲۰۲۶-۱۲-۳۱):
 *
 *  1. آرشیو دسته/برچسب/تاریخ/نویسنده با noindex بسته می‌شود و فقط صفحه‌های اصلی index می‌مانند.
 *  2. نقشهٔ سایت فقط آرشیوهای CPT را نشان می‌دهد (زیرنقشهٔ category حذف؛ از v2.55.47 attraction_type هم حذف).
 *  3. سقف الگوی عنوان ۶۰ نویسه است و نام سایت از عنوان شهرستان/استان حذف شده است.
 *  4. نقشهٔ ۱۲ عنوان دست‌نویس برای بلندترین عنوان‌های خزش ۲۰۲۶-۱۲-۳۰ وجود دارد.
 *  5. رژیم دارایی‌ها: sa-table-fit.js شرطی شد و CSS کتابخانهٔ بلوک گسترده‌تر حذف می‌شود.
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-seo-archives-titles-v2546.php
 *
 * @package Sarzaminaryan_Child
 */

declare(strict_types=1);

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}
if ( ! defined( 'OBJECT' ) ) {
	define( 'OBJECT', 'OBJECT' );
}
if ( ! defined( 'SA_CHILD_URI' ) ) {
	define( 'SA_CHILD_URI', 'https://sarzaminaryan.ir/wp-content/themes/sarzaminaryan-child/' );
}
if ( ! defined( 'SA_CHILD_VERSION' ) ) {
	define( 'SA_CHILD_VERSION', '2.55.46' );
}

$GLOBALS['sa_v2557_failures'] = 0;
$GLOBALS['sa_v2557_posts']    = array();
$GLOBALS['sa_v2557_thumbs']   = array();
$GLOBALS['sa_v2557_cards']    = array();
$GLOBALS['sa_v2557_noindex']  = array();
$GLOBALS['sa_v2557_filters']  = array();
$GLOBALS['sa_v2557_queried']  = null;

function sa_v2557_assert( bool $cond, string $msg ): void {
	if ( ! $cond ) {
		++$GLOBALS['sa_v2557_failures'];
		fwrite( STDERR, "FAIL: {$msg}\n" );
	}
}

/* ---- Minimal WP stubs ---- */
function add_filter( $hook, $cb, $p = 10, $a = 1 ) {
	$GLOBALS['sa_v2557_filters'][ $hook ][] = $cb;
	return true;
}
function add_action( $hook, $cb = null, $p = 10, $a = 1 ) {
	if ( null !== $cb ) {
		$GLOBALS['sa_v2557_filters'][ $hook ][] = $cb;
	}
	return true;
}
function apply_filters( $tag, $value ) {
	return $value;
}
function home_url( $path = '' ) {
	return 'https://sarzaminaryan.ir' . $path;
}
function get_bloginfo( $show = '' ) {
	return 'سرزمین آریان';
}
function get_theme_mod( $k, $d = false ) {
	return $d ? $d : '';
}
function wp_strip_all_tags( $s ) {
	return trim( strip_tags( (string) $s ) );
}
function strip_shortcodes( $s ) {
	return (string) $s;
}
function is_admin() {
	return false;
}
function is_feed() {
	return false;
}
function is_404() {
	return false;
}
function is_front_page() {
	return false;
}
function sa_v2546_flag( $key ) {
	return ! empty( $GLOBALS['sa_v2546_ctx'][ $key ] );
}
function is_category( $arg = '' ) {
	return sa_v2546_flag( 'category' );
}
function is_tag( $arg = '' ) {
	return sa_v2546_flag( 'tag' );
}
function is_date() {
	return sa_v2546_flag( 'date' );
}
function is_search() {
	return false;
}
function is_attachment() {
	return false;
}
function is_paged() {
	return false;
}
function is_post_type_archive( $type = '' ) {
	return false;
}
function is_tax( $tax = '' ) {
	return false;
}
function get_query_var( $key ) {
	return '';
}
function is_author( $arg = '' ) {
	return sa_v2546_flag( 'author' );
}
function is_singular( $type = '' ) {
	$p = $GLOBALS['sa_v2557_queried'];
	if ( ! $p ) {
		return false;
	}
	return '' === $type ? true : ( $p->post_type === $type );
}
function get_queried_object() {
	return $GLOBALS['sa_v2557_queried'];
}
function get_queried_object_id() {
	return $GLOBALS['sa_v2557_queried'] ? (int) $GLOBALS['sa_v2557_queried']->ID : 0;
}
function has_post_thumbnail( $id ) {
	return ! empty( $GLOBALS['sa_v2557_thumbs'][ (int) $id ] );
}
function get_post_thumbnail_id( $id ) {
	return has_post_thumbnail( $id ) ? 9000 + (int) $id : 0;
}
function wp_get_attachment_image_src( $att_id, $size = 'full' ) {
	$pid = (int) $att_id - 9000;
	if ( empty( $GLOBALS['sa_v2557_thumbs'][ $pid ] ) ) {
		return false;
	}
	if ( 'sa-attraction-id' === $size ) {
		return array( "https://sarzaminaryan.ir/img/{$pid}-4x3.webp", 1200, 900, true );
	}
	if ( 'sa-square' === $size ) {
		return array( "https://sarzaminaryan.ir/img/{$pid}-1x1.webp", 1200, 1200, true );
	}
	return array( "https://sarzaminaryan.ir/img/{$pid}-hero.webp", 1200, 675, true );
}
function sa_og_card_url( $id ) {
	return $GLOBALS['sa_v2557_cards'][ (int) $id ] ?? '';
}
function sa_get_coords( $id ) {
	return array( 28.9234, 50.8203 );
}
function sa_get_parent( $id, $type ) {
	return null;
}
function sa_get_children( $id, $type ) {
	return array();
}
function sa_summary( $id, $words = 40 ) {
	return 'خلاصهٔ معرفی استان هرمزگان و بوشهر با نقشه و دیدنی‌ها.';
}
function sa_is_entity( $post ) {
	return is_object( $post ) && in_array( $post->post_type, array( 'province', 'city', 'attraction' ), true );
}
function get_permalink( $post ) {
	$id = is_object( $post ) ? (int) $post->ID : (int) $post;
	$p  = $GLOBALS['sa_v2557_posts'][ $id ] ?? null;
	return $p ? 'https://sarzaminaryan.ir/' . $p->post_type . '/' . $p->post_name . '/' : 'https://sarzaminaryan.ir/';
}
function get_the_title( $post ) {
	$id = is_object( $post ) ? (int) $post->ID : (int) $post;
	$p  = $GLOBALS['sa_v2557_posts'][ $id ] ?? null;
	return $p ? $p->post_title : '';
}
function sa_province_name_for_post( $post, $prefix = false ) {
	$t = trim( (string) preg_replace( '~^استان[\s\x{200C}]+~u', '', get_the_title( $post ) ) );
	return $prefix ? 'استان ' . $t : $t;
}
function get_the_date( $fmt, $post = null ) {
	return '2026-10-01T10:00:00+00:00';
}
function get_the_modified_date( $fmt, $post = null ) {
	return 'Y-m-d' === $fmt ? '2026-12-20' : '2026-12-20T12:00:00+00:00';
}
function get_post_meta( $id, $key, $single = false ) {
	return '';
}
function get_posts( $args ) {
	$pt = $args['post_type'] ?? '';
	if ( ( $args['meta_key'] ?? '' ) === 'sa_noindex' && ( $args['meta_value'] ?? '' ) === '1' ) {
		return $GLOBALS['sa_v2557_noindex'][ $pt ] ?? array();
	}
	return array();
}
function wp_json_encode( $data, $flags = 0 ) {
	return json_encode( $data, $flags );
}

$theme_dir = dirname( __DIR__ );

$theme_dir = dirname( __DIR__ );
require_once $theme_dir . '/inc/seo.php';

/* ---- helpers ---- */
$GLOBALS['sa_v2546_failures'] = 0;
function sa_v2546_assert( bool $cond, string $msg ): void {
	if ( ! $cond ) {
		++$GLOBALS['sa_v2546_failures'];
		fwrite( STDERR, "FAIL: {$msg}\n" );
	}
}

/* ---- 1. secondary archives ---- */
$GLOBALS['sa_v2546_ctx'] = array( 'category' => false, 'tag' => false, 'date' => false, 'author' => false );
sa_v2546_assert( false === sa_seo_is_secondary_archive(), 'a normal singular/archive view is not a secondary archive' );
foreach ( array_keys( $GLOBALS['sa_v2546_ctx'] ) as $kind ) {
	$GLOBALS['sa_v2546_ctx'] = array( 'category' => false, 'tag' => false, 'date' => false, 'author' => false );
	$GLOBALS['sa_v2546_ctx'][ $kind ] = true;
	sa_v2546_assert( true === sa_seo_is_secondary_archive(), "{$kind} archive is a secondary archive" );
	$robots = sa_seo_robots( array() );
	sa_v2546_assert( ! empty( $robots['noindex'] ) && ! empty( $robots['follow'] ), "{$kind} archive is noindex,follow" );
}

$GLOBALS['sa_v2546_ctx'] = array( 'category' => false, 'tag' => false, 'date' => false, 'author' => false );
$robots = sa_seo_robots( array() );
sa_v2546_assert( ! empty( $robots['index'] ) && ! empty( $robots['follow'] ), 'a main view stays index,follow' );

/* ---- 2. sitemap shows main types only ---- */
sa_v2546_assert( true === sa_seo_is_noindex_taxonomy( 'category' ), 'category is a noindex taxonomy' );
sa_v2546_assert( true === sa_seo_is_noindex_taxonomy( 'post_tag' ), 'post_tag is a noindex taxonomy' );
// v2.55.47 (دستور مالک ۲۰۲۷-۰۱-۰۱) — attraction_type هم از ایندکس بیرون رفت؛
// آرشیوهای «جنگلی/روستایی/زمستان» همان چیزی بودند که مالک در گوگل دید.
sa_v2546_assert( true === sa_seo_is_noindex_taxonomy( 'attraction_type' ), 'attraction_type is a noindex taxonomy since 2.55.47' );

$tax_filter = null;
foreach ( (array) ( $GLOBALS['sa_v2557_filters']['wp_sitemaps_taxonomies'] ?? array() ) as $cb ) {
	if ( is_callable( $cb ) ) {
		$tax_filter = $cb;
	}
}
sa_v2546_assert( null !== $tax_filter, 'wp_sitemaps_taxonomies filter is registered' );
if ( $tax_filter ) {
	$out = $tax_filter( array( 'category' => 'object', 'post_tag' => 'object', 'attraction_type' => 'object' ) );
	sa_v2546_assert( ! isset( $out['category'] ), 'category sub-sitemap is removed' );
	sa_v2546_assert( ! isset( $out['post_tag'] ), 'tag sub-sitemap is removed' );
	sa_v2546_assert( ! isset( $out['attraction_type'] ), 'attraction_type sub-sitemap is removed since 2.55.47' );
}

/* ---- 3. title limit, trimming and brand-free city/province titles ---- */
sa_v2546_assert( 60 === sa_seo_title_limit(), 'title limit is 60 characters' );

$long = 'پل ورسک در مسیر فیروزکوه؛ راهنمای تاریخچه مهندسی، موقعیت دقیق و بهترین نقطه عکاسی';
$trimmed = sa_seo_trim_title( $long );
sa_v2546_assert( mb_strlen( $trimmed, 'UTF-8' ) <= 60, "long title is trimmed to <= 60 chars: {$trimmed}" );
sa_v2546_assert( ! preg_match( '~[\s،؛|\\-–—]$~u', $trimmed ), "trimmed title has no dangling separator: {$trimmed}" );
sa_v2546_assert( 'کوتاه' === sa_seo_trim_title( 'کوتاه' ), 'short titles are untouched' );

$t_city = sa_seo_city_title( 'آران و بیدگل', 'اصفهان', 'سرزمین آریان' );
sa_v2546_assert( mb_strlen( $t_city, 'UTF-8' ) <= 60, "long county title <= 60 chars: {$t_city}" );
sa_v2546_assert( false === mb_strpos( $t_city, 'سرزمین آریان' ), "county title carries no brand: {$t_city}" );
sa_v2546_assert( false !== mb_strpos( $t_city, 'کجاست؟' ), "county title keeps the کجاست؟ intent: {$t_city}" );

$t_prov = sa_seo_province_title( 'چهارمحال و بختیاری', 'سرزمین آریان' );
sa_v2546_assert( mb_strlen( $t_prov, 'UTF-8' ) <= 60, "long province title <= 60 chars: {$t_prov}" );
sa_v2546_assert( false === mb_strpos( $t_prov, 'سرزمین آریان' ), "province title carries no brand: {$t_prov}" );

/* ---- 4. twelve curated overrides ---- */
$overrides = sa_seo_title_overrides();
sa_v2546_assert( 12 === count( $overrides ), 'twelve curated title overrides exist' );
$expected = array( 'veresk-bridge', 'tangeh-vashi', 'varamin-jameh-mosque', 'afjeh-carrot-plain', 'tabiat-bridge', 'chitgar-lake', 'abali-ski-resort', 'joughin-mound-shahriari', 'azadi-tower', 'tehran-grand-bazaar', 'darband-darakeh', 'tar-havir-lakes' );
foreach ( $expected as $slug ) {
	sa_v2546_assert( isset( $overrides[ $slug ] ), "override exists for {$slug}" );
	if ( isset( $overrides[ $slug ] ) ) {
		sa_v2546_assert( mb_strlen( $overrides[ $slug ], 'UTF-8' ) <= 60, "override for {$slug} is <= 60 chars" );
		sa_v2546_assert( false === mb_strpos( $overrides[ $slug ], 'سرزمین آریان' ), "override for {$slug} carries no brand" );
	}
}

/* ---- 5. asset diet guards ---- */
$functions_src = (string) file_get_contents( $theme_dir . '/functions.php' );
sa_v2546_assert( false !== strpos( $functions_src, 'function sa_table_fit_needed()' ), 'functions.php defines sa_table_fit_needed()' );
sa_v2546_assert( false !== strpos( $functions_src, 'if ( sa_table_fit_needed() ) {' ), 'sa-table-fit.js is enqueued only when tables can appear' );

$perf_src = (string) file_get_contents( $theme_dir . '/inc/performance.php' );
sa_v2546_assert( false !== strpos( $perf_src, 'function sa_perf_blocks_needed()' ), 'performance.php defines sa_perf_blocks_needed()' );

$seo_src = (string) file_get_contents( $theme_dir . '/inc/seo.php' );
sa_v2546_assert( false !== strpos( $seo_src, 'function sa_seo_ranking_hook_uncached(' ), 'inc/seo.php keeps the uncached ranking hook' );
sa_v2546_assert( false !== strpos( $seo_src, 'set_transient( $cache_key' ), 'ranking hook result is cached in a transient (TTFB)' );
// v2.55.47 — همان unset حالا attraction_type و ostan را هم در همان خط برمی‌دارد.
$seo_src = (string) file_get_contents( $theme_dir . '/inc/seo.php' );
sa_v2546_assert( false !== strpos( $seo_src, "unset( \$taxonomies['category']" ), 'category sub-sitemap is removed in inc/seo.php' );

if ( $GLOBALS['sa_v2546_failures'] > 0 ) {
	fwrite( STDERR, "FAILED {$GLOBALS['sa_v2546_failures']} assertions.\n" );
	exit( 1 );
}

echo "PASS: v2.55.46 archives, sitemap types, 60-char titles and asset diet (all assertions passed)\n";

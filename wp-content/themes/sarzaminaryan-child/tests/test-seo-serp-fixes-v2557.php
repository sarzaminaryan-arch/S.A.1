<?php
/**
 * Standalone regression guard for v2.55.7 mobile SERP & technical SEO fixes:
 *
 *  1. TOC carries `data-nosnippet` (prevents Tabriz-style snippet pollution).
 *  2. WebSite schema emits Persian brand name + `alternateName` for Google Site Names.
 *  3. `sa_brand_filter_blogname()` normalizes raw domain `sarzaminaryan.ir` to `سرزمین آریان`.
 *  4. `sa_schema_image()` falls back to unique 1200×630 `sa_og_card_url()` when no real photo exists.
 *  5. `sa_schema_entity()` emits `thumbnailUrl` and `province` emits `dateModified`.
 *  6. `sa_schema_output()` emits linked `WebPage` with `primaryImageOfPage` & `thumbnailUrl` for entities.
 *  7. `sa_seo_province_title()` builds ≤ 72 char «کجاست؟» titles with `|` and brand intact.
 *  8. `sa_seo_sitemap_exclude_noindex()` excludes manual `sa_noindex=1` across all non-page post types.
 *  9. `inc/seo.php` emits `og:image:type` for WebP/JPEG/PNG featured images.
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-seo-serp-fixes-v2557.php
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
	define( 'SA_CHILD_VERSION', '2.55.7' );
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
require_once $theme_dir . '/inc/seo.php';
require_once $theme_dir . '/inc/schema.php';

/* ---- Fixtures ---- */
$prov_hormozgan = (object) array(
	'ID'         => 11,
	'post_type'  => 'province',
	'post_name'  => 'hormozgan',
	'post_title' => 'استان هرمزگان',
);
$city_tabriz = (object) array(
	'ID'         => 22,
	'post_type'  => 'city',
	'post_name'  => 'tabriz',
	'post_title' => 'شهرستان تبریز',
);
$GLOBALS['sa_v2557_posts'][11] = $prov_hormozgan;
$GLOBALS['sa_v2557_posts'][22] = $city_tabriz;

/* ---- 1. TOC data-nosnippet ---- */
$toc_src = (string) file_get_contents( $theme_dir . '/inc/toc.php' );
sa_v2557_assert(
	false !== strpos( $toc_src, 'aria-labelledby="sa-toc-title" data-nosnippet>' ),
	'inc/toc.php adds data-nosnippet to <nav class="sa-toc">'
);

/* ---- 2. WebSite schema Site Name ---- */
$ws = sa_schema_website();
sa_v2557_assert( 'سرزمین آریان' === $ws['name'], 'WebSite schema name is Persian brand' );
sa_v2557_assert(
	isset( $ws['alternateName'] ) && is_array( $ws['alternateName'] )
		&& in_array( 'Sarzamin Aryan', $ws['alternateName'], true )
		&& in_array( 'sarzaminaryan.ir', $ws['alternateName'], true ),
	'WebSite schema includes alternateName array'
);

/* ---- 3. Brand filter normalizes raw domain ---- */
sa_v2557_assert( 'سرزمین آریان' === sa_brand_filter_blogname( 'sarzaminaryan.ir' ), 'normalizes raw domain' );
sa_v2557_assert( 'سرزمین آریان' === sa_brand_filter_blogname( 'www.SARZAMINARYAN.IR' ), 'normalizes www uppercase domain' );
sa_v2557_assert( 'سرزمین آریان' === sa_brand_filter_blogname( 'سرزمین آریایی‌ها' ), 'still normalizes old brand variant' );

/* ---- 4. ImageObject fallback to OG card ---- */
$GLOBALS['sa_v2557_cards'][22] = 'https://sarzaminaryan.ir/wp-content/uploads/sa-og/city-22.jpg';
$img_fallback                  = sa_schema_image( 22 );
sa_v2557_assert(
	is_array( $img_fallback )
		&& 'ImageObject' === ( $img_fallback['@type'] ?? '' )
		&& 1200 === ( $img_fallback['width'] ?? 0 )
		&& 630 === ( $img_fallback['height'] ?? 0 )
		&& 'https://sarzaminaryan.ir/wp-content/uploads/sa-og/city-22.jpg' === ( $img_fallback['url'] ?? '' ),
	'sa_schema_image falls back to unique 1200×630 OG card'
);

/* ---- 5. Entity thumbnailUrl + province dateModified ---- */
$GLOBALS['sa_v2557_thumbs'][11] = true;
$prov_entity                    = sa_schema_entity( $prov_hormozgan );
sa_v2557_assert(
	'https://sarzaminaryan.ir/img/11-hero.webp' === ( $prov_entity['thumbnailUrl'] ?? '' ),
	'province entity includes thumbnailUrl pointing to hero cover'
);
sa_v2557_assert(
	'2026-12-20T12:00:00+00:00' === ( $prov_entity['dateModified'] ?? '' ),
	'province entity includes dateModified'
);

/* ---- 6. Linked WebPage with primaryImageOfPage on entity pages ---- */
$GLOBALS['sa_v2557_queried'] = $prov_hormozgan;
ob_start();
sa_schema_output();
$jsonld_html = (string) ob_get_clean();
sa_v2557_assert( preg_match( '~<script type="application/ld\+json">(.*?)</script>~s', $jsonld_html, $m ) === 1, 'schema output renders JSON-LD' );
$decoded = json_decode( $m[1], true );
$wp_node = null;
foreach ( ( $decoded['@graph'] ?? array() ) as $n ) {
	if ( 'WebPage' === ( $n['@type'] ?? '' ) ) {
		$wp_node = $n;
		break;
	}
}
sa_v2557_assert( null !== $wp_node, 'entity page @graph emits a linked WebPage node' );
sa_v2557_assert( 'https://sarzaminaryan.ir/province/hormozgan/#place' === ( $wp_node['mainEntity']['@id'] ?? '' ), 'WebPage links mainEntity to #place' );
sa_v2557_assert( 'https://sarzaminaryan.ir/img/11-hero.webp' === ( $wp_node['primaryImageOfPage']['url'] ?? '' ), 'WebPage declares primaryImageOfPage' );
sa_v2557_assert( 'https://sarzaminaryan.ir/img/11-hero.webp' === ( $wp_node['thumbnailUrl'] ?? '' ), 'WebPage declares thumbnailUrl' );

/* ---- 7. Province «کجاست؟» title template ---- */
$t_h = sa_seo_province_title( 'هرمزگان' );
sa_v2557_assert( 'استان هرمزگان کجاست؟ نقشه، شهرستان‌ها و جاهای دیدنی' === $t_h, "hormozgan title (got: {$t_h})" );
/* v2.55.46 (دستور مالک ۲۰۲۶-۱۲-۳۱): سقف ۶۰ نویسه و حذف نام سایت از عنوان استان. */
sa_v2557_assert( mb_strlen( $t_h, 'UTF-8' ) <= 60, 'hormozgan title <= 60 chars' );
sa_v2557_assert( false === mb_strpos( $t_h, 'سرزمین آریان' ), 'hormozgan title carries no brand' );
$t_b = sa_seo_province_title( 'استان بوشهر' );
sa_v2557_assert( false === mb_strpos( $t_b, 'استان استان' ), 'no duplicate استان prefix' );
sa_v2557_assert( false !== mb_strpos( $t_b, 'کجاست؟' ) && false === mb_strpos( $t_b, ' | سرزمین آریان' ), 'bushehr title keeps کجاست؟ and drops the brand (v2.55.46)' );
foreach ( array( 'چهارمحال و بختیاری', 'سیستان و بلوچستان', 'کهگیلویه و بویراحمد', 'آذربایجان غربی', 'خراسان شمالی' ) as $long_p ) {
	$tl = sa_seo_province_title( $long_p );
	sa_v2557_assert( mb_strlen( $tl, 'UTF-8' ) <= 60, "long province <= 60 chars ({$long_p}): {$tl}" );
	sa_v2557_assert( false !== mb_strpos( $tl, 'کجاست؟' ) && false === mb_strpos( $tl, ' | سرزمین آریان' ), "long province keeps کجاست؟ without brand ({$long_p})" );
}

/* ---- 8. Global sa_noindex sitemap exclusion ---- */
$GLOBALS['sa_v2557_noindex']['attraction'] = array( 301, 302 );
$GLOBALS['sa_v2557_noindex']['post']       = array( 401 );
$args_attr                                 = sa_seo_sitemap_exclude_noindex( array( 'post__not_in' => array( 301, 999 ) ), 'attraction' );
sa_v2557_assert( array( 301, 999, 302 ) === $args_attr['post__not_in'], 'attraction sitemap excludes sa_noindex=1 without duplicates' );
$args_post = sa_seo_sitemap_exclude_noindex( array(), 'post' );
sa_v2557_assert( array( 401 ) === $args_post['post__not_in'], 'post sitemap excludes sa_noindex=1' );
sa_v2557_assert( in_array( 'sa_seo_sitemap_exclude_noindex', $GLOBALS['sa_v2557_filters']['wp_sitemaps_posts_query_args'] ?? array(), true ), 'filter registered on wp_sitemaps_posts_query_args' );

/* ---- 9. og:image:type emitted for WebP/JPEG/PNG ---- */
$seo_src = (string) file_get_contents( $theme_dir . '/inc/seo.php' );
sa_v2557_assert( false !== strpos( $seo_src, "'webp' => 'image/webp'" ), 'inc/seo.php maps webp to og:image:type image/webp' );

if ( $GLOBALS['sa_v2557_failures'] > 0 ) {
	fwrite( STDERR, "FAILED {$GLOBALS['sa_v2557_failures']} assertions.\n" );
	exit( 1 );
}

echo "PASS: v2.55.7 mobile SERP & technical SEO fixes (all assertions passed)\n";

<?php
/**
 * Standalone regression guard for v2.55.47 (دستور مالک ۲۰۲۷-۰۱-۰۱):
 *
 *  1. هویت سایت در گوگل: گرهٔ `WebSite` نام برند + جایگزین فارسی «رتبه‌بندی شهرهای ایران»
 *     + دامنهٔ کوچک‌نویس را به ترتیب دارد و معرفی یک‌خطی از یک منبع می‌آید.
 *  2. نام سایت تک‌منبع است: عنوان هاب راهنما برند رسمی می‌گیرد، نه عنوان وردپرس.
 *  3. توضیح صفحهٔ نخست از فاصلهٔ دوتایی متن دست‌مالک تمیز می‌شود.
 *  4. آرشیو همهٔ تاکسونومی‌ها (attraction_type، season، …) noindex است و از نقشهٔ سایت حذف می‌شود.
 *  5. صفحهٔ ۴۰۴ به هاب‌های واقعی (رتبه‌بندی، ترین‌ها، ورزش) پیوند می‌دهد.
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-seo-site-identity-v2547.php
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
	define( 'SA_CHILD_VERSION', '2.55.47' );
}

$GLOBALS['sa_v2547_failures'] = 0;
$GLOBALS['sa_v2547_filters']  = array();
$GLOBALS['sa_v2547_ctx']      = array( 'front' => false, 'tax' => false, 'taxonomy' => '' );
$GLOBALS['sa_v2547_mods']     = array();
$GLOBALS['sa_v2547_term']     = null;

function sa_v2547_assert( bool $cond, string $msg ): void {
	if ( ! $cond ) {
		++$GLOBALS['sa_v2547_failures'];
		fwrite( STDERR, "FAIL: {$msg}\n" );
	}
}

/* ---- Minimal WP stubs ---- */
function add_filter( $hook, $cb, $p = 10, $a = 1 ) {
	$GLOBALS['sa_v2547_filters'][ $hook ][] = $cb;
	return true;
}
function add_action( $hook, $cb = null, $p = 10, $a = 1 ) {
	if ( null !== $cb ) {
		$GLOBALS['sa_v2547_filters'][ $hook ][] = $cb;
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
	// عنوان کهنهٔ تنظیمات وردپرس؛ هیچ عنوانی نباید از آن استفاده کند.
	return 'سرزمین ایرانی ها';
}
function get_theme_mod( $k, $d = false ) {
	return array_key_exists( $k, $GLOBALS['sa_v2547_mods'] ) ? $GLOBALS['sa_v2547_mods'][ $k ] : $d;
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
function is_search() {
	return false;
}
function is_attachment() {
	return false;
}
function is_paged() {
	return false;
}
function is_front_page() {
	return ! empty( $GLOBALS['sa_v2547_ctx']['front'] );
}
function is_category( $arg = '' ) {
	return false;
}
function is_tag( $arg = '' ) {
	return false;
}
function is_date() {
	return false;
}
function is_author( $arg = '' ) {
	return false;
}
function is_post_type_archive( $type = '' ) {
	return false;
}
function is_tax( $tax = '' ) {
	return ! empty( $GLOBALS['sa_v2547_ctx']['tax'] );
}
function is_singular( $type = '' ) {
	return false;
}
function get_query_var( $key ) {
	return '';
}
function get_queried_object() {
	return $GLOBALS['sa_v2547_term'];
}
function get_queried_object_id() {
	return 0;
}
function get_post_meta( $id, $key, $single = false ) {
	return '';
}
function get_posts( $args ) {
	return array();
}
function wp_json_encode( $data, $flags = 0 ) {
	return json_encode( $data, $flags );
}
function esc_html( $s ) {
	return htmlspecialchars( (string) $s, ENT_QUOTES, 'UTF-8' );
}
function esc_attr( $s ) {
	return htmlspecialchars( (string) $s, ENT_QUOTES, 'UTF-8' );
}
function esc_url( $s ) {
	return (string) $s;
}

$theme_dir = dirname( __DIR__ );

require_once $theme_dir . '/inc/seo.php';
require_once $theme_dir . '/inc/schema.php';

/* ---- 1. WebSite node carries the preferred Persian name + fallbacks ---- */
$site = sa_schema_website();
sa_v2547_assert( isset( $site['name'] ) && 'سرزمین آریان' === $site['name'], 'WebSite name is the Persian brand' );
sa_v2547_assert( is_array( $site['alternateName'] ?? null ), 'WebSite alternateName is an ordered list' );
$alternates = array_values( (array) ( $site['alternateName'] ?? array() ) );
sa_v2547_assert( 'رتبه‌بندی شهرهای ایران' === ( $alternates[0] ?? '' ), 'Persian short identity is the first alternateName' );
sa_v2547_assert( 'sarzaminaryan.ir' === ( $alternates[ count( $alternates ) - 1 ] ?? '' ), 'lowercase domain is the last alternateName' );
sa_v2547_assert( 'https://sarzaminaryan.ir/' === ( $site['url'] ?? '' ), 'WebSite url is the canonical home page' );
sa_v2547_assert( false === strpos( (string) ( $site['name'] ?? '' ), 'ایرانی ها' ), 'the stale WordPress site title never becomes the site name' );
sa_v2547_assert( '' !== (string) ( $site['description'] ?? '' ), 'WebSite carries a one-line identity description' );

$org = sa_schema_organization();
sa_v2547_assert( in_array( 'رتبه‌بندی شهرهای ایران', (array) $org['alternateName'], true ), 'Organization shares the Persian alternate name' );

$identity = sa_site_identity_description();
sa_v2547_assert( false !== strpos( $identity, 'سرزمین آریان' ), 'identity line starts from the brand' );
sa_v2547_assert( false !== strpos( $identity, 'رتبه‌بندی و مقایسهٔ شهرهای ایران' ), 'identity line carries the owner tagline' );

/* ---- 2. single-source brand in the guide hub title ---- */
$guide_source = (string) file_get_contents( $theme_dir . '/inc/guide-hub.php' );
sa_v2547_assert( false === strpos( $guide_source, "' | ' . get_bloginfo( 'name' )" ), 'guide hub title no longer appends the WordPress site title' );
sa_v2547_assert( false !== strpos( $guide_source, 'sa_brand_name()' ), 'guide hub title uses sa_brand_name()' );

$form_source = (string) file_get_contents( $theme_dir . '/inc/experience-form.php' );
sa_v2547_assert( false !== strpos( $form_source, 'sa_brand_name()' ), 'experience form title uses sa_brand_name()' );

/* ---- 3. front-page description is whitespace-clean ---- */
$GLOBALS['sa_v2547_ctx']['front'] = true;
$GLOBALS['sa_v2547_mods']['sa_home_description'] = 'رتبه بندی  استان‌ها و تمام شهرستان‌های ایران | رتبه شهر خود را بسنجید';
$front_desc = sa_seo_description();
sa_v2547_assert( false === strpos( $front_desc, '  ' ), 'front-page meta description collapses double spaces' );
sa_v2547_assert( false !== strpos( $front_desc, 'رتبه بندی استان‌ها' ), 'front-page meta description keeps the owner wording' );
$GLOBALS['sa_v2547_ctx']['front'] = false;

/* ---- 4. every taxonomy archive is noindex and out of the sitemap ---- */
$GLOBALS['sa_v2547_ctx']['tax']  = true;
$GLOBALS['sa_v2547_term']        = (object) array( 'taxonomy' => 'attraction_type', 'term_id' => 12, 'slug' => 'forest', 'name' => 'جنگلی' );
sa_v2547_assert( true === sa_seo_is_secondary_archive(), 'attraction_type archive is a secondary archive' );
$robots = sa_seo_robots( array() );
sa_v2547_assert( ! empty( $robots['noindex'] ), 'attraction_type archive is noindex' );

$GLOBALS['sa_v2547_term'] = (object) array( 'taxonomy' => 'travel_season', 'term_id' => 13, 'slug' => 'winter', 'name' => 'زمستان' );
sa_v2547_assert( true === sa_seo_is_secondary_archive(), 'season archive is a secondary archive' );

$GLOBALS['sa_v2547_ctx']['tax'] = false;
$GLOBALS['sa_v2547_term']       = null;

sa_v2547_assert( true === sa_seo_is_noindex_taxonomy( 'attraction_type' ), 'attraction_type is a noindex taxonomy' );
sa_v2547_assert( true === sa_seo_is_noindex_taxonomy( 'travel_season' ), 'season is a noindex taxonomy' );
sa_v2547_assert( false === sa_seo_is_noindex_taxonomy( 'some_future_tax' ), 'unknown taxonomies are not blanket-noindexed by name' );

$tax_filter = null;
foreach ( (array) ( $GLOBALS['sa_v2547_filters']['wp_sitemaps_taxonomies'] ?? array() ) as $cb ) {
	if ( is_callable( $cb ) ) {
		$tax_filter = $cb;
	}
}
sa_v2547_assert( null !== $tax_filter, 'wp_sitemaps_taxonomies filter is registered' );
if ( $tax_filter ) {
	$out = $tax_filter(
		array(
			'category'        => 'object',
			'post_tag'        => 'object',
			'attraction_type' => 'object',
			'travel_season'   => 'object',
		)
	);
	sa_v2547_assert( ! isset( $out['attraction_type'] ), 'attraction_type sub-sitemap is removed' );
	sa_v2547_assert( ! isset( $out['travel_season'] ), 'season sub-sitemap is removed' );
	sa_v2547_assert( ! isset( $out['category'] ), 'category sub-sitemap stays removed' );
}

/* ---- 5. the 404 page routes users to the real hubs ---- */
$not_found = (string) file_get_contents( $theme_dir . '/404.php' );
sa_v2547_assert( false !== strpos( $not_found, '/rankings/' ), '404 links the rankings hub' );
sa_v2547_assert( false !== strpos( $not_found, 'sa_tarin_ha_page_url' ), '404 links the notables hub' );
sa_v2547_assert( false !== strpos( $not_found, '/sports/' ), '404 links the sports hub' );

if ( $GLOBALS['sa_v2547_failures'] > 0 ) {
	fwrite( STDERR, "{$GLOBALS['sa_v2547_failures']} assertion(s) failed\n" );
	exit( 1 );
}

echo "PASS: v2.55.47 site identity + taxonomy pruning guard\n";

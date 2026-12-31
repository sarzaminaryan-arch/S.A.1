<?php
/**
 * Standalone test: برگهٔ داشبورد سر جایش می‌ماند + ترتیب و آکاردئون صفحهٔ نخست (2.22.54).
 *
 * The owner reported the cyber dashboard page had «پریده» — /dashboard
 * rendered the article list instead of the dashboard. Root cause class:
 * the page loses its `_wp_page_template` meta (or gets picked as the posts
 * page), so WordPress falls back to a default template. Guards added:
 *  1. sa_dashboard_template_include() always binds template-dashboard.php
 *     to the `dashboard` slug.
 *  2. sa_dashboard_assets() also accepts the slug when the meta is gone.
 *  3. sa_dashboard_page_url() accepts the published `dashboard` slug page.
 *  4. sa_dashboard_repair() re-binds meta + publish state on theme upgrade.
 * Also: the home page now shows the four counters above the top-7 cities
 * block, and that block is an accordion (<details>/<summary>).
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-dashboard-home.php
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}
if ( ! defined( 'SA_CHILD_DIR' ) ) {
	define( 'SA_CHILD_DIR', dirname( __DIR__ ) . '/' );
}
if ( ! defined( 'SA_CHILD_URI' ) ) {
	define( 'SA_CHILD_URI', 'https://example.test/wp-content/themes/sarzaminaryan-child/' );
}
if ( ! defined( 'SA_CHILD_VERSION' ) ) {
	define( 'SA_CHILD_VERSION', '2.22.54' );
}

$GLOBALS['t'] = array(
	'posts'     => array(),
	'meta'      => array(),
	'options'   => array( 'sa_default_pages' => array(), 'page_for_posts' => 0, 'page_on_front' => 0 ),
	'is_page'   => '',
	'enqueued'  => array(),
	'updated'   => array(),
	'page_path' => null,
);

function sa_dh_assert( $condition, $message ) {
	if ( ! $condition ) {
		fwrite( STDERR, "FAIL: {$message}\n" );
		exit( 1 );
	}
}
function add_action() { return true; }
function add_filter() { return true; }
function apply_filters( $tag, $value = null ) { return $value; }
function is_page( $slug = '' ) { return '' !== $slug && $slug === $GLOBALS['t']['is_page']; }
function is_page_template( $tpl = '' ) { return false; }
function locate_template( $names ) { return '/child/template-dashboard.php'; }
function get_posts( $args ) { return array(); }
function get_option( $key, $default = false ) { return isset( $GLOBALS['t']['options'][ $key ] ) ? $GLOBALS['t']['options'][ $key ] : $default; }
function update_option( $key, $value, $autoload = null ) { $GLOBALS['t']['options'][ $key ] = $value; $GLOBALS['t']['updated'][ $key ] = $value; return true; }
function get_post_status( $id ) {
	if ( is_object( $id ) ) {
		$id = $id->ID;
	}
	return isset( $GLOBALS['t']['posts'][ $id ] ) ? $GLOBALS['t']['posts'][ $id ]['status'] : false;
}
function get_post( $id ) {
	if ( is_object( $id ) && isset( $id->ID ) ) {
		return $id;
	}
	if ( ! isset( $GLOBALS['t']['posts'][ $id ] ) ) {
		return null;
	}
	$p               = new stdClass();
	$p->ID           = (int) $id;
	$p->post_type    = $GLOBALS['t']['posts'][ $id ]['type'];
	$p->post_name    = $GLOBALS['t']['posts'][ $id ]['slug'];
	$p->post_status  = $GLOBALS['t']['posts'][ $id ]['status'];
	$p->post_content = isset( $GLOBALS['t']['posts'][ $id ]['content'] ) ? $GLOBALS['t']['posts'][ $id ]['content'] : '';
	$p->post_excerpt = isset( $GLOBALS['t']['posts'][ $id ]['excerpt'] ) ? $GLOBALS['t']['posts'][ $id ]['excerpt'] : '';
	return $p;
}
function get_post_meta( $id, $key = '', $single = true ) {
	return isset( $GLOBALS['t']['meta'][ $id ][ $key ] ) ? $GLOBALS['t']['meta'][ $id ][ $key ] : '';
}
function has_excerpt( $post = 0 ) {
	$p = get_post( $post );
	return $p && '' !== trim( (string) $p->post_excerpt );
}
function strip_shortcodes( $content ) { return (string) $content; }
function wp_strip_all_tags( $text, $remove_breaks = false ) {
	$text = (string) preg_replace( '@<(script|style)[^>]*?>.*?</\\1>@si', '', (string) $text );
	$text = strip_tags( $text );
	return $remove_breaks ? trim( (string) preg_replace( '/[\r\n\t ]+/', ' ', $text ) ) : trim( $text );
}
function wp_trim_words( $text, $num_words = 55, $more = '…' ) {
	$words = preg_split( '/\s+/u', trim( (string) $text ), -1, PREG_SPLIT_NO_EMPTY );
	if ( ! is_array( $words ) || count( $words ) <= $num_words ) {
		return trim( (string) $text );
	}
	return implode( ' ', array_slice( $words, 0, $num_words ) ) . $more;
}
function get_page_by_path( $path ) { return 'dashboard' === $path ? $GLOBALS['t']['page_path'] : null; }
function get_page_template_slug( $id ) { return isset( $GLOBALS['t']['meta'][ $id ]['_wp_page_template'] ) ? $GLOBALS['t']['meta'][ $id ]['_wp_page_template'] : ''; }
function get_permalink( $id ) { return 'https://example.test/dashboard/'; }
function get_the_title( $id = 0 ) { return 'داشبورد'; }
function wp_enqueue_style( $handle ) { $GLOBALS['t']['enqueued'][] = $handle; return true; }
function wp_enqueue_script( $handle ) { $GLOBALS['t']['enqueued'][] = $handle; return true; }
function wp_dequeue_style( $handle ) { $GLOBALS['t']['dequeued_styles'][] = $handle; return true; }
/* v2.55.46 — استاب گمشده: inc/dashboard.php بدون گارد به wp_style_is() وابسته است،
 * پس تست محلی (PHP-WASM) و گردش release-child-theme با خطای «undefined function» می‌افتاد. */
if ( ! function_exists( 'wp_style_is' ) ) {
	function wp_style_is( $handle, $list = 'enqueued' ) {
		$bag = 'enqueued' === $list ? 'enqueued_styles' : 'registered_styles';
		return in_array( $handle, (array) ( $GLOBALS['t'][ $bag ] ?? array() ), true );
	}
}
function wp_dequeue_script( $handle ) { $GLOBALS['t']['dequeued_scripts'][] = $handle; return true; }
function update_post_meta( $id, $key, $value ) { $GLOBALS['t']['meta'][ $id ][ $key ] = $value; $GLOBALS['t']['updated'][ 'meta:' . $id . ':' . $key ] = $value; return true; }
function wp_update_post( $args ) {
	if ( isset( $args['ID'] ) ) {
		$uid = (int) $args['ID'];
		if ( isset( $args['post_status'] ) ) {
			$GLOBALS['t']['posts'][ $uid ]['status'] = $args['post_status'];
		}
		if ( array_key_exists( 'post_content', $args ) ) {
			$GLOBALS['t']['posts'][ $uid ]['content'] = $args['post_content'];
		}
		if ( array_key_exists( 'post_excerpt', $args ) ) {
			$GLOBALS['t']['posts'][ $uid ]['excerpt'] = $args['post_excerpt'];
		}
	}
	return $args['ID'];
}
function wp_insert_post( $args ) { $id = 900; $GLOBALS['t']['posts'][ $id ] = array( 'type' => $args['post_type'], 'slug' => $args['post_name'], 'status' => $args['post_status'] ); return $id; }
function is_wp_error( $thing ) { return false; }

require_once SA_CHILD_DIR . 'inc/entities-config.php';
require_once SA_CHILD_DIR . 'inc/helpers.php';
require_once SA_CHILD_DIR . 'inc/dashboard.php';
require_once SA_CHILD_DIR . 'inc/activation.php';

/* 1) template_include: داشبورد برای اسلاگ dashboard همیشه برمی‌گردد. */
$GLOBALS['t']['is_page'] = 'dashboard';
sa_dh_assert( '/child/template-dashboard.php' === sa_dashboard_template_include( '/parent/page.php' ), 'template: dashboard slug always renders the dashboard template' );
$GLOBALS['t']['is_page'] = 'about';
sa_dh_assert( '/parent/page.php' === sa_dashboard_template_include( '/parent/page.php' ), 'template: other pages keep their template' );

/* 2) assets: با متای پاک‌شده هم استایل/اسکریپت داشبورد لود می‌شود. */
$GLOBALS['t']['is_page'] = 'dashboard';
sa_dashboard_assets();
sa_dh_assert( in_array( 'sa-dashboard', $GLOBALS['t']['enqueued'], true ), 'assets: dashboard assets enqueue on the dashboard slug without meta' );
/*
 * v2.34.0 (دستور مالک): داشبورد دیگر تمام‌قالبی نیست — هدر و فوتر سایت را دارد.
 * پس سبکِ سایت باید بماند؛ اگر dequeue شود، هدر/فوتر بی‌استایل می‌شوند.
 */
sa_dh_assert( ! in_array( 'sa-2026', (array) ( $GLOBALS['t']['dequeued_styles'] ?? array() ), true ), 'assets: the site design system stays loaded now the dashboard is framed (v2.34.0)' );
sa_dh_assert( ! in_array( 'sarzaminaryan-child', (array) ( $GLOBALS['t']['dequeued_styles'] ?? array() ), true ), 'assets: the child theme stylesheet stays loaded on the framed dashboard' );
sa_dh_assert( ! in_array( 'sa-2026', (array) ( $GLOBALS['t']['dequeued_scripts'] ?? array() ), true ), 'assets: the site interaction script stays loaded on the framed dashboard' );

/*
 * And the standalone mode must still be available behind its switch: with
 * SA_DASHBOARD_STANDALONE the old dequeue behaviour comes back verbatim.
 */
sa_dh_assert( false !== strpos( (string) file_get_contents( SA_CHILD_DIR . 'inc/dashboard.php' ), 'SA_DASHBOARD_STANDALONE' ), 'assets: the standalone mode is still reachable behind SA_DASHBOARD_STANDALONE' );

/* 3) نشانی داشبورد: برگهٔ منتشرشدهٔ اسلاگ dashboard حتی بدون متای قالب پیدا می‌شود. */
$GLOBALS['t']['posts'][77] = array( 'type' => 'page', 'slug' => 'dashboard', 'status' => 'publish' );
$GLOBALS['t']['page_path']  = get_post( 77 );
$GLOBALS['t']['meta'][77]['_wp_page_template'] = '';
$url = sa_dashboard_page_url();
sa_dh_assert( 'https://example.test/dashboard/' === $url, 'url: published dashboard slug resolves even when template meta is lost' );

/* 4) تعمیر هنگام ارتقا: متا + انتشار + اصلاح برگهٔ نوشته‌ها. */
$GLOBALS['t']['posts'][55] = array(
	'type'    => 'page',
	'slug'    => 'dashboard',
	'status'  => 'draft',
	'content' => 'داشبورد تحلیلی ۳۱ استان ایران <style>:root{ --navy-900:#061B3D; --navy-800:#0B2A5E; }</style>',
	'excerpt' => 'داشبورد تحلیلی ۳۱ استان ایران :root{ --navy-900:#061B3D; --navy-800:#0B2A5E;',
);
$GLOBALS['t']['page_path']  = get_post( 55 );
$GLOBALS['t']['options']['sa_default_pages'] = array( 'blog' => 9, 'dashboard' => 0 );
$GLOBALS['t']['options']['page_for_posts'] = 55;
/* v2.46.1: even BEFORE repair runs, sa_summary() must never leak :root{ / --navy- into search cards. */
$pre_repair_summary = sa_summary( 55, 28 );
sa_dh_assert( '' !== $pre_repair_summary && false === strpos( $pre_repair_summary, ':root' ) && false === strpos( $pre_repair_summary, '--navy-' ), 'sa_summary: never leaks :root / --navy- CSS on dashboard page' );
sa_dashboard_repair();
sa_dh_assert( 'template-dashboard.php' === $GLOBALS['t']['meta'][55]['_wp_page_template'], 'repair: template meta re-bound to the dashboard page' );
sa_dh_assert( 'publish' === $GLOBALS['t']['posts'][55]['status'], 'repair: dashboard page re-published' );
sa_dh_assert( false === strpos( (string) $GLOBALS['t']['posts'][55]['content'], ':root' ) && false === strpos( (string) $GLOBALS['t']['posts'][55]['excerpt'], ':root' ), 'repair: legacy CSS purged from dashboard post_content and post_excerpt' );
sa_dh_assert( 55 === $GLOBALS['t']['options']['sa_default_pages']['dashboard'], 'repair: canonical page id synced to the option' );
sa_dh_assert( 9 === (int) $GLOBALS['t']['options']['page_for_posts'], 'repair: dashboard is no longer the posts page' );

/* 5) صفحهٔ نخست تازه و مسیر داشبورد فقط در صورت وجود برگهٔ منتشرشده. */
$home = (string) file_get_contents( SA_CHILD_DIR . 'template-home.php' );
$front = (string) file_get_contents( SA_CHILD_DIR . 'front-page.php' );
/*
 * 2026 refresh: the front page is its own template now (front-page.php renders
 * the approved 2026 design) and must not fall back to the legacy landing
 * template any more. The legacy template stays available for pages only.
 */
sa_dh_assert( false === strpos( $front, "'/template-home.php'" ), 'front page no longer renders the legacy landing template' );
sa_dh_assert( false !== strpos( $front, 'hero-heading' ) && false !== strpos( $front, 'data-sa-search-input' ), 'front page renders the 2026 hero with its instant search' );
sa_dh_assert( false !== strpos( $home, 'sa_dashboard_page_url()' ) && false !== strpos( $home, 'if ( $sa_home_dashboard )' ), 'landing links to the dashboard only when available' );
sa_dh_assert( false !== strpos( $home, 'role="search"' ) && false !== strpos( $home, 'name="s"' ), 'landing keeps WordPress search' );

/* 6) v2.24.13 — the 2026 home page carries the cyber dashboard block again. */
/* 2.48.0: minimal M3 front page — the dashboard is a chip under "از کجا شروع کنیم؟", shown only when the page exists. */
sa_dh_assert( false !== strpos( $front, 'sa_dashboard_page_url()' ), 'front page reads the real dashboard URL' );
sa_dh_assert( false !== strpos( $front, "'url'   => \$sa_dash," ), 'the dashboard has its own icon-box fed by the real dashboard URL (skipped when empty)' );
sa_dh_assert( false !== strpos( $front, 'نقشهٔ تعاملی ایران' ), 'the chip links into the dedicated dashboard page' );
sa_dh_assert( false === strpos( $front, 'bg-petrol' ) && false === strpos( $front, 'spotlight-card-title' ), 'no legacy petrol/spotlight cards remain on the front page' );
/* v2.24.14 — owner: «دو کارت را ترکیب کن و یکی بذار». */
$module = (string) file_get_contents( SA_CHILD_DIR . 'inc/dashboard.php' );
sa_dh_assert( false !== strpos( $module, 'function sa_dashboard_ensure_page()' ), 'a missing dashboard page is restored for administrators' );
sa_dh_assert( false !== strpos( $module, "add_action( 'admin_init', 'sa_dashboard_ensure_page'" ), 'that repair runs in wp-admin only' );

/* 7) v2.50.18 — هم‌ترازی اسلاگ iran-map، پرهیز از سایه‌اندازی روی برگهٔ واقعی و ریدایرکت ۳۰۱ از /dashboard/. */
$GLOBALS['t']['is_page'] = 'iran-map';
sa_dh_assert( sa_is_dashboard_request(), 'v2.50.18: is_dashboard_request recognizes the iran-map slug' );
sa_dh_assert( false !== strpos( $module, 'function sa_dashboard_redirect_legacy_slug()' ), 'v2.50.18: legacy /dashboard/ 301 redirect handler is registered' );
$act_src = (string) file_get_contents( SA_CHILD_DIR . 'inc/activation.php' );
sa_dh_assert( false !== strpos( $act_src, "get_page_by_path( 'iran-map' )" ), 'v2.50.18: sa_dashboard_repair prefers existing iran-map page before dashboard' );
$seo_src = (string) file_get_contents( SA_CHILD_DIR . 'inc/seo.php' );
sa_dh_assert( false !== strpos( $seo_src, "home_url( '/iran-map/' )" ), 'v2.50.18: seo canonical fallback points to /iran-map/' );

echo "PASS: dashboard self-heal and landing page navigation\n";

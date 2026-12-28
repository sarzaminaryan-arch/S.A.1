<?php
/**
 * Guard: the sports hub (v2.55.0) — one child page per province.
 *
 * Runs without WordPress (plain PHP, like the other theme guards):
 *
 *   php tests/test-sports-hub.php
 *
 * Covered:
 *   1. the generated data file covers all 31 provinces, unique slugs;
 *   2. every club / born / athlete entry carries its required fields;
 *   3. the shortcode renders one province's block and the hub index;
 *   4. province URLs never guess a 404 — published child page first, then
 *      the hub anchor;
 *   5. the `the_content` safety net re-attaches a lost province block and
 *      leaves unrelated content alone.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}
if ( ! defined( 'SA_CHILD_DIR' ) ) {
	define( 'SA_CHILD_DIR', dirname( __DIR__ ) . '/' );
}

/* WordPress surface used by inc/sports-hub.php ------------------------------ */

$GLOBALS['sa_sports_filters']    = array();
$GLOBALS['sa_sports_shortcodes'] = array();
$GLOBALS['sa_sports_pages']      = array(); // path => post object
$GLOBALS['sa_sports_posts']      = array(); // id => post object
$GLOBALS['sa_sports_current_id'] = 0;
$GLOBALS['sa_sports_in_loop']    = false;

function add_action( $hook, $callback, $priority = 10, $args = 1 ) {}
if ( ! function_exists( 'sa_fa_digits' ) ) {
	function sa_fa_digits( $value ) {
		return strtr( (string) $value, array( '0' => '۰', '1' => '۱', '2' => '۲', '3' => '۳', '4' => '۴', '5' => '۵', '6' => '۶', '7' => '۷', '8' => '۸', '9' => '۹' ) );
	}
}
function add_filter( $hook, $callback, $priority = 10, $args = 1 ) {
	$GLOBALS['sa_sports_filters'][ $hook ][ $priority ] = $callback;
}
function apply_filters( $hook, $value ) {
	return $value;
}
function add_shortcode( $tag, $callback ) {
	$GLOBALS['sa_sports_shortcodes'][ $tag ] = $callback;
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
	return $url;
}
function home_url( $path = '' ) {
	return 'https://sarzaminaryan.ir' . $path;
}
if ( ! defined( 'OBJECT' ) ) {
	define( 'OBJECT', 'OBJECT' );
}
function get_page_by_path( $path, $output = OBJECT, $post_type = 'page' ) {
	return isset( $GLOBALS['sa_sports_pages'][ $path ] ) ? $GLOBALS['sa_sports_pages'][ $path ] : null;
}
function get_post( $id ) {
	return isset( $GLOBALS['sa_sports_posts'][ (int) $id ] ) ? $GLOBALS['sa_sports_posts'][ (int) $id ] : null;
}
function get_permalink( $post ) {
	return 'https://sarzaminaryan.ir/' . $post->post_name . '/';
}
function in_the_loop() {
	return (bool) $GLOBALS['sa_sports_in_loop'];
}
function is_singular( $type = '' ) {
	return 'page' === $type;
}
function get_the_ID() {
	return (int) $GLOBALS['sa_sports_current_id'];
}

require SA_CHILD_DIR . 'inc/sports-hub.php';

$failed = 0;
function sa_sports_check( $condition, $label ) {
	global $failed;
	if ( $condition ) {
		echo "ok - {$label}\n";
	} else {
		$failed++;
		echo "FAIL - {$label}\n";
	}
}

/* 1. Registry completeness -------------------------------------------------- */
$provinces = sa_sports_provinces();
sa_sports_check( 31 === count( $provinces ), 'registry covers all 31 provinces' );
$slugs = array_column( $provinces, 'slug' );
sa_sports_check( $slugs === array_unique( $slugs ), 'province slugs are unique' );
sa_sports_check( in_array( 'tehran', $slugs, true ) && in_array( 'hamadan', $slugs, true ), 'tehran and hamadan present' );

$data = sa_sports_data();
sa_sports_check( 31 === count( $data ), 'data file has 31 provinces' );
$club_total = 0;
foreach ( $data as $province ) {
	$club_total += count( (array) $province['clubs'] );
}
sa_sports_check( 126 === $club_total, 'data file carries 126 deep-dive clubs' );

/* 2. Entry field invariants -------------------------------------------------- */
$bad = 0;
foreach ( $data as $province ) {
	foreach ( (array) $province['clubs'] as $club ) {
		foreach ( array( 'name', 'league', 'status' ) as $key ) {
			if ( empty( $club[ $key ] ) ) {
				$bad++;
			}
		}
	}
	foreach ( (array) $province['born'] as $person ) {
		if ( empty( $person['name'] ) || empty( $person['county'] ) || empty( $person['honours'] ) ) {
			$bad++;
		}
	}
	foreach ( (array) $province['athletes'] as $athlete ) {
		if ( empty( $athlete['name'] ) || empty( $athlete['sport'] ) || empty( $athlete['county'] ) ) {
			$bad++;
		}
	}
}
sa_sports_check( 0 === $bad, 'every entry carries its required fields' );

/* 3. Shortcode rendering ----------------------------------------------------- */
$callback = isset( $GLOBALS['sa_sports_shortcodes']['sa_sports'] ) ? $GLOBALS['sa_sports_shortcodes']['sa_sports'] : null;
sa_sports_check( is_callable( $callback ), 'sa_sports shortcode is registered' );
$tehran = $callback ? $callback( array( 'province' => 'tehran' ) ) : '';
sa_sports_check( false !== strpos( $tehran, 'sa-sports-province' ) && false !== strpos( $tehran, 'پرسپولیس' ), 'province shortcode renders tehran clubs' );
$hub = $callback ? $callback( array() ) : '';
sa_sports_check( false !== strpos( $hub, 'sa-sports-rank__grid' ), 'hub shortcode renders the province card grid' );
sa_sports_check( substr_count( $hub, 'sa-sports-rank__card' ) >= 31, 'hub grid lists all 31 provinces' );
$unknown = $callback ? $callback( array( 'province' => 'nowhere' ) ) : '';
sa_sports_check( false !== strpos( $unknown, 'sa-sports-rank__grid' ), 'unknown province falls back to the hub' );

/* 4. URL fallback ------------------------------------------------------------ */
$url = sa_sports_province_url( 'tehran' );
sa_sports_check( 'https://sarzaminaryan.ir/sports/#sa-sports-tehran' === $url, 'no published page: URL falls back to the hub anchor' );
$GLOBALS['sa_sports_pages']['sports/tehran'] = (object) array(
	'post_type' => 'page', 'post_name' => 'tehran', 'post_status' => 'publish', 'ID' => 42,
);
$url = sa_sports_province_url( 'tehran' );
sa_sports_check( 'https://sarzaminaryan.ir/tehran/' === $url, 'published child page wins over the anchor' );
unset( $GLOBALS['sa_sports_pages']['sports/tehran'] );

/* 5. the_content safety net --------------------------------------------------- */
$GLOBALS['sa_sports_in_loop']    = true;
$GLOBALS['sa_sports_current_id'] = 42;
$GLOBALS['sa_sports_posts'][42]  = (object) array(
	'post_type' => 'page', 'post_name' => 'tehran', 'post_parent' => 10, 'post_content' => 'بدون شورت‌کد',
);
$GLOBALS['sa_sports_posts'][10]  = (object) array(
	'post_type' => 'page', 'post_name' => 'sports', 'post_parent' => 0, 'post_content' => '[sa_sports]',
);
$filter = isset( $GLOBALS['sa_sports_filters']['the_content'][9] ) ? $GLOBALS['sa_sports_filters']['the_content'][9] : null;
sa_sports_check( is_callable( $filter ), 'the_content safety net is hooked' );
$out = $filter ? $filter( 'بدون شورت‌کد' ) : '';
sa_sports_check( false !== strpos( $out, 'sa-sports-province' ), 'child page without shortcode gets its block re-attached' );
$GLOBALS['sa_sports_posts'][42]->post_content = '[sa_sports province="tehran"]';
$out = $filter ? $filter( '[sa_sports province="tehran"]' ) : '';
sa_sports_check( '[sa_sports province="tehran"]' === $out, 'child page with shortcode is left untouched' );
$GLOBALS['sa_sports_posts'][43] = (object) array(
	'post_type' => 'page', 'post_name' => 'other', 'post_parent' => 0, 'post_content' => 'ساده',
);
$GLOBALS['sa_sports_current_id'] = 43;
$out = $filter ? $filter( 'ساده' ) : '';
sa_sports_check( 'ساده' === $out, 'unrelated pages are left untouched' );

/* 6. County honors box (v2.55.3) — «افتخارات ورزشی» on county pages ------- */
$counties = sa_sports_counties();
sa_sports_check( 108 === count( $counties ), 'county honors map covers the 108 verified counties' );
sa_sports_check( isset( $counties['tehran-city'] ) && ! empty( $counties['tehran-city']['clubs'] ), 'tehran-city honors present' );
$honors = sa_sports_county_honors_html( array( 'no-such', 'tehran-city' ) );
sa_sports_check( false !== strpos( $honors, 'افتخارات ورزشی' ), 'honors box renders for a verified county' );
sa_sports_check( '' === sa_sports_county_honors_html( array( 'nowhere' ) ), 'honors box is empty without verified rows' );
sa_sports_check( '' === sa_sports_county_url( 'no-such-county' ), 'county URLs never guess a 404' );
$GLOBALS['sa_sports_pages']['isfahan-city'] = (object) array( 'post_name' => 'isfahan-city', 'post_status' => 'publish' );
sa_sports_check( 'https://sarzaminaryan.ir/isfahan-city/' === sa_sports_county_url( 'isfahan' ), 'published county page resolves to its URL' );
unset( $GLOBALS['sa_sports_pages']['isfahan-city'] );
$GLOBALS['sa_sports_pages']['sports/tehran'] = (object) array( 'post_name' => 'sports', 'post_status' => 'draft' );
sa_sports_check( false === strpos( sa_sports_county_honors_html( array( 'tehran-city' ) ), 'بخش کامل ورزش' ), 'honors box omits the sports link while the section is a draft' );
$GLOBALS['sa_sports_pages']['sports/tehran'] = (object) array( 'post_name' => 'sports', 'post_status' => 'publish' );
sa_sports_check( false !== strpos( sa_sports_county_honors_html( array( 'tehran-city' ) ), 'بخش کامل ورزش' ), 'honors box links the sports section once published' );
unset( $GLOBALS['sa_sports_pages']['sports/tehran'] );

/* 7. v2.55.4 — hamburger + footer nav carry the sports link when the hub is live */
$topics = file_get_contents( SA_CHILD_DIR . 'inc/topics.php' );
sa_sports_check( false !== strpos( $topics, 'sa_topic_hub_url' ) && false !== strpos( $topics, '? $hub : sa_topic_url( $slug )' ), 'hamburger sport item uses the published hub URL' );
$design = file_get_contents( SA_CHILD_DIR . 'inc/design-2026.php' );
sa_sports_check( false !== strpos( $design, "sa_topic_hub_url( 'sport-iran' )" ) && false !== strpos( $design, 'ورزش و فوتبال' ), 'footer explore carries the conditional sports link' );
$act = file_get_contents( SA_CHILD_DIR . 'inc/activation.php' );
sa_sports_check( false !== strpos( $act, 'sa_sports_repair_done_2554' ) && false !== strpos( $act, '[sa_sports province="' ), 'repair adopts orphan province pages and runs once outside the version gate' );

/* 8. v2.55.5 — provincial ranking, orphan links, dedicated SEO/schema ------- */
$ranked = sa_sports_ranked_provinces();
sa_sports_check( 31 === count( $ranked ), 'ranking covers all 31 provinces' );
$scores = array_column( $ranked, 'stats' );
$desc   = true;
for ( $i = 1, $n = count( $scores ); $i < $n; $i++ ) {
	if ( $scores[ $i ]['score'] > $scores[ $i - 1 ]['score'] ) {
		$desc = false;
	}
}
sa_sports_check( $desc, 'ranking is ordered by descending score' );
sa_sports_check( 10 === sa_sports_league_points( 'لیگ برتر' ) && 6 === sa_sports_league_points( 'لیگ آزادگان' ) && 3 === sa_sports_league_points( 'لیگ دسته دوم' ) && 2 === sa_sports_league_points( 'لیگ دسته سوم' ) && 1 === sa_sports_league_points( 'سایر' ), 'league weights are 10/6/3/2/1' );
$rank_html = $callback ? $callback( array() ) : '';
sa_sports_check( false !== strpos( $rank_html, 'sa-sports-rank__card' ) && false !== strpos( $rank_html, 'رتبه‌بندی ورزشی استان‌ها' ), 'hub renders the ranking cards' );
// Published top-level orphan province pages resolve as real links (never anchors).
$GLOBALS['sa_sports_pages']['tehran'] = (object) array(
	'post_type' => 'page', 'post_name' => 'tehran', 'post_status' => 'publish', 'ID' => 8358,
	'post_content' => '[sa_sports province="tehran"]', 'post_parent' => 0,
);
sa_sports_check( 'https://sarzaminaryan.ir/tehran/' === sa_sports_province_url( 'tehran' ), 'published orphan province page resolves to its URL' );
unset( $GLOBALS['sa_sports_pages']['tehran'] );
// Page-kind detection drives the dedicated SEO strings and schema nodes.
$hub_post      = (object) array( 'post_type' => 'page', 'post_name' => 'sports', 'post_parent' => 0, 'post_content' => '[sa_sports]', 'ID' => 8286 );
$province_post = (object) array( 'post_type' => 'page', 'post_name' => 'tehran', 'post_parent' => 0, 'post_content' => '[sa_sports province="tehran"]', 'ID' => 8358 );
sa_sports_check( 'hub' === sa_sports_page_kind( $hub_post ) && 'tehran' === sa_sports_page_kind( $province_post ), 'sports page kind resolves for hub and orphan province' );
sa_sports_check( false !== strpos( sa_sports_seo_title( $hub_post ), 'ورزش ایران' ) && false !== strpos( sa_sports_seo_description( $province_post ), 'ورزش تهران' ), 'dedicated sports SEO strings are produced' );
$hub_node = sa_sports_schema_node( $hub_post );
sa_sports_check( is_array( $hub_node ) && 'CollectionPage' === $hub_node['@type'] && isset( $hub_node['hasPart'][0]['itemListElement'] ) && 31 === count( $hub_node['hasPart'][0]['itemListElement'] ), 'hub schema is a CollectionPage with the ranked ItemList' );
$province_node = sa_sports_schema_node( $province_post );
sa_sports_check( is_array( $province_node ) && 'WebPage' === $province_node['@type'], 'province schema is a WebPage node' );
$seo = file_get_contents( SA_CHILD_DIR . 'inc/seo.php' );
sa_sports_check( false !== strpos( $seo, 'sa_sports_seo_title' ) && false !== strpos( $seo, 'sa_sports_seo_description' ), 'seo head uses the dedicated sports strings' );
$schema = file_get_contents( SA_CHILD_DIR . 'inc/schema.php' );
sa_sports_check( false !== strpos( $schema, 'sa_sports_schema_node' ), 'graph builder uses the sports schema node' );
sa_sports_check( false !== strpos( $act, 'sa_sports_repair_done_2555' ) && false !== strpos( $act, 'sa_sports_seed_seo_meta' ), 'repair seeds the publish-gate SEO meta once' );
/* 9. v2.55.6 — cards instead of the table, hub search/filter, hero template - */
$hub_html = $callback ? $callback( array() ) : '';
sa_sports_check( false === strpos( $hub_html, 'sa-sports-rank__table' ), 'v2.55.6: the wrapping ranking table is gone' );
sa_sports_check( false !== strpos( $hub_html, 'data-sa-hub-item' ) && false !== strpos( $hub_html, 'data-sa-item-region=' ), 'v2.55.6: cards carry the shared hub filter hooks' );
sa_sports_check( false !== strpos( $hub_html, 'data-sa-hub-region="premier"' ) && false !== strpos( $hub_html, 'data-sa-hub-region="azadegan"' ) && false !== strpos( $hub_html, 'data-sa-hub-region="league2"' ) && false !== strpos( $hub_html, 'data-sa-hub-region="lower"' ), 'v2.55.6: league filter pills are rendered' );
sa_sports_check( false !== strpos( $hub_html, 'data-sa-hub-keywords=' ) && false !== strpos( $hub_html, 'sa-sports-rank__score' ), 'v2.55.6: cards carry search keywords and the amber score' );
sa_sports_check( false !== strpos( $hub_html, 'data-sa-hub-empty' ) && false !== strpos( $hub_html, 'data-sa-hub-reset' ), 'v2.55.6: empty state with reset is rendered' );
$tpl = file_get_contents( SA_CHILD_DIR . 'page-sports.php' );
sa_sports_check( false !== strpos( $tpl, 'data-sa-hub-root' ) && false !== strpos( $tpl, 'data-sa-hub-search' ) && false !== strpos( $tpl, 'data-sa-hub-count' ), 'v2.55.6: sports slug template carries hero + quick search like the other hubs' );
$js = file_get_contents( SA_CHILD_DIR . 'assets/js/sa-2026.js' );
sa_sports_check( false !== strpos( $js, "' ' + region + ' '" ), 'v2.55.6: hub filter matches space-separated region tokens' );
sa_sports_check( false !== strpos( $act, 'sa_sports_repair_done_2556' ) && false !== strpos( $act, "'post_name'" ) && false !== strpos( $act, 'wp_trash_post' ), 'v2.55.6: repair adoption is slug-wide and re-runs once' );
$css = file_get_contents( SA_CHILD_DIR . 'assets/css/child.css' );
sa_sports_check( false !== strpos( $css, '.sa-sports-rank__grid' ) && false !== strpos( $css, 'repeat(3, 1fr)' ) && false !== strpos( $css, '#b45309' ), 'v2.55.6: card grid is 3-column with the amber score' );


/* 10. v2.55.12 — live issues: /sports/<province>/, short hub title/meta, Persian digits - */
$hub_title = sa_sports_seo_title( $hub_post );
sa_sports_check( mb_strlen( $hub_title . ' | سرزمین آریان', 'UTF-8' ) <= 60, 'v2.55.12: hub title with brand stays within 60 chars' );
$hub_desc = sa_sports_seo_description( $hub_post );
sa_sports_check( mb_strlen( $hub_desc, 'UTF-8' ) <= 155 && false !== strpos( $hub_desc, '۳۱ استان.' ), 'v2.55.12: hub description is complete under 155 chars and keeps «۳۱ استان.»' );
$prov_desc = sa_sports_seo_description( $province_post );
sa_sports_check( false === preg_match( '/[0-9]/', $prov_desc ) && false !== strpos( $prov_desc, 'باشگاه فوتبال' ), 'v2.55.12: province description uses Persian digits' );
sa_sports_check( false !== strpos( file_get_contents( SA_CHILD_DIR . 'inc/sports-hub.php' ), "add_action( 'parse_request', 'sa_sports_province_path_redirect'" ), 'v2.55.12: /sports/<province>/ redirect runs before core/plugin rules' );
sa_sports_check( false !== strpos( file_get_contents( SA_CHILD_DIR . 'inc/sports-hub.php' ), "'ورزش ایران؛ باشگاه‌ها، قهرمانان و رتبه‌بندی ورزشی ۳۱ استان'" ), 'v2.55.12: legacy seeded hub title is refreshed' );
sa_sports_check( false !== strpos( $act, 'sa_sports_repair_done_25512' ), 'v2.55.12: repair re-seeds once after update' );

if ( $failed ) {
	echo "{$failed} check(s) failed\n";
	exit( 1 );
}
echo "PASS sports hub\n";

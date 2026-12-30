<?php
/**
 * Standalone test: index gate + critical SEO fixes (2.22.75).
 *
 * The noindex list (docs/live-site/noindex-cities-2026-11-15.md) showed 7 county
 * pages (group A) with ≥ 2,800 rendered words and 6–9 verified places in the
 * «جاهای دیگری که مردم می‌روند» block still answering noindex, because the gate
 * did not count extra_places. Locked rules guarded here:
 *
 *  1. The places gate is a superset of the old one: any page that had children,
 *     sa_county_profile_attractions() rows or non-empty sa_cty_poi_* passes the
 *     places check (word-count rule below is evaluated separately).
 *  2. extra_places count only for visitable kinds (تاریخی/طبیعت/تفریحی/زیارتی/
 *     مذهبی/روستا/شهری) and specific names; اقامت/خوراک/حمل‌ونقل and a bare
 *     «بوستان» do not open the gate.
 *  3. < 300 words → noindex (thin_text) even with places; 0 places → no_places;
 *     < 700 words (SA_COUNTY_MIN_INDEX_WORDS, v2.24.22) → noindex (low_depth).
 *     At ≥ 700 words the low_depth hold lifts automatically (owner rule #2:
 *     rewritten pages re-enter the index and the sitemap on their own).
 *  4. Manual sa_noindex always wins (reason "manual").
 *  5. All 7 group-A slugs in data/county-experiences.php open the gate.
 *  6. City meta description: first ≥ 70-char candidate (custom → lead → summary).
 *  7. robots.txt: no second «Sitemap:» line when core already printed one.
 *  8. R4 guard returns false (no HTML 500) in REST; the bridge pre-checks and
 *     answers 409 sa_agent_has_dependants; bridge meta updates flush caches.
 *  9. agent-ops: theme update refuses without owner flag / recent UpdraftPlus backup.
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-index-gate.php
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}
$theme_dir = dirname( __DIR__ );
if ( ! defined( 'SA_CHILD_DIR' ) ) {
	define( 'SA_CHILD_DIR', $theme_dir . '/' );
}

function sa_ig_assert( $condition, $message ) {
	if ( ! $condition ) {
		fwrite( STDERR, "FAIL: {$message}\n" );
		exit( 1 );
	}
}

/**
 * Pull one top-level function out of a theme file and define it (no other side effects).
 */
function sa_ig_load_function( $file, $name ) {
	$src = file_get_contents( $file );
	$pos = strpos( $src, "\nfunction {$name}(" );
	sa_ig_assert( false !== $pos, "{$name} exists in " . basename( $file ) );
	$open  = strpos( $src, '{', strpos( $src, ')', $pos ) );
	$depth = 0;
	$len   = strlen( $src );
	for ( $i = $open; $i < $len; $i++ ) {
		if ( '{' === $src[ $i ] ) {
			$depth++;
		} elseif ( '}' === $src[ $i ] ) {
			$depth--;
			if ( 0 === $depth ) {
				break;
			}
		}
	}
	eval( substr( $src, $pos, $i - $pos + 1 ) ); // phpcs:ignore Squiz.PHP.Eval.Discouraged
}

class SA_IG_Post { // phpcs:ignore
	public $ID;
	public $post_type;
	public $post_name;
	public $post_status;
	public $post_content;
	public $post_title;
	public function __construct( $id, $type, $name, $content = '', $status = 'publish', $title = '' ) {
		$this->ID           = $id;
		$this->post_type    = $type;
		$this->post_name    = $name;
		$this->post_content = $content;
		$this->post_status  = $status;
		$this->post_title   = $title;
	}
}

$GLOBALS['ig'] = array( 'posts' => array(), 'meta' => array(), 'children' => array(), 'atts' => array() );

function apply_filters( $hook, $value ) { return $value; } // phpcs:ignore
function add_action() {} // phpcs:ignore
function add_filter() {} // phpcs:ignore
function get_post( $id ) { // phpcs:ignore
	if ( is_object( $id ) ) {
		return $id;
	}
	return isset( $GLOBALS['ig']['posts'][ (int) $id ] ) ? $GLOBALS['ig']['posts'][ (int) $id ] : null;
}
function get_post_type( $id ) { $p = get_post( $id ); return $p ? $p->post_type : false; } // phpcs:ignore
function get_post_field( $field, $id ) { $p = get_post( $id ); return $p ? $p->$field : ''; } // phpcs:ignore
function get_post_meta( $id, $key, $single = false ) { // phpcs:ignore
	unset( $single );
	return isset( $GLOBALS['ig']['meta'][ (int) $id ][ $key ] ) ? $GLOBALS['ig']['meta'][ (int) $id ][ $key ] : '';
}
function get_the_title( $p ) { $p = get_post( $p ); return $p ? $p->post_title : ''; } // phpcs:ignore
function strip_shortcodes( $t ) { return $t; } // phpcs:ignore
function wp_strip_all_tags( $t ) { return trim( strip_tags( (string) $t ) ); } // phpcs:ignore
function sa_get_children( $id, $type ) { // phpcs:ignore
	return isset( $GLOBALS['ig']['children'][ (int) $id ] ) ? $GLOBALS['ig']['children'][ (int) $id ] : array();
}
function sa_county_profile_attractions( $id, $limit = 8 ) { // phpcs:ignore
	unset( $limit );
	return isset( $GLOBALS['ig']['atts'][ (int) $id ] ) ? $GLOBALS['ig']['atts'][ (int) $id ] : array();
}
function sa_county_profile_meta( $id, $key ) { return trim( (string) get_post_meta( $id, $key, true ) ); } // phpcs:ignore
function sa_county_profile_bundled( $id ) { // phpcs:ignore
	static $map = null;
	if ( null === $map ) {
		$map = require SA_CHILD_DIR . 'data/county-experiences.php';
	}
	$p    = get_post( $id );
	$slug = $p ? $p->post_name : '';
	foreach ( array( $slug, preg_replace( '/-city$/', '', $slug ), $slug . '-city' ) as $k ) {
		if ( isset( $map[ $k ] ) ) {
			return $map[ $k ];
		}
	}
	return array();
}

require $theme_dir . '/inc/helpers.php';

// Note: sa_city_word_count() splits «واژه‌ای» at the ZWNJ, so the ZWNJ string below
// yields 6 letter-runs per repeat (120 × 6 = 720 ≥ 700). The plain string yields 5.
$long         = str_repeat( 'واژه‌ای برای متن اصلی صفحه ', 120 ); // 720 words (≥ 700).
$short        = str_repeat( 'متن ', 50 );                          // 50 words (< 300).
$mid          = str_repeat( 'واژه برای متن اصلی صفحه ', 139 );     // 695 words (< 700 → low_depth).
$at_threshold = str_repeat( 'واژه برای متن اصلی صفحه ', 140 );     // exactly 700 words (qualifies).
$add   = static function ( $id, $slug, $content, $meta = array() ) {
	$GLOBALS['ig']['posts'][ $id ] = new SA_IG_Post( $id, 'city', $slug, $content );
	$GLOBALS['ig']['meta'][ $id ]  = $meta;
};

// 1. Superset of the old rule.
$add( 1, 'legacy-children', $long );
$GLOBALS['ig']['children'][1] = array( new SA_IG_Post( 100, 'attraction', 'x', '', 'publish', 'قلعه رودخان' ) );
$GLOBALS['ig']['atts'][1]     = array( array( 'name' => 'قلعه رودخان' ) );
sa_ig_assert( ! sa_city_is_thin( 1 ), 'page with an attraction child stays index' );
$add( 2, 'legacy-poi', $long, array( 'sa_cty_poi_nature' => 'بوستان' ) );
sa_ig_assert( ! sa_city_is_thin( 2 ), 'old rule counted any non-empty sa_cty_poi_*; still index (no de-indexing)' );
$add( 3, 'legacy-draft-child', $long );
$GLOBALS['ig']['children'][3] = array( new SA_IG_Post( 101, 'attraction', 'y', '', 'draft', 'دیدنی پیش‌نویس' ) );
sa_ig_assert( ! sa_city_is_thin( 3 ), 'old rule counted any child; still index' );

// 2. extra_places kinds and names.
$add( 10, 'no-bundle-a', $long, array( 'extra_places' => "هتل نمونه | اقامت | مرکز شهر\nپایانه | حمل‌ونقل | غرب\nرستوران | خوراک | مرکز\nبوستان | تفریحی | شمال" ) );
$d = sa_city_index_decision( 10 );
sa_ig_assert( false === $d['index'] && 'no_places' === $d['reason'] && 0 === $d['places'], 'lodging/transport/food/bare names do not open the gate' );
$add( 11, 'no-bundle-b', $long, array( 'extra_places' => "باغ ارم | تاریخی | خیابان ارم | ساعت بازدید را چک کنید\nدره نمونه | طبیعت | شمال شهر" ) );
$d = sa_city_index_decision( 11 );
sa_ig_assert( true === $d['index'] && 2 === $d['places'], 'visitable extra_places open the gate (got ' . $d['places'] . ')' );
sa_ig_assert( '' === sa_city_noindex_reason( 11 ), 'no reason when indexable' );

// 3. Thin text.
$add( 12, 'no-bundle-c', $short, array( 'extra_places' => 'باغ ارم | تاریخی | خیابان ارم' ) );
sa_ig_assert( 'thin_text' === sa_city_noindex_reason( 12 ), 'under 300 words → thin_text' );
$add( 13, 'no-bundle-d', $long );
sa_ig_assert( 'no_places' === sa_city_noindex_reason( 13 ), 'no places → no_places' );

// 3b. v2.24.22 — low_depth hold (owner final rules, threshold 700) + auto re-entry.
$add( 15, 'low-depth-with-places', $mid, array( 'extra_places' => 'باغ ارم | تاریخی | خیابان ارم' ) );
$d = sa_city_index_decision( 15 );
sa_ig_assert( false === $d['index'] && 'low_depth' === $d['reason'] && 695 === $d['words'] && 1 === $d['places'], 'places but 695 words (< 700) → low_depth noindex' );
sa_ig_assert( false !== strpos( sa_city_noindex_reason_label( 'low_depth' ), '۷۰۰' ), 'low_depth label mentions the 700-word threshold' );
$add( 16, 'at-threshold', $at_threshold, array( 'extra_places' => 'باغ ارم | تاریخی | خیابان ارم' ) );
$d = sa_city_index_decision( 16 );
sa_ig_assert( true === $d['index'] && 'ok' === $d['reason'] && 700 === $d['words'], 'exactly 700 words qualifies (rule #2: index + sitemap re-entry)' );
sa_ig_assert( '' === sa_city_noindex_reason( 16 ), 'no reason at the threshold → sitemap includes it' );
// The low_depth hold only speaks after the places gate: < 700 without places keeps no_places.
$add( 17, 'low-and-no-places', $mid );
sa_ig_assert( 'no_places' === sa_city_noindex_reason( 17 ), 'no_places is reported before low_depth' );

// 4. Manual noindex wins.
$add( 14, 'no-bundle-e', $long, array( 'sa_noindex' => '1', 'extra_places' => 'باغ ارم | تاریخی | خیابان ارم' ) );
sa_ig_assert( 'manual' === sa_city_noindex_reason( 14 ), 'manual sa_noindex always wins' );
sa_ig_assert( '' !== sa_city_noindex_reason_label( 'no_places' ), 'reason label exists' );

// 5. Group A slugs from the bundle (meta empty → bundled extra_places).
$group_a = array( 'mashhad', 'neyshabur', 'sabzevar', 'shahriar', 'qods', 'khomeyni-shahr', 'bandar-e-abbas' );
$id      = 200;
foreach ( $group_a as $slug ) {
	$add( ++$id, $slug, $long );
	$d = sa_city_index_decision( $id );
	sa_ig_assert( $d['index'] && $d['places'] >= 3, "group A {$slug} opens the gate (places {$d['places']})" );
}
// Meta beats bundle: a non-visitable meta list replaces the bundle.
$add( 300, 'mashhad', $long, array( 'extra_places' => 'هتل | اقامت | مرکز' ) );
sa_ig_assert( 'no_places' === sa_city_noindex_reason( 300 ), 'post meta extra_places wins over the bundle' );
// Not a city → never thin.
$GLOBALS['ig']['posts'][400] = new SA_IG_Post( 400, 'post', 'blog', $short );
sa_ig_assert( ! sa_city_is_thin( 400 ), 'non-city never gated' );

// 6. Description picker.
if ( ! function_exists( 'mb_strlen' ) ) {
	fwrite( STDERR, "SKIP mb tests\n" );
} else {
	sa_ig_load_function( $theme_dir . '/inc/seo.php', 'sa_truncate_to_155' );
	sa_ig_load_function( $theme_dir . '/inc/seo.php', 'sa_seo_has_placeholder' );
	sa_ig_load_function( $theme_dir . '/inc/seo.php', 'sa_seo_city_pick_description' );
	$custom = 'شهرستان اصفهان با میدان نقش جهان، سی‌وسه‌پل، محله جلفا و باغ‌های تاریخی؛ راهنمای رفت‌وآمد، فصل سفر و جاهای دیدنی.';
	$lead   = 'شهرستان اصفهان؛ پرجمعیت‌ترین شهرستان استان اصفهان و مرکز آن.';
	sa_ig_assert( sa_seo_city_pick_description( array( $custom, $lead, '' ) ) === $custom, 'full custom description beats a 60-char excerpt' );
	sa_ig_assert( sa_seo_city_pick_description( array( 'کوتاه', $custom, '' ) ) === $custom, 'stale short custom does not beat a full lead' );
	sa_ig_assert( sa_seo_city_pick_description( array( '', $lead, '' ) ) === $lead, 'falls back to first non-empty' );
	sa_ig_assert( mb_strlen( sa_seo_city_pick_description( array( str_repeat( 'واژه ', 80 ) ) ) ) <= 155, 'truncated to 155' );
	sa_ig_assert( '' === sa_seo_city_pick_description( array( '', '  ' ) ), 'empty when nothing' );
	// 6b. v2.22.76: template descriptions with an empty-data dash are skipped.
	$bad = 'راهنمای شهرستان شهریار؛ جمعیت ۷۴۴٬۲۱۰ نفر (۱۳۹۵)، مساحت — کیلومتر مربع، سال تأسیس ۱۳۵۲ و موقعیت آن در استان تهران.';
	sa_ig_assert( sa_seo_has_placeholder( $bad ), 'placeholder «مساحت — کیلومتر» detected' );
	sa_ig_assert( sa_seo_has_placeholder( 'جمعیت — نفر' ), 'placeholder «جمعیت —» detected' );
	sa_ig_assert( ! sa_seo_has_placeholder( 'یخ در بهشت و بستنی سنتی بکنی — راهنمای خوراکی‌های شیراز' ), 'normal dash punctuation is fine' );
	sa_ig_assert( ! sa_seo_has_placeholder( $custom ), 'full description has no placeholder' );
	sa_ig_assert( sa_seo_city_pick_description( array( $bad, $custom ) ) === $custom, 'placeholder custom falls through to the next candidate' );
	sa_ig_assert( sa_seo_city_pick_description( array( $bad ) ) === '', 'placeholder-only → empty (fallback description takes over)' );
	// 6c. Tagline whitespace.
	sa_ig_load_function( $theme_dir . '/inc/seo.php', 'sa_normalize_blogdescription' );
	sa_ig_assert( 'راهنمای سفر ایران' === sa_normalize_blogdescription( '  راهنمای  سفر   ایران ' ), 'blogdescription double spaces collapsed' );
	sa_ig_assert( "نیم\u{200C}فاصله" === sa_normalize_blogdescription( "نیم\u{200C}فاصله" ), 'ZWNJ untouched' );
}

// 7. robots.txt.
$seo = file_get_contents( $theme_dir . '/inc/seo.php' );
// Exercise the contract instead of coupling the guard to a local variable name.
function sa_seo_plugin_active() { return ! empty( $GLOBALS['ig']['seo_plugin'] ); } // phpcs:ignore
function home_url( $path = '' ) { return 'https://example.test' . $path; } // phpcs:ignore
sa_ig_load_function( $theme_dir . '/inc/seo.php', 'sa_ai_robots_txt' );
$existing_robots = "User-agent: *\nAllow: /\nSitemap: https://example.test/custom-map.xml\n";
$robots_result = sa_ai_robots_txt( $existing_robots, true );
sa_ig_assert( 1 === substr_count( $robots_result, 'Sitemap:' ) && false !== strpos( $robots_result, 'custom-map.xml' ), 'existing Sitemap is preserved without a second declaration' );
sa_ig_assert( $robots_result === sa_ai_robots_txt( $robots_result, true ), 'robots filter is idempotent' );
$lowercase_map = str_replace( 'Sitemap:', 'sitemap:', $existing_robots );
sa_ig_assert( 1 === substr_count( strtolower( sa_ai_robots_txt( $lowercase_map, true ) ), 'sitemap:' ), 'Sitemap detection is case insensitive' );
sa_ig_assert( 1 === substr_count( sa_ai_robots_txt( "User-agent: *\nAllow: /\n", true ), 'Sitemap: https://example.test/wp-sitemap.xml' ), 'missing Sitemap is added exactly once' );
sa_ig_assert( $existing_robots === sa_ai_robots_txt( $existing_robots, false ), 'private site robots remain untouched' );
$GLOBALS['ig']['seo_plugin'] = true;
sa_ig_assert( $existing_robots === sa_ai_robots_txt( $existing_robots, true ), 'SEO plugin robots remain untouched' );
$GLOBALS['ig']['seo_plugin'] = false;
sa_ig_assert( false !== strpos( $seo, 'sa_seo_city_pick_description(' ), 'city description uses the picker' );
// v2.24.22 — قواعد نهایی مالک: خروجی `noindex, follow` فقط با متای HTML؛ بدون Disallow روی /city/.
sa_ig_assert( false !== strpos( $seo, '$robots' . "['noindex'] = true;" ) && false !== strpos( $seo, '$robots' . "['follow']  = true;" ), 'noindex pages emit noindex, follow (crawlable HTML meta)' );
sa_ig_assert( false === strpos( $seo, 'Disallow: /city' ), 'robots.txt never blocks /city/ (noindex needs the crawl)' );
$helpers = file_get_contents( $theme_dir . '/inc/helpers.php' );
sa_ig_assert( false !== strpos( $helpers, 'SA_COUNTY_MIN_INDEX_WORDS' ) && false !== strpos( $helpers, "'low_depth'" ), 'helpers define the 700-word low_depth gate' );
sa_ig_assert( false !== strpos( $seo, "'' !== sa_city_noindex_reason( \$pid )" ), 'sitemap excludes every noindex city (manual too)' );

// 8. R4 guard and bridge.
$rel = file_get_contents( $theme_dir . '/inc/relations.php' );
sa_ig_assert( false !== strpos( $rel, 'function sa_entity_dependant_type(' ), 'dependant helper exists' );
sa_ig_assert( preg_match( '/REST_REQUEST.*?return false;/s', $rel ), 'R4 guard returns false in REST instead of wp_die' );
$bridge = file_get_contents( $theme_dir . '/inc/agent-bridge.php' );
sa_ig_assert( false !== strpos( $bridge, "'sa_agent_has_dependants'" ), 'bridge answers sa_agent_has_dependants' );
sa_ig_assert( strpos( $bridge, "'sa_agent_has_dependants'" ) < strpos( $bridge, '$res = wp_trash_post(' ), 'dependants checked before trash' );
sa_ig_assert( false !== strpos( $bridge, 'sa_flush_relation_cache();' ) && false !== strpos( $bridge, "delete_transient( 'sa_sitemap_thin_city' );" ), 'bridge meta update flushes relation + sitemap caches' );
sa_ig_assert( false !== strpos( $bridge, "\$snap['index_gate']" ), 'bridge GET exposes index_gate' );
sa_ig_assert( false === strpos( substr( $bridge, strpos( $bridge, 'function sa_agent_snapshot_post' ), 2500 ), 'index_gate' ), 'index_gate is not part of backups' );

// 9. agent-ops guards.
$ops = file_get_contents( $theme_dir . '/inc/agent-ops.php' );
foreach ( array( "'owner_approved_theme_update'", "'owner_approved_backup'", 'sa_agent_updraft_recent_ok(', '->upgrade( $slug )', "'sa_agent_need_backup'", "current_user_can( 'update_themes' )" ) as $needle ) {
	sa_ig_assert( false !== strpos( $ops, $needle ), "agent-ops contains {$needle}" );
}
// v2.22.140: داوری نباید با صفر فایل ابری true بدهد.
sa_ig_assert( false !== strpos( $ops, 'entities_missing' ) && false !== strpos( $ops, 'expected_entities' ), 'cloud probe checks entity coverage' );
sa_ig_assert( false !== strpos( $ops, "count( \$out['remote_files'] ) >= count( \$out['expected_entities'] )" ), 'cloud probe requires remote files to cover the entities' );
// v2.22.133: تست واقعی اتصال Drive + اصلاح امن تنظیمات.
sa_ig_assert( false !== strpos( $ops, 'function sa_agent_updraft_drive_test' ), 'drive connection test exists' );
sa_ig_assert( false !== strpos( $ops, "'/updraft/drive-test'" ), 'drive-test route registered' );
sa_ig_assert( false !== strpos( $ops, "'/updraft/settings'" ) && false !== strpos( $ops, 'owner_approved_settings' ), 'settings route needs the owner flag' );
sa_ig_assert( false !== strpos( $ops, 'schedule_backup_database' ), 'settings change rebuilds the real WP-Cron schedule' );
sa_ig_assert( false !== strpos( $ops, "'updraft_delete_local', 'updraft_interval'" ) || false !== strpos( $ops, "array( 'updraft_interval', 'updraft_retain', 'updraft_retain_db', 'updraft_delete_local' )" ), 'settings route only accepts the allowed keys' );
// v2.22.132: سد «پشتیبان بدون ابر» وقتی خدمت ابری پیکربندی شده.
sa_ig_assert( false !== strpos( $ops, 'sa_agent_nocloud_blocked' ), 'nocloud with a configured cloud service is refused' );
sa_ig_assert( false !== strpos( $ops, "owner_approved_nocloud" ), 'nocloud needs an explicit owner flag' );
// v2.22.131: شاهد «No remote despatch» بررسی ابری را رد می‌کند.
sa_ig_assert( false !== strpos( $ops, 'No remote despatch' ) && false !== strpos( $ops, 'log_says_no_remote_despatch' ), 'probe rejects a set whose log says no remote despatch' );
sa_ig_assert( false !== strpos( $ops, 'log_service_lines' ), 'probe reports the service decision lines of the log' );
// v2.22.130: تشخیص خطای لاگ دقیق + منبع خدمت + خواندن لاگ.
sa_ig_assert( false !== strpos( $ops, 'function sa_agent_updraft_log_is_error' ), 'log error detector exists' );
sa_ig_assert( false !== strpos( $ops, 'ERROR_FOR_DIVISION_BY_ZERO' ) && false !== strpos( $ops, 'no errors' ), 'innocent log lines are not counted as errors' );
sa_ig_assert( false !== strpos( $ops, 'service_source' ), 'cloud probe reports where the service list came from' );
sa_ig_assert( false !== strpos( $ops, "'/updraft/log'" ), 'log reader route registered' );
// v2.22.129: بررسی مستند ابری + حذف محلی با نگهبان، و نشانگر پاسخ.
sa_ig_assert( false !== strpos( $ops, 'function sa_agent_updraft_cloud_probe' ), 'cloud probe helper exists' );
sa_ig_assert( false !== strpos( $ops, "OK: Archive " ) && false !== strpos( $ops, "uploaded to " ), 'cloud probe reads the upload confirmation line of the log' );
sa_ig_assert( false !== strpos( $ops, "function sa_agent_rest_updraft_delete_local" ) && false !== strpos( $ops, "'cloud_copy_not_verified'" ), 'local delete is blocked unless the cloud copy is verified' );
sa_ig_assert( false !== strpos( $ops, "'/updraft/cloud'" ) && false !== strpos( $ops, "'/updraft/delete-local'" ), 'cloud + delete-local routes registered' );
sa_ig_assert( false !== strpos( $ops, "'marker'        => 'prune-v129'" ), 'prune response carries a version marker' );
// v2.22.128: سد دوم در حلقهٔ حذف — هر چیزی جز post رد می‌شود.
sa_ig_assert( false !== strpos( $ops, "if ( 'post' !== (string) ( isset( \$d['kind'] ) ? \$d['kind'] : '' ) )" ), 'the delete loop refuses any non-post record' );
// v2.22.127 (شرط مالک): نسخهٔ تنظیمات هرگز حذف نمی‌شود؛ فقط پشتیبان نوشته.
sa_ig_assert( false !== strpos( $ops, "if ( 'post' !== \$kind )" ), 'only post backups are prunable' );
sa_ig_assert( false !== strpos( $ops, 'settings_snapshot_never_pruned' ), 'settings snapshots are reported as protected' );
sa_ig_assert( false !== strpos( $ops, "'prunable_kinds' => array( 'post' )" ), 'prune response declares the prunable kinds' );
// v2.22.126 (شرط مالک): نگه‌داری هرگز تنها نسخهٔ یک نوع تغییر را حذف نمی‌کند.
sa_ig_assert( false !== strpos( $ops, 'kind_has_few_copies' ), 'retention reports the low-count kind it protected' );
sa_ig_assert( false !== strpos( $ops, '$kind_total[ $kind ] <= $per_target' ), 'retention refuses to drop a kind with few copies' );
sa_ig_assert( false !== strpos( $ops, "'protected'" ) && false !== strpos( $ops, "'candidates'" ), 'prune response separates protected records from the delete list' );
sa_ig_assert( false !== strpos( $ops, "'/relations-audit'" ) && false !== strpos( $ops, 'pp.ID IS NULL OR pp.post_status <> \'publish\'' ), 'relations-audit route (read-only) exists' );
sa_ig_assert( false !== strpos( $ops, "'/cache-purge'" ) && false !== strpos( $ops, "do_action( 'litespeed_purge_all'" ) && false !== strpos( $ops, "do_action( 'litespeed_purge_post'" ), 'cache-purge uses the official LiteSpeed hooks' );
$act = file_get_contents( $theme_dir . '/inc/activation.php' );
sa_ig_assert( false !== strpos( $act, "do_action( 'litespeed_purge_all'" ) && strpos( $act, "do_action( 'litespeed_purge_all'" ) > strpos( $act, "update_option( 'sa_child_version'" ), 'theme version change purges the LiteSpeed cache' );
sa_ig_assert( false !== strpos( $seo, "add_filter( 'option_blogdescription', 'sa_normalize_blogdescription' );" ), 'tagline filter hooked' );
sa_ig_assert( false === stripos( $ops, 'delete_theme' ) && false === stripos( $ops, "'DELETE'" ), 'agent-ops never deletes' );
$functions = file_get_contents( $theme_dir . '/functions.php' );
sa_ig_assert( false !== strpos( $functions, "'inc/agent-ops.php'" ), 'agent-ops is loaded' );
sa_ig_assert( strpos( $functions, "'inc/agent-ops.php'" ) < strpos( $functions, "'inc/github-updater.php'" ), 'loaded in the include list' );

// 10. v2.22.78: /blog/ (posts page) has exactly one H1.
$home = file_get_contents( $theme_dir . '/home.php' );
sa_ig_assert( 1 === substr_count( $home, '<h1' ), 'home.php prints exactly one H1' );
sa_ig_assert( false !== strpos( $home, "get_option( 'page_for_posts' )" ), 'H1 is the posts page title' );

// 11. v2.22.90: county uncropped cover size + agent media upload magic-byte detector.
if ( ! function_exists( 'sa_cover_image_size' ) ) {
	sa_ig_load_function( $theme_dir . '/inc/helpers.php', 'sa_cover_image_size' );
}
$GLOBALS['ig']['posts'][901] = new SA_IG_Post( 901, 'city', 'kashan' );
$GLOBALS['ig']['posts'][902] = new SA_IG_Post( 902, 'province', 'isfahan' );
sa_ig_assert( 'sa-county-cover' === sa_cover_image_size( 901 ), 'city uses uncropped sa-county-cover size' );
sa_ig_assert( 'sa-hero' === sa_cover_image_size( 902 ), 'province keeps sa-hero unless overridden' );

sa_ig_load_function( $theme_dir . '/inc/agent-ops.php', 'sa_agent_detect_image_mime' );
sa_ig_assert( 'image/webp' === sa_agent_detect_image_mime( "RIFF\x20\x00\x00\x00WEBPVP8X12345678" ), 'valid WebP header detected' );
sa_ig_assert( 'image/jpeg' === sa_agent_detect_image_mime( "\xFF\xD8\xFF\xE00123456789abcdef" ), 'valid JPEG header detected' );
sa_ig_assert( 'image/png' === sa_agent_detect_image_mime( "\x89PNG\r\n\x1a\n0123456789ab" ), 'valid PNG header detected' );
sa_ig_assert( '' === sa_agent_detect_image_mime( '<html>not an image</html>' ), 'HTML payload rejected by media detector' );
sa_ig_assert( false !== strpos( $ops, "'/media'" ) && false !== strpos( $ops, "current_user_can( 'upload_files' )" ), 'media route requires upload_files capability' );
$update_start = strpos( $bridge, 'function sa_agent_update_post(' );
$update_end   = strpos( $bridge, 'function sa_agent_draft_copy(', $update_start );
$update_body  = false !== $update_start && false !== $update_end ? substr( $bridge, $update_start, $update_end - $update_start ) : '';
sa_ig_assert( false !== strpos( $bridge, "if ( '_thumbnail_id' === \$key )" ), 'agent metadata policy permits the featured-image pointer' );
$stale_check = strpos( $update_body, "if ( \$expected !== \$before['modified_gmt'] )" );
// v2.22.120: نوشتنِ نوشته پشتیبان افتراقی می‌گیرد (sa_agent_create_diff_backup → sa_agent_create_backup).
$backup_call = strpos( $update_body, 'sa_agent_create_diff_backup(' );
sa_ig_assert( false !== $backup_call, 'the post write takes a diff backup (v2.22.120)' );
$meta_write  = strpos( $update_body, 'update_post_meta(' );
sa_ig_assert( false !== $stale_check && false !== $backup_call && $stale_check < $backup_call, 'concurrency check runs before a post backup/write' );
sa_ig_assert( false !== $backup_call && false !== $meta_write && $backup_call < $meta_write, 'post backup is made before assigning _thumbnail_id' );

echo "OK: index gate + critical fixes (2.22.75–2.22.90)\n";

<?php
/**
 * Standalone regression guard for v2.41.0 county <title> & meta description CTR upgrade.
 *
 * Runs with plain `php` (no WordPress runtime required).
 *
 * @package Sarzaminaryan_Child
 */

declare(strict_types=1);

$theme_dir = dirname( __DIR__ );
$failed    = 0;

function sa_v241_assert( bool $cond, string $msg ): void {
	global $failed;
	if ( ! $cond ) {
		fwrite( STDERR, "FAIL: {$msg}\n" );
		++$failed;
	}
}

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', $theme_dir . '/' );
}
if ( ! defined( 'OBJECT' ) ) {
	define( 'OBJECT', 'OBJECT' );
}
if ( ! defined( 'SA_CHILD_URI' ) ) {
	define( 'SA_CHILD_URI', 'https://sarzaminaryan.ir/wp-content/themes/sarzaminaryan-child/' );
}
if ( ! defined( 'SA_CHILD_VERSION' ) ) {
	define( 'SA_CHILD_VERSION', '2.41.0' );
}

// Minimal WP + theme stubs for direct function testing of inc/seo.php.
function add_filter( $t, $c, $p = 10, $a = 1 ) {}
function add_action( $t, $c, $p = 10, $a = 1 ) {}
function wp_strip_all_tags( $s ) {
	return strip_tags( (string) $s );
}
function strip_shortcodes( $s ) {
	return (string) $s;
}
function get_the_title( $id = 0 ) {
	$map = $GLOBALS['sa_v241_titles'] ?? array();
	return $map[ (int) $id ] ?? '';
}
function sa_county_name( $id, $with_prefix = true ) {
	$t = get_the_title( $id );
	$t = trim( (string) preg_replace( '~^شهرستان[\s\x{200C}]+~u', '', $t ) );
	return $with_prefix ? 'شهرستان ' . $t : $t;
}
function sa_2026_num( $val ) {
	$en = array( '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ',' );
	$fa = array( '۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹', '٬' );
	if ( is_numeric( $val ) ) {
		$val = number_format( (int) $val );
	}
	return str_replace( $en, $fa, (string) $val );
}
function sa_2026_census_label( $pop, $year ) {
	$en = array( '0', '1', '2', '3', '4', '5', '6', '7', '8', '9' );
	$fa = array( '۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹' );
	return array(
		'number' => sa_2026_num( (int) preg_replace( '/[^0-9]/', '', (string) $pop ) ),
		'year'   => str_replace( $en, $fa, (string) $year ),
	);
}
function sa_county_profile_data( $id ) {
	$map = $GLOBALS['sa_v241_profiles'] ?? array();
	return $map[ (int) $id ] ?? array();
}

require_once $theme_dir . '/inc/seo.php';

// 1. Static source contracts.
$seo_src = file_get_contents( $theme_dir . '/inc/seo.php' );
sa_v241_assert( false !== strpos( $seo_src, 'function sa_seo_city_title(' ), 'inc/seo.php defines sa_seo_city_title()' );
sa_v241_assert( false !== strpos( $seo_src, 'function sa_seo_is_boilerplate_city_desc(' ), 'inc/seo.php defines sa_seo_is_boilerplate_city_desc()' );
sa_v241_assert( false !== strpos( $seo_src, 'function sa_seo_city_data_description(' ), 'inc/seo.php defines sa_seo_city_data_description()' );
sa_v241_assert( false !== strpos( $seo_src, 'return sa_seo_city_title(' ), 'sa_seo_title() delegates county titles to sa_seo_city_title()' );

// 2. County <title> formatting & length bounds.
$t_andika = sa_seo_city_title( 'اندیکا', 'خوزستان' );
sa_v241_assert(
	'شهرستان اندیکا کجاست؟ جمعیت، نقشه و جاهای دیدنی (خوزستان)' === $t_andika,
	"standard county title exact match (got: {$t_andika})"
);
sa_v241_assert( mb_strlen( $t_andika, 'UTF-8' ) <= 60, 'standard county title <= 60 chars (v2.55.46)' );
sa_v241_assert( false === mb_strpos( $t_andika, 'سرزمین آریان' ), 'county title carries no brand (v2.55.46)' );

// County === Province deduplication (no «(تهران)»).
$t_tehran = sa_seo_city_title( 'تهران', 'تهران' );
sa_v241_assert(
	'شهرستان تهران کجاست؟ جمعیت، نقشه و جاهای دیدنی' === $t_tehran,
	"same-as-province county omits duplicate province parens (got: {$t_tehran})"
);
sa_v241_assert( false === mb_strpos( $t_tehran, '(تهران)' ), 'tehran title has no redundant (تهران)' );

// Long county + long province must stay compact (≤ 60 chars, v2.55.46).
$t_long = sa_seo_city_title( 'شاهین‌شهر و میمه', 'چهارمحال و بختیاری' );
sa_v241_assert( mb_strlen( $t_long, 'UTF-8' ) <= 60, "long county+province title stays <= 60 chars (got: {$t_long})" );
sa_v241_assert( false !== mb_strpos( $t_long, 'کجاست؟' ), 'long county title still leads with کجاست؟' );

// Strips accidental leading prefixes.
$t_pref = sa_seo_city_title( 'شهرستان اندیمشک', 'استان خوزستان' );
sa_v241_assert( false === mb_strpos( $t_pref, 'شهرستان شهرستان' ), 'no duplicate شهرستان prefix' );
sa_v241_assert( false === mb_strpos( $t_pref, '(استان ' ), 'no duplicate استان prefix inside parens' );

// 3. Boilerplate detection.
sa_v241_assert(
	sa_seo_is_boilerplate_city_desc( 'شهرستان اندیکا با مرکزیت قلعه خواجه، یکی از شهرستان‌های خوزستان با جغرافیای ویژه است.' ),
	'detects «با جغرافیای ویژه است» boilerplate'
);
sa_v241_assert(
	sa_seo_is_boilerplate_city_desc( 'شهرستان رشتخوار با مرکزیت رشتخوار، یکی از شهرستان‌های خراسان رضوی با پیشینه و جغرافیای ویژه است.' ),
	'detects «با پیشینه و جغرافیای ویژه است» boilerplate'
);
sa_v241_assert(
	sa_seo_is_boilerplate_city_desc( 'شهرستان فرخ‌شهر در استان چهارمحال و بختیاری؛ راهنمای سفر، دیدنی‌ها، سوغات، مسیر دسترسی و اطلاعات جمعیتی با تمرکز بر مرکز شهرستان فرخ‌شهر.' ),
	'detects «با تمرکز بر مرکز شهرستان» boilerplate'
);
sa_v241_assert(
	! sa_seo_is_boilerplate_city_desc( 'شهرستان خرم‌آباد؛ دیار فلک‌الافلاک، دریاچه کیو، پل شکسته و صخره‌های مخمله؛ مرکز لرستان و پرجمعیت‌ترین شهرستان استان.' ),
	'unique editorial county description is NOT flagged as boilerplate'
);

// 4. Structured data-driven county description.
$GLOBALS['sa_v241_titles']   = array(
	101 => 'شهرستان اندیکا',
	102 => 'شهرستان اهواز',
	103 => 'شهرستان شاهین‌شهر و میمه',
);
$GLOBALS['sa_v241_profiles'] = array(
	101 => array(
		'province_name'    => 'استان خوزستان',
		'center_fa'        => 'قلعه خواجه',
		'distance_km'      => '121',
		'population'       => '48000',
		'population_year'  => '1395',
		'population_shown' => true,
		'best_season'      => 'اسفند تا اردیبهشت',
	),
	102 => array(
		'province_name'    => 'استان خوزستان',
		'center_fa'        => 'اهواز',
		'distance_km'      => '0',
		'population'       => '1300000',
		'population_year'  => '',
		'population_shown' => false,
		'best_season'      => 'آذر تا فروردین',
	),
	103 => array(
		'province_name'    => 'استان چهارمحال و بختیاری',
		'center_fa'        => 'شاهین‌شهر',
		'distance_km'      => '245',
		'population'       => '234667',
		'population_year'  => '1395',
		'population_shown' => true,
		'best_season'      => 'بهار و پاییز معتدل و دلپذیر کوهستانی',
	),
);

$d101 = sa_seo_city_data_description( 101 );
sa_v241_assert( '' !== $d101 && mb_strlen( $d101, 'UTF-8' ) >= 70 && mb_strlen( $d101, 'UTF-8' ) <= 155, "andika data desc length 70..155 (len=" . mb_strlen( $d101, 'UTF-8' ) . "): {$d101}" );
sa_v241_assert( false !== mb_strpos( $d101, 'شهرستان اندیکا در استان خوزستان' ), 'andika desc includes province' );
sa_v241_assert( false !== mb_strpos( $d101, 'قلعه خواجه' ), 'andika desc includes capital when distinct from county' );
sa_v241_assert( false !== mb_strpos( $d101, '۱۲۱ کیلومتری مرکز استان' ), 'andika desc includes positive distance' );
sa_v241_assert( false !== mb_strpos( $d101, '۴۸٬۰۰۰ نفر' ) && false !== mb_strpos( $d101, '۱۳۹۵' ), 'andika desc includes verified census population + year' );
sa_v241_assert( ! sa_seo_has_placeholder( $d101 ), 'andika desc has no placeholder' );

$d102 = sa_seo_city_data_description( 102 );
sa_v241_assert( '' !== $d102 && mb_strlen( $d102, 'UTF-8' ) <= 155, "ahvaz data desc <= 155: {$d102}" );
sa_v241_assert( false === mb_strpos( $d102, '۰ کیلومتر' ), 'ahvaz desc NEVER prints 0 کیلومتر' );
sa_v241_assert( false === mb_strpos( $d102, 'مرکز: اهواز' ), 'ahvaz desc omits redundant center when center === county' );
sa_v241_assert( false === mb_strpos( $d102, 'جمعیت' ), 'ahvaz desc respects population_shown=false rule (no population without census year)' );

$d103 = sa_seo_city_data_description( 103 );
sa_v241_assert( '' !== $d103 && mb_strlen( $d103, 'UTF-8' ) <= 155, "long county data desc <= 155 (len=" . mb_strlen( $d103, 'UTF-8' ) . "): {$d103}" );
sa_v241_assert( false !== mb_strpos( $d103, 'جاهای دیدنی' ), 'long county desc retains جاهای دیدنی CTA' );

if ( $failed > 0 ) {
	fwrite( STDERR, "FAILED {$failed} assertions.\n" );
	exit( 1 );
}

echo "PASS: v2.41.0 county title & meta description CTR guard (all assertions passed)\n";

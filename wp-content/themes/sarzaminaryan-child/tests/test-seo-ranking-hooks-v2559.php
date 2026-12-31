<?php
/**
 * Standalone regression guard for v2.55.9 ranking & comparison CTR hooks
 * in county/province <title> and meta descriptions.
 *
 * Runs with plain `php` (no WordPress runtime required).
 *
 * @package Sarzaminaryan_Child
 */

declare(strict_types=1);

$theme_dir = dirname( __DIR__ );
$failed    = 0;

function sa_v2559_assert( bool $cond, string $msg ): void {
	global $failed;
	if ( ! $cond ) {
		fwrite( STDERR, "FAIL: {$msg}\n" );
		++$failed;
	}
}

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', $theme_dir . '/' );
}
if ( ! defined( 'SA_CHILD_URI' ) ) {
	define( 'SA_CHILD_URI', 'https://sarzaminaryan.ir/wp-content/themes/sarzaminaryan-child/' );
}
if ( ! defined( 'SA_CHILD_VERSION' ) ) {
	define( 'SA_CHILD_VERSION', '2.55.9' );
}

function add_filter( $t, $c, $p = 10, $a = 1 ) {}
function add_action( $t, $c, $p = 10, $a = 1 ) {}
function wp_strip_all_tags( $s ) {
	return strip_tags( (string) $s );
}
function strip_shortcodes( $s ) {
	return (string) $s;
}

require_once $theme_dir . '/inc/seo.php';

// 1. Source contract checks.
$seo_src = (string) file_get_contents( $theme_dir . '/inc/seo.php' );
foreach ( array( 'function sa_seo_ranking_hook(', 'function sa_seo_city_rank_description(', 'function sa_seo_province_rank_description(' ) as $needle ) {
	sa_v2559_assert( false !== strpos( $seo_src, $needle ), "inc/seo.php defines {$needle}" );
}

// 2. County dual hook (Bushehr: #51 pop, #4 literacy).
$bushehr_rank = array(
	'level'      => 'county',
	'slug'       => 'bushehr-county',
	'pop'        => array( 'key' => 'population', 'rank' => 51, 'total' => 429, 'short' => 'جمعیت', 'top1' => 'پرجمعیت‌ترین شهرستان ایران' ),
	'prov_pop'   => array( 'rank' => 1, 'total' => 10 ),
	'best'       => array( 'key' => 'literacy_rate', 'rank' => 4, 'total' => 429, 'short' => 'باسوادی', 'top1' => 'باسوادترین شهرستان ایران' ),
	'best_alt'   => array( 'key' => 'literacy_rate', 'rank' => 4, 'total' => 429, 'short' => 'باسوادی', 'top1' => 'باسوادترین شهرستان ایران' ),
	'second_alt' => array( 'key' => 'higher_education_share', 'rank' => 7, 'total' => 429, 'short' => 'تحصیلات عالی', 'top1' => 'تحصیل‌کرده‌ترین شهرستان ایران' ),
	'indicators' => 25,
);
$t_bu = sa_seo_city_title( 'بوشهر', 'بوشهر', 'سرزمین آریان', $bushehr_rank );
sa_v2559_assert( mb_strlen( $t_bu, 'UTF-8' ) <= 60, "bushehr title <= 60 chars (v2.55.46): {$t_bu}" );
sa_v2559_assert( false !== mb_strpos( $t_bu, 'کجاست؟' ), "bushehr title keeps کجاست؟: {$t_bu}" );
sa_v2559_assert( false !== mb_strpos( $t_bu, '۵۱' ) && false !== mb_strpos( $t_bu, '۴ باسوادی' ), "bushehr title showcases #51 pop and #4 literacy: {$t_bu}" );
sa_v2559_assert( false === mb_strpos( $t_bu, 'سرزمین آریان' ), "bushehr title drops the brand (v2.55.46): {$t_bu}" );

$d_bu = sa_seo_city_rank_description( 'بوشهر', 'بوشهر', $bushehr_rank );
sa_v2559_assert( mb_strlen( $d_bu, 'UTF-8' ) <= 155 && mb_strlen( $d_bu, 'UTF-8' ) >= 70, "bushehr meta len 70..155: {$d_bu}" );
sa_v2559_assert( false !== mb_strpos( $d_bu, 'رتبه ۵۱ جمعیت در ۴۲۹ شهرستان' ), "bushehr meta has pop rank: {$d_bu}" );
sa_v2559_assert( false !== mb_strpos( $d_bu, '۴ باسوادی' ) && false !== mb_strpos( $d_bu, '۲۵ شاخص' ), "bushehr meta has standout + 25 indicators: {$d_bu}" );

// 3. County pop-led hook (Tabriz: #6 pop).
$tabriz_rank = array(
	'level'      => 'county',
	'slug'       => 'tabriz',
	'pop'        => array( 'key' => 'population', 'rank' => 6, 'total' => 429, 'short' => 'جمعیت', 'top1' => 'پرجمعیت‌ترین شهرستان ایران' ),
	'prov_pop'   => array( 'rank' => 1, 'total' => 21 ),
	'best'       => array( 'key' => 'population', 'rank' => 6, 'total' => 429, 'short' => 'جمعیت', 'top1' => 'پرجمعیت‌ترین شهرستان ایران' ),
	'best_alt'   => array( 'key' => 'urban_share', 'rank' => 20, 'total' => 429, 'short' => 'شهرنشینی', 'top1' => 'شهری‌ترین شهرستان ایران' ),
	'second_alt' => array( 'key' => 'antiquity', 'rank' => 21, 'total' => 98, 'short' => 'اصالت', 'top1' => 'قدیمی‌ترین شهرستان ایران' ),
	'indicators' => 25,
);
$t_tb = sa_seo_city_title( 'تبریز', 'آذربایجان شرقی', 'سرزمین آریان', $tabriz_rank );
sa_v2559_assert( mb_strlen( $t_tb, 'UTF-8' ) <= 60, "tabriz title <= 60 chars (v2.55.46): {$t_tb}" );
sa_v2559_assert( false !== mb_strpos( $t_tb, 'رتبه ۶' ) && false !== mb_strpos( $t_tb, '۲۵ شاخص' ), "tabriz title showcases #6 + 25 indicators: {$t_tb}" );

// 4. Province #1 superlative hook (Hormozgan: warmest province in Iran).
$hormozgan_rank = array(
	'level'      => 'province',
	'slug'       => 'hormozgan',
	'pop'        => array( 'key' => 'population', 'rank' => 15, 'total' => 31, 'short' => 'جمعیت', 'top1' => 'پرجمعیت‌ترین استان' ),
	'best'       => array( 'key' => 'annual_mean_temp_c', 'rank' => 1, 'total' => 31, 'short' => 'گرما', 'top1' => 'گرم‌ترین استان ایران' ),
	'best_alt'   => array( 'key' => 'annual_mean_temp_c', 'rank' => 1, 'total' => 31, 'short' => 'گرما', 'top1' => 'گرم‌ترین استان ایران' ),
	'second_alt' => array( 'key' => 'world_honors_total', 'rank' => 4, 'total' => 31, 'short' => 'افتخارات جهانی', 'top1' => 'پرافتخارترین استان' ),
	'indicators' => 43,
);
$t_hz = sa_seo_province_title( 'هرمزگان', 'سرزمین آریان', $hormozgan_rank );
sa_v2559_assert( mb_strlen( $t_hz, 'UTF-8' ) <= 60, "hormozgan title <= 60 chars (v2.55.46): {$t_hz}" );
sa_v2559_assert( false !== mb_strpos( $t_hz, 'گرم‌ترین استان ایران' ) && false !== mb_strpos( $t_hz, 'رتبه ۱۵ جمعیت' ), "hormozgan title showcases #1 warmest + #15 pop: {$t_hz}" );

$d_hz = sa_seo_province_rank_description( 'هرمزگان', $hormozgan_rank );
sa_v2559_assert( mb_strlen( $d_hz, 'UTF-8' ) <= 155 && mb_strlen( $d_hz, 'UTF-8' ) >= 70, "hormozgan meta len 70..155: {$d_hz}" );
sa_v2559_assert( false !== mb_strpos( $d_hz, 'گرم‌ترین استان ایران' ) && false !== mb_strpos( $d_hz, '۴۳ شاخص' ), "hormozgan meta has superlative + 43 indicators: {$d_hz}" );

// 5. Backward compatibility when ranking is null.
$t_legacy = sa_seo_city_title( 'اندیکا', 'خوزستان' );
sa_v2559_assert( 'شهرستان اندیکا کجاست؟ جمعیت، نقشه و جاهای دیدنی (خوزستان)' === $t_legacy, 'legacy city title has no brand and <= 60 chars (v2.55.46)' );
$t_legacy_p = sa_seo_province_title( 'هرمزگان' );
sa_v2559_assert( 'استان هرمزگان کجاست؟ نقشه، شهرستان‌ها و جاهای دیدنی' === $t_legacy_p, 'legacy province title has no brand (v2.55.46)' );

if ( $failed > 0 ) {
	fwrite( STDERR, "FAILED {$failed} assertions.\n" );
	exit( 1 );
}

echo "PASS: v2.55.9 ranking & comparison SEO hooks (all assertions passed)\n";

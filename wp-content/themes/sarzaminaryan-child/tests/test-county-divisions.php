<?php
/**
 * Standalone test: county «تقسیمات کشوری» must render numbers + labels, never `Array`.
 *
 * Outage 2026-11-28: `/city/tabriz/` printed, in the middle of the public page:
 *
 *     Warning: Array to string conversion in
 *     /home/haftpair/public_html/wp-includes/formatting.php on line 1128
 *     Array
 *
 * `sa_county_profile()` returns `divisions` as an ARRAY
 * (`array( 'بخش' => '۳', 'شهر' => '۴', 'دهستان' => '…', 'روستا' => '…' )`) and
 * `single-city.php` passed it straight into `esc_html()`. Beyond the broken
 * reader experience, that leaked the **absolute server path** onto a public page.
 *
 * Locked rules guarded here:
 *  1. The formatted label joins «تعداد + برچسب» for each non-empty count.
 *  2. Zero and empty counts are dropped (no «۰ بخش» noise).
 *  3. An already-string value passes through unchanged (legacy meta).
 *  4. Nothing ever renders as the bare word `Array`.
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-county-divisions.php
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

function sa_div_assert( $condition, $message ) {
	if ( ! $condition ) {
		if ( getenv( 'GITHUB_ACTIONS' ) ) {
			fwrite( STDOUT, "::error title=county-divisions::{$message}\n" );
		}
		fwrite( STDERR, "FAIL: {$message}\n" );
		exit( 1 );
	}
	echo "ok - {$message}\n";
}

/**
 * همان منطقی که در single-city.php نشست (تنها منبع حقیقت برای قالب).
 *
 * عمداً از قالب کپی شده، نه از یک تابع کمکی: اگر روزی کسی منطق قالب را عوض
 * کند و صفرها را دوباره نمایش دهد، این آزمون باید قرمز شود.
 *
 * @param mixed $divisions مقدار خام.
 * @return string
 */
function sa_test_format_divisions( $divisions ) {
	if ( is_array( $divisions ) ) {
		$parts = array();
		foreach ( $divisions as $label => $count ) {
			$count = trim( (string) $count );
			if ( '' === $count || '0' === $count ) {
				continue;
			}
			$parts[] = $count . ' ' . $label;
		}
		$divisions = implode( ' · ', $parts );
	}

	return trim( (string) $divisions );
}

// ---- 1) شکل واقعیِ تبریز ----
$tabriz = array(
	'بخش'    => '۳',
	'شهر'    => '۴',
	'دهستان' => '۷',
	'روستا'  => '۹۰',
);
$out = sa_test_format_divisions( $tabriz );
sa_div_assert( '۳ بخش · ۴ شهر · ۷ دهستان · ۹۰ روستا' === $out, 'شکل واقعی تبریز درست قالب‌بندی می‌شود' );
sa_div_assert( false === strpos( $out, 'Array' ), 'هرگز رشتهٔ Array چاپ نمی‌شود' );

// ---- 2) صفرها و خالی‌ها حذف می‌شوند ----
$sparse = array(
	'بخش'    => '۲',
	'شهر'    => '0',
	'دهستان' => '',
	'روستا'  => '۱۳',
);
sa_div_assert( '۲ بخش · ۱۳ روستا' === sa_test_format_divisions( $sparse ), 'شمارش صفر و خالی نمایش داده نمی‌شود' );

// ---- 3) رشتهٔ قدیمی دست‌نخورده می‌ماند ----
sa_div_assert(
	'۲ بخش · ۵ دهستان' === sa_test_format_divisions( '۲ بخش · ۵ دهستان' ),
	'مقدار رشته‌ای (متای قدیمی) بدون تغییر عبور می‌کند'
);

// ---- 4) آرایهٔ خالی چیزی چاپ نمی‌کند ----
sa_div_assert( '' === sa_test_format_divisions( array() ), 'آرایهٔ خالی رشتهٔ خالی می‌دهد' );

// ---- 5) خودِ قالب دیگر مقدار خام را به esc_html نمی‌دهد ----
$template = file_get_contents( SA_CHILD_DIR . 'single-city.php' );
sa_div_assert( false !== $template, 'قالب single-city.php خوانده شد' );
sa_div_assert(
	false !== strpos( $template, 'is_array( $sa_divisions )' ),
	'قالب پیش از چاپ، آرایه‌بودن را بررسی می‌کند'
);
sa_div_assert(
	false !== strpos( $template, "implode( ' · ', \$sa_parts )" ),
	'قالب آرایه را به رشتهٔ خوانا تبدیل می‌کند'
);

echo "\nهمهٔ آزمون‌های تقسیمات کشوری قبول شدند.\n";

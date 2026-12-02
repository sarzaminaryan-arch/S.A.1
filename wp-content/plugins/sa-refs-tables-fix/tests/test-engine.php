<?php
/**
 * تست موتور افزونهٔ sa-refs-tables-fix — اجرا با PHP CLI (بدون وردپرس).
 *
 * فیکسچرهای `fixtures.json` ورودی/خروجیِ awaited و شمارش‌های هر مورد را دارند؛
 * این تست برابری موتور PHP را با همان‌ها می‌سنجد و چند سنجهٔ سرراست هم اضافه دارد.
 *
 * اجرا: php tests/test-engine.php
 *
 * @package SA_Refs_Tables_Fix
 */

error_reporting( E_ALL );
define( 'ABSPATH', __DIR__ . '/' );

// Stubهای حداقلی وردپرس برای بارگذاری فایل افزونه در CLI.
function add_action() {}
function register_activation_hook() {}

require __DIR__ . '/../sa-refs-tables-fix.php';

$fixtures = json_decode( (string) file_get_contents( __DIR__ . '/fixtures.json' ), true );
if ( ! is_array( $fixtures ) ) {
	echo "FAIL: fixtures.json خوانده نشد\n";
	exit( 1 );
}

$home  = 'sarzaminaryan.ir';
$fail  = 0;
$clean = '<p>ماسوله روستایی پلکانی در گیلان است و خانه‌هایش روی کوه ساخته شده‌اند.</p>';

foreach ( $fixtures as $f ) {
	$mode  = isset( $f['mode'] ) ? $f['mode'] : 'list';
	list( $out, $stats ) = SA_Refs_Tables_Fix::clean( $f['input'], $mode, $home );
	if ( $out !== $f['expected'] ) {
		echo "FAIL clean: {$f['name']}\n--- got ---\n{$out}\n--- want ---\n{$f['expected']}\n";
		$fail++;
	} else {
		echo "PASS clean: {$f['name']}\n";
	}
	foreach ( array( 'sups', 'links_unwrapped', 'tables_converted', 'tables_removed', 'headings_removed' ) as $k ) {
		$want = isset( $f['stats'][ $k ] ) ? (int) $f['stats'][ $k ] : 0;
		if ( (int) $stats[ $k ] !== $want ) {
			echo "FAIL stats[{$k}]: {$f['name']} (got {$stats[$k]}, want {$want})\n";
			$fail++;
		}
	}
}

// سنجه‌های سرراست: تشخیص پانویسِ فقط‌رقمی.
$sup_cases = array(
	array( '<a href="https://x.ir/">1</a>', true ),
	array( '<a href="https://x.ir/">۱</a>', true ),
	array( '3)', true ),
	array( '[۴]', true ),
	array( '1,2', true ),
	array( '۲ -', true ),
	array( '۲ ۲', true ),
	array( 'م²', false ),
	array( '۱۴۰۵', false ),
	array( '', false ),
	array( 'ویکی‌پدیا', false ),
);
foreach ( $sup_cases as $i => $c ) {
	$got = SA_Refs_Tables_Fix::is_digit_only_sup( $c[0] );
	if ( $got !== $c[1] ) {
		echo "FAIL is_digit_only_sup #{$i}: {$c[0]}\n";
		$fail++;
	} else {
		echo "PASS is_digit_only_sup #{$i}\n";
	}
}

// تشخیص لینک بیرونی.
$url_cases = array(
	array( 'https://fa.wikipedia.org/wiki/X', true ),
	array( 'http://maps.google.com/?q=1', true ),
	array( '/city/ahvaz/', false ),
	array( 'https://sarzaminaryan.ir/city/ahvaz/', false ),
	array( 'https://www.sarzaminaryan.ir/x', false ),
	array( 'mailto:a@b.ir', false ),
	array( '#sa-ref-3', false ),
	array( 'https://sarzaminaryan-ir.evil.example/', true ),
);
foreach ( $url_cases as $i => $c ) {
	$got = SA_Refs_Tables_Fix::is_external_url( $c[0], $home );
	if ( $got !== $c[1] ) {
		echo "FAIL is_external_url #{$i}: {$c[0]}\n";
		$fail++;
	} else {
		echo "PASS is_external_url #{$i}\n";
	}
}

// تبدیل جدول → موارد فهرست.
$items = SA_Refs_Tables_Fix::table_items(
	'<table><thead><tr><th>فصل</th><th>ویژگی</th><th>پیشنهاد</th></tr></thead><tbody>'
	. '<tr><td>بهار</td><td>معتدل</td><td>کمپ</td></tr><tr><td>زمستان</td><td>سرد</td><td></td></tr></tbody></table>'
);
$want_items = array( '<strong>بهار</strong>: معتدل — کمپ', '<strong>زمستان</strong>: سرد' );
if ( $items !== $want_items ) {
	echo 'FAIL table_items: ' . (string) json_encode( $items, JSON_UNESCAPED_UNICODE ) . "\n";
	$fail++;
} else {
	echo "PASS table_items\n";
}

// متن بدون هیچ الگو باید بایت‌به‌بایت دست‌نخورده بماند (تغییرناپذیریِ صفحه‌های تمیز).
list( $same, $same_stats ) = SA_Refs_Tables_Fix::clean( $clean, 'list', $home );
if ( $same !== $clean || array_sum( $same_stats ) !== 0 ) {
	echo "FAIL clean-text-untouched\n";
	$fail++;
} else {
	echo "PASS clean-text-untouched\n";
}

// idempotency: اجرای دوباره تغییری نمی‌کند.
list( $once, $_ ) = SA_Refs_Tables_Fix::clean( $fixtures[9]['input'], 'list', $home );
list( $twice, $_ ) = SA_Refs_Tables_Fix::clean( $once, 'list', $home );
if ( $twice !== $once ) {
	echo "FAIL idempotency\n";
	$fail++;
} else {
	echo "PASS idempotency\n";
}

// هیچ نویسهٔ نگهبانِ موتور در خروجی نماند.
list( $sent, $_ ) = SA_Refs_Tables_Fix::clean( '<p>الف<sup class="sa-cite"><a href="https://x.ir/">1</a></sup>.<sup class="sa-cite"><a href="https://x.ir/">2</a></sup> ب</p>', 'list', $home );
if ( false !== strpos( $sent, "\x02" ) || false !== strpos( $sent, "\x03" ) || false !== strpos( $sent, "\x04" ) || false !== stripos( $sent, '<sup' ) ) {
	echo "FAIL sentinel-leak: {$sent}\n";
	$fail++;
} else {
	echo "PASS sentinel-leak\n";
}

// حالت نامعتبر جدول به پیش‌فرض «فهرست» می‌افتد.
list( $mode_out, $_ ) = SA_Refs_Tables_Fix::clean( '<table><tr><td>الف</td><td>ب</td></tr></table>', 'bogus', $home );
if ( false === strpos( $mode_out, '<ul class="wp-block-list">' ) ) {
	echo "FAIL invalid-mode-fallback\n";
	$fail++;
} else {
	echo "PASS invalid-mode-fallback\n";
}

echo $fail ? "FAILURES: {$fail}\n" : "ALL PASS\n";
exit( $fail ? 1 : 0 );

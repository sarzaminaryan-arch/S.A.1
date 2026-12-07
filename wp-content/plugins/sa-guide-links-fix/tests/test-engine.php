<?php
/**
 * سنجش موتور افزونهٔ sa-guide-links-fix در CLI (بدون وردپرس).
 *
 * اجرا: php wp-content/plugins/sa-guide-links-fix/tests/test-engine.php
 *
 * @package SA_Guide_Links_Fix
 */

error_reporting( E_ALL );
define( 'ABSPATH', '/tmp/' );

// بارگذاری فقط تعریف کلاس (بدون add_action/register_activation_hook وردپرسی).
$src = file_get_contents( __DIR__ . '/../sa-guide-links-fix.php' );
$src = preg_replace( '/add_action\s*\(.*?\);\s*/s', '', $src );
$src = preg_replace( '/register_activation_hook\s*\(.*?\);\s*/s', '', $src );
$src = preg_replace( '/^<\?php\s*/', '', $src, 1 );
eval( $src );

$fail = 0;
function check( $cond, $label ) {
	global $fail;
	if ( $cond ) {
		echo "PASS: $label\n";
	} else {
		$fail++;
		echo "FAIL: $label\n";
	}
}

$home = 'sarzaminaryan.ir';
$map = array_merge( SA_Guide_Links_Fix::guide_map(), SA_Guide_Links_Fix::path_fixes() );
$dead = SA_Guide_Links_Fix::dead_attraction_slugs();

// ۱) بازنویسی راهنما به مسیر نهایی.
$stats = array();
$out = SA_Guide_Links_Fix::rewrite_links(
	'<p>ببینید <a href="/first-aid-kit-checklist/">جعبه کمک‌های اولیه</a> را.</p>',
	$map, $dead, $home, $stats
);
check( false !== strpos( $out, '/travel-guide/first-aid-kit-checklist/' ), 'guide slug rewritten to final URL' );
check( 1 === $stats['rewritten'], 'rewritten counter = 1' );

// ۲) لینک مطلق هم‌میزبان هم اصلاح می‌شود و اسکیما حفظ می‌شود.
$stats = array();
$out = SA_Guide_Links_Fix::rewrite_links(
	'<a href="https://sarzaminaryan.ir/sleeping-bag-guide/">کیسه خواب</a>',
	$map, $dead, $home, $stats
);
check( false !== strpos( $out, '/travel-guide/sleeping-bag-guide/' ), 'absolute same-host guide rewritten' );

// ۳) لینک بیرونی دست نمی‌خورد.
$stats = array();
$out = SA_Guide_Links_Fix::rewrite_links(
	'<a href="https://fa.wikipedia.org/wiki/X">منبع</a>',
	$map, $dead, $home, $stats
);
check( false !== strpos( $out, 'fa.wikipedia.org' ) && 0 === $stats['rewritten'], 'external link untouched' );

// ۴) نامک قدیمی شهرستان.
$stats = array();
$out = SA_Guide_Links_Fix::rewrite_links(
	'<a href="/city/sojablogh/">ساوجبلاغ</a>',
	$map, $dead, $home, $stats
);
check( false !== strpos( $out, '/city/savojablogh/' ), 'old city slug fixed' );

// ۵) دیدنیِ مرده: لینک حذف، متن می‌ماند.
$stats = array();
$out = SA_Guide_Links_Fix::rewrite_links(
	'<p>دیدن <a href="/attraction/el-goli-tabriz/">ال‌گلی</a> را از دست ندهید.</p>',
	$map, $dead, $home, $stats
);
check( false === strpos( $out, 'el-goli-tabriz' ) && false !== strpos( $out, 'ال‌گلی' ), 'dead attraction unwrapped, text kept' );
check( 1 === $stats['unwrapped'], 'unwrapped counter = 1' );

// ۶) لینک سالم دست نمی‌خورد.
$stats = array();
$out = SA_Guide_Links_Fix::rewrite_links(
	'<a href="/travel-guide/camping-essential-checklist/">چک‌لیست</a>',
	$map, $dead, $home, $stats
);
check( 0 === $stats['rewritten'], 'healthy link untouched' );

// ۷) بلوک مرتبط: درج و idempotent.
$block = SA_Guide_Links_Fix::build_related_block( array(
	array( 'slug' => 'first-aid-kit-checklist', 'title' => 'جعبه کمک‌های اولیه' ),
	array( 'slug' => 'cpr-complete-guide', 'title' => 'احیای قلبی' ),
) );
$html = '<p>متن مقاله.</p>';
$once = SA_Guide_Links_Fix::upsert_related_block( $html, $block );
$twice = SA_Guide_Links_Fix::upsert_related_block( $once, $block );
check( 1 === substr_count( $twice, 'sa-related-guides' ) / 2 || 1 === substr_count( $twice, '<!-- sa-related-guides -->' ), 'related block idempotent (single block)' );
check( false !== strpos( $twice, '/travel-guide/first-aid-kit-checklist/' ), 'related block links to final URL' );

// ۸) related_for: هر راهنما دست‌کم ۳ مرتبط از خوشهٔ خودش.
$wc = array_fill_keys( SA_Guide_Links_Fix::guide_slugs(), 1500 );
$all_ok = true;
foreach ( SA_Guide_Links_Fix::guide_slugs() as $slug ) {
	$rel = SA_Guide_Links_Fix::related_for( $slug, $wc, 5 );
	if ( count( $rel ) < 3 || in_array( $slug, $rel, true ) ) {
		$all_ok = false;
		echo "  related_for($slug) = " . count( $rel ) . "\n";
	}
}
check( $all_ok, 'every guide gets >=3 related from own cluster' );

// ۹) شمارش واژه.
check( SA_Guide_Links_Fix::word_count( '<p>سلام دنیا</p>' ) === 2, 'word_count = 2' );

// ۱۰) clean کامل روی نمونهٔ واقعی‌مانند.
list( $cleaned, $st ) = SA_Guide_Links_Fix::clean(
	'<p>برای <a href="/camping-water-planning/">آب</a> و <a href="/city/talqan/">طالقان</a> و <a href="/attraction/maranjab-desert-kashan/">مرنجاب</a>.</p>',
	array( 'home_host' => $home, 'related' => $block )
);
check( false !== strpos( $cleaned, '/travel-guide/camping-water-planning/' ), 'clean: guide rewritten' );
check( false !== strpos( $cleaned, '/city/taleghan/' ), 'clean: city fixed' );
check( false === strpos( $cleaned, 'maranjab-desert-kashan' ), 'clean: dead attraction removed' );
check( false !== strpos( $cleaned, 'sa-related-guides' ), 'clean: related block added' );
check( 2 === $st['rewritten'] && 1 === $st['unwrapped'] && 1 === $st['related'], 'clean: stats correct' );

echo $fail === 0 ? "\nALL PASS\n" : "\n$fail FAILURES\n";
exit( $fail === 0 ? 0 : 1 );

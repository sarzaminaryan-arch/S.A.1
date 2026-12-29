<?php
/**
 * 2.55.31 — قانون نهایی جدول‌ها (دستور مالک؛ docs/TABLES-STANDARD.md):
 * هیچ اسکرول افقی، هیچ شکستن کلمه، همه‌چیز وسط‌چین، فیت خودکار با JS.
 * این تست قفل می‌کند: لایه‌های قبلی خنثی‌اند (560px و هندسهٔ رتبه‌بندی رفته)،
 * بلاک قانون با !important هست، JS فیت enqueue شده و gp-access اسکرول نمی‌سازد.
 * اجرای مستقل: php tests/test-tables-law.php
 */
$sa_root = dirname( __DIR__ ) . '/';
$ok = true;
function sa_tl_check($cond, $label) { global $ok; if (!$cond) { echo "FAIL $label\n"; $ok = false; } }

$css   = (string) file_get_contents($sa_root . 'assets/css/child.css');
$php   = (string) file_get_contents($sa_root . 'inc/content-2026.php');
$func  = (string) file_get_contents($sa_root . 'functions.php');
$gp_path = dirname($sa_root, 2) . '/tools/gp-release/files/assets/css/gp-access.css';
$gp = is_readable($gp_path) ? (string) file_get_contents($gp_path) : '';
$js    = $sa_root . 'assets/js/sa-table-fit.js';

// Final law block present and forceful
sa_tl_check(false !== strpos($css, 'v2.55.31 — قانون نهایی و یگانهٔ جدول‌ها'), 'final law block present');
sa_tl_check(false !== strpos($css, 'text-align: center !important'), 'all-centered law present');
sa_tl_check(false !== strpos($css, 'word-break: keep-all !important'), 'no word-break law present');
sa_tl_check(false !== strpos($css, 'overflow-x: visible !important'), 'no-scroll law present');
sa_tl_check(false !== strpos($css, 'sa-tablefit-overflow'), 'last-resort overflow class present');

// Previous layers neutralised
sa_tl_check(false === strpos($css, 'min-width: 560px'), 'old 560px scroll min-width gone from child.css');
sa_tl_check(false === strpos($php, '560px'), 'no 560px min-width left in content-2026.php');
sa_tl_check(false === strpos($php, 'table-layout: fixed'), 'no fixed-layout left in inline rank CSS');
if ('' !== $gp) {
	sa_tl_check(false === strpos($gp, 'overflow-x:auto; overscroll-behavior-inline'), 'gp-access scroll region neutralised at source');
} else {
	echo "SKIP gp-access assert (file not mounted in this runner)\n";
}

// Auto-fit JS exists and is enqueued
sa_tl_check(is_file($js), 'sa-table-fit.js exists');
sa_tl_check(false !== strpos($func, "'sa-table-fit'"), 'sa-table-fit enqueued in functions.php');
$jsrc = is_file($js) ? (string) file_get_contents($js) : '';
sa_tl_check(false !== strpos($jsrc, 'effTotal'), 'column shares capped (2.55.40) so a long-text column cannot starve numeric columns');

if (!$ok) { exit(1); }
echo "PASS tables law (no scroll, no word-break, all-centered, JS auto-fit; old layers neutralised)\n";

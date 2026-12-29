<?php
/**
 * 2.47.1 — sa_2026_tables_to_text: جدول‌های class="sa-table" (دادهٔ راهنماها) دست‌نخورده می‌مانند؛
 * جدول‌های سادهٔ دوستونه همچنان به فهرست sa-facts-list تبدیل می‌شوند. اجرای مستقل: php tests/test-tables-to-text.php
 */
$sa_root = dirname( __DIR__ ) . '/';
define( 'ABSPATH', $sa_root );
function apply_filters($h,$v){return $v;} function is_singular(){return true;} function is_admin(){return false;} function is_feed(){return false;}
function add_filter(){} function wp_strip_all_tags($s){return trim(strip_tags($s));} function wp_kses_post($s){return $s;} function esc_html($s){return htmlspecialchars($s);}
require $sa_root . 'inc/content-2026.php';
$guide='<p>x</p><figure class="wp-block-table sa-table-wrap"><table class="sa-table"><thead><tr><th>ناحیه</th><th>چه</th></tr></thead><tbody><tr><td>a</td><td>b</td></tr></tbody></table></figure>';
$facts='<table><tr><td>جمعیت</td><td>۱۲۰۰</td></tr></table>';
$o1=sa_2026_tables_to_text($guide); $o2=sa_2026_tables_to_text($facts);
if (false===strpos($o1,'<table class="sa-table">')) { echo "FAIL guide table converted\n"; exit(1);} 
if (false===strpos($o2,'sa-facts-list') || false!==strpos($o2,'<table')) { echo "FAIL facts not converted\n"; exit(1);} 
$data='<table><thead><tr><th>رتبه</th><th>شهرستان</th></tr></thead><tbody><tr><td>۱</td><td>تهران</td></tr></tbody></table>';
$o3=sa_2026_tables_to_text($data);
if (false===strpos($o3,'<table>')) { echo "FAIL data table with thead converted\n"; exit(1);}
echo "PASS tables_to_text keeps sa-table and thead tables, converts plain\n";

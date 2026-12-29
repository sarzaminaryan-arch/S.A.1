<?php
/**
 * 2.55.32 — قانون FAQ (docs/FAQ-STANDARD.md):
 * 1) تبدیل متوازن div.sa-faq-item → details؛ لایهٔ پاسخِ تو‌رفته (sa-faq-item__answer) باز می‌شود.
 * 2) پاسخ‌های چندپاراگرافی کامل می‌مانند؛ آیتم‌های بعدی هم تبدیل می‌شوند.
 * 3) child.css: قانون آیکون فلکس + پاسخ هم‌عرض با !important هست و سیستم قالب‌ها دست‌نخورده.
 * اجرای مستقل: php tests/test-faq.php
 */
$sa_root = dirname( __DIR__ ) . '/';
define( 'ABSPATH', $sa_root );
function apply_filters($h,$v){return $v;} function is_singular(){return true;} function is_admin(){return false;} function is_feed(){return false;}
function add_filter(){} function wp_strip_all_tags($s){return trim(strip_tags($s));} function wp_kses_post($s){return $s;} function esc_html($s){return htmlspecialchars($s);}
require $sa_root . 'inc/content-2026.php';

$ok = true;
function sa_faq_check($cond, $label) { global $ok; if (!$cond) { echo "FAIL $label\n"; $ok = false; } }

// Old dialect: answer wrapped in its own div, two paragraphs; second item with plain paragraphs.
$in = '<section class="sa-faq"><h2>پرسش‌های متداول</h2>'
	. '<div class="sa-faq-item"><h3>سؤال یک؟</h3><div class="sa-faq-item__answer"><p>پاسخ یک الف.</p><p>پاسخ یک ب.</p></div></div>'
	. '<div class="sa-faq-item"><h3>سؤال دو؟</h3><p>پاسخ دو.</p></div>'
	. '</section><p>بعد از بخش</p>';
$out = sa_rank_enhance_content($in);

sa_faq_check(2 === substr_count($out, '<details class="sa-faq-item">'), 'both items converted to details');
sa_faq_check(false === strpos($out, 'sa-faq-item__answer'), 'nested answer wrapper removed');
sa_faq_check(false !== strpos($out, '<div class="sa-faq-answer"><p>پاسخ یک الف.</p><p>پاسخ یک ب.</p></div>'), 'multi-paragraph answer kept whole, single layer');
sa_faq_check(false !== strpos($out, '<summary>سؤال دو؟</summary><div class="sa-faq-answer"><p>پاسخ دو.</p></div>'), 'second item converted');
sa_faq_check(false !== strpos($out, '</section><p>بعد از بخش</p>'), 'content after FAQ untouched');

// New dialect (details already) passes through unchanged in structure.
$modern = '<details class="sa-faq-item"><summary>سؤال تازه؟</summary><p>پاسخ تازه.</p></details>';
$out2 = sa_rank_enhance_content($modern);
sa_faq_check(false !== strpos($out2, '<details class="sa-faq-item"><summary>سؤال تازه؟</summary><p>پاسخ تازه.</p></details>'), 'native details untouched');

// CSS law present
$css = (string) file_get_contents($sa_root . 'assets/css/child.css');
sa_faq_check(false !== strpos($css, 'v2.55.32 — قانون FAQ'), 'FAQ law block present');
sa_faq_check(false !== strpos($css, 'summary:not(.sa-faq-item__summary)::after'), 'flex icon law for bare summaries present');
sa_faq_check(false !== strpos($css, 'details.sa-faq-item > .sa-faq-item__answer'), 'flush answer law present');

if (!$ok) { exit(1); }
echo "PASS faq (balanced conversion, unwrapped answer, flex icon + flush answer law)\n";

<?php
/**
 * 2.55.30 — ستون متن مقاله (docs/ARTICLE-COLUMN-STANDARD.md):
 * 1) sa_2026_normalize_alignment: justify اینلاینِ HTML واردشده به تراز شروع برمی‌گردد،
 *    align="justify" راست می‌شود، ترازهای دیگر دست‌نخورده می‌مانند.
 * 2) sa_rank_enhance_content: پرانتز تاریخ دسترسی در <span class="sa-nowrap"> می‌نشیند.
 * 3) child.css: برچسب TOC می‌پیچد (غلبه بر nowrap در sa-2026.css با ویژگی بالاتر).
 * 4) v2.55.34 — ستون دسکتاپ استاندارد گوگل: --sa-max-text برابر min(44rem,100%)،
 *    سقف ستون مقاله در همهٔ عرض‌ها (قانون پایانی)، و دکمهٔ بازگشت بالای فوتر/
 *    زیر منوی موبایل ناپدید می‌شود (motion.js + :has در child.css).
 * 5) v2.55.35 — دکمه‌های منابع موبایل بریده نمی‌شوند (بدون nowrap/… در منبع و قانون
 *    پایانی)، عنوان کارت مرتبط دوخطی clamp است (نه تک‌خطی)، و مرتبط موبایل
 *    دو ستون جمع‌وجور با چکیدهٔ پنهان است.
 * اجرای مستقل: php tests/test-body-typography.php
 */
$sa_root = dirname( __DIR__ ) . '/';
define( 'ABSPATH', $sa_root );
function apply_filters($h,$v){return $v;} function is_singular(){return true;} function is_admin(){return false;} function is_feed(){return false;}
function add_filter(){} function wp_strip_all_tags($s){return trim(strip_tags($s));} function wp_kses_post($s){return $s;} function esc_html($s){return htmlspecialchars($s);}
require $sa_root . 'inc/content-2026.php';

$ok = true;
function sa_bt_check($cond, $label) { global $ok; if (!$cond) { echo "FAIL $label\n"; $ok = false; } }

// 1) inline justify -> start; other alignments untouched
$in  = '<p style="text-align: justify;">الف</p><p style="text-align: center;">ب</p><p align="justify">ج</p><p style="color:red;text-align:justify">د</p>';
$out = sa_2026_normalize_alignment($in);
sa_bt_check(false === strpos($out, 'justify'), 'no justify left');
sa_bt_check(false !== strpos($out, 'text-align: start;'), 'inline justify became start');
sa_bt_check(false !== strpos($out, 'text-align: center;'), 'center untouched');
sa_bt_check(false !== strpos($out, 'align="right"'), 'align justify became right');
sa_bt_check(false !== strpos($out, 'color:red;text-align:start'), 'mixed style normalized, other props kept');

// 2) access-date parenthetical wrapped, sources split still applied (needs sa-methodology marker)
$article = '<section class="sa-methodology"><h2>روش‌شناسی و منابع</h2><p>داده‌ها گردآوری شدند (دسترسی: ۲۰۲۶-۱۲-۲۶).</p><ul><li><a href="https://example.com/a">گزارش الف</a> — مرکز آمار (دسترسی: ۲۰۲۶-۱۲-۲۰)</li></ul></section>';
$enh = sa_rank_enhance_content($article);
sa_bt_check(false !== strpos($enh, '<span class="sa-nowrap">(دسترسی: ۲۰۲۶-۱۲-۲۶)</span>'), 'access date wrapped in methodology prose');
sa_bt_check(false !== strpos($enh, 'sa-sources--compact'), 'sources split still applied');
sa_bt_check(false !== strpos($enh, '<span class="sa-nowrap">(دسترسی: ۲۰۲۶-۱۲-۲۰)</span>'), 'access date wrapped in sources li');

// 3) TOC label wrap rule present in child.css with specificity above sa-2026.css rule
$css = file_get_contents($sa_root . 'assets/css/child.css');
sa_bt_check(false !== strpos($css, '.sa-toc .sa-toc__list .sa-toc__label'), 'TOC label override present');
sa_bt_check(false !== strpos($css, '.sa-nowrap'), 'sa-nowrap rule present');

// 4) v2.55.34 — desktop column to the Google/Material standard at every width
sa_bt_check(false !== strpos($css, '--sa-max-text: min(44rem, 100%);'), 'text measure is the Google-standard 44rem');
sa_bt_check(false === strpos($css, 'min(72ch'), 'retired 72ch measure is gone');
sa_bt_check(false !== strpos($css, 'v2.55.34'), 'v2.55.34 law block present');
sa_bt_check(false !== strpos($css, '.sa-main--post .entry-content'), 'post column capped at every width');
sa_bt_check(false !== strpos($css, 'max-width: min(44rem, 100%) !important;'), 'post column measure is literal and forced');
sa_bt_check(false !== strpos($css, 'body:has(.sa-mobile-glass.is-open) .sa-to-top'), 'back-to-top vacates the open mobile menu');
$motion = file_get_contents($sa_root . 'assets/js/motion.js');
sa_bt_check(false !== strpos($motion, 'IntersectionObserver'), 'back-to-top watches the footer');
sa_bt_check(false !== strpos($motion, '! footerVisible'), 'back-to-top hides while the footer is on screen');

// 5) v2.55.35 — sources buttons never truncate; related titles clamp; compact mobile related grid
sa_bt_check(false !== strpos($css, 'v2.55.35'), 'v2.55.35 law block present');
sa_bt_check(false !== strpos($css, 'overflow-wrap: anywhere !important;'), 'source labels wrap fully (long domains included)');
sa_bt_check(false !== strpos($css, 'white-space: normal !important;'), 'no nowrap survives on sources buttons / card titles');
sa_bt_check(false !== strpos($css, 'grid-template-columns: repeat(2, minmax(0, 1fr)) !important;'), 'related grid is two compact columns on mobile');
sa_bt_check(false !== strpos($css, '#related-articles .sa-card__excerpt'), 'related excerpts hidden on mobile (scoped to the related section)');

if (!$ok) { exit(1); }
echo "PASS body typography (inline justify normalized, access date kept whole, TOC labels wrap, Google-standard desktop column, footer-aware back-to-top, untruncated sources, clamping related titles, compact mobile related grid)\n";

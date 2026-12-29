<?php
/**
 * 2.55.36 — ممیزی موبایل‌محور (docs/CSS-AUDIT.md):
 * 1) تیترهای موبایل مقاله: H1‏ ۲۵px، H2‏ ۲۱px/۷۰۰/۱٫۴۵، H3‏ ۱۸px، H4‏ ۱۶px (≤768px).
 * 2) نوار عمودی تیتر: ۴px + فاصلهٔ آغازی ۱۲px + گردی ۲px؛ پدینگ فیزیکی چپِ لایهٔ قدیمی صفر.
 * 3) متن بدنهٔ موبایل ۱rem/۱٫۸۵ فقط روی پاراگراف و فهرست مستقیم متن (نه باکس منابع/TOC).
 * 4) جدول موبایل: وزن بدنه ۵۰۰ و ستون اول ۶۰۰ — بدون دست‌کاری قانون ۲.۵۵.۳۱
 *    (وسط‌چین و فیت بدون اسکرول سر جایش می‌ماند).
 * 5) فوتر موبایل: پدینگ انتهایی امن (دکمهٔ شناور + نوار ناوبری اندروید).
 * 6) هاور لمسی گیر نمی‌کند (@media hover:none)؛ سربرگ بخش مرتبط در موبایل تک‌ردیفی؛
 *    هدر باریک: لوگو ≤۲rem زیر ۴۳۰px و زیرعنوان مخفی زیر ۴۰۰px.
 * 7) گاردریل سرریز افقی (overflow-x: clip روی html/body) از قبل موجود و برقرار.
 * اجرای مستقل: php tests/test-mobile-responsive.php
 */
$sa_root = dirname( __DIR__ ) . '/';

$ok = true;
function sa_mr_check( $cond, $label ) { global $ok; if ( ! $cond ) { echo "FAIL $label\n"; $ok = false; } }

$css = (string) file_get_contents( $sa_root . 'assets/css/child.css' );

// 1+2) mobile heading scale + bar geometry
sa_mr_check( false !== strpos( $css, 'v2.55.36' ), 'v2.55.36 law block present in child.css' );
sa_mr_check( false !== strpos( $css, 'font-size: 1.5625rem !important;' ), 'mobile H1 is 25px' );
sa_mr_check( false !== strpos( $css, 'font-size: 1.3125rem !important;' ), 'mobile H2 is 21px' );
sa_mr_check( false !== strpos( $css, 'font-weight: 700 !important;' ), 'mobile H2 weight is 700' );
sa_mr_check( false !== strpos( $css, 'font-size: 1.125rem !important;' ), 'mobile H3 is 18px' );
sa_mr_check( false !== strpos( $css, 'border-inline-start-width: 4px !important;' ), 'heading bar is 4px' );
sa_mr_check( false !== strpos( $css, 'padding-inline-start: 0.75rem !important;' ), 'heading bar gap is 12px' );
sa_mr_check( false !== strpos( $css, 'border-radius: 2px !important;' ), 'heading bar radius is 2px' );

// 3) body text scoped to prose paragraphs/direct lists
sa_mr_check( false !== strpos( $css, 'line-height: 1.85 !important;' ), 'mobile body line-height is 1.85' );
sa_mr_check( false !== strpos( $css, '.sa-2026-prose > ul > li' ), 'body list scope excludes sources/TOC boxes' );

// 4) table legibility weights WITHOUT touching the 2.55.31 law
sa_mr_check( false !== strpos( $css, 'font-weight: 500 !important;' ), 'table body cells weight 500 on mobile' );
sa_mr_check( false !== strpos( $css, 'table tbody td:first-child' ), 'first table column weight rule present' );
sa_mr_check( false !== strpos( $css, 'text-align: center !important;' ), 'table law intact: all cells centered' );
sa_mr_check( false !== strpos( $css, 'table-layout: fixed !important;' ), 'table law intact: fixed layout with JS fit' );

// 5) footer clearance + safe area
sa_mr_check( false !== strpos( $css, 'padding-block-end: max(5rem,' ), 'mobile footer keeps FAB/Android-nav clearance' );
sa_mr_check( false !== strpos( $css, 'env(safe-area-inset-bottom)' ), 'safe-area inset respected' );

// 6) touch hover, related head row, narrow header
sa_mr_check( false !== strpos( $css, '@media (hover: none)' ), 'hover rules cannot stick on touch devices' );
sa_mr_check( false !== strpos( $css, '#related-articles .sa-section__head' ), 'related section head stays one row on mobile' );
sa_mr_check( false !== strpos( $css, '@media (max-width: 430px)' ), 'narrow-header rules present' );
sa_mr_check( false !== strpos( $css, '@media (max-width: 400px)' ), 'tagline hides below 400px' );

// 7) pre-existing overflow guardrail stays
sa_mr_check( false !== strpos( $css, 'overflow-x: clip;' ), 'html/body overflow-x clip guardrail present' );

// 8) 2.55.37: mobile article space reclaim (single gutter chain, no double padding)
sa_mr_check( false !== strpos( $css, 'v2.55.37' ), 'v2.55.37 law block present in child.css' );
sa_mr_check( false !== strpos( $css, 'width: calc(100% - 8px) !important;' ), 'mobile article sheet outer gutter shrunk to 4px per side' );
sa_mr_check( false !== strpos( $css, 'body.single-post .sa-main--post .sa-entity__layout' ), 'inner layout double gutter removed on mobile posts' );
sa_mr_check( false !== strpos( $css, 'body.single-post #related-articles .sa-grid-cards' ), 'related grid stays two columns up to 768px' );

// 9) 2.55.38: outer article sheet frame removed on mobile; single 16px gutter remains
sa_mr_check( false !== strpos( $css, 'v2.55.38' ), 'v2.55.38 law block present in child.css' );
sa_mr_check( false !== strpos( $css, 'background: transparent !important;' ), 'mobile article sheet frame removed (transparent)' );
sa_mr_check( false !== strpos( $css, 'body.single-post main.site-main.container.sa-main--post' ), 'frame removal scoped to single posts' );

// 10) 2.55.39: third frame (.sa-guide__layout card) removed on mobile posts too
sa_mr_check( false !== strpos( $css, 'v2.55.39' ), 'v2.55.39 law block present in child.css' );
sa_mr_check( false !== strpos( $css, 'body.single-post .sa-main--post .sa-guide__layout' ), 'inner layout card frame removed on mobile posts' );

if ( ! $ok ) { exit( 1 ); }
echo "PASS mobile responsive audit (mobile headings + bar, body measure, table weights with law intact, footer clearance, touch-safe hover, narrow header, overflow guardrail)\n";

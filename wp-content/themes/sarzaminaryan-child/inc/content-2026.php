<?php
/**
 * Content presentation for the 2026 design.
 *
 * Owner report (۲۹ آبان ۱۴۰۵): «جدول‌ها تمیز نشان داده نمی‌شوند؛ در بخش آب‌وهوا و
 * پیشینه جدول‌ها حذف شوند و متن استفاده شود.» The tables live inside the article
 * body (built by the county pipeline), not in the templates, so they are converted
 * once, at render time, into a compact key/value list that reads like text and
 * wraps correctly on phones. Tables with more than two columns keep every cell:
 * the first cell becomes the term and the rest are joined into the definition.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Is this a table that should become prose?
 *
 * @return bool
 */
function sa_2026_tables_to_text_enabled() {
	$on = (bool) apply_filters( 'sa_2026_tables_to_text', true );

	return $on && function_exists( 'is_singular' ) && is_singular() && ! is_admin() && ! is_feed();
}

/**
 * Convert one HTML table into a compact definition list.
 *
 * @param array<int,array<int,string>> $rows Rows of already-sanitised cell HTML.
 * @return string
 */
function sa_2026_table_to_list( array $rows ) {
	$items = array();
	foreach ( $rows as $cells ) {
		$cells = array_values( array_filter( array_map( 'trim', $cells ), 'strlen' ) );
		if ( ! $cells ) {
			continue;
		}
		$term  = wp_strip_all_tags( array_shift( $cells ) );
		$value = implode( ' — ', array_map( 'wp_strip_all_tags', $cells ) );
		if ( '' === trim( $term ) && '' === trim( $value ) ) {
			continue;
		}
		if ( '' === trim( $value ) ) {
			// A single-cell row is a section label, not a fact: keep it as a heading.
			$items[] = '<div class="sa-facts-list__row sa-facts-list__row--label"><dt>' . esc_html( $term ) . '</dt><dd></dd></div>';
			continue;
		}
		$items[] = '<div class="sa-facts-list__row"><dt>' . esc_html( $term ) . '</dt><dd>' . esc_html( $value ) . '</dd></div>';
	}

	if ( ! $items ) {
		return '';
	}

	return '<dl class="sa-facts-list">' . implode( '', $items ) . '</dl>';
}

/**
 * Replace every table of the body with text (never inside the editor or feeds).
 *
 * @param string $content Post content.
 * @return string
 */
function sa_2026_tables_to_text( $content ) {
	$content = (string) $content;
	if ( '' === $content || false === stripos( $content, '<table' ) || ! sa_2026_tables_to_text_enabled() ) {
		return $content;
	}

	$out = preg_replace_callback(
		'#<table\b([^>]*)>(.*?)</table>#is',
		static function ( $table ) {
			/*
			 * 2.47.1 — جدول‌های دادهٔ راهنماها (class="sa-table": مقایسه/تصمیم با چند ستون
			 * هم‌ارزش) و 2.55.23 — جدول‌های رتبه‌بندی (class="sa-rank-table") به فهرست
			 * تبدیل نمی‌شوند؛ تبدیل، سرستون‌ها را به «ستون ۱ — ستون ۲» می‌چسباند و معنا را
			 * می‌برد. جدول‌های سادهٔ دوستونهٔ شناسنامه‌ای همچنان فهرست می‌شوند.
			 * 2.55.29 — قانون دائمی جدول‌ها (درس: docs/TABLES-STANDARD.md): هر جدولی که
			 * سرستون واقعی دارد (<thead> یا <th>) جدول داده است و همیشه به‌صورت جدول
			 * می‌ماند؛ فقط جدول‌های بدون سرستون (نثر/شناسنامه‌ای) به فهرست تبدیل می‌شوند.
			 */
			if ( preg_match( '/\bclass\s*=\s*["\'][^"\']*\b(?:sa-table|sa-rank-table)\b/i', (string) $table[1] )
				|| preg_match( '#<(?:thead|th)\b#i', $table[2] ) ) {
				return $table[0];
			}
			$rows = array();
			if ( preg_match_all( '#<tr\b[^>]*>(.*?)</tr>#is', $table[2], $row_matches ) ) {
				foreach ( $row_matches[1] as $row_html ) {
					if ( ! preg_match_all( '#<t[dh]\b[^>]*>(.*?)</t[dh]>#is', $row_html, $cell_matches ) ) {
						continue;
					}
					$rows[] = array_map(
						static function ( $cell ) {
							return wp_kses_post( $cell );
						},
						$cell_matches[1]
					);
				}
			}

			return sa_2026_table_to_list( $rows );
		},
		$content
	);

	return null === $out ? $content : $out;
}
add_filter( 'the_content', 'sa_2026_tables_to_text', 12 );

/**
 * 2.55.30 — نرمال‌سازی تراز متن بدنه هنگام نمایش.
 *
 * مقاله‌های واردشدهٔ دسته‌ای (بسته‌های ZIP) گاهی روی هر پاراگراف
 * style="text-align: justify" اینلاین دارند که روی قاعدهٔ استایل‌شیت
 * (text-align: start از 2.13.6 — درخواست مالک: فاصلهٔ طبیعی کلمات) می‌برد و
 * فاصلهٔ کلمات فارسی را کشیده و ناهموار نشان می‌دهد. اینجا justify اینلاین و
 * align="justify" به تراز شروع برمی‌گردند؛ ترازهای دیگر دست‌نخورده می‌مانند.
 * درس: docs/ARTICLE-COLUMN-STANDARD.md
 *
 * @param string $content Post content HTML.
 * @return string
 */
function sa_2026_normalize_alignment( $content ) {
	if ( ! is_string( $content ) || '' === $content || false === stripos( $content, 'justify' ) ) {
		return $content;
	}
	if ( is_feed() ) {
		return $content;
	}
	$content = preg_replace( '#(text-align\s*:\s*)justify\b#i', '${1}start', $content );
	$content = preg_replace( '#(\balign\s*=\s*["\'])justify(["\'])#i', '${1}right${2}', $content );
	return $content;
}
add_filter( 'the_content', 'sa_2026_normalize_alignment', 11 );

/**
 * First usable image of the body, used when a post has no featured image.
 *
 * Owner report: every card of «گنجینه دیدنی‌ها» showed the same placeholder while
 * the articles already contain real photos. The first in-content image (block or
 * classic markup) is therefore promoted to the card/hero image.
 *
 * @param int $post_id Post ID.
 * @return array{url:string,id:int} Empty strings when nothing was found.
 */
function sa_2026_content_image( $post_id ) {
	$post_id = (int) $post_id;
	$content = (string) get_post_field( 'post_content', $post_id );
	if ( '' === $content ) {
		return array(
			'url' => '',
			'id'  => 0,
		);
	}

	// 1) A block/classic image that points at a real attachment (best: srcset works).
	if ( preg_match( '#wp-image-(\d+)#', $content, $m ) ) {
		$attachment_id = (int) $m[1];
		$url           = wp_get_attachment_image_url( $attachment_id, 'large' );
		if ( $url ) {
			return array(
				'url' => (string) $url,
				'id'  => $attachment_id,
			);
		}
	}

	// 2) Any <img src="…"> of the body (external or legacy markup).
	if ( preg_match( '#<img\b[^>]*\bsrc\s*=\s*[\'"]([^\'"]+)[\'"]#i', $content, $m ) ) {
		$url = esc_url_raw( $m[1] );
		if ( '' !== $url ) {
			return array(
				'url' => $url,
				'id'  => (int) attachment_url_to_postid( $url ),
			);
		}
	}

	return array(
		'url' => '',
		'id'  => 0,
	);
}

/**
 * 2.55.24 — بهینه‌سازی خودکار محتوای مقالات رتبه‌بندی هنگام نمایش:
 * 1) حذف تصویر تکراری sa-serp-figure / sa-serp-thumb از متن؛
 * 2) تبدیل پرسش‌های متداول (div.sa-faq-item) به آکاردئون واقعی (details/summary)؛
 * 3) جداکردن فهرست منابع از بخش روش‌شناسی به باکس ظریف و کوچک sa-sources--compact.
 */
function sa_rank_enhance_content( $content ) {
	if ( ! is_string( $content ) || '' === $content ) {
		return $content;
	}
	if ( is_admin() || is_feed() ) {
		return $content;
	}
	if ( false === strpos( $content, 'sa-rank-table' ) && false === strpos( $content, 'sa-faq-item' ) && false === strpos( $content, 'sa-methodology' ) && false === strpos( $content, 'sa-sources' ) && false === strpos( $content, 'sa-serp-' ) ) {
		return $content;
	}

	// 1) Remove duplicate serp thumbnail figure inside body (stays attached in Media Library for SEO/cards).
	$content = preg_replace( '#<figure\b[^>]*\bclass=["\'][^"\']*\bsa-serp-(?:thumb|figure)\b[^"\']*["\'][^>]*>.*?</figure>\s*#is', '', $content );

	// 2) Convert static <div class="sa-faq-item"><h3>Q</h3>...</div> into native <details><summary> accordion.
	$content = preg_replace_callback(
		'#<div\b[^>]*\bclass=["\'][^"\']*\bsa-faq-item\b[^"\']*["\'][^>]*>\s*<h[2-4][^>]*>(.*?)</h[2-4]>\s*(.*?)\s*</div>#is',
		static function ( $m ) {
			$q = trim( $m[1] );
			$a = trim( $m[2] );
			if ( '' === $q || '' === $a ) {
				return $m[0];
			}
			return '<details class="sa-faq-item"><summary>' . $q . '</summary><div class="sa-faq-answer">' . $a . '</div></details>';
		},
		$content
	);

	// 3) Split <ul> sources out of <section class="sa-methodology"> into a separate delicate <aside class="sa-sources sa-sources--compact">.
	$content = preg_replace_callback(
		'#(<section\b[^>]*\bclass=["\'][^"\']*\bsa-methodology\b[^"\']*["\'][^>]*>)(.*?)(</section>)#is',
		static function ( $m ) {
			$open  = $m[1];
			$inner = $m[2];
			$close = $m[3];
			if ( ! preg_match( '#(<ul\b[^>]*>.*?</ul>)#is', $inner, $um ) ) {
				return $m[0];
			}
			$ul          = $um[1];
			$method_body = trim( str_replace( $ul, '', $inner ) );
			$method_body = preg_replace( '#(<h[23][^>]*>)\s*روش‌شناسی و منابع(?: رسمی)?\s*(</h[23]>)#u', '$1روش‌شناسی$2', $method_body );
			return $open . $method_body . $close . "\n" . '<aside class="sa-sources sa-sources--compact" aria-label="منابع داده"><h3>منابع</h3>' . $ul . '</aside>';
		},
		$content
	);

	// 4) Tag existing <section class="sa-sources"> so compact delicate style applies uniformly.
	$content = preg_replace( '#class=(["\'])sa-sources\1#i', 'class="sa-sources sa-sources--compact"', $content );

	// 5) 2.55.30 — پرانتز تاریخ دسترسی («(دسترسی: ۲۰۲۶-۱۲-۲۶)») هنگام شکست خط تکه‌تکه
	// و با جهت‌گیری دوزبانه وارونه دیده می‌شد؛ یکپارچه در <span class="sa-nowrap"> می‌نشیند.
	$content = preg_replace( '#\(دسترسی:\s*[^()]*\d[^()]*\)#u', '<span class="sa-nowrap">$0</span>', $content );

	return $content;
}
if ( function_exists( 'add_filter' ) ) {
	add_filter( 'the_content', 'sa_rank_enhance_content', 14 );
}

/**
 * 2.55.24 — استایل یکپارچه برای موبایل (فرانت‌اند + پیش‌نمایش ویرایشگر گوتنبرگ):
 * - تصاویر اینفوگرافیک همیشه هم‌عرض صفحه با نسبت صحیح (بدون برش افقی)
 * - جدول‌های sa-rank-table طبق استاندارد یکپارچهٔ جدول‌ها (v2.55.29، درس: docs/TABLES-STANDARD.md):
 *   چیدمان خودکار، بدون فشردن ستون‌ها (پیمایش افقیِ مهارشده در قاب)، سرستون زرد کهربایی،
 *   سرستون‌ها و خانه‌های عددی وسط‌چین، ستون برچسب اول راست‌چین و بولد
 * - آکاردئون شیک برای پرسش‌های متداول (details.sa-faq-item)
 * - باکس جداگانه، کوچک و ظریف برای منابع (aside/section.sa-sources)
 */
function sa_rank_shared_css() {
	return '
/* Hide duplicate inline serp thumbnail inside article body */
figure.sa-serp-thumb,
figure.sa-serp-figure {
	display: none !important;
}

/* Responsive infographic containers & images — never overflow on mobile or editor */
figure.sa-infographic,
figure.sa-infographic-figure,
.sa-rank-article figure {
	box-sizing: border-box !important;
	width: 100% !important;
	max-width: 100% !important;
	margin: 1.15rem 0 !important;
	overflow: hidden !important;
	border-radius: 12px;
}
figure.sa-infographic img,
figure.sa-infographic-figure img,
.sa-rank-article img {
	box-sizing: border-box !important;
	display: block !important;
	width: 100% !important;
	max-width: 100% !important;
	height: auto !important;
	border-radius: 12px;
}
figure.sa-infographic figcaption,
figure.sa-infographic-figure figcaption,
.sa-rank-article figcaption {
	font-size: 0.72rem;
	line-height: 1.45;
	color: #64748b;
	text-align: center;
	margin-top: 0.4rem;
	padding-inline: 0.35rem;
}

/* Ranking tables — site table standard v2.55.29 (docs/TABLES-STANDARD.md):
   auto layout (columns size to content), contained horizontal scroll in the
   wrapper when genuinely wide (WCAG 1.4.10) instead of crushing columns,
   amber header. Alignment law: headers + numeric cells centered,
   first (label) column start-aligned (right in RTL) and bold. */
.sa-table-scroll:has(> table.sa-rank-table),
.sa-table-wrap:has(> table.sa-rank-table),
.wp-block-table:has(> table.sa-rank-table) {
	overflow-x: auto !important;
	max-width: 100% !important;
	width: 100% !important;
	margin: 1.1rem 0 !important;
	box-sizing: border-box !important;
	-webkit-overflow-scrolling: touch;
	overscroll-behavior-x: contain;
}
table.sa-rank-table {
	box-sizing: border-box !important;
	width: 100% !important;
	max-width: none !important;
	min-width: 0 !important;
	table-layout: auto !important;
	border-collapse: separate !important;
	border-spacing: 0 !important;
	margin: 0 !important;
	border: 1px solid #e5d5a7 !important;
	border-radius: 10px !important;
	overflow: hidden !important;
	background: #ffffff !important;
	font-size: 0.92rem !important;
	line-height: 1.6 !important;
	font-variant-numeric: tabular-nums;
	box-shadow: 0 2px 10px rgba(24, 24, 27, 0.05);
}
table.sa-rank-table caption {
	caption-side: top;
	text-align: right;
	font-weight: 700;
	font-size: clamp(0.72rem, 1.4vw, 0.9rem);
	color: #2a4262;
	padding: 0 0 0.45rem;
}
table.sa-rank-table thead th {
	background: #f59e0b !important;
	color: #1a1200 !important;
	font-weight: 800 !important;
	text-align: center !important;
	vertical-align: middle !important;
	padding: 0.56rem 0.28rem !important;
	border-bottom: 2px solid #d97706 !important;
	border-inline-start: 1px solid rgba(120, 53, 15, 0.16) !important;
	white-space: normal !important;
	overflow-wrap: break-word !important;
	word-break: break-word !important;
	line-height: 1.3 !important;
	min-width: 0 !important;
}
table.sa-rank-table thead th:first-child {
	border-inline-start: 0 !important;
	text-align: right !important;
}
table.sa-rank-table tbody td {
	padding: 0.44rem 0.22rem !important;
	text-align: center !important;
	vertical-align: middle !important;
	color: #1f2937 !important;
	border-top: 1px solid #efe7cf !important;
	border-inline-start: 1px solid #f3ecd9 !important;
	white-space: normal !important;
	overflow-wrap: anywhere !important;
	word-break: break-word !important;
	min-width: 0 !important;
}
table.sa-rank-table tbody td:first-child,
table.sa-rank-table tbody th:first-child {
	border-inline-start: 0 !important;
	text-align: right !important;
	font-weight: 700;
	color: #92400e !important;
}
table.sa-rank-table tbody tr:nth-child(even) {
	background: #fffbeb !important;
}
table.sa-rank-table tbody tr:hover {
	background: #fef3c7 !important;
}
table.sa-rank-table tbody td a {
	color: #1e3a5f !important;
	text-decoration: none !important;
	font-weight: 700;
}
table.sa-rank-table tbody td a:hover {
	text-decoration: underline !important;
}

@media (max-width: 640px) {
	/* Never crush columns: the table keeps a readable minimum width and the
	   wrapper (.sa-table-scroll, role=region tabindex=0) scrolls instead. */
	table.sa-rank-table {
		min-width: 560px !important;
		font-size: 0.84rem !important;
		line-height: 1.55 !important;
		border-radius: 8px !important;
	}
	table.sa-rank-table thead th {
		padding: 0.45rem 0.4rem !important;
	}
	table.sa-rank-table tbody td,
	table.sa-rank-table tbody th {
		padding: 0.42rem 0.5rem !important;
		line-height: 1.55 !important;
	}
	table.sa-rank-table caption {
		font-size: 0.84rem;
	}
}

/* FAQ Accordion styling */
section.sa-faq-visible,
section.sa-faq {
	margin: 1.6rem 0 1.1rem;
}
section.sa-faq-visible > h2,
section.sa-faq > h2 {
	font-size: 1.08rem;
	margin: 0 0 0.7rem;
	color: #1e293b;
}
details.sa-faq-item {
	border: 1px solid #e5d5a7;
	border-radius: 10px;
	background: #fffdf7;
	margin: 0 0 0.55rem;
	overflow: hidden;
	transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
details.sa-faq-item[open] {
	border-color: #f59e0b;
	box-shadow: 0 3px 10px rgba(245, 158, 11, 0.12);
}
details.sa-faq-item > summary {
	list-style: none;
	cursor: pointer;
	padding: 0.72rem 0.9rem;
	font-weight: 700;
	font-size: 0.88rem;
	line-height: 1.5;
	color: #1e293b;
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 0.75rem;
	user-select: none;
}
details.sa-faq-item > summary::-webkit-details-marker {
	display: none;
}
details.sa-faq-item > summary::after {
	content: "+";
	flex: 0 0 1.45rem;
	width: 1.45rem;
	height: 1.45rem;
	display: inline-flex;
	align-items: center;
	justify-content: center;
	border-radius: 999px;
	background: #fef3c7;
	color: #92400e;
	font-size: 1rem;
	font-weight: 800;
	line-height: 1;
}
details.sa-faq-item[open] > summary::after {
	content: "−";
	background: #f59e0b;
	color: #1a1200;
}
details.sa-faq-item > .sa-faq-answer,
details.sa-faq-item > p {
	margin: 0;
	padding: 0 0.9rem 0.82rem;
	font-size: 0.84rem;
	line-height: 1.68;
	color: #334155;
	border-top: 1px solid #f3ecd9;
	padding-top: 0.62rem;
}
details.sa-faq-item > .sa-faq-answer p {
	margin: 0 0 0.45rem;
}
details.sa-faq-item > .sa-faq-answer p:last-child {
	margin-bottom: 0;
}

/* Separate, delicate, compact Sources box */
.sa-sources,
.sa-sources--compact {
	margin: 1.5rem 0 0.75rem !important;
	padding: 0.58rem 0.78rem !important;
	background: #f8fafc !important;
	border: 1px solid #e2e8f0 !important;
	border-top: 2px dashed #cbd5e1 !important;
	border-radius: 9px !important;
	font-size: 0.72rem !important;
	line-height: 1.52 !important;
	color: #64748b !important;
}
.sa-sources h2,
.sa-sources h3,
.sa-sources--compact h2,
.sa-sources--compact h3 {
	font-size: 0.76rem !important;
	font-weight: 700 !important;
	letter-spacing: 0;
	color: #475569 !important;
	margin: 0 0 0.32rem !important;
	padding: 0 !important;
	border: 0 !important;
}
.sa-sources ul,
.sa-sources--compact ul {
	margin: 0 !important;
	padding-inline-start: 1.05rem !important;
}
.sa-sources li,
.sa-sources--compact li {
	margin: 0 0 0.22rem !important;
	font-size: 0.7rem !important;
	color: #64748b !important;
}
.sa-sources li:last-child,
.sa-sources--compact li:last-child {
	margin-bottom: 0 !important;
}
.sa-sources a,
.sa-sources--compact a {
	color: #475569 !important;
	text-decoration: underline;
	text-decoration-style: dotted;
}
section.sa-methodology {
	margin: 1.4rem 0 0.6rem;
	padding: 0.78rem 0.92rem;
	background: #f8fafc;
	border-radius: 10px;
	font-size: 0.82rem;
	line-height: 1.65;
	color: #475569;
	border-inline-start: 3px solid #94a3b8;
}
section.sa-methodology h2 {
	font-size: 0.9rem;
	margin: 0 0 0.35rem;
	color: #334155;
}

/* Dark mode */
@media (prefers-color-scheme: dark) {
	[data-sa-color-scheme="auto"] table.sa-rank-table { background: #171d28 !important; border-color: #6b4e16 !important; }
	[data-sa-color-scheme="auto"] table.sa-rank-table thead th { background: #d97706 !important; color: #140d00 !important; }
	[data-sa-color-scheme="auto"] table.sa-rank-table tbody td { color: #e5e7eb !important; border-color: #263042 !important; }
	[data-sa-color-scheme="auto"] table.sa-rank-table tbody tr:nth-child(even) { background: #1e2635 !important; }
	[data-sa-color-scheme="auto"] table.sa-rank-table tbody td a { color: #fcd34d !important; }
	[data-sa-color-scheme="auto"] details.sa-faq-item { background: #171d28; border-color: #334155; }
	[data-sa-color-scheme="auto"] details.sa-faq-item > summary { color: #f1f5f9; }
	[data-sa-color-scheme="auto"] details.sa-faq-item > .sa-faq-answer,
	[data-sa-color-scheme="auto"] details.sa-faq-item > p { color: #cbd5e1; border-color: #263042; }
	[data-sa-color-scheme="auto"] .sa-sources,
	[data-sa-color-scheme="auto"] section.sa-methodology { background: #131922 !important; border-color: #263042 !important; color: #94a3b8 !important; }
	[data-sa-color-scheme="auto"] .sa-sources h2,
	[data-sa-color-scheme="auto"] .sa-sources h3,
	[data-sa-color-scheme="auto"] .sa-sources a { color: #cbd5e1 !important; }
}
[data-theme="dark"] table.sa-rank-table,
[data-sa-color-scheme="dark"] table.sa-rank-table { background: #171d28 !important; border-color: #6b4e16 !important; }
[data-theme="dark"] table.sa-rank-table thead th,
[data-sa-color-scheme="dark"] table.sa-rank-table thead th { background: #d97706 !important; color: #140d00 !important; }
[data-theme="dark"] table.sa-rank-table tbody td,
[data-sa-color-scheme="dark"] table.sa-rank-table tbody td { color: #e5e7eb !important; border-color: #263042 !important; }
[data-theme="dark"] table.sa-rank-table tbody tr:nth-child(even),
[data-sa-color-scheme="dark"] table.sa-rank-table tbody tr:nth-child(even) { background: #1e2635 !important; }
[data-theme="dark"] table.sa-rank-table tbody td a,
[data-sa-color-scheme="dark"] table.sa-rank-table tbody td a { color: #fcd34d !important; }
[data-theme="dark"] details.sa-faq-item,
[data-sa-color-scheme="dark"] details.sa-faq-item { background: #171d28; border-color: #334155; }
[data-theme="dark"] details.sa-faq-item > summary,
[data-sa-color-scheme="dark"] details.sa-faq-item > summary { color: #f1f5f9; }
[data-theme="dark"] details.sa-faq-item > .sa-faq-answer,
[data-theme="dark"] details.sa-faq-item > p,
[data-sa-color-scheme="dark"] details.sa-faq-item > .sa-faq-answer,
[data-sa-color-scheme="dark"] details.sa-faq-item > p { color: #cbd5e1; border-color: #263042; }
[data-theme="dark"] .sa-sources,
[data-sa-color-scheme="dark"] .sa-sources,
[data-theme="dark"] section.sa-methodology,
[data-sa-color-scheme="dark"] section.sa-methodology { background: #131922 !important; border-color: #263042 !important; color: #94a3b8 !important; }
[data-theme="dark"] .sa-sources h2,
[data-theme="dark"] .sa-sources h3,
[data-theme="dark"] .sa-sources a,
[data-sa-color-scheme="dark"] .sa-sources h2,
[data-sa-color-scheme="dark"] .sa-sources h3,
[data-sa-color-scheme="dark"] .sa-sources a { color: #cbd5e1 !important; }
';
}

function sa_rank_table_inline_css() {
	if ( ! function_exists( 'is_singular' ) || ! is_singular() || is_admin() ) {
		return;
	}
	echo '<style id="sa-rank-table-responsive">' . sa_rank_shared_css() . "</style>\n";
}
function sa_rank_editor_inline_css() {
	echo '<style id="sa-rank-editor-responsive">' . sa_rank_shared_css() . "</style>\n";
}
function sa_rank_block_editor_assets() {
	if ( function_exists( 'wp_register_style' ) && function_exists( 'wp_enqueue_style' ) && function_exists( 'wp_add_inline_style' ) ) {
		wp_register_style( 'sa-rank-editor', false, array(), defined( 'SA_CHILD_VERSION' ) ? SA_CHILD_VERSION : '2.55.24' );
		wp_enqueue_style( 'sa-rank-editor' );
		wp_add_inline_style( 'sa-rank-editor', sa_rank_shared_css() );
	}
}
if ( function_exists( 'add_action' ) ) {
	add_action( 'wp_head', 'sa_rank_table_inline_css', 99 );
	add_action( 'admin_head', 'sa_rank_editor_inline_css', 99 );
	add_action( 'enqueue_block_editor_assets', 'sa_rank_block_editor_assets', 99 );
}

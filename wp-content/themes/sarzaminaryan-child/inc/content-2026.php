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
			 */
			if ( preg_match( '/\bclass\s*=\s*["\'][^"\']*\b(?:sa-table|sa-rank-table)\b/i', (string) $table[1] ) ) {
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
 * 2.55.23 — استایل واکنش‌گرا و بدون اسکرول افقی برای جدول‌های رتبه‌بندی (sa-rank-table)
 * با سرستون زرد کهربایی، تنظیم خودکار اندازهٔ فونت در موبایل و پنهان‌کردن تامبنیل تکراری serp_thumb در متن.
 */
function sa_rank_table_inline_css() {
	if ( ! function_exists( 'is_singular' ) || ! is_singular() || is_admin() ) {
		return;
	}
	?>
<style id="sa-rank-table-responsive">
.sa-2026-prose figure.sa-serp-thumb,
.entry-content figure.sa-serp-thumb {
	display: none;
}
.sa-2026-prose .sa-table-scroll:has(> table.sa-rank-table),
.entry-content .sa-table-scroll:has(> table.sa-rank-table),
.sa-2026-prose .sa-table-wrap:has(> table.sa-rank-table),
.entry-content .sa-table-wrap:has(> table.sa-rank-table) {
	overflow-x: visible;
	max-width: 100%;
	margin: 1.25rem 0;
}
.sa-2026-prose table.sa-rank-table,
.entry-content table.sa-rank-table {
	width: 100%;
	max-width: 100%;
	min-width: 0;
	table-layout: auto;
	border-collapse: separate;
	border-spacing: 0;
	margin: 1.25rem 0;
	border: 1px solid #e5d5a7;
	border-radius: 12px;
	overflow: hidden;
	background: #ffffff;
	font-size: clamp(0.68rem, 1.3vw, 0.9rem);
	line-height: 1.5;
	font-variant-numeric: tabular-nums;
	box-shadow: 0 2px 10px rgba(24, 24, 27, 0.05);
}
.sa-2026-prose table.sa-rank-table caption,
.entry-content table.sa-rank-table caption {
	caption-side: top;
	text-align: right;
	font-weight: 700;
	font-size: clamp(0.76rem, 1.4vw, 0.92rem);
	color: #2a4262;
	padding: 0 0 0.5rem;
}
.sa-2026-prose table.sa-rank-table thead th,
.entry-content table.sa-rank-table thead th {
	background: #f59e0b;
	color: #1a1200;
	font-weight: 800;
	text-align: center;
	vertical-align: middle;
	padding: 0.62rem 0.48rem;
	border-bottom: 2px solid #d97706;
	border-inline-start: 1px solid rgba(120, 53, 15, 0.16);
	white-space: normal;
	overflow-wrap: break-word;
	word-break: normal;
	line-height: 1.35;
}
.sa-2026-prose table.sa-rank-table thead th:first-child,
.entry-content table.sa-rank-table thead th:first-child {
	border-inline-start: 0;
}
.sa-2026-prose table.sa-rank-table tbody td,
.entry-content table.sa-rank-table tbody td {
	padding: 0.5rem 0.42rem;
	text-align: center;
	vertical-align: middle;
	color: #1f2937;
	border-top: 1px solid #efe7cf;
	border-inline-start: 1px solid #f3ecd9;
	white-space: normal;
	overflow-wrap: break-word;
	word-break: normal;
	min-width: 0;
}
.sa-2026-prose table.sa-rank-table tbody td:first-child,
.entry-content table.sa-rank-table tbody td:first-child {
	border-inline-start: 0;
	font-weight: 700;
	color: #92400e;
}
.sa-2026-prose table.sa-rank-table tbody td:nth-child(2),
.entry-content table.sa-rank-table tbody td:nth-child(2),
.sa-2026-prose table.sa-rank-table thead th:nth-child(2),
.entry-content table.sa-rank-table thead th:nth-child(2) {
	text-align: right;
}
.sa-2026-prose table.sa-rank-table tbody tr:nth-child(even),
.entry-content table.sa-rank-table tbody tr:nth-child(even) {
	background: #fffbeb;
}
.sa-2026-prose table.sa-rank-table tbody tr:hover,
.entry-content table.sa-rank-table tbody tr:hover {
	background: #fef3c7;
}
.sa-2026-prose table.sa-rank-table tbody td a,
.entry-content table.sa-rank-table tbody td a {
	color: #1e3a5f;
	text-decoration: none;
	font-weight: 700;
}
.sa-2026-prose table.sa-rank-table tbody td a:hover,
.entry-content table.sa-rank-table tbody td a:hover {
	text-decoration: underline;
}
@media (max-width: 640px) {
	.sa-2026-prose table.sa-rank-table,
	.entry-content table.sa-rank-table {
		font-size: clamp(0.54rem, 2.25vw, 0.72rem);
		line-height: 1.32;
		border-radius: 9px;
	}
	.sa-2026-prose table.sa-rank-table thead th,
	.entry-content table.sa-rank-table thead th {
		padding: 0.4rem 0.2rem;
		font-size: clamp(0.52rem, 2.1vw, 0.68rem);
	}
	.sa-2026-prose table.sa-rank-table tbody td,
	.entry-content table.sa-rank-table tbody td {
		padding: 0.36rem 0.18rem;
		min-width: 0;
	}
	.sa-2026-prose table.sa-rank-table tbody td:first-child,
	.entry-content table.sa-rank-table tbody td:first-child {
		width: 1%;
		white-space: nowrap;
		padding-inline: 0.24rem;
	}
	.sa-2026-prose table.sa-rank-table tbody td:nth-child(2),
	.entry-content table.sa-rank-table tbody td:nth-child(2) {
		padding-inline: 0.28rem;
	}
}
@media (prefers-color-scheme: dark) {
	[data-sa-color-scheme="auto"] table.sa-rank-table {
		background: #171d28;
		border-color: #6b4e16;
	}
	[data-sa-color-scheme="auto"] table.sa-rank-table thead th {
		background: #d97706;
		color: #140d00;
	}
	[data-sa-color-scheme="auto"] table.sa-rank-table tbody td {
		color: #e5e7eb;
		border-color: #263042;
	}
	[data-sa-color-scheme="auto"] table.sa-rank-table tbody tr:nth-child(even) {
		background: #1e2635;
	}
	[data-sa-color-scheme="auto"] table.sa-rank-table tbody td a {
		color: #fcd34d;
	}
}
[data-theme="dark"] table.sa-rank-table,
[data-sa-color-scheme="dark"] table.sa-rank-table {
	background: #171d28;
	border-color: #6b4e16;
}
[data-theme="dark"] table.sa-rank-table thead th,
[data-sa-color-scheme="dark"] table.sa-rank-table thead th {
	background: #d97706;
	color: #140d00;
}
[data-theme="dark"] table.sa-rank-table tbody td,
[data-sa-color-scheme="dark"] table.sa-rank-table tbody td {
	color: #e5e7eb;
	border-color: #263042;
}
[data-theme="dark"] table.sa-rank-table tbody tr:nth-child(even),
[data-sa-color-scheme="dark"] table.sa-rank-table tbody tr:nth-child(even) {
	background: #1e2635;
}
[data-theme="dark"] table.sa-rank-table tbody td a,
[data-sa-color-scheme="dark"] table.sa-rank-table tbody td a {
	color: #fcd34d;
}
</style>
	<?php
}
if ( function_exists( 'add_action' ) ) {
	add_action( 'wp_head', 'sa_rank_table_inline_css', 99 );
}

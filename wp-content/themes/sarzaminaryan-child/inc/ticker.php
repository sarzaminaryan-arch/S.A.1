<?php
/**
 * Top ticker: the 31 provinces of Iran, above the header.
 *
 * Rendered through `wp_body_open` — the first hook inside `<body>`, before the
 * header — so the bar sits at the very top of the page on every template,
 * including the legacy ones, without touching any template file.
 *
 * Rules encoded here:
 *  - one render per request (`did_action` guard: some themes call the hook twice);
 *  - no markup in the admin, in feeds, in embeds, in the REST output or in the
 *    block-editor preview;
 *  - the province list comes from `inc/provinces.php`, the single source of truth;
 *  - every name is escaped in the template part with `esc_html()`;
 *  - the bar carries no links at all (slim news-ticker behaviour).
 *
 * @package Sarzaminaryan_Child
 * @since   2.28.0
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Should the province ticker render on this request?
 *
 * @return bool
 */
function sa_province_ticker_enabled() {
	$enabled = true;

	if ( is_admin() || is_feed() || is_embed() || wp_doing_ajax() ) {
		$enabled = false;
	} elseif ( defined( 'REST_REQUEST' ) && REST_REQUEST ) {
		$enabled = false;
	} elseif ( function_exists( 'is_customize_preview' ) && is_customize_preview() ) {
		$enabled = false;
	}

	/**
	 * Filter whether the province ticker renders.
	 *
	 * @param bool $enabled Default true.
	 */
	return (bool) apply_filters( 'sa_province_ticker_enabled', $enabled );
}

/**
 * Enqueue the tiny loop helper (measured shift, pause off-screen, cleanup).
 *
 * The ticker is fully readable and moving with CSS alone; this script exists
 * only to replace the CSS `-50%` guess with the measured width of one list, so
 * the loop cannot hitch on a fractional pixel or a differing copy.
 *
 * @return void
 */
function sa_province_ticker_assets() {
	if ( ! sa_province_ticker_enabled() ) {
		return;
	}

	$path = SA_CHILD_DIR . 'assets/js/ticker.js';
	if ( ! file_exists( $path ) ) {
		return;
	}

	wp_enqueue_script(
		'sarzaminaryan-ticker',
		SA_CHILD_URI . 'assets/js/ticker.js',
		array(),
		(string) filemtime( $path ),
		array(
			'in_footer' => true,
			'strategy'  => 'defer',
		)
	);
}
add_action( 'wp_enqueue_scripts', 'sa_province_ticker_assets', 20 );

/**
 * Print the province ticker right after `<body>` opens.
 *
 * @return void
 */
function sa_render_province_ticker() {
	static $sa_done = false;

	if ( $sa_done || ! sa_province_ticker_enabled() ) {
		return;
	}

	$sa_done = true;

	get_template_part( 'template-parts/ticker/provinces' );
}
add_action( 'wp_body_open', 'sa_render_province_ticker', 1 );

<?php
/**
 * Single yellow-highlighted Share button & multi-platform share sheet (v2.50.15).
 *
 * Owner requirement:
 * - Exactly ONE share button per article/content page (never duplicated).
 * - Distinct yellow highlight (high-contrast dark ink on warm gold).
 * - Supports sharing to all social media & messaging apps via native Web Share API
 *   (when supported, opening Instagram/Rubika/Soroush/Eitaa/Bale/Telegram/WhatsApp/SMS)
 *   plus direct links for Telegram, WhatsApp, Eitaa, Bale, X, LinkedIn, Facebook,
 *   Reddit, Pinterest, Email, SMS, and one-click link copy.
 *
 * @package Sarzaminaryan_Child
 * @since   2.50.15
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Track whether the single share button has already been rendered in this request.
 *
 * @param bool|null $set Optional state setter (`true` when rendered, `false` to reset in tests).
 * @return bool
 */
function sa_share_state( $set = null ) {
	static $rendered = false;
	if ( is_bool( $set ) ) {
		$rendered = $set;
	}
	return $rendered;
}

/**
 * Store the payload used by the shared footer dialog for the single rendered button.
 *
 * @param array|null $payload Optional payload array (`url`, `title`, `text`).
 * @return array
 */
function sa_share_payload( $payload = null ) {
	static $data = array();
	if ( is_array( $payload ) ) {
		$data = $payload;
	}
	return $data;
}

/**
 * Build the direct share URLs for supported social networks and messengers.
 *
 * @param string $url   Canonical page URL.
 * @param string $title Clean page title.
 * @return array[] List of platform definitions (`id`, `label`, `href`, `external`).
 */
function sa_share_channels( $url, $title ) {
	$url   = (string) $url;
	$title = trim( function_exists( 'wp_strip_all_tags' ) ? wp_strip_all_tags( (string) $title ) : strip_tags( (string) $title ) );
	$site  = 'سرزمین آریان';
	$text  = ( '' !== $title && false === strpos( $title, $site ) ) ? $title . ' | ' . $site : ( '' !== $title ? $title : $site );
	$eu    = rawurlencode( $url );
	$et    = rawurlencode( $text );
	$ebody = rawurlencode( $text . "\n" . $url );

	return array(
		array( 'id' => 'telegram', 'label' => 'تلگرام', 'href' => 'https://t.me/share/url?url=' . $eu . '&text=' . $et, 'external' => true ),
		array( 'id' => 'whatsapp', 'label' => 'واتساپ', 'href' => 'https://wa.me/?text=' . $ebody, 'external' => true ),
		array( 'id' => 'eitaa', 'label' => 'ایتا', 'href' => 'https://eitaa.com/share/url?url=' . $eu . '&text=' . $et, 'external' => true ),
		array( 'id' => 'bale', 'label' => 'بله', 'href' => 'https://ble.ir/share?url=' . $eu . '&text=' . $et, 'external' => true ),
		array( 'id' => 'x', 'label' => 'ایکس (توییتر)', 'href' => 'https://twitter.com/intent/tweet?url=' . $eu . '&text=' . $et, 'external' => true ),
		array( 'id' => 'linkedin', 'label' => 'لینکدین', 'href' => 'https://www.linkedin.com/sharing/share-offsite/?url=' . $eu, 'external' => true ),
		array( 'id' => 'facebook', 'label' => 'فیس‌بوک', 'href' => 'https://www.facebook.com/sharer/sharer.php?u=' . $eu, 'external' => true ),
		array( 'id' => 'reddit', 'label' => 'ردیت', 'href' => 'https://www.reddit.com/submit?url=' . $eu . '&title=' . $et, 'external' => true ),
		array( 'id' => 'pinterest', 'label' => 'پینترست', 'href' => 'https://pinterest.com/pin/create/button/?url=' . $eu . '&description=' . $et, 'external' => true ),
		array( 'id' => 'email', 'label' => 'ایمیل', 'href' => 'mailto:?subject=' . $et . '&body=' . $ebody, 'external' => false ),
		array( 'id' => 'sms', 'label' => 'پیامک', 'href' => 'sms:?body=' . $ebody, 'external' => false ),
	);
}

/**
 * Return the HTML for the single yellow-highlighted Share button.
 *
 * Returns an empty string on any subsequent call in the same request so every
 * content page displays at most ONE share button.
 *
 * @param array $args Optional overrides (`url`, `title`, `label`, `class`).
 * @return string
 */
function sa_share_button_html( $args = array() ) {
	if ( sa_share_state() ) {
		return '';
	}
	if ( function_exists( 'is_front_page' ) && is_front_page() ) {
		return '';
	}
	if ( function_exists( 'is_search' ) && is_search() ) {
		return '';
	}
	if ( function_exists( 'is_404' ) && is_404() ) {
		return '';
	}

	$url = '';
	if ( is_array( $args ) && ! empty( $args['url'] ) ) {
		$url = (string) $args['url'];
	} elseif ( function_exists( 'get_permalink' ) ) {
		$url = (string) get_permalink();
	}
	if ( '' === $url ) {
		return '';
	}

	$title = '';
	if ( is_array( $args ) && ! empty( $args['title'] ) ) {
		$title = (string) $args['title'];
	} elseif ( function_exists( 'get_the_title' ) ) {
		$title = wp_strip_all_tags( (string) get_the_title() );
	}
	if ( 'rankings' === strtolower( trim( $title ) ) ) {
		$title = 'رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران';
	}

	$label = ( is_array( $args ) && ! empty( $args['label'] ) ) ? (string) $args['label'] : 'اشتراک‌گذاری';
	$extra = ( is_array( $args ) && ! empty( $args['class'] ) ) ? ' ' . sanitize_html_class( (string) $args['class'] ) : '';
	$site  = 'سرزمین آریان';
	$text  = ( '' !== $title && false === strpos( $title, $site ) ) ? $title . ' | ' . $site : ( '' !== $title ? $title : $site );

	sa_share_state( true );
	sa_share_payload(
		array(
			'url'   => $url,
			'title' => $title,
			'text'  => $text,
		)
	);

	if ( function_exists( 'wp_style_is' ) && wp_style_is( 'sa-share', 'registered' ) ) {
		wp_enqueue_style( 'sa-share' );
	}
	if ( function_exists( 'wp_script_is' ) && wp_script_is( 'sa-share', 'registered' ) ) {
		wp_enqueue_script( 'sa-share' );
	}

	$icon = '<svg class="sa-share-trigger__icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5" r="3"></circle><circle cx="6" cy="12" r="3"></circle><circle cx="18" cy="19" r="3"></circle><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"></line><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"></line></svg>';

	return '<button type="button" class="sa-share-trigger' . esc_attr( $extra ) . '" data-sa-share-open aria-haspopup="dialog" aria-expanded="false" aria-controls="sa-share-dialog" data-share-url="' . esc_attr( $url ) . '" data-share-title="' . esc_attr( $title ) . '" data-share-text="' . esc_attr( $text ) . '">'
		. $icon
		. '<span>' . esc_html( $label ) . '</span>'
		. '</button>';
}

/**
 * Echo the single yellow-highlighted Share button.
 *
 * @param array $args Optional overrides passed to `sa_share_button_html()`.
 * @return void
 */
function sa_share_render_button( $args = array() ) {
	echo sa_share_button_html( $args ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
}

/**
 * Return the accessible share sheet/dialog markup (printed once in `wp_footer`).
 *
 * @return string
 */
function sa_share_dialog_html() {
	if ( ! sa_share_state() ) {
		return '';
	}
	$data = sa_share_payload();
	$url  = isset( $data['url'] ) ? (string) $data['url'] : '';
	if ( '' === $url ) {
		return '';
	}
	$title    = isset( $data['title'] ) ? (string) $data['title'] : '';
	$text     = isset( $data['text'] ) ? (string) $data['text'] : $title;
	$channels = sa_share_channels( $url, $title );

	$out  = '<div id="sa-share-dialog" class="sa-share-modal" role="dialog" aria-modal="true" aria-labelledby="sa-share-dialog-title" dir="rtl" hidden>';
	$out .= '<div class="sa-share-modal__backdrop" data-sa-share-close></div>';
	$out .= '<div class="sa-share-modal__panel" tabindex="-1">';
	$out .= '<div class="sa-share-modal__head">';
	$out .= '<h2 id="sa-share-dialog-title" class="sa-share-modal__title">اشتراک‌گذاری این صفحه</h2>';
	$out .= '<button type="button" class="sa-share-modal__close" data-sa-share-close aria-label="بستن پنجره اشتراک‌گذاری">×</button>';
	$out .= '</div>';

	if ( '' !== $title ) {
		$out .= '<p class="sa-share-modal__subject">' . esc_html( $title ) . '</p>';
	}

	$out .= '<button type="button" class="sa-share-modal__native" data-sa-share-native hidden>اشتراک‌گذاری در همهٔ برنامه‌های دستگاه (اینستاگرام، روبیکا، سروش و…)</button>';

	$out .= '<ul class="sa-share-modal__grid">';
	foreach ( $channels as $ch ) {
		$attrs = ! empty( $ch['external'] ) ? ' target="_blank" rel="noopener noreferrer nofollow"' : ' rel="nofollow"';
		$out  .= '<li><a class="sa-share-ch sa-share-ch--' . esc_attr( $ch['id'] ) . '" href="' . esc_url( $ch['href'] ) . '"' . $attrs . ' data-sa-share-channel="' . esc_attr( $ch['id'] ) . '"><span>' . esc_html( $ch['label'] ) . '</span></a></li>';
	}
	$out .= '</ul>';

	$out .= '<div class="sa-share-modal__copy">';
	$out .= '<label for="sa-share-copy-input" class="screen-reader-text">نشانی صفحه برای کپی</label>';
	$out .= '<input id="sa-share-copy-input" class="sa-share-modal__input" type="text" readonly dir="ltr" value="' . esc_attr( $url ) . '">';
	$out .= '<button type="button" class="sa-share-modal__copy-btn" data-sa-share-copy data-copy-url="' . esc_attr( $url ) . '" data-copy-text="' . esc_attr( $text ) . '">کپی پیوند</button>';
	$out .= '</div>';
	$out .= '<p class="sa-share-modal__status" role="status" aria-live="polite" data-sa-share-status></p>';
	$out .= '<p class="sa-share-modal__note">بازنشر مطالب و داده‌ها با ذکر نام «سرزمین آریان» مجاز است.</p>';
	$out .= '</div></div>';

	return $out;
}

/**
 * Print the share dialog once in the document footer when a button was rendered.
 *
 * @return void
 */
function sa_share_print_dialog() {
	echo sa_share_dialog_html(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
}
if ( function_exists( 'add_action' ) ) {
	add_action( 'wp_footer', 'sa_share_print_dialog', 40 );
}

/**
 * Register (and enqueue on singular views) the lightweight share assets.
 *
 * @return void
 */
function sa_share_register_assets() {
	wp_register_style(
		'sa-share',
		SA_CHILD_URI . 'assets/css/share.css',
		array(),
		sa_child_asset_version( 'assets/css/share.css' )
	);
	wp_register_script(
		'sa-share',
		SA_CHILD_URI . 'assets/js/share.js',
		array(),
		sa_child_asset_version( 'assets/js/share.js' ),
		true
	);

	if ( is_singular() && ! is_front_page() ) {
		wp_enqueue_style( 'sa-share' );
		wp_enqueue_script( 'sa-share' );
	}
}
if ( function_exists( 'add_action' ) ) {
	add_action( 'wp_enqueue_scripts', 'sa_share_register_assets', 28 );
}

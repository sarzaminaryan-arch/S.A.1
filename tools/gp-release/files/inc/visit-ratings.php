<?php
/** Guest reports belong to the attraction and use WordPress's moderation queue. */
defined( 'ABSPATH' ) || exit;
function sa_trip_axes() {
	return array(
		'appeal' => 'رضایت از بازدید', 'view' => 'زیبایی منظره',
		'family' => 'مناسب خانواده', 'comfort' => 'امکانات رفاهی',
		'effort' => 'سختی مسیر', 'risk' => 'میزان خطر',
		'camp' => 'مناسب کمپ', 'history' => 'جذابیت تاریخی',
	);
}
function sa_trip_report( $id ) {
	if ( 'attraction' !== get_post_type( $id ) || 'compact' !== get_post_meta( $id, '_sa_visit_layout', true ) ) {
		return array();
	}
	$data = get_post_meta( $id, '_sa_trip_report', true );
	if ( is_string( $data ) ) { $data = json_decode( $data, true ); }
	return is_array( $data ) && ! empty( $data['scores'] ) && is_array( $data['scores'] ) ? $data : array();
}
function sa_trip_number( $n ) {
	return strtr( (string) $n, array_combine( str_split( '0123456789.' ), preg_split( '//u', '۰۱۲۳۴۵۶۷۸۹٫', -1, PREG_SPLIT_NO_EMPTY ) ) );
}
function sa_trip_vote_values( $raw, $report ) {
	if ( ! is_array( $raw ) ) { return false; }
	$out = array();
	foreach ( $raw as $k => $n ) {
		if ( ! isset( sa_trip_axes()[ $k ], $report['scores'][ $k ] ) || ! is_int( $n ) || $n < 1 || $n > 5 ) {
			return false;
		}
		$out[ $k ] = $n;
	}
	return $out;
}
function sa_trip_totals( $id, $report ) {
	$totals = array();
	$ids = get_comments( array( 'post_id' => $id, 'status' => 'approve', 'meta_key' => '_sa_trip_votes', 'fields' => 'ids', 'number' => 0 ) );
	if ( $ids ) { update_meta_cache( 'comment', $ids ); }
	foreach ( $ids as $cid ) {
		$votes = get_comment_meta( $cid, '_sa_trip_votes', true );
		if ( ! is_array( $votes ) ) { continue; }
		foreach ( $votes as $k => $score ) {
			if ( sa_trip_vote_values( array( $k => $score ), $report ) ) {
				$totals[ $k ]['count'] = 1 + ( $totals[ $k ]['count'] ?? 0 );
				$totals[ $k ]['sum'] = $score + ( $totals[ $k ]['sum'] ?? 0 );
			}
		}
	}
	return $totals;
}
function sa_trip_receive() {
	$id = isset( $_POST['poi'] ) && is_scalar( $_POST['poi'] ) ? absint( $_POST['poi'] ) : 0;
	$report = $id ? sa_trip_report( $id ) : array();
	if ( ! $report || 'publish' !== get_post_status( $id ) || post_password_required( $id ) || ! comments_open( $id ) || ! sa_comments_2026_allowed( $id ) ) {
		wp_send_json_error( 'ارسال برای این صفحه باز نیست.', 403 );
	}
	if ( 'token' === ( $_POST['step'] ?? '' ) ) {
		wp_send_json_success( wp_create_nonce( 'sa_trip_' . $id ) );
	}
	if ( ! isset( $_REQUEST['token'] ) || ! is_string( $_REQUEST['token'] ) || ! check_ajax_referer( 'sa_trip_' . $id, 'token', false ) ) { wp_send_json_error( 'لطفاً دوباره تلاش کنید.', 403 ); }
	$raw = $_POST['votes'] ?? '';
	$note = $_POST['note'] ?? '';
	if ( ! is_string( $raw ) || strlen( $raw ) > 512 || ! is_string( $note ) || strlen( $note ) > 4000 ) {
		wp_send_json_error( 'متن یا رأی نامعتبر است.', 400 );
	}
	$note = sanitize_textarea_field( wp_unslash( $note ) );
	$votes = sa_trip_vote_values( json_decode( wp_unslash( $raw ), true ), $report );
	if ( false === $votes || ( ! $votes && '' === $note ) || ! empty( $_POST['website'] ) ) {
		wp_send_json_error( 'یک امتیاز معتبر یا یک نظر بنویسید.', 400 );
	}
	$bucket = 'sa_trip_' . wp_hash( $id . ':' . ( $_SERVER['REMOTE_ADDR'] ?? '' ) );
	if ( get_transient( $bucket ) ) { wp_send_json_error( 'لطفاً کمی صبر کنید و رأی تکراری نفرستید.', 429 ); }
	// WP checks duplicates by author + text. Distinguish two guests giving the same
	// score, but do not link a visitor across destinations or expose their IP.
	$summary = array();
	foreach ( $votes as $key => $score ) {
		$summary[] = sa_trip_axes()[ $key ] . ': ' . sa_trip_number( $score ) . ' از ۵';
	}
	// Force manual review even when site-wide guest comments are normally auto-approved.
	$hold = static function ( $state ) { return in_array( $state, array( 'spam', 'trash' ), true ) || is_wp_error( $state ) ? $state : 0; };
	add_filter( 'pre_comment_approved', $hold, PHP_INT_MAX );
	try {
		$result = wp_new_comment( wp_slash( array(
			'comment_post_ID' => $id, 'comment_author' => 'مسافر مهمان ' . sa_trip_number( wp_rand( 10000, 99999 ) ), 'comment_author_email' => '', 'comment_author_url' => '',
			'comment_content' => trim( $note . "\n" . implode( '، ', $summary ) ),
			'comment_type' => 'comment', 'user_id' => 0, 'comment_meta' => array( '_sa_trip_votes' => $votes ),
		) ), true );
	} finally { remove_filter( 'pre_comment_approved', $hold, PHP_INT_MAX ); }
	if ( is_wp_error( $result ) || ! $result ) { wp_send_json_error( 'ارسال نشد. متن یا رأی تکراری را بررسی کنید.', 400 ); }
	set_transient( $bucket, 1, 120 );
	wp_send_json_success( 'ممنون! پس از بررسی، دیدگاه و امتیازهای تأییدشده نمایش داده می‌شن.' );
}
add_action( 'wp_ajax_nopriv_sa_trip', 'sa_trip_receive' );
add_action( 'wp_ajax_sa_trip', 'sa_trip_receive' );
add_action( 'wp_enqueue_scripts', static function () {
	if ( is_singular( 'attraction' ) && sa_trip_report( get_queried_object_id() ) ) {
		wp_enqueue_style( 'sa-trip', SA_CHILD_URI . 'assets/css/trip.css', array( 'sa-visit' ), SA_CHILD_VERSION );
		wp_enqueue_script( 'sa-trip', SA_CHILD_URI . 'assets/js/trip.js', array(), SA_CHILD_VERSION, true );
	}
}, 35 );
function sa_trip_panel( $id, $report, $demo = false ) {
	$totals = $demo ? array() : sa_trip_totals( $id, $report );
	$open = $demo || ( comments_open( $id ) && sa_comments_2026_allowed( $id ) );
	$endpoint = $demo ? '' : wp_make_link_relative( admin_url( 'admin-ajax.php' ) );
	require __DIR__ . '/trip-panel.php';
}

// Older trip drafts embedded numbered links to the former bibliography.
add_filter( 'the_content', static function ( $html ) {
	if ( false !== strpos( $html, '#ts-' ) && is_singular( 'attraction' ) && sa_trip_report( get_the_ID() ) ) {
		$html = preg_replace( '~<sup>(?:<a href="#ts-[0-9]+">\[[۰-۹0-9]+\]</a>)+</sup>~u', '', $html );
	}
	return $html;
}, 8 );

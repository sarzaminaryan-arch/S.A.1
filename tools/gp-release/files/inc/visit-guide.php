<?php
/** New attractions only. Never backfill or rewrite existing published pages. */
defined( 'ABSPATH' ) || exit;
function sa_visit_first_publication( $new, $old, $post ) {
	if ( 'attraction' !== $post->post_type || $new === $old ) {
		return;
	}
	if ( 'publish' === $old ) {
		// If an old article goes back to draft and is later republished, keep its layout.
		add_post_meta( $post->ID, '_sa_visit_layout', 'original', true );
		return;
	}
	if ( 'publish' !== $new ) {
		return;
	}
	if ( in_array( $old, array( 'new', 'auto-draft', 'draft', 'pending', 'future' ), true ) ) {
		add_post_meta( $post->ID, '_sa_visit_layout', 'compact', true );
	}
}
add_action( 'transition_post_status', 'sa_visit_first_publication', 10, 3 );
function sa_visit_template( $template ) {
	if ( is_singular( 'attraction' ) && 'compact' === get_post_meta( get_queried_object_id(), '_sa_visit_layout', true ) ) {
		return dirname( __DIR__ ) . '/visit-guide.php';
	}
	return $template;
}
add_filter( 'single_template', 'sa_visit_template' );

/** The homepage counts published posts, never file inventory or scheduled posts. */
function sa_live_totals() {
	$reading = array_unique( array( 'post', 'travel_route', sa_guide_type() ) );
	return array(
		'attractions' => sa_2026_count( 'attraction' ),
		'reading'     => array_sum( array_map( 'sa_2026_count', $reading ) ),
	);
}

/** Approximate visible tabs. One bounded, expiring set; no IP, URL or account data. */
function sa_presence_update( $set, $key, $now ) {
	$set = array_filter( (array) $set, static function ( $last ) use ( $now ) {
		return $last > $now - 180;
	} );
	unset( $set[ $key ] );
	$set[ $key ] = $now;
	return array_slice( $set, -4096, null, true );
}
function sa_visit_pulse( $request ) {
	// v2.55.42 (Phase-2 index cleanup): crawlers/bots fetch this POST-only
	// endpoint with GET and Google logged `/wp-json/sa-public/v1/presence`
	// as a Coverage 404. A GET probe is not a missing page — answer 204
	// No Content instead of rest_no_route 404. POST validation is manual
	// now (route args are shared across methods), same pattern/limits.
	if ( 'GET' === $request->get_method() ) {
		return new WP_REST_Response( null, 204 );
	}
	$tab = (string) $request['tab'];
	if ( ! preg_match( '/^[a-f0-9]{24}$/', $tab ) ) {
		return new WP_Error( 'rest_invalid_param', 'Invalid parameter(s): tab', array( 'status' => 400 ) );
	}
	$key = substr( hash( 'sha256', $tab ), 0, 16 );
	$set = sa_presence_update( get_transient( 'sa_visit_tabs' ) ?: array(), $key, time() );
	set_transient( 'sa_visit_tabs', $set, 180 );
	$data = array( 'online' => count( $set ) );
	if ( $request['home'] ) {
		$data += sa_live_totals();
	}
	return new WP_REST_Response( $data, 200, array( 'Cache-Control' => 'private, no-store' ) );
}
add_action( 'rest_api_init', static function () {
	register_rest_route( 'sa-public/v1', '/presence', array(
		// v2.55.42: GET added for the 204 probe answer above; POST behaviour unchanged.
		'methods' => array( 'POST', 'GET' ), 'callback' => 'sa_visit_pulse', 'permission_callback' => '__return_true',
		'args' => array(
			'tab' => array( 'type' => 'string', 'required' => false, 'pattern' => '^[a-f0-9]{24}$', 'maxLength' => 24 ),
			'home' => array( 'type' => 'boolean', 'default' => false ),
		),
	) );
} );
// v2.55.42: a live-presence API must never enter the index even if a crawler
// follows the URL from somewhere — belt and braces next to the GET 204.
add_filter( 'rest_pre_serve_request', static function ( $served, $result, $request, $server ) {
	$route = (string) $request->get_route();
	if ( false !== strpos( $route, '/sa-public/' ) && ! headers_sent() ) {
		@header( 'X-Robots-Tag: noindex, nofollow', true );
	}
	return $served;
}, 10, 4 );
add_action( 'wp_enqueue_scripts', static function () {
	wp_enqueue_script( 'sa-pulse', SA_CHILD_URI . 'assets/js/pulse.js', array(), SA_CHILD_VERSION, true );
	wp_localize_script( 'sa-pulse', 'saPulse', array( 'url' => wp_make_link_relative( rest_url( 'sa-public/v1/presence' ) ) ) );
} );
add_action( 'wp_enqueue_scripts', static function () {
	if ( sa_visit_template( '' ) ) {
		wp_enqueue_style( 'sa-visit', SA_CHILD_URI . 'assets/css/visit.css', array(), SA_CHILD_VERSION );
	}
}, 30 );

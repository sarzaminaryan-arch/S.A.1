<?php
if ( 'cli' !== PHP_SAPI ) { exit; }
define( 'ABSPATH', __DIR__ );
function add_action() {}
function add_filter() {}
function esc_html( $s ) { return htmlspecialchars( $s ); }
function esc_url( $s ) { return esc_html( $s ); }
require __DIR__ . '/../gp-release/files/inc/visit-ratings.php';
$data = json_decode( file_get_contents( __DIR__ . '/jolfa.json' ), true );
sa_trip_panel( 1, $data['report'], true );

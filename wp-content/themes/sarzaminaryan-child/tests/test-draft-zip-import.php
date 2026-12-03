<?php
/** Isolated importer contract tests; no WordPress database or site contact. */
define( 'ABSPATH', __DIR__ ); define( 'MB_IN_BYTES', 1048576 );
class WP_Error { private $message; function __construct( $code, $message ) { $this->message = $message; } function get_error_message() { return $this->message; } }
function is_wp_error( $x ) { return $x instanceof WP_Error; }
function add_action( ...$args ) {} function add_filter( ...$args ) {} function remove_filter( ...$args ) {}
function sanitize_text_field( $x ) { return trim( strip_tags( $x ) ); } function wp_kses_post( $x ) { return $x; }
function wp_slash( $x ) { return $x; } function get_current_user_id() { return 1; } function wp_json_encode( $x, $flags = 0 ) { return json_encode( $x, $flags ); }
$GLOBALS['posts'] = array( 422 => (object) array( 'post_type' => 'city', 'post_name' => 'example', 'post_status' => 'publish' ) );
$GLOBALS['metadata'] = array();
function get_post( $id ) { return isset( $GLOBALS['posts'][$id] ) ? $GLOBALS['posts'][$id] : null; }
function get_post_status( $id ) { return get_post( $id )->post_status; }
function wp_insert_post( $data, $error ) { $id = count( $GLOBALS['posts'] ) + 1000; $GLOBALS['posts'][$id] = (object) $data; return $id; }
function update_post_meta( $id, $key, $value ) { $GLOBALS['metadata'][$id][$key] = $value; return true; }
function get_post_meta( $id, $key, $single ) { return isset( $GLOBALS['metadata'][$id][$key] ) ? $GLOBALS['metadata'][$id][$key] : ''; }
function get_posts( $args ) { foreach ( $GLOBALS['metadata'] as $id => $meta ) { if ( isset( $meta[$args['meta_key']] ) && $meta[$args['meta_key']] === $args['meta_value'] ) { return array( $id ); } } return array(); }
require dirname( __DIR__ ) . '/inc/draft-zip-import.php';
function check( $ok, $message ) { if ( ! $ok ) { fwrite( STDERR, "FAIL: $message\n" ); exit( 1 ); } echo "OK: $message\n"; }
function archive( $files ) { $path = tempnam( sys_get_temp_dir(), 'ziptest' ); $z = new ZipArchive(); $z->open( $path, ZipArchive::OVERWRITE ); foreach ( $files as $name => $value ) { $z->addFromString( $name, $value ); } $z->close(); return $path; }
$stem = 'pages/example-422';
$src = array( 'id' => 422, 'slug' => 'example', 'name' => 'نمونه' );
$meta = array( 'sa_city_slug' => 'example', 'sa_faq' => array( array( 'q' => 'پرسش', 'a' => 'پاسخ' ) ), 'sa_sources' => 'منبع' );
$files = array( $stem . '.html' => '<p>متن</p>', $stem . '.json' => json_encode( $src ), $stem . '.meta.json' => json_encode( $meta ) );
$path = archive( $files ); $pages = sa_draft_zip_read( $path ); unlink( $path );
check( ! is_wp_error( $pages ) && count( $pages ) === 1, 'valid ZIP accepted' );
$results = sa_draft_zip_import( $pages ); $id = $results[0]['id'];
check( $id && 'draft' === get_post_status( $id ) && 422 === get_post_meta( $id, 'sa_draft_target_id', true ), 'new draft references target' );
check( 'publish' === get_post_status( 422 ), 'original untouched' );
check( json_decode( get_post_meta( $id, 'sa_faq', true ), true ) === $meta['sa_faq'], 'FAQ round trip' );
check( $id === sa_draft_zip_import( $pages )[0]['id'] && count( $GLOBALS['posts'] ) === 2, 'same article imported only once' );
$bad = $files; unset( $bad[$stem . '.meta.json'] ); $path = archive( $bad ); check( is_wp_error( sa_draft_zip_read( $path ) ), 'missing meta rejected' ); unlink( $path );
$bad = $files; $src['review_status'] = 'QUARANTINED'; $bad[$stem . '.json'] = json_encode( $src ); $path = archive( $bad ); check( is_wp_error( sa_draft_zip_read( $path ) ), 'quarantined article rejected' ); unlink( $path );
$bad = $files; $meta['_thumbnail_id'] = '1'; $bad[$stem . '.meta.json'] = json_encode( $meta ); $path = archive( $bad ); check( is_wp_error( sa_draft_zip_read( $path ) ), 'unsupported metadata rejected' ); unlink( $path );
if ( isset( $argv[1] ) ) { $bundle = sa_draft_zip_read( $argv[1] ); check( ! is_wp_error( $bundle ) && count( $bundle ) === 10, 'A3 bundle compatibility' ); }

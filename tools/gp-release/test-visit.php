<?php
/** Standalone tests; also runnable beside an unpacked GP child. */
define( 'ABSPATH', __DIR__ . '/' );
function add_filter() {}
function add_action() {}
function get_theme_mod() { return 'hard'; }
function apply_filters( $key, $value ) { return $value; }
function is_singular( $type ) { return 'attraction' === $type; }
function get_queried_object_id() { return 1; }
function add_post_meta( $id, $key, $value ) { $GLOBALS['meta'][ $id ][ $key ] ??= $value; }
function get_post_meta( $id, $key ) { return $GLOBALS['meta'][ $id ][ $key ] ?? ''; }
function sa_guide_type() { return 'guide'; }
function sa_2026_count( $type ) { return $GLOBALS['counts'][ $type ] ?? 0; }
function verify_visit( $ok, $msg ) { if ( ! $ok ) { throw new Exception( $msg ); } }
$pack = is_dir( __DIR__ . '/sa-gp-child' );
$dir = __DIR__ . ( $pack ? '/sa-gp-child' : '/files' );
require $dir . '/inc/visit-guide.php';
require ( $pack ? $dir : __DIR__ . '/../../wp-content/themes/sarzaminaryan-child' ) . '/inc/publish-gate.php';
$old = (object) array( 'ID' => 2, 'post_type' => 'attraction' );
sa_visit_first_publication( 'publish', 'publish', $old );
verify_visit( ! isset( $meta[2] ), 'No edit on old article' );
sa_visit_first_publication( 'draft', 'publish', $old );
sa_visit_first_publication( 'publish', 'draft', $old );
verify_visit( 'original' === $meta[2]['_sa_visit_layout'], 'Old layout retained on republication' );
$new = (object) array( 'ID' => 1, 'post_type' => 'attraction' );
verify_visit( 'old' === sa_visit_template( 'old' ), 'No migration' );
sa_visit_first_publication( 'publish', 'draft', $new );
verify_visit( is_file( sa_visit_template( 'old' ) ), 'New layout' );
$issues = array( 'سئو: عنوان', 'بهداشت محتوا: یادداشت' );
verify_visit( array( array( $issues[1] ), array( $issues[0] ) ) === sa_gate_apply_policy( $issues, array(), 'attraction' ), 'Missing fields advisory' );
verify_visit( $issues === sa_gate_apply_policy( $issues, array(), 'city' )[0], 'City policy unchanged' );
$counts = array( 'attraction' => 2, 'post' => 4 );
verify_visit( array( 'attractions' => 2, 'reading' => 4 ) === sa_live_totals(), 'No double-count when no guides' );
$counts['attraction']++;
verify_visit( 3 === sa_live_totals()['attractions'], 'Publication' );
$counts['attraction']--;
verify_visit( 2 === sa_live_totals()['attractions'], 'Unpublish' );
verify_visit( array( 'b' => 181, 'a' => 200 ) === sa_presence_update( array( 'c' => 20, 'a' => 60, 'b' => 181 ), 'a', 200 ), 'Unique and expire' );
function get_header() {}
function get_footer() {}
function have_posts() { static $i = 0; return 0 === $i++ % 2; }
function the_post() {}
function get_the_ID() { return 1; }
function post_password_required() { return false; }
function sa_attraction_hero_media() { return array(); }
function sa_map_url() { return ''; }
function sa_get_valid_faq() { return array(); }
function esc_url( $url ) { return $url; }
function esc_html( $s ) { return htmlspecialchars( $s ); }
function sa_archive_url() { return 'https://sarzaminaryan.ir/attraction/'; }
function sa_get_parent() { return null; }
function the_title() { echo 'دریاچه شورابیل اردبیل'; }
function has_excerpt() { return false; }
function the_content() { echo '<p>مسیر پیاده‌روی</p>'; }
function get_the_author() { return ''; }
function get_the_modified_date() { return '۲۰۲۶'; }
function sa_sources_section() {}
function sa_comments_2026_render() {}
ob_start();
require sa_visit_template( '' );
$html = ob_get_clean();
verify_visit( 1 === substr_count( $html, '<h1>' ) && false !== strpos( $html, 'مسیر پیاده‌روی' ) && ! preg_match( '~<img|<dl|<aside|<details|<figcaption~', $html ), 'Sparse draft with no photo or empty rows' );
echo "PASS: compact template, publication policy, old pages, totals and expiry\n";

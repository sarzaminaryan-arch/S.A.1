<?php
/** Regression for pre-existing gallery HTML and new article imports. */
define( 'ABSPATH', __DIR__ . '/' );
define( 'SA_CHILD_URI', 'https://example.org/theme/' );
function add_action() {}
function add_filter() {}
function is_admin() { return false; }
function esc_html( $s ) { return htmlspecialchars( $s ); }
function esc_url( $s ) { return $s; }
function esc_attr( $s ) { return htmlspecialchars( $s ); }
function verify_photo( $ok, $msg ) {
	if ( ! $ok ) { throw new Exception( $msg ); }
}
$root = dirname( __DIR__ );
require $root . '/inc/featured-images.php';
require $root . '/inc/ready-articles.php';
require $root . '/inc/template-tags.php';
$records = require $root . '/data/ready-articles.php';
$item = $records['margoon-falls']['gallery']['drone'];
$photo = sa_ready_articles_figure( $item );
verify_photo( false !== strpos( $photo, $item['alt'] ) && false === strpos( $photo, 'figcaption' ), 'New Margoon image' );
$caption = '<figcaption><span class="sa-article-image-caption">' . $item['caption'] . '</span><small class="sa-article-image-attribution">عکس: ' . $item['credit'] . ' تغییر: ' . $item['edit_note'] . '</small></figcaption>';
$stored = str_replace( '</figure>', $caption . '</figure>', $photo );
$next = '<h2>آبشار مارگون کجاست و چگونه برویم؟</h2><a href="map.pdf" download>دانلود نقشه</a>';
verify_photo( sa_reader_photo_captions( $stored . $next ) === $photo . $next, 'Stored Margoon HTML' );
verify_photo( sa_reader_photo_captions( '<p class="wp-caption-text">شرح</p><dd class="wp-caption-text gallery-caption">تغییر</dd>' ) === '', 'Classic galleries' );
$protected = '<pre>' . $stored . '</pre><figure><video></video><figcaption>ویدیو</figcaption></figure><img src="a"><figcaption class="sa-guide-topic-card__body">آموزش</figcaption>';
verify_photo( sa_reader_photo_captions( $protected ) === $protected, 'Other content intact' );
$item['credit'] = 'Photographer';
$item['license_name'] = 'CC BY 4.0';
$item['license_url'] = 'https://creativecommons.org/licenses/by/4.0/';
$licensed = sa_reader_photo_captions( sa_ready_articles_figure( $item ) . $next );
verify_photo( false === strpos( $licensed, '<figcaption' ) && false === strpos( $licensed, $item['edit_note'] ) && strpos( $licensed, 'Photographer' ) > strpos( $licensed, $next ), 'Attribution only at end' );
$credits = array();
$plain = sa_protect_photo_credit_captions( $licensed, $credits );
verify_photo( false === strpos( $plain, 'creativecommons' ) && strtr( $plain, $credits ) === $licensed, 'License attribution survives citation filter' );
echo "PASS: old/new Margoon, galleries, credits, links and instructional content\n";

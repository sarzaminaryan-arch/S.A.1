<?php
/**
 * Minimal front-page footer (2.49.0) — loaded by front-page.php via get_footer( 'home' ).
 *
 * خط جداکننده، لوگو، چیپ‌های متنی از منوی وردپرس (footer → primary → فهرست قالب)،
 * یک جملهٔ معرفی. بدون کارت «درباره»، بدون «ثبت تجربه»، بدون اعتبار قالب.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

$sa_brand = function_exists( 'sa_brand_name' ) ? sa_brand_name() : get_bloginfo( 'name' );
/* فوتر آبی تیره (درخواست مالک ۲۰۲۶-۱۲-۱۹): لاک‌آپ سفید روی سطح تیره. */
$sa_logo  = function_exists( 'sa_brand_logo' ) ? sa_brand_logo( 'light', 480 ) : array( 'url' => '', 'width' => 480, 'height' => 200 );
?>
<footer class="sa-fp-footer">
	<div class="sa-fp-footer__in">
		<a class="sa-fp-brand" href="<?php echo esc_url( home_url( '/' ) ); ?>" rel="home" aria-label="<?php echo esc_attr( $sa_brand ); ?>">
			<?php if ( ! empty( $sa_logo['url'] ) ) : ?>
				<img class="sa-fp-brand__logo" src="<?php echo esc_url( $sa_logo['url'] ); ?>" alt="" width="<?php echo (int) round( $sa_logo['width'] / 6 ); ?>" height="<?php echo (int) round( $sa_logo['height'] / 6 ); ?>" loading="lazy" decoding="async">
			<?php else : ?>
				<strong class="sa-fp-brand__name"><?php echo esc_html( $sa_brand ); ?></strong>
			<?php endif; ?>
			<span class="sa-fp-brand__dot" aria-hidden="true"></span>
		</a>

		<nav class="sa-fp-footer__nav" aria-label="<?php esc_attr_e( 'پیوندهای پابرگ', 'sarzaminaryan-child' ); ?>">
			<?php
			// v2.54.0 (owner): the complete category set on every footer —
			// the theme's explore list, with the nine rankings sections
			// nested under the rankings chip.
			$sa_links = function_exists( 'sa_2026_footer_explore' ) ? sa_2026_footer_explore() : array();
			echo '<ul class="sa-fp-chips">';
			foreach ( $sa_links as $sa_link ) {
				printf( '<li><a href="%s">%s</a></li>', esc_url( $sa_link['url'] ), esc_html( $sa_link['label'] ) );
				if ( ! empty( $sa_link['children'] ) ) {
					foreach ( (array) $sa_link['children'] as $sa_child_link ) {
						printf( '<li><a href="%s">%s</a></li>', esc_url( $sa_child_link['url'] ), esc_html( $sa_child_link['label'] ) );
					}
				}
			}
			echo '</ul>';
			?>
		</nav>

		<p class="sa-fp-footer__tag"><?php echo esc_html( $sa_brand ); ?> — <?php esc_html_e( 'رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران با دادهٔ رسمی؛ مرجع مستقل شناخت ایران.', 'sarzaminaryan-child' ); ?></p>
	</div>
</footer>

<?php wp_footer(); ?>
</body>
</html>

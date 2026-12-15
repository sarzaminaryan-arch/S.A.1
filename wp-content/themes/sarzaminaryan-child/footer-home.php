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
$sa_logo  = function_exists( 'sa_brand_logo' ) ? sa_brand_logo( 'dark', 600 ) : array( 'url' => '', 'width' => 600, 'height' => 250 );
$sa_loc   = has_nav_menu( 'footer' ) ? 'footer' : ( has_nav_menu( 'primary' ) ? 'primary' : '' );
?>
<footer class="sa-home-footer">
	<div class="sa-home-footer__in">
		<a class="sa-home-brand" href="<?php echo esc_url( home_url( '/' ) ); ?>" rel="home" aria-label="<?php echo esc_attr( $sa_brand ); ?>">
			<?php if ( ! empty( $sa_logo['url'] ) ) : ?>
				<img class="sa-home-brand__logo" src="<?php echo esc_url( $sa_logo['url'] ); ?>" alt="" width="<?php echo (int) round( $sa_logo['width'] / 6 ); ?>" height="<?php echo (int) round( $sa_logo['height'] / 6 ); ?>" loading="lazy" decoding="async">
			<?php else : ?>
				<strong class="sa-home-brand__name"><?php echo esc_html( $sa_brand ); ?></strong>
			<?php endif; ?>
			<span class="sa-home-brand__dot" aria-hidden="true"></span>
		</a>

		<nav class="sa-home-footer__nav" aria-label="<?php esc_attr_e( 'پیوندهای پابرگ', 'sarzaminaryan-child' ); ?>">
			<?php
			if ( $sa_loc ) {
				wp_nav_menu(
					array(
						'theme_location' => $sa_loc,
						'container'      => false,
						'menu_class'     => 'sa-chips',
						'depth'          => 1,
						'fallback_cb'    => false,
					)
				);
			} else {
				$sa_links = function_exists( 'sa_2026_footer_explore' ) ? sa_2026_footer_explore() : array();
				echo '<ul class="sa-chips">';
				foreach ( $sa_links as $sa_link ) {
					printf( '<li><a href="%s">%s</a></li>', esc_url( $sa_link['url'] ), esc_html( $sa_link['label'] ) );
				}
				echo '</ul>';
			}
			?>
		</nav>

		<p class="sa-home-footer__tag"><?php echo esc_html( $sa_brand ); ?> — <?php esc_html_e( 'دانشنامه سفر و شناخت ایران زمین؛ مرجع مستقل استان‌ها، شهرستان‌ها و دیدنی‌های ایران.', 'sarzaminaryan-child' ); ?></p>
	</div>
</footer>

<?php wp_footer(); ?>
</body>
</html>

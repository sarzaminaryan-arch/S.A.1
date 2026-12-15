<?php
/**
 * Minimal front-page header (2.49.0) — loaded by front-page.php via get_header( 'home' ).
 *
 * wp_head() و wp_body_open() سالم می‌مانند؛ منو از منوی وردپرس (theme_location: primary)
 * می‌آید و اگر منویی تخصیص نیافته بود، از همان فهرست ناوبری قالب (sa_2026_nav_items).
 * هیچ CTA، جست‌وجوی هدر یا مودال «ثبت تجربه» در این هدر نیست.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

$sa_brand = function_exists( 'sa_brand_name' ) ? sa_brand_name() : get_bloginfo( 'name' );
$sa_logo  = function_exists( 'sa_brand_logo' ) ? sa_brand_logo( 'dark', 600 ) : array( 'url' => '', 'width' => 600, 'height' => 250 );
?><!doctype html>
<html <?php language_attributes(); ?>>
<head>
	<meta charset="<?php bloginfo( 'charset' ); ?>">
	<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
	<?php wp_head(); ?>
</head>

<body <?php body_class(); ?>>
<?php wp_body_open(); ?>

<a class="skip-link screen-reader-text" href="#main"><?php esc_html_e( 'پرش به محتوا', 'sarzaminaryan-child' ); ?></a>

<header class="sa-home-header">
	<div class="sa-home-header__in">
		<a class="sa-home-brand" href="<?php echo esc_url( home_url( '/' ) ); ?>" rel="home" aria-label="<?php echo esc_attr( $sa_brand ); ?>">
			<?php if ( ! empty( $sa_logo['url'] ) ) : ?>
				<img class="sa-home-brand__logo" src="<?php echo esc_url( $sa_logo['url'] ); ?>" alt="" width="<?php echo (int) round( $sa_logo['width'] / 6 ); ?>" height="<?php echo (int) round( $sa_logo['height'] / 6 ); ?>" decoding="async" fetchpriority="high">
			<?php else : ?>
				<strong class="sa-home-brand__name"><?php echo esc_html( $sa_brand ); ?></strong>
			<?php endif; ?>
			<span class="sa-home-brand__dot" aria-hidden="true"></span>
		</a>

		<button type="button" class="sa-home-menu-btn" data-sa-home-menu aria-controls="sa-home-nav" aria-expanded="false">
			<span class="screen-reader-text"><?php esc_html_e( 'منو', 'sarzaminaryan-child' ); ?></span>
			<span aria-hidden="true"></span><span aria-hidden="true"></span>
		</button>

		<nav id="sa-home-nav" class="sa-home-nav" aria-label="<?php esc_attr_e( 'منوی اصلی', 'sarzaminaryan-child' ); ?>">
			<?php
			if ( has_nav_menu( 'primary' ) ) {
				wp_nav_menu(
					array(
						'theme_location' => 'primary',
						'container'      => false,
						'menu_class'     => 'sa-home-nav__list',
						'depth'          => 1,
						'fallback_cb'    => false,
					)
				);
			} else {
				$sa_items = function_exists( 'sa_2026_nav_items' ) ? sa_2026_nav_items() : array();
				echo '<ul class="sa-home-nav__list">';
				foreach ( $sa_items as $sa_item ) {
					printf( '<li><a href="%s">%s</a></li>', esc_url( $sa_item['url'] ), esc_html( $sa_item['label'] ) );
				}
				echo '</ul>';
			}
			?>
		</nav>
	</div>
</header>

<?php
/**
 * 404 with helpful navigation.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

get_header();
?>
<main id="primary" class="site-main container sa-404" tabindex="-1">
	<section class="error-404 not-found">
		<p class="sa-404__code" aria-hidden="true">۴۰۴</p>
		<h1 class="page-title">این صفحه پیدا نشد</h1>
		<p>شاید نشانی تغییر کرده باشد. جست‌وجو کنید یا از بخش‌های اصلی شروع کنید:</p>
		<?php get_search_form(); ?>
		<ul class="sa-404__links">
			<?php
			/*
			 * v2.55.47 (دستور مالک ۲۰۲۷-۰۱-۰۱) — نشانی‌های کهنه (/forest/، /village/،
			 * /family/، /page/…) در گوگل مانده‌اند و به ۴۰۴ می‌رسند؛ این صفحه به‌جای
			 * بن‌بست، کاربر و ربات را به هاب‌های واقعی (رتبه‌بندی، ترین‌ها، ورزش) می‌برد.
			 */
			$sa_404_hubs = array(
				array( 'label' => 'رتبه‌بندی شهرها و استان‌ها', 'url' => home_url( '/rankings/' ) ),
				array( 'label' => '۷۷ ترین‌های ایران', 'url' => function_exists( 'sa_tarin_ha_page_url' ) ? sa_tarin_ha_page_url() : home_url( '/tarin-ha/' ) ),
				array( 'label' => 'ورزش ایران', 'url' => home_url( '/sports/' ) ),
			);
			foreach ( $sa_404_hubs as $sa_hub ) :
				if ( '' === (string) $sa_hub['url'] ) {
					continue;
				}
				?>
				<li><a class="sa-chip" href="<?php echo esc_url( $sa_hub['url'] ); ?>"><?php echo esc_html( $sa_hub['label'] ); ?></a></li>
			<?php endforeach; ?>
			<?php foreach ( sa_entity_types() as $sa_type ) : ?>
				<?php if ( function_exists( 'sa_type_has_published' ) && ! sa_type_has_published( $sa_type ) ) { continue; } // v2.22.73: بی‌پیوند به بخشِ خالی. ?>
				<li><a class="sa-chip" href="<?php echo esc_url( sa_archive_url( $sa_type ) ); ?>"><?php echo esc_html( sa_entity_label( $sa_type, true ) ); ?></a></li>
			<?php endforeach; ?>
		</ul>
	</section>
	<?php sa_cards_section( get_posts( array( 'post_type' => 'attraction', 'posts_per_page' => 4, 'orderby' => 'rand', 'no_found_rows' => true ) ), 'شاید این‌ها را دوست داشته باشید', sa_archive_url( 'attraction' ) ); ?>
</main>
<?php
get_footer();

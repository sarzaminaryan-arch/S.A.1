<?php
/** A new attraction is a visit plan, not a form to fill in. */
defined( 'ABSPATH' ) || exit;
get_header();
while ( have_posts() ) :
	the_post();
	$poi = get_the_ID();
	if ( post_password_required() ) {
		echo get_the_password_form();
		continue;
	}
	$report = function_exists( 'sa_trip_report' ) ? sa_trip_report( $poi ) : array();
	$rows = array();
	foreach ( array(
		'sa_address'        => 'نشانی',
		'sa_best_time'      => 'زمان مناسب',
		'sa_visit_duration' => 'زمان پیشنهادی',
		'sa_suitable_for'   => 'مناسب برای',
		'sa_access_level'   => 'دسترسی',
		'sa_trail_note'     => 'مسیر پیاده',
		'sa_opening_hours'  => 'ساعت بازدید',
		'sa_ticket_price'   => 'هزینهٔ بازدید',
	) as $key => $label ) {
		$value = trim( (string) get_post_meta( $poi, $key, true ) );
		if ( ! in_array( $value, array( '', 'نامشخص', '—', '-', '۰', '0' ), true ) ) {
			$rows[ $label ] = $value;
		}
	}
	$warning = trim( (string) get_post_meta( $poi, 'sa_safety_note', true ) );
	$hero    = sa_attraction_hero_media( $poi );
	$map     = sa_map_url( $poi );
	$faq     = sa_get_valid_faq( $poi );
	?>
	<main id="primary" class="sa-visit" dir="rtl">
		<article>
			<nav aria-label="مسیر صفحه"><a href="<?php echo esc_url( sa_archive_url( 'attraction' ) ); ?>">دیدنی‌های ایران</a>
			<?php foreach ( array( 'province', 'city' ) as $kind ) :
				$parent = sa_get_parent( $poi, $kind );
				if ( $parent && $parent->post_type === $kind && 'publish' === $parent->post_status ) : ?>
					<span aria-hidden="true"> / </span><a href="<?php echo esc_url( get_permalink( $parent ) ); ?>"><?php echo esc_html( get_the_title( $parent ) ); ?></a>
				<?php endif;
			endforeach; ?></nav>
			<?php if ( $report && empty( $hero['url'] ) && 'asiab-kharabe-waterfall-jolfa' === get_post_field( 'post_name', $poi ) ) : ?>
				<img src="<?php echo esc_url( SA_CHILD_URI . 'assets/img/jolfa.svg' ); ?>" alt="" width="950" height="218" class="visit-cover">
			<?php endif; ?>
			<h1><?php the_title(); ?></h1>
			<?php if ( has_excerpt() ) : ?><p class="visit-lead"><?php echo esc_html( wp_strip_all_tags( get_the_excerpt() ) ); ?></p><?php endif; ?>
			<?php if ( ! empty( $hero['url'] ) ) : ?>
				<?php echo wp_get_attachment_image( get_post_thumbnail_id(), 'full', false, array( 'class' => 'visit-cover', 'alt' => $hero['alt'], 'loading' => 'eager', 'fetchpriority' => 'high', 'sizes' => '(max-width: 880px) 94vw, 820px' ) ); ?>
			<?php endif; ?>
			<?php if ( $rows && ! $report ) : ?>
				<dl class="visit-facts" aria-label="بازدید در یک نگاه">
				<?php foreach ( $rows as $label => $value ) : ?>
					<div><dt><?php echo esc_html( $label ); ?></dt><dd><?php echo esc_html( $value ); ?></dd></div>
				<?php endforeach; ?>
				</dl>
			<?php endif; ?>
			<?php $verified = get_post_meta( $poi, 'sa_last_verified_date', true );
			if ( $verified && ( isset( $rows['ساعت بازدید'] ) || isset( $rows['هزینهٔ بازدید'] ) ) ) : ?>
				<small>تاریخ بررسی اطلاعات بازدید: <?php echo esc_html( $verified ); ?></small>
			<?php endif; ?>
			<?php if ( $warning ) : ?><aside class="visit-warning"><strong>پیش از حرکت</strong>‌ · <?php echo esc_html( $warning ); ?></aside><?php endif; ?>
			<?php if ( $map && false === strpos( get_post_field( 'post_content', $poi ), 'google.com/maps' ) ) : ?>
				<a class="visit-map" href="<?php echo esc_url( $map ); ?>">📍 برای مسیریابی، موقعیت جاذبه را در گوگل‌مپ باز کنید</a>
			<?php endif; ?>
			<div class="sa-2026-prose"><?php the_content(); ?></div>
			<?php if ( $faq ) : ?><h2>پرسش‌های مسافران</h2>
				<?php foreach ( $faq as $entry ) : ?><details><summary><?php echo esc_html( $entry['q'] ); ?></summary><?php echo wp_kses_post( $entry['a'] ); ?></details><?php endforeach; ?>
			<?php endif; ?>
			<?php if ( $report ) { sa_trip_panel( $poi, $report ); } ?>
			<footer><?php if ( get_the_author() ) : ?>نویسنده: <?php echo esc_html( get_the_author() ); ?> · <?php endif; ?>آخرین ویرایش: <?php echo esc_html( get_the_modified_date() ); ?></footer>
			<?php if ( ! empty( $hero['credit_html'] ) ) : ?><details><summary>منبع تصویر شاخص</summary><?php echo wp_kses_post( $hero['credit_html'] ); ?></details><?php endif; ?>
			<?php if ( ! $report ) { sa_sources_section( $poi ); } ?>
		</article>
		<?php sa_comments_2026_render(); ?>
	</main>
<?php endwhile;
get_footer();

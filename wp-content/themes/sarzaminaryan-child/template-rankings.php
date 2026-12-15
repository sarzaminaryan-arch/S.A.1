<?php
/**
 * Template Name: رتبه‌بندی شهرستان‌ها و استان‌های ایران
 * Template Post Type: page
 *
 * The rankings dashboard: a filterable league table of Iran's provinces and counties on the
 * 1395 census indicators (population, age structure, economic activity, literacy).
 *
 * Every view is a plain URL (`?level=…&indicator=…&province=…&q=…&dir=…&p=…`), so the page
 * works without JavaScript (the form has a submit button) and each filtered view can be
 * linked. The only script it relies on is the site's own `assets/js/sa-2026.js`, which
 * auto-submits the selects marked `data-sa-auto-submit`. Filtered views are marked
 * `noindex,follow` in `inc/rankings.php`; the clean URL stays indexable.
 *
 * @package Sarzaminaryan_Child
 * @since   2.47.0
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

if ( ! function_exists( 'sa_rankings_enabled' ) || ! sa_rankings_enabled() ) {
	get_header();
	?>
	<main id="primary" class="sa-rank-page" dir="rtl" tabindex="-1">
		<p>این صفحه در حال حاضر غیرفعال است.</p>
	</main>
	<?php
	get_footer();
	return;
}

get_header();

while ( have_posts() ) :
	the_post();

	$sa_rank_args  = sa_rankings_request_args();
	$sa_rank_title = get_the_title();
	if ( ! $sa_rank_title ) {
		$sa_rank_title = 'رتبه‌بندی شهرستان‌ها و استان‌های ایران';
	}
	$sa_rank_lead = sprintf(
		'مقایسهٔ %s شهرستان و %s استان ایران در %s شاخص %s: جمعیت، ساختار سنی، فعالیت اقتصادی و سطح سواد. سطح، شاخص، استان و ترتیب را از فهرست‌های زیر انتخاب کنید.',
		sa_rankings_number( count( sa_rankings_rows( 'county' ) ) ),
		sa_rankings_number( count( sa_rankings_rows( 'province' ) ) ),
		sa_rankings_number( count( sa_rankings_indicators() ) ),
		'سرشماری ۱۳۹۵'
	);
	?>

	<main id="primary" class="sa-rank-page" dir="rtl" tabindex="-1">

		<nav class="sa-rank-page__crumb" aria-label="مسیر صفحه">
			<a href="<?php echo esc_url( home_url( '/' ) ); ?>">خانه</a>
			<span aria-hidden="true">/</span>
			<span aria-current="page"><?php echo esc_html( $sa_rank_title ); ?></span>
		</nav>

		<header class="sa-rank-page__head">
			<h1 class="sa-rank-page__title"><?php echo esc_html( $sa_rank_title ); ?></h1>
			<p class="sa-rank-page__lead"><?php echo esc_html( $sa_rank_lead ); ?></p>
		</header>

		<?php
		echo sa_rankings_table_html( array_merge( $sa_rank_args, array( 'base_url' => get_permalink() ) ) ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
		echo sa_rankings_methodology_html(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
		?>

	</main>

	<?php
endwhile;

get_footer();

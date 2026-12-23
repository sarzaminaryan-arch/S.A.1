<?php
/**
 * Archive of an article category: rankings, sport and football of Iran (v2.51.0).
 *
 * Same cards and colours as guide-hub.php, without its travel-guide wording and search.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

$sa_slug   = sa_topic_current();
$sa_data   = sa_topics_data();
$sa_topic  = $sa_data[ $sa_slug ];
$sa_term   = get_queried_object();
$sa_title  = (string) $sa_term->name;
$sa_desc   = trim( wp_strip_all_tags( (string) $sa_term->description ) );
$sa_root   = '' !== $sa_topic['parent'] ? $sa_topic['parent'] : $sa_slug;
$sa_trail  = array_slice( sa_topic_trail( $sa_slug ), 0, -1 );
$sa_tables = sa_topic_indicator_links( $sa_slug );
$sa_rank   = 'rankings' === $sa_topic['section'] && function_exists( 'sa_rankings_page_url' ) ? sa_rankings_page_url() : '';
$sa_found  = (int) $GLOBALS['wp_query']->found_posts;
$sa_max    = (int) $GLOBALS['wp_query']->max_num_pages;
$sa_paged  = max( 1, (int) get_query_var( 'paged' ) );

// Only branches that already have an article are linked.
$sa_branches = array();
foreach ( sa_topic_family( $sa_root ) as $sa_key ) {
	if ( $sa_key !== $sa_root && ( $sa_key === $sa_slug || sa_topic_has_posts( $sa_key ) ) ) {
		$sa_branches[ $sa_key ] = $sa_data[ $sa_key ]['name'];
	}
}
?>

<main id="primary" class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-10 space-y-8" tabindex="-1">

	<nav aria-label="مسیر صفحه" class="flex items-center justify-between gap-3 text-[11px] sm:text-xs text-muted border-b border-line pb-3">
		<ol class="flex items-center gap-1.5 flex-wrap">
			<li><a href="<?php echo esc_url( home_url( '/' ) ); ?>" class="hover:text-petrol transition-colors">خانه</a></li>
			<li aria-hidden="true">/</li>
			<?php foreach ( $sa_trail as $sa_step ) : ?>
				<li><a href="<?php echo esc_url( $sa_step['url'] ); ?>" class="hover:text-petrol transition-colors"><?php echo esc_html( $sa_step['name'] ); ?></a></li>
				<li aria-hidden="true">/</li>
			<?php endforeach; ?>
			<li aria-current="page" class="text-ink font-semibold"><?php echo esc_html( $sa_title ); ?></li>
		</ol>
	</nav>

	<section class="sa-3d-hero bg-petrol text-white rounded-3xl p-6 sm:p-8 lg:p-10 shadow-floating relative overflow-hidden space-y-5">
		<div class="relative z-10 space-y-3 max-w-3xl">
			<h1 class="text-2xl sm:text-3xl lg:text-4xl font-extrabold tracking-tight leading-[1.3]"><?php echo esc_html( $sa_title ); ?></h1>
			<p class="text-sm sm:text-base text-white/85 leading-relaxed"><?php echo esc_html( '' !== $sa_desc ? $sa_desc : $sa_topic['description'] ); ?></p>
		</div>
		<?php if ( $sa_found > 0 ) : ?>
			<div class="relative z-10 flex flex-wrap items-center gap-2 text-xs">
				<span class="px-3 py-1.5 rounded-xl bg-white/10 border border-white/15"><?php echo esc_html( sa_2026_num( $sa_found ) . ' مقاله' ); ?></span>
			</div>
		<?php endif; ?>
	</section>

	<?php if ( $sa_tables || $sa_rank ) : ?>
		<section aria-labelledby="topic-tables-heading" class="sa-3d-panel bg-surface rounded-3xl border border-line p-5 sm:p-6 shadow-card space-y-3">
			<h2 id="topic-tables-heading" class="text-sm font-extrabold text-ink">جدول‌های زندهٔ این موضوع</h2>
			<div class="flex flex-wrap items-center gap-2 text-xs">
				<?php foreach ( $sa_tables as $sa_table ) : ?>
					<a href="<?php echo esc_url( $sa_table['url'] ); ?>" rel="nofollow" class="px-3 py-1.5 rounded-xl bg-surface border border-line text-ink hover:border-petrol transition-colors"><?php echo esc_html( $sa_table['label'] ); ?></a>
				<?php endforeach; ?>
				<?php if ( $sa_rank ) : ?>
					<a href="<?php echo esc_url( $sa_rank ); ?>" class="px-3 py-1.5 rounded-xl bg-petrol text-white font-bold">همهٔ رتبه‌بندی‌ها</a>
				<?php endif; ?>
			</div>
		</section>
	<?php endif; ?>

	<?php if ( array_diff_key( $sa_branches, array( $sa_slug => 1 ) ) ) : ?>
		<nav aria-label="شاخه‌های <?php echo esc_attr( $sa_data[ $sa_root ]['name'] ); ?>" class="flex flex-wrap items-center gap-2 text-xs">
			<?php foreach ( $sa_branches as $sa_key => $sa_label ) : ?>
				<a href="<?php echo esc_url( sa_topic_url( $sa_key ) ); ?>"<?php echo $sa_key === $sa_slug ? ' aria-current="page"' : ''; ?>
					class="px-3 py-1.5 rounded-xl <?php echo $sa_key === $sa_slug ? 'bg-petrol text-white font-bold' : 'bg-surface border border-line text-ink hover:border-petrol transition-colors'; ?>"><?php echo esc_html( $sa_label ); ?></a>
			<?php endforeach; ?>
		</nav>
	<?php endif; ?>

	<section aria-labelledby="topic-list-heading" class="space-y-5">
		<h2 id="topic-list-heading" class="text-lg font-extrabold text-ink">مقاله‌ها</h2>

		<?php if ( have_posts() ) : ?>
			<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
				<?php
				while ( have_posts() ) :
					the_post();
					$sa_post_id = (int) get_the_ID();
					$sa_own     = sa_topic_of_post( $sa_post_id );
					$sa_label   = '' !== $sa_own ? $sa_data[ $sa_own ]['name'] : $sa_title;
					$sa_excerpt = function_exists( 'sa_summary' ) ? sa_summary( get_post(), 26 ) : '';
					?>
					<article class="sa-3d-card group bg-surface rounded-2xl border border-line overflow-hidden hover:border-petrol hover:shadow-card transition-all flex flex-col">
						<a href="<?php the_permalink(); ?>" class="block aspect-[16/10] overflow-hidden bg-sand" tabindex="-1" aria-hidden="true">
							<?php
							echo function_exists( 'sa_2026_cover_markup' )
								? sa_2026_cover_markup( $sa_post_id, 'w-full h-full object-cover group-hover:scale-105 transition-transform duration-300', $sa_label ) // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
								: '';
							?>
						</a>
						<div class="p-4 flex flex-col justify-between flex-1 gap-3">
							<div class="space-y-1.5">
								<span class="inline-block text-[10px] font-bold px-2 py-0.5 rounded-lg bg-petrolSoft text-petrol"><?php echo esc_html( $sa_label ); ?></span>
								<h3 class="text-base font-extrabold text-ink leading-snug">
									<a href="<?php the_permalink(); ?>" class="group-hover:text-petrol transition-colors"><?php the_title(); ?></a>
								</h3>
								<?php if ( $sa_excerpt ) : ?>
									<p class="text-xs text-muted leading-relaxed"><?php echo esc_html( $sa_excerpt ); ?></p>
								<?php endif; ?>
							</div>
							<div class="pt-2.5 border-t border-line/80 flex items-center justify-between gap-2 text-[11px] text-muted">
								<span class="truncate"><?php echo esc_html( function_exists( 'sa_jalali_date' ) ? sa_jalali_date( 'j F Y', get_post_time( 'U' ) ) : get_the_date() ); // v2.52.2: named Jalali month. ?></span>
								<span class="font-bold text-petrol shrink-0">مطالعه ←</span>
							</div>
						</div>
					</article>
				<?php endwhile; ?>
			</div>

			<?php
			$sa_links = $sa_max > 1 ? paginate_links(
				array(
					'total'     => $sa_max,
					'current'   => $sa_paged,
					'mid_size'  => 1,
					'prev_text' => 'قبلی',
					'next_text' => 'بعدی',
					'type'      => 'array',
				)
			) : array();
			if ( $sa_links ) :
				?>
				<nav aria-label="صفحه‌بندی مقاله‌ها" class="sa-pagination flex items-center justify-center gap-2 pt-2">
					<div class="nav-links">
						<?php foreach ( $sa_links as $sa_link ) : ?>
							<?php echo wp_kses_post( $sa_link ); ?>
						<?php endforeach; ?>
					</div>
				</nav>
			<?php endif; ?>

		<?php else : ?>
			<div class="bg-surface rounded-3xl border border-line p-8 sm:p-10 text-center space-y-3">
				<h3 class="text-lg font-extrabold text-ink">هنوز مقاله‌ای در این دسته منتشر نشده است</h3>
				<a href="<?php echo esc_url( $sa_rank ? $sa_rank : home_url( '/' ) ); ?>"
					class="inline-flex items-center px-4 py-2.5 rounded-xl bg-petrol hover:bg-petrolDark text-white text-xs font-bold transition-colors"><?php echo esc_html( $sa_rank ? 'دیدن رتبه‌بندی استان‌ها' : 'بازگشت به صفحهٔ نخست' ); ?></a>
			</div>
		<?php endif; ?>
	</section>

</main>

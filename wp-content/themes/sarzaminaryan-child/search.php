<?php
/**
 * نتایج جست‌وجو — 2026 3D search hub (v2.46.1).
 *
 * Covers provinces, counties, attractions, outdoor/camping guides (`guide`),
 * posts and pages with clean excerpts (zero `<style>` / `:root{` leakage).
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

// Safety switch: with the 2026 design off, render the previous template verbatim.
if ( function_exists( 'sa_2026_render_legacy' ) && sa_2026_render_legacy( 'search' ) ) {
	return;
}

get_header();

global $wp_query;
$sa_q       = trim( (string) get_search_query() );
$sa_found   = isset( $wp_query->found_posts ) ? (int) $wp_query->found_posts : 0;
$sa_map_url = function_exists( 'sa_dashboard_nav_url' ) ? sa_dashboard_nav_url() : home_url( '/iran-map/' );
$sa_prov_u  = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'province' ) : home_url( '/province/' );
$sa_city_u  = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'city' ) : home_url( '/city/' );
$sa_att_u   = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'attraction' ) : home_url( '/attraction/' );
$sa_guide_u = function_exists( 'sa_2026_guide_url' ) ? sa_2026_guide_url() : home_url( '/travel-guide/' );
?>

<main id="primary" class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-10 space-y-8 sa-search-2026" tabindex="-1">

	<nav aria-label="مسیر صفحه" class="flex items-center justify-between gap-3 text-[11px] sm:text-xs text-muted border-b border-line pb-3">
		<ol class="flex items-center gap-1.5 flex-wrap">
			<li><a href="<?php echo esc_url( home_url( '/' ) ); ?>" class="hover:text-petrol transition-colors">خانه</a></li>
			<li aria-hidden="true">/</li>
			<li aria-current="page" class="text-ink font-semibold">جست‌وجو در دانشنامه</li>
		</ol>
		<span class="font-mono text-[10px] text-slate-400 bg-canvas border border-line px-2 py-1 rounded-lg shrink-0 hidden sm:inline">SYS.ID // SEARCH-HUB</span>
	</nav>

	<section class="sa-3d-hero bg-petrol text-white rounded-3xl p-6 sm:p-8 lg:p-10 shadow-floating relative overflow-hidden grid-pattern space-y-5">
		<div class="absolute -left-20 -bottom-24 w-72 h-72 rounded-full bg-ochre/20 blur-3xl pointer-events-none"></div>
		<div class="relative z-10 space-y-4">
			<div class="flex flex-wrap items-center justify-between gap-3">
				<span class="text-xs font-bold text-amber-200 bg-white/10 px-3 py-1 rounded-full inline-block">جست‌وجوی فراگیر در دانشنامه ایران</span>
				<span class="px-3.5 py-1.5 rounded-xl bg-white/10 border border-white/15 text-xs font-bold">
					<?php echo esc_html( sa_2026_num( $sa_found ) . ' نتیجه یافت شد' ); ?>
				</span>
			</div>

			<h1 class="text-xl sm:text-2xl lg:text-3xl font-extrabold tracking-tight leading-[1.35]">
				<?php if ( '' !== $sa_q ) : ?>
					نتایج جست‌وجو برای «<?php echo esc_html( $sa_q ); ?>»
				<?php else : ?>
					جست‌وجو در سرزمین آریان
				<?php endif; ?>
			</h1>

			<form role="search" method="get" action="<?php echo esc_url( home_url( '/' ) ); ?>" class="max-w-2xl">
				<div class="flex flex-col sm:flex-row gap-2.5 bg-white/95 p-2 rounded-2xl shadow-lg">
					<label class="sr-only" for="sa-search-page-input">عبارت جست‌وجو</label>
					<input id="sa-search-page-input" type="search" name="s"
						value="<?php echo esc_attr( $sa_q ); ?>"
						placeholder="نام استان، شهرستان، دیدنی یا مهارت سفر…"
						autocomplete="off" enterkeyhint="search"
						class="flex-1 min-w-0 bg-transparent text-ink placeholder:text-slate-400 px-3.5 py-2.5 text-sm sm:text-base font-medium focus:outline-none">
					<button type="submit" class="bg-ochre hover:bg-ochreDark text-white font-bold text-sm px-6 py-2.5 rounded-xl transition-colors inline-flex items-center justify-center gap-2 shrink-0">
						<span>جست‌وجو</span>
					</button>
				</div>
			</form>

			<div class="flex flex-wrap items-center gap-2 pt-1 text-xs">
				<span class="text-white/75">دسترسی سریع:</span>
				<a href="<?php echo esc_url( $sa_prov_u ); ?>" class="px-3 py-1.5 rounded-xl bg-white/10 hover:bg-white/20 border border-white/15 font-semibold transition-colors">۳۱ استان</a>
				<a href="<?php echo esc_url( $sa_city_u ); ?>" class="px-3 py-1.5 rounded-xl bg-white/10 hover:bg-white/20 border border-white/15 font-semibold transition-colors">۴۸۳ شهرستان</a>
				<a href="<?php echo esc_url( $sa_att_u ); ?>" class="px-3 py-1.5 rounded-xl bg-white/10 hover:bg-white/20 border border-white/15 font-semibold transition-colors">گنجینه دیدنی‌ها</a>
				<a href="<?php echo esc_url( $sa_guide_u ); ?>" class="px-3 py-1.5 rounded-xl bg-white/10 hover:bg-white/20 border border-white/15 font-semibold transition-colors">مهارت‌های سفر</a>
				<?php if ( '' !== $sa_map_url ) : ?>
					<a href="<?php echo esc_url( $sa_map_url ); ?>" class="px-3 py-1.5 rounded-xl bg-ochre/90 hover:bg-ochre text-white font-bold transition-colors">نقشه تعاملی ←</a>
				<?php endif; ?>
			</div>
		</div>
	</section>

	<?php if ( have_posts() ) : ?>
		<section aria-label="فهرست نتایج جست‌وجو" class="space-y-6">
			<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
				<?php
				while ( have_posts() ) :
					the_post();
					$sa_item      = get_post();
					$sa_item_type = $sa_item ? (string) $sa_item->post_type : 'post';
					$sa_badge     = function_exists( 'sa_type_badge' ) ? sa_type_badge( $sa_item_type ) : $sa_item_type;
					$sa_title     = ( 'city' === $sa_item_type && function_exists( 'sa_county_name' ) )
						? sa_county_name( $sa_item, true )
						: get_the_title( $sa_item );
					$sa_sub       = function_exists( 'sa_card_meta' ) ? sa_card_meta( $sa_item->ID ) : '';
					$sa_excerpt   = function_exists( 'sa_summary' ) ? sa_summary( $sa_item, 28 ) : '';
					$sa_url       = get_permalink( $sa_item );
					if ( 'page' === $sa_item_type && isset( $sa_item->post_name ) ) {
						if ( 'dashboard' === $sa_item->post_name && '' !== $sa_map_url ) {
							$sa_url   = $sa_map_url;
							$sa_badge = 'اطلس تعاملی';
							$sa_sub   = '۳۱ استان · ۴۸۳ شهرستان';
						} elseif ( 'tarin-ha' === $sa_item->post_name ) {
							$sa_badge = 'دانشنامه مفاخر';
							$sa_sub   = 'چهره‌های ماندگار ایران';
						}
					}
					?>
					<article class="sa-3d-card sa-card-linked group bg-surface border border-line rounded-2xl p-5 flex flex-col justify-between gap-4">
						<div class="space-y-2.5">
							<div class="flex items-center justify-between gap-2">
								<span class="text-[11px] font-extrabold px-2.5 py-1 rounded-full bg-petrolSoft text-petrol">
									<?php echo esc_html( $sa_badge ); ?>
								</span>
								<?php if ( '' !== $sa_sub ) : ?>
									<span class="text-[11px] font-semibold text-muted truncate">
										<?php echo esc_html( $sa_sub ); ?>
									</span>
								<?php endif; ?>
							</div>

							<h2 class="text-base sm:text-lg font-extrabold text-ink group-hover:text-petrol transition-colors leading-snug">
								<a href="<?php echo esc_url( $sa_url ); ?>" class="sa-stretched-link">
									<?php echo esc_html( $sa_title ); ?>
								</a>
							</h2>

							<?php if ( '' !== $sa_excerpt ) : ?>
								<p class="text-xs sm:text-sm text-slate-600 leading-relaxed line-clamp-3">
									<?php echo esc_html( $sa_excerpt ); ?>
								</p>
							<?php endif; ?>
						</div>

						<div class="pt-3 border-t border-line/70 flex items-center justify-between text-xs font-bold text-petrol group-hover:text-ochre transition-colors">
							<span>مشاهدهٔ کامل</span>
							<span aria-hidden="true" class="transition-transform group-hover:-translate-x-1">←</span>
						</div>
					</article>
				<?php endwhile; ?>
			</div>

			<div class="sa-pagination pt-2">
				<?php
				the_posts_pagination(
					array(
						'mid_size'  => 2,
						'prev_text' => '← قبلی',
						'next_text' => 'بعدی →',
					)
				);
				?>
			</div>
		</section>
	<?php else : ?>
		<section class="sa-3d-panel bg-surface border border-line rounded-3xl p-7 sm:p-10 text-center space-y-4">
			<h2 class="text-lg sm:text-xl font-extrabold text-ink">نتیجه‌ای برای «<?php echo esc_html( $sa_q ); ?>» پیدا نشد</h2>
			<p class="text-sm text-muted max-w-xl mx-auto leading-relaxed">
				املای کوتاه‌تر یا نام رسمی استان، شهرستان یا جاذبه را امتحان کنید یا از فهرست‌های طبقه‌بندی‌شدهٔ زیر وارد شوید:
			</p>
			<div class="flex flex-wrap items-center justify-center gap-2.5 pt-2 text-xs sm:text-sm font-bold">
				<a href="<?php echo esc_url( $sa_prov_u ); ?>" class="px-4 py-2.5 rounded-xl bg-petrol text-white hover:bg-petrolDark transition-colors">استان‌های ایران</a>
				<a href="<?php echo esc_url( $sa_city_u ); ?>" class="px-4 py-2.5 rounded-xl bg-canvas border border-line text-ink hover:border-petrol transition-colors">فهرست ۴۸۳ شهرستان</a>
				<a href="<?php echo esc_url( $sa_att_u ); ?>" class="px-4 py-2.5 rounded-xl bg-canvas border border-line text-ink hover:border-petrol transition-colors">گنجینه دیدنی‌ها</a>
				<a href="<?php echo esc_url( $sa_guide_u ); ?>" class="px-4 py-2.5 rounded-xl bg-canvas border border-line text-ink hover:border-petrol transition-colors">مهارت‌های سفر</a>
			</div>
		</section>
	<?php endif; ?>

</main>

<?php
get_footer();

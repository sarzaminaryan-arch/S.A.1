<?php
/**
 * Sports hub page (ورزش ایران) — 2026 design refresh (v2.55.6).
 *
 * Slug-based template for the /sports/ page: thePage hero, quick search
 * and live counter follow the province/county hub pattern
 * (`data-sa-hub-root` + `data-sa-hub-search`, handled by the shared
 * directory script in sa-2026.js). Body content is the `[sa_sports]`
 * shortcode: league filter pills + one ranked card per province.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

get_header();

$sa_clubs_total   = 0;
$sa_counties_total = 0;
if ( function_exists( 'sa_sports_provinces' ) ) {
	foreach ( sa_sports_provinces() as $sa_province ) {
		$sa_clubs_total += count( (array) ( $sa_province['clubs'] ?? array() ) );
	}
}
if ( function_exists( 'sa_sports_counties' ) ) {
	$sa_counties_total = count( sa_sports_counties() );
}
$sa_province_url   = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'province' ) : home_url( '/province/' );
$sa_city_url       = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'city' ) : home_url( '/city/' );
$sa_att_url        = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'attraction' ) : home_url( '/attraction/' );
$sa_ratings_url    = function_exists( 'sa_rankings_page_url' ) ? sa_rankings_page_url() : home_url( '/rankings/' );
?>

<main id="primary" class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-10 space-y-8" tabindex="-1" data-sa-hub-root>

	<nav aria-label="مسیر صفحه" class="flex items-center justify-between gap-3 text-[11px] sm:text-xs text-muted border-b border-line pb-3">
		<ol class="flex items-center gap-1.5 flex-wrap">
			<li><a href="<?php echo esc_url( home_url( '/' ) ); ?>" class="hover:text-petrol transition-colors">خانه</a></li>
			<li aria-hidden="true">/</li>
			<li aria-current="page" class="text-ink font-semibold">ورزش ایران</li>
		</ol>
	</nav>

	<section class="sa-3d-hero bg-petrol text-white rounded-3xl p-6 sm:p-8 lg:p-10 shadow-floating relative overflow-hidden grid-pattern space-y-6">
		<div class="absolute -left-20 -bottom-24 w-72 h-72 rounded-full bg-ochre/20 blur-3xl pointer-events-none"></div>
		<div class="relative z-10 grid grid-cols-1 lg:grid-cols-12 gap-6 items-end">
			<div class="lg:col-span-8 space-y-3">
				<span class="text-xs font-bold text-amber-200 bg-white/10 px-3 py-1 rounded-full inline-block">دانشنامهٔ ورزش ایران</span>
				<h1 class="text-2xl sm:text-3xl lg:text-4xl font-extrabold tracking-tight leading-[1.3]">ورزش ایران — باشگاه‌ها، قهرمانان و رتبه‌بندی استان‌ها</h1>
				<p class="text-sm sm:text-base text-white/85 leading-relaxed max-w-2xl">
					باشگاه‌های فوتبال فصل ۱۴۰۵–۱۴۰۶ به تفکیک <strong class="text-white">استان و شهرستان</strong>، فوتبالیست‌های متولد هر استان، قهرمانان جهانی و رتبه‌بندی ورزشی ۳۱ استان؛ فقط ردیف‌های <strong class="text-white">راستی‌آزمایی‌شده</strong>.
				</p>
			</div>

			<div class="lg:col-span-4 flex flex-wrap lg:justify-end gap-2 text-xs">
				<span class="px-3.5 py-2 rounded-xl bg-white/10 border border-white/15 font-bold">
					<?php echo esc_html( sa_2026_num( 31 ) . ' استان' ); ?>
				</span>
				<?php if ( $sa_clubs_total > 0 ) : ?>
					<span class="px-3.5 py-2 rounded-xl bg-white/10 border border-white/15 font-bold">
						<?php echo esc_html( sa_2026_num( $sa_clubs_total ) . ' باشگاه فوتبال' ); ?>
					</span>
				<?php endif; ?>
				<?php if ( $sa_counties_total > 0 ) : ?>
					<span class="px-3.5 py-2 rounded-xl bg-white/10 border border-white/15 font-bold">
						<?php echo esc_html( sa_2026_num( $sa_counties_total ) . ' شهرستان دارای دادهٔ ورزشی' ); ?>
					</span>
				<?php endif; ?>
			</div>
		</div>

		<div class="relative z-10 pt-2 border-t border-white/15 flex flex-col md:flex-row md:items-center gap-3">
			<div class="relative flex-1 max-w-xl">
				<label for="sa-sports-hub-search" class="screen-reader-text">جست‌وجوی سریع استان یا شهرستان ورزشی</label>
				<input id="sa-sports-hub-search" type="search" data-sa-hub-search
					placeholder="جست‌وجوی نام استان یا شهرستان (مثلاً تهران، اصفهان، مشهد)…"
					autocomplete="off"
					class="w-full bg-white/12 border border-white/25 rounded-2xl px-4 py-3 text-sm text-white placeholder:text-white/65 focus:outline-none focus:border-amber-200 focus:bg-white/18 transition-colors">
			</div>
			<div class="flex flex-wrap items-center gap-2 text-xs text-white/85">
				<span>نمایش: <strong data-sa-hub-count class="text-white font-extrabold"><?php echo esc_html( sa_2026_num( 31 ) ); ?></strong> استان</span>
				<span aria-hidden="true" class="text-white/30">|</span>
				<a href="<?php echo esc_url( $sa_province_url ); ?>" class="underline decoration-white/40 hover:decoration-white font-semibold">استان‌های ایران</a>
				<span aria-hidden="true" class="text-white/30">·</span>
				<a href="<?php echo esc_url( $sa_city_url ); ?>" class="underline decoration-white/40 hover:decoration-white font-semibold">فهرست شهرستان‌ها</a>
				<span aria-hidden="true" class="text-white/30">·</span>
				<a href="<?php echo esc_url( $sa_ratings_url ); ?>" class="underline decoration-white/40 hover:decoration-white font-semibold">رتبه‌بندی ایران</a>
				<span aria-hidden="true" class="text-white/30">·</span>
				<a href="<?php echo esc_url( $sa_att_url ); ?>" class="underline decoration-white/40 hover:decoration-white font-semibold">گنجینه دیدنی‌ها</a>
			</div>
		</div>
	</section>

	<?php
	while ( have_posts() ) :
		the_post();
		?>
		<article id="post-<?php the_ID(); ?>" <?php post_class( 'min-w-0 space-y-8' ); ?>>
			<div class="sa-2026-prose min-w-0">
				<?php the_content(); ?>
			</div>
		</article>
	<?php endwhile; ?>

</main>

<?php get_footer(); ?>

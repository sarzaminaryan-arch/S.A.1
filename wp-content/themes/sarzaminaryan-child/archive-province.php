<?php
/**
 * استان‌های ایران — provinces hub (2026 design refresh, v2.46.0).
 *
 * Unified 3D editorial directory of all 31 official provinces of Iran:
 *   • 3D floating petrol hero (`grid-pattern`) with instant search & quick links
 *   • 5 geographic region filter pills + live counter
 *   • Rich 3D elevated province cards (capital, climate, area, population, county count)
 *   • Crawlable prose directory (`sa_archive_crawlable_directory_html`)
 *   • Interactive Iran Map & citizen contribution CTA
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

// Safety switch: with the 2026 design off, render the previous template verbatim.
if ( function_exists( 'sa_2026_render_legacy' ) && sa_2026_render_legacy( 'archive-province' ) ) {
	return;
}

get_header();

$sa_regions_data = function_exists( 'sa_home_province_regions' ) ? sa_home_province_regions() : array();
$sa_facts_all    = function_exists( 'sa_region_facts' ) ? sa_region_facts() : array( 'provinces' => array() );
$sa_facts_prov   = isset( $sa_facts_all['provinces'] ) && is_array( $sa_facts_all['provinces'] ) ? $sa_facts_all['provinces'] : array();
$sa_prov_file    = SA_CHILD_DIR . 'data/provinces.php';
$sa_prov_raw     = file_exists( $sa_prov_file ) ? include $sa_prov_file : array();
$sa_prov_meta    = array();
if ( is_array( $sa_prov_raw ) ) {
	foreach ( $sa_prov_raw as $sa_row ) {
		if ( ! empty( $sa_row['slug'] ) ) {
			$sa_prov_meta[ (string) $sa_row['slug'] ] = $sa_row;
		}
	}
}

$sa_total_prov   = 31;
$sa_total_county = 0;
foreach ( $sa_regions_data as $sa_rg ) {
	foreach ( (array) $sa_rg['items'] as $sa_it ) {
		$sa_total_county += (int) $sa_it['counties'];
	}
}

$sa_map_url    = function_exists( 'sa_dashboard_nav_url' ) ? sa_dashboard_nav_url() : home_url( '/iran-map/' );
$sa_city_url   = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'city' ) : home_url( '/city/' );
$sa_att_url    = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'attraction' ) : home_url( '/attraction/' );
$sa_query_rows = isset( $GLOBALS['wp_query']->posts ) && is_array( $GLOBALS['wp_query']->posts ) ? $GLOBALS['wp_query']->posts : null;
?>

<main id="primary" class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-10 space-y-10" tabindex="-1" data-sa-hub-root>

	<nav aria-label="مسیر صفحه" class="flex items-center justify-between gap-3 text-[11px] sm:text-xs text-muted border-b border-line pb-3">
		<ol class="flex items-center gap-1.5 flex-wrap">
			<li><a href="<?php echo esc_url( home_url( '/' ) ); ?>" class="hover:text-petrol transition-colors">خانه</a></li>
			<li aria-hidden="true">/</li>
			<li aria-current="page" class="text-ink font-semibold">استان‌های ایران</li>
		</ol>
		<span class="font-mono text-[10px] text-slate-400 bg-canvas border border-line px-2 py-1 rounded-lg shrink-0 hidden sm:inline">SYS.ID // PROV-ATLAS-31</span>
	</nav>

	<section class="sa-3d-hero bg-petrol text-white rounded-3xl p-6 sm:p-8 lg:p-10 shadow-floating relative overflow-hidden grid-pattern space-y-6">
		<div class="absolute -left-20 -bottom-24 w-72 h-72 rounded-full bg-ochre/20 blur-3xl pointer-events-none"></div>
		<div class="relative z-10 grid grid-cols-1 lg:grid-cols-12 gap-6 items-end">
			<div class="lg:col-span-8 space-y-3">
				<span class="text-xs font-bold text-amber-200 bg-white/10 px-3 py-1 rounded-full inline-block">اطلس جامع تقسیمات استانی</span>
				<h1 class="text-2xl sm:text-3xl lg:text-4xl font-extrabold tracking-tight leading-[1.3]">استان‌های ایران</h1>
				<p class="text-sm sm:text-base text-white/85 leading-relaxed max-w-2xl">
					شناسنامهٔ تحلیلی و راهنمای سفر به هر ۳۱ استان ایران؛ شامل مرکز استان، اقلیم، مساحت، جمعیت رسمی، همسایه‌ها، تقسیمات شهرستانی و شاخص‌ترین جاذبه‌های گردشگری.
				</p>
			</div>

			<div class="lg:col-span-4 flex flex-wrap lg:justify-end gap-2 text-xs">
				<span class="px-3.5 py-2 rounded-xl bg-white/10 border border-white/15 font-bold">
					<?php echo esc_html( sa_2026_num( $sa_total_prov ) . ' استان رسمی' ); ?>
				</span>
				<?php if ( $sa_total_county > 0 ) : ?>
					<span class="px-3.5 py-2 rounded-xl bg-white/10 border border-white/15 font-bold">
						<?php echo esc_html( sa_2026_num( $sa_total_county ) . ' شهرستان ثبت‌شده' ); ?>
					</span>
				<?php endif; ?>
				<?php if ( '' !== $sa_map_url ) : ?>
					<a href="<?php echo esc_url( $sa_map_url ); ?>" class="px-3.5 py-2 rounded-xl bg-ochre hover:bg-ochreDark text-white font-bold transition-colors inline-flex items-center gap-1.5">
						<span>نقشه تعاملی ایران</span>
						<span aria-hidden="true">←</span>
					</a>
				<?php endif; ?>
			</div>
		</div>

		<div class="relative z-10 pt-2 border-t border-white/15 flex flex-col md:flex-row md:items-center gap-3">
			<div class="relative flex-1 max-w-xl">
				<label for="sa-province-hub-search" class="screen-reader-text">جست‌وجوی سریع استان، مرکز استان یا اقلیم</label>
				<input id="sa-province-hub-search" type="search" data-sa-hub-search
					placeholder="جست‌وجوی نام استان، مرکز استان، پیش‌شماره یا اقلیم (مثلاً فارس، شیراز، خزری)…"
					autocomplete="off"
					class="w-full bg-white/12 border border-white/25 rounded-2xl px-4 py-3 text-sm text-white placeholder:text-white/65 focus:outline-none focus:border-amber-200 focus:bg-white/18 transition-colors">
			</div>
			<div class="flex flex-wrap items-center gap-2 text-xs text-white/85">
				<span>نمایش فعال: <strong data-sa-hub-count class="text-white font-extrabold"><?php echo esc_html( sa_2026_num( $sa_total_prov ) ); ?></strong> استان</span>
				<span aria-hidden="true" class="text-white/30">|</span>
				<a href="<?php echo esc_url( $sa_city_url ); ?>" class="underline decoration-white/40 hover:decoration-white font-semibold">فهرست شهرستان‌ها</a>
				<span aria-hidden="true" class="text-white/30">·</span>
				<a href="<?php echo esc_url( $sa_att_url ); ?>" class="underline decoration-white/40 hover:decoration-white font-semibold">گنجینه دیدنی‌ها</a>
			</div>
		</div>
	</section>

	<?php if ( $sa_regions_data ) : ?>
		<section aria-label="فیلتر پهنه‌های جغرافیایی ایران" class="sa-3d-panel bg-surface rounded-3xl border border-line p-4 sm:p-5 shadow-card space-y-3">
			<div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
				<h2 class="text-sm font-extrabold text-ink">کاوش بر پایهٔ پهنهٔ جغرافیایی</h2>
				<p class="text-xs text-muted">پنج اقلیم و پهنهٔ اصلی سفر در ایران</p>
			</div>
			<div class="sa-hub-pills flex flex-wrap items-center gap-2 text-xs" role="toolbar" aria-label="پهنه‌های جغرافیایی">
				<button type="button" data-sa-hub-region="all" aria-pressed="true" class="sa-hub-pill is-active">
					همهٔ پهنه‌ها (<?php echo esc_html( sa_2026_num( $sa_total_prov ) ); ?>)
				</button>
				<?php foreach ( $sa_regions_data as $sa_rg ) : ?>
					<button type="button" data-sa-hub-region="<?php echo esc_attr( $sa_rg['key'] ); ?>" aria-pressed="false" class="sa-hub-pill">
						<?php echo esc_html( $sa_rg['title'] . ' · ' . sa_2026_num( count( $sa_rg['items'] ) ) ); ?>
					</button>
				<?php endforeach; ?>
			</div>
		</section>

		<div class="space-y-10">
			<?php foreach ( $sa_regions_data as $sa_rg ) : ?>
				<section data-sa-hub-group class="space-y-4" aria-labelledby="region-<?php echo esc_attr( $sa_rg['key'] ); ?>">
					<div class="flex flex-col sm:flex-row sm:items-end justify-between gap-2 border-b border-line pb-3">
						<div class="space-y-1">
							<h2 id="region-<?php echo esc_attr( $sa_rg['key'] ); ?>" class="text-lg sm:text-xl font-extrabold text-ink">
								<?php echo esc_html( $sa_rg['title'] ); ?>
							</h2>
							<p class="text-xs sm:text-sm text-muted"><?php echo esc_html( $sa_rg['subtitle'] ); ?></p>
						</div>
						<span class="text-xs font-bold text-petrol bg-petrolSoft px-3 py-1 rounded-full self-start sm:self-auto">
							<span data-sa-group-count><?php echo esc_html( sa_2026_num( count( $sa_rg['items'] ) ) ); ?></span> استان
						</span>
					</div>

					<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-5">
						<?php
						foreach ( $sa_rg['items'] as $sa_item ) :
							$sa_slug    = (string) $sa_item['slug'];
							$sa_f       = isset( $sa_facts_prov[ $sa_slug ] ) ? $sa_facts_prov[ $sa_slug ] : array();
							$sa_pm      = isset( $sa_prov_meta[ $sa_slug ] ) ? $sa_prov_meta[ $sa_slug ] : array();
							$sa_en      = isset( $sa_pm['en'] ) ? (string) $sa_pm['en'] : ucwords( str_replace( '-', ' ', $sa_slug ) );
							$sa_phone   = isset( $sa_pm['phone'] ) ? (string) $sa_pm['phone'] : '';
							$sa_climate = isset( $sa_f['climate'] ) ? (string) $sa_f['climate'] : '';
							$sa_area    = isset( $sa_f['area'] ) ? (int) $sa_f['area'] : 0;
							$sa_pop     = isset( $sa_f['population'] ) ? (int) $sa_f['population'] : 0;
							$sa_pop_lbl = $sa_pop > 0 && function_exists( 'sa_2026_census_label' ) ? sa_2026_census_label( $sa_pop, '۱۳۹۵' ) : null;
							$sa_kw      = implode( ' ', array_filter( array( $sa_item['name'], $sa_item['center'], $sa_en, $sa_phone, $sa_climate, $sa_rg['title'] ) ) );
							?>
							<article
								data-sa-hub-item
								data-sa-item-region="<?php echo esc_attr( $sa_rg['key'] ); ?>"
								data-sa-hub-keywords="<?php echo esc_attr( $sa_kw ); ?>"
								class="sa-3d-card sa-card-linked group bg-surface rounded-2xl border border-line p-5 flex flex-col justify-between gap-4 transition-all">
								<div class="space-y-3">
									<div class="flex items-start justify-between gap-2">
										<div class="space-y-0.5 min-w-0">
											<h3 class="text-base sm:text-lg font-extrabold text-ink leading-snug">
												<?php if ( ! empty( $sa_item['url'] ) ) : ?>
													<a href="<?php echo esc_url( $sa_item['url'] ); ?>" class="sa-stretched-link group-hover:text-petrol transition-colors">
														<?php echo esc_html( 'استان ' . $sa_item['name'] ); ?>
													</a>
												<?php else : ?>
													<span><?php echo esc_html( 'استان ' . $sa_item['name'] ); ?></span>
												<?php endif; ?>
											</h3>
											<p class="font-mono text-[11px] text-muted truncate" dir="ltr"><?php echo esc_html( $sa_en ); ?></p>
										</div>
										<?php if ( '' !== $sa_climate ) : ?>
											<span class="shrink-0 text-[10px] font-bold px-2.5 py-1 rounded-lg bg-petrolSoft text-petrol">
												<?php echo esc_html( $sa_climate ); ?>
											</span>
										<?php endif; ?>
									</div>

									<dl class="grid grid-cols-2 gap-2 pt-2 border-t border-line/70 text-xs">
										<div class="bg-canvas rounded-xl px-2.5 py-2 border border-line/60">
											<dt class="text-[10px] text-muted">مرکز استان</dt>
											<dd class="font-bold text-ink truncate"><?php echo esc_html( $sa_item['center'] ? $sa_item['center'] : '—' ); ?></dd>
										</div>
										<div class="bg-canvas rounded-xl px-2.5 py-2 border border-line/60">
											<dt class="text-[10px] text-muted">تقسیمات</dt>
											<dd class="font-bold text-ink"><?php echo esc_html( sa_2026_num( (int) $sa_item['counties'] ) . ' شهرستان' ); ?></dd>
										</div>
										<?php if ( $sa_pop_lbl ) : ?>
											<div class="bg-canvas rounded-xl px-2.5 py-2 border border-line/60">
												<dt class="text-[10px] text-muted">جمعیت (<?php echo esc_html( $sa_pop_lbl['year'] ); ?>)</dt>
												<dd class="font-bold text-ink"><?php echo esc_html( $sa_pop_lbl['number'] . ' نفر' ); ?></dd>
											</div>
										<?php endif; ?>
										<?php if ( $sa_area > 0 ) : ?>
											<div class="bg-canvas rounded-xl px-2.5 py-2 border border-line/60">
												<dt class="text-[10px] text-muted">مساحت تقریبی</dt>
												<dd class="font-bold text-ink"><?php echo esc_html( sa_2026_num( $sa_area ) . ' km²' ); ?></dd>
											</div>
										<?php endif; ?>
									</dl>
								</div>

								<div class="pt-2.5 border-t border-line/70 flex items-center justify-between gap-2 text-[11px] text-muted">
									<span><?php echo esc_html( '' !== $sa_phone ? 'پیش‌شماره ' . $sa_phone : 'اطلس استانی' ); ?></span>
									<span class="font-bold text-petrol group-hover:text-ochre transition-colors">شناسنامه استان ←</span>
								</div>
							</article>
						<?php endforeach; ?>
					</div>
				</section>
			<?php endforeach; ?>
		</div>

		<div data-sa-hub-empty class="hidden bg-surface rounded-3xl border border-line p-8 sm:p-10 text-center space-y-3 shadow-card">
			<h2 class="text-lg font-extrabold text-ink">استانی با این عبارت پیدا نشد</h2>
			<p class="text-sm text-muted">نام استان، مرکز استان یا پهنهٔ جغرافیایی دیگری را امتحان کنید.</p>
			<button type="button" data-sa-hub-reset class="inline-flex items-center px-4 py-2.5 rounded-xl bg-petrol hover:bg-petrolDark text-white text-xs font-bold transition-colors">
				نمایش همهٔ ۳۱ استان
			</button>
		</div>
	<?php endif; ?>

	<?php
	if ( function_exists( 'sa_archive_crawlable_directory_html' ) ) {
		echo sa_archive_crawlable_directory_html( 'province', $sa_query_rows ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
	}
	?>

	<section class="sa-3d-panel bg-surface rounded-3xl border border-line p-6 sm:p-8 shadow-card flex flex-col sm:flex-row sm:items-center justify-between gap-4">
		<div class="space-y-1">
			<h2 class="text-lg font-extrabold text-ink">مقایسهٔ تصویری استان‌ها روی نقشهٔ ایران</h2>
			<p class="text-xs sm:text-sm text-muted">در نقشهٔ تعاملی سرزمین آریان می‌توانید جمعیت، مساحت، تراکم و شهرستان‌های هر استان را یک‌جا ببینید یا تجربهٔ سفر خودتان را ثبت کنید.</p>
		</div>
		<div class="flex flex-wrap items-center gap-2 shrink-0">
			<?php if ( '' !== $sa_map_url ) : ?>
				<a href="<?php echo esc_url( $sa_map_url ); ?>"
					class="inline-flex items-center gap-2 px-5 py-3 rounded-2xl bg-petrol hover:bg-petrolDark text-white text-sm font-bold transition-colors">
					<span>ورود به نقشه تعاملی</span>
					<span aria-hidden="true">←</span>
				</a>
			<?php endif; ?>
			<button type="button" data-sa-open-experience
				class="inline-flex items-center gap-2 px-4 py-3 rounded-2xl bg-ochre hover:bg-ochreDark text-white text-sm font-bold transition-colors">
				<span>ثبت تجربه سفر</span>
			</button>
		</div>
	</section>

</main>

<?php
get_footer();

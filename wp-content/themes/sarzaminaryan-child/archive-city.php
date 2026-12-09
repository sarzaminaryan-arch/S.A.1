<?php
/**
 * شهرستان‌های ایران — counties hub (2026 design refresh, v2.46.0).
 *
 * Clean, single-pass 3D directory of published counties grouped by province:
 *   • 3D floating petrol hero (`grid-pattern`) with instant county/province search
 *   • Geographic region pills + province dropdown filter (no duplicate prose wall)
 *   • Province-grouped 3D cards with province link, capital badge, and county count
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

// Safety switch: with the 2026 design off, render the previous template verbatim.
if ( function_exists( 'sa_2026_render_legacy' ) && sa_2026_render_legacy( 'archive-city' ) ) {
	return;
}

get_header();

$sa_posts = isset( $GLOBALS['wp_query']->posts ) && is_array( $GLOBALS['wp_query']->posts ) ? $GLOBALS['wp_query']->posts : array();
if ( ! $sa_posts ) {
	$sa_posts = (array) get_posts(
		array(
			'post_type'              => 'city',
			'post_status'            => 'publish',
			'posts_per_page'         => -1,
			'no_found_rows'          => true,
			'update_post_term_cache' => false,
		)
	);
}

// Filter out legacy redirect slugs and prime caches in one batch.
$sa_valid_posts = array();
$sa_city_ids    = array();
foreach ( $sa_posts as $sa_p ) {
	if ( ! ( $sa_p instanceof WP_Post ) || 'publish' !== $sa_p->post_status ) {
		continue;
	}
	if ( function_exists( 'sa_redirect_is_old_slug' ) && sa_redirect_is_old_slug( (string) $sa_p->post_name, 'city' ) ) {
		continue;
	}
	$sa_valid_posts[] = $sa_p;
	$sa_city_ids[]    = (int) $sa_p->ID;
}
if ( $sa_city_ids && function_exists( 'update_meta_cache' ) ) {
	update_meta_cache( 'post', $sa_city_ids );
}

$sa_prov_ids = array();
foreach ( $sa_city_ids as $sa_cid ) {
	$sa_pid = (int) get_post_meta( $sa_cid, 'sa_province_id', true );
	if ( $sa_pid > 0 ) {
		$sa_prov_ids[] = $sa_pid;
	}
}
if ( $sa_prov_ids && function_exists( '_prime_post_caches' ) ) {
	_prime_post_caches( array_values( array_unique( $sa_prov_ids ) ), false, false );
}

// Build region & canonical province metadata.
$sa_regions_data   = function_exists( 'sa_home_province_regions' ) ? sa_home_province_regions() : array();
$sa_slug_to_region = array();
foreach ( $sa_regions_data as $sa_rg ) {
	foreach ( (array) $sa_rg['items'] as $sa_it ) {
		$sa_slug_to_region[ (string) $sa_it['slug'] ] = (string) $sa_rg['key'];
	}
}

$sa_prov_file = SA_CHILD_DIR . 'data/provinces.php';
$sa_prov_raw  = file_exists( $sa_prov_file ) ? include $sa_prov_file : array();
$sa_prov_rank = array();
$sa_prov_cap  = array();
$sa_prov_fa   = array();
if ( is_array( $sa_prov_raw ) ) {
	foreach ( $sa_prov_raw as $sa_idx => $sa_pr ) {
		if ( ! empty( $sa_pr['slug'] ) ) {
			$sa_ps                 = (string) $sa_pr['slug'];
			$sa_prov_rank[ $sa_ps ] = (int) $sa_idx;
			$sa_prov_cap[ $sa_ps ]  = isset( $sa_pr['center'] ) ? (string) $sa_pr['center'] : '';
			$sa_prov_fa[ $sa_ps ]   = isset( $sa_pr['name'] ) ? (string) $sa_pr['name'] : '';
		}
	}
}

$sa_reg_counties = function_exists( 'sa_counties_by_province' ) ? (array) sa_counties_by_province() : array();
$sa_reg_rank     = array();
foreach ( $sa_reg_counties as $sa_ps => $sa_crows ) {
	foreach ( (array) $sa_crows as $sa_ci => $sa_crow ) {
		if ( isset( $sa_crow['slug'] ) ) {
			$sa_reg_rank[ $sa_ps ][ (string) $sa_crow['slug'] ] = (int) $sa_ci;
		}
	}
}

$sa_norm = static function ( $name ) {
	$name = trim( (string) $name );
	$name = (string) preg_replace( '/^(?:(?:شهرستان|شهر)[\s\p{Z}\x{200C}]+)+/u', '', $name );
	return (string) preg_replace( '/[\s\p{Z}\x{200C}]+/u', '', $name );
};

$sa_groups = array();
foreach ( $sa_valid_posts as $sa_p ) {
	$sa_pid        = (int) get_post_meta( $sa_p->ID, 'sa_province_id', true );
	$sa_valid_prov = ( $sa_pid > 0 && 'province' === get_post_type( $sa_pid ) && 'publish' === get_post_status( $sa_pid ) );
	$sa_pslug      = $sa_valid_prov ? (string) get_post_field( 'post_name', $sa_pid ) : '';
	if ( '' === $sa_pslug && function_exists( 'sa_county' ) ) {
		$sa_crow = sa_county( (string) $sa_p->post_name );
		if ( is_array( $sa_crow ) && ! empty( $sa_crow['province'] ) ) {
			$sa_pslug = (string) $sa_crow['province'];
		}
	}

	$sa_gkey = '' !== $sa_pslug ? $sa_pslug : 'other';
	if ( ! isset( $sa_groups[ $sa_gkey ] ) ) {
		$sa_pname = isset( $sa_prov_fa[ $sa_pslug ] ) && '' !== $sa_prov_fa[ $sa_pslug ]
			? $sa_prov_fa[ $sa_pslug ]
			: ( $sa_valid_prov ? trim( (string) preg_replace( '/^استان\s+/u', '', (string) get_the_title( $sa_pid ) ) ) : 'سایر شهرستان‌ها' );
		$sa_purl  = $sa_valid_prov ? (string) get_permalink( $sa_pid ) : ( '' !== $sa_pslug ? home_url( '/province/' . rawurlencode( $sa_pslug ) . '/' ) : '' );
		$sa_groups[ $sa_gkey ] = array(
			'slug'       => $sa_pslug,
			'name'       => $sa_pname,
			'url'        => $sa_purl,
			'capital'    => isset( $sa_prov_cap[ $sa_pslug ] ) ? $sa_prov_cap[ $sa_pslug ] : '',
			'region'     => isset( $sa_slug_to_region[ $sa_pslug ] ) ? $sa_slug_to_region[ $sa_pslug ] : 'other',
			'total_reg'  => isset( $sa_reg_counties[ $sa_pslug ] ) ? count( (array) $sa_reg_counties[ $sa_pslug ] ) : 0,
			'items'      => array(),
		);
	}

	$sa_raw_title   = (string) get_the_title( $sa_p );
	$sa_clean_title = trim( (string) preg_replace( '/^(?:(?:شهرستان|شهر)\s+)+/u', '', $sa_raw_title ) );
	if ( '' === $sa_clean_title ) {
		$sa_clean_title = $sa_raw_title;
	}
	$sa_cap_name = $sa_groups[ $sa_gkey ]['capital'];
	$sa_is_cap   = '' !== $sa_cap_name && $sa_norm( $sa_clean_title ) === $sa_norm( $sa_cap_name );
	$sa_crank    = isset( $sa_reg_rank[ $sa_pslug ][ $sa_p->post_name ] ) ? $sa_reg_rank[ $sa_pslug ][ $sa_p->post_name ] : PHP_INT_MAX;

	$sa_groups[ $sa_gkey ]['items'][] = array(
		'id'      => (int) $sa_p->ID,
		'slug'    => (string) $sa_p->post_name,
		'name'    => $sa_clean_title,
		'url'     => (string) get_permalink( $sa_p ),
		'capital' => $sa_is_cap,
		'rank'    => $sa_crank,
	);
}

$sa_group_list = array_values( $sa_groups );
usort(
	$sa_group_list,
	static function ( $a, $b ) use ( $sa_prov_rank ) {
		$ra = isset( $sa_prov_rank[ $a['slug'] ] ) ? $sa_prov_rank[ $a['slug'] ] : ( '' === $a['slug'] ? PHP_INT_MAX : 900 );
		$rb = isset( $sa_prov_rank[ $b['slug'] ] ) ? $sa_prov_rank[ $b['slug'] ] : ( '' === $b['slug'] ? PHP_INT_MAX : 900 );
		if ( $ra !== $rb ) {
			return $ra <=> $rb;
		}
		return strcmp( (string) $a['name'], (string) $b['name'] );
	}
);

foreach ( $sa_group_list as &$sa_grp_ref ) {
	usort(
		$sa_grp_ref['items'],
		static function ( $a, $b ) {
			if ( $a['capital'] !== $b['capital'] ) {
				return $a['capital'] ? -1 : 1;
			}
			if ( $a['rank'] !== $b['rank'] ) {
				return $a['rank'] <=> $b['rank'];
			}
			return strcmp( (string) $a['name'], (string) $b['name'] );
		}
	);
}
unset( $sa_grp_ref );

$sa_published_total = count( $sa_valid_posts );
$sa_prov_covered    = count( $sa_group_list );
$sa_map_url         = function_exists( 'sa_dashboard_nav_url' ) ? sa_dashboard_nav_url() : home_url( '/iran-map/' );
$sa_prov_hub_url    = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'province' ) : home_url( '/province/' );
?>

<main id="primary" class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-10 space-y-8" tabindex="-1" data-sa-hub-root>

	<nav aria-label="مسیر صفحه" class="flex items-center justify-between gap-3 text-[11px] sm:text-xs text-muted border-b border-line pb-3">
		<ol class="flex items-center gap-1.5 flex-wrap">
			<li><a href="<?php echo esc_url( home_url( '/' ) ); ?>" class="hover:text-petrol transition-colors">خانه</a></li>
			<li aria-hidden="true">/</li>
			<li aria-current="page" class="text-ink font-semibold">شهرستان‌های ایران</li>
		</ol>
		<span class="font-mono text-[10px] text-slate-400 bg-canvas border border-line px-2 py-1 rounded-lg shrink-0 hidden sm:inline">SYS.ID // COUNTY-DIR</span>
	</nav>

	<section class="sa-3d-hero bg-petrol text-white rounded-3xl p-6 sm:p-8 lg:p-10 shadow-floating relative overflow-hidden grid-pattern space-y-6">
		<div class="absolute -left-20 -bottom-24 w-72 h-72 rounded-full bg-ochre/20 blur-3xl pointer-events-none"></div>
		<div class="relative z-10 grid grid-cols-1 lg:grid-cols-12 gap-6 items-end">
			<div class="lg:col-span-8 space-y-3">
				<span class="text-xs font-bold text-amber-200 bg-white/10 px-3 py-1 rounded-full inline-block">راهنمای جامع شهرستان‌های کشور</span>
				<h1 class="text-2xl sm:text-3xl lg:text-4xl font-extrabold tracking-tight leading-[1.3]">شهرستان‌های ایران</h1>
				<p class="text-sm sm:text-base text-white/85 leading-relaxed max-w-2xl">
					فهرست یکپارچه و طبقه‌بندی‌شدهٔ شهرستان‌های منتشرشدهٔ ایران به تفکیک استان؛ هر صفحه شامل موقعیت جغرافیایی، جمعیت سرشماری، مسیرهای دسترسی، بهترین فصل سفر و دیدنی‌های شاخص همان شهرستان است.
				</p>
			</div>

			<div class="lg:col-span-4 flex flex-wrap lg:justify-end gap-2 text-xs">
				<span class="px-3.5 py-2 rounded-xl bg-white/10 border border-white/15 font-bold">
					<?php echo esc_html( sa_2026_num( $sa_published_total ) . ' راهنمای شهرستان فعال' ); ?>
				</span>
				<span class="px-3.5 py-2 rounded-xl bg-white/10 border border-white/15 font-bold">
					<?php echo esc_html( 'در ' . sa_2026_num( $sa_prov_covered ) . ' استان' ); ?>
				</span>
				<?php if ( '' !== $sa_map_url ) : ?>
					<a href="<?php echo esc_url( $sa_map_url ); ?>" class="px-3.5 py-2 rounded-xl bg-ochre hover:bg-ochreDark text-white font-bold transition-colors inline-flex items-center gap-1.5">
						<span>نقشهٔ ۴۸۳ شهرستان</span>
						<span aria-hidden="true">←</span>
					</a>
				<?php endif; ?>
			</div>
		</div>

		<div class="relative z-10 pt-3 border-t border-white/15 grid grid-cols-1 md:grid-cols-12 gap-3 items-center">
			<div class="md:col-span-6">
				<label for="sa-city-hub-search" class="screen-reader-text">جست‌وجوی نام شهرستان یا استان</label>
				<input id="sa-city-hub-search" type="search" data-sa-hub-search
					placeholder="جست‌وجوی سریع نام شهرستان یا استان (مثلاً کاشان، دورود، گیلان)…"
					autocomplete="off"
					class="w-full bg-white/12 border border-white/25 rounded-2xl px-4 py-3 text-sm text-white placeholder:text-white/65 focus:outline-none focus:border-amber-200 focus:bg-white/18 transition-colors">
			</div>
			<div class="md:col-span-4">
				<label for="sa-city-hub-prov" class="screen-reader-text">فیلتر بر پایهٔ استان</label>
				<select id="sa-city-hub-prov" data-sa-hub-province
					class="w-full bg-white text-ink border border-white/30 rounded-2xl px-3.5 py-3 text-sm font-semibold focus:outline-none focus:border-ochre">
					<option value="">همهٔ استان‌ها (<?php echo esc_html( sa_2026_num( $sa_prov_covered ) ); ?>)</option>
					<?php foreach ( $sa_group_list as $sa_grp ) : ?>
						<?php if ( '' !== $sa_grp['slug'] ) : ?>
							<option value="<?php echo esc_attr( $sa_grp['slug'] ); ?>">
								<?php echo esc_html( 'استان ' . $sa_grp['name'] . ' (' . sa_2026_num( count( $sa_grp['items'] ) ) . ')' ); ?>
							</option>
						<?php endif; ?>
					<?php endforeach; ?>
				</select>
			</div>
			<div class="md:col-span-2 text-xs text-white/90 md:text-left">
				<span>نمایش: <strong data-sa-hub-count class="text-white font-extrabold"><?php echo esc_html( sa_2026_num( $sa_published_total ) ); ?></strong> شهرستان</span>
			</div>
		</div>
	</section>

	<?php if ( $sa_regions_data ) : ?>
		<section aria-label="فیلتر پهنه‌های جغرافیایی" class="sa-3d-panel bg-surface rounded-3xl border border-line p-4 sm:p-5 shadow-card space-y-3">
			<div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
				<h2 class="text-sm font-extrabold text-ink">فیلتر سریع بر پایهٔ پهنهٔ جغرافیایی</h2>
				<a href="<?php echo esc_url( $sa_prov_hub_url ); ?>" class="text-xs font-bold text-petrol hover:underline">مشاهدهٔ شناسنامهٔ ۳۱ استان ←</a>
			</div>
			<div class="sa-hub-pills flex flex-wrap items-center gap-2 text-xs" role="toolbar" aria-label="پهنه‌های جغرافیایی">
				<button type="button" data-sa-hub-region="all" aria-pressed="true" class="sa-hub-pill is-active">
					همهٔ شهرستان‌ها (<?php echo esc_html( sa_2026_num( $sa_published_total ) ); ?>)
				</button>
				<?php foreach ( $sa_regions_data as $sa_rg ) : ?>
					<button type="button" data-sa-hub-region="<?php echo esc_attr( $sa_rg['key'] ); ?>" aria-pressed="false" class="sa-hub-pill">
						<?php echo esc_html( $sa_rg['title'] ); ?>
					</button>
				<?php endforeach; ?>
			</div>
		</section>
	<?php endif; ?>

	<?php if ( $sa_group_list ) : ?>
		<div class="space-y-6">
			<?php foreach ( $sa_group_list as $sa_grp ) : ?>
				<section
					data-sa-hub-group
					class="sa-3d-panel bg-surface rounded-3xl border border-line p-5 sm:p-6 shadow-card space-y-4"
					aria-labelledby="prov-counties-<?php echo esc_attr( $sa_grp['slug'] ? $sa_grp['slug'] : 'other' ); ?>">
					<div class="flex flex-wrap items-center justify-between gap-3 border-b border-line pb-3">
						<div class="flex flex-wrap items-center gap-2.5">
							<h2 id="prov-counties-<?php echo esc_attr( $sa_grp['slug'] ? $sa_grp['slug'] : 'other' ); ?>" class="text-base sm:text-lg font-extrabold text-ink">
								<?php echo esc_html( 'other' === $sa_grp['slug'] || '' === $sa_grp['slug'] ? $sa_grp['name'] : 'شهرستان‌های استان ' . $sa_grp['name'] ); ?>
							</h2>
							<span class="text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-petrolSoft text-petrol">
								<span data-sa-group-count><?php echo esc_html( sa_2026_num( count( $sa_grp['items'] ) ) ); ?></span> شهرستان فعال
							</span>
						</div>
						<?php if ( '' !== $sa_grp['url'] ) : ?>
							<a href="<?php echo esc_url( $sa_grp['url'] ); ?>" class="text-xs font-bold text-petrol hover:text-ochre transition-colors">
								صفحهٔ استان <?php echo esc_html( $sa_grp['name'] ); ?> ←
							</a>
						<?php endif; ?>
					</div>

					<div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2.5 sm:gap-3">
						<?php
						foreach ( $sa_grp['items'] as $sa_citem ) :
							$sa_ckw = implode( ' ', array_filter( array( $sa_citem['name'], 'شهرستان ' . $sa_citem['name'], $sa_grp['name'], $sa_citem['slug'] ) ) );
							?>
							<a href="<?php echo esc_url( $sa_citem['url'] ); ?>"
								data-sa-hub-item
								data-sa-item-region="<?php echo esc_attr( $sa_grp['region'] ); ?>"
								data-sa-item-province="<?php echo esc_attr( $sa_grp['slug'] ); ?>"
								data-sa-hub-keywords="<?php echo esc_attr( $sa_ckw ); ?>"
								class="sa-city-hub-chip<?php echo $sa_citem['capital'] ? ' is-capital' : ''; ?>">
								<span class="sa-city-hub-chip__main">
									<strong class="sa-city-hub-chip__title"><?php echo esc_html( 'شهرستان ' . $sa_citem['name'] ); ?></strong>
									<span class="sa-city-hub-chip__sub">
										<?php echo esc_html( $sa_citem['capital'] ? 'مرکز استان ' . $sa_grp['name'] : 'استان ' . $sa_grp['name'] ); ?>
									</span>
								</span>
								<span class="sa-city-hub-chip__arrow" aria-hidden="true">←</span>
							</a>
						<?php endforeach; ?>
					</div>
				</section>
			<?php endforeach; ?>
		</div>

		<div data-sa-hub-empty class="hidden bg-surface rounded-3xl border border-line p-8 sm:p-10 text-center space-y-3 shadow-card">
			<h2 class="text-lg font-extrabold text-ink">شهرستانی با این فیلتر پیدا نشد</h2>
			<p class="text-sm text-muted">نام دیگری را جست‌وجو کنید یا فیلتر استان و پهنه را به حالت همه برگردانید.</p>
			<button type="button" data-sa-hub-reset class="inline-flex items-center px-4 py-2.5 rounded-xl bg-petrol hover:bg-petrolDark text-white text-xs font-bold transition-colors">
				نمایش همهٔ شهرستان‌ها
			</button>
		</div>
	<?php endif; ?>

	<section class="sa-3d-panel bg-surface rounded-3xl border border-line p-6 sm:p-8 shadow-card flex flex-col sm:flex-row sm:items-center justify-between gap-4">
		<div class="space-y-1">
			<h2 class="text-lg font-extrabold text-ink">شهرستان یا روستای شما نکته‌ای تازه دارد؟</h2>
			<p class="text-xs sm:text-sm text-muted">وضعیت مسیر، بهترین فصل سفر، اقامتگاه بوم‌گردی یا دیدنی‌های کمترشناخته‌شدهٔ شهرستان خودتان را ثبت کنید.</p>
		</div>
		<button type="button" data-sa-open-experience
			class="shrink-0 inline-flex items-center gap-2 px-5 py-3 rounded-2xl bg-ochre hover:bg-ochreDark text-white text-sm font-bold transition-colors">
			<span>ثبت تجربهٔ محلی</span>
			<span aria-hidden="true">←</span>
		</button>
	</section>

</main>

<?php
get_footer();

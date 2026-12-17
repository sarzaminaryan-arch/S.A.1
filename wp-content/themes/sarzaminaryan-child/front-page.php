<?php
/**
 * Front page — 2026 design refresh (v2.45.0).
 *
 * Editorial & discovery architecture:
 *   1. Split visual hero (panoramic Iran landscape + Persian star motif + instant search)
 *   2. Interactive Iran Map & Famous People showcase card (clean Persian copy, zero dev jargon)
 *   3. Four compact exploration pillars (`sa-tiles` + `sa-pillars-note`)
 *   4. Crawlable 31-province regional explorer (5 geographic regions, capitals & county counts)
 *   5. Six popular national treasures (`sa-pop-grid`, `sa-card-linked` + `sa-stretched-link`)
 *   6. Featured practical travel & camping guides (`/travel-guide/` with bundled WebP covers)
 *   7. Ten recent encyclopedia updates (`sa-recent` pastel cards + proper archive links)
 *   8. About & crawl-safe citizen contribution (`data-sa-contrib-go`)
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

// Safety switch: with the 2026 design off, render the previous template verbatim.
if ( function_exists( 'sa_2026_render_legacy' ) && sa_2026_render_legacy( 'front-page' ) ) {
	return;
}

get_header();

$sa_stats     = sa_2026_site_stats();
$sa_provinces = sa_2026_provinces( 0 );
$sa_regions   = function_exists( 'sa_home_province_regions' ) ? sa_home_province_regions() : array();
$sa_popular   = function_exists( 'sa_home_popular_treasures' ) ? sa_home_popular_treasures( 6 ) : array();
$sa_featured_attraction = ! empty( $sa_popular[0] ) && is_array( $sa_popular[0] ) ? $sa_popular[0] : array();
$sa_guides    = function_exists( 'sa_home_featured_guides' ) ? sa_home_featured_guides( 4 ) : array();
$sa_recent    = function_exists( 'sa_home_recent_articles' ) ? sa_home_recent_articles( 10 ) : array();

$sa_archive_p = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'province' ) : home_url( '/province/' );
$sa_archive_c = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'city' ) : home_url( '/city/' );
$sa_archive_a = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'attraction' ) : home_url( '/attraction/' );
$sa_guide     = function_exists( 'sa_2026_guide_url' ) ? sa_2026_guide_url() : home_url( '/travel-guide/' );
$sa_contrib   = sa_2026_contrib_url();

$sa_dash     = function_exists( 'sa_dashboard_page_url' ) ? sa_dashboard_page_url() : '';
$sa_dash_nav = function_exists( 'sa_dashboard_nav_url' ) ? sa_dashboard_nav_url() : $sa_dash;
$sa_tarin    = function_exists( 'sa_tarin_ha_page_url' ) ? sa_tarin_ha_page_url() : '';

$sa_hero_img = defined( 'SA_CHILD_URI' )
	? SA_CHILD_URI . 'assets/img/home-iran-landscape.jpg'
	: get_stylesheet_directory_uri() . '/assets/img/home-iran-landscape.jpg';

/* Instant-search index: all 31 provinces, published counties, attractions, and guides. */
$sa_index = array();
foreach ( $sa_provinces as $sa_row ) {
	$sa_index[] = array(
		'title' => $sa_row['title'],
		'url'   => $sa_row['url'],
		'kind'  => 'استان‌ها',
	);
}
if ( function_exists( 'sa_counties' ) ) {
	foreach ( sa_counties() as $sa_row ) {
		$sa_county_url = function_exists( 'sa_county_permalink' ) ? sa_county_permalink( $sa_row['slug'] ) : '';
		if ( ! $sa_county_url ) {
			continue;
		}
		$sa_index[] = array(
			'title' => 'شهرستان ' . $sa_row['name'],
			'url'   => $sa_county_url,
			'kind'  => 'شهرستان‌ها',
		);
	}
}
foreach ( (array) get_posts(
	array(
		'post_type'      => 'attraction',
		'post_status'    => 'publish',
		'posts_per_page' => 96,
		'no_found_rows'  => true,
	)
) as $sa_att ) {
	$sa_index[] = array(
		'title' => get_the_title( $sa_att ),
		'url'   => (string) get_permalink( $sa_att ),
		'kind'  => 'گنجینه دیدنی‌ها',
	);
}
if ( function_exists( 'sa_guide_types' ) ) {
	foreach ( (array) get_posts(
		array(
			'post_type'      => sa_guide_types(),
			'post_status'    => 'publish',
			'posts_per_page' => 68,
			'no_found_rows'  => true,
		)
	) as $sa_gd ) {
		$sa_index[] = array(
			'title' => get_the_title( $sa_gd ),
			'url'   => (string) get_permalink( $sa_gd ),
			'kind'  => 'آموزش سفر',
		);
	}
}
?>

<main id="primary" class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-10 space-y-14" tabindex="-1">

	<section aria-labelledby="hero-heading" class="w-full">
		<div class="sa-home-hero w-full bg-surface rounded-3xl border border-line p-6 sm:p-8 lg:p-10 shadow-card relative overflow-hidden">
			<div class="grid grid-cols-1 lg:grid-cols-12 gap-7 lg:gap-9 items-center">
				<div class="lg:col-span-7 space-y-5 relative z-10">
					<div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-ochreSoft text-ochreDark text-xs font-bold border border-ochre/20">
						<span class="w-2 h-2 rounded-full bg-ochre" aria-hidden="true"></span>
						<span>مرجع یکپارچه ایران‌شناسی، جغرافیا و سفر</span>
					</div>

					<h1 id="hero-heading" class="text-3xl sm:text-4xl lg:text-5xl font-extrabold text-ink tracking-tight leading-[1.25]">
						دانشنامه سفر و شناخت ایران زمین
					</h1>

					<p class="text-muted text-sm sm:text-base leading-relaxed max-w-2xl">
						در <strong class="text-ink font-bold">سرزمین آریان</strong>، شناسنامهٔ جغرافیایی ۳۱ استان و ۴۸۳ شهرستان، دیدنی‌های تاریخی و طبیعی، راهنماهای مهارت در طبیعت و روایت میدانی سفر کنار هم گرد آمده‌اند تا هر مسیر را با دادهٔ روشن و مطمئن بشناسید.
					</p>

					<div class="relative pt-1">
						<form role="search" method="get" action="<?php echo esc_url( home_url( '/' ) ); ?>" class="relative" data-sa-search-form>
							<label for="hero-search-input" class="sr-only">جست‌وجوی استان، شهرستان، دیدنی یا راهنمای سفر</label>
							<div class="flex flex-col sm:flex-row items-stretch sm:items-center gap-2 bg-canvas p-2 rounded-2xl border border-line focus-within:border-petrol focus-within:ring-4 focus-within:ring-petrol/10 transition-all shadow-2xs">
								<span class="relative flex-1 flex items-center">
									<svg class="w-5 h-5 text-petrol mr-3 shrink-0 pointer-events-none" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
										<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-4.35-4.35M17 10.5a6.5 6.5 0 11-13 0 6.5 6.5 0 0113 0z"/>
									</svg>
									<input id="hero-search-input" type="search" name="s" autocomplete="off"
										placeholder="نام استان، شهرستان، دیدنی یا مهارت سفر (مثلاً: شیراز، تبریز، تخت جمشید، چادر...)"
										class="w-full bg-transparent px-3 py-2.5 text-sm sm:text-base text-ink placeholder:text-muted/80 focus:outline-none"
										data-sa-search-input>
								</span>
								<button type="submit" class="px-5 py-3 rounded-xl bg-petrol hover:bg-petrolDark text-white text-sm font-bold transition-colors shrink-0 shadow-xs">
									جست‌وجو در دانشنامه
								</button>
							</div>
						</form>
					</div>
				</div>

				<div class="lg:col-span-5 relative z-10">
					<figure class="sa-hero-visual m-0 relative rounded-2xl overflow-hidden border border-line bg-sand aspect-[16/10] lg:aspect-[4/3]">
						<img
							src="<?php echo esc_url( $sa_hero_img ); ?>"
							alt="چشم‌انداز طبیعت و کوهستان‌های ایران زمین در سرزمین آریان"
							width="960"
							height="720"
							fetchpriority="high"
							decoding="async"
							class="w-full h-full object-cover"
						>
						<figcaption class="sa-hero-visual__caption">
							<span class="sa-hero-visual__badge">ایرانِ چهارفصل</span>
							<span class="sa-hero-visual__text">از قله‌های البرز و زاگرس تا کویر مرکزی و سواحل خلیج فارس و مکران</span>
						</figcaption>
					</figure>
				</div>
			</div>
		</div>
	</section>

	<section id="dashboard-section" aria-labelledby="dashboard-heading" class="scroll-mt-24">
		<div class="sa-dashcard bg-petrol text-white rounded-3xl p-6 sm:p-8 lg:p-10 shadow-floating relative overflow-hidden grid-pattern">
			<div class="absolute -left-20 -bottom-24 w-64 h-64 rounded-full bg-white/5 blur-2xl pointer-events-none" aria-hidden="true"></div>

			<div class="relative z-10 space-y-6">
				<div class="flex flex-wrap items-center justify-between gap-2 border-b border-white/15 pb-4">
					<div class="flex flex-wrap items-center gap-2">
						<span class="text-[11px] font-bold text-white bg-ochre px-2.5 py-1 rounded-lg">اطلس تعاملی ایران</span>
						<span class="text-[11px] font-semibold text-amber-200 bg-white/10 px-3 py-1 rounded-lg">نقشهٔ دومرحله‌ای استان و شهرستان</span>
						<span class="text-[11px] font-semibold text-white/85 bg-white/10 px-2.5 py-1 rounded-lg">شناسنامهٔ چهره‌های نامدار</span>
					</div>
					<span class="text-[11px] text-white/75">پایهٔ آمار جمعیتی: سرشماری رسمی ۱۳۹۵</span>
				</div>

				<div class="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 items-start">
					<div class="lg:col-span-7 space-y-4">
						<span class="text-xs font-semibold text-amber-200 block">کاوش تصویری و مقایسه‌ای در جغرافیای ایران</span>
						<h2 id="dashboard-heading" class="text-2xl sm:text-3xl font-extrabold leading-snug">داشبورد جامع گردشگری و نقشهٔ تعاملی ایران</h2>
						<p class="text-sm text-white/85 leading-relaxed">
							روی نقشهٔ تعاملی ایران، هر یک از ۳۱ استان را لمس کنید تا شناسنامهٔ کامل، جمعیت، مساحت، تراکم، مرزها و دیدنی‌های شاخص آن باز شود؛ سپس با یک کلیک وارد نقشهٔ تفکیکی شهرستان‌های همان استان شوید. در کنار آن، دانشنامهٔ «ترین‌های سرزمین آریان» نام‌آوران ورزش، هنر و فرهنگ ایران را به تفکیک زادگاه معرفی می‌کند.
						</p>
						<div class="sa-dashcard__features">
							<div class="sa-dashcard__feat">
								<strong class="sa-dashcard__feat-title">مرحلهٔ ۱ · نقشهٔ ۳۱ استان</strong>
								<span class="sa-dashcard__feat-sub">طیف رنگی جمعیت، مساحت و تراکم + نمودارهای مقایسه‌ای و خروجی جدول</span>
							</div>
							<div class="sa-dashcard__feat">
								<strong class="sa-dashcard__feat-title">مرحلهٔ ۲ · نقشهٔ ۴۸۳ شهرستان</strong>
								<span class="sa-dashcard__feat-sub">بزرگ‌نمایی مرز شهرستان‌ها، همسایگان و پیوند مستقیم به پروندهٔ هر شهرستان</span>
							</div>
						</div>
					</div>

					<div class="lg:col-span-5 space-y-4">
						<dl class="grid grid-cols-2 gap-3 m-0">
							<?php foreach ( $sa_stats as $sa_stat ) : ?>
								<div class="bg-white/10 backdrop-blur-xs rounded-2xl p-3.5 border border-white/15">
									<dt class="text-[11px] text-white/75"><?php echo esc_html( $sa_stat['label'] ); ?></dt>
									<dd class="text-lg sm:text-xl font-extrabold text-white mt-0.5"><?php echo esc_html( $sa_stat['value'] ); ?></dd>
								</div>
							<?php endforeach; ?>
						</dl>

						<?php if ( '' !== $sa_dash ) : ?>
							<a href="<?php echo esc_url( '' !== $sa_dash_nav ? $sa_dash_nav : $sa_dash ); ?>"
								class="flex items-center justify-center gap-2 w-full px-4 py-3 rounded-xl bg-ochre hover:bg-ochreDark text-white text-sm font-bold transition-colors">
								<span>ورود به داشبورد تعاملی</span>
								<span aria-hidden="true">←</span>
							</a>
						<?php endif; ?>
						<?php if ( '' !== $sa_tarin ) : ?>
							<a href="<?php echo esc_url( $sa_tarin ); ?>" class="sa-dashcard__tarin flex items-center justify-center gap-2 w-full px-4 py-3 rounded-xl bg-white text-ochre text-sm font-bold">
								ترین‌های سرزمین آریان؛ شناسنامهٔ چهره‌ها
								<span aria-hidden="true">←</span>
							</a>
						<?php else : ?>
							<a href="<?php echo esc_url( $sa_archive_p ); ?>" class="block text-center text-xs font-semibold text-white/85 hover:text-white hover:underline">
								یا کاوش در فهرست استان‌ها
							</a>
						<?php endif; ?>
					</div>
				</div>
			</div>
		</div>
	</section>

	<section id="pillars-section" aria-labelledby="pillars-heading" class="space-y-5 scroll-mt-24">
		<div class="flex flex-col md:flex-row md:items-end justify-between gap-3">
			<div>
				<span class="text-xs font-bold text-ochreDark uppercase tracking-wider">معماری دانشنامه</span>
				<h2 id="pillars-heading" class="text-2xl sm:text-3xl font-extrabold text-ink mt-1">چهار مسیر اصلی کاوش</h2>
			</div>
		</div>

		<?php
		$sa_pillars = array(
			array(
				'title' => 'استان‌های ایران',
				'text'  => 'شناسنامه، همسایه‌ها و فصل سفر',
				'url'   => $sa_archive_p,
				'tone'  => 'sa-tile--navy',
				'icon'  => '<path d="M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z"/><path d="M9 3v15M15 6v15"/>',
			),
			array(
				'title' => 'شهرستان‌ها',
				'text'  => 'جاده، آب‌وهوا و تجربهٔ میدانی',
				'url'   => $sa_archive_c,
				'tone'  => 'sa-tile--rose',
				'icon'  => '<rect x="3" y="9" width="7" height="12" rx="1"/><rect x="14" y="3" width="7" height="18" rx="1"/><path d="M6 13h1M6 17h1M17 7h1M17 11h1"/>',
			),
			array(
				'title' => 'جاذبه‌های گردشگری',
				'text'  => 'میراث جهانی، ملی و طبیعی',
				'url'   => $sa_archive_a,
				'tone'  => 'sa-tile--amber',
				'icon'  => '<path d="M12 3l2.5 5.2 5.7.8-4.1 4 1 5.7L12 16l-5.1 2.7 1-5.7-4.1-4 5.7-.8z"/>',
			),
			array(
				'title' => 'آموزش و مهارت در طبیعت و جاده',
				'text'  => 'کمپینگ ایمن و سفر جاده‌ای',
				'url'   => $sa_guide,
				'tone'  => 'sa-tile--mint',
				'icon'  => '<path d="M4 20l8-14 8 14z"/><path d="M8 20l4-7 4 7"/>',
			),
		);
		?>
		<ul class="sa-tiles" role="list">
			<?php foreach ( $sa_pillars as $sa_pillar ) : ?>
				<li class="sa-tiles__item">
					<a class="sa-tile <?php echo esc_attr( $sa_pillar['tone'] ); ?>" href="<?php echo esc_url( $sa_pillar['url'] ); ?>">
						<span class="sa-tile__icon" aria-hidden="true">
							<svg fill="none" stroke="currentColor" stroke-width="1.7" viewBox="0 0 24 24"><?php echo $sa_pillar['icon']; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- static paths, no user input. ?></svg>
						</span>
						<span class="sa-tile__title"><?php echo esc_html( $sa_pillar['title'] ); ?></span>
						<span class="sa-tile__text"><?php echo esc_html( $sa_pillar['text'] ); ?></span>
						<span class="sa-tile__go" aria-hidden="true">←</span>
					</a>
				</li>
			<?php endforeach; ?>
		</ul>

		<p class="sa-pillars-note">
			<strong>راهنمای مسیرها:</strong>
			<strong>استان‌ها</strong> شناسنامهٔ جغرافیایی، فهرست شهرستان‌ها، همسایه‌ها و بهترین فصل سفر را می‌دهد؛
			<strong>شهرستان‌ها</strong> وضعیت جاده و پارکینگ، تجربهٔ مسافرها و جاذبه‌های شاخص همان شهرستان را؛
			<strong>جاذبه‌های گردشگری</strong> هر دیدنی را با ساعت بازدید، مسیر دسترسی و دیدنی‌های نزدیک معرفی می‌کند؛ و
			<strong>آموزش و مهارت در طبیعت و جاده</strong> راهنمای برنامه‌ریزی، بسته‌بندی، کمپینگ ایمن و سفر جاده‌ای است.
		</p>
	</section>

	<section id="attraction-banner-section" aria-labelledby="attraction-banner-heading" class="space-y-4 scroll-mt-24">
		<div class="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-2">
			<div>
				<span class="text-xs font-bold text-ochreDark uppercase tracking-wider">برای سفر بعدی‌تان</span>
				<h2 id="attraction-banner-heading" class="text-2xl sm:text-3xl font-extrabold text-ink mt-1">یک جاذبه را انتخاب کنید و راه بیفتید</h2>
			</div>
		</div>
		<a class="sa-home-attraction-banner" href="<?php echo esc_url( ! empty( $sa_featured_attraction['url'] ) ? $sa_featured_attraction['url'] : $sa_archive_a ); ?>">
			<?php if ( ! empty( $sa_featured_attraction['cover'] ) ) : ?>
				<img class="sa-home-attraction-banner__image" src="<?php echo esc_url( $sa_featured_attraction['cover'] ); ?>" alt="" loading="lazy" decoding="async">
			<?php endif; ?>
			<span class="sa-home-attraction-banner__shade" aria-hidden="true"></span>
			<span class="sa-home-attraction-banner__content">
				<span class="sa-home-attraction-banner__eyebrow">پیشنهاد سرزمین آریان</span>
				<strong class="sa-home-attraction-banner__title"><?php echo esc_html( ! empty( $sa_featured_attraction['title'] ) ? $sa_featured_attraction['title'] : 'گنجینهٔ دیدنی‌های ایران را کشف کنید' ); ?></strong>
				<?php if ( ! empty( $sa_featured_attraction['county'] ) ) : ?>
					<span class="sa-home-attraction-banner__location"><?php echo esc_html( $sa_featured_attraction['county'] ); ?></span>
				<?php else : ?>
					<span class="sa-home-attraction-banner__location">میراث تاریخی، طبیعت و مقصدهای تازه</span>
				<?php endif; ?>
				<span class="sa-home-attraction-banner__cta">دیدن جاذبه‌ها <span aria-hidden="true">←</span></span>
			</span>
		</a>
	</section>

	<section id="spotlight-section" aria-labelledby="spotlight-heading" class="space-y-6 scroll-mt-24">
		<div class="flex flex-col md:flex-row md:items-end justify-between gap-3">
			<div>
				<span class="text-xs font-bold text-ochreDark uppercase tracking-wider">منتخب‌های دانشنامه</span>
				<h2 id="spotlight-heading" class="text-2xl sm:text-3xl font-extrabold text-ink mt-1">محبوب‌ترین گنجینه‌های دیدنی ایران</h2>
				<p class="text-sm text-muted mt-1">شش دیدنیِ شاخص برای شروع؛ از میراث جهانی تا طبیعتِ خالص.</p>
			</div>
			<a href="<?php echo esc_url( $sa_archive_a ); ?>" class="text-xs font-bold text-petrol hover:underline shrink-0">مشاهده همه دیدنی‌ها ←</a>
		</div>

		<?php if ( $sa_popular ) : ?>
			<div class="sa-pop-grid">
				<?php foreach ( $sa_popular as $sa_item ) : ?>
					<article class="sa-card-linked sa-reveal group bg-surface rounded-2xl border border-line overflow-hidden hover:border-petrol hover:shadow-card transition-all flex flex-col">
						<div class="aspect-[16/10] overflow-hidden bg-sand">
							<?php if ( ! empty( $sa_item['cover'] ) ) : ?>
								<img src="<?php echo esc_url( $sa_item['cover'] ); ?>" alt="<?php echo esc_attr( $sa_item['title'] ); ?>" width="640" height="400" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" loading="lazy" decoding="async">
							<?php endif; ?>
						</div>
						<div class="p-4 space-y-1.5">
							<strong class="block text-base font-extrabold text-ink group-hover:text-petrol transition-colors">
								<a href="<?php echo esc_url( $sa_item['url'] ); ?>" class="sa-stretched-link"><?php echo esc_html( $sa_item['title'] ); ?></a>
							</strong>
							<?php if ( '' !== $sa_item['county'] ) : ?>
								<span class="block text-[11px] text-muted"><?php echo esc_html( $sa_item['county'] ); ?></span>
							<?php endif; ?>
							<?php if ( '' !== $sa_item['badge'] ) : ?>
								<span class="inline-block text-[10px] font-bold px-2 py-0.5 rounded-md bg-ochre/15 text-ochreDark"><?php echo esc_html( $sa_item['badge'] ); ?></span>
							<?php endif; ?>
						</div>
					</article>
				<?php endforeach; ?>
			</div>
		<?php else : ?>
			<p class="text-sm text-muted bg-surface border border-line rounded-2xl p-5">فهرست گنجینه‌های دیدنی در حال آماده‌سازی است.</p>
		<?php endif; ?>
	</section>

	<?php if ( $sa_regions ) : ?>
	<section id="provinces-explorer" aria-labelledby="provinces-explorer-heading" class="space-y-6 scroll-mt-24">
		<div class="flex flex-col md:flex-row md:items-end justify-between gap-3">
			<div>
				<span class="text-xs font-bold text-ochreDark uppercase tracking-wider">اطلس استانی</span>
				<h2 id="provinces-explorer-heading" class="text-2xl sm:text-3xl font-extrabold text-ink mt-1">کاوش در ۳۱ استان ایران بر پایهٔ پهنه‌های جغرافیایی</h2>
				<p class="text-sm text-muted mt-1">دسترسی مستقیم به پروندهٔ هر استان، مرکز استان و شمار شهرستان‌های تابعه.</p>
			</div>
			<a href="<?php echo esc_url( $sa_archive_p ); ?>" class="text-xs font-bold text-petrol hover:underline shrink-0">فهرست کامل استان‌ها ←</a>
		</div>

		<div class="sa-regions-grid">
			<?php foreach ( $sa_regions as $sa_region ) : ?>
				<div class="sa-region-card sa-reveal">
					<div class="sa-region-card__head">
						<h3 class="sa-region-card__title"><?php echo esc_html( $sa_region['title'] ); ?></h3>
						<p class="sa-region-card__sub"><?php echo esc_html( $sa_region['subtitle'] ); ?></p>
					</div>
					<ul class="sa-region-card__list" role="list">
						<?php foreach ( $sa_region['items'] as $sa_prov_item ) : ?>
							<li class="sa-region-card__item">
								<?php if ( ! empty( $sa_prov_item['published'] ) && '' !== $sa_prov_item['url'] ) : ?>
									<a class="sa-prov-pill" href="<?php echo esc_url( $sa_prov_item['url'] ); ?>">
										<span class="sa-prov-pill__name"><?php echo esc_html( $sa_prov_item['name'] ); ?></span>
										<span class="sa-prov-pill__meta">
											<?php
											$sa_pmeta = array();
											if ( '' !== $sa_prov_item['center'] ) {
												$sa_pmeta[] = $sa_prov_item['center'];
											}
											if ( ! empty( $sa_prov_item['counties'] ) ) {
												$sa_pmeta[] = sa_2026_num( $sa_prov_item['counties'] ) . ' شهرستان';
											}
											echo esc_html( implode( ' · ', $sa_pmeta ) );
											?>
										</span>
									</a>
								<?php else : ?>
									<span class="sa-prov-pill sa-prov-pill--plain">
										<span class="sa-prov-pill__name"><?php echo esc_html( $sa_prov_item['name'] ); ?></span>
										<?php if ( '' !== $sa_prov_item['center'] ) : ?>
											<span class="sa-prov-pill__meta"><?php echo esc_html( $sa_prov_item['center'] ); ?></span>
										<?php endif; ?>
									</span>
								<?php endif; ?>
							</li>
						<?php endforeach; ?>
					</ul>
				</div>
			<?php endforeach; ?>
		</div>
	</section>
	<?php endif; ?>

	<?php if ( $sa_guides ) : ?>
	<section id="guides-section" aria-labelledby="guides-heading" class="space-y-6 scroll-mt-24">
		<div class="flex flex-col md:flex-row md:items-end justify-between gap-3">
			<div>
				<span class="text-xs font-bold text-ochreDark uppercase tracking-wider">آموزش سفر و طبیعت‌گردی</span>
				<h2 id="guides-heading" class="text-2xl sm:text-3xl font-extrabold text-ink mt-1">راهنماهای کاربردی کمپینگ، ایمنی و مهارت در طبیعت</h2>
				<p class="text-sm text-muted mt-1">چک‌لیست‌های میدانی، کمک‌های اولیه در کوهستان و اصول اقامت امن در طبیعت.</p>
			</div>
			<a href="<?php echo esc_url( $sa_guide ); ?>" class="text-xs font-bold text-petrol hover:underline shrink-0">همهٔ راهنماهای سفر ←</a>
		</div>

		<div class="sa-guides-rail">
			<?php foreach ( $sa_guides as $sa_gitem ) : ?>
				<article class="sa-guide-card sa-reveal">
					<a class="sa-guide-card__link" href="<?php echo esc_url( $sa_gitem['url'] ); ?>">
						<?php if ( '' !== $sa_gitem['cover'] ) : ?>
							<span class="sa-guide-card__media">
								<img
									src="<?php echo esc_url( $sa_gitem['cover'] ); ?>"
									alt="<?php echo esc_attr( $sa_gitem['title'] ); ?>"
									width="640"
									height="400"
									loading="lazy"
									decoding="async"
								>
							</span>
						<?php endif; ?>
						<span class="sa-guide-card__body">
							<span class="sa-guide-card__top">
								<span class="sa-guide-card__badge"><?php echo esc_html( $sa_gitem['label'] ); ?></span>
								<?php if ( ! empty( $sa_gitem['minutes'] ) ) : ?>
									<span class="sa-guide-card__time"><?php echo esc_html( sa_2026_num( $sa_gitem['minutes'] ) . ' دقیقه مطالعه' ); ?></span>
								<?php endif; ?>
							</span>
							<strong class="sa-guide-card__title"><?php echo esc_html( $sa_gitem['title'] ); ?></strong>
							<?php if ( '' !== $sa_gitem['excerpt'] ) : ?>
								<span class="sa-guide-card__desc"><?php echo esc_html( $sa_gitem['excerpt'] ); ?></span>
							<?php endif; ?>
						</span>
					</a>
				</article>
			<?php endforeach; ?>
		</div>
	</section>
	<?php endif; ?>

	<section id="latest-section" aria-labelledby="latest-heading" class="space-y-5 scroll-mt-24">
		<div class="flex flex-col md:flex-row md:items-end justify-between gap-3">
			<div>
				<span class="text-xs font-bold text-ochreDark uppercase tracking-wider">تازه‌ترین‌ها</span>
				<h2 id="latest-heading" class="text-2xl sm:text-3xl font-extrabold text-ink mt-1">مقالات اخیر دانشنامه</h2>
			</div>
		</div>

		<?php if ( $sa_recent ) : ?>
			<?php
			$sa_tone_cycle = array( 'sa-recent--sky', 'sa-recent--rose', 'sa-recent--mint', 'sa-recent--amber' );
			?>
			<ul class="sa-recent" role="list">
				<?php foreach ( array_values( $sa_recent ) as $sa_i => $sa_post ) : ?>
					<?php
					$sa_kind = '';
					if ( function_exists( 'sa_type_badge' ) ) {
						$sa_kind = trim( wp_strip_all_tags( (string) sa_type_badge( get_post_type( $sa_post ) ) ) );
					}
					if ( '' === $sa_kind ) {
						$sa_type_object = get_post_type_object( get_post_type( $sa_post ) );
						$sa_kind        = $sa_type_object ? $sa_type_object->labels->singular_name : 'مقاله';
					}
					$sa_tone = $sa_tone_cycle[ $sa_i % count( $sa_tone_cycle ) ];
					?>
					<li class="sa-recent__item <?php echo esc_attr( $sa_tone ); ?>">
						<a class="sa-recent__link" href="<?php echo esc_url( get_permalink( $sa_post ) ); ?>">
							<span class="sa-recent__kind"><?php echo esc_html( $sa_kind ); ?></span>
							<span class="sa-recent__title"><?php echo esc_html( get_the_title( $sa_post ) ); ?></span>
							<span class="sa-recent__go" aria-hidden="true">←</span>
						</a>
					</li>
				<?php endforeach; ?>
			</ul>

			<div class="flex flex-wrap items-center justify-end gap-2.5 pt-1">
				<a href="<?php echo esc_url( $sa_archive_c ); ?>" class="sa-view-all">
					<span>دیدن همهٔ مقالات</span>
					<span aria-hidden="true">←</span>
				</a>
				<a href="<?php echo esc_url( $sa_archive_a ); ?>" class="sa-view-all sa-view-all--ghost">
					<span>همهٔ دیدنی‌ها</span>
					<span aria-hidden="true">←</span>
				</a>
				<a href="<?php echo esc_url( $sa_guide ); ?>" class="sa-view-all sa-view-all--ghost">
					<span>همهٔ راهنماهای سفر</span>
					<span aria-hidden="true">←</span>
				</a>
			</div>
		<?php else : ?>
			<p class="text-sm text-muted bg-surface border border-line rounded-2xl p-5">هنوز مطلبی منتشر نشده است.</p>
		<?php endif; ?>
	</section>

	<section id="about-section" aria-labelledby="about-heading" class="bg-surface rounded-3xl border border-line p-6 sm:p-8 lg:p-10 shadow-card space-y-6 scroll-mt-24">
		<div class="max-w-3xl space-y-3">
			<span class="text-xs font-bold text-ochreDark uppercase tracking-wider">درباره دانشنامه</span>
			<h2 id="about-heading" class="text-2xl sm:text-3xl font-extrabold text-ink">سرزمین آریان؛ دانشنامه سفر و شناخت ایران</h2>
			<p class="text-sm sm:text-base text-muted leading-relaxed">
				هدف ما ساختن مرجعی روشن و کاربردی است: داده‌های جغرافیایی دقیق، شناسنامهٔ هر مکان، اقلیم فصلی و تجربه‌های واقعی مسافرها — بدون ادعای تأییدنشده و بدون داده‌های کهنه به‌عنوان آمار امروز.
			</p>
		</div>

		<div class="grid grid-cols-1 md:grid-cols-3 gap-5">
			<div class="bg-canvas rounded-2xl border border-line p-5 space-y-2">
				<h3 class="text-base font-extrabold text-ink">داده‌محور و مستند</h3>
				<p class="text-xs text-slate-600 leading-relaxed">هر عدد با منبع و سال مشخص ثبت می‌شود؛ جمعیت و مساحت با ذکر مبنای سرشماری رسمی می‌آید.</p>
			</div>
			<div class="bg-canvas rounded-2xl border border-line p-5 space-y-2">
				<h3 class="text-base font-extrabold text-ink">تجربهٔ میدانی سفر</h3>
				<p class="text-xs text-slate-600 leading-relaxed">وضعیت جاده، دسترسی، اقامت، بیمارستان و نکته‌های کاربردی که مسافر پیش از حرکت نیاز دارد.</p>
			</div>
			<div class="bg-canvas rounded-2xl border border-line p-5 space-y-2">
				<h3 class="text-base font-extrabold text-ink">مشارکت مردمی</h3>
				<p class="text-xs text-slate-600 leading-relaxed">
					تجربه‌تان را در بخش «شهر من» ثبت کنید؛ پس از بررسی تحریریه به پروندهٔ همان شهر افزوده می‌شود.
					<button type="button" data-sa-contrib-go="<?php echo esc_url( $sa_contrib ); ?>" class="font-bold text-petrol hover:underline block pt-1 bg-transparent border-0 p-0 cursor-pointer">ثبت تجربه ←</button>
				</p>
			</div>
		</div>
	</section>

</main>

<script type="application/json" id="sa-search-index"><?php echo wp_json_encode( $sa_index, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES ); ?></script>

<?php
get_footer();

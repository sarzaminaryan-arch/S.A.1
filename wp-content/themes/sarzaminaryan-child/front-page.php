<?php
/**
 * Front page — 2026 design refresh (petrol / ochre palette).
 *
 * Approved mockup: hero with instant search → one combined petrol card (site
 * telemetry + the cyber dashboard entry point) → four exploration pillars →
 * featured provinces → latest updates → about the encyclopedia. The previous
 * landing template is no longer used.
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
$sa_provinces = sa_2026_provinces( 8 );
/*
 * v2.31.0 (دستور مالک): «محبوب‌ترین گنجینه‌های دیدنی ایران» جای «استان‌های شاخص»
 * را می‌گیرد (پنج مورد)، و «مقالات اخیر» ده تیتر بدون تصویر است.
 * ترتیب «محبوبیت» از فهرست تحریریهٔ data/attractions.php می‌آید — سایت ابزار
 * آماری ندارد و ساختنِ عدد بازدید ممنوع است (قاعدهٔ «دادهٔ نساخته»).
 */
$sa_popular   = function_exists( 'sa_home_popular_treasures' ) ? sa_home_popular_treasures( 5 ) : array();
$sa_recent    = function_exists( 'sa_home_recent_articles' ) ? sa_home_recent_articles( 10 ) : array();
$sa_archive_p = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'province' ) : home_url( '/provinces/' );
$sa_archive_c = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'city' ) : home_url( '/cities/' );
$sa_archive_a = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'attraction' ) : home_url( '/attractions/' );
$sa_guide     = function_exists( 'sa_2026_guide_url' ) ? sa_2026_guide_url() : home_url( '/travel-guide/' );
$sa_contrib   = sa_2026_contrib_url();

/*
 * Owner 2026-11-22: «داشبورد جامع گردشگری ایران» (the cyber dashboard) used to be
 * reachable from the previous landing page; the 2026 front page dropped it. The
 * dedicated page still ships (template-dashboard.php, self-healed on upgrade), so
 * the home page links to it again — only when the page really exists and is
 * published, never to a guessed URL.
 */
$sa_dash = function_exists( 'sa_dashboard_page_url' ) ? sa_dashboard_page_url() : '';
/*
 * v2.34.0 (دستور مالک): ورودیِ مستقیم و پیش‌نمایش‌دارِ «ترین‌های سرزمین آریان»
 * در صفحهٔ اول، بالای داشبورد. نشانی از خودِ برگه می‌آید، نه حدس؛ اگر برگه
 * منتشر نشده باشد، کادر ساخته نمی‌شود.
 */
$sa_tarin = function_exists( 'sa_tarin_ha_page_url' ) ? sa_tarin_ha_page_url() : '';
$sa_tarin_preview = function_exists( 'sa_tarin_ha_home_preview' ) ? sa_tarin_ha_home_preview( 3 ) : array();
$sa_dash_provinces = function_exists( 'sa_2026_count' ) ? (int) sa_2026_count( 'province' ) : 0;
$sa_dash_counties  = function_exists( 'sa_counties' ) ? count( (array) sa_counties() ) : 0;

/* Instant-search index: provinces, counties and the newest attractions. */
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
foreach ( get_posts(
	array(
		'post_type'      => 'attraction',
		'post_status'    => 'publish',
		'posts_per_page' => 80,
		'no_found_rows'  => true,
	)
) as $sa_att ) {
	$sa_index[] = array(
		'title' => get_the_title( $sa_att ),
		'url'   => (string) get_permalink( $sa_att ),
		'kind'  => 'گنجینه دیدنی‌ها',
	);
}
?>

<main id="primary" class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-10 space-y-14" tabindex="-1">

	<section aria-labelledby="hero-heading" class="w-full">
		<div class="w-full bg-surface rounded-3xl border border-line p-6 sm:p-8 lg:p-10 shadow-card flex flex-col justify-between space-y-6 relative">
			<div class="space-y-4">
				<div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-ochreSoft text-ochreDark text-xs font-bold border border-ochre/20">
					<span class="w-2 h-2 rounded-full bg-ochre"></span>
					<span>راهنمای هوشمند سفر و شناخت ایران</span>
				</div>

				<h1 id="hero-heading" class="text-3xl sm:text-4xl lg:text-5xl font-extrabold text-ink tracking-tight leading-[1.2]">
					دانشنامه سفر و شناخت ایران زمین
				</h1>

				<p class="text-muted text-sm sm:text-base leading-relaxed max-w-2xl">
					در <strong class="text-ink font-bold">سرزمین آریان</strong>، هر استان، شهرستان و دیدنی با داده‌های دقیق جغرافیایی، اقلیم فصلی، رتبه‌بندی مقصدها و روایت میدانی مسافرها کنار هم آمده تا سفری آگاهانه و ماندگار بسازید.
				</p>
			</div>

			<div class="space-y-3.5 relative">
				<form role="search" method="get" action="<?php echo esc_url( home_url( '/' ) ); ?>" class="relative" data-sa-search-form>
					<label for="hero-search-input" class="sr-only">جست‌وجوی استان، شهرستان، دیدنی یا راهنمای سفر</label>
					<div class="flex flex-col sm:flex-row items-stretch sm:items-center gap-2 bg-canvas p-2 rounded-2xl border border-line focus-within:border-petrol focus-within:ring-4 focus-within:ring-petrol/10 transition-all">
						<span class="relative flex-1 flex items-center">
							<svg class="w-5 h-5 text-petrol mr-3 shrink-0 pointer-events-none" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-4.35-4.35M17 10.5a6.5 6.5 0 11-13 0 6.5 6.5 0 0113 0z"/>
							</svg>
							<input id="hero-search-input" type="search" name="s" autocomplete="off"
								placeholder="نام استان، شهرستان، دیدنی یا موضوع را بنویسید (مثلاً: تبریز، شیراز، کاشان، کویر...)"
								class="w-full bg-transparent px-3 py-2.5 text-sm sm:text-base text-ink placeholder:text-muted/80 focus:outline-none"
								data-sa-search-input>
						</span>
						<button type="submit" class="px-5 py-3 rounded-xl bg-petrol hover:bg-petrolDark text-white text-sm font-bold transition-colors shrink-0 shadow-xs">
							جست‌وجو در دانشنامه
						</button>
					</div>
				</form>

		</div>

	</section>

	<?php if ( '' !== $sa_tarin ) : ?>
	<section id="tarin-section" aria-labelledby="tarin-heading" class="scroll-mt-24">
		<?php /* کارت به‌صورت بلوک معتبر است؛ کل کارت با پیوند «کشیده‌شده» کلیک‌پذیر می‌شود. */ ?>
		<div class="sa-tarin-hero">
			<span class="sa-tarin-hero__glyph" aria-hidden="true">
				<svg viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="3.2">
					<circle cx="50" cy="50" r="33"/>
					<path d="M50 31l14 10-5 17H41l-5-17z" fill="currentColor" fill-opacity=".5" stroke="none"/>
					<path d="M50 17v14M83 50H69M17 50h14M50 83V69"/>
				</svg>
			</span>

			<span class="sa-tarin-hero__label">شناسنامهٔ چهره‌ها</span>
			<h2 id="tarin-heading" class="sa-tarin-hero__title">ترین‌های سرزمین آریان</h2>
			<p class="sa-tarin-hero__lead">
				چهره‌های نامدار ایران، استان به استان و شهرستان به شهرستان. هر کارت یک شناسنامهٔ کوتاه است: زادگاهِ لینک‌شده، سال تولد، و آن یک چیزی که او را «ترین» کرد.
			</p>

			<?php if ( ! empty( $sa_tarin_preview ) ) : ?>
			<div class="sa-tarin-hero__preview" aria-hidden="true">
				<?php foreach ( $sa_tarin_preview as $sa_tp ) : ?>
				<span class="sa-tarin-mini sa-tarin-mini--<?php echo esc_attr( $sa_tp['theme'] ); ?>">
					<span class="sa-tarin-mini__name"><?php echo esc_html( $sa_tp['name'] ); ?></span>
					<span class="sa-tarin-mini__city"><?php echo esc_html( $sa_tp['city'] ); ?></span>
				</span>
				<?php endforeach; ?>
			</div>
			<?php endif; ?>

			<ul class="sa-tarin-hero__meta">
				<li><?php echo esc_html( function_exists( 'sa_tarin_ha_fa_num' ) ? sa_tarin_ha_fa_num( (string) ( function_exists( 'sa_tarin_ha_total' ) ? sa_tarin_ha_total() : 0 ) ) : '۰' ); ?> چهره</li>
				<li>گروه‌بندی استانی</li>
				<li>کارت شناسنامه</li>
			</ul>

			<a class="sa-tarin-hero__cta sa-tarin-hero__link" href="<?php echo esc_url( $sa_tarin ); ?>">
				ورود به «ترین‌ها»
				<span aria-hidden="true">←</span>
			</a>
		</div>
	</section>
	<?php endif; ?>

	<section id="dashboard-section" aria-labelledby="dashboard-heading" class="scroll-mt-24">
		<div class="sa-dashcard bg-petrol text-white rounded-3xl p-6 sm:p-8 lg:p-10 shadow-floating relative overflow-hidden grid-pattern">
			<div class="absolute -left-20 -bottom-24 w-64 h-64 rounded-full bg-white/5 blur-2xl pointer-events-none"></div>

			<div class="relative z-10 space-y-6">
				<div class="flex flex-wrap items-center justify-between gap-2 border-b border-white/15 pb-4">
					<div class="flex flex-wrap items-center gap-2">
						<span class="font-mono text-[11px] sm:text-xs text-amber-200 tracking-wide bg-white/10 px-3 py-1 rounded-lg">SYS.GEO.IRAN // CYBER DASHBOARD</span>
						<span class="text-[11px] font-bold text-white bg-ochre px-2.5 py-1 rounded-lg">شاخص جامع</span>
						<span class="text-[11px] font-semibold text-white/85 bg-white/10 px-2.5 py-1 rounded-lg">نقشهٔ تعاملی دومرحله‌ای</span>
					</div>
					<span class="text-[11px] text-white/75">تله‌متری داده‌ها: برخط</span>
				</div>

				<div class="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 items-start">
					<div class="lg:col-span-7 space-y-3">
						<span class="text-xs font-semibold text-amber-200 block">نبض داده‌های ایران‌شناسی در سرزمین آریان</span>
						<h2 id="dashboard-heading" class="text-2xl sm:text-3xl font-extrabold leading-snug">داشبورد جامع گردشگری ایران</h2>
						<p class="text-sm text-white/80 leading-relaxed">
							نقشهٔ جامع مقاصد، رتبه‌بندی و تجربه‌های میدانی در یک نگاه: همهٔ استان‌ها و شهرستان‌ها با شناسنامهٔ یکپارچه، اقلیم چهارفصل و پیوند مستقیم به دیدنی‌های شاخص. روی نقشه استان را انتخاب کنید تا شناسنامهٔ کامل و نمودارهایش باز شود، سپس با یک دکمه به نقشهٔ شهرستان‌های همان استان بروید.
						</p>
						<ul class="flex flex-wrap items-center gap-2 text-[11px] text-white/85 list-none m-0 p-0">
							<li class="bg-white/10 border border-white/15 rounded-lg px-2.5 py-1">مرحلهٔ ۱: نقشهٔ ایران ← شناسنامهٔ استان</li>
							<li class="bg-white/10 border border-white/15 rounded-lg px-2.5 py-1">مرحلهٔ ۲: نقشهٔ شهرستان‌ها ← شناسنامهٔ شهرستان</li>
						</ul>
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
							<a href="<?php echo esc_url( $sa_dash ); ?>"
								class="flex items-center justify-center gap-2 w-full px-4 py-3 rounded-xl bg-ochre hover:bg-ochreDark text-white text-sm font-bold transition-colors">
								<span>ورود به داشبورد تعاملی</span>
								<span aria-hidden="true">←</span>
							</a>
						<?php endif; ?>
						<a href="<?php echo esc_url( $sa_archive_p ); ?>" class="block text-center text-xs font-semibold text-white/85 hover:text-white hover:underline">
							یا کاوش در فهرست استان‌ها
						</a>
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
		/*
		 * v2.32.0 (دستور مالک): چهار کادر جمع‌وجور و مینیمال، هر کدام یک رنگ
		 * پاستیلی از پالت، به بلندیِ نیمهٔ کادرهای قبلی، و کلِ کادر یک لینک است.
		 * توضیحاتِ ضروریِ هر مسیر از خودِ کادر بیرون آمد و در کادرِ یادداشتِ
		 * زیرِ «معماری دانشنامه» آمده تا کادرها تمیز بمانند.
		 */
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

	<section id="spotlight-section" aria-labelledby="spotlight-heading" class="space-y-6 scroll-mt-24">
		<div class="flex flex-col md:flex-row md:items-end justify-between gap-3">
			<div>
				<span class="text-xs font-bold text-ochreDark uppercase tracking-wider">منتخب‌های دانشنامه</span>
				<h2 id="spotlight-heading" class="text-2xl sm:text-3xl font-extrabold text-ink mt-1">محبوب‌ترین گنجینه‌های دیدنی ایران</h2>
				<p class="text-sm text-muted mt-1">پنج دیدنیِ شاخص برای شروع؛ از میراث جهانی تا طبیعتِ خالص.</p>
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

	<section id="latest-section" aria-labelledby="latest-heading" class="space-y-5 scroll-mt-24">
		<div class="flex flex-col md:flex-row md:items-end justify-between gap-3">
			<div>
				<span class="text-xs font-bold text-ochreDark uppercase tracking-wider">تازه‌ترین‌ها</span>
				<h2 id="latest-heading" class="text-2xl sm:text-3xl font-extrabold text-ink mt-1">مقالات اخیر دانشنامه</h2>
				<p class="text-sm text-muted mt-1">ده مقالهٔ آخر در کادرهای هم‌اندازه، به‌ترتیب آخرین به‌روزرسانی؛ دستهٔ هر مقاله با قرمز در گوشهٔ کادر.</p>
			</div>
		</div>

		<?php if ( $sa_recent ) : ?>
			<?php
			/*
			 * v2.32.0 (دستور مالک): ده کادر هم‌اندازه در یک شبکهٔ مرتب — تیتر کوتاه یا
			 * دوسطری، کادر یکسان می‌ماند (گرید کشیده + عنوان با ارتفاع ثابت و
			 * line-clamp). زمینهٔ پاستیلیِ شفاف، سایهٔ عمیق، و به‌جای تاریخ، دستهٔ
			 * مقاله با قرمزِ پالت در گوشهٔ کادر نوشته می‌شود.
			 */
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

			<div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pt-1">
				<p class="text-[11px] text-muted m-0">ترتیب: تازه‌ترین به‌روزرسانی اول (بالاترین تاریخ در فهرست).</p>
				<a href="<?php echo esc_url( $sa_archive_a ); ?>" class="sa-view-all">
					<span>دیدن همهٔ مقالات</span>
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
				<h3 class="text-base font-extrabold text-ink">داده‌محور</h3>
				<p class="text-xs text-slate-600 leading-relaxed">هر عدد با منبع و سال مشخص؛ جمعیت و مساحت تقریبی و با ذکر مبنا.</p>
			</div>
			<div class="bg-canvas rounded-2xl border border-line p-5 space-y-2">
				<h3 class="text-base font-extrabold text-ink">تجربهٔ میدانی</h3>
				<p class="text-xs text-slate-600 leading-relaxed">وضعیت جاده، پارکینگ، آنتن و نکات واقعی که مسافرها گزارش کرده‌اند.</p>
			</div>
			<div class="bg-canvas rounded-2xl border border-line p-5 space-y-2">
				<h3 class="text-base font-extrabold text-ink">مشارکت مردمی</h3>
				<p class="text-xs text-slate-600 leading-relaxed">
					تجربه‌تان را در بخش «شهر من» ثبت کنید؛ پس از بررسی تحریریه منتشر می‌شود.
					<a href="<?php echo esc_url( $sa_contrib ); ?>" class="font-bold text-petrol hover:underline block pt-1">ثبت تجربه ←</a>
				</p>
			</div>
		</div>
	</section>

</main>

<script type="application/json" id="sa-search-index"><?php echo wp_json_encode( $sa_index, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES ); ?></script>

<?php
get_footer();

<?php
/**
 * Front page — Material Design 3، مینیمال (v2.48.0).
 *
 * تصمیم مالک (۲۴ آذر ۱۴۰۵): صفحهٔ نخست از صفر، فقط طبق استاندارد گوگل؛ رنگ‌ها و شکل‌های
 * قبلی بی‌اعتبارند. اصول:
 *  - LCP متنی: هیچ تصویری بالای تا نیست؛ تیتر display-small اولین نقاشی بزرگ است.
 *  - یک برگهٔ کوچک اختصاصی (assets/css/home-m3.css) به‌صورت inline روی m3.css می‌نشیند؛
 *    هیچ درخواست CSS تازه، هیچ `!important`، همهٔ رنگ/شکل/فاصله از توکن‌های md.sys.
 *  - شبکه‌ها از `--md-sys-layout-cards` (Compact ۱ / Medium ۲ / Expanded ۳ / Large ۴).
 *  - تصاویر فقط در کارت‌های پایین‌تر: lazy، ابعاد صریح، aspect-ratio رزروشده (CLS صفر).
 *  - ساختار معنایی: یک h1، بخش‌ها با aria-labelledby، فهرست‌ها واقعی، جست‌وجو با role=search.
 *
 * بخش‌ها: ۱) هیرو + جست‌وجو + ۴ آمار  ۲) چهار مسیر کاوش  ۳) گنجینه‌های محبوب
 *         ۴) استان‌ها بر پایهٔ پهنه  ۵) راهنماهای سفر  ۶) به‌روزرسانی‌های اخیر  ۷) دربارهٔ ما + مشارکت
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

// کلید ایمنی: با خاموش‌بودن طراحی ۲۰۲۶، قالب قدیمی رندر می‌شود.
if ( function_exists( 'sa_2026_render_legacy' ) && sa_2026_render_legacy( 'front-page' ) ) {
	return;
}

get_header();

$sa_stats = function_exists( 'sa_2026_site_stats' ) ? sa_2026_site_stats() : array();
if ( function_exists( 'sa_live_totals' ) ) {
	$sa_totals = sa_live_totals();
	if ( is_array( $sa_totals ) ) {
		$sa_stats = $sa_totals;
	}
}

$sa_provinces = function_exists( 'sa_2026_provinces' ) ? sa_2026_provinces( 0 ) : array();
$sa_regions   = function_exists( 'sa_home_province_regions' ) ? sa_home_province_regions() : array();
$sa_popular   = function_exists( 'sa_home_popular_treasures' ) ? sa_home_popular_treasures( 6 ) : array();
$sa_guides    = function_exists( 'sa_home_featured_guides' ) ? sa_home_featured_guides( 4 ) : array();
$sa_recent    = function_exists( 'sa_home_recent_articles' ) ? sa_home_recent_articles( 8 ) : array();

$sa_archive_p = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'province' ) : home_url( '/province/' );
$sa_archive_c = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'city' ) : home_url( '/city/' );
$sa_archive_a = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'attraction' ) : home_url( '/attraction/' );
$sa_guide     = function_exists( 'sa_2026_guide_url' ) ? sa_2026_guide_url() : home_url( '/travel-guide/' );
$sa_contrib   = function_exists( 'sa_2026_contrib_url' ) ? sa_2026_contrib_url() : '';
$sa_dash      = function_exists( 'sa_dashboard_nav_url' ) ? sa_dashboard_nav_url() : ( function_exists( 'sa_dashboard_page_url' ) ? sa_dashboard_page_url() : '' );
$sa_tarin     = function_exists( 'sa_tarin_ha_page_url' ) ? sa_tarin_ha_page_url() : '';

/* نمایهٔ جست‌وجوی آنی: استان‌ها، شهرستان‌های منتشرشده، دیدنی‌ها و راهنماها (JSON، نه HTML). */
$sa_index = array();
foreach ( $sa_provinces as $sa_row ) {
	$sa_index[] = array( 'title' => $sa_row['title'], 'url' => $sa_row['url'], 'kind' => 'استان‌ها' );
}
if ( function_exists( 'sa_counties' ) ) {
	foreach ( sa_counties() as $sa_row ) {
		$sa_county_url = function_exists( 'sa_county_permalink' ) ? sa_county_permalink( $sa_row['slug'] ) : '';
		if ( $sa_county_url ) {
			$sa_index[] = array( 'title' => 'شهرستان ' . $sa_row['name'], 'url' => $sa_county_url, 'kind' => 'شهرستان‌ها' );
		}
	}
}
foreach ( (array) get_posts( array( 'post_type' => 'attraction', 'post_status' => 'publish', 'posts_per_page' => 96, 'no_found_rows' => true ) ) as $sa_att ) {
	$sa_index[] = array( 'title' => get_the_title( $sa_att ), 'url' => (string) get_permalink( $sa_att ), 'kind' => 'دیدنی‌ها' );
}
if ( function_exists( 'sa_guide_types' ) ) {
	foreach ( (array) get_posts( array( 'post_type' => sa_guide_types(), 'post_status' => 'publish', 'posts_per_page' => 68, 'no_found_rows' => true ) ) as $sa_gd ) {
		$sa_index[] = array( 'title' => get_the_title( $sa_gd ), 'url' => (string) get_permalink( $sa_gd ), 'kind' => 'راهنمای سفر' );
	}
}

$sa_paths = array(
	array( 'title' => 'استان‌های ایران', 'desc' => '۳۱ استان با شناسنامه، اقلیم و مسیرهای پیشنهادی', 'url' => $sa_archive_p, 'icon' => 'M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z' ),
	array( 'title' => 'شهرستان‌ها', 'desc' => 'صفحهٔ اختصاصی هر شهرستان: دسترسی، فصل سفر، نکات محلی', 'url' => $sa_archive_c, 'icon' => 'M3 21V8l9-5 9 5v13h-6v-6H9v6H3z' ),
	array( 'title' => 'دیدنی‌ها', 'desc' => 'گنجینه‌های طبیعی و تاریخی با مختصات و راه دسترسی', 'url' => $sa_archive_a, 'icon' => 'M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7L12 3z' ),
	array( 'title' => 'راهنماهای سفر', 'desc' => 'کمپینگ، ایمنی و مهارت‌های طبیعت‌گردی، گام‌به‌گام', 'url' => $sa_guide, 'icon' => 'M4 5h7a3 3 0 0 1 3 3v12a2 2 0 0 0-2-2H4V5zm16 0h-7a3 3 0 0 0-3 3v12a2 2 0 0 1 2-2h8V5z' ),
);
?>

<main id="primary" class="sa-home-m3" tabindex="-1">

	<section class="sa-home-m3__hero" aria-labelledby="hero-heading">
		<p class="sa-home-m3__eyebrow">دانشنامهٔ سفر و شناخت ایران‌زمین</p>
		<h1 id="hero-heading" class="sa-home-m3__title">ایران را استان‌به‌استان، شهرستان‌به‌شهرستان بشناسید</h1>
		<p class="sa-home-m3__lead">راهنمای مستند و بی‌طرف برای سفر در ایران: شناسنامهٔ هر استان و شهرستان، دیدنی‌ها با مختصات، و آموزش‌های عملی کمپینگ و ایمنی.</p>

		<form role="search" method="get" action="<?php echo esc_url( home_url( '/' ) ); ?>" class="sa-home-m3__search" data-sa-search-form>
			<label for="hero-search-input" class="screen-reader-text">جست‌وجوی استان، شهرستان، دیدنی یا راهنمای سفر</label>
			<svg class="sa-home-m3__search-icon" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M15.5 14h-.8l-.3-.3A6.5 6.5 0 1 0 14 15.5l.3.3v.8l5 5 1.5-1.5-5-5zm-6 0a4.5 4.5 0 1 1 0-9 4.5 4.5 0 0 1 0 9z"/></svg>
			<input id="hero-search-input" type="search" name="s" autocomplete="off" enterkeyhint="search" placeholder="جست‌وجو در ایران" data-sa-search-input>
			<button type="submit" class="sa-btn sa-home-m3__search-btn">جست‌وجو</button>
		</form>

		<?php if ( ! empty( $sa_stats ) ) : ?>
			<ul class="sa-home-m3__stats" aria-label="آمار دانشنامه">
				<?php foreach ( $sa_stats as $sa_stat ) : ?>
					<li class="sa-home-m3__stat">
						<strong><?php echo esc_html( (string) $sa_stat['value'] ); ?></strong>
						<span><?php echo esc_html( (string) $sa_stat['label'] ); ?></span>
					</li>
				<?php endforeach; ?>
			</ul>
		<?php endif; ?>
	</section>

	<section aria-labelledby="paths-heading" class="sa-home-m3__section">
		<h2 id="paths-heading" class="sa-home-m3__h2">از کجا شروع کنیم؟</h2>
		<ul class="sa-home-m3__paths" role="list">
			<?php foreach ( $sa_paths as $sa_path ) : ?>
				<li>
					<a class="sa-home-m3__path" href="<?php echo esc_url( $sa_path['url'] ); ?>">
						<span class="sa-home-m3__path-icon" aria-hidden="true"><svg viewBox="0 0 24 24" width="24" height="24" focusable="false"><path fill="currentColor" d="<?php echo esc_attr( $sa_path['icon'] ); ?>"/></svg></span>
						<span class="sa-home-m3__path-text">
							<span class="sa-home-m3__path-title"><?php echo esc_html( $sa_path['title'] ); ?></span>
							<span class="sa-home-m3__path-desc"><?php echo esc_html( $sa_path['desc'] ); ?></span>
						</span>
						<svg class="sa-home-m3__path-arrow" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M15.4 12 9 5.6 7.6 7l5 5-5 5L9 18.4z"/></svg>
					</a>
				</li>
			<?php endforeach; ?>
		</ul>
		<?php if ( $sa_dash || $sa_tarin ) : ?>
			<p class="sa-home-m3__links">
				<?php if ( $sa_dash ) : ?><a class="sa-chip" href="<?php echo esc_url( $sa_dash ); ?>">نقشهٔ تعاملی ایران</a><?php endif; ?>
				<?php if ( $sa_tarin ) : ?><a class="sa-chip" href="<?php echo esc_url( $sa_tarin ); ?>">ترین‌های ایران</a><?php endif; ?>
			</p>
		<?php endif; ?>
	</section>

	<?php if ( ! empty( $sa_popular ) ) : ?>
		<section aria-labelledby="popular-heading" class="sa-home-m3__section">
			<div class="sa-home-m3__head">
				<h2 id="popular-heading" class="sa-home-m3__h2">گنجینه‌های محبوب</h2>
				<a class="sa-section__more" href="<?php echo esc_url( $sa_archive_a ); ?>">همهٔ دیدنی‌ها</a>
			</div>
			<ul class="sa-home-m3__cards" role="list">
				<?php foreach ( $sa_popular as $sa_item ) : ?>
					<li class="sa-card sa-home-m3__card">
						<a class="sa-home-m3__card-link" href="<?php echo esc_url( $sa_item['url'] ); ?>">
							<span class="sa-card__media">
								<?php if ( ! empty( $sa_item['cover'] ) ) : ?>
									<img src="<?php echo esc_url( $sa_item['cover'] ); ?>" alt="" width="640" height="360" loading="lazy" decoding="async">
								<?php endif; ?>
							</span>
							<span class="sa-home-m3__card-body">
								<?php if ( ! empty( $sa_item['badge'] ) ) : ?><span class="sa-card__meta"><?php echo esc_html( $sa_item['badge'] ); ?></span><?php endif; ?>
								<span class="sa-card__title"><?php echo esc_html( $sa_item['title'] ); ?></span>
								<?php if ( ! empty( $sa_item['county'] ) ) : ?><span class="sa-home-m3__card-sub"><?php echo esc_html( $sa_item['county'] ); ?></span><?php endif; ?>
							</span>
						</a>
					</li>
				<?php endforeach; ?>
			</ul>
		</section>
	<?php endif; ?>

	<?php if ( ! empty( $sa_regions ) ) : ?>
		<section aria-labelledby="regions-heading" class="sa-home-m3__section">
			<div class="sa-home-m3__head">
				<h2 id="regions-heading" class="sa-home-m3__h2">۳۱ استان بر پایهٔ پهنهٔ جغرافیایی</h2>
				<a class="sa-section__more" href="<?php echo esc_url( $sa_archive_p ); ?>">فهرست استان‌ها</a>
			</div>
			<div class="sa-home-m3__regions">
				<?php foreach ( $sa_regions as $sa_region ) : ?>
					<div class="sa-home-m3__region">
						<h3 class="sa-home-m3__h3"><?php echo esc_html( $sa_region['title'] ); ?></h3>
						<?php if ( ! empty( $sa_region['subtitle'] ) ) : ?><p class="sa-home-m3__muted"><?php echo esc_html( $sa_region['subtitle'] ); ?></p><?php endif; ?>
						<ul class="sa-home-m3__chips" role="list">
							<?php foreach ( $sa_region['items'] as $sa_prov ) : ?>
								<li><a class="sa-chip" href="<?php echo esc_url( $sa_prov['url'] ); ?>"><?php echo esc_html( $sa_prov['name'] ); ?></a></li>
							<?php endforeach; ?>
						</ul>
					</div>
				<?php endforeach; ?>
			</div>
		</section>
	<?php endif; ?>

	<?php if ( ! empty( $sa_guides ) ) : ?>
		<section aria-labelledby="guides-heading" class="sa-home-m3__section">
			<div class="sa-home-m3__head">
				<h2 id="guides-heading" class="sa-home-m3__h2">راهنماهای سفر و کمپینگ</h2>
				<a class="sa-section__more" href="<?php echo esc_url( $sa_guide ); ?>">همهٔ راهنماها</a>
			</div>
			<ul class="sa-home-m3__cards" role="list">
				<?php foreach ( $sa_guides as $sa_item ) : ?>
					<li class="sa-card sa-home-m3__card">
						<a class="sa-home-m3__card-link" href="<?php echo esc_url( $sa_item['url'] ); ?>">
							<span class="sa-card__media">
								<?php if ( ! empty( $sa_item['cover'] ) ) : ?>
									<img src="<?php echo esc_url( $sa_item['cover'] ); ?>" alt="" width="640" height="360" loading="lazy" decoding="async">
								<?php endif; ?>
							</span>
							<span class="sa-home-m3__card-body">
								<span class="sa-card__meta"><?php echo esc_html( $sa_item['label'] ); ?><?php if ( ! empty( $sa_item['minutes'] ) ) : ?> · <?php echo esc_html( function_exists( 'sa_2026_num' ) ? sa_2026_num( $sa_item['minutes'] ) : $sa_item['minutes'] ); ?> دقیقه<?php endif; ?></span>
								<span class="sa-card__title"><?php echo esc_html( $sa_item['title'] ); ?></span>
								<?php if ( ! empty( $sa_item['excerpt'] ) ) : ?><span class="sa-home-m3__card-sub"><?php echo esc_html( $sa_item['excerpt'] ); ?></span><?php endif; ?>
							</span>
						</a>
					</li>
				<?php endforeach; ?>
			</ul>
		</section>
	<?php endif; ?>

	<?php if ( ! empty( $sa_recent ) ) : ?>
		<section aria-labelledby="recent-heading" class="sa-home-m3__section">
			<h2 id="recent-heading" class="sa-home-m3__h2">به‌روزرسانی‌های اخیر</h2>
			<ul class="sa-home-m3__list" role="list">
				<?php foreach ( $sa_recent as $sa_post ) : ?>
					<?php $sa_kind = function_exists( 'sa_type_badge' ) ? trim( wp_strip_all_tags( (string) sa_type_badge( get_post_type( $sa_post ) ) ) ) : ''; ?>
					<li>
						<a class="sa-home-m3__row" href="<?php echo esc_url( get_permalink( $sa_post ) ); ?>">
							<span class="sa-home-m3__row-text">
								<span class="sa-home-m3__row-title"><?php echo esc_html( get_the_title( $sa_post ) ); ?></span>
								<?php if ( $sa_kind ) : ?><span class="sa-home-m3__muted"><?php echo esc_html( $sa_kind ); ?></span><?php endif; ?>
							</span>
						</a>
					</li>
				<?php endforeach; ?>
			</ul>
		</section>
	<?php endif; ?>

	<section aria-labelledby="about-heading" class="sa-home-m3__section sa-home-m3__about">
		<h2 id="about-heading" class="sa-home-m3__h2">دربارهٔ سرزمین آریان</h2>
		<p>سرزمین آریان یک دانشنامهٔ مستقل و بی‌طرف دربارهٔ سفر و شناخت ایران است. هر صفحه با منابع رسمی تطبیق داده می‌شود و تاریخ به‌روزرسانی آن مشخص است تا بتوانید با اطمینان برنامهٔ سفر بچینید.</p>
		<?php if ( $sa_contrib ) : ?>
			<p class="sa-home-m3__cta">
				<button type="button" class="sa-btn" data-sa-contrib-go="<?php echo esc_url( $sa_contrib ); ?>">ثبت تجربهٔ سفر شما</button>
				<span class="sa-home-m3__muted">تجربه‌های مسافران پس از بازبینی به صفحهٔ شهرستان اضافه می‌شود.</span>
			</p>
		<?php endif; ?>
	</section>

</main>

<script type="application/json" id="sa-search-index"><?php echo wp_json_encode( $sa_index, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES ); ?></script>

<?php
get_footer();

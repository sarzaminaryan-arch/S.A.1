<?php
/**
 * Front page — minimal, text-only, soft 3D (v2.49.0).
 *
 * مشخصات مالک (۲۵ آذر ۱۴۰۵): هیچ تصویری جز لوگوی هدر؛ توکن‌های --sa-* روی .sa-fp (نام sa-home در child.css اشغال است و قاب/حاشیه می‌دهد)؛
 * ردیف‌های لینک .sa-fp-row؛ صحنهٔ سه‌بعدی CSS در هیرو؛ آمار از دیتابیس با count-up؛
 * بدون بنر/خبرنامه/CTA؛ هدر و فوتر مینیمال اختصاصی (header-home.php / footer-home.php)
 * که wp_head/wp_footer را سالم نگه می‌دارند. یک h1. داده‌ها از پست‌تایپ‌های واقعی.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

if ( function_exists( 'sa_2026_render_legacy' ) && sa_2026_render_legacy( 'front-page' ) ) {
	return;
}

get_header();

$sa_td = 'sarzaminaryan-child';

/* ---- URLs from real archives / terms (never guessed when a helper exists) ---- */
$sa_url_province   = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'province' ) : (string) get_post_type_archive_link( 'province' );
$sa_url_city       = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'city' ) : (string) get_post_type_archive_link( 'city' );
$sa_url_attraction = function_exists( 'sa_archive_url' ) ? sa_archive_url( 'attraction' ) : (string) get_post_type_archive_link( 'attraction' );
$sa_url_guide      = function_exists( 'sa_2026_guide_url' ) ? sa_2026_guide_url() : (string) get_post_type_archive_link( 'guide' );
$sa_url_posts      = '';
if ( function_exists( 'sa_education_category' ) ) {
	$sa_edu = sa_education_category();
	if ( $sa_edu instanceof WP_Term ) {
		$sa_url_posts = (string) get_term_link( $sa_edu );
	}
}
if ( '' === $sa_url_posts && (int) get_option( 'page_for_posts' ) ) {
	$sa_url_posts = (string) get_permalink( (int) get_option( 'page_for_posts' ) );
}
$sa_dash     = function_exists( 'sa_dashboard_nav_url' ) ? sa_dashboard_nav_url() : ( function_exists( 'sa_dashboard_page_url' ) ? sa_dashboard_page_url() : '' );
$sa_tarin    = function_exists( 'sa_tarin_ha_page_url' ) ? sa_tarin_ha_page_url() : '';
$sa_sports   = function_exists( 'sa_topic_hub_url' ) ? (string) sa_topic_hub_url( 'sport-iran' ) : '';
$sa_rankings = ( function_exists( 'sa_rankings_enabled' ) && sa_rankings_enabled() && function_exists( 'sa_rankings_page_url' ) ) ? sa_rankings_page_url() : '';

/* ---- Stats straight from the database (wp_count_posts) ---- */
$sa_count = static function ( $type ) {
	if ( ! post_type_exists( $type ) ) {
		return 0;
	}
	$c = wp_count_posts( $type );
	return isset( $c->publish ) ? (int) $c->publish : 0;
};
$sa_guide_total = 0;
if ( function_exists( 'sa_guide_types' ) ) {
	foreach ( sa_guide_types() as $sa_gt ) {
		$sa_guide_total += $sa_count( $sa_gt );
	}
}
$sa_prov_total   = max( 31, $sa_count( 'province' ) );
$sa_county_total = function_exists( 'sa_counties' ) ? count( sa_counties() ) : $sa_count( 'city' );
$sa_stats        = array(
	array( 'n' => $sa_prov_total, 'label' => __( 'استان', $sa_td ), 'hint' => __( 'مشاهده همه', $sa_td ), 'url' => $sa_url_province ),
	array( 'n' => $sa_county_total, 'label' => __( 'شهرستان', $sa_td ), 'hint' => __( 'جست‌وجو و فهرست', $sa_td ), 'url' => $sa_url_city ),
	array( 'n' => $sa_count( 'attraction' ), 'label' => __( 'جاذبه گردشگری', $sa_td ), 'hint' => __( 'دیدنی‌های ایران', $sa_td ), 'url' => $sa_url_attraction ),
	array( 'n' => $sa_guide_total + $sa_count( 'post' ), 'label' => __( 'راهنما و مقاله', $sa_td ), 'hint' => __( 'آموزش و مسیر', $sa_td ), 'url' => $sa_url_guide ? $sa_url_guide : $sa_url_posts ),
);
$sa_fa = static function ( $n ) {
	return function_exists( 'sa_fa_digits' ) ? sa_fa_digits( (string) $n ) : (string) $n;
};

/* ---- Live preview data for Hero (real LFS dataset; text/SVG only, zero JS) ---- */
$sa_lfs_key  = function_exists( 'sa_rankings_lfs_indicator_key' ) ? (string) sa_rankings_lfs_indicator_key() : '';
$sa_lfs_rows = function_exists( 'sa_rankings_lfs_full' ) ? (array) sa_rankings_lfs_full() : array();
$sa_lfs_nat  = null;
if ( '' !== $sa_lfs_key && function_exists( 'sa_rankings_national' ) ) {
	$sa_nat_map = sa_rankings_national();
	if ( isset( $sa_nat_map[ $sa_lfs_key ] ) && is_numeric( $sa_nat_map[ $sa_lfs_key ] ) ) {
		$sa_lfs_nat = (float) $sa_nat_map[ $sa_lfs_key ];
	}
}
$sa_fp_lfs_period = function_exists( 'sa_rankings_lfs_period_label' ) ? (string) sa_rankings_lfs_period_label() : '';

/* ---- Content ---- */
$sa_paths = array(
	array(
		'title' => __( 'استان‌های ایران', $sa_td ),
		'sub'   => __( '۳۱ استان با شناسنامه، اقلیم و مسیرها', $sa_td ),
		'url'   => $sa_url_province,
		'icon'  => '<path d="M4 6l5-2 6 2 5-2v14l-5 2-6-2-5 2Z"/><path d="M9 4v14M15 6v14"/>',
	),
	array(
		'title' => __( 'شهرستان‌ها', $sa_td ),
		'sub'   => __( 'صفحهٔ اختصاصی هر شهرستان', $sa_td ),
		'url'   => $sa_url_city,
		'icon'  => '<circle cx="12" cy="10" r="3"/><path d="M12 2a8 8 0 0 0-8 8c0 5.5 8 12 8 12s8-6.5 8-12a8 8 0 0 0-8-8Z"/>',
	),
	array(
		'title' => __( 'جاذبه‌های گردشگری', $sa_td ),
		'sub'   => __( 'دیدنی‌ها با مختصات و راه دسترسی', $sa_td ),
		'url'   => $sa_url_attraction,
		'icon'  => '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5 5-2Z"/>',
	),
	array(
		'title' => __( 'آموزش و مهارت در طبیعت', $sa_td ),
		'sub'   => __( 'کمپینگ، ایمنی و راهنمای سفر', $sa_td ),
		'url'   => $sa_url_guide,
		'icon'  => '<path d="M4 19a2 2 0 0 1 2-2h14"/><path d="M6 17V5a2 2 0 0 1 2-2h12v18H6a2 2 0 0 1-2-2Z"/>',
	),
);
$sa_popular = function_exists( 'sa_home_popular_treasures' ) ? sa_home_popular_treasures( 6 ) : array();
$sa_regions = function_exists( 'sa_home_province_regions' ) ? sa_home_province_regions() : array();
$sa_recent  = function_exists( 'sa_home_recent_articles' ) ? sa_home_recent_articles( 6 ) : array();

$sa_read_minutes = static function ( $post ) {
	$text = wp_strip_all_tags( (string) get_post_field( 'post_content', $post ) );
	$words = preg_match_all( '/\S+/u', $text );
	return max( 1, (int) ceil( $words / 200 ) );
};

/* ---- Instant-search index (JSON; consumed by assets/js/sa-2026.js) ---- */
$sa_index = array();
if ( function_exists( 'sa_2026_provinces' ) ) {
	foreach ( sa_2026_provinces( 0 ) as $sa_row ) {
		$sa_index[] = array( 'title' => $sa_row['title'], 'url' => $sa_row['url'], 'kind' => __( 'استان‌ها', $sa_td ) );
	}
}
if ( function_exists( 'sa_counties' ) && function_exists( 'sa_county_permalink' ) ) {
	foreach ( sa_counties() as $sa_row ) {
		$sa_u = sa_county_permalink( $sa_row['slug'] );
		if ( $sa_u ) {
			$sa_index[] = array( 'title' => __( 'شهرستان', $sa_td ) . ' ' . $sa_row['name'], 'url' => $sa_u, 'kind' => __( 'شهرستان‌ها', $sa_td ) );
		}
	}
}
foreach ( (array) get_posts( array( 'post_type' => 'attraction', 'post_status' => 'publish', 'posts_per_page' => 96, 'no_found_rows' => true ) ) as $sa_att ) {
	$sa_index[] = array( 'title' => get_the_title( $sa_att ), 'url' => (string) get_permalink( $sa_att ), 'kind' => __( 'دیدنی‌ها', $sa_td ) );
}
if ( function_exists( 'sa_guide_types' ) ) {
	foreach ( (array) get_posts( array( 'post_type' => sa_guide_types(), 'post_status' => 'publish', 'posts_per_page' => 68, 'no_found_rows' => true ) ) as $sa_gd ) {
		$sa_index[] = array( 'title' => get_the_title( $sa_gd ), 'url' => (string) get_permalink( $sa_gd ), 'kind' => __( 'راهنمای سفر', $sa_td ) );
	}
}
?>

<main id="primary" tabindex="-1" class="sa-fp">

	<?php if ( $sa_rankings ) : ?>
		<a class="sa-fp-rank-banner" href="<?php echo esc_url( $sa_rankings ); ?>">
			<span class="sa-fp-rank-banner__body">
				<span class="sa-fp-rank-banner__tag"><span class="sa-fp-rank-banner__dot" aria-hidden="true"></span><?php echo esc_html( sprintf( 'تازه · %s استان و %s شهرستان', $sa_fa( $sa_prov_total ), $sa_fa( $sa_county_total ) ) ); ?></span>
				<strong class="sa-fp-rank-banner__title"><?php esc_html_e( 'رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران', $sa_td ); ?></strong>
				<?php
				$sa_fp_rank_sub = '' !== $sa_fp_lfs_period
					? sprintf( 'مقایسهٔ جمعیت، اقتصاد، اشتغال و تحصیلات دو یا سه شهر روی نقشه و جدول (با آمار %s).', $sa_fp_lfs_period )
					: __( 'مقایسهٔ جمعیت، اقتصاد، اشتغال و تحصیلات دو یا سه شهر روی نقشه و جدول.', $sa_td );
				?>
				<span class="sa-fp-rank-banner__sub"><?php echo esc_html( $sa_fp_rank_sub ); ?></span>
			</span>
			<span class="sa-fp-rank-banner__viz" aria-hidden="true">
				<i class="sa-fp-rank-bar sa-fp-rank-bar--1"></i>
				<i class="sa-fp-rank-bar sa-fp-rank-bar--2"></i>
				<i class="sa-fp-rank-bar sa-fp-rank-bar--3"></i>
				<i class="sa-fp-rank-bar sa-fp-rank-bar--4"></i>
				<i class="sa-fp-rank-bar sa-fp-rank-bar--5"></i>
				<i class="sa-fp-rank-bar sa-fp-rank-bar--6"></i>
			</span>
			<span class="sa-fp-rank-banner__cta" aria-hidden="true"><?php esc_html_e( 'مشاهده و مقایسه ←', $sa_td ); ?></span>
		</a>
	<?php endif; ?>

	<section class="sa-fp-hero" aria-labelledby="hero-heading">
		<?php if ( ! empty( $sa_lfs_rows ) && $sa_rankings ) : ?>
			<?php
			$sa_max_val = 0.0;
			foreach ( $sa_lfs_rows as $sa_lr ) {
				$sa_lv = isset( $sa_lr['value'] ) ? (float) $sa_lr['value'] : 0.0;
				if ( $sa_lv > $sa_max_val ) {
					$sa_max_val = $sa_lv;
				}
			}
			if ( $sa_max_val <= 0.0 ) {
				$sa_max_val = 12.0;
			}
			$sa_fmt_lfs = static function ( $v ) use ( $sa_lfs_key, $sa_fa ) {
				if ( '' !== $sa_lfs_key && function_exists( 'sa_rankings_value_label' ) ) {
					return sa_rankings_value_label( $sa_lfs_key, $v );
				}
				return $sa_fa( number_format( (float) $v, 1 ) ) . '٪';
			};
			$sa_top3       = array_slice( $sa_lfs_rows, 0, 3 );
			$sa_live_title = '' !== $sa_fp_lfs_period
				? 'برترین استان‌های بازار کار (' . $sa_fp_lfs_period . ')'
				: 'برترین استان‌های بازار کار';
			$sa_svg_w = 310;
			$sa_svg_h = 64;
			$sa_cnt   = count( $sa_lfs_rows );
			$sa_slot  = $sa_cnt > 0 ? ( $sa_svg_w / $sa_cnt ) : 10;
			$sa_bw    = max( 4.0, round( $sa_slot - 2.2, 2 ) );
			$sa_ch    = 52;
			?>
			<div class="sa-fp-hero__scene">
				<aside class="sa-fp-live" aria-label="<?php echo esc_attr( $sa_live_title ); ?>">
					<div class="sa-fp-live__head">
						<span class="sa-fp-live__eyebrow">پیش‌نمایش دادهٔ زنده</span>
						<?php if ( null !== $sa_lfs_nat ) : ?>
							<span class="sa-fp-live__nat">میانگین کشور: <?php echo esc_html( $sa_fmt_lfs( $sa_lfs_nat ) ); ?></span>
						<?php endif; ?>
					</div>
					<strong class="sa-fp-live__title"><?php echo esc_html( $sa_live_title ); ?></strong>
					<ol class="sa-fp-live__list">
						<?php foreach ( $sa_top3 as $sa_top_item ) : ?>
							<?php
							$sa_tv  = isset( $sa_top_item['value'] ) ? (float) $sa_top_item['value'] : 0.0;
							$sa_pct = min( 100, max( 10, (int) round( ( $sa_tv / $sa_max_val ) * 100 ) ) );
							?>
							<li class="sa-fp-live__row">
								<div class="sa-fp-live__meta">
									<span class="sa-fp-live__rank"><?php echo esc_html( $sa_fa( (int) ( $sa_top_item['rank'] ?? 0 ) ) ); ?></span>
									<span class="sa-fp-live__name"><?php echo esc_html( (string) ( $sa_top_item['name'] ?? '' ) ); ?></span>
									<span class="sa-fp-live__val"><?php echo esc_html( $sa_fmt_lfs( $sa_tv ) ); ?></span>
								</div>
								<div class="sa-fp-live__track" aria-hidden="true"><span style="width:<?php echo (int) $sa_pct; ?>%"></span></div>
							</li>
						<?php endforeach; ?>
					</ol>
					<svg class="sa-fp-live__spark" viewBox="0 0 <?php echo (int) $sa_svg_w; ?> <?php echo (int) $sa_svg_h; ?>" role="img" aria-label="<?php echo esc_attr( 'نمودار توزیع ۳۱ استان در بازار کار از کمترین تا بیشترین' ); ?>">
						<?php foreach ( $sa_lfs_rows as $sa_idx => $sa_sr ) : ?>
							<?php
							$sa_sv   = isset( $sa_sr['value'] ) ? (float) $sa_sr['value'] : 0.0;
							$sa_bh   = max( 4.0, round( ( $sa_sv / $sa_max_val ) * $sa_ch, 1 ) );
							$sa_bx   = round( $sa_idx * $sa_slot + 1.0, 2 );
							$sa_by   = round( $sa_svg_h - 6 - $sa_bh, 1 );
							$sa_tier = 'sa-fp-live__bar--mid';
							if ( null !== $sa_lfs_nat ) {
								if ( $sa_sv < $sa_lfs_nat - 0.5 ) {
									$sa_tier = 'sa-fp-live__bar--low';
								} elseif ( $sa_sv > $sa_lfs_nat + 0.5 ) {
									$sa_tier = 'sa-fp-live__bar--high';
								}
							}
							$sa_tip = $sa_fa( (int) ( $sa_sr['rank'] ?? ( $sa_idx + 1 ) ) ) . '. ' . (string) ( $sa_sr['name'] ?? '' ) . ': ' . $sa_fmt_lfs( $sa_sv );
							?>
							<rect class="sa-fp-live__bar <?php echo esc_attr( $sa_tier ); ?>" x="<?php echo esc_attr( (string) $sa_bx ); ?>" y="<?php echo esc_attr( (string) $sa_by ); ?>" width="<?php echo esc_attr( (string) $sa_bw ); ?>" height="<?php echo esc_attr( (string) $sa_bh ); ?>" rx="2"><title><?php echo esc_html( $sa_tip ); ?></title></rect>
						<?php endforeach; ?>
						<?php if ( null !== $sa_lfs_nat ) : ?>
							<?php $sa_ny = round( $sa_svg_h - 6 - ( ( $sa_lfs_nat / $sa_max_val ) * $sa_ch ), 1 ); ?>
							<line class="sa-fp-live__line" x1="0" y1="<?php echo esc_attr( (string) $sa_ny ); ?>" x2="<?php echo (int) $sa_svg_w; ?>" y2="<?php echo esc_attr( (string) $sa_ny ); ?>"/>
						<?php endif; ?>
					</svg>
					<a class="sa-fp-live__cta" href="<?php echo esc_url( $sa_rankings ); ?>">مشاهدهٔ رتبه‌بندی کامل ۳۱ استان ←</a>
				</aside>
			</div>
		<?php else : ?>
			<div class="sa-fp-hero__scene" aria-hidden="true">
				<div class="sa-rig">
					<div class="sa-pl sa-pl--1"><?php esc_html_e( 'استان', $sa_td ); ?></div>
					<div class="sa-pl sa-pl--2"><?php esc_html_e( 'شهرستان', $sa_td ); ?></div>
					<div class="sa-pl sa-pl--3"><?php esc_html_e( 'جاذبه', $sa_td ); ?></div>
				</div>
			</div>
		<?php endif; ?>
		<div class="sa-fp-hero__text">
			<h1 id="hero-heading"><?php esc_html_e( 'رتبه‌بندی شهرها و استان‌های ایران', $sa_td ); ?></h1>
			<p><?php esc_html_e( 'در ۴۴ شاخص (۴۳ شاخص استانی و ۲۵ شاخص شهرستانی) رقابت می‌کنند: اصالت، بیکاری، تحصیلات، جمعیت، اقتصاد و گردشگری — شهرهای ایران را مقایسه کنید، به چالش بکشید و ببینید شهر شما کجای جدول است.', $sa_td ); ?></p>
			<form role="search" method="get" action="<?php echo esc_url( home_url( '/' ) ); ?>" class="sa-fp-search" data-sa-search-form>
				<label for="hero-search-input" class="screen-reader-text"><?php esc_html_e( 'جست‌وجو در دانشنامه', $sa_td ); ?></label>
				<input id="hero-search-input" type="search" name="s" autocomplete="off" enterkeyhint="search" placeholder="<?php esc_attr_e( 'جست‌وجوی استان، شهرستان یا دیدنی', $sa_td ); ?>" data-sa-search-input>
				<button type="submit"><?php esc_html_e( 'جست‌وجو', $sa_td ); ?></button>
			</form>
		</div>
	</section>

	<section class="sa-fp-stats" aria-label="<?php esc_attr_e( 'آمار دانشنامه', $sa_td ); ?>">
		<?php foreach ( $sa_stats as $sa_stat ) : ?>
			<?php if ( ! empty( $sa_stat['url'] ) ) : ?>
				<a class="sa-fp-stat sa-fp-stat--link" href="<?php echo esc_url( $sa_stat['url'] ); ?>">
					<strong class="sa-fp-stat__n" data-n="<?php echo (int) $sa_stat['n']; ?>"><?php echo esc_html( $sa_fa( number_format_i18n( (int) $sa_stat['n'] ) ) ); ?></strong>
					<span class="sa-fp-stat__label"><?php echo esc_html( $sa_stat['label'] ); ?></span>
					<small class="sa-fp-stat__hint" aria-hidden="true"><?php echo esc_html( $sa_stat['hint'] ); ?> ←</small>
				</a>
			<?php else : ?>
				<div class="sa-fp-stat">
					<strong class="sa-fp-stat__n" data-n="<?php echo (int) $sa_stat['n']; ?>"><?php echo esc_html( $sa_fa( number_format_i18n( (int) $sa_stat['n'] ) ) ); ?></strong>
					<span class="sa-fp-stat__label"><?php echo esc_html( $sa_stat['label'] ); ?></span>
				</div>
			<?php endif; ?>
		<?php endforeach; ?>
	</section>

	<section class="sa-fp-section" aria-labelledby="paths-heading">
		<h2 id="paths-heading"><?php esc_html_e( 'چهار مسیر اصلی', $sa_td ); ?></h2>
		<div class="sa-fp-rows sa-rows--2">
			<?php foreach ( $sa_paths as $sa_path ) : ?>
				<a class="sa-fp-row" href="<?php echo esc_url( $sa_path['url'] ); ?>">
					<span class="sa-fp-row__lead">
						<span class="sa-fp-row__icon" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" focusable="false"><?php echo $sa_path['icon']; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?></svg></span>
						<span class="sa-fp-row__copy"><?php echo esc_html( $sa_path['title'] ); ?><small><?php echo esc_html( $sa_path['sub'] ); ?></small></span>
					</span>
				</a>
			<?php endforeach; ?>
		</div>
		<?php if ( $sa_dash || $sa_tarin || $sa_sports ) : ?>
			<ul class="sa-fp-chips">
				<?php if ( $sa_dash ) : ?><li><a href="<?php echo esc_url( $sa_dash ); ?>"><?php esc_html_e( 'نقشهٔ تعاملی ایران', $sa_td ); ?></a></li><?php endif; ?>
				<?php if ( $sa_sports ) : ?><li><a href="<?php echo esc_url( $sa_sports ); ?>"><?php esc_html_e( 'ورزش ایران', $sa_td ); ?></a></li><?php endif; ?>
				<?php if ( $sa_tarin ) : ?><li><a href="<?php echo esc_url( $sa_tarin ); ?>"><?php esc_html_e( 'ترین‌های ایران', $sa_td ); ?></a></li><?php endif; ?>
			</ul>
		<?php endif; ?>
	</section>

	<?php if ( ! empty( $sa_popular ) ) : ?>
		<section class="sa-fp-section" aria-labelledby="popular-heading">
			<h2 id="popular-heading"><?php esc_html_e( 'دیدنی‌های منتخب', $sa_td ); ?></h2>
			<div class="sa-fp-rows sa-rows--2">
				<?php $sa_pop_idx = 0; ?>
				<?php foreach ( $sa_popular as $sa_item ) : ?>
					<?php ++$sa_pop_idx; ?>
					<a class="sa-fp-row sa-fp-row--compact" href="<?php echo esc_url( $sa_item['url'] ); ?>">
						<span class="sa-fp-row__lead">
							<span class="sa-fp-row__num" aria-hidden="true"><?php echo esc_html( $sa_fa( sprintf( '%02d', $sa_pop_idx ) ) ); ?></span>
							<span class="sa-fp-row__copy"><?php echo esc_html( $sa_item['title'] ); ?>
								<?php
								$sa_meta = array_filter( array( (string) ( $sa_item['county'] ?? '' ), (string) ( $sa_item['badge'] ?? '' ) ) );
								if ( $sa_meta ) :
									?>
									<small><?php echo esc_html( implode( ' · ', $sa_meta ) ); ?></small>
								<?php endif; ?>
							</span>
						</span>
					</a>
				<?php endforeach; ?>
			</div>
			<p class="sa-fp-more"><a href="<?php echo esc_url( $sa_url_attraction ); ?>"><?php esc_html_e( 'مشاهده همه دیدنی‌ها', $sa_td ); ?></a></p>
		</section>
	<?php endif; ?>

	<?php if ( ! empty( $sa_regions ) ) : ?>
		<section class="sa-fp-section" aria-labelledby="regions-heading">
			<h2 id="regions-heading"><?php esc_html_e( 'استان‌ها بر پایهٔ پهنهٔ جغرافیایی', $sa_td ); ?></h2>
			<div class="sa-fp-cards">
				<?php foreach ( $sa_regions as $sa_region ) : ?>
					<article class="sa-fp-card">
						<div class="sa-fp-card__head">
							<h3><?php echo esc_html( $sa_region['title'] ); ?></h3>
							<span class="sa-fp-card__count"><?php echo esc_html( sprintf( '%s استان', $sa_fa( count( $sa_region['items'] ) ) ) ); ?></span>
						</div>
						<?php if ( ! empty( $sa_region['subtitle'] ) ) : ?><p><?php echo esc_html( $sa_region['subtitle'] ); ?></p><?php endif; ?>
						<ul class="sa-fp-chips">
							<?php foreach ( $sa_region['items'] as $sa_prov ) : ?>
								<li><a href="<?php echo esc_url( $sa_prov['url'] ); ?>"><?php echo esc_html( $sa_prov['name'] ); ?></a></li>
							<?php endforeach; ?>
						</ul>
					</article>
				<?php endforeach; ?>
			</div>
			<ul class="sa-fp-chips">
				<li><a href="<?php echo esc_url( $sa_url_province ); ?>"><?php esc_html_e( 'فهرست کامل استان‌ها', $sa_td ); ?></a></li>
				<?php if ( $sa_dash ) : ?><li><a href="<?php echo esc_url( $sa_dash ); ?>"><?php esc_html_e( 'نمایش روی نقشهٔ تعاملی', $sa_td ); ?></a></li><?php endif; ?>
			</ul>
		</section>
	<?php endif; ?>

	<?php if ( ! empty( $sa_recent ) ) : ?>
		<section class="sa-fp-section" aria-labelledby="recent-heading">
			<h2 id="recent-heading"><?php esc_html_e( 'راهنماها و مقالات تازه', $sa_td ); ?></h2>
			<div class="sa-fp-rows sa-rows--2">
				<?php foreach ( $sa_recent as $sa_post ) : ?>
					<a class="sa-fp-row sa-fp-row--compact" href="<?php echo esc_url( get_permalink( $sa_post ) ); ?>">
						<span class="sa-fp-row__lead">
							<span class="sa-fp-row__icon sa-fp-row__icon--soft" aria-hidden="true"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" focusable="false"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6M8 13h8M8 17h6"/></svg></span>
							<span class="sa-fp-row__copy"><?php echo esc_html( get_the_title( $sa_post ) ); ?><small><?php echo esc_html( sprintf( __( '%s دقیقه مطالعه', $sa_td ), $sa_fa( $sa_read_minutes( $sa_post ) ) ) ); ?></small></span>
						</span>
					</a>
				<?php endforeach; ?>
			</div>
			<ul class="sa-fp-chips">
				<?php if ( $sa_url_posts ) : ?><li><a href="<?php echo esc_url( $sa_url_posts ); ?>"><?php esc_html_e( 'دیدن همه مقالات', $sa_td ); ?></a></li><?php endif; ?>
				<li><a href="<?php echo esc_url( $sa_url_guide ); ?>"><?php esc_html_e( 'همه راهنماهای سفر', $sa_td ); ?></a></li>
			</ul>
		</section>
	<?php endif; ?>

</main>

<script type="application/json" id="sa-search-index"><?php echo wp_json_encode( $sa_index, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES ); ?></script>

<?php
get_footer();

<?php
/**
 * Footer — Sarzamin Aryan, 2026 design refresh (v2.56.0 unified footer).
 *
 * یک فوتر مشترک برای همهٔ صفحات (قالب‌های دیگر فوتر ندارند).
 * پس‌زمینه آبی تیرهٔ فعلی #004884، متن سفید، متن فرعی #D6E2EE، تیتر و نقطه طلایی.
 * دسکتاپ ۴ ستون هم‌تراز؛ موبایل معرفی تمام‌عرض و لینک‌ها دوستونه؛
 * ارتفاع لمسی هر لینک ۴۴px. استایل در assets/css/sa-main.css است.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

// Safety switch: with the 2026 design off, render the previous template verbatim.
if ( function_exists( 'sa_2026_render_legacy' ) && sa_2026_render_legacy( 'footer' ) ) {
	return;
}

/**
 * Link to one of the seeded pages (about/contact/privacy/policy/…).
 *
 * @param string $slug Page slug.
 * @return string URL or empty string.
 */
function sa_seeded_page_link( $slug ) {
	$sa_ids = get_option( 'sa_default_pages', array() );
	if ( ! empty( $sa_ids[ $slug ] ) && 'publish' === get_post_status( (int) $sa_ids[ $slug ] ) ) {
		return get_permalink( (int) $sa_ids[ $slug ] );
	}
	$sa_slugs = 'policy' === $slug ? array( 'editorial-policy', 'policy' ) : array( $slug );
	foreach ( $sa_slugs as $sa_try ) {
		$sa_page = get_page_by_path( $sa_try );
		if ( $sa_page instanceof WP_Post && 'publish' === $sa_page->post_status ) {
			return get_permalink( $sa_page );
		}
	}

	return '';
}

$sa_brand     = function_exists( 'sa_brand_name' ) ? sa_brand_name() : get_bloginfo( 'name' );
$sa_explore   = function_exists( 'sa_2026_footer_explore' ) ? sa_2026_footer_explore() : array();
$sa_contrib   = function_exists( 'sa_2026_contrib_url' ) ? sa_2026_contrib_url() : '#';
$sa_year      = function_exists( 'sa_jalali_year' ) ? sa_jalali_year() : '۱۴۰۵';
$sa_tr_links  = array(
	'about'   => 'درباره ما',
	'contact' => 'تماس با تحریریه',
	'policy'  => 'سیاست تحریریه',
	'privacy' => 'حریم خصوصی',
);
?>
<footer class="sa-footer">
	<div class="sa-footer__in">
		<div class="sa-footer__grid">

			<div class="sa-footer__brand">
				<div class="sa-footer__brand-row">
					<?php /* Official white lockup for the dark-navy footer surface (brand rule: no redrawn logo). */ ?>
					<a href="<?php echo esc_url( home_url( '/' ) ); ?>" rel="home" aria-label="<?php echo esc_attr( $sa_brand . ' — صفحه نخست' ); ?>" class="sa-footer__logo-link">
						<img class="sa-footer__logo" src="<?php echo esc_url( sa_brand_logo_url( 'light', 480 ) ); ?>" alt="<?php echo esc_attr( $sa_brand ); ?>"
							width="90" height="36" loading="lazy" decoding="async">
					</a>
					<span class="sa-footer__dot" aria-hidden="true"></span>
					<span class="sa-footer__tagline">رتبه‌بندی و مقایسهٔ شهرهای ایران</span>
				</div>
				<p class="sa-footer__intro">
					رتبه‌بندی، مقایسه و چالش شهرها و استان‌های ایران در ۴۴ شاخص — اصالت، بیکاری، تحصیلات، جمعیت و اقتصاد — در کنار دانشنامهٔ کامل استان‌ها، شهرستان‌ها و جاذبه‌های ایران با دادهٔ رسمی و تجربهٔ واقعی مسافرها.
				</p>
			</div>

			<div class="sa-footer__col">
				<h2 class="sa-footer__title">کاوش در دانشنامه</h2>
				<ul class="sa-footer__links">
					<?php foreach ( $sa_explore as $sa_link ) : ?>
						<li><a href="<?php echo esc_url( $sa_link['url'] ); ?>"><?php echo esc_html( $sa_link['label'] ); ?></a></li>
					<?php endforeach; ?>
				</ul>
			</div>

			<div class="sa-footer__col">
				<h2 class="sa-footer__title">اعتماد و ارتباط</h2>
				<ul class="sa-footer__links sa-footer__links--single">
					<?php
					/* فقط برگه‌های منتشرشده پیوند می‌شوند؛ «policy» به «editorial-policy» می‌رسد؛ هیچ لینکی حدس زده نمی‌شود. */
					foreach ( $sa_tr_links as $sa_slug => $sa_label ) :
						$sa_page_url = sa_seeded_page_link( $sa_slug );
						if ( ! $sa_page_url ) {
							continue;
						}
						?>
						<li><a href="<?php echo esc_url( $sa_page_url ); ?>"><?php echo esc_html( $sa_label ); ?></a></li>
					<?php endforeach; ?>
				</ul>
			</div>

			<div class="sa-footer__col">
				<h2 class="sa-footer__title">مشارکت</h2>
				<ul class="sa-footer__links sa-footer__links--single">
					<li>
						<button type="button" data-sa-contrib-go="<?php echo esc_url( $sa_contrib ); ?>" class="sa-footer__link">ثبت تجربه و مشارکت</button>
					</li>
				</ul>
				<p class="sa-footer__quote">رتبه‌بندی شهرهای ایران؛ هر گوشه، یک رقابت.</p>
			</div>

		</div>

		<div class="sa-footer__bottom">
			<p>© <?php echo esc_html( $sa_year ); ?> <?php echo esc_html( $sa_brand ); ?> — تمامی حقوق محفوظ است.</p>
			<p>دادهٔ رسمی و تجربهٔ واقعی مسافرها</p>
		</div>
	</div>
</footer>

<?php get_template_part( 'template-parts/2026/experience-modal' ); ?>

<?php wp_footer(); ?>
</body>
</html>

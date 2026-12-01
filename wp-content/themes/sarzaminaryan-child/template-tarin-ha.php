<?php
/**
 * Template Name: ترین‌های سرزمین آریان
 * Template Post Type: page
 *
 * صفحهٔ «ترین‌های سرزمین آریان» — چهره‌های نامدار ایران به تفکیک استان و
 * شهرستان. از نسخهٔ 2.34.0 با هدر و فوتر خودِ سایت رندر می‌شود (دستور مالک)،
 * نه تمام‌قالبی. هر چهره یک کارت شناسنامه است؛ داده در `inc/tarin-ha.php`.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

if ( ! function_exists( 'sa_tarin_ha_enabled' ) || ! sa_tarin_ha_enabled() ) {
	get_header();
	echo '<main id="primary" class="sa-tarin" style="padding:3rem 1.5rem"><p>این صفحه در حال حاضر غیرفعال است.</p></main>';
	get_footer();
	return;
}

$sa_th_data    = sa_tarin_ha_grouped();
$sa_th_grouped = $sa_th_data['grouped'];
$sa_th_title   = get_the_title() ? get_the_title() : 'ترین‌های سرزمین آریان';
$sa_th_count   = 0;
foreach ( $sa_th_grouped as $sa_th_cities ) {
	foreach ( $sa_th_cities as $sa_th_list ) {
		$sa_th_count += count( $sa_th_list );
	}
}

get_header();
?>

<main id="primary" class="sa-tarin-wrap" tabindex="-1">

	<header class="th-head">
		<h1><?php echo esc_html( $sa_th_title ); ?></h1>
		<p class="th-lead">
			چهره‌های نامدار ایران، به تفکیک استان و شهرستان. هر کارت یک شناسنامهٔ کوتاه است — زادگاه، سال تولد، و آن یک چیزی که او را «ترین» کرد.
		</p>

		<?php if ( $sa_th_count > 0 ) : ?>
		<div class="th-filter" role="group" aria-label="فیلتر استان">
			<span class="th-filter__label">استان:</span>
			<button type="button" class="th-chip" aria-pressed="true" data-prov="all">همه</button>
			<?php foreach ( $sa_th_grouped as $sa_th_prov => $sa_th_cities ) : ?>
				<?php
				$sa_th_n = 0;
				foreach ( $sa_th_cities as $sa_th_list ) {
					$sa_th_n += count( $sa_th_list );
				}
				?>
			<button type="button" class="th-chip" aria-pressed="false" data-prov="<?php echo esc_attr( $sa_th_prov ); ?>">
				<?php echo esc_html( $sa_th_prov ); ?>
				<span class="th-chip__n"><?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_n ) ); ?></span>
			</button>
			<?php endforeach; ?>
		</div>
		<?php endif; ?>
	</header>

	<div class="th-wrap">

		<?php if ( empty( $sa_th_grouped ) ) : ?>
			<p class="th-empty">هنوز چهره‌ای ثبت نشده است.</p>
		<?php endif; ?>

		<?php foreach ( $sa_th_grouped as $sa_th_prov => $sa_th_cities ) : ?>
			<?php
			$sa_th_prov_slug = isset( $sa_th_data['provinces'][ $sa_th_prov ] ) ? $sa_th_data['provinces'][ $sa_th_prov ] : '';
			$sa_th_prov_url  = $sa_th_prov_slug ? sa_tarin_ha_link( $sa_th_prov_slug, 'province' ) : '';
			$sa_th_prov_n    = 0;
			foreach ( $sa_th_cities as $sa_th_list ) {
				$sa_th_prov_n += count( $sa_th_list );
			}
			?>
		<section class="th-prov" data-prov="<?php echo esc_attr( $sa_th_prov ); ?>">
			<h2 class="th-prov__h">
				<?php if ( $sa_th_prov_url ) : ?>
					<a href="<?php echo esc_url( $sa_th_prov_url ); ?>"><?php echo esc_html( $sa_th_prov ); ?></a>
				<?php else : ?>
					<span class="th-prov__plain"><?php echo esc_html( $sa_th_prov ); ?></span>
				<?php endif; ?>
				<span class="th-count"><?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_prov_n ) ); ?> چهره</span>
			</h2>

			<?php foreach ( $sa_th_cities as $sa_th_city => $sa_th_people ) : ?>
			<div class="th-county">
				<h3 class="th-county__h">شهرستان <?php echo esc_html( $sa_th_city ); ?></h3>
				<div class="th-grid">

					<?php foreach ( $sa_th_people as $sa_th_p ) : ?>
						<?php $sa_th_src = function_exists( 'sa_tarin_ha_source' ) ? sa_tarin_ha_source( $sa_th_p ) : ( $sa_th_p['source'] ?? '' ); ?>
					<article class="th-card th-card--<?php echo esc_attr( $sa_th_p['theme'] ); ?>">
						<span class="th-card__glyph" aria-hidden="true">
							<svg viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="3.4">
								<?php
								// مسیر SVG از فیلتر می‌آید؛ فقط عناصری که خودمان ساختیم.
								echo sa_tarin_ha_glyph( $sa_th_p['theme'] ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
								?>
							</svg>
						</span>

						<div class="th-card__top">
							<h4 class="th-name"><?php echo esc_html( $sa_th_p['name'] ); ?></h4>
							<span class="th-field"><?php echo esc_html( $sa_th_p['field'] ); ?></span>
						</div>

						<?php if ( ! empty( $sa_th_p['honor'] ) ) : ?>
						<p class="th-honor">
							<?php
							// «ترین» شامل <b> است و از دادهٔ خودمان می‌آید.
							echo wp_kses( $sa_th_p['honor'], array( 'b' => array(), 'strong' => array() ) );
							?>
						</p>
						<?php endif; ?>

						<div class="th-row th-row--birth">
							<?php if ( ! empty( $sa_th_p['city_url'] ) ) : ?>
								<a class="th-birth" href="<?php echo esc_url( $sa_th_p['city_url'] ); ?>"><?php echo esc_html( $sa_th_p['city'] ); ?></a>
							<?php else : ?>
								<span class="th-birth th-birth--plain"><?php echo esc_html( $sa_th_p['city'] ); ?></span>
							<?php endif; ?>
							<span class="th-sep" aria-hidden="true">/</span>
							<?php if ( ! empty( $sa_th_p['prov_url'] ) ) : ?>
								<a class="th-prov-link" href="<?php echo esc_url( $sa_th_p['prov_url'] ); ?>"><?php echo esc_html( $sa_th_p['province'] ); ?></a>
							<?php else : ?>
								<span class="th-prov-link th-prov-link--plain"><?php echo esc_html( $sa_th_p['province'] ); ?></span>
							<?php endif; ?>
						</div>

						<?php if ( ! empty( $sa_th_p['born'] ) ) : ?>
						<div class="th-row">
							<?php if ( ! empty( $sa_th_p['died'] ) ) : ?>
								<span class="th-years"><?php echo esc_html( $sa_th_p['born'] . ' – ' . $sa_th_p['died'] ); ?></span>
							<?php else : ?>
								<span class="th-years"><?php echo esc_html( $sa_th_p['born'] ); ?></span>
							<?php endif; ?>
						</div>
						<?php endif; ?>

						<?php if ( '' !== $sa_th_src ) : ?>
						<p class="th-src">
							<span class="th-src__box">
								<a href="<?php echo esc_url( $sa_th_src ); ?>" rel="nofollow noopener" target="_blank"><?php echo esc_html( sa_tarin_ha_host( $sa_th_src ) ); ?></a>
							</span>
						</p>
						<?php endif; ?>
					</article>
					<?php endforeach; ?>

				</div>
			</div>
			<?php endforeach; ?>
		</section>
		<?php endforeach; ?>

	</div>
</main>

<script>
( function () {
	var chips = document.querySelectorAll( '.th-chip' );
	var provs = document.querySelectorAll( '.th-prov' );
	if ( ! chips.length ) {
		return;
	}
	Array.prototype.forEach.call( chips, function ( chip ) {
		chip.addEventListener( 'click', function () {
			var want = chip.getAttribute( 'data-prov' );
			Array.prototype.forEach.call( chips, function ( c ) {
				c.setAttribute( 'aria-pressed', String( c === chip ) );
			} );
			Array.prototype.forEach.call( provs, function ( p ) {
				p.hidden = ! ( want === 'all' || p.getAttribute( 'data-prov' ) === want );
			} );
		} );
	} );
} )();
</script>

<?php
get_footer();

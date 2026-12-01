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
		<?php
		/*
		 * v2.36.0 — فیلتر دوره (دستور مالک: «سینما قبل انقلاب و بعد انقلاب»).
		 * مرز، سال ۱۳۵۷ است. هر چهره با `data-era` برچسب می‌خورد و فقط
		 * سینما دو دوره دارد؛ بقیهٔ حوزه‌ها یک دوره.
		 */
		$sa_th_eras = array( 'all' => 'همه', 'pre' => 'پیش از انقلاب', 'post' => 'پس از انقلاب' );
		?>
		<div class="th-filter th-filter--era" role="group" aria-label="فیلتر دوره">
			<span class="th-filter__label">دوره:</span>
			<?php foreach ( $sa_th_eras as $sa_th_ek => $sa_th_el ) : ?>
			<button type="button" class="th-chip th-chip--era" aria-pressed="<?php echo 'all' === $sa_th_ek ? 'true' : 'false'; ?>" data-era="<?php echo esc_attr( $sa_th_ek ); ?>"><?php echo esc_html( $sa_th_el ); ?></button>
			<?php endforeach; ?>
		</div>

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
					<article class="th-card th-card--<?php echo esc_attr( $sa_th_p['theme'] ); ?>" <?php echo ! empty( $sa_th_p['era'] ) ? ' data-era="' . esc_attr( $sa_th_p['era'] ) . '"' : ''; ?>>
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

						<?php
						/*
						 * v2.37.0 — دستور مالک: «لینک‌هایشان را متصل کن هم به استان و هم
						 * شهرستان». زادگاه روی کارت نامِ واقعی است (جاجرود، بندرآزلی،
						 * گنبد کاووس) و همیشه صفحهٔ شهرستان ندارد؛ پس یک سطر مستقل
						 * «شهرستان» می‌گذاریم که همیشه به صفحهٔ شهرستان وصل شود اگر
						 * منتشر شده باشد، و اگر نبود به استان.
						 */
						$sa_th_county = ! empty( $sa_th_p['county_name'] ) ? $sa_th_p['county_name'] : '';
						$sa_th_cty_url = ! empty( $sa_th_p['county_url'] ) ? $sa_th_p['county_url'] : ( ! empty( $sa_th_p['prov_url'] ) ? $sa_th_p['prov_url'] : '' );
						?>
						<?php if ( '' !== $sa_th_county ) : ?>
						<div class="th-row th-row--county">
							<span class="th-county-label">شهرستان</span>
							<?php if ( '' !== $sa_th_cty_url ) : ?>
								<a class="th-county-link" href="<?php echo esc_url( $sa_th_cty_url ); ?>"><?php echo esc_html( $sa_th_county ); ?></a>
							<?php else : ?>
								<span class="th-county-link th-county-link--plain"><?php echo esc_html( $sa_th_county ); ?></span>
							<?php endif; ?>
						</div>
						<?php endif; ?>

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
	var provChips = document.querySelectorAll( '.th-chip[data-prov]' );
	var eraChips  = document.querySelectorAll( '.th-chip[data-era]' );
	var provs     = document.querySelectorAll( '.th-prov' );
	var cards     = document.querySelectorAll( '.th-card[data-era]' );
	if ( ! provChips.length && ! eraChips.length ) {
		return;
	}

	var wantProv = 'all';
	var wantEra  = 'all';

	/*
	 * v2.36.0 — دو فیلتر با هم کار می‌کنند: استان و دوره.
	 * کارت وقتی می‌ماند که هر دو شرط برقرار باشد.
	 */
	function apply() {
		Array.prototype.forEach.call( provs, function ( p ) {
			var okProv = ( wantProv === 'all' || p.getAttribute( 'data-prov' ) === wantProv );
			var shown  = 0;
			if ( okProv ) {
				/*
				 * v2.36.1 — باگ: قبلاً فقط `.th-card[data-era]` پیمایش می‌شد و
				 * شمارش از همان می‌آمد. کارت‌های بدون عصر (فوتبال، کشتی،
				 * دیاسپورا) هیچ‌وقت شمرده نمی‌شدند، پس استانی که بازیگر سینما
				 * نداشت — بوشهر، البرز، اردبیل — صفر می‌شد و پنهان می‌رفت،
				 * درحالی‌که عددش روی چیپ استان می‌ماند. حالا همهٔ کارت‌ها
				 * پیمایش می‌شوند و شرط عصر فقط روی کارت‌داران اعمال می‌شود.
				 */
				Array.prototype.forEach.call( p.querySelectorAll( '.th-card' ), function ( c ) {
					var cardEra = c.getAttribute( 'data-era' );
					// حوزه‌های غیرسینمایی عصر ندارند؛ با هر فیلتری می‌مانند.
					var okEra = ( wantEra === 'all' || ! cardEra || cardEra === wantEra );
					c.hidden = ! okEra;
					if ( okEra ) {
						shown++;
					}
				} );
				// بخش شهرستان بی‌کارت را هم پنهان کن.
				Array.prototype.forEach.call( p.querySelectorAll( '.th-county' ), function ( k ) {
					k.hidden = ! k.querySelector( '.th-card:not([hidden])' );
				} );
			} else {
				shown = 0;
			}
			p.hidden = ! shown;
		} );
	}

	function setPressed( group, active ) {
		Array.prototype.forEach.call( group, function ( c ) {
			c.setAttribute( 'aria-pressed', String( c === active ) );
		} );
	}

	Array.prototype.forEach.call( provChips, function ( chip ) {
		chip.addEventListener( 'click', function () {
			setPressed( provChips, chip );
			wantProv = chip.getAttribute( 'data-prov' );
			apply();
		} );
	} );

	Array.prototype.forEach.call( eraChips, function ( chip ) {
		chip.addEventListener( 'click', function () {
			setPressed( eraChips, chip );
			wantEra = chip.getAttribute( 'data-era' );
			apply();
		} );
	} );
} )();
</script>

<?php
get_footer();

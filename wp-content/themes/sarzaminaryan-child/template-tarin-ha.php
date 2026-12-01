<?php
/**
 * Template Name: ترین‌های سرزمین آریان
 * Template Post Type: page
 *
 * صفحهٔ مستقل «ترین‌های سرزمین آریان» — چهره‌های نامدار ایران به تفکیک استان و
 * شهرستان. تمام‌قالبی و بی‌وابسته به هدر/فوتر سایت، هم‌ردیف داشبورد جامع گردشگری.
 *
 * هر چهره یک کارت شناسنامه است. داده‌ها در `inc/tarin-ha.php`.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

if ( ! function_exists( 'sa_tarin_ha_enabled' ) || ! sa_tarin_ha_enabled() ) {
	?>
<!doctype html>
<html lang="fa" dir="rtl">
<head>
	<meta charset="utf-8">
	<meta name="viewport" content="width=device-width, initial-scale=1">
	<title><?php echo esc_html( get_the_title() ? get_the_title() : 'ترین‌های سرزمین آریان' ); ?></title>
	<?php wp_head(); ?>
</head>
<body>
	<main id="primary" style="padding:3rem 1.5rem;font-family:Vazirmatn,Tahoma,sans-serif" tabindex="-1">
		<p>این صفحه در حال حاضر غیرفعال است.</p>
	</main>
	<?php wp_footer(); ?>
</body>
</html>
	<?php
	return;
}

$sa_th_data    = sa_tarin_ha_grouped();
$sa_th_grouped = $sa_th_data['grouped'];
$sa_th_title   = get_the_title() ? get_the_title() : 'ترین‌های سرزمین آریان';
$sa_th_css     = get_stylesheet_directory() . '/assets/css/tarin-ha.css';
$sa_th_css_ver = is_readable( $sa_th_css ) ? (string) filemtime( $sa_th_css ) : SA_CHILD_VERSION;
$sa_th_count   = 0;
foreach ( $sa_th_grouped as $sa_th_cities ) {
	foreach ( $sa_th_cities as $sa_th_list ) {
		$sa_th_count += count( $sa_th_list );
	}
}
?>
<!doctype html>
<html lang="fa" dir="rtl">
<head>
	<meta charset="utf-8">
	<meta name="viewport" content="width=device-width, initial-scale=1">
	<meta name="theme-color" content="#f4f0e6">
	<title><?php echo esc_html( $sa_th_title ); ?> — سرزمین آریان</title>
	<meta name="description" content="چهره‌های نامدار ایران به تفکیک استان و شهرستان: زادگاه، سال تولد، و آن یک چیزی که هر کدام را «ترین» کرد.">
	<link rel="canonical" href="<?php echo esc_url( get_permalink() ); ?>">
	<link rel="stylesheet" href="<?php echo esc_url( get_stylesheet_directory_uri() . '/assets/css/tarin-ha.css?ver=' . rawurlencode( $sa_th_css_ver ) ); ?>">
	<?php wp_head(); ?>
</head>
<body class="sa-tarin">

<a class="sa-tarin__skip" href="#sa-tarin-main">پرش به فهرست چهره‌ها</a>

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

<main class="th-wrap" id="sa-tarin-main">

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

					<div class="th-row">
						<span class="th-row__k">زادگاه</span>
						<?php if ( ! empty( $sa_th_p['city_url'] ) ) : ?>
							<a class="th-birth" href="<?php echo esc_url( $sa_th_p['city_url'] ); ?>"><?php echo esc_html( $sa_th_p['city'] ); ?></a>
						<?php else : ?>
							<span class="th-birth th-birth--plain"><?php echo esc_html( $sa_th_p['city'] ); ?></span>
						<?php endif; ?>
						<span class="th-sep" aria-hidden="true">·</span>
						<?php if ( ! empty( $sa_th_p['prov_url'] ) ) : ?>
							<a class="th-prov-link" href="<?php echo esc_url( $sa_th_p['prov_url'] ); ?>"><?php echo esc_html( $sa_th_p['province'] ); ?></a>
						<?php else : ?>
							<span class="th-prov-link th-prov-link--plain"><?php echo esc_html( $sa_th_p['province'] ); ?></span>
						<?php endif; ?>
					</div>

					<?php if ( ! empty( $sa_th_p['born'] ) ) : ?>
					<div class="th-row">
						<?php if ( ! empty( $sa_th_p['died'] ) ) : ?>
							<span class="th-row__k">تولد و فوت</span>
							<span class="th-years"><?php echo esc_html( $sa_th_p['born'] . ' – ' . $sa_th_p['died'] ); ?></span>
						<?php else : ?>
							<span class="th-row__k">تولد</span>
							<span class="th-years"><?php echo esc_html( $sa_th_p['born'] ); ?></span>
						<?php endif; ?>
					</div>
					<?php endif; ?>

					<?php if ( ! empty( $sa_th_p['source'] ) || ! empty( $sa_th_p['source_url'] ) ) : ?>
					<p class="th-src">
						<?php if ( ! empty( $sa_th_p['certainty'] ) ) : ?>
							<span class="th-src__k"><?php echo esc_html( $sa_th_p['certainty'] ); ?></span>
						<?php endif; ?>
						<?php if ( ! empty( $sa_th_p['source'] ) ) : ?>
							<span class="th-src__k">منبع:</span>
							<span class="th-src__name"><?php echo esc_html( $sa_th_p['source'] ); ?></span>
						<?php endif; ?>
						<?php if ( ! empty( $sa_th_p['source_url'] ) ) : ?>
							<span class="th-src__box">
								<a href="<?php echo esc_url( $sa_th_p['source_url'] ); ?>" rel="nofollow noopener" target="_blank"><?php echo esc_html( sa_tarin_ha_host( $sa_th_p['source_url'] ) ); ?></a>
							</span>
						<?php endif; ?>
					</p>
					<?php endif; ?>
				</article>
				<?php endforeach; ?>

			</div>
		</div>
		<?php endforeach; ?>
	</section>
	<?php endforeach; ?>

</main>

<footer class="th-foot">
	<h2>منابع</h2>
	<ol>
		<?php
		$sa_th_seen = array();
		$sa_th_i    = 0;
		foreach ( $sa_th_grouped as $sa_th_cities ) {
			foreach ( $sa_th_cities as $sa_th_people ) {
				foreach ( $sa_th_people as $sa_th_p ) {
					if ( empty( $sa_th_p['source_url'] ) || isset( $sa_th_seen[ $sa_th_p['source_url'] ] ) ) {
						continue;
					}
					$sa_th_seen[ $sa_th_p['source_url'] ] = true;
					++$sa_th_i;
					?>
		<li>
			<?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_i ) . '. ' ); ?>
			<?php echo esc_html( $sa_th_p['source'] ); ?>،
			«<?php echo esc_html( $sa_th_p['name'] ); ?>» —
			<a href="<?php echo esc_url( $sa_th_p['source_url'] ); ?>" rel="nofollow noopener" target="_blank"><?php echo esc_html( sa_tarin_ha_host( $sa_th_p['source_url'] ) ); ?></a>
		</li>
					<?php
				}
			}
		}
		?>
	</ol>
</footer>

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

<?php wp_footer(); ?>
</body>
</html>

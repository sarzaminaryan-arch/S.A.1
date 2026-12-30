<?php
/**
 * Template Name: ترین‌های سرزمین آریان
 * Template Post Type: page
 *
 * صفحهٔ «ترین‌های سرزمین آریان» — چهره‌های نامدار ایران به تفکیک استان و
 * شهرستان. از نسخهٔ 2.34.0 با هدر و فوتر خودِ سایت رندر می‌شود و از نسخهٔ
 * 2.43.0 با کارت‌های شناسنامه‌ای عکس‌دار/فشرده، جست‌وجوی آنی فارسی و فیلترهای
 * ترکیبی (دوره، حوزه، استان) بدون وابستگی خارجی بازطراحی شده است.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

if ( ! function_exists( 'sa_tarin_ha_enabled' ) || ! sa_tarin_ha_enabled() ) {
	get_header();
	echo '<main id="primary" class="sa-tarin-wrap" dir="rtl"><p>این صفحه در حال حاضر غیرفعال است.</p></main>';
	get_footer();
	return;
}

$sa_th_data     = sa_tarin_ha_grouped();
$sa_th_grouped  = $sa_th_data['grouped'];
$sa_th_provs    = isset( $sa_th_data['provinces'] ) ? $sa_th_data['provinces'] : array();
$sa_th_counties = isset( $sa_th_data['counties'] ) ? $sa_th_data['counties'] : array();
$sa_th_fields   = isset( $sa_th_data['fields'] ) ? $sa_th_data['fields'] : array();
$sa_th_era_cnt  = isset( $sa_th_data['eras'] ) ? $sa_th_data['eras'] : array(
	'all'  => 0,
	'pre'  => 0,
	'post' => 0,
);
$sa_th_title    = get_the_title() ? get_the_title() : 'چهره‌های نامدار ایران';
$sa_th_count    = 0;
foreach ( $sa_th_grouped as $sa_th_cities ) {
	foreach ( $sa_th_cities as $sa_th_list ) {
		$sa_th_count += count( $sa_th_list );
	}
}
$sa_th_prov_total   = count( $sa_th_grouped );
$sa_th_county_total = count( $sa_th_counties );
$sa_th_field_total  = count( $sa_th_fields );
$sa_th_dash_url     = function_exists( 'sa_dashboard_nav_url' ) ? sa_dashboard_nav_url() : ( function_exists( 'sa_dashboard_page_url' ) ? sa_dashboard_page_url() : '' );

get_header();
?>

<main id="primary" class="sa-tarin-wrap" dir="rtl" tabindex="-1" data-total="<?php echo esc_attr( (string) $sa_th_count ); ?>">

	<header class="sa-tarin-head">
		<div class="sa-tarin-head__hero">
			<div class="sa-tarin-head__copy">
				<span class="sa-tarin-head__eyebrow">دانشنامهٔ مفاخر و چهره‌های نامدار</span>
				<h1 class="sa-tarin-head__title"><?php echo esc_html( $sa_th_title ); ?></h1>
				<p class="sa-tarin-lead">
					چهره‌های نامدار ایران به تفکیک استان و شهرستان؛ هر کارت یک شناسنامهٔ کوتاه از زادگاه، سال تولد و دستاورد شاخص آن‌هاست و مستقیماً به صفحات استان و شهرستان متصل می‌شود.
				</p>
			</div>

			<?php if ( $sa_th_count > 0 ) : ?>
			<div class="sa-tarin-head__aside">
				<div class="sa-tarin-head__stats" aria-label="آمار کلی">
					<div class="sa-tarin-kpi">
						<strong class="sa-tarin-kpi__num"><?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_count ) ); ?></strong>
						<span class="sa-tarin-kpi__lbl">چهرهٔ شاخص</span>
					</div>
					<div class="sa-tarin-kpi">
						<strong class="sa-tarin-kpi__num"><?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_prov_total ) ); ?></strong>
						<span class="sa-tarin-kpi__lbl">استان</span>
					</div>
					<div class="sa-tarin-kpi">
						<strong class="sa-tarin-kpi__num"><?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_county_total ) ); ?></strong>
						<span class="sa-tarin-kpi__lbl">شهرستان</span>
					</div>
					<div class="sa-tarin-kpi">
						<strong class="sa-tarin-kpi__num"><?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_field_total ) ); ?></strong>
						<span class="sa-tarin-kpi__lbl">حوزهٔ تخصصی</span>
					</div>
				</div>
				<?php if ( '' !== $sa_th_dash_url ) : ?>
				<a class="sa-tarin-head__dash" href="<?php echo esc_url( $sa_th_dash_url ); ?>">
					<span>مشاهدهٔ نقشهٔ تعاملی استان‌ها و شهرستان‌ها</span>
					<span aria-hidden="true">←</span>
				</a>
				<?php endif; ?>
			</div>
			<?php endif; ?>
		</div>
	</header>

	<?php if ( $sa_th_count > 0 ) : ?>
	<section class="sa-tarin-toolbar" aria-label="جست‌وجو و فیلتر چهره‌ها">

		<div class="sa-tarin-search" role="search">
			<span class="sa-tarin-search__icon" aria-hidden="true">
				<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" focusable="false">
					<circle cx="11" cy="11" r="7"></circle>
					<path d="m21 21-4.3-4.3"></path>
				</svg>
			</span>
			<input
				type="search"
				id="sa-tarin-search"
				class="sa-tarin-search__input"
				placeholder="جست‌وجوی نام یا شهر"
				aria-label="جست‌وجو در میان چهره‌ها"
				autocomplete="off"
				spellcheck="false"
			/>
			<button
				type="button"
				id="sa-tarin-search-clear"
				class="sa-tarin-search__clear"
				aria-label="پاک کردن متن جست‌وجو"
				hidden
			>
				<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">
					<path d="M18 6 6 18"></path>
					<path d="m6 6 12 12"></path>
				</svg>
			</button>
		</div>

		<?php
		$sa_th_eras = array(
			'all'  => array(
				'label' => 'همه',
				'count' => $sa_th_count,
			),
			'pre'  => array(
				'label' => 'پیش از انقلاب',
				'count' => isset( $sa_th_era_cnt['pre'] ) ? (int) $sa_th_era_cnt['pre'] : 0,
			),
			'post' => array(
				'label' => 'پس از انقلاب',
				'count' => isset( $sa_th_era_cnt['post'] ) ? (int) $sa_th_era_cnt['post'] : 0,
			),
		);
		?>
		<div class="sa-tarin-filter-row sa-tarin-filter-row--era">
			<span class="sa-tarin-filter-label" id="sa-tarin-lbl-era">دوره زمانی:</span>
			<div class="sa-tarin-chips" role="group" aria-labelledby="sa-tarin-lbl-era">
				<?php foreach ( $sa_th_eras as $sa_th_ek => $sa_th_em ) : ?>
				<button
					type="button"
					class="sa-tarin-chip sa-tarin-chip--era"
					aria-pressed="<?php echo 'all' === $sa_th_ek ? 'true' : 'false'; ?>"
					data-era="<?php echo esc_attr( $sa_th_ek ); ?>"
				>
					<span><?php echo esc_html( $sa_th_em['label'] ); ?></span>
					<?php if ( $sa_th_em['count'] > 0 ) : ?>
						<span class="sa-tarin-chip__n"><?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_em['count'] ) ); ?></span>
					<?php endif; ?>
				</button>
				<?php endforeach; ?>
			</div>
		</div>

		<?php if ( ! empty( $sa_th_fields ) ) : ?>
		<div class="sa-tarin-filter-row sa-tarin-filter-row--field">
			<span class="sa-tarin-filter-label" id="sa-tarin-lbl-field">حوزه فعالیت:</span>
			<div class="sa-tarin-chips sa-tarin-chips--scroll" role="group" aria-labelledby="sa-tarin-lbl-field">
				<button type="button" class="sa-tarin-chip sa-tarin-chip--field" aria-pressed="true" data-field="all">
					<span>همه حوزه‌ها</span>
					<span class="sa-tarin-chip__n"><?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_count ) ); ?></span>
				</button>
				<?php foreach ( $sa_th_fields as $sa_th_fname => $sa_th_fcnt ) : ?>
				<button type="button" class="sa-tarin-chip sa-tarin-chip--field" aria-pressed="false" data-field="<?php echo esc_attr( $sa_th_fname ); ?>">
					<span><?php echo esc_html( $sa_th_fname ); ?></span>
					<span class="sa-tarin-chip__n"><?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_fcnt ) ); ?></span>
				</button>
				<?php endforeach; ?>
			</div>
		</div>
		<?php endif; ?>

		<div class="sa-tarin-filter-row sa-tarin-filter-row--prov">
			<span class="sa-tarin-filter-label" id="sa-tarin-lbl-prov">استان:</span>
			<label class="screen-reader-text" for="sa-tarin-prov-select">انتخاب استان</label>
			<select id="sa-tarin-prov-select" class="sa-tarin-prov-select">
				<option value="__all__">همهٔ استان‌ها (<?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_count ) ); ?> چهره)</option>
				<?php foreach ( $sa_th_grouped as $sa_th_prov => $sa_th_cities ) : ?>
					<?php
					$sa_th_pn = 0;
					foreach ( $sa_th_cities as $sa_th_list ) {
						$sa_th_pn += count( $sa_th_list );
					}
					?>
					<option value="<?php echo esc_attr( $sa_th_prov ); ?>"><?php echo esc_html( $sa_th_prov . ' (' . sa_tarin_ha_fa_num( (string) $sa_th_pn ) . ')' ); ?></option>
				<?php endforeach; ?>
			</select>
			<div class="sa-tarin-chips sa-tarin-chips--scroll" role="group" aria-labelledby="sa-tarin-lbl-prov">
				<button type="button" class="sa-tarin-chip sa-tarin-chip--prov" aria-pressed="true" data-prov="all">
					<span>همه استان‌ها</span>
					<span class="sa-tarin-chip__n"><?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_count ) ); ?></span>
				</button>
				<?php foreach ( $sa_th_grouped as $sa_th_prov => $sa_th_cities ) : ?>
					<?php
					$sa_th_n = 0;
					foreach ( $sa_th_cities as $sa_th_list ) {
						$sa_th_n += count( $sa_th_list );
					}
					?>
				<button type="button" class="sa-tarin-chip sa-tarin-chip--prov" aria-pressed="false" data-prov="<?php echo esc_attr( $sa_th_prov ); ?>">
					<span><?php echo esc_html( $sa_th_prov ); ?></span>
					<span class="sa-tarin-chip__n"><?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_n ) ); ?></span>
				</button>
				<?php endforeach; ?>
			</div>
		</div>

		<div class="sa-tarin-results-bar">
			<p id="sa-tarin-status" class="sa-tarin-status" role="status" aria-live="polite">
				نمایش <strong><?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_count ) ); ?></strong> چهره
			</p>
			<button type="button" id="sa-tarin-reset-inline" class="sa-tarin-reset-btn" hidden>
				پاک کردن همه فیلترها
			</button>
		</div>

	</section>
	<?php endif; ?>

	<div class="sa-tarin-list" id="sa-tarin-list">

		<?php if ( empty( $sa_th_grouped ) ) : ?>
			<p class="sa-tarin-empty-text">هنوز چهره‌ای ثبت نشده است.</p>
		<?php endif; ?>

		<div id="sa-tarin-empty" class="sa-tarin-empty-state" role="status" aria-live="polite" hidden>
			<div class="sa-tarin-empty-state__icon" aria-hidden="true">
				<svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" focusable="false">
					<circle cx="11" cy="11" r="7"></circle>
					<path d="m21 21-4.3-4.3"></path>
					<path d="M8.5 11h5"></path>
				</svg>
			</div>
			<p class="sa-tarin-empty-state__title">نتیجه‌ای یافت نشد</p>
			<p class="sa-tarin-empty-state__desc">با فیلترها یا عبارت جست‌وجوی فعلی چهره‌ای هم‌خوانی نداشت.</p>
			<button type="button" id="sa-tarin-reset-empty" class="sa-tarin-reset-btn sa-tarin-reset-btn--primary">
				پاک کردن همه فیلترها
			</button>
		</div>

		<?php foreach ( $sa_th_grouped as $sa_th_prov => $sa_th_cities ) : ?>
			<?php
			$sa_th_prov_slug = isset( $sa_th_provs[ $sa_th_prov ] ) ? $sa_th_provs[ $sa_th_prov ] : '';
			$sa_th_prov_url  = $sa_th_prov_slug ? sa_tarin_ha_link( $sa_th_prov_slug, 'province' ) : '';
			$sa_th_prov_n    = 0;
			foreach ( $sa_th_cities as $sa_th_list ) {
				$sa_th_prov_n += count( $sa_th_list );
			}
			?>
		<section class="sa-tarin-prov" data-prov="<?php echo esc_attr( $sa_th_prov ); ?>">
			<h2 class="sa-tarin-prov__h">
				<?php if ( $sa_th_prov_url ) : ?>
					<a class="sa-tarin-prov__link" href="<?php echo esc_url( $sa_th_prov_url ); ?>"><?php echo esc_html( $sa_th_prov ); ?></a>
				<?php else : ?>
					<span class="sa-tarin-prov__plain"><?php echo esc_html( $sa_th_prov ); ?></span>
				<?php endif; ?>
				<span class="sa-tarin-prov__count" data-total="<?php echo esc_attr( (string) $sa_th_prov_n ); ?>">
					<?php echo esc_html( sa_tarin_ha_fa_num( (string) $sa_th_prov_n ) ); ?> چهره
				</span>
			</h2>

			<?php foreach ( $sa_th_cities as $sa_th_city => $sa_th_people ) : ?>
				<?php
				$sa_th_cty_slug = isset( $sa_th_counties[ $sa_th_city ] ) ? $sa_th_counties[ $sa_th_city ] : '';
				$sa_th_cty_href = $sa_th_cty_slug ? sa_tarin_ha_link( $sa_th_cty_slug, 'city' ) : '';
				?>
			<div class="sa-tarin-county" data-county="<?php echo esc_attr( $sa_th_city ); ?>">
				<h3 class="sa-tarin-county__h">
					<?php if ( $sa_th_cty_href ) : ?>
						<span>شهرستان</span>
						<a class="sa-tarin-county__link" href="<?php echo esc_url( $sa_th_cty_href ); ?>"><?php echo esc_html( $sa_th_city ); ?></a>
					<?php else : ?>
						<span>شهرستان <?php echo esc_html( $sa_th_city ); ?></span>
					<?php endif; ?>
				</h3>

				<div class="sa-tarin-grid">

					<?php foreach ( $sa_th_people as $sa_th_p ) : ?>
						<?php
						$sa_th_src       = function_exists( 'sa_tarin_ha_source' ) ? sa_tarin_ha_source( $sa_th_p ) : ( $sa_th_p['source'] ?? '' );
						$sa_th_src_label = function_exists( 'sa_tarin_ha_source_label' ) ? sa_tarin_ha_source_label( $sa_th_src ) : 'ویکی‌پدیا';
						$sa_th_theme     = ! empty( $sa_th_p['theme'] ) ? (string) $sa_th_p['theme'] : 'football';
						$sa_th_img       = function_exists( 'sa_tarin_ha_person_image' ) ? sa_tarin_ha_person_image( $sa_th_p ) : array( 'url' => '', 'alt' => '' );
						$sa_th_initials  = function_exists( 'sa_tarin_ha_initials' ) ? sa_tarin_ha_initials( $sa_th_p['name'] ) : '';
						$sa_th_county    = ! empty( $sa_th_p['county_name'] ) ? (string) $sa_th_p['county_name'] : $sa_th_city;
						$sa_th_same      = function_exists( 'sa_tarin_ha_is_same_place' )
							? sa_tarin_ha_is_same_place( $sa_th_p['city'], $sa_th_county )
							: ( $sa_th_p['city'] === $sa_th_county );
						$sa_th_city_link = ! empty( $sa_th_p['city_url'] )
							? (string) $sa_th_p['city_url']
							: ( ! empty( $sa_th_p['county_url'] ) ? (string) $sa_th_p['county_url'] : '' );
						$sa_th_cty_in_nm = '' !== $sa_th_county && false !== strpos(
							sa_tarin_ha_normalize_text( $sa_th_p['city'] ),
							sa_tarin_ha_normalize_text( $sa_th_county )
						);
						$sa_th_honor_txt = ! empty( $sa_th_p['honor'] ) ? wp_strip_all_tags( $sa_th_p['honor'] ) : '';
						$sa_th_haystack  = trim(
							implode(
								' ',
								array(
									$sa_th_p['name'],
									$sa_th_p['province'],
									$sa_th_county,
									$sa_th_p['city'],
									$sa_th_p['field'],
									$sa_th_honor_txt,
									! empty( $sa_th_p['born'] ) ? $sa_th_p['born'] : '',
								)
							)
						);
						?>
					<article
						class="sa-person-card sa-tarin-card sa-tarin-card--<?php echo esc_attr( $sa_th_theme ); ?>"
						data-prov="<?php echo esc_attr( $sa_th_p['province'] ); ?>"
						data-county="<?php echo esc_attr( $sa_th_county ); ?>"
						data-field="<?php echo esc_attr( $sa_th_p['field'] ); ?>"
						data-era="<?php echo esc_attr( ! empty( $sa_th_p['era'] ) ? (string) $sa_th_p['era'] : '' ); ?>"
						data-search="<?php echo esc_attr( $sa_th_haystack ); ?>"
					>
						<?php if ( '' !== $sa_th_img['url'] ) : ?>
						<div class="sa-tarin-card__media">
							<img
								class="sa-tarin-card__img"
								src="<?php echo esc_url( $sa_th_img['url'] ); ?>"
								alt="<?php echo esc_attr( $sa_th_img['alt'] ); ?>"
								width="72"
								height="72"
								loading="lazy"
								decoding="async"
							/>
						</div>
						<?php else : ?>
						<div class="sa-tarin-card__media sa-tarin-card__media--fallback" aria-hidden="true">
							<span class="sa-tarin-avatar__glyph">
								<svg viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="3.2" focusable="false">
									<?php
									// مسیر SVG از فهرست ثابت داخلی می‌آید.
									echo sa_tarin_ha_glyph( $sa_th_theme ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
									?>
								</svg>
							</span>
							<span class="sa-tarin-avatar__initials"><?php echo esc_html( $sa_th_initials ); ?></span>
						</div>
						<?php endif; ?>

						<div class="sa-tarin-card__body">
							<div class="sa-tarin-card__head">
								<h4 class="sa-tarin-card__name"><?php echo esc_html( $sa_th_p['name'] ); ?></h4>
								<span class="sa-tarin-badge sa-tarin-badge--<?php echo esc_attr( $sa_th_theme ); ?>">
									<?php echo esc_html( $sa_th_p['field'] ); ?>
								</span>
							</div>

							<?php if ( ! empty( $sa_th_p['honor'] ) ) : ?>
							<p class="sa-tarin-card__honor">
								<?php
								echo wp_kses( $sa_th_p['honor'], array( 'b' => array(), 'strong' => array() ) );
								?>
							</p>
							<?php endif; ?>

							<div class="sa-tarin-card__meta">
								<span class="sa-tarin-meta__birth">
									<span class="sa-tarin-meta__label">زادگاه:</span>
									<?php if ( '' !== $sa_th_city_link ) : ?>
										<a class="sa-tarin-meta__link" href="<?php echo esc_url( $sa_th_city_link ); ?>"><?php echo esc_html( $sa_th_p['city'] ); ?></a>
									<?php else : ?>
										<span class="sa-tarin-meta__plain"><?php echo esc_html( $sa_th_p['city'] ); ?></span>
									<?php endif; ?>
									<?php if ( ! $sa_th_same && ! $sa_th_cty_in_nm ) : ?>
										<span class="sa-tarin-meta__sub">(<?php echo esc_html( $sa_th_county ); ?>)</span>
									<?php endif; ?>
								</span>

								<?php if ( ! empty( $sa_th_p['born'] ) ) : ?>
									<span class="sa-tarin-meta__sep" aria-hidden="true">·</span>
									<span class="sa-tarin-meta__years">
										<?php
										if ( ! empty( $sa_th_p['died'] ) ) {
											echo esc_html( $sa_th_p['born'] . ' – ' . $sa_th_p['died'] );
										} else {
											echo esc_html( $sa_th_p['born'] );
										}
										?>
									</span>
								<?php endif; ?>

								<?php if ( '' !== $sa_th_src ) : ?>
									<span class="sa-tarin-meta__sep" aria-hidden="true">·</span>
									<a
										class="sa-tarin-meta__wiki"
										href="<?php echo esc_url( $sa_th_src ); ?>"
										target="_blank"
										rel="noopener noreferrer"
										aria-label="<?php echo esc_attr( $sa_th_src_label . ' ' . $sa_th_p['name'] ); ?>"
									><?php echo esc_html( $sa_th_src_label ); ?> <span aria-hidden="true">↗</span></a>
								<?php endif; ?>
							</div>
						</div>
					</article>
					<?php endforeach; ?>

				</div>
			</div>
			<?php endforeach; ?>
		</section>
		<?php endforeach; ?>

	</div>
</main>

<?php
get_footer();

<?php
/**
 * Shareable county radar ranking cards (v3 — 1080×1080 WebP).
 *
 * - Assets are pre-rendered at build time by `tools/county-cards/generate.mjs`
 *   into `assets/img/county-cards/{slug}.webp` alongside the PHP lookup manifest
 *   `data/county-cards-manifest.php` (zero Imagick / ar-php / ACF / runtime CPU).
 * - Used in two standard, non-disruptive places:
 *   1. `inc/seo.php` — high-contrast `og:image` / `twitter:image` (1080×1080 WebP)
 *      on county (`city`) pages that do not have a real featured photo.
 *   2. `single-city.php` — a clean, responsive card-preview + share/download
 *      section immediately below `sa_rankings_county_section()`, letting visitors
 *      save the card or send it directly to Instagram Stories/Posts, Telegram,
 *      WhatsApp, Eitaa, etc. without altering the hero, facts, or prose layout.
 *
 * @package Sarzaminaryan_Child
 * @since   2.55.20
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Load and cache the pre-generated county card manifest.
 *
 * @return array<string,array<string,mixed>>
 */
function sa_county_radar_card_manifest() {
	static $manifest = null;
	if ( null !== $manifest ) {
		return $manifest;
	}
	$file = trailingslashit( get_stylesheet_directory() ) . 'data/county-cards-manifest.php';
	if ( is_readable( $file ) ) {
		$loaded   = include $file;
		$manifest = is_array( $loaded ) ? $loaded : array();
	} else {
		$manifest = array();
	}
	return $manifest;
}

/**
 * Convert ASCII digits to Persian digits.
 *
 * @param int|string $value Value containing digits.
 * @return string
 */
function sa_county_radar_card_fa_digits( $value ) {
	return strtr(
		(string) $value,
		array(
			'0' => '۰',
			'1' => '۱',
			'2' => '۲',
			'3' => '۳',
			'4' => '۴',
			'5' => '۵',
			'6' => '۶',
			'7' => '۷',
			'8' => '۸',
			'9' => '۹',
		)
	);
}

/**
 * Resolve the dataset/card slug for a county (`city`) post ID.
 *
 * Reuses the theme's existing `sa_county_of_post()` and
 * `sa_rankings_dataset_slug()` so slugs like `tehran` → `tehran-city` match.
 *
 * @param int $post_id Post ID.
 * @return string Card slug, or empty string if not a county post or no match.
 */
function sa_county_radar_card_slug( $post_id = 0 ) {
	$post_id = $post_id ? (int) $post_id : (int) get_the_ID();
	if ( $post_id <= 0 ) {
		return '';
	}
	if ( function_exists( 'get_post_type' ) && 'city' !== get_post_type( $post_id ) ) {
		return '';
	}

	$slug = '';
	if ( function_exists( 'sa_county_of_post' ) ) {
		$row = sa_county_of_post( $post_id );
		if ( is_array( $row ) && ! empty( $row['slug'] ) ) {
			$slug = (string) $row['slug'];
		}
	}
	if ( '' === $slug && function_exists( 'get_post_field' ) ) {
		$slug = (string) get_post_field( 'post_name', $post_id );
	}
	$slug = strtolower( trim( $slug ) );
	if ( '' === $slug ) {
		return '';
	}

	$manifest = sa_county_radar_card_manifest();
	if ( isset( $manifest[ $slug ] ) ) {
		return $slug;
	}
	if ( function_exists( 'sa_rankings_dataset_slug' ) ) {
		$mapped = (string) sa_rankings_dataset_slug( 'county', $slug );
		if ( '' !== $mapped && isset( $manifest[ $mapped ] ) ) {
			return $mapped;
		}
	}
	if ( isset( $manifest[ $slug . '-city' ] ) ) {
		return $slug . '-city';
	}
	return '';
}

/**
 * Return verified metadata and URLs for a county's pre-rendered radar card.
 *
 * @param int|string $post_or_slug County post ID or direct dataset slug.
 * @return array<string,mixed>|null Card info array, or null when missing on disk.
 */
function sa_county_radar_card_info( $post_or_slug = 0 ) {
	$manifest = sa_county_radar_card_manifest();
	if ( empty( $manifest ) ) {
		return null;
	}

	if ( is_string( $post_or_slug ) && ! ctype_digit( $post_or_slug ) ) {
		$slug = strtolower( trim( $post_or_slug ) );
		if ( ! isset( $manifest[ $slug ] ) && function_exists( 'sa_rankings_dataset_slug' ) ) {
			$slug = (string) sa_rankings_dataset_slug( 'county', $slug );
		}
	} else {
		$slug = sa_county_radar_card_slug( (int) $post_or_slug );
	}

	if ( '' === $slug || ! isset( $manifest[ $slug ] ) ) {
		return null;
	}

	$rel  = 'assets/img/county-cards/' . $slug . '.webp';
	$path = trailingslashit( get_stylesheet_directory() ) . $rel;
	if ( ! is_file( $path ) ) {
		return null;
	}

	$meta = $manifest[ $slug ];
	$url  = trailingslashit( get_stylesheet_directory_uri() ) . $rel;
	$ver  = filemtime( $path );
	if ( false === $ver && defined( 'SA_CHILD_VERSION' ) ) {
		$ver = SA_CHILD_VERSION;
	}
	if ( $ver ) {
		$url = add_query_arg( 'v', (string) $ver, $url );
	}

	$alt = sprintf(
		'کارت رتبهٔ شهرستان %1$s در ایران — رتبهٔ %2$s از %3$s (شاخص ترکیبی SIS) و رتبهٔ %4$s در استان %5$s',
		$meta['name'],
		sa_county_radar_card_fa_digits( $meta['sis_rank'] ),
		sa_county_radar_card_fa_digits( $meta['sis_total'] ),
		sa_county_radar_card_fa_digits( $meta['prov_rank'] ),
		$meta['province_name']
	);

	return array(
		'slug'   => $slug,
		'url'    => $url,
		'path'   => $path,
		'width'  => 1080,
		'height' => 1080,
		'mime'   => 'image/webp',
		'alt'    => $alt,
		'meta'   => $meta,
	);
}

/**
 * Print the clean shareable county radar card section on `single-city.php`.
 *
 * Uses existing theme Tailwind utility tokens (`bg-surface`, `border-line`,
 * `text-ink`, `text-ochre`, `text-petrol`) so it never disrupts the page rhythm.
 *
 * @param int $post_id County post ID.
 * @return void
 */
function sa_county_radar_card_section( $post_id = 0 ) {
	$post_id = $post_id ? (int) $post_id : (int) get_the_ID();
	$card    = sa_county_radar_card_info( $post_id );
	if ( ! $card ) {
		return;
	}

	$meta      = $card['meta'];
	$permalink = get_permalink( $post_id );
	$sis_fa    = sa_county_radar_card_fa_digits( $meta['sis_rank'] );
	$total_fa  = sa_county_radar_card_fa_digits( $meta['sis_total'] );
	$prov_fa   = sa_county_radar_card_fa_digits( $meta['prov_rank'] );
	$ptot_fa   = sa_county_radar_card_fa_digits( $meta['prov_total'] );
	$pop_fa    = sa_county_radar_card_fa_digits( $meta['pop_rank'] );
	$score_fa  = str_replace( '.', '٫', sa_county_radar_card_fa_digits( number_format( (float) $meta['sis_score'], 1, '.', '' ) ) );

	$share_text = sprintf(
		'رتبهٔ شهرستان %1$s در بین %2$s شهرستان ایران: %3$s (شاخص ترکیبی SIS: %4$s از ۱۰۰) | رتبهٔ %5$s از %6$s در استان %7$s',
		$meta['name'],
		$total_fa,
		$sis_fa,
		$score_fa,
		$prov_fa,
		$ptot_fa,
		$meta['province_name']
	);
	$tg_url     = 'https://t.me/share/url?url=' . rawurlencode( (string) $permalink ) . '&text=' . rawurlencode( $share_text );
	$dl_name    = 'sarzaminaryan-' . $card['slug'] . '.webp';

	static $js_printed = false;
	?>
	<section id="rank-card-section" aria-labelledby="rank-card-heading" class="scroll-mt-32 bg-surface rounded-3xl border border-line p-5 sm:p-7 lg:p-8 shadow-sm">
		<div class="grid grid-cols-1 md:grid-cols-12 gap-6 lg:gap-8 items-center">
			<div class="md:col-span-5 lg:col-span-5">
				<figure class="m-0">
					<a href="<?php echo esc_url( $card['url'] ); ?>" target="_blank" rel="noopener" class="block overflow-hidden rounded-2xl border border-line shadow-sm bg-slate-950 focus:outline-none focus:ring-2 focus:ring-petrol" aria-label="<?php echo esc_attr( 'نمایش بزرگ ' . $card['alt'] ); ?>">
						<img
							src="<?php echo esc_url( $card['url'] ); ?>"
							alt="<?php echo esc_attr( $card['alt'] ); ?>"
							width="1080"
							height="1080"
							loading="lazy"
							decoding="async"
							class="w-full h-auto block aspect-square object-cover"
						/>
					</a>
					<figcaption class="sr-only"><?php echo esc_html( $share_text ); ?></figcaption>
				</figure>
			</div>

			<div class="md:col-span-7 lg:col-span-7 space-y-4">
				<div class="space-y-1.5">
					<span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-ochreSoft text-ochre text-xs font-bold">
						کارت آمادهٔ اشتراک‌گذاری · ۱۰۸۰×۱۰۸۰
					</span>
					<h2 id="rank-card-heading" class="text-xl sm:text-2xl font-extrabold text-ink leading-snug">
						<?php echo esc_html( 'نمودار رتبهٔ شهرستان ' . $meta['name'] . ' را به اشتراک بگذارید' ); ?>
					</h2>
					<p class="text-sm text-muted leading-relaxed">
						<?php
						echo esc_html(
							sprintf(
								'رتبهٔ نهایی در ایران: %1$s از %2$s · جایگاه در استان %3$s: %4$s از %5$s · رتبهٔ جمعیت کشور: %6$s. تصویر با اندازهٔ استاندارد مربع آمادهٔ استوری، پست اینستاگرام، تلگرام و واتساپ است.',
								$sis_fa,
								$total_fa,
								$meta['province_name'],
								$prov_fa,
								$ptot_fa,
								$pop_fa
							)
						);
						?>
					</p>
				</div>

				<div class="flex flex-wrap items-center gap-2.5 pt-1" data-sa-radar-card>
					<button
						type="button"
						data-sa-card-share
						data-card-url="<?php echo esc_url( $card['url'] ); ?>"
						data-card-filename="<?php echo esc_attr( $dl_name ); ?>"
						data-card-title="<?php echo esc_attr( 'رتبهٔ شهرستان ' . $meta['name'] . ' | سرزمین آریان' ); ?>"
						data-card-text="<?php echo esc_attr( $share_text ); ?>"
						data-card-page="<?php echo esc_url( (string) $permalink ); ?>"
						class="inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-petrol text-white text-sm font-bold hover:opacity-95 transition-opacity cursor-pointer"
					>
						<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5" r="3"></circle><circle cx="6" cy="12" r="3"></circle><circle cx="18" cy="19" r="3"></circle><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"></line><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"></line></svg>
						<span>اشتراک‌گذاری عکس (استوری / پست)</span>
					</button>

					<a
						href="<?php echo esc_url( $card['url'] ); ?>"
						download="<?php echo esc_attr( $dl_name ); ?>"
						class="inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-ochreSoft text-ink border border-ochre/40 text-sm font-bold hover:bg-ochre/20 transition-colors"
					>
						<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
						<span>دانلود تصویر</span>
					</a>

					<a
						href="<?php echo esc_url( $tg_url ); ?>"
						target="_blank"
						rel="noopener nofollow"
						class="inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-slate-100 text-ink border border-line text-sm font-bold hover:bg-slate-200/70 transition-colors"
					>
						<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="22" y1="2" x2="11" y2="13"></line><polygon points="22 2 15 22 11 13 2 9 22 2"></polygon></svg>
						<span>ارسال به تلگرام</span>
					</a>

					<button
						type="button"
						data-sa-card-copy="<?php echo esc_url( (string) $permalink ); ?>"
						class="inline-flex items-center justify-center gap-2 px-3.5 py-2.5 rounded-xl bg-surface text-muted border border-line text-sm font-bold hover:text-ink hover:bg-slate-100 transition-colors cursor-pointer"
					>
						<span>کپی لینک</span>
					</button>
				</div>
				<p class="text-[11px] text-muted" data-sa-card-status role="status" aria-live="polite"></p>
			</div>
		</div>
	</section>
	<?php
	if ( ! $js_printed ) {
		$js_printed = true;
		?>
		<script>
		(function () {
			if (window.__saRadarCardInit) return;
			window.__saRadarCardInit = true;
			function setStatus(btn, msg) {
				var sec = btn.closest('section');
				var st = sec ? sec.querySelector('[data-sa-card-status]') : null;
				if (!st) return;
				st.textContent = msg;
				setTimeout(function () { if (st.textContent === msg) st.textContent = ''; }, 3200);
			}
			document.addEventListener('click', function (e) {
				var copyBtn = e.target.closest('[data-sa-card-copy]');
				if (copyBtn) {
					var url = copyBtn.getAttribute('data-sa-card-copy') || window.location.href;
					if (navigator.clipboard && navigator.clipboard.writeText) {
						navigator.clipboard.writeText(url).then(function () {
							setStatus(copyBtn, 'لینک صفحه کپی شد.');
						}).catch(function () {});
					}
					return;
				}
				var shareBtn = e.target.closest('[data-sa-card-share]');
				if (!shareBtn) return;
				var cardUrl = shareBtn.getAttribute('data-card-url') || '';
				var fileName = shareBtn.getAttribute('data-card-filename') || 'county-card.webp';
				var title = shareBtn.getAttribute('data-card-title') || document.title;
				var text = shareBtn.getAttribute('data-card-text') || '';
				var page = shareBtn.getAttribute('data-card-page') || window.location.href;
				if (navigator.share) {
					fetch(cardUrl).then(function (r) { return r.blob(); }).then(function (blob) {
						var file = new File([blob], fileName, { type: blob.type || 'image/webp' });
						if (navigator.canShare && navigator.canShare({ files: [file] })) {
							return navigator.share({ title: title, text: text, url: page, files: [file] });
						}
						return navigator.share({ title: title, text: text, url: page });
					}).catch(function (err) {
						if (err && err.name === 'AbortError') return;
						setStatus(shareBtn, 'برای اشتراک‌گذاری مستقیم، از دکمهٔ دانلود تصویر استفاده کنید.');
					});
				} else if (navigator.clipboard && navigator.clipboard.writeText) {
					navigator.clipboard.writeText(text + '\n' + page).then(function () {
						setStatus(shareBtn, 'متن و لینک کپی شد؛ برای عکس از دکمهٔ دانلود استفاده کنید.');
					}).catch(function () {});
				}
			});
		})();
		</script>
		<?php
	}
}

/**
 * Shortcode `[sa_county_card]` (optional slug attribute; defaults to current post).
 *
 * @param array|string $atts Shortcode attributes.
 * @return string
 */
function sa_county_radar_card_shortcode( $atts ) {
	$atts = shortcode_atts( array( 'slug' => '' ), $atts, 'sa_county_card' );
	ob_start();
	if ( '' !== $atts['slug'] ) {
		$card = sa_county_radar_card_info( (string) $atts['slug'] );
		if ( $card ) {
			echo '<figure class="sa-county-card-embed" style="max-width:480px;margin:1.25rem auto;"><img src="' . esc_url( $card['url'] ) . '" alt="' . esc_attr( $card['alt'] ) . '" width="1080" height="1080" loading="lazy" decoding="async" style="width:100%;height:auto;border-radius:1rem;display:block;" /></figure>';
		}
	} else {
		sa_county_radar_card_section( (int) get_the_ID() );
	}
	return (string) ob_get_clean();
}
add_shortcode( 'sa_county_card', 'sa_county_radar_card_shortcode' );

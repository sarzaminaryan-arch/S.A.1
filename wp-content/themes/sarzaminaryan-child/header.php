<?php
/**
 * Header — Sarzamin Aryan, 2026 design refresh.
 *
 * Reproduces the sticky top bar of the approved mockups (home / province /
 * county / attraction). Brand colours come from the active palette that
 * `inc/design-2026.php` puts on <body>, so the same markup serves all four
 * page designs.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

// Safety switch: with the 2026 design off, render the previous header verbatim.
if ( function_exists( 'sa_2026_render_legacy' ) && sa_2026_render_legacy( 'header' ) ) {
	return;
}

$sa_brand = function_exists( 'sa_brand_name' ) ? sa_brand_name() : get_bloginfo( 'name' );
/*
 * v2.50.32 (دستور مالک): تگ‌لاین هدر «رتبه‌بندی و مقایسهٔ شهرهای ایران» است و
 * لوگوی رسمی فوتر (لاک‌آپ تیره روی سطح روشن) هم به هدر آمده — با همان نقطهٔ
 * قرمزِ چشمک‌زن و نامِ «سرزمین آریان» جلوی آن. لوگو از همان تابعِ سئو می‌آید؛
 * هیچ لوگویی بازکشیده نمی‌شود (قاعدهٔ برند).
 */
$sa_tagline = 'رتبه‌بندی و مقایسهٔ شهرهای ایران';
$sa_logo    = function_exists( 'sa_brand_logo' ) ? sa_brand_logo( 'dark', 600 ) : array( 'url' => '', 'width' => 72, 'height' => 30 );
$sa_nav     = function_exists( 'sa_2026_nav_items' ) ? sa_2026_nav_items() : array();
$sa_mob_nav = function_exists( 'sa_2026_mobile_nav_groups' ) ? sa_2026_mobile_nav_groups() : array( 'primary' => $sa_nav, 'secondary' => array() );
$sa_cta     = function_exists( 'sa_2026_experience_cta' ) ? sa_2026_experience_cta() : array( 'label' => 'ثبت تجربه', 'url' => '#' );
?><!doctype html>
<html <?php language_attributes(); ?>>
<head>
	<meta charset="<?php bloginfo( 'charset' ); ?>">
	<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
	<?php wp_head(); ?>
</head>

<body <?php body_class(); ?>>
<?php wp_body_open(); ?>

<a class="skip-link screen-reader-text" href="#primary">پرش به محتوا</a>

<header class="sa-site-header sticky top-0 z-50 bg-surface/95 backdrop-blur-md border-b border-line">
	<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-3">

		<a class="sa-hf-brand" href="<?php echo esc_url( home_url( '/' ) ); ?>" rel="home" aria-label="<?php echo esc_attr( $sa_brand . ' — ' . $sa_tagline ); ?>">
			<?php if ( '' !== $sa_logo['url'] ) : ?>
				<img
					class="sa-hf-brand__logo"
					src="<?php echo esc_url( $sa_logo['url'] ); ?>"
					alt="<?php echo esc_attr( $sa_brand ); ?>"
					width="<?php echo (int) round( $sa_logo['width'] / 8 ); ?>"
					height="<?php echo (int) round( $sa_logo['height'] / 8 ); ?>"
					decoding="async">
			<?php endif; ?>
			<span class="sa-hf-brand__dot" aria-hidden="true"></span>
			<span class="sa-hf-brand__text block">
				<strong><?php echo esc_html( $sa_brand ); ?></strong>
				<span><?php echo esc_html( $sa_tagline ); ?></span>
			</span>
		</a>

		<nav aria-label="منوی اصلی" class="hidden lg:flex items-center gap-4 xl:gap-5 text-[13px] xl:text-sm font-semibold text-slate-700 whitespace-nowrap">
			<?php foreach ( $sa_nav as $sa_item ) : ?>
				<?php $sa_children = ! empty( $sa_item['children'] ) ? (array) $sa_item['children'] : array(); ?>
				<?php if ( $sa_children ) : ?>
					<div class="relative">
						<button type="button" class="sa-nav-accordion inline-flex items-center gap-1.5 <?php echo ! empty( $sa_item['active'] ) ? 'text-petrol font-bold border-b-2 border-ochre py-2' : 'hover:text-petrol transition-colors py-2'; ?>"
							data-sa-accordion aria-expanded="false" aria-controls="sa-nav-submenu-<?php echo esc_attr( $sa_item['key'] ); ?>"
							<?php echo ! empty( $sa_item['active'] ) ? 'aria-current="page"' : ''; ?>>
							<?php echo esc_html( $sa_item['label'] ); ?>
							<span class="sa-nav-accordion__plus" aria-hidden="true">+</span>
						</button>
						<ul class="sa-nav-submenu" id="sa-nav-submenu-<?php echo esc_attr( $sa_item['key'] ); ?>" role="list" hidden>
							<li><a href="<?php echo esc_url( $sa_item['url'] ); ?>" class="sa-nav-submenu__link sa-nav-submenu__all"><?php echo esc_html( 'rankings' === $sa_item['key'] ? 'همهٔ رتبه‌بندی‌ها' : $sa_item['label'] ); ?></a></li>
							<?php foreach ( $sa_children as $sa_child ) : ?>
								<li><a href="<?php echo esc_url( $sa_child['url'] ); ?>" class="sa-nav-submenu__link<?php echo ! empty( $sa_child['active'] ) ? ' is-active' : ''; ?>"><?php echo esc_html( $sa_child['label'] ); ?></a></li>
							<?php endforeach; ?>
						</ul>
					</div>
				<?php else : ?>
					<a href="<?php echo esc_url( $sa_item['url'] ); ?>"
						class="<?php echo ! empty( $sa_item['active'] ) ? 'text-petrol font-bold border-b-2 border-ochre py-2' : 'hover:text-petrol transition-colors py-2'; ?>"
						<?php echo ! empty( $sa_item['active'] ) ? 'aria-current="page"' : ''; ?>>
						<?php echo esc_html( $sa_item['label'] ); ?>
					</a>
				<?php endif; ?>
			<?php endforeach; ?>
		</nav>

		<div class="flex items-center gap-2">
			<button type="button"
				class="hidden sm:inline-flex items-center gap-1.5 text-xs sm:text-sm font-semibold bg-ochreSoft text-ochre hover:bg-ochre hover:text-white border border-ochre/30 px-3.5 py-2 rounded-xl transition-colors"
				data-sa-open-experience
				aria-haspopup="dialog">
				<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
					<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/>
				</svg>
				<span><?php echo esc_html( $sa_cta['label'] ); ?></span>
			</button>

			<button type="button"
				class="sa-nav-toggle lg:hidden w-10 h-10 rounded-xl border border-line bg-surface text-petrol flex items-center justify-center"
				data-sa-toggle-nav
				aria-controls="sa-mobile-nav"
				aria-expanded="false">
				<span class="screen-reader-text">منو</span>
				<span class="sa-nav-toggle__bars" aria-hidden="true">
					<span></span>
					<span></span>
					<span></span>
				</span>
			</button>

			<?php
			/*
			 * Owner 2026-11-22: «گوشهٔ بالای سمت چپ یک علامت سرچ و جست‌وجو بذار.»
			 * In an RTL row this button is the last child, so it sits at the far left of
			 * the header — on every page, next to the «ثبت تجربه» CTA. It opens the
			 * search bar below the header (Esc closes it, «/» opens it).
			 */
			?>
			<button type="button"
				class="sa-hf-searchbtn"
				data-sa-hsearch-toggle
				aria-controls="sa-hf-search"
				aria-expanded="false"
				aria-label="جست‌وجو در سرزمین آریان">
				<span class="screen-reader-text">جست‌وجو در سایت</span>
				<svg fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
					<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-4.35-4.35M17 10.5a6.5 6.5 0 11-13 0 6.5 6.5 0 0113 0z"/>
				</svg>
			</button>
		</div>
	</div>

	<div id="sa-hf-search" class="sa-hf-search hidden" data-sa-hsearch-panel>
		<form role="search" method="get" action="<?php echo esc_url( home_url( '/' ) ); ?>" class="sa-hf-search__form">
			<label class="screen-reader-text" for="sa-hf-search-input">جست‌وجو در سرزمین آریان</label>
			<input id="sa-hf-search-input" class="sa-hf-search__input" type="search" name="s"
				value="<?php echo esc_attr( get_search_query() ); ?>" placeholder="استان، شهرستان یا دیدنی…"
				autocomplete="off" enterkeyhint="search" data-sa-hsearch-input>
			<button type="submit" class="sa-hf-search__submit">
				<svg fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
					<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-4.35-4.35M17 10.5a6.5 6.5 0 11-13 0 6.5 6.5 0 0113 0z"/>
				</svg>
				<span>جست‌وجو</span>
			</button>
		</form>
	</div>

</header>

<?php
/*
 * v2.50.24 (۱۴۰۵/۰۹/۲۹): پنل منو عمداً بیرون از <header> نگه داشته می‌شود —
 * هدرِ sticky با backdrop-blur طبق CSS Filter Effects 2 برای فرزندان
 * position:fixed بلاکِ containing می‌سازد؛ top:4rem/bottom:0 داخل باکس
 * ۴rem هدر → ارتفاع صفر → دکمه باز می‌شد ولی منو هرگز رندر نمی‌شد.
 */
?>
	<div id="sa-mobile-nav" class="sa-mobile-glass lg:hidden" hidden aria-hidden="true">
		<div class="sa-mobile-glass__backdrop" data-sa-close-nav aria-hidden="true"></div>
		<div class="sa-mobile-glass__sheet">
			<nav aria-label="منوی موبایل" class="sa-mobile-glass__inner max-w-7xl mx-auto">
				<div class="sa-mobile-glass__head">
					<span class="sa-mobile-glass__eyebrow">دسترسی سریع دانشنامه</span>
					<button type="button" class="sa-mobile-glass__close" data-sa-close-nav aria-label="بستن منو">
						<span aria-hidden="true">✕</span>
					</button>
				</div>

				<form role="search" method="get" action="<?php echo esc_url( home_url( '/' ) ); ?>" class="sa-mobile-glass__search">
					<label class="screen-reader-text" for="sa-mobile-search-input">جست‌وجوی سریع در دانشنامه</label>
					<input id="sa-mobile-search-input" type="search" name="s"
						value="<?php echo esc_attr( get_search_query() ); ?>"
						placeholder="جست‌وجوی استان، شهرستان، دیدنی یا مهارت سفر…"
						autocomplete="off" enterkeyhint="search">
					<button type="submit" aria-label="جست‌وجو">جست‌وجو</button>
				</form>

				<ul class="sa-mobile-glass__grid" role="list">
					<?php foreach ( (array) ( $sa_mob_nav['primary'] ?? array() ) as $sa_item ) : ?>
						<?php $sa_children = ! empty( $sa_item['children'] ) ? (array) $sa_item['children'] : array(); ?>
						<li<?php echo $sa_children ? ' class="sa-mobile-glass__group"' : ''; ?>>
							<?php if ( $sa_children ) : ?>
								<button type="button" class="sa-mobile-glass__card sa-mobile-glass__accordion"
									data-sa-accordion aria-expanded="false" aria-controls="sa-accordion-<?php echo esc_attr( $sa_item['key'] ); ?>"
									<?php echo ! empty( $sa_item['active'] ) ? 'aria-current="page"' : ''; ?>>
									<span class="sa-mobile-glass__card-body">
										<strong class="sa-mobile-glass__card-title"><?php echo esc_html( $sa_item['label'] ); ?></strong>
									</span>
									<span class="sa-mobile-glass__plus" aria-hidden="true">+</span>
								</button>
								<ul class="sa-mobile-glass__children" id="sa-accordion-<?php echo esc_attr( $sa_item['key'] ); ?>" role="list" hidden>
									<li>
										<a href="<?php echo esc_url( $sa_item['url'] ); ?>" class="sa-mobile-glass__child-link sa-mobile-glass__child-link--all">
											<span><?php echo esc_html( 'rankings' === $sa_item['key'] ? 'همهٔ رتبه‌بندی‌ها' : $sa_item['label'] ); ?></span>
											<span class="sa-mobile-glass__card-arrow" aria-hidden="true">←</span>
										</a>
									</li>
									<?php foreach ( $sa_children as $sa_child ) : ?>
										<li>
											<a href="<?php echo esc_url( $sa_child['url'] ); ?>"
												class="sa-mobile-glass__child-link<?php echo ! empty( $sa_child['active'] ) ? ' is-active' : ''; ?>"
												<?php echo ! empty( $sa_child['active'] ) ? 'aria-current="page"' : ''; ?>>
												<span><?php echo esc_html( $sa_child['label'] ); ?></span>
												<span class="sa-mobile-glass__card-arrow" aria-hidden="true">←</span>
											</a>
										</li>
									<?php endforeach; ?>
								</ul>
							<?php else : ?>
								<a href="<?php echo esc_url( $sa_item['url'] ); ?>"
									class="sa-mobile-glass__card<?php echo ! empty( $sa_item['active'] ) ? ' is-active' : ''; ?>"
									<?php echo ! empty( $sa_item['active'] ) ? 'aria-current="page"' : ''; ?>>
									<span class="sa-mobile-glass__card-body">
										<strong class="sa-mobile-glass__card-title"><?php echo esc_html( $sa_item['label'] ); ?></strong>
									</span>
									<span class="sa-mobile-glass__card-arrow" aria-hidden="true">←</span>
								</a>
							<?php endif; ?>
						</li>
					<?php endforeach; ?>
				</ul>

				<div class="sa-mobile-glass__footer">
					<?php if ( ! empty( $sa_mob_nav['secondary'] ) ) : ?>
						<div class="sa-mobile-glass__links">
							<?php foreach ( (array) $sa_mob_nav['secondary'] as $sa_sec ) : ?>
								<a href="<?php echo esc_url( $sa_sec['url'] ); ?>"
									class="sa-mobile-glass__pill<?php echo ! empty( $sa_sec['active'] ) ? ' is-active' : ''; ?>">
									<?php echo esc_html( $sa_sec['label'] ); ?>
								</a>
							<?php endforeach; ?>
						</div>
					<?php endif; ?>
					<button type="button" class="sa-mobile-glass__cta" data-sa-open-experience aria-haspopup="dialog">
						<span><?php echo esc_html( $sa_cta['label'] ); ?></span>
						<span aria-hidden="true">←</span>
					</button>
				</div>
			</nav>
		</div>
	</div>

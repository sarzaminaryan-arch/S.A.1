<?php
/**
 * Guard: the 2026 design refresh stays complete, offline-safe and reversible.
 *
 * Runs without WordPress (plain PHP, like the other theme guards) because the
 * release workflow executes it before packaging a ZIP:
 *
 *   php wp-content/themes/sarzaminaryan-child/tests/test-design-2026.php
 *
 * Covered:
 *   1. the compiled stylesheet, the script, the modal and the palette layer ship;
 *   2. nothing in the theme depends on the Tailwind CDN or Google Fonts;
 *   3. every refreshed template keeps the `sa_2026_render_legacy()` safety switch
 *      and the pre-refresh templates really exist in `legacy/`;
 *   4. owner rules from the briefs: eight attractions per county, deduplicated
 *      neighbour chips, the treasure hub filters and the POI codes.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' ); // Standalone run for the release gate.
}

define( 'SA_DESIGN_DIR', dirname( __DIR__ ) . '/' );

$failures = 0;

/**
 * Assert one condition.
 *
 * @param bool   $condition Condition.
 * @param string $message   Message.
 * @return void
 */
function sa_design_assert( $condition, $message ) {
	global $failures;
	if ( $condition ) {
		return;
	}
	++$failures;
	fwrite( STDERR, "FAIL: {$message}\n" );
}

/**
 * Read a theme file.
 *
 * @param string $relative Path inside the child theme.
 * @return string
 */
function sa_design_file( $relative ) {
	$path = SA_DESIGN_DIR . $relative;
	return is_readable( $path ) ? (string) file_get_contents( $path ) : '';
}

/* 1 — the shipped design layer ------------------------------------------------ */
$css = sa_design_file( 'assets/css/sa-2026.css' );
sa_design_assert( '' !== $css, 'compiled stylesheet exists' );
sa_design_assert( strlen( $css ) > 20000, 'compiled stylesheet is not an empty stub (' . strlen( $css ) . ' bytes)' );

$m3_css  = sa_design_file( 'assets/css/m3.css' );
$home_css = sa_design_file( 'assets/home.css' );
sa_design_assert(
	false !== strpos( $m3_css, '.sa-guide-hero,' )
		&& false !== strpos( $m3_css, '.sa-3d-hero,' )
		&& false !== strpos( $m3_css, '#fff 72%, #f4f4f5' )
		&& false !== strpos( $home_css, 'body.home .sa-fp-hero' )
		&& false !== strpos( $m3_css, '.sa-tarin-head__hero' )
		&& false !== strpos( $m3_css, '.sa-hero2' ),
	'main non-ranking heroes use the white/gray/amber/navy minimal skin'
);
sa_design_assert(
	false === strpos( $m3_css, '.sa-rank-page__head--hero' ),
	'the ranking-page hero is excluded from the shared hero redesign'
);

foreach ( array( '--sa-brand', '--sa-accent', '--sa-canvas', '--sa-ink' ) as $token ) {
	sa_design_assert( false !== strpos( $css, $token ), "stylesheet defines the {$token} token" );
}
foreach ( array( 'sa-palette--home', 'sa-palette--treasure', 'sa-2026-prose', 'sa-pagination', 'sa-hf-brand' ) as $component ) {
	sa_design_assert( false !== strpos( $css, $component ), "stylesheet ships the {$component} component" );
}

$js = sa_design_file( 'assets/js/sa-2026.js' );
sa_design_assert( '' !== $js, 'interaction script exists' );
foreach ( array( 'data-sa-experience-modal', 'data-sa-search-input', 'data-sa-county-search', 'data-sa-attr-filter', 'data-sa-auto-submit' ) as $hook ) {
	sa_design_assert( false !== strpos( $js, $hook ), "script wires {$hook}" );
}

sa_design_assert( '' !== sa_design_file( 'template-parts/2026/experience-modal.php' ), 'shared experience dialog exists' );
sa_design_assert( '' !== sa_design_file( 'inc/design-2026.php' ), 'palette/data layer exists' );

/* 2 — no third-party runtime dependency -------------------------------------- */
$theme_php = array(
	'header.php', 'footer.php', 'front-page.php', 'page.php', 'single.php',
	'single-city.php', 'single-province.php', 'single-attraction.php',
	'archive-attraction.php', 'inc/design-2026.php',
);
foreach ( $theme_php as $relative ) {
	$source = sa_design_file( $relative );
	sa_design_assert( false === strpos( $source, 'cdn.tailwindcss.com' ), "{$relative}: no Tailwind CDN" );
	sa_design_assert( false === strpos( $source, 'fonts.googleapis.com' ), "{$relative}: no Google Fonts" );
	sa_design_assert( false === strpos( $source, 'fonts.gstatic.com' ), "{$relative}: no Google Fonts" );
}
sa_design_assert( false === strpos( $css, 'cdn.tailwindcss.com' ), 'stylesheet never references the CDN' );
sa_design_assert( false !== strpos( $css, 'body.sa-palette--home' ), 'palette block is not purged away' );

/* 3 — the rollback switch ---------------------------------------------------- */
$design_layer = sa_design_file( 'inc/design-2026.php' );
sa_design_assert( false !== strpos( $design_layer, 'function sa_2026_design_enabled(' ), 'design switch function exists' );
sa_design_assert( false !== strpos( $design_layer, 'function sa_2026_render_legacy(' ), 'legacy renderer exists' );
sa_design_assert( false !== strpos( $design_layer, "'SA_2026_DESIGN'" ) || false !== strpos( $design_layer, 'SA_2026_DESIGN' ), 'wp-config constant honoured' );
sa_design_assert( false !== strpos( $design_layer, "'sa_2026_design'" ), 'option switch honoured' );
sa_design_assert( false !== strpos( $design_layer, "'sa_2026_design_enabled'" ), 'filter switch honoured' );
sa_design_assert( false !== strpos( $design_layer, 'if ( ! sa_2026_design_enabled() ) {' ), '2026 assets are skipped when the design is off' );

foreach ( array( 'header', 'footer', 'front-page', 'page', 'single-city', 'single-province', 'single-attraction', 'archive-attraction' ) as $template ) {
	sa_design_assert( '' !== sa_design_file( 'legacy/' . $template . '.php' ), "legacy/{$template}.php ships for the rollback" );
}
foreach ( array( 'header.php', 'footer.php', 'front-page.php', 'page.php', 'single-city.php', 'single-province.php', 'single-attraction.php', 'archive-attraction.php' ) as $template ) {
	sa_design_assert(
		false !== strpos( sa_design_file( $template ), 'sa_2026_render_legacy' ),
		"{$template}: keeps the sa_2026_render_legacy() safety switch"
	);
}

/* 4 — owner rules from the three briefs -------------------------------------- */
$city = sa_design_file( 'single-city.php' );
sa_design_assert( false !== strpos( $city, 'sa_county_profile_attractions( $sa_id, 8 )' ), 'county page shows eight featured attractions' );
sa_design_assert( false !== strpos( $city, '$sa_nb_seen' ), 'county neighbours are de-duplicated' );
sa_design_assert( false !== strpos( $city, 'مبنای جمعیت' ), 'county page states the census basis' );
sa_design_assert( false !== strpos( $city, 'data-sa-attr-filter' ), 'attraction filter tabs present' );

$hub = sa_design_file( 'archive-attraction.php' );
sa_design_assert( false !== strpos( $hub, 'گنجینه دیدنی‌های ایران' ), 'treasure hub carries the owner-approved name' );
foreach ( array( 'sa_2026_treasure_url', 'sa_2026_treasure_types', 'sa_2026_treasure_provinces', 'sa_2026_treasure_filter_url', 'province_tax', 'sa_county', 'attraction_type' ) as $needle ) {
	sa_design_assert( false !== strpos( $hub, $needle ), "treasure hub uses {$needle}" );
}

$attraction = sa_design_file( 'single-attraction.php' );
foreach ( array( 'single-attraction.php', 'single-city.php', 'single-province.php', 'archive-attraction.php', 'archive-city.php', 'archive-province.php', 'search.php', 'page.php', 'template-parts/2026/guide-hub.php', 'template-parts/2026/experience-page.php', 'template-parts/county/section-identity.php', 'template-parts/entity/identity-attraction.php', 'template-parts/entity/province-identity.php' ) as $template ) {
	$markup = sa_design_file( $template );
	sa_design_assert( ! preg_match( '~SYS\.ID|sa_2026_poi_code|sa-cyber-grid__code|FORM // EXPERIENCE|\$sa_short\b~', $markup ), "no public registry badge: {$template}" );
}
sa_design_assert( false !== strpos( $attraction, 'گنجینه دیدنی‌های ایران' ), 'attraction breadcrumb uses the section name' );

$nav = sa_design_file( 'inc/design-2026.php' );
sa_design_assert( false !== strpos( $nav, 'گنجینه دیدنی‌ها' ), 'primary navigation names the treasure section' );

$functions = sa_design_file( 'functions.php' );
sa_design_assert( false !== strpos( $functions, "'inc/design-2026.php'" ), 'functions.php loads the 2026 layer' );

// Exercise the actual formatting path; source-text checks did not catch cast-to-zero.
function add_action() {}
function add_filter() {}
function get_theme_mod( $key, $default ) { return $default; }
if ( ! function_exists( 'home_url' ) ) {
	function home_url( $path = '' ) {
		return 'https://sarzaminaryan.ir' . $path;
	}
}
require SA_DESIGN_DIR . 'inc/helpers.php';
require SA_DESIGN_DIR . 'inc/design-2026.php';
foreach ( array( '۱٬۸۶۹٬۰۰۱', '١٨٦٩٠٠١', '1,869,001', 1869001 ) as $input ) {
	$label = sa_2026_census_label( $input, '۱۳۹۵' );
	sa_design_assert( '۱٬۸۶۹٬۰۰۰' === $label['number'] && '۱۳۹۵' === $label['year'], 'localized census number and ungrouped year' );
}
foreach ( array( array( '', '۱۳۹۵' ), array( '۰', '۱۳۹۵' ), array( '۱٬۲', '۱۳۹۵' ), array( '120', '' ) ) as $invalid ) {
	sa_design_assert( null === sa_2026_census_label( $invalid[0], $invalid[1] ), 'invalid or undated population is omitted' );
}
sa_design_assert( '۳۵۰' === sa_2026_census_label( '350', '1395' )['number'], 'small counts do not round to zero' );

/* 5 — relation link unwrapping and province heading/underline guards (v2.24.16) */
$rel_keys = array_fill_keys(
	array_filter(
		array_map(
			'sa_2026_relation_key',
			array(
				'https://sarzaminaryan.ir/province/lorestan/',
				'https://sarzaminaryan.ir/city/dorud/',
				'https://sarzaminaryan.ir/province/kermanshah/',
			)
		)
	),
	true
);
$rel_sample = '<p>در <a href="/province/lorestan/">لرستان</a>، '
	. '<a class="sa-autolink sa-autolink--province" href="https://sarzaminaryan.ir/province/kermanshah">استان کرمانشاه</a> و '
	. '<a data-href="/attraction/x/" href="/city/dorud/"><strong>دورود</strong></a>؛ اما '
	. '<a class="sa-autolink sa-autolink--province">استان همدان</a>، '
	. '<a href="/city/dorud/?preview=1">پیش‌نمایش</a>، '
	. '<a href="/city/dorud/"><img src="d.jpg" alt="دورود"></a> و '
	. '<a href="/attraction/bisheh/">آبشار بیشه</a>.</p>'
	. '<pre><code><a href="/city/dorud/">code</a></code></pre>';
$rel_out = sa_2026_unwrap_relation_links( $rel_sample, $rel_keys );
sa_design_assert( false === strpos( $rel_out, 'href="/province/lorestan/"' ) && false === strpos( $rel_out, '>لرستان</a>' ), 'self relation anchor is completely unwrapped' );
sa_design_assert( false === strpos( $rel_out, 'sa-autolink--province' ) && false !== strpos( $rel_out, 'استان کرمانشاه' ) && false !== strpos( $rel_out, 'استان همدان' ), 'autolinked and dead relation shells unwrap back to plain text' );
sa_design_assert( false !== strpos( $rel_out, '<strong>دورود</strong>؛' ) && false === strpos( $rel_out, 'data-href="/attraction/x/"' ) && false === strpos( $rel_out, '<strong>دورود</strong></a>' ), 'inline markup inside unwrapped relation anchor stays intact' );
sa_design_assert( false !== strpos( $rel_out, '<a href="/city/dorud/?preview=1">پیش‌نمایش</a>' ), 'query-string link stays untouched' );
sa_design_assert( false !== strpos( $rel_out, '<a href="/city/dorud/"><img src="d.jpg" alt="دورود"></a>' ), 'linked image anchor stays untouched' );
sa_design_assert( false !== strpos( $rel_out, '<a href="/attraction/bisheh/">آبشار بیشه</a>' ), 'non-relation attraction link stays untouched' );
sa_design_assert( false !== strpos( $rel_out, '<pre><code><a href="/city/dorud/">code</a></code></pre>' ), 'protected code block stays untouched' );
$hub_strip_sample = '<nav class="sa-rank-hub-strip" aria-label="بخش‌های رتبه‌بندی"><a class="sa-rank-hub-strip__link is-active" href="/province/lorestan/" aria-current="page">لرستان</a></nav>';
$hub_strip_out    = sa_2026_unwrap_relation_links( $hub_strip_sample, $rel_keys );
sa_design_assert( $hub_strip_out === $hub_strip_sample, 'v2.55.18: sa-rank-hub-strip current-page pill is never unwrapped into bare text' );

$province_tpl = sa_design_file( 'single-province.php' );
sa_design_assert( false === strpos( $province_tpl, 'لینک‌سازی افقی' ), 'single-province drops the «لینک‌سازی افقی» label above neighbor chips' );
sa_design_assert( false !== strpos( $province_tpl, 'sa-section-heading' ), 'single-province marks section headings with sa-section-heading' );
sa_design_assert( false === strpos( $province_tpl, 'id="cta-heading" class="sa-section-heading' ), 'dark CTA heading does not receive the light-green pill class' );

$child_css = sa_design_file( 'assets/css/child.css' );
sa_design_assert( false !== strpos( $child_css, 'a[href]:not([href=""]):not(.sa-source-box)' ), 'child.css scopes prose underlines strictly to real links with href' );
sa_design_assert( false !== strpos( $child_css, 'white-space: nowrap' ), 'child.css keeps no-wrap on intrinsically single-line UI (subnav/labels)' );
sa_design_assert( false !== strpos( $child_css, '#f03f2b' ), 'child.css carries the full Calabria red (v2.26.0) for section headings and TOC count chip' );
$pill = strstr( $child_css, 'body.sa-2026 .sa-2026-prose h2 {' );
sa_design_assert( false !== $pill && false === strpos( substr( $pill, 0, 600 ), 'text-overflow: ellipsis' ) && false === strpos( substr( $pill, 0, 600 ), 'white-space: nowrap' ), 'section-heading pill never clips heading text (no nowrap/ellipsis — full text, wraps if needed)' );

/* 6 — focused card anchor text with stretched-link hit targets (v2.24.17) */
/*
 * v2.50.1 (owner instruction): the province page lists its counties as compact name-only
 * chips — no card, no summary — so the county list has no stretched-link card any more.
 */
sa_design_assert(
	false !== strpos( $province_tpl, '<ul id="counties-grid" class="flex flex-wrap' )
		&& false === strpos( $province_tpl, "\$sa_county['summary']" )
		&& false === strpos( $province_tpl, 'data-sa-relation class="sa-stretched-link"' ),
	'single-province lists its counties as compact name-only chips (v2.50.1)'
);
/*
 * v2.50.28 (owner instruction): the sibling list on single-city and the county
 * groups on archive-city follow the same compact name-only word chips as the
 * province page (v2.50.1) — no cards, no stretched link, no per-card summary.
 */
sa_design_assert(
	false !== strpos( $city, '<ul class="flex flex-wrap gap-2 list-none" aria-label="<?php echo esc_attr( \'شهرستان‌های هم‌استانی\' ); ?>">' )
		&& false !== strpos( $city, 'data-sa-relation class="inline-flex items-center px-3 py-1.5' )
		&& false === strpos( $city, 'data-sa-relation class="sa-stretched-link"' ),
	'single-city sibling counties are compact name-only word chips (v2.50.28)'
);
$archive_city_tpl = sa_design_file( 'archive-city.php' );
sa_design_assert(
	false !== strpos( $archive_city_tpl, 'class="sa-city-hub-chip inline-flex items-center px-3 py-1.5' )
		&& false === strpos( $archive_city_tpl, 'sa-city-hub-chip__sub' )
		&& false !== strpos( $archive_city_tpl, 'data-sa-hub-keywords=' ),
	'archive-city county groups are compact word chips with hub filter data intact (v2.50.28)'
);
$front_tpl = sa_design_file( 'front-page.php' );
/*
 * v2.48.0: minimal M3 front page. Every card/row is ONE whole-surface anchor
 * (no stretched-link pseudo elements), the hero is text-only (LCP = heading),
 * and the dedicated stylesheet is token-only.
 */
sa_design_assert(
	false !== strpos( $front_tpl, 'class="sa-fp-row' )
		&& false === strpos( $front_tpl, 'sa-stretched-link' ),
	'front-page rows are whole-surface links without stretched anchors'
);
sa_design_assert(
	false !== strpos( $front_tpl, 'loading="lazy"' ) && false !== strpos( $front_tpl, 'decoding="async"' ),
	'front-page thumbnails are unlocked (2026-12-28 owner directive) and load lazily/async'
);
$home_css = sa_design_file( 'assets/home.css' );
sa_design_assert(
	false === strpos( $home_css, '!important' ) && false !== strpos( $home_css, '--sa-acc: #e8472f' ) && false !== strpos( $home_css, 'prefers-reduced-motion: reduce' ),
	'home.css defines the --sa-* tokens, honours reduced motion and has no !important'
);
sa_design_assert(
	false !== strpos( $child_css, '.sa-card-linked' )
		&& false !== strpos( $child_css, 'a.sa-stretched-link::after' )
		&& false !== strpos( $child_css, 'inset: 0;' ),
	'child.css defines full-card click target for sa-stretched-link cards'
);

/* 7 — unified topic-cluster UI/UX, 1395 census note & subtle grey license credit (v2.24.20) */
sa_design_assert(
	false !== strpos( sa_2026_census_note( '۱۳۹۵', true ), 'سرشماری رسمی ۱۳۹۵' )
		&& false !== strpos( sa_2026_census_note( '۱۳۹۵', true ), 'سرشماری رسمی جدیدتری منتشر نشده است' ),
	'sa_2026_census_note states that 1395 is Iran’s latest published official census'
);
sa_design_assert(
	false !== strpos( $city, 'sa_2026_census_note' ) && false !== strpos( $province_tpl, 'sa_2026_census_note' ),
	'both single-city and single-province render the subtle 1395 census clarification'
);
sa_design_assert(
	strpos( $city, 'id="identity-section"' ) < strpos( $city, 'id="story-section"' )
		&& strpos( $city, 'id="story-section"' ) < strpos( $city, 'id="weather-section"' )
		&& strpos( $city, 'id="weather-section"' ) < strpos( $city, 'id="attractions-section"' ),
	'single-city prioritizes the unified layout flow: identity → story/map → weather → attractions'
);
sa_design_assert(
	strpos( $attraction, 'aria-labelledby="poi-title"' ) < strpos( $attraction, 'id="factsheet-section"' )
		&& strpos( $attraction, 'id="factsheet-section"' ) < strpos( $attraction, 'id="story-section"' ),
	'single-attraction places Quick Visit Info Grid immediately below Hero and before Story'
);
sa_design_assert(
	false !== strpos( $child_css, '.sa-license-credit' ) && false !== strpos( $child_css, '#6B7280' ),
	'child.css styles photo license credits in subtle muted grey'
);

if ( $failures > 0 ) {
	fwrite( STDERR, "FAILED: {$failures} design guard(s)\n" );
	exit( 1 );
}

echo "PASS: 2026 design bundle (styles, script, dialog, palette layer, offline-only, rollback switch, owner rules)\n";

<?php
/**
 * Standalone regression test: «ترین‌های سرزمین آریان» v2.43.0 redesign contract.
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-tarin-ha.php
 *
 * Pins every invariant of `/tarin-ha/`:
 *
 *   1. Golden rule: no field is shown when data is missing (no «—», no «نامعلوم»);
 *   2. Living vs deceased years (`born` only vs `born – died`);
 *   3. County/province slugs come from `data/counties.php` & `data/provinces.php`;
 *   4. No broken links (only `publish` pages become links; plain fallback otherwise);
 *   5. `-city` suffix handling (`tehran-city` → `/city/tehran/`);
 *   6. Compact Wikipedia/source link (`ویکی‌پدیا ↗` with `target="_blank" rel="noopener noreferrer"`);
 *   7. Compact portrait ID card (`article.sa-person-card`), mobile flex + desktop minmax(340px, 1fr) grid,
 *      68px/72px portrait frame (`object-fit: cover`, `object-position: top center`, `loading="lazy"`),
 *      clean fallback monogram when no photo is set, and no duplicate county row when city === county;
 *   8. Scroll-to-top clearance on mobile (`padding-block-end` + `.sa-tarin-page .sa-to-top`);
 *   9. Vanilla JS live search (180ms debounce, Persian/Arabic normalization, clear button) &
 *      combined filters (era, dynamic fields, scrollable provinces), live counter, empty state + reset;
 *  10. Template registration, site header/footer, home dashboard link (18a–18l), dataset integrity (130+ records).
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}

if ( ! defined( 'STDERR' ) ) {
	define( 'STDERR', fopen( 'php://stderr', 'w' ) ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_system_operations_fopen
}

$GLOBALS['sa_th_theme'] = dirname( __DIR__ );
$GLOBALS['sa_th_fail']  = 0;
$GLOBALS['sa_th_pass']  = 0;

/**
 * Assert helper.
 *
 * @param bool   $condition Condition.
 * @param string $message   Message.
 */
function sa_th_assert( $condition, $message ) {
	if ( $condition ) {
		++$GLOBALS['sa_th_pass'];
		return;
	}
	++$GLOBALS['sa_th_fail'];
	fwrite( STDERR, "FAIL: {$message}\n" ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_system_operations_fwrite
}

$theme = $GLOBALS['sa_th_theme'];

$module         = (string) file_get_contents( $theme . '/inc/tarin-ha.php' );
$tpl            = (string) file_get_contents( $theme . '/template-tarin-ha.php' );
$css            = (string) file_get_contents( $theme . '/assets/css/tarin-ha.css' );
$js             = (string) file_get_contents( $theme . '/assets/js/tarin-ha.js' );
$act            = (string) file_get_contents( $theme . '/inc/activation.php' );
$fn             = (string) file_get_contents( $theme . '/functions.php' );
$front          = (string) file_get_contents( $theme . '/front-page.php' );
$sa_th_counties = (string) file_get_contents( $theme . '/data/counties.php' );

/* 1 — the golden rule: every optional row is guarded by a non-empty check. */
sa_th_assert( false !== strpos( $tpl, "if ( ! empty( \$sa_th_p['died'] ) )" ), '1a: death row is conditional on data, not always printed' );
sa_th_assert( false !== strpos( $tpl, "if ( ! empty( \$sa_th_p['born'] ) )" ), '1b: year row is conditional on data' );
sa_th_assert( false === strpos( $tpl, 'نامعلوم' ), '1c: the template never prints «نامعلوم»' );
sa_th_assert( false === strpos( $tpl, "'—'" ), '1d: the template never prints a bare em-dash placeholder' );
sa_th_assert( false === strpos( $tpl, 'منبع:' ), '1e: no verbose «منبع:» label in card metadata' );

/* 2 & 3 — living vs deceased. */
sa_th_assert( (int) preg_match_all( "/'died'\s*=>\s*'',/u", $module ) >= 50, '2a: living people exist in the dataset (empty died)' );
sa_th_assert( preg_match_all( "/'died'\s*=>\s*'۱[۳۴][۰-۹]{2}'/u", $module ) >= 15, '3a: deceased people exist with a death year (floor 15)' );
sa_th_assert( false !== strpos( $tpl, "' – '" ), '3b: deceased cards join the two years with « – »' );

/* 4 — city/province slugs come from official tables, never hand-written. */
sa_th_assert( false !== strpos( $module, 'sa_tarin_ha_county_slugs()' ), '4a: county slugs are read from data/counties.php' );
sa_th_assert( false !== strpos( $module, "'/data/counties.php'" ), '4b: the county file path is explicit' );
sa_th_assert( false !== strpos( $module, 'sa_tarin_ha_province_slugs()' ), '4c: province slugs are read from data/provinces.php' );

/* 5 — no broken links: only published pages become links. */
sa_th_assert( false !== strpos( $module, "'publish' === \$found->post_status" ), '5a: only published pages become links' );
sa_th_assert( false !== strpos( $tpl, 'sa-tarin-meta__plain' ), '5b: plain-text city fallback class exists' );
sa_th_assert( false !== strpos( $tpl, 'sa-tarin-prov__plain' ), '5c: plain-text province fallback class exists' );
sa_th_assert( false !== strpos( $tpl, "if ( '' !== \$sa_th_city_link )" ), '5d: city link is conditional on published URL' );

/* 6 — `-city` suffix handling (`tehran-city` → `/city/tehran/`). */
sa_th_assert( false !== strpos( $module, "'-city' === substr( \$post_name, -5 )" ), '6a: `-city` suffix is stripped when resolving' );
sa_th_assert( false !== strpos( $module, "\$post_name . '-city'" ), '6b: `-city` suffix is added when resolving' );
sa_th_assert( false !== strpos( $module, 'array_unique' ), '6c: candidate slugs are de-duplicated' );

/* 7 — v2.43.0 compact Wikipedia link & no raw URL box. */
sa_th_assert( false === strpos( $tpl, 'sa_tarin_ha_host(' ), '7a: raw full Wikipedia URL path is no longer printed on cards' );
sa_th_assert( false !== strpos( $tpl, 'sa-tarin-meta__wiki' ), '7b: compact source/Wikipedia link sits in card metadata row' );
sa_th_assert( false !== strpos( $tpl, 'target="_blank"' ) && false !== strpos( $tpl, 'rel="noopener noreferrer"' ), '7c: external source link uses target=_blank and rel=noopener noreferrer' );
sa_th_assert( false !== strpos( $module, 'function sa_tarin_ha_source_label' ) && false !== strpos( $module, "'ویکی‌پدیا'" ), '7d: Wikipedia links render with clean Persian «ویکی‌پدیا» label' );
sa_th_assert( false !== strpos( $tpl, '↗' ), '7e: external source link displays compact ↗ indicator' );

/* 8 — v2.43.0 deduplication of county row + portrait ID card structure. */
sa_th_assert( false === strpos( $tpl, 'th-row--county' ), '8a: redundant separate county row is removed' );
sa_th_assert( false !== strpos( $module, 'function sa_tarin_ha_is_same_place' ), '8b: place deduplication helper prevents repeating county name when city === county' );
sa_th_assert( false !== strpos( $tpl, 'class="sa-person-card sa-tarin-card' ), '8c: cards use article.sa-person-card with .sa-tarin-* prefix' );
sa_th_assert( false !== strpos( $tpl, 'loading="lazy"' ) && false !== strpos( $tpl, 'width="72"' ) && false !== strpos( $tpl, 'height="72"' ), '8d: portrait img uses lazy loading and explicit width/height' );
sa_th_assert( false !== strpos( $tpl, 'sa-tarin-card__media--fallback' ) && false !== strpos( $module, 'function sa_tarin_ha_initials' ), '8e: clean monogram fallback avatar renders when photo is absent' );
sa_th_assert( false !== strpos( $module, 'function sa_tarin_ha_person_image' ) && false !== strpos( $module, "'تصویر '" ), '8f: future-ready portrait resolver supplies descriptive Persian alt text' );

/* 9 — v2.43.0 mobile-first CSS, portrait framing, scroll-to-top clearance & accessibility. */
sa_th_assert( preg_match( '/\.sa-tarin-card__img\s*\{[^}]*object-fit:\s*cover[^}]*object-position:\s*top center/s', $css ) === 1, '9a: portrait image uses object-fit: cover and object-position: top center' );
sa_th_assert( preg_match( '/\.sa-tarin-card__media\s*\{[^}]*width:\s*68px;[^}]*height:\s*68px;[^}]*flex-shrink:\s*0;[^}]*border-radius:\s*12px;/s', $css ) === 1, '9b: mobile portrait frame is 68x68 with border-radius 12px and flex-shrink 0' );
sa_th_assert( false !== strpos( $css, 'grid-template-columns: repeat(auto-fill, minmax(340px, 1fr))' ), '9c: tablet/desktop grid uses repeat(auto-fill, minmax(340px, 1fr))' );
sa_th_assert( preg_match( '/\.sa-person-card\s*\{[^}]*display:\s*flex;/s', $css ) === 1, '9d: mobile card uses compact horizontal flex layout' );
sa_th_assert( false !== strpos( $css, '-webkit-line-clamp: 2' ) && false !== strpos( $css, 'line-height: 1.5' ), '9e: honor sentence clamps cleanly to 2 lines with line-height 1.5' );
sa_th_assert( false !== strpos( $css, 'padding-block-end: calc(92px' ) && false !== strpos( $css, 'body.sa-tarin-page .sa-to-top' ), '9f: scroll-to-top clearance prevents overlap on mobile bottom cards' );
sa_th_assert( false !== strpos( $css, 'overflow-x: hidden' ) && false !== strpos( $css, 'min-width: 0' ), '9g: horizontal overflow is prevented and flex children shrink safely' );
sa_th_assert( false !== strpos( $css, 'min-height: 40px' ) && false !== strpos( $css, ':focus-visible' ), '9h: interactive controls meet 40px touch target minimum and visible focus rings' );
sa_th_assert( false !== strpos( $css, 'prefers-reduced-motion' ), '9i: reduced motion is respected' );

/* 10 — registration, publishing, template binding & site frame. */
sa_th_assert( false !== strpos( $tpl, 'Template Name: ترین‌های سرزمین آریان' ), '10a: the template declares its name' );
sa_th_assert( false !== strpos( $tpl, 'Template Post Type: page' ), '10b: the template targets pages' );
sa_th_assert( false !== strpos( $module, "defined( 'SA_TARIN_HA' )" ), '10c: kill switch SA_TARIN_HA exists' );
sa_th_assert( false !== strpos( $act, "'tarin-ha'" ), '10d: the page is seeded on activation' );
sa_th_assert( false !== strpos( $act, 'template-tarin-ha.php' ), '10e: the template is bound' );
sa_th_assert( false !== strpos( $act, 'function sa_tarin_ha_repair' ), '10f: existing sites are repaired on upgrade' );
sa_th_assert( false !== strpos( $act, "'post_status'  => 'publish'" ) || false !== strpos( $act, "'post_status' => 'publish'" ), '10g: the page is published, not a draft' );
sa_th_assert( false !== strpos( $fn, "'inc/tarin-ha.php'" ), '10h: the module is loaded by functions.php' );
sa_th_assert( false !== strpos( $tpl, 'get_header()' ), '10i: the page uses the site header' );
sa_th_assert( false !== strpos( $tpl, 'get_footer()' ), '10j: the page uses the site footer' );
sa_th_assert( false === strpos( $tpl, '<!doctype html>' ), '10k: no standalone document — the site frame is the shell' );
sa_th_assert( false !== strpos( $tpl, '<h1 ' ) && false !== strpos( $tpl, '<h2 ' ) && false !== strpos( $tpl, '<h3 ' ) && false !== strpos( $tpl, '<h4 ' ), '10l: SEO heading hierarchy h1 > h2 > h3 > h4 is preserved' );

/* 11 — domain themes & glyphs. */
sa_th_assert( false !== strpos( $css, '.sa-tarin-card--football' ), '11a: football theme tokens defined' );
sa_th_assert( false !== strpos( $css, '.sa-tarin-card--wrestling' ), '11b: wrestling theme tokens defined' );
sa_th_assert( false !== strpos( $module, "'ball'" ) && false !== strpos( $module, "'medal'" ), '11c: glyphs are defined per field' );
sa_th_assert( false !== strpos( $module, "'atom'" ) && false !== strpos( $module, "'camera'" ), '11d: science and cinema glyphs are ready for growth' );
sa_th_assert( false !== strpos( $module, "'football'   => 'ball'" ), '11e: theme-to-glyph aliases resolve correctly' );

/* 12 — data integrity (all 136+ figures preserved). */
$sa_th_records = preg_match_all( "/'name'\s*=>/u", $module, $sa_th_m );
sa_th_assert( 130 <= $sa_th_records, '12a: the page carries a real body of people (found ' . (int) $sa_th_records . ', need 130 or more)' );
sa_th_assert( $sa_th_records === (int) preg_match_all( "/'city'\s*=>/u", $module ), '12b: every person has a city' );
sa_th_assert( $sa_th_records === (int) preg_match_all( "/'source'\s*=>\s*'https?:\/\//u", $module ), '12c: every person carries a real http(s) source URL' );
sa_th_assert( (int) preg_match_all( "/'theme'\s*=>\s*'cinema'/u", $module ) >= 35, '12d: the cinema generation is present' );
sa_th_assert( (int) preg_match_all( "/'era'\s*=>\s*'pre'/u", $module ) >= 15, '12e: pre-revolution cinema figures are represented' );
sa_th_assert( (int) preg_match_all( "/'era'\s*=>\s*'post'/u", $module ) >= 15, '12f: post-revolution cinema figures are represented' );
sa_th_assert( false !== strpos( $tpl, 'data-era=' ), '12g: cards carry data-era for era filtering' );
sa_th_assert( false !== strpos( $tpl, 'sa-tarin-filter-row--era' ), '12h: era filter bar is rendered' );
sa_th_assert( false !== strpos( $module, "['county_url']" ), '12j: county links are resolved from data/counties.php' );
sa_th_assert( false !== strpos( $css, '.sa-tarin-prov[hidden]' ) && false !== strpos( $css, '.sa-tarin-county[hidden]' ), '12l: emptied province and county sections are genuinely hidden' );
sa_th_assert( (int) preg_match_all( "/'theme'\s*=>\s*'football'/u", $module ) >= 60, '12m: the football generation is present' );
sa_th_assert( false !== strpos( $module, "'-city' === substr" ), '12n: `-city` suffix is handled when resolving county links' );
$sa_th_city_pairs = (int) preg_match_all( "/'slug' => '([^']*-city|[^']*-county)'/u", $sa_th_counties, $sa_th_cm );
sa_th_assert( $sa_th_city_pairs >= 10, '12p: same-name-as-province counties are registered with a suffix (found ' . $sa_th_city_pairs . ')' );

/* 13 — v2.43.0+ Vanilla JS live search, deterministic era resolution & dynamic combined filters. */
sa_th_assert( false !== strpos( $module, 'function sa_tarin_ha_resolve_era' ) && false !== strpos( $module, 'sa_tarin_ha_resolve_era( $person )' ), '13z: every person resolves deterministically to pre or post era so pre + post === total' );
sa_th_assert( false !== strpos( $module, '/assets/js/tarin-ha.js' ), '13a: dedicated Vanilla JS tarin-ha.js is enqueued on the page' );
sa_th_assert( false !== strpos( $tpl, 'id="sa-tarin-search"' ) && false !== strpos( $tpl, 'id="sa-tarin-search-clear"' ), '13b: live search input and quick clear button exist' );
sa_th_assert( false !== strpos( $tpl, 'sa-tarin-filter-row--field' ) && false !== strpos( $tpl, 'data-field=' ), '13c: dynamic field/category filter chips are rendered from dataset' );
sa_th_assert( false !== strpos( $tpl, 'sa-tarin-chips--scroll' ) && false !== strpos( $css, 'overflow-x: auto' ), '13d: province/field filter chips scroll smoothly horizontally on mobile' );
sa_th_assert( false !== strpos( $tpl, 'id="sa-tarin-status"' ) && false !== strpos( $tpl, 'aria-live="polite"' ), '13e: live result counter uses aria-live=polite' );
sa_th_assert( false !== strpos( $tpl, 'نتیجه‌ای یافت نشد' ) && false !== strpos( $tpl, 'پاک کردن همه فیلترها' ), '13f: empty state message and reset-all-filters button exist' );
sa_th_assert( false !== strpos( $js, 'normalizeFa' ) && false !== strpos( $js, '180' ), '13g: JS implements Persian/Arabic normalization and 180ms search debounce' );
sa_th_assert( false !== strpos( $js, 'countyItem.el.hidden = ( countyShown === 0 )' ) && false !== strpos( $js, 'provItem.el.hidden = ( provShown === 0 )' ), '13h: JS hides empty county and province headings automatically' );

/* 18a–18l — home page dashboard card link to /tarin-ha/ stays intact. */
$sa_th_dash_start = strpos( $front, 'id="dashboard-section"' );
$sa_th_dash_end   = false !== $sa_th_dash_start ? strpos( $front, '</section>', $sa_th_dash_start ) : false;
$sa_th_dash       = ( false !== $sa_th_dash_start && false !== $sa_th_dash_end )
	? substr( $front, $sa_th_dash_start, $sa_th_dash_end - $sa_th_dash_start )
	: '';
$sa_th_btn_pos    = strpos( $sa_th_dash, 'ورود به داشبورد تعاملی' );
$sa_th_link_pos   = strpos( $sa_th_dash, 'sa-dashcard__tarin' );

sa_th_assert( false === strpos( $front, 'id="tarin-section"' ), '18a: the home page no longer renders the entry card' );
sa_th_assert( false === strpos( $front, 'sa-tarin-hero' ), '18b: no hero markup or class is left in the home page' );
sa_th_assert( false !== strpos( $front, 'sa_tarin_ha_page_url' ), '18c: the link target still comes from the page itself, never a guessed URL' );
sa_th_assert( '' !== $sa_th_dash && false !== $sa_th_link_pos && false !== strpos( $sa_th_dash, 'href="<?php echo esc_url( $sa_tarin ); ?>"' ), '18d: the dashboard card carries the tarin link (sa-dashcard__tarin) to $sa_tarin' );
sa_th_assert( false !== $sa_th_link_pos && (bool) preg_match( '~class="sa-dashcard__tarin[^"]*\btext-ochre\b~', $sa_th_dash ), '18e: the tarin link is red (text-ochre = the site accent)' );
sa_th_assert( false !== $sa_th_btn_pos && false !== $sa_th_link_pos && $sa_th_btn_pos < $sa_th_link_pos, '18f: the tarin link sits under the dashboard button' );
sa_th_assert( false !== strpos( $sa_th_dash, 'یا کاوش در فهرست استان‌ها' ) && false !== strpos( $front, 'if ( \'\' !== $sa_tarin ) :' ), '18g: «کاوش در فهرست استان‌ها» survives only as the fallback when the tarin page is missing' );
sa_th_assert( false === strpos( $css, '.sa-tarin-hero' ), '18h: no dead hero CSS block in tarin-ha.css' );
sa_th_assert( false === strpos( $module, 'is_front_page()' ), '18i: tarin-ha assets are never enqueued on the front page' );

$sa_th_link_tag = '';
if ( preg_match( '~<a href="<\?php echo esc_url\( \$sa_tarin \); \?>" class="[^"]*">~', $sa_th_dash, $sa_th_m ) ) {
	$sa_th_link_tag = $sa_th_m[0];
}
$sa_th_child = (string) file_get_contents( $theme . '/assets/css/child.css' );
sa_th_assert( false !== strpos( $sa_th_link_tag, 'bg-white' ) && false === strpos( $sa_th_link_tag, 'hover:text-white' ), '18j: the tarin link is a white box and its font stays red on hover' );
sa_th_assert( (bool) preg_match( '~\.sa-dashcard__tarin\s*\{[^}]*background-color:\s*#fff[^}]*color:\s*rgb\(var\(--sa-accent\)\)~s', $sa_th_child ), '18k: child.css paints the box white with the red accent font' );
sa_th_assert( (bool) preg_match( '~\.sa-dashcard__tarin\s*\{[^}]*box-shadow:(?:[^;]*,){3,}~s', $sa_th_child ) && false !== strpos( $sa_th_child, '.sa-dashcard__tarin:active' ), '18l: the box wears a deep multi-layer shadow and presses down on :active (3D feel)' );

/* 19 & 20 — dashboard frame & source picker intact. */
sa_th_assert( false !== strpos( (string) file_get_contents( $theme . '/template-dashboard.php' ), 'get_header()' ), '19a: the dashboard has the site header' );
sa_th_assert( false !== strpos( (string) file_get_contents( $theme . '/template-dashboard.php' ), 'get_footer()' ), '19b: the dashboard has the site footer' );
sa_th_assert( false !== strpos( $module, 'function sa_tarin_ha_source' ), '20a: the source picker exists' );
sa_th_assert( false !== strpos( $module, 'wikipedia.org' ), '20b: Wikipedia is recognised' );
sa_th_assert( false !== strpos( $module, 'sa_tarin_ha_is_wiki' ), '20c: the non-Wikipedia rule is implemented' );

$total = $GLOBALS['sa_th_pass'] + $GLOBALS['sa_th_fail'];
echo "\n" . str_repeat( '-', 52 ) . "\n";
printf( "ترین‌های سرزمین آریان: %d/%d assertions passed\n", $GLOBALS['sa_th_pass'], $total );
if ( $GLOBALS['sa_th_fail'] > 0 ) {
	echo '❌ ' . $GLOBALS['sa_th_fail'] . " failed\n";
	exit( 1 );
}
echo "✅ all passed\n";
exit( 0 );

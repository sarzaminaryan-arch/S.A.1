<?php
/**
 * Standalone regression test: «ترین‌های سرزمین آریان» card contract.
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-tarin-ha.php
 *
 * A headless browser cannot run in this sandbox, so the *rules* the owner set
 * are pinned as assertions. Each one, if broken, brings back a defect that was
 * explicitly forbidden:
 *
 *   1. no field is shown when its data is missing — no «—», no «نامعلوم»,
 *      no empty row (the golden rule);
 *   2. a living person's card has no death row at all;
 *   3. a deceased person's card shows «born – died»;
 *   4. the city link comes from `data/counties.php`, never hand-written;
 *   5. a missing/unpublished city never produces a broken link;
 *   6. `tehran-city` (seed slug) resolves to the live `/city/tehran/`;
 *   7. the source sits at the bottom of the card, tiny and grey;
 *   8. a long source URL is wrapped in a box and cannot widen the card;
 *   9. the whole card is responsive, not just the grid;
 *  10. the page is registered, published and bound to its template.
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

$module = (string) file_get_contents( $theme . '/inc/tarin-ha.php' );
$tpl    = (string) file_get_contents( $theme . '/template-tarin-ha.php' );
$css    = (string) file_get_contents( $theme . '/assets/css/tarin-ha.css' );
$act    = (string) file_get_contents( $theme . '/inc/activation.php' );
$fn     = (string) file_get_contents( $theme . '/functions.php' );
$front  = (string) file_get_contents( $theme . '/front-page.php' );
// v2.37.1 — ثبت زیرساخت نامکِ `-city`/`-county` (سند: docs/county-slug-convention.md).
$sa_th_counties = (string) file_get_contents( $theme . '/data/counties.php' );

/* 1 — the golden rule: every optional row is guarded by a non-empty check. */
sa_th_assert( false !== strpos( $tpl, "if ( ! empty( \$sa_th_p['died'] ) )" ), '1a: death row is conditional on data, not always printed' );
sa_th_assert( false !== strpos( $tpl, "if ( ! empty( \$sa_th_p['born'] ) )" ), '1b: year row is conditional on data' );
sa_th_assert( false === strpos( $tpl, 'نامعلوم' ), '1c: the template never prints «نامعلوم»' );
sa_th_assert( false === strpos( $tpl, "'—'" ), '1d: the template never prints a bare em-dash placeholder' );
sa_th_assert( false === strpos( $tpl, 'منبع:' ), '1e: no Persian «منبع:» label — the link box alone is enough (owner order v2.34.0)' );
sa_th_assert( false === strpos( $tpl, 'th-src__name' ), '1f: no Persian source name is printed anywhere' );

/* 2 & 3 — living vs deceased. The fixture data must cover both cases. */
/*
 * 2a — living people exist. v2.35.0: the array is generated, so keys are not
 * hand-aligned any more; match the pattern, not the padding.
 */
sa_th_assert( (int) preg_match_all( "/'died'\s*=>\s*'',/u", $module ) >= 50, '2a: living people exist in the dataset (empty died)' );
// 3a — a death year exists in either century we now carry (تختی ۱۳۴۶ … حبیبی ۱۴۰۴).
sa_th_assert( preg_match_all( "/'died'\s*=>\s*'۱[۳۴][۰-۹]{2}'/u", $module ) >= 15, '3a: deceased people exist with a death year (v2.36.0: floor 15)' );
sa_th_assert( false !== strpos( $tpl, "' – '" ), '3b: deceased cards join the two years with « – »' );

/* 4 — city slugs come from the county table, never hand-written. */
sa_th_assert( false !== strpos( $module, "sa_tarin_ha_county_slugs()" ), '4a: county slugs are read from data/counties.php' );
sa_th_assert( false !== strpos( $module, "'/data/counties.php'" ), '4b: the county file path is explicit' );
sa_th_assert( false !== strpos( $module, "sa_tarin_ha_province_slugs()" ), '4c: province slugs are read from data/provinces.php' );

/* 5 — no broken links: when the page is not published, print plain text. */
sa_th_assert( false !== strpos( $module, "'publish' === \$found->post_status" ), '5a: only published pages become links' );
sa_th_assert( false !== strpos( $tpl, 'th-birth--plain' ), '5b: the plain-text fallback class exists' );
sa_th_assert( false !== strpos( $tpl, 'th-prov-link--plain' ), '5c: the province fallback class exists' );
sa_th_assert( false !== strpos( $tpl, "if ( ! empty( \$sa_th_p['city_url'] ) )" ), '5d: the city link is conditional' );

/* 6 — the seed slug `tehran-city` must still reach the live `/city/tehran/`. */
sa_th_assert( false !== strpos( $module, "'-city' === substr( \$post_name, -5 )" ), '6a: `-city` suffix is stripped when resolving' );
sa_th_assert( false !== strpos( $module, "\$post_name . '-city'" ), '6b: `-city` suffix is added when resolving' );
sa_th_assert( false !== strpos( $module, 'array_unique' ), '6c: candidate slugs are de-duplicated' );

/* 7 — the source lives at the bottom of the card, small and grey. */
sa_th_assert( false !== strpos( $tpl, 'class="th-src"' ), '7a: the card carries its own source block' );
sa_th_assert( preg_match( '/--src:\s*#9aa3b2/', $css ) === 1, '7b: source colour is the muted grey token' );
sa_th_assert( preg_match( '/\.th-src\s*\{[^}]*margin-block:\s*auto 0/s', $css ) === 1, '7c: source is pushed to the card bottom' );
sa_th_assert( false === strpos( $tpl, 'th-foot' ), '7d: the page-level source footer is gone (owner order)' );

/* 8 — a long URL is boxed so it cannot widen the card. */
sa_th_assert( false !== strpos( $tpl, 'th-src__box' ), '8a: the source URL sits inside a box' );
sa_th_assert( preg_match( '/\.th-src__box\s*\{[^}]*overflow:\s*hidden/s', $css ) === 1, '8b: the box clips its overflow' );
sa_th_assert( preg_match( '/\.th-src__box a\s*\{[^}]*word-break:\s*break-all/s', $css ) === 1, '8c: the long URL breaks inside the box' );
sa_th_assert( preg_match( '/\.th-src__box\s*\{[^}]*min-width:\s*0/s', $css ) === 1, '8d: the box may shrink to zero' );

/* 9 — the whole card is responsive, not just the grid. */
sa_th_assert( false !== strpos( $css, 'container-type: inline-size' ), '9a: the card is a size container' );
sa_th_assert( false !== strpos( $css, '@container (max-width: 250px)' ), '9b: 250px container breakpoint' );
sa_th_assert( false !== strpos( $css, '@container (max-width: 210px)' ), '9c: 210px container breakpoint' );
sa_th_assert( false !== strpos( $css, '.th-card__top { gap: 5px; }' ), '9d: smallest container shrinks the header row' );
sa_th_assert( false !== strpos( $css, 'overflow-x: hidden' ), '9e: no horizontal overflow' );
sa_th_assert( false !== strpos( $css, 'min-width: 0' ), '9f: flex children may shrink' );
sa_th_assert( false !== strpos( $css, 'gap: 10px' ), '9g: cards sit close together' );
sa_th_assert( false !== strpos( $css, 'grid-template-columns: repeat(auto-fill' ), '9h: the grid is intrinsic' );
sa_th_assert( false !== strpos( $css, 'prefers-reduced-motion' ), '9i: reduced motion is respected' );

/* 10 — registration, publishing and template binding. */
sa_th_assert( false !== strpos( $tpl, 'Template Name: ترین‌های سرزمین آریان' ), '10a: the template declares its name' );
sa_th_assert( false !== strpos( $tpl, 'Template Post Type: page' ), '10b: the template targets pages' );
sa_th_assert( false !== strpos( $module, "defined( 'SA_TARIN_HA' )" ), '10c: kill switch SA_TARIN_HA exists' );
sa_th_assert( false !== strpos( $act, "'tarin-ha'" ), '10d: the page is seeded on activation' );
sa_th_assert( false !== strpos( $act, "template-tarin-ha.php" ), '10e: the template is bound' );
sa_th_assert( false !== strpos( $act, 'function sa_tarin_ha_repair' ), '10f: existing sites are repaired on upgrade' );
sa_th_assert( false !== strpos( $act, "'post_status'  => 'publish'" ) || false !== strpos( $act, "'post_status' => 'publish'" ), '10g: the page is published, not a draft' );
sa_th_assert( false !== strpos( $fn, "'inc/tarin-ha.php'" ), '10h: the module is loaded by functions.php' );
sa_th_assert( false !== strpos( $tpl, 'get_header()' ), '10i: the page uses the site header (v2.34.0 owner order)' );
sa_th_assert( false !== strpos( $tpl, 'get_footer()' ), '10j: the page uses the site footer' );
sa_th_assert( false === strpos( $tpl, '<!doctype html>' ), '10k: no standalone document — the site frame is the shell' );

/* v2.34.0 owner orders — one assertion each, so none can silently regress. */
sa_th_assert( preg_match( '/\.th-field\s*\{[^}]*background:\s*var\(--accent\)/s', $css ) === 1, '13a: every field label is the site red' );
sa_th_assert( preg_match( '/\.th-field\s*\{[^}]*color:\s*#fff/s', $css ) === 1, '13b: label text is white on red' );
sa_th_assert( false === strpos( $css, '--c-b);\n\tcolor: var(--c-ink);\n}' ), '13c: labels no longer use the pastel background' );
sa_th_assert( preg_match( '/\.th-card\s*\{[^}]*background:\s*linear-gradient\(165deg,\s*var\(--c-a\)/s', $css ) === 1, '14a: the pastel sits in the card background' );
sa_th_assert( preg_match( '/\.th-card\s*\{[^}]*box-shadow:/s', $css ) === 1, '15a: cards carry a deep shadow' );
sa_th_assert( substr_count( $css, 'border-block-end: 1px dashed' ) >= 3, '16a: card sections are separated by dashed rules' );
sa_th_assert( preg_match( '/\.th-birth\s*\{[^}]*font-weight:\s*700/s', $css ) === 1, '17a: the birthplace is bold' );
sa_th_assert( preg_match( '/\.th-birth\s*\{[^}]*background:\s*var\(--c-b\)/s', $css ) === 1, '17b: the birthplace wears a colour cover' );
/*
 * 18a–18h — v2.38.0 (owner order 2026-12-02): the home-page entry card is gone.
 *
 * The owner took a mobile screenshot of the front page and asked for the
 * «شناسنامهٔ چهره‌ها» card to be removed; the entry survives as ONE red link
 * inside the navy dashboard card, under «ورود به داشبورد تعاملی», in place of
 * «یا کاوش در فهرست استان‌ها» (which stays only as a fallback for when the
 * tarin page is not published). The hero markup and its CSS block were removed
 * and tarin-ha.css is no longer enqueued on the front page.
 */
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
sa_th_assert( false === strpos( $css, '.sa-tarin-hero' ), '18h: the dead hero CSS block was removed from tarin-ha.css' );
sa_th_assert( false === strpos( $module, 'is_front_page()' ), '18i: tarin-ha.css is no longer enqueued on the front page' );
/*
 * 18j–18l — v2.38.1 (owner order 2026-12-02): the link becomes a box like the
 * button above it — white box, red font, deep shadow for a 3D feel. The layout
 * utilities are the same ones the dashboard button uses; colour and shadow are
 * locked in child.css (`.sa-dashcard__tarin`) so they hold on the navy card.
 */
$sa_th_link_tag = '';
if ( preg_match( '~<a href="<\?php echo esc_url\( \$sa_tarin \); \?>" class="[^"]*">~', $sa_th_dash, $sa_th_m ) ) {
	$sa_th_link_tag = $sa_th_m[0];
}
$sa_th_child = (string) file_get_contents( $theme . '/assets/css/child.css' );
sa_th_assert( false !== strpos( $sa_th_link_tag, 'bg-white' ) && false === strpos( $sa_th_link_tag, 'hover:text-white' ), '18j: the tarin link is a white box and its font stays red on hover' );
sa_th_assert( (bool) preg_match( '~\.sa-dashcard__tarin\s*\{[^}]*background-color:\s*#fff[^}]*color:\s*rgb\(var\(--sa-accent\)\)~s', $sa_th_child ), '18k: child.css paints the box white with the red accent font' );
sa_th_assert( (bool) preg_match( '~\.sa-dashcard__tarin\s*\{[^}]*box-shadow:(?:[^;]*,){3,}~s', $sa_th_child ) && false !== strpos( $sa_th_child, '.sa-dashcard__tarin:active' ), '18l: the box wears a deep multi-layer shadow and presses down on :active (3D feel)' );
sa_th_assert( false !== strpos( (string) file_get_contents( $theme . '/template-dashboard.php' ), 'get_header()' ), '19a: the dashboard now has the site header' );
sa_th_assert( false !== strpos( (string) file_get_contents( $theme . '/template-dashboard.php' ), 'get_footer()' ), '19b: the dashboard now has the site footer' );
sa_th_assert( false !== strpos( $module, 'function sa_tarin_ha_source' ), '20a: the source picker exists' );
sa_th_assert( false !== strpos( $module, 'wikipedia.org' ), '20b: Wikipedia is recognised' );
sa_th_assert( false !== strpos( $module, 'sa_tarin_ha_is_wiki' ), '20c: the non-Wikipedia rule is implemented' );

/* Style contract — pastel per field, one glyph per field. */
sa_th_assert( false !== strpos( $css, '.th-card--football' ), '11a: football has its own pastel theme' );
sa_th_assert( false !== strpos( $css, '.th-card--wrestling' ), '11b: wrestling has its own pastel theme' );
sa_th_assert( false !== strpos( $module, "'ball'" ) && false !== strpos( $module, "'medal'" ), '11c: glyphs are defined per field' );
sa_th_assert( false !== strpos( $module, "'atom'" ) && false !== strpos( $module, "'camera'" ), '11d: science and cinema glyphs are ready for growth' );

/* Data integrity — every figure needs a birthplace and a source. */
/*
 * 12a–12c — هر رکورد باید نام، شهر و منبع داشته باشد.
 *
 * v2.35.0: آرایه با کلیدهای هم‌ترازِ دست‌نویس نوشته نمی‌شود؛ از فایلِ
 * مولد ساخته می‌شود و فاصله‌گذاری‌اش یکدست نیست. پس به‌جای شمردنِ
 * رشته‌های فاصله‌دار، رکوردها را جدا می‌شماریم.
 */
$sa_th_records = preg_match_all( "/'name'\s*=>/u", $module, $sa_th_m );
sa_th_assert( 130 <= $sa_th_records, '12a: the page carries a real body of people (found ' . (int) $sa_th_records . ', need 130 or more — v2.37.0 added football and modern cinema)' );
sa_th_assert( $sa_th_records === (int) preg_match_all( "/'city'\s*=>/u", $module ), '12b: every person has a city' );
sa_th_assert( $sa_th_records === (int) preg_match_all( "/'source'\s*=>\s*'https?:\/\//u", $module ), '12c: every person carries a real http(s) source URL' );


/*
 * 12d–12f — نسلِ سینما (v2.36.0).
 *
 * دستور مالک: «چهره‌های معروف سینما قبل انقلاب و بعد انقلاب». پس هر دو دوره
 * باید در داده باشند و هر کارت سینما یک زادگاه داشته باشد.
 */
sa_th_assert( (int) preg_match_all( "/'theme'\s*=>\s*'cinema'/u", $module ) >= 35, '12d: the cinema generation is present' );
sa_th_assert( (int) preg_match_all( "/'era'\s*=>\s*'pre'/u", $module ) >= 15, '12e: pre-revolution cinema figures are represented (v2.37.0)' );
sa_th_assert( (int) preg_match_all( "/'era'\s*=>\s*'post'/u", $module ) >= 15, '12f: post-revolution cinema figures are represented' );
sa_th_assert( false !== strpos( $tpl, 'data-era' ), '12g: cards carry their era so the filter can work' );
sa_th_assert( false !== strpos( $tpl, 'th-filter--era' ), '12h: the era filter is rendered above the grid' );


/*
 * 12i–12l — v2.37.0: پیوند دوگانه و باگ فیلتر.
 *
 * دستور مالک: «لینک‌هایشان را متصل کن هم به استان و هم شهرستان» و
 * «بوشهر، البرز، اردبیل عدد دارند اما چیزی نشان نمی‌دهند».
 */
sa_th_assert( false !== strpos( $tpl, 'th-county-link' ), '12i: every card exposes its county as its own row' );
sa_th_assert( false !== strpos( $module, "['county_url']" ), '12j: the county link is resolved, not hand-written' );
sa_th_assert( false !== strpos( $tpl, "p.querySelectorAll( '.th-card' )" ), '12k: the era filter walks every card, not only era-tagged ones (Boushehr/Alborz/Ardabil bug)' );
sa_th_assert( false !== strpos( $css, '.th-prov[hidden]' ), '12l: a province emptied by a filter is actually hidden' );
sa_th_assert( (int) preg_match_all( "/'theme'\s*=>\s*'football'/u", $module ) >= 60, '12m: the football generation is present' );


/*
 * 12n–12p — قاعدهٔ نامکِ `-city` (v2.37.1).
 *
 * دستور مالک: «شهرهایی که پسوند سیتی دارند برای تمایز با نام استان هستند…
 * این موضوع را ثبت کن در اسناد که وقتی قصد آمارگیری دارند متوجه شوند.»
 * این ادعاها همان دام را در کد قفل می‌کنند: اگر روزی کسی تطبیق خام بنویسد
 * و پسوند را نادیده بگیرد، گیت قرمز می‌شود.
 */
sa_th_assert( false !== strpos( $module, "'-city' === substr" ), '12n: the `-city` suffix is handled when resolving a county link' );
sa_th_assert( false !== strpos( $module, "'-city' === substr( \$post_name, -5 )" ), '12o: the -city suffix is stripped by a five-character substr, not assumed' );
$sa_th_city_pairs = (int) preg_match_all( "/'slug' => '([^']*-city|[^']*-county)'/u", $sa_th_counties, $sa_th_cm );
sa_th_assert( $sa_th_city_pairs >= 10, '12p: the ten same-name-as-province counties are registered with a suffix (found ' . $sa_th_city_pairs . ')' );

$total = $GLOBALS['sa_th_pass'] + $GLOBALS['sa_th_fail'];
echo "\n" . str_repeat( '-', 52 ) . "\n";
printf( "ترین‌های سرزمین آریان: %d/%d assertions passed\n", $GLOBALS['sa_th_pass'], $total );
if ( $GLOBALS['sa_th_fail'] > 0 ) {
	echo "❌ " . $GLOBALS['sa_th_fail'] . " failed\n";
	exit( 1 );
}
echo "✅ all passed\n";
exit( 0 );

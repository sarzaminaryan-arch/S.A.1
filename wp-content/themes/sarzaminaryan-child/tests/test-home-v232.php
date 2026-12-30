<?php
/**
 * Guard: v2.32.0 owner round on the home page and the header brand.
 *
 * Runs without WordPress (plain PHP, like the other theme guards):
 *
 *   php wp-content/themes/sarzaminaryan-child/tests/test-home-v232.php
 *
 * Owner order (2026-11-30):
 *   1. the footer logo moves into the header, top-right, followed by a small red
 *      dot that blinks and the brand name in red, with the tagline «رتبه‌بندی و
 *      مقایسهٔ شهرهای ایران»;
 *   2. «ایران را دوباره کشف کن» becomes the ranking tagline (v2.50.32: the home
 *      H1 is «رتبه‌بندی شهرها و استان‌های ایران»);
 *   3. the «فیلتر سریع» block and its table are deleted and the hero ends right
 *      under the search field (the suggestions become a small dropdown);
 *   4. the bluish dashboard card gets deeper (not pink);
 *   5. the four main cards become four compact, minimal, pastel cards — about
 *      half the old height, the whole card clickable, one shared description box
 *      under the «معماری دانشنامه» heading;
 *   6. the ten recent cards are equal, translucent pastel, deeply shadowed, keep
 *      their font size, wrap long titles to two lines and show the article
 *      category in red in the corner instead of the date.
 *
 * Accessibility: the blinking dot is aria-hidden and the animation stops under
 * `prefers-reduced-motion`.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}

if ( ! defined( 'STDERR' ) ) {
	define( 'STDERR', fopen( 'php://output', 'w' ) );
}

define( 'SA_V232_DIR', dirname( __DIR__ ) . '/' );

$failures = 0;

/**
 * Assert one condition.
 *
 * @param bool   $condition Condition.
 * @param string $message   Message.
 * @return void
 */
function v232_assert( $condition, $message ) {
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
function v232_file( $relative ) {
	$path = SA_V232_DIR . $relative;
	return is_readable( $path ) ? (string) file_get_contents( $path ) : '';
}

$header  = v232_file( 'header.php' );
$footer  = v232_file( 'footer.php' );
$home    = v232_file( 'front-page.php' );
$css     = v232_file( 'assets/css/child.css' );
$js      = v232_file( 'assets/js/sa-2026.js' );

v232_assert( '' !== $header && '' !== $home, 'header.php and front-page.php are readable' );

/* 1 — header brand: real logo, red dot, red name, tagline --------------------- */
v232_assert( false !== strpos( $header, "sa_brand_logo( 'dark', 600 )" ), 'the header uses the footer (dark) brand logo asset — never a redrawn logo' );
v232_assert( false !== strpos( $header, 'sa-hf-brand__logo' ), 'the logo is rendered as sa-hf-brand__logo' );
v232_assert( (bool) preg_match( '~<a class="sa-hf-brand"~', $header ), 'the brand lockup is the first child of the header row, i.e. the top-right corner in RTL' );
v232_assert( false !== strpos( $header, 'sa-hf-brand__dot" aria-hidden="true"' ), 'the red dot is decorative for assistive tech' );
v232_assert( 1 === substr_count( $header, 'sa-hf-brand__dot' ), 'exactly one dot in the header' );
v232_assert( false !== strpos( $header, '$sa_tagline = \'رتبه‌بندی و مقایسهٔ شهرهای ایران\'' ), 'the header tagline is the ranking & comparison line' );

v232_assert( (bool) preg_match( '~\\.sa-hf-brand__dot\\s*\\{[^}]*background:\\s*rgb\\(var\\(--sa-accent\\)\\)~s', $css ), 'the dot uses the palette red' );
v232_assert( (bool) preg_match( '~\\.sa-hf-brand__dot\\s*\\{[^}]*animation:\\s*sa-brand-blink~s', $css ), 'the dot blinks' );
v232_assert( (bool) preg_match( '~@keyframes sa-brand-blink~', $css ), 'the blink keyframes exist' );
v232_assert( (bool) preg_match( '~@media \\(prefers-reduced-motion: reduce\\)\\s*\\{[^}]*\\.sa-hf-brand__dot\\s*\\{[^}]*animation:\\s*none~s', $css ), 'the blink stops for reduced-motion users' );
v232_assert( (bool) preg_match( '~\\.sa-hf-brand \\.sa-hf-brand__text strong\\s*\\{[^}]*color:\\s*rgb\\(var\\(--sa-accent\\)\\)~s', $css ), 'the brand name is written in red' );

/* 2 — the new tagline replaces the old slogan ------------------------------- */
v232_assert( false !== strpos( $home, 'رتبه‌بندی شهرها و استان‌های ایران' ), 'the h1 carries «رتبه‌بندی شهرها و استان‌های ایران»' );
v232_assert( false === strpos( $home, 'ایران را دوباره کشف کن' ), 'the old slogan is gone from the home page' );
v232_assert( false === strpos( $footer, 'ایران را دوباره کشف کن' ), 'the old slogan is gone from the footer' );

/* 3 — quick filter deleted, search becomes a dropdown ----------------------- */
v232_assert( false === strpos( $home, 'فیلتر سریع' ), 'the «فیلتر سریع» label is deleted' );
v232_assert( false === strpos( $home, 'data-sa-search-chip' ), 'its chips are deleted' );
v232_assert( false === strpos( $home, 'sa-search-panel' ), 'the always-open suggestion panel above the dashboard is deleted' );
v232_assert( false === strpos( $css, '.sa-search-panel' ) && false === strpos( $css, '.sa-search-results {' ), 'the dead panel styles are removed from child.css' );
v232_assert( false !== strpos( $js, "list.className = 'sa-hsearch'" ) && false !== strpos( $js, 'list.hidden = true' ), 'the results live in a dropdown that is hidden by default' );
v232_assert( false !== strpos( $js, "input.addEventListener('focus', render)" ), 'the dropdown opens on focus' );
v232_assert( false !== strpos( $js, "event.key === 'Escape'" ) && false !== strpos( $js, "event.key === 'ArrowDown'" ) && false !== strpos( $js, "event.key === 'Enter' && active >= 0" ), 'the dropdown keeps its keyboard contract (Esc, arrows, Enter on the highlight)' );

/* 4 — deeper dashboard card, not pink -------------------------------------- */
v232_assert( false === strpos( $home, 'sa-dashcard' ) && false !== strpos( $home, 'نقشهٔ تعاملی ایران' ), '2.48.0: the dashboard is a plain chip, no petrol card on the home page' );
v232_assert( (bool) preg_match( '~\\.sa-dashcard\\s*\\{[^}]*background-color:\\s*#101c2c~s', $css ), 'the card surface is dark petrol' );
v232_assert( false === stripos( $css, '--sa-dashboard: rgb(240 63 43' ), 'the dashboard was not turned into a pink card' );

/* 5 — v2.55.17/26 owner-approved distinct section hubs (replaces four paths). */
v232_assert( false !== strpos( $home, 'class="sa-fp-hubs"' ), '2.55.17: distinct icon hubs render in the current hub grid' );
v232_assert( 8 === preg_match_all( "~'sub'\\s*=>~", $home ), '2.55.26: exactly eight distinct major section hubs are configured' );
v232_assert( false !== strpos( $home, 'foreach ( $sa_hubs as $sa_hub )' ), 'all hubs share one consistent rendering loop' );
v232_assert( false !== strpos( $home, 'isset( $sa_used_urls[ $sa_norm ] )' ) && false !== strpos( $home, '$sa_hubs[]' ), 'duplicate hub URLs are excluded before rendering' );
v232_assert( false === strpos( $home, 'grid grid-cols-1 md:grid-cols-2 gap-6' ), 'the old tall two-column pillar grid is gone' );
foreach ( array( 'استان‌های ایران', 'شهرستان‌ها', 'جاذبه‌های گردشگری', 'آموزش و مهارت در طبیعت' ) as $v232_label ) {
	v232_assert( false !== strpos( $home, $v232_label ), 'pillar label «' . $v232_label . '» is present' );
}
v232_assert( false === strpos( $home, 'sa-tile' ) && false !== strpos( $home, 'href="<?php echo esc_url( $sa_hub[\'url\'] ); ?>"' ), 'each current hub uses its escaped real URL' );
preg_match( '~foreach \( \$sa_hubs as \$sa_hub \) : \?>(.*?)<\?php endforeach;~s', $home, $v232_hub_markup );
v232_assert( isset( $v232_hub_markup[1] ) && 1 === substr_count( $v232_hub_markup[1], '<a ' ) && 1 === substr_count( $v232_hub_markup[1], '</a>' ), 'every hub remains ONE anchor without nested links' );
foreach ( array( 'نقشهٔ تعاملی ایران', 'ورزش ایران', 'ترین‌های ایران', '۱۰۰ رنکینگ' ) as $v232_extra_label ) {
	v232_assert( false !== strpos( $home, $v232_extra_label ), 'current hub label «' . $v232_extra_label . '» is present' );
}
v232_assert( false === strpos( $home, 'sa-pillars-note' ), '2.48.0: no shared description box; each path carries its own one-line description' );
v232_assert( (bool) preg_match( '~\\.sa-tiles\\s*\\{[^}]*grid-template-columns:\\s*repeat\\(2,~s', $css ), 'phones get a two-up compact grid' );
v232_assert( (bool) preg_match( '~@media \\(min-width: 64rem\\)\\s*\\{\\s*\\.sa-tiles\\s*\\{[^}]*repeat\\(4,~s', $css ), 'desktops get four in a row' );
v232_assert( (bool) preg_match( '~\\.sa-tile\\s*\\{[^}]*min-block-size:\\s*4\\.9rem~s', $css ), 'the tiles are about half the old card height' );
v232_assert( (bool) preg_match( '~\\.sa-tile\\s*\\{[^}]*box-shadow:~s', $css ), 'the tiles keep a soft shadow' );
foreach ( array( 'sa-tile--navy', 'sa-tile--rose', 'sa-tile--amber', 'sa-tile--mint' ) as $v232_tone ) {
	v232_assert( false !== strpos( $css, '.' . $v232_tone . ' {' ), 'pastel tone ' . $v232_tone . ' is defined' );
}

/* 6 — ten equal pastel recent cards, category in red, no date --------------- */
v232_assert( false !== strpos( $home, 'recent-heading' ) && false === strpos( $home, 'sa-recent__kind' ), '2.49.0: recent articles render as link rows' );
v232_assert( false === strpos( $home, 'sa-recent__date' ), 'the date is removed from the cards' );
v232_assert( false !== strpos( $home, 'دقیقه مطالعه' ), '2.49.0: the secondary line is the reading time' );
v232_assert( (bool) preg_match( '~\\.sa-recent__kind\\s*\\{[^}]*color:\\s*rgb\\(var\\(--sa-accent\\)\\)~s', $css ), 'the corner label is red' );
v232_assert( (bool) preg_match( '~\\.sa-recent__title\\s*\\{[^}]*font-size:\\s*0\\.9rem~s', $css ), 'the card title font size did not change' );
v232_assert( (bool) preg_match( '~\\.sa-recent__title\\s*\\{[^}]*line-clamp:\\s*2~s', $css ), 'the title wraps to two lines at most' );
v232_assert( (bool) preg_match( '~\\.sa-recent__link\\s*\\{[^}]*min-block-size:~s', $css ), 'all cards share one height' );
v232_assert( (bool) preg_match( '~\\.sa-recent__link\\s*\\{[^}]*box-shadow:\\s*[^;]*24px 44px~s', $css ), 'the cards carry a deep soft shadow' );
v232_assert( (bool) preg_match( '~\\.sa-recent--sky \\.sa-recent__link~s', $css ) && (bool) preg_match( '~\\.sa-recent--amber \\.sa-recent__link~s', $css ), 'the four pastel card tints exist' );
v232_assert( false === strpos( $home, 'sa-recent__date' ) && false === strpos( $css, '.sa-recent__date' ), 'no dead date styles remain' );

/* v2.55.17 owner directive: five treasures and five recent articles. */
v232_assert( false !== strpos( $home, 'sa_home_popular_treasures( 5 )' ), 'current selected treasures rail requests exactly five items' );
v232_assert( false !== strpos( $home, 'sa_home_recent_articles( 5 )' ), 'current recent rail requests exactly five articles' );

if ( $failures > 0 ) {
	fwrite( STDERR, sprintf( "%d v2.32.0 assertion(s) failed.\n", $failures ) );
	exit( 1 );
}

echo "PASS: v2.32.0 (header logo + blinking red dot + red name, new tagline, quick filter deleted, dropdown search, deeper dashboard, eight deduplicated section hubs, five selected treasures and five recent articles)\n";

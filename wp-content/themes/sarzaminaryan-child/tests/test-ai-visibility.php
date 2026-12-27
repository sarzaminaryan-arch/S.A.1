<?php
/**
 * Standalone test: AI visibility bundle (2.22.48) — AI-1/AI-2/AI-4/AI-5.
 *
 * Locks the decisions recorded in docs/live-site/ai-visibility-plan.md:
 *
 *  1. robots.txt — the theme appends explicit AI-crawler groups on top of
 *     the existing rules: OAI-SearchBot and ChatGPT-User are allowed,
 *     GPTBot (training crawler) is blocked by the owner's decision of
 *     2026-11-12, and the core sitemap URL is advertised. Existing output
 *     is preserved verbatim, a non-public site keeps core's blanket
 *     Disallow, and the rules are never duplicated. v2.55.11 adds the
 *     parametric-/rankings/ shield: generic crawlers are disallowed,
 *     Googlebot/Bingbot keep access.
 *  2. /llms.txt is served by the theme (rewrite rule + query var +
 *     template_redirect fallback) with the site name, language, the real
 *     section archive URLs and the sitemap link.
 *  3. The Organization schema node carries alternateName "Sarzamin Aryan"
 *     and a Persian description (AI-4).
 *  4. The header brand link has an accessible name (aria-label). Since v2.24.11
 *     the cropped teal tile is gone; v2.32.0 brings the OFFICIAL lockup back
 *     (owner order: «همون لوگو رو بیار هدر»), so the only brand image allowed is
 *     the bundled `sa_brand_logo()` asset — never a redrawn or cropped logo, and
 *     it keeps decoding="async" (no lazy-load that could hide the header).
 *  5. In-text links are underlined (CSS lock) so they are distinguishable
 *     without colour alone (P5 accessibility follow-up), while buttons,
 *     chips, entity bars and TOC links keep their own affordances.
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-ai-visibility.php
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}
if ( ! defined( 'SA_CHILD_URI' ) ) {
	define( 'SA_CHILD_URI', 'https://sarzaminaryan.ir/wp-content/themes/sarzaminaryan-child/' );
}

$GLOBALS['sa_ai_filters'] = array();
function add_filter( $hook, $callback, $priority = 10, $args = 1 ) {
	$GLOBALS['sa_ai_filters'][ $hook ][] = $callback;
	return true;
}
function add_action( $hook, $callback = null, $priority = 10, $args = 1 ) {
	if ( null !== $callback ) {
		$GLOBALS['sa_ai_filters'][ $hook ][] = $callback;
	}
	return true;
}
function home_url( $path = '' ) {
	return 'https://sarzaminaryan.ir' . $path;
}
function get_theme_mod( $name, $default = false ) {
	unset( $name );
	return $default ? $default : '';
}
function get_bloginfo( $show = '' ) {
	unset( $show );
	return 'سرزمین آریان';
}
function sa_archive_url( $type ) {
	return home_url( '/' . $type . '/' );
}

function sa_ai_assert( $condition, $message ) {
	if ( ! $condition ) {
		fwrite( STDERR, "FAIL: {$message}\n" );
		exit( 1 );
	}
}

$theme_dir = dirname( __DIR__ );
require_once $theme_dir . '/inc/seo.php';
require_once $theme_dir . '/inc/schema.php';

/* ---- 1. robots.txt rules ------------------------------------------------ */

$core_robots = "User-agent: *\nDisallow: /wp-admin/\nAllow: /wp-admin/admin-ajax.php\n";
$out         = sa_ai_robots_txt( $core_robots, true );

sa_ai_assert( 0 === strpos( $out, $core_robots ), 'robots: existing rules are preserved verbatim at the top' );
sa_ai_assert( false !== strpos( $out, "User-agent: OAI-SearchBot\nAllow: /\n" ), 'robots: OAI-SearchBot explicitly allowed (AI-1)' );
sa_ai_assert( false !== strpos( $out, "User-agent: ChatGPT-User\nAllow: /\n" ), 'robots: ChatGPT-User explicitly allowed (AI-1)' );
sa_ai_assert( false !== strpos( $out, "User-agent: GPTBot\nDisallow: /\n" ), 'robots: GPTBot blocked (AI-2, owner decision 2026-11-12)' );
sa_ai_assert( false !== strpos( $out, 'Sitemap: https://sarzaminaryan.ir/wp-sitemap.xml' ), 'robots: core sitemap advertised (AI-1)' );

// v2.55.11 (owner order 2026-12-27, GA4 bot-traffic report 21–27 Dec 2026):
// parametric /rankings/ URLs closed to generic crawlers, open to the two
// search crawlers; the AI groups and Sitemap above stay untouched.
sa_ai_assert( false !== strpos( $out, "User-agent: *\nDisallow: /rankings/?*\n" ), 'robots: generic crawlers cannot crawl parametric /rankings/ URLs (v2.55.11)' );
sa_ai_assert( false !== strpos( $out, "User-agent: Googlebot\nAllow: /rankings/\nAllow: /rankings/?*\nDisallow: /wp-admin/\nAllow: /wp-admin/admin-ajax.php\n" ), 'robots: Googlebot keeps parametric /rankings/ access (v2.55.11)' );
sa_ai_assert( false !== strpos( $out, "User-agent: Bingbot\nAllow: /rankings/\nAllow: /rankings/?*\nDisallow: /wp-admin/\nAllow: /wp-admin/admin-ajax.php\n" ), 'robots: Bingbot keeps parametric /rankings/ access (v2.55.11)' );

$again = sa_ai_robots_txt( $out, true );
sa_ai_assert( 1 === substr_count( $again, 'OAI-SearchBot' ), 'robots: rules are never duplicated on re-run' );
sa_ai_assert( $out === $again, 'robots: a fully declared output is returned verbatim on re-run (v2.55.11)' );
sa_ai_assert( 1 === substr_count( $again, 'Disallow: /rankings/?*' ) && 1 === substr_count( $again, 'User-agent: Googlebot' ) && 1 === substr_count( $again, 'User-agent: Bingbot' ) && 1 === substr_count( $again, 'Sitemap:' ), 'robots: rankings groups and Sitemap are never duplicated on re-run (v2.55.11)' );

$private = sa_ai_robots_txt( "User-agent: *\nDisallow: /\n", 0 );
sa_ai_assert( "User-agent: *\nDisallow: /\n" === $private, 'robots: non-public site keeps the blanket Disallow untouched' );
sa_ai_assert( false === strpos( $private, 'GPTBot' ), 'robots: non-public site gets no AI groups' );
sa_ai_assert( false === strpos( $private, 'Googlebot' ) && false === strpos( $private, '/rankings/?*' ), 'robots: non-public site gets no rankings groups either (v2.55.11)' );

sa_ai_assert( isset( $GLOBALS['sa_ai_filters']['robots_txt'] ) && in_array( 'sa_ai_robots_txt', $GLOBALS['sa_ai_filters']['robots_txt'], true ), 'robots: robots_txt filter registered' );

/* ---- 2. llms.txt -------------------------------------------------------- */

$llms = sa_llms_txt_content();
sa_ai_assert( 0 === strpos( $llms, '# سرزمین آریان (Sarzamin Aryan)' ), 'llms: starts with the brand heading' );
sa_ai_assert( false !== strpos( $llms, 'fa-IR' ), 'llms: declares the site language' );
foreach ( array( 'province', 'city', 'attraction' ) as $section ) {
	sa_ai_assert( false !== strpos( $llms, 'https://sarzaminaryan.ir/' . $section . '/' ), "llms: links the {$section} archive" );
}
sa_ai_assert( false !== strpos( $llms, 'https://sarzaminaryan.ir/wp-sitemap.xml' ), 'llms: links the XML sitemap' );
sa_ai_assert( isset( $GLOBALS['sa_ai_filters']['query_vars'] ) && in_array( 'sa_llms_txt_query_vars', $GLOBALS['sa_ai_filters']['query_vars'], true ), 'llms: query var filter registered' );
sa_ai_assert( array( 'sa_llms_txt' ) === array_values( array_diff( sa_llms_txt_query_vars( array() ), array() ) ), 'llms: query var added' );
sa_ai_assert( isset( $GLOBALS['sa_ai_filters']['template_redirect'] ) && in_array( 'sa_llms_txt_serve', $GLOBALS['sa_ai_filters']['template_redirect'], true ), 'llms: template_redirect serving registered' );

$seo_src = (string) file_get_contents( $theme_dir . '/inc/seo.php' );
sa_ai_assert( false !== strpos( $seo_src, "add_rewrite_rule( '^llms\\.txt$', 'index.php?sa_llms_txt=1', 'top' );" ), 'llms: top rewrite rule for llms.txt registered' );
sa_ai_assert( false !== strpos( $seo_src, "'Content-Type: text/plain; charset=utf-8'" ), 'llms: served as plain text' );

/* ---- 3. Organization schema (AI-4) -------------------------------------- */

$org = sa_schema_organization();
sa_ai_assert( 'Organization' === $org['@type'], 'schema: Organization node type' );
sa_ai_assert( 'Sarzamin Aryan' === $org['alternateName'], 'schema: alternateName is the Latin brand (AI-4)' );
sa_ai_assert( isset( $org['description'] ) && '' !== trim( (string) $org['description'] ) && false !== strpos( $org['description'], 'ایران' ), 'schema: Persian description present (AI-4)' );
sa_ai_assert( isset( $org['logo']['url'] ) && false !== strpos( $org['logo']['url'], 'logo-dark-1200.webp' ), 'schema: bundled dark logo kept' );

/* ---- 4. Header brand link + logo ---------------------------------------- */

$header = (string) file_get_contents( $theme_dir . '/header.php' );
sa_ai_assert( false !== strpos( $header, 'class="sa-hf-brand" href="<?php echo esc_url( home_url( \'/\' ) ); ?>" rel="home" aria-label="' ), 'header: brand link carries an aria-label (discernible name without visible text)' );
sa_ai_assert( false !== strpos( $header, 'sa_brand_logo( \'dark\', 600 )' ), 'header: the brand image is the bundled sa_brand_logo() asset (v2.32.0 owner order)' );
sa_ai_assert( false === strpos( $header, 'wp_get_attachment_image' ) && false === strpos( $header, 'logo-light' ) && false === strpos( $header, 'logo-icon' ), 'header: no cropped tile and no second logo variant' );
sa_ai_assert( false !== strpos( $header, 'decoding="async"' ) && false === strpos( $header, 'loading="lazy"' ), 'header: the brand image is not lazy-loaded' );
sa_ai_assert( false !== strpos( $header, '<span class="sa-hf-brand__text' ), 'header: the brand text itself carries the name' );

/* v2.24.12 — owner request: a search icon in the top-left corner of the header. */
sa_ai_assert( false !== strpos( $header, 'data-sa-hsearch-toggle' ), 'header: search button sits in the top-left corner' );
sa_ai_assert( false !== strpos( $header, 'aria-label="جست‌وجو در سرزمین آریان"' ), 'header: the search button has an accessible name' );
sa_ai_assert( false !== strpos( $header, 'aria-expanded="false"' ), 'header: the search toggle declares its state' );
sa_ai_assert( false !== strpos( $header, 'role="search"' ), 'header: the search bar is a search landmark' );
sa_ai_assert( false !== strpos( $header, 'name="s"' ), 'header: the form submits the WordPress search query var' );
sa_ai_assert( false !== strpos( $header, 'for="sa-hf-search-input"' ), 'header: the input carries a real label' );
$child_css = (string) file_get_contents( $theme_dir . '/assets/css/child.css' );
sa_ai_assert( false !== strpos( $child_css, '.sa-hf-searchbtn' ), 'header: the search button ships its own styles' );
$interactions = (string) file_get_contents( $theme_dir . '/assets/js/sa-2026.js' );
sa_ai_assert( false !== strpos( $interactions, 'data-sa-hsearch-toggle' ), 'header: the search toggle is wired in JS' );
sa_ai_assert( false !== strpos( $interactions, 'initHeaderSearch' ), 'header: the search interaction has its own initialiser' );

/* ---- 5. In-text link underline (P5 accessibility follow-up) ------------- */

$css = (string) file_get_contents( $theme_dir . '/assets/css/child.css' );
$pos = strpos( $css, 'v2.22.48 — تشخیص‌پذیری لینک‌های درونِ متن' );
sa_ai_assert( false !== $pos, 'css: v2.22.48 link-distinguishability block exists' );
$block = substr( $css, $pos, 1600 );
sa_ai_assert( false !== strpos( $block, '.sa-archive__seo-index a' ), 'css: archive text-review links are covered' );
sa_ai_assert( false !== strpos( $block, '.sa-card__excerpt a' ), 'css: card excerpt links are covered' );
sa_ai_assert( false !== strpos( $block, '.site-main p a:not(.sa-btn):not(.sa-chip):not(.sa-bar):not(.sa-toc__link)' ), 'css: prose links underlined; buttons/chips/bars/TOC excluded' );
sa_ai_assert( false !== strpos( $block, 'text-decoration: underline;' ), 'css: in-text links get a non-colour cue (underline)' );
sa_ai_assert( false !== strpos( $block, 'text-underline-offset: 3px;' ), 'css: underline offset set for readability' );

echo "PASS: AI visibility bundle (robots GPTBot blocked + AI search allowed + parametric /rankings/ shield for Google/Bing, llms.txt, Organization alternateName/description, header aria-label/no-lazy, in-text link underline)\n";

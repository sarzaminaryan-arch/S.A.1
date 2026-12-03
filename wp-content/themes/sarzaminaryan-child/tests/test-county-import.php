<?php
/**
 * Standalone test: ورود مقالات شهرستان از ZIP — اعتبارسنجِ تمپلیت منتخب (2.39.0).
 *
 * The pure half of inc/county-import.php (normalize + validate) is exercised
 * without WordPress: a correct article passes; each owner rule — seven marked
 * sections, exact titles, no footnote numbers/links, no tables, sources 2–3
 * with the PAGE title, FAQ ≥ 3, coordinates, SEO keys, slug — is broken one at
 * a time and must come back as a located Persian error.
 *
 * Run with: php wp-content/themes/sarzaminaryan-child/tests/test-county-import.php
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}

// در اجرای واقعی CLI این ثابت‌ها از قبل تعریف‌اند؛ این‌جا فقط برای اجرا در محیط‌های بدون CLI.
if ( ! defined( 'STDERR' ) ) {
	define( 'STDERR', fopen( 'php://stderr', 'w' ) ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_system_operations_fopen
}

function sa_ci_assert( $condition, $message ) {
	if ( ! $condition ) {
		fwrite( STDERR, "FAIL: {$message}\n" );
		exit( 1 );
	}
}
class WP_Error { // phpcs:ignore Generic.Classes.OpeningBraceSameLine.ContentAfterBrace
	public $code;
	public $message;
	public function __construct( $code = '', $message = '' ) {
		$this->code    = $code;
		$this->message = $message;
	}
	public function get_error_message() {
		return $this->message;
	}
}
function is_wp_error( $t ) {
	return ( $t instanceof WP_Error );
}
function add_action() { return true; }
function add_submenu_page() { return true; }
function sanitize_title( $s ) {
	return trim( strtolower( preg_replace( '/[^a-z0-9]+/', '-', (string) $s ) ), '-' );
}
function wp_parse_url( $url, $component = -1 ) {
	return parse_url( (string) $url, $component );
}
function wp_json_encode( $d, $f = 0 ) {
	return json_encode( $d, $f | JSON_UNESCAPED_UNICODE );
}
function sa_fa_digits( $v ) {
	return strtr( (string) $v, array( '0' => '۰', '1' => '۱', '2' => '۲', '3' => '۳', '4' => '۴', '5' => '۵', '6' => '۶', '7' => '۷', '8' => '۸', '9' => '۹' ) );
}
function sa_is_forbidden_source_url( $url ) {
	return (bool) preg_match( '#booking\.com|tripadvisor\.com|wikidata\.org#i', (string) $url );
}

require_once dirname( __DIR__ ) . '/inc/county-import.php';

$theme_dir = dirname( __DIR__ );
$inc       = (string) file_get_contents( $theme_dir . '/inc/county-import.php' );

/* ---- a correct article, built the way the exporter builds it ------------------- */
$name   = 'تست‌آباد';
$titles = array();
foreach ( sa_county_zip_required_sections() as $key => $t ) {
	$titles[ $key ] = null === $t ? $name . '؛ شهر آزمایشی' : str_replace( '{n}', $name, $t );
}
$filler = function ( $n ) {
	$out = array();
	while ( count( $out ) < $n ) {
		$out[] = 'واژه';
	}
	return implode( ' ', $out ) . '.';
};
$sec = function ( $key, $words ) use ( $titles, $filler ) {
	return '<!-- sa:sec:' . $key . ' --><h2>' . $titles[ $key ] . '</h2><p>' . $filler( $words ) . '</p><!-- /sa:sec:' . $key . ' -->';
};
$prov_link = '<p>این شهرستان در <a href="/province/test-province/">استان آزمایشی</a> قرار دارد.</p>'; // قاعدهٔ پیوند درونی (مالک ۲ آذر ۱۴۰۵)
$body = str_replace( '</p><!-- /sa:sec:intro -->', '</p>' . $prov_link . '<!-- /sa:sec:intro -->', $sec( 'intro', 160 ) ) . $sec( 'map', 210 ) . $sec( 'history', 250 ) . $sec( 'people', 210 ) . $sec( 'economy', 210 ) . $sec( 'stay', 270 ) . $sec( 'modern', 420 );

$good = array(
	'slug'    => 'testville',
	'title'   => 'شهرستان تست‌آباد',
	'name'    => $name,
	'excerpt' => 'چکیدهٔ آزمایشی.',
	'content_html' => $body,
	'sources' => array(
		array( 'title' => 'نقشهٔ راه توسعهٔ شهرستان تست‌آباد منتشر شد', 'org' => 'خبرگزاری برنا', 'url' => 'https://borna.news/fa/news/1', 'date' => '۱۴۰۵/۰۸/۲۴' ),
		array( 'title' => 'گزارشی از طرح‌های آب‌رسانی به تست‌آباد', 'org' => 'خبرگزاری مهر', 'url' => 'https://www.mehrnews.com/news/2', 'date' => '۱۴۰۵/۰۸/۲۴' ),
	),
	'faq'     => array(
		array( 'q' => 'تست‌آباد کجاست؟', 'a' => 'در مرکز استان آزمایشی.' ),
		array( 'q' => 'بهترین زمان سفر؟', 'a' => 'بهار.' ),
		array( 'q' => 'اقامت کجا؟', 'a' => 'مهمانپذیر مرکز شهرستان.' ),
		array( 'q' => 'بیمارستان دارد؟', 'a' => 'بله، بیمارستان عمومی مرکز شهرستان.' ),
	),
	'seo'     => array( 'title' => 'شهرستان تست‌آباد | راهنمای سفر', 'description' => 'راهنمای کامل سفر به شهرستان تست‌آباد؛ موقعیت، تاریخ، اقتصاد، اقامت و چهرهٔ امروز.', 'keyword' => 'شهرستان تست‌آباد' ),
	'meta'    => array( 'lat' => '35.0', 'lng' => '51.0', 'sa_cty_climate' => 'معتدل' ),
);

$article  = sa_county_zip_normalize( $good );
sa_ci_assert( ! is_wp_error( $article ), 'normalize returns an article' );
sa_ci_assert( 'testville' === $article['slug'], 'slug kept' );
sa_ci_assert( false !== strpos( $article['meta']['sa_sources'], 'نقشهٔ راه توسعهٔ شهرستان تست‌آباد منتشر شد | خبرگزاری برنا | https://borna.news/fa/news/1' ), 'sources become sa_sources pipe lines' );
sa_ci_assert( 'شهرستان تست‌آباد | راهنمای سفر' === $article['meta']['sa_seo_title'], 'seo block becomes sa_seo_title' );
$problems = sa_county_zip_validate( $article );
sa_ci_assert( array() === $problems, 'a correct article passes the importer gate: ' . implode( ' | ', $problems ) );
echo "ok  a correct article passes\n";

/* ---- each owner rule, broken one at a time ------------------------------------ */
$variant = function ( $mutate ) use ( $good ) {
	$data = $good;
	$mutate( $data );
	return sa_county_zip_validate( sa_county_zip_normalize( $data ) );
};
$expect = function ( $problems, $needle, $label ) {
	foreach ( $problems as $p ) {
		if ( false !== strpos( $p, $needle ) ) {
			echo 'ok  ' . $label . "\n";
			return;
		}
	}
	fwrite( STDERR, "FAIL: {$label} — expected «{$needle}» in: " . implode( ' | ', $problems ) . "\n" );
	exit( 1 );
};

$expect( $variant( function ( &$d ) {
	$d['content_html'] = str_replace( '<!-- sa:sec:modern -->', '<!-- sa:sec:modern_x -->', $d['content_html'] );
} ), 'بخش اجباری غایب: modern', 'a page without the research section is returned' );

// internal links (owner rule ۲ آذر ۱۴۰۵): province → county → attraction and back.
$expect( $variant( function ( &$d ) use ( $prov_link ) {
	$d['content_html'] = str_replace( $prov_link, '<p>این شهرستان در استان آزمایشی قرار دارد.</p>', $d['content_html'] );
} ), 'پیوند درونی', 'a body without a link to its province page is returned' );
$internal = $variant( function ( &$d ) {
	$d['content_html'] = str_replace( '</p><!-- /sa:sec:stay -->', ' غار آزمون را در <a href="https://sarzaminyan.ir/attraction/test-cave/">راهنمای غار</a> ببینید.</p><!-- /sa:sec:stay -->', $d['content_html'] );
} );
sa_ci_assert( ! preg_match( '/لینک بیرونی|پیوند درونی/', implode( ' | ', $internal ) ), 'an internal attraction link is allowed: ' . implode( ' | ', $internal ) );
echo "ok  an internal link to a published attraction is allowed\n";
$expect( $variant( function ( &$d ) {
	$d['content_html'] = str_replace( '</p><!-- /sa:sec:stay -->', ' <a href="https://example.com/x">منبع بیرونی</a></p><!-- /sa:sec:stay -->', $d['content_html'] );
} ), 'لینک بیرونی', 'an external link in the body is still returned' );

$expect( $variant( function ( &$d ) use ( $titles ) {
	$d['content_html'] = str_replace( '<h2>' . $titles['people'] . '</h2>', '<h2>مردم و زبان</h2>', $d['content_html'] );
} ), 'تیتر باید مو‌به‌مو', 'a free-style H2 is returned with the exact expected title' );

$expect( $variant( function ( &$d ) {
	$d['content_html'] = str_replace( '</p><!-- /sa:sec:intro -->', ' <sup class="sa-cite"><a href="https://borna.news/fa/news/1">۱</a></sup></p><!-- /sa:sec:intro -->', $d['content_html'] );
} ), 'عدد ریز · بدنه: پانویس', 'a footnote number in the body is returned' );

$expect( $variant( function ( &$d ) {
	$d['content_html'] = str_replace( '</p><!-- /sa:sec:stay -->', ' <a href="https://borna.news/fa/news/1">منبع</a></p><!-- /sa:sec:stay -->', $d['content_html'] );
} ), 'عدد ریز · بدنه: لینک بیرونی', 'an external link in the body is returned' );

$expect( $variant( function ( &$d ) {
	$d['content_html'] .= '<table><tr><td>x</td></tr></table>';
} ), 'جدول · بدنه', 'a table anywhere in the body is returned' );

$expect( $variant( function ( &$d ) use ( $filler ) {
	$d['content_html'] = str_replace( '<p>' . $filler( 210 ) . '</p><!-- /sa:sec:economy -->', '<p>کوتاه.</p><!-- /sa:sec:economy -->', $d['content_html'] );
} ), 'کف واژه · بخش economy', 'a thin section is returned with its word count and floor' );

$expect( $variant( function ( &$d ) {
	$d['content_html'] = str_replace( 'واژه.', 'واژه باید', $d['content_html'] );
} ), 'واژهٔ ممنوع «باید»', 'the banned word «باید» is returned' );

$expect( $variant( function ( &$d ) {
	$d['sources'] = array( $d['sources'][0] );
} ), 'فقط ۱ منبع', 'a single source is returned' );

$expect( $variant( function ( &$d ) {
	$d['sources'][0]['title'] = 'borna.news';
} ), 'نه نام سایت یا دامنه', 'a source whose title is the site name is returned' );

$expect( $variant( function ( &$d ) {
	$d['sources'][0]['title'] = 'ویکی‌پدیا: تست‌آباد';
	$d['sources'][0]['url']   = 'https://fa.wikipedia.org/wiki/تست‌آباد';
	$d['sources'][1]['title'] = 'ویکی‌پدیا: استان';
	$d['sources'][1]['url']   = 'https://fa.wikipedia.org/wiki/استان';
} ), 'خط ویکی‌پدیا', 'two wikipedia lines are returned' );

$expect( $variant( function ( &$d ) {
	$d['sources'][1]['url'] = 'https://maps.google.com/?q=1';
} ), 'دامنهٔ ممنوع', 'a Google Maps source is returned' );

$expect( $variant( function ( &$d ) {
	$d['faq'] = array_slice( $d['faq'], 0, 2 );
} ), 'فقط ۲ پرسش', 'two FAQ rows are returned' );

$expect( $variant( function ( &$d ) {
	$d['meta']['lat'] = '48.1';
} ), 'lat/lng', 'coordinates outside Iran are returned' );

$expect( $variant( function ( &$d ) {
	unset( $d['seo']['description'] );
} ), 'sa_seo_description', 'a missing SEO description is returned' );

$expect( $variant( function ( &$d ) {
	$d['slug'] = 'تست';
} ), 'اسلاگ', 'a malformed slug is returned' );

$expect( $variant( function ( &$d ) {
	$d['filter'] = array( 'passed' => false );
} ), 'فیلتر', 'an article whose own filter report says «not passed» is returned' );

// the word count of `modern` is free: a 1500-word research section is never a problem
$free = $variant( function ( &$d ) use ( $filler ) {
	$d['content_html'] = str_replace( '<p>' . $filler( 420 ) . '</p><!-- /sa:sec:modern -->', '<p>' . $filler( 1500 ) . '</p><!-- /sa:sec:modern -->', $d['content_html'] );
} );
sa_ci_assert( array() === $free, 'modern has no ceiling: ' . implode( ' | ', $free ) );
echo "ok  the research section has no word ceiling\n";

// protected keys are never imported; the featured image is never touched
foreach ( sa_county_zip_protected_meta() as $k ) {
	sa_ci_assert( in_array( $k, array( 'sa_city_slug', 'sa_province_id', 'sa_schema_contained_in', 'sa_city_id', '_thumbnail_id', '_edit_lock', '_edit_last' ), true ), 'protected key list' );
}
sa_ci_assert( false !== strpos( $inc, "'_' === \$key[0]" ), 'meta keys starting with underscore are skipped' );
sa_ci_assert( false === strpos( $inc, 'set_post_thumbnail' ) && false === strpos( $inc, 'delete_post_thumbnail' ), 'the importer never touches the featured image' );
sa_ci_assert( false === strpos( $inc, 'wp_insert_post' ), 'the importer never creates a post — rewrite on the existing slug only' );
echo "ok  protected meta, featured image and «no new post» rules are in the importer\n";

echo "OK: county ZIP import gate (2.39.0)\n";

<?php
/**
 * ورود مقالات شهرستان از ZIP — تمپلیت منتخب شهرستان (v2.39.0).
 *
 * دستور مالک (۲ آذر ۱۴۰۵): «در داشبورد فعلی یک مسیر بده تا مقالات آماده را به‌صورت
 * ZIP با همهٔ جزئیات سئوِ منطبق با دروازه بگیرم و مستقیم وارد کنم (انتشار یا
 * پیش‌نویس، تکی یا گروهی)؛ ایجنت هر مقاله را به‌صورت یک ZIP آمادهٔ ورود تحویل می‌دهد.»
 *
 * هر ZIP = یک شهرستان:
 *   article.json   — اسلاگ، عنوان، نام، چکیده، متاها، منابع، پرسش‌ها، سئو (پایین‌تر: طرح)
 *   content.html   — بدنه با نشانگرهای `<!-- sa:sec:id -->` (یا `content_html` داخل JSON)
 *   filter-report.md / filter-report.json — اختیاری؛ گزارش فیلتر رباتیک (فقط نمایش)
 *
 * قواعد سخت (همان‌جا که فیلتر پایتون `tools/wp-agent/selected_template_filter.py`
 * می‌سنجد، این‌جا هم سمت سرور سنجیده می‌شود — یک مقاله فقط وقتی نوشته می‌شود که
 * همه را بگذراند؛ هر خطا با «محل» گزارش می‌شود و مقاله برگردانده می‌شود):
 *   - اسلاگ باید اسلاگِ یک شهرستانِ موجود باشد؛ **همیشه روی همان اسلاگ بازنویسی**،
 *     هرگز نوشتهٔ تازه ساخته نمی‌شود؛
 *   - هفت بخش اجباری با نشانگر سالم و به ترتیب: intro, map, history, people, economy,
 *     stay, modern (پژوهشِ امروزِ شهرستان — واژه آزاد)؛ food/notables اختیاری؛
 *     بخش بازنشسته (climate/sights/tips/card/request) ممنوع؛
 *   - تیتر هر بخش مو‌به‌مو تمپلیت (فقط نام شهرستان جای‌گذاری می‌شود)؛ بدون H1 در بدنه؛
 *   - بدون عدد ریز: هیچ `<sup>`، هیچ لینک بیرونی در بدنه (منابع فقط در انتها؛ پیوند درونی مجاز)؛
 *   - پیوند درونی (دستور مالک ۲ آذر ۱۴۰۵: استان ← شهرستان ← جاذبه): دست‌کم یک پیوند به /province/<استان>/
 *     در بدنه؛ پیوند به جاذبه‌های منتشرشده را فیلتر پایتون (فهرست رجیستری) پیش از ZIP می‌سنجد؛
 *   - بدون جدول؛ بدون «باید» و عبارت‌های تحریریه‌ای/جای‌نگهدار؛
 *   - کف واژهٔ بخش‌های شش‌گانه؛ بدنهٔ اجباری ≥ ۱۲۵۰ واژه؛
 *   - منابع: ۲ تا ۳ خط، هر خط «عنوانِ صفحه | سازمان | نشانی | تاریخ»، عنوان ≠ نام سایت،
 *     ≥ ۲ دامنه، ویکی ≤ ۱، بدون گوگل‌مپ/دامنهٔ ممنوع؛
 *   - پرسش‌های متداول ≥ ۳؛ مختصات در بازهٔ ایران؛ کلیدهای سئو پر؛
 *   - تصویر شاخص **دست نمی‌خورد** (همهٔ شهرستان‌ها تصویر دارند).
 *
 * پیش از هر نوشتن، یک پشتیبان از پست قبلی با ساز‌وکار پل ایجنت ساخته می‌شود
 * (sa_agent_snapshot_post + sa_agent_create_backup؛ در نبودِ آن‌ها یک رکورد سبک
 * در متای `_sa_county_zip_prev`).
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** تمپلیت: بخش‌های اجباری به ترتیب + تیتر دقیق (آینهٔ docs/live-site/county-selected-template.md). */
function sa_county_zip_required_sections() {
	return array(
		'intro'   => null, // تیتر آزاد: «{نام}؛ توصیف کوتاه»
		'map'     => 'شهرستان {n} کجاست؟ موقعیت، جغرافیا و همسایه‌ها',
		'history' => 'تاریخچه، پیشینه و میراث تاریخی {n}',
		'people'  => 'مردم، زبان، فرهنگ و هنرهای بومی',
		'economy' => 'اقتصاد، مشاغل و محصولات شاخص {n}',
		'stay'    => 'راهنمای سفر به {n}؛ مسیرها، اقامت و نکات ایمنی',
		'modern'  => '{n} امروز؛ زیرساخت، تحولات و چهرهٔ معاصر',
	);
}

/** بخش‌های اختیاری (هرگز تیتر خالی) و تیترشان. */
function sa_county_zip_optional_sections() {
	return array(
		'food'     => 'غذاها و سوغات {n}',
		'notables' => 'آنچه در {n} می‌بینید و تجربه می‌کنید',
	);
}

/** کف واژهٔ هر بخش اجباری؛ modern آزاد است (فقط دست‌کم یک پاراگراف کامل). */
function sa_county_zip_word_floors() {
	return array(
		'intro'   => 150,
		'map'     => 200,
		'history' => 240,
		'people'  => 200,
		'economy' => 200,
		'stay'    => 260,
		'modern'  => 20,
	);
}

/** کلیدهای متایی که هرگز از ZIP نوشته نمی‌شوند (ساختاری/محافظت‌شده). */
function sa_county_zip_protected_meta() {
	return array( 'sa_city_slug', 'sa_province_id', 'sa_schema_contained_in', 'sa_city_id', '_thumbnail_id', '_edit_lock', '_edit_last' );
}

/**
 * پاک‌سازی HTML بدنه برای شمارش واژه و بررسی‌های متنی.
 *
 * @param string $html HTML.
 * @return string متن ساده.
 */
function sa_county_zip_plain( $html ) {
	$t = preg_replace( '/<!--.*?-->/s', ' ', (string) $html );
	$t = preg_replace( '/<[^>]+>/', ' ', (string) $t );
	$t = str_replace( array( '&nbsp;', '&amp;', '&lt;', '&gt;', '&quot;', '&#8217;', '&zwnj;' ), array( ' ', '&', '<', '>', '"', '’', '‌' ), (string) $t );
	return trim( (string) preg_replace( '/\s+/u', ' ', $t ) );
}

/**
 * شمارش واژه (همان الگوی فیلتر پایتون: فقط حروفِ یونیکد، بدون رقم).
 *
 * @param string $text متن ساده.
 * @return int
 */
function sa_county_zip_words( $text ) {
	return (int) preg_match_all( '/[^\W\d_]+/u', (string) $text );
}

/**
 * برش یک بخش از روی نشانگرها.
 *
 * @param string $html بدنه.
 * @param string $key  شناسهٔ بخش.
 * @return string HTML درونی بخش ('' اگر نیست).
 */
function sa_county_zip_section( $html, $key ) {
	$m = array();
	if ( preg_match( '/<!--\s*sa:sec:' . preg_quote( $key, '/' ) . '\s*-->(.*?)<!--\s*\/sa:sec:' . preg_quote( $key, '/' ) . '\s*-->/s', (string) $html, $m ) ) {
		return $m[1];
	}
	return '';
}

/**
 * میزبان یک نشانی (بدون www).
 *
 * @param string $url نشانی.
 * @return string
 */
function sa_county_zip_host( $url ) {
	$host = strtolower( (string) wp_parse_url( (string) $url, PHP_URL_HOST ) );
	return (string) preg_replace( '/^www\./', '', $host );
}

/**
 * تجزیهٔ sa_sources (خط‌های «عنوان | سازمان | نشانی | تاریخ»، جداکنندهٔ --- برای یادداشت خصوصی).
 *
 * @param string $raw متن خام.
 * @return array[] {title, org, url, date}
 */
function sa_county_zip_parse_sources( $raw ) {
	$public = preg_split( '/^\s*-{3,}.*$/mu', (string) $raw, 2 );
	$lines  = preg_split( '/\r\n|\r|\n/', isset( $public[0] ) ? $public[0] : '' );
	$out    = array();
	foreach ( $lines as $line ) {
		$line = trim( $line );
		if ( '' === $line ) {
			continue;
		}
		$cols = array_map( 'trim', explode( '|', $line ) );
		$url  = '';
		if ( preg_match( '#https?://\S+#i', $line, $m ) ) {
			$url = rtrim( $m[0], '.,;' );
		}
		$title = isset( $cols[0] ) ? (string) preg_replace( '/^[0-9۰-۹]+[.)\-–—]\s+/u', '', $cols[0] ) : '';
		if ( $url && false !== strpos( $title, $url ) ) {
			$title = trim( str_replace( $url, '', $title ) );
		}
		$out[] = array(
			'title' => $title,
			'org'   => isset( $cols[1] ) ? $cols[1] : '',
			'url'   => $url,
			'date'  => isset( $cols[3] ) ? $cols[3] : ( isset( $cols[2] ) && ! preg_match( '#^https?://#i', $cols[2] ) ? $cols[2] : '' ),
		);
	}
	return $out;
}

/**
 * خواندن و نرمال‌سازی یک پوشهٔ ZIP بازشده به «مقاله».
 *
 * @param string $dir پوشه.
 * @return array|WP_Error
 */
function sa_county_zip_read_dir( $dir ) {
	$path = trailingslashit( (string) $dir ) . 'article.json';
	if ( ! is_readable( $path ) ) {
		return new WP_Error( 'sa_county_zip_no_json', 'article.json در ZIP نیست.' );
	}
	$json = file_get_contents( $path ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_get_contents_file_get_contents -- فایل موقتِ بارگذاری‌شده.
	$data = is_string( $json ) ? json_decode( $json, true ) : null;
	if ( ! is_array( $data ) ) {
		return new WP_Error( 'sa_county_zip_bad_json', 'article.json درست نیست (JSON نامعتبر).' );
	}
	$html_file = trailingslashit( (string) $dir ) . 'content.html';
	if ( empty( $data['content_html'] ) && is_readable( $html_file ) ) {
		$data['content_html'] = (string) file_get_contents( $html_file ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_get_contents_file_get_contents
	}
	return sa_county_zip_normalize( $data );
}

/**
 * نرمال‌سازی مقاله: منابع/پرسش‌ها/سئو به شکل متا، نام شهرستان، اسلاگ.
 *
 * @param array $data JSON خام.
 * @return array|WP_Error
 */
function sa_county_zip_normalize( $data ) {
	$a = array(
		'slug'    => isset( $data['slug'] ) ? trim( (string) $data['slug'] ) : '',
		'title'   => isset( $data['title'] ) ? trim( (string) $data['title'] ) : '',
		'name'    => isset( $data['name'] ) ? trim( (string) $data['name'] ) : '',
		'excerpt' => isset( $data['excerpt'] ) ? trim( (string) $data['excerpt'] ) : '',
		'content' => isset( $data['content_html'] ) ? (string) $data['content_html'] : '',
		'meta'    => array(),
		'status'  => isset( $data['status'] ) ? (string) $data['status'] : '',
	);
	$a['slug'] = sanitize_title( $a['slug'] );
	if ( '' === $a['name'] ) {
		$a['name'] = trim( str_replace( 'شهرستان ', '', $a['title'] ) );
	}
	$meta = isset( $data['meta'] ) && is_array( $data['meta'] ) ? $data['meta'] : array();
	foreach ( $meta as $k => $v ) {
		if ( is_scalar( $v ) ) {
			$a['meta'][ (string) $k ] = (string) $v;
		}
	}
	// منابع به شکل ساختاری → خطوط لوله‌ای sa_sources (اگر meta.sa_sources نیامده باشد).
	if ( ! empty( $data['sources'] ) && is_array( $data['sources'] ) ) {
		$lines = array();
		foreach ( $data['sources'] as $s ) {
			if ( ! is_array( $s ) || empty( $s['url'] ) ) {
				continue;
			}
			$lines[] = implode( ' | ', array( isset( $s['title'] ) ? $s['title'] : '', isset( $s['org'] ) ? $s['org'] : '', $s['url'], isset( $s['date'] ) ? $s['date'] : '' ) );
		}
		$a['meta']['sa_sources'] = implode( "\n", $lines );
	}
	if ( ! empty( $data['faq'] ) && is_array( $data['faq'] ) ) {
		$rows = array();
		foreach ( $data['faq'] as $f ) {
			if ( is_array( $f ) && isset( $f['q'], $f['a'] ) && '' !== trim( (string) $f['q'] ) && '' !== trim( (string) $f['a'] ) ) {
				$rows[] = array( 'q' => (string) $f['q'], 'a' => (string) $f['a'] );
			}
		}
		$a['meta']['sa_faq'] = wp_json_encode( $rows, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES );
	}
	if ( ! empty( $data['seo'] ) && is_array( $data['seo'] ) ) {
		$map = array( 'title' => 'sa_seo_title', 'description' => 'sa_seo_description', 'keyword' => 'sa_focus_keyword', 'og_title' => 'sa_og_title', 'og_description' => 'sa_og_description' );
		foreach ( $map as $from => $to ) {
			if ( isset( $data['seo'][ $from ] ) && is_scalar( $data['seo'][ $from ] ) ) {
				$a['meta'][ $to ] = (string) $data['seo'][ $from ];
			}
		}
	}
	$a['filter_passed'] = isset( $data['filter'] ) && is_array( $data['filter'] ) && array_key_exists( 'passed', $data['filter'] ) ? (bool) $data['filter']['passed'] : null;
	return $a;
}

/**
 * اعتبارسنجی کامل یک مقالهٔ نرمال‌شده — تابع خالص (بدون پایگاه‌داده)؛ همان قواعد فیلتر پایتون.
 *
 * @param array $a مقالهٔ نرمال‌شده.
 * @return array فهرست خطاها (پارسی، با محل)؛ خالی = قبول.
 */
function sa_county_zip_validate( $a ) {
	$problems = array();
	if ( ! preg_match( '/^[a-z0-9]+(?:-[a-z0-9]+)*$/', (string) $a['slug'] ) ) {
		$problems[] = 'اسلاگ: «' . $a['slug'] . '» معتبر نیست (حروف کوچک لاتین و خط تیره).';
	}
	$name   = (string) $a['name'];
	$html   = (string) $a['content'];
	$fa     = function_exists( 'sa_fa_digits' ) ? 'sa_fa_digits' : 'strval';
	if ( '' === $name ) {
		$problems[] = 'نام شهرستان خالی است (title یا name).';
	}
	if ( '' === trim( $html ) ) {
		$problems[] = 'بدنه (content_html یا content.html) خالی است.';
		return $problems;
	}

	// ۱) نشانگرها: بخش‌های اجباری، یک جفت سالم، ترتیب، بدون بازنشسته.
	$required = sa_county_zip_required_sections();
	$optional = sa_county_zip_optional_sections();
	preg_match_all( '/<!--\s*sa:sec:([a-z_]+)\s*-->/', $html, $om, PREG_OFFSET_CAPTURE );
	$opens    = array();
	$open_pos = array();
	foreach ( $om[1] as $o ) {
		$opens[]    = $o[0];
		$open_pos[] = (int) $o[1];
	}
	if ( ! $opens ) {
		$problems[] = 'ساختار: هیچ نشانگر sa:sec نیست — صفحه باید کامل با تمپلیت منتخب ساخته شود.';
	}
	foreach ( array( 'climate', 'sights', 'tips', 'card', 'request' ) as $retired ) {
		if ( in_array( $retired, $opens, true ) ) {
			$problems[] = 'ساختار · بخش ' . $retired . ': نشانگر بخش بازنشسته/حذف‌شده.';
		}
	}
	foreach ( array_merge( array_keys( $required ), array_keys( $optional ) ) as $key ) {
		$n_open  = substr_count( $html, '<!-- sa:sec:' . $key . ' -->' );
		$n_close = substr_count( $html, '<!-- /sa:sec:' . $key . ' -->' );
		if ( $n_open > 1 || $n_close > 1 || ( $n_open !== $n_close ) ) {
			$problems[] = 'ساختار · بخش ' . $key . ': نشانگر باز/بسته یک جفت سالم نیست (' . $fa( (string) $n_open ) . ' باز، ' . $fa( (string) $n_close ) . ' بسته).';
		}
	}
	$missing = array_diff( array_keys( $required ), $opens );
	if ( $missing ) {
		$problems[] = 'ساختار · بدنه: بخش اجباری غایب: ' . implode( '، ', $missing ) . '.';
	}
	$order = array_values( array_intersect( $opens, array_keys( $required ) ) );
	if ( ! $missing && $order !== array_keys( $required ) ) {
		$problems[] = 'ساختار · بدنه: ترتیب بخش‌ها غلط: ' . implode( ' ← ', $order ) . '.';
	}
	$unknown = array_diff( $opens, array_merge( array_keys( $required ), array_keys( $optional ) ) );
	if ( $unknown ) {
		$problems[] = 'ساختار · بدنه: نشانگر ناشناخته: ' . implode( '، ', $unknown ) . '.';
	}

	// ۲) تیترها: در هر بخش دقیقاً یک H2 مو‌به‌مو تمپلیت؛ H2 بیرون از بخش‌ها و H1 ممنوع.
	preg_match_all( '/<h([1-6])\b[^>]*>(.*?)<\/h\1>/is', $html, $hm, PREG_OFFSET_CAPTURE );
	$marker_spans = array();
	foreach ( $opens as $i => $key ) {
		$start = $open_pos[ $i ];
		$close = strpos( $html, '<!-- /sa:sec:' . $key . ' -->', $start );
		if ( false !== $close ) {
			$marker_spans[] = array( $key, $start, $close );
		}
	}
	foreach ( $hm[0] as $i => $full ) {
		$level = (int) $hm[1][ $i ][0];
		$pos   = (int) $hm[0][ $i ][1];
		$text  = trim( (string) preg_replace( '/\s+/u', ' ', sa_county_zip_plain( $hm[2][ $i ][0] ) ) );
		$in    = null;
		foreach ( $marker_spans as $span ) {
			if ( $pos > $span[1] && $pos < $span[2] ) {
				$in = $span[0];
				break;
			}
		}
		if ( 1 === $level ) {
			$problems[] = 'ساختار · بدنه: تیتر H1 در بدنه (قالب خودش H1 می‌سازد): «' . $text . '».';
			continue;
		}
		if ( 2 !== $level ) {
			continue;
		}
		if ( null === $in ) {
			$problems[] = 'تیتر · بیرون از نشانگرها: H2 بیرون از بخش‌ها: «' . $text . '».';
			continue;
		}
		if ( 'intro' === $in ) {
			if ( 0 !== strpos( $text, $name . '؛' ) && 0 !== strpos( $text, 'شهرستان ' . $name . '؛' ) ) {
				$problems[] = 'تیتر · بخش intro · H2: تیتر باید با «' . $name . '؛» آغاز شود · «' . $text . '».';
			}
			continue;
		}
		$expected = isset( $required[ $in ] ) ? $required[ $in ] : ( isset( $optional[ $in ] ) ? $optional[ $in ] : null );
		if ( null === $expected ) {
			continue;
		}
		$expected = str_replace( '{n}', $name, $expected );
		if ( $text !== $expected ) {
			$problems[] = 'تیتر · بخش ' . $in . ' · H2: تیتر باید مو‌به‌مو «' . $expected . '» باشد · «' . $text . '».';
		}
	}
	foreach ( array_keys( $required ) as $key ) {
		$sec = sa_county_zip_section( $html, $key );
		if ( '' === $sec ) {
			continue;
		}
		$n_h2 = preg_match_all( '/<h2\b/i', $sec );
		if ( 'intro' === $key && $n_h2 < 1 ) {
			$problems[] = 'تیتر · بخش intro: H2 ندارد.';
		} elseif ( 'intro' !== $key && 1 !== $n_h2 ) {
			$problems[] = 'تیتر · بخش ' . $key . ': دقیقاً یک H2 لازم است (' . $fa( (string) $n_h2 ) . ' تا هست).';
		}
	}

	// ۳) کف واژه.
	$total = 0;
	foreach ( sa_county_zip_word_floors() as $key => $floor ) {
		$sec = sa_county_zip_section( $html, $key );
		if ( '' === $sec ) {
			continue;
		}
		$w = sa_county_zip_words( sa_county_zip_plain( $sec ) );
		if ( 'modern' !== $key ) {
			$total += $w;
		}
		if ( $w < $floor ) {
			$problems[] = 'کف واژه · بخش ' . $key . ': ' . $fa( (string) $w ) . ' واژه؛ کف ' . $fa( (string) $floor ) . ( 'modern' === $key ? ' (واژه آزاد، اما دست‌کم یک پاراگراف کامل)' : ' — پاراگراف مستند در همان بخش اضافه کن' ) . '.';
		}
	}
	if ( $total && $total < 1250 ) {
		$problems[] = 'کف واژه · بدنهٔ اجباری: ' . $fa( (string) $total ) . ' واژه؛ کف ' . $fa( '1250' ) . '.';
	}

	// ۴) عدد ریز، جدول، لینک بیرونی، کد جا‌مانده.
	$body_nosup = (string) preg_replace( '/<sup\b[^>]*>.*?<\/sup>/is', '', $html );
	if ( false !== stripos( $html, '<sup' ) ) {
		$problems[] = 'عدد ریز · بدنه: پانویس/نشانگر عددی (<sup>) در بدنه — منابع فقط در انتها (sa_sources).';
	}
	// لینک بیرونی = مطلقِ غیرهم‌میزبان؛ پیوند درونیِ هم‌میزبان یا نسبی مجاز است (عدد ریز نمی‌سازد).
	$home_host = function_exists( 'home_url' ) ? sa_county_zip_host( (string) home_url() ) : 'sarzaminyan.ir';
	if ( '' === $home_host ) {
		$home_host = 'sarzaminyan.ir';
	}
	if ( preg_match_all( '/<a\b[^>]*href=["\']([^"\']+)["\']/i', $body_nosup, $mm ) ) {
		foreach ( $mm[1] as $href ) {
			$h = sa_county_zip_host( $href );
			if ( '' !== $h && $h !== $home_host ) {
				$problems[] = 'عدد ریز · بدنه: لینک بیرونی در بدنه (' . $h . ') — قالب آن را به پانویس عددی تبدیل می‌کند؛ نشانی را به sa_sources ببر.';
			}
		}
	}
	// پیوند درونی: استان ← شهرستان ← جاذبه. برعکس‌ها را قالب رندر می‌کند؛ درونِ متنِ شهرستان دست‌کم یک پیوند به استان لازم است.
	if ( ! preg_match( '/<a\b[^>]*href=["\'](?:https?:\/\/(?:www\.)?' . preg_quote( $home_host, '/' ) . ')?\/province\/[a-z0-9-]+\/?(?:[#?][^"\']*)?["\']/i', $html ) ) {
		$problems[] = 'پیوند درونی · بدنه: پیوندی به صفحهٔ استان نیست — یک پیوند به /province/<استان>/ در بخش intro یا map بده (متنِ پیوند = نام استان).';
	}
	if ( false !== strpos( $html, '```' ) ) {
		$problems[] = 'بدنه: علامت ``` در محتوا.';
	}
	if ( preg_match( '/<(table|tr|td|th)\b|<!--\s*wp:table/i', $html ) ) {
		$problems[] = 'جدول · بدنه: جدول (HTML یا بلوک گوتنبرگ) در بدنه — هیچ جدولی مجاز نیست.';
	}

	// ۵) زبان: واژه‌های ممنوع، جای‌نگهدار، حرف عربی.
	$plain = sa_county_zip_plain( $html );
	foreach ( array( 'باید', 'راستش', 'به‌زودی', 'در حال ساخت', 'کلنگ', 'اسرائیل', 'اسراییل', 'منبع معتبر', 'فاقد منبع', 'بدون منبع', 'تأیید نمی‌شود', 'تایید نمی‌شود', 'بررسی بیشتر', 'بازبینی', 'منبعی یافت' ) as $bad ) {
		if ( false !== strpos( $plain, $bad ) ) {
			$problems[] = 'زبان · بدنه: واژهٔ ممنوع «' . $bad . '».';
		}
	}
	foreach ( array( 'تطبیق با مرکز آمار لازم است', 'پس از بازبینی نقشه', 'نیازمند بررسی', 'نامشخص', 'منبع پایهٔ شهرستان', 'تأیید نشده', 'در حال تکمیل', 'placeholder', 'TODO', '[منبع', 'منبع؟', 'بازبینی شود', 'تقریبی و نیازمند', 'برآوردی و', 'ثبت نشده', 'یادداشت اصلاحی', 'جمع‌بندی اصلاحی', 'دادهٔ پایهٔ شهرستان', 'لازم است' ) as $ph ) {
		if ( false !== strpos( $plain, $ph ) ) {
			$problems[] = 'جای‌نگهدار · بدنه: عبارت تحریریهٔ ممنوع «' . $ph . '».';
		}
	}
	foreach ( array( 'ك' => 'ک', 'ي' => 'ی', 'ة' => 'ه' ) as $ar => $fa_ch ) {
		if ( false !== strpos( $plain, $ar ) ) {
			$problems[] = 'زبان · بدنه: حرف عربی «' . $ar . '» جای «' . $fa_ch . '».';
		}
	}

	// ۶) منابع: ۲ تا ۳ خط، عنوانِ صفحه، ≥ ۲ دامنه، ویکی ≤ ۱، بدون گوگل‌مپ/دامنهٔ ممنوع.
	$sources = sa_county_zip_parse_sources( isset( $a['meta']['sa_sources'] ) ? $a['meta']['sa_sources'] : '' );
	if ( ! $sources ) {
		$problems[] = 'منابع · sa_sources: هیچ خط منبعی نیست — ۲ یا ۳ منبع دقیق لازم است.';
	} else {
		$rendered = array();
		foreach ( $sources as $i => $s ) {
			$where = 'منابع · خط ' . $fa( (string) ( $i + 1 ) );
			if ( '' === $s['url'] ) {
				$problems[] = $where . ': نشانی ندارد.';
				continue;
			}
			$host = sa_county_zip_host( $s['url'] );
			$google = in_array( $host, array( 'google.com', 'maps.google.com', 'goo.gl', 'maps.app.goo.gl' ), true );
			if ( $google || ( function_exists( 'sa_is_forbidden_source_url' ) && sa_is_forbidden_source_url( $s['url'] ) ) ) {
				$problems[] = $where . ': دامنهٔ ممنوع قالب: ' . $host . '.';
				continue;
			}
			$path = (string) wp_parse_url( $s['url'], PHP_URL_PATH );
			if ( '' === $path || '/' === $path ) {
				$problems[] = $where . ': نشانی فقط دامنه است — نشانیِ دقیقِ همان صفحه‌ای که از آن برداشت شده را بده.';
			}
			$t = (string) $s['title'];
			if ( '' === $t || $t === $s['url'] || $host === strtolower( $t ) || preg_match( '/^[a-z0-9.\-]+\.[a-z]{2,}$/i', $t ) ) {
				$problems[] = $where . ': عنوان باید «اسم همان صفحه‌ای باشد که از آن برداشت شده» باشد، نه نام سایت یا دامنه.';
			} elseif ( mb_strlen( $t ) < 12 ) {
				$problems[] = $where . ': عنوان صفحه خیلی کوتاه است (' . $fa( (string) mb_strlen( $t ) ) . ' نویسه).';
			}
			$rendered[] = $s;
		}
		if ( count( $rendered ) < 2 ) {
			$problems[] = 'منابع · sa_sources: فقط ' . $fa( (string) count( $rendered ) ) . ' منبع رندرشده (کف ۲).';
		}
		if ( count( $rendered ) > 3 ) {
			$problems[] = 'منابع · sa_sources: ' . $fa( (string) count( $rendered ) ) . ' منبع — مالک ۲ تا ۳ کافی می‌داند.';
		}
		$hosts = array();
		foreach ( $rendered as $s ) {
			$hosts[] = sa_county_zip_host( $s['url'] );
		}
		if ( count( array_unique( $hosts ) ) < 2 ) {
			$problems[] = 'منابع · sa_sources: کمتر از دو دامنهٔ مستقل.';
		}
		$wiki = 0;
		foreach ( $rendered as $s ) {
			if ( false !== strpos( sa_county_zip_host( $s['url'] ), 'wikipedia.org' ) ) {
				$wiki++;
			}
		}
		if ( $wiki > 1 ) {
			$problems[] = 'منابع · sa_sources: ' . $fa( (string) $wiki ) . ' خط ویکی‌پدیا (حداکثر ۱).';
		}
	}

	// ۷) پرسش‌ها، مختصات، سئو.
	$faq = json_decode( (string) ( isset( $a['meta']['sa_faq'] ) ? $a['meta']['sa_faq'] : '' ), true );
	$faq = is_array( $faq ) ? array_filter( $faq, function ( $r ) {
		return is_array( $r ) && ! empty( $r['q'] ) && ! empty( $r['a'] );
	} ) : array();
	if ( count( $faq ) < 3 ) {
		$problems[] = 'متا · sa_faq: فقط ' . $fa( (string) count( $faq ) ) . ' پرسش معتبر (کف ۳، هدف ۵–۷).';
	}
	$lat = isset( $a['meta']['lat'] ) ? $a['meta']['lat'] : ( isset( $a['meta']['sa_city_latitude'] ) ? $a['meta']['sa_city_latitude'] : '' );
	$lng = isset( $a['meta']['lng'] ) ? $a['meta']['lng'] : ( isset( $a['meta']['sa_city_longitude'] ) ? $a['meta']['sa_city_longitude'] : '' );
	$lat = (float) str_replace( array( '۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹', '٫' ), array( '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '.' ), (string) $lat );
	$lng = (float) str_replace( array( '۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹', '٫' ), array( '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '.' ), (string) $lng );
	if ( ! ( $lat >= 25 && $lat <= 40 && $lng >= 44 && $lng <= 63.8 ) ) {
		$problems[] = 'متا · lat/lng: مختصات ندارد یا بیرون بازهٔ ایران است (lat ۲۵–۴۰، lng ۴۴–۶۳٫۸).';
	}
	foreach ( array( 'sa_seo_title', 'sa_seo_description', 'sa_focus_keyword' ) as $k ) {
		if ( empty( $a['meta'][ $k ] ) ) {
			$problems[] = 'متا · ' . $k . ': کلید سئو خالی است.';
		}
	}
	if ( false === $a['filter_passed'] ) {
		$problems[] = 'فیلتر: article.json گزارش «عبور نکرده» دارد (filter.passed = false) — مقاله اول باید فیلتر رباتیک را بگذراند.';
	}
	return $problems;
}

/**
 * یافتن پست شهرستان با اسلاگ — هرگز پست تازه ساخته نمی‌شود.
 *
 * @param string $slug اسلاگ.
 * @return WP_Post|null
 */
function sa_county_zip_find_post( $slug ) {
	$posts = get_posts( array(
		'post_type'      => 'city',
		'name'           => $slug,
		'post_status'    => 'any',
		'numberposts'    => 1,
		'fields'         => 'ids',
		'no_found_rows'  => true,
	) );
	if ( $posts ) {
		return get_post( (int) $posts[0] );
	}
	$posts = get_posts( array(
		'post_type'      => 'city',
		'post_status'    => 'any',
		'numberposts'    => 1,
		'fields'         => 'ids',
		'no_found_rows'  => true,
		'meta_key'       => 'sa_city_slug', // phpcs:ignore WordPress.DB.SlowDBQuery.slow_db_query_meta_key
		'meta_value'     => $slug, // phpcs:ignore WordPress.DB.SlowDBQuery.slow_db_query_meta_value
	) );
	return $posts ? get_post( (int) $posts[0] ) : null;
}

/**
 * نوشتن مقاله روی پست موجود.
 *
 * @param array  $a      مقالهٔ نرمال‌شده و اعتبارسنجی‌شده.
 * @param string $status publish|draft.
 * @return array|WP_Error خلاصهٔ نتیجه.
 */
function sa_county_zip_apply( $a, $status ) {
	$post = sa_county_zip_find_post( $a['slug'] );
	if ( ! $post ) {
		return new WP_Error( 'sa_county_zip_no_post', 'اسلاگ «' . $a['slug'] . '» در شهرستان‌های قالب نیست — بازنویسی فقط روی همان اسلاگ قبلی؛ نوشتهٔ تازه ساخته نمی‌شود.' );
	}
	$post_id = (int) $post->ID;

	// پشتیبان پیش از تغییر.
	if ( function_exists( 'sa_agent_snapshot_post' ) && function_exists( 'sa_agent_create_backup' ) ) {
		$snapshot = sa_agent_snapshot_post( $post_id );
		if ( is_array( $snapshot ) ) {
			$b = sa_agent_create_backup( 'post', $post_id, $snapshot, 'ورود ZIP تمپلیت منتخب شهرستان' );
			if ( is_wp_error( $b ) ) {
				return $b;
			}
		}
	} else {
		update_post_meta( $post_id, '_sa_county_zip_prev', array(
			'title'   => $post->post_title,
			'content' => $post->post_content,
			'excerpt' => $post->post_excerpt,
			'status'  => $post->post_status,
			'at'      => time(),
		) );
	}

	$postarr = array(
		'ID'            => $post_id,
		'post_content'  => $a['content'],
		'post_excerpt'  => $a['excerpt'],
		'post_status'   => $status,
	);
	if ( '' !== $a['title'] ) {
		$postarr['post_title'] = $a['title'];
	}
	$saved = wp_update_post( wp_slash( $postarr ), true );
	if ( is_wp_error( $saved ) ) {
		return $saved;
	}

	$protected = sa_county_zip_protected_meta();
	$written   = 0;
	foreach ( $a['meta'] as $key => $value ) {
		$key = (string) $key;
		if ( '' === $key || '_' === $key[0] || in_array( $key, $protected, true ) ) {
			continue;
		}
		if ( 0 !== strpos( $key, 'sa_' ) && ! in_array( $key, array( 'lat', 'lng' ), true ) ) {
			continue;
		}
		if ( 'sa_faq' === $key ) {
			$rows = json_decode( (string) $value, true );
			if ( ! is_array( $rows ) ) {
				continue;
			}
			update_post_meta( $post_id, 'sa_faq', wp_slash( wp_json_encode( array_values( $rows ), JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES ) ) );
		} else {
			update_post_meta( $post_id, $key, $value );
		}
		$written++;
	}
	clean_post_cache( $post_id );
	if ( function_exists( 'sa_flush_relation_cache' ) ) {
		sa_flush_relation_cache( $post_id, 'city' );
	}

	return array(
		'post_id' => $post_id,
		'status'  => $status,
		'words'   => sa_county_zip_words( sa_county_zip_plain( $a['content'] ) ),
		'meta'    => $written,
		'link'    => get_edit_post_link( $post_id, 'raw' ),
		'view'    => get_permalink( $post_id ),
	);
}

/**
 * بازکردن ZIP بدون وابستگی به WP_Filesystem.
 *
 * گزارش مالک ۲۱ آذر ۱۴۰۵: صفحهٔ «ورود مقالات شهرستان (ZIP)» با پیام
 * «بازکردن ZIP ممکن نشد؛ دسترسی به فایل‌سیستم امکان‌پذیر نیست» هر دو ZIP را
 * برمی‌گرداند. علت، شکست `unzip_file()` در راه‌اندازی WP_Filesystem است
 * (FS_METHOD غیر direct / مالکیت فایل). چون `ZipArchive` روی همین هاست برای
 * «ورود بستهٔ پیش‌نویس» کار می‌کند، این‌جا مستقیم با آن باز می‌کنیم و فقط در
 * نبودش به PclZip و در نهایت به `unzip_file()` برمی‌گردیم.
 *
 * @param string $zip_path مسیر فایل ZIP.
 * @param string $to       پوشهٔ مقصد.
 * @return true|WP_Error
 */
function sa_county_zip_extract( $zip_path, $to ) {
	$zip_path = (string) $zip_path;
	$to       = trailingslashit( (string) $to );
	if ( ! is_readable( $zip_path ) ) {
		return new WP_Error( 'sa_zip_unreadable', 'فایل ZIP خواندنی نیست.' );
	}
	if ( class_exists( 'ZipArchive' ) ) {
		$zip = new ZipArchive();
		if ( true !== $zip->open( $zip_path ) ) {
			return new WP_Error( 'sa_zip_open', 'فایل ZIP معتبر نیست.' );
		}
		$failed = array();
		for ( $i = 0; $i < $zip->numFiles; $i++ ) {
			$name = str_replace( '\\', '/', (string) $zip->getNameIndex( $i ) );
			if ( '' === $name || '/' === substr( $name, -1 ) || 0 === strpos( $name, '/' ) || false !== strpos( $name, '..' ) ) {
				continue; // پوشه یا مسیر ناامن.
			}
			$dest = $to . $name;
			wp_mkdir_p( dirname( $dest ) );
			$in = $zip->getStream( $name );
			if ( ! $in ) {
				$failed[] = $name;
				continue;
			}
			$out = fopen( $dest, 'wb' ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_system_operations_fopen
			if ( ! $out ) {
				fclose( $in ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_system_operations_fclose
				$failed[] = $name;
				continue;
			}
			stream_copy_to_stream( $in, $out );
			fclose( $in ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_system_operations_fclose
			fclose( $out ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_system_operations_fclose
		}
		$zip->close();
		if ( $failed ) {
			return new WP_Error( 'sa_zip_partial', 'بخشی از فایل‌های ZIP باز نشد: ' . implode( ', ', array_slice( $failed, 0, 3 ) ) );
		}
		return true;
	}
	require_once ABSPATH . 'wp-admin/includes/class-pclzip.php';
	if ( class_exists( 'PclZip' ) ) {
		$pcl = new PclZip( $zip_path );
		$res = $pcl->extract( PCLZIP_OPT_PATH, $to );
		if ( 0 === $res ) {
			return new WP_Error( 'sa_zip_pclzip', 'بازکردن ZIP با PclZip ممکن نشد: ' . $pcl->errorInfo( true ) );
		}
		return true;
	}
	require_once ABSPATH . 'wp-admin/includes/file.php';
	return unzip_file( $zip_path, $to );
}

/**
 * پردازش فایل‌های ZIP بارگذاری‌شده (تکی یا گروهی) و بازگرداندن نتیجهٔ هر ZIP.
 *
 * @param array  $files  آرایهٔ $_FILES (چندفایلی).
 * @param string $status publish|draft.
 * @return array[] ردیف‌های نتیجه.
 */
function sa_county_zip_process_files( $files, $status ) {
	require_once ABSPATH . 'wp-admin/includes/file.php';
	$results = array();
	$list    = array();
	if ( isset( $files['name'] ) && is_array( $files['name'] ) ) {
		foreach ( array_keys( $files['name'] ) as $i ) {
			$list[] = array(
				'name'     => isset( $files['name'][ $i ] ) ? $files['name'][ $i ] : '',
				'type'     => isset( $files['type'][ $i ] ) ? $files['type'][ $i ] : '',
				'tmp_name' => isset( $files['tmp_name'][ $i ] ) ? $files['tmp_name'][ $i ] : '',
				'error'    => isset( $files['error'][ $i ] ) ? $files['error'][ $i ] : '',
				'size'     => isset( $files['size'][ $i ] ) ? $files['size'][ $i ] : 0,
			);
		}
	} elseif ( isset( $files['tmp_name'] ) ) {
		$list[] = $files;
	}
	$base = function_exists( 'sa_media_upload_base' ) ? sa_media_upload_base() : array( 'basedir' => '' );
	if ( empty( $base['basedir'] ) && function_exists( 'wp_upload_dir' ) ) {
		$ud   = wp_upload_dir();
		$base = array( 'basedir' => isset( $ud['basedir'] ) ? $ud['basedir'] : '' );
	}
	foreach ( $list as $file ) {
		$row = array( 'file' => (string) $file['name'], 'ok' => false, 'slug' => '', 'messages' => array() );
		if ( ! empty( $file['error'] ) || empty( $file['tmp_name'] ) ) {
			$row['messages'][] = 'بارگذاری ناقص ماند (خطای ' . sa_county_zip_digits( (string) $file['error'] ) . ').';
			$results[] = $row;
			continue;
		}
		$uploaded = wp_handle_upload( $file, array( 'test_form' => false, 'mimes' => array( 'zip' => 'application/zip' ) ) );
		if ( ! is_array( $uploaded ) || isset( $uploaded['error'] ) ) {
			$row['messages'][] = 'بارگذاری ZIP ممکن نشد: ' . ( is_array( $uploaded ) && isset( $uploaded['error'] ) ? (string) $uploaded['error'] : 'خطای نامشخص' );
			$results[] = $row;
			continue;
		}
		$tmp = '';
		if ( ! empty( $base['basedir'] ) ) {
			$tmp = trailingslashit( $base['basedir'] ) . 'sa-county-zip-tmp/' . wp_generate_password( 12, false, false );
			wp_mkdir_p( $tmp );
		}
		if ( '' === $tmp || ! is_dir( $tmp ) ) {
			@unlink( $uploaded['file'] ); // phpcs:ignore WordPress.WP.AlternativeFunctions.unlink_unlink
			$row['messages'][] = 'پوشهٔ موقت ساخته نشد.';
			$results[] = $row;
			continue;
		}
		$unzip = sa_county_zip_extract( (string) $uploaded['file'], $tmp );
		@unlink( $uploaded['file'] ); // phpcs:ignore WordPress.WP.AlternativeFunctions.unlink_unlink
		if ( is_wp_error( $unzip ) ) {
			$row['messages'][] = 'بازکردن ZIP ممکن نشد: ' . $unzip->get_error_message();
			sa_county_zip_rmdir( $tmp );
			$results[] = $row;
			continue;
		}
		$article = sa_county_zip_read_dir( sa_county_zip_article_dir( $tmp ) );
		if ( is_wp_error( $article ) ) {
			$row['messages'][] = $article->get_error_message();
			sa_county_zip_rmdir( $tmp );
			$results[] = $row;
			continue;
		}
		$row['slug'] = $article['slug'];
		$problems    = sa_county_zip_validate( $article );
		if ( $problems ) {
			$row['messages'] = $problems;
			sa_county_zip_rmdir( $tmp );
			$results[] = $row;
			continue;
		}
		$post = sa_county_zip_find_post( $article['slug'] );
		if ( ! $post ) {
			$row['messages'][] = 'اسلاگ «' . $article['slug'] . '» در شهرستان‌های قالب نیست — نوشتهٔ تازه ساخته نمی‌شود.';
			sa_county_zip_rmdir( $tmp );
			$results[] = $row;
			continue;
		}
		$applied = sa_county_zip_apply( $article, $status );
		sa_county_zip_rmdir( $tmp );
		if ( is_wp_error( $applied ) ) {
			$row['messages'][] = $applied->get_error_message();
			$results[] = $row;
			continue;
		}
		$row['ok']      = true;
		$row['result']  = $applied;
		$row['messages'][] = 'قبول — ' . ( 'publish' === $status ? 'منتشر شد' : 'پیش‌نویس شد' ) . ' روی پست ' . sa_county_zip_digits( (string) $applied['post_id'] ) . ' (' . sa_county_zip_digits( (string) $applied['words'] ) . ' واژه، ' . sa_county_zip_digits( (string) $applied['meta'] ) . ' متا).';
		$results[] = $row;
	}
	// پاک‌سازی پوشهٔ موقتِ والد اگر خالی ماند.
	if ( ! empty( $base['basedir'] ) && is_dir( trailingslashit( $base['basedir'] ) . 'sa-county-zip-tmp' ) ) {
		@rmdir( trailingslashit( $base['basedir'] ) . 'sa-county-zip-tmp' ); // phpcs:ignore WordPress.WP.AlternativeFunctions.unlink_unlink
	}
	return $results;
}

/**
 * پوشهٔ مقاله در ZIP بازشده: اگر ZIP یک پوشهٔ تکی دارد، همان.
 *
 * @param string $tmp پوشهٔ موقت.
 * @return string
 */
function sa_county_zip_article_dir( $tmp ) {
	$entries = array_diff( scandir( $tmp ), array( '.', '..' ) ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_system_operations_scandir
	if ( 1 === count( $entries ) ) {
		$only = trailingslashit( (string) $tmp ) . reset( $entries );
		if ( is_dir( $only ) && is_readable( trailingslashit( $only ) . 'article.json' ) ) {
			return $only;
		}
	}
	return $tmp;
}

/**
 * حذف بازگشتی پوشهٔ موقت.
 *
 * @param string $dir پوشه.
 */
function sa_county_zip_rmdir( $dir ) {
	$dir = (string) $dir;
	if ( '' === $dir || ! is_dir( $dir ) || false === strpos( $dir, 'sa-county-zip-tmp' ) ) {
		return;
	}
	foreach ( array_diff( scandir( $dir ), array( '.', '..' ) ) as $e ) { // phpcs:ignore WordPress.WP.AlternativeFunctions.file_system_operations_scandir
		$p = trailingslashit( $dir ) . $e;
		if ( is_dir( $p ) ) {
			sa_county_zip_rmdir( $p );
		} else {
			@unlink( $p ); // phpcs:ignore WordPress.WP.AlternativeFunctions.unlink_unlink
		}
	}
	@rmdir( $dir ); // phpcs:ignore WordPress.WP.AlternativeFunctions.unlink_unlink
}

/**
 * رقم فارسی بدون وابستگی.
 *
 * @param string $v مقدار.
 * @return string
 */
function sa_county_zip_digits( $v ) {
	return function_exists( 'sa_fa_digits' ) ? sa_fa_digits( $v ) : strtr( (string) $v, array( '0' => '۰', '1' => '۱', '2' => '۲', '3' => '۳', '4' => '۴', '5' => '۵', '6' => '۶', '7' => '۷', '8' => '۸', '9' => '۹' ) );
}

/**
 * منوی پیشخوان: سرزمین آریان → ورود مقالات شهرستان (ZIP).
 */
function sa_county_zip_menu() {
	add_submenu_page( 'sarzaminaryan', 'ورود مقالات شهرستان (ZIP)', 'ورود مقالات شهرستان (ZIP)', 'edit_posts', 'sa-county-zip', 'sa_county_zip_render' );
}
add_action( 'admin_menu', 'sa_county_zip_menu', 20 );

/**
 * صفحهٔ ورود ZIP.
 */
function sa_county_zip_render() {
	if ( ! current_user_can( 'edit_posts' ) ) {
		wp_die( esc_html( 'برای دیدن این صفحه دسترسی کافی ندارید.' ) );
	}
	$can_publish = current_user_can( 'publish_posts' );
	$results     = null;
	$status      = 'draft';
	if ( isset( $_POST['sa_county_zip_submit'] ) && check_admin_referer( 'sa_county_import', 'sa_county_nonce' ) ) {
		$status = ( $can_publish && ! empty( $_POST['sa_county_zip_status'] ) && 'publish' === sanitize_key( wp_unslash( $_POST['sa_county_zip_status'] ) ) ) ? 'publish' : 'draft'; // phpcs:ignore WordPress.Security.NonceVerification.NonceVerified -- بررسی شد.
		if ( empty( $_FILES['sa_county_zips'] ) ) { // phpcs:ignore WordPress.Security.ValidatedSanitizedInput -- وردپرس خودش پاک‌سازی می‌کند.
			$results = array( array( 'file' => '', 'ok' => false, 'slug' => '', 'messages' => array( 'هیچ فایلی انتخاب نشده است.' ) ) );
		} else {
			$results = sa_county_zip_process_files( $_FILES['sa_county_zips'], $status ); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
		}
	}
	?>
	<div class="wrap sa-county-zip">
		<h1>ورود مقالات شهرستان (ZIP) — تمپلیت منتخب شهرستان</h1>
		<p class="description">
			هر ZIP = یک شهرستان (<code>article.json</code> + <code>content.html</code>). مقاله فقط وقتی نوشته می‌شود که همهٔ قواعد تمپلیت منتخب را بگذراند
			(هفت بخش با نشانگر، تیترهای دقیق، بدون عدد ریز و جدول، منابع ۲ تا ۳ خط با «اسم صفحه»، پرسش ≥ ۳، سئو، مختصات).
			بازنویسی همیشه روی <strong>همان اسلاگ قبلی</strong>؛ نوشتهٔ تازه ساخته نمی‌شود؛ تصویر شاخص دست نمی‌خورد؛ پیش از نوشتن پشتیبان گرفته می‌شود.
		</p>
		<form method="post" enctype="multipart/form-data" class="sa-county-zip__form">
			<?php wp_nonce_field( 'sa_county_import', 'sa_county_nonce' ); ?>
			<table class="form-table" role="presentation">
				<tr>
					<th scope="row"><label for="sa_county_zips">فایل‌های ZIP</label></th>
					<td>
						<input type="file" name="sa_county_zips[]" id="sa_county_zips" accept=".zip,application/zip" multiple class="regular-text" />
						<p class="description">می‌توانید چند ZIP را هم‌زمان انتخاب کنید (ورود گروهی).</p>
					</td>
				</tr>
				<tr>
					<th scope="row">وضعیت پس از ورود</th>
					<td>
						<label><input type="radio" name="sa_county_zip_status" value="draft" <?php checked( 'draft' === $status ); ?> /> پیش‌نویس</label><br />
						<label><input type="radio" name="sa_county_zip_status" value="publish" <?php checked( $can_publish && 'publish' === $status ); ?> <?php disabled( ! $can_publish ); ?> /> انتشار مستقیم<?php echo $can_publish ? '' : ' (دسترسی انتشار ندارید)'; ?></label>
					</td>
				</tr>
			</table>
			<p>
				<button type="submit" name="sa_county_zip_submit" value="1" class="button button-primary">ورود مقالات</button>
			</p>
		</form>
		<?php if ( null !== $results ) : ?>
			<h2>نتیجهٔ ورود</h2>
			<table class="widefat striped">
				<thead><tr><th>فایل</th><th>اسلاگ</th><th>نتیجه</th></tr></thead>
				<tbody>
				<?php foreach ( $results as $r ) : ?>
					<tr>
						<td><?php echo esc_html( $r['file'] ); ?></td>
						<td><code><?php echo esc_html( $r['slug'] ); ?></code></td>
						<td>
							<strong style="color:<?php echo $r['ok'] ? '#1a7f37' : '#b42318'; ?>"><?php echo $r['ok'] ? 'قبول' : 'برگردانده شد برای اصلاح'; ?></strong>
							<?php if ( ! empty( $r['result'] ) ) : ?>
								— <a href="<?php echo esc_url( $r['result']['link'] ); ?>">ویرایش</a> · <a href="<?php echo esc_url( $r['result']['view'] ); ?>" target="_blank" rel="noopener">نمایش</a>
							<?php endif; ?>
							<ul style="margin:6px 0 0 18px">
								<?php foreach ( $r['messages'] as $msg ) : ?>
									<li><?php echo esc_html( $msg ); ?></li>
								<?php endforeach; ?>
							</ul>
						</td>
					</tr>
				<?php endforeach; ?>
				</tbody>
			</table>
		<?php endif; ?>
	</div>
	<?php
}

<?php
/**
 * صفحهٔ «ترین‌های سرزمین آریان» — شناسنامهٔ چهره‌های نامدار، به تفکیک استان و شهرستان.
 *
 * یک صفحهٔ مستقل و تمام‌قالبی مثل داشبورد جامع گردشگری. هر چهره یک «کارت
 * شناسنامه» است: نام، حوزه، یک «ترین»، زادگاهِ لینک‌شده به صفحهٔ شهرستان،
 * استانِ لینک‌شده، سال تولد و — فقط اگر درگذشته باشد — سال فوت.
 *
 * قاعدهٔ مالک: هیچ فیلدی که داده نداریم در کارت نمی‌آید. نه «—»، نه «نامعلوم»،
 * نه ردیف خالی. منبع هر چهره در پایین همان کارت می‌آید، خیلی ریز و طوسی.
 *
 * نشست‌ها: ۱) علیرضا بیرانوند، ۲) غلامرضا تختی.
 *
 * @package Sarzaminaryan_Child
 * @since   2.33.0
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * کلید خاموشی صفحه.
 *
 * @return bool
 */
function sa_tarin_ha_enabled() {
	$on = defined( 'SA_TARIN_HA' ) ? (bool) SA_TARIN_HA : true;

	/**
	 * فعال/غیرفعال کردن صفحهٔ «ترین‌های سرزمین آریان».
	 *
	 * @param bool $on وضعیت.
	 */
	return (bool) apply_filters( 'sa_tarin_ha_enabled', $on );
}

/**
 * نگاشت نام شهرستان فارسی به اسلاگ واقعی صفحهٔ آن — از `data/counties.php`.
 *
 * اسلاگ دست‌نویس نمی‌شود؛ اگر شهرستان در فهرست رسمی نبود، لینک ساخته نمی‌شود.
 *
 * @return array<string,string> نام → اسلاگ.
 */
function sa_tarin_ha_county_slugs() {
	static $map = null;
	if ( null !== $map ) {
		return $map;
	}
	$map  = array();
	$file = get_stylesheet_directory() . '/data/counties.php';
	if ( is_readable( $file ) ) {
		$rows = include $file;
		foreach ( (array) $rows as $row ) {
			if ( ! empty( $row['name'] ) && ! empty( $row['slug'] ) ) {
				$map[ (string) $row['name'] ] = (string) $row['slug'];
			}
		}
	}
	return $map;
}

/**
 * نگاشت نام استان فارسی به اسلاگ — از `data/provinces.php`.
 *
 * @return array<string,string> نام → اسلاگ.
 */
function sa_tarin_ha_province_slugs() {
	static $map = null;
	if ( null !== $map ) {
		return $map;
	}
	$map  = array();
	$file = get_stylesheet_directory() . '/data/provinces.php';
	if ( is_readable( $file ) ) {
		$rows = include $file;
		foreach ( (array) $rows as $row ) {
			if ( ! empty( $row['name'] ) && ! empty( $row['slug'] ) ) {
				$map[ (string) $row['name'] ] = (string) $row['slug'];
			}
		}
	}
	return $map;
}

/**
 * نشانی صفحهٔ شهرستان/استان — اگر آن صفحه منتشر شده باشد.
 *
 * قاعدهٔ سخت: لینک شکسته ساخته نمی‌شود. اگر صفحه منتشر نشده یا پیدا نشد،
 * رشتهٔ خالی برمی‌گردد و قالب متن ساده (بدون لینک) نشان می‌دهد.
 *
 * @param string $post_name اسلاگ.
 * @param string $post_type `city` یا `province`.
 * @return string نشانی کامل یا رشتهٔ خالی.
 */
function sa_tarin_ha_link( $post_name, $post_type = 'city' ) {
	static $cache = array();
	$key = $post_type . ':' . $post_name;
	if ( isset( $cache[ $key ] ) ) {
		return $cache[ $key ];
	}
	$cache[ $key ] = '';
	$post_name     = trim( (string) $post_name );
	if ( '' === $post_name ) {
		return '';
	}
	// نامکِ دادهٔ اولیه با نامکِ زندهٔ سایت همیشه یکی نیست. نمونهٔ واقعی:
	// `data/counties.php` برای تهران `tehran-city` می‌دهد، ولی صفحهٔ زنده
	// `/city/tehran/` است و `tehran-city` به آن تغییر مسیر می‌دهد. پس چند
	// صورت را به‌ترتیب امتحان می‌کنیم تا لینکِ درست پیدا شود، و اگر هیچ‌کدام
	// نبود، لینک ساخته نمی‌شود (قاعدهٔ «لینک شکسته نساز»).
	$candidates = array( $post_name, sanitize_title( $post_name ) );

	// صورت بدون پسوند `-city` (tehran-city → tehran).
	if ( '-city' === substr( $post_name, -5 ) ) {
		$candidates[] = substr( $post_name, 0, -5 );
	}
	// صورت با پسوند `-city` (tehran → tehran-city).
	$candidates[] = $post_name . '-city';

	// نامک لاتین‌شدهٔ عنوان فارسی، اگر داده لاتین نبود.
	if ( '' !== sanitize_title( $post_name ) ) {
		$candidates[] = sanitize_title( $post_name );
	}

	$candidates = array_values( array_unique( array_filter( $candidates ) ) );

	foreach ( $candidates as $candidate ) {
		$found = get_page_by_path( $candidate, OBJECT, $post_type );
		if ( $found && 'publish' === $found->post_status ) {
			$cache[ $key ] = (string) get_permalink( $found );
			return $cache[ $key ];
		}
	}
	return '';
}

/**
 * نگاشت نماد زمینه به SVG — ظریف، درون‌خطی، بدون فایل بیرونی.
 *
 * @param string $icon کلید نماد.
 * @return string SVG.
 */
function sa_tarin_ha_glyph( $icon ) {
	$glyphs = array(
		'ball'   => '<circle cx="50" cy="50" r="34"/><path d="M50 30l14 10-5 17H41l-5-17z" fill="currentColor" fill-opacity=".55" stroke="none"/><path d="M50 16v14M84 50H70M16 50h14M50 84V70"/>',
		'medal'  => '<circle cx="50" cy="58" r="24"/><path d="M38 38L26 12M62 38l12-26" stroke-linecap="round"/><path d="M50 46l4.5 9.5 10 1.2-7.4 7 1.9 10-9-5-9 5 1.9-10-7.4-7 10-1.2z" fill="currentColor" fill-opacity=".5" stroke="none"/>',
		'lute'   => '<path d="M50 12v26"/><ellipse cx="50" cy="60" rx="20" ry="26"/><circle cx="50" cy="58" r="7"/><path d="M50 12h10"/>',
		'atom'   => '<circle cx="50" cy="50" r="9" fill="currentColor" fill-opacity=".5" stroke="none"/><ellipse cx="50" cy="50" rx="34" ry="14"/><ellipse cx="50" cy="50" rx="34" ry="14" transform="rotate(60 50 50)"/><ellipse cx="50" cy="50" rx="34" ry="14" transform="rotate(120 50 50)"/>',
		'pen'    => '<path d="M22 78l8-22 34-34 14 14-34 34z"/><path d="M64 22l14 14M30 56l14 14"/>',
		'camera' => '<rect x="18" y="32" width="64" height="44" rx="8"/><circle cx="50" cy="54" r="14"/><path d="M38 32l6-9h12l6 9"/>',
	);

	/**
	 * نمادهای زمینهٔ کارت را می‌توان جایگزین کرد.
	 *
	 * @param array $glyphs کلید → مسیر SVG.
	 */
	$glyphs = (array) apply_filters( 'sa_tarin_ha_glyphs', $glyphs );
	return isset( $glyphs[ $icon ] ) ? (string) $glyphs[ $icon ] : '';
}

/**
 * مجموعه‌دادهٔ چهره‌ها — منبع یگانهٔ حقیقت برای این صفحه.
 *
 * هر رکورد:
 *   name      نام کامل (الزامی)
 *   field     حوزه: فوتبال، کشتی آزاد، سینما …
 *   theme     کلید رنگ پاستیلی و نماد: football، wrestling، cinema، science، literature
 *   city      زادگاه (فارسی، همان‌طور که در `data/counties.php` آمده)
 *   province  استان (فارسی)
 *   born      سال تولد — فقط سال، ارقام فارسی
 *   died      سال فوت — فقط اگر درگذشته. نبود → کل سطر حذف.
 *   honor     یک «ترین» کوتاه
 *   source    نام خوانای منبع
 *   source_url نشانی منبع
 *   certainty '' یا 'احتمالاً'
 *
 * @return array<int,array<string,string>>
 */
function sa_tarin_ha_people() {
	$people = array(
		array(
			'name'       => 'علیرضا بیرانوند',
			'field'      => 'فوتبال',
			'theme'      => 'football',
			'city'       => 'خرم‌آباد',
			'province'   => 'لرستان',
			'born'       => '۱۳۷۱',
			'died'       => '',
			'honor'      => '<b>اولین دروازه‌بان تاریخ آسیا</b> که مرد سال فوتبال قاره شد — و تنها ایرانیِ این عنوان پس از ۲۲ سال.',
			'source'     => 'https://www.varzesh3.ir/',
			'certainty'  => '',
		),
		array(
			'name'       => 'غلامرضا تختی',
			'field'      => 'کشتی آزاد',
			'theme'      => 'wrestling',
			'city'       => 'تهران',
			'province'   => 'تهران',
			'born'       => '۱۳۰۹',
			'died'       => '۱۳۴۶',
			'honor'      => 'جهان‌پهلوان — <b>تنها کشتی‌گیر ایرانی</b> که هم طلای المپیک دارد و هم نقرهٔ آن.',
			// دو منبع: ویکی‌پدیا کنار گذاشته می‌شود، منبع غیر‌ویکی می‌ماند.
			'source'     => 'https://fa.wikipedia.org/wiki/غلامرضا_تختی',
			'source_alt' => 'https://www.irna.ir/',
			'certainty'  => '',
		),
	);

	/**
	 * چهره‌های صفحهٔ «ترین‌ها» را می‌توان گسترش داد.
	 *
	 * @param array $people فهرست چهره‌ها.
	 */
	return (array) apply_filters( 'sa_tarin_ha_people', $people );
}

/**
 * گروهِ چهره‌ها به تفکیک استان و سپس شهرستان، آمادهٔ رندر.
 *
 * @return array<string,array<string,array<int,array<string,string>>>> استان → شهرستان → چهره‌ها.
 */
function sa_tarin_ha_grouped() {
	$grouped   = array();
	$county    = sa_tarin_ha_county_slugs();
	$province  = sa_tarin_ha_province_slugs();
	$provinces = array();

	foreach ( sa_tarin_ha_people() as $person ) {
		$prov_name = isset( $person['province'] ) ? (string) $person['province'] : '';
		$city_name = isset( $person['city'] ) ? (string) $person['city'] : '';
		if ( '' === $prov_name || '' === $city_name ) {
			continue;
		}

		// نامک شهرستان از فهرست رسمی؛ نبود → بدون لینک، ولی کارت می‌ماند.
		$city_slug = isset( $county[ $city_name ] ) ? $county[ $city_name ] : '';
		$prov_slug = isset( $province[ $prov_name ] ) ? $province[ $prov_name ] : '';

		$person['city_slug'] = $city_slug;
		$person['prov_slug'] = $prov_slug;
		$person['city_url']  = $city_slug ? sa_tarin_ha_link( $city_slug, 'city' ) : '';
		$person['prov_url']  = $prov_slug ? sa_tarin_ha_link( $prov_slug, 'province' ) : '';

		$grouped[ $prov_name ][ $city_name ][] = $person;
		$provinces[ $prov_name ]               = $prov_slug;
	}

	// استان‌ها و شهرستان‌ها به ترتیب الفبای فارسی (بر پایهٔ یونیکد، نزدیک به الفبا).
	ksort( $grouped, SORT_NATURAL );
	foreach ( $grouped as $p => $cities ) {
		ksort( $grouped[ $p ], SORT_NATURAL );
	}

	return array(
		'grouped'   => $grouped,
		'provinces' => $provinces,
	);
}

/**
 * ارقام لاتین را فارسی می‌کند.
 *
 * @param string $text متن.
 * @return string
 */
function sa_tarin_ha_fa_num( $text ) {
	$en = array( '0', '1', '2', '3', '4', '5', '6', '7', '8', '9' );
	$fa = array( '۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹' );
	return str_replace( $en, $fa, (string) $text );
}

/**
 * دامنهٔ خوانا از نشانی منبع.
 *
 * @param string $url نشانی.
 * @return string
 */
function sa_tarin_ha_host( $url ) {
	$host = wp_parse_url( (string) $url, PHP_URL_HOST );
	$host = is_string( $host ) ? preg_replace( '/^www\./', '', $host ) : '';
	$path = wp_parse_url( (string) $url, PHP_URL_PATH );
	$path = is_string( $path ) ? rtrim( $path, '/' ) : '';
	return $host . $path;
}

/**
 * آیا این نشانی ویکی‌پدیا است؟
 *
 * @param string $url نشانی.
 * @return bool
 */
function sa_tarin_ha_is_wiki( $url ) {
	$host = (string) wp_parse_url( (string) $url, PHP_URL_HOST );
	return false !== strpos( strtolower( $host ), 'wikipedia.org' );
}

/**
 * نشانی منبعِ برگزیده برای یک چهره.
 *
 * قاعدهٔ مالک: «اگر دو منبع که یک خبر را تأیید کردند، یکی را نام ببر» و
 * «ویکی‌پدیا فقط وقتی که تنها منبع است». پس اگر منبع دومی هست و یکی از آن دو
 * ویکی‌پدیاست، غیرِویکی برنده است.
 *
 * @param array $person رکورد چهره.
 * @return string نشانی منبع یا رشتهٔ خالی.
 */
function sa_tarin_ha_source( $person ) {
	$first  = isset( $person['source'] ) ? trim( (string) $person['source'] ) : '';
	$second = isset( $person['source_alt'] ) ? trim( (string) $person['source_alt'] ) : '';

	if ( '' === $first && '' === $second ) {
		return '';
	}
	if ( '' === $second ) {
		return $first; // تنها یک منبع؛ اگر ویکی‌پدیا باشد، همان می‌ماند.
	}
	if ( '' === $first ) {
		return $second;
	}
	// هر دو موجود: غیرِویکی را بردار.
	if ( sa_tarin_ha_is_wiki( $first ) && ! sa_tarin_ha_is_wiki( $second ) ) {
		return $second;
	}
	return $first;
}

/**
 * نشانی صفحهٔ «ترین‌های سرزمین آریان» — فقط اگر منتشر شده باشد.
 *
 * @return string نشانی کامل یا رشتهٔ خالی.
 */
function sa_tarin_ha_page_url() {
	$ids = (array) get_option( 'sa_default_pages', array() );
	$candidates = array();

	if ( ! empty( $ids['tarin-ha'] ) ) {
		$candidates[] = (int) $ids['tarin-ha'];
	}
	$page = get_page_by_path( 'tarin-ha' );
	if ( $page ) {
		$candidates[] = (int) $page->ID;
	}

	foreach ( $candidates as $id ) {
		$post = get_post( $id );
		if ( $post && 'page' === $post->post_type && 'publish' === $post->post_status ) {
			return (string) get_permalink( $post );
		}
	}
	return '';
}

/**
 * شمار کل چهره‌ها.
 *
 * @return int
 */
function sa_tarin_ha_total() {
	$data = sa_tarin_ha_grouped();
	$n    = 0;
	foreach ( $data['grouped'] as $cities ) {
		foreach ( $cities as $list ) {
			$n += count( $list );
		}
	}
	return $n;
}

/**
 * چند چهره برای پیش‌نمایشِ کادر ورودی صفحهٔ اول.
 *
 * از هر حوزه یک نفر، تا پیش‌نمایش رنگارنگ شود و همه‌اش فوتبال نباشد.
 *
 * @param int $limit تعداد.
 * @return array<int,array<string,string>>
 */
function sa_tarin_ha_home_preview( $limit = 3 ) {
	$data  = sa_tarin_ha_grouped();
	$picks = array();
	$seen  = array();

	foreach ( $data['grouped'] as $cities ) {
		foreach ( $cities as $list ) {
			foreach ( $list as $person ) {
				$theme = isset( $person['theme'] ) ? (string) $person['theme'] : '';
				if ( isset( $seen[ $theme ] ) ) {
					continue;
				}
				$seen[ $theme ] = true;
				$picks[]        = $person;
				if ( count( $picks ) >= (int) $limit ) {
					return $picks;
				}
			}
		}
	}
	return $picks;
}

/**
 * بارگذاری CSS صفحهٔ «ترین‌ها» و کادر ورودیِ صفحهٔ اول.
 *
 * v2.34.0: صفحه از هدر و فوتر سایت استفاده می‌کند، پس استایل قالب سرِ جایش
 * می‌ماند؛ فقط فایل خودمان اضافه می‌شود.
 */
function sa_tarin_ha_assets() {
	if ( ! sa_tarin_ha_enabled() ) {
		return;
	}
	$is_tarin = is_page_template( 'template-tarin-ha.php' ) || is_page( 'tarin-ha' );
	$is_front = is_front_page() || is_home();

	if ( ! $is_tarin && ! $is_front ) {
		return;
	}

	$css = get_stylesheet_directory() . '/assets/css/tarin-ha.css';
	$ver = is_readable( $css ) ? (string) filemtime( $css ) : SA_CHILD_VERSION;

	wp_enqueue_style( 'sa-tarin-ha', get_stylesheet_directory_uri() . '/assets/css/tarin-ha.css', array(), $ver );
}
add_action( 'wp_enqueue_scripts', 'sa_tarin_ha_assets', 26 );

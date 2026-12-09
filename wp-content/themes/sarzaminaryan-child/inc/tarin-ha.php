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
 * v2.37.1 — پسوند `-city` / `-county`: شهرستانِ هم‌نامِ استان پسوند می‌گیرد تا
 * نامکش با استان تداخل نکند (تهران → `tehran-city`، اردبیل → `ardabil-city`).
 * این قاعده در `docs/county-slug-convention.md` ثبت شده و هر ابزار آماری باید
 * پیش از تطبیق، پسوند را بردارد. این‌جا هر دو صورت امتحان می‌شود تا لینک در هر
 * دو حالت پیدا شود.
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

	// صورت بدون پسوند `-city` / `-county` (tehran-city → tehran، bushehr-county → bushehr).
	if ( '-city' === substr( $post_name, -5 ) ) {
		$candidates[] = substr( $post_name, 0, -5 );
	} elseif ( '-county' === substr( $post_name, -7 ) ) {
		$candidates[] = substr( $post_name, 0, -7 );
	}
	// صورت با پسوند `-city` / `-county` (tehran → tehran-city).
	$candidates[] = $post_name . '-city';
	$candidates[] = $post_name . '-county';

	// نامک لاتین‌شدهٔ عنوان فارسی، اگر داده لاتین نبود.
	if ( '' !== sanitize_title( $post_name ) ) {
		$candidates[] = sanitize_title( $post_name );
	}

	$candidates = array_values( array_unique( array_filter( $candidates ) ) );

	foreach ( $candidates as $candidate ) {
		if ( 'city' === $post_type && function_exists( 'sa_redirect_is_old_slug' ) && sa_redirect_is_old_slug( $candidate, 'city' ) ) {
			continue;
		}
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
		'chart'  => '<path d="M22 78h56"/><rect x="26" y="56" width="12" height="22" rx="2"/><rect x="44" y="42" width="12" height="36" rx="2"/><rect x="62" y="28" width="12" height="50" rx="2"/>',
	);

	// نگاشت کلید تم حوزه به نام نماد (v2.43.0).
	$aliases = array(
		'football'   => 'ball',
		'wrestling'  => 'medal',
		'cinema'     => 'camera',
		'science'    => 'atom',
		'literature' => 'pen',
		'business'   => 'chart',
		'music'      => 'lute',
	);
	$key = isset( $aliases[ $icon ] ) ? $aliases[ $icon ] : $icon;

	/**
	 * نمادهای زمینهٔ کارت را می‌توان جایگزین کرد.
	 *
	 * @param array $glyphs کلید → مسیر SVG.
	 */
	$glyphs = (array) apply_filters( 'sa_tarin_ha_glyphs', $glyphs );
	return isset( $glyphs[ $key ] ) ? (string) $glyphs[ $key ] : '';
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
			'name' => 'علی دایی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'اردبیل',
			'county' => 'اردبیل',
			'province' => 'اردبیل',
			'born' => '۱۳۴۸',
			'died' => '',
			'honor' => '<b>بهترین گلزن تاریخ تیم ملی</b> — ۱۰۸ گل در ۱۴۸ بازی',
			'source' => 'https://fa.wikipedia.org/wiki/علی_دایی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'کریم انصاری‌فرد',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'اردبیل',
			'county' => 'اردبیل',
			'province' => 'اردبیل',
			'born' => '۱۳۶۹',
			'died' => '',
			'honor' => '<b>مهاجم تیم ملی در سه جام جهانی متوالی</b>',
			'source' => 'https://fa.wikipedia.org/wiki/کریم_انصاری‌فرد',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'علی کریمی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'کرج',
			'county' => 'کرج',
			'province' => 'البرز',
			'born' => '۱۳۵۷',
			'died' => '',
			'honor' => '<b>بهترین بازیکن سال آسیا (۱۳۸۲)</b> — «مارادونای آسیا»',
			'source' => 'https://fa.wikipedia.org/wiki/علی_کریمی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'علی‌اصغر مدیرروستا',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'کرج',
			'county' => 'کرج',
			'province' => 'البرز',
			'born' => '۱۳۴۶',
			'died' => '',
			'honor' => '<b>مهاجم تیم ملی در جام جهانی ۱۳۷۷</b>',
			'source' => 'https://fa.wikipedia.org/wiki/علی‌اصغر_مدیرروستا',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'مهرداد پولادی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'کرج',
			'county' => 'کرج',
			'province' => 'البرز',
			'born' => '۱۳۶۵',
			'died' => '',
			'honor' => '<b>مدافع چپ تیم ملی</b> — بازیکن ثابت دههٔ ۹۰',
			'source' => 'https://fa.wikipedia.org/wiki/مهرداد_پولادی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'مهدی مهدوی‌کیا',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'شهر ری',
			'county' => 'ری',
			'province' => 'تهران',
			'born' => '۱۳۵۶',
			'died' => '',
			'honor' => '<b>بهترین بازیکن سال آسیا (۱۳۸۲)</b> — رکورددار بازی ایرانی در اروپا',
			'source' => 'https://fa.wikipedia.org/wiki/مهدی_مهدوی‌کیا',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'جواد نکونام',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'شهر ری',
			'county' => 'ری',
			'province' => 'تهران',
			'born' => '۱۳۵۹',
			'died' => '',
			'honor' => '<b>کاپیتان تیم ملی در جام جهانی ۱۳۹۳ و ۱۳۹۷</b>',
			'source' => 'https://fa.wikipedia.org/wiki/جواد_نکونام',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'حمید سوریان',
			'field' => 'کشتی فرنگی',
			'theme' => 'wrestling',
			'city' => 'شهر ری',
			'county' => 'ری',
			'province' => 'تهران',
			'born' => '۱۳۶۴',
			'died' => '',
			'honor' => '<b>شش‌بار قهرمان جهان و المپیک</b> — «اعجوبه»',
			'source' => 'https://fa.wikipedia.org/wiki/حمید_سوریان',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'علیرضا بیرانوند',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'خرم‌آباد',
			'county' => 'خرم‌آباد',
			'province' => 'لرستان',
			'born' => '۱۳۷۱',
			'died' => '',
			'honor' => '<b>بهترین بازیکن سال آسیا</b> — نخستین ایرانی پس از ۲۲ سال',
			'source' => 'https://fa.wikipedia.org/wiki/علیرضا_بیرانوند',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'وحید امیری',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'خرم‌آباد',
			'county' => 'خرم‌آباد',
			'province' => 'لرستان',
			'born' => '۱۳۶۷',
			'died' => '',
			'honor' => '<b>وینگر تیم ملی در سه تورنمنت بزرگ</b>',
			'source' => 'https://fa.wikipedia.org/wiki/وحید_امیری',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'علی‌اکبر استاداسدی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تبریز',
			'county' => 'تبریز',
			'province' => 'آذربایجان شرقی',
			'born' => '۱۳۴۴',
			'died' => '',
			'honor' => '<b>مدافع تیم ملی در جام جهانی ۱۳۷۷</b>',
			'source' => 'https://fa.wikipedia.org/wiki/علی‌اکبر_استاداسدی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'کریم باقری',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تبریز',
			'county' => 'تبریز',
			'province' => 'آذربایجان شرقی',
			'born' => '۱۳۵۲',
			'died' => '',
			'honor' => '<b>سومین گلزن برتر تاریخ تیم ملی</b> — «مرد اخلاق»',
			'source' => 'https://fa.wikipedia.org/wiki/کریم_باقری',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'سیروس دین‌محمدی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تبریز',
			'county' => 'تبریز',
			'province' => 'آذربایجان شرقی',
			'born' => '۱۳۴۹',
			'died' => '',
			'honor' => '<b>سریع‌ترین گل تاریخ شهرآورد تهران (۳۰ ثانیه)</b>',
			'source' => 'https://fa.wikipedia.org/wiki/سیروس_دین‌محمدی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'پیام صادقیان',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تبریز',
			'county' => 'تبریز',
			'province' => 'آذربایجان شرقی',
			'born' => '۱۳۷۰',
			'died' => '',
			'honor' => '<b>هافبک تیم ملی</b> — پدیدهٔ دههٔ ۹۰',
			'source' => 'https://fa.wikipedia.org/wiki/پیام_صادقیان',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'سعید عزت‌اللهی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'بندرانزلی',
			'county' => 'انزلی',
			'province' => 'گیلان',
			'born' => '۱۳۷۵',
			'died' => '',
			'honor' => '<b>جوان‌ترین بازیکن ایران در جام جهانی ۱۳۹۷</b>',
			'source' => 'https://fa.wikipedia.org/wiki/سعید_عزت‌اللهی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'سیروس قایقران',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'بندرانزلی',
			'county' => 'انزلی',
			'province' => 'گیلان',
			'born' => '۱۳۴۰',
			'died' => '۱۳۷۷',
			'honor' => '<b>کاپیتان تیم ملی</b> — اسطورهٔ ملوان',
			'source' => 'https://fa.wikipedia.org/wiki/سیروس_قایقران',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'بهروز پرورش‌خواه',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'بندرانزلی',
			'county' => 'انزلی',
			'province' => 'گیلان',
			'born' => '۱۳۴۴',
			'died' => '',
			'honor' => '<b>هافبک تیم ملی و استقلال</b>',
			'source' => 'https://fa.wikipedia.org/wiki/بهروز_پرورش‌خواه',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'سید جلال حسینی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'بندرانزلی',
			'county' => 'انزلی',
			'province' => 'گیلان',
			'born' => '۱۳۶۰',
			'died' => '',
			'honor' => '<b>پرافتخارترین بازیکن تاریخ لیگ برتر ایران</b>',
			'source' => 'https://fa.wikipedia.org/wiki/سید_جلال_حسینی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'سهراب بختیاری‌زاده',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'اهواز',
			'county' => 'اهواز',
			'province' => 'خوزستان',
			'born' => '۱۳۵۲',
			'died' => '',
			'honor' => '<b>کاپیتان تیم ملی در جام جهانی ۱۳۸۵</b>',
			'source' => 'https://fa.wikipedia.org/wiki/سهراب_بختیاری‌زاده',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'پژمان منتظری',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'اهواز',
			'county' => 'اهواز',
			'province' => 'خوزستان',
			'born' => '۱۳۶۲',
			'died' => '',
			'honor' => '<b>مدافع تیم ملی در سه جام جهانی</b>',
			'source' => 'https://fa.wikipedia.org/wiki/پژمان_منتظری',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'ابراهیم تهامی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'آبادان',
			'county' => 'آبادان',
			'province' => 'خوزستان',
			'born' => '۱۳۴۵',
			'died' => '',
			'honor' => '<b>مهاجم تیم ملی و استقلال اهواز</b>',
			'source' => 'https://fa.wikipedia.org/wiki/ابراهیم_تهامی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'احمدرضا عابدزاده',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'آبادان',
			'county' => 'آبادان',
			'province' => 'خوزستان',
			'born' => '۱۳۴۵',
			'died' => '',
			'honor' => '<b>دروازه‌بان تیم ملی</b> — «عقاب آسیا»',
			'source' => 'https://fa.wikipedia.org/wiki/احمدرضا_عابدزاده',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'حسین ماهینی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'بوشهر',
			'county' => 'بوشهر',
			'province' => 'بوشهر',
			'born' => '۱۳۶۵',
			'died' => '',
			'honor' => '<b>مدافع راست تیم ملی و پرسپولیس</b>',
			'source' => 'https://fa.wikipedia.org/wiki/حسین_ماهینی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'مهدی طارمی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'بوشهر',
			'county' => 'بوشهر',
			'province' => 'بوشهر',
			'born' => '۱۳۷۱',
			'died' => '',
			'honor' => '<b>مهاجم تیم ملی</b> — گل قیچی‌برگردان به چلسی',
			'source' => 'https://fa.wikipedia.org/wiki/مهدی_طارمی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'مرتضی پورعلی‌گنجی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'بابل',
			'county' => 'بابل',
			'province' => 'مازندران',
			'born' => '۱۳۷۱',
			'died' => '',
			'honor' => '<b>مدافع میانی تیم ملی</b> — گلزن به پرتغال در جام جهانی',
			'source' => 'https://fa.wikipedia.org/wiki/مرتضی_پورعلی‌گنجی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'سردار آزمون',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'گنبد کاووس',
			'county' => 'گنبد کاووس',
			'province' => 'گلستان',
			'born' => '۱۳۷۳',
			'died' => '',
			'honor' => '<b>بهترین گلزن تاریخ ایران در جام ملت‌های آسیا</b>',
			'source' => 'https://fa.wikipedia.org/wiki/سردار_آزمون',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'علیرضا جهانبخش',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'جیراندهٔ رودبار',
			'county' => 'رودبار',
			'province' => 'گیلان',
			'born' => '۱۳۷۲',
			'died' => '',
			'honor' => '<b>بهترین بازیکن سال آسیا (۱۳۹۷)</b> — نخستین ایرانی در لیگ برتر انگلیس',
			'source' => 'https://fa.wikipedia.org/wiki/علیرضا_جهانبخش',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'مسعود شجاعی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'شیراز',
			'county' => 'شیراز',
			'province' => 'فارس',
			'born' => '۱۳۶۳',
			'died' => '',
			'honor' => '<b>تنها ایرانی با سه حضور در جام جهانی به‌عنوان کاپیتان</b>',
			'source' => 'https://fa.wikipedia.org/wiki/مسعود_شجاعی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'افشین پیروانی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'شیراز',
			'county' => 'شیراز',
			'province' => 'فارس',
			'born' => '۱۳۴۸',
			'died' => '',
			'honor' => '<b>رکورددار کاپیتانی در پرسپولیس</b>',
			'source' => 'https://fa.wikipedia.org/wiki/افشین_پیروانی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'علیرضا امامی‌فر',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'شیراز',
			'county' => 'شیراز',
			'province' => 'فارس',
			'born' => '۱۳۵۳',
			'died' => '',
			'honor' => '<b>هافبک تیم ملی در جام جهانی ۱۳۷۷</b>',
			'source' => 'https://fa.wikipedia.org/wiki/علیرضا_امامی‌فر',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'یحیی گل‌محمدی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'مین‌آباد',
			'county' => 'نمین',
			'province' => 'اردبیل',
			'born' => '۱۳۴۹',
			'died' => '',
			'honor' => '<b>کاپیتان تیم ملی</b> — گلی که صعود به جام جهانی ۱۳۸۱ را ساخت',
			'source' => 'https://fa.wikipedia.org/wiki/یحیی_گل‌محمدی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'حمید درخشان',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'سراب',
			'county' => 'سراب',
			'province' => 'آذربایجان شرقی',
			'born' => '۱۳۳۷',
			'died' => '',
			'honor' => '<b>کاپیتان سابق تیم ملی و پرسپولیس</b>',
			'source' => 'https://fa.wikipedia.org/wiki/حمید_درخشان',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'خداداد عزیزی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'مشهد',
			'county' => 'مشهد',
			'province' => 'خراسان رضوی',
			'born' => '۱۳۵۰',
			'died' => '',
			'honor' => '<b>زنندهٔ گل تاریخی صعود به جام جهانی ۱۳۷۷</b> — «غزال تیزپای آسیا»',
			'source' => 'https://fa.wikipedia.org/wiki/خداداد_عزیزی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'علیرضا نیکبخت واحدی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'مشهد',
			'county' => 'مشهد',
			'province' => 'خراسان رضوی',
			'born' => '۱۳۵۹',
			'died' => '',
			'honor' => '<b>هافبک تیم ملی</b> — اسطورهٔ استقلال',
			'source' => 'https://fa.wikipedia.org/wiki/علیرضا_واحدی_نیکبخت',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'حسین بادامکی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'مشهد',
			'county' => 'مشهد',
			'province' => 'خراسان رضوی',
			'born' => '۱۳۶۰',
			'died' => '',
			'honor' => '<b>هافبک پرسپولیس در دههٔ ۸۰</b>',
			'source' => 'https://fa.wikipedia.org/wiki/حسین_بادامکی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'امید عالیشاه',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'ساری',
			'county' => 'ساری',
			'province' => 'مازندران',
			'born' => '۱۳۷۰',
			'died' => '',
			'honor' => '<b>کاپیتان پرسپولیس</b> — بازیکن ثابت دههٔ ۹۰',
			'source' => 'https://fa.wikipedia.org/wiki/امید_عالیشاه',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'مهدی عبدی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'قائم‌شهر',
			'county' => 'قائم‌شهر',
			'province' => 'مازندران',
			'born' => '۱۳۷۷',
			'died' => '',
			'honor' => '<b>مهاجم جوان پرسپولیس</b> — گلزن در دربی',
			'source' => 'https://fa.wikipedia.org/wiki/مهدی_عبدی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'سیامک نعمتی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'سوادکوه',
			'county' => 'سوادکوه',
			'province' => 'مازندران',
			'born' => '۱۳۷۳',
			'died' => '',
			'honor' => '<b>هافبک پرسپولیس و تیم ملی</b>',
			'source' => 'https://fa.wikipedia.org/wiki/سیامک_نعمتی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'احسان پهلوان',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'بجنورد',
			'county' => 'بجنورد',
			'province' => 'خراسان شمالی',
			'born' => '۱۳۷۲',
			'died' => '',
			'honor' => '<b>هافبک تیم ملی</b> — از بجنورد تا پرسپولیس',
			'source' => 'https://fa.wikipedia.org/wiki/احسان_پهلوان',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'میلاد سرلک',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'اصفهان',
			'county' => 'اصفهان',
			'province' => 'اصفهان',
			'born' => '۱۳۷۴',
			'died' => '',
			'honor' => '<b>هافبک تیم ملی</b> — شمارهٔ ۱۰ پرسپولیس',
			'source' => 'https://fa.wikipedia.org/wiki/میلاد_سرلک',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'آرش برهانی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'کرمان',
			'county' => 'کرمان',
			'province' => 'کرمان',
			'born' => '۱۳۶۲',
			'died' => '',
			'honor' => '<b>مهاجم استقلال</b> — آقای گل لیگ برتر',
			'source' => 'https://fa.wikipedia.org/wiki/آرش_برهانی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'ناصر حجازی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۲۸',
			'died' => '۱۳۹۰',
			'honor' => '<b>دروازه‌بان اسطوره‌ای</b> — «آقای گل‌رزن» و مربی',
			'source' => 'https://fa.wikipedia.org/wiki/ناصر_حجازی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'علی پروین',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۲۵',
			'died' => '',
			'honor' => '<b>کاپیتان و سرمربی پرسپولیس</b> — نخستین قهرمانی آسیا',
			'source' => 'https://fa.wikipedia.org/wiki/علی_پروین',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'فرشاد پیوس',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۴۰',
			'died' => '',
			'honor' => '<b>بهترین گلزن تاریخ پرسپولیس</b>',
			'source' => 'https://fa.wikipedia.org/wiki/فرشاد_پیوس',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'فرهاد مجیدی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۵',
			'died' => '',
			'honor' => '<b>کاپیتان و اسطورهٔ استقلال</b>',
			'source' => 'https://fa.wikipedia.org/wiki/فرهاد_مجیدی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'سید مهدی رحمتی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۶۱',
			'died' => '',
			'honor' => '<b>دروازه‌بان</b> — رکورددار کلین‌شیت لیگ برتر',
			'source' => 'https://fa.wikipedia.org/wiki/سید_مهدی_رحمتی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'علیرضا منصوریان',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۰',
			'died' => '',
			'honor' => '<b>هافبک تیم ملی در جام جهانی ۱۳۷۷</b>',
			'source' => 'https://fa.wikipedia.org/wiki/علیرضا_منصوریان',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'محمد خاکپور',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۴۷',
			'died' => '',
			'honor' => '<b>کاپیتان تیم ملی در جام جهانی ۱۳۷۷</b> — نخستین بازی ایران-آمریکا',
			'source' => 'https://fa.wikipedia.org/wiki/محمد_خاکپور',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'امیر عابدزاده',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۷۲',
			'died' => '',
			'honor' => '<b>دروازه‌بان تیم ملی</b> — فرزند عقاب آسیا',
			'source' => 'https://fa.wikipedia.org/wiki/امیر_عابدزاده',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'روزبه چشمی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۷۲',
			'died' => '',
			'honor' => '<b>مدافع تیم ملی در جام جهانی ۱۴۰۱</b>',
			'source' => 'https://fa.wikipedia.org/wiki/روزبه_چشمی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'میلاد محمدی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۷۲',
			'died' => '',
			'honor' => '<b>مدافع چپ تیم ملی</b> — سه جام جهانی پیاپی',
			'source' => 'https://fa.wikipedia.org/wiki/میلاد_محمدی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'مجید حسینی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۷۵',
			'died' => '',
			'honor' => '<b>مدافع میانی تیم ملی در جام جهانی ۱۴۰۱</b>',
			'source' => 'https://fa.wikipedia.org/wiki/مجید_حسینی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'خسرو حیدری',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۶۲',
			'died' => '',
			'honor' => '<b>دفاع راست تیم ملی و استقلال</b>',
			'source' => 'https://fa.wikipedia.org/wiki/خسرو_حیدری',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'محسن خلیلی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۹',
			'died' => '',
			'honor' => '<b>آقای گل لیگ برتر</b> — مهاجم پرسپولیس',
			'source' => 'https://fa.wikipedia.org/wiki/محسن_خلیلی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'امامعلی حبیبی',
			'field' => 'کشتی آزاد',
			'theme' => 'wrestling',
			'city' => 'درزی‌کلا، بابل',
			'county' => 'بابل',
			'province' => 'مازندران',
			'born' => '۱۳۱۰',
			'died' => '۱۴۰۴',
			'honor' => '<b>اولین مدال طلای المپیک ایران</b> — ملبورن ۱۳۳۵',
			'source' => 'https://fa.wikipedia.org/wiki/امامعلی_حبیبی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'حسن یزدانی',
			'field' => 'کشتی آزاد',
			'theme' => 'wrestling',
			'city' => 'جویبار',
			'county' => 'جویبار',
			'province' => 'مازندران',
			'born' => '۱۳۷۳',
			'died' => '',
			'honor' => '<b>بهترین کشتی‌گیر سال جهان (۱۳۹۶)</b> — پرافتخارترین کشتی‌گیر تاریخ ایران',
			'source' => 'https://fa.wikipedia.org/wiki/حسن_یزدانی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'غلامرضا تختی',
			'field' => 'کشتی آزاد',
			'theme' => 'wrestling',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۰۹',
			'died' => '۱۳۴۶',
			'honor' => '<b>جهان‌پهلوان</b> — دومین طلای المپیک تاریخ ایران',
			'source' => 'https://fa.wikipedia.org/wiki/غلامرضا_تختی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'حسین رضازاده',
			'field' => 'وزنه‌برداری',
			'theme' => 'wrestling',
			'city' => 'اردبیل',
			'county' => 'اردبیل',
			'province' => 'اردبیل',
			'born' => '۱۳۵۷',
			'died' => '',
			'honor' => '<b>دو طلای پیاپی المپیک در فوق‌سنگین</b> — سیدنی و آتن',
			'source' => 'https://fa.wikipedia.org/wiki/حسین_رضازاده',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'نوید محمدزاده',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'ایلام',
			'county' => 'ایلام',
			'province' => 'ایلام',
			'born' => '۱۳۶۵',
			'died' => '',
			'honor' => '<b>پرافتخارترین بازیگر جشنوارهٔ فجر دههٔ ۹۰</b>',
			'source' => 'https://fa.wikipedia.org/wiki/نوید_محمدزاده',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'هوتن شکیبا',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'کرمانشاه',
			'county' => 'کرمانشاه',
			'province' => 'کرمانشاه',
			'born' => '۱۳۶۳',
			'died' => '',
			'honor' => '<b>بهترین بازیگر مرد جشنوارهٔ فجر</b>',
			'source' => 'https://fa.wikipedia.org/wiki/هوتن_شکیبا',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'رضا عطاران',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'مشهد',
			'county' => 'مشهد',
			'province' => 'خراسان رضوی',
			'born' => '۱۳۴۷',
			'died' => '',
			'honor' => '<b>پرفروش‌ترین بازیگر-کارگردان کمدی دههٔ ۹۰</b>',
			'source' => 'https://fa.wikipedia.org/wiki/رضا_عطاران',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'سمانه پاکدل',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'اصفهان',
			'county' => 'اصفهان',
			'province' => 'اصفهان',
			'born' => '۱۳۶۶',
			'died' => '',
			'honor' => '<b>بازیگر نقش اول سریال‌های پر مخاطب</b>',
			'source' => 'https://fa.wikipedia.org/wiki/سمانه_پاکدل',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'پریناز ایزدیار',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'بابل',
			'county' => 'بابل',
			'province' => 'مازندران',
			'born' => '۱۳۶۴',
			'died' => '',
			'honor' => '<b>بهترین بازیگر زن جشنوارهٔ فجر</b> — «ابد و یک روز»',
			'source' => 'https://fa.wikipedia.org/wiki/پریناز_ایزدیار',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'گلچهره سجادیه',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'اراک',
			'county' => 'اراک',
			'province' => 'مرکزی',
			'born' => '۱۳۳۳',
			'died' => '',
			'honor' => '<b>بازیگر نسل اول سینمای پس از انقلاب</b> — «دندان مار»',
			'source' => 'https://fa.wikipedia.org/wiki/گلچهره_سجادیه',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'محمد حمزه‌ای',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'اراک',
			'county' => 'اراک',
			'province' => 'مرکزی',
			'born' => '۱۳۵۹',
			'died' => '',
			'honor' => '<b>بازیگر و کارگردان</b> — «متری شیش و نیم»',
			'source' => 'https://www.hamshahrionline.ir/',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'لیندا کیانی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'آبادان',
			'county' => 'آبادان',
			'province' => 'خوزستان',
			'born' => '۱۳۵۹',
			'died' => '',
			'honor' => '<b>بازیگر سینما و تلویزیون</b>',
			'source' => 'https://fa.wikipedia.org/wiki/لیندا_کیانی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'داریوش فرهنگ',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'آبادان',
			'county' => 'آبادان',
			'province' => 'خوزستان',
			'born' => '۱۳۲۶',
			'died' => '',
			'honor' => '<b>کارگردان و بازیگر</b> — «طلسم» و «شب‌های زاینده‌رود»',
			'source' => 'https://fa.wikipedia.org/wiki/داریوش_فرهنگ',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'نادر سلیمانی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'آبادان',
			'county' => 'آبادان',
			'province' => 'خوزستان',
			'born' => '۱۳۴۵',
			'died' => '',
			'honor' => '<b>بازیگر طنز</b> — چهرهٔ آشنا دههٔ ۸۰',
			'source' => 'https://fa.wikipedia.org/wiki/نادر_سلیمانی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'نصرالله رادش',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'آبادان',
			'county' => 'آبادان',
			'province' => 'خوزستان',
			'born' => '۱۳۴۵',
			'died' => '',
			'honor' => '<b>بازیگر طنز سینما و تلویزیون</b>',
			'source' => 'https://fa.wikipedia.org/wiki/نصرالله_رادش',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'مهدی هاشمی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'لنگرود',
			'county' => 'لنگرود',
			'province' => 'گیلان',
			'born' => '۱۳۲۵',
			'died' => '',
			'honor' => '<b>بازیگر پیشکسوت</b> — «هامون» و «سربداران»',
			'source' => 'https://fa.wikipedia.org/wiki/مهدی_هاشمی_(بازیگر)',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'جواد رضویان',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'قم',
			'county' => 'قم',
			'province' => 'قم',
			'born' => '۱۳۵۳',
			'died' => '',
			'honor' => '<b>کمدین و کارگردان</b> — «جوکر» و «لیسانسه‌ها»',
			'source' => 'https://fa.wikipedia.org/wiki/سید_جواد_رضویان',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'هستی مهدوی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'ملایر',
			'county' => 'ملایر',
			'province' => 'همدان',
			'born' => '۱۳۷۰',
			'died' => '',
			'honor' => '<b>بازیگر و خواننده</b> — چهرهٔ نسل نو',
			'source' => 'https://fa.wikipedia.org/wiki/هستی_مهدوی‌فر',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'هانیه توسلی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'همدان',
			'county' => 'همدان',
			'province' => 'همدان',
			'born' => '۱۳۵۸',
			'died' => '',
			'honor' => '<b>بازیگر سینما</b> — «دربارهٔ الی»',
			'source' => 'https://fa.wikipedia.org/wiki/هانیه_توسلی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'محمود دینی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'بیجار',
			'county' => 'بیجار',
			'province' => 'کردستان',
			'born' => '۱۳۴۲',
			'died' => '',
			'honor' => '<b>بازیگر نقش‌های مکمل</b> — چهرهٔ آشنا دههٔ ۷۰',
			'source' => 'https://fa.wikipedia.org/wiki/محمود_دینی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'فرنگیس فروهر',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'شیراز',
			'county' => 'شیراز',
			'province' => 'فارس',
			'born' => '۱۳۱۹',
			'died' => '',
			'honor' => '<b>بازیگر نسل طلایی</b> — مادر لیلا فروهر',
			'source' => 'https://fa.wikipedia.org/wiki/فرنگیس_فروهر',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'آرمان هوسپیان',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تبریز',
			'county' => 'تبریز',
			'province' => 'آذربایجان شرقی',
			'born' => '۱۲۹۹',
			'died' => '۱۳۵۹',
			'honor' => '<b>از نخستین ستاره‌های سینمای ایران</b>',
			'source' => 'https://fa.wikipedia.org/wiki/آرمان_هوسپیان',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'دارا خسروشاهی',
			'field' => 'دیاسپورا',
			'theme' => 'business',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۴۸',
			'died' => '',
			'honor' => '<b>مدیرعامل اوبر</b> — پیش‌تر مدیرعامل اکسپدیا',
			'source' => 'https://fa.wikipedia.org/wiki/دارا_خسروشاهی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'امید کردستانی',
			'field' => 'دیاسپورا',
			'theme' => 'business',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۴۲',
			'died' => '',
			'honor' => '<b>مدیر ارشد سابق گوگل و مدیرعامل پیشین توییتر</b>',
			'source' => 'https://fa.wikipedia.org/wiki/امید_کردستانی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'ساسان گودرزی',
			'field' => 'دیاسپورا',
			'theme' => 'business',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۴۷',
			'died' => '',
			'honor' => '<b>مدیرعامل شرکت نرم‌افزاری اینتوئیت</b> — عضو هیئت‌مدیرهٔ اتلاسیان',
			'source' => 'https://investors.intuit.com/corporate-governance/senior-management/default.aspx',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'محمدرضا بانکی',
			'field' => 'دیاسپورا',
			'theme' => 'business',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۴',
			'died' => '',
			'honor' => '<b>مدیر ارشد مالی شرکت ایکس (توییتر سابق)</b>',
			'source' => 'https://en.wikipedia.org/wiki/Mahmoud_Reza_Banki',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'سالار کمانگر',
			'field' => 'دیاسپورا',
			'theme' => 'business',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۶',
			'died' => '',
			'honor' => '<b>مدیرعامل پیشین یوتیوب</b> — معاون ارشد ویدئو در گوگل',
			'source' => 'https://fa.wikipedia.org/wiki/سالار_کمانگر',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'بیژن پاکزاد',
			'field' => 'دیاسپورا',
			'theme' => 'business',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۱۹',
			'died' => '۱۳۹۰',
			'honor' => '<b>طراح مد جهانی</b> — برند شخصی بیژن',
			'source' => 'https://fa.wikipedia.org/wiki/بیژن_پاکزاد',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'جو کیانی',
			'field' => 'دیاسپورا',
			'theme' => 'business',
			'city' => 'شیراز',
			'county' => 'شیراز',
			'province' => 'فارس',
			'born' => '۱۳۴۳',
			'died' => '',
			'honor' => '<b>بنیان‌گذار مسیمو</b> — یکی از موفق‌ترین شرکت‌های تجهیزات پزشکی',
			'source' => 'https://fa.wikipedia.org/wiki/جو_کیانی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'سینا تمدن',
			'field' => 'دیاسپورا',
			'theme' => 'business',
			'city' => 'تبریز',
			'county' => 'تبریز',
			'province' => 'آذربایجان شرقی',
			'born' => '۱۳۳۵',
			'died' => '',
			'honor' => '<b>قائم‌مقام مدیرعامل اپل استور</b> — از مدیران ارشد اپل',
			'source' => 'https://fa.wikipedia.org/wiki/سینا_تمدن',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'ماریا خرسند',
			'field' => 'دیاسپورا',
			'theme' => 'business',
			'city' => 'ساری',
			'county' => 'ساری',
			'province' => 'مازندران',
			'born' => '۱۳۳۶',
			'died' => '',
			'honor' => '<b>مدیرعامل پیشین دل در سوئد</b> — مدیر ارشد اریکسون',
			'source' => 'https://fa.wikipedia.org/wiki/ماریا_خرسند',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'محمدعلی فردین',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۰۹',
			'died' => '۱۳۷۹',
			'honor' => '<b>سلطان گیشهٔ سینمای ایران</b> — «گنج قارون» پرفروش‌ترین فیلم تاریخ سینما',
			'source' => 'https://fa.wikipedia.org/wiki/فردین',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'ناصر ملک‌مطیعی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۰۹',
			'died' => '۱۳۹۷',
			'honor' => '<b>جوان اول سینمای ایران</b> — ستارهٔ «ولگرد» و «قیصر» نسل پیش از آن',
			'source' => 'https://fa.wikipedia.org/wiki/ناصر_ملک‌مطیعی',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'بهروز وثوقی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'خوی',
			'county' => 'خوی',
			'province' => 'آذربایجان غربی',
			'born' => '۱۳۱۶',
			'died' => '',
			'honor' => '<b>چهرهٔ شاخص موج نو</b> — «قیصر» و «گوزن‌ها»',
			'source' => 'https://fa.wikipedia.org/wiki/بهروز_وثوقی',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'عزت‌الله انتظامی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۰۳',
			'died' => '۱۳۹۷',
			'honor' => '<b>«آقای بازیگر» سینمای ایران</b> — نخستین بازیگر ایرانی با جایزهٔ بین‌المللی',
			'source' => 'https://fa.wikipedia.org/wiki/عزت‌الله_انتظامی',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'علی نصیریان',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۱۳',
			'died' => '',
			'honor' => '<b>نمایشنامه‌نویس و بازیگر «گاو»</b> — نخستین فیلم موج نو',
			'source' => 'https://fa.wikipedia.org/wiki/علی_نصیریان',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'جمشید مشایخی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'جاجرود',
			'county' => 'دماوند',
			'province' => 'تهران',
			'born' => '۱۳۱۳',
			'died' => '۱۳۹۸',
			'honor' => '<b>بازیگر «کمال‌الملک» و «هزاردستان»</b> — نشان درجه یک فرهنگ و هنر',
			'source' => 'https://fa.wikipedia.org/wiki/جمشید_مشایخی',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'پرویز صیاد',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'لاهیجان',
			'county' => 'لاهیجان',
			'province' => 'گیلان',
			'born' => '۱۳۱۸',
			'died' => '',
			'honor' => '<b>«صمد» سینمای ایران و دایی‌جان ناپلئون</b> — بازیگر، نویسنده و کارگردان',
			'source' => 'https://fa.wikipedia.org/wiki/پرویز_صیاد',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'رفیع حالتی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۲۷۸',
			'died' => '۱۳۶۰',
			'honor' => '<b>از نخستین بازیگران سینمای ناطق ایران</b> — «برای تو»',
			'source' => 'https://fa.wikipedia.org/wiki/رفیع_حالتی',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'فروزان',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'بندرانزلی',
			'county' => 'انزلی',
			'province' => 'گیلان',
			'born' => '۱۳۱۶',
			'died' => '۱۳۹۴',
			'honor' => '<b>ستارهٔ «گنج قارون»</b> — نامش ضامن فروش فیلم بود',
			'source' => 'https://fa.wikipedia.org/wiki/فروزان',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'ایرن',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'بابلسر',
			'county' => 'بابلسر',
			'province' => 'مازندران',
			'born' => '۱۳۰۶',
			'died' => '۱۳۹۱',
			'honor' => '<b>بانوی تئاتر و سینمای ارمنی‌تبار ایران</b> — «چشم به راه»',
			'source' => 'https://fa.wikipedia.org/wiki/ایرن',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'نوری کسرایی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۳۰',
			'died' => '۱۳۹۸',
			'honor' => '<b>از چهره‌های شاخص سینمای دههٔ ۵۰</b> — «پنجره»',
			'source' => 'https://fa.wikipedia.org/wiki/نوری_کسرائی',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'فخری خوروش',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'کرمانشاه',
			'county' => 'کرمانشاه',
			'province' => 'کرمانشاه',
			'born' => '۱۳۰۸',
			'died' => '۱۴۰۲',
			'honor' => '<b>از پیشگامان تله‌تئاتر ایران</b> — بیش از نیم‌قرن بازیگری',
			'source' => 'https://fa.wikipedia.org/wiki/فخری_خوروش',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'عباس کیارستمی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۱۹',
			'died' => '۱۳۹۵',
			'honor' => '<b>نخل طلای کن</b> — نخستین کارگردان ایرانی برندهٔ این جایزه',
			'source' => 'https://fa.wikipedia.org/wiki/عباس_کیارستمی',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'داریوش مهرجویی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۱۸',
			'died' => '۱۴۰۲',
			'honor' => '<b>«گاو»</b> — آغازگر موج نو سینمای ایران',
			'source' => 'https://fa.wikipedia.org/wiki/داریوش_مهرجویی',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'مسعود کیمیایی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۲۰',
			'died' => '',
			'honor' => '<b>«قیصر»</b> — پیوند سینمای هنری و تجاری ایران',
			'source' => 'https://fa.wikipedia.org/wiki/مسعود_کیمیایی',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'علی حاتمی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۲۳',
			'died' => '۱۳۷۵',
			'honor' => '<b>«هزاردستان» و «سلطان صاحبقران»</b> — صاحب‌سبک‌ترین فیلم‌ساز تاریخی ایران',
			'source' => 'https://fa.wikipedia.org/wiki/علی_حاتمی',
			'era'        => 'pre',
			'certainty'  => '',
		),
		array(
			'name' => 'اصغر فرهادی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'خمینی‌شهر',
			'county' => 'خمینی‌شهر',
			'province' => 'اصفهان',
			'born' => '۱۳۵۱',
			'died' => '',
			'honor' => '<b>دو اسکار بهترین فیلم خارجی</b> — تنها ایرانی با این عنوان',
			'source' => 'https://fa.wikipedia.org/wiki/اصغر_فرهادی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'مجید مجیدی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تالش',
			'county' => 'تالش',
			'province' => 'گیلان',
			'born' => '۱۳۳۸',
			'died' => '',
			'honor' => '<b>«بچه‌های آسمان»</b> — نخستین نامزدی اسکار برای سینمای ایران',
			'source' => 'https://fa.wikipedia.org/wiki/مجید_مجیدی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'پرویز پرستویی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'کبودرآهنگ',
			'county' => 'کبودرآهنگ',
			'province' => 'همدان',
			'born' => '۱۳۳۴',
			'died' => '',
			'honor' => '<b>پرافتخارترین بازیگر جشنوارهٔ فجر</b> — سه سیمرغ بهترین بازیگر',
			'source' => 'https://fa.wikipedia.org/wiki/پرویز_پرستویی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'شهاب حسینی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۲',
			'died' => '',
			'honor' => '<b>بهترین بازیگر مرد جشنوارهٔ کن</b> — «فروشنده»',
			'source' => 'https://fa.wikipedia.org/wiki/شهاب_حسینی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'رضا میرکریمی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۴۵',
			'died' => '',
			'honor' => '<b>«خیلی دور، خیلی نزدیک»</b> — کارگردانی با چند جایزهٔ جهانی',
			'source' => 'https://fa.wikipedia.org/wiki/رضا_میرکریمی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'مهدی لواسانی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۲۶',
			'died' => '',
			'honor' => '<b>مدافع تاج در قهرمانی آسیا ۱۳۴۹</b> — نخستین قهرمانی باشگاهی ایران در آسیا',
			'source' => 'https://fa.wikipedia.org/wiki/مهدی_لواسانی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'احمد منشی‌زاده',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۲۳',
			'died' => '',
			'honor' => '<b>نخستین گلزن رسمی شهرآورد تهران</b> — دقیقهٔ ۸ در ۱۳۴۸',
			'source' => 'https://fa.wikipedia.org/wiki/احمد_منشی‌زاده',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'علی جباری',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۲۸',
			'died' => '',
			'honor' => '<b>هافبک تاج و تیم ملی</b> — از ارکان قهرمانی آسیا ۱۳۴۹',
			'source' => 'https://fa.wikipedia.org/wiki/علی_جباری',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'جواد زرینچه',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۴۵',
			'died' => '',
			'honor' => '<b>بهترین دفاع راست پس از انقلاب</b> — ۱۴ سال در استقلال، کاپیتان تیم',
			'source' => 'https://fa.wikipedia.org/wiki/جواد_زرینچه',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'عباس سرخاب',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'میناب',
			'county' => 'میناب',
			'province' => 'هرمزگان',
			'born' => '۱۳۴۷',
			'died' => '',
			'honor' => '<b>بهترین بازیکن جام باشگاه‌های آسیا ۱۳۷۰</b> — قهرمانی استقلال',
			'source' => 'https://fa.wikipedia.org/wiki/عباس_سرخاب',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'میرشاد ماجدی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۳',
			'died' => '',
			'honor' => '<b>دروازه‌بان استقلال در قهرمانی آسیا ۱۳۷۰</b>',
			'source' => 'https://fa.wikipedia.org/wiki/میرشاد_ماجدی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'عبدالصمد مرفاوی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'خرمشهر',
			'county' => 'خرمشهر',
			'province' => 'خوزستان',
			'born' => '۱۳۴۳',
			'died' => '',
			'honor' => '<b>آقای گل جام باشگاه‌های آسیا ۱۳۷۰</b> — قهرمانی با استقلال',
			'source' => 'https://fa.wikipedia.org/wiki/عبدالصمد_مرفاوی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'حسین عبدی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۴۶',
			'died' => '',
			'honor' => '<b>سومین رکورددار بازی تاریخ پرسپولیس</b> — ۲۶۱ بازی',
			'source' => 'https://fa.wikipedia.org/wiki/حسین_عبدی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'ناصر محمدخانی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'شهر ری',
			'county' => 'ری',
			'province' => 'تهران',
			'born' => '۱۳۳۶',
			'died' => '',
			'honor' => '<b>مهاجم افسانه‌ای پرسپولیس</b> — ۱۸ گل ملی در ۲۵ بازی',
			'source' => 'https://fa.wikipedia.org/wiki/ناصر_محمدخانی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'مجتبی محرمی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۴۳',
			'died' => '',
			'honor' => '<b>بهترین چپ پای فوتبال آسیا</b> — قهرمان بازی‌های آسیایی با ایران',
			'source' => 'https://fa.wikipedia.org/wiki/مجتبی_محرمی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'امیر قلعه‌نویی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۴۲',
			'died' => '',
			'honor' => '<b>پرافتخارترین مربی تاریخ لیگ برتر</b> — پنج قهرمانی',
			'source' => 'https://fa.wikipedia.org/wiki/امیر_قلعه‌نویی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'غلامرضا عنایتی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'مشهد',
			'county' => 'مشهد',
			'province' => 'خراسان رضوی',
			'born' => '۱۳۵۵',
			'died' => '',
			'honor' => '<b>آقای گل لیگ برتر</b> — مهاجم تیم ملی در دههٔ ۸۰',
			'source' => 'https://fa.wikipedia.org/wiki/غلامرضا_عنایتی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'حسین کعبی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'شوشتر',
			'county' => 'شوشتر',
			'province' => 'خوزستان',
			'born' => '۱۳۶۴',
			'died' => '',
			'honor' => '<b>جوان‌ترین بازیکن تاریخ تیم ملی</b> — مدافع راست دههٔ ۸۰',
			'source' => 'https://fa.wikipedia.org/wiki/حسین_کعبی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'مهدی قایدی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'بندر بوشهر',
			'county' => 'بوشهر',
			'province' => 'بوشهر',
			'born' => '۱۳۷۷',
			'died' => '',
			'honor' => '<b>جوان‌ترین گلزن ایرانی لیگ قهرمانان آسیا</b> — وینگر تیم ملی',
			'source' => 'https://fa.wikipedia.org/wiki/مهدی_قایدی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'پژمان جمشیدی',
			'field' => 'فوتبال',
			'theme' => 'football',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۶',
			'died' => '',
			'honor' => '<b>بازیکن سابق پرسپولیس که بازیگر شد</b> — پرفروش‌ترین کمدین سینما',
			'source' => 'https://fa.wikipedia.org/wiki/پژمان_جمشیدی',
			'era'        => '',
			'certainty'  => '',
		),
		array(
			'name' => 'مهران مدیری',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۴۶',
			'died' => '',
			'honor' => '<b>رکورددار جوایز حافظ</b> — ۱۰ جایزه؛ «ساعت خوش» و «قهوهٔ تلخ»',
			'source' => 'https://fa.wikipedia.org/wiki/مهران_مدیری',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'هومن سیدی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'رشت',
			'county' => 'رشت',
			'province' => 'گیلان',
			'born' => '۱۳۵۹',
			'died' => '',
			'honor' => '<b>جایزهٔ بهترین فیلم بخش افق ونیز</b> — «جنگ جهانی سوم»',
			'source' => 'https://fa.wikipedia.org/wiki/هومن_سیدی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'ترانه علیدوستی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۶۲',
			'died' => '',
			'honor' => '<b>بهترین بازیگر زن جشنوارهٔ لوکارنو</b> — «فروشنده»',
			'source' => 'https://fa.wikipedia.org/wiki/ترانه_علیدوستی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'باران کوثری',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۶۴',
			'died' => '',
			'honor' => '<b>سیمرغ بلورین بهترین بازیگر زن</b> — «کوپال» و «خانگی‌ها»',
			'source' => 'https://fa.wikipedia.org/wiki/باران_کوثری',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'نیکی کریمی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۰',
			'died' => '',
			'honor' => '<b>صدف نقره‌ای سن‌سباستین</b> — «سارا»؛ تأثیرگذارترین بازیگر زن پس از انقلاب',
			'source' => 'https://fa.wikipedia.org/wiki/نیکی_کریمی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'فاطمه معتمدآریا',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۴۰',
			'died' => '',
			'honor' => '<b>رکورددار سیمرغ بلورین بازیگری میان زنان</b> — چهار جایزه',
			'source' => 'https://fa.wikipedia.org/wiki/فاطمه_معتمدآریا',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'لیلا حاتمی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۱',
			'died' => '',
			'honor' => '<b>سه سیمرغ و ۱۲ نامزدی جشنوارهٔ فجر</b> — رکورد سینمای ایران',
			'source' => 'https://fa.wikipedia.org/wiki/لیلا_حاتمی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'رامبد جوان',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۰',
			'died' => '',
			'honor' => '<b>سیمرغ بهترین بازیگر مکمل مرد</b> — «خندوانه» و «گناهکاران»',
			'source' => 'https://fa.wikipedia.org/wiki/رامبد_جوان',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'بهرام رادان',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۸',
			'died' => '',
			'honor' => '<b>دو سیمرغ بهترین بازیگر مرد</b> — «شمعی در باد» و «سنتوری»',
			'source' => 'https://fa.wikipedia.org/wiki/بهرام_رادان',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'محمدرضا گلزار',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۶',
			'died' => '',
			'honor' => '<b>گران‌ترین بازیگر سینمای ایران</b> — پرفروش‌ترین ستارهٔ دههٔ ۸۰',
			'source' => 'https://fa.wikipedia.org/wiki/محمدرضا_گلزار',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'جواد عزتی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۶۰',
			'died' => '',
			'honor' => '<b>دو سیمرغ بلورین</b> — «متری شیش و نیم» و «تومان»',
			'source' => 'https://fa.wikipedia.org/wiki/جواد_عزتی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'امیر جدیدی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۶۳',
			'died' => '',
			'honor' => '<b>سیمرغ بهترین بازیگر مرد ۱۳۹۶</b> — «عرق سرد» و «تنگهٔ ابوقریب»',
			'source' => 'https://fa.wikipedia.org/wiki/امیر_جدیدی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'سارا بهرامی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'اصفهان',
			'county' => 'اصفهان',
			'province' => 'اصفهان',
			'born' => '۱۳۶۱',
			'died' => '',
			'honor' => '<b>سیمرغ بلورین بهترین بازیگر زن</b> — «دارکوب» و «اُکتبر»',
			'source' => 'https://fa.wikipedia.org/wiki/سارا_بهرامی',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'مهناز افشار',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'تهران',
			'county' => 'تهران',
			'province' => 'تهران',
			'born' => '۱۳۵۶',
			'died' => '',
			'honor' => '<b>پرفروش‌ترین بازیگر زن دههٔ ۸۰</b> — «کما» و «پسر آدم، دختر حوا»',
			'source' => 'https://fa.wikipedia.org/wiki/مهناز_افشار',
			'era'        => 'post',
			'certainty'  => '',
		),
		array(
			'name' => 'پگاه آهنگرانی',
			'field' => 'سینما',
			'theme' => 'cinema',
			'city' => 'اراک',
			'county' => 'اراک',
			'province' => 'مرکزی',
			'born' => '۱۳۶۳',
			'died' => '',
			'honor' => '<b>بازیگر و مستندساز</b> — «دختری با کفش‌های کتانی»',
			'source' => 'https://fa.wikipedia.org/wiki/پگاه_آهنگرانی',
			'era'        => 'post',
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
 * تعیین قطعی دورهٔ زمانی چهره (`pre` یا `post`) برای رکوردهایی که `era` خالی دارند.
 *
 * قاعدهٔ تاریخی:
 *   - اگر `era` صراحتاً `'pre'` یا `'post'` باشد، همان بازمی‌گردد.
 *   - اگر چهره پیش از ۱۳۵۷ درگذشته باشد (`died <= 1357`) → `'pre'`.
 *   - اگر سال تولد `born <= 1330` باشد (نسل طلایی پیش از انقلاب: تختی، حبیبی،
 *     پروین، حجازی، جباری، منشی‌زاده، لواسانی، بیژن پاکزاد) → `'pre'`.
 *   - سایر چهره‌های معاصر و نسل پس از ۱۳۵۷ → `'post'`.
 *
 * با این تابع، مجموع دو فیلتر «پیش از انقلاب» و «پس از انقلاب» دقیقاً برابر با
 * کل چهره‌ها (۱۳۶ نفر) می‌شود و هیچ رکوردی در فیلتر زمانی گم نمی‌شود.
 *
 * @param array<string,mixed> $person رکورد چهره.
 * @return string `'pre'` یا `'post'`.
 */
function sa_tarin_ha_resolve_era( $person ) {
	$explicit = isset( $person['era'] ) ? trim( (string) $person['era'] ) : '';
	if ( 'pre' === $explicit || 'post' === $explicit ) {
		return $explicit;
	}

	$to_int = static function ( $val ) {
		$en = str_replace(
			array( '۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹', '٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩' ),
			array( '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9' ),
			trim( (string) $val )
		);
		return preg_match( '/^\d{4}$/', $en ) ? (int) $en : 0;
	};

	$died = $to_int( $person['died'] ?? '' );
	if ( $died > 0 && $died <= 1357 ) {
		return 'pre';
	}

	$born = $to_int( $person['born'] ?? '' );
	if ( $born > 0 && $born <= 1330 ) {
		return 'pre';
	}

	return 'post';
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
	$counties  = array();
	$fields    = array();
	$eras      = array(
		'all'  => 0,
		'pre'  => 0,
		'post' => 0,
	);

	foreach ( sa_tarin_ha_people() as $person ) {
		$prov_name = isset( $person['province'] ) ? (string) $person['province'] : '';
		$city_name = isset( $person['city'] ) ? (string) $person['city'] : '';
		if ( '' === $prov_name || '' === $city_name ) {
			continue;
		}

		$person['era'] = sa_tarin_ha_resolve_era( $person );

		/*
		 * گروه‌بندی بر پایهٔ «شهرستان» است، ولی زادگاه روی کارت همان نامی است
		 * که در منبع آمده. نمونه: زادگاهِ مهدوی‌کیا «شهر ری» است (نه «ری») و
		 * گل‌محمدی در «مین‌آباد» (روستایی در شهرستان نمین) به دنیا آمده.
		 * اگر کارت را به نام شهرستان ببریم، زادگاه را از دست می‌دهیم.
		 */
		$county_name = isset( $person['county'] ) && '' !== (string) $person['county']
			? (string) $person['county']
			: $city_name;

		// نامک شهرستان از فهرست رسمی؛ نبود → بدون لینک، ولی کارت می‌ماند.
		$city_slug = isset( $county[ $county_name ] ) ? $county[ $county_name ] : '';
		$prov_slug = isset( $province[ $prov_name ] ) ? $province[ $prov_name ] : '';

		$person['city_slug']   = $city_slug;
		$person['prov_slug']   = $prov_slug;
		$person['city_url']    = $city_slug ? sa_tarin_ha_link( $city_slug, 'city' ) : '';
		$person['prov_url']    = $prov_slug ? sa_tarin_ha_link( $prov_slug, 'province' ) : '';
		$person['county_name'] = $county_name;
		// v2.37.0 — پیوندِ صریحِ شهرستان (دستور مالک). اگر صفحهٔ شهرستان منتشر
		// نشده باشد، قالب به صفحهٔ استان می‌افتد تا لینک هرگز خالی نماند.
		$person['county_url']  = $city_slug ? sa_tarin_ha_link( $city_slug, 'city' ) : '';

		$grouped[ $prov_name ][ $county_name ][] = $person;
		$provinces[ $prov_name ]                 = $prov_slug;
		$counties[ $county_name ]                = $city_slug;

		$field_name = isset( $person['field'] ) ? trim( (string) $person['field'] ) : '';
		if ( '' !== $field_name ) {
			if ( ! isset( $fields[ $field_name ] ) ) {
				$fields[ $field_name ] = 0;
			}
			++$fields[ $field_name ];
		}

		++$eras['all'];
		$era_val = isset( $person['era'] ) ? (string) $person['era'] : '';
		if ( 'pre' === $era_val || 'post' === $era_val ) {
			++$eras[ $era_val ];
		}
	}

	// استان‌ها و شهرستان‌ها به ترتیب الفبای فارسی (بر پایهٔ یونیکد، نزدیک به الفبا).
	ksort( $grouped, SORT_NATURAL );
	foreach ( $grouped as $p => $cities ) {
		ksort( $grouped[ $p ], SORT_NATURAL );
	}

	// حوزه‌ها بر اساس فراوانی (پرتعدادترین اول).
	arsort( $fields, SORT_NUMERIC );

	return array(
		'grouped'   => $grouped,
		'provinces' => $provinces,
		'counties'  => $counties,
		'fields'    => $fields,
		'eras'      => $eras,
	);
}

/**
 * نرمال‌سازی متن فارسی/عربی برای مقایسه و جست‌وجو.
 *
 * @param string $text متن ورودی.
 * @return string
 */
function sa_tarin_ha_normalize_text( $text ) {
	$text = (string) $text;
	$text = str_replace(
		array( 'ي', 'ى', 'ك', 'ة', 'أ', 'إ', 'آ', "\xE2\x80\x8C", 'ـ' ),
		array( 'ی', 'ی', 'ک', 'ه', 'ا', 'ا', 'ا', ' ', '' ),
		$text
	);
	$text = preg_replace( '/\s+/u', ' ', trim( $text ) );
	return is_string( $text ) ? $text : '';
}

/**
 * آیا زادگاهِ ثبت‌شده دقیقاً همان نام شهرستان است؟
 *
 * اگر برابر باشد، تکرار دوبارهٔ «شهرستان X» در کارت نمایش داده نمی‌شود؛
 * فقط برای روستاها و شهرهای تابع (مثلاً «مین‌آباد» در شهرستان «نمین»)
 * نام شهرستان به‌شکل فشرده در خط متادیتا می‌آید.
 *
 * @param string $city   زادگاه ثبت‌شده.
 * @param string $county نام شهرستان.
 * @return bool
 */
function sa_tarin_ha_is_same_place( $city, $county ) {
	$c1 = sa_tarin_ha_normalize_text( $city );
	$c2 = sa_tarin_ha_normalize_text( $county );
	if ( '' === $c1 || '' === $c2 ) {
		return true;
	}
	return $c1 === $c2;
}

/**
 * نشانی تصویر پرترهٔ چهره (در صورت وجود) + متن جایگزین استاندارد.
 *
 * پشتیبانی آینده‌نگر برای سه شیوهٔ ثبت تصویر بدون تغییر در قالب:
 *   1. کلید `image` در آرایهٔ چهره (نشانی کامل یا مسیر نسبی داخل پوسته)
 *   2. کلید `image_id` (شناسهٔ پیوست رسانه در وردپرس)
 *   3. فیلتر `sa_tarin_ha_person_image`
 *
 * @param array<string,mixed> $person رکورد چهره.
 * @return array{url:string,alt:string}
 */
function sa_tarin_ha_person_image( $person ) {
	$name = isset( $person['name'] ) ? trim( (string) $person['name'] ) : '';
	$alt  = ! empty( $person['image_alt'] )
		? trim( (string) $person['image_alt'] )
		: ( '' !== $name ? 'تصویر ' . $name : '' );

	$url = '';
	if ( ! empty( $person['image'] ) ) {
		$raw = trim( (string) $person['image'] );
		if ( 0 === strpos( $raw, 'http://' ) || 0 === strpos( $raw, 'https://' ) || 0 === strpos( $raw, '/' ) ) {
			$url = $raw;
		} else {
			$rel = ltrim( $raw, '/' );
			if ( is_readable( get_stylesheet_directory() . '/' . $rel ) ) {
				$url = get_stylesheet_directory_uri() . '/' . $rel;
			}
		}
	} elseif ( ! empty( $person['image_id'] ) && function_exists( 'wp_get_attachment_image_url' ) ) {
		$att = wp_get_attachment_image_url( (int) $person['image_id'], 'thumbnail' );
		if ( is_string( $att ) ) {
			$url = $att;
		}
	}

	/**
	 * نشانی تصویر پرترهٔ چهره در صفحهٔ «ترین‌های سرزمین آریان».
	 *
	 * @param string $url    نشانی تصویر (یا رشتهٔ خالی برای آواتار جایگزین).
	 * @param array  $person رکورد چهره.
	 */
	$url = (string) apply_filters( 'sa_tarin_ha_person_image', $url, $person );

	return array(
		'url' => trim( $url ),
		'alt' => $alt,
	);
}

/**
 * استخراج حروف اول نام برای آواتار جایگزین (Fallback) کارت‌های بدون عکس.
 *
 * @param string $name نام کامل چهره.
 * @return string یک یا دو حرف خوانا.
 */
function sa_tarin_ha_initials( $name ) {
	$clean = trim( preg_replace( '/\s+/u', ' ', (string) $name ) );
	if ( '' === $clean ) {
		return 'آ';
	}
	$parts = preg_split( '/\s+/u', $clean, -1, PREG_SPLIT_NO_EMPTY );
	if ( ! is_array( $parts ) || empty( $parts ) ) {
		return 'آ';
	}

	$first_char = static function ( $word ) {
		if ( function_exists( 'mb_substr' ) ) {
			return (string) mb_substr( (string) $word, 0, 1, 'UTF-8' );
		}
		return preg_match( '/^./u', (string) $word, $m ) ? $m[0] : '';
	};

	if ( count( $parts ) === 1 ) {
		if ( function_exists( 'mb_substr' ) ) {
			return (string) mb_substr( $parts[0], 0, 2, 'UTF-8' );
		}
		return preg_match( '/^.{1,2}/u', $parts[0], $m ) ? $m[0] : $first_char( $parts[0] );
	}

	// اگر پیشوند «سید» بود، حرف اول نام و نام‌خانوادگی خواناتر است.
	$first = $parts[0];
	if ( 'سید' === $first && count( $parts ) >= 3 ) {
		$first = $parts[1];
	}
	$last = $parts[ count( $parts ) - 1 ];

	return trim( $first_char( $first ) . '‌' . $first_char( $last ) );
}

/**
 * برچسب کوتاه و خوانا برای لینک منبع در انتهای خط متادیتا.
 *
 * @param string $url نشانی منبع.
 * @return string
 */
function sa_tarin_ha_source_label( $url ) {
	$url = trim( (string) $url );
	if ( '' === $url ) {
		return '';
	}
	if ( sa_tarin_ha_is_wiki( $url ) ) {
		return 'ویکی‌پدیا';
	}
	$host = (string) wp_parse_url( $url, PHP_URL_HOST );
	$host = strtolower( (string) preg_replace( '/^www\./i', '', $host ) );

	$labels = array(
		'hamshahrionline.ir' => 'همشهری‌آنلاین',
		'irna.ir'            => 'ایرنا',
		'isna.ir'            => 'ایسنا',
		'varzesh3.com'       => 'ورزش سه',
		'varzesh3.ir'        => 'ورزش سه',
	);
	foreach ( $labels as $domain => $label ) {
		if ( $host === $domain || false !== strpos( $host, '.' . $domain ) ) {
			return $label;
		}
	}
	return 'منبع';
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
 * افزودن کلاس اختصاصی بدنه برای برگهٔ «ترین‌ها» (جلوگیری از تداخل دکمهٔ بازگشت به بالا).
 *
 * @param string[] $classes کلاس‌های بدنه.
 * @return string[]
 */
function sa_tarin_ha_body_class( $classes ) {
	if ( sa_tarin_ha_enabled() && ( is_page_template( 'template-tarin-ha.php' ) || is_page( 'tarin-ha' ) ) ) {
		$classes[] = 'sa-tarin-page';
	}
	return $classes;
}
add_filter( 'body_class', 'sa_tarin_ha_body_class' );

/**
 * بارگذاری CSS و JS صفحهٔ «ترین‌ها».
 *
 * v2.34.0: صفحه از هدر و فوتر سایت استفاده می‌کند، پس استایل قالب سرِ جایش
 * می‌ماند؛ فقط فایل خودمان اضافه می‌شود.
 * v2.38.0: استایلِ «ترین‌ها» روی صفحهٔ اول بارگذاری نمی‌شود.
 * v2.43.0: اسکریپت مستقل `assets/js/tarin-ha.js` برای جست‌وجوی آنی و فیلتر ترکیبی اضافه شد.
 */
function sa_tarin_ha_assets() {
	if ( ! sa_tarin_ha_enabled() ) {
		return;
	}
	if ( ! is_page_template( 'template-tarin-ha.php' ) && ! is_page( 'tarin-ha' ) ) {
		return;
	}

	$dir     = get_stylesheet_directory();
	$uri     = get_stylesheet_directory_uri();
	$css     = $dir . '/assets/css/tarin-ha.css';
	$css_ver = is_readable( $css ) ? (string) filemtime( $css ) : SA_CHILD_VERSION;

	wp_enqueue_style( 'sa-tarin-ha', $uri . '/assets/css/tarin-ha.css', array(), $css_ver );

	$js     = $dir . '/assets/js/tarin-ha.js';
	$js_ver = is_readable( $js ) ? (string) filemtime( $js ) : SA_CHILD_VERSION;

	wp_enqueue_script( 'sa-tarin-ha', $uri . '/assets/js/tarin-ha.js', array(), $js_ver, true );
}
add_action( 'wp_enqueue_scripts', 'sa_tarin_ha_assets', 26 );

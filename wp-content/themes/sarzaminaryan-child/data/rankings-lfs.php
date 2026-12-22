<?php
/**
 * شاخص‌های طرح آمارگیری نیروی کار (لایهٔ دادهٔ رتبه‌بندی) — آخرین دورهٔ کاملِ منتشرشده.
 *
 * تولید و اعتبارسنجی‌شده با `python3 -m irangeo ingest-lfs`؛ بدون تغییر کد در جدول،
 * نقشه، صفحهٔ نخست، روش‌شناسی، JSON-LD و CSV بازتاب می‌یابد.
 *
 * دورهٔ داده: تابستان ۱۴۰۵ | درجهٔ اطمینان: B
 * منبع: مرکز آمار ایران — چکیدهٔ نتایج طرح آمارگیری نیروی کار، تابستان ۱۴۰۵.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

return array(
	'meta'       => array(
		'lfs_period'        => 'تابستان ۱۴۰۵',
		'lfs_source_org'    => 'مرکز آمار ایران',
		'lfs_source_title'  => 'چکیدهٔ نتایج طرح آمارگیری نیروی کار — تابستان ۱۴۰۵',
		'lfs_source_url'    => 'https://www.amar.org.ir/Portals/0/Articles/nirooyekar05-02.pdf',
		'lfs_source_date'   => '۱۴۰۵/۰۹/۱۱',
		'lfs_retrieval'     => 'جدول ۳۱ استان از بازنشر رسانه‌ای نتایج مرکز آمار (۲۱ آذر ۱۴۰۵) وارد شده و با رتبه‌های اعلام‌شدهٔ آذربایجان شرقی، یزد و کرمانشاه تطبیق داده شده است؛ تطبیق مستقیم با جدول ۲ فایل رسمی باقی است',
		'lfs_national_ci'   => '۷٫۴ تا ۸٫۲',
		'lfs_confidence'    => 'B',
		'lfs_prev_period'   => 'تابستان ۱۴۰۴',
		'lfs_prev_national' => 7.4,
	),
	'groups'     => array(
		'lfs' => 'بازار کار — طرح آمارگیری نیروی کار',
	),
	'indicators' => array(
		'lfs_unemployment' => array(
			'label'      => 'نرخ بیکاری',
			'title'      => 'نرخ بیکاری استان‌ها — تابستان ۱۴۰۵',
			'unit'       => '٪',
			'unit_long'  => 'درصد',
			'decimals'   => 1,
			'precise'    => true,
			'group'      => 'lfs',
			'direction'  => 'asc',
			'source'     => 'lfs',
			'levels'     => array( 'province' ),
			'definition' => 'نسبت جمعیت بیکار (۱۵ ساله و بیشتر، جویای کار، آمادهٔ کار و در هفتهٔ مرجع شاغل نبودن) به جمعیت فعال ۱۵ ساله و بیشتر، ضربدر ۱۰۰. منبع: طرح آمارگیری نیروی کار مرکز آمار ایران، تابستان ۱۴۰۵. مقدار کمتر = وضع بهتر؛ رتبهٔ ۱ کمترین نرخ است.',
		),
	),
	'national'   => array(
		'lfs_unemployment' => 7.8,
	),
	'provinces'  => array(
		'east-azerbaijan'         => array( 'lfs_unemployment' => 7.6 ),
		'west-azerbaijan'         => array( 'lfs_unemployment' => 5.7 ),
		'ardabil'                 => array( 'lfs_unemployment' => 6.3 ),
		'isfahan'                 => array( 'lfs_unemployment' => 11.3 ),
		'alborz'                  => array( 'lfs_unemployment' => 11.6 ),
		'ilam'                    => array( 'lfs_unemployment' => 9.0 ),
		'bushehr'                 => array( 'lfs_unemployment' => 8.8 ),
		'tehran'                  => array( 'lfs_unemployment' => 6.4 ),
		'chaharmahal-bakhtiari'   => array( 'lfs_unemployment' => 7.6 ),
		'south-khorasan'          => array( 'lfs_unemployment' => 3.8 ),
		'razavi-khorasan'         => array( 'lfs_unemployment' => 7.5 ),
		'north-khorasan'          => array( 'lfs_unemployment' => 5.3 ),
		'khuzestan'               => array( 'lfs_unemployment' => 11.1 ),
		'zanjan'                  => array( 'lfs_unemployment' => 6.3 ),
		'semnan'                  => array( 'lfs_unemployment' => 6.5 ),
		'sistan-baluchestan'      => array( 'lfs_unemployment' => 7.6 ),
		'fars'                    => array( 'lfs_unemployment' => 8.0 ),
		'qazvin'                  => array( 'lfs_unemployment' => 6.3 ),
		'qom'                     => array( 'lfs_unemployment' => 8.6 ),
		'kurdistan'               => array( 'lfs_unemployment' => 8.8 ),
		'kerman'                  => array( 'lfs_unemployment' => 7.7 ),
		'kermanshah'              => array( 'lfs_unemployment' => 8.3 ),
		'kohgiluyeh-boyer-ahmad'  => array( 'lfs_unemployment' => 9.1 ),
		'golestan'                => array( 'lfs_unemployment' => 8.6 ),
		'gilan'                   => array( 'lfs_unemployment' => 7.0 ),
		'lorestan'                => array( 'lfs_unemployment' => 7.7 ),
		'mazandaran'              => array( 'lfs_unemployment' => 6.0 ),
		'markazi'                 => array( 'lfs_unemployment' => 6.8 ),
		'hormozgan'               => array( 'lfs_unemployment' => 9.3 ),
		'hamadan'                 => array( 'lfs_unemployment' => 4.7 ),
		'yazd'                    => array( 'lfs_unemployment' => 6.6 ),
	),
);

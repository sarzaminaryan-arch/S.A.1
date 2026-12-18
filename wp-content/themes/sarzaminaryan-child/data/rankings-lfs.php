<?php
/**
 * شاخص‌های طرح آمارگیری نیروی کار (لایهٔ دادهٔ رتبه‌بندی) — آخرین دورهٔ کاملِ منتشرشده.
 *
 * این پرونده «لایهٔ رویی» data/rankings.php است (v2.50.4): تولیدشده نیست و دستی
 * نگهداری می‌شود؛ sa_rankings_data() آن را روی مجموعه‌دادهٔ سرشماری ۱۳۹۵ ادغام می‌کند.
 * با افزودن یک شاخصِ تازه به همین پرونده (بدون هیچ تغییر کد)، شاخص در جدول،
 * نمودار و CSV ظاهر می‌شود — پذیرش «شاخص دوم بدون تغییر کد» بر همین اساس است.
 *
 * دورهٔ داده: تابستان ۱۴۰۴ (سه‌ماههٔ ۱۴۰۴/۰۴ تا ۱۴۰۴/۰۶).
 * دلیل انتخاب: جدول استانیِ «سال کامل ۱۴۰۴» پس از پژوهش گسترده (amar.org.ir در دسترس
 * نیست، iranstatis پولی، جست‌وجوی تصویر/وب) به‌صورت رایگان و کامل به دست نیامد؛
 * طبق قاعدهٔ R2 نزدیک‌ترین آمار رسمیِ کامل و دارای هر ۳۱ استان انتخاب شد
 * (ISSUES.md ← I-11). با انتشار جدول سالانه بعداً فقط همین پرونده عوض می‌شود، کد نه.
 *
 * تطبیق و اعتبارسنجی (پیش از ورود به این پرونده، در پژوهش):
 *   - جدول کامل ۳۱ استان از PDF رسمی nirooyekar04-02 (مرکز آمار) استخراج و با ۱۳+ مقدار
 *     در خبرهای رسمی (اسراران، رونگار، پرده‌خبر، خبربان، مهر) تطبیق یافته است؛
 *   - خط دوم هر استان (تابستان ۱۴۰۳) با فهرست منتشرشدهٔ مهر ۳۱/۳۱ مطابقت دارد؛
 *   - رقم کشوری ۷٫۴ (فاصلهٔ اطمینان ۷٫۰ تا ۷٫۷) در همهٔ منابع یکسان است.
 *
 * منبع: مرکز آمار ایران — چکیدهٔ نتایج طرح آمارگیری نیروی کار، تابستان ۱۴۰۴ (انتشار عمومی).
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

return array(
	'meta'       => array(
		'lfs_period'       => 'تابستان ۱۴۰۴',
		'lfs_source_org'   => 'مرکز آمار ایران',
		'lfs_source_title' => 'چکیدهٔ نتایج طرح آمارگیری نیروی کار — تابستان ۱۴۰۴',
		'lfs_source_url'   => 'https://www.amar.org.ir/Portals/0/Articles/nirooyekar04-02.pdf',
		'lfs_source_date'  => '۱۴۰۴/۰۷/۱۶',
		'lfs_retrieval'     => 'بازیابی ۱۴۰۵/۰۸ از جست‌وجوی وب؛ تطبیق با اخبار رسمی (مطابقت ۱۳+ مقدار و فهرست کامل تابستان ۱۴۰۳)',
		'lfs_national_ci'   => '۷٫۰ تا ۷٫۷',
		'lfs_confidence'    => 'A',
		'lfs_prev_period'   => '',
		'lfs_prev_national' => null,
	),
	'groups'     => array(
		'lfs' => 'بازار کار — طرح آمارگیری نیروی کار',
	),
	'indicators' => array(
		'lfs_unemployment' => array(
			'label'      => 'نرخ بیکاری',
			'title'      => 'نرخ بیکاری استان‌ها — تابستان ۱۴۰۴',
			'unit'       => '٪',
			'unit_long'  => 'درصد',
			'decimals'   => 1,
			'precise'    => true,
			'group'      => 'lfs',
			'direction'  => 'asc',
			'source'     => 'lfs',
			'levels'     => array( 'province' ),
			'definition' => 'نسبت جمعیت بیکار (۱۵ ساله و بیشتر، جویای کار، آمادهٔ کار و در هفتهٔ مرجع شاغل نبودن) به جمعیت فعال ۱۵ ساله و بیشتر، ضربدر ۱۰۰. منبع: طرح آمارگیری نیروی کار مرکز آمار ایران، تابستان ۱۴۰۴. مقدار کمتر = وضع بهتر؛ رتبهٔ ۱ کمترین نرخ است.',
		),
	),
	'national'   => array(
		'lfs_unemployment' => 7.4,
	),
	'provinces'  => array(
		'east-azerbaijan'          => array( 'lfs_unemployment' => 8.3 ),
		'west-azerbaijan'          => array( 'lfs_unemployment' => 4.1 ),
		'ardabil'                  => array( 'lfs_unemployment' => 8.8 ),
		'isfahan'                  => array( 'lfs_unemployment' => 9.9 ),
		'alborz'                   => array( 'lfs_unemployment' => 9.0 ),
		'ilam'                     => array( 'lfs_unemployment' => 10.0 ),
		'bushehr'                  => array( 'lfs_unemployment' => 7.3 ),
		'tehran'                   => array( 'lfs_unemployment' => 6.4 ),
		'chaharmahal-bakhtiari'    => array( 'lfs_unemployment' => 8.6 ),
		'south-khorasan'           => array( 'lfs_unemployment' => 6.4 ),
		'razavi-khorasan'          => array( 'lfs_unemployment' => 5.3 ),
		'north-khorasan'           => array( 'lfs_unemployment' => 6.6 ),
		'khuzestan'                => array( 'lfs_unemployment' => 10.6 ),
		'zanjan'                   => array( 'lfs_unemployment' => 5.2 ),
		'semnan'                   => array( 'lfs_unemployment' => 6.8 ),
		'sistan-baluchestan'       => array( 'lfs_unemployment' => 10.3 ),
		'fars'                     => array( 'lfs_unemployment' => 7.5 ),
		'qazvin'                   => array( 'lfs_unemployment' => 4.6 ),
		'qom'                      => array( 'lfs_unemployment' => 8.7 ),
		'kurdistan'                => array( 'lfs_unemployment' => 7.2 ),
		'kerman'                   => array( 'lfs_unemployment' => 7.1 ),
		'kermanshah'               => array( 'lfs_unemployment' => 9.8 ),
		'kohgiluyeh-boyer-ahmad'   => array( 'lfs_unemployment' => 8.0 ),
		'golestan'                 => array( 'lfs_unemployment' => 9.1 ),
		'gilan'                    => array( 'lfs_unemployment' => 8.3 ),
		'lorestan'                 => array( 'lfs_unemployment' => 9.3 ),
		'mazandaran'               => array( 'lfs_unemployment' => 6.4 ),
		'markazi'                  => array( 'lfs_unemployment' => 5.6 ),
		'hormozgan'                => array( 'lfs_unemployment' => 7.6 ),
		'hamadan'                  => array( 'lfs_unemployment' => 5.0 ),
		'yazd'                     => array( 'lfs_unemployment' => 6.0 ),
	),
);

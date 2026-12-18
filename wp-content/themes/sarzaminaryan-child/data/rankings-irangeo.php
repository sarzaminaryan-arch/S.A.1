<?php
/**
 * لایهٔ شاخص‌های محاسبه‌شدهٔ `irangeo` (پایتون ← وردپرس).
 *
 * تولیدشده به‌صورت خودکار و قطعی با دستور `python3 -m irangeo export-php` — دستی ویرایش نشود.
 * همهٔ محاسبه‌های رتبه، نرمال‌سازی (۰ تا ۱۰۰)، رده و رقم کشوری در پایتون (`irangeo/`)
 * انجام شده است و `sa_rankings_data()` این پرونده را کنار `data/rankings-lfs.php` بارگذاری می‌کند.
 *
 * برای راستی‌آزمایی هم‌خوانی: `python3 -m irangeo diff` و `python3 -m irangeo export-php --check`.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

return array(
	'meta' => array(
		'irangeo_schema' => 'irangeo-rank/1',
		'irangeo_version' => '0.1.0',
		'irangeo_national_area_km2' => 1628771,
	),
	'groups' => array(),
	'indicators' => array(
		'population_density' => array(
			'label' => 'تراکم جمعیت',
			'title' => 'تراکم جمعیت استان‌ها',
			'unit' => 'نفر/کم²',
			'unit_long' => 'نفر در هر کیلومتر مربع',
			'decimals' => 1,
			'precise' => true,
			'group' => 'population',
			'direction' => 'desc',
			'direction_label' => 'بیشتر = رتبهٔ ۱',
			'source' => 'irangeo',
			'status' => 'live',
			'period_label' => 'سرشماری ۱۳۹۵',
			'data_year' => 1395,
			'source_name' => 'مرکز آمار ایران',
			'source_doc' => 'نتایج تفصیلی سرشماری عمومی نفوس و مسکن ۱۳۹۵ و مساحت رسمی استان‌ها (مرزهای پس از تفکیک البرز ۱۳۸۹ و انتقال طبس ۱۳۹۱؛ مجموع ۱٬۶۲۸٬۷۷۱ کیلومتر مربع)',
			'source_url' => 'https://www.amar.org.ir/',
			'normalization' => 'log_minmax',
			'confidence' => 'A',
			'levels' => array( 'province' ),
			'definition' => 'نسبت کل جمعیت استان در سرشماری ۱۳۹۵ به مساحت رسمی استان بر حسب کیلومتر مربع. رقم کشوری از تقسیم مجموع جمعیت (۷۹٬۹۲۶٬۲۷۰ نفر) بر مجموع مساحت (۱٬۶۲۸٬۷۷۱ کیلومتر مربع) محاسبه شده است، نه میانگین سادهٔ استان‌ها.',
			'notes' => 'تطبیق‌شده با مرزهای ۱۳۹۵ (تهران ۱۳٬۶۹۲ و البرز ۵٬۱۲۲؛ خراسان جنوبی ۱۵۱٬۱۹۳ و یزد ۷۳٬۴۷۷ کیلومتر مربع). مساحت شهرستان‌ها در مخزن فعلی ثبت نشده است.',
		),
	),
	'national' => array(
		'population_density' => 49.071521,
	),
	'provinces' => array(
		'alborz' => array(
			'population_density' => 529.558766,
		),
		'ardabil' => array(
			'population_density' => 71.37191,
		),
		'bushehr' => array(
			'population_density' => 51.154201,
		),
		'chaharmahal-bakhtiari' => array(
			'population_density' => 58.04526,
		),
		'east-azerbaijan' => array(
			'population_density' => 85.642198,
		),
		'fars' => array(
			'population_density' => 39.567353,
		),
		'gilan' => array(
			'population_density' => 180.22333,
		),
		'golestan' => array(
			'population_density' => 91.757205,
		),
		'hamadan' => array(
			'population_density' => 89.747728,
		),
		'hormozgan' => array(
			'population_density' => 25.127162,
		),
		'ilam' => array(
			'population_density' => 28.816272,
		),
		'isfahan' => array(
			'population_density' => 47.850362,
		),
		'kerman' => array(
			'population_density' => 17.511138,
		),
		'kermanshah' => array(
			'population_density' => 78.069255,
		),
		'khuzestan' => array(
			'population_density' => 73.538506,
		),
		'kohgiluyeh-boyer-ahmad' => array(
			'population_density' => 45.991486,
		),
		'kurdistan' => array(
			'population_density' => 55.016337,
		),
		'lorestan' => array(
			'population_density' => 62.226939,
		),
		'markazi' => array(
			'population_density' => 49.077317,
		),
		'mazandaran' => array(
			'population_density' => 137.72259,
		),
		'north-khorasan' => array(
			'population_density' => 30.354224,
		),
		'qazvin' => array(
			'population_density' => 81.824436,
		),
		'qom' => array(
			'population_density' => 112.118948,
		),
		'razavi-khorasan' => array(
			'population_density' => 54.139225,
		),
		'semnan' => array(
			'population_density' => 7.204357,
		),
		'sistan-baluchestan' => array(
			'population_density' => 15.265363,
		),
		'south-khorasan' => array(
			'population_density' => 5.08554,
		),
		'tehran' => array(
			'population_density' => 969.0065,
		),
		'west-azerbaijan' => array(
			'population_density' => 87.27965,
		),
		'yazd' => array(
			'population_density' => 15.495094,
		),
		'zanjan' => array(
			'population_density' => 48.567538,
		),
	),
	'scores' => array(
		'province' => array(
			'alborz' => array(
				'population_density' => array( 'rank' => 2, 'score' => 88.1, 'tier' => 'top20', 'stars' => 4, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'ardabil' => array(
				'population_density' => array( 'rank' => 13, 'score' => 48.82, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'bushehr' => array(
				'population_density' => array( 'rank' => 18, 'score' => 42.36, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'chaharmahal-bakhtiari' => array(
				'population_density' => array( 'rank' => 15, 'score' => 44.81, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'east-azerbaijan' => array(
				'population_density' => array( 'rank' => 9, 'score' => 52.37, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'fars' => array(
				'population_density' => array( 'rank' => 23, 'score' => 37.41, 'tier' => 'mid', 'stars' => 1, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'gilan' => array(
				'population_density' => array( 'rank' => 3, 'score' => 66.92, 'tier' => 'top20', 'stars' => 3, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'golestan' => array(
				'population_density' => array( 'rank' => 6, 'score' => 53.71, 'tier' => 'top20', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'hamadan' => array(
				'population_density' => array( 'rank' => 7, 'score' => 53.28, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'hormozgan' => array(
				'population_density' => array( 'rank' => 26, 'score' => 28.73, 'tier' => 'low', 'stars' => 1, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'ilam' => array(
				'population_density' => array( 'rank' => 25, 'score' => 31.34, 'tier' => 'low', 'stars' => 1, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'isfahan' => array(
				'population_density' => array( 'rank' => 21, 'score' => 41.07, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'kerman' => array(
				'population_density' => array( 'rank' => 27, 'score' => 21.94, 'tier' => 'low', 'stars' => 1, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'kermanshah' => array(
				'population_density' => array( 'rank' => 11, 'score' => 50.57, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'khuzestan' => array(
				'population_density' => array( 'rank' => 12, 'score' => 49.4, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'kohgiluyeh-boyer-ahmad' => array(
				'population_density' => array( 'rank' => 22, 'score' => 40.31, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'kurdistan' => array(
				'population_density' => array( 'rank' => 16, 'score' => 43.77, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'lorestan' => array(
				'population_density' => array( 'rank' => 14, 'score' => 46.16, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'markazi' => array(
				'population_density' => array( 'rank' => 19, 'score' => 41.56, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'mazandaran' => array(
				'population_density' => array( 'rank' => 4, 'score' => 61.65, 'tier' => 'top20', 'stars' => 3, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'north-khorasan' => array(
				'population_density' => array( 'rank' => 24, 'score' => 32.33, 'tier' => 'mid', 'stars' => 1, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'qazvin' => array(
				'population_density' => array( 'rank' => 10, 'score' => 51.48, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'qom' => array(
				'population_density' => array( 'rank' => 5, 'score' => 57.63, 'tier' => 'top20', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'razavi-khorasan' => array(
				'population_density' => array( 'rank' => 17, 'score' => 43.46, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'semnan' => array(
				'population_density' => array( 'rank' => 30, 'score' => 5.89, 'tier' => 'low', 'stars' => 1, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'sistan-baluchestan' => array(
				'population_density' => array( 'rank' => 29, 'score' => 19.39, 'tier' => 'low', 'stars' => 1, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'south-khorasan' => array(
				'population_density' => array( 'rank' => 31, 'score' => 0.0, 'tier' => 'low', 'stars' => 1, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'tehran' => array(
				'population_density' => array( 'rank' => 1, 'score' => 100.0, 'tier' => 'top5', 'stars' => 5, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'west-azerbaijan' => array(
				'population_density' => array( 'rank' => 8, 'score' => 52.74, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'yazd' => array(
				'population_density' => array( 'rank' => 28, 'score' => 19.66, 'tier' => 'low', 'stars' => 1, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
			'zanjan' => array(
				'population_density' => array( 'rank' => 20, 'score' => 41.36, 'tier' => 'mid', 'stars' => 2, 'confidence' => 'A', 'method' => 'log_minmax', 'approx' => false ),
			),
		),
	),
);

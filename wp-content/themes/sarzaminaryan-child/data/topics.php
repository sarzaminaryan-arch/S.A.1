<?php
/**
 * GENERATED FILE — do not edit by hand.
 * Source: data-model/schema/data-model.yaml (model v1.4) via build_topics.py
 * Editorial categories of the articles, keyed by slug; parents come before their children.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

return array(
	'rankings-iran' => array(
		'name'        => 'رتبه‌بندی استان‌ها و شهرها',
		'nav'         => 'رتبه‌بندی',
		'parent'      => '',
		'section'     => 'rankings',
		'description' => 'تحلیل و گزارش دربارهٔ جایگاه استان‌ها و شهرهای ایران در جمعیت، اقتصاد، آموزش، سلامت و فرهنگ، بر پایهٔ آمار رسمی ۳۱ استان.',
		'indicators'  => array( 'population', 'lfs_unemployment', 'literacy_rate', 'sis' ),
	),
	'population-family' => array(
		'name'        => 'جمعیت و خانواده',
		'nav'         => 'جمعیت و خانواده',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'جمعیت، رشد، ساختار سنی، خانوار، ازدواج و مهاجرت در ۳۱ استان ایران.',
		'indicators'  => array( 'population', 'population_density', 'population_growth_1390_1395', 'youth_share', 'elderly_share', 'household_size_1395', 'sex_ratio' ),
	),
	'economy-jobs' => array(
		'name'        => 'اقتصاد و اشتغال',
		'nav'         => 'اقتصاد و اشتغال',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'بیکاری، مشارکت اقتصادی، صنعت، کشاورزی، معدن و تجارت استان‌های ایران.',
		'indicators'  => array( 'lfs_unemployment', 'participation_rate', 'female_participation_rate', 'graduate_unemployment_rate' ),
	),
	'housing-living' => array(
		'name'        => 'مسکن و معیشت',
		'nav'         => 'مسکن و معیشت',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'درآمد و هزینهٔ خانوار، تورم، مسکن، اجاره‌نشینی و نابرابری در استان‌های ایران.',
		'indicators'  => array(),
	),
	'education-tech' => array(
		'name'        => 'آموزش و فناوری',
		'nav'         => 'آموزش و فناوری',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'سواد، تحصیلات عالی، دانشگاه، کتابخانه، اینترنت و شرکت‌های دانش‌بنیان در استان‌های ایران.',
		'indicators'  => array( 'literacy_rate', 'female_literacy_rate', 'higher_education_share' ),
	),
	'health-environment' => array(
		'name'        => 'سلامت و محیط‌زیست',
		'nav'         => 'سلامت و محیط‌زیست',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'امید به زندگی، درمان، هوا، آب، زلزله، اقلیم و ایمنی جاده در استان‌های ایران.',
		'indicators'  => array( 'annual_precip_mm', 'annual_mean_temp_c', 'annual_humidity_pct', 'elevation_m' ),
	),
	'culture-travel' => array(
		'name'        => 'فرهنگ و گردشگری',
		'nav'         => 'فرهنگ و گردشگری',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'میراث جهانی، صنایع‌دستی، زبان و قومیت، سینما و مقصدهای گردشگری استان‌های ایران.',
		'indicators'  => array( 'world_honors_total', 'unesco_wh_dossiers_count', 'antiquity' ),
	),
	'province-battles' => array(
		'name'        => 'نبرد استان‌ها',
		'nav'         => 'نبرد استان‌ها',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'مقایسهٔ رودرروی دو استان در شاخص‌های رسمی و کارنامهٔ هر استان.',
		'indicators'  => array( 'sis', 'population', 'lfs_unemployment', 'literacy_rate' ),
	),
	'sport-iran' => array(
		'name'        => 'ورزش ایران',
		'nav'         => 'ورزش و فوتبال',
		'parent'      => '',
		'section'     => 'sport',
		'description' => 'فوتبال، باشگاه‌ها، قهرمانان و زیرساخت ورزشی ایران به تفکیک استان و شهر.',
		'indicators'  => array(),
	),
	'iran-football' => array(
		'name'        => 'فوتبال ایران',
		'nav'         => 'فوتبال ایران',
		'parent'      => 'sport-iran',
		'section'     => 'sport',
		'description' => 'لیگ برتر، لیگ آزادگان، جام حذفی و تاریخ باشگاه‌های فوتبال ایران به تفکیک استان و شهر.',
		'indicators'  => array(),
	),
	'provinces-sport' => array(
		'name'        => 'ورزش استان‌ها',
		'nav'         => 'ورزش استان‌ها',
		'parent'      => 'sport-iran',
		'section'     => 'sport',
		'description' => 'مدال‌آوران، کشتی، وزنه‌برداری و سرانهٔ فضای ورزشی در ۳۱ استان ایران.',
		'indicators'  => array(),
	),
);

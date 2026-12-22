<?php
/**
 * GENERATED FILE — do not edit by hand.
 * Source: data-model/schema/data-model.yaml (model v1.5) and
 *         content-catalog/new-goals/topics.csv via build_topics.py
 * Plan of the article categories, keyed by slug; parents come before their children.
 * Being listed here creates nothing: see inc/topics.php.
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
		'articles'    => array(),
	),
	'population-family' => array(
		'name'        => 'جمعیت و خانواده',
		'nav'         => 'جمعیت و خانواده',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'جمعیت، رشد، ساختار سنی، خانوار، ازدواج و مهاجرت در ۳۱ استان ایران.',
		'indicators'  => array( 'population', 'population_density', 'population_growth_1390_1395', 'youth_share', 'elderly_share', 'household_size_1395', 'sex_ratio' ),
		'articles'    => array( 'most-populous-provinces', 'growth-rate-provinces', 'aging-youngest-provinces', 'household-size-provinces', 'migration-map-iran', 'birth-marriage-divorce', 'sex-ratio-provinces' ),
	),
	'economy-jobs' => array(
		'name'        => 'اقتصاد و معیشت',
		'nav'         => 'اقتصاد و معیشت',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'ثروت، درآمد، اشتغال، مسکن، صنعت و تجارت در استان‌ها و شهرهای ایران.',
		'indicators'  => array( 'lfs_unemployment', 'participation_rate', 'female_participation_rate', 'graduate_unemployment_rate' ),
		'articles'    => array( 'housing-prices-provinces', 'rent-vs-ownership-provinces', 'housing-affordability-index', 'household-income-expense', 'gini-inequality-provinces', 'unemployment-rate-provinces', 'women-labor-participation', 'job-sectors-provinces', 'oil-gas-provinces', 'industrial-hubs-provinces', 'agriculture-capitals-iran', 'gas-electricity-coverage', 'mining-provinces-iran', 'non-oil-exports-provinces', 'automotive-provinces-iran', 'richest-cities-iran', 'poorest-cities-iran', 'richest-provinces-iran', 'poorest-provinces-iran', 'bank-deposits-provinces' ),
	),
	'education-tech' => array(
		'name'        => 'آموزش و فناوری',
		'nav'         => 'آموزش و فناوری',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'سواد، تحصیلات عالی، دانشگاه، کتابخانه، اینترنت و شرکت‌های دانش‌بنیان در استان‌های ایران.',
		'indicators'  => array( 'literacy_rate', 'female_literacy_rate', 'higher_education_share' ),
		'articles'    => array( 'literacy-rate-provinces', 'higher-education-map', 'top-universities-provinces', 'knowledge-based-hubs', 'reading-libraries-provinces', 'konkoor-top-provinces', 'internet-speed-provinces', 'digital-penetration-iran' ),
	),
	'health-environment' => array(
		'name'        => 'سلامت و محیط‌زیست',
		'nav'         => 'سلامت و محیط‌زیست',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'پزشک و بیمارستان، امید به زندگی، هوا، آب، زلزله، اقلیم و ایمنی جاده در استان‌های ایران.',
		'indicators'  => array( 'annual_precip_mm', 'annual_mean_temp_c', 'annual_humidity_pct', 'elevation_m' ),
		'articles'    => array( 'hospital-beds-provinces', 'specialist-doctors-provinces', 'infant-mortality-provinces', 'life-expectancy-provinces', 'air-quality-provinces', 'road-fatalities-provinces', 'earthquake-risk-provinces', 'water-crisis-subsidence', 'greenest-provinces-iran', 'blood-donation-provinces', 'top-medical-cities-iran', 'doctors-per-capita-provinces' ),
	),
	'culture-travel' => array(
		'name'        => 'فرهنگ و گردشگری',
		'nav'         => 'فرهنگ و گردشگری',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'میراث جهانی، صنایع‌دستی، زبان و قومیت، سینما و مقصدهای گردشگری استان‌های ایران.',
		'indicators'  => array( 'world_honors_total', 'unesco_wh_dossiers_count', 'antiquity' ),
		'articles'    => array( 'transport-map-provinces', 'heritage-sites-provinces', 'cinema-theater-provinces', 'handicrafts-provinces-iran', 'ethnic-linguistic-map-iran', 'tourism-hubs-iran' ),
	),
	'province-battles' => array(
		'name'        => 'نبرد استان‌ها',
		'nav'         => 'نبرد استان‌ها',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'مقایسهٔ رودرروی دو استان در شاخص‌های رسمی و کارنامهٔ هر استان.',
		'indicators'  => array( 'sis', 'population', 'lfs_unemployment', 'literacy_rate' ),
		'articles'    => array( 'iran-idi-31-provinces', 'best-provinces-to-live', 'isfahan-vs-fars', 'razavi-khorasan-vs-east-azerbaijan' ),
	),
	'sport-iran' => array(
		'name'        => 'ورزش ایران',
		'nav'         => 'ورزش و فوتبال',
		'parent'      => '',
		'section'     => 'sport',
		'description' => 'فوتبال، باشگاه‌ها، قهرمانان و زیرساخت ورزشی ایران به تفکیک استان و شهر.',
		'indicators'  => array(),
		'articles'    => array(),
	),
	'iran-football' => array(
		'name'        => 'فوتبال ایران',
		'nav'         => 'فوتبال ایران',
		'parent'      => 'sport-iran',
		'section'     => 'sport',
		'description' => 'لیگ برتر، لیگ آزادگان، جام حذفی و تاریخ باشگاه‌های فوتبال ایران به تفکیک استان و شهر.',
		'indicators'  => array(),
		'articles'    => array( 'football-provinces-iran' ),
	),
	'provinces-sport' => array(
		'name'        => 'ورزش استان‌ها',
		'nav'         => 'ورزش استان‌ها',
		'parent'      => 'sport-iran',
		'section'     => 'sport',
		'description' => 'مدال‌آوران، کشتی، وزنه‌برداری و سرانهٔ فضای ورزشی در ۳۱ استان ایران.',
		'indicators'  => array(),
		'articles'    => array( 'sports-space-provinces', 'olympic-medalists-provinces', 'wrestling-weightlifting-provinces' ),
	),
);

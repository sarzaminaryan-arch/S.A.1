<?php
/**
 * GENERATED FILE — do not edit by hand.
 * Source: data-model/schema/data-model.yaml (model v1.6),
 *         content-catalog/new-goals/topics.csv and
 *         content-catalog/ranking-articles/topics-100.json via build_topics.py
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
	'100-rankings' => array(
		'name'        => '۱۰۰ رنکینگ',
		'nav'         => '۱۰۰ رنکینگ',
		'parent'      => 'rankings-iran',
		'section'     => 'rankings',
		'description' => 'مجموعهٔ صد مقالهٔ رقابتی رتبه‌بندی استان‌ها و شهرستان‌های ایران (RNK-001 تا RNK-100) بر پایهٔ آمار رسمی.',
		'indicators'  => array( 'population', 'lfs_unemployment', 'literacy_rate', 'sis' ),
		'articles'    => array( 'top-10-most-populous-counties-iran', 'top-10-least-populous-counties-iran', 'most-and-least-populous-provinces-iran-1405', 'population-density-ranking-provinces-iran', 'most-counties-and-cities-provinces-iran', 'largest-and-smallest-provinces-iran-area', 'population-growth-rate-provinces-iran', 'household-size-and-count-provinces-iran', 'most-urban-vs-rural-counties-iran', 'sex-ratio-counties-provinces-iran', 'top-10-youngest-counties-iran', 'top-10-oldest-counties-iran', 'youngest-and-oldest-provinces-iran-aging', 'top-10-working-age-counties-iran', 'dependency-ratio-counties-iran', 'generational-gap-provinces-iran', 'top-10-female-economic-participation-counties-iran', 'distance-from-tehran-vs-demographics-iran', 'where-half-of-iran-population-lives', 'top-5-metropolises-iran-comparison', 'top-7-richest-counties-iran', 'top-7-poorest-counties-iran', 'top-7-richest-provinces-iran-oil-vs-no-oil', 'top-7-poorest-provinces-iran', 'top-10-decile-10-counties-iran', 'urban-rural-poverty-gap-counties-iran', 'hdi-ranking-provinces-iran', 'inflation-rate-ranking-provinces-iran-1405', 'gdp-vs-household-welfare-provinces-iran', 'bank-deposits-ranking-provinces-iran', 'top-10-lowest-unemployment-counties-iran', 'top-10-highest-unemployment-counties-iran', 'unemployment-rate-ranking-provinces-iran-1405', 'top-10-participation-rate-counties-iran', 'female-participation-gap-counties-iran', 'female-unemployment-counties-iran', 'male-unemployment-counties-iran', 'highest-graduate-unemployment-counties-iran', 'lowest-graduate-unemployment-counties-iran', 'unemployment-change-provinces-iran-1395-1405', 'top-10-most-educated-counties-iran', 'lowest-higher-education-counties-iran', 'top-10-most-literate-counties-iran', 'lowest-literacy-counties-iran', 'top-10-female-literacy-counties-iran', 'literacy-rate-ranking-provinces-iran-1400', 'creative-cities-and-art-hubs-iran-unesco', 'most-reading-provinces-iran-libraries', 'top-10-konkoor-provinces-iran', 'top-7-cultural-historical-cities-iran', 'hottest-and-coldest-provinces-iran', 'wettest-and-driest-provinces-iran-rainfall', 'sunniest-provinces-iran-solar', 'most-humid-and-dry-provinces-iran', 'coldest-winters-provinces-iran', 'hottest-summers-provinces-iran', 'temperature-range-four-season-provinces-iran', 'mildest-climate-provinces-iran', 'top-10-solar-energy-potential-provinces-iran', 'best-season-to-visit-31-provinces-iran', 'top-10-highest-elevation-counties-iran', 'top-10-lowest-elevation-counties-iran', 'farthest-counties-from-tehran-iran', 'closest-counties-to-tehran-iran', 'farthest-counties-from-province-capital-iran', 'provinces-with-most-neighbors-iran', 'provinces-with-fewest-neighbors-iran', 'four-extreme-counties-of-iran', 'elevation-of-iran-province-capitals', 'license-plate-codes-by-province-iran', 'world-honors-ranking-provinces-iran-2026', 'top-7-unesco-world-heritage-provinces-iran', 'unesco-biosphere-reserves-provinces-iran', 'unesco-global-geoparks-iran-comparison', 'iran-best-tourism-villages-un-tourism', 'top-10-most-authentic-ancient-counties-iran', 'top-7-natural-attractions-cities-provinces-iran', 'top-7-historical-attractions-cities-provinces-iran', 'iran-rank-top-10-unesco-world-heritage-2026', 'busiest-and-quietest-travel-destinations-iran', 'top-7-medical-hub-cities-iran', 'doctors-per-capita-31-provinces-iran-1405', 'lowest-doctors-per-capita-provinces-iran', 'top-7-safest-cities-iran-low-crime', 'provinces-most-conflicts-official-data-iran', 'most-polluted-and-cleanest-cities-iran-air', 'deadliest-roads-provinces-iran-ranking', 'most-earthquake-prone-provinces-iran', 'water-crisis-and-subsidence-provinces-iran', 'life-expectancy-provinces-iran-ranking', 'top-sports-provinces-iran-1405', 'top-7-football-provinces-iran-1405', 'top-10-sports-counties-iran', 'top-football-talent-producing-counties-iran', 'top-10-counties-iran-sis-composite-index', 'bottom-10-counties-iran-sis-index', 'all-31-provinces-sis-composite-ranking', 'battle-isfahan-vs-fars-12-indicators', 'battle-razavi-khorasan-vs-east-azerbaijan', 'best-province-to-live-in-iran-ranking' ),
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

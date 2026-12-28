<?php
/**
 * Rankings v2 Phase 9 — Global UNESCO 2026 Top-10 & neighbors, Iran provincial world honors,
 * seasonal travel demand (grade B), and the interactive destination finder ("کجا و کِی برویم؟").
 *
 * All numbers are loaded from `data/rankings-tourism.php`, generated deterministically by
 * `python3 -m irangeo.scripts.build_phase9` from verified primary sources (Dec 2026).
 *
 * @package Sarzaminaryan_Child
 * @since   2.50.18
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Load and cache the precomputed Phase 9 tourism dataset.
 *
 * @since 2.50.18
 * @return array
 */
function sa_rankings_tourism_data() {
	static $cache = null;
	if ( is_array( $cache ) ) {
		return $cache;
	}
	$path = SA_CHILD_DIR . 'data/rankings-tourism.php';
	if ( is_readable( $path ) ) {
		$loaded = include $path;
		if ( is_array( $loaded ) ) {
			$cache = $loaded;
			return $cache;
		}
	}
	$cache = array();
	return $cache;
}

/**
 * Sanitize a slug/key even in standalone offline test harnesses without WordPress.
 *
 * @since 2.50.18
 * @param string $value Raw value.
 * @return string
 */
function sa_rankings_tourism_key( $value ) {
	$raw = strtolower( (string) $value );
	if ( function_exists( 'sanitize_key' ) ) {
		return sanitize_key( $raw );
	}
	return (string) preg_replace( '/[^a-z0-9_\-]/', '', $raw );
}

/**
 * Format a calendar year in Persian digits without thousands separators (e.g. 2017 → ۲۰۱۷).
 *
 * @since 2.50.19
 * @param int|string $year Year value.
 * @return string
 */
function sa_rankings_tourism_year( $year ) {
	$raw = (string) abs( (int) $year );
	if ( '0' === $raw ) {
		return '';
	}
	return strtr(
		$raw,
		array(
			'0' => '۰',
			'1' => '۱',
			'2' => '۲',
			'3' => '۳',
			'4' => '۴',
			'5' => '۵',
			'6' => '۶',
			'7' => '۷',
			'8' => '۸',
			'9' => '۹',
		)
	);
}

/**
 * Build a safe internal city URL, delegating to sa_rankings_entity_url() when available
 * so registry slugs (e.g. `ardabil-city`) resolve directly to live permalinks (`/city/ardabil/`).
 *
 * @since 2.50.18
 * @param string $slug County slug.
 * @return string
 */
function sa_rankings_tourism_city_url( $slug ) {
	$clean = sa_rankings_tourism_key( (string) $slug );
	if ( '' === $clean ) {
		return '';
	}
	if ( function_exists( 'sa_rankings_entity_url' ) && function_exists( 'get_posts' ) ) {
		$resolved = (string) sa_rankings_entity_url( $clean, 'county' );
		if ( '' !== $resolved ) {
			return $resolved;
		}
	}
	return rtrim( (string) home_url( '/' ), '/' ) . '/city/' . $clean . '/';
}

/**
 * Build a safe internal province URL, preferring published permalinks via sa_rankings_entity_url().
 *
 * @since 2.50.18
 * @param string $slug Province slug.
 * @return string
 */
function sa_rankings_tourism_province_url( $slug ) {
	$clean = sa_rankings_tourism_key( (string) $slug );
	if ( '' === $clean ) {
		return '';
	}
	if ( function_exists( 'sa_rankings_entity_url' ) && function_exists( 'get_posts' ) ) {
		$resolved = (string) sa_rankings_entity_url( $clean, 'province' );
		if ( '' !== $resolved ) {
			return $resolved;
		}
	}
	return rtrim( (string) home_url( '/' ), '/' ) . '/province/' . $clean . '/';
}

/**
 * Map short finder codes to Persian labels.
 *
 * @since 2.50.18
 * @return array
 */
function sa_rankings_tourism_labels() {
	return array(
		'seasons'  => array(
			'sp' => 'بهار',
			'su' => 'تابستان',
			'au' => 'پاییز',
			'wi' => 'زمستان',
		),
		'climates' => array(
			'caspian'       => 'معتدل خزری',
			'cold_mountain' => 'سرد کوهستانی',
			'mild_mountain' => 'معتدل کوهستانی',
			'semiarid'      => 'نیمه‌خشک',
			'arid'          => 'خشک و کویری',
			'humid_south'   => 'گرم و شرجی',
		),
		'bands'    => array(
			'small'  => 'کوچک (زیر ۵۰ هزار)',
			'medium' => 'متوسط (۵۰ تا ۲۰۰ هزار)',
			'large'  => 'بزرگ (بالای ۲۰۰ هزار)',
			'new'    => 'تازه‌تأسیس',
		),
		'honors'   => array(
			'wh'  => 'میراث جهانی',
			'gp'  => 'ژئوپارک جهانی',
			'cc'  => 'شهر خلاق',
			'btv' => 'روستای جهانی',
			'br'  => 'ذخیره‌گاه زیست‌کره (استان)',
		),
	);
}

/**
 * Render the Global UNESCO 2026 Top-10, neighbors comparison, and Iran world-honors section.
 *
 * @since 2.50.18
 * @param string $base Clean `/rankings/` permalink.
 * @return string
 */
function sa_rankings_global_unesco_html( $base = '' ) {
	$data = sa_rankings_tourism_data();
	if ( empty( $data['global_unesco'] ) || ! is_array( $data['global_unesco'] ) ) {
		return '';
	}
	$base      = ( '' !== (string) $base ) ? (string) $base : sa_rankings_page_url();
	$g         = $data['global_unesco'];
	$stats     = isset( $g['stats'] ) && is_array( $g['stats'] ) ? $g['stats'] : array();
	$top10     = isset( $g['top10'] ) && is_array( $g['top10'] ) ? $g['top10'] : array();
	$runners   = isset( $g['runners_up'] ) && is_array( $g['runners_up'] ) ? $g['runners_up'] : array();
	$neighbors = isset( $g['neighbors'] ) && is_array( $g['neighbors'] ) ? $g['neighbors'] : array();
	$sum       = isset( $data['iran_summary'] ) && is_array( $data['iran_summary'] ) ? $data['iran_summary'] : array();
	$provs     = isset( $data['province_honors'] ) && is_array( $data['province_honors'] ) ? $data['province_honors'] : array();
	$geoparks  = isset( $data['geoparks'] ) && is_array( $data['geoparks'] ) ? $data['geoparks'] : array();
	$creative  = isset( $data['creative_cities'] ) && is_array( $data['creative_cities'] ) ? $data['creative_cities'] : array();
	$btv       = isset( $data['btv_villages'] ) && is_array( $data['btv_villages'] ) ? $data['btv_villages'] : array();

	$out  = '<section id="sa-rank-global" class="sa-rank sa-rank-p9 sa-rank-global" aria-labelledby="sa-rank-global-title">';
	$out .= '<header class="sa-rank__head">';
	$out .= '<div>';
	$out .= '<span class="sa-rank__kicker">مرکز میراث جهانی یونسکو و UN Tourism · درجهٔ اطمینان A</span>';
	$out .= '<h2 id="sa-rank-global-title" class="sa-rank__title">جایگاه جهانی ایران و افتخارات یونسکو (۲۰۲۶)</h2>';
	$out .= '<p class="sa-rank__lead">آمار رسمی پس از ' . esc_html( (string) ( $stats['session_fa'] ?? 'اجلاس ۴۸ بوسان' ) ) . ' — کل جهان: <strong>' . esc_html( sa_rankings_number( (int) ( $stats['total_properties'] ?? 1273 ) ) ) . '</strong> اثر ثبت‌شده در ' . esc_html( sa_rankings_number( (int) ( $stats['states_parties_with_sites'] ?? 173 ) ) ) . ' کشور (آثار فرامرزی برای هر کشور عضو یک بار شمرده می‌شوند).</p>';
	$out .= '</div>';
	if ( '' !== $base ) {
		$wh_url = sa_rankings_url( $base, array( 'level' => 'province', 'indicator' => 'world_honors_total' ) ) . '#sa-rank-table';
		$out   .= '<a class="sa-rank__csv" rel="nofollow" href="' . esc_url( $wh_url ) . '">نقشهٔ افتخارات ۳۱ استان</a>';
	}
	$out .= '</header>';

	// KPI ribbon.
	$kpis = array(
		array( 'val' => sa_rankings_number( (int) ( $sum['wh_total'] ?? 30 ) ), 'lbl' => 'میراث جهانی ایران', 'sub' => sa_rankings_number( (int) ( $sum['wh_cultural'] ?? 28 ) ) . ' فرهنگی · ' . sa_rankings_number( (int) ( $sum['wh_natural'] ?? 2 ) ) . ' طبیعی' ),
		array( 'val' => '۱۰', 'lbl' => 'رتبه در جهان', 'sub' => 'رتبهٔ ۱ در خاورمیانه' ),
		array( 'val' => sa_rankings_number( (int) ( $sum['geoparks'] ?? 3 ) ), 'lbl' => 'ژئوپارک جهانی', 'sub' => 'قشم · ارس · طبس' ),
		array( 'val' => sa_rankings_number( (int) ( $sum['creative_cities'] ?? 6 ) ), 'lbl' => 'شهر خلاق یونسکو', 'sub' => 'از جمله کاشان (معماری ۲۰۲۵)' ),
		array( 'val' => sa_rankings_number( (int) ( $sum['btv_recognized'] ?? 6 ) ) . ' + ' . sa_rankings_number( (int) ( $sum['btv_upgrade'] ?? 1 ) ), 'lbl' => 'روستای جهانی UN Tourism', 'sub' => '۶ نشان رسمی + ۱ برنامهٔ ارتقا' ),
		array( 'val' => sa_rankings_number( (int) ( $sum['biosphere_reserves'] ?? 14 ) ), 'lbl' => 'ذخیره‌گاه زیست‌کره', 'sub' => 'شامل دالانکوه–قمیشلو (۲۰۲۶)' ),
	);
	$out .= '<div class="sa-p9-kpis">';
	foreach ( $kpis as $kpi ) {
		$out .= '<div class="sa-p9-kpi">';
		$out .= '<strong class="sa-p9-kpi__val">' . esc_html( $kpi['val'] ) . '</strong>';
		$out .= '<span class="sa-p9-kpi__lbl">' . esc_html( $kpi['lbl'] ) . '</span>';
		$out .= '<small class="sa-p9-kpi__sub">' . esc_html( $kpi['sub'] ) . '</small>';
		$out .= '</div>';
	}
	$out .= '</div>';

	// Tabs: Top-10 | Neighbors | Provinces | Networks.
	$out .= '<div class="sa-p9-tabs" data-sa-tab-group="unesco">';
	$out .= '<div class="sa-p9-tablist" role="tablist" aria-label="نماهای میراث جهانی">';
	$out .= '<button type="button" class="sa-p9-tab is-active" role="tab" id="sa-tab-u-top10" aria-selected="true" aria-controls="sa-panel-u-top10" data-sa-tab="top10">۱۰ کشور برتر جهان</button>';
	$out .= '<button type="button" class="sa-p9-tab" role="tab" id="sa-tab-u-nbr" aria-selected="false" aria-controls="sa-panel-u-nbr" data-sa-tab="nbr">مقایسه با همسایگان</button>';
	$out .= '<button type="button" class="sa-p9-tab" role="tab" id="sa-tab-u-prov" aria-selected="false" aria-controls="sa-panel-u-prov" data-sa-tab="prov">جدول ۳۱ استان (تفکیک سریالی)</button>';
	$out .= '<button type="button" class="sa-p9-tab" role="tab" id="sa-tab-u-net" aria-selected="false" aria-controls="sa-panel-u-net" data-sa-tab="net">فهرست ژئوپارک، شهر خلاق و روستاها</button>';
	$out .= '</div>';

	// Panel 1: Top-10.
	$out .= '<div class="sa-p9-panel" role="tabpanel" id="sa-panel-u-top10" aria-labelledby="sa-tab-u-top10" data-sa-panel="top10">';
	$out .= '<div class="sa-p9-table-wrap"><table class="sa-p9-table">';
	$out .= '<thead><tr><th>رتبه</th><th>کشور</th><th>فرهنگی</th><th>طبیعی</th><th>ترکیبی</th><th>جمع کل</th><th class="sa-p9-col-bar">نسبت به صدر</th></tr></thead><tbody>';
	$max_top = 62;
	foreach ( $top10 as $row ) {
		if ( ! is_array( $row ) ) {
			continue;
		}
		$tot   = (int) ( $row['total'] ?? 0 );
		$pct   = $max_top > 0 ? round( ( $tot / $max_top ) * 100, 1 ) : 0;
		$is_ir = ! empty( $row['is_iran'] );
		$out  .= '<tr' . ( $is_ir ? ' class="is-highlight"' : '' ) . '>';
		$out  .= '<td>' . esc_html( sa_rankings_number( (int) ( $row['rank'] ?? 0 ) ) ) . '</td>';
		$out  .= '<td><strong>' . esc_html( (string) ( $row['name_fa'] ?? '' ) ) . '</strong>' . ( $is_ir ? ' <span class="sa-p9-pill">اول خاورمیانه</span>' : '' ) . '</td>';
		$out  .= '<td>' . esc_html( sa_rankings_number( (int) ( $row['c'] ?? 0 ) ) ) . '</td>';
		$out  .= '<td>' . esc_html( sa_rankings_number( (int) ( $row['n'] ?? 0 ) ) ) . '</td>';
		$out  .= '<td>' . esc_html( sa_rankings_number( (int) ( $row['m'] ?? 0 ) ) ) . '</td>';
		$out  .= '<td><strong>' . esc_html( sa_rankings_number( $tot ) ) . '</strong></td>';
		$out  .= '<td class="sa-p9-col-bar"><span class="sa-p9-bar"><span class="sa-p9-bar__fill" style="width:' . esc_attr( (string) $pct ) . '%"></span></span></td>';
		$out  .= '</tr>';
	}
	$out .= '</tbody></table></div>';
	if ( ! empty( $runners ) ) {
		$parts = array();
		foreach ( $runners as $ru ) {
			if ( is_array( $ru ) ) {
				$parts[] = esc_html( (string) ( $ru['name_fa'] ?? '' ) ) . ' (' . esc_html( sa_rankings_number( (int) ( $ru['total'] ?? 0 ) ) ) . ')';
			}
		}
		$out .= '<p class="sa-p9-note">نزدیک‌ترین تعقیب‌کنندگان بلافاصله پس از ایران: ' . implode( ' · ', $parts ) . '. ایران همچنین <strong>' . esc_html( sa_rankings_number( (int) ( $stats['iran_tentative'] ?? 57 ) ) ) . '</strong> اثر در فهرست موقت (Tentative List) دارد.</p>';
	}
	$out .= '</div>';

	// Panel 2: Neighbors.
	$out .= '<div class="sa-p9-panel" role="tabpanel" id="sa-panel-u-nbr" aria-labelledby="sa-tab-u-nbr" data-sa-panel="nbr" hidden="hidden">';
	$out .= '<div class="sa-p9-table-wrap"><table class="sa-p9-table">';
	$out .= '<thead><tr><th>کشور</th><th>نسبت</th><th>فرهنگی</th><th>طبیعی</th><th>ترکیبی</th><th>جمع کل</th><th class="sa-p9-col-bar">نسبت به ایران</th></tr></thead><tbody>';
	foreach ( $neighbors as $row ) {
		if ( ! is_array( $row ) ) {
			continue;
		}
		$tot   = (int) ( $row['total'] ?? 0 );
		$pct   = round( min( 100, ( $tot / 30 ) * 100 ), 1 );
		$is_ir = ! empty( $row['is_iran'] );
		$out  .= '<tr' . ( $is_ir ? ' class="is-highlight"' : '' ) . '>';
		$out  .= '<td><strong>' . esc_html( (string) ( $row['name_fa'] ?? '' ) ) . '</strong></td>';
		$out  .= '<td>' . esc_html( (string) ( $row['relation_fa'] ?? '' ) ) . '</td>';
		$out  .= '<td>' . esc_html( sa_rankings_number( (int) ( $row['c'] ?? 0 ) ) ) . '</td>';
		$out  .= '<td>' . esc_html( sa_rankings_number( (int) ( $row['n'] ?? 0 ) ) ) . '</td>';
		$out  .= '<td>' . esc_html( sa_rankings_number( (int) ( $row['m'] ?? 0 ) ) ) . '</td>';
		$out  .= '<td><strong>' . esc_html( sa_rankings_number( $tot ) ) . '</strong></td>';
		$out  .= '<td class="sa-p9-col-bar"><span class="sa-p9-bar"><span class="sa-p9-bar__fill" style="width:' . esc_attr( (string) $pct ) . '%"></span></span></td>';
		$out  .= '</tr>';
	}
	$out .= '</tbody></table></div>';
	$out .= '<p class="sa-p9-note">مجموع آثار ثبت‌شدهٔ هر ۷ همسایهٔ زمینی ایران برابر با <strong>' . esc_html( sa_rankings_number( (int) ( $g['land_neighbors_sum'] ?? 49 ) ) ) . '</strong> اثر است (ایران به‌تنهایی ۳۰ اثر دارد؛ جنگل‌های هیرکانی در شمارش رسمی یونسکو میان ایران و جمهوری آذربایجان مشترک است).</p>';
	$out .= '</div>';

	// Panel 3: 31 provinces honors.
	$out .= '<div class="sa-p9-panel" role="tabpanel" id="sa-panel-u-prov" aria-labelledby="sa-tab-u-prov" data-sa-panel="prov" hidden="hidden">';
	$out .= '<div class="sa-p9-table-wrap"><table class="sa-p9-table sa-p9-table--dense">';
	$out .= '<thead><tr><th>#</th><th>استان</th><th>مجموع عناوین</th><th>میراث جهانی (کل)</th><th>تک‌استانی</th><th>کاروانسرا (از ۵۴)</th><th>ژئوپارک</th><th>شهر خلاق</th><th>روستای جهانی</th><th>زیست‌کره</th></tr></thead><tbody>';
	$idx  = 0;
	foreach ( $provs as $pr ) {
		if ( ! is_array( $pr ) ) {
			continue;
		}
		++$idx;
		$purl     = sa_rankings_tourism_province_url( (string) ( $pr['slug'] ?? '' ) );
		$btv_rec  = (int) ( $pr['btv_recognized'] ?? 0 );
		$btv_upg  = (int) ( $pr['btv_upgrade'] ?? 0 );
		$btv_text = sa_rankings_number( $btv_rec );
		if ( $btv_upg > 0 ) {
			$btv_text .= ' (+' . sa_rankings_number( $btv_upg ) . ' ارتقا)';
		}
		$out .= '<tr>';
		$out .= '<td>' . esc_html( sa_rankings_number( $idx ) ) . '</td>';
		$out .= '<td><a href="' . esc_url( $purl ) . '"><strong>' . esc_html( (string) ( $pr['name_fa'] ?? '' ) ) . '</strong></a></td>';
		$out .= '<td><strong>' . esc_html( sa_rankings_number( (int) ( $pr['total'] ?? 0 ) ) ) . '</strong></td>';
		$out .= '<td>' . esc_html( sa_rankings_number( (int) ( $pr['wh_dossiers'] ?? 0 ) ) ) . '</td>';
		$out .= '<td>' . esc_html( sa_rankings_number( (int) ( $pr['wh_standalone'] ?? 0 ) ) ) . '</td>';
		$out .= '<td>' . esc_html( sa_rankings_number( (int) ( $pr['caravanserais'] ?? 0 ) ) ) . '</td>';
		$out .= '<td>' . esc_html( sa_rankings_number( (int) ( $pr['geoparks'] ?? 0 ) ) ) . '</td>';
		$out .= '<td>' . esc_html( sa_rankings_number( (int) ( $pr['creative_cities'] ?? 0 ) ) ) . '</td>';
		$out .= '<td>' . esc_html( $btv_text ) . '</td>';
		$out .= '<td>' . esc_html( sa_rankings_number( (int) ( $pr['biosphere'] ?? 0 ) ) ) . '</td>';
		$out .= '</tr>';
	}
	$out .= '</tbody></table></div>';
	$out .= '<p class="sa-p9-note">توضیح روش‌شناسی: در ستون «میراث جهانی (کل)»، ۸ پروندهٔ چنداستانی (از جمله کاروانسراهای ایرانی در ۲۴ استان، راه‌آهن سراسری در ۸ استان، باغ ایرانی و قنات ایرانی هر کدام در ۶ استان، بیابان لوت و جنگل‌های هیرکانی هر کدام در ۳ استان، هورامان و کلیساهای ارمنی هر کدام در ۲ استان) برای هر استان دارای جزء رسمی یک بار شمرده می‌شوند. ستون «تک‌استانی» بدون شمارش مشترک است و جمع آن در کل کشور دقیقاً <strong>۲۲</strong> پرونده است.</p>';
	$out .= '</div>';

	// Panel 4: Networks list (Geoparks, Creative Cities, BTV).
	$out .= '<div class="sa-p9-panel" role="tabpanel" id="sa-panel-u-net" aria-labelledby="sa-tab-u-net" data-sa-panel="net" hidden="hidden">';
	$out .= '<div class="sa-p9-net-grid">';

	$out .= '<div class="sa-p9-net-card"><h3>ژئوپارک‌های جهانی یونسکو (۳)</h3><ul>';
	foreach ( $geoparks as $gp ) {
		if ( ! is_array( $gp ) ) {
			continue;
		}
		$out .= '<li><a href="' . esc_url( sa_rankings_tourism_city_url( (string) ( $gp['county'] ?? '' ) ) ) . '">' . esc_html( (string) ( $gp['name_fa'] ?? '' ) ) . '</a> <span class="sa-p9-meta">' . esc_html( sa_rankings_tourism_year( (int) ( $gp['year'] ?? 0 ) ) ) . '</span></li>';
	}
	$out .= '</ul></div>';

	$out .= '<div class="sa-p9-net-card"><h3>شهرهای خلاق یونسکو (۶)</h3><ul>';
	foreach ( $creative as $cc ) {
		if ( ! is_array( $cc ) ) {
			continue;
		}
		$out .= '<li><a href="' . esc_url( sa_rankings_tourism_city_url( (string) ( $cc['county'] ?? '' ) ) ) . '">' . esc_html( (string) ( $cc['name_fa'] ?? '' ) ) . '</a> — ' . esc_html( (string) ( $cc['field_fa'] ?? '' ) ) . ' <span class="sa-p9-meta">' . esc_html( sa_rankings_tourism_year( (int) ( $cc['year'] ?? 0 ) ) ) . '</span></li>';
	}
	$out .= '</ul></div>';

	$out .= '<div class="sa-p9-net-card"><h3>روستاهای جهانی گردشگری UN Tourism (۶ + ۱)</h3><ul>';
	foreach ( $btv as $bv ) {
		if ( ! is_array( $bv ) ) {
			continue;
		}
		$is_upg = ( 'upgrade' === (string) ( $bv['tier'] ?? '' ) );
		$out   .= '<li><a href="' . esc_url( sa_rankings_tourism_city_url( (string) ( $bv['county'] ?? '' ) ) ) . '">' . esc_html( (string) ( $bv['name_fa'] ?? '' ) ) . '</a> <span class="sa-p9-meta">' . esc_html( sa_rankings_tourism_year( (int) ( $bv['year'] ?? 0 ) ) ) . '</span> ' . ( $is_upg ? '<span class="sa-p9-pill sa-p9-pill--muted">برنامهٔ ارتقا</span>' : '<span class="sa-p9-pill">نشان رسمی</span>' ) . '</li>';
	}
	$out .= '</ul><p class="sa-p9-note">بر اساس بیانیهٔ رسمی ۱۰ دسامبر ۲۰۲۶ سازمان جهانی گردشگری (بوئنوس‌آیرس)، «قلعه‌بالا» نشان رسمی Best Tourism Village و «موئیل» عضویت در برنامهٔ ارتقا (Upgrade Programme) را دریافت کردند.</p></div>';

	$out .= '</div></div>';
	$out .= '</div>';

	$out .= '<p class="sa-p9-source">منابع رسمی: whc.unesco.org · biodiversity.unesco.org · unesco.org/en/fieldoffice/tehran · untourism.int (آخرین بررسی: دسامبر ۲۰۲۶).</p>';
	$out .= '</section>';

	return $out;
}

/**
 * Render the Seasonal Travel Demand section (grade B, transparent) wired to score.py.
 *
 * @since 2.50.18
 * @return string
 */
function sa_rankings_seasonal_html() {
	$data = sa_rankings_tourism_data();
	if ( empty( $data['seasonal_demand'] ) || ! is_array( $data['seasonal_demand'] ) ) {
		return '';
	}
	$sd        = $data['seasonal_demand'];
	$by_season = isset( $sd['by_season'] ) && is_array( $sd['by_season'] ) ? $sd['by_season'] : array();
	$overall   = isset( $sd['overall'] ) && is_array( $sd['overall'] ) ? $sd['overall'] : array();
	$sci_su    = isset( $sd['sci_summer_1404'] ) && is_array( $sd['sci_summer_1404'] ) ? $sd['sci_summer_1404'] : array();
	$sci_sp    = isset( $sd['sci_spring_1403'] ) && is_array( $sd['sci_spring_1403'] ) ? $sd['sci_spring_1403'] : array();
	$vfr_su    = (int) ( $sd['vfr_summer_1404_pct'] ?? 52 );
	$vfr_sp    = (int) ( $sd['vfr_spring_1403_pct'] ?? 59 );

	$out  = '<section id="sa-rank-seasonal" class="sa-rank sa-rank-p9 sa-rank-seasonal" aria-labelledby="sa-rank-seasonal-title">';
	$out .= '<header class="sa-rank__head">';
	$out .= '<div>';
	$out .= '<span class="sa-rank__kicker">شاخص ترکیبی تقاضای سفر · درجهٔ اطمینان B (شفاف و بازتولیدپذیر)</span>';
	$out .= '<h2 id="sa-rank-seasonal-title" class="sa-rank__title">تقاضای فصلی سفر در ایران (۱۴۰۴–۱۴۰۵)</h2>';
	$out .= '<p class="sa-rank__lead">برآورد ۳۸ شهرستان پرتقاضا از ترکیب گزارش‌های منتشرشدهٔ ستاد سفر (۴۰ شهر اول نوروز ۱۴۰۴)، علی‌بابا، جاباما، فلای‌تودی، مرکز آمار ایران و سیگنال جست‌وجو. چون این داده تنها ۳۸ شهرستان را پوشش می‌دهد (نه کل ۴۲۹ شهرستان)، در فهرست اصلی شاخص‌های ۱۰۰٪ کشوری مخلوط نشده است.</p>';
	$out .= '</div>';
	$out .= '<a class="sa-rank__csv" href="' . esc_url( rtrim( (string) home_url( '/' ), '/' ) . '/season/' ) . '">راهنمای فصل‌های سفر</a>';
	$out .= '</header>';

	$out .= '<div class="sa-p9-alert" role="note">';
	$out .= '<strong>توضیح مهم آماری:</strong> طبق طرح گردشگران ملی مرکز آمار ایران، <strong>بیش از نیمی از سفرهای داخلی با اقامت شبانه برای دیدار اقوام و آشنایان است</strong> (تابستان ۱۴۰۴: ' . esc_html( sa_rankings_number( $vfr_su ) ) . '٪ · بهار ۱۴۰۳: ' . esc_html( sa_rankings_number( $vfr_sp ) ) . '٪). همچنین سال ۱۴۰۴–۱۴۰۵ سال شوک (تنش منطقه‌ای و افت موقت جنوب) بوده و در ستون «روند» لحاظ شده است.';
	$out .= '</div>';

	$tabs = array(
		'spring'  => 'بهار',
		'summer'  => 'تابستان',
		'autumn'  => 'پاییز',
		'winter'  => 'زمستان',
		'overall' => 'جمع کل ۳۸ شهرستان',
		'sci'     => '۱۰ استان اول (مرکز آمار)',
	);

	$out .= '<div class="sa-p9-tabs" data-sa-tab-group="season">';
	$out .= '<div class="sa-p9-tablist" role="tablist" aria-label="فصل‌های سفر">';
	$first = true;
	foreach ( $tabs as $tkey => $tlabel ) {
		$out  .= '<button type="button" class="sa-p9-tab' . ( $first ? ' is-active' : '' ) . '" role="tab" id="sa-tab-s-' . esc_attr( $tkey ) . '" aria-selected="' . ( $first ? 'true' : 'false' ) . '" aria-controls="sa-panel-s-' . esc_attr( $tkey ) . '" data-sa-tab="' . esc_attr( $tkey ) . '">' . esc_html( $tlabel ) . '</button>';
		$first = false;
	}
	$out .= '</div>';

	$first = true;
	foreach ( array( 'spring', 'summer', 'autumn', 'winter' ) as $skey ) {
		$rows = isset( $by_season[ $skey ] ) && is_array( $by_season[ $skey ] ) ? $by_season[ $skey ] : array();
		$out .= '<div class="sa-p9-panel" role="tabpanel" id="sa-panel-s-' . esc_attr( $skey ) . '" aria-labelledby="sa-tab-s-' . esc_attr( $skey ) . '" data-sa-panel="' . esc_attr( $skey ) . '"' . ( $first ? '' : ' hidden="hidden"' ) . '>';
		$out .= '<div class="sa-p9-table-wrap"><table class="sa-p9-table sa-p9-table--dense">';
		$out .= '<thead><tr><th>رتبه</th><th>شهرستان</th><th>استان</th><th>امتیاز فصلی</th><th>تقاضای سنجیده (A)</th><th>جست‌وجو (B)</th><th>فصل اوج؟</th></tr></thead><tbody>';
		$n    = 0;
		foreach ( $rows as $r ) {
			if ( ! is_array( $r ) ) {
				continue;
			}
			++$n;
			$is_pk = ! empty( $r['peak'] );
			$out  .= '<tr>';
			$out  .= '<td>' . esc_html( sa_rankings_number( $n ) ) . '</td>';
			$out  .= '<td><a href="' . esc_url( sa_rankings_tourism_city_url( (string) ( $r['slug'] ?? '' ) ) ) . '"><strong>' . esc_html( (string) ( $r['name_fa'] ?? '' ) ) . '</strong></a></td>';
			$out  .= '<td><a href="' . esc_url( sa_rankings_tourism_province_url( (string) ( $r['province'] ?? '' ) ) ) . '">' . esc_html( (string) ( $r['province_fa'] ?? '' ) ) . '</a></td>';
			$out  .= '<td><strong>' . esc_html( sa_rankings_number( (float) ( $r['score'] ?? 0 ), 1 ) ) . '</strong></td>';
			$out  .= '<td>' . esc_html( sa_rankings_number( (float) ( $r['demand'] ?? 0 ), 1 ) ) . '</td>';
			$out  .= '<td>' . esc_html( sa_rankings_number( (int) ( $r['trends'] ?? 0 ) ) ) . '</td>';
			$out  .= '<td>' . ( $is_pk ? '<span class="sa-p9-pill">فصل اوج</span>' : '—' ) . '</td>';
			$out  .= '</tr>';
		}
		$out  .= '</tbody></table></div></div>';
		$first = false;
	}

	// Overall 38.
	$out .= '<div class="sa-p9-panel" role="tabpanel" id="sa-panel-s-overall" aria-labelledby="sa-tab-s-overall" data-sa-panel="overall" hidden="hidden">';
	$out .= '<div class="sa-p9-table-wrap"><table class="sa-p9-table sa-p9-table--dense">';
	$out .= '<thead><tr><th>رتبه</th><th>شهرستان</th><th>استان</th><th>تقاضا (A)</th><th>جست‌وجو (B)</th><th>روند (D)</th><th>امتیاز کل</th></tr></thead><tbody>';
	$n    = 0;
	foreach ( $overall as $r ) {
		if ( ! is_array( $r ) ) {
			continue;
		}
		++$n;
		$tr   = (int) ( $r['trend'] ?? 0 );
		$out .= '<tr>';
		$out .= '<td>' . esc_html( sa_rankings_number( $n ) ) . '</td>';
		$out .= '<td><a href="' . esc_url( sa_rankings_tourism_city_url( (string) ( $r['slug'] ?? '' ) ) ) . '"><strong>' . esc_html( (string) ( $r['name_fa'] ?? '' ) ) . '</strong></a></td>';
		$out .= '<td><a href="' . esc_url( sa_rankings_tourism_province_url( (string) ( $r['province'] ?? '' ) ) ) . '">' . esc_html( (string) ( $r['province_fa'] ?? '' ) ) . '</a></td>';
		$out .= '<td>' . esc_html( sa_rankings_number( (float) ( $r['demand'] ?? 0 ), 1 ) ) . '</td>';
		$out .= '<td>' . esc_html( sa_rankings_number( (int) ( $r['trends'] ?? 0 ) ) ) . '</td>';
		$out .= '<td>' . esc_html( ( $tr > 0 ? '+' : '' ) . sa_rankings_number( $tr ) ) . '</td>';
		$out .= '<td><strong>' . esc_html( sa_rankings_number( (float) ( $r['total'] ?? 0 ), 1 ) ) . '</strong></td>';
		$out .= '</tr>';
	}
	$out .= '</tbody></table></div></div>';

	// SCI Top-10 overnight provinces.
	$out .= '<div class="sa-p9-panel" role="tabpanel" id="sa-panel-s-sci" aria-labelledby="sa-tab-s-sci" data-sa-panel="sci" hidden="hidden">';
	$out .= '<div class="sa-p9-net-grid">';
	$out .= '<div class="sa-p9-net-card"><h3>۱۰ استان اول · تابستان ۱۴۰۴ (' . esc_html( sa_rankings_number( $vfr_su ) ) . '٪ دیدار اقوام)</h3><ol>';
	foreach ( $sci_su as $item ) {
		if ( is_array( $item ) ) {
			$out .= '<li><a href="' . esc_url( sa_rankings_tourism_province_url( (string) ( $item['slug'] ?? '' ) ) ) . '">' . esc_html( (string) ( $item['name_fa'] ?? '' ) ) . '</a></li>';
		}
	}
	$out .= '</ol></div>';
	$out .= '<div class="sa-p9-net-card"><h3>۱۰ استان اول · بهار ۱۴۰۳ (' . esc_html( sa_rankings_number( $vfr_sp ) ) . '٪ دیدار اقوام)</h3><ol>';
	foreach ( $sci_sp as $item ) {
		if ( is_array( $item ) ) {
			$out .= '<li><a href="' . esc_url( sa_rankings_tourism_province_url( (string) ( $item['slug'] ?? '' ) ) ) . '">' . esc_html( (string) ( $item['name_fa'] ?? '' ) ) . '</a></li>';
		}
	}
	$out .= '</ol></div>';
	$out .= '</div></div>';

	$out .= '</div>';
	// v2.52.2 (P1): no internal tooling names in public output.
	$out .= '<p class="sa-p9-source">امتیاز هر فصل بر پایهٔ تقاضای سفر، روند جست‌وجوی کاربران و شرایط اقلیمی مقصد تعیین می‌شود؛ برای فصل اوج هر مقصد ۸ امتیاز اضافه می‌شود. جزئیات روش امتیازدهی در صفحهٔ روش‌شناسی رتبه‌بندی آمده است.</p>';
	$out .= '</section>';

	return $out;
}

/**
 * Render the interactive destination finder ("کجا و کِی برویم؟") with full SSR fallback.
 *
 * Filtered GET parameters (`f_season`, `f_climate`, `f_band`, `f_honor`, `f_dist`, `f_sort`)
 * are listed in `sa_rankings_is_filtered_request()` so they emit `noindex, follow`.
 *
 * @since 2.50.18
 * @param string $base Clean `/rankings/` permalink.
 * @return string
 */
function sa_rankings_destination_finder_html( $base = '' ) {
	$data = sa_rankings_tourism_data();
	if ( empty( $data['finder_items'] ) || ! is_array( $data['finder_items'] ) ) {
		return '';
	}
	$base   = ( '' !== (string) $base ) ? (string) $base : sa_rankings_page_url();
	$items  = $data['finder_items'];
	$labels = sa_rankings_tourism_labels();

	$get     = ( isset( $_GET ) && is_array( $_GET ) ) ? $_GET : array(); // phpcs:ignore WordPress.Security.NonceVerification.Recommended
	$f_se    = isset( $get['f_season'] ) && is_scalar( $get['f_season'] ) ? sa_rankings_tourism_key( (string) wp_unslash( $get['f_season'] ) ) : '';
	$f_cl    = isset( $get['f_climate'] ) && is_scalar( $get['f_climate'] ) ? sa_rankings_tourism_key( (string) wp_unslash( $get['f_climate'] ) ) : '';
	$f_band  = isset( $get['f_band'] ) && is_scalar( $get['f_band'] ) ? sa_rankings_tourism_key( (string) wp_unslash( $get['f_band'] ) ) : '';
	$f_honor = isset( $get['f_honor'] ) && is_scalar( $get['f_honor'] ) ? sa_rankings_tourism_key( (string) wp_unslash( $get['f_honor'] ) ) : '';
	$f_dist  = isset( $get['f_dist'] ) && is_scalar( $get['f_dist'] ) ? (int) $get['f_dist'] : 0;
	$f_sort  = isset( $get['f_sort'] ) && is_scalar( $get['f_sort'] ) ? sa_rankings_tourism_key( (string) wp_unslash( $get['f_sort'] ) ) : 'seasonal';

	if ( ! isset( $labels['seasons'][ $f_se ] ) ) {
		$f_se = '';
	}
	if ( ! isset( $labels['climates'][ $f_cl ] ) ) {
		$f_cl = '';
	}
	if ( ! isset( $labels['bands'][ $f_band ] ) ) {
		$f_band = '';
	}
	if ( ! isset( $labels['honors'][ $f_honor ] ) ) {
		$f_honor = '';
	}
	if ( ! in_array( $f_dist, array( 0, 200, 500, 800 ), true ) ) {
		$f_dist = 0;
	}
	if ( ! in_array( $f_sort, array( 'seasonal', 'near', 'honors', 'pop_desc', 'pop_asc' ), true ) ) {
		$f_sort = 'seasonal';
	}

	// Filter server-side for the no-JS baseline and initial render.
	$matched = array();
	foreach ( $items as $it ) {
		if ( ! is_array( $it ) ) {
			continue;
		}
		if ( '' !== $f_se ) {
			$se_list = explode( ',', (string) ( $it['se'] ?? '' ) );
			if ( ! in_array( $f_se, $se_list, true ) ) {
				continue;
			}
		}
		if ( '' !== $f_cl && (string) ( $it['cl'] ?? '' ) !== $f_cl ) {
			continue;
		}
		if ( '' !== $f_band && (string) ( $it['b'] ?? '' ) !== $f_band ) {
			continue;
		}
		if ( '' !== $f_honor ) {
			$h_list = explode( ',', (string) ( $it['h'] ?? '' ) );
			if ( ! in_array( $f_honor, $h_list, true ) ) {
				continue;
			}
		}
		if ( $f_dist > 0 ) {
			if ( ! isset( $it['dt'] ) || ! is_numeric( $it['dt'] ) || (int) $it['dt'] > $f_dist ) {
				continue;
			}
		}
		$matched[] = $it;
	}

	if ( 'near' === $f_sort ) {
		usort(
			$matched,
			function ( $a, $b ) {
				$da = isset( $a['dt'] ) && is_numeric( $a['dt'] ) ? (int) $a['dt'] : 999999;
				$db = isset( $b['dt'] ) && is_numeric( $b['dt'] ) ? (int) $b['dt'] : 999999;
				return $da <=> $db;
			}
		);
	} elseif ( 'honors' === $f_sort ) {
		usort(
			$matched,
			function ( $a, $b ) {
				$ha = count( array_filter( explode( ',', (string) ( $a['h'] ?? '' ) ), function ( $t ) { return '' !== $t && 'br' !== $t; } ) );
				$hb = count( array_filter( explode( ',', (string) ( $b['h'] ?? '' ) ), function ( $t ) { return '' !== $t && 'br' !== $t; } ) );
				return $hb <=> $ha;
			}
		);
	} elseif ( 'pop_desc' === $f_sort ) {
		usort(
			$matched,
			function ( $a, $b ) {
				return (int) ( $b['pop'] ?? 0 ) <=> (int) ( $a['pop'] ?? 0 );
			}
		);
	} elseif ( 'pop_asc' === $f_sort ) {
		usort(
			$matched,
			function ( $a, $b ) {
				$pa = isset( $a['pop'] ) && is_numeric( $a['pop'] ) ? (int) $a['pop'] : 999999999;
				$pb = isset( $b['pop'] ) && is_numeric( $b['pop'] ) ? (int) $b['pop'] : 999999999;
				return $pa <=> $pb;
			}
		);
	}

	$total_matched = count( $matched );
	$initial       = array_slice( $matched, 0, 12 );
	$city_base     = rtrim( (string) home_url( '/' ), '/' ) . '/city/';
	$prov_base     = rtrim( (string) home_url( '/' ), '/' ) . '/province/';

	$out  = '<section id="sa-rank-finder" class="sa-rank sa-rank-p9 sa-rank-finder" aria-labelledby="sa-rank-finder-title" data-sa-finder data-city-base="' . esc_attr( $city_base ) . '" data-prov-base="' . esc_attr( $prov_base ) . '">';
	$out .= '<header class="sa-rank__head">';
	$out .= '<div>';
	$out .= '<span class="sa-rank__kicker">یابندهٔ تعاملی مقصد · ' . esc_html( sa_rankings_number( count( $items ) ) ) . ' شهرستان</span>';
	$out .= '<h2 id="sa-rank-finder-title" class="sa-rank__title">کجا و کِی برویم؟</h2>';
	$out .= '<p class="sa-rank__lead">شهرستان‌های ایران را هم‌زمان بر پایهٔ فصل، اقلیم، اندازهٔ جمعیتی، افتخارات جهانی (یونسکو و UN Tourism) و فاصلهٔ هوایی تا تهران فیلتر کنید.</p>';
	$out .= '</div>';
	$out .= '</header>';

	$out .= '<form class="sa-finder-form" method="get" action="' . esc_url( $base . '#sa-rank-finder' ) . '" data-sa-finder-form>';

	// Season.
	$out .= '<label class="sa-finder-field"><span>فصل سفر</span><select name="f_season" data-sa-f="se"><option value="">همهٔ فصل‌ها</option>';
	foreach ( $labels['seasons'] as $k => $v ) {
		$out .= '<option value="' . esc_attr( $k ) . '"' . ( $f_se === $k ? ' selected="selected"' : '' ) . '>' . esc_html( $v ) . '</option>';
	}
	$out .= '</select></label>';

	// Climate.
	$out .= '<label class="sa-finder-field"><span>اقلیم استان</span><select name="f_climate" data-sa-f="cl"><option value="">همهٔ اقلیم‌ها</option>';
	foreach ( $labels['climates'] as $k => $v ) {
		$out .= '<option value="' . esc_attr( $k ) . '"' . ( $f_cl === $k ? ' selected="selected"' : '' ) . '>' . esc_html( $v ) . '</option>';
	}
	$out .= '</select></label>';

	// Band.
	$out .= '<label class="sa-finder-field"><span>اندازهٔ شهرستان</span><select name="f_band" data-sa-f="b"><option value="">همهٔ اندازه‌ها</option>';
	foreach ( $labels['bands'] as $k => $v ) {
		$out .= '<option value="' . esc_attr( $k ) . '"' . ( $f_band === $k ? ' selected="selected"' : '' ) . '>' . esc_html( $v ) . '</option>';
	}
	$out .= '</select></label>';

	// Honor.
	$out .= '<label class="sa-finder-field"><span>افتخار جهانی</span><select name="f_honor" data-sa-f="h"><option value="">همهٔ شهرستان‌ها</option>';
	foreach ( $labels['honors'] as $k => $v ) {
		$out .= '<option value="' . esc_attr( $k ) . '"' . ( $f_honor === $k ? ' selected="selected"' : '' ) . '>' . esc_html( $v ) . '</option>';
	}
	$out .= '</select></label>';

	// Distance.
	$out .= '<label class="sa-finder-field"><span>فاصله تا تهران</span><select name="f_dist" data-sa-f="dt"><option value="0">بدون محدودیت</option>';
	foreach ( array( 200 => 'تا ۲۰۰ کیلومتر', 500 => 'تا ۵۰۰ کیلومتر', 800 => 'تا ۸۰۰ کیلومتر' ) as $dk => $dv ) {
		$out .= '<option value="' . esc_attr( (string) $dk ) . '"' . ( $f_dist === $dk ? ' selected="selected"' : '' ) . '>' . esc_html( $dv ) . '</option>';
	}
	$out .= '</select></label>';

	// Sort.
	$out .= '<label class="sa-finder-field"><span>مرتب‌سازی</span><select name="f_sort" data-sa-f="sort">';
	$sorts = array(
		'seasonal' => 'پیشنهاد فصلی و افتخار',
		'near'     => 'نزدیک‌ترین به تهران',
		'honors'   => 'بیشترین افتخار جهانی',
		'pop_desc' => 'پرجمعیت‌ترین',
		'pop_asc'  => 'خلوت‌ترین (کم‌جمعیت)',
	);
	foreach ( $sorts as $sk => $sv ) {
		$out .= '<option value="' . esc_attr( $sk ) . '"' . ( $f_sort === $sk ? ' selected="selected"' : '' ) . '>' . esc_html( $sv ) . '</option>';
	}
	$out .= '</select></label>';

	$out .= '<div class="sa-finder-actions">';
	$out .= '<button type="submit" class="sa-p9-btn">نمایش نتایج</button>';
	$out .= '<button type="button" class="sa-p9-btn sa-p9-btn--ghost" data-sa-finder-reset>پاک کردن</button>';
	$out .= '</div>';
	$out .= '</form>';

	$out .= '<p class="sa-finder-count" data-sa-finder-count aria-live="polite">نمایش <strong>' . esc_html( sa_rankings_number( count( $initial ) ) ) . '</strong> از <strong>' . esc_html( sa_rankings_number( $total_matched ) ) . '</strong> شهرستان منطبق</p>';

	$out .= '<div class="sa-finder-grid" data-sa-finder-grid>';
	if ( empty( $initial ) ) {
		$out .= '<p class="sa-finder-empty">شهرستانی با این ترکیب فیلتر پیدا نشد. یکی از محدودیت‌ها را بردارید.</p>';
	} else {
		foreach ( $initial as $it ) {
			$slug    = (string) ( $it['s'] ?? '' );
			$name    = (string) ( $it['n'] ?? '' );
			$pname   = (string) ( $it['pn'] ?? '' );
			$pslug   = (string) ( $it['p'] ?? '' );
			$cl_code = (string) ( $it['cl'] ?? '' );
			$cl_lbl  = isset( $labels['climates'][ $cl_code ] ) ? $labels['climates'][ $cl_code ] : '';
			$dt_val  = isset( $it['dt'] ) && is_numeric( $it['dt'] ) ? (int) $it['dt'] : null;
			$se_arr  = array_filter( explode( ',', (string) ( $it['se'] ?? '' ) ) );
			$se_lbls = array();
			foreach ( $se_arr as $sc ) {
				if ( isset( $labels['seasons'][ $sc ] ) ) {
					$se_lbls[] = $labels['seasons'][ $sc ];
				}
			}
			$h_arr = array_filter( explode( ',', (string) ( $it['h'] ?? '' ) ) );

			$out .= '<article class="sa-finder-card">';
			$out .= '<div class="sa-finder-card__top">';
			$out .= '<h3 class="sa-finder-card__title"><a href="' . esc_url( sa_rankings_tourism_city_url( $slug ) ) . '">' . esc_html( $name ) . '</a></h3>';
			$out .= '<a class="sa-finder-card__prov" href="' . esc_url( sa_rankings_tourism_province_url( $pslug ) ) . '">' . esc_html( $pname ) . '</a>';
			$out .= '</div>';
			$out .= '<div class="sa-finder-card__meta">';
			if ( '' !== $cl_lbl ) {
				$out .= '<span>' . esc_html( $cl_lbl ) . '</span>';
			}
			if ( null !== $dt_val ) {
				$dist_text = ( 0 === $dt_val ) ? 'پایتخت' : ( sa_rankings_number( $dt_val ) . ' کم تا تهران' );
				$out      .= '<span>' . esc_html( $dist_text ) . '</span>';
			}
			if ( ! empty( $se_lbls ) ) {
				$out .= '<span>' . esc_html( implode( '، ', $se_lbls ) ) . '</span>';
			}
			$out .= '</div>';
			if ( ! empty( $h_arr ) ) {
				$out .= '<div class="sa-finder-card__badges">';
				foreach ( $h_arr as $hc ) {
					if ( 'br' === $hc ) {
						continue;
					}
					if ( isset( $labels['honors'][ $hc ] ) ) {
						$out .= '<span class="sa-p9-pill">' . esc_html( $labels['honors'][ $hc ] ) . '</span>';
					}
				}
				$out .= '</div>';
			}
			$out .= '</article>';
		}
	}
	$out .= '</div>';

	if ( $total_matched > 12 ) {
		$out .= '<div class="sa-finder-more"><button type="button" class="sa-p9-btn sa-p9-btn--ghost" data-sa-finder-more>نمایش ۲۴ مقصد بیشتر</button></div>';
	} else {
		$out .= '<div class="sa-finder-more"><button type="button" class="sa-p9-btn sa-p9-btn--ghost" data-sa-finder-more hidden="hidden">نمایش ۲۴ مقصد بیشتر</button></div>';
	}

	$json_items = $items;
	if ( function_exists( 'sa_rankings_entity_url' ) && function_exists( 'get_posts' ) ) {
		foreach ( $json_items as $idx => $it ) {
			if ( ! is_array( $it ) || empty( $it['s'] ) ) {
				continue;
			}
			$s_raw    = (string) $it['s'];
			$default  = $city_base . $s_raw . '/';
			$resolved = (string) sa_rankings_entity_url( $s_raw, 'county' );
			if ( '' !== $resolved && $resolved !== $default ) {
				$json_items[ $idx ]['u'] = $resolved;
			}
		}
	}

	$json_flags = JSON_UNESCAPED_UNICODE | JSON_HEX_TAG | JSON_HEX_AMP;
	$json_body  = function_exists( 'wp_json_encode' ) ? wp_json_encode( $json_items, $json_flags ) : json_encode( $json_items, $json_flags );
	$out       .= '<script type="application/json" id="sa-finder-data">' . ( is_string( $json_body ) ? $json_body : '[]' ) . '</script>';
	// v2.52.2 (P1): plain-language source note, no internal file names.
	$out .= '<p class="sa-p9-source">فاصله‌ها بر پایهٔ فاصلهٔ مستقیم هوایی تا مرکز تهران است. فصل پیشنهادی هر شهرستان بر پایهٔ تقاضای سفر و شرایط اقلیمی تعیین شده است.</p>';
	$out .= '</section>';

	return $out;
}

/**
 * Load deterministic v2 Phase 12 quiz items from `data/rankings-quiz.php`.
 *
 * @since 2.50.20
 * @return array
 */
function sa_rankings_quiz_data() {
	static $cache = null;
	if ( is_array( $cache ) ) {
		return $cache;
	}
	$path = dirname( __DIR__ ) . '/data/rankings-quiz.php';
	if ( ! is_readable( $path ) ) {
		$cache = array();
		return $cache;
	}
	$loaded = require $path;
	$cache  = ( is_array( $loaded ) && ! empty( $loaded['items'] ) && is_array( $loaded['items'] ) ) ? $loaded : array();
	return $cache;
}

/**
 * Render the single-question interactive Iran-knowledge quiz widget on `/rankings/`.
 *
 * Ships the question of the day via SSR with a zero-JS `<details>` reveal fallback,
 * then progressively enhances with a 4-option client loop in `rankings.js`.
 *
 * @since 2.50.20
 * @return string
 */
function sa_rankings_quiz_html() {
	$data = sa_rankings_quiz_data();
	if ( empty( $data['items'] ) || ! is_array( $data['items'] ) ) {
		return '';
	}
	$items = array_values( $data['items'] );
	$total = count( $items );
	if ( $total < 1 ) {
		return '';
	}

	$start_idx = abs( (int) gmdate( 'z' ) ) % $total;
	$first     = $items[ $start_idx ];
	$ans_idx   = isset( $first['answer_idx'] ) ? (int) $first['answer_idx'] : 0;
	$opts      = ( isset( $first['options'] ) && is_array( $first['options'] ) ) ? array_values( $first['options'] ) : array();
	$ans_text  = isset( $opts[ $ans_idx ] ) ? (string) $opts[ $ans_idx ] : '';
	$total_fa  = sa_rankings_tourism_year( $total );
	$cat       = isset( $first['cat'] ) ? (string) $first['cat'] : 'ایران‌شناسی';
	$prompt    = isset( $first['prompt'] ) ? (string) $first['prompt'] : '';
	$explain   = isset( $first['explain'] ) ? (string) $first['explain'] : '';
	$source    = isset( $first['source'] ) ? (string) $first['source'] : '';
	$link      = isset( $first['link'] ) ? (string) $first['link'] : '/rankings/';

	$out  = '<section id="sa-rank-quiz" class="sa-rank sa-quiz" aria-labelledby="sa-rank-quiz-title" data-sa-quiz-start="' . esc_attr( (string) $start_idx ) . '">';
	$out .= '<div class="sa-quiz__head">';
	$out .= '<div>';
	$out .= '<span class="sa-rank__kicker">آزمونک کوتاه · ' . esc_html( $total_fa ) . ' سؤال رسمی و مستند</span>';
	$out .= '<h2 id="sa-rank-quiz-title" class="sa-rank__title">ایران را چقدر می‌شناسید؟</h2>';
	$out .= '<p class="sa-rank__lead">هر سؤال مستقیم از داده‌های رسمی همین سامانه (سرشماری ۱۳۹۵، جغرافیا و یونسکو ۲۰۲۶) و کارت‌های تأییدشده ساخته شده است.</p>';
	$out .= '</div>';
	$out .= '<div class="sa-quiz__meta" aria-live="polite">';
	$out .= '<span class="sa-quiz__progress" data-sa-quiz-progress>سؤال ۱ از ' . esc_html( $total_fa ) . '</span>';
	$out .= '<span class="sa-quiz__score" data-sa-quiz-score>امتیاز: ۰ از ' . esc_html( $total_fa ) . '</span>';
	$out .= '</div>';
	$out .= '</div>';

	$out .= '<div class="sa-quiz__card">';
	$out .= '<span class="sa-quiz__cat" data-sa-quiz-cat>' . esc_html( $cat ) . '</span>';
	$out .= '<p class="sa-quiz__prompt" data-sa-quiz-prompt>' . esc_html( $prompt ) . '</p>';
	$out .= '<div class="sa-quiz__options" role="group" aria-label="گزینه‌های پاسخ" data-sa-quiz-options>';
	foreach ( $opts as $opt_i => $opt_label ) {
		$out .= '<button type="button" class="sa-quiz__opt" data-sa-quiz-opt="' . esc_attr( (string) $opt_i ) . '">'
			. '<span class="sa-quiz__opt-num">' . esc_html( sa_rankings_tourism_year( $opt_i + 1 ) ) . '</span>'
			. '<span class="sa-quiz__opt-txt">' . esc_html( (string) $opt_label ) . '</span>'
			. '</button>';
	}
	$out .= '</div>';

	$out .= '<div class="sa-quiz__feedback" data-sa-quiz-feedback aria-live="polite" hidden>';
	$out .= '<p class="sa-quiz__verdict" data-sa-quiz-verdict></p>';
	$out .= '<p class="sa-quiz__explain" data-sa-quiz-explain></p>';
	$out .= '<p class="sa-quiz__source" data-sa-quiz-source></p>';
	// v2.55.11: quiz links into the official table are parametric
	// («?level=&indicator=&dir=…») → nofollow; the few clean /rankings/
	// items (no query string) stay followable, per the same order.
	// rankings.js re-applies this rule when it swaps the href per question.
	$quiz_rel = ( false !== strpos( (string) $link, '?' ) ) ? ' rel="nofollow"' : '';
	$out .= '<div class="sa-quiz__actions">';
	$out .= '<a class="sa-quiz__link" data-sa-quiz-link href="' . esc_url( $link ) . '"' . $quiz_rel . '>مشاهده در جدول رسمی</a>';
	$out .= '<button type="button" class="sa-quiz__next" data-sa-quiz-next>سؤال بعدی ←</button>';
	$out .= '</div>';
	$out .= '</div>';

	$out .= '<details class="sa-quiz__fallback">';
	$out .= '<summary>نمایش پاسخ و منبع (بدون جاوااسکریپت)</summary>';
	$out .= '<p><strong>پاسخ درست: ' . esc_html( $ans_text ) . '</strong> — ' . esc_html( $explain ) . '</p>';
	$out .= '<p class="sa-quiz__source">منبع: ' . esc_html( $source ) . '</p>';
	$out .= '<p><a href="' . esc_url( $link ) . '"' . $quiz_rel . '>مشاهده در جدول رسمی</a></p>';
	$out .= '</details>';
	$out .= '</div>';

	$payload    = array();
	foreach ( $items as $it ) {
		if ( ! is_array( $it ) ) {
			continue;
		}
		$payload[] = array(
			'id' => isset( $it['id'] ) ? (string) $it['id'] : '',
			'c'  => isset( $it['cat'] ) ? (string) $it['cat'] : '',
			'p'  => isset( $it['prompt'] ) ? (string) $it['prompt'] : '',
			'o'  => ( isset( $it['options'] ) && is_array( $it['options'] ) ) ? array_values( $it['options'] ) : array(),
			'a'  => isset( $it['answer_idx'] ) ? (int) $it['answer_idx'] : 0,
			'e'  => isset( $it['explain'] ) ? (string) $it['explain'] : '',
			's'  => isset( $it['source'] ) ? (string) $it['source'] : '',
			'u'  => isset( $it['link'] ) ? (string) $it['link'] : '/rankings/',
		);
	}
	$json_flags = JSON_UNESCAPED_UNICODE | JSON_HEX_TAG | JSON_HEX_AMP;
	$json_body  = function_exists( 'wp_json_encode' ) ? wp_json_encode( $payload, $json_flags ) : json_encode( $payload, $json_flags );
	$out       .= '<script type="application/json" id="sa-quiz-data">' . ( is_string( $json_body ) ? $json_body : '[]' ) . '</script>';
	$out       .= '</section>';

	return $out;
}

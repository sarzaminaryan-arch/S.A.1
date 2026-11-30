<?php
/**
 * Template Name: داشبورد جامع گردشگری ایران
 * Template Post Type: page
 *
 * داشبورد مستقل «سرزمین آریان» — بدون هیچ وابستگی به ظاهر سایت (هدر/فوتر سایت حذف
 * شده‌اند). پوستهٔ اختصاصی با دو تم روشن/تیره، کارت‌های گرادیانی پاستلی و عمق
 * سه‌بعدی (الهام از داشبوردهای مدرن HR)، ارقام فارسی و دادهٔ ملی.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

if ( ! function_exists( 'sa_dashboard_enabled' ) || ! sa_dashboard_enabled() ) {
	?>
<!doctype html>
<html lang="fa" dir="rtl" data-theme="dark">
<head>
	<meta charset="utf-8">
	<meta name="viewport" content="width=device-width, initial-scale=1">
	<meta name="theme-color" content="#0c1424">
	<title><?php echo esc_html( get_the_title() ? get_the_title() : 'داشبورد جامع گردشگری ایران' ); ?></title>
	<?php wp_head(); ?>
</head>
<body class="sa-dash-standalone">
	<main id="primary" class="site-main" dir="rtl" style="padding:3rem 1.5rem;font-family:'Yekan',Vazirmatn,Tahoma,sans-serif;background:#0c1424;color:#f4f0e4;min-height:100vh;min-height:100dvh" tabindex="-1">
		<p>داشبورد در حال حاضر غیرفعال است.</p>
	</main>
	<?php wp_footer(); ?>
</body>
</html>
	<?php
	return;
}

$sa_dash_data = sa_dashboard_dataset();
$sa_dash_json = wp_json_encode( $sa_dash_data, JSON_UNESCAPED_UNICODE | JSON_HEX_TAG | JSON_HEX_AMP );
$sa_dash_title = get_the_title() ? get_the_title() : 'داشبورد جامع گردشگری ایران';
?>
<!doctype html>
<html lang="fa" dir="rtl" data-theme="dark">
<head>
	<meta charset="utf-8">
	<meta name="viewport" content="width=device-width, initial-scale=1">
	<meta name="theme-color" content="#0c1424">
	<title><?php echo esc_html( $sa_dash_title ); ?> — سرزمین آریان</title>
	<meta name="description" content="نقشهٔ تعاملی دومرحله‌ای ایران: ۳۱ استان، ۴۸۳ شهرستان، جمعیت و مساحت رسمی ۱۳۹۵، جاذبه‌های شاخص و شناسنامهٔ کامل استان‌ها و شهرستان‌ها.">
	<script>
		( function () {
			try {
				var t = window.localStorage.getItem( 'sa-dash-theme' );
				if ( t === 'light' || t === 'dark' ) {
					document.documentElement.setAttribute( 'data-theme', t );
				}
			} catch ( e ) {}
		} )();
	</script>
	<?php wp_head(); ?>
</head>
<body class="sa-dash-standalone">
<div class="sa-app-viewport" id="sa-app-viewport">
<div class="sa-app" id="sa-app">

	<!-- ============ نوار بالا (برند + جست‌وجو + سوییچ تم) ============ -->
	<header class="sa-topbar">
		<a class="sa-brand" href="<?php echo esc_url( home_url( '/' ) ); ?>" aria-label="بازگشت به سرزمین آریان">
			<span class="sa-brand__mark" aria-hidden="true">
				<svg viewBox="0 0 48 48" fill="none" role="presentation"><rect width="48" height="48" rx="14" fill="url(#sa-brand-g)"/><path d="M24 9c-6.6 0-12 5.3-12 12 0 8.2 9.6 15.6 10.6 16.3a2 2 0 0 0 2.8 0C26.4 36.6 36 29.2 36 21c0-6.7-5.4-12-12-12Z" fill="#fff8ec" fill-opacity=".96"/><circle cx="24" cy="21" r="5.2" fill="url(#sa-brand-g2)"/><defs><linearGradient id="sa-brand-g" x1="4" y1="4" x2="44" y2="44"><stop stop-color="#ff8a5c"/><stop offset="1" stop-color="#e04e2f"/></linearGradient><linearGradient id="sa-brand-g2" x1="19" y1="16" x2="29" y2="26"><stop stop-color="#ffcf6b"/><stop offset="1" stop-color="#f59e0b"/></linearGradient></defs></svg>
			</span>
			<span class="sa-brand__txt">
				<strong>سرزمین آریان</strong>
				<small>داشبورد جامع گردشگری ایران</small>
			</span>
		</a>

		<div class="sa-topsearch" role="search">
			<svg class="sa-topsearch__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>
			<input type="search" id="sa-top-search" placeholder="جست‌وجو در جدول ۳۱ استان…" aria-label="جست‌وجو در جدول استان‌ها" autocomplete="off">
		</div>

		<div class="sa-topbar__actions">
			<span class="sa-livepill" title="دادهٔ رسمی ایران: سرشماری ۱۳۹۵ مرکز آمار ایران؛ مرزها از OpenStreetMap / ایران‌مپ‌کور"><span class="sa-livepill__dot" aria-hidden="true"></span>پایهٔ داده: سرشماری ۱۳۹۵</span>
			<button type="button" class="sa-theme-toggle" id="sa-theme-toggle" aria-pressed="true" aria-label="تغییر تم (تیره / روشن)">
				<svg class="sa-theme-toggle__moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/></svg>
				<svg class="sa-theme-toggle__sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2v2.4M12 19.6V22M2 12h2.4M19.6 12H22M4.9 4.9l1.7 1.7M17.4 17.4l1.7 1.7M4.9 19.1l1.7-1.7M17.4 6.6l1.7-1.7"/></svg>
			</button>
			<a class="sa-topbar__back" href="<?php echo esc_url( home_url( '/' ) ); ?>">بازگشت به سایت ←</a>
		</div>
	</header>

	<!-- ============ قهرمان + کارت تاریخ ============ -->
	<section class="sa-hero2">
		<div class="sa-hero2__main">
			<p class="sa-hero2__chip"><span class="sa-hero2__chip-dot" aria-hidden="true"></span>سامانهٔ ملی ژئوتوریسم سرزمین آریان</p>
			<h1 class="sa-hero2__title"><?php echo esc_html( $sa_dash_title ); ?></h1>
			<p class="sa-hero2__sub">سند تصویری ۳۱ استان و ۴۸۳ شهرستان ایران: مرزها، جمعیت، مساحت، تراکم، جاذبه‌ها و شناسنامهٔ کامل هر استان و شهرستان — با فیلترهای زنده و ارقام فارسی.</p>
			<nav class="sa-subnav" aria-label="بخش‌های داشبورد">
				<a href="#map" class="is-primary-pill">نقشه و شناسنامه</a>
				<a href="#kpis">شاخص‌های کلیدی</a>
				<a href="#charts">نمودارها</a>
				<a href="#table">جدول استان‌ها</a>
				<a href="#attractions">جاذبه‌های شاخص</a>
			</nav>
		</div>
		<aside class="sa-datecard" aria-label="تاریخ و ساعت">
			<span class="sa-datecard__week" id="sa-app-week">امروز</span>
			<strong class="sa-datecard__date" id="sa-app-date">—</strong>
			<span class="sa-datecard__clock" id="sa-app-clock" dir="ltr">--:--:--</span>
			<span class="sa-datecard__tz">به وقت تهران</span>
		</aside>
	</section>

	<div class="sa-dash__wrap">

		<!-- ==========================================================================
		     بخش ۱ (هستهٔ اصلی): نقشهٔ تعاملی ۲مرحله‌ای ایران و شهرستان‌ها + کادر شناسنامه
		     ========================================================================== -->
		<section id="map" class="sa-dash__sec sa-stage-sec" aria-label="نقشه تعاملی دومرحله‌ای ایران و شهرستان‌ها">
			<div class="sa-panel sa-panel--stage">
				<div class="sa-panel__head sa-panel__head--split">
					<div class="sa-stage-tabs" role="tablist" aria-label="مراحل نقشه تعاملی">
						<button type="button" class="sa-stage-tab is-active" id="sa-tab-stage-1" role="tab" aria-selected="true" aria-controls="sa-stage-1-panel">
							<span class="sa-stage-tab__num">۱</span>
							<span class="sa-stage-tab__title">نقشهٔ ایران با تقسیمات استانی</span>
						</button>
						<button type="button" class="sa-stage-tab" id="sa-tab-stage-2" role="tab" aria-selected="false" aria-controls="sa-stage-2-panel">
							<span class="sa-stage-tab__num">۲</span>
							<span class="sa-stage-tab__title" id="sa-tab-stage-2-label">نقشهٔ شهرستان‌های استان (انتخاب استان)</span>
						</button>
					</div>
					<div class="sa-stage-tools">
						<div class="sa-field sa-field--cyber">
							<label for="sa-cyber-prov-jump"><span>پرش سریع</span></label>
							<select id="sa-cyber-prov-jump">
								<option value="">— انتخاب از میان ۳۱ استان —</option>
							</select>
						</div>
						<div class="sa-field sa-field--cyber" id="sa-map-metric-wrap">
							<label for="sa-map-metric"><span>طیف رنگی نقشه</span></label>
							<select id="sa-map-metric">
								<option value="population" selected>جمعیت</option>
								<option value="density">تراکم جمعیت</option>
								<option value="area">مساحت (کیلومتر مربع)</option>
								<option value="counties">تعداد شهرستان‌ها</option>
							</select>
						</div>
					</div>
				</div>

				<!-- ===== مرحلهٔ ۱: نقشهٔ استان‌ها + شناسنامهٔ استان ===== -->
				<div id="sa-stage-1-panel" class="sa-stage-panel is-active" role="tabpanel" aria-labelledby="sa-tab-stage-1">
					<div class="sa-stage-hint">
						<span class="sa-stage-hint__badge">مرحلهٔ ۱</span>
						<span>روی هر استان در نقشه لمس یا کلیک کنید تا <strong>شناسنامهٔ استان</strong> در کادر زیر نمایش داده شود. با دکمهٔ <strong>«ورود به نقشهٔ شهرستان‌ها»</strong> وارد مرحلهٔ ۲ می‌شوید.</span>
					</div>

					<div class="sa-mapgrid sa-mapgrid--stage1">
						<div class="sa-mapbox" id="sa-mapbox">
							<div class="sa-sk sa-sk--tall"></div>
						</div>
						<aside class="sa-mapinfo sa-quickpanel" id="sa-mapinfo" aria-live="polite"></aside>
					</div>

					<div class="sa-id-frame" id="sa-province-id-frame" aria-live="polite"></div>
				</div>

				<!-- ===== مرحلهٔ ۲: نقشهٔ شهرستان‌ها + شناسنامهٔ شهرستان ===== -->
				<div id="sa-stage-2-panel" class="sa-stage-panel" role="tabpanel" aria-labelledby="sa-tab-stage-2" hidden>
					<div class="sa-stage2-bar">
						<div class="sa-stage2-bar__title">
							<span class="sa-stage2-bar__code" id="sa-stage2-code">شهرستان‌های استان</span>
							<h3 class="sa-stage2-bar__h3" id="sa-stage2-heading">نقشهٔ شهرستان‌های استان</h3>
						</div>
						<div class="sa-stage2-bar__actions">
							<div class="sa-zoom-group" aria-label="بزرگ‌نمایی نقشه شهرستان‌ها">
								<button type="button" class="sa-zoom-btn" id="sa-county-zoom-in" title="بزرگ‌نمایی">+ بزرگ‌نمایی</button>
								<button type="button" class="sa-zoom-btn" id="sa-county-zoom-out" title="کوچک‌نمایی">− کوچک‌نمایی</button>
								<button type="button" class="sa-zoom-btn" id="sa-county-zoom-reset" title="بازنشانی نما">۱:۱</button>
							</div>
							<button type="button" class="sa-back-btn" id="sa-back-to-iran"><span>→ بازگشت به نقشهٔ کل ایران</span></button>
						</div>
					</div>

					<div class="sa-stage-hint sa-stage-hint--county">
						<span class="sa-stage-hint__badge">مرحلهٔ ۲</span>
						<span>برچسب شهرستان‌ها روی نقشه به انگلیسی است. با لمس هر شهرستان (روی نقشه یا نوار زیر آن)، <strong>شناسنامهٔ شهرستان</strong> در کادر پایین باز می‌شود.</span>
					</div>

					<div class="sa-county-mapwrap">
						<div class="sa-mapbox sa-mapbox--county" id="sa-county-mapbox"></div>
						<div class="sa-county-strip" id="sa-county-strip" aria-label="فهرست شهرستان‌های استان"></div>
					</div>

					<div class="sa-id-frame sa-id-frame--county" id="sa-county-id-frame" aria-live="polite"></div>
				</div>
			</div>
		</section>

		<!-- ============ فیلترهای سراسری ============ -->
		<section class="sa-filters" aria-label="فیلترهای سراسری">
			<div class="sa-filters__head">
				<h2 class="sa-dash__h2 sa-dash__h2--inline"><span>فیلتر و نمودارها</span></h2>
				<p class="sa-dash__scope" id="sa-dash-scope" aria-live="polite"></p>
			</div>
			<div class="sa-filters__row">
				<div class="sa-field">
					<label for="sa-f-province">استان</label>
					<select id="sa-f-province">
						<option value="all">همهٔ استان‌ها (۳۱)</option>
					</select>
				</div>
				<div class="sa-field">
					<label for="sa-f-pop-min">جمعیت — از <output id="sa-f-pop-min-out" for="sa-f-pop-min">۰</output></label>
					<input type="range" id="sa-f-pop-min" min="0" max="13500000" step="25000" value="0">
				</div>
				<div class="sa-field">
					<label for="sa-f-pop-max">تا <output id="sa-f-pop-max-out" for="sa-f-pop-max">۱۳٬۵۰۰٬۰۰۰</output> نفر</label>
					<input type="range" id="sa-f-pop-max" min="0" max="13500000" step="25000" value="13500000">
				</div>
				<div class="sa-field">
					<label for="sa-f-area-min">مساحت — از <output id="sa-f-area-min-out" for="sa-f-area-min">۰</output></label>
					<input type="range" id="sa-f-area-min" min="0" max="185000" step="1000" value="0">
				</div>
				<div class="sa-field">
					<label for="sa-f-area-max">تا <output id="sa-f-area-max-out" for="sa-f-area-max">۱۸۵٬۰۰۰</output> km²</label>
					<input type="range" id="sa-f-area-max" min="0" max="185000" step="1000" value="185000">
				</div>
				<div class="sa-field sa-field--check">
					<label for="sa-f-border">
						<input type="checkbox" id="sa-f-border">
						فقط استان‌های مرزنشین
					</label>
				</div>
				<div class="sa-field sa-field--btn">
					<button type="button" class="sa-btn sa-btn--ghost" id="sa-f-reset">بازنشانی</button>
				</div>
			</div>
			<p class="sa-filters__note">فیلترها روی شاخص‌های کلیدی، نمودارها، جدول ماتریسی، نقشه و جاذبه‌ها به‌صورت هم‌زمان اعمال می‌شوند.</p>
		</section>

		<!-- ============ شاخص‌های کلیدی (کارت‌های گرادیانی) ============ -->
		<section id="kpis" class="sa-dash__sec" aria-label="شاخص‌های کلیدی">
			<div class="sa-sec-head">
				<h2 class="sa-dash__h2">شاخص‌های کلیدی ملی و استانی</h2>
				<p class="sa-sec-head__hint">هر کارت، سهم فیلتر جاری از کل کشور را نشان می‌دهد.</p>
			</div>
			<div class="sa-kpis" id="sa-kpis">
				<article class="sa-kpi sa-sk" aria-hidden="true"></article>
				<article class="sa-kpi sa-sk" aria-hidden="true"></article>
				<article class="sa-kpi sa-sk" aria-hidden="true"></article>
				<article class="sa-kpi sa-sk" aria-hidden="true"></article>
				<article class="sa-kpi sa-sk" aria-hidden="true"></article>
			</div>
			<p class="sa-dash__fineprint" id="sa-kpi-note"></p>
		</section>

		<!-- ============ نمودارها ============ -->
		<section id="charts" class="sa-dash__sec" aria-label="نمودارها و ستون‌ها">
			<div class="sa-sec-head">
				<h2 class="sa-dash__h2">نمودارها و ستون‌های تحلیلی استان‌ها</h2>
			</div>
			<div class="sa-charts">
				<section class="sa-panel sa-panel--wide" aria-label="مقایسه جمعیت استان‌ها">
					<div class="sa-panel__head">
						<h3>ستون مقایسه‌ای جمعیت ۳۱ استان <small>(نزولی، نفر — با کلیک روی هر استان، شناسنامهٔ آن باز می‌شود)</small></h3>
					</div>
					<div class="sa-chart" id="chart-pop"><div class="sa-sk sa-sk--tall"></div></div>
				</section>
				<section class="sa-panel" aria-label="سهم مساحت پنج استان بزرگ">
					<div class="sa-panel__head">
						<h3>سهم مساحت؛ ۵ استان پهناور و سایر <small>(کیلومتر مربع)</small></h3>
					</div>
					<div class="sa-chart" id="chart-area-donut"><div class="sa-sk sa-sk--tall"></div></div>
				</section>
				<section class="sa-panel" aria-label="شمار شهرستان‌ها به تفکیک استان">
					<div class="sa-panel__head">
						<h3>ستون شمار شهرستان‌ها به تفکیک استان <small>(از ۴۸۳ شهرستان کشور)</small></h3>
					</div>
					<div class="sa-chart" id="chart-counties"><div class="sa-sk sa-sk--tall"></div></div>
				</section>
				<section class="sa-panel" aria-label="استان‌های مرزنشین و کشورهای همسایه">
					<div class="sa-panel__head">
						<h3>مرزهای زمینی و کشورهای همسایه <small>(۱۶ استان مرزی)</small></h3>
					</div>
					<div class="sa-chart" id="chart-borders"><div class="sa-sk sa-sk--tall"></div></div>
				</section>
				<section class="sa-panel" aria-label="پراکندگی مساحت در برابر جمعیت">
					<div class="sa-panel__head">
						<h3>ماتریس پراکندگی: مساحت × جمعیت <small>(رنگ = تراکم)</small></h3>
					</div>
					<div class="sa-chart" id="chart-scatter"><div class="sa-sk sa-sk--tall"></div></div>
				</section>
				<section class="sa-panel" aria-label="تراکم جمعیت استان‌ها">
					<div class="sa-panel__head">
						<h3>ستون تراکم نسبی جمعیت استان‌ها <small>(نفر بر کیلومتر مربع)</small></h3>
					</div>
					<div class="sa-chart" id="chart-density"><div class="sa-sk sa-sk--tall"></div></div>
				</section>
			</div>
		</section>

		<!-- ============ جدول ماتریسی استان‌ها ============ -->
		<section id="table" class="sa-dash__sec" aria-label="جدول استان‌ها">
			<div class="sa-sec-head">
				<h2 class="sa-dash__h2">جدول ماتریسی ۳۱ استان ایران</h2>
			</div>
			<div class="sa-table-tools">
				<div class="sa-field sa-field--grow">
					<label class="sa-visually-hidden" for="sa-t-search">جست‌وجو در جدول</label>
					<input type="search" id="sa-t-search" placeholder="جست‌وجو: نام استان، مرکز یا همسایگان…" autocomplete="off">
				</div>
				<label class="sa-check-inline" for="sa-t-border">
					<input type="checkbox" id="sa-t-border">
					فقط مرزنشین
				</label>
				<button type="button" class="sa-btn sa-btn--gold" id="sa-t-csv">خروجی CSV</button>
				<p class="sa-table-tools__hint" id="sa-t-hint">با کلیک روی هر ردیف استان، نقشه و شناسنامهٔ آن استان در بالای صفحه فعال می‌شود.</p>
			</div>
			<div class="sa-table-wrap" id="sa-table-wrap" tabindex="0" role="region" aria-label="جدول دادهٔ استان‌ها">
				<table class="sa-table" id="sa-table">
					<thead>
						<tr>
							<th scope="col"><button type="button" class="sa-sort" data-key="rank">#</button></th>
							<th scope="col"><button type="button" class="sa-sort" data-key="name">نام استان</button></th>
							<th scope="col"><button type="button" class="sa-sort" data-key="capital">مرکز</button></th>
							<th scope="col"><button type="button" class="sa-sort is-desc" data-key="population">جمعیت</button></th>
							<th scope="col"><button type="button" class="sa-sort" data-key="area">مساحت (km²)</button></th>
							<th scope="col"><button type="button" class="sa-sort" data-key="density">تراکم</button></th>
							<th scope="col"><button type="button" class="sa-sort" data-key="counties">شهرستان‌ها</button></th>
							<th scope="col"><button type="button" class="sa-sort" data-key="border">مرز بین‌المللی</button></th>
							<th scope="col">عملیات نقشه</th>
							<th scope="col"><button type="button" class="sa-sort" data-key="attractions">جاذبه‌ها</button></th>
						</tr>
					</thead>
					<tbody id="sa-tbody"><tr><td colspan="10"><div class="sa-sk sa-sk--tall"></div></td></tr></tbody>
				</table>
			</div>
			<nav class="sa-pager" id="sa-pager" aria-label="صفحه‌بندی جدول"></nav>
		</section>

		<!-- ============ جاذبه‌ها ============ -->
		<section id="attractions" class="sa-dash__sec" aria-label="جاذبه‌های گردشگری">
			<div class="sa-sec-head">
				<h2 class="sa-dash__h2">جاذبه‌های شاخص گردشگری</h2>
			</div>
			<div class="sa-attr-coverage" id="sa-attr-coverage" dir="auto"><div class="sa-sk sa-sk--line"></div></div>
			<div class="sa-table-tools">
				<div class="sa-field">
					<label for="sa-a-cat">دسته</label>
					<select id="sa-a-cat">
						<option value="all">همهٔ دسته‌ها</option>
						<option value="historical">تاریخی و معماری</option>
						<option value="natural">طبیعی</option>
						<option value="religious">مذهبی و زیارتی</option>
						<option value="cultural">فرهنگی و موزه‌ای</option>
					</select>
				</div>
				<div class="sa-field">
					<label for="sa-a-article">وضعیت مقاله</label>
					<select id="sa-a-article">
						<option value="all">همهٔ جاذبه‌ها</option>
						<option value="ready">✓ دارای مقالهٔ کامل</option>
						<option value="missing">بدون مقاله (در نوبت نوشتن)</option>
					</select>
				</div>
				<div class="sa-field">
					<label for="sa-a-sort">مرتب‌سازی</label>
					<select id="sa-a-sort">
						<option value="name">نام (الفبا)</option>
						<option value="province">استان</option>
						<option value="county">شهرستان</option>
						<option value="cat">دسته</option>
					</select>
				</div>
				<p class="sa-table-tools__hint">فهرست جاذبه‌های شاخص به تفکیک استان و شهرستان؛ تیک سبز یعنی مقالهٔ کامل آن جاذبه آماده است.</p>
			</div>
			<div class="sa-attr-grid" id="sa-attr-grid"><div class="sa-sk sa-sk--tall"></div></div>
		</section>

		<!-- ============ منابع و شفاف‌سازی داده ============ -->
		<section class="sa-dash__sources" aria-label="منابع داده">
			<div class="sa-sec-head">
				<h2 class="sa-dash__h2">منابع رسمی و مشخصات فنی نقشه</h2>
			</div>
			<ul>
				<li><strong>جمعیت و خانوار:</strong> مرکز آمار ایران (سرشماری عمومی نفوس و مسکن ۱۳۹۵) و شناسنامه‌های رسمی استانی.</li>
				<li><strong>تقسیمات سیاسی (شهرستان، بخش، شهر، دهستان و آبادی):</strong> فهرست رسمی ۴۸۳ شهرستان کشور و سالنامهٔ آماری استان‌ها.</li>
				<li><strong>مرزهای نقشهٔ ۳۱ استان و ۴۷۸ شهرستان + جزایر:</strong> © مشارکت‌کنندگان OpenStreetMap (پروانهٔ ODbL) از پروژهٔ ایران‌مپ‌کور (پروانهٔ MIT) با تصویر مخروطی هم‌تراز لامبرت (LCC).</li>
			</ul>
		</section>

		<noscript><p class="sa-dash__noscript">برای نمایش نقشهٔ تعاملی دومرحله‌ای، شناسنامهٔ استان‌ها و شهرستان‌ها و نمودارها، جاوااسکریپت مرورگر را فعال کنید.</p></noscript>
		<div class="sa-tooltip" id="sa-tooltip" role="tooltip" hidden></div>
		<footer class="sa-appfoot">
			<span>سرزمین آریان — داشبورد مستقل گردشگری ایران</span>
			<a href="<?php echo esc_url( home_url( '/' ) ); ?>">بازگشت به سایت ←</a>
		</footer>
	</div>
</div>
</div>
<script type="application/json" id="sa-dash-data"><?php echo $sa_dash_json; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- wp_json_encode ?></script>
<?php wp_footer(); ?>
</body>
</html>

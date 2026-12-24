<?php
/**
 * Analytics — Google Analytics 4, direct gtag.js tag (روش الف).
 *
 * v2.55.1 (دستور مالک، ۲۴ دسامبر ۲۰۲۶): کد مستقیم gtag.js با شناسهٔ سنجش
 * G-VVY5879ZFG (پراپرتی ۵۷۰۲۰۲۰۱۴ / وب‌استریم ۱۶۵۵۹۷۹۱۳۴۶)، دقیقاً یک‌بار در
 * <head> همهٔ صفحات سایت. روش ب (GTM head + noscript) عمداً نصب نمی‌شود تا
 * هم‌زمان دو مسیر سنجش فعال نباشد و داده‌ها دو بار شمرده نشوند (بند ۲ دستور
 * مالک). کانتینر تداخلی که در دستور مالک صریحاً ممنوع شده است و کدهای سنجش
 * قدیمیِ پراپرتی قبلی هرگز نباید در هیچ لایهٔ سایت نصب شوند — فهرست دقیقِ
 * شناسه‌های ممنوع در tests/test-analytics.php و حافظهٔ نشست نگه داشته می‌شود و
 * عمداً در سورس قالب نوشته نمی‌شود.
 *
 * کدهای سنجش قدیمی که افزونه‌ها تزریق می‌کنند (از جمله GA4 قدیمی Site Kit و
 * کدهای پراپرتی قدیمی «سرزمین آریایی‌ها») از سمت تنظیمات همان افزونه در
 * پیشخوان غیرفعال می‌شوند — اقدام دستی مالک است؛ سورس قالب هیچ کد سنجش
 * قدیمی‌ای ندارد و این فایل دقیقاً یک تگ سنجش چاپ می‌کند.
 *
 * @package Sarzaminaryan_Child
 * @since   2.55.1
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * GA4 measurement ID — single source for the direct gtag.js tag.
 *
 * @return string
 */
function sa_analytics_measurement_id() {
	return apply_filters( 'sa_analytics_measurement_id', 'G-VVY5879ZFG' );
}

/**
 * Whether the GA4 tag should print at all (escape hatch for staging/tests).
 *
 * @return bool
 */
function sa_analytics_enabled() {
	return (bool) apply_filters( 'sa_analytics_enabled', true );
}

/**
 * Print the GA4 gtag.js snippet once, in the <head> of every front-end page.
 *
 * Logged-in users are deliberately NOT excluded: the owner verifies the
 * installation with their own visit in the GA4 Realtime panel, and excluding
 * admins would hide exactly that visit.
 *
 * @return void
 */
function sa_analytics_head() {
	static $sa_printed = false;

	if ( $sa_printed || ! sa_analytics_enabled() ) {
		return;
	}

	$sa_id = sa_analytics_measurement_id();
	if ( ! $sa_id || ! preg_match( '/^G-[A-Z0-9]{6,12}$/', $sa_id ) ) {
		return;
	}

	$sa_printed = true;

	echo "\n<!-- Google tag (gtag.js) - GA4 Sarzaminaryan.ir -->\n";
	echo '<script async src="https://www.googletagmanager.com/gtag/js?id=' . esc_attr( $sa_id ) . '"></script>' . "\n";
	echo "<script>\n";
	echo "  window.dataLayer = window.dataLayer || [];\n";
	echo "  function gtag(){dataLayer.push(arguments);}\n";
	echo "  gtag('js', new Date());\n";
	echo "  gtag('config', '" . esc_js( $sa_id ) . "');\n";
	echo "</script>\n";
	echo "<!-- End Google tag -->\n";
}
add_action( 'wp_head', 'sa_analytics_head', 5 );

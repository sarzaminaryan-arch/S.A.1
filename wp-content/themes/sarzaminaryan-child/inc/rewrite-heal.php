<?php
/**
 * خودترمیمیِ قاعده‌های بازنویسی (rewrite) — نگهبانِ مسیرهای زیبا.
 *
 * چرا لازم شد (۱۴۰۵/۰۹/۰۷): پس از تغییر دامنه در پنل میزبان، ستون‌های
 * `siteurl` و `home` درست بودند و متغیرهای مسیر (`query_var`) هم کار
 * می‌کردند، اما مسیرهای زیبای نوع‌های محتوای اختصاصی ۴۰۴ می‌دادند:
 *
 *   /?province=tehran            → ۲۰۰، عنوان «استان تهران؛ راهنمای ۱۶ شهرستان»
 *   /?p=2246                     → ۳۰۱ به /attraction/bisheh-waterfall-dorud/
 *   /wp-sitemap-posts-province-1.xml → ۲۰۰ (پس از بازسازی)
 *   /province/tehran/            → ۴۰۴
 *
 * یعنی داده، نوع‌محتوا و قالب سالم بودند و فقط `rewrite_rules` ذخیره‌شده
 * قاعده‌های نوع‌های اختصاصی را نداشت. تا امروز رفعش دستی بود
 * (تنظیمات → پیوندهای یکتا → ذخیره) و همین باعث شد این بار فراموش شود و
 * همهٔ صفحات استان/شهرستان/جاذبه ۴۰۴ بدهند.
 *
 * این فایل همان کار را خودکار و امن انجام می‌دهد: وجودِ واقعیِ قاعدهٔ هر
 * نوع محتوای عمومی را در قاعده‌های ذخیره‌شده می‌سنجد و فقط اگر نبود، یک بار
 * بازسازی می‌کند. در هر درخواست بازسازی نمی‌شود، پس هزینهٔ کارایی ندارد.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * نوع‌های محتوایی که باید قاعدهٔ آرشیو و تک‌نوشته داشته باشند.
 *
 * عمداً از `get_post_types()` خوانده می‌شود، نه از فهرست دستی: اگر روزی نوع
 * تازه‌ای اضافه شود یا موجودیتی غیرفعال شود، همین‌جا خودکار درست می‌شود.
 *
 * @return array<string,string> نگاشتِ نوع => نامک پایه.
 */
function sa_rewrite_expected_bases() {
	$bases = array();

	foreach ( (array) get_post_types( array(), 'objects' ) as $type => $object ) {
		if ( empty( $object->public ) || empty( $object->rewrite ) ) {
			continue;
		}
		if ( empty( $object->has_archive ) && ! $object->rewrite ) {
			continue;
		}

		$slug = $object->rewrite;
		if ( is_array( $slug ) ) {
			$slug = isset( $slug['slug'] ) ? $slug['slug'] : $type;
		}
		if ( ! is_string( $slug ) || '' === $slug ) {
			continue;
		}

		$bases[ $type ] = trim( $slug, '/' );
	}

	return $bases;
}

/**
 * اثر انگشت وضعیت فعلی: اگر این عوض شود، قاعده‌های ذخیره‌شده کهنه‌اند.
 *
 * @param array<string,string>|null $bases نامک‌های پایه (برای آزمون‌پذیری).
 * @return string
 */
function sa_rewrite_fingerprint( $bases = null ) {
	if ( null === $bases ) {
		$bases = sa_rewrite_expected_bases();
	}
	ksort( $bases );

	return md5(
		implode(
			'|',
			array(
				SA_CHILD_VERSION,
				(string) get_option( 'permalink_structure' ),
				implode( ',', array_keys( $bases ) ),
				implode( ',', array_values( $bases ) ),
			)
		)
	);
}

/**
 * آیا قاعده‌های ذخیره‌شده با وضعیت فعلی هم‌خوان‌اند؟
 *
 * @param array<string,string>|null $bases نامک‌های پایه (برای آزمون‌پذیری).
 * @return bool
 */
function sa_rewrite_rules_stale( $bases = null ) {
	if ( null === $bases ) {
		$bases = sa_rewrite_expected_bases();
	}

	$rules = get_option( 'rewrite_rules' );

	// خالی‌بودن یعنی وردپرس هنوز نساخته؛ بازسازی لازم است.
	if ( ! is_array( $rules ) || ! $rules ) {
		return true;
	}

	if ( get_option( 'sa_rewrite_fingerprint' ) !== sa_rewrite_fingerprint( $bases ) ) {
		return true;
	}

	// کمربند ایمنی: قاعدهٔ آرشیو هر نوع عمومی باید واقعاً در قاعده‌ها باشد.
	// وردپرس کلیدها را بدون «^» ذخیره می‌کند و خودش در زمان تطبیق می‌گذارد.
	$patterns = array();
	foreach ( array_keys( $rules ) as $pattern ) {
		$patterns[ ltrim( (string) $pattern, '^' ) ] = true;
	}

	foreach ( $bases as $type => $base ) {
		$archive = $base . '/?$';
		if ( ! isset( $patterns[ $archive ] ) ) {
			return true;
		}

		// قاعدهٔ تک‌نوشته: الگویی که با نامک شروع شود و نوع را ست کند.
		$has_single = false;
		foreach ( $patterns as $pattern => $unused ) {
			unset( $unused );
			if ( 0 !== strpos( $pattern, $base . '/' ) ) {
				continue;
			}
			$value = isset( $rules[ $pattern ] ) ? $rules[ $pattern ] : '';
			if ( is_string( $value ) && false !== strpos( $value, $type . '=' ) ) {
				$has_single = true;
				break;
			}
		}

		if ( ! $has_single ) {
			return true;
		}
	}

	return false;
}

/**
 * اگر بازسازی قاعده‌ها مشکل را حل نکند، هر درخواست دوباره بازسازی می‌کند و
 * صفحه را کند می‌کند. این تابع ترمیم را یک ساعت خاموش نگه می‌دارد.
 *
 * @return bool
 */
function sa_rewrite_heal_suppressed() {
	return (bool) get_transient( 'sa_rewrite_heal_blocked' );
}

/**
 * خاموش‌کردنِ موقت ترمیم (پس از تلاش ناموفق).
 *
 * @return void
 */
function sa_rewrite_heal_suppress() {
	$ttl = defined( 'HOUR_IN_SECONDS' ) ? HOUR_IN_SECONDS : 3600;
	set_transient( 'sa_rewrite_heal_blocked', time(), $ttl );
}

/**
 * اگر قاعده‌ها کهنه‌اند، یک بار بازسازی کن و اثر انگشت را ثبت کن.
 *
 * عمداً روی `init` با اولویت بالا (پس از ثبت نوع‌های محتوا) اجرا می‌شود،
 * چون بازسازی پیش از ثبت نوع‌ها قاعده‌های آن‌ها را نمی‌سازد.
 *
 * @return void
 */
function sa_heal_rewrite_rules() {
	// در حین نصب/فعال‌سازی خودکار دخالت نکن.
	if ( function_exists( 'wp_installing' ) && wp_installing() ) {
		return;
	}

	if ( sa_rewrite_heal_suppressed() ) {
		return;
	}

	$bases = sa_rewrite_expected_bases();
	if ( ! $bases ) {
		return;
	}

	if ( ! sa_rewrite_rules_stale( $bases ) ) {
		return;
	}

	flush_rewrite_rules( false );
	update_option( 'sa_rewrite_fingerprint', sa_rewrite_fingerprint( $bases ), false );

	// اگر پس از بازسازی هم قاعده‌ها کهنه‌اند، احتمالاً افزونه‌ای قاعده‌ها را
	// عوض می‌کند یا نوع محتوا در دسترس نیست؛ دیگر در هر درخواست تلاش نکن.
	if ( sa_rewrite_rules_stale( $bases ) ) {
		sa_rewrite_heal_suppress();
		return;
	}

	// کش صفحه‌های LiteSpeed ممکن است نسخهٔ ۴۰۴ را نگه داشته باشد.
	do_action( 'litespeed_purge_all', 'sarzaminaryan-child rewrite-heal' );
}
add_action( 'init', 'sa_heal_rewrite_rules', 999 );

/**
 * ثبت اثر انگشت هنگام ذخیرهٔ دستی «تنظیمات → پیوندهای یکتا» تا درخواست
 * بعدی دوباره بازسازی نکند.
 *
 * @return void
 */
function sa_rewrite_remember_fingerprint() {
	update_option( 'sa_rewrite_fingerprint', sa_rewrite_fingerprint(), false );
}
add_action( 'update_option_permalink_structure', 'sa_rewrite_remember_fingerprint' );

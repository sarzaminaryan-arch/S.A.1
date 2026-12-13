<?php
/**
 * نمایش تصاویر — کلید سراسریِ «تصویر شاخص» و جای‌گزینِ تصویرهای گمشده (v2.15.0).
 *
 * پس از پاک‌شدن فایل‌های پوشهٔ رسانه، هر جای سایت که تصویر شاخص را نشان
 * می‌داد یک تصویر شکسته بود. دو کار انجام می‌شود:
 *
 * 1) کلید «نمایش تصویر شاخص» در سفارشی‌ساز (پیش‌فرض: خاموش). تا وقتی خاموش
 *    است، هیچ‌کدام از محل‌های نمایش تصویر شاخص — کارت‌های صفحهٔ اول،
 *    آرشیوها، هیروی استان/شهرستان/دیدنی، صفحه‌های برگه و مقاله — تصویر
 *    نشان نمی‌دهند؛ حتی اگر بعداً روشن شود، تصویری که فایلش روی سرور نیست
 *    نمایش داده نمی‌شود (قالب به فایل زندهٔ روی سرور نگاه می‌کند، نه فقط به
 *    شناسهٔ پیوست).
 *
 *    v2.30.0 (دستور مالک) — «دیدنی‌ها» از این قاعده کاملاً بیرون آمدند: تصویر
 *    شاخص هر دیدنی همه‌جا نمایش داده می‌شود (کارت، آرشیو، صفحهٔ اصلی، هیرو و
 *    بدنهٔ همان مقاله) و پیش‌فرضِ کلید مستقلشان روشن است. دلیل: نقطهٔ قوت
 *    دیدنی‌ها همان عکس است و پیش‌فرضِ خاموش، سایت را بی‌تصویر می‌کرد.
 *    v2.22.70 — «استان‌ها» هم قاعدهٔ جدا گرفتند (درخواست مالک): تصویر شاخص هر
 *    استان فقط در صفحهٔ خودِ همان استان، اول صفحه و بالای «شناسنامهٔ استان»
 *    نمایش داده می‌شود (کلید مستقل «sa_show_province_image»، پیش‌فرض روشن) و
 *    در کارت‌ها، آرشیوها، صفحهٔ اصلی و هر جای دیگر پنهان می‌ماند.
 *    v2.22.90 — «شهرستان‌ها» نیز قاعدهٔ مشابه استان‌ها گرفتند (دستور مالک):
 *    تصویر شاخص هر شهرستان فقط در اول صفحهٔ خودِ همان شهرستان، بالای «شناسنامهٔ
 *    شهرستان» نمایش داده می‌شود (کلید مستقل «sa_show_county_image»، پیش‌فرض
 *    روشن) و در کارت‌های فهرست، آرشیوها و صفحهٔ اصلی پنهان می‌ماند.
 * 2) کلید «تصویرهای گمشدهٔ داخل متن» (پیش‌فرض: روشن). تصویرهای داخل متن که
 *    فایلشان روی سرور نیست، به کادر متنی ساده تبدیل می‌شوند تا بازدیدکننده
 *    به‌جای آیکون تصویر شکسته، یک کادر آرام ببیند. فایل هرگز دست‌کاری
 *    نمی‌شود؛ فقط خروجیِ نمایش در سایت عوض می‌شود و در پیشخوان/ویرایشگر و
 *    REST چیزی تغییر نمی‌کند (وگرنه محتوای ذخیره‌شده خراب می‌شد).
 *
 * بازگرداندن فایل‌ها کار ابزار «سرزمین آریان → بازیابی تصاویر» است
 * (inc/media-restore.php).
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * آیا تصویر شاخص در سایت نمایش داده شود؟
 *
 * @param string $context محل نمایش (برای فیلترها؛ مثلاً guide|hero|card).
 * @return bool
 */
function sa_featured_images_visible( $context = '' ) {
	$show = (bool) get_theme_mod( 'sa_show_featured_images', false );
	/**
	 * نمایش تصویر شاخص در سایت.
	 *
	 * @param bool   $show    وضعیت.
	 * @param string $context محل.
	 */
	return (bool) apply_filters( 'sa_featured_images_visible', $show, $context );
}

/**
 * آیا تصویر شاخص «دیدنی‌ها» داخل مقاله نمایش داده شود؟ (v2.18.16)
 *
 * جدا از کلید سراسری است تا تصویر شاخص دیدنی‌ها بدون روشن‌کردن نمایش
 * سراسری، فقط داخل بدنهٔ همان مقاله دیده شود.
 *
 * @return bool
 */
function sa_attraction_images_visible() {
	// v2.30.0 (دستور مالک): پیش‌فرض روشن — تصویر شاخص دیدنی‌ها همه‌جا دیده شود.
	$show = (bool) get_theme_mod( 'sa_show_attraction_image', true );
	/**
	 * نمایش تصویر شاخص «دیدنی‌ها» (پیش‌فرض روشن — v2.30.0).
	 *
	 * @param bool $show وضعیت.
	 */
	return (bool) apply_filters( 'sa_attraction_images_visible', $show );
}

/**
 * آیا نوشته از نوع «دیدنی» است؟
 *
 * @param int $post_id شناسهٔ نوشته.
 * @return bool
 */
function sa_featured_image_is_attraction( $post_id ) {
	$post_id = absint( $post_id );
	if ( ! $post_id || ! function_exists( 'get_post_type' ) ) {
		return false;
	}
	return 'attraction' === get_post_type( $post_id );
}

/**
 * محل نمایش تصویر شاخص «دیدنی» داخل مقاله (تنها جای مجازِ دیدنی‌ها).
 *
 * @return string
 */
function sa_attraction_image_context() {
	return 'attraction-content';
}

/**
 * آیا تصویر شاخص «استان» بالای صفحهٔ همان استان نمایش داده شود؟ (v2.22.70)
 *
 * جدا از کلید سراسری است؛ پیش‌فرض روشن، چون همهٔ استان‌ها تصویر شاخص دارند.
 *
 * @return bool
 */
function sa_province_images_visible() {
	$show = (bool) get_theme_mod( 'sa_show_province_image', true );
	/**
	 * نمایش تصویر شاخص «استان» بالای صفحهٔ خودش (پیش‌فرض روشن — v2.22.70).
	 *
	 * @param bool $show وضعیت.
	 */
	return (bool) apply_filters( 'sa_province_images_visible', $show );
}

/**
 * آیا نوشته از نوع «استان» است؟
 *
 * @param int $post_id شناسهٔ نوشته.
 * @return bool
 */
function sa_featured_image_is_province( $post_id ) {
	$post_id = absint( $post_id );
	if ( ! $post_id || ! function_exists( 'get_post_type' ) ) {
		return false;
	}
	return 'province' === get_post_type( $post_id );
}

/**
 * محل نمایش تصویر شاخص «استان»: اول صفحهٔ همان استان (تنها جای مجاز).
 *
 * @return string
 */
function sa_province_image_context() {
	return 'province-top';
}

/**
 * آیا تصویر شاخص «شهرستان» بالای صفحهٔ همان شهرستان نمایش داده شود؟ (v2.22.90)
 *
 * جدا از کلید سراسری است؛ پیش‌فرض روشن است و هرگز در کارت‌های فهرست نمی‌آید.
 *
 * @return bool
 */
function sa_county_images_visible() {
	$show = (bool) get_theme_mod( 'sa_show_county_image', true );
	/**
	 * نمایش تصویر شاخص «شهرستان» بالای صفحهٔ خودش (پیش‌فرض روشن — v2.22.90).
	 *
	 * @param bool $show وضعیت.
	 */
	return (bool) apply_filters( 'sa_county_images_visible', $show );
}

/**
 * آیا نوشته از نوع «شهرستان» (city) است؟
 *
 * @param int $post_id شناسهٔ نوشته.
 * @return bool
 */
function sa_featured_image_is_county( $post_id ) {
	$post_id = absint( $post_id );
	if ( ! $post_id || ! function_exists( 'get_post_type' ) ) {
		return false;
	}
	return 'city' === get_post_type( $post_id );
}

/**
 * محل نمایش تصویر شاخص «شهرستان»: اول صفحهٔ همان شهرستان (تنها جای مجاز).
 *
 * @return string
 */
function sa_county_image_context() {
	return 'city-top';
}

/**
 * آیا رکورد همین مقاله به‌طور صریح تصویر شاخص را حذف کرده است؟
 *
 * رکورد قالب، حذف را حتی پیش از اجرای ابزار در پیشخوان اعمال می‌کند؛ متای
 * نوشته نیز پس از import همان تصمیم را روی خود نوشته پایدار نگه می‌دارد.
 * هیچ قاعده‌ای بر اساس دسته یا همهٔ مقاله‌ها اعمال نمی‌شود.
 *
 * @param int $post_id شناسهٔ نوشته.
 * @return bool
 */
function sa_featured_image_suppressed( $post_id ) {
	$post_id = absint( $post_id );
	if ( ! $post_id ) {
		return false;
	}
	$post_type          = function_exists( 'get_post_type' ) ? (string) get_post_type( $post_id ) : 'post';
	$is_ready_candidate = in_array( $post_type, array( 'post', 'attraction', 'city', '' ), true );
	if ( $is_ready_candidate && function_exists( 'sa_ready_articles_data' ) && function_exists( 'get_post_field' ) ) {
		$slug = (string) get_post_field( 'post_name', $post_id );
		if ( '' !== $slug ) {
			static $suppressed_slugs = null;
			if ( null === $suppressed_slugs ) {
				$suppressed_slugs = array();
				$records          = sa_ready_articles_data();
				if ( is_array( $records ) ) {
					foreach ( $records as $item ) {
						if ( is_array( $item ) && ! empty( $item['remove_featured_image'] ) && ! empty( $item['slug'] ) ) {
							$suppressed_slugs[ (string) $item['slug'] ] = true;
						}
					}
				}
			}
			if ( isset( $suppressed_slugs[ $slug ] ) ) {
				return true;
			}
		}
	}
	return function_exists( 'get_post_meta' ) && '1' === (string) get_post_meta( $post_id, '_sa_ready_remove_featured_image', true );
}

/**
 * آیا برای این نوشته تصویر شاخصِ قابل نمایش وجود دارد؟
 *
 * سه شرط: کلید نمایش روشن باشد، نوشته تصویر شاخص داشته باشد، و فایل آن
 * تصویر واقعاً روی سرور باشد (چیزی که پس از پاک‌شدن فایل‌ها دیگر صادق نیست).
 *
 * @param int    $post_id شناسهٔ نوشته (۰ = نوشتهٔ جاری).
 * @param string $context محل نمایش.
 * @return bool
 */
function sa_featured_image_available( $post_id = 0, $context = '' ) {
	$post_id = $post_id ? absint( $post_id ) : (int) get_the_ID();
	if ( ! $post_id || sa_featured_image_suppressed( $post_id ) ) {
		return false;
	}
	if ( sa_featured_image_is_attraction( $post_id ) ) {
		/*
		 * v2.30.0 (دستور مالک): تصویر شاخص دیدنی همه‌جا آزاد است — کارت، آرشیو،
		 * صفحهٔ اصلی، هیرو و بدنهٔ مقاله. کلید مستقل «sa_show_attraction_image»
		 * (پیش‌فرض روشن) می‌تواند همه را یک‌جا خاموش کند؛ کلید سراسری دیگر روی
		 * دیدنی‌ها اعمال نمی‌شود تا روشن‌کردن عکس‌ها یک تصمیم مستقل بماند.
		 */
		if ( ! sa_attraction_images_visible() ) {
			return false;
		}
	} elseif ( sa_featured_image_is_province( $post_id ) ) {
		// v2.22.70 — استان‌ها: فقط اول صفحهٔ خودشان، با کلید مستقل؛ کارت‌ها،
		// آرشیوها و صفحهٔ اصلی تصویر شاخص استان را نمی‌گیرند.
		if ( sa_province_image_context() !== $context || ! sa_province_images_visible() ) {
			return false;
		}
	} elseif ( sa_featured_image_is_county( $post_id ) ) {
		// v2.22.90 — شهرستان‌ها: فقط اول صفحهٔ خودشان، با کلید مستقل؛ کارت‌های فهرست،
		// آرشیوها و صفحهٔ اصلی تصویر شاخص شهرستان را نمی‌گیرند.
		if ( sa_county_image_context() !== $context || ! sa_county_images_visible() ) {
			return false;
		}
	} elseif ( ! sa_featured_images_visible( $context ) ) {
		return false;
	}
	if ( ! has_post_thumbnail( $post_id ) ) {
		return false;
	}
	$attachment_id = (int) get_post_thumbnail_id( $post_id );
	if ( ! $attachment_id ) {
		return false;
	}
	if ( function_exists( 'sa_media_attachment_missing' ) && sa_media_attachment_missing( $attachment_id ) ) {
		return false; // فایل روی سرور نیست.
	}
	return true;
}

/**
 * نگهبانِ سراسری: خروجیِ هر تصویر شاخص در بخش عمومی سایت، تا وقتی کلید خاموش است.
 *
 * قالب‌ها خودشان هم بررسی می‌کنند؛ این فیلتر برای قالب‌های مادر یا کدهای
 * دیگری است که مستقیم `the_post_thumbnail()` صدا می‌زنند. پیشخوان (فهرست
 * نوشته‌ها، ابزارها) دست‌نخورده می‌ماند تا مالک وضعیت تصویرها را ببیند.
 *
 * @param string $html    خروجی تصویر.
 * @param int    $post_id شناسهٔ نوشتهٔ خود تصویر (در نبودش نوشتهٔ جاری).
 * @return string
 */
function sa_featured_image_guard( $html, $post_id = 0 ) {
	if ( is_admin() || ( defined( 'REST_REQUEST' ) && REST_REQUEST ) || wp_doing_ajax() || is_feed() ) {
		return $html;
	}
	$post_id = $post_id ? absint( $post_id ) : (int) get_the_ID();
	if ( $post_id && sa_featured_image_suppressed( $post_id ) ) {
		return '';
	}
	$sa_render_context = isset( $GLOBALS['sa_featured_image_render_context'] ) ? (string) $GLOBALS['sa_featured_image_render_context'] : '';
	if ( $post_id && sa_featured_image_is_attraction( $post_id ) ) {
		// v2.30.0 — دیدنی‌ها از قاعدهٔ «فقط داخل بدنه» بیرون آمدند؛ تنها کلید
		// مستقلشان می‌تواند خاموششان کند (دستور مالک).
		if ( ! sa_attraction_images_visible() ) {
			return '';
		}
	} elseif ( $post_id && sa_featured_image_is_province( $post_id ) ) {
		// v2.22.70 — تصویر شاخص استان فقط از اول صفحهٔ خودِ استان می‌آید.
		if ( sa_province_image_context() !== $sa_render_context || ! sa_province_images_visible() ) {
			return '';
		}
	} elseif ( $post_id && sa_featured_image_is_county( $post_id ) ) {
		// v2.22.90 — تصویر شاخص شهرستان فقط از اول صفحهٔ خودِ شهرستان می‌آید.
		if ( sa_county_image_context() !== $sa_render_context || ! sa_county_images_visible() ) {
			return '';
		}
	} elseif ( ! sa_featured_images_visible( 'core' ) ) {
		return '';
	}
	if ( $post_id && function_exists( 'sa_media_attachment_missing' ) ) {
		$attachment_id = (int) get_post_thumbnail_id( $post_id );
		if ( $attachment_id && sa_media_attachment_missing( $attachment_id ) ) {
			return '';
		}
	}
	return $html;
}
add_filter( 'post_thumbnail_html', 'sa_featured_image_guard', 20, 2 );

/**
 * آیا جای‌گزینی تصویرهای گمشدهٔ داخل متن فعال است؟
 *
 * @return bool
 */
function sa_hide_missing_images() {
	$hide = (bool) get_theme_mod( 'sa_hide_missing_images', true );
	/**
	 * جای‌گزینی تصویرهای گمشدهٔ داخل متن.
	 *
	 * @param bool $hide وضعیت.
	 */
	return (bool) apply_filters( 'sa_hide_missing_images', $hide );
}

/**
 * متن کادرِ جای‌گزین تصویر گمشده.
 *
 * @return string
 */
function sa_missing_image_label() {
	$label = trim( (string) get_theme_mod( 'sa_missing_image_label', 'تصویر این بخش در دست بازبینی است' ) );
	if ( '' === $label ) {
		$label = 'تصویر این بخش در دست بازبینی است';
	}
	/**
	 * متن کادر جای‌گزین.
	 *
	 * @param string $label متن.
	 */
	return (string) apply_filters( 'sa_missing_image_label', $label );
}

/**
 * آیا فایلِ این نشانی تصویری روی سرور نیست؟ (با کش درون‌درخواستی)
 *
 * نشانی‌های بیرونی ناشناخته‌اند، نه گمشده.
 *
 * @param string $url نشانی.
 * @return bool
 */
function sa_content_image_missing( $url ) {
	static $cache = array();
	$url = trim( (string) $url );
	if ( '' === $url ) {
		return false;
	}
	if ( isset( $cache[ $url ] ) ) {
		return $cache[ $url ];
	}
	$cache[ $url ] = false;
	if ( 0 === strpos( $url, 'data:' ) ) {
		return false;
	}
	if ( ! function_exists( 'sa_media_local_path' ) ) {
		return false;
	}
	$path = sa_media_local_path( $url );
	if ( '' === $path ) {
		return false; // بیرونی.
	}
	$missing = ! file_exists( $path );
	if ( $missing && function_exists( 'sa_media_find_variant' ) ) {
		$missing = '' === sa_media_find_variant( $path );
	}
	$cache[ $url ] = $missing;
	return $missing;
}

/**
 * جای‌گزینی تصویرهای گمشدهٔ داخل متن با کادر متنی.
 *
 * @param string $content محتوای نوشته.
 * @return string
 */
function sa_hide_missing_content_images( $content ) {
	$content = (string) $content;
	if ( '' === $content || false === stripos( $content, '<img' ) ) {
		return $content;
	}
	// در پیشخوان، REST (ویرایشگر بلوک) و AJAX هرگز دخالت نمی‌کنیم؛ وگرنه
	// محتوای ذخیره‌شده دست‌کاری می‌شد.
	if ( is_admin() || ( defined( 'REST_REQUEST' ) && REST_REQUEST ) || wp_doing_ajax() ) {
		return $content;
	}
	if ( ! sa_hide_missing_images() ) {
		return $content;
	}
	$label = sa_missing_image_label();
	$html  = (string) preg_replace_callback(
		'/<img\b[^>]*>/i',
		function ( $matches ) use ( $label ) {
			$tag = (string) $matches[0];
			$src = '';
			foreach ( array( 'src', 'data-src' ) as $attr ) {
				if ( preg_match( '/\b' . $attr . '\s*=\s*(["\'])(.*?)\1/i', $tag, $m ) ) {
					$src = (string) $m[2];
					break;
				}
			}
			if ( '' === $src || ! sa_content_image_missing( $src ) ) {
				return $tag;
			}
			$alt = '';
			if ( preg_match( '/\balt\s*=\s*(["\'])(.*?)\1/i', $tag, $m ) ) {
				$alt = (string) $m[2];
			}
			return sprintf(
				'<span class="sa-media-missing"%s><span class="sa-media-missing__text">%s</span></span>',
				'' !== $alt ? ' title="' . esc_attr( wp_strip_all_tags( $alt ) ) . '"' : '',
				esc_html( $label )
			);
		},
		$content
	);
	return $html;
}
add_filter( 'the_content', 'sa_hide_missing_content_images', 12 );

/**
 * نمایش یک تصویر شاخص با بررسی کامل (کلید + وجود فایل).
 *
 * @param string               $size اندازه.
 * @param array<string,string> $attr ویژگی‌های تصویر.
 * @param int                  $post_id شناسهٔ نوشته.
 * @param string               $context محل نمایش (پیش‌فرض: helper).
 * @return string HTML ('' = نمایش نده).
 */
function sa_get_featured_image( $size = 'post-thumbnail', $attr = array(), $post_id = 0, $context = 'helper' ) {
	$post_id = $post_id ? absint( $post_id ) : (int) get_the_ID();
	if ( ! sa_featured_image_available( $post_id, $context ) ) {
		return '';
	}
	$mark = ( sa_attraction_image_context() === $context || sa_province_image_context() === $context || sa_county_image_context() === $context );
	if ( $mark ) {
		// نگهبانِ سراسری باید بداند این تصویر از محل مجاز خودش می‌آید.
		$GLOBALS['sa_featured_image_render_context'] = $context;
	}
	$html = (string) get_the_post_thumbnail( $post_id, $size, $attr );
	if ( $mark ) {
		unset( $GLOBALS['sa_featured_image_render_context'] );
	}
	return $html;
}

/**
 * تصویر شاخص داخل بدنهٔ مقالهٔ «دیدنی» (v2.18.16).
 *
 * متن جایگزین فقط در ویژگی تصویر باقی می‌ماند.
 *
 * @param int    $post_id شناسهٔ نوشته (۰ = نوشتهٔ جاری).
 * @param string $size    اندازهٔ تصویر.
 * @return string
 */
function sa_attraction_featured_figure( $post_id = 0, $size = '' ) {
	$post_id = $post_id ? absint( $post_id ) : (int) get_the_ID();
	if ( ! $post_id || ! sa_featured_image_is_attraction( $post_id ) ) {
		return '';
	}
	if ( '' === $size ) {
		$size = function_exists( 'sa_cover_image_size' ) ? sa_cover_image_size( $post_id ) : 'sa-attraction-cover';
	}
	$image = sa_get_featured_image(
		$size,
		array( 'loading' => 'eager', 'fetchpriority' => 'high', 'class' => 'sa-attraction-cover__img' ),
		$post_id,
		sa_attraction_image_context()
	);
	if ( '' === $image ) {
		return '';
	}
	return '<figure class="sa-attraction-cover">' . $image . '</figure>';
}

/**
 * تصویر شاخص اول صفحهٔ «استان»، بالای شناسنامهٔ استان (v2.22.70).
 *
 * تنها محلِ مجازِ نمایش تصویر شاخص استان‌ها. اگر تصویر نداشته باشد، کلیدش
 * خاموش باشد یا فایلش روی سرور نباشد، هیچ خروجی‌ای تولید نمی‌شود.
 *
 * @param int    $post_id شناسهٔ نوشته (۰ = نوشتهٔ جاری).
 * @param string $size    اندازهٔ تصویر (پیش‌فرض: ۱۶:۹ بدون برش).
 * @return string
 */
function sa_province_featured_figure( $post_id = 0, $size = 'sa-guide-cover' ) {
	$post_id = $post_id ? absint( $post_id ) : (int) get_the_ID();
	if ( ! $post_id || ! sa_featured_image_is_province( $post_id ) ) {
		return '';
	}
	$attr = array(
		'loading'       => 'eager',
		'fetchpriority' => 'high',
		'decoding'      => 'async',
		'class'         => 'sa-province-cover__img',
	);
	$alt = trim( (string) get_post_meta( (int) get_post_thumbnail_id( $post_id ), '_wp_attachment_image_alt', true ) );
	if ( '' === $alt ) {
		$name = function_exists( 'sa_province_name_for_post' ) ? (string) sa_province_name_for_post( $post_id, true ) : '';
		if ( '' === $name && function_exists( 'get_the_title' ) ) {
			$name = (string) get_the_title( $post_id );
		}
		if ( '' !== $name ) {
			$attr['alt'] = $name;
		}
	}
	$image = sa_get_featured_image( $size, $attr, $post_id, sa_province_image_context() );
	if ( '' === $image ) {
		return '';
	}
	return '<figure class="sa-province-cover">' . $image . '</figure>';
}

/**
 * تصویر شاخص اول صفحهٔ «شهرستان»، بالای شناسنامهٔ شهرستان (v2.22.90).
 *
 * تنها محلِ مجازِ نمایش تصویر شاخص شهرستان‌ها (در کارت‌های فهرست نمایش داده نمی‌شود).
 * اگر تصویر نداشته باشد، کلیدش خاموش باشد یا فایلش روی سرور نباشد، هیچ خروجی‌ای تولید نمی‌شود.
 *
 * @param int    $post_id شناسهٔ نوشته (۰ = نوشتهٔ جاری).
 * @param string $size    اندازهٔ تصویر (پیش‌فرض: ۱۲۰۰×۸۰۰ بدون برش).
 * @return string
 */
function sa_county_featured_figure( $post_id = 0, $size = 'sa-county-cover' ) {
	$post_id = $post_id ? absint( $post_id ) : (int) get_the_ID();
	if ( ! $post_id || ! sa_featured_image_is_county( $post_id ) ) {
		return '';
	}
	$attr = array(
		'loading'       => 'eager',
		'fetchpriority' => 'high',
		'decoding'      => 'async',
		'class'         => 'sa-county-cover__img',
	);
	$alt = trim( (string) get_post_meta( (int) get_post_thumbnail_id( $post_id ), '_wp_attachment_image_alt', true ) );
	if ( '' === $alt && function_exists( 'get_the_title' ) ) {
		$name = trim( (string) get_the_title( $post_id ) );
		if ( '' !== $name ) {
			$attr['alt'] = $name;
		}
	}
	$image = sa_get_featured_image( $size, $attr, $post_id, sa_county_image_context() );
	if ( '' === $image ) {
		return '';
	}
	return '<figure class="sa-county-cover">' . $image . '</figure>';
}

/**
 * تصویر شاخصِ «دیدنی» برای هیروی بالای صفحهٔ خودش (v2.30.0).
 *
 * فقط همین‌جا از `sa_get_featured_image()` استفاده می‌شود تا تصویر حتی وقتی
 * کلید سراسری خاموش است هم بیاید (دیدنی‌ها کلید مستقل دارند). اگر تصویری
 * نبود، آرایهٔ خالی برمی‌گردد و قالب مسیر قبلیِ خودش را می‌رود.
 *
 * @param int    $post_id شناسهٔ نوشته (۰ = نوشتهٔ جاری).
 * @param string $size    اندازهٔ تصویر.
 * @return array{url:string,width:int,height:int,alt:string,credit_html:string}
 */
function sa_attraction_hero_media( $post_id = 0, $size = 'full' ) {
	$empty  = array(
		'url'         => '',
		'width'       => 0,
		'height'      => 0,
		'alt'         => '',
		'credit_html' => '',
	);
	$post_id = $post_id ? absint( $post_id ) : (int) get_the_ID();

	if ( ! $post_id || ! sa_featured_image_is_attraction( $post_id ) || ! sa_attraction_images_visible() ) {
		return $empty;
	}

	$attachment_id = (int) get_post_thumbnail_id( $post_id );
	if ( ! $attachment_id || ! sa_featured_image_available( $post_id, sa_attraction_image_context() ) ) {
		return $empty;
	}

	$src = function_exists( 'wp_get_attachment_image_src' ) ? wp_get_attachment_image_src( $attachment_id, $size ) : false;
	if ( ! is_array( $src ) || empty( $src[0] ) ) {
		$src = wp_get_attachment_image_src( $attachment_id, 'large' );
	}
	if ( ! is_array( $src ) || empty( $src[0] ) ) {
		return $empty;
	}

	$alt = trim( (string) get_post_meta( $attachment_id, '_wp_attachment_image_alt', true ) );
	if ( '' === $alt ) {
		$alt = trim( wp_strip_all_tags( (string) get_the_title( $post_id ) ) );
	}

	return array(
		'url'         => (string) $src[0],
		'width'       => ! empty( $src[1] ) ? (int) $src[1] : 1200,
		'height'      => ! empty( $src[2] ) ? (int) $src[2] : 750,
		'alt'         => $alt,
		'credit_html' => function_exists( 'sa_2026_attachment_credit_caption' ) ? (string) sa_2026_attachment_credit_caption( $attachment_id ) : '',
	);
}

/**
 * Remove photo captions in stored posts as well as rendered blocks/shortcodes.
 * Do not touch instructional cards, tables, video captions or map controls.
 * Licensed photos keep a separate attribution list, outside the image layout.
 */
function sa_reader_photo_captions( $html ) {
	if ( ( is_admin() && ! wp_doing_ajax() ) || false === stripos( $html, 'caption' ) ) {
		return $html;
	}
	$credits = array();
	$output  = preg_replace_callback(
		'~<(pre|code|script|style|textarea)\b[^>]*>.*?</\1\s*>(*SKIP)(*F)'
		. '|(?<image><img\b[^>]*>\s*(?:(?:</(?:picture|a|p)>|<br\s*/?>)\s*)*)<figcaption\b(?![^>]*(?:sa-map__caption|sa-guide-topic-card__body|sa-photo__caption))[^>]*>(?<text>.*?)</figcaption\s*>'
		. '|<(?<tag>p|dd|figcaption)\b[^>]*\bclass=["\'][^"\']*\b(?:wp-caption-text|gallery-caption|blocks-gallery-caption|wp-block-gallery-caption)\b[^"\']*["\'][^>]*>(?<classic>.*?)</\k<tag>\s*>~isu',
		static function ( $match ) use ( &$credits ) {
			$caption = $match['classic'] ?? $match['text'];
			if ( preg_match( '~\brel=["\'][^"\']*\blicense\b|creativecommons\.org/licenses/|\bCC BY\b~i', $caption ) ) {
				// Exclude the editorial description and processing notes from attribution.
				if ( preg_match( '~<small\b[^>]*sa-article-image-attribution[^>]*>(.*?)</small>~is', $caption, $attribution ) ) {
					$caption = $attribution[1];
				}
				$credits[] = preg_replace( '~تغییر\s*:.*$~us', 'نسخهٔ ویرایش‌شده', $caption );
			}
			return $match['image'] ?? '';
		},
		$html
	);
	if ( null === $output ) {
		return $html;
	}
	if ( $credits ) {
		$output .= '<details class="sa-image-licenses"><summary>منابع تصاویر</summary><ol><li>'
			. implode( '</li><li>', $credits ) . '</li></ol></details>';
	}
	return $output;
}
add_filter( 'the_content', 'sa_reader_photo_captions', 11 );
add_filter( 'the_content_feed', 'sa_reader_photo_captions', 12 );

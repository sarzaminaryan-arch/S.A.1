<?php
/**
 * Plugin Name:       اصلاح یک‌بارهٔ لینک‌سازی داخلی راهنماها (سرزمین آریان)
 * Plugin URI:        https://github.com/sarzaminaryan-arch/S.A.1
 * Description:       افزونهٔ یک‌بارمصرف (دستور مالک، ۷ دسامبر ۲۰۲۶): یکدست‌سازی لینک‌سازی داخلی بخش راهنماها طبق راهنمای استاندارد گوگل — اصلاح نشانی راهنماها به مسیر نهایی /travel-guide/ (حذف پرش ۳۰۱)، اصلاح نامک‌های قدیمی شهرستان و لینک‌های ریدایرکت، حذف لینک‌های دیدنیِ منتشرنشده، افزودن بلوک «راهنماهای مرتبط» به هر راهنما (خوشهٔ موضوعی)، افزودن FAQ به دو راهنمای فاقد آن و OG به هر ۶۷ راهنما. پیش از هر نوشتن پشتیبان کامل؛ گزارش before/after؛ بازگردانی یک‌کلیکی؛ idempotent.
 * Version:           1.0.0
 * Author:            Sarzaminaryan
 * Author URI:        https://sarzaminaryan.ir/
 * Text Domain:       sa-guide-links-fix
 * Requires at least: 6.0
 * Requires PHP:      7.4
 *
 * @package SA_Guide_Links_Fix
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'SA_GL_VERSION', '1.0.0' );
define( 'SA_GL_KEEP_RUNS', 3 );

/**
 * موتور اصلاح لینک + لایهٔ اجرا/پشتیبان/گزارش.
 *
 * مبنا (راهنمای استاندارد گوگل، developers.google.com/search/docs/crawling-indexing/links-crawlable):
 *  - هر صفحه باید از دست‌کم یک صفحهٔ دیگر لینک بگیرد (پایان یتیمی).
 *  - لینک باید `<a href="...">` با نشانی قابل‌حل باشد و مستقیم به مقصد نهایی برود؛
 *    لینک از مسیر ریدایرکت ۳۰۱، اعتبار را نشت می‌دهد و بودجهٔ خزش را هدر می‌دهد.
 *  - متن لینک (anchor) توصیفی و مرتبط باشد؛ از پرکردن کلیدواژه پرهیز شود.
 *  - لینک شکسته: به‌روزرسانی به نشانی درست، یا حذف کامل لینک اگر مقصدی نیست.
 *  - خوشهٔ موضوعی (hub-and-spoke): هر راهنما به راهنماهای هم‌خوشه لینک بدهد و برعکس.
 *
 * هر تابع موتور مستقل از وردپرس است تا با `tests/test-engine.php` در CLI سنجیده شود.
 */
final class SA_Guide_Links_Fix {

	const TARGET_TYPES = array( 'guide', 'post', 'attraction', 'city', 'province' );
	const TARGET_STATUSES = array( 'publish', 'draft', 'pending', 'private', 'future' );

	/**
	 * ۶۷ نامک راهنما (منبع: اسنپ‌شات زندهٔ ۲۰۲۶-۱۲-۰۷).
	 *
	 * @return array<int,string>
	 */
	public static function guide_slugs() {
		return array(
			'ankle-sprain-first-aid', 'bear-encounter-guide', 'bleeding-wound-first-aid',
			'build-shelter-branches', 'burn-injury-first-aid', 'camping-essential-checklist',
			'camping-lighting-guide', 'camping-stove-review', 'camping-water-planning',
			'can-cookware-diy', 'children-outdoor-safety', 'choosing-campsite',
			'cpr-complete-guide', 'diy-bottle-lantern', 'diy-can-stove', 'diy-compass',
			'diy-emergency-torch', 'diy-hammock-trees', 'diy-water-container',
			'diy-water-filter', 'drinking-water-in-nature', 'drowning-rescue-guide',
			'emergency-water-purification', 'essential-camping-equipment',
			'fire-without-lighter', 'first-aid-kit-checklist', 'gps-navigation-tools',
			'ground-insulation-sleeping', 'heatstroke-first-aid',
			'how-to-choose-camping-tent', 'how-to-extinguish-campfire',
			'how-to-start-campfire', 'hypothermia-first-aid',
			'international-distress-signals', 'knot-tying-guide',
			'leg-fracture-first-aid', 'lost-in-nature-guide', 'maintain-fire-in-rain',
			'multi-tool-knife-review', 'navigation-by-stars', 'navigation-by-sun',
			'newspaper-insulation-bed', 'night-wildlife-defense',
			'old-clothes-bandage-wick', 'outdoor-clothing-guide',
			'outdoor-cooking-equipment', 'outdoor-cooking-minimal',
			'overdose-rescue-guide', 'paper-map-reading', 'personal-hygiene-outdoor',
			'plastic-bottle-shovel-funnel', 'portable-water-filter-review',
			'professional-rescue-kit', 'pull-tab-tools-diy', 'rescue-signaling-guide',
			'rope-alternatives-outdoor', 'rope-carabiner-guide',
			'safe-food-storage-outdoor', 'self-rescue-drowning', 'sleeping-bag-guide',
			'snake-encounter-guide', 'snake-insect-bite-first-aid',
			'stray-dog-encounter', 'trash-bag-emergency-raincoat',
			'unconscious-drowning-cpr', 'water-safety-children', 'wild-boar-encounter',
		);
	}

	/**
	 * خوشه‌های موضوعی راهنماها (از برچسب‌های post_tag سایت).
	 *
	 * @return array<string,array<int,string>>
	 */
	public static function clusters() {
		return array(
			'first-aid' => array(
				'ankle-sprain-first-aid', 'bleeding-wound-first-aid', 'burn-injury-first-aid',
				'cpr-complete-guide', 'heatstroke-first-aid', 'hypothermia-first-aid',
				'leg-fracture-first-aid', 'old-clothes-bandage-wick',
				'overdose-rescue-guide', 'snake-insect-bite-first-aid',
			),
			'diy-outdoor' => array(
				'can-cookware-diy', 'diy-bottle-lantern', 'diy-can-stove', 'diy-compass',
				'diy-emergency-torch', 'diy-water-container', 'diy-water-filter',
				'newspaper-insulation-bed', 'plastic-bottle-shovel-funnel',
				'pull-tab-tools-diy', 'rope-alternatives-outdoor',
				'trash-bag-emergency-raincoat',
			),
			'camping-gear' => array(
				'build-shelter-branches', 'camping-essential-checklist',
				'camping-lighting-guide', 'essential-camping-equipment',
				'first-aid-kit-checklist', 'how-to-choose-camping-tent',
				'outdoor-clothing-guide', 'outdoor-cooking-equipment',
				'sleeping-bag-guide',
			),
			'wildlife' => array(
				'bear-encounter-guide', 'night-wildlife-defense',
				'safe-food-storage-outdoor', 'snake-encounter-guide',
				'stray-dog-encounter', 'wild-boar-encounter',
			),
			'pro-gear' => array(
				'camping-stove-review', 'gps-navigation-tools',
				'multi-tool-knife-review', 'portable-water-filter-review',
				'professional-rescue-kit', 'rope-carabiner-guide',
			),
			'navigation' => array(
				'international-distress-signals', 'lost-in-nature-guide',
				'navigation-by-stars', 'navigation-by-sun', 'paper-map-reading',
				'rescue-signaling-guide',
			),
			'field-skills' => array(
				'children-outdoor-safety', 'knot-tying-guide',
				'outdoor-cooking-minimal', 'personal-hygiene-outdoor',
			),
			'water-rescue' => array(
				'drowning-rescue-guide', 'self-rescue-drowning',
				'unconscious-drowning-cpr', 'water-safety-children',
			),
			'campfire' => array(
				'fire-without-lighter', 'how-to-extinguish-campfire',
				'how-to-start-campfire', 'maintain-fire-in-rain',
			),
			'drinking-water' => array(
				'camping-water-planning', 'drinking-water-in-nature',
				'emergency-water-purification',
			),
			'campsite-shelter' => array(
				'choosing-campsite', 'diy-hammock-trees',
				'ground-insulation-sleeping',
			),
		);
	}

	/**
	 * لینک‌های تکمیلیِ میان‌خوشه‌ای (موضوعی) برای پرکردن بلوک مرتبطِ خوشه‌های کوچک.
	 *
	 * @return array<string,array<int,string>>
	 */
	public static function cross_links() {
		return array(
			'drinking-water' => array( 'diy-water-filter', 'portable-water-filter-review' ),
			'campfire' => array( 'camping-stove-review', 'diy-can-stove', 'outdoor-cooking-minimal' ),
			'navigation' => array( 'gps-navigation-tools', 'diy-compass' ),
			'first-aid' => array( 'first-aid-kit-checklist', 'professional-rescue-kit' ),
			'water-rescue' => array( 'cpr-complete-guide', 'first-aid-kit-checklist' ),
			'campsite-shelter' => array( 'sleeping-bag-guide', 'ground-insulation-sleeping', 'how-to-choose-camping-tent' ),
			'field-skills' => array( 'camping-essential-checklist', 'children-outdoor-safety' ),
		);
	}

	/**
	 * نگاشت اصلاح نامک شهرستان/ریدایرکت (مسیر قدیمی ← مسیر نهایی).
	 *
	 * @return array<string,string>
	 */
	public static function path_fixes() {
		return array(
			'/city/sojablogh/' => '/city/savojablogh/',
			'/city/talqan/' => '/city/taleghan/',
			'/city/tehran-city/' => '/city/tehran/',
			'/city/semnan-city/' => '/city/semnan/',
			'/city/isfahan/' => '/city/isfahan-city/',
			'/city/savojbolagh/' => '/city/savojablogh/',
			'/attraction/tabas-attractions/' => '/city/tabas/',
		);
	}

	/**
	 * نامک دیدنی‌های منتشرنشده (لینک به آن‌ها حذف می‌شود، متن می‌ماند).
	 *
	 * @return array<int,string>
	 */
	public static function dead_attraction_slugs() {
		return array(
			'tabriz-historic-bazaar', 'el-goli-tabriz', 'boroujerdi-house-kashan',
			'maranjab-desert-kashan', 'mehrshahr-morvarid-palace-karaj',
			'baraghan-village-karaj', 'jahanshahr-fath-garden-karaj',
		);
	}

	/**
	 * FAQ دو راهنمای فاقد آن (هر کدام ≥۳ پرسش معتبر).
	 *
	 * @return array<string,array<int,array{q:string,a:string}>>
	 */
	public static function faq_fixes() {
		return array(
			'diy-can-stove' => array(
				array(
					'q' => 'آیا پختن غذا با اجاق قوطی کنسرو امن است؟',
					'a' => 'قوطی کنسرو برای پخت‌وپز طراحی نشده است؛ پوشش داخلی آن ممکن است در حرارت مواد مضر آزاد کند و لبهٔ بریده‌شده تیز و خطرناک است. این اجاق فقط برای گرم‌کردن کوتاه‌مدت در شرایط اضطراری است، نه پخت‌وپز روزمره. برای کمپ معمولی، اجاق استانداردِ سازنده امن‌تر است.',
				),
				array(
					'q' => 'قوطی کنسرو را پیش از ساخت اجاق چطور آماده کنم؟',
					'a' => 'برچسب و چسب را کامل جدا کنید، داخل و خارج را با آب و مایع بشویید و خشک کنید. لبهٔ بریده‌شده را با سوهان یا سمباده نرم کنید تا دست را نبرد. هرگز قوطی‌ای که مواد شیمیایی یا رنگ داشته را استفاده نکنید.',
				),
				array(
					'q' => 'اجاق قوطی در باد و باران کار می‌کند؟',
					'a' => 'خیر؛ شعلهٔ کوچک اجاق قوطی در باد خاموش یا کج می‌شود و در باران خیس می‌شود. برای شرایط باد و باران، اجاق استاندارد با بادگیر یا غذای آمادهٔ بدون پخت انتخاب مطمئن‌تری است.',
				),
				array(
					'q' => 'جایگزین امن‌تر از اجاق قوطی چیست؟',
					'a' => 'اجاق گازی یا الکلیِ استاندارد با سوخت مشخص، یا وعدهٔ آمادهٔ خوردن که نیازی به پخت ندارد. اگر فقط برای گرم‌کردن آب یا غذای آماده است، اجاق استاندارد سبک هم کم‌حجم و هم امن است.',
				),
			),
			'gps-navigation-tools' => array(
				array(
					'q' => 'آیا GPS گوشی برای مسیریابی در طبیعت کافی است؟',
					'a' => 'GPS گوشی برای پیدا‌کردن موقعیت کمک می‌کند اما باتری زود تمام می‌شود، آنتن در دره و جنگل ضعیف است و نقشهٔ آفلاین لازم است. همیشه نقشهٔ کاغذی و قطب‌نما به‌عنوان پشتیبان همراه داشته باشید و مسیر را پیش از حرکت با یک نفر به اشتراک بگذارید.',
				),
				array(
					'q' => 'نقشهٔ آفلاین را چطور آماده کنم؟',
					'a' => 'پیش از خروج از پوشش، نقشهٔ منطقه را در اپلیکیشن دانلود کنید و حالت آفلاین را فعال کنید. مسیر، نقاط کلیدی و محل خروج را روی نقشه علامت بزنید و یک نسخهٔ چاپی هم بردارید؛ باتری گوشی را کامل شارژ و حالت صرفه‌جویی را فعال کنید.',
				),
				array(
					'q' => 'اگر در طبیعت گم شدیم، GPS چه کمکی می‌کند؟',
					'a' => 'GPS موقعیت فعلی را نشان می‌دهد اما مسیر امن را تضمین نمی‌کند. اول بایستید و موقعیت را ثبت کنید، بعد با نقشه و قطب‌نما جهت را بررسی کنید. اگر مطمئن نیستید، همان‌جا بمانید و با نشانه‌های نجات (سوت، آینه) کمک بخواهید؛ حرکت کور معمولاً وضعیت را بدتر می‌کند.',
				),
				array(
					'q' => 'قطب‌نما را چطور تمرین کنم؟',
					'a' => 'در محیط آشنا (پارک، محله) با نقشهٔ کاغذی تمرین کنید: شمال را پیدا کنید، جهت یک عارضهٔ مشخص را بگیرید و با نقشه تطبیق دهید. انحراف مغناطیسی منطقه را در نظر بگیرید و قطب‌نما را دور از فلز و وسایل الکترونیکی نگه دارید.',
				),
			),
		);
	}

	/* ------------------------------------------------------------------ */
	/* ابزارهای متنی                                                      */
	/* ------------------------------------------------------------------ */

	/**
	 * متن سادهٔ یک قطعهٔ HTML.
	 *
	 * @param string $html قطعه.
	 * @return string
	 */
	public static function plain_text( $html ) {
		$t = preg_replace( '/<!--.*?-->/s', '', (string) $html );
		$t = preg_replace( '#<[^>]+>#', '', (string) $t );
		return trim( (string) html_entity_decode( (string) $t, ENT_QUOTES | ENT_HTML5, 'UTF-8' ) );
	}

	/**
	 * شمارش واژه‌ها (متن ساده → جداکردن با فاصله).
	 *
	 * @param string $html محتوا.
	 * @return int
	 */
	public static function word_count( $html ) {
		$t = preg_replace( '/[ \t\r\n]+/', ' ', self::plain_text( $html ) );
		if ( '' === trim( (string) $t ) ) {
			return 0;
		}
		return count( preg_split( '/ /u', trim( (string) $t ) ) );
	}

	/**
	 * استخراج مسیر از یک نشانی href (نسبی یا مطلقِ هم‌میزبان).
	 *
	 * @param string $href مقدار href.
	 * @param string $home_host میزبان سایت (بدون www).
	 * @return string|null مسیر با اسلش آغازین، یا null اگر بیرونی/نامعتبر است.
	 */
	public static function href_path( $href, $home_host ) {
		$href = trim( (string) $href );
		if ( '' === $href || '#' === $href[0] || 'mailto:' === substr( $href, 0, 7 ) || 'tel:' === substr( $href, 0, 4 ) ) {
			return null;
		}
		if ( preg_match( '#^https?://#i', $href ) ) {
			$host = strtolower( (string) parse_url( $href, PHP_URL_HOST ) );
			$host = (string) preg_replace( '/^www\./', '', $host );
			if ( '' !== $home_host && $host !== $home_host ) {
				return null;
			}
			$path = (string) parse_url( $href, PHP_URL_PATH );
		} elseif ( '/' === $href[0] ) {
			$path = (string) parse_url( $href, PHP_URL_PATH );
		} else {
			return null;
		}
		if ( '' === $path ) {
			return null;
		}
		return $path;
	}

	/**
	 * بازنویسی href یک تگ `<a>`: اگر مسیرش در نگاشت باشد، مسیر تازه جایگزین می‌شود
	 * (اسکیما و کوئری حفظ می‌شود). اگر مسیر دیدنیِ مرده باشد، لینک باز می‌شود (متن می‌ماند).
	 *
	 * @param string $html محتوا.
	 * @param array<string,string> $map نگاشت مسیر قدیمی ← تازه.
	 * @param array<int,string> $dead نامک‌های دیدنیِ مرده.
	 * @param string $home_host میزبان سایت.
	 * @param array $stats شمارنده‌ها (با ارجاع).
	 * @return string
	 */
	public static function rewrite_links( $html, $map, $dead, $home_host, &$stats ) {
		$stats = array_merge( array( 'rewritten' => 0, 'unwrapped' => 0 ), (array) $stats );
		$dead_set = array_flip( (array) $dead );
		$map = (array) $map;

		$out = preg_replace_callback(
			'/<a\b([^>]*)>(.*?)<\/a\s*>/is',
			static function ( $m ) use ( $map, $dead_set, $home_host, &$stats ) {
				$attrs = $m[1];
				$inner = $m[2];
				if ( ! preg_match( '/\bhref\s*=\s*("([^"]*)"|\'([^\']*)\')/i', $attrs, $hm ) ) {
					return $m[0];
				}
				$href = isset( $hm[2] ) && '' !== $hm[2] ? $hm[2] : ( isset( $hm[3] ) ? $hm[3] : '' );
				$path = self::href_path( $href, $home_host );
				if ( null === $path ) {
					return $m[0];
				}
				// دیدنیِ منتشرنشده: لینک حذف، متن می‌ماند.
				if ( preg_match( '#^/attraction/([^/]+)/?$#', $path, $dm ) && isset( $dead_set[ $dm[1] ] ) ) {
					$stats['unwrapped']++;
					return $inner;
				}
				if ( isset( $map[ $path ] ) ) {
					$new_path = $map[ $path ];
					// اسکیما/کوئریِ اصلی حفظ شود.
					$suffix = '';
					if ( preg_match( '#^https?://#i', $href ) ) {
						$q = parse_url( $href, PHP_URL_QUERY );
						$f = parse_url( $href, PHP_URL_FRAGMENT );
						if ( $q ) {
							$suffix .= '?' . $q;
						}
						if ( $f ) {
							$suffix .= '#' . $f;
						}
						$new_href = 'https://' . $home_host . $new_path . $suffix;
					} else {
						$q = parse_url( $href, PHP_URL_QUERY );
						$f = parse_url( $href, PHP_URL_FRAGMENT );
						if ( $q ) {
							$suffix .= '?' . $q;
						}
						if ( $f ) {
							$suffix .= '#' . $f;
						}
						$new_href = $new_path . $suffix;
					}
					$stats['rewritten']++;
					$new_attrs = preg_replace(
						'/\bhref\s*=\s*("([^"]*)"|\'([^\']*)\')/i',
						'href="' . $new_href . '"',
						$attrs,
						1
					);
					return '<a' . $new_attrs . '>' . $inner . '</a>';
				}
				return $m[0];
			},
			(string) $html
		);
		return is_string( $out ) ? $out : (string) $html;
	}

	/**
	 * ساخت نگاشت راهنما: `/<slug>/` ← `/travel-guide/<slug>/` برای هر ۶۷ نامک.
	 *
	 * @return array<string,string>
	 */
	public static function guide_map() {
		$map = array();
		foreach ( self::guide_slugs() as $slug ) {
			$map[ '/' . $slug . '/' ] = '/travel-guide/' . $slug . '/';
		}
		return $map;
	}

	/**
	 * انتخاب راهنماهای مرتبط برای یک راهنما (خوشهٔ هم‌موضوع، تا ۵ مورد).
	 *
	 * انتخاب چرخشی (round-robin) است تا هر راهنما دست‌کم یک لینک ورودی از بلوک
	 * مرتبط بگیرد — طبق استاندارد گوگل، هر صفحه باید از دست‌کم یک صفحهٔ دیگر
	 * لینک بگیرد. ترتیب نهایی بر اساس شمار واژه (پرمحتواتر اول) است.
	 *
	 * @param string $slug نامک راهنما.
	 * @param array<string,int> $word_counts شمار واژهٔ هر راهنما (برای مرتب‌سازی).
	 * @param int $limit سقف تعداد.
	 * @return array<int,string> نامک‌های مرتبط.
	 */
	public static function related_for( $slug, $word_counts = array(), $limit = 5 ) {
		$clusters = self::clusters();
		$cross = self::cross_links();
		$mine = null;
		foreach ( $clusters as $name => $members ) {
			if ( in_array( $slug, $members, true ) ) {
				$mine = $name;
				break;
			}
		}
		if ( null === $mine ) {
			return array();
		}
		$members = array_values( $clusters[ $mine ] );
		$idx = array_search( $slug, $members, true );
		// چرخش: همسایه‌های بعدی در فهرست خوشه (با چرخش به ابتدا).
		$pool = array();
		for ( $i = 1; $i < count( $members ); $i++ ) {
			$pool[] = $members[ ( $idx + $i ) % count( $members ) ];
		}
		$out = array_slice( $pool, 0, $limit );
		// تکمیل از لینک‌های میان‌خوشه‌ای اگر خوشه کوچک بود.
		if ( count( $out ) < $limit && isset( $cross[ $mine ] ) ) {
			foreach ( $cross[ $mine ] as $c ) {
				if ( $c !== $slug && ! in_array( $c, $out, true ) ) {
					$out[] = $c;
				}
				if ( count( $out ) >= $limit ) {
					break;
				}
			}
		}
		// ترتیب نمایش: پرمحتواتر اول.
		usort(
			$out,
			static function ( $a, $b ) use ( $word_counts ) {
				$wa = isset( $word_counts[ $a ] ) ? (int) $word_counts[ $a ] : 0;
				$wb = isset( $word_counts[ $b ] ) ? (int) $word_counts[ $b ] : 0;
				if ( $wa === $wb ) {
					return strcmp( $a, $b );
				}
				return $wb - $wa;
			}
		);
		return array_values( $out );
	}

	/**
	 * ساخت بلوک HTML «راهنماهای مرتبط».
	 *
	 * @param array<int,array{slug:string,title:string}> $items راهنماهای مرتبط.
	 * @return string
	 */
	public static function build_related_block( $items ) {
		$items = array_values( (array) $items );
		if ( ! $items ) {
			return '';
		}
		$lis = array();
		foreach ( $items as $it ) {
			$slug = isset( $it['slug'] ) ? (string) $it['slug'] : '';
			$title = isset( $it['title'] ) ? (string) $it['title'] : $slug;
			if ( '' === $slug ) {
				continue;
			}
			$lis[] = '<li><a href="/travel-guide/' . $slug . '/">' . $title . '</a></li>';
		}
		if ( ! $lis ) {
			return '';
		}
		return '<!-- sa-related-guides -->' . "\n"
			. '<div class="sa-related-guides"><h2>راهنماهای مرتبط</h2><ul>' . "\n"
			. implode( "\n", $lis ) . "\n"
			. '</ul></div>' . "\n"
			. '<!-- /sa-related-guides -->';
	}

	/**
	 * درج/جایگزینی بلوک مرتبط در انتهای محتوا (idempotent).
	 *
	 * @param string $html محتوا.
	 * @param string $block بلوک تازه.
	 * @return string
	 */
	public static function upsert_related_block( $html, $block ) {
		$html = (string) $html;
		$block = (string) $block;
		if ( '' === trim( $block ) ) {
			return $html;
		}
		// حذف بلوک قبلی (اگر بود) و درج تازه در انتها.
		$stripped = preg_replace(
			'/<!-- sa-related-guides -->.*?<!-- \/sa-related-guides -->/s',
			'',
			$html
		);
		$stripped = is_string( $stripped ) ? $stripped : $html;
		$stripped = rtrim( $stripped );
		return $stripped . "\n" . $block . "\n";
	}

	/**
	 * پاک‌سازی کامل یک نوشته: اصلاح لینک‌ها + درج بلوک مرتبط (برای راهنما).
	 *
	 * @param string $html محتوا.
	 * @param array $opts گزینه‌ها: guide_slugs، path_fixes، dead، home_host، related (بلوک آماده یا null).
	 * @return array{0:string,1:array} محتوا و آمار.
	 */
	public static function clean( $html, $opts = array() ) {
		$html = (string) $html;
		$home_host = isset( $opts['home_host'] ) ? (string) $opts['home_host'] : '';
		$map = array_merge( self::guide_map(), self::path_fixes() );
		$dead = self::dead_attraction_slugs();
		$stats = array( 'rewritten' => 0, 'unwrapped' => 0, 'related' => 0 );

		$work = self::rewrite_links( $html, $map, $dead, $home_host, $stats );

		if ( ! empty( $opts['related'] ) ) {
			$before = $work;
			$work = self::upsert_related_block( $work, (string) $opts['related'] );
			if ( $work !== $before ) {
				$stats['related'] = 1;
			}
		}
		if ( '' === trim( $work ) ) {
			return array( $html, array_fill_keys( array_keys( $stats ), 0 ) );
		}
		return array( $work, $stats );
	}

	/* ------------------------------------------------------------------ */
	/* لایهٔ اجرا: اسکن، اعمال، پشتیبان، بازگردانی                         */
	/* ------------------------------------------------------------------ */

	/**
	 * میزبان سایت (برای تشخیص لینک داخلی)، بدون `www.`.
	 *
	 * @return string
	 */
	public static function home_host() {
		$host = function_exists( 'home_url' ) ? (string) wp_parse_url( home_url(), PHP_URL_HOST ) : '';
		return (string) preg_replace( '/^www\./', '', strtolower( $host ) );
	}

	/**
	 * همهٔ نوشته‌های هدف.
	 *
	 * @return array<int,WP_Post>
	 */
	private static function target_posts() {
		$q = new WP_Query(
			array(
				'post_type' => self::TARGET_TYPES,
				'post_status' => self::TARGET_STATUSES,
				'posts_per_page' => -1,
				'orderby' => 'ID',
				'order' => 'ASC',
				'no_found_rows' => true,
				'update_post_term_cache' => false,
				'update_post_meta_cache' => false,
			)
		);
		return $q->posts;
	}

	/**
	 * شمار واژهٔ همهٔ راهنماها (برای مرتب‌سازی مرتبط‌ها).
	 *
	 * @return array<string,int>
	 */
	private static function guide_word_counts() {
		$out = array();
		foreach ( self::target_posts() as $post ) {
			if ( 'guide' === $post->post_type ) {
				$out[ $post->post_name ] = self::word_count( (string) $post->post_content );
			}
		}
		return $out;
	}

	/**
	 * عنوان همهٔ راهنماها (برای بلوک مرتبط).
	 *
	 * @return array<string,string>
	 */
	private static function guide_titles() {
		$out = array();
		foreach ( self::target_posts() as $post ) {
			if ( 'guide' === $post->post_type ) {
				$out[ $post->post_name ] = get_the_title( $post );
			}
		}
		return $out;
	}

	/**
	 * اسکن/اعمال روی همهٔ نوشته‌های هدف + متای راهنماها.
	 *
	 * @param bool $dry_run فقط گزارش؟
	 * @return array گزارش.
	 */
	public static function run( $dry_run ) {
		$report = array(
			'run_id' => gmdate( 'Ymd-His' ),
			'plugin' => 'sa-guide-links-fix ' . SA_GL_VERSION,
			'dry_run' => (bool) $dry_run,
			'started' => gmdate( 'c' ),
			'summary' => array(
				'scanned' => 0, 'changed' => 0, 'no_change' => 0,
				'skip_empty' => 0, 'error' => 0,
				'rewritten' => 0, 'unwrapped' => 0, 'related' => 0,
				'faq_added' => 0, 'og_added' => 0,
			),
			'rows' => array(),
			'backup_id' => null,
		);

		$backup = array(
			'run_id' => $report['run_id'],
			'created' => gmdate( 'c' ),
			'posts' => array(),
			'meta' => array(),
		);

		$home = self::home_host();
		$word_counts = self::guide_word_counts();
		$titles = self::guide_titles();
		$faq_fixes = self::faq_fixes();

		if ( ! $dry_run ) {
			@set_time_limit( 300 ); // phpcs:ignore WordPress.PHP.NoSilencedErrors.Discouraged -- ممکن است روی هاست غیرفعال باشد.
			wp_defer_term_counting( true );
			wp_defer_comment_counting( true );
		}

		foreach ( self::target_posts() as $post ) {
			$report['summary']['scanned']++;
			$is_guide = ( 'guide' === $post->post_type );
			$before = (string) $post->post_content;

			$opts = array( 'home_host' => $home );
			if ( $is_guide ) {
				$related_slugs = self::related_for( $post->post_name, $word_counts, 5 );
				$items = array();
				foreach ( $related_slugs as $rs ) {
					if ( isset( $titles[ $rs ] ) ) {
						$items[] = array( 'slug' => $rs, 'title' => $titles[ $rs ] );
					}
				}
				$opts['related'] = self::build_related_block( $items );
			}

			list( $after, $stats ) = self::clean( $before, $opts );

			$row = array(
				'id' => (int) $post->ID,
				'type' => $post->post_type,
				'status' => $post->post_status,
				'slug' => $post->post_name,
				'title' => get_the_title( $post ),
				'permalink' => get_permalink( $post ),
				'rewritten' => (int) $stats['rewritten'],
				'unwrapped' => (int) $stats['unwrapped'],
				'related' => (int) $stats['related'],
				'faq' => 0,
				'og' => 0,
				'words_before' => self::word_count( $before ),
				'words_after' => self::word_count( $after ),
			);

			// متای راهنما: FAQ و OG (فقط اگر خالی باشد).
			$meta_changes = array();
			if ( $is_guide ) {
				if ( isset( $faq_fixes[ $post->post_name ] ) ) {
					$cur = (string) get_post_meta( $post->ID, 'sa_faq', true );
					if ( '' === trim( $cur ) ) {
						$meta_changes['sa_faq'] = wp_json_encode(
							array_values( $faq_fixes[ $post->post_name ] ),
							JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES
						);
						$row['faq'] = 1;
					}
				}
				$og_t = (string) get_post_meta( $post->ID, 'sa_og_title', true );
				$og_d = (string) get_post_meta( $post->ID, 'sa_og_description', true );
				$seo_t = (string) get_post_meta( $post->ID, 'sa_seo_title', true );
				$seo_d = (string) get_post_meta( $post->ID, 'sa_seo_description', true );
				if ( '' === trim( $og_t ) && '' !== trim( $seo_t ) ) {
					$meta_changes['sa_og_title'] = $seo_t;
					$row['og']++;
				}
				if ( '' === trim( $og_d ) && '' !== trim( $seo_d ) ) {
					$meta_changes['sa_og_description'] = $seo_d;
					$row['og']++;
				}
			}

			$content_changed = ( $after !== $before );
			$meta_changed = (bool) $meta_changes;

			if ( ! $content_changed && ! $meta_changed ) {
				$row['status'] = 'no-change';
				$report['summary']['no_change']++;
				continue;
			}
			if ( $content_changed && '' === trim( $after ) ) {
				$row['status'] = 'skip-empty';
				$report['summary']['skip_empty']++;
				$report['rows'][] = $row;
				continue;
			}

			$report['summary']['rewritten'] += (int) $stats['rewritten'];
			$report['summary']['unwrapped'] += (int) $stats['unwrapped'];
			$report['summary']['related'] += (int) $stats['related'];
			$report['summary']['faq_added'] += (int) $row['faq'];
			$report['summary']['og_added'] += (int) $row['og'];

			$row['status'] = $dry_run ? 'ready' : 'changed';
			$report['summary']['changed']++;

			if ( ! $dry_run ) {
				$backup['posts'][ $post->ID ] = array(
					'title' => $row['title'],
					'content' => $before,
					'hash' => md5( $before ),
					'new_hash' => md5( $after ),
					'stats' => $stats,
				);
				foreach ( $meta_changes as $k => $v ) {
					$backup['meta'][ $post->ID . ':' . $k ] = array(
						'old' => (string) get_post_meta( $post->ID, $k, true ),
						'new' => (string) $v,
					);
				}
				// پشتیبان پیش از نوشتن؛ اگر ذخیره نشود، نوشتن انجام نمی‌شود.
				if ( ! self::save_backup( $backup ) ) {
					$row['status'] = 'skip-backup-failed';
					$report['summary']['changed']--;
					$report['rows'][] = $row;
					continue;
				}
				if ( $content_changed ) {
					$result = wp_update_post(
						array(
							'ID' => $post->ID,
							'post_content' => wp_slash( $after ),
						),
						true
					);
					if ( is_wp_error( $result ) ) {
						$row['status'] = 'error';
						$row['error'] = $result->get_error_message();
						$report['summary']['changed']--;
						$report['summary']['error']++;
						$report['rows'][] = $row;
						continue;
					}
				}
				foreach ( $meta_changes as $k => $v ) {
					update_post_meta( $post->ID, $k, wp_slash( $v ) );
				}
			}
			$report['rows'][] = $row;
		}

		if ( ! $dry_run ) {
			wp_defer_term_counting( false );
			wp_defer_comment_counting( false );
			if ( $backup['posts'] || $backup['meta'] ) {
				self::save_backup( $backup );
				$report['backup_id'] = $report['run_id'];
			}
		}
		$report['finished'] = gmdate( 'c' );
		self::save_report( $report );
		if ( ! $dry_run && $report['summary']['changed'] > 0 ) {
			self::purge_cache();
		}
		return $report;
	}

	/**
	 * ذخیرهٔ پشتیبان (حداکثر SA_GL_KEEP_RUNS نسخه).
	 *
	 * @param array $backup دادهٔ پشتیبان.
	 * @return bool
	 */
	private static function save_backup( $backup ) {
		$ok = update_option( 'sa_gl_backup_' . $backup['run_id'], $backup, false );
		self::prune_runs( 'sa_gl_backup_' );
		return $ok || get_option( 'sa_gl_backup_' . $backup['run_id'] ) !== false;
	}

	/**
	 * ذخیرهٔ گزارش.
	 *
	 * @param array $report گزارش.
	 * @return void
	 */
	private static function save_report( $report ) {
		update_option( 'sa_gl_report_last', $report, false );
		update_option( 'sa_gl_report_' . $report['run_id'], $report, false );
		self::prune_runs( 'sa_gl_report_' );
	}

	/**
	 * حذف نسخه‌های قدیمی‌تر از سقف.
	 *
	 * @param string $prefix پیشوند گزینه.
	 * @return void
	 */
	private static function prune_runs( $prefix ) {
		global $wpdb;
		$names = $wpdb->get_col( // phpcs:ignore WordPress.DB.DirectDatabaseQuery.DirectQuery, WordPress.DB.DirectDatabaseQuery.NoCaching -- نگه‌داری سقف نسخه‌های خودِ افزونه.
			$wpdb->prepare( "SELECT option_name FROM {$wpdb->options} WHERE option_name LIKE %s ORDER BY option_name ASC", $prefix . '%' )
		);
		$names = array_values( (array) $names );
		while ( count( $names ) > SA_GL_KEEP_RUNS ) {
			$old = array_shift( $names );
			delete_option( $old );
		}
	}

	/**
	 * بازگردانی یک اجرا.
	 *
	 * @param string $run_id شناسهٔ اجرا.
	 * @return array نتیجه.
	 */
	public static function rollback( $run_id ) {
		$backup = get_option( 'sa_gl_backup_' . $run_id, false );
		if ( ! is_array( $backup ) || empty( $backup['posts'] ) ) {
			return array( 'ok' => false, 'message' => 'پشتیبانی برای این اجرا پیدا نشد.' );
		}
		// پشتیبان از وضع فعلی پیش از بازگردانی.
		$cur = array(
			'run_id' => gmdate( 'Ymd-His' ) . '-pre-rollback',
			'created' => gmdate( 'c' ),
			'posts' => array(),
			'meta' => array(),
		);
		$restored = 0;
		foreach ( (array) $backup['posts'] as $id => $row ) {
			$post = get_post( (int) $id );
			if ( ! $post ) {
				continue;
			}
			$cur['posts'][ $id ] = array(
				'title' => get_the_title( $post ),
				'content' => (string) $post->post_content,
				'hash' => md5( (string) $post->post_content ),
			);
			$res = wp_update_post(
				array(
					'ID' => (int) $id,
					'post_content' => wp_slash( (string) $row['content'] ),
				),
				true
			);
			if ( ! is_wp_error( $res ) ) {
				$restored++;
			}
		}
		foreach ( (array) ( isset( $backup['meta'] ) ? $backup['meta'] : array() ) as $key => $row ) {
			list( $id, $meta_key ) = explode( ':', $key, 2 );
			$cur['meta'][ $key ] = array(
				'old' => (string) get_post_meta( (int) $id, $meta_key, true ),
				'new' => (string) $row['old'],
			);
			if ( '' === trim( (string) $row['old'] ) ) {
				delete_post_meta( (int) $id, $meta_key );
			} else {
				update_post_meta( (int) $id, $meta_key, wp_slash( (string) $row['old'] ) );
			}
		}
		self::save_backup( $cur );
		self::purge_cache();
		return array( 'ok' => true, 'message' => $restored . ' نوشته بازگردانده شد.', 'restored' => $restored );
	}

	/**
	 * پاک‌سازی کش.
	 *
	 * @return void
	 */
	private static function purge_cache() {
		if ( function_exists( 'clean_post_cache' ) ) {
			// کش همهٔ نوشته‌ها در پایان اجرا توسط وردپرس تازه می‌شود؛ اینجا فقط term/meta defer برگردانده شده است.
		}
		if ( function_exists( 'wp_cache_flush' ) ) {
			wp_cache_flush();
		}
	}

	/* ------------------------------------------------------------------ */
	/* صفحهٔ مدیریت                                                        */
	/* ------------------------------------------------------------------ */

	/**
	 * ثبت منو.
	 *
	 * @return void
	 */
	public static function admin_menu() {
		add_management_page(
			'اصلاح لینک‌های راهنماها',
			'اصلاح لینک‌های راهنماها',
			'manage_options',
			'sa-guide-links-fix',
			array( __CLASS__, 'render_page' )
		);
	}

	/**
	 * پردازش کنش‌ها.
	 *
	 * @return void
	 */
	public static function handle_actions() {
		if ( ! isset( $_POST['sa_gl_action'] ) || ! current_user_can( 'manage_options' ) ) {
			return;
		}
		check_admin_referer( 'sa_gl_run' );
		$action = sanitize_text_field( wp_unslash( $_POST['sa_gl_action'] ) );
		if ( 'preview' === $action ) {
			self::run( true );
		} elseif ( 'apply' === $action ) {
			self::run( false );
		} elseif ( 'rollback' === $action ) {
			$run_id = isset( $_POST['sa_gl_run_id'] ) ? sanitize_text_field( wp_unslash( $_POST['sa_gl_run_id'] ) ) : '';
			if ( '' !== $run_id ) {
				self::rollback( $run_id );
			}
		}
		wp_safe_redirect( admin_url( 'tools.php?page=sa-guide-links-fix' ) );
		exit;
	}

	/**
	 * رندر صفحه.
	 *
	 * @return void
	 */
	public static function render_page() {
		$report = get_option( 'sa_gl_report_last', false );
		$backup_id = ( $report && ! empty( $report['backup_id'] ) ) ? $report['backup_id'] : '';
		echo '<div class="wrap"><h1>اصلاح یک‌بارهٔ لینک‌سازی داخلی راهنماها</h1>';
		echo '<p>اصلاح نشانی راهنماها به مسیر نهایی <code>/travel-guide/</code>، نامک‌های قدیمی شهرستان، لینک‌های ریدایرکت، حذف لینک دیدنیِ منتشرنشده، بلوک «راهنماهای مرتبط»، FAQ و OG — با پشتیبان و بازگردانی.</p>';

		echo '<form method="post">';
		wp_nonce_field( 'sa_gl_run' );
		echo '<p><button class="button" name="sa_gl_action" value="preview">پیش‌نمایش (بدون تغییر)</button> ';
		echo '<button class="button button-primary" name="sa_gl_action" value="apply">اعمال اصلاح</button></p>';
		echo '</form>';

		if ( $backup_id ) {
			echo '<form method="post" onsubmit="return confirm(\'بازگردانی این اجرا؟\');">';
			wp_nonce_field( 'sa_gl_run' );
			echo '<input type="hidden" name="sa_gl_run_id" value="' . esc_attr( $backup_id ) . '">';
			echo '<p><button class="button" name="sa_gl_action" value="rollback">بازگردانی آخرین اجرا (' . esc_html( $backup_id ) . ')</button></p>';
			echo '</form>';
		}

		if ( is_array( $report ) ) {
			$s = isset( $report['summary'] ) ? $report['summary'] : array();
			echo '<h2>آخرین گزارش</h2><p>اجرا: ' . esc_html( isset( $report['run_id'] ) ? $report['run_id'] : '' )
				. ' · حالت: ' . ( ! empty( $report['dry_run'] ) ? 'پیش‌نمایش' : 'اعمال' ) . '</p>';
			echo '<table class="widefat striped"><tbody>';
			foreach ( array( 'scanned' => 'اسکن‌شده', 'changed' => 'تغییرکرده', 'no_change' => 'بدون تغییر', 'rewritten' => 'لینک اصلاح‌شده', 'unwrapped' => 'لینک حذف‌شده', 'related' => 'بلوک مرتبط', 'faq_added' => 'FAQ افزوده', 'og_added' => 'OG افزوده', 'error' => 'خطا' ) as $k => $label ) {
				echo '<tr><th>' . esc_html( $label ) . '</th><td>' . esc_html( isset( $s[ $k ] ) ? $s[ $k ] : 0 ) . '</td></tr>';
			}
			echo '</tbody></table>';
			if ( ! empty( $report['rows'] ) ) {
				echo '<h3>جزئیات (تغییرکرده‌ها)</h3><table class="widefat striped"><thead><tr><th>نوشته</th><th>نوع</th><th>لینک</th><th>حذف</th><th>مرتبط</th><th>FAQ</th><th>OG</th></tr></thead><tbody>';
				foreach ( $report['rows'] as $row ) {
					echo '<tr><td>' . esc_html( isset( $row['title'] ) ? $row['title'] : '' ) . ' <code>' . esc_html( isset( $row['slug'] ) ? $row['slug'] : '' ) . '</code></td>'
						. '<td>' . esc_html( isset( $row['type'] ) ? $row['type'] : '' ) . '</td>'
						. '<td>' . esc_html( isset( $row['rewritten'] ) ? $row['rewritten'] : 0 ) . '</td>'
						. '<td>' . esc_html( isset( $row['unwrapped'] ) ? $row['unwrapped'] : 0 ) . '</td>'
						. '<td>' . esc_html( isset( $row['related'] ) ? $row['related'] : 0 ) . '</td>'
						. '<td>' . esc_html( isset( $row['faq'] ) ? $row['faq'] : 0 ) . '</td>'
						. '<td>' . esc_html( isset( $row['og'] ) ? $row['og'] : 0 ) . '</td></tr>';
				}
				echo '</tbody></table>';
			}
		}
		echo '</div>';
	}
}

add_action( 'admin_menu', array( 'SA_Guide_Links_Fix', 'admin_menu' ) );
add_action( 'admin_init', array( 'SA_Guide_Links_Fix', 'handle_actions' ) );

/**
 * فعال‌سازی: پیش‌نمایش خودکار (بدون تغییر).
 *
 * @return void
 */
function sa_gl_activate() {
	if ( class_exists( 'SA_Guide_Links_Fix' ) ) {
		SA_Guide_Links_Fix::run( true );
	}
}
register_activation_hook( __FILE__, 'sa_gl_activate' );

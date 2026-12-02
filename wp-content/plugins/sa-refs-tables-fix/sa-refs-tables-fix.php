<?php
/**
 * Plugin Name:       پاک‌سازی یک‌بارهٔ شمارهٔ پانویس‌ها و جدول‌ها (سرزمین آریان)
 * Plugin URI:        https://github.com/sarzaminaryan-arch/S.A.1
 * Description:       افزونهٔ یک‌بارمصرف (دستور مالک، ۲ دسامبر ۲۰۲۶): نشانگرهای پانویسِ درون‌متن (اعداد ریزِ بالانویس مثل «۳» که قالب از `<sup class="sa-cite">` می‌سازد) را از کل سایت برمی‌دارد، لینک بیرونیِ آزادِ بدنه را به متن ساده تبدیل می‌کند تا قالب دوباره نشانگر نسازد، و هر جدول داخل مقالات را به فهرست گلوله‌ای (قاعدهٔ «هیچ جدولی» در قالب شهرستان v3) تبدیل می‌کند یا حذف می‌کند. پیش از هر نوشتن پشتیبان کامل؛ گزارش before/after؛ بازگردانی یک‌کلیکی؛ idempotent.
 * Version:           1.0.0
 * Author:            Sarzaminaryan
 * Author URI:        https://sarzaminaryan.ir/
 * Text Domain:       sa-refs-tables-fix
 * Requires at least: 6.0
 * Requires PHP:      7.4
 *
 * @package SA_Refs_Tables_Fix
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'SA_RT_VERSION', '1.0.0' );
define( 'SA_RT_MAX_DROP_PCT', 70.0 );
define( 'SA_RT_KEEP_RUNS', 3 );

/**
 * موتور پاک‌سازی + لایهٔ اجرا/پشتیبان/گزارش.
 *
 * سه کار، به همین ترتیب:
 *  ۱) حذف `<sup>`هایی که متنشان فقط رقم است (پانویس) — با هر class یا بدون class،
 *     و همچنین نمونهٔ HTML-escape‌شدهٔ `&lt;sup&gt;…&lt;/sup&gt;` که در چند صفحهٔ
 *     شهرستان به‌صورت متنِ خام مانده بود. `<sup>`های غیرعددی (مثل «م²») دست‌نخورده می‌مانند.
 *  ۲) تبدیل لینک بیرونیِ آزادِ بدنه به متن ساده. قالب در `sa_citations_filter()` هر
 *     لینک بیرونی را در زمان رندر به «متن + نشانگر پانویس» تبدیل می‌کند؛ اگر لینک را
 *     در دیتابیس نگه داریم، نشانگرها برمی‌گردند. لینک‌های `rel="license"`، هر چیزی داخل
 *     `<figcaption>` (کریدیت عکس) و `div.sa-source-boxes` (قرص‌های منبع) محافظت می‌شوند.
 *  ۳) جدول → فهرست گلوله‌ای (`list`) یا حذف کامل (`remove`). بلوک گوتنبرگ
 *     (`<!-- wp:table -->` + `figure.wp-block-table`) هم با خودِ جدول می‌رود.
 *
 * هر تابع موتور مستقل از وردپرس است تا با `tests/test-engine.php` در CLI سنجیده شود.
 */
final class SA_Refs_Tables_Fix {

	const TARGET_TYPES = array( 'post', 'page', 'province', 'city', 'attraction', 'travel_route', 'local_food', 'souvenir', 'guide' );

	const TARGET_STATUSES = array( 'publish', 'draft', 'pending', 'private', 'future' );

	const TABLE_MODES = array( 'list', 'remove' );

	/* ------------------------------------------------------------------ */
	/* ابزارهای متنی                                                      */
	/* ------------------------------------------------------------------ */

	/**
	 * متن سادهٔ یک قطعهٔ HTML (بدون تگ، با رمزگشایی موجودیت‌ها).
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
	 * آیا درون‌مایهٔ یک `<sup>` فقط رقم (پانویس) است؟
	 *
	 * الگو: ۱ تا ۳ رقم فارسی/لاتینی، با جداکنندهٔ اختیاری («۱,۲» یا «۳ -» یا «[۴]»).
	 *
	 * @param string $inner درون‌مایهٔ `<sup>`.
	 * @return bool
	 */
	public static function is_digit_only_sup( $inner ) {
		$text = self::plain_text( $inner );
		if ( '' === $text ) {
			return false;
		}
		// فقط رقم و جداکننده‌های پانویس («[۳]»، «۱,۲»، «۲ -»، «۳)»)؛ هر حرف دیگر ⇒ دست نزن.
		if ( ! preg_match( '/^[0-9۰-۹\[\]\(\)\-–—,.،: \t]+$/u', $text ) || ! preg_match( '/[0-9۰-۹]/u', $text ) ) {
			return false;
		}
		// اندازهٔ پانویس: حداکثر ۳ رقم، تا سالِ بالانویس («۱۴۰۵») پانویس خوانده نشود.
		return preg_match_all( '/[0-9۰-۹]/u', $text ) <= 3;
	}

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
	 * آیا نشانی بیرونی است؟ (http/https و میزبان متفاوت از سایت).
	 *
	 * @param string $url       نشانی.
	 * @param string $home_host میزبان سایت.
	 * @return bool
	 */
	public static function is_external_url( $url, $home_host ) {
		$url = trim( (string) $url );
		if ( ! preg_match( '#^https?://#i', $url ) ) {
			return false;
		}
		$host = strtolower( (string) parse_url( $url, PHP_URL_HOST ) );
		if ( '' === $host ) {
			return false;
		}
		if ( '' !== $home_host && ( $host === $home_host || substr( $host, -strlen( '.' . $home_host ) ) === '.' . $home_host ) ) {
			return false;
		}
		return true;
	}

	/* ------------------------------------------------------------------ */
	/* محافظت از قطعه‌های نباید‌دست‌خوردنی                                 */
	/* ------------------------------------------------------------------ */

	/**
	 * `<figcaption>` و `div.sa-source-boxes` را با نشانگر جایگزین می‌کند.
	 *
	 * @param string   $html  محتوا.
	 * @param array[]  $store انبار قطعه‌های محافظت‌شده (با ارجاع).
	 * @return string
	 */
	public static function mask_protected( $html, &$store ) {
		$store = array();
		$out   = preg_replace_callback(
			'#<figcaption\b[^>]*>.*?</figcaption\s*>|<div\b[^>]*class=(["\'])[^"\']*\bsa-source-boxes\b[^"\']*\1[^>]*>(?:(?!<div\b).)*?</div\s*>#is',
			static function ( $m ) use ( &$store ) {
				$store[] = $m[0];
				return "\x02" . ( count( $store ) - 1 ) . "\x03";
			},
			(string) $html
		);
		return is_string( $out ) ? $out : (string) $html;
	}

	/**
	 * بازگردانی نشانگرها به قطعه‌های اصلی.
	 *
	 * @param string  $html  محتوای نشانه‌گذاری‌شده.
	 * @param array[] $store انبار.
	 * @return string
	 */
	public static function unmask_protected( $html, $store ) {
		if ( empty( $store ) ) {
			return $html;
		}
		$out = preg_replace_callback(
			'/\x02(\d+)\x03/',
			static function ( $m ) use ( $store ) {
				$i = (int) $m[1];
				return isset( $store[ $i ] ) ? $store[ $i ] : '';
			},
			(string) $html
		);
		return is_string( $out ) ? $out : (string) $html;
	}

	/* ------------------------------------------------------------------ */
	/* ۱) نشانگرهای پانویس                                                */
	/* ------------------------------------------------------------------ */

	/**
	 * حذف `<sup>`های فقط‌رقمی (و نمونهٔ escape‌شدهٔ آن‌ها).
	 *
	 * @param string $html  محتوا.
	 * @param int    $count شمارش حذف‌شده‌ها (با ارجاع).
	 * @return string
	 */
	public static function strip_sups( $html, &$count = 0 ) {
		$count = 0;
		$html  = (string) $html;
		if ( false === stripos( $html, '<sup' ) && false === stripos( $html, '&lt;sup' ) ) {
			return $html;
		}
		// نشانگرِ حذف‌شده با \x04 جایگزین می‌شود تا بتوان الگوهای کنارش را دقیق پرداخت کرد.
		$out = preg_replace_callback(
			'#<sup\b[^>]*>(.*?)</sup>#is',
			static function ( $m ) use ( &$count ) {
				if ( self::is_digit_only_sup( $m[1] ) ) {
					$count++;
					return "\x04";
				}
				return $m[0];
			},
			$html
		);
		if ( is_string( $out ) ) {
			$html = $out;
		}
		$out = preg_replace_callback(
			'#&lt;sup\b[^>]*?&gt;(.*?)&lt;/sup&gt;#is',
			static function ( $m ) use ( &$count ) {
				if ( self::is_digit_only_sup( $m[1] ) ) {
					$count++;
					return "\x04";
				}
				return $m[0];
			},
			$html
		);
		if ( is_string( $out ) ) {
			$html = $out;
		}
		if ( $count > 0 ) {
			// «است. <sup>۱</sup>.» ← «است.» (نقطهٔ دوم فقط برای بستن جمله پس از شماره بود).
			$html = (string) preg_replace( '/([.!?؟])[ \t]*\x04[ \t]*([.!?؟])/u', '$1', $html );
			// «است. <sup>۱</sup> و» ← «است. و» (فاصلهٔ پیش از نشانگر کنار نقطه نمی‌ماند).
			$html = (string) preg_replace( '/([.!?؟])[ \t]+\x04/u', '$1', $html );
		}
		$html = str_replace( "\x04", '', $html );
		return $html;
	}

	/* ------------------------------------------------------------------ */
	/* ۲) لینک بیرونیِ آزاد                                               */
	/* ------------------------------------------------------------------ */

	/**
	 * لینک بیرونیِ آزاد → متن لنگر (بدون تگ `<a>`).
	 *
	 * @param string $html      محتوا.
	 * @param string $home_host میزبان سایت.
	 * @param int    $count     شمارش (با ارجاع).
	 * @return string
	 */
	public static function unwrap_external_links( $html, $home_host, &$count = 0 ) {
		$count = 0;
		$html  = (string) $html;
		if ( false === stripos( $html, '<a' ) ) {
			return $html;
		}
		$out = preg_replace_callback(
			'#<a\b([^>]*)href=(["\'])([^"\']+)\2([^>]*)>(.*?)</a>#is',
			static function ( $m ) use ( $home_host, &$count ) {
				$attrs = $m[1] . $m[4];
				if ( preg_match( '#rel=(["\'])[^"\']*\blicense\b#i', $attrs ) ) {
					return $m[0];
				}
				if ( ! self::is_external_url( $m[3], $home_host ) ) {
					return $m[0];
				}
				$count++;
				return $m[5];
			},
			$html
		);
		return is_string( $out ) ? $out : $html;
	}

	/* ------------------------------------------------------------------ */
	/* ۳) جدول‌ها                                                         */
	/* ------------------------------------------------------------------ */

	/**
	 * درون‌مایهٔ یک سلول را به متن درون‌خطی تمیز تبدیل می‌کند.
	 *
	 * @param string $inner درون‌مایهٔ `<td>`/`<th>`.
	 * @return string
	 */
	public static function normalize_cell( $inner ) {
		$t = (string) $inner;
		$t = preg_replace( '/<!--.*?-->/s', '', $t );
		$t = preg_replace( '#</p\s*>\s*<p\b[^>]*>#i', '<br>', (string) $t );
		$t = preg_replace( '#<br\s*/?>#i', '؛ ', (string) $t );
		$t = preg_replace( '#</?(p|div|ul|ol|figure|figcaption|table|thead|tbody|tfoot|tr|td|th)\b[^>]*>#i', '', (string) $t );
		$t = preg_replace( '#<li\b[^>]*>#i', '', (string) $t );
		$t = preg_replace( '#</li\s*>#i', '؛ ', (string) $t );
		$t = preg_replace( '/[ \t\r\n]+/', ' ', (string) $t );
		$t = trim( rtrim( trim( (string) $t ), '؛' ) );
		return '' === self::plain_text( $t ) ? '' : $t;
	}

	/**
	 * ردیف‌های جدول → متن هر مورد فهرست.
	 *
	 * قالب: **سلول نخست**: سلول دوم — سلول سوم … (سلول‌های خالی رد می‌شوند).
	 * ردیف سرستون (همهٔ سلول‌ها `<th>`) به فهرست نمی‌رود.
	 *
	 * @param string $table_html HTML جدول.
	 * @return array<int,string> موارد.
	 */
	public static function table_items( $table_html ) {
		if ( ! preg_match_all( '#<tr\b[^>]*>(.*?)</tr>#is', (string) $table_html, $rows ) ) {
			return array();
		}
		$table = array();
		foreach ( $rows[1] as $tr ) {
			if ( ! preg_match_all( '#<(t[dh])\b[^>]*>(.*?)</\1>#is', $tr, $cells, PREG_SET_ORDER ) ) {
				continue;
			}
			$parsed = array();
			foreach ( $cells as $c ) {
				$v = self::normalize_cell( $c[2] );
				if ( '' !== $v ) {
					$parsed[] = array( strtolower( $c[1] ), $v );
				}
			}
			if ( $parsed ) {
				$table[] = $parsed;
			}
		}
		if ( ! $table ) {
			return array();
		}
		$start = 0;
		if ( count( $table ) > 1 ) {
			$all_th = true;
			foreach ( $table[0] as $c ) {
				if ( 'th' !== $c[0] ) {
					$all_th = false;
					break;
				}
			}
			if ( $all_th ) {
				$start = 1;
			}
		}
		$items = array();
		for ( $i = $start; $i < count( $table ); $i++ ) {
			$vals = array();
			foreach ( $table[ $i ] as $c ) {
				$vals[] = $c[1];
			}
			$first = $vals[0];
			if ( ! preg_match( '#^<(strong|b)\b#i', $first ) ) {
				$first = '<strong>' . $first . '</strong>';
			}
			$rest   = array_slice( $vals, 1 );
			$items[] = $first . ( $rest ? ': ' . implode( ' — ', $rest ) : '' );
		}
		return $items;
	}

	/**
	 * جدول‌ها → فهرست گلوله‌ای یا حذف.
	 *
	 * @param string $html محتوا.
	 * @param string $mode `list` یا `remove`.
	 * @param array  $stat شمارش‌ها (با ارجاع): converted، removed.
	 * @return string
	 */
	public static function tables_to_lists( $html, $mode, &$stat = null ) {
		$stat = array( 'converted' => 0, 'removed' => 0 );
		$html = (string) $html;
		if ( false === stripos( $html, '<table' ) ) {
			return $html;
		}
		$out = preg_replace_callback(
			'#(?:<!--\s*wp:table\b[^>]*-->\s*)?(?:<figure\b(?=[^>]*\bwp-block-table\b)[^>]*>\s*)?<table\b[^>]*>.*?</table>(?:\s*<figcaption\b[^>]*>.*?</figcaption\s*>)?(?:\s*</figure\s*>)?(?:\s*<!--\s*/wp:table\s*-->)?#is',
			static function ( $m ) use ( $mode, &$stat ) {
				if ( 'remove' === $mode ) {
					$stat['removed']++;
					return '';
				}
				$items = self::table_items( $m[0] );
				if ( ! $items ) {
					$stat['removed']++;
					return '';
				}
				$stat['converted']++;
				$lis = '';
				foreach ( $items as $item ) {
					$lis .= '<!-- wp:list-item --><li>' . $item . '</li><!-- /wp:list-item -->';
				}
				return '<!-- wp:list --><ul class="wp-block-list">' . $lis . '</ul><!-- /wp:list -->';
			},
			$html
		);
		return is_string( $out ) ? $out : $html;
	}

	/**
	 * تیترهایی که تا تیترِ هم‌سطح یا بالاترِ بعدی هیچ محتوای دیدنی ندارند حذف می‌شوند
	 * (فقط در حالت `remove`، تا تیترِ «مشخصات کلی» تنها نماند).
	 *
	 * @param string $html  محتوا.
	 * @param int    $count شمارش (با ارجاع).
	 * @return string
	 */
	public static function remove_empty_headings( $html, &$count = 0 ) {
		$count = 0;
		$html  = (string) $html;
		if ( ! preg_match_all( '/(?:<!--\s*wp:heading\b[^>]*-->\s*)?<h([2-6])\b[^>]*>.*?<\/h\1>(?:\s*<!--\s*\/wp:heading\s*-->)?/is', $html, $hm, PREG_SET_ORDER | PREG_OFFSET_CAPTURE ) ) {
			return $html;
		}
		$n   = count( $hm );
		$out = '';
		$pos = 0;
		foreach ( $hm as $j => $h ) {
			$level = (int) $h[1][0];
			$start = (int) $h[0][1];
			$end   = $start + strlen( $h[0][0] );
			$next  = strlen( $html );
			for ( $k = $j + 1; $k < $n; $k++ ) {
				if ( (int) $hm[ $k ][1][0] <= $level ) {
					$next = (int) $hm[ $k ][0][1];
					break;
				}
			}
			$segment = substr( $html, $end, $next - $end );
			$out    .= substr( $html, $pos, $start - $pos );
			if ( '' === self::plain_text( preg_replace( '/<!--.*?-->/s', '', $segment ) ) ) {
				$count++;
				$pos = $end;
				continue;
			}
			$out .= $h[0][0];
			$pos  = $end;
		}
		$out .= substr( $html, $pos );
		return $out;
	}

	/* ------------------------------------------------------------------ */
	/* موتور کامل                                                         */
	/* ------------------------------------------------------------------ */

	/**
	 * پاک‌سازی کامل یک محتوا.
	 *
	 * @param string $html      محتوا.
	 * @param string $mode      حالت جدول: `list` (پیش‌فرض) یا `remove`.
	 * @param string $home_host میزبان سایت (برای تشخیص لینک داخلی).
	 * @return array{0:string,1:array<string,int>} محتوای تمیز و شمارش‌ها.
	 */
	public static function clean( $html, $mode = 'list', $home_host = '' ) {
		$html  = (string) $html;
		$mode  = in_array( $mode, self::TABLE_MODES, true ) ? $mode : 'list';
		$store = array();
		$work  = self::mask_protected( $html, $store );

		$stats = array(
			'sups'             => 0,
			'links_unwrapped'  => 0,
			'tables_converted' => 0,
			'tables_removed'   => 0,
			'headings_removed' => 0,
		);

		$work = self::strip_sups( $work, $stats['sups'] );
		$work = self::unwrap_external_links( $work, $home_host, $stats['links_unwrapped'] );

		$tstat = array();
		$work  = self::tables_to_lists( $work, $mode, $tstat );
		$stats['tables_converted'] = (int) $tstat['converted'];
		$stats['tables_removed']   = (int) $tstat['removed'];

		if ( 'remove' === $mode && $stats['tables_removed'] > 0 ) {
			$work = self::remove_empty_headings( $work, $stats['headings_removed'] );
			$work = (string) preg_replace( '/\n{3,}/', "\n\n", (string) $work );
		}

		$work = self::unmask_protected( $work, $store );
		if ( ! is_string( $work ) || '' === trim( $work ) ) {
			return array( $html, array_fill_keys( array_keys( $stats ), 0 ) );
		}
		return array( $work, $stats );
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

	/* ------------------------------------------------------------------ */
	/* لایهٔ اجرا: اسکن، اعمال، پشتیبان، بازگردانی                         */
	/* ------------------------------------------------------------------ */

	/**
	 * همهٔ نوشته‌های هدف.
	 *
	 * @return array<int,WP_Post>
	 */
	private static function target_posts() {
		$q = new WP_Query(
			array(
				'post_type'              => self::TARGET_TYPES,
				'post_status'            => self::TARGET_STATUSES,
				'posts_per_page'         => -1,
				'orderby'                => 'ID',
				'order'                  => 'ASC',
				'no_found_rows'          => true,
				'update_post_term_cache' => false,
				'update_post_meta_cache' => false,
			)
		);
		return $q->posts;
	}

	/**
	 * اسکن/اعمال روی همهٔ نوشته‌های هدف.
	 *
	 * @param bool   $dry_run فقط گزارش؟
	 * @param string $mode    حالت جدول.
	 * @return array گزارش.
	 */
	public static function run( $dry_run, $mode = 'list' ) {
		$mode   = in_array( $mode, self::TABLE_MODES, true ) ? $mode : 'list';
		$report = array(
			'run_id'     => gmdate( 'Ymd-His' ),
			'plugin'     => 'sa-refs-tables-fix ' . SA_RT_VERSION,
			'dry_run'    => (bool) $dry_run,
			'table_mode' => $mode,
			'started'    => gmdate( 'c' ),
			'summary'    => array(
				'scanned'             => 0,
				'changed'             => 0,
				'no_change'           => 0,
				'skip_empty'          => 0,
				'skip_drop'           => 0,
				'error'               => 0,
				'sups'                => 0,
				'links_unwrapped'     => 0,
				'tables_converted'    => 0,
				'tables_removed'      => 0,
				'headings_removed'    => 0,
			),
			'rows'       => array(),
			'backup_id'  => null,
		);

		$backup = array(
			'run_id'  => $report['run_id'],
			'created' => gmdate( 'c' ),
			'mode'    => $mode,
			'posts'   => array(),
		);

		$home = self::home_host();
		if ( ! $dry_run ) {
			@set_time_limit( 300 ); // phpcs:ignore WordPress.PHP.NoSilencedErrors.Discouraged -- ممکن است روی هاست غیرفعال باشد.
			wp_defer_term_counting( true );
			wp_defer_comment_counting( true );
		}

		foreach ( self::target_posts() as $post ) {
			$report['summary']['scanned']++;
			$before = (string) $post->post_content;
			list( $after, $stats ) = self::clean( $before, $mode, $home );

			$row = array(
				'id'                => (int) $post->ID,
				'type'              => $post->post_type,
				'status'            => $post->post_status,
				'slug'              => $post->post_name,
				'title'             => get_the_title( $post ),
				'permalink'         => get_permalink( $post ),
				'sups'              => (int) $stats['sups'],
				'links_unwrapped'   => (int) $stats['links_unwrapped'],
				'tables_converted'  => (int) $stats['tables_converted'],
				'tables_removed'    => (int) $stats['tables_removed'],
				'headings_removed'  => (int) $stats['headings_removed'],
				'words_before'      => self::word_count( $before ),
				'words_after'       => self::word_count( $after ),
			);

			if ( $after === $before ) {
				$row['status'] = 'no-change';
				$report['summary']['no_change']++;
				continue;
			}
			if ( '' === trim( $after ) ) {
				$row['status'] = 'skip-empty';
				$report['summary']['skip_empty']++;
				$report['rows'][] = $row;
				continue;
			}

			foreach ( array( 'sups', 'links_unwrapped', 'tables_converted', 'tables_removed', 'headings_removed' ) as $k ) {
				$report['summary'][ $k ] += (int) $stats[ $k ];
			}

			$drop_pct      = ( $row['words_before'] > 0 ) ? ( 100.0 * ( $row['words_before'] - $row['words_after'] ) / $row['words_before'] ) : 0.0;
			$row['drop_pct'] = round( $drop_pct, 2 );
			if ( $drop_pct > SA_RT_MAX_DROP_PCT ) {
				$row['status'] = 'skip-drop';
				$report['summary']['skip_drop']++;
				$report['rows'][] = $row;
				continue;
			}

			$row['status'] = $dry_run ? 'ready' : 'changed';
			$report['summary']['changed']++;

			if ( ! $dry_run ) {
				$backup['posts'][ $post->ID ] = array(
					'title'    => $row['title'],
					'content'  => $before,
					'hash'     => md5( $before ),
					'new_hash' => md5( $after ),
					'stats'    => $stats,
				);
				// پشتیبان پیش از نوشتن؛ اگر ذخیره نشود، نوشتن انجام نمی‌شود.
				if ( ! self::save_backup( $backup ) ) {
					$row['status'] = 'skip-backup-failed';
					$report['summary']['changed']--;
					$report['rows'][] = $row;
					continue;
				}
				$result = wp_update_post(
					array(
						'ID'           => $post->ID,
						'post_content' => wp_slash( $after ),
					),
					true
				);
				if ( is_wp_error( $result ) ) {
					$row['status'] = 'error';
					$row['error']  = $result->get_error_message();
					$report['summary']['changed']--;
					$report['summary']['error']++;
				}
			}
			$report['rows'][] = $row;
		}

		if ( ! $dry_run ) {
			wp_defer_term_counting( false );
			wp_defer_comment_counting( false );
			if ( $backup['posts'] ) {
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
	 * ذخیرهٔ پشتیبان (حداکثر SA_RT_KEEP_RUNS نسخه).
	 *
	 * @param array $backup دادهٔ پشتیبان.
	 * @return bool
	 */
	private static function save_backup( $backup ) {
		$ok = update_option( 'sa_rt_backup_' . $backup['run_id'], $backup, false );
		self::prune_runs( 'sa_rt_backup_' );
		return $ok || get_option( 'sa_rt_backup_' . $backup['run_id'] ) !== false;
	}

	/**
	 * ذخیرهٔ گزارش.
	 *
	 * @param array $report گزارش.
	 * @return void
	 */
	private static function save_report( $report ) {
		update_option( 'sa_rt_report_' . $report['run_id'], $report, false );
		update_option( 'sa_rt_report_last', $report['run_id'], false );
		self::prune_runs( 'sa_rt_report_' );
	}

	/**
	 * نگه‌داری فقط چند نسخهٔ آخر.
	 *
	 * @param string $prefix پیشوند گزینه‌ها.
	 * @return void
	 */
	private static function prune_runs( $prefix ) {
		global $wpdb;
		$ids = $wpdb->get_col( // phpcs:ignore WordPress.DB.DirectDatabaseQuery.DirectQuery, WordPress.DB.DirectDatabaseQuery.NoCaching -- نگه‌داری گزینه‌های خودِ افزونه.
			$wpdb->prepare(
				"SELECT option_name FROM {$wpdb->options} WHERE option_name LIKE %s ORDER BY option_name DESC",
				$wpdb->esc_like( $prefix ) . '%'
			)
		);
		foreach ( array_slice( (array) $ids, SA_RT_KEEP_RUNS ) as $name ) {
			delete_option( $name );
		}
	}

	/**
	 * بازگردانی یک اجرا (فقط نوشته‌هایی که پس از اعمال دست نخورده‌اند).
	 *
	 * @param string $run_id شناسهٔ اجرا.
	 * @return array گزارش بازگردانی.
	 */
	public static function rollback( $run_id ) {
		$backup = get_option( 'sa_rt_backup_' . $run_id );
		$out    = array(
			'run_id'  => $run_id,
			'created' => gmdate( 'c' ),
			'rows'    => array(),
		);
		if ( ! is_array( $backup ) || empty( $backup['posts'] ) ) {
			$out['error'] = 'backup-not-found';
			return $out;
		}
		@set_time_limit( 300 ); // phpcs:ignore WordPress.PHP.NoSilencedErrors.Discouraged
		foreach ( $backup['posts'] as $pid => $b ) {
			$post = get_post( (int) $pid );
			if ( ! $post ) {
				$out['rows'][] = array( 'id' => (int) $pid, 'status' => 'missing' );
				continue;
			}
			if ( md5( $post->post_content ) !== $b['hash'] && md5( $post->post_content ) !== $b['new_hash'] ) {
				$out['rows'][] = array( 'id' => (int) $pid, 'title' => $b['title'], 'status' => 'skipped-changed' );
				continue;
			}
			wp_update_post(
				array(
					'ID'           => (int) $pid,
					'post_content' => wp_slash( $b['content'] ),
				),
				true
			);
			$out['rows'][] = array( 'id' => (int) $pid, 'title' => $b['title'], 'status' => 'restored' );
		}
		update_option( 'sa_rt_rollback_last', $out, false );
		self::purge_cache();
		return $out;
	}

	/**
	 * پاک‌سازی کش پس از تغییر.
	 *
	 * @return void
	 */
	private static function purge_cache() {
		wp_cache_flush();
		if ( defined( 'LSCWP_V' ) ) {
			do_action( 'litespeed_purge_all' );
		}
	}

	/* ------------------------------------------------------------------ */
	/* رابط مدیریت                                                        */
	/* ------------------------------------------------------------------ */

	/**
	 * ثبت منوی ابزارها.
	 *
	 * @return void
	 */
	public static function admin_menu() {
		add_management_page(
			'پاک‌سازی یک‌بارهٔ پانویس‌ها و جدول‌ها',
			'پاک‌سازی یک‌بارهٔ پانویس‌ها و جدول‌ها',
			'manage_options',
			'sa-refs-tables-fix',
			array( __CLASS__, 'render_page' )
		);
	}

	/**
	 * پردازش فرمان‌های POST.
	 *
	 * @return void
	 */
	public static function handle_actions() {
		if ( empty( $_POST['sa_rt_action'] ) ) {
			return;
		}
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_die( 'دسترسی غیرمجاز.' );
		}
		check_admin_referer( 'sa_rt_run' );
		$action = sanitize_key( wp_unslash( $_POST['sa_rt_action'] ) );
		$mode   = ( ! empty( $_POST['sa_rt_mode'] ) && 'remove' === $_POST['sa_rt_mode'] ) ? 'remove' : 'list'; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotSanitized -- مقایسهٔ ساده با مقدار ثابت.

		if ( 'apply' === $action ) {
			self::run( false, $mode );
		} elseif ( 'preview' === $action ) {
			self::run( true, $mode );
		} elseif ( 'rollback' === $action && ! empty( $_POST['sa_rt_run_id'] ) ) {
			self::rollback( sanitize_key( wp_unslash( $_POST['sa_rt_run_id'] ) ) );
		} elseif ( 'self-deactivate' === $action ) {
			deactivate_plugins( plugin_basename( __FILE__ ) );
		}
		wp_safe_redirect( admin_url( 'tools.php?page=sa-refs-tables-fix' ) );
		exit;
	}

	/**
	 * صفحهٔ گزارش/فرمان‌ها.
	 *
	 * @return void
	 */
	public static function render_page() {
		if ( ! current_user_can( 'manage_options' ) ) {
			return;
		}
		$last_id  = get_option( 'sa_rt_report_last' );
		$report   = $last_id ? get_option( 'sa_rt_report_' . $last_id ) : null;
		$rollback = get_option( 'sa_rt_rollback_last' );
		?>
		<div class="wrap" dir="rtl">
			<h1>پاک‌سازی یک‌بارهٔ شمارهٔ پانویس‌ها و جدول‌ها — نسخهٔ <?php echo esc_html( SA_RT_VERSION ); ?></h1>
			<p>این افزونه یک‌بارمصرف است (دستور مالک، ۲ دسامبر ۲۰۲۶). سه کار می‌کند و هیچ متن تازه‌ای نمی‌افزاید:</p>
			<ol>
				<li>نشانگرهای پانویسِ درون‌متن (اعداد بالانویسی مثل «۳» که از <code>&lt;sup class="sa-cite"&gt;</code> ساخته می‌شوند) از همهٔ نوشته‌ها حذف می‌شوند.</li>
				<li>لینک بیرونیِ آزادِ بدنه به متن ساده تبدیل می‌شود تا قالب هنگام نمایش دوباره نشانگر نسازد. کریدیت عکس (<code>figcaption</code>)، لینک‌های <code>rel="license"</code> و قرص‌های منبع (<code>sa-source-boxes</code>) دست‌نخورده می‌مانند. فهرست «منابع» انتهای مقاله از متای <code>sa_sources</code> ساخته می‌شود و تغییری نمی‌کند.</li>
				<li>هر جدول داخل مقاله به فهرست گلوله‌ای تبدیل می‌شود (قاعدهٔ «هیچ جدولی» در قالب شهرستان v3) یا، با انتخاب شما، کاملاً حذف می‌شود.</li>
			</ol>
			<p>پیش از هر نوشتن پشتیبان کامل گرفته می‌شود و «بازگردانی آخرین اجرا» همه‌چیز را برمی‌گرداند. اجرای دوباره بی‌خطر است (نوشتهٔ پاک‌شده دوباره دست نمی‌خورد). پس از پایان و راستی‌آزمایی، افزونه را غیرفعال و حذف کنید.</p>

			<form method="post" style="display:inline-block;margin-left:8px">
				<?php wp_nonce_field( 'sa_rt_run' ); ?>
				<label><input type="radio" name="sa_rt_mode" value="list" checked /> جدول‌ها ← فهرست گلوله‌ای (پیش‌فرض)</label>
				&nbsp;
				<label><input type="radio" name="sa_rt_mode" value="remove" /> جدول‌ها ← حذف کامل</label>
				<br /><br />
				<button class="button" name="sa_rt_action" value="preview">پیش‌نمایش (بدون تغییر)</button>
				<button class="button button-primary" name="sa_rt_action" value="apply" onclick="return confirm('نشانگرهای پانویس و جدول‌ها از همهٔ نوشته‌ها پاک و از هر نوشته پشتیبان گرفته می‌شود. ادامه می‌دهید؟');">اعمال پاک‌سازی</button>
			</form>
			<?php if ( $report && ! empty( $report['backup_id'] ) ) : ?>
				<form method="post" style="display:inline-block;margin-left:8px" onsubmit="return confirm('همهٔ تغییرات این اجرا بازگردانی شود؟');">
					<?php wp_nonce_field( 'sa_rt_run' ); ?>
					<input type="hidden" name="sa_rt_action" value="rollback" />
					<input type="hidden" name="sa_rt_run_id" value="<?php echo esc_attr( $report['backup_id'] ); ?>" />
					<button class="button">بازگردانی آخرین اجرا</button>
				</form>
			<?php endif; ?>
			<form method="post" style="display:inline-block" onsubmit="return confirm('افزونه غیرفعال شود؟');">
				<?php wp_nonce_field( 'sa_rt_run' ); ?>
				<input type="hidden" name="sa_rt_action" value="self-deactivate" />
				<button class="button">پایان و غیرفعال‌سازی</button>
			</form>

			<?php if ( $report ) : ?>
				<h2>گزارش اجرای <?php echo esc_html( $report['run_id'] ); ?>
					<?php echo $report['dry_run'] ? '(پیش‌نمایش)' : '(اعمال‌شده)'; ?> — حالت جدول: <?php echo 'remove' === $report['table_mode'] ? 'حذف' : 'فهرست'; ?></h2>
				<p>
					اسکن: <?php echo (int) $report['summary']['scanned']; ?> ·
					تغییر: <?php echo (int) $report['summary']['changed']; ?> ·
					بدون تغییر: <?php echo (int) $report['summary']['no_change']; ?> ·
					ردشده (خالی): <?php echo (int) $report['summary']['skip_empty']; ?> ·
					ردشده (افت &gt; <?php echo esc_html( SA_RT_MAX_DROP_PCT ); ?>٪): <?php echo (int) $report['summary']['skip_drop']; ?> ·
					خطا: <?php echo (int) $report['summary']['error']; ?>
				</p>
				<p>
					نشانگر پانویس حذف‌شده: <strong><?php echo (int) $report['summary']['sups']; ?></strong> ·
					لینک بیرونیِ به‌متن‌شده: <strong><?php echo (int) $report['summary']['links_unwrapped']; ?></strong> ·
					جدول ← فهرست: <strong><?php echo (int) $report['summary']['tables_converted']; ?></strong> ·
					جدول حذف‌شده: <strong><?php echo (int) $report['summary']['tables_removed']; ?></strong> ·
					تیتر خالی حذف‌شده: <strong><?php echo (int) $report['summary']['headings_removed']; ?></strong>
				</p>
				<table class="widefat striped">
					<thead><tr><th>شناسه</th><th>نوع</th><th>وضعیت نوشته</th><th>عنوان</th><th>پانویس</th><th>لینک</th><th>جدول</th><th>واژه (قبل←بعد)</th><th>افت</th><th>نتیجه</th></tr></thead>
					<tbody>
						<?php foreach ( $report['rows'] as $row ) : ?>
							<tr>
								<td><?php echo (int) $row['id']; ?></td>
								<td><?php echo esc_html( $row['type'] ); ?></td>
								<td><?php echo esc_html( $row['status'] ); ?></td>
								<td><a href="<?php echo esc_url( $row['permalink'] ); ?>" target="_blank"><?php echo esc_html( $row['title'] ); ?></a></td>
								<td><?php echo (int) $row['sups']; ?></td>
								<td><?php echo (int) $row['links_unwrapped']; ?></td>
								<td><?php echo (int) $row['tables_converted']; ?> / <?php echo (int) $row['tables_removed']; ?></td>
								<td><?php echo (int) $row['words_before']; ?> ← <?php echo (int) $row['words_after']; ?></td>
								<td><?php echo esc_html( isset( $row['drop_pct'] ) ? $row['drop_pct'] . '٪' : '—' ); ?></td>
								<td><?php echo esc_html( $row['status'] ); ?></td>
							</tr>
						<?php endforeach; ?>
					</tbody>
				</table>
				<details><summary>گزارش کامل JSON</summary>
					<textarea rows="12" style="width:100%" readonly dir="ltr"><?php echo esc_textarea( wp_json_encode( $report, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT ) ); ?></textarea>
				</details>
			<?php endif; ?>

			<?php if ( $rollback ) : ?>
				<h2>آخرین بازگردانی (<?php echo esc_html( $rollback['created'] ); ?>)</h2>
				<p><?php echo (int) count( $rollback['rows'] ); ?> مورد بررسی شد.</p>
			<?php endif; ?>
		</div>
		<?php
	}
}

add_action( 'admin_menu', array( 'SA_Refs_Tables_Fix', 'admin_menu' ) );
add_action( 'admin_init', array( 'SA_Refs_Tables_Fix', 'handle_actions' ) );

/**
 * هنگام فعال‌سازی: فقط پیش‌نمایش (بدون تغییر) تا مالک با یک کلیک «اعمال پاک‌سازی» را تأیید کند.
 *
 * @return void
 */
function sa_rt_activate() {
	if ( ! get_option( 'sa_rt_report_last' ) ) {
		SA_Refs_Tables_Fix::run( true );
	}
}
register_activation_hook( __FILE__, 'sa_rt_activate' );

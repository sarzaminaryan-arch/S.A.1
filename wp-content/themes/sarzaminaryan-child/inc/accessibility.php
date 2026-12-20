<?php
/**
 * Front-end accessibility and responsive safeguards for embedded content.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Add keyboard and screen-reader semantics to existing table scrollers.
 *
 * @param string $opening Opening div/figure tag.
 * @return string
 */
function sa_accessibility_table_region_opening( $opening ) {
	$defaults = array(
		'role'       => 'region',
		'tabindex'   => '0',
		'aria-label' => 'جدول؛ برای مشاهدهٔ همهٔ ستون‌ها پیمایش افقی کنید',
	);

	foreach ( $defaults as $name => $value ) {
		$pattern = "~\\s" . preg_quote( $name, '~' ) . "\\s*=\\s*(?:\"[^\"]*\"|'[^']*'|[^\\s>]+)~i";
		if ( preg_match( $pattern, $opening, $match ) ) {
			if ( 'aria-label' === $name && preg_match( "~^\\saria-label\\s*=\\s*(?:\"\"|'')$~i", $match[0] ) ) {
				$opening = preg_replace( $pattern, ' ' . $name . '="' . esc_attr( $value ) . '"', $opening, 1 );
			} elseif ( 'role' === $name && ! preg_match( "~\\srole\\s*=\\s*(?:\"region\"|'region')~i", $match[0] ) ) {
				$opening = preg_replace( $pattern, ' role="region"', $opening, 1 );
			} elseif ( 'tabindex' === $name && ! preg_match( "~\\stabindex\\s*=\\s*(?:\"0\"|'0')~i", $match[0] ) ) {
				$opening = preg_replace( $pattern, ' tabindex="0"', $opening, 1 );
			}
			continue;
		}
		$opening = preg_replace( '~\\s*>$~', ' ' . $name . '="' . esc_attr( $value ) . '">', $opening, 1 );
	}

	return $opening;
}

/**
 * Add a useful default title to untitled iframes and make table regions accessible.
 *
 * `sa_wrap_uncontained_content_tables()` runs first (priority 15), so this pass
 * can also enhance Gutenberg's existing figure wrapper without double-wrapping.
 *
 * @param string $content Filtered post content.
 * @return string
 */
function sa_content_accessibility_markup( $content ) {
	if (
		is_admin()
		|| is_feed()
		|| ( defined( 'REST_REQUEST' ) && REST_REQUEST )
		|| ! is_singular()
		|| ! in_the_loop()
		|| ! is_main_query()
		|| ! is_string( $content )
	) {
		return $content;
	}

	if ( false !== stripos( $content, '<table' ) ) {
		$content = preg_replace_callback(
			'~<(div|figure)\\b[^>]*>~i',
			static function ( $tag ) {
				if ( ! preg_match( "~\\bclass\\s*=\\s*(?:\"([^\"]*)\"|'([^']*)')~i", $tag[0], $class_match ) ) {
					return $tag[0];
				}
				$class_name = $class_match[1] ?? '';
				if ( '' === $class_name ) {
					$class_name = $class_match[2] ?? '';
				}
				if ( ! preg_match( '~(?:^|\\s)(?:wp-block-table|sa-table-scroll|sa-table-wrap|table-responsive)(?:\\s|$)~i', $class_name ) ) {
					return $tag[0];
				}
				return sa_accessibility_table_region_opening( $tag[0] );
			},
			$content
		);
	}

	if ( false !== stripos( $content, '<iframe' ) ) {
		$content = preg_replace_callback(
			'~<iframe\\b[^>]*>~i',
			static function ( $tag ) {
				$opening = $tag[0];
				$title_match = array();
				if ( preg_match( "~\\stitle\\s*=\\s*(?:\"([^\"]*)\"|'([^']*)'|([^\\s>]+))~i", $opening, $title_match ) ) {
					$title = '';
					foreach ( array( 1, 2, 3 ) as $title_index ) {
						if ( isset( $title_match[ $title_index ] ) && '' !== trim( $title_match[ $title_index ] ) ) {
							$title = $title_match[ $title_index ];
							break;
						}
					}
					if ( '' !== $title ) {
						return $opening;
					}
				}

				$src = '';
				if ( preg_match( "~\\ssrc\\s*=\\s*(?:\"([^\"]*)\"|'([^']*)'|([^\\s>]+))~i", $opening, $src_match ) ) {
					foreach ( array( 1, 2, 3 ) as $src_index ) {
						if ( isset( $src_match[ $src_index ] ) && '' !== $src_match[ $src_index ] ) {
							$src = $src_match[ $src_index ];
							break;
						}
					}
				}
				$host = strtolower( (string) ( wp_parse_url( html_entity_decode( $src, ENT_QUOTES, 'UTF-8' ), PHP_URL_HOST ) ?: '' ) );
				if ( false !== strpos( $host, 'maps.' ) || false !== strpos( $host, 'openstreetmap.' ) || false !== strpos( $host, 'mapbox.' ) ) {
					$title = 'نقشهٔ تعبیه‌شده';
				} elseif ( false !== strpos( $host, 'youtube.' ) || false !== strpos( $host, 'youtu.be' ) || false !== strpos( $host, 'vimeo.' ) ) {
					$title = 'ویدئوی تعبیه‌شده';
				} else {
					$title = 'محتوای تعبیه‌شده';
				}

				if ( $title_match ) {
					return preg_replace( "~\\stitle\\s*=\\s*(?:\"[^\"]*\"|'[^']*'|[^\\s>]+)~i", ' title="' . esc_attr( $title ) . '"', $opening, 1 );
				}
				return preg_replace( '~\\s*>$~', ' title="' . esc_attr( $title ) . '">', $opening, 1 );
			},
			$content
		);
	}

	return is_string( $content ) ? $content : '';
}
add_filter( 'the_content', 'sa_content_accessibility_markup', 16, 1 );

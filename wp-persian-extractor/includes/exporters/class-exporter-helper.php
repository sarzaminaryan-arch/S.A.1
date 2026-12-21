<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Shared normalization for tabular exporters.
 */
class WP_PE_Exporter_Helper {

	/**
	 * Get translated data-type labels.
	 *
	 * @return array<string, string>
	 */
	public static function get_type_labels(): array {
		return array(
			'posts'    => __( 'نوشته‌ها', 'wp-persian-extractor' ),
			'pages'    => __( 'برگه‌ها', 'wp-persian-extractor' ),
			'postmeta' => __( 'فیلدهای سفارشی', 'wp-persian-extractor' ),
			'users'    => __( 'کاربران', 'wp-persian-extractor' ),
			'comments' => __( 'دیدگاه‌ها', 'wp-persian-extractor' ),
			'links'    => __( 'لینک‌ها', 'wp-persian-extractor' ),
			'seo'      => __( 'سئو', 'wp-persian-extractor' ),
		);
	}

	/**
	 * Get translated analyzer labels while retaining the English array keys.
	 *
	 * @return array<string, string>
	 */
	public static function get_summary_labels(): array {
		return array(
			'total_posts'              => __( 'تعداد کل نوشته‌ها', 'wp-persian-extractor' ),
			'total_pages'              => __( 'تعداد کل برگه‌ها', 'wp-persian-extractor' ),
			'total_users'              => __( 'تعداد کل کاربران', 'wp-persian-extractor' ),
			'total_comments'           => __( 'تعداد کل دیدگاه‌ها', 'wp-persian-extractor' ),
			'missing_seo_title'        => __( 'نوشته‌های بدون عنوان سئو', 'wp-persian-extractor' ),
			'missing_meta_description' => __( 'نوشته‌های بدون توضیحات متا', 'wp-persian-extractor' ),
			'internal_links'           => __( 'لینک‌های داخلی', 'wp-persian-extractor' ),
			'external_links'           => __( 'لینک‌های خارجی', 'wp-persian-extractor' ),
			'avg_content_length'       => __( 'میانگین طول محتوا', 'wp-persian-extractor' ),
			'posts_without_category'   => __( 'نوشته‌های بدون دسته', 'wp-persian-extractor' ),
			'noindex_count'            => __( 'تعداد noindex', 'wp-persian-extractor' ),
		);
	}

	/**
	 * Resolve selected fields from metadata or extracted rows.
	 *
	 * @param array $data Extracted rows keyed by type.
	 * @param array $meta Export metadata.
	 * @return array<string, array{fields: array<int, string>}>
	 */
	public static function normalize_selections( array $data, array $meta ): array {
		$selections = array();
		$raw        = isset( $meta['selections'] ) && is_array( $meta['selections'] ) ? $meta['selections'] : array();

		foreach ( $raw as $key => $selection ) {
			if ( is_scalar( $selection ) ) {
				$selection = array( 'type' => is_string( $key ) ? $key : $selection );
			}
			if ( ! is_array( $selection ) ) {
				continue;
			}
			$raw_type = isset( $selection['type'] ) ? $selection['type'] : ( is_string( $key ) ? $key : '' );
			if ( ! is_scalar( $raw_type ) ) {
				continue;
			}
			$type = self::normalize_type( (string) $raw_type );
			if ( '' === $type ) {
				continue;
			}
			$fields = isset( $selection['fields'] ) && is_array( $selection['fields'] ) ? $selection['fields'] : array();
			$selections[ $type ] = array( 'fields' => self::sanitize_fields( $fields ) );
		}

		foreach ( $data as $type => $rows ) {
			if ( ! is_scalar( $type ) ) {
				continue;
			}
			$type = self::normalize_type( (string) $type );
			if ( '' === $type ) {
				continue;
			}
			if ( ! isset( $selections[ $type ] ) ) {
				$selections[ $type ] = array( 'fields' => array() );
			}
			if ( empty( $selections[ $type ]['fields'] ) ) {
				$selections[ $type ]['fields'] = self::discover_fields( $type, $rows, $meta );
			}
		}

		foreach ( $selections as $type => $selection ) {
			if ( empty( $selection['fields'] ) ) {
				$rows = isset( $data[ $type ] ) && is_array( $data[ $type ] ) ? $data[ $type ] : array();
				$selections[ $type ]['fields'] = self::discover_fields( $type, $rows, $meta );
			}
		}

		return $selections;
	}

	/**
	 * Sanitize a list of field names.
	 *
	 * @param array $fields Raw fields.
	 * @return array<int, string>
	 */
	public static function sanitize_fields( array $fields ): array {
		$clean = array();
		foreach ( $fields as $field ) {
			if ( ! is_scalar( $field ) ) {
				continue;
			}
			$field = sanitize_key( (string) $field );
			if ( '' !== $field && '_type' !== $field ) {
				$clean[] = $field;
			}
		}
		return array_values( array_unique( $clean ) );
	}

	/**
	 * Resolve one translated column label.
	 */
	public static function get_column_label( string $type, string $field, array $meta ): string {
		$labels = isset( $meta['field_labels'] ) && is_array( $meta['field_labels'] ) ? $meta['field_labels'] : array();
		if ( isset( $labels[ $type ] ) && is_array( $labels[ $type ] ) && isset( $labels[ $type ][ $field ] ) && is_string( $labels[ $type ][ $field ] ) && '' !== $labels[ $type ][ $field ] ) {
			return $labels[ $type ][ $field ];
		}
		return WP_PE_CSV_Exporter::get_field_label( $field );
	}

	/**
	 * Resolve one translated data-type label.
	 */
	public static function get_type_label( string $type, array $meta ): string {
		$provided = isset( $meta['type_labels'] ) && is_array( $meta['type_labels'] ) ? $meta['type_labels'] : array();
		if ( isset( $provided[ $type ] ) && is_string( $provided[ $type ] ) && '' !== $provided[ $type ] ) {
			return $provided[ $type ];
		}
		$labels = self::get_type_labels();
		return isset( $labels[ $type ] ) ? $labels[ $type ] : ucwords( str_replace( '_', ' ', $type ) );
	}

	/**
	 * Convert a raw value to safe plain text for XLSX or PDF.
	 *
	 * @param mixed  $value Raw value.
	 * @param string $field Field name used for date formatting.
	 */
	public static function cell_text( $value, string $field = '' ): string {
		if ( self::is_date_field( $field ) && is_scalar( $value ) ) {
			$value = self::format_date( (string) $value );
		}
		$value = self::stringify( $value );
		$value = str_replace( "\0", '', wp_kses_post( $value ) );
		$value = wp_strip_all_tags( $value );
		return trim( $value );
	}

	/**
	 * Escape a cell for TCPDF's restricted HTML parser.
	 *
	 * @param mixed  $value Raw value.
	 * @param string $field Field name.
	 */
	public static function html_cell( $value, string $field = '' ): string {
		return nl2br( esc_html( self::cell_text( $value, $field ) ), false );
	}

	/**
	 * Format a date value as Y/m/d H:i without emitting warnings on bad input.
	 */
	public static function format_date( string $value ): string {
		$value = trim( $value );
		if ( '' === $value ) {
			return '';
		}

		try {
			$timezone = self::timezone();
			if ( ctype_digit( $value ) && (int) $value > 0 ) {
				$date = new DateTimeImmutable( '@' . (int) $value );
			} elseif ( 1 === preg_match( '/^\d{4}-\d{2}-\d{2}$/', $value ) ) {
				$date = new DateTimeImmutable( $value . ' 00:00:00', $timezone );
			} else {
				$date = new DateTimeImmutable( $value, $timezone );
			}
			return $date->setTimezone( $timezone )->format( 'Y/m/d H:i' );
		} catch ( Exception $e ) {
			return $value;
		}
	}

	/**
	 * Store a one-time Persian warning for the next admin-page render.
	 */
	public static function store_warning( string $message ): void {
		if ( ! function_exists( 'set_transient' ) || ! function_exists( 'get_current_user_id' ) ) {
			return;
		}
		$user_id = (int) get_current_user_id();
		if ( $user_id > 0 ) {
			set_transient( self::warning_key( $user_id ), sanitize_text_field( $message ), 300 );
		}
	}

	/**
	 * Read and clear the current user's one-time exporter warning.
	 */
	public static function consume_warning(): string {
		if ( ! function_exists( 'get_transient' ) || ! function_exists( 'delete_transient' ) || ! function_exists( 'get_current_user_id' ) ) {
			return '';
		}
		$user_id = (int) get_current_user_id();
		if ( $user_id <= 0 ) {
			return '';
		}
		$key     = self::warning_key( $user_id );
		$message = get_transient( $key );
		delete_transient( $key );
		return is_string( $message ) ? $message : '';
	}

	/**
	 * Discover fields for a type with no explicit selection.
	 *
	 * @param mixed $rows Extracted rows.
	 * @return array<int, string>
	 */
	private static function discover_fields( string $type, $rows, array $meta ): array {
		if ( isset( $meta['all_fields'][ $type ] ) && is_array( $meta['all_fields'][ $type ] ) ) {
			return self::sanitize_fields( $meta['all_fields'][ $type ] );
		}
		$fields = array();
		if ( is_array( $rows ) ) {
			foreach ( $rows as $row ) {
				if ( is_array( $row ) ) {
					$fields = array_merge( $fields, array_keys( $row ) );
				}
			}
		}
		return self::sanitize_fields( $fields );
	}

	/**
	 * Convert arrays and scalar values to one portable string.
	 *
	 * @param mixed $value Raw value.
	 */
	private static function stringify( $value ): string {
		if ( null === $value ) {
			return '';
		}
		if ( is_bool( $value ) ) {
			return $value ? '1' : '0';
		}
		if ( is_scalar( $value ) ) {
			return (string) $value;
		}
		if ( is_array( $value ) ) {
			$parts = array();
			foreach ( $value as $item ) {
				$parts[] = self::stringify( $item );
			}
			return implode( '|', $parts );
		}
		if ( is_object( $value ) && method_exists( $value, '__toString' ) ) {
			return (string) $value;
		}
		$encoded = wp_json_encode( $value );
		return is_string( $encoded ) ? $encoded : '';
	}

	private static function is_date_field( string $field ): bool {
		return in_array( $field, array( 'date', 'registered_at', 'comment_date', 'generated_at', 'modified_at', 'post_date', 'post_modified' ), true );
	}

	private static function timezone(): DateTimeZone {
		if ( function_exists( 'wp_timezone' ) ) {
			try {
				$timezone = wp_timezone();
				if ( $timezone instanceof DateTimeZone ) {
					return $timezone;
				}
			} catch ( Throwable $e ) {
				// Fall back to UTC when WordPress has no valid timezone setting.
			}
		}
		return new DateTimeZone( 'UTC' );
	}

	private static function normalize_type( string $type ): string {
		$type = sanitize_key( $type );
		return 'meta' === $type ? 'postmeta' : $type;
	}

	private static function warning_key( int $user_id ): string {
		return 'wp_pe_exporter_warning_' . $user_id;
	}
}

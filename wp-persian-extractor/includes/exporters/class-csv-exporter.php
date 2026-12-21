<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Export one UTF-8 CSV table, using _type to distinguish multiple data types.
 */
class WP_PE_CSV_Exporter implements WP_PE_Exporter_Interface {

	private string $delimiter;

	public function __construct( string $delimiter = ',' ) {
		$this->delimiter = $this->normalize_delimiter( $delimiter );
	}

	public function get_mime(): string {
		return 'text/csv; charset=UTF-8';
	}

	public function get_extension(): string {
		return 'csv';
	}

	/**
	 * Persian labels shared by export headers and admin field checkboxes.
	 */
	public static function get_field_label( string $field ): string {
		$labels = array(
			'_type'                 => 'نوع داده',
			'post_id'               => 'شناسه نوشته',
			'page_id'               => 'شناسه برگه',
			'title'                 => 'عنوان',
			'content'               => 'محتوا',
			'excerpt'               => 'چکیده',
			'date'                  => 'تاریخ',
			'author'                => 'نویسنده',
			'categories'            => 'دسته‌ها',
			'tags'                  => 'برچسب‌ها',
			'status'                => 'وضعیت',
			'permalink'             => 'پیوند یکتا',
			'post_type'             => 'نوع محتوا',
			'template'              => 'قالب برگه',
			'meta_key'              => 'کلید متا',
			'meta_value'            => 'مقدار متا',
			'user_id'               => 'شناسه کاربر',
			'user_login'            => 'نام کاربری',
			'display_name'          => 'نام نمایشی',
			'user_email'            => 'ایمیل',
			'roles'                 => 'نقش‌ها',
			'registered_at'         => 'تاریخ ثبت‌نام',
			'comment_id'            => 'شناسه دیدگاه',
			'comment_content'       => 'متن دیدگاه',
			'comment_author'        => 'نویسنده دیدگاه',
			'comment_date'          => 'تاریخ دیدگاه',
			'comment_approved'      => 'وضعیت تأیید',
			'source_post_id'        => 'شناسه نوشته مبدأ',
			'anchor_text'           => 'متن لینک',
			'href'                  => 'نشانی لینک',
			'link_type'             => 'نوع لینک',
			'domain'                => 'دامنه',
			'rel'                   => 'ویژگی rel',
			'target'                => 'هدف لینک',
			'seo_title'             => 'عنوان سئو',
			'meta_description'      => 'توضیحات متا',
			'canonical'             => 'نشانی canonical',
			'noindex'               => 'وضعیت noindex',
			'source_plugin'         => 'افزونه مبدأ',
		);

		if ( isset( $labels[ $field ] ) ) {
			return __( $labels[ $field ], 'wp-persian-extractor' );
		}

		return ucwords( str_replace( '_', ' ', $field ) );
	}

	/**
	 * @param array $data    Rows keyed by data type.
	 * @param array $summary Numeric analyzer results (used by JSON; CSV remains a clean table).
	 * @param array $meta    Selections, field labels, all fields, and delimiter.
	 */
	public function export( array $data, array $summary, array $meta ): string {
		$delimiter  = isset( $meta['delimiter'] ) && is_string( $meta['delimiter'] ) ? $this->normalize_delimiter( $meta['delimiter'] ) : $this->delimiter;
		$selections = $this->normalize_selections( $data, $meta );
		$columns    = array( '_type' );

		foreach ( $selections as $selection ) {
			foreach ( $selection['fields'] as $field ) {
				if ( ! in_array( $field, $columns, true ) ) {
					$columns[] = $field;
				}
			}
		}

		$stream = fopen( 'php://temp', 'r+' );
		if ( false === $stream ) {
			throw new RuntimeException( __( 'ایجاد جریان CSV ممکن نشد.', 'wp-persian-extractor' ) );
		}

		try {
			if ( false === fwrite( $stream, "\xEF\xBB\xBF" ) ) {
				throw new RuntimeException( __( 'نوشتن BOM UTF-8 ممکن نشد.', 'wp-persian-extractor' ) );
			}
			$header = array( self::get_field_label( '_type' ) );
			foreach ( array_slice( $columns, 1 ) as $column ) {
				$header[] = $this->column_label( $column, $selections, $meta );
			}
			$this->write_row( $stream, $header, $delimiter );

			foreach ( $selections as $type => $selection ) {
				$rows = isset( $data[ $type ] ) && is_array( $data[ $type ] ) ? $data[ $type ] : array();
				foreach ( $rows as $row ) {
					if ( ! is_array( $row ) ) {
						continue;
					}
					$line = array( $type );
					foreach ( array_slice( $columns, 1 ) as $column ) {
						$line[] = array_key_exists( $column, $row ) ? $row[ $column ] : '';
					}
					$this->write_row( $stream, $line, $delimiter );
				}
			}

			rewind( $stream );
			$content = stream_get_contents( $stream );
			if ( false === $content ) {
				throw new RuntimeException( __( 'خواندن جریان CSV ممکن نشد.', 'wp-persian-extractor' ) );
			}
			return $content;
		} finally {
			fclose( $stream );
		}
	}

	/**
	 * Resolve selected fields from the manager metadata or extracted rows.
	 *
	 * @return array<string, array{fields: array<int, string>}>
	 */
	private function normalize_selections( array $data, array $meta ): array {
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
			$type = $this->normalize_type( (string) $raw_type );
			if ( '' === $type ) {
				continue;
			}
			$fields = isset( $selection['fields'] ) && is_array( $selection['fields'] ) ? $selection['fields'] : array();
			$selections[ $type ] = array( 'fields' => $this->sanitize_fields( $fields ) );
		}

		foreach ( $data as $type => $rows ) {
			if ( ! is_scalar( $type ) ) {
				continue;
			}
			$type = $this->normalize_type( (string) $type );
			if ( '' === $type ) {
				continue;
			}
			if ( ! isset( $selections[ $type ] ) ) {
				$selections[ $type ] = array( 'fields' => array() );
			}
			if ( empty( $selections[ $type ]['fields'] ) ) {
				$selections[ $type ]['fields'] = $this->discover_fields( $type, $rows, $meta );
			}
		}

		foreach ( $selections as $type => $selection ) {
			if ( empty( $selection['fields'] ) ) {
				$rows = isset( $data[ $type ] ) && is_array( $data[ $type ] ) ? $data[ $type ] : array();
				$selections[ $type ]['fields'] = $this->discover_fields( $type, $rows, $meta );
			}
		}

		return $selections;
	}

	/**
	 * @param mixed $rows Extracted rows.
	 * @return array<int, string>
	 */
	private function discover_fields( string $type, $rows, array $meta ): array {
		if ( isset( $meta['all_fields'][ $type ] ) && is_array( $meta['all_fields'][ $type ] ) ) {
			return $this->sanitize_fields( $meta['all_fields'][ $type ] );
		}
		$fields = array();
		if ( is_array( $rows ) ) {
			foreach ( $rows as $row ) {
				if ( is_array( $row ) ) {
					$fields = array_merge( $fields, array_keys( $row ) );
				}
			}
		}
		return $this->sanitize_fields( $fields );
	}

	/**
	 * @return array<int, string>
	 */
	private function sanitize_fields( array $fields ): array {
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

	private function column_label( string $column, array $selections, array $meta ): string {
		foreach ( $selections as $type => $selection ) {
			if ( in_array( $column, $selection['fields'], true ) && isset( $meta['field_labels'][ $type ][ $column ] ) && is_string( $meta['field_labels'][ $type ][ $column ] ) ) {
				return $meta['field_labels'][ $type ][ $column ];
			}
		}
		return self::get_field_label( $column );
	}

	/**
	 * Convert a value to one safe CSV cell; arrays are joined with a pipe.
	 *
	 * @param mixed $value Raw cell value.
	 */
	private function normalize_cell( $value ): string {
		$value = $this->stringify( $value );
		$value = str_replace( "\0", '', wp_kses_post( $value ) );
		$trimmed = ltrim( $value );
		if ( '' !== $trimmed && in_array( $trimmed[0], array( '=', '+', '-', '@', "\t", "\r" ), true ) ) {
			return "'" . $value;
		}
		return $value;
	}

	/**
	 * @param mixed $value Raw value.
	 */
	private function stringify( $value ): string {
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
				$parts[] = $this->stringify( $item );
			}
			return implode( '|', $parts );
		}
		if ( is_object( $value ) && method_exists( $value, '__toString' ) ) {
			return (string) $value;
		}
		$encoded = wp_json_encode( $value );
		return is_string( $encoded ) ? $encoded : '';
	}

	/**
	 * @param resource $stream    Temporary stream.
	 * @param array    $row       Cell values.
	 * @param string   $delimiter One-character delimiter.
	 */
	private function write_row( $stream, array $row, string $delimiter ): void {
		$safe_row = array_map(
			function ( $value ): string {
				return $this->normalize_cell( $value );
			},
			$row
		);
		if ( false === fputcsv( $stream, $safe_row, $delimiter, '"', '' ) ) {
			throw new RuntimeException( __( 'نوشتن سطر CSV ممکن نشد.', 'wp-persian-extractor' ) );
		}
	}

	private function normalize_delimiter( string $delimiter ): string {
		return ';' === $delimiter ? ';' : ',';
	}

	private function normalize_type( string $type ): string {
		$type = sanitize_key( $type );
		return 'meta' === $type ? 'postmeta' : $type;
	}
}

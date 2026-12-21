<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Coordinate extraction, analysis, export, and secure admin downloads.
 */
class WP_PE_Export_Handler {

	private WP_PE_Extract_Manager $manager;
	private WP_PE_Analyzer $analyzer;

	public function __construct( WP_PE_Extract_Manager $manager, ?WP_PE_Analyzer $analyzer = null ) {
		$this->manager  = $manager;
		$this->analyzer = $analyzer ? $analyzer : new WP_PE_Analyzer();
	}

	/**
	 * Extract and export one type or multiple selections in memory.
	 *
	 * Single type: handle_export( 'posts', $fields, $filters, 'csv' ).
	 * Multiple types: $type may be a list of types or an associative array of
	 * selections, each with optional fields and filters keys.
	 *
	 * @param mixed  $type    Type key, list of types, or selections keyed by type.
	 * @param array  $fields  Selected fields, or fields keyed by type.
	 * @param array  $filters Filters, or filters keyed by type.
	 * @param string $format  csv, json, xlsx, or pdf.
	 * @return array{content: string, filename: string, mime: string}
	 */
	public function handle_export( $type, array $fields, array $filters, string $format ): array {
		$format = sanitize_key( $format );
		if ( ! in_array( $format, array( 'csv', 'json', 'xlsx', 'pdf' ), true ) ) {
			throw new InvalidArgumentException( __( 'فرمت خروجی معتبر نیست.', 'wp-persian-extractor' ) );
		}

		$prepared = $this->prepare_export( $type, $fields, $filters );
		$exporter = $this->get_exporter( $format );
		$content  = $exporter->export( $prepared['data'], $prepared['summary'], $prepared['meta'] );
		$type_part = 1 === count( $prepared['selections'] )
			? array_key_first( $prepared['selections'] )
			: implode( '-', array_keys( $prepared['selections'] ) );
		$filename = sanitize_file_name(
			sprintf(
				'wp-persian-extractor-%s-%s.%s',
				$type_part,
				gmdate( 'Ymd-His', $prepared['timestamp'] ),
				$exporter->get_extension()
			)
		);

		return array(
			'content'  => $content,
			'filename' => $filename,
			'mime'     => $exporter->get_mime(),
		);
	}

	/**
	 * Validate an admin-post request and route export, preview, or analysis download.
	 */
	public function handle_admin_export(): void {
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_die(
				esc_html__( 'شما مجوز دانلود این داده‌ها را ندارید.', 'wp-persian-extractor' ),
				esc_html__( 'دسترسی غیرمجاز', 'wp-persian-extractor' ),
				array( 'response' => 403 )
			);
		}
		check_admin_referer( 'wp_pe_export', 'wp_pe_nonce' );

		$type           = isset( $_POST['type'] ) && is_scalar( $_POST['type'] ) ? sanitize_key( wp_unslash( (string) $_POST['type'] ) ) : '';
		$fields         = isset( $_POST['fields'] ) && is_array( $_POST['fields'] ) ? wp_unslash( $_POST['fields'] ) : array();
		$filters        = isset( $_POST['filters'] ) && is_array( $_POST['filters'] ) ? wp_unslash( $_POST['filters'] ) : array();
		$analysis_types = isset( $_POST['analysis_types'] ) && is_array( $_POST['analysis_types'] ) ? wp_unslash( $_POST['analysis_types'] ) : array();
		$format         = isset( $_POST['format'] ) && is_scalar( $_POST['format'] ) ? sanitize_key( wp_unslash( (string) $_POST['format'] ) ) : '';

		try {
			if ( 'preview' === $format ) {
				$this->preview_analysis( $type, $fields, $filters, $analysis_types );
				return;
			}
			if ( 'analysis' === $format ) {
				$this->download_analysis( $type, $fields, $filters, $analysis_types );
				return;
			}

			$result = $this->handle_export( $type, $fields, $filters, $format );
			$this->download( $result['content'], $result['filename'], $result['mime'] );
		} catch ( InvalidArgumentException | RuntimeException $e ) {
			wp_die(
				esc_html( $e->getMessage() ),
				esc_html__( 'خطای استخراج', 'wp-persian-extractor' ),
				array( 'response' => 400 )
			);
		}
	}

	/**
	 * Send an exporter-generated string as an attachment and terminate.
	 * Binary XLSX/PDF and text CSV/JSON must not be HTML-escaped here.
	 */
	public function download( string $content, string $filename, string $mime ): void {
		if ( headers_sent() ) {
			throw new RuntimeException( __( 'هدرهای HTTP پیش از دانلود ارسال شده‌اند.', 'wp-persian-extractor' ) );
		}

		nocache_headers();
		foreach ( $this->get_download_headers( $content, $filename, $mime ) as $key => $value ) {
			header( $key . ': ' . $value );
		}

		echo $content; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
		exit;
	}

	/**
	 * Build the same attachment headers for admin downloads and REST responses.
	 * The content itself is deliberately not HTML-escaped or otherwise changed.
	 *
	 * @return array<string, string>
	 */
	public function get_download_headers( string $content, string $filename, string $mime ): array {
		$filename = sanitize_file_name( basename( str_replace( '\\', '/', $filename ) ) );
		if ( '' === $filename ) {
			throw new InvalidArgumentException( __( 'نام فایل معتبر نیست.', 'wp-persian-extractor' ) );
		}
		if ( 1 !== preg_match( '~^[a-z0-9][a-z0-9!#$&^_.+-]*/[a-z0-9][a-z0-9!#$&^_.+-]*(?:\s*;\s*charset=[a-z0-9-]+)?$~i', $mime ) ) {
			$mime = 'application/octet-stream';
		}

		$fallback = preg_replace( '/[^A-Za-z0-9._-]/', '_', $filename );
		$fallback = is_string( $fallback ) && '' !== $fallback ? $fallback : 'wp-persian-extractor.txt';

		return array(
			'Content-Type'           => $mime,
			'Content-Disposition'    => 'attachment; filename="' . $fallback . '"; filename*=UTF-8\'\'' . rawurlencode( $filename ),
			'Content-Length'         => (string) strlen( $content ),
			'X-Content-Type-Options' => 'nosniff',
			'X-Robots-Tag'           => 'noindex, nofollow',
		);
	}

	/**
	 * Extract, analyze, and normalize all metadata needed by exporters.
	 *
	 * @param mixed $type    Raw type/selections input.
	 * @param array $fields  Raw fields.
	 * @param array $filters Raw filters.
	 * @return array{data: array, summary: array, meta: array, selections: array, timestamp: int}
	 */
	public function prepare_export( $type, array $fields, array $filters ): array {
		$all_fields = $this->manager->get_all_fields();
		$all_labels = method_exists( $this->manager, 'get_field_labels' ) ? $this->manager->get_field_labels() : array();
		$selections = $this->build_selections( $type, $fields, $filters, $all_fields );
		if ( empty( $selections ) ) {
			throw new InvalidArgumentException( __( 'حداقل یک نوع دادهٔ معتبر انتخاب کنید.', 'wp-persian-extractor' ) );
		}

		$manager_selections = array();
		$public_selections  = array();
		$field_labels       = array();
		foreach ( $selections as $selected_type => $selection ) {
			$manager_selections[ $selected_type ] = array(
				'fields'  => $selection['fields'],
				'filters' => $selection['filters'],
			);
			$public_selections[] = array(
				'type'   => $selected_type,
				'fields' => $selection['fields'],
			);
			foreach ( $selection['fields'] as $field ) {
				$field_labels[ $selected_type ][ $field ] = isset( $all_labels[ $selected_type ][ $field ] ) && is_string( $all_labels[ $selected_type ][ $field ] )
					? $all_labels[ $selected_type ][ $field ]
					: WP_PE_CSV_Exporter::get_field_label( $field );
			}
		}

		if ( 1 === count( $manager_selections ) ) {
			$selected_type = array_key_first( $manager_selections );
			$selection     = $manager_selections[ $selected_type ];
			$data          = array(
				$selected_type => $this->manager->extract( $selected_type, $selection['fields'], $selection['filters'] ),
			);
		} else {
			$data = $this->manager->extract_multi( $manager_selections );
			foreach ( $manager_selections as $selected_type => $selection ) {
				if ( ! array_key_exists( $selected_type, $data ) ) {
					$data[ $selected_type ] = array();
				}
			}
		}

		$summary = $this->analyzer->analyze( $data );
		$now     = time();
		$meta    = array(
			'plugin'       => 'WP Persian Extractor',
			'version'      => defined( 'WP_PE_VERSION' ) ? WP_PE_VERSION : '1.0.0',
			'generated_at' => gmdate( 'Y-m-d\TH:i:s\Z', $now ),
			'site_url'     => function_exists( 'home_url' ) ? home_url() : '',
			'locale'       => function_exists( 'get_locale' ) ? get_locale() : 'fa_IR',
			'selections'   => $public_selections,
			'all_fields'   => $all_fields,
			'field_labels' => $field_labels,
			'type_labels'  => class_exists( 'WP_PE_Exporter_Helper' ) ? WP_PE_Exporter_Helper::get_type_labels() : array(),
			'delimiter'    => $this->get_csv_delimiter(),
		);

		return array(
			'data'       => $data,
			'summary'    => $summary,
			'meta'       => $meta,
			'selections' => $selections,
			'timestamp'  => $now,
		);
	}

	/**
	 * Run the analyzer and return the current user to the same settings page.
	 * Only numeric results and sanitized selections are stored, never raw rows.
	 *
	 * @param mixed $type           Active type.
	 * @param array $fields         Active type fields.
	 * @param array $filters        Active type filters.
	 * @param array $analysis_types Selected analysis types.
	 */
	private function preview_analysis( $type, array $fields, array $filters, array $analysis_types ): void {
		$input    = $this->analysis_input( $type, $fields, $filters, $analysis_types );
		$prepared = $this->prepare_export( $input, $fields, $filters );
		$user_id  = function_exists( 'get_current_user_id' ) ? (int) get_current_user_id() : 0;
		if ( $user_id <= 0 ) {
			throw new RuntimeException( __( 'برای ذخیرهٔ پیش‌نمایش ابتدا وارد وردپرس شوید.', 'wp-persian-extractor' ) );
		}

		$active_type = is_scalar( $type ) ? $this->normalize_type( (string) $type ) : '';
		if ( '' === $active_type || ! isset( $prepared['selections'][ $active_type ] ) ) {
			$active_type = array_key_first( $prepared['selections'] );
		}
		$active_selection = $prepared['selections'][ $active_type ];
		$payload          = array(
			'summary'     => $prepared['summary'],
			'generated_at' => $prepared['meta']['generated_at'],
			'types'       => array_keys( $prepared['selections'] ),
			'active_tab'  => $active_type,
			'fields'      => $active_selection['fields'],
			'filters'     => $active_selection['filters'],
		);

		if ( ! set_transient( $this->preview_transient_key( $user_id ), $payload, 300 ) ) {
			throw new RuntimeException( __( 'ذخیرهٔ موقت پیش‌نمایش تحلیل ممکن نشد. لطفاً دوباره تلاش کنید.', 'wp-persian-extractor' ) );
		}

		$url = add_query_arg(
			array(
				'page'          => 'wp-persian-extractor',
				'tab'           => $active_type,
				'preview'       => '1',
				'preview_nonce' => wp_create_nonce( 'wp_pe_preview_result' ),
			),
			admin_url( 'admin.php' )
		);
		if ( ! wp_safe_redirect( $url ) ) {
			throw new RuntimeException( __( 'بازگشت به صفحهٔ پیش‌نمایش تحلیل ممکن نشد.', 'wp-persian-extractor' ) );
		}
		exit;
	}

	/**
	 * Download numeric analysis JSON for the same selected dataset as preview.
	 *
	 * @param mixed $type           Active type.
	 * @param array $fields         Active type fields.
	 * @param array $filters        Active type filters.
	 * @param array $analysis_types Selected analysis types.
	 */
	private function download_analysis( $type, array $fields, array $filters, array $analysis_types ): void {
		$input    = $this->analysis_input( $type, $fields, $filters, $analysis_types );
		$prepared = $this->prepare_export( $input, $fields, $filters );
		$meta     = $prepared['meta'];
		$summary  = array();
		foreach ( $prepared['summary'] as $key => $value ) {
			$key               = sanitize_key( (string) $key );
			$summary[ $key ] = is_numeric( $value ) ? $value + 0 : 0;
		}

		$site_url = isset( $meta['site_url'] ) && is_scalar( $meta['site_url'] ) ? (string) $meta['site_url'] : '';
		if ( function_exists( 'esc_url_raw' ) ) {
			$site_url = esc_url_raw( $site_url );
		}
		$document = array(
			'meta'       => array(
				'plugin'       => 'WP Persian Extractor',
				'version'      => isset( $meta['version'] ) ? sanitize_text_field( (string) $meta['version'] ) : '1.0.0',
				'generated_at' => isset( $meta['generated_at'] ) ? sanitize_text_field( (string) $meta['generated_at'] ) : gmdate( 'Y-m-d\TH:i:s\Z' ),
				'site_url'     => $site_url,
				'locale'       => isset( $meta['locale'] ) ? sanitize_text_field( (string) $meta['locale'] ) : 'fa_IR',
			),
			'summary'    => $summary,
			'selections' => isset( $meta['selections'] ) && is_array( $meta['selections'] ) ? $meta['selections'] : array(),
		);
		$flags = JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT | JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_INVALID_UTF8_SUBSTITUTE;
		$json  = json_encode( $document, $flags );
		if ( false === $json ) {
			throw new RuntimeException( sprintf( __( 'کدگذاری JSON تحلیل ناموفق بود: %s', 'wp-persian-extractor' ), json_last_error_msg() ) );
		}

		$type_part = 1 === count( $prepared['selections'] )
			? array_key_first( $prepared['selections'] )
			: implode( '-', array_keys( $prepared['selections'] ) );
		$filename  = sanitize_file_name(
			sprintf( 'wp-persian-extractor-analysis-%s-%s.json', $type_part, gmdate( 'Ymd-His', $prepared['timestamp'] ) )
		);
		$this->download( $json, $filename, 'application/json; charset=UTF-8' );
	}

	/**
	 * Build multi-type analysis input with every field required by the analyzer.
	 * Active-tab fields are merged for that type and its filters are retained;
	 * other selected types use the minimum fields needed for correct metrics.
	 * An empty type selection falls back to the active type with the same merge.
	 *
	 * @param mixed $type           Active type.
	 * @param array $fields         Active type fields.
	 * @param array $filters        Active type filters.
	 * @param array $analysis_types Raw selected types.
	 * @return mixed
	 */
	private function analysis_input( $type, array $fields, array $filters, array $analysis_types ) {
		if ( empty( $analysis_types ) && ! is_scalar( $type ) ) {
			return $type;
		}
		if ( empty( $analysis_types ) ) {
			$analysis_types = array( $type );
		}
		$active_type = is_scalar( $type ) ? $this->normalize_type( (string) $type ) : '';
		$required    = array(
			'posts'    => array( 'post_id', 'content', 'categories' ),
			'pages'    => array( 'page_id', 'content' ),
			'postmeta' => array( 'post_id' ),
			'users'    => array( 'user_id' ),
			'comments' => array( 'comment_id' ),
			'links'    => array( 'source_post_id', 'link_type' ),
			'seo'      => array( 'post_id', 'seo_title', 'meta_description', 'noindex' ),
		);
		$selections = array();
		foreach ( $analysis_types as $raw_type ) {
			if ( ! is_scalar( $raw_type ) ) {
				continue;
			}
			$selected_type = $this->normalize_type( (string) $raw_type );
			if ( '' === $selected_type ) {
				continue;
			}
			$selected_fields = isset( $required[ $selected_type ] ) ? $required[ $selected_type ] : array();
			if ( $selected_type === $active_type ) {
				$selected_fields = array_merge( $selected_fields, $fields );
			}
			$selections[] = array(
				'type'    => $selected_type,
				'fields'  => array_values( array_unique( $selected_fields ) ),
				'filters' => $selected_type === $active_type ? $filters : array(),
			);
		}
		return $selections;
	}

	/**
	 * @param mixed $type        Raw type input.
	 * @param array $fields      Raw field input.
	 * @param array $filters     Raw filter input.
	 * @param array $all_fields  Available fields keyed by type.
	 * @return array<string, array{fields: array<int, string>, filters: array}>
	 */
	private function build_selections( $type, array $fields, array $filters, array $all_fields ): array {
		$raw = array();
		if ( is_scalar( $type ) ) {
			$raw[] = array( 'type' => $type );
		} elseif ( is_array( $type ) && array_is_list( $type ) ) {
			foreach ( $type as $item ) {
				if ( is_scalar( $item ) ) {
					$raw[] = array( 'type' => $item );
				} elseif ( is_array( $item ) && isset( $item['type'] ) && is_scalar( $item['type'] ) ) {
					$raw[] = $item;
				}
			}
		} elseif ( is_array( $type ) ) {
			foreach ( $type as $key => $selection ) {
				if ( ! is_scalar( $key ) ) {
					continue;
				}
				$selection = is_array( $selection ) ? $selection : array();
				if ( ! isset( $selection['type'] ) ) {
					$selection['type'] = $key;
				}
				$raw[] = $selection;
			}
		}

		$selections = array();
		foreach ( $raw as $selection ) {
			$raw_type = isset( $selection['type'] ) && is_scalar( $selection['type'] ) ? $selection['type'] : '';
			$type_key = $this->normalize_type( (string) $raw_type );
			if ( '' === $type_key || ! isset( $all_fields[ $type_key ] ) || ! is_array( $all_fields[ $type_key ] ) ) {
				throw new InvalidArgumentException( __( 'نوع دادهٔ انتخاب‌شده معتبر نیست.', 'wp-persian-extractor' ) );
			}
			if ( isset( $selections[ $type_key ] ) ) {
				continue;
			}

			$raw_fields = isset( $selection['fields'] ) && is_array( $selection['fields'] ) ? $selection['fields'] : $this->value_for_type( $fields, $type_key, $all_fields );
			$raw_filters = isset( $selection['filters'] ) && is_array( $selection['filters'] ) ? $selection['filters'] : $this->value_for_type( $filters, $type_key, $all_fields );
			$requested   = $this->sanitize_fields( $raw_fields );
			$available   = $this->sanitize_fields( $all_fields[ $type_key ] );
			$selected    = empty( $requested ) ? $available : array_values( array_intersect( $requested, $available ) );
			if ( empty( $selected ) ) {
				throw new InvalidArgumentException( __( 'حداقل یک فیلد معتبر برای نوع دادهٔ انتخاب‌شده لازم است.', 'wp-persian-extractor' ) );
			}

			$selections[ $type_key ] = array(
				'fields'  => $selected,
				'filters' => $this->sanitize_filters( $raw_filters ),
			);
		}

		return $selections;
	}

	/**
	 * Read type-specific input while allowing a common list/filter array.
	 */
	private function value_for_type( array $values, string $type, array $all_fields ): array {
		$keys = array( $type );
		if ( 'postmeta' === $type ) {
			$keys[] = 'meta';
		}
		foreach ( $keys as $key ) {
			if ( isset( $values[ $key ] ) && is_array( $values[ $key ] ) ) {
				return $values[ $key ];
			}
		}

		foreach ( $values as $key => $value ) {
			if ( is_string( $key ) && is_array( $value ) && isset( $all_fields[ $this->normalize_type( $key ) ] ) ) {
				return array();
			}
		}
		return $values;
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
			$field = sanitize_key( wp_unslash( (string) $field ) );
			if ( '' !== $field ) {
				$clean[] = $field;
			}
		}
		return array_values( array_unique( $clean ) );
	}

	/**
	 * @return array<string, mixed>
	 */
	private function sanitize_filters( array $filters ): array {
		$clean = array();
		foreach ( $filters as $key => $value ) {
			if ( ! is_scalar( $key ) ) {
				continue;
			}
			$key = sanitize_key( wp_unslash( (string) $key ) );
			if ( '' === $key ) {
				continue;
			}
			if ( is_array( $value ) ) {
				$clean[ $key ] = $this->sanitize_filters( $value );
			} elseif ( is_scalar( $value ) ) {
				$clean[ $key ] = sanitize_text_field( wp_unslash( (string) $value ) );
			}
		}
		return $clean;
	}

	private function get_exporter( string $format ): WP_PE_Exporter_Interface {
		if ( 'json' === $format ) {
			return new WP_PE_JSON_Exporter();
		}
		if ( 'xlsx' === $format ) {
			if ( ! class_exists( 'WP_PE_XLSX_Exporter' ) ) {
				throw new RuntimeException( __( 'خروجی‌ساز XLSX بارگذاری نشد. فایل‌های افزونه و composer install را بررسی کنید.', 'wp-persian-extractor' ) );
			}
			return new WP_PE_XLSX_Exporter();
		}
		if ( 'pdf' === $format ) {
			if ( ! class_exists( 'WP_PE_PDF_Exporter' ) ) {
				throw new RuntimeException( __( 'خروجی‌ساز PDF بارگذاری نشد. فایل‌های افزونه و composer install را بررسی کنید.', 'wp-persian-extractor' ) );
			}
			return new WP_PE_PDF_Exporter();
		}
		return new WP_PE_CSV_Exporter( $this->get_csv_delimiter() );
	}

	private function get_csv_delimiter(): string {
		$settings = get_option( 'wp_pe_settings', array() );
		return is_array( $settings ) && isset( $settings['csv_delimiter'] ) && is_string( $settings['csv_delimiter'] ) && ';' === $settings['csv_delimiter'] ? ';' : ',';
	}

	private function normalize_type( string $type ): string {
		$type = sanitize_key( wp_unslash( $type ) );
		return 'meta' === $type ? 'postmeta' : $type;
	}

	private function preview_transient_key( int $user_id ): string {
		return 'wp_pe_analysis_preview_' . $user_id;
	}
}

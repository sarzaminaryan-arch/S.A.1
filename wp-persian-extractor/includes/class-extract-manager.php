<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Register extractors and run single or multiple extractions.
 */
class WP_PE_Extract_Manager {

	/**
	 * Registered extractors keyed by canonical type.
	 *
	 * @var array<string, WP_PE_Extractor_Interface>
	 */
	private array $extractors = array();

	/**
	 * Public aliases for canonical types.
	 *
	 * @var array<string, string>
	 */
	private const TYPE_ALIASES = array( 'meta' => 'postmeta' );

	/**
	 * Constructor.
	 */
	public function __construct() {
		$this->register_default_extractors();
	}

	/**
	 * Register an extractor. New types only need a class and this call.
	 *
	 * @param string                   $type      Data type key.
	 * @param WP_PE_Extractor_Interface $extractor Extractor instance.
	 */
	public function register( string $type, WP_PE_Extractor_Interface $extractor ): void {
		$type = sanitize_key( $type );
		if ( '' !== $type ) {
			$this->extractors[ $type ] = $extractor;
		}
	}

	/**
	 * Register built-in extractors.
	 */
	protected function register_default_extractors(): void {
		$this->register( 'posts', new WP_PE_Posts_Extractor() );
		$this->register( 'pages', new WP_PE_Pages_Extractor() );
		$this->register( 'postmeta', new WP_PE_Meta_Extractor() );
		$this->register( 'users', new WP_PE_Users_Extractor() );
		$this->register( 'comments', new WP_PE_Comments_Extractor() );
		$this->register( 'links', new WP_PE_Links_Extractor() );
		$this->register( 'seo', new WP_PE_SEO_Extractor() );
	}

	/**
	 * Get all selectable fields by data type.
	 *
	 * @return array<string, array<int, string>>
	 */
	public function get_all_fields(): array {
		$fields = array();
		foreach ( $this->extractors as $type => $extractor ) {
			$fields[ $type ] = $this->available_fields( $extractor );
		}

		return $fields;
	}

	/**
	 * Extract one data type and limit rows to selected fields.
	 * An empty fields array selects all available fields.
	 *
	 * @param mixed $type    Data type key.
	 * @param array $fields  Selected field names.
	 * @param array $filters Extractor filters.
	 * @return array<int, array<string, mixed>>
	 */
	public function extract( $type, array $fields, array $filters ): array {
		$extractor = $this->get_extractor( $type );
		if ( ! $extractor ) {
			return array();
		}

		$available = $this->available_fields( $extractor );
		$requested = $this->sanitize_fields( $fields );
		$selected  = empty( $requested ) ? $available : array_values( array_intersect( $requested, $available ) );

		if ( empty( $selected ) ) {
			return array();
		}

		$rows = $extractor->extract( $filters );
		$data = array();

		foreach ( $rows as $row ) {
			if ( ! is_array( $row ) ) {
				continue;
			}

			$item = array();
			foreach ( $selected as $field ) {
				$item[ $field ] = array_key_exists( $field, $row ) ? $row[ $field ] : '';
			}
			$data[] = $item;
		}

		return $data;
	}

	/**
	 * Run multiple extractors.
	 *
	 * Each selection accepts: ['fields' => [...], 'filters' => [...]]
	 *
	 * @param array $selections Selections keyed by data type.
	 * @return array<string, array<int, array<string, mixed>>>
	 */
	public function extract_multi( array $selections ): array {
		$result = array();

		foreach ( $selections as $type => $selection ) {
			if ( ! is_scalar( $type ) ) {
				continue;
			}

			$type = $this->resolve_type( (string) $type );
			if ( '' === $type ) {
				continue;
			}

			$selection = is_array( $selection ) ? $selection : array();
			$fields    = isset( $selection['fields'] ) && is_array( $selection['fields'] ) ? $selection['fields'] : array();
			$filters   = isset( $selection['filters'] ) && is_array( $selection['filters'] ) ? $selection['filters'] : array();

			$result[ $type ] = $this->extract( $type, $fields, $filters );
		}

		return $result;
	}

	/**
	 * Get translated field labels for every registered data type.
	 *
	 * @return array<string, array<string, string>>
	 */
	public function get_field_labels(): array {
		$labels = array();
		foreach ( $this->extractors as $type => $extractor ) {
			$labels[ $type ] = array();
			foreach ( $this->available_fields( $extractor ) as $field ) {
				$labels[ $type ][ $field ] = class_exists( 'WP_PE_CSV_Exporter' )
					? WP_PE_CSV_Exporter::get_field_label( $field )
					: ucwords( str_replace( '_', ' ', $field ) );
			}
		}
		return $labels;
	}

	/**
	 * Get a registered extractor.
	 *
	 * @param mixed $type Data type key.
	 * @return WP_PE_Extractor_Interface|null
	 */
	private function get_extractor( $type ): ?WP_PE_Extractor_Interface {
		if ( ! is_scalar( $type ) ) {
			return null;
		}

		$type = $this->resolve_type( (string) $type );
		return isset( $this->extractors[ $type ] ) ? $this->extractors[ $type ] : null;
	}

	/**
	 * Sanitize a type and resolve its alias.
	 *
	 * @param string $type Raw type.
	 * @return string
	 */
	private function resolve_type( string $type ): string {
		$type = sanitize_key( $type );
		return isset( self::TYPE_ALIASES[ $type ] ) ? self::TYPE_ALIASES[ $type ] : $type;
	}

	/**
	 * Get normalized field names from an extractor.
	 *
	 * @param WP_PE_Extractor_Interface $extractor Extractor instance.
	 * @return array<int, string>
	 */
	private function available_fields( WP_PE_Extractor_Interface $extractor ): array {
		$fields = $extractor->get_fields();
		if ( ! array_is_list( $fields ) ) {
			$fields = array_keys( $fields );
		}

		return $this->sanitize_fields( $fields );
	}

	/**
	 * Sanitize and unique field names.
	 *
	 * @param array $fields Raw field names.
	 * @return array<int, string>
	 */
	private function sanitize_fields( array $fields ): array {
		$normalized = array();
		foreach ( $fields as $field ) {
			if ( ! is_scalar( $field ) ) {
				continue;
			}

			$field = sanitize_key( wp_unslash( (string) $field ) );
			if ( '' !== $field ) {
				$normalized[] = $field;
			}
		}

		return array_values( array_unique( $normalized ) );
	}
}

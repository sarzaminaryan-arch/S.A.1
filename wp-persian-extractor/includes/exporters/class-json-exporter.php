<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Export the stable JSON document contract.
 */
class WP_PE_JSON_Exporter implements WP_PE_Exporter_Interface {

	public function get_mime(): string {
		return 'application/json; charset=UTF-8';
	}

	public function get_extension(): string {
		return 'json';
	}

	/**
	 * Build meta/summary/selections/data and encode Unicode as readable JSON.
	 *
	 * @param array $data    Rows keyed by data type.
	 * @param array $summary Numeric analyzer results.
	 * @param array $meta    Export metadata and selections.
	 */
	public function export( array $data, array $summary, array $meta ): string {
		$selections = $this->normalize_selections( isset( $meta['selections'] ) && is_array( $meta['selections'] ) ? $meta['selections'] : array() );
		$clean_data = array();

		foreach ( $data as $type => $rows ) {
			if ( ! is_scalar( $type ) || ! is_array( $rows ) ) {
				continue;
			}
			$type = $this->normalize_type( (string) $type );
			if ( '' === $type ) {
				continue;
			}
			$clean_rows = array();
			foreach ( $rows as $row ) {
				if ( is_array( $row ) ) {
					$clean_rows[] = $this->sanitize_value( $row );
				}
			}
			$clean_data[ $type ] = $clean_rows;
		}

		$document = array(
			'meta'       => array(
				'plugin'       => $this->text( isset( $meta['plugin'] ) ? $meta['plugin'] : 'WP Persian Extractor' ),
				'version'      => $this->text( isset( $meta['version'] ) ? $meta['version'] : ( defined( 'WP_PE_VERSION' ) ? WP_PE_VERSION : '1.0.0' ) ),
				'generated_at' => $this->text( isset( $meta['generated_at'] ) ? $meta['generated_at'] : gmdate( 'Y-m-d\TH:i:s\Z' ) ),
				'site_url'     => esc_url_raw( $this->text( isset( $meta['site_url'] ) ? $meta['site_url'] : ( function_exists( 'home_url' ) ? home_url() : '' ) ) ),
				'locale'       => $this->text( isset( $meta['locale'] ) ? $meta['locale'] : ( function_exists( 'get_locale' ) ? get_locale() : 'fa_IR' ) ),
			),
			'summary'    => $this->sanitize_value( $summary ),
			'selections' => $selections,
			'data'       => empty( $clean_data ) ? new stdClass() : $clean_data,
		);

		$flags = JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT | JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_INVALID_UTF8_SUBSTITUTE;
		$json  = json_encode( $document, $flags );
		if ( false === $json ) {
			throw new RuntimeException( sprintf( __( 'کدگذاری JSON ناموفق بود: %s', 'wp-persian-extractor' ), json_last_error_msg() ) );
		}

		return $json;
	}

	/**
	 * Normalize public selections to a list containing only type and fields.
	 *
	 * @param array $selections Raw selections.
	 * @return array<int, array{type: string, fields: array<int, string>}>
	 */
	private function normalize_selections( array $selections ): array {
		$normalized = array();
		foreach ( $selections as $key => $selection ) {
			if ( is_scalar( $selection ) && is_string( $key ) ) {
				$selection = array( 'type' => $key, 'fields' => array() );
			} elseif ( is_scalar( $selection ) ) {
				$selection = array( 'type' => $selection, 'fields' => array() );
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

			$fields = array();
			if ( isset( $selection['fields'] ) && is_array( $selection['fields'] ) ) {
				foreach ( $selection['fields'] as $field ) {
					if ( is_scalar( $field ) ) {
						$field = sanitize_key( (string) $field );
						if ( '' !== $field ) {
							$fields[] = $field;
						}
					}
				}
			}
			$normalized[] = array(
				'type'   => $type,
				'fields' => array_values( array_unique( $fields ) ),
			);
		}
		return $normalized;
	}

	/**
	 * Recursively make strings safe without converting numbers to strings.
	 *
	 * @param mixed $value Raw value.
	 * @return mixed
	 */
	private function sanitize_value( $value ) {
		if ( is_string( $value ) ) {
			return wp_kses_post( $value );
		}
		if ( is_array( $value ) ) {
			$clean = array();
			foreach ( $value as $key => $item ) {
				$clean[ $key ] = $this->sanitize_value( $item );
			}
			return $clean;
		}
		if ( is_object( $value ) ) {
			if ( method_exists( $value, '__toString' ) ) {
				return wp_kses_post( (string) $value );
			}
			$encoded = wp_json_encode( $value );
			return is_string( $encoded ) ? wp_kses_post( $encoded ) : '';
		}
		if ( is_resource( $value ) ) {
			return '';
		}
		return $value;
	}

	private function text( $value ): string {
		return is_scalar( $value ) ? sanitize_text_field( (string) $value ) : '';
	}

	private function normalize_type( string $type ): string {
		$type = sanitize_key( $type );
		return 'meta' === $type ? 'postmeta' : $type;
	}
}

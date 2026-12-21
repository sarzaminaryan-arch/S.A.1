<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Extract selected post meta keys with get_post_meta().
 */
class WP_PE_Meta_Extractor implements WP_PE_Extractor_Interface {

	/**
	 * Get selectable field names.
	 *
	 * @return array<int, string>
	 */
	public function get_fields(): array {
		return array( 'post_id', 'meta_key', 'meta_value' );
	}

	/**
	 * Extract selected meta rows.
	 *
	 * @param array $filters Post type and meta keys filters.
	 * @return array<int, array<string, mixed>>
	 */
	public function extract( array $filters ): array {
		$meta_keys = $this->string_list( isset( $filters['meta_keys'] ) ? $filters['meta_keys'] : '', false );
		if ( empty( $meta_keys ) ) {
			return array();
		}

		$post_types = $this->string_list( isset( $filters['post_type'] ) ? $filters['post_type'] : '', true );
		if ( empty( $post_types ) ) {
			$post_types = array( 'post' );
		}

		$args = array(
			'post_type'      => 1 === count( $post_types ) ? $post_types[0] : $post_types,
			'post_status'    => 'any',
			'posts_per_page' => -1,
			'no_found_rows'  => true,
			'fields'         => 'ids',
			'orderby'        => 'ID',
			'order'          => 'ASC',
		);

		$query = new WP_Query( $args );
		$rows  = array();

		foreach ( $query->posts as $post_id ) {
			$post_id = absint( $post_id );
			if ( $post_id <= 0 ) {
				continue;
			}

			foreach ( $meta_keys as $meta_key ) {
				$values = get_post_meta( $post_id, $meta_key, false );
				if ( ! is_array( $values ) ) {
					continue;
				}

				foreach ( $values as $value ) {
					$rows[] = array(
						'post_id'    => $post_id,
						'meta_key'   => $meta_key,
						'meta_value' => $this->normalize_value( $value ),
					);
				}
			}
		}

		return $rows;
	}

	/**
	 * Convert a meta value to a portable scalar representation.
	 *
	 * @param mixed $value Raw meta value.
	 * @return string
	 */
	private function normalize_value( $value ): string {
		if ( null === $value ) {
			return '';
		}
		if ( is_bool( $value ) ) {
			return $value ? '1' : '0';
		}
		if ( is_scalar( $value ) ) {
			return (string) $value;
		}

		$encoded = wp_json_encode( $value );
		return is_string( $encoded ) ? $encoded : '';
	}

	/**
	 * Sanitize a comma-separated string or an array into a unique list.
	 *
	 * @param mixed $value   Raw filter value.
	 * @param bool  $as_key  Whether to apply sanitize_key().
	 * @return array<int, string>
	 */
	private function string_list( $value, bool $as_key ): array {
		if ( is_string( $value ) ) {
			$value = explode( ',', $value );
		} elseif ( is_scalar( $value ) ) {
			$value = array( $value );
		}

		if ( ! is_array( $value ) ) {
			return array();
		}

		$items = array();
		foreach ( $value as $item ) {
			if ( ! is_scalar( $item ) ) {
				continue;
			}

			$item = wp_unslash( (string) $item );
			$item = $as_key ? sanitize_key( $item ) : sanitize_text_field( $item );
			if ( '' !== $item ) {
				$items[] = $item;
			}
		}

		return array_values( array_unique( $items ) );
	}
}

<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Extract posts with WP_Query.
 */
class WP_PE_Posts_Extractor implements WP_PE_Extractor_Interface {

	/**
	 * Get selectable field names.
	 *
	 * @return array<int, string>
	 */
	public function get_fields(): array {
		return array(
			'post_id',
			'title',
			'content',
			'excerpt',
			'date',
			'author',
			'categories',
			'tags',
			'status',
			'permalink',
			'post_type',
		);
	}

	/**
	 * Extract posts.
	 *
	 * @param array $filters Query filters.
	 * @return array<int, array<string, mixed>>
	 */
	public function extract( array $filters ): array {
		$post_type = $this->key_filter( $filters, 'post_type' );
		$status    = $this->key_filter( $filters, 'status' );

		$args = array(
			'post_type'      => '' !== $post_type ? $post_type : 'post',
			'post_status'    => '' !== $status ? $status : 'any',
			'posts_per_page' => -1,
			'no_found_rows'  => true,
			'fields'         => 'all',
			'orderby'        => 'ID',
			'order'          => 'ASC',
		);

		$category_id = $this->int_filter( $filters, 'category_id' );
		if ( $category_id > 0 ) {
			$args['cat'] = $category_id;
		}

		$author_id = $this->int_filter( $filters, 'author_id' );
		if ( $author_id > 0 ) {
			$args['author'] = $author_id;
		}

		$search = $this->text_filter( $filters, 'search' );
		if ( '' !== $search ) {
			$args['s'] = $search;
		}

		$date_query = $this->date_query( $filters );
		if ( ! empty( $date_query ) ) {
			$args['date_query'] = $date_query;
		}

		$query = new WP_Query( $args );
		$rows  = array();

		foreach ( $query->posts as $post ) {
			if ( ! $post instanceof WP_Post ) {
				continue;
			}

			$categories = wp_get_post_categories( $post->ID, array( 'fields' => 'names' ) );
			$tags       = wp_get_post_tags( $post->ID, array( 'fields' => 'names' ) );
			$permalink  = get_permalink( $post );

			$rows[] = array(
				'post_id'    => (int) $post->ID,
				'title'      => (string) get_the_title( $post ),
				'content'    => (string) $post->post_content,
				'excerpt'    => (string) $post->post_excerpt,
				'date'       => (string) $post->post_date,
				'author'     => (string) get_the_author_meta( 'display_name', $post->post_author ),
				'categories' => $this->term_names( $categories ),
				'tags'       => $this->term_names( $tags ),
				'status'     => (string) $post->post_status,
				'permalink'  => is_string( $permalink ) ? $permalink : '',
				'post_type'  => (string) $post->post_type,
			);
		}

		return $rows;
	}

	/**
	 * Normalize term names.
	 *
	 * @param mixed $terms Term query result.
	 * @return array<int, string>
	 */
	private function term_names( $terms ): array {
		if ( is_wp_error( $terms ) || ! is_array( $terms ) ) {
			return array();
		}

		return array_values(
			array_map(
				static function ( $name ): string {
					return (string) $name;
				},
				$terms
			)
		);
	}

	/**
	 * Build an inclusive date query.
	 *
	 * @param array $filters Query filters.
	 * @return array
	 */
	private function date_query( array $filters ): array {
		$after  = $this->date_boundary( $filters, 'date_from', false );
		$before = $this->date_boundary( $filters, 'date_to', true );
		$query  = array();

		if ( '' !== $after ) {
			$query['after'] = $after;
		}
		if ( '' !== $before ) {
			$query['before'] = $before;
		}
		if ( ! empty( $query ) ) {
			$query['inclusive'] = true;
		}

		return $query;
	}

	/**
	 * Sanitize a date boundary.
	 *
	 * @param array  $filters Query filters.
	 * @param string $key     Filter key.
	 * @param bool   $end     Whether this is the end boundary.
	 * @return string
	 */
	private function date_boundary( array $filters, string $key, bool $end ): string {
		$value = $this->text_filter( $filters, $key );
		if ( '' === $value ) {
			return '';
		}

		try {
			$date = new DateTimeImmutable( $value, wp_timezone() );
		} catch ( Exception $e ) {
			return '';
		}

		if ( 1 === preg_match( '/^\d{4}-\d{2}-\d{2}$/', $value ) ) {
			return $date->format( 'Y-m-d' ) . ( $end ? ' 23:59:59' : ' 00:00:00' );
		}

		return $date->format( 'Y-m-d H:i:s' );
	}

	/**
	 * Read a text filter.
	 *
	 * @param array  $filters Query filters.
	 * @param string $key     Filter key.
	 * @return string
	 */
	private function text_filter( array $filters, string $key ): string {
		if ( ! isset( $filters[ $key ] ) || ! is_scalar( $filters[ $key ] ) ) {
			return '';
		}

		return sanitize_text_field( wp_unslash( (string) $filters[ $key ] ) );
	}

	/**
	 * Read a key filter.
	 *
	 * @param array  $filters Query filters.
	 * @param string $key     Filter key.
	 * @return string
	 */
	private function key_filter( array $filters, string $key ): string {
		if ( ! isset( $filters[ $key ] ) || ! is_scalar( $filters[ $key ] ) ) {
			return '';
		}

		return sanitize_key( wp_unslash( (string) $filters[ $key ] ) );
	}

	/**
	 * Read an integer filter.
	 *
	 * @param array  $filters Query filters.
	 * @param string $key     Filter key.
	 * @return int
	 */
	private function int_filter( array $filters, string $key ): int {
		if ( ! isset( $filters[ $key ] ) || ! is_scalar( $filters[ $key ] ) ) {
			return 0;
		}

		return absint( wp_unslash( (string) $filters[ $key ] ) );
	}
}

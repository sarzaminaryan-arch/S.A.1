<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Extract pages with WP_Query.
 */
class WP_PE_Pages_Extractor implements WP_PE_Extractor_Interface {

	/**
	 * Get selectable field names.
	 *
	 * @return array<int, string>
	 */
	public function get_fields(): array {
		return array( 'page_id', 'title', 'content', 'template', 'date', 'status', 'permalink' );
	}

	/**
	 * Extract pages.
	 *
	 * @param array $filters Query filters.
	 * @return array<int, array<string, mixed>>
	 */
	public function extract( array $filters ): array {
		$status = $this->key_filter( $filters, 'status' );
		$args   = array(
			'post_type'      => 'page',
			'post_status'    => '' !== $status ? $status : 'any',
			'posts_per_page' => -1,
			'no_found_rows'  => true,
			'fields'         => 'all',
			'orderby'        => 'ID',
			'order'          => 'ASC',
		);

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

			$template  = get_page_template_slug( $post->ID );
			$permalink = get_permalink( $post );

			$rows[] = array(
				'page_id'   => (int) $post->ID,
				'title'     => (string) get_the_title( $post ),
				'content'   => (string) $post->post_content,
				'template'  => is_string( $template ) && '' !== $template ? $template : 'default',
				'date'      => (string) $post->post_date,
				'status'    => (string) $post->post_status,
				'permalink' => is_string( $permalink ) ? $permalink : '',
			);
		}

		return $rows;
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
}

<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Extract comments with WP_Comment_Query.
 */
class WP_PE_Comments_Extractor implements WP_PE_Extractor_Interface {

	/**
	 * Get selectable field names.
	 *
	 * @return array<int, string>
	 */
	public function get_fields(): array {
		return array( 'comment_id', 'comment_content', 'comment_author', 'comment_date', 'comment_approved', 'post_id' );
	}

	/**
	 * Extract comments.
	 *
	 * @param array $filters Comment filters.
	 * @return array<int, array<string, mixed>>
	 */
	public function extract( array $filters ): array {
		$status = $this->key_filter( $filters, 'status' );
		$aliases = array(
			'approved' => 'approve',
			'pending'  => 'hold',
			'1'        => 'approve',
			'0'        => 'hold',
		);
		if ( isset( $aliases[ $status ] ) ) {
			$status = $aliases[ $status ];
		}
		if ( '' === $status ) {
			$status = 'all';
		}
		if ( ! in_array( $status, array( 'all', 'approve', 'hold', 'spam', 'trash' ), true ) ) {
			return array();
		}

		$args = array(
			'status'       => $status,
			'number'       => 0,
			'no_found_rows' => true,
			'orderby'      => 'comment_ID',
			'order'        => 'ASC',
		);

		$post_id = $this->int_filter( $filters, 'post_id' );
		if ( $post_id > 0 ) {
			$args['post_id'] = $post_id;
		}

		$date_query = $this->date_query( $filters );
		if ( ! empty( $date_query ) ) {
			$args['date_query'] = $date_query;
		}

		$query    = new WP_Comment_Query( $args );
		$comments = $query->get_comments();
		$rows     = array();

		if ( ! is_array( $comments ) ) {
			return $rows;
		}

		foreach ( $comments as $comment ) {
			if ( ! $comment instanceof WP_Comment ) {
				continue;
			}

			$rows[] = array(
				'comment_id'      => (int) $comment->comment_ID,
				'comment_content' => (string) $comment->comment_content,
				'comment_author'  => (string) $comment->comment_author,
				'comment_date'    => (string) $comment->comment_date,
				'comment_approved' => (string) $comment->comment_approved,
				'post_id'         => (int) $comment->comment_post_ID,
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

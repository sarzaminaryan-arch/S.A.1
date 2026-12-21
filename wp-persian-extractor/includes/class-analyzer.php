<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Calculate numeric summaries for extracted data.
 */
class WP_PE_Analyzer {

	/**
	 * Analyze rows keyed by data type.
	 *
	 * Content length is the average byte length from strlen() across posts and
	 * pages that contain a scalar content field. Empty datasets produce zero.
	 *
	 * @param array $data Extracted rows keyed by type.
	 * @return array<string, int|float>
	 */
	public function analyze( array $data ): array {
		$posts    = $this->rows( $data, 'posts' );
		$pages    = $this->rows( $data, 'pages' );
		$seo_rows = $this->rows( $data, 'seo' );
		$links    = $this->rows( $data, 'links' );

		$content_length = 0;
		$content_count  = 0;
		foreach ( array( $posts, $pages ) as $rows ) {
			foreach ( $rows as $row ) {
				if ( ! is_array( $row ) || ! isset( $row['content'] ) || ! is_scalar( $row['content'] ) ) {
					continue;
				}
				$content_length += strlen( (string) $row['content'] );
				++$content_count;
			}
		}

		$summary = array(
			'total_posts'             => count( $posts ),
			'total_pages'             => count( $pages ),
			'total_users'             => count( $this->rows( $data, 'users' ) ),
			'total_comments'          => count( $this->rows( $data, 'comments' ) ),
			'missing_seo_title'       => 0,
			'missing_meta_description' => 0,
			'internal_links'          => 0,
			'external_links'          => 0,
			'avg_content_length'      => $content_count > 0 ? $content_length / $content_count : 0,
			'posts_without_category'  => 0,
			'noindex_count'           => 0,
		);

		foreach ( $seo_rows as $row ) {
			if ( ! is_array( $row ) ) {
				continue;
			}
			if ( $this->is_empty( isset( $row['seo_title'] ) ? $row['seo_title'] : null ) ) {
				++$summary['missing_seo_title'];
			}
			if ( $this->is_empty( isset( $row['meta_description'] ) ? $row['meta_description'] : null ) ) {
				++$summary['missing_meta_description'];
			}
			if ( $this->is_noindex( isset( $row['noindex'] ) ? $row['noindex'] : false ) ) {
				++$summary['noindex_count'];
			}
		}

		foreach ( $links as $row ) {
			if ( ! is_array( $row ) || ! isset( $row['link_type'] ) ) {
				continue;
			}
			$type = sanitize_key( (string) $row['link_type'] );
			if ( 'internal' === $type ) {
				++$summary['internal_links'];
			} elseif ( 'external' === $type ) {
				++$summary['external_links'];
			}
		}

		foreach ( $posts as $row ) {
			if ( is_array( $row ) && $this->is_empty( isset( $row['categories'] ) ? $row['categories'] : null ) ) {
				++$summary['posts_without_category'];
			}
		}

		return $summary;
	}

	/**
	 * Return a row list without emitting notices for missing types.
	 *
	 * @param array  $data Extracted data.
	 * @param string $type Data type.
	 * @return array<int, mixed>
	 */
	private function rows( array $data, string $type ): array {
		return isset( $data[ $type ] ) && is_array( $data[ $type ] ) ? array_values( $data[ $type ] ) : array();
	}

	/**
	 * Check an empty title, description, or category value.
	 *
	 * @param mixed $value Raw value.
	 */
	private function is_empty( $value ): bool {
		if ( null === $value || array() === $value ) {
			return true;
		}
		if ( is_string( $value ) ) {
			return '' === trim( $value );
		}
		if ( is_array( $value ) ) {
			foreach ( $value as $item ) {
				if ( ! $this->is_empty( $item ) ) {
					return false;
				}
			}
			return true;
		}
		return false;
	}

	/**
	 * Normalize the boolean/noindex representations used by SEO extractors.
	 *
	 * @param mixed $value Raw noindex value.
	 */
	private function is_noindex( $value ): bool {
		if ( is_bool( $value ) ) {
			return $value;
		}
		if ( is_numeric( $value ) ) {
			return 0 !== (int) $value;
		}
		if ( is_string( $value ) ) {
			$value = strtolower( trim( $value ) );
			return in_array( $value, array( '1', 'true', 'yes', 'noindex' ), true ) || false !== strpos( $value, 'noindex' );
		}
		if ( is_array( $value ) ) {
			foreach ( $value as $item ) {
				if ( $this->is_noindex( $item ) ) {
					return true;
				}
			}
		}
		return false;
	}
}

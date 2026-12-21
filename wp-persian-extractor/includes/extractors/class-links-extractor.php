<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Extract links from post and page content with DOMDocument.
 */
class WP_PE_Links_Extractor implements WP_PE_Extractor_Interface {

	/**
	 * Get selectable field names.
	 *
	 * @return array<int, string>
	 */
	public function get_fields(): array {
		return array( 'source_post_id', 'anchor_text', 'href', 'link_type', 'domain', 'rel', 'target' );
	}

	/**
	 * Extract links. Supports post_type and link_type filters.
	 *
	 * @param array $filters Link filters.
	 * @return array<int, array<string, mixed>>
	 */
	public function extract( array $filters ): array {
		$link_type = $this->key_filter( $filters, 'link_type' );
		if ( '' !== $link_type && ! in_array( $link_type, array( 'internal', 'external' ), true ) ) {
			return array();
		}

		if ( ! class_exists( 'DOMDocument' ) || ! function_exists( 'libxml_use_internal_errors' ) ) {
			return array();
		}

		$post_types = $this->string_list( isset( $filters['post_type'] ) ? $filters['post_type'] : '' );
		if ( empty( $post_types ) ) {
			$post_types = array( 'post', 'page' );
		}

		$args = array(
			'post_type'      => 1 === count( $post_types ) ? $post_types[0] : $post_types,
			'post_status'    => 'any',
			'posts_per_page' => -1,
			'no_found_rows'  => true,
			'fields'         => 'all',
			'orderby'        => 'ID',
			'order'          => 'ASC',
		);

		$query     = new WP_Query( $args );
		$home_host = $this->normalize_host( wp_parse_url( home_url(), PHP_URL_HOST ) );
		$rows      = array();

		foreach ( $query->posts as $post ) {
			if ( ! $post instanceof WP_Post || '' === trim( (string) $post->post_content ) ) {
				continue;
			}

			$links = $this->parse_content( (int) $post->ID, (string) $post->post_content, $home_host );
			foreach ( $links as $link ) {
				if ( '' !== $link_type && $link_type !== $link['link_type'] ) {
					continue;
				}
				$rows[] = $link;
			}
		}

		return $rows;
	}

	/**
	 * Parse all anchor elements in an HTML fragment.
	 *
	 * @param int    $post_id   Source post ID.
	 * @param string $content   Raw post content.
	 * @param string $home_host Normalized home host.
	 * @return array<int, array<string, mixed>>
	 */
	private function parse_content( int $post_id, string $content, string $home_host ): array {
		$dom     = new DOMDocument();
		$loaded  = false;
		$previous = libxml_use_internal_errors( true );

		try {
			$loaded = $dom->loadHTML(
				'<?xml encoding="UTF-8"?>' . $content,
				LIBXML_NOERROR | LIBXML_NOWARNING | LIBXML_NONET
			);
		} catch ( Throwable $e ) {
			$loaded = false;
		} finally {
			libxml_clear_errors();
			libxml_use_internal_errors( $previous );
		}

		if ( ! $loaded ) {
			return array();
		}

		$rows = array();
		foreach ( $dom->getElementsByTagName( 'a' ) as $node ) {
			if ( ! $node instanceof DOMElement ) {
				continue;
			}

			$href = trim( $node->getAttribute( 'href' ) );
			if ( '' === $href ) {
				continue;
			}

			$parts  = wp_parse_url( $href );
			$parts  = is_array( $parts ) ? $parts : array();
			$host   = $this->normalize_host( isset( $parts['host'] ) ? $parts['host'] : '' );
			$scheme = isset( $parts['scheme'] ) ? strtolower( trim( (string) $parts['scheme'] ) ) : '';

			if ( '' === $host ) {
				$type = '' === $scheme ? 'internal' : 'external';
			} else {
				$type = $host === $home_host ? 'internal' : 'external';
			}

			$anchor     = trim( $node->textContent );
			$normalized = preg_replace( '/\s+/u', ' ', $anchor );
			if ( is_string( $normalized ) ) {
				$anchor = trim( $normalized );
			}

			$rows[] = array(
				'source_post_id' => $post_id,
				'anchor_text'    => $anchor,
				'href'           => $href,
				'link_type'      => $type,
				'domain'         => '' !== $host ? $host : ( 'internal' === $type ? $home_host : '' ),
				'rel'            => $node->getAttribute( 'rel' ),
				'target'         => $node->getAttribute( 'target' ),
			);
		}

		return $rows;
	}

	/**
	 * Normalize a host for comparison.
	 *
	 * @param mixed $host Raw host.
	 * @return string
	 */
	private function normalize_host( $host ): string {
		if ( ! is_string( $host ) ) {
			return '';
		}

		return strtolower( rtrim( trim( $host ), '.' ) );
	}

	/**
	 * Sanitize a comma-separated string or array of post types.
	 *
	 * @param mixed $value Raw filter value.
	 * @return array<int, string>
	 */
	private function string_list( $value ): array {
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

			$item = sanitize_key( wp_unslash( (string) $item ) );
			if ( '' !== $item ) {
				$items[] = $item;
			}
		}

		return array_values( array_unique( $items ) );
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

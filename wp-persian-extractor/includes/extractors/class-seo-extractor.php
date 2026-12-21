<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Extract SEO data from Yoast, Rank Math, or WordPress fallbacks.
 */
class WP_PE_SEO_Extractor implements WP_PE_Extractor_Interface {

	/**
	 * Get selectable field names.
	 *
	 * @return array<int, string>
	 */
	public function get_fields(): array {
		return array( 'post_id', 'seo_title', 'meta_description', 'canonical', 'noindex', 'source_plugin' );
	}

	/**
	 * Extract SEO rows. Supports post_type, post_id, and source_plugin filters.
	 *
	 * @param array $filters SEO filters.
	 * @return array<int, array<string, mixed>>
	 */
	public function extract( array $filters ): array {
		$source_filter = $this->key_filter( $filters, 'source_plugin' );
		if ( '' !== $source_filter && ! in_array( $source_filter, array( 'yoast', 'rankmath', 'wordpress' ), true ) ) {
			return array();
		}

		$sources = $this->active_sources();
		if ( 'wordpress' === $source_filter && ! empty( $sources ) ) {
			return array();
		}
		if ( '' !== $source_filter && 'wordpress' !== $source_filter ) {
			if ( ! in_array( $source_filter, $sources, true ) ) {
				return array();
			}
			$sources = array( $source_filter );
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

		$post_id = $this->int_filter( $filters, 'post_id' );
		if ( $post_id > 0 ) {
			$args['post__in'] = array( $post_id );
		}

		$query = new WP_Query( $args );
		$rows  = array();

		foreach ( $query->posts as $post ) {
			if ( ! $post instanceof WP_Post ) {
				continue;
			}

			if ( empty( $sources ) ) {
				$rows[] = $this->wordpress_row( $post );
				continue;
			}

			$source  = $this->resolve_source( (int) $post->ID, $sources );
			$rows[]  = $this->plugin_row( (int) $post->ID, $source );
		}

		return $rows;
	}

	/**
	 * Build a row for an active SEO plugin.
	 *
	 * @param int    $post_id Post ID.
	 * @param string $source  Source plugin key.
	 * @return array<string, mixed>
	 */
	private function plugin_row( int $post_id, string $source ): array {
		$keys = $this->meta_keys( $source );

		return array(
			'post_id'          => $post_id,
			'seo_title'        => $this->meta_string( $post_id, $keys['title'] ),
			'meta_description' => $this->meta_string( $post_id, $keys['description'] ),
			'canonical'        => $this->meta_string( $post_id, $keys['canonical'] ),
			'noindex'          => $this->is_noindex( get_post_meta( $post_id, $keys['robots'], true ) ),
			'source_plugin'    => $source,
		);
	}

	/**
	 * Build a WordPress fallback row.
	 *
	 * @param WP_Post $post Post object.
	 * @return array<string, mixed>
	 */
	private function wordpress_row( WP_Post $post ): array {
		$permalink = get_permalink( $post );

		return array(
			'post_id'          => (int) $post->ID,
			'seo_title'        => (string) $post->post_title,
			'meta_description' => (string) $post->post_excerpt,
			'canonical'        => is_string( $permalink ) ? $permalink : '',
			'noindex'          => 0 === (int) get_option( 'blog_public', 1 ),
			'source_plugin'    => 'wordpress',
		);
	}

	/**
	 * Resolve the source with data for a post; first active source is the fallback.
	 *
	 * @param int   $post_id Post ID.
	 * @param array $sources Active source keys.
	 * @return string
	 */
	private function resolve_source( int $post_id, array $sources ): string {
		foreach ( $sources as $source ) {
			if ( $this->source_has_data( $post_id, $source ) ) {
				return $source;
			}
		}

		return $sources[0];
	}

	/**
	 * Check whether a source has at least one non-empty SEO value.
	 *
	 * @param int    $post_id Post ID.
	 * @param string $source  Source plugin key.
	 * @return bool
	 */
	private function source_has_data( int $post_id, string $source ): bool {
		foreach ( $this->meta_keys( $source ) as $meta_key ) {
			if ( '' !== $this->meta_string( $post_id, $meta_key ) ) {
				return true;
			}
		}

		return false;
	}

	/**
	 * Get source-specific meta key map.
	 *
	 * @param string $source Source plugin key.
	 * @return array<string, string>
	 */
	private function meta_keys( string $source ): array {
		$maps = array(
			'yoast'    => array(
				'title'       => '_yoast_wpseo_title',
				'description' => '_yoast_wpseo_metadesc',
				'canonical'   => '_yoast_wpseo_canonical',
				'robots'      => '_yoast_wpseo_meta-robots-noindex',
			),
			'rankmath' => array(
				'title'       => 'rank_math_title',
				'description' => 'rank_math_description',
				'canonical'   => 'rank_math_canonical_url',
				'robots'      => 'rank_math_robots',
			),
		);

		return isset( $maps[ $source ] ) ? $maps[ $source ] : array();
	}

	/**
	 * Read a meta value as a string.
	 *
	 * @param int    $post_id  Post ID.
	 * @param string $meta_key Meta key.
	 * @return string
	 */
	private function meta_string( int $post_id, string $meta_key ): string {
		if ( '' === $meta_key ) {
			return '';
		}

		$value = get_post_meta( $post_id, $meta_key, true );
		if ( null === $value ) {
			return '';
		}
		if ( is_bool( $value ) ) {
			return $value ? '1' : '0';
		}
		if ( is_scalar( $value ) ) {
			return (string) $value;
		}
		if ( is_array( $value ) && empty( $value ) ) {
			return '';
		}

		$encoded = wp_json_encode( $value );
		return is_string( $encoded ) ? $encoded : '';
	}

	/**
	 * Normalize robots values from supported plugins.
	 *
	 * @param mixed $value Raw robots value.
	 * @return bool
	 */
	private function is_noindex( $value ): bool {
		if ( is_bool( $value ) ) {
			return $value;
		}

		if ( is_array( $value ) ) {
			if ( isset( $value['index'] ) && $this->is_noindex( $value['index'] ) ) {
				return true;
			}
			if ( isset( $value['noindex'] ) && $this->is_noindex( $value['noindex'] ) ) {
				return true;
			}
			foreach ( $value as $item ) {
				if ( is_string( $item ) && 'noindex' === strtolower( trim( $item ) ) ) {
					return true;
				}
			}
			return false;
		}

		if ( ! is_scalar( $value ) ) {
			return false;
		}

		$value = strtolower( trim( (string) $value ) );
		return in_array( $value, array( '1', 'true', 'yes', 'noindex' ), true ) || false !== strpos( $value, 'noindex' );
	}

	/**
	 * Detect active supported SEO plugins.
	 *
	 * @return array<int, string>
	 */
	private function active_sources(): array {
		$sources = array();

		if ( $this->is_plugin_active( 'wordpress-seo/wp-seo.php', 'WPSEO_VERSION', 'WPSEO_Version' ) ) {
			$sources[] = 'yoast';
		}
		if ( $this->is_plugin_active( 'seo-by-rank-math/rank-math.php', 'RANK_MATH_VERSION', 'RankMath' ) ) {
			$sources[] = 'rankmath';
		}

		return $sources;
	}

	/**
	 * Check a plugin without requiring admin includes on the frontend.
	 *
	 * @param string $plugin_file Plugin basename.
	 * @param string $constant    Version constant.
	 * @param string $class       Marker class.
	 * @return bool
	 */
	private function is_plugin_active( string $plugin_file, string $constant, string $class ): bool {
		if ( defined( $constant ) || class_exists( $class ) ) {
			return true;
		}
		if ( function_exists( 'is_plugin_active' ) && is_plugin_active( $plugin_file ) ) {
			return true;
		}

		$active = get_option( 'active_plugins', array() );
		if ( is_array( $active ) && in_array( $plugin_file, $active, true ) ) {
			return true;
		}

		if ( is_multisite() ) {
			$network = get_site_option( 'active_sitewide_plugins', array() );
			if ( is_array( $network ) && array_key_exists( $plugin_file, $network ) ) {
				return true;
			}
		}

		return false;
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

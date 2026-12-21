<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Contract for all data extractors.
 */
interface WP_PE_Extractor_Interface {

	/**
	 * Get selectable field names.
	 *
	 * @return array<int, string>
	 */
	public function get_fields(): array;

	/**
	 * Extract rows in memory.
	 *
	 * @param array $filters Sanitizable filters.
	 * @return array<int, array<string, mixed>>
	 */
	public function extract( array $filters ): array;
}

<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Contract for file exporters.
 */
interface WP_PE_Exporter_Interface {

	/**
	 * Get the download MIME type.
	 */
	public function get_mime(): string;

	/**
	 * Get the filename extension without a dot.
	 */
	public function get_extension(): string;

	/**
	 * Export data in memory.
	 *
	 * @param array $data    Rows keyed by data type.
	 * @param array $summary Numeric analyzer results.
	 * @param array $meta    Export metadata and selections.
	 */
	public function export( array $data, array $summary, array $meta ): string;
}

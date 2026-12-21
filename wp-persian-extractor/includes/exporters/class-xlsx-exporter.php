<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Export summary and typed data sheets as an Office Open XML workbook.
 */
class WP_PE_XLSX_Exporter implements WP_PE_Exporter_Interface {

	public function get_mime(): string {
		return 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
	}

	public function get_extension(): string {
		return 'xlsx';
	}

	/**
	 * Build the workbook in memory and return its binary XLSX content.
	 *
	 * @param array $data    Extracted rows keyed by type.
	 * @param array $summary Numeric analyzer results.
	 * @param array $meta    Export metadata, selections, and translated labels.
	 */
	public function export( array $data, array $summary, array $meta ): string {
		$this->assert_available();

		$spreadsheet = new PhpOffice\PhpSpreadsheet\Spreadsheet();
		$temp_file   = '';

		try {
			$spreadsheet->getDefaultStyle()->getFont()->setName( 'Tahoma' )->setSize( 11 );
			$spreadsheet->getDefaultStyle()->getAlignment()->setHorizontal(
				PhpOffice\PhpSpreadsheet\Style\Alignment::HORIZONTAL_RIGHT
			);
			$spreadsheet->getDefaultStyle()->getAlignment()->setVertical(
				PhpOffice\PhpSpreadsheet\Style\Alignment::VERTICAL_TOP
			);

			$summary_sheet = $spreadsheet->getActiveSheet();
			$summary_sheet->setTitle( 'summary' );
			$summary_sheet->setRightToLeft( true );
			$this->write_summary_sheet( $summary_sheet, $summary );

			$selections = WP_PE_Exporter_Helper::normalize_selections( $data, $meta );
			foreach ( $selections as $type => $selection ) {
				$sheet = $spreadsheet->createSheet();
				$sheet->setTitle( $this->unique_sheet_title( $spreadsheet, WP_PE_Exporter_Helper::get_type_label( $type, $meta ) ) );
				$sheet->setRightToLeft( true );
				$this->write_data_sheet( $sheet, $type, $selection['fields'], $data, $meta );
			}

			$temp_directory = function_exists( 'get_temp_dir' ) ? get_temp_dir() : sys_get_temp_dir();
			if ( ! is_dir( $temp_directory ) || ! is_writable( $temp_directory ) ) {
				throw new RuntimeException( __( 'پوشهٔ موقت قابل نوشتن برای XLSX یافت نشد.', 'wp-persian-extractor' ) );
			}
			$temp_file = @tempnam( $temp_directory, 'wp-pe-xlsx-' );
			if ( false === $temp_file ) {
				throw new RuntimeException( __( 'ایجاد فایل موقت XLSX ممکن نشد.', 'wp-persian-extractor' ) );
			}

			$writer = new PhpOffice\PhpSpreadsheet\Writer\Xlsx( $spreadsheet );
			$writer->save( $temp_file );
			$content = is_readable( $temp_file ) ? @file_get_contents( $temp_file ) : false;
			if ( false === $content ) {
				throw new RuntimeException( __( 'خواندن فایل XLSX تولیدشده ممکن نشد.', 'wp-persian-extractor' ) );
			}

			return $content;
		} catch ( Throwable $e ) {
			throw new RuntimeException(
				sprintf(
					/* translators: %s: library error message. */
					__( 'ساخت فایل XLSX ناموفق بود: %s', 'wp-persian-extractor' ),
					$e->getMessage()
				),
				0,
				$e
			);
		} finally {
			if ( '' !== $temp_file && is_file( $temp_file ) ) {
				if ( function_exists( 'wp_delete_file' ) ) {
					wp_delete_file( $temp_file );
				} else {
					@unlink( $temp_file );
				}
			}
			$spreadsheet->disconnectWorksheets();
		}
	}

	/**
	 * Stop with a translated, actionable error instead of a missing-class fatal.
	 */
	private function assert_available(): void {
		if ( ! class_exists( 'PhpOffice\PhpSpreadsheet\Spreadsheet' ) || ! class_exists( 'PhpOffice\PhpSpreadsheet\Writer\Xlsx' ) ) {
			throw new RuntimeException(
				__( 'PhpSpreadsheet نصب نیست. پیش از دانلود XLSX، در پوشهٔ افزونه دستور composer install --no-dev --optimize-autoloader را اجرا کنید.', 'wp-persian-extractor' )
			);
		}
	}

	/**
	 * Write the first sheet as a two-column key/value summary.
	 *
	 * @param PhpOffice\PhpSpreadsheet\Worksheet\Worksheet $sheet   Summary sheet.
	 * @param array                                         $summary Analyzer results.
	 */
	private function write_summary_sheet( $sheet, array $summary ): void {
		$this->write_string( $sheet, 'A1', __( 'کلید', 'wp-persian-extractor' ) );
		$this->write_string( $sheet, 'B1', __( 'مقدار', 'wp-persian-extractor' ) );

		$row = 2;
		foreach ( $summary as $key => $value ) {
			$this->write_string( $sheet, 'A' . $row, (string) $key );
			if ( is_int( $value ) || is_float( $value ) ) {
				$sheet->setCellValue( 'B' . $row, $value );
			} elseif ( is_numeric( $value ) ) {
				$sheet->setCellValue( 'B' . $row, (float) $value );
			} else {
				$this->write_string( $sheet, 'B' . $row, WP_PE_Exporter_Helper::cell_text( $value ) );
			}
			++$row;
		}

		$last_row = max( 1, $row - 1 );
		$this->style_header( $sheet, 'B', 1 );
		$sheet->getStyle( 'A1:B' . $last_row )->getAlignment()->setHorizontal(
			PhpOffice\PhpSpreadsheet\Style\Alignment::HORIZONTAL_RIGHT
		);
		$sheet->getColumnDimension( 'A' )->setAutoSize( true );
		$sheet->getColumnDimension( 'B' )->setAutoSize( true );
		$sheet->freezePane( 'A2' );
	}

	/**
	 * Write one typed sheet with Persian headers and selected fields.
	 *
	 * @param PhpOffice\PhpSpreadsheet\Worksheet\Worksheet $sheet  Data sheet.
	 * @param string                                       $type   Data type.
	 * @param array<int, string>                           $fields Selected fields.
	 * @param array                                        $data   Extracted data.
	 * @param array                                        $meta   Export metadata.
	 */
	private function write_data_sheet( $sheet, string $type, array $fields, array $data, array $meta ): void {
		$fields = WP_PE_Exporter_Helper::sanitize_fields( $fields );
		if ( empty( $fields ) ) {
			$this->write_string( $sheet, 'A1', __( 'داده‌ای برای نمایش وجود ندارد.', 'wp-persian-extractor' ) );
			$sheet->getColumnDimension( 'A' )->setAutoSize( true );
			return;
		}

		foreach ( $fields as $index => $field ) {
			$column = PhpOffice\PhpSpreadsheet\Cell\Coordinate::stringFromColumnIndex( $index + 1 );
			$this->write_string( $sheet, $column . '1', WP_PE_Exporter_Helper::get_column_label( $type, $field, $meta ) );
			$sheet->getColumnDimension( $column )->setAutoSize( true );
		}

		$rows     = isset( $data[ $type ] ) && is_array( $data[ $type ] ) ? array_values( $data[ $type ] ) : array();
		$row_index = 2;
		foreach ( $rows as $row ) {
			if ( ! is_array( $row ) ) {
				continue;
			}
			foreach ( $fields as $index => $field ) {
				$column = PhpOffice\PhpSpreadsheet\Cell\Coordinate::stringFromColumnIndex( $index + 1 );
				$value  = array_key_exists( $field, $row ) ? $row[ $field ] : '';
				$this->write_string( $sheet, $column . $row_index, WP_PE_Exporter_Helper::cell_text( $value, $field ) );
			}
			++$row_index;
		}

		$last_column = PhpOffice\PhpSpreadsheet\Cell\Coordinate::stringFromColumnIndex( count( $fields ) );
		$last_row    = max( 1, $row_index - 1 );
		$this->style_header( $sheet, $last_column, 1 );
		$sheet->getStyle( 'A1:' . $last_column . $last_row )->getAlignment()->setHorizontal(
			PhpOffice\PhpSpreadsheet\Style\Alignment::HORIZONTAL_RIGHT
		);
		$sheet->getStyle( 'A1:' . $last_column . $last_row )->getAlignment()->setVertical(
			PhpOffice\PhpSpreadsheet\Style\Alignment::VERTICAL_TOP
		);
		$sheet->getStyle( 'A1:' . $last_column . $last_row )->getAlignment()->setWrapText( true );
		$sheet->freezePane( 'A2' );
	}

	/**
	 * Apply the required header font and fill.
	 *
	 * @param PhpOffice\PhpSpreadsheet\Worksheet\Worksheet $sheet  Target sheet.
	 * @param string                                       $column Last column letter.
	 * @param int                                          $row    Header row.
	 */
	private function style_header( $sheet, string $column, int $row ): void {
		$range = 'A' . $row . ':' . $column . $row;
		$sheet->getStyle( $range )->getFont()->setBold( true );
		$sheet->getStyle( $range )->getFill()->setFillType(
			PhpOffice\PhpSpreadsheet\Style\Fill::FILL_SOLID
		);
		$sheet->getStyle( $range )->getFill()->getStartColor()->setRGB( 'F0F0F0' );
		$sheet->getStyle( $range )->getAlignment()->setHorizontal(
			PhpOffice\PhpSpreadsheet\Style\Alignment::HORIZONTAL_RIGHT
		);
	}

	/**
	 * Write an explicit string so spreadsheet formulas are never executed.
	 *
	 * @param PhpOffice\PhpSpreadsheet\Worksheet\Worksheet $sheet     Target sheet.
	 * @param string                                       $coordinate Cell coordinate.
	 * @param string                                       $value      Cell text.
	 */
	private function write_string( $sheet, string $coordinate, string $value ): void {
		$trimmed = ltrim( $value );
		if ( '' !== $trimmed && in_array( $trimmed[0], array( '=', '+', '-', '@', "\t", "\r" ), true ) ) {
			$value = "'" . $value;
		}
		$sheet->setCellValueExplicit(
			$coordinate,
			$value,
			PhpOffice\PhpSpreadsheet\Cell\DataType::TYPE_STRING
		);
	}

	/**
	 * Create a valid, unique worksheet title within Excel's 31-character limit.
	 *
	 * @param PhpOffice\PhpSpreadsheet\Spreadsheet $spreadsheet Workbook.
	 * @param string                               $title       Requested title.
	 */
	private function unique_sheet_title( $spreadsheet, string $title ): string {
		$title = str_replace( array( '*', ':', '/', '\\', '?', '[', ']' ), '-', $title );
		$title = '' !== trim( $title ) ? trim( $title ) : __( 'داده‌ها', 'wp-persian-extractor' );
		$title = mb_substr( $title, 0, 31 );
		$base  = $title;
		$index = 2;

		while ( $spreadsheet->getSheetByName( $title ) ) {
			$suffix = ' ' . $index;
			$title  = mb_substr( $base, 0, 31 - mb_strlen( $suffix ) ) . $suffix;
			++$index;
		}

		return $title;
	}
}

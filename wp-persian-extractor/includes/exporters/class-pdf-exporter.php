<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Export a Persian RTL report with TCPDF.
 */
class WP_PE_PDF_Exporter implements WP_PE_Exporter_Interface {

	private const ROWS_PER_CHUNK = 50;

	public function get_mime(): string {
		return 'application/pdf';
	}

	public function get_extension(): string {
		return 'pdf';
	}

	/**
	 * Build the PDF in memory.
	 *
	 * @param array $data    Extracted rows keyed by type.
	 * @param array $summary Numeric analyzer results.
	 * @param array $meta    Export metadata, selections, and translated labels.
	 */
	public function export( array $data, array $summary, array $meta ): string {
		$this->assert_available();

		try {
			// The parent class is resolved only at runtime, after assert_available().
			$pdf = new class( 'L', 'mm', 'A4', true, 'UTF-8', false ) extends TCPDF {
				public $report_title   = '';
				public $report_family  = 'dejavusans';
				public $report_files   = array();
				public $report_warning = '';

				public function register_report_fonts(): void {
					if ( 'vazirmatn' !== $this->report_family ) {
						return;
					}
					$this->AddFont( 'vazirmatn', '', $this->report_files['regular'] );
					$this->AddFont( 'vazirmatn', 'B', $this->report_files['bold'] );
				}

				public function use_report_font( string $style = '', float $size = 10 ): void {
					$this->SetFont( $this->report_family, $style, $size );
				}

				public function page_label(): string {
					return sprintf(
						/* translators: 1: current page number, 2: total page count. */
						__( 'صفحه %1$s از %2$s', 'wp-persian-extractor' ),
						$this->getAliasNumPage(),
						$this->getAliasNbPages()
					);
				}

				public function Header() {
					$this->SetY( 6 );
					$this->use_report_font( 'B', 10 );
					$this->Cell( 0, 5, $this->report_title, 0, 1, 'R' );
					$this->use_report_font( '', 8 );
					$this->Cell( 0, 4, $this->page_label(), 0, 1, 'R' );
					$this->Ln( 2 );
				}

				public function Footer() {
					$this->SetY( -12 );
					$this->use_report_font( '', 8 );
					$this->Cell( 0, 5, $this->page_label(), 'T', 0, 'C' );
				}
			};

			$font = $this->resolve_font();
			$pdf->report_title   = __( 'گزارش استخراج داده‌های سایت', 'wp-persian-extractor' );
			$pdf->report_family  = $font['family'];
			$pdf->report_files   = $font['files'];
			$pdf->report_warning = $font['warning'];

			try {
				$pdf->register_report_fonts();
			} catch ( Throwable $e ) {
				$pdf->report_family  = 'dejavusans';
				$pdf->report_files   = array();
				$pdf->report_warning = __( 'بارگذاری فونت فارسی Vazirmatn ناموفق بود؛ خروجی با فونت Unicode همراه TCPDF یعنی DejaVu Sans به‌عنوان جایگزین پیش‌فرض تولید می‌شود.', 'wp-persian-extractor' );
			}

			if ( '' !== $pdf->report_warning ) {
				WP_PE_Exporter_Helper::store_warning( $pdf->report_warning );
			}

			$pdf->SetCreator( 'WP Persian Extractor' );
			$pdf->SetAuthor( 'WP Persian Extractor' );
			$pdf->SetTitle( $pdf->report_title );
			$pdf->SetSubject( __( 'خروجی داده‌ها و تحلیل آماری سایت', 'wp-persian-extractor' ) );
			$pdf->SetKeywords( 'WordPress, Persian, Export, RTL' );
			$pdf->setRTL( true );
			$pdf->SetMargins( 12, 25, 12 );
			$pdf->SetHeaderMargin( 5 );
			$pdf->SetFooterMargin( 8 );
			$pdf->SetAutoPageBreak( true, 18 );
			$pdf->setCellHeightRatio( 1.25 );
			$pdf->SetFontSubsetting( true );
			$pdf->AddPage();

			$this->write_first_page( $pdf, $summary, $meta );
			$this->write_data_pages( $pdf, $data, $meta );

			$content = $pdf->Output( 'wp-persian-extractor.pdf', 'S' );
			if ( ! is_string( $content ) || '' === $content ) {
				throw new RuntimeException( __( 'TCPDF محتوای PDF معتبری تولید نکرد.', 'wp-persian-extractor' ) );
			}
			return $content;
		} catch ( Throwable $e ) {
			throw new RuntimeException(
				sprintf(
					/* translators: %s: library error message. */
					__( 'ساخت فایل PDF ناموفق بود: %s', 'wp-persian-extractor' ),
					$e->getMessage()
				),
				0,
				$e
			);
		}
	}

	/**
	 * Stop with a translated installation instruction instead of a fatal error.
	 */
	private function assert_available(): void {
		if ( ! class_exists( 'TCPDF' ) || ! class_exists( 'TCPDF_FONTS' ) ) {
			throw new RuntimeException(
				__( 'TCPDF نصب نیست. پیش از دانلود PDF، در پوشهٔ افزونه دستور composer install --no-dev --optimize-autoloader را اجرا کنید.', 'wp-persian-extractor' )
			);
		}
	}

	/**
	 * Resolve bundled Vazirmatn metrics, or select a visible safe fallback.
	 *
	 * @return array{family: string, files: array<string, string>, warning: string}
	 */
	private function resolve_font(): array {
		$directory = WP_PE_PATH . 'assets/fonts/';
		$files     = array(
			'regular' => $directory . 'vazirmatn.php',
			'bold'    => $directory . 'vazirmatnb.php',
		);
		$required  = array(
			$directory . 'Vazirmatn-Regular.ttf',
			$directory . 'Vazirmatn-Bold.ttf',
			$files['regular'],
			$files['bold'],
			$directory . 'vazirmatn.z',
			$directory . 'vazirmatn.ctg.z',
			$directory . 'vazirmatnb.z',
			$directory . 'vazirmatnb.ctg.z',
		);

		foreach ( $required as $file ) {
			if ( ! is_readable( $file ) ) {
				return array(
					'family'  => 'dejavusans',
					'files'   => array(),
					'warning' => __( 'فونت فارسی Vazirmatn یا فایل‌های متریک آن در assets/fonts کامل نیست؛ خروجی با فونت Unicode همراه TCPDF یعنی DejaVu Sans به‌عنوان جایگزین پیش‌فرض تولید می‌شود.', 'wp-persian-extractor' ),
				);
			}
		}

		return array( 'family' => 'vazirmatn', 'files' => $files, 'warning' => '' );
	}

	/**
	 * Write title, metadata, fallback notice, and statistical summary.
	 *
	 * @param TCPDF $pdf     PDF document.
	 * @param array $summary Analyzer results.
	 * @param array $meta    Export metadata.
	 */
	private function write_first_page( $pdf, array $summary, array $meta ): void {
		$pdf->use_report_font( 'B', 18 );
		$pdf->MultiCell( 0, 9, $pdf->report_title, 0, 'R', false, 1 );
		$pdf->Ln( 2 );

		if ( '' !== $pdf->report_warning ) {
			$pdf->SetFillColor( 255, 244, 229 );
			$pdf->SetTextColor( 140, 70, 0 );
			$pdf->use_report_font( 'B', 10 );
			$pdf->MultiCell( 0, 7, $pdf->report_warning, 1, 'R', true, 1 );
			$pdf->SetTextColor( 0, 0, 0 );
			$pdf->Ln( 2 );
		}

		$generated = isset( $meta['generated_at'] ) && is_scalar( $meta['generated_at'] ) ? (string) $meta['generated_at'] : '';
		$metadata  = array(
			__( 'نشانی سایت', 'wp-persian-extractor' ) => isset( $meta['site_url'] ) && is_scalar( $meta['site_url'] ) ? (string) $meta['site_url'] : '',
			__( 'زمان تولید', 'wp-persian-extractor' ) => WP_PE_Exporter_Helper::format_date( $generated ),
			__( 'زبان سایت', 'wp-persian-extractor' ) => isset( $meta['locale'] ) && is_scalar( $meta['locale'] ) ? (string) $meta['locale'] : '',
			__( 'نسخهٔ افزونه', 'wp-persian-extractor' ) => isset( $meta['version'] ) && is_scalar( $meta['version'] ) ? (string) $meta['version'] : '',
		);

		$pdf->use_report_font( 'B', 12 );
		$pdf->MultiCell( 0, 7, __( 'اطلاعات گزارش', 'wp-persian-extractor' ), 0, 'R', false, 1 );
		$pdf->use_report_font( '', 9 );
		foreach ( $metadata as $label => $value ) {
			$pdf->MultiCell( 0, 5, WP_PE_Exporter_Helper::cell_text( $label . ': ' . $value ), 0, 'R', false, 1 );
		}
		$pdf->Ln( 2 );

		$pdf->use_report_font( 'B', 12 );
		$pdf->MultiCell( 0, 7, __( 'خلاصهٔ آماری', 'wp-persian-extractor' ), 0, 'R', false, 1 );
		$labels = WP_PE_Exporter_Helper::get_summary_labels();
		$html   = '<table border="1" cellpadding="4" cellspacing="0" width="72%" dir="rtl"><thead><tr>' .
			'<th width="70%" bgcolor="#f0f0f0" align="right"><b>' . esc_html__( 'شاخص', 'wp-persian-extractor' ) . '</b></th>' .
			'<th width="30%" bgcolor="#f0f0f0" align="right"><b>' . esc_html__( 'مقدار', 'wp-persian-extractor' ) . '</b></th>' .
			'</tr></thead><tbody>';
		foreach ( $summary as $key => $value ) {
			$label = isset( $labels[ $key ] ) ? $labels[ $key ] : ( is_scalar( $key ) ? (string) $key : '' );
			$html .= '<tr><td align="right">' . esc_html( $label ) . '</td><td align="right">' .
				esc_html( WP_PE_Exporter_Helper::cell_text( $value ) ) . '</td></tr>';
		}
		$html .= '</tbody></table>';
		$pdf->use_report_font( '', 9 );
		$pdf->writeHTML( $html, true, false, true, false, 'R' );
	}

	/**
	 * Write each data type in independent chunks of at most 50 rows.
	 *
	 * @param TCPDF $pdf  PDF document.
	 * @param array $data Extracted data.
	 * @param array $meta Export metadata.
	 */
	private function write_data_pages( $pdf, array $data, array $meta ): void {
		$selections = WP_PE_Exporter_Helper::normalize_selections( $data, $meta );
		foreach ( $selections as $type => $selection ) {
			$fields = WP_PE_Exporter_Helper::sanitize_fields( $selection['fields'] );
			$rows   = isset( $data[ $type ] ) && is_array( $data[ $type ] ) ? array_values( $data[ $type ] ) : array();
			$rows   = array_values(
				array_filter(
					$rows,
					static function ( $row ): bool {
						return is_array( $row );
					}
				)
			);

			$pdf->AddPage();
			$pdf->use_report_font( 'B', 14 );
			$pdf->MultiCell( 0, 8, WP_PE_Exporter_Helper::get_type_label( $type, $meta ), 0, 'R', false, 1 );

			if ( empty( $fields ) || empty( $rows ) ) {
				$pdf->use_report_font( '', 10 );
				$pdf->MultiCell( 0, 7, __( 'داده‌ای برای نمایش وجود ندارد.', 'wp-persian-extractor' ), 0, 'R', false, 1 );
				continue;
			}

			foreach ( array_chunk( $rows, self::ROWS_PER_CHUNK ) as $chunk_index => $chunk ) {
				if ( $chunk_index > 0 ) {
					$pdf->AddPage();
					$pdf->use_report_font( 'B', 12 );
					$pdf->MultiCell( 0, 7, WP_PE_Exporter_Helper::get_type_label( $type, $meta ) . ' — ' . __( 'ادامه', 'wp-persian-extractor' ), 0, 'R', false, 1 );
				}

				$offset = $chunk_index * self::ROWS_PER_CHUNK;
				$pdf->use_report_font( '', 8 );
				$pdf->MultiCell(
					0,
					5,
					sprintf(
						/* translators: 1: first row number, 2: last row number, 3: total rows. */
						__( 'ردیف‌های %1$s تا %2$s از %3$s', 'wp-persian-extractor' ),
						$offset + 1,
						$offset + count( $chunk ),
						count( $rows )
					),
					0,
					'R',
					false,
					1
				);
				$pdf->use_report_font( '', count( $fields ) > 6 ? 7 : 8 );
				$pdf->writeHTML( $this->build_table( $type, $fields, $chunk, $meta ), true, false, true, false, 'R' );
			}
		}
	}

	/**
	 * Build one escaped RTL HTML table for TCPDF.
	 *
	 * @param string             $type   Data type.
	 * @param array<int, string> $fields Selected fields.
	 * @param array<int, array>  $rows   Maximum 50 rows.
	 * @param array              $meta   Export metadata.
	 */
	private function build_table( string $type, array $fields, array $rows, array $meta ): string {
		$weights = array();
		$total   = 0.0;
		foreach ( $fields as $field ) {
			$weight = 1.0;
			if ( in_array( $field, array( 'content', 'excerpt', 'meta_value', 'comment_content', 'meta_description' ), true ) ) {
				$weight = 3.0;
			} elseif ( in_array( $field, array( 'permalink', 'canonical', 'href', 'user_email' ), true ) ) {
				$weight = 2.0;
			} elseif ( in_array( $field, array( 'post_id', 'page_id', 'user_id', 'comment_id', 'source_post_id' ), true ) ) {
				$weight = 0.65;
			}
			$weights[ $field ] = $weight;
			$total            += $weight;
		}
		$total = max( $total, 1.0 );

		$html = '<table border="1" cellpadding="3" cellspacing="0" width="100%" dir="rtl"><thead><tr>';
		foreach ( $fields as $field ) {
			$width = round( ( $weights[ $field ] / $total ) * 100, 2 );
			$html .= '<th width="' . esc_attr( (string) $width ) . '%" bgcolor="#f0f0f0" align="right"><b>' .
				esc_html( WP_PE_Exporter_Helper::get_column_label( $type, $field, $meta ) ) . '</b></th>';
		}
		$html .= '</tr></thead><tbody>';
		foreach ( $rows as $row ) {
			$html .= '<tr>';
			foreach ( $fields as $field ) {
				$value = array_key_exists( $field, $row ) ? $row[ $field ] : '';
				$html .= '<td align="right">' . WP_PE_Exporter_Helper::html_cell( $value, $field ) . '</td>';
			}
			$html .= '</tr>';
		}
		return $html . '</tbody></table>';
	}
}

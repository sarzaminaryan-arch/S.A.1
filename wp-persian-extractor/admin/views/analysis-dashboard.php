<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

$analysis_preview        = isset( $analysis_preview ) && is_array( $analysis_preview ) ? $analysis_preview : null;
$analysis_error          = isset( $analysis_error ) && is_string( $analysis_error ) ? $analysis_error : '';
$analysis_selected_types = isset( $analysis_selected_types ) && is_array( $analysis_selected_types ) ? $analysis_selected_types : array_keys( $tabs );
?>
<section class="wp-pe-analysis-dashboard" aria-labelledby="wp-pe-analysis-title">
	<h2 id="wp-pe-analysis-title"><?php echo esc_html__( 'تحلیل آماری', 'wp-persian-extractor' ); ?></h2>

	<fieldset class="wp-pe-analysis-types">
		<legend><?php echo esc_html__( 'داده‌های قابل تحلیل', 'wp-persian-extractor' ); ?></legend>
		<div class="wp-pe-fields-grid">
			<?php foreach ( $tabs as $type => $label ) : ?>
				<label class="wp-pe-field-chip">
					<input type="checkbox" name="analysis_types[]" value="<?php echo esc_attr( $type ); ?>" <?php checked( in_array( $type, $analysis_selected_types, true ) ); ?> />
					<span><?php echo esc_html( $label ); ?></span>
				</label>
			<?php endforeach; ?>
		</div>
		<p class="description">
			<?php echo esc_html__( 'فیلدهای لازم برای محاسبهٔ شاخص‌ها خودکار اضافه می‌شوند. فیلدهای انتخابی و فیلترهای تب فعال برای همان نوع حفظ می‌شوند؛ سایر نوع‌ها با حداقل فیلدهای لازم تحلیل می‌شوند. اگر هیچ نوعی انتخاب نشود، تب فعال تحلیل می‌شود.', 'wp-persian-extractor' ); ?>
		</p>
	</fieldset>

	<div class="wp-pe-analysis-actions">
		<button type="submit" name="format" value="preview" class="button button-primary">
			<span class="dashicons dashicons-chart-bar" aria-hidden="true"></span>
			<?php echo esc_html__( 'پیش‌نمایش تحلیل', 'wp-persian-extractor' ); ?>
		</button>
		<button type="submit" name="format" value="analysis" class="button button-secondary">
			<span class="dashicons dashicons-download" aria-hidden="true"></span>
			<?php echo esc_html__( 'دانلود تحلیل JSON', 'wp-persian-extractor' ); ?>
		</button>
	</div>

	<?php if ( '' !== $analysis_error ) : ?>
		<div class="notice notice-error inline" role="alert">
			<p><?php echo esc_html( $analysis_error ); ?></p>
		</div>
	<?php endif; ?>

	<?php if ( null !== $analysis_preview ) : ?>
		<div id="wp-pe-analysis-results" class="wp-pe-analysis-results" aria-live="polite">
			<h3><?php echo esc_html__( 'پیش‌نمایش تحلیل', 'wp-persian-extractor' ); ?></h3>
			<?php if ( isset( $analysis_preview['generated_at'] ) && is_scalar( $analysis_preview['generated_at'] ) ) : ?>
				<p class="description">
					<?php
					$generated_at = (string) $analysis_preview['generated_at'];
					$generated_at = class_exists( 'WP_PE_Exporter_Helper' ) ? WP_PE_Exporter_Helper::format_date( $generated_at ) : $generated_at;
					printf(
						/* translators: %s: analysis generation date and time. */
						esc_html__( 'زمان تحلیل: %s', 'wp-persian-extractor' ),
						esc_html( $generated_at )
					);
					?>
				</p>
			<?php endif; ?>

			<?php
			$cards = array(
				'total_posts'              => array( __( 'کل نوشته‌ها', 'wp-persian-extractor' ), 'dashicons-edit-page' ),
				'total_pages'              => array( __( 'کل برگه‌ها', 'wp-persian-extractor' ), 'dashicons-page' ),
				'total_users'              => array( __( 'کل کاربران', 'wp-persian-extractor' ), 'dashicons-groups' ),
				'total_comments'           => array( __( 'کل دیدگاه‌ها', 'wp-persian-extractor' ), 'dashicons-admin-comments' ),
				'missing_seo_title'        => array( __( 'نوشته‌های بدون عنوان سئو', 'wp-persian-extractor' ), 'dashicons-warning' ),
				'missing_meta_description' => array( __( 'نوشته‌های بدون توضیحات متا', 'wp-persian-extractor' ), 'dashicons-text-page' ),
				'internal_links'           => array( __( 'لینک‌های داخلی', 'wp-persian-extractor' ), 'dashicons-admin-links' ),
				'external_links'           => array( __( 'لینک‌های خارجی', 'wp-persian-extractor' ), 'dashicons-external' ),
				'avg_content_length'       => array( __( 'میانگین طول محتوا', 'wp-persian-extractor' ), 'dashicons-chart-bar' ),
				'posts_without_category'   => array( __( 'نوشته‌های بدون دسته‌بندی', 'wp-persian-extractor' ), 'dashicons-category' ),
				'noindex_count'            => array( __( 'تعداد noindex', 'wp-persian-extractor' ), 'dashicons-hidden' ),
			);
			$summary = isset( $analysis_preview['summary'] ) && is_array( $analysis_preview['summary'] ) ? $analysis_preview['summary'] : array();
			?>
			<div class="wp-pe-stat-cards">
				<?php foreach ( $cards as $key => $card ) : ?>
					<?php
					$value    = isset( $summary[ $key ] ) && is_numeric( $summary[ $key ] ) ? (float) $summary[ $key ] : 0;
					$decimals = 'avg_content_length' === $key ? 2 : 0;
					$formatted = function_exists( 'number_format_i18n' )
						? number_format_i18n( $value, $decimals )
						: number_format( $value, $decimals, '.', ',' );
					?>
					<article class="wp-pe-stat-card" data-metric="<?php echo esc_attr( $key ); ?>">
						<span class="dashicons <?php echo esc_attr( $card[1] ); ?>" aria-hidden="true"></span>
						<h4><?php echo esc_html( $card[0] ); ?></h4>
						<strong class="wp-pe-stat-value"><?php echo esc_html( $formatted ); ?></strong>
					</article>
				<?php endforeach; ?>
			</div>
		</div>
	<?php endif; ?>
</section>

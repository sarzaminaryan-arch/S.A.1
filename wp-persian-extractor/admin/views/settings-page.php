<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}
?>
<div class="wrap wp-pe-settings-wrap" dir="rtl">
	<h1><?php echo esc_html__( 'استخراج داده‌های سایت', 'wp-persian-extractor' ); ?></h1>

	<h2 class="nav-tab-wrapper">
		<?php foreach ( $tabs as $tab_key => $tab_label ) : ?>
			<a href="<?php echo esc_url( admin_url( 'admin.php?page=wp-persian-extractor&tab=' . $tab_key ) ); ?>" class="nav-tab <?php echo esc_attr( $active_tab === $tab_key ? 'nav-tab-active' : '' ); ?>">
				<?php echo esc_html( $tab_label ); ?>
			</a>
		<?php endforeach; ?>
	</h2>

	<form method="post" action="options.php" class="wp-pe-form">
		<?php settings_fields( 'wp_pe_settings_group' ); ?>
		<input type="hidden" name="wp_pe_settings[active_tab]" value="<?php echo esc_attr( $active_tab ); ?>" />

		<div class="wp-pe-tab-content">
			<p><?php echo esc_html__( 'این بخش در مرحله بعد پیاده‌سازی می‌شود', 'wp-persian-extractor' ); ?></p>
		</div>

		<?php submit_button( __( 'ذخیره تنظیمات', 'wp-persian-extractor' ), 'primary', 'submit', true ); ?>
	</form>
</div>

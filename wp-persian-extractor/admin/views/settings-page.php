<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

$active_fields   = isset( $active_fields ) && is_array( $active_fields ) ? $active_fields : array();
$selected_fields = isset( $selected_fields ) && is_array( $selected_fields ) ? $selected_fields : array();
$filters         = isset( $filters ) && is_array( $filters ) ? $filters : array();
$csv_delimiter   = isset( $csv_delimiter ) && ';' === $csv_delimiter ? ';' : ',';
$field_labels    = isset( $field_labels ) && is_array( $field_labels ) ? $field_labels : array();
$analysis_preview = isset( $analysis_preview ) && is_array( $analysis_preview ) ? $analysis_preview : null;
$analysis_error  = isset( $analysis_error ) && is_string( $analysis_error ) ? $analysis_error : '';
$analysis_selected_types = isset( $analysis_selected_types ) && is_array( $analysis_selected_types ) ? $analysis_selected_types : array_keys( $tabs );
$exporter_warning = isset( $exporter_warning ) && is_string( $exporter_warning ) ? $exporter_warning : '';

$filter_value = static function ( string $key ) use ( $filters ): string {
	return isset( $filters[ $key ] ) && is_scalar( $filters[ $key ] ) ? (string) $filters[ $key ] : '';
};

$categories = array();
if ( 'posts' === $active_tab ) {
	$terms = get_terms(
		array(
			'taxonomy'   => 'category',
			'hide_empty' => false,
		)
	);
	if ( ! is_wp_error( $terms ) && is_array( $terms ) ) {
		$categories = $terms;
	}
}

$authors = array();
if ( 'posts' === $active_tab ) {
	$authors = get_users(
		array(
			'fields'  => array( 'ID', 'display_name' ),
			'orderby' => 'display_name',
			'order'   => 'ASC',
		)
	);
}

$post_types = array();
if ( in_array( $active_tab, array( 'posts', 'postmeta', 'links', 'seo' ), true ) ) {
	$post_types = get_post_types( array( 'public' => true ), 'objects' );
}

$statuses = array();
if ( in_array( $active_tab, array( 'posts', 'pages' ), true ) ) {
	$statuses = get_post_stati( array(), 'objects' );
}

$role_items = array();
if ( 'users' === $active_tab ) {
	$wp_roles = wp_roles();
	$role_items = isset( $wp_roles->roles ) && is_array( $wp_roles->roles ) ? $wp_roles->roles : array();
}
?>
<div class="wrap wp-pe-settings-wrap" dir="rtl">
	<h1><?php echo esc_html__( 'استخراج داده‌های سایت', 'wp-persian-extractor' ); ?></h1>

	<?php if ( '' !== $exporter_warning ) : ?>
		<div class="notice notice-warning" role="alert">
			<p><?php echo esc_html( $exporter_warning ); ?></p>
		</div>
	<?php endif; ?>

	<h2 class="nav-tab-wrapper">
		<?php foreach ( $tabs as $tab_key => $tab_label ) : ?>
			<a href="<?php echo esc_url( admin_url( 'admin.php?page=wp-persian-extractor&tab=' . $tab_key ) ); ?>" class="nav-tab <?php echo esc_attr( $active_tab === $tab_key ? 'nav-tab-active' : '' ); ?>">
				<?php echo esc_html( $tab_label ); ?>
			</a>
		<?php endforeach; ?>
	</h2>

	<form method="post" action="options.php" class="wp-pe-form wp-pe-global-settings">
		<?php settings_fields( 'wp_pe_settings_group' ); ?>
		<fieldset>
			<legend><?php echo esc_html__( 'تنظیمات خروجی', 'wp-persian-extractor' ); ?></legend>
			<div class="wp-pe-filter-field wp-pe-delimiter-field">
				<label for="wp-pe-csv-delimiter"><?php echo esc_html__( 'جداکنندهٔ پیش‌فرض CSV', 'wp-persian-extractor' ); ?></label>
				<select id="wp-pe-csv-delimiter" name="wp_pe_settings[csv_delimiter]">
					<option value="," <?php selected( $csv_delimiter, ',' ); ?>><?php echo esc_html__( 'کاما (,)', 'wp-persian-extractor' ); ?></option>
					<option value=";" <?php selected( $csv_delimiter, ';' ); ?>><?php echo esc_html__( 'نقطه‌ویرگول (;)', 'wp-persian-extractor' ); ?></option>
				</select>
				<p class="description"><?php echo esc_html__( 'پس از تغییر این تنظیم، آن را ذخیره کنید تا در دانلودهای بعدی اعمال شود.', 'wp-persian-extractor' ); ?></p>
			</div>
		</fieldset>
		<?php submit_button( __( 'ذخیره تنظیمات', 'wp-persian-extractor' ), 'primary', 'submit', true ); ?>
	</form>

	<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>" class="wp-pe-form wp-pe-export-form">
		<input type="hidden" name="action" value="wp_pe_export" />
		<input type="hidden" name="type" value="<?php echo esc_attr( $active_tab ); ?>" />
		<?php wp_nonce_field( 'wp_pe_export', 'wp_pe_nonce' ); ?>

		<div class="wp-pe-tab-content">
			<h2><?php echo esc_html( $tabs[ $active_tab ] ); ?></h2>

			<fieldset class="wp-pe-fields-fieldset">
				<legend><?php echo esc_html__( 'فیلدهای قابل استخراج', 'wp-persian-extractor' ); ?></legend>
				<div class="wp-pe-fields-grid">
					<?php foreach ( $active_fields as $field ) : ?>
						<?php $is_checked = empty( $selected_fields ) || in_array( $field, $selected_fields, true ); ?>
						<label class="wp-pe-field-chip">
							<input type="checkbox" name="fields[]" value="<?php echo esc_attr( $field ); ?>" <?php checked( $is_checked ); ?> />
							<span><?php echo esc_html( isset( $field_labels[ $active_tab ][ $field ] ) ? $field_labels[ $active_tab ][ $field ] : WP_PE_CSV_Exporter::get_field_label( $field ) ); ?></span>
						</label>
					<?php endforeach; ?>
				</div>
				<p class="description"><?php echo esc_html__( 'اگر هیچ فیلدی انتخاب نشود، همهٔ فیلدهای این نوع داده استخراج می‌شوند.', 'wp-persian-extractor' ); ?></p>
			</fieldset>

			<fieldset class="wp-pe-filters-fieldset">
				<legend><?php echo esc_html__( 'فیلترها', 'wp-persian-extractor' ); ?></legend>
				<div class="wp-pe-filters-grid">
					<?php if ( 'posts' === $active_tab ) : ?>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-post-search"><?php echo esc_html__( 'جست‌وجو', 'wp-persian-extractor' ); ?></label>
							<input id="wp-pe-post-search" type="search" name="filters[search]" value="<?php echo esc_attr( $filter_value( 'search' ) ); ?>" />
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-post-type"><?php echo esc_html__( 'نوع محتوا', 'wp-persian-extractor' ); ?></label>
							<select id="wp-pe-post-type" name="filters[post_type]">
								<option value=""><?php echo esc_html__( 'پیش‌فرض: نوشته', 'wp-persian-extractor' ); ?></option>
								<?php foreach ( $post_types as $post_type_key => $post_type ) : ?>
									<option value="<?php echo esc_attr( $post_type_key ); ?>" <?php selected( $filter_value( 'post_type' ), $post_type_key ); ?>><?php echo esc_html( $post_type->labels->name ); ?></option>
								<?php endforeach; ?>
							</select>
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-category-id"><?php echo esc_html__( 'دسته', 'wp-persian-extractor' ); ?></label>
							<select id="wp-pe-category-id" name="filters[category_id]">
								<option value=""><?php echo esc_html__( 'همهٔ دسته‌ها', 'wp-persian-extractor' ); ?></option>
								<?php foreach ( $categories as $category ) : ?>
									<option value="<?php echo esc_attr( $category->term_id ); ?>" <?php selected( $filter_value( 'category_id' ), (string) $category->term_id ); ?>><?php echo esc_html( $category->name ); ?></option>
								<?php endforeach; ?>
							</select>
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-author-id"><?php echo esc_html__( 'نویسنده', 'wp-persian-extractor' ); ?></label>
							<select id="wp-pe-author-id" name="filters[author_id]">
								<option value=""><?php echo esc_html__( 'همهٔ نویسندگان', 'wp-persian-extractor' ); ?></option>
								<?php foreach ( $authors as $author ) : ?>
									<?php if ( is_object( $author ) && isset( $author->ID, $author->display_name ) ) : ?>
										<option value="<?php echo esc_attr( $author->ID ); ?>" <?php selected( $filter_value( 'author_id' ), (string) $author->ID ); ?>><?php echo esc_html( $author->display_name ); ?></option>
									<?php endif; ?>
								<?php endforeach; ?>
							</select>
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-post-status"><?php echo esc_html__( 'وضعیت', 'wp-persian-extractor' ); ?></label>
							<select id="wp-pe-post-status" name="filters[status]">
								<option value=""><?php echo esc_html__( 'همهٔ وضعیت‌ها', 'wp-persian-extractor' ); ?></option>
								<?php foreach ( $statuses as $status_key => $status ) : ?>
									<option value="<?php echo esc_attr( $status_key ); ?>" <?php selected( $filter_value( 'status' ), $status_key ); ?>><?php echo esc_html( $status->label ); ?></option>
								<?php endforeach; ?>
							</select>
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-post-date-from"><?php echo esc_html__( 'تاریخ از', 'wp-persian-extractor' ); ?></label>
							<input id="wp-pe-post-date-from" type="date" name="filters[date_from]" value="<?php echo esc_attr( $filter_value( 'date_from' ) ); ?>" />
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-post-date-to"><?php echo esc_html__( 'تاریخ تا', 'wp-persian-extractor' ); ?></label>
							<input id="wp-pe-post-date-to" type="date" name="filters[date_to]" value="<?php echo esc_attr( $filter_value( 'date_to' ) ); ?>" />
						</div>

					<?php elseif ( 'pages' === $active_tab ) : ?>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-page-search"><?php echo esc_html__( 'جست‌وجو', 'wp-persian-extractor' ); ?></label>
							<input id="wp-pe-page-search" type="search" name="filters[search]" value="<?php echo esc_attr( $filter_value( 'search' ) ); ?>" />
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-page-status"><?php echo esc_html__( 'وضعیت', 'wp-persian-extractor' ); ?></label>
							<select id="wp-pe-page-status" name="filters[status]">
								<option value=""><?php echo esc_html__( 'همهٔ وضعیت‌ها', 'wp-persian-extractor' ); ?></option>
								<?php foreach ( $statuses as $status_key => $status ) : ?>
									<option value="<?php echo esc_attr( $status_key ); ?>" <?php selected( $filter_value( 'status' ), $status_key ); ?>><?php echo esc_html( $status->label ); ?></option>
								<?php endforeach; ?>
							</select>
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-page-date-from"><?php echo esc_html__( 'تاریخ از', 'wp-persian-extractor' ); ?></label>
							<input id="wp-pe-page-date-from" type="date" name="filters[date_from]" value="<?php echo esc_attr( $filter_value( 'date_from' ) ); ?>" />
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-page-date-to"><?php echo esc_html__( 'تاریخ تا', 'wp-persian-extractor' ); ?></label>
							<input id="wp-pe-page-date-to" type="date" name="filters[date_to]" value="<?php echo esc_attr( $filter_value( 'date_to' ) ); ?>" />
						</div>

					<?php elseif ( 'postmeta' === $active_tab ) : ?>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-meta-keys"><?php echo esc_html__( 'کلیدهای متا (اجباری)', 'wp-persian-extractor' ); ?></label>
							<input id="wp-pe-meta-keys" type="text" name="filters[meta_keys]" value="<?php echo esc_attr( $filter_value( 'meta_keys' ) ); ?>" required />
							<p class="description"><?php echo esc_html__( 'کلیدها را با کاما جدا کنید؛ مثلاً: _thumbnail_id,custom_key', 'wp-persian-extractor' ); ?></p>
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-meta-post-type"><?php echo esc_html__( 'نوع محتوا', 'wp-persian-extractor' ); ?></label>
							<select id="wp-pe-meta-post-type" name="filters[post_type]">
								<option value=""><?php echo esc_html__( 'پیش‌فرض: نوشته', 'wp-persian-extractor' ); ?></option>
								<?php foreach ( $post_types as $post_type_key => $post_type ) : ?>
									<option value="<?php echo esc_attr( $post_type_key ); ?>" <?php selected( $filter_value( 'post_type' ), $post_type_key ); ?>><?php echo esc_html( $post_type->labels->name ); ?></option>
								<?php endforeach; ?>
							</select>
						</div>

					<?php elseif ( 'users' === $active_tab ) : ?>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-user-role"><?php echo esc_html__( 'نقش کاربر', 'wp-persian-extractor' ); ?></label>
							<select id="wp-pe-user-role" name="filters[role]">
								<option value=""><?php echo esc_html__( 'همهٔ نقش‌ها', 'wp-persian-extractor' ); ?></option>
								<?php foreach ( $role_items as $role_key => $role ) : ?>
									<option value="<?php echo esc_attr( $role_key ); ?>" <?php selected( $filter_value( 'role' ), $role_key ); ?>><?php echo esc_html( $role['name'] ); ?></option>
								<?php endforeach; ?>
							</select>
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-user-search"><?php echo esc_html__( 'جست‌وجو', 'wp-persian-extractor' ); ?></label>
							<input id="wp-pe-user-search" type="search" name="filters[search]" value="<?php echo esc_attr( $filter_value( 'search' ) ); ?>" />
						</div>

					<?php elseif ( 'comments' === $active_tab ) : ?>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-comment-status"><?php echo esc_html__( 'وضعیت', 'wp-persian-extractor' ); ?></label>
							<select id="wp-pe-comment-status" name="filters[status]">
								<?php
								$comment_statuses = array(
									'all'     => __( 'همهٔ دیدگاه‌ها', 'wp-persian-extractor' ),
									'approve' => __( 'تأییدشده', 'wp-persian-extractor' ),
									'hold'    => __( 'در انتظار بررسی', 'wp-persian-extractor' ),
									'spam'    => __( 'هرزنامه', 'wp-persian-extractor' ),
									'trash'   => __( 'زباله‌دان', 'wp-persian-extractor' ),
								);
								foreach ( $comment_statuses as $status_key => $status_label ) :
									?>
									<option value="<?php echo esc_attr( $status_key ); ?>" <?php selected( $filter_value( 'status' ), $status_key ); ?>><?php echo esc_html( $status_label ); ?></option>
								<?php endforeach; ?>
							</select>
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-comment-post-id"><?php echo esc_html__( 'شناسه نوشته', 'wp-persian-extractor' ); ?></label>
							<input id="wp-pe-comment-post-id" type="number" min="1" name="filters[post_id]" value="<?php echo esc_attr( $filter_value( 'post_id' ) ); ?>" />
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-comment-date-from"><?php echo esc_html__( 'تاریخ از', 'wp-persian-extractor' ); ?></label>
							<input id="wp-pe-comment-date-from" type="date" name="filters[date_from]" value="<?php echo esc_attr( $filter_value( 'date_from' ) ); ?>" />
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-comment-date-to"><?php echo esc_html__( 'تاریخ تا', 'wp-persian-extractor' ); ?></label>
							<input id="wp-pe-comment-date-to" type="date" name="filters[date_to]" value="<?php echo esc_attr( $filter_value( 'date_to' ) ); ?>" />
						</div>

					<?php elseif ( 'links' === $active_tab ) : ?>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-link-post-type"><?php echo esc_html__( 'نوع محتوای مبدأ', 'wp-persian-extractor' ); ?></label>
							<select id="wp-pe-link-post-type" name="filters[post_type]">
								<option value=""><?php echo esc_html__( 'نوشته و برگه', 'wp-persian-extractor' ); ?></option>
								<?php foreach ( $post_types as $post_type_key => $post_type ) : ?>
									<option value="<?php echo esc_attr( $post_type_key ); ?>" <?php selected( $filter_value( 'post_type' ), $post_type_key ); ?>><?php echo esc_html( $post_type->labels->name ); ?></option>
								<?php endforeach; ?>
							</select>
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-link-type"><?php echo esc_html__( 'نوع لینک', 'wp-persian-extractor' ); ?></label>
							<select id="wp-pe-link-type" name="filters[link_type]">
								<option value=""><?php echo esc_html__( 'همهٔ لینک‌ها', 'wp-persian-extractor' ); ?></option>
								<option value="internal" <?php selected( $filter_value( 'link_type' ), 'internal' ); ?>><?php echo esc_html__( 'داخلی', 'wp-persian-extractor' ); ?></option>
								<option value="external" <?php selected( $filter_value( 'link_type' ), 'external' ); ?>><?php echo esc_html__( 'خارجی', 'wp-persian-extractor' ); ?></option>
							</select>
						</div>

					<?php elseif ( 'seo' === $active_tab ) : ?>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-seo-post-type"><?php echo esc_html__( 'نوع محتوا', 'wp-persian-extractor' ); ?></label>
							<select id="wp-pe-seo-post-type" name="filters[post_type]">
								<option value=""><?php echo esc_html__( 'نوشته و برگه', 'wp-persian-extractor' ); ?></option>
								<?php foreach ( $post_types as $post_type_key => $post_type ) : ?>
									<option value="<?php echo esc_attr( $post_type_key ); ?>" <?php selected( $filter_value( 'post_type' ), $post_type_key ); ?>><?php echo esc_html( $post_type->labels->name ); ?></option>
								<?php endforeach; ?>
							</select>
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-seo-post-id"><?php echo esc_html__( 'شناسه نوشته', 'wp-persian-extractor' ); ?></label>
							<input id="wp-pe-seo-post-id" type="number" min="1" name="filters[post_id]" value="<?php echo esc_attr( $filter_value( 'post_id' ) ); ?>" />
						</div>
						<div class="wp-pe-filter-field">
							<label for="wp-pe-seo-source"><?php echo esc_html__( 'منبع سئو', 'wp-persian-extractor' ); ?></label>
							<select id="wp-pe-seo-source" name="filters[source_plugin]">
								<option value=""><?php echo esc_html__( 'تشخیص خودکار', 'wp-persian-extractor' ); ?></option>
								<option value="yoast" <?php selected( $filter_value( 'source_plugin' ), 'yoast' ); ?>><?php echo esc_html__( 'Yoast', 'wp-persian-extractor' ); ?></option>
								<option value="rankmath" <?php selected( $filter_value( 'source_plugin' ), 'rankmath' ); ?>><?php echo esc_html__( 'Rank Math', 'wp-persian-extractor' ); ?></option>
								<option value="wordpress" <?php selected( $filter_value( 'source_plugin' ), 'wordpress' ); ?>><?php echo esc_html__( 'وردپرس', 'wp-persian-extractor' ); ?></option>
							</select>
						</div>
					<?php endif; ?>
				</div>
			</fieldset>
		</div>

		<div class="wp-pe-export-actions">
			<button type="submit" name="format" value="csv" class="button button-primary"><?php echo esc_html__( 'استخراج و دانلود CSV', 'wp-persian-extractor' ); ?></button>
			<button type="submit" name="format" value="json" class="button button-secondary"><?php echo esc_html__( 'استخراج و دانلود JSON', 'wp-persian-extractor' ); ?></button>
			<button type="submit" name="format" value="xlsx" class="button button-secondary"><?php echo esc_html__( 'استخراج و دانلود XLSX', 'wp-persian-extractor' ); ?></button>
			<button type="submit" name="format" value="pdf" class="button button-secondary"><?php echo esc_html__( 'استخراج و دانلود PDF', 'wp-persian-extractor' ); ?></button>
		</div>
		<p class="description">
			<?php
			printf(
				/* translators: %s: CSV delimiter character. */
				esc_html__( 'جداکنندهٔ فعلی CSV: %s؛ برای تغییر آن، تنظیمات بالا را ذخیره کنید.', 'wp-persian-extractor' ),
				'<code>' . esc_html( $csv_delimiter ) . '</code>'
			);
			?>
		</p>

		<?php include dirname( __FILE__ ) . '/analysis-dashboard.php'; ?>
	</form>
</div>

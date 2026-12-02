<?php
/** Owner-only import of the county draft ZIPs produced by build_draft_bundle.py. */
if ( ! defined( 'ABSPATH' ) ) { exit; }

add_action( 'admin_menu', function () {
	add_submenu_page( 'sarzaminaryan', 'درون‌ریزی ZIP پیش‌نویس', 'درون‌ریزی ZIP پیش‌نویس', 'manage_options', 'sa-draft-zip', 'sa_draft_zip_screen' );
} );

/** Read only known members, never extract arbitrary archive paths. Validate the entire archive before writing. */
function sa_draft_zip_read( $path ) {
	if ( ! class_exists( 'ZipArchive' ) ) { return new WP_Error( 'zip_extension', 'افزونهٔ ZipArchive در PHP فعال نیست؛ از پشتیبانی هاست بخواهید آن را فعال کند.' ); }
	$zip = new ZipArchive();
	if ( true !== $zip->open( $path, ZipArchive::RDONLY ) ) { return new WP_Error( 'invalid_zip', 'فایل ZIP معتبر نیست.' ); }
	$entries = array(); $total = 0; $html_files = array();
	if ( $zip->numFiles > 200 ) { $zip->close(); return new WP_Error( 'too_many_files', 'تعداد فایل‌های ZIP بیش از حد مجاز است.' ); }
	for ( $i = 0; $i < $zip->numFiles; $i++ ) {
		$stat = $zip->statIndex( $i );
		if ( ! is_array( $stat ) || ! isset( $stat['name'], $stat['size'] ) ) { $zip->close(); return new WP_Error( 'zip_stat', 'خواندن فهرست ZIP ناموفق بود.' ); }
		$name = $stat['name']; $size = (int) $stat['size']; $total += $size;
		if ( isset( $entries[ $name ] ) || $size > 4 * MB_IN_BYTES || $total > 30 * MB_IN_BYTES ) { $zip->close(); return new WP_Error( 'zip_limits', 'نام تکراری یا حجم بیش از حد مجاز در ZIP.' ); }
		$entries[ $name ] = $i;
		if ( 0 === strpos( $name, 'pages/' ) && preg_match( '/\.html$/i', $name ) && ! preg_match( '~^pages/[a-z0-9]+(?:-[a-z0-9]+)*-[1-9][0-9]*\.html$~D', $name ) ) { $zip->close(); return new WP_Error( 'invalid_name', 'نام فایل مقاله معتبر نیست: ' . $name ); }
		if ( preg_match( '~^pages/([a-z0-9]+(?:-[a-z0-9]+)*)-([1-9][0-9]*)\.html$~D', $name, $match ) ) {
			$html_files[] = array( $name, $match[1], $match[2] );
		}
	}
	if ( ! $html_files || count( $html_files ) > 30 ) { $zip->close(); return new WP_Error( 'page_count', 'بسته باید بین یک تا ۳۰ مقالهٔ شهرستان داشته باشد.' ); }
	$pages = array(); $seen = array();
	foreach ( $html_files as $file ) {
		list( $name, $slug, $target ) = $file;
		$meta_name = substr( $name, 0, -5 ) . '.meta.json';
		$source_name = substr( $name, 0, -5 ) . '.json';
		if ( isset( $seen[ $slug ] ) || ! isset( $entries[ $meta_name ], $entries[ $source_name ] ) ) { $zip->close(); return new WP_Error( 'missing_pair', 'نامک تکراری است یا HTML، متا و JSON منبع کامل نیستند: ' . $slug ); }
		$seen[ $slug ] = true;
		$html = $zip->getFromIndex( $entries[ $name ] );
		$meta_raw = $zip->getFromIndex( $entries[ $meta_name ] );
		$src_raw = $zip->getFromIndex( $entries[ $source_name ] );
		if ( false === $html || false === $meta_raw || false === $src_raw ) { $zip->close(); return new WP_Error( 'zip_read', 'خواندن محتوای بسته ناموفق بود.' ); }
		$meta = json_decode( $meta_raw, true ); $src = json_decode( $src_raw, true );
		if ( ! is_array( $meta ) || ! is_array( $src ) || empty( $src['name'] ) || ! is_string( $src['name'] ) || ! isset( $src['id'], $src['slug'], $meta['sa_city_slug'] ) || ! is_scalar( $src['id'] ) || (string) $src['id'] !== $target || $src['slug'] !== $slug || $meta['sa_city_slug'] !== $slug || ! trim( $html ) ) { $zip->close(); return new WP_Error( 'invalid_page', 'مشخصات مقاله معتبر یا همسان نیست: ' . $slug ); }
		if ( ! empty( $src['review_status'] ) || false !== strpos( $html, 'غیرقابل درون‌ریزی' ) ) { $zip->close(); return new WP_Error( 'quarantine', 'این مقاله قرنطینه است و مجوز ورود ندارد: ' . $slug ); }
		foreach ( $meta as $key => $value ) {
			if ( ! is_string( $key ) || ! preg_match( '/^(sa_(?:cty_[a-z0-9_]+|city_[a-z0-9_]+|seo_[a-z0-9_]+|og_[a-z0-9_]+|sources|faq|focus_keyword|province_id|map_zoom|google_map_url|schema_contained_in|schema_sameas)|lat|lng|extra_places|local_tips|mobile_internet|parking_status|road_quality|people_character|distance_to_capital_km|season_(?:spring|summer|autumn|winter))$/D', $key ) || ( ! is_scalar( $value ) && ! is_array( $value ) ) ) { $zip->close(); return new WP_Error( 'invalid_meta', 'کلید یا مقدار متای غیرمجاز: ' . $slug . ' / ' . $key ); }
			if ( is_array( $value ) && 'sa_faq' !== $key && 'extra_places' !== $key ) { $zip->close(); return new WP_Error( 'invalid_meta', 'ساختار متا معتبر نیست: ' . $key ); }
		}
		$pages[] = array( 'slug' => $slug, 'target' => (int) $target, 'title' => 'شهرستان ' . sanitize_text_field( $src['name'] ), 'html' => $html, 'meta' => $meta, 'hash' => hash( 'sha256', $slug . "\0" . $html . "\0" . $meta_raw ) );
	}
	$zip->close();
	return $pages;
}

/** No update to an existing post: only create a new draft with a target reference. */
function sa_draft_zip_import( $pages ) {
	$results = array();
	foreach ( $pages as $page ) {
		$existing = get_posts( array( 'post_type' => 'city', 'post_status' => 'any', 'fields' => 'ids', 'numberposts' => 1, 'meta_key' => '_sa_zip_fingerprint', 'meta_value' => $page['hash'] ) );
		if ( $existing ) { $complete = '1' === get_post_meta( $existing[0], '_sa_zip_complete', true ); $results[] = array( 'slug' => $page['slug'], 'id' => $existing[0], 'message' => $complete ? 'این نسخه قبلاً وارد شده است؛ دوباره ساخته نشد.' : 'ورود قبلی ناقص است؛ پیش‌نویس را دستی بررسی کنید.' ); continue; }
		// The identity is a reference only, never an instruction to change the target.
		$target = get_post( $page['target'] );
		if ( ! $target || 'city' !== $target->post_type || $page['slug'] !== $target->post_name ) { $results[] = array( 'slug' => $page['slug'], 'id' => 0, 'message' => 'شناسه و نامک شهرستان مقصد با سایت همخوان نیست؛ وارد نشد.' ); continue; }
		$force_draft = function ( $data ) { $data['post_status'] = 'draft'; return $data; };
		add_filter( 'wp_insert_post_data', $force_draft, PHP_INT_MAX );
		$id = wp_insert_post( wp_slash( array( 'post_title' => $page['title'], 'post_content' => wp_kses_post( $page['html'] ), 'post_type' => 'city', 'post_status' => 'draft', 'post_name' => $page['slug'] . '-review', 'post_author' => get_current_user_id() ) ), true );
		remove_filter( 'wp_insert_post_data', $force_draft, PHP_INT_MAX );
		if ( is_wp_error( $id ) || ! $id ) { $results[] = array( 'slug' => $page['slug'], 'id' => 0, 'message' => 'ساخت پیش‌نویس ناموفق بود.' ); continue; }
		if ( 'draft' !== get_post_status( $id ) ) { $results[] = array( 'slug' => $page['slug'], 'id' => $id, 'message' => 'هشدار: وضعیت نوشته توسط افزونه یا کد دیگری تغییر کرده؛ فوراً بررسی کنید.' ); break; }
		$ok = true;
		if ( false === update_post_meta( $id, '_sa_zip_fingerprint', $page['hash'] ) ) { $results[] = array( 'slug' => $page['slug'], 'id' => $id, 'message' => 'ثبت شناسهٔ ورود ناموفق بود؛ پیش‌نویس ناقص را دستی بررسی کنید و تکرار نکنید.' ); break; }
		foreach ( $page['meta'] as $key => $value ) {
			if ( is_array( $value ) ) { $value = wp_json_encode( $value, JSON_UNESCAPED_UNICODE ); }
			if ( false === update_post_meta( $id, $key, wp_slash( (string) $value ) ) && (string) get_post_meta( $id, $key, true ) !== (string) $value ) { $ok = false; break; }
		}
		update_post_meta( $id, 'sa_draft_target_id', $page['target'] );
		if ( $ok ) { update_post_meta( $id, '_sa_zip_complete', '1' ); }
		$results[] = array( 'slug' => $page['slug'], 'id' => $id, 'message' => $ok ? 'پیش‌نویس ساخته شد؛ مقالهٔ اصلی دست‌نخورده است.' : 'خطا در ذخیرهٔ متا؛ پیش‌نویس ناقص است و باید دستی بررسی شود.' );
		if ( ! $ok ) { break; }
	}
	return $results;
}

function sa_draft_zip_screen() {
	if ( ! current_user_can( 'manage_options' ) ) { wp_die( 'اجازهٔ دسترسی ندارید.' ); }
	$results = array(); $error = '';
	if ( 'POST' === $_SERVER['REQUEST_METHOD'] ) {
		check_admin_referer( 'sa_draft_zip_import' );
		if ( ! isset( $_FILES['sa_zip'] ) || UPLOAD_ERR_OK !== $_FILES['sa_zip']['error'] || ! is_uploaded_file( $_FILES['sa_zip']['tmp_name'] ) || $_FILES['sa_zip']['size'] > 10 * MB_IN_BYTES || ! preg_match( '/\.zip$/i', $_FILES['sa_zip']['name'] ) ) {
			$error = 'بارگذاری ناموفق است؛ یک فایل ZIP حداکثر ۱۰ مگابایت انتخاب کنید.';
		} elseif ( ! add_option( 'sa_draft_zip_import_lock', time(), '', 'no' ) ) {
			$error = 'درون‌ریزی دیگری در حال اجراست یا قفل قبلی باقی مانده؛ پیش از تکرار نتیجه را بررسی کنید.';
		} else {
			try {
				$pages = sa_draft_zip_read( $_FILES['sa_zip']['tmp_name'] );
				if ( is_wp_error( $pages ) ) { $error = $pages->get_error_message(); } else { $results = sa_draft_zip_import( $pages ); }
			} finally { delete_option( 'sa_draft_zip_import_lock' ); }
		}
	}
	?>
	<div class="wrap"><h1>درون‌ریزی ZIP پیش‌نویس شهرستان‌ها</h1>
	<p>بستهٔ ZIP ساخته‌شده با ابزار سرزمین آریان را انتخاب کنید. از یک تا ۳۰ شهرستان به صورت پیش‌نویس جدا ساخته می‌شوند؛ هیچ صفحهٔ موجودی تغییر یا منتشر نمی‌شود. پیش از جایگزینی مقالهٔ موجود، نسخهٔ اصلی را پشتیبان بگیرید و دستی بازبینی کنید.</p>
	<?php if ( $error ) : ?><div class="notice notice-error"><p><?php echo esc_html( $error ); ?></p></div><?php endif; ?>
	<?php if ( $results ) : ?><div class="notice notice-info"><ul><?php foreach ( $results as $row ) : ?><li><?php echo esc_html( $row['slug'] . ': ' . $row['message'] ); ?> <?php if ( $row['id'] ) : ?><a href="<?php echo esc_url( get_edit_post_link( $row['id'] ) ); ?>">مشاهدهٔ نوشته #<?php echo esc_html( $row['id'] ); ?></a><?php endif; ?></li><?php endforeach; ?></ul></div><?php endif; ?>
	<form method="post" enctype="multipart/form-data"><?php wp_nonce_field( 'sa_draft_zip_import' ); ?><p><input type="file" name="sa_zip" accept=".zip,application/zip" required></p><p><button class="button button-primary" type="submit">وارد کردن به‌صورت پیش‌نویس</button></p></form></div>
	<?php
}

<?php
/** Update existing articles only. Preview and write use the same validation. */
defined( 'ABSPATH' ) || exit;

function sa_gp_require( $ok, $message ) {
	if ( ! $ok ) {
		throw new RuntimeException( $message );
	}
}

/** Never extract archive paths. Bound the entire request, including nested batches. */
function sa_gp_read_zip( $path, &$budget, $nested = false ) {
	sa_gp_require( class_exists( 'ZipArchive' ) && is_file( $path ) && filesize( $path ) <= 8388608, 'فایل ZIP یا پشتیبانی ZipArchive در دسترس نیست.' );
	$zip = new ZipArchive();
	sa_gp_require( true === $zip->open( $path, ZipArchive::CHECKCONS ), 'فایل ZIP معتبر نیست.' );
	$files = $articles = array();
	try {
		sa_gp_require( $zip->numFiles > 0 && $zip->numFiles <= 30, 'تعداد فایل‌ها نامعتبر است.' );
		for ( $i = 0; $i < $zip->numFiles; ++$i ) {
			$stat = $zip->statIndex( $i );
			$name = $stat['name'] ?? '';
			$batch = ! $nested && preg_match( '/^[a-zA-Z0-9_-]+\.zip$/D', $name );
			sa_gp_require( ! isset( $files[ $name ] ) && ( $batch || in_array( $name, array( 'article.json', 'content.html', 'cover.jpg', 'filter-report.md', 'filter-report.json' ), true ) ), 'فایل تکراری یا غیرمجاز: ' . $name );
			$budget -= $stat['size'];
			sa_gp_require( $budget >= 0 && $stat['size'] <= 2097152, 'حجم بازشده بیش از حد مجاز است.' );
			$raw = $zip->getFromIndex( $i, 2097153 );
			sa_gp_require( is_string( $raw ) && strlen( $raw ) === $stat['size'] && sprintf( '%u', crc32( $raw ) ) === sprintf( '%u', $stat['crc'] ), 'خواندن فایل ناموفق بود.' );
			$files[ $name ] = $raw;
			if ( $batch ) {
				$tmp = wp_tempnam( 'sa-article.zip' );
				sa_gp_require( $tmp, 'فضای موقت در دسترس نیست.' );
				try {
					sa_gp_require( strlen( $raw ) === file_put_contents( $tmp, $raw ), 'خطای ذخیرهٔ موقت.' );
					$articles[] = sa_gp_read_zip( $tmp, $budget, true )[0];
				} finally {
					unlink( $tmp );
				}
			}
		}
	} finally {
		$zip->close();
	}
	if ( $articles ) {
		sa_gp_require( count( $articles ) === count( $files ), 'بستهٔ گروهی فقط باید شامل ZIP مقاله‌ها باشد.' );
		return $articles;
	}
	$data = json_decode( $files['article.json'] ?? '', true, 32 );
	sa_gp_require( is_array( $data ) && ! array_key_exists( 'cover', $data ) && ! array_key_exists( 'trip', $data ), 'article.json معتبر در ریشه پیدا نشد.' );
	if ( isset( $files['content.html'] ) ) {
		sa_gp_require( ! array_key_exists( 'content_html', $data ) || $files['content.html'] === $data['content_html'], 'دو متن متفاوت در بسته وجود دارد.' );
		$data['content_html'] = $files['content.html'];
	}
	if ( 'sa-trip-draft/1' === ( $data['schema'] ?? '' ) ) {
		sa_gp_require( isset( $files['filter-report.json'] ) && strlen( $files['filter-report.json'] ) <= 65536, 'گزارش نبض سفر لازم است.' );
		$data['trip'] = json_decode( $files['filter-report.json'], true, 8 );
	}
	if ( isset( $files['cover.jpg'] ) ) {
		sa_gp_require( isset( $data['trip'] ) && ! array_key_exists( 'featured_media', $data ), 'تصویر فقط برای بستهٔ نبض سفر و بدون شناسهٔ تصویر مجاز است.' );
		$data['cover'] = $files['cover.jpg'];
	}
	return array( $data );
}

function sa_gp_article_meta( $data, $type, $id = 0 ) {
	$seo = array( 'title' => 'sa_seo_title', 'description' => 'sa_seo_description', 'keyword' => 'sa_focus_keyword', 'og_title' => 'sa_og_title', 'og_description' => 'sa_og_description', 'canonical' => 'sa_canonical_url', 'noindex' => 'sa_noindex' );
	$fields = array_fill_keys( $seo, 'text' );
	$fields += array( 'sa_facts_checked' => 'date', 'sa_sources' => 'sources', 'sa_schema_sameas' => 'sources', 'sa_schema_contained_in' => 'text', 'sa_google_map_url' => 'url', 'sa_map_zoom' => 'integer', 'lat' => 'number', 'lng' => 'number' );
	$fields['sa_canonical_url'] = 'url';
	$fields['sa_noindex'] = 'boolean';
	$entity = sa_entities_config()[ $type ] ?? array();
	foreach ( $entity['fields'] ?? array() as $field ) {
		$fields[ $field['key'] ] = $field['type'];
	}
	if ( 'city' === $type ) {
		foreach ( sa_county_schema() as $field ) {
			$fields[ $field['key'] ] = 'textarea';
		}
		$fields += array( 'sa_city_schema_type' => 'text', 'sa_city_elevation' => 'text', 'sa_cty_promises' => 'textarea', 'sa_cty_problems' => 'textarea', 'sa_cty_needs' => 'textarea' );
	}
	$meta = $data['meta'] ?? array();
	foreach ( $data['seo'] ?? array() as $key => $value ) {
		sa_gp_require( isset( $seo[ $key ] ), 'فیلد سئوی ناشناخته: ' . $key );
		$meta[ $seo[ $key ] ] = $value;
	}
	if ( isset( $data['sources'] ) ) {
		$lines = array();
		foreach ( $data['sources'] as $row ) {
			sa_gp_require( is_array( $row ) && ! array_diff_key( $row, array_flip( array( 'title', 'org', 'url', 'date', 'accessed_on' ) ) ) && count( array_filter( $row, 'is_string' ) ) === count( $row ) && preg_match( '~^https?://~i', $row['url'] ?? '' ) && wp_parse_url( $row['url'], PHP_URL_HOST ), 'ساختار منبع نادرست است.' );
			$lines[] = implode( ' | ', array( $row['title'] ?? '', $row['org'] ?? '', esc_url_raw( $row['url'] ), $row['date'] ?? $row['accessed_on'] ?? '' ) );
		}
		$meta['sa_sources'] = implode( "\n", $lines );
	}
	if ( isset( $data['faq'] ) || array_key_exists( 'sa_faq', $meta ) ) {
		$faq = $data['faq'] ?? $meta['sa_faq'];
		$faq = is_string( $faq ) ? json_decode( $faq, true ) : $faq;
		sa_gp_require( is_array( $faq ), 'ساختار پرسش‌ها معتبر نیست.' );
		$rows = array();
		foreach ( $faq as $row ) {
			sa_gp_require( is_string( $row['q'] ?? null ) && is_string( $row['a'] ?? null ) && trim( $row['q'] ) && trim( $row['a'] ), 'پرسش یا پاسخ ناقص است.' );
			$rows[] = array( 'q' => sanitize_text_field( $row['q'] ), 'a' => wp_kses_post( $row['a'] ) );
		}
		$meta['sa_faq'] = wp_json_encode( $rows, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES );
	}
	$relations = array();
	foreach ( $entity['relations'] ?? array() as $rel ) {
		if ( ! empty( $rel['key'] ) && 'active' === $rel['status'] && 'has_many' !== $rel['type'] && 'travel_route' !== $rel['target'] ) {
			$relations[ $rel['key'] ] = $rel;
		}
	}
	// Registry slug is a reference, never a write instruction.
	unset( $meta['sa_city_slug'] );
	foreach ( $meta as $key => $value ) {
		if ( 'sa_faq' === $key ) { continue; }
		if ( isset( $relations[ $key ] ) ) {
			$rel = $relations[ $key ];
			$single = 'belongs_to' === $rel['type'];
			$ids = $single ? ( empty( $value ) ? array() : array( $value ) ) : $value;
			sa_gp_require( is_array( $ids ), 'فهرست شناسه‌ها لازم است: ' . $key );
			foreach ( $ids as $target ) {
				sa_gp_require( is_int( $target ) && $target > 0 && $target !== $id && get_post_type( $target ) === $rel['target'] && current_user_can( 'read_post', $target ), 'رابطهٔ نامعتبر: ' . $key );
			}
			$meta[ $key ] = $single ? (string) ( $ids[0] ?? '' ) : array_values( array_unique( array_map( 'strval', $ids ) ) );
			continue;
		}
		if ( null === $value ) { $value = ""; }
		sa_gp_require( isset( $fields[ $key ] ) && ! preg_match( '/_slug$/', $key ) && is_scalar( $value ), 'متای پشتیبانی‌نشده: ' . $key );
		if ( 'boolean' === $fields[ $key ] ) {
			sa_gp_require( in_array( $value, array( 0, 1, '0', '1', '', false, true ), true ), 'مقدار بله/خیر نادرست است.' );
		}
		if ( in_array( $key, array( 'lat', 'lng', 'sa_city_latitude', 'sa_city_longitude' ), true ) && '' !== $value ) {
			$value = preg_replace( '/\s+(شمالی|شرقی)$/u', '', str_replace( '٫', '.', sa_en_digits( trim( (string) $value ) ) ) );
			$limit = in_array( $key, array( 'lat', 'sa_city_latitude' ), true ) ? 90 : 180;
			sa_gp_require( is_numeric( $value ) && abs( (float) $value ) <= $limit, 'مختصات نادرست: ' . $key );
		}
		if ( in_array( $fields[ $key ], array( 'integer', 'reference' ), true ) && '' !== $value ) {
			sa_gp_require( preg_match( '/^-?[0-9]+$/D', sa_en_digits( (string) $value ) ), 'عدد نادرست: ' . $key );
		}
		$clean = sa_sanitize_field( wp_slash( (string) $value ), $fields[ $key ] );
		sa_gp_require( '' !== $clean || '' === (string) $value || 'boolean' === $fields[ $key ], 'مقدار نامعتبر: ' . $key );
		$meta[ $key ] = (string) $clean;
	}
	return $meta;
}

/** Keep imported research separate from approved user votes. */
function sa_gp_trip_json( $report ) {
	$error = 'گزارش نبض سفر معتبر نیست.';
	foreach ( array( 'intro', 'method', 'date' ) as $key ) {
		sa_gp_require( is_string( $report[ $key ] ?? null ) && trim( $report[ $key ] ), $error );
	}
	$sources = $report['sources'] ?? null;
	sa_gp_require( is_array( $sources ) && $sources && array_values( $sources ) === $sources && count( $sources ) <= 50, $error );
	foreach ( $sources as $src ) {
		sa_gp_require( is_array( $src ) && is_string( $src[0] ?? null ) && is_string( $src[1] ?? null ) && 0 === strpos( $src[1], 'https://' ) && wp_parse_url( $src[1], PHP_URL_HOST ), $error );
	}
	$scores = $report['scores'] ?? null;
	sa_gp_require( is_array( $scores ) && count( $scores ) === count( sa_trip_axes() ), $error );
	foreach ( sa_trip_axes() as $key => $label ) {
		$row = $scores[ $key ] ?? null;
		sa_gp_require( is_array( $row ) && is_numeric( $row[0] ?? null ) && $row[0] >= 1 && $row[0] <= 5 && is_string( $row[1] ?? null ) && trim( $row[1] ) && is_array( $row[2] ?? null ) && $row[2] && is_string( $row[3] ?? '' ), $error );
		foreach ( $row[2] as $ref ) {
			sa_gp_require( is_int( $ref ) && isset( $sources[ $ref - 1 ] ), $error );
		}
	}
	return wp_json_encode( $report, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES );
}

function sa_gp_plan( $data ) {
	$trip = $data['trip'] ?? null;
	$cover = $data['cover'] ?? null;
	unset( $data['trip'], $data['cover'] );
	$allowed = explode( ' ', 'schema slug registry_slug post_type name title excerpt content_html seo faq sources meta featured_media terms filter' );
	sa_gp_require( ! array_diff( array_keys( $data ), $allowed ), 'فیلد ناشناخته: ' . implode( ', ', array_diff( array_keys( $data ), $allowed ) ) );
	foreach ( $data as $key => $value ) {
		$group = in_array( $key, array( 'meta', 'seo', 'sources', 'faq', 'terms', 'filter' ), true );
		sa_gp_require( $group ? is_array( $value ) : ( 'featured_media' === $key ? is_int( $value ) : is_string( $value ) ), 'نوع داده نادرست: ' . $key );
	}
	$type = $data['post_type'] ?? ( 'sa-county-article/1.0' === ( $data['schema'] ?? '' ) ? 'city' : '' );
	$slug = $data['slug'] ?? '';
	sa_gp_require( in_array( $type, sa_agent_post_types(), true ) && post_type_exists( $type ) && '' !== $slug && ( $slug === sanitize_title( $slug ) || $slug === rawurldecode( sanitize_title( $slug ) ) ), 'نوع مطلب یا نامک مقصد نامعتبر است.' );
	$slug = sanitize_title( $slug );
	$found = get_posts( array( 'name' => $slug, 'post_type' => $type, 'post_status' => array( 'publish', 'draft', 'private', 'pending' ), 'numberposts' => 2 ) );
	sa_gp_require( 1 === count( $found ) && $found[0]->post_name === $slug && $found[0]->post_type === $type, 'مقصد دقیق و یکتا پیدا نشد: ' . $type . '/' . $slug );
	$post = $found[0];
	$id = $post->ID;
	sa_gp_require( current_user_can( 'manage_options' ) && current_user_can( 'edit_post', $id ) && ! wp_check_post_lock( $id ), 'دسترسی ندارید یا مقاله در حال ویرایش است.' );
	sa_gp_require( ! isset( $data['filter'] ) || true === ( $data['filter']['passed'] ?? false ), 'فیلتر بسته تأیید نشده است.' );
	$meta = sa_gp_article_meta( $data, $type, $id );
	if ( 'sa-trip-draft/1' === ( $data['schema'] ?? '' ) ) {
		sa_gp_require( 'attraction' === $type && 'draft' === $post->post_status && 'original' !== get_post_meta( $id, '_sa_visit_layout', true ), 'نبض سفر فقط برای پیش‌نویس تازهٔ دیدنی است.' );
		$parts = explode( '<!--sa-trip-summary-->', $data['content_html'] ?? '' );
		sa_gp_require( 2 === count( $parts ) && trim( $parts[0] ), 'متن مقاله ناقص است.' );
		$data['content_html'] = trim( $parts[0] ); // Older builds display the static summary instead.
		sa_gp_require( ! isset( $trip['alt'] ) || is_string( $trip['alt'] ), 'متن جایگزین تصویر معتبر نیست.' );
		$meta['_sa_trip_report'] = sa_gp_trip_json( $trip );
		$meta['_sa_visit_layout'] = 'compact';
	}
	if ( isset( $meta['sa_city_id'] ) || isset( $meta['sa_province_id'] ) ) {
		$city = (int) ( $meta['sa_city_id'] ?? get_post_meta( $id, 'sa_city_id', true ) );
		$province = (int) ( $meta['sa_province_id'] ?? get_post_meta( $id, 'sa_province_id', true ) );
		$parent = $city ? (int) get_post_meta( $city, 'sa_province_id', true ) : 0;
		sa_gp_require( ! $parent || $parent === $province, 'استان و شهرستان همخوان نیستند؛ هر دو شناسه را اصلاح کنید.' );
	}
	$warnings = array();
	$fields = array();
	foreach ( array( 'title' => 'post_title', 'excerpt' => 'post_excerpt', 'content_html' => 'post_content' ) as $key => $field ) {
		if ( ! isset( $data[ $key ] ) ) { continue; }
		$value = 'title' === $key ? sanitize_text_field( $data[ $key ] ) : wp_kses_post( $data[ $key ] );
		sa_gp_require( 'title' !== $key || '' !== trim( $value ), 'عنوان خالی است.' );
		if ( $post->$field !== $value ) { $fields[ $field ] = $value; }
	}
	if ( 'sa-county-article/1.0' === ( $data['schema'] ?? '' ) ) {
		sa_gp_require( 'city' === $type, 'بستهٔ شهرستان با مقصد سازگار نیست.' );
		$article = sa_county_zip_normalize( array_merge( array_intersect_key( $data, array_flip( array( 'name', 'title', 'slug', 'excerpt' ) ) ), array( 'meta' => $meta, 'content_html' => $fields['post_content'] ?? $post->post_content ) ) );
		$warnings = sa_county_zip_validate( $article );
		if ( 'hard' === sa_gate_mode() ) {
			sa_gp_require( ! $warnings, $slug . ': ' . implode( '؛ ', $warnings ) );
		}
	}
	foreach ( $meta as $key => $value ) {
		if ( get_post_meta( $id, $key, ! is_array( $value ) ) === $value ) { unset( $meta[ $key ] ); }
	}
	$terms = array();
	foreach ( $data['terms'] ?? array() as $tax => $ids ) {
		sa_gp_require( is_array( $ids ) && is_object_in_taxonomy( $type, $tax ) && current_user_can( get_taxonomy( $tax )->cap->assign_terms ), 'رده‌بندی مجاز نیست.' );
		foreach ( $ids as $term ) {
			sa_gp_require( is_int( $term ) && $term > 0 && term_exists( $term, $tax ), 'شناسهٔ رده نامعتبر است.' );
		}
		$old = wp_get_object_terms( $id, $tax, array( 'fields' => 'ids' ) );
		sa_gp_require( ! is_wp_error( $old ), 'خطای خواندن رده‌ها.' );
		if ( array_diff( $ids, $old ) || array_diff( $old, $ids ) ) { $terms[ $tax ] = $ids; }
	}
	$image = $data['featured_media'] ?? null;
	if ( null !== $image ) {
		sa_gp_require( 0 === $image || ( $image > 0 && wp_attachment_is_image( $image ) && current_user_can( 'read_post', $image ) ), 'تصویر شاخص نامعتبر است.' );
		if ( (int) get_post_thumbnail_id( $id ) === $image ) { $image = null; }
	}
	if ( null !== $cover ) {
		sa_gp_require( current_user_can( 'upload_files' ) && 'sa-trip-draft/1' === $data['schema'], 'مجوز بارگذاری عکس لازم است.' );
		$size = @getimagesizefromstring( $cover );
		sa_gp_require( $size && IMAGETYPE_JPEG === $size[2] && $size[0] * $size[1] <= 12000000, 'تصویر شاخص باید JPEG سالم تا ۱۲ مگاپیکسل باشد.' );
		$thumb = get_post_thumbnail_id( $id );
		if ( $thumb && wp_get_attachment_image_src( $thumb, 'full' ) && hash( 'sha256', $cover ) === get_post_meta( $thumb, '_sa_cover_sha256', true ) ) {
			$cover = null;
		}
	}
	$alt = sanitize_text_field( $trip['alt'] ?? $fields['post_title'] ?? $post->post_title );
	return compact( 'post', 'fields', 'meta', 'terms', 'image', 'warnings', 'cover', 'alt' );
}

function sa_gp_apply( $plan ) {
	$post = $plan['post'];
	$id = $post->ID;
	sa_gp_require( current_user_can( 'manage_options' ) && current_user_can( 'edit_post', $id ) && ! wp_check_post_lock( $id ) && get_post_status( $id ) === $post->post_status && get_post( $id )->post_modified_gmt === $post->post_modified_gmt, 'مقصد تغییر کرده یا در حال ویرایش است.' );
	if ( ! $plan['fields'] && ! $plan['meta'] && ! $plan['terms'] && null === $plan['image'] && null === $plan['cover'] ) { return 0; }
	$before = sa_agent_snapshot_post( $id );
	sa_gp_require( is_array( $before ), 'خواندن نسخهٔ پیشین ناموفق بود.' );
	foreach ( array( '_sa_visit_layout', '_sa_trip_report' ) as $key ) {
		if ( isset( $plan['meta'][ $key ] ) ) { $before['meta'][ $key ] = get_post_meta( $id, $key, false ); }
	}
	$old_rows = array();
	foreach ( $plan['meta'] as $key => $value ) {
		$old_rows[ $key ] = get_post_meta( $id, $key, false );
	}
	$old_terms = array();
	foreach ( $plan['terms'] as $tax => $ids ) {
		$old_terms[ $tax ] = wp_get_object_terms( $id, $tax, array( 'fields' => 'ids' ) );
		sa_gp_require( is_array( $old_terms[ $tax ] ), 'پشتیبان رده ناموفق بود.' );
	}
	$backup = sa_agent_create_backup( 'post', $id, $before, 'ورود مقاله از ZIP' );
	sa_gp_require( ! is_wp_error( $backup ) && $backup, 'پشتیبان تأیید نشد.' );
	$created = 0;
	try {
		if ( null !== $plan['cover'] ) {
			$tmp = wp_tempnam( 'cover.jpg' );
			sa_gp_require( $tmp, 'فضای موقت عکس در دسترس نیست.' );
			try {
				sa_gp_require( strlen( $plan['cover'] ) === file_put_contents( $tmp, $plan['cover'] ), 'ذخیرهٔ موقت عکس ناموفق بود.' );
				$file = array( 'name' => $post->post_name . '.jpg', 'tmp_name' => $tmp, 'size' => strlen( $plan['cover'] ), 'error' => 0 );
				$result = media_handle_sideload( $file, $id, null, array( 'post_title' => $plan['fields']['post_title'] ?? $post->post_title, 'post_excerpt' => '', 'post_content' => '' ) );
				sa_gp_require( ! is_wp_error( $result ) && $result, 'ورود عکس به رسانه ممکن نشد.' );
				$created = $plan['image'] = (int) $result;
				update_post_meta( $created, '_sa_cover_sha256', hash( 'sha256', $plan['cover'] ) );
				update_post_meta( $created, '_wp_attachment_image_alt', $plan['alt'] );
			} finally { if ( file_exists( $tmp ) ) { unlink( $tmp ); } }
		}
		foreach ( $plan['meta'] as $key => $value ) {
			if ( is_array( $value ) ) {
				delete_post_meta( $id, $key );
				foreach ( $value as $row ) { add_post_meta( $id, $key, $row ); }
			} else {
				update_post_meta( $id, $key, wp_slash( $value ) );
			}
			sa_gp_require( get_post_meta( $id, $key, ! is_array( $value ) ) === $value, 'ذخیره نشد: ' . $key );
		}
		foreach ( $plan['terms'] as $tax => $ids ) {
			sa_gp_require( ! is_wp_error( wp_set_object_terms( $id, $ids, $tax ) ), 'خطای ثبت رده‌ها.' );
		}
		if ( null !== $plan['image'] ) {
			if ( $plan['image'] ) { set_post_thumbnail( $id, $plan['image'] ); }
			else { delete_post_thumbnail( $id ); }
			sa_gp_require( (int) get_post_thumbnail_id( $id ) === $plan['image'], 'تصویر شاخص ثبت نشد.' );
		}
		// One core update, even for metadata-only changes. Never use timestamps from the archive.
		$saved = wp_update_post( wp_slash( array( 'ID' => $id, 'edit_date' => true ) + $plan['fields'] ), true );
		sa_gp_require( ! is_wp_error( $saved ) && $saved === $id, 'ویرایش مقاله ناموفق بود.' );
		$after = get_post( $id );
		foreach ( $plan['terms'] as $tax => $ids ) {
			$stored = wp_get_object_terms( $id, $tax, array( 'fields' => 'ids' ) );
			sa_gp_require( is_array( $stored ) && ! array_diff( $ids, $stored ) && ! array_diff( $stored, $ids ), 'ناهماهنگی رده‌ها.' );
		}
		sa_gp_require( $after->post_name === $post->post_name && $after->post_status === $post->post_status, 'نامک یا وضعیت تغییر کرد.' );
		foreach ( $plan['fields'] as $key => $value ) {
			sa_gp_require( $after->$key === $value, 'ذخیرهٔ ناهماهنگ: ' . $key );
		}
	} catch ( Throwable $error ) {
		// Restore only the touched data. Retain the verified snapshot for manual recovery.
		foreach ( $plan['meta'] as $key => $value ) {
			delete_post_meta( $id, $key );
			foreach ( $old_rows[ $key ] as $row ) { add_post_meta( $id, $key, wp_slash( $row ) ); }
		}
		foreach ( $plan['terms'] as $tax => $ids ) {
			wp_set_object_terms( $id, $old_terms[ $tax ], $tax );
		}
		if ( null !== $plan['image'] ) {
			if ( $before['featured_media'] ) { set_post_thumbnail( $id, $before['featured_media'] ); }
			else { delete_post_thumbnail( $id ); }
		}
		if ( $created ) { wp_delete_attachment( $created, true ); }
		if ( isset( $saved ) && $saved === $id ) {
			wp_update_post( wp_slash( array_intersect_key( $post->to_array(), array_flip( array( 'ID', 'post_name', 'post_status', 'post_title', 'post_content', 'post_excerpt' ) ) ) ), true );
		}
		throw new RuntimeException( 'ثبت ناموفق؛ بازگشت را بررسی کنید. پشتیبان شمارهٔ ' . $backup );
	}
	clean_post_cache( $id );
	sa_health_flush();
	delete_transient( 'sa_sitemap_thin_city' );
	sa_flush_relation_cache( $id, $post->post_type );
	return $backup;
}

function sa_gp_zip_screen() {
	if ( ! current_user_can( 'manage_options' ) ) { wp_die( 'دسترسی مجاز نیست.' ); }
	?>
	<div class="wrap" dir="rtl"><h1>به‌روزرسانی مقاله با ZIP</h1>
	<p>فقط مقصد موجود با نوع و نامک دقیق. نامک، وضعیت انتشار و فیلدهای غایب ثابت می‌مانند. مقدار خالی صریح می‌تواند اطلاعات قبلی را پاک کند.</p>
	<p>در ریشهٔ هر بسته: <bdi>article.json</bdi> و در صورت نیاز <bdi>content.html</bdi>. بستهٔ نبض سفر می‌تواند عکس شاخص <bdi>cover.jpg</bdi> هم داشته باشد. نمونهٔ به‌روزرسانی سئو:</p>
	<pre dir="ltr" style="white-space:pre-wrap">{"post_type":"attraction","slug":"example","seo":{"title":"عنوان جدید"}}</pre>
	<p>ابتدا بررسی کنید. برای ثبت، همان بسته را دوباره انتخاب کنید. حداکثر ۳۰ مقاله؛ هر مقاله پشتیبان مستقل دارد.</p>
	<form method="post" enctype="multipart/form-data">
		<?php wp_nonce_field( 'sa_gp_zip' ); ?>
		<input type="file" name="packages[]" accept=".zip" multiple required>
		<p><button class="button button-primary" name="mode" value="preview">بررسی بدون تغییر</button>
		<button class="button" name="mode" value="apply">ثبت تغییرات روی مقصد</button></p>
	</form>
	<?php
	if ( 'POST' === $_SERVER['REQUEST_METHOD'] ) {
		check_admin_referer( 'sa_gp_zip' );
		try {
			$budget = 16777216;
			$plans = array();
			$files = $_FILES['packages'] ?? array();
			sa_gp_require( ! empty( $files['tmp_name'] ) && is_array( $files['tmp_name'] ), 'فایل دریافت نشد.' );
			foreach ( $files['tmp_name'] as $i => $path ) {
				sa_gp_require( UPLOAD_ERR_OK === $files['error'][ $i ] && is_string( $path ) && is_uploaded_file( $path ), 'بارگذاری ناقص بود.' );
				foreach ( sa_gp_read_zip( $path, $budget ) as $data ) {
					$plan = sa_gp_plan( $data );
					$id = $plan['post']->ID;
					sa_gp_require( ! isset( $plans[ $id ] ) && count( $plans ) < 30, 'مقصد تکراری یا بیش از ۳۰ مقاله.' );
					$plans[ $id ] = $plan;
				}
			}
			foreach ( $plans as $id => $plan ) {
				$keys = array_merge( array_keys( $plan['fields'] ), array_keys( $plan['meta'] ), array_keys( $plan['terms'] ) );
				if ( null !== $plan['cover'] ) { $keys[] = 'ورود عکس و تنظیم تصویر شاخص'; }
				if ( null !== $plan['image'] ) { $keys[] = 'featured_media'; }
				printf( '<p><a href="%s">%s</a> · <bdi>%s</bdi></p>', esc_url( get_edit_post_link( $id ) ), esc_html( $plan['post']->post_type . '/' . $plan['post']->post_name ), esc_html( $keys ? implode( ', ', $keys ) : 'بدون تغییر' ) );
				if ( $plan['warnings'] ) {
					echo '<details><summary>یادآوری تحریریهٔ شهرستان (' . count( $plan['warnings'] ) . ')</summary>' . esc_html( implode( '؛ ', $plan['warnings'] ) ) . '</details>';
				}
				if ( 'apply' === ( $_POST['mode'] ?? '' ) && $keys ) {
					$backup = sa_gp_apply( $plan );
					echo '<p>ثبت شد · پشتیبان ' . (int) $backup . ' · <bdi>' . esc_html( get_post_modified_time( DATE_ATOM, false, $id ) ) . '</bdi></p>';
				}
			}
		} catch ( Throwable $e ) {
			echo '<p role="alert">توقف: ' . esc_html( $e instanceof RuntimeException ? $e->getMessage() : 'خطای داخلی؛ گزارش خصوصی سرور را بررسی کنید.' ) . '</p>';
		}
	}
	echo '</div>';
}

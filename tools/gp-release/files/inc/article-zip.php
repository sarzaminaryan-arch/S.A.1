<?php
/** Update existing articles, or import new ranking articles (sa-ranking-article/1). Preview and write use the same validation. */
defined( 'ABSPATH' ) || exit;

function sa_gp_require( $ok, $message ) {
	if ( ! $ok ) {
		throw new RuntimeException( $message );
	}
}

/** Validate raw JPEG/WebP image bytes safely. */
function sa_gp_check_image_bytes( $raw, $allow_webp = false ) {
	$size = @getimagesizefromstring( $raw );
	$allowed = array( IMAGETYPE_JPEG => 'jpg' );
	if ( $allow_webp && defined( 'IMAGETYPE_WEBP' ) ) {
		$allowed[ IMAGETYPE_WEBP ] = 'webp';
	}
	sa_gp_require( $size && isset( $allowed[ $size[2] ] ) && ( $size[0] * $size[1] ) <= 12000000, $allow_webp ? 'تصویر باید WebP یا JPEG سالم تا ۱۲ مگاپیکسل باشد.' : 'تصویر شاخص باید JPEG سالم تا ۱۲ مگاپیکسل باشد.' );
	return array( 'ext' => $allowed[ $size[2] ], 'width' => (int) $size[0], 'height' => (int) $size[1] );
}

/** Find or create a ranking category under rankings-iran when importing ranking articles. */
function sa_gp_ranking_category_id( $slug, $label = '' ) {
	$slug = sanitize_title( (string) $slug );
	if ( '' === $slug ) {
		return 0;
	}
	if ( function_exists( 'sa_topic_term_id' ) ) {
		$tid = (int) sa_topic_term_id( $slug );
		if ( $tid > 0 ) {
			return $tid;
		}
	}
	$term = get_term_by( 'slug', $slug, 'category' );
	if ( $term && ! is_wp_error( $term ) ) {
		return (int) $term->term_id;
	}
	if ( '' === trim( (string) $label ) ) {
		return 0;
	}
	$parent_id = 0;
	if ( 'rankings-iran' !== $slug ) {
		$parent_id = sa_gp_ranking_category_id( 'rankings-iran', 'رتبه‌بندی استان‌ها و شهرها' );
	}
	$args = array( 'slug' => $slug );
	if ( $parent_id > 0 ) {
		$args['parent'] = $parent_id;
	}
	$created = wp_insert_term( sanitize_text_field( $label ), 'category', $args );
	return is_wp_error( $created ) ? 0 : (int) $created['term_id'];
}

/** Sideload an image blob into the Media Library with SHA-256 metadata and alt text. */
function sa_gp_sideload_image( $raw, $filename, $post_id, $title, $alt ) {
	$tmp = wp_tempnam( $filename );
	sa_gp_require( $tmp, 'فضای موقت عکس در دسترس نیست.' );
	try {
		sa_gp_require( strlen( $raw ) === file_put_contents( $tmp, $raw ), 'ذخیرهٔ موقت عکس ناموفق بود.' );
		$file = array( 'name' => $filename, 'tmp_name' => $tmp, 'size' => strlen( $raw ), 'error' => 0 );
		$result = media_handle_sideload( $file, $post_id, null, array( 'post_title' => $title, 'post_excerpt' => '', 'post_content' => '' ) );
		sa_gp_require( ! is_wp_error( $result ) && $result, 'ورود عکس به رسانه ممکن نشد.' );
		$att_id = (int) $result;
		update_post_meta( $att_id, '_sa_cover_sha256', hash( 'sha256', $raw ) );
		if ( '' !== trim( (string) $alt ) ) {
			update_post_meta( $att_id, '_wp_attachment_image_alt', sanitize_text_field( $alt ) );
		}
		return $att_id;
	} finally {
		if ( file_exists( $tmp ) ) {
			unlink( $tmp );
		}
	}
}

/** Never extract archive paths. Bound the entire request, including nested batches. */
function sa_gp_read_zip( $path, &$budget, $nested = false ) {
	sa_gp_require( class_exists( 'ZipArchive' ) && is_file( $path ) && filesize( $path ) <= 8388608, 'فایل ZIP یا پشتیبانی ZipArchive در دسترس نیست.' );
	$zip = new ZipArchive();
	sa_gp_require( true === $zip->open( $path, ZipArchive::CHECKCONS ), 'فایل ZIP معتبر نیست.' );
	$files = $articles = array();
	$allowed_names = array( 'article.json', 'content.html', 'cover.jpg', 'cover.webp', 'serp_thumb.webp', 'filter-report.md', 'filter-report.json' );
	try {
		sa_gp_require( $zip->numFiles > 0 && $zip->numFiles <= 30, 'تعداد فایل‌ها نامعتبر است.' );
		for ( $i = 0; $i < $zip->numFiles; ++$i ) {
			$stat = $zip->statIndex( $i );
			$name = $stat['name'] ?? '';
			$batch = ! $nested && preg_match( '/^[a-zA-Z0-9_-]+\.zip$/D', $name );
			sa_gp_require( ! isset( $files[ $name ] ) && ( $batch || in_array( $name, $allowed_names, true ) ), 'فایل تکراری یا غیرمجاز: ' . $name );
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
	sa_gp_require( is_array( $data ) && ! array_key_exists( 'cover', $data ) && ! array_key_exists( 'serp_thumb', $data ) && ! array_key_exists( 'trip', $data ) && ! array_key_exists( 'ranking_report', $data ), 'article.json معتبر در ریشه پیدا نشد.' );
	if ( isset( $files['content.html'] ) ) {
		sa_gp_require( ! array_key_exists( 'content_html', $data ) || $files['content.html'] === $data['content_html'], 'دو متن متفاوت در بسته وجود دارد.' );
		$data['content_html'] = $files['content.html'];
	}
	$schema = $data['schema'] ?? '';
	if ( 'sa-trip-draft/1' === $schema ) {
		sa_gp_require( isset( $files['filter-report.json'] ) && strlen( $files['filter-report.json'] ) <= 65536, 'گزارش نبض سفر لازم است.' );
		$data['trip'] = json_decode( $files['filter-report.json'], true, 8 );
	}
	if ( 'sa-ranking-article/1' === $schema ) {
		sa_gp_require( isset( $files['filter-report.json'] ) && strlen( $files['filter-report.json'] ) <= 65536, 'گزارش ۱۲ فیلتر مقالهٔ رتبه‌بندی لازم است.' );
		$data['ranking_report'] = json_decode( $files['filter-report.json'], true, 16 );
		sa_gp_require( is_array( $data['ranking_report'] ), 'ساختار filter-report.json معتبر نیست.' );
	}
	if ( isset( $files['cover.jpg'] ) || isset( $files['cover.webp'] ) ) {
		sa_gp_require( ! ( isset( $files['cover.jpg'] ) && isset( $files['cover.webp'] ) ), 'فقط یکی از cover.jpg یا cover.webp مجاز است.' );
		if ( 'sa-ranking-article/1' === $schema ) {
			sa_gp_require( ! array_key_exists( 'featured_media', $data ), 'بستهٔ رتبه‌بندی هم‌زمان با تصویر داخلی نباید featured_media داشته باشد.' );
			$data['cover'] = $files['cover.webp'] ?? $files['cover.jpg'];
		} else {
			sa_gp_require( isset( $files['cover.jpg'] ) && isset( $data['trip'] ) && ! array_key_exists( 'featured_media', $data ), 'تصویر فقط برای بستهٔ نبض سفر یا رتبه‌بندی و بدون شناسهٔ تصویر مجاز است.' );
			$data['cover'] = $files['cover.jpg'];
		}
	}
	if ( isset( $files['serp_thumb.webp'] ) ) {
		sa_gp_require( 'sa-ranking-article/1' === $schema, 'serp_thumb.webp فقط در بستهٔ sa-ranking-article/1 مجاز است.' );
		$data['serp_thumb'] = $files['serp_thumb.webp'];
	}
	return array( $data );
}

function sa_gp_article_meta( $data, $type, $id = 0, $is_ranking = false ) {
	$seo = array( 'title' => 'sa_seo_title', 'description' => 'sa_seo_description', 'keyword' => 'sa_focus_keyword', 'og_title' => 'sa_og_title', 'og_description' => 'sa_og_description', 'canonical' => 'sa_canonical_url', 'noindex' => 'sa_noindex' );
	$fields = array_fill_keys( $seo, 'text' );
	$fields += array( 'sa_facts_checked' => 'date', 'sa_sources' => 'sources', 'sa_schema_sameas' => 'sources', 'sa_schema_contained_in' => 'text', 'sa_google_map_url' => 'url', 'sa_map_zoom' => 'integer', 'lat' => 'number', 'lng' => 'number' );
	if ( $is_ranking ) {
		$fields += array(
			'sa_ranking_id'      => 'text',
			'sa_ranking_cluster' => 'text',
			'sa_ranking_source'  => 'text',
			'sa_ranking_period'  => 'text',
			'sa_byline'          => 'text',
			'sa_primary_kw'      => 'text',
			'sa_secondary_kws'   => 'text',
			'sa_schema_mode'     => 'text',
		);
	}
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
		if ( $is_ranking && in_array( $key, array( 'alt', 'serp_alt', 'schema_type' ), true ) ) {
			continue;
		}
		sa_gp_require( isset( $seo[ $key ] ), 'فیلد سئوی ناشناخته: ' . $key );
		$meta[ $seo[ $key ] ] = $value;
	}
	if ( $is_ranking ) {
		if ( ! empty( $data['id'] ) ) {
			$meta['sa_ranking_id'] = (string) $data['id'];
		}
		if ( empty( $meta['sa_byline'] ) ) {
			$meta['sa_byline'] = 'تحریریه سرزمین آریان';
		}
		if ( ! empty( $data['cluster'] ) ) {
			$meta['sa_ranking_cluster'] = (string) $data['cluster'];
		}
		if ( ! empty( $data['data_source'] ) ) {
			$meta['sa_ranking_source'] = (string) $data['data_source'];
		}
		if ( ! empty( $data['data_period'] ) ) {
			$meta['sa_ranking_period'] = (string) $data['data_period'];
		}
		$meta['sa_schema_mode'] = 'Article + BreadcrumbList';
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

function sa_gp_plan( $data, $allow_publish = false ) {
	$trip = $data['trip'] ?? null;
	$cover = $data['cover'] ?? null;
	$serp_thumb = $data['serp_thumb'] ?? null;
	$ranking_report = $data['ranking_report'] ?? null;
	unset( $data['trip'], $data['cover'], $data['serp_thumb'], $data['ranking_report'] );

	$schema = $data['schema'] ?? '';
	$is_ranking = 'sa-ranking-article/1' === $schema;
	$allowed = explode( ' ', 'schema slug registry_slug post_type name title excerpt content_html seo faq sources meta featured_media terms filter' );
	if ( $is_ranking ) {
		$allowed = array_merge( $allowed, array( 'id', 'status', 'cluster', 'category_slug', 'category_label', 'data_source', 'data_period', 'schema_type', 'featured_image_alt', 'serp_thumb_alt' ) );
	}
	sa_gp_require( ! array_diff( array_keys( $data ), $allowed ), 'فیلد ناشناخته: ' . implode( ', ', array_diff( array_keys( $data ), $allowed ) ) );
	foreach ( $data as $key => $value ) {
		$group = in_array( $key, array( 'meta', 'seo', 'sources', 'faq', 'terms', 'filter' ), true );
		sa_gp_require( $group ? is_array( $value ) : ( 'featured_media' === $key ? is_int( $value ) : is_string( $value ) ), 'نوع داده نادرست: ' . $key );
	}

	$type = $data['post_type'] ?? ( 'sa-county-article/1.0' === $schema ? 'city' : ( $is_ranking ? 'post' : '' ) );
	$slug = $data['slug'] ?? '';
	sa_gp_require( ( ( $is_ranking && 'post' === $type ) || in_array( $type, sa_agent_post_types(), true ) ) && post_type_exists( $type ) && '' !== $slug && ( $slug === sanitize_title( $slug ) || $slug === rawurldecode( sanitize_title( $slug ) ) ), 'نوع مطلب یا نامک مقصد نامعتبر است.' );
	$slug = sanitize_title( $slug );

	if ( $is_ranking ) {
		sa_gp_require( 'post' === $type, 'بستهٔ رتبه‌بندی فقط برای post مجاز است.' );
		sa_gp_require( ! empty( $data['id'] ) && preg_match( '/^RNK-\d{3}$/D', $data['id'] ), 'شناسهٔ RNK معتبر نیست.' );
		sa_gp_require( ! empty( $data['title'] ) && ! empty( $data['content_html'] ), 'عنوان یا متن مقالهٔ رتبه‌بندی خالی است.' );
		sa_gp_require( true === ( $data['filter']['passed'] ?? false ), 'گیت ۱۲ فیلتر مقالهٔ رتبه‌بندی تأیید نشده است.' );
		foreach ( array( $data['schema_type'] ?? '', $data['seo']['schema_type'] ?? '' ) as $st ) {
			sa_gp_require( '' === $st || ! preg_match( '/FAQPage|HowTo/i', $st ), 'اسکیمای منسوخ (FAQPage/HowTo) مجاز نیست.' );
		}
		if ( is_array( $ranking_report['filters'] ?? null ) ) {
			foreach ( $ranking_report['filters'] as $fname => $fval ) {
				$fstatus = is_array( $fval ) ? ( $fval['status'] ?? '' ) : (string) $fval;
				sa_gp_require( 'FAIL' !== strtoupper( $fstatus ), 'فیلتر شکست‌خورده: ' . $fname );
			}
		}
	}

	$found = get_posts( array( 'name' => $slug, 'post_type' => $type, 'post_status' => array( 'publish', 'draft', 'private', 'pending' ), 'numberposts' => 2 ) );
	if ( $is_ranking && 0 === count( $found ) ) {
		sa_gp_require( current_user_can( 'manage_options' ) && current_user_can( 'publish_posts' ), 'مجوز ساخت مقالهٔ جدید را ندارید.' );
		$post = null;
		$id = 0;
		$create = true;
		$create_status = ( $allow_publish && 'publish' === ( $data['status'] ?? 'draft' ) ) ? 'publish' : 'draft';
	} else {
		sa_gp_require( 1 === count( $found ) && $found[0]->post_name === $slug && $found[0]->post_type === $type, 'مقصد دقیق و یکتا پیدا نشد: ' . $type . '/' . $slug );
		$post = $found[0];
		$id = $post->ID;
		$create = false;
		$create_status = $post->post_status;
		sa_gp_require( current_user_can( 'manage_options' ) && current_user_can( 'edit_post', $id ) && ! wp_check_post_lock( $id ), 'دسترسی ندارید یا مقاله در حال ویرایش است.' );
	}

	sa_gp_require( ! isset( $data['filter'] ) || true === ( $data['filter']['passed'] ?? false ), 'فیلتر بسته تأیید نشده است.' );
	$meta = sa_gp_article_meta( $data, $type, $id, $is_ranking );

	if ( 'sa-trip-draft/1' === $schema ) {
		sa_gp_require( $post && 'attraction' === $type && 'draft' === $post->post_status && 'original' !== get_post_meta( $id, '_sa_visit_layout', true ), 'نبض سفر فقط برای پیش‌نویس تازهٔ دیدنی است.' );
		$parts = explode( '<!--sa-trip-summary-->', $data['content_html'] ?? '' );
		sa_gp_require( 2 === count( $parts ) && trim( $parts[0] ), 'متن مقاله ناقص است.' );
		$data['content_html'] = trim( $parts[0] ); // Older builds display the static summary instead.
		sa_gp_require( ! isset( $trip['alt'] ) || is_string( $trip['alt'] ), 'متن جایگزین تصویر معتبر نیست.' );
		$meta['_sa_trip_report'] = sa_gp_trip_json( $trip );
		$meta['_sa_visit_layout'] = 'compact';
	}
	if ( ! $create && ( isset( $meta['sa_city_id'] ) || isset( $meta['sa_province_id'] ) ) ) {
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
		if ( $create || $post->$field !== $value ) { $fields[ $field ] = $value; }
	}
	if ( 'sa-county-article/1.0' === $schema ) {
		sa_gp_require( 'city' === $type, 'بستهٔ شهرستان با مقصد سازگار نیست.' );
		$article = sa_county_zip_normalize( array_merge( array_intersect_key( $data, array_flip( array( 'name', 'title', 'slug', 'excerpt' ) ) ), array( 'meta' => $meta, 'content_html' => $fields['post_content'] ?? $post->post_content ) ) );
		$warnings = sa_county_zip_validate( $article );
		if ( 'hard' === sa_gate_mode() ) {
			sa_gp_require( ! $warnings, $slug . ': ' . implode( '؛ ', $warnings ) );
		}
	}
	if ( ! $create ) {
		foreach ( $meta as $key => $value ) {
			if ( get_post_meta( $id, $key, ! is_array( $value ) ) === $value ) { unset( $meta[ $key ] ); }
		}
	}
	$terms = array();
	foreach ( $data['terms'] ?? array() as $tax => $ids ) {
		sa_gp_require( is_array( $ids ) && is_object_in_taxonomy( $type, $tax ) && current_user_can( get_taxonomy( $tax )->cap->assign_terms ), 'رده‌بندی مجاز نیست.' );
		foreach ( $ids as $term ) {
			sa_gp_require( is_int( $term ) && $term > 0 && term_exists( $term, $tax ), 'شناسهٔ رده نامعتبر است.' );
		}
		$old = $create ? array() : wp_get_object_terms( $id, $tax, array( 'fields' => 'ids' ) );
		sa_gp_require( ! is_wp_error( $old ), 'خطای خواندن رده‌ها.' );
		if ( array_diff( $ids, $old ) || array_diff( $old, $ids ) ) { $terms[ $tax ] = $ids; }
	}
	$image = $data['featured_media'] ?? null;
	if ( null !== $image && ! $create ) {
		sa_gp_require( 0 === $image || ( $image > 0 && wp_attachment_is_image( $image ) && current_user_can( 'read_post', $image ) ), 'تصویر شاخص نامعتبر است.' );
		if ( (int) get_post_thumbnail_id( $id ) === $image ) { $image = null; }
	}
	$cover_ext = 'jpg';
	if ( null !== $cover ) {
		sa_gp_require( current_user_can( 'upload_files' ) && ( 'sa-trip-draft/1' === $schema || $is_ranking ), 'مجوز بارگذاری عکس لازم است.' );
		$info = sa_gp_check_image_bytes( $cover, $is_ranking );
		$cover_ext = $info['ext'];
		if ( ! $create ) {
			$thumb = get_post_thumbnail_id( $id );
			if ( $thumb && wp_get_attachment_image_src( $thumb, 'full' ) && hash( 'sha256', $cover ) === get_post_meta( $thumb, '_sa_cover_sha256', true ) ) {
				$cover = null;
			}
		}
	}
	if ( null !== $serp_thumb ) {
		sa_gp_require( current_user_can( 'upload_files' ) && $is_ranking, 'مجوز بارگذاری تامبنیل لازم است.' );
		sa_gp_check_image_bytes( $serp_thumb, true );
	}
	$alt = sanitize_text_field( $data['featured_image_alt'] ?? $data['seo']['alt'] ?? $trip['alt'] ?? $fields['post_title'] ?? ( $post ? $post->post_title : '' ) );
	$serp_alt = sanitize_text_field( $data['serp_thumb_alt'] ?? $data['seo']['serp_alt'] ?? $alt );
	$category_slug = sanitize_title( (string) ( $data['category_slug'] ?? '' ) );
	$category_label = sanitize_text_field( (string) ( $data['category_label'] ?? $data['cluster'] ?? '' ) );
	// v2.55.28: RNK packages built before model 1.6 carry a transitional
	// category_slug (population-family, economy-jobs, …). The planned topic
	// for an RNK slug is «۱۰۰ رنکینگ» — the plan wins over the stale package
	// field, in both the create and the update path. (sa_topics_file_article
	// also re-files on save; this keeps the importer's own assignment right.)
	if ( $is_ranking && function_exists( 'sa_topic_planned_for' ) && '100-rankings' === sa_topic_planned_for( $slug ) ) {
		$category_slug = '100-rankings';
		$category_label = '۱۰۰ رنکینگ';
	}
	$plan_key = $create ? ( 'new:' . $slug ) : (string) $id;
	return compact( 'post', 'fields', 'meta', 'terms', 'image', 'warnings', 'cover', 'cover_ext', 'serp_thumb', 'alt', 'serp_alt', 'create', 'create_status', 'type', 'slug', 'is_ranking', 'category_slug', 'category_label', 'plan_key' ) + array( 'ranking_id' => $data['id'] ?? '' );
}

function sa_gp_apply( $plan ) {
	if ( ! empty( $plan['create'] ) ) {
		sa_gp_require( current_user_can( 'manage_options' ) && current_user_can( 'publish_posts' ), 'مجوز ساخت مقاله را ندارید.' );
		$insert = array(
			'post_type'    => $plan['type'],
			'post_name'    => $plan['slug'],
			'post_status'  => $plan['create_status'],
			'post_title'   => $plan['fields']['post_title'],
			'post_content' => $plan['fields']['post_content'],
			'post_excerpt' => $plan['fields']['post_excerpt'] ?? '',
			'post_author'  => get_current_user_id(),
		);
		$id = wp_insert_post( wp_slash( $insert ), true );
		sa_gp_require( ! is_wp_error( $id ) && $id > 0, 'ساخت مقالهٔ جدید ناموفق بود.' );
		$created_cover = 0;
		$created_serp  = 0;
		try {
			$content = (string) $plan['fields']['post_content'];
			if ( null !== $plan['cover'] ) {
				$created_cover = sa_gp_sideload_image( $plan['cover'], $plan['slug'] . '.' . $plan['cover_ext'], $id, $plan['fields']['post_title'], $plan['alt'] );
				set_post_thumbnail( $id, $created_cover );
				sa_gp_require( (int) get_post_thumbnail_id( $id ) === $created_cover, 'تصویر شاخص ثبت نشد.' );
				$cover_url = wp_get_attachment_image_url( $created_cover, 'full' );
				if ( $cover_url ) {
					$content = str_replace( '{{INFOGRAPHIC_URL}}', esc_url( $cover_url ), $content );
				}
			}
			if ( null !== $plan['serp_thumb'] ) {
				$created_serp = sa_gp_sideload_image( $plan['serp_thumb'], $plan['slug'] . '-serp.webp', $id, $plan['fields']['post_title'] . ' — تصویر جست‌وجو', $plan['serp_alt'] );
				$serp_url = wp_get_attachment_image_url( $created_serp, 'full' );
				if ( $serp_url ) {
					$content = str_replace( '{{SERP_THUMB_URL}}', esc_url( $serp_url ), $content );
				}
			}
			if ( $content !== (string) $plan['fields']['post_content'] ) {
				wp_update_post( wp_slash( array( 'ID' => $id, 'post_content' => $content ) ), true );
			}
			foreach ( $plan['meta'] as $key => $value ) {
				update_post_meta( $id, $key, wp_slash( $value ) );
			}
			if ( $plan['is_ranking'] && '' !== $plan['category_slug'] ) {
				$cat_id = sa_gp_ranking_category_id( $plan['category_slug'], $plan['category_label'] );
				if ( $cat_id > 0 ) {
					$keep = array_diff( array_map( 'intval', wp_get_post_categories( $id ) ), array( (int) get_option( 'default_category' ) ) );
					wp_set_post_categories( $id, array_unique( array_merge( $keep, array( $cat_id ) ) ) );
				}
			}
			foreach ( $plan['terms'] as $tax => $ids ) {
				wp_set_object_terms( $id, $ids, $tax );
			}
		} catch ( Throwable $error ) {
			if ( $created_cover ) { wp_delete_attachment( $created_cover, true ); }
			if ( $created_serp ) { wp_delete_attachment( $created_serp, true ); }
			wp_delete_post( $id, true );
			throw $error;
		}
		clean_post_cache( $id );
		sa_health_flush();
		return $id;
	}

	$post = $plan['post'];
	$id = $post->ID;
	sa_gp_require( current_user_can( 'manage_options' ) && current_user_can( 'edit_post', $id ) && ! wp_check_post_lock( $id ) && get_post_status( $id ) === $post->post_status && get_post( $id )->post_modified_gmt === $post->post_modified_gmt, 'مقصد تغییر کرده یا در حال ویرایش است.' );
	if ( ! $plan['fields'] && ! $plan['meta'] && ! $plan['terms'] && null === $plan['image'] && null === $plan['cover'] && null === $plan['serp_thumb'] ) { return 0; }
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
	$created_serp = 0;
	try {
		if ( null !== $plan['cover'] ) {
			$created = $plan['image'] = sa_gp_sideload_image( $plan['cover'], $post->post_name . '.' . $plan['cover_ext'], $id, $plan['fields']['post_title'] ?? $post->post_title, $plan['alt'] );
			$cover_url = wp_get_attachment_image_url( $created, 'full' );
			if ( $cover_url && isset( $plan['fields']['post_content'] ) ) {
				$plan['fields']['post_content'] = str_replace( '{{INFOGRAPHIC_URL}}', esc_url( $cover_url ), $plan['fields']['post_content'] );
			}
		}
		if ( null !== $plan['serp_thumb'] ) {
			$created_serp = sa_gp_sideload_image( $plan['serp_thumb'], $post->post_name . '-serp.webp', $id, ( $plan['fields']['post_title'] ?? $post->post_title ) . ' — تصویر جست‌وجو', $plan['serp_alt'] );
			$serp_url = wp_get_attachment_image_url( $created_serp, 'full' );
			if ( $serp_url && isset( $plan['fields']['post_content'] ) ) {
				$plan['fields']['post_content'] = str_replace( '{{SERP_THUMB_URL}}', esc_url( $serp_url ), $plan['fields']['post_content'] );
			}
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
		if ( $plan['is_ranking'] && '' !== $plan['category_slug'] ) {
			$cat_id = sa_gp_ranking_category_id( $plan['category_slug'], $plan['category_label'] );
			if ( $cat_id > 0 ) {
				$keep = array_diff( array_map( 'intval', wp_get_post_categories( $id ) ), array( (int) get_option( 'default_category' ) ) );
				wp_set_post_categories( $id, array_unique( array_merge( $keep, array( $cat_id ) ) ) );
			}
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
		if ( $created_serp ) { wp_delete_attachment( $created_serp, true ); }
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
	<div class="wrap" dir="rtl"><h1>ورود و به‌روزرسانی مقاله با ZIP</h1>
	<p>پشتیبانی دوگانه: (۱) به‌روزرسانی مقاله‌های موجود با نوع و نامک دقیق؛ (۲) ساخت و درون‌ریزی مقاله‌های رتبه‌بندی <bdi>sa-ranking-article/1</bdi> همراه با تصویر شاخص <bdi>cover.webp</bdi>، تامبنیل <bdi>serp_thumb.webp</bdi>، دسته‌بندی خودکار، اسکیمای <bdi>Article + BreadcrumbList</bdi> (بدون <bdi>FAQPage</bdi>) و گزارش ۱۲ فیلتر.</p>
	<p>ابتدا بررسی کنید. برای ثبت، همان بسته را دوباره انتخاب کنید. حداکثر ۳۰ مقاله در هر بارگذاری؛ به‌روزرسانی‌ها پشتیبان مستقل دارند.</p>
	<form method="post" enctype="multipart/form-data">
		<?php wp_nonce_field( 'sa_gp_zip' ); ?>
		<input type="file" name="packages[]" accept=".zip" multiple required>
		<p><label><input type="checkbox" name="allow_publish" value="1"> اجازهٔ انتشار مستقیم مقاله‌های رتبه‌بندی تازه (در صورت انتخاب نشدن، به‌صورت پیش‌نویس ساخته می‌شوند)</label></p>
		<p><button class="button button-primary" name="mode" value="preview">بررسی بدون تغییر</button>
		<button class="button" name="mode" value="apply">ثبت / درون‌ریزی روی سایت</button></p>
	</form>
	<?php
	if ( 'POST' === $_SERVER['REQUEST_METHOD'] ) {
		check_admin_referer( 'sa_gp_zip' );
		$allow_publish = ! empty( $_POST['allow_publish'] );
		try {
			$budget = 16777216;
			$plans = array();
			$files = $_FILES['packages'] ?? array();
			sa_gp_require( ! empty( $files['tmp_name'] ) && is_array( $files['tmp_name'] ), 'فایل دریافت نشد.' );
			foreach ( $files['tmp_name'] as $i => $path ) {
				sa_gp_require( UPLOAD_ERR_OK === $files['error'][ $i ] && is_string( $path ) && is_uploaded_file( $path ), 'بارگذاری ناقص بود.' );
				foreach ( sa_gp_read_zip( $path, $budget ) as $data ) {
					$plan = sa_gp_plan( $data, $allow_publish );
					$key = $plan['plan_key'];
					sa_gp_require( ! isset( $plans[ $key ] ) && count( $plans ) < 30, 'مقصد تکراری یا بیش از ۳۰ مقاله.' );
					$plans[ $key ] = $plan;
				}
			}
			foreach ( $plans as $plan ) {
				$keys = array_merge( array_keys( $plan['fields'] ), array_keys( $plan['meta'] ), array_keys( $plan['terms'] ) );
				if ( null !== $plan['cover'] ) { $keys[] = 'تصویر شاخص (' . $plan['cover_ext'] . ')'; }
				if ( null !== $plan['serp_thumb'] ) { $keys[] = 'تامبنیل serp_thumb.webp'; }
				if ( null !== $plan['image'] ) { $keys[] = 'featured_media'; }
				if ( ! empty( $plan['create'] ) ) {
					$label = ( $plan['ranking_id'] ? $plan['ranking_id'] . ' · ' : '' ) . 'post/' . $plan['slug'] . ' [جدید · ' . $plan['create_status'] . ']';
					printf( '<p><strong>%s</strong> · <bdi>%s</bdi></p>', esc_html( $label ), esc_html( implode( ', ', $keys ) ) );
					if ( 'apply' === ( $_POST['mode'] ?? '' ) ) {
						$new_id = sa_gp_apply( $plan );
						printf( '<p>ساخته شد · <a href="%s">ویرایش نوشته #%d</a> · وضعیت: <bdi>%s</bdi></p>', esc_url( get_edit_post_link( $new_id ) ), (int) $new_id, esc_html( get_post_status( $new_id ) ) );
					}
				} else {
					$id = $plan['post']->ID;
					printf( '<p><a href="%s">%s</a> · <bdi>%s</bdi></p>', esc_url( get_edit_post_link( $id ) ), esc_html( $plan['post']->post_type . '/' . $plan['post']->post_name ), esc_html( $keys ? implode( ', ', $keys ) : 'بدون تغییر' ) );
					if ( $plan['warnings'] ) {
						echo '<details><summary>یادآوری تحریریهٔ شهرستان (' . count( $plan['warnings'] ) . ')</summary>' . esc_html( implode( '؛ ', $plan['warnings'] ) ) . '</details>';
					}
					if ( 'apply' === ( $_POST['mode'] ?? '' ) && $keys ) {
						$backup = sa_gp_apply( $plan );
						echo '<p>ثبت شد · پشتیبان ' . (int) $backup . ' · <bdi>' . esc_html( get_post_modified_time( DATE_ATOM, false, $id ) ) . '</bdi></p>';
					}
				}
			}
		} catch ( Throwable $e ) {
			echo '<p role="alert">توقف: ' . esc_html( $e instanceof RuntimeException ? $e->getMessage() : 'خطای داخلی؛ گزارش خصوصی سرور را بررسی کنید.' ) . '</p>';
		}
	}
	echo '</div>';
}

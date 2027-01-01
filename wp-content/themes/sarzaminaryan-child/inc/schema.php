<?php
/**
 * JSON-LD structured data (Level 5 + reference 04): one @graph per page.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Organization node.
 *
 * @return array
 */
function sa_schema_organization() {
	$brand = function_exists( 'sa_brand_name' ) ? sa_brand_name() : get_bloginfo( 'name' );
	$node = array(
		'@type'         => 'Organization',
		'@id'           => home_url( '/#organization' ),
		'name'          => $brand,
		// v2.55.47 — نام‌های جایگزین فارسی/انگلیسی؛ گوگل از همین فهرست نامِ نمایشی را برمی‌دارد.
		'alternateName' => array( 'رتبه‌بندی شهرهای ایران', 'Sarzamin Aryan' ),
		'url'           => home_url( '/' ),
		'description'   => 'رتبه‌بندی، مقایسه و رقابت شهرها و استان‌های ایران در ۴۴ شاخص (۴۳ شاخص استانی و ۲۵ شاخص شهرستانی) — اصالت، بیکاری، تحصیلات، جمعیت و اقتصاد — در کنار دانشنامهٔ کامل استان‌ها، شهرستان‌ها و جاذبه‌های ایران.',
		'keywords'      => array(
			'رتبه‌بندی شهرهای ایران',
			'مقایسه شهرهای ایران',
			'رتبه‌بندی استان‌های ایران',
			'کدام شهر ایران بهتر است',
			'اصالت شهرها',
			'نرخ بیکاری استان‌ها',
			'تحصیلات استان‌ها',
			'جمعیت شهرستان‌ها',
			'شاخص ترکیبی سرزمین',
			'جاذبه‌های گردشگری ایران',
		),
	);
	if ( function_exists( 'sa_brand_logo' ) ) {
		$logo         = sa_brand_logo( 'dark', 1200 );
		$node['logo'] = array(
			'@type'  => 'ImageObject',
			'url'    => $logo['url'],
			'width'  => $logo['width'],
			'height' => $logo['height'],
		);
	}
	$same_as = array();
	foreach ( array( 'instagram', 'telegram', 'x', 'youtube', 'aparat', 'linkedin' ) as $net ) {
		$url = get_theme_mod( 'sa_social_' . $net, '' );
		if ( $url ) {
			$same_as[] = $url;
		}
	}
	if ( $same_as ) {
		$node['sameAs'] = $same_as;
	}
	$email = get_theme_mod( 'sa_contact_email', '' );
	if ( $email ) {
		$node['email'] = $email;
	}
	return $node;
}

/**
 * WebSite node (+ SearchAction on home).
 *
 * @return array
 */
function sa_schema_website() {
	$brand = function_exists( 'sa_brand_name' ) ? sa_brand_name() : get_bloginfo( 'name' );
	/*
	 * v2.55.47 (دستور مالک ۲۰۲۷-۰۱-۰۱) — «نام سایت» گوگل.
	 *
	 * شاهد زندهٔ ۲۰۲۷-۰۱-۰۱: در نتایج، بالای نشانی، «sarzaminaryan.ir» نشان داده می‌شد،
	 * نه برند فارسی. مستند گوگل (Site names, updated 2025-12-10) می‌گوید منبع اصلی
	 * `WebSite` در صفحهٔ نخست است و `alternateName` جایگزین‌ها را به سامانه می‌دهد؛
	 * دامنهٔ کامل کوچک‌نویس هم باید آخرین جایگزین باشد.
	 * ترتیب: برند فارسی ← معرفی کوتاه مالک («رتبه‌بندی شهرهای ایران») ← نام لاتین ← دامنه.
	 */
	$node = array(
		'@type'         => 'WebSite',
		'@id'           => home_url( '/#website' ),
		'url'           => home_url( '/' ),
		'name'          => $brand,
		'alternateName' => array(
			'رتبه‌بندی شهرهای ایران',
			'Sarzamin Aryan',
			'sarzaminaryan.ir',
		),
		'description'   => function_exists( 'sa_site_identity_description' ) ? sa_site_identity_description() : '',
		'inLanguage'    => 'fa-IR',
		'publisher'     => array( '@id' => home_url( '/#organization' ) ),
	);
	if ( is_front_page() ) {
		$node['potentialAction'] = array(
			'@type'       => 'SearchAction',
			'target'      => array(
				'@type'       => 'EntryPoint',
				'urlTemplate' => home_url( '/?s={search_term_string}' ),
			),
			'query-input' => 'required name=search_term_string',
		);
	}
	return $node;
}

/**
 * Image object for a post.
 *
 * @param int $post_id Post ID.
 * @return array|null
 */
function sa_schema_image( $post_id ) {
	$sa_thumb_id = has_post_thumbnail( $post_id ) ? (int) get_post_thumbnail_id( $post_id ) : 0;
	// v2.15.0: تصویرِ بی‌فایل در داده ساخت‌یافته اعلام نمی‌شود.
	$sa_thumb_ok = $sa_thumb_id && ( ! function_exists( 'sa_media_attachment_missing' ) || ! sa_media_attachment_missing( $sa_thumb_id ) );
	$img         = $sa_thumb_ok ? wp_get_attachment_image_src( $sa_thumb_id, function_exists( 'sa_cover_image_size' ) ? sa_cover_image_size( $post_id ) : 'sa-hero' ) : false;
	if ( ! $img ) {
		// v2.55.7: اگر تصویر شاخص واقعی موجود نبود، کارت یکتای ۱۲۰۰×۶۳۰ را به‌عنوان ImageObject اعلام کن.
		if ( function_exists( 'sa_og_card_url' ) ) {
			$sa_card = (string) sa_og_card_url( $post_id );
			if ( '' !== $sa_card ) {
				return array(
					'@type'  => 'ImageObject',
					'url'    => $sa_card,
					'width'  => 1200,
					'height' => 630,
				);
			}
		}
		return null;
	}
	$cover = array(
		'@type'  => 'ImageObject',
		'url'    => $img[0],
		'width'  => $img[1],
		'height' => $img[2],
	);
	/*
	 * فاز ۷ (2.47.7) — راهنمای گوگل برای Article: تصویر در سه نسبت ۱۶:۹، ۴:۳ و ۱:۱ با پهنای ≥ ۱۲۰۰px
	 * ترجیح دارد. اندازه‌های ثبت‌شدهٔ قالب (sa-attraction-id ۴:۳، sa-square ۱:۱) فقط وقتی اضافه
	 * می‌شوند که واقعاً ساخته شده و با کاور فرق داشته باشند؛ وگرنه همان یک ImageObject می‌ماند.
	 */
	$images = array( $cover );
	foreach ( array( 'sa-attraction-id', 'sa-square' ) as $sa_size ) {
		$alt = wp_get_attachment_image_src( $sa_thumb_id, $sa_size );
		if ( $alt && ! empty( $alt[3] ) && $alt[0] !== $img[0] ) {
			$images[] = array(
				'@type'  => 'ImageObject',
				'url'    => $alt[0],
				'width'  => $alt[1],
				'height' => $alt[2],
			);
		}
	}
	return count( $images ) > 1 ? $images : $cover;
}

/**
 * Geo node.
 *
 * @param int $post_id Post ID.
 * @return array|null
 */
function sa_schema_geo( $post_id ) {
	$c = sa_get_coords( $post_id );
	if ( ! $c ) {
		return null;
	}
	return array(
		'@type'     => 'GeoCoordinates',
		'latitude'  => $c[0],
		'longitude' => $c[1],
	);
}

/**
 * Minimal reference node for a related post.
 *
 * @param WP_Post $post  Post.
 * @param string  $type  Schema type.
 * @return array
 */
function sa_schema_ref( $post, $type ) {
	return array(
		'@type' => $type,
		'@id'   => get_permalink( $post ) . '#place',
		'name'  => get_the_title( $post ),
		'url'   => get_permalink( $post ),
	);
}

/**
 * Main node for an entity.
 *
 * @param WP_Post $post Post.
 * @return array
 */
function sa_schema_entity( $post ) {
	$id   = $post->ID;
	$type = $post->post_type;
	$node = array(
		'@id'         => get_permalink( $id ) . '#place',
		'name'        => get_the_title( $id ),
		'url'         => get_permalink( $id ),
		'description' => wp_strip_all_tags( sa_summary( $id, 50 ) ),
	);
	$img = sa_schema_image( $id );
	if ( $img ) {
		$node['image']        = $img;
		$node['thumbnailUrl'] = isset( $img['url'] ) ? $img['url'] : $img[0]['url'];
	}
	$geo = sa_schema_geo( $id );
	if ( $geo ) {
		$node['geo'] = $geo;
	}
	$city     = sa_get_parent( $id, 'city' );
	$province = sa_get_parent( $id, 'province' );

	switch ( $type ) {
		case 'province':
			$node['@type']            = array( 'AdministrativeArea', 'TouristDestination' );
			$node['containedInPlace'] = array( '@type' => 'Country', 'name' => 'ایران', 'sameAs' => 'https://www.wikidata.org/wiki/Q794' );
			$node['dateModified']     = get_the_modified_date( 'c', $id );
			$cities = array_slice( sa_get_children( $id, 'city' ), 0, 20 );
			if ( $cities ) {
				$node['containsPlace'] = array_map( function ( $c ) { return sa_schema_ref( $c, 'AdministrativeArea' ); }, $cities );
			}
			$attractions = array_slice( sa_get_children( $id, 'attraction' ), 0, 20 );
			if ( $attractions ) {
				$node['includesAttraction'] = array_map( function ( $a ) { return sa_schema_ref( $a, 'TouristAttraction' ); }, $attractions );
			}
			break;

		case 'city':
			// `city` is the locked technical CPT for county pages, not a municipal city.
			$node['@type'] = array( 'AdministrativeArea', 'TouristDestination' );
			if ( $province ) {
				$node['containedInPlace'] = sa_schema_ref( $province, 'AdministrativeArea' );
			}
			$attractions = array_slice( sa_get_children( $id, 'attraction' ), 0, 20 );
			if ( $attractions ) {
				$node['includesAttraction'] = array_map( function ( $a ) { return sa_schema_ref( $a, 'TouristAttraction' ); }, $attractions );
			}
			$map = get_post_meta( $id, 'sa_google_map_url', true );
			if ( $map ) {
				$node['hasMap'] = $map;
			} elseif ( $geo && isset( $geo['latitude'], $geo['longitude'] ) ) {
				$node['hasMap'] = sprintf( 'https://www.openstreetmap.org/?mlat=%s&mlon=%s#map=12/%s/%s', $geo['latitude'], $geo['longitude'], $geo['latitude'], $geo['longitude'] );
			}
			// v2.22.59 — محتوای «از تجربهٔ مسافرها» از دادهٔ همراه قالب می‌آید و
			// تاریخ ویرایش نوشته را عوض نمی‌کند؛ اگر دادهٔ این شهر تازه‌تر از
			// آخرین ویرایش نوشته بود، همان تاریخ واقعیِ به‌روزرسانی محتوا
			// به‌عنوان dateModified ثبت می‌شود (تاریخ نوشته دست‌کاری نمی‌شود).
			$node['dateModified'] = get_the_modified_date( 'c', $id );
			if ( function_exists( 'sa_county_profile_data' ) ) {
				$sa_profile_for_schema = sa_county_profile_data( $id );
				$sa_fresh = isset( $sa_profile_for_schema['insight_updated_at'] ) ? (string) $sa_profile_for_schema['insight_updated_at'] : '';
				if ( '' !== $sa_fresh && preg_match( '/^\d{4}-\d{2}-\d{2}$/', $sa_fresh )
					&& $sa_fresh > get_the_modified_date( 'Y-m-d', $id ) ) {
					$node['dateModified'] = $sa_fresh . 'T12:00:00+00:00';
				}
			}
			break;

		case 'attraction':
			$node['@type'] = 'TouristAttraction';
			if ( $city ) {
				$node['containedInPlace'] = sa_schema_ref( $city, 'AdministrativeArea' );
			}
			$address = get_post_meta( $id, 'sa_address', true );
			if ( $address ) {
				$postal_address = array(
					'@type'          => 'PostalAddress',
					'streetAddress'  => $address,
					'addressCountry' => 'IR',
				);
				$locality = $city ? trim( (string) get_post_meta( $city->ID, 'sa_cty_center', true ) ) : '';
				if ( $locality ) {
					$postal_address['addressLocality'] = $locality;
				}
				if ( $province ) {
					$postal_address['addressRegion'] = sa_province_name_for_post( $province );
				}
				$node['address'] = $postal_address;
			}
			$hours = get_post_meta( $id, 'sa_opening_hours', true );
			if ( $hours ) {
				$node['openingHours'] = $hours;
			}
			$price = get_post_meta( $id, 'sa_ticket_price', true );
			if ( $price ) {
				if ( preg_match( '/رایگان|free/iu', $price ) ) {
					$node['isAccessibleForFree'] = true;
				} else {
					$node['isAccessibleForFree'] = false;
					$node['publicAccess']        = true;
				}
			}
			$types = wp_get_post_terms( $id, 'attraction_type', array( 'fields' => 'names' ) );
			if ( ! is_wp_error( $types ) && $types ) {
				$node['touristType'] = $types;
			}
			$official = get_post_meta( $id, 'sa_official_website', true ); // v1.1
			if ( $official ) {
				$node['sameAs'] = array( esc_url_raw( $official ) );
			}
			break;

		case 'travel_route':
			$node['@type'] = 'TouristTrip';
			$stops         = array();
			foreach ( sa_get_related( $id, 'sa_city_ids' ) as $c ) {
				$stops[] = sa_schema_ref( $c, 'AdministrativeArea' );
			}
			foreach ( sa_get_related( $id, 'sa_attraction_ids' ) as $a ) {
				$stops[] = sa_schema_ref( $a, 'TouristAttraction' );
			}
			if ( $stops ) {
				$node['itinerary'] = array(
					'@type'           => 'ItemList',
					'numberOfItems'   => count( $stops ),
					'itemListElement' => array_map(
						function ( $s, $i ) {
							return array(
								'@type'    => 'ListItem',
								'position' => $i + 1,
								'item'     => $s,
							);
						},
						$stops,
						array_keys( $stops )
					),
				);
			}
			$durations = wp_get_post_terms( $id, 'travel_duration', array( 'fields' => 'names' ) );
			if ( ! is_wp_error( $durations ) && $durations ) {
				$node['touristType'] = $durations;
			}
			break;

		case 'local_food':
			$node['@type']         = 'Recipe';
			$node['recipeCuisine'] = 'Iranian';
			$ingredients           = sa_list( get_post_meta( $id, 'sa_main_ingredients', true ) );
			if ( $ingredients ) {
				$node['recipeIngredient'] = $ingredients;
			}
			$node['author'] = array( '@id' => home_url( '/#organization' ) );
			if ( $city ) {
				$node['spatialCoverage'] = sa_schema_ref( $city, 'AdministrativeArea' );
			}
			unset( $node['geo'] );
			break;

		case 'souvenir':
			$node['@type']           = 'Product';
			$node['countryOfOrigin'] = array( '@type' => 'Country', 'name' => 'IR' );
			$where                   = get_post_meta( $id, 'sa_purchase_location', true );
			if ( $where ) {
				$node['additionalProperty'] = array(
					'@type' => 'PropertyValue',
					'name'  => 'محل خرید',
					'value' => $where,
				);
			}
			unset( $node['geo'] );
			break;

		case 'accommodation':
			$node['@type'] = 'LodgingBusiness';
			if ( $city ) {
				$node['containedInPlace'] = sa_schema_ref( $city, 'AdministrativeArea' );
			}
			break;

		default:
			$node['@type'] = 'Place';
	}
	return $node;
}

/**
 * Article node for blog posts.
 *
 * @param WP_Post $post Post.
 * @return array
 */
function sa_schema_article( $post ) {
	$raw_title = wp_strip_all_tags( get_the_title( $post ) );
	$headline  = mb_strlen( $raw_title, 'UTF-8' ) > 110 ? mb_substr( $raw_title, 0, 107, 'UTF-8' ) . '…' : $raw_title;
	$node      = array(
		'@type'            => 'BlogPosting',
		'@id'              => get_permalink( $post ) . '#article',
		'headline'         => $headline,
		'url'              => get_permalink( $post ),
		'datePublished'    => get_the_date( 'c', $post ),
		'dateModified'     => get_the_modified_date( 'c', $post ),
		'inLanguage'       => 'fa-IR',
		'mainEntityOfPage' => get_permalink( $post ),
		'author'           => array(
			'@type' => 'Person',
			'name'  => get_the_author_meta( 'display_name', $post->post_author ),
			'url'   => get_author_posts_url( $post->post_author ),
		),
		'publisher'        => array( '@id' => home_url( '/#organization' ) ),
	);
	// v2.13.0 — editorial guides carry a team byline (sa_byline): the author is the
	// organisation, never an invented person, and the type is a plain Article.
	$byline = trim( (string) get_post_meta( $post->ID, 'sa_byline', true ) );
	if ( '' !== $byline ) {
		$node['@type']  = 'Article';
		$node['author'] = array(
			'@type' => 'Organization',
			'name'  => $byline,
			'url'   => home_url( '/' ),
		);
	}
	$ranking_id     = trim( (string) get_post_meta( $post->ID, 'sa_ranking_id', true ) );
	$ranking_source = trim( (string) get_post_meta( $post->ID, 'sa_ranking_source', true ) );
	if ( '' !== $ranking_id ) {
		$node['@type'] = 'Article';
		if ( '' !== $ranking_source ) {
			$node['about'] = array(
				'@type'       => 'Dataset',
				'name'        => $raw_title,
				'description' => 'داده‌های رتبه‌بندی بر پایهٔ ' . $ranking_source,
				'inLanguage'  => 'fa-IR',
				'creator'     => array( '@id' => home_url( '/#organization' ) ),
			);
		}
	}
	$img = sa_schema_image( $post->ID );
	if ( $img ) {
		$node['image']        = $img;
		$node['thumbnailUrl'] = isset( $img['url'] ) ? $img['url'] : $img[0]['url'];
	}
	$desc = sa_summary( $post, 40 );
	if ( $desc ) {
		$node['description'] = $desc;
	}
	// فاز ۷ (2.47.7): ویژگی‌های توصیه‌شدهٔ Article — wordCount، articleSection، دسترسی رایگان، ناشر با @id.
	$sa_words = str_word_count( wp_strip_all_tags( strip_shortcodes( (string) $post->post_content ) ) );
	if ( $sa_words < 1 ) {
		$sa_words = count( preg_split( '/\s+/u', trim( wp_strip_all_tags( strip_shortcodes( (string) $post->post_content ) ) ), -1, PREG_SPLIT_NO_EMPTY ) );
	}
	if ( $sa_words > 0 ) {
		$node['wordCount'] = (int) $sa_words;
	}
	$node['isAccessibleForFree'] = true;
	$sa_terms = get_the_terms( $post, 'category' ); // راهنماها هم روی همان دسته‌های post نشسته‌اند (guide-cpt.php).
	if ( is_array( $sa_terms ) && ! empty( $sa_terms ) ) {
		$node['articleSection'] = $sa_terms[0]->name;
	}
	$node['isPartOf'] = array( '@id' => home_url( '/#website' ) );
	return $node;
}

/**
 * FAQPage node — only valid answers (Phase 7 §1+§2: filtered, 1:1 with rendered).
 *
 * @param int $post_id Post ID.
 * @return array|null
 */
function sa_schema_faq( $post_id ) {
	$faq = function_exists( 'sa_get_valid_faq' ) ? sa_get_valid_faq( (int) $post_id ) : array();
	if ( ! $faq ) {
		return null;
	}
	$entities = array();
	foreach ( $faq as $row ) {
		$q = isset( $row['q'] ) ? trim( (string) $row['q'] ) : '';
		$a = isset( $row['a'] ) ? trim( (string) $row['a'] ) : '';
		if ( '' === $q || '' === $a ) {
			continue;
		}
		$entities[] = array(
			'@type'          => 'Question',
			'name'           => $q,
			'acceptedAnswer' => array(
				'@type' => 'Answer',
				'text'  => wp_strip_all_tags( $a ),
			),
		);
	}
	if ( ! $entities ) {
		return null;
	}
	return array(
		'@type'      => 'FAQPage',
		'@id'        => get_permalink( (int) $post_id ) . '#faq',
		'mainEntity' => $entities,
	);
}

/**
 * BreadcrumbList node from the breadcrumb trail.
 *
 * @return array|null
 */
function sa_schema_breadcrumbs() {
	$items = function_exists( 'sa_get_breadcrumb_items' ) ? sa_get_breadcrumb_items() : array();
	if ( count( $items ) < 2 ) {
		return null;
	}
	$list = array();
	foreach ( $items as $i => $item ) {
		$entry = array(
			'@type'    => 'ListItem',
			'position' => $i + 1,
			'name'     => $item['name'],
		);
		if ( ! empty( $item['url'] ) ) {
			$entry['item'] = $item['url'];
		}
		$list[] = $entry;
	}
	return array(
		'@type'           => 'BreadcrumbList',
		'itemListElement' => $list,
	);
}

/**
 * Build and print the graph.
 *
 * With an SEO plugin active (Rank Math, Yoast, AIOSEO, SEOPress, TSF) the plugin owns the
 * site-level nodes — Organization, WebSite, WebPage/Article, BreadcrumbList — so the theme
 * prints only what no plugin can build from its meta boxes: the entity node
 * (AdministrativeArea/TouristDestination/…). Visible FAQ content remains in the page;
 * the theme intentionally emits no FAQPage JSON-LD. Node @ids follow the same
 * `home_url( '/#organization' )` convention as the plugins, so references resolve.
 * `add_filter( 'sa_schema_with_plugin', '__return_false' )` switches the theme graph off
 * completely when a plugin is active (v1.0.1 behaviour).
 */
function sa_schema_output() {
	if ( is_admin() || is_feed() || is_404() ) {
		return;
	}
	$plugin = sa_seo_plugin_active();
	if ( $plugin && ! apply_filters( 'sa_schema_with_plugin', true ) ) {
		return;
	}
	$graph = array();
	if ( ! $plugin ) {
		$graph[] = sa_schema_organization();
		$graph[] = sa_schema_website();
		$bc      = sa_schema_breadcrumbs();
		if ( $bc ) {
			$graph[] = $bc;
		}
	} else {
		// Phase 7 §4: BreadcrumbList must exist for county/province and ranking articles even when SEO plugin owns site nodes
		if ( is_singular( 'city' ) || is_singular( 'province' ) || ( is_singular( 'post' ) && '' !== trim( (string) get_post_meta( get_queried_object_id(), 'sa_ranking_id', true ) ) ) ) {
			$bc = sa_schema_breadcrumbs();
			if ( $bc ) {
				$graph[] = $bc;
			}
		}
	}

	if ( is_singular() ) {
		$post = get_queried_object();
		if ( sa_is_entity( $post ) ) {
			$entity_node = sa_schema_entity( $post );
			if ( ! $plugin ) {
				// v2.55.7: گرهٔ WebPage پیونددار با primaryImageOfPage و thumbnailUrl برای سیگنال صریح تامبنیل در گوگل.
				$page_title   = function_exists( 'sa_seo_title' ) ? wp_strip_all_tags( (string) sa_seo_title() ) : '';
				$webpage_node = array(
					'@type'         => 'WebPage',
					'@id'           => get_permalink( $post ) . '#webpage',
					'url'           => get_permalink( $post ),
					'name'          => '' !== $page_title ? $page_title : get_the_title( $post ),
					'description'   => isset( $entity_node['description'] ) ? $entity_node['description'] : '',
					'inLanguage'    => 'fa-IR',
					'isPartOf'      => array( '@id' => home_url( '/#website' ) ),
					'about'         => array( '@id' => $entity_node['@id'] ),
					'mainEntity'    => array( '@id' => $entity_node['@id'] ),
					'datePublished' => get_the_date( 'c', $post ),
					'dateModified'  => isset( $entity_node['dateModified'] ) ? $entity_node['dateModified'] : get_the_modified_date( 'c', $post ),
				);
				if ( isset( $entity_node['image'] ) ) {
					$primary_img                        = isset( $entity_node['image']['@type'] ) ? $entity_node['image'] : $entity_node['image'][0];
					$webpage_node['primaryImageOfPage'] = $primary_img;
					$webpage_node['thumbnailUrl']       = $primary_img['url'];
				}
				$graph[] = $webpage_node;
			}
			$graph[] = $entity_node;
			// Phase 7 §2: FAQPage exactly matches rendered FAQ (filtered via sa_get_valid_faq), even with plugin
			$faq_node = sa_schema_faq( $post->ID );
			if ( $faq_node ) {
				$graph[] = $faq_node;
			}
		} elseif ( ! $plugin && ( 'post' === $post->post_type || ( function_exists( 'sa_is_guide_type' ) && sa_is_guide_type( $post->post_type ) ) ) ) {
			$graph[] = sa_schema_article( $post );
		} elseif ( ! $plugin ) {
			// v2.55.5 + v2.55.13: sports hub, rankings hub (+ 9 child pages)
			// and /iran-map/ interactive atlas each emit rich JSON-LD nodes;
			// every other page keeps the generic WebPage below.
			$sports_node   = function_exists( 'sa_sports_schema_node' ) ? sa_sports_schema_node( $post ) : null;
			$rankings_node = ( ! $sports_node && function_exists( 'sa_rankings_schema_node' ) ) ? sa_rankings_schema_node( $post ) : null;
			$is_dash_page  = ! $sports_node && ! $rankings_node && function_exists( 'sa_is_dashboard_request' ) && sa_is_dashboard_request();
			if ( $sports_node ) {
				$graph[] = $sports_node;
			} elseif ( $rankings_node ) {
				$graph[] = $rankings_node;
			} elseif ( $is_dash_page ) {
				$dash_url = get_permalink( $post );
				$graph[]  = array(
					'@type'               => 'WebApplication',
					'@id'                 => $dash_url . '#webpage',
					'url'                 => $dash_url,
					'name'                => 'داشبورد جامع گردشگری و نقشه تعاملی ایران',
					'description'         => 'اطلس و نقشهٔ تعاملی ۳۱ استان و ۴۸۳ شهرستان ایران همراه با ۶ نمودار تحلیلی جمعیت، مساحت، تراکم و مرزها.',
					'applicationCategory' => 'TravelApplication',
					'operatingSystem'     => 'Web',
					'inLanguage'          => 'fa-IR',
					'isPartOf'            => array( '@id' => home_url( '/#website' ) ),
					'about'               => array(
						'@type'       => 'Dataset',
						'name'        => 'اطلس آماری ۳۱ استان و ۴۸۳ شهرستان ایران',
						'inLanguage'  => 'fa-IR',
						'creator'     => array( '@id' => home_url( '/#organization' ) ),
					),
				);
			} else {
			$graph[] = array(
				'@type'       => 'WebPage',
				'@id'         => get_permalink( $post ) . '#webpage',
				'url'         => get_permalink( $post ),
				'name'        => get_the_title( $post ),
				'description' => sa_summary( $post, 30 ),
				'inLanguage'  => 'fa-IR',
				'isPartOf'    => array( '@id' => home_url( '/#website' ) ),
			);
			}
		}
	} elseif ( ! $plugin && is_front_page() ) {
		$home_node = array(
			'@type'       => 'CollectionPage',
			'@id'         => home_url( '/#webpage' ),
			'url'         => home_url( '/' ),
			'name'        => wp_strip_all_tags( sa_seo_title() ),
			'description' => 'دانشنامهٔ سفر و شناخت ایران زمین: راهنمای ۳۱ استان، ۴۸۳ شهرستان، دیدنی‌های شاخص و ۶۷ راهنمای کمپینگ و سفر جاده‌ای.',
			'inLanguage'  => 'fa-IR',
			'isPartOf'    => array( '@id' => home_url( '/#website' ) ),
			'about'       => array( '@id' => home_url( '/#organization' ) ),
			'hasPart'     => array(
				array(
					'@type' => 'CollectionPage',
					'name'  => 'استان‌های ایران',
					'url'   => function_exists( 'sa_archive_url' ) ? sa_archive_url( 'province' ) : home_url( '/province/' ),
				),
				array(
					'@type' => 'CollectionPage',
					'name'  => 'فهرست شهرستان‌های ایران',
					'url'   => function_exists( 'sa_archive_url' ) ? sa_archive_url( 'city' ) : home_url( '/city/' ),
				),
				array(
					'@type' => 'CollectionPage',
					'name'  => 'گنجینه دیدنی‌های ایران',
					'url'   => function_exists( 'sa_archive_url' ) ? sa_archive_url( 'attraction' ) : home_url( '/attraction/' ),
				),
				array(
					'@type' => 'CollectionPage',
					'name'  => 'آموزش و راهنمای سفر',
					'url'   => function_exists( 'sa_2026_guide_url' ) ? sa_2026_guide_url() : home_url( '/travel-guide/' ),
				),
			),
		);
		if ( function_exists( 'sa_dashboard_page_url' ) ) {
			$dash_url = sa_dashboard_page_url();
			if ( '' !== $dash_url ) {
				$home_node['hasPart'][] = array(
					'@type' => 'WebApplication',
					'name'  => 'داشبورد جامع گردشگری و نقشه تعاملی ایران',
					'url'   => $dash_url,
					'applicationCategory' => 'TravelApplication',
					'operatingSystem'     => 'Web',
				);
			}
		}
		if ( function_exists( 'sa_tarin_ha_page_url' ) ) {
			$tarin_url = sa_tarin_ha_page_url();
			if ( '' !== $tarin_url ) {
				$home_node['hasPart'][] = array(
					'@type' => 'CollectionPage',
					'name'  => 'ترین‌های سرزمین آریان؛ شناسنامه چهره‌های نامدار ایران',
					'url'   => $tarin_url,
				);
			}
		}
		$graph[] = $home_node;
	} elseif ( ! $plugin && ( is_post_type_archive() || is_tax() || is_category() ) ) {
		$graph[] = array(
			'@type'      => 'CollectionPage',
			'url'        => sa_seo_canonical(),
			'name'       => wp_strip_all_tags( sa_seo_title() ),
			'inLanguage' => 'fa-IR',
			'isPartOf'   => array( '@id' => home_url( '/#website' ) ),
		);
	}

	$graph = apply_filters( 'sa_schema_graph', $graph );
	if ( ! $graph ) {
		return;
	}
	$data = array(
		'@context' => 'https://schema.org',
		'@graph'   => $graph,
	);
	echo '<script type="application/ld+json">' . wp_json_encode( $data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES ) . '</script>' . "\n";
}
add_action( 'wp_head', 'sa_schema_output', 30 );

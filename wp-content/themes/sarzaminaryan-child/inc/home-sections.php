<?php
/**
 * Front-page rails (v2.31.0) — «محبوب‌ترین گنجینه‌ها»، «مقالات اخیر»، «دیدن همه».
 *
 * سه قاعده‌ای که مالک خواسته و اینجا پیاده شده‌اند:
 *
 * 1) «محبوب‌ترین گنجینه‌های دیدنی ایران» — شش دیدنی (از v2.38.1؛ پیش‌تر پنج)،
 *    به‌جای «استان‌های شاخص».
 *    سایت هیچ ابزار آماری (بازدید/امتیاز/کلیک) ندارد و پروژه قانون «دادهٔ نساخته»
 *    دارد؛ پس «محبوب‌ترین» با ترتیب تحریریهٔ خودِ مخزن ساخته می‌شود، نه با عدد
 *    جعلی: فهرست `data/attractions.php` از پیش با فهرست ملیِ دیدنی‌ها مرتب شده و
 *    ردیف‌های دارای نشان (میراث جهانی یونسکو/ژئوپارک) اولویت دارند. نتیجه:
 *    یک رتبه‌بندی قابل‌توضیح و ثابت که با پاک‌کردن یک ردیف در همان فایل عوض می‌شود.
 *    فقط دیدنی‌هایی که واقعاً منتشر شده‌اند نمایش داده می‌شوند و اگر کافی نبودند،
 *    آرشیو دیدنی‌ها جای خالی را پر می‌کند (بدون دادهٔ ساختگی).
 *
 * 2) «مقالات اخیر» — ده مورد، فقط تیتر، بدون تصویر، زیر هم.
 *
 * 3) «دیدن همهٔ مقالات» — لینک آرشیو، با نشان دادنِ ترتیب: تازه‌ترین به‌روزرسانی
 *    اول می‌آید (همان `orderby => modified` که کوئری استفاده می‌کند).
 *
 * @package Sarzaminaryan_Child
 * @since   2.31.0
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * The editorial popularity order for the treasure rail.
 *
 * @return array<int,array{slug:string,name:string,badge:string}>
 */
function sa_home_popular_seed() {
	$file = SA_CHILD_DIR . 'data/attractions.php';
	if ( ! file_exists( $file ) ) {
		return array();
	}

	$data = include $file;
	if ( ! is_array( $data ) || empty( $data['items'] ) || ! is_array( $data['items'] ) ) {
		return array();
	}

	$rows = array();
	foreach ( $data['items'] as $item ) {
		if ( ! is_array( $item ) || empty( $item['name'] ) ) {
			continue;
		}
		$rows[] = array(
			'slug'    => isset( $item['slug'] ) ? (string) $item['slug'] : '',
			'aliases' => isset( $item['aliases'] ) && is_array( $item['aliases'] ) ? array_values( array_filter( array_map( 'strval', $item['aliases'] ) ) ) : array(),
			'name'    => (string) $item['name'],
			'county'  => isset( $item['county'] ) ? (string) $item['county'] : '',
			'badge'   => isset( $item['badge'] ) ? (string) $item['badge'] : '',
		);
	}

	return $rows;
}

/**
 * Six «most popular» treasures (owner order 2026-12-02; five until v2.38.0): the
 * first published attractions that appear in the editorial list, in that list's order.
 *
 * @param int $limit How many.
 * @return array<int,array{id:int,title:string,url:string,cover:string,badge:string,county:string}>
 */
function sa_home_popular_treasures( $limit = 6 ) {
	$limit = max( 1, (int) $limit );
	$seed  = sa_home_popular_seed();
	$out   = array();

	/* Resolve the editorial slugs (plus published WordPress post_name aliases) to
	   published posts in one query, then keep the list's own order. */
	if ( $seed ) {
		$slugs = array();
		foreach ( $seed as $row ) {
			if ( '' !== $row['slug'] ) {
				$slugs[] = $row['slug'];
			}
			if ( ! empty( $row['aliases'] ) ) {
				foreach ( $row['aliases'] as $alias ) {
					if ( '' !== $alias ) {
						$slugs[] = $alias;
					}
				}
			}
		}
		$slugs = array_values( array_unique( $slugs ) );
		$found = array();

		if ( $slugs ) {
			foreach ( (array) get_posts(
				array(
					'post_type'      => 'attraction',
					'post_status'    => 'publish',
					'post_name__in'  => $slugs,
					'posts_per_page' => count( $slugs ),
					'no_found_rows'  => true,
				)
			) as $post ) {
				$found[ $post->post_name ] = $post;
			}
		}

		$seen_ids = array();
		foreach ( $seed as $row ) {
			if ( count( $out ) >= $limit ) {
				break;
			}
			$candidates = array();
			if ( '' !== $row['slug'] ) {
				$candidates[] = $row['slug'];
			}
			if ( ! empty( $row['aliases'] ) ) {
				$candidates = array_merge( $candidates, $row['aliases'] );
			}
			$post = null;
			foreach ( $candidates as $cand ) {
				if ( isset( $found[ $cand ] ) ) {
					$post = $found[ $cand ];
					break;
				}
			}
			if ( ! $post || isset( $seen_ids[ (int) $post->ID ] ) ) {
				continue;
			}
			$seen_ids[ (int) $post->ID ] = true;

			$parent_city = function_exists( 'sa_get_parent' ) ? sa_get_parent( $post->ID, 'city' ) : null;
			$county_lbl  = ( $parent_city instanceof WP_Post ) ? get_the_title( $parent_city ) : '';
			if ( '' === $county_lbl && ! empty( $row['county'] ) ) {
				$county_lbl = 'شهرستان ' . $row['county'];
			}

			$out[] = array(
				'id'     => (int) $post->ID,
				'title'  => get_the_title( $post ),
				'url'    => (string) get_permalink( $post ),
				'cover'  => function_exists( 'sa_2026_cover' ) ? (string) sa_2026_cover( $post->ID, 'medium_large' ) : (string) get_the_post_thumbnail_url( $post->ID, 'medium_large' ),
				'badge'  => $row['badge'],
				'county' => $county_lbl,
			);
		}
	}

	/* Fill from the archive when the editorial list is thinner than the rail. */
	if ( count( $out ) < $limit ) {
		$used = wp_list_pluck( $out, 'id' );
		foreach ( (array) get_posts(
			array(
				'post_type'      => 'attraction',
				'post_status'    => 'publish',
				'posts_per_page' => $limit - count( $out ),
				'post__not_in'   => $used ? array_map( 'intval', $used ) : array(),
				'orderby'        => 'modified',
				'order'          => 'DESC',
				'no_found_rows'  => true,
			)
		) as $post ) {
			$out[] = array(
				'id'     => (int) $post->ID,
				'title'  => get_the_title( $post ),
				'url'    => (string) get_permalink( $post ),
				'cover'  => function_exists( 'sa_2026_cover' ) ? (string) sa_2026_cover( $post->ID, 'medium_large' ) : '',
				'badge'  => '',
				'county' => '',
			);
		}
	}

	return $out;
}

/**
 * Recent encyclopedia articles — title only, no image, newest update first.
 *
 * «مقالات» = نوشته‌های دانشنامه‌ای (attraction / city / province / guide / post),
 * به‌ترتیب آخرین به‌روزرسانی، همان ترتیبی که «دیدن همهٔ مقالات» نشان می‌دهد.
 *
 * @param int $limit How many (owner default: 10).
 * @return WP_Post[]
 */
function sa_home_recent_articles( $limit = 10 ) {
	$types = array( 'attraction', 'city', 'province', 'post' );
	if ( function_exists( 'sa_guide_types' ) ) {
		$types = array_merge( $types, (array) sa_guide_types() );
	}

	return (array) get_posts(
		array(
			'post_type'      => $types,
			'post_status'    => 'publish',
			'posts_per_page' => max( 1, (int) $limit ),
			'orderby'        => 'modified',
			'order'          => 'DESC',
			'no_found_rows'  => true,
		)
	);
}

/**
 * Jalali date of a post's last update, in Persian digits.
 *
 * @param WP_Post $post Post.
 * @return string
 */
function sa_home_updated_label( $post ) {
	if ( ! $post instanceof WP_Post ) {
		return '';
	}

	$timestamp = (int) get_post_modified_time( 'U', true, $post );
	if ( ! $timestamp ) {
		return '';
	}

	if ( function_exists( 'sa_jalali_date' ) ) {
		return (string) sa_jalali_date( 'j F Y', $timestamp );
	}

	return (string) get_the_modified_date( '', $post );
}

/**
 * Geographic regional explorer of Iran's 31 provinces (v2.45.0).
 *
 * Groups all 31 official provinces (`data/provinces.php`) into 5 intuitive
 * travel regions so the front page exposes a crawlable, scannable hub with
 * capital cities and county counts — without duplicating the top marquee.
 *
 * @return array<int,array{key:string,title:string,subtitle:string,items:array<int,array{slug:string,name:string,center:string,url:string,counties:int,published:bool}>}>
 */
function sa_home_province_regions() {
	$file = SA_CHILD_DIR . 'data/provinces.php';
	$raw  = file_exists( $file ) ? include $file : array();
	if ( ! is_array( $raw ) || ! $raw ) {
		return array();
	}

	$by_slug = array();
	foreach ( $raw as $row ) {
		if ( ! empty( $row['slug'] ) && ! empty( $row['name'] ) ) {
			$by_slug[ (string) $row['slug'] ] = array(
				'slug'   => (string) $row['slug'],
				'name'   => (string) $row['name'],
				'center' => isset( $row['center'] ) ? (string) $row['center'] : '',
			);
		}
	}

	$published_urls = array();
	foreach ( (array) get_posts(
		array(
			'post_type'              => 'province',
			'post_status'            => 'publish',
			'posts_per_page'         => 40,
			'no_found_rows'          => true,
			'update_post_meta_cache' => false,
			'update_post_term_cache' => false,
		)
	) as $post ) {
		if ( $post instanceof WP_Post && ! empty( $post->post_name ) ) {
			$published_urls[ (string) $post->post_name ] = (string) get_permalink( $post );
		}
	}

	$counties_map = function_exists( 'sa_counties_by_province' ) ? (array) sa_counties_by_province() : array();

	$groups = array(
		array(
			'key'      => 'north',
			'title'    => 'البرز، خزر و شمال',
			'subtitle' => 'رشته‌کوه البرز، جنگل‌های هیرکانی و پایتخت',
			'slugs'    => array( 'tehran', 'alborz', 'mazandaran', 'gilan', 'golestan', 'qazvin', 'semnan' ),
		),
		array(
			'key'      => 'northwest',
			'title'    => 'آذربایجان و شمال‌غرب',
			'subtitle' => 'کوهستان‌های سبلان و سهند، دریاچه ارومیه و بازارهای کهن',
			'slugs'    => array( 'east-azerbaijan', 'west-azerbaijan', 'ardabil', 'zanjan' ),
		),
		array(
			'key'      => 'zagros',
			'title'    => 'زاگرس و غرب ایران',
			'subtitle' => 'دره‌های بلوط، آبشارها، اورامانات و یادمان‌های باستانی',
			'slugs'    => array( 'kurdistan', 'kermanshah', 'hamadan', 'lorestan', 'ilam', 'chaharmahal-bakhtiari', 'kohgiluyeh-boyer-ahmad' ),
		),
		array(
			'key'      => 'central',
			'title'    => 'فلات مرکزی و کویر',
			'subtitle' => 'معماری خشتی، باغ‌های ایرانی، کاروانسراها و میراث جهانی',
			'slugs'    => array( 'isfahan', 'fars', 'yazd', 'kerman', 'qom', 'markazi' ),
		),
		array(
			'key'      => 'east-south',
			'title'    => 'خراسان، خلیج فارس و مکران',
			'subtitle' => 'خراسان بزرگ، سواحل نیلگون جنوب، جزایر و جلگهٔ خوزستان',
			'slugs'    => array( 'razavi-khorasan', 'north-khorasan', 'south-khorasan', 'khuzestan', 'bushehr', 'hormozgan', 'sistan-baluchestan' ),
		),
	);

	$out = array();
	foreach ( $groups as $group ) {
		$items = array();
		foreach ( $group['slugs'] as $slug ) {
			if ( ! isset( $by_slug[ $slug ] ) ) {
				continue;
			}
			$meta     = $by_slug[ $slug ];
			$counties = isset( $counties_map[ $slug ] ) && is_array( $counties_map[ $slug ] ) ? count( $counties_map[ $slug ] ) : 0;
			$url      = isset( $published_urls[ $slug ] ) ? $published_urls[ $slug ] : '';
			$items[]  = array(
				'slug'      => $slug,
				'name'      => $meta['name'],
				'center'    => $meta['center'],
				'url'       => $url,
				'counties'  => $counties,
				'published' => '' !== $url,
			);
		}
		if ( $items ) {
			$out[] = array(
				'key'      => $group['key'],
				'title'    => $group['title'],
				'subtitle' => $group['subtitle'],
				'items'    => $items,
			);
		}
	}

	return $out;
}

/**
 * Featured practical travel & camping guides for the front page (v2.45.0).
 *
 * Resolves published `guide` (or pre-migration guide `post`) entries and pairs
 * them with their bundled WebP cover in `assets/img/guides/<slug>.webp` when no
 * media-library thumbnail is set, so cards never fall back to a generic banner.
 *
 * @param int $limit Max guides to show (default 4).
 * @return array<int,array{id:int,title:string,url:string,cover:string,label:string,excerpt:string,minutes:int}>
 */
function sa_home_featured_guides( $limit = 4 ) {
	$limit      = max( 1, (int) $limit );
	$post_types = function_exists( 'sa_guide_has_guides' ) && sa_guide_has_guides() && function_exists( 'sa_guide_type' )
		? array( sa_guide_type() )
		: ( function_exists( 'sa_guide_types' ) ? (array) sa_guide_types() : array( 'guide' ) );

	$curated_slugs = array(
		'camping-essential-checklist',
		'how-to-choose-camping-tent',
		'first-aid-kit-checklist',
		'drinking-water-in-nature',
		'outdoor-clothing-guide',
		'sleeping-bag-guide',
		'how-to-start-campfire',
		'ankle-sprain-first-aid',
	);

	$found = array();
	foreach ( (array) get_posts(
		array(
			'post_type'      => $post_types,
			'post_status'    => 'publish',
			'post_name__in'  => $curated_slugs,
			'posts_per_page' => count( $curated_slugs ),
			'no_found_rows'  => true,
		)
	) as $post ) {
		if ( $post instanceof WP_Post ) {
			$found[ (string) $post->post_name ] = $post;
		}
	}

	$posts = array();
	foreach ( $curated_slugs as $slug ) {
		if ( count( $posts ) >= $limit ) {
			break;
		}
		if ( isset( $found[ $slug ] ) ) {
			$posts[] = $found[ $slug ];
		}
	}

	if ( count( $posts ) < $limit ) {
		$used = array();
		foreach ( $posts as $p ) {
			$used[] = (int) $p->ID;
		}
		$query_args = array(
			'post_type'      => $post_types,
			'post_status'    => 'publish',
			'posts_per_page' => $limit - count( $posts ),
			'post__not_in'   => $used,
			'orderby'        => 'modified',
			'order'          => 'DESC',
			'no_found_rows'  => true,
		);
		if ( in_array( 'post', $post_types, true ) && ( ! function_exists( 'sa_guide_has_guides' ) || ! sa_guide_has_guides() ) && function_exists( 'sa_guide_category_ids' ) ) {
			$cats = sa_guide_category_ids();
			if ( $cats ) {
				$query_args['category__in'] = $cats;
			}
		}
		foreach ( (array) get_posts( $query_args ) as $extra ) {
			if ( $extra instanceof WP_Post ) {
				$posts[] = $extra;
			}
		}
	}

	$out = array();
	foreach ( $posts as $post ) {
		$id    = (int) $post->ID;
		$slug  = (string) $post->post_name;
		$cover = function_exists( 'get_the_post_thumbnail_url' ) ? (string) get_the_post_thumbnail_url( $id, 'medium_large' ) : '';

		if ( '' === $cover && '' !== $slug && defined( 'SA_CHILD_DIR' ) && defined( 'SA_CHILD_URI' ) ) {
			$rel = 'assets/img/guides/' . $slug . '.webp';
			if ( is_readable( SA_CHILD_DIR . $rel ) ) {
				$cover = SA_CHILD_URI . $rel;
			}
		}
		if ( '' === $cover && function_exists( 'sa_2026_content_image' ) ) {
			$ci = sa_2026_content_image( $id );
			if ( ! empty( $ci['url'] ) ) {
				$cover = (string) $ci['url'];
			}
		}

		$out[] = array(
			'id'      => $id,
			'title'   => (string) get_the_title( $post ),
			'url'     => (string) get_permalink( $post ),
			'cover'   => $cover,
			'label'   => function_exists( 'sa_guide_post_label' ) ? (string) sa_guide_post_label( $id ) : 'آموزش سفر',
			'excerpt' => function_exists( 'sa_summary' ) ? (string) sa_summary( $post, 20 ) : '',
			'minutes' => function_exists( 'sa_guide_reading_time' ) ? (int) sa_guide_reading_time( $id ) : 0,
		);
	}

	return $out;
}

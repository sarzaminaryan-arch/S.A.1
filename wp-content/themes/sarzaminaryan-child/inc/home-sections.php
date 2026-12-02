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
			'slug'  => isset( $item['slug'] ) ? (string) $item['slug'] : '',
			'name'  => (string) $item['name'],
			'badge' => isset( $item['badge'] ) ? (string) $item['badge'] : '',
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

	/* Resolve the editorial slugs to published posts in one query, then keep the
	   list's own order (get_posts does not preserve post__in unless told to). */
	if ( $seed ) {
		$slugs = array_values( array_filter( wp_list_pluck( $seed, 'slug' ) ) );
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

		foreach ( $seed as $row ) {
			if ( count( $out ) >= $limit ) {
				break;
			}
			if ( '' === $row['slug'] || ! isset( $found[ $row['slug'] ] ) ) {
				continue;
			}
			$post = $found[ $row['slug'] ];
			$out[] = array(
				'id'     => (int) $post->ID,
				'title'  => get_the_title( $post ),
				'url'    => (string) get_permalink( $post ),
				'cover'  => function_exists( 'sa_2026_cover' ) ? (string) sa_2026_cover( $post->ID, 'medium_large' ) : (string) get_the_post_thumbnail_url( $post->ID, 'medium_large' ),
				'badge'  => $row['badge'],
				'county' => function_exists( 'sa_get_parent' ) && sa_get_parent( $post->ID, 'city' ) instanceof WP_Post
					? get_the_title( sa_get_parent( $post->ID, 'city' ) )
					: '',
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

<?php
/**
 * Theme setup: supports, menus, widget areas, search scope.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Text domain + supports.
 */
function sa_child_setup() {
	load_child_theme_textdomain( 'sarzaminaryan-child', SA_CHILD_DIR . 'languages' );

	add_theme_support( 'post-thumbnails', array_merge( array( 'post', 'page' ), sa_entity_types() ) );
	add_image_size( 'sa-hero', 1600, 700, array( 'center', 'top' ) ); // top-anchored: poster titles sit in the upper band (v1.0.3).
	add_image_size( 'sa-guide-cover', 1600, 900, false ); // v2.13.2 — آموزش‌ها: اینفوگرافیک ۱۶:۹ بدون برش (sa-hero برش ۱۶:۷ می‌زند).
	add_image_size( 'sa-square', 480, 480, true );
	add_image_size( 'sa-gallery-large', 1600, 1600, false );
	add_image_size( 'sa-gallery-card', 720, 450, true );
	add_image_size( 'sa-gallery-thumb', 360, 225, true );
	add_image_size( 'sa-attraction-id', 520, 390, true );
	add_image_size( 'sa-attraction-cover', 1200, 600, false ); // v2.18.16 — کارت «دیدنی‌ها» بدون برش (تصویر شاخص داخل مقاله).
	add_image_size( 'sa-county-cover', 1200, 800, false ); // v2.22.90 — کارت سایبری «شهرستان‌ها» ۱۲۰۰×۸۰۰ بدون برش.

	register_nav_menus(
		array(
			'primary'   => 'منوی اصلی',
			'footer'    => 'منوی پابرگ',
			'secondary' => 'منوی موجودیت‌ها (زیر هدر)',
		)
	);

	// WordPress custom-logo support is kept for compatibility. Front-end
	// brand output intentionally uses the bundled official logo from
	// sa_brand_logo() so header, footer, schema and site icon stay identical.
	add_theme_support(
		'custom-logo',
		array(
			'height'      => 400,
			'width'       => 960,
			'flex-height' => true,
			'flex-width'  => true,
		)
	);
}
add_action( 'after_setup_theme', 'sa_child_setup', 11 );

/**
 * Widget areas.
 */
function sa_child_widgets() {
	register_sidebar(
		array(
			'name'          => 'کنار صفحه‌ی موجودیت‌ها',
			'id'            => 'sidebar-entity',
			'description'   => 'زیر جعبه‌ی اطلاعات کلیدی در صفحه‌ی استان/شهر/دیدنی/… نمایش داده می‌شود (مناسب تبلیغ یا بنر).',
			'before_widget' => '<section id="%1$s" class="widget %2$s">',
			'after_widget'  => '</section>',
			'before_title'  => '<h2 class="widget-title">',
			'after_title'   => '</h2>',
		)
	);
	for ( $i = 1; $i <= 3; $i++ ) {
		register_sidebar(
			array(
				'name'          => sprintf( 'ستون %s پابرگ', sa_fa_digits( $i ) ),
				'id'            => 'footer-' . $i,
				'description'   => 'در صورت خالی بودن، محتوای پیش‌فرض پابرگ (درباره، لینک‌های سریع، شبکه‌ها) نمایش داده می‌شود.',
				'before_widget' => '<section id="%1$s" class="widget %2$s">',
				'after_widget'  => '</section>',
				'before_title'  => '<h2 class="widget-title">',
				'after_title'   => '</h2>',
			)
		);
	}
}
add_action( 'widgets_init', 'sa_child_widgets', 11 );

/**
 * Body classes: layout hints.
 *
 * @param string[] $classes Classes.
 * @return string[]
 */
function sa_child_body_class( $classes ) {
	if ( is_front_page() || is_404() || is_search() || sa_is_entity() || is_post_type_archive( sa_entity_types() ) || is_tax( array_keys( sa_taxonomies_config() ) ) ) {
		$classes[] = 'no-sidebar';
	}
	if ( sa_is_entity() ) {
		$classes[] = 'sa-entity sa-entity--' . get_post_type();
	}
	return $classes;
}
add_filter( 'body_class', 'sa_child_body_class' );

/**
 * Search covers posts, pages and all entities; archives ordered by title.
 *
 * @param WP_Query $query Query.
 */
function sa_child_pre_get_posts( $query ) {
	if ( is_admin() || ! $query->is_main_query() ) {
		return;
	}
	if ( $query->is_search() ) {
		$guide_types  = function_exists( 'sa_guide_types' ) ? (array) sa_guide_types() : array( 'guide' );
		$search_types = array_values( array_unique( array_merge( array( 'post', 'page' ), $guide_types, sa_entity_types() ) ) );
		$query->set( 'post_type', $search_types );
	}
	if ( $query->is_post_type_archive( sa_entity_types() ) || $query->is_tax( 'province_tax' ) ) {
		$query->set( 'orderby', 'title' );
		$query->set( 'order', 'ASC' );
		$query->set( 'posts_per_page', 24 );
	}
}
add_action( 'pre_get_posts', 'sa_child_pre_get_posts' );

/**
 * Clean archive titles ("دسته: X" → "X") — SEO finding F16.
 *
 * @return string
 */
function sa_child_archive_title_prefix() {
	return '';
}
add_filter( 'get_the_archive_title_prefix', 'sa_child_archive_title_prefix' );

/**
 * Excerpt tweaks.
 */
add_filter(
	'excerpt_more',
	function () {
		return '…';
	}
);
add_filter(
	'excerpt_length',
	function () {
		return 32;
	},
	999
);

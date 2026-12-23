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

/**
 * کنسول مدیریت سرزمین آریان (۲٫۵۲٫۰): منوی لاغر «سرزمین آریان»، ویجت‌های مفید
 * پیشخوان، صفحهٔ «رده‌بندی‌ها و دسته‌ها» و ستون «مادر» + اقدام «افزودن زیردسته»
 * در فهرست دسته‌ها. بخش‌های اصلی وردپرس دست‌نخورده می‌مانند؛ فقط زیرمنوی
 * اختصاصی سرزمین آریان سبک می‌شود و ویجت‌های اختصاصی افزوده می‌شوند.
 * ابزارهای حذف‌شده از منو غیرفعال نمی‌شوند؛ پیوندشان در ویجت «ابزارهای نگهداری» است.
 */
function sa_console_fa_num( $value ) {
	return function_exists( 'sa_fa_digits' ) ? sa_fa_digits( (string) $value ) : (string) $value;
}

function sa_console_menu_cleanup() {
	global $submenu;
	if ( empty( $submenu['sarzaminaryan'] ) || ! is_array( $submenu['sarzaminaryan'] ) ) {
		return;
	}
	$remove = array(
		'sa-content-health',   // سلامت محتوا
		'sa-county-coverage',  // پوشش ۴۸۳ شهرستان
		'sa-media-restore',    // بازیابی تصاویر
		'sa-social-publish',   // شبکه‌های اجتماعی
		'sa-telegram-bot',     // ربات تلگرام
		'sa-guide-migrate',    // مهاجرت راهنماها
	);
	foreach ( $remove as $slug ) {
		remove_submenu_page( 'sarzaminaryan', $slug );
	}
}
add_action( 'admin_menu', 'sa_console_menu_cleanup', 999 );

/**
 * First existing post type of a taxonomy (for edit-tags links), else 'post'.
 */
function sa_console_taxonomy_first_type( $taxonomy, $config ) {
	$types = isset( $config['applies_to'] ) && is_array( $config['applies_to'] ) ? $config['applies_to'] : array();
	foreach ( $types as $type ) {
		if ( post_type_exists( $type ) ) {
			return $type;
		}
	}
	return 'post';
}

/**
 * Live taxonomy rows: label, counts, hierarchy, manage link.
 *
 * @return array<int,array<string,mixed>>
 */
function sa_console_taxonomy_rows() {
	$rows = array();
	if ( ! function_exists( 'sa_taxonomies_config' ) ) {
		return $rows;
	}
	foreach ( sa_taxonomies_config() as $taxonomy => $config ) {
		if ( ! taxonomy_exists( $taxonomy ) ) {
			continue;
		}
		$terms    = get_terms(
			array(
				'taxonomy'   => $taxonomy,
				'hide_empty' => false,
			)
		);
		$terms    = is_wp_error( $terms ) ? array() : (array) $terms;
		$children = 0;
		foreach ( $terms as $term ) {
			if ( ! empty( $term->parent ) ) {
				$children++;
			}
		}
		$type_labels = array();
		foreach ( (array) ( $config['applies_to'] ?? array() ) as $type ) {
			$obj           = get_post_type_object( $type );
			$type_labels[] = $obj ? (string) $obj->labels->singular_name : (string) $type;
		}
		$tax_object = get_taxonomy( $taxonomy );
		$first_type = sa_console_taxonomy_first_type( $taxonomy, $config );
		$rows[]     = array(
			'taxonomy'    => $taxonomy,
			'plural'      => (string) ( $config['plural'] ?? $taxonomy ),
			'singular'    => (string) ( $config['singular'] ?? $taxonomy ),
			'hierarchical' => ! empty( $config['hierarchical'] ),
			'total'       => count( $terms ),
			'children'    => $children,
			'roots'       => count( $terms ) - $children,
			'types'       => implode( '، ', $type_labels ),
			'first_type'  => $first_type,
			'manage_url'  => admin_url( 'edit-tags.php?taxonomy=' . $taxonomy . '&post_type=' . $first_type ),
			'can_manage'  => $tax_object ? current_user_can( $tax_object->cap->manage_terms ) : false,
		);
	}
	return $rows;
}

function sa_console_taxonomies_menu() {
	add_submenu_page(
		'sarzaminaryan',
		'رده‌بندی‌ها و دسته‌ها',
		'رده‌بندی‌ها و دسته‌ها',
		'edit_posts',
		'sa-taxonomies',
		'sa_console_taxonomies_render'
	);
}
add_action( 'admin_menu', 'sa_console_taxonomies_menu', 30 );

function sa_console_taxonomies_render() {
	if ( ! current_user_can( 'edit_posts' ) ) {
		wp_die( esc_html__( 'دسترسی غیرمجاز', 'sarzaminaryan-child' ) );
	}
	$rows     = sa_console_taxonomy_rows();
	$reserved = array();
	if ( function_exists( 'sa_taxonomies_config' ) ) {
		foreach ( sa_taxonomies_config() as $taxonomy => $config ) {
			if ( 'reserved' === ( $config['status'] ?? '' ) && ! taxonomy_exists( $taxonomy ) ) {
				$reserved[] = (string) ( $config['plural'] ?? $taxonomy ) . ' (' . $taxonomy . ')';
			}
		}
	}
	echo '<div class="wrap sa-dash"><h1>رده‌بندی‌ها و دسته‌های سایت</h1>';
	echo '<p>این فهرست زنده از روی سایت خوانده می‌شود؛ شمار هر رده‌بندی همان شمار واقعی روی سایت است. برای ویرایش، افزودن دستهٔ تازه یا افزودن زیردسته روی پیوند همان رده‌بندی بزنید. دسته‌های وردپرس (نوشته‌ها) از منوی اصلی وردپرس در دسترس‌اند و این صفحه به آن‌ها دست نمی‌زند.</p>';
	if ( $reserved ) {
		echo '<p><strong>ثبت‌نشده/رزرو:</strong> ' . esc_html( implode( '، ', $reserved ) ) . ' — تا فعال‌شدن نوع محتوای مربوط، دسته‌ای ندارد.</p>';
	}
	if ( ! $rows ) {
		echo '<p>رده‌بندی فعالی پیدا نشد.</p></div>';
		return;
	}
	echo '<table class="widefat striped"><thead><tr><th>رده‌بندی</th><th>تعداد دسته‌ها</th><th>مادر / زیردسته</th><th>سلسله‌مراتبی</th><th>روی نوع‌ها</th><th>اقدام‌ها</th></tr></thead><tbody>';
	foreach ( $rows as $row ) {
		$summary = $row['hierarchical']
			? sa_console_fa_num( $row['roots'] ) . ' مادر · ' . sa_console_fa_num( $row['children'] ) . ' زیردسته'
			: 'تخت (بدون زیردسته)';
		if ( $row['can_manage'] ) {
			$actions  = '<a href="' . esc_url( $row['manage_url'] ) . '">مدیریت و ویرایش دسته‌ها</a> · ';
			$actions .= '<a href="' . esc_url( $row['manage_url'] ) . '">افزودن دستهٔ تازه</a>';
			if ( $row['hierarchical'] ) {
				$actions .= ' · در فهرست دسته‌های هر اصطلاح، پیوند «افزودن زیردسته» هست.';
			}
		} else {
			$actions = 'فقط مشاهده — ویرایش دسته‌ها دسترسی مدیریت لازم دارد.';
		}
		printf(
			'<tr><td><strong>%s</strong> <code dir="ltr">%s</code></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>',
			esc_html( $row['plural'] ),
			esc_html( $row['taxonomy'] ),
			esc_html( sa_console_fa_num( $row['total'] ) ),
			esc_html( $summary ),
			$row['hierarchical'] ? 'دارد' : 'ندارد',
			esc_html( $row['types'] ),
			$actions // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- URLs escaped above.
		);
	}
	echo '</tbody></table>';
	echo '<p>نکته: دسته‌های «استان‌ها» فهرست ثابت ۳۱ استان است و ویرایششان فقط با مدیر کل انجام می‌شود؛ افزودن استان تازه یا زیردستهٔ استانی در این فهرست در نظر گرفته نشده است.</p>';
	echo '</div>';
}

/**
 * Dashboard widget IDs owned by this console (theme/plugin, never core).
 */
function sa_console_widget_ids() {
	return array(
		'sa_console_status_widget',
		'sa_console_contrib_widget',
		'sa_console_taxonomy_widget',
		'sa_console_tools_widget',
		'sa_gp_status',                  // ویجت قالب و مخزن (بستهٔ انتشار).
		'sarzamin_growth_report_widget', // ویجت افزونهٔ گزارش رشد.
	);
}

function sa_console_default_hidden_widgets( $hidden, $screen ) {
	if ( $screen && 'dashboard' === $screen->id && is_array( $hidden ) ) {
		$hidden = array_values( array_diff( $hidden, sa_console_widget_ids() ) );
	}
	return $hidden;
}
add_filter( 'default_hidden_meta_boxes', 'sa_console_default_hidden_widgets', 10, 2 );

function sa_console_unhide_widgets() {
	$user_id = get_current_user_id();
	if ( ! $user_id ) {
		return;
	}
	$hidden = get_user_meta( $user_id, 'metaboxhidden_dashboard', true );
	if ( ! is_array( $hidden ) || ! $hidden ) {
		return;
	}
	$clean = array_values( array_diff( $hidden, sa_console_widget_ids() ) );
	if ( count( $clean ) !== count( $hidden ) ) {
		update_user_meta( $user_id, 'metaboxhidden_dashboard', $clean );
	}
}
add_action( 'load-index.php', 'sa_console_unhide_widgets' );

function sa_console_widget_status() {
	$types = array();
	foreach ( array( 'province', 'city', 'attraction', 'guide' ) as $type ) {
		if ( post_type_exists( $type ) ) {
			$types[] = $type;
		}
	}
	echo '<ul>';
	foreach ( $types as $type ) {
		$counts = wp_count_posts( $type );
		if ( ! is_object( $counts ) ) {
			continue;
		}
		$label = function_exists( 'sa_entity_label' ) ? sa_entity_label( $type, true ) : $type;
		printf(
			'<li><a href="%s">%s</a>: %s منتشرشده · <a href="%s">%s پیش‌نویس</a>%s</li>',
			esc_url( admin_url( 'edit.php?post_type=' . $type ) ),
			esc_html( $label ),
			esc_html( sa_console_fa_num( (int) ( $counts->publish ?? 0 ) ) ),
			esc_url( admin_url( 'edit.php?post_type=' . $type . '&post_status=draft' ) ),
			esc_html( sa_console_fa_num( (int) ( $counts->draft ?? 0 ) ) ),
			! empty( $counts->pending ) ? ' · ' . esc_html( sa_console_fa_num( (int) $counts->pending ) ) . ' در انتظار بررسی' : ''
		);
	}
	echo '</ul>';
	$drafts = get_posts(
		array(
			'post_type'              => $types,
			'post_status'            => array( 'draft', 'pending' ),
			'posts_per_page'         => 6,
			'orderby'                => 'modified',
			'order'                  => 'DESC',
			'no_found_rows'          => true,
			'ignore_sticky_posts'    => true,
			'update_post_meta_cache' => false,
			'update_post_term_cache' => false,
		)
	);
	if ( $drafts ) {
		echo '<h4>تازه‌ترین پیش‌نویس‌ها</h4><ul>';
		foreach ( $drafts as $draft ) {
			$label = function_exists( 'sa_entity_label' ) ? sa_entity_label( $draft->post_type ) : $draft->post_type;
			printf(
				'<li><a href="%s">%s</a> — %s · %s</li>',
				esc_url( get_edit_post_link( $draft ) ),
				esc_html( get_the_title( $draft ) ? get_the_title( $draft ) : '(بدون عنوان)' ),
				esc_html( $label ),
				esc_html( sa_console_fa_num( function_exists( 'sa_jalali_date' ) ? sa_jalali_date( 'Y/m/d', strtotime( (string) $draft->post_modified ) ) : get_the_modified_date( 'Y/m/d', $draft ) ) )
			);
		}
		echo '</ul>';
	} else {
		echo '<p>پیش‌نویسی وجود ندارد.</p>';
	}
	echo '<p><a href="' . esc_url( admin_url( 'admin.php?page=sarzaminaryan' ) ) . '">داشبورد کامل محتوا ←</a></p>';
}

function sa_console_widget_contrib() {
	if ( ! class_exists( 'CC_Dashboard' ) ) {
		echo '<p>بخش مشارکت مردمی در دسترس نیست.</p>';
		return;
	}
	$pending = (int) CC_Dashboard::pending_count();
	$counts  = post_type_exists( 'cc_submission' ) ? wp_count_posts( 'cc_submission' ) : null;
	echo '<ul>';
	printf( '<li>در انتظار بررسی: <strong>%s</strong></li>', esc_html( sa_console_fa_num( $pending ) ) );
	if ( is_object( $counts ) ) {
		printf( '<li>منتشرشده: %s</li>', esc_html( sa_console_fa_num( (int) ( $counts->publish ?? 0 ) ) ) );
	}
	echo '</ul>';
	if ( current_user_can( 'edit_cc_submissions' ) || current_user_can( 'manage_options' ) ) {
		echo '<p><a href="' . esc_url( admin_url( 'admin.php?page=city-contrib-dashboard&tab=submissions' ) ) . '">بررسی مشارکت‌ها ←</a></p>';
	}
}

function sa_console_widget_taxonomies() {
	$rows = sa_console_taxonomy_rows();
	if ( ! $rows ) {
		echo '<p>رده‌بندی فعالی پیدا نشد.</p>';
		return;
	}
	echo '<ul>';
	foreach ( $rows as $row ) {
		$detail = $row['hierarchical']
			? ' (' . sa_console_fa_num( $row['roots'] ) . ' مادر، ' . sa_console_fa_num( $row['children'] ) . ' زیردسته)'
			: '';
		if ( $row['can_manage'] ) {
			printf(
				'<li><a href="%s">%s</a>: %s دسته%s</li>',
				esc_url( $row['manage_url'] ),
				esc_html( $row['plural'] ),
				esc_html( sa_console_fa_num( $row['total'] ) ),
				esc_html( $detail )
			);
		} else {
			printf( '<li>%s: %s دسته%s</li>', esc_html( $row['plural'] ), esc_html( sa_console_fa_num( $row['total'] ) ), esc_html( $detail ) );
		}
	}
	echo '</ul>';
	echo '<p><a href="' . esc_url( admin_url( 'admin.php?page=sa-taxonomies' ) ) . '">همهٔ رده‌بندی‌ها و افزودن دسته/زیردسته ←</a></p>';
}

function sa_console_widget_tools() {
	$tools = array(
		array( 'sa-content-health', 'سلامت محتوا', 'edit_posts' ),
		array( 'sa-county-coverage', 'پوشش شهرستان‌ها', 'edit_posts' ),
		array( 'sa-media-restore', 'بازیابی تصاویر', 'edit_posts' ),
		array( 'sa-social-publish', 'شبکه‌های اجتماعی', 'manage_options' ),
		array( 'sa-telegram-bot', 'ربات تلگرام', 'manage_options' ),
		array( 'sa-guide-migrate', 'مهاجرت راهنماها', 'manage_options' ),
	);
	echo '<p>این ابزارها از منوی «سرزمین آریان» حذف شده‌اند تا منو سبک بماند؛ از اینجا در دسترس‌اند:</p><ul>';
	foreach ( $tools as $tool ) {
		if ( ! current_user_can( $tool[2] ) ) {
			continue;
		}
		printf(
			'<li><a href="%s">%s</a></li>',
			esc_url( admin_url( 'admin.php?page=' . $tool[0] ) ),
			esc_html( $tool[1] )
		);
	}
	echo '</ul>';
}

function sa_console_register_widgets() {
	wp_add_dashboard_widget( 'sa_console_status_widget', 'سرزمین آریان — وضعیت محتوا و پیش‌نویس‌ها', 'sa_console_widget_status', null, null, 'normal', 'high' );
	wp_add_dashboard_widget( 'sa_console_taxonomy_widget', 'سرزمین آریان — رده‌بندی‌ها و دسته‌ها', 'sa_console_widget_taxonomies', null, null, 'normal', 'core' );
	wp_add_dashboard_widget( 'sa_console_contrib_widget', 'سرزمین آریان — مشارکت مردمی «شهر من»', 'sa_console_widget_contrib', null, null, 'side', 'core' );
	wp_add_dashboard_widget( 'sa_console_tools_widget', 'سرزمین آریان — ابزارهای نگهداری', 'sa_console_widget_tools', null, null, 'side', 'core' );
}
add_action( 'wp_dashboard_setup', 'sa_console_register_widgets' );

/**
 * Term list (edit-tags) enhancements for this site's taxonomies:
 * a «مادر» column and an «افزودن زیردسته» row action (hierarchical only).
 */
function sa_console_taxonomy_admin() {
	if ( ! function_exists( 'sa_taxonomies_config' ) ) {
		return;
	}
	foreach ( sa_taxonomies_config() as $taxonomy => $config ) {
		if ( ! taxonomy_exists( $taxonomy ) || empty( $config['hierarchical'] ) ) {
			continue;
		}
		$first_type = sa_console_taxonomy_first_type( $taxonomy, $config );
		add_filter(
			'manage_edit-' . $taxonomy . '_columns',
			function ( $columns ) {
				$out = array();
				foreach ( $columns as $key => $label ) {
					$out[ $key ] = $label;
					if ( 'name' === $key ) {
						$out['sa_parent'] = 'مادر';
					}
				}
				return $out;
			}
		);
		add_filter(
			'manage_' . $taxonomy . '_custom_column',
			function ( $content, $column, $term_id ) use ( $taxonomy, $first_type ) {
				if ( 'sa_parent' !== $column ) {
					return $content;
				}
				$term = get_term( (int) $term_id, $taxonomy );
				if ( ! $term || is_wp_error( $term ) || empty( $term->parent ) ) {
					return '&mdash;';
				}
				$parent = get_term( (int) $term->parent, $taxonomy );
				if ( ! $parent || is_wp_error( $parent ) ) {
					return '&mdash;';
				}
				return sprintf(
					'<a href="%s">%s</a>',
					esc_url( admin_url( 'edit-tags.php?action=edit&taxonomy=' . $taxonomy . '&post_type=' . $first_type . '&tag_ID=' . $parent->term_id ) ),
					esc_html( $parent->name )
				);
			},
			10,
			3
		);
		add_filter(
			$taxonomy . '_row_actions',
			function ( $actions, $term ) use ( $taxonomy, $first_type ) {
				$tax_object = get_taxonomy( $taxonomy );
				if ( ! $tax_object || ! current_user_can( $tax_object->cap->edit_terms ) || empty( $term->term_id ) ) {
					return $actions;
				}
				$actions['sa_add_child'] = sprintf(
					'<a href="%s">افزودن زیردسته</a>',
					esc_url( admin_url( 'edit-tags.php?taxonomy=' . $taxonomy . '&post_type=' . $first_type . '&parent=' . (int) $term->term_id ) )
				);
				return $actions;
			},
			10,
			2
		);
	}
}
add_action( 'admin_init', 'sa_console_taxonomy_admin' );

/**
 * Preselect the parent term when arriving from an «افزودن زیردسته» link.
 */
function sa_console_term_assets( $hook ) {
	$screen = get_current_screen();
	if ( ! $screen || empty( $screen->taxonomy ) || ! function_exists( 'sa_taxonomies_config' ) ) {
		return;
	}
	$config = sa_taxonomies_config();
	if ( ! isset( $config[ $screen->taxonomy ] ) ) {
		return;
	}
	$parent = isset( $_GET['parent'] ) ? absint( wp_unslash( $_GET['parent'] ) ) : 0; // phpcs:ignore WordPress.Security.NonceVerification.Recommended -- read-only preselect.
	wp_register_script( 'sa-console-tax', false, array(), SA_CHILD_VERSION, true );
	wp_enqueue_script( 'sa-console-tax' );
	wp_add_inline_script(
		'sa-console-tax',
		'document.addEventListener("DOMContentLoaded",function(){var s=document.getElementById("parent");if(s&&' . (int) $parent . '){s.value="' . (int) $parent . '";}var n=document.getElementById("tag-name");if(n){n.focus();}});'
	);
}
add_action( 'admin_enqueue_scripts', 'sa_console_term_assets' );

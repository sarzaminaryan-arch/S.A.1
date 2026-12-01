<?php
/**
 * One-time setup on theme activation (idempotent): seed terms, create pages/menu, flush rewrites.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Runs when the child theme is activated.
 */
function sa_after_switch_theme() {
	update_option( 'sa_needs_setup', 1, false );
}
add_action( 'after_switch_theme', 'sa_after_switch_theme' );

/**
 * Do the setup on the next init (CPTs/taxonomies are registered by then).
 */
function sa_maybe_run_setup() {
	if ( ! get_option( 'sa_needs_setup' ) || ! is_admin() || ! current_user_can( 'manage_options' ) ) {
		return;
	}
	delete_option( 'sa_needs_setup' );

	sa_seed_terms();
	sa_create_default_pages();
	sa_create_default_menu();

	// Level 4 URLs need fresh rewrite rules.
	flush_rewrite_rules();

	// Persian permalink structure recommended: /%postname%/
	if ( ! get_option( 'permalink_structure' ) ) {
		update_option( 'permalink_structure', '/%postname%/' );
		flush_rewrite_rules();
	}

	set_transient( 'sa_setup_done_notice', 1, 300 );
}
add_action( 'init', 'sa_maybe_run_setup', 99 );

/**
 * Also (re)seed when the model version changes after an update.
 */
function sa_maybe_upgrade() {
	if ( get_option( 'sa_child_version' ) !== SA_CHILD_VERSION ) {
		delete_transient( 'sa_nav_types' );
		delete_transient( 'sa_sitemap_thin_city' ); // v2.22.75: دروازهٔ ایندکس عوض شد؛ نقشهٔ سایت فوراً تازه شود.
		sa_seed_terms();
		sa_create_default_pages(); // برگه‌های از دست رفته (از جمله حریم خصوصی) را می‌سازد و قالب v2 را به «خانه» می‌بندد.
		sa_home_v2_setup();
		sa_dashboard_repair();
		sa_tarin_ha_repair();
		sa_gate_policy_migrate();
		update_option( 'sa_child_version', SA_CHILD_VERSION, false );
		update_option( 'sa_flush_rewrite', 1, false );
		// v2.22.77: خروجی قالب عوض شده؛ کش صفحه‌های LiteSpeed پاک شود تا بازدیدکننده و گوگل نسخهٔ تازه را ببینند (API رسمی افزونه).
		do_action( 'litespeed_purge_all', 'sarzaminaryan-child ' . SA_CHILD_VERSION );
	}
	if ( get_option( 'sa_flush_rewrite' ) ) {
		delete_option( 'sa_flush_rewrite' );
		flush_rewrite_rules();
	}
}
add_action( 'init', 'sa_maybe_upgrade', 100 );

/**
 * v2.12.7 — یک‌بار برای همیشه: سیاست انتشار «فقط تأیید مالک».
 *
 * تا پیش از این، پیش‌فرض دروازهٔ سطح ۷ «سخت‌گیر» بود و موجودیت ناقص به پیش‌نویس
 * برمی‌گشت. طبق تصمیم مالک (۱۴۰۵/۰۷/۱۹) شرط انتشار فقط تأیید اوست؛ پس اگر
 * سفارشی‌ساز هنوز روی «سخت‌گیر» مانده باشد، همین یک بار به «یادآوری» برمی‌گردد.
 * انتخاب بعدیِ مالک در سفارشی‌ساز دیگر دست‌کاری نمی‌شود.
 *
 * @return void
 */
function sa_gate_policy_migrate() {
	if ( get_option( 'sa_gate_policy_owner_approval' ) ) {
		return;
	}
	if ( 'hard' === get_theme_mod( 'sa_gate_mode' ) ) {
		set_theme_mod( 'sa_gate_mode', 'soft' );
	}
	update_option( 'sa_gate_policy_owner_approval', '2.12.7', false );
}

/**
 * Create About / Contact / Blog / Home pages once (drafts for editable text, published for structure).
 */
function sa_create_default_pages() {
	$pages = array(
		'home'      => array( 'title' => 'خانه', 'status' => 'publish', 'content' => '' ),
		'blog'      => array( 'title' => 'وبلاگ', 'status' => 'publish', 'content' => '' ),
		'dashboard' => array( 'title' => 'داشبورد جامع گردشگری ایران', 'status' => 'publish', 'content' => '' ),
		'tarin-ha'  => array( 'title' => 'ترین‌های سرزمین آریان', 'status' => 'publish', 'content' => '' ),
		'about'     => array( 'title' => 'درباره ما', 'status' => 'draft', 'content' => "<!-- wp:paragraph -->\n<p>سرزمین آریان دانشنامه‌ی سفر ایران است. این متن را با معرفی واقعی تیم، هدف سایت و سیاست تحریریه جایگزین کنید (برای E-E-A-T مهم است).</p>\n<!-- /wp:paragraph -->" ),
		'contact'   => array( 'title' => 'تماس با ما', 'status' => 'draft', 'content' => "<!-- wp:paragraph -->\n<p>برای ارتباط با تحریریهٔ سرزمین آریان، ثبت اصلاحات جغرافیایی، ارسال روایت و عکس محلی یا پیشنهاد همکاری، از فرم زیر یا نشانی ایمیل رسمی سایت استفاده کنید.</p>\n<!-- /wp:paragraph -->" ),
		'privacy'   => array( 'title' => 'حریم خصوصی', 'status' => 'draft', 'content' => "<!-- wp:paragraph -->\n<p>سیاست حفظ حریم خصوصی سایت (کوکی‌ها، آمار، اطلاعات تماس) را اینجا بنویسید.</p>\n<!-- /wp:paragraph -->" ),
		'policy'    => array( 'title' => 'سیاست تحریریه و منابع', 'status' => 'draft', 'content' => "<!-- wp:paragraph -->\n<p>توضیح دهید اطلاعات (ساعات، قیمت‌ها، مسافت‌ها) از چه منابعی گردآوری و هر چند وقت یک‌بار بازبینی می‌شود.</p>\n<!-- /wp:paragraph -->" ),
	);
	$ids = get_option( 'sa_default_pages', array() );
	foreach ( $pages as $key => $p ) {
		if ( ! empty( $ids[ $key ] ) && get_post( $ids[ $key ] ) ) {
			continue;
		}
		$existing = get_page_by_path( sanitize_title( $key ) );
		if ( $existing ) {
			$ids[ $key ] = $existing->ID;
			continue;
		}
		$id = wp_insert_post(
			array(
				'post_type'    => 'page',
				'post_title'   => $p['title'],
				'post_name'    => $key,
				'post_status'  => $p['status'],
				'post_content' => $p['content'],
			)
		);
		if ( $id && ! is_wp_error( $id ) ) {
			$ids[ $key ] = $id;
		}
	}
	update_option( 'sa_default_pages', $ids, false );

	// صفحه‌ی «خانه» با قالب v2 همیشه منتشر است (طراحی در قالب است، نه محتوای ویرایشگر).
	if ( ! empty( $ids['home'] ) && get_post( $ids['home'] ) ) {
		update_post_meta( (int) $ids['home'], '_wp_page_template', 'template-home.php' );
		if ( 'publish' !== get_post_status( $ids['home'] ) ) {
			wp_update_post(
				array(
					'ID'          => (int) $ids['home'],
					'post_status' => 'publish',
				)
			);
		}
	}

	// صفحه‌ی «داشبورد» هم مثل خانه تمام‌قالبی است؛ قالب داشبورد را می‌بندیم و منتشر نگه می‌داریم.
	if ( ! empty( $ids['dashboard'] ) && get_post( $ids['dashboard'] ) ) {
		update_post_meta( (int) $ids['dashboard'], '_wp_page_template', 'template-dashboard.php' );
		if ( 'publish' !== get_post_status( $ids['dashboard'] ) ) {
			wp_update_post(
				array(
					'ID'          => (int) $ids['dashboard'],
					'post_status' => 'publish',
				)
			);
		}
	}

	// صفحهٔ «ترین‌های سرزمین آریان» (v2.33.0) — تمام‌قالبی مثل داشبورد؛ قالب را می‌بندیم و منتشر نگه می‌داریم.
	if ( ! empty( $ids['tarin-ha'] ) && get_post( $ids['tarin-ha'] ) ) {
		update_post_meta( (int) $ids['tarin-ha'], '_wp_page_template', 'template-tarin-ha.php' );
		if ( 'publish' !== get_post_status( $ids['tarin-ha'] ) ) {
			wp_update_post(
				array(
					'ID'          => (int) $ids['tarin-ha'],
					'post_status' => 'publish',
				)
			);
		}
	}

	if ( ! empty( $ids['home'] ) && ! empty( $ids['blog'] ) && 'page' !== get_option( 'show_on_front' ) ) {
		update_option( 'show_on_front', 'page' );
		update_option( 'page_on_front', $ids['home'] );
		update_option( 'page_for_posts', $ids['blog'] );
	}
}

/**
 * Home v2 setup (runs on version bump): make the seeded «خانه» page the static
 * front page even if the site previously showed another front page, and make
 * sure the v2 template is attached. Idempotent.
 */
function sa_home_v2_setup() {
	$ids = get_option( 'sa_default_pages', array() );
	if ( empty( $ids['home'] ) || ! get_post( $ids['home'] ) ) {
		return;
	}
	update_post_meta( (int) $ids['home'], '_wp_page_template', 'template-home.php' );
	if ( 'page' !== get_option( 'show_on_front' ) || (int) get_option( 'page_on_front' ) !== (int) $ids['home'] ) {
		update_option( 'show_on_front', 'page' );
		update_option( 'page_on_front', (int) $ids['home'] );
	}
	if ( ! empty( $ids['blog'] ) && get_post( $ids['blog'] ) && ! (int) get_option( 'page_for_posts' ) ) {
		update_option( 'page_for_posts', (int) $ids['blog'] );
	}
}

/**
 * v2.22.54 — تعمیر خودکار برگهٔ داشبورد پس از ارتقای قالب.
 *
 * گزارش مالک: «صفحه داشبورد سایبری پریده» و به‌جای داشبورد، فهرست مقالات
 * دیده می‌شد. این تابع در هر ارتقای قالب، برگهٔ dashboard را پیدا می‌کند
 * (اول با اسلاگ، بعد با شناسهٔ ثبت‌شده)، قالب داشبورد و وضعیت انتشار را
 * برمی‌گرداند و اگر برگه به‌اشتباه برگهٔ نوشته‌ها شده بود، اصلاحش می‌کند.
 */
function sa_dashboard_repair() {
	$ids  = (array) get_option( 'sa_default_pages', array() );
	$page = get_page_by_path( 'dashboard' );
	$id   = 0;
	if ( $page && 'page' === $page->post_type ) {
		$id = (int) $page->ID;
	} elseif ( ! empty( $ids['dashboard'] ) ) {
		$known = get_post( (int) $ids['dashboard'] );
		if ( $known && 'page' === $known->post_type ) {
			$id = (int) $known->ID;
		}
	}
	if ( ! $id ) {
		$new = wp_insert_post(
			array(
				'post_type'    => 'page',
				'post_title'   => 'داشبورد جامع گردشگری ایران',
				'post_name'    => 'dashboard',
				'post_status'  => 'publish',
				'post_content' => '',
			)
		);
		if ( $new && ! is_wp_error( $new ) ) {
			$id = (int) $new;
		}
	}
	if ( ! $id ) {
		return;
	}
	$ids['dashboard'] = $id;
	update_option( 'sa_default_pages', $ids, false );
	update_post_meta( $id, '_wp_page_template', 'template-dashboard.php' );
	if ( 'publish' !== get_post_status( $id ) ) {
		wp_update_post(
			array(
				'ID'          => $id,
				'post_status' => 'publish',
			)
		);
	}
	// داشبورد نباید برگهٔ نوشته‌ها باشد؛ وگرنه /dashboard فهرست مقالات نشان می‌دهد.
	if ( (int) get_option( 'page_for_posts' ) === $id ) {
		update_option( 'page_for_posts', ! empty( $ids['blog'] ) ? (int) $ids['blog'] : 0 );
	}
}

/**
 * Create and assign a primary + footer menu if none exists.
 */
function sa_create_default_menu() {
	$locations = get_theme_mod( 'nav_menu_locations', array() );
	if ( ! empty( $locations['primary'] ) && wp_get_nav_menu_object( $locations['primary'] ) ) {
		return;
	}
	$menu_id = wp_create_nav_menu( 'منوی اصلی' );
	if ( is_wp_error( $menu_id ) ) {
		return;
	}
	$items = array( array( 'title' => 'خانه', 'url' => home_url( '/' ), 'type' => 'custom' ) );
	foreach ( sa_entity_types() as $type ) {
		if ( function_exists( 'sa_nav_hidden_entity_types' ) && in_array( $type, sa_nav_hidden_entity_types(), true ) ) {
			continue;
		}
		$items[] = array( 'title' => sa_entity_label( $type, true ), 'type' => 'post_type_archive', 'object' => $type );
	}
	$pages = get_option( 'sa_default_pages', array() );
	if ( ! empty( $pages['blog'] ) ) {
		$items[] = array( 'title' => 'وبلاگ', 'type' => 'post_type', 'object' => 'page', 'object_id' => $pages['blog'] );
	}
	foreach ( $items as $i => $item ) {
		$args = array(
			'menu-item-title'    => $item['title'],
			'menu-item-status'   => 'publish',
			'menu-item-position' => $i + 1,
			'menu-item-type'     => $item['type'],
		);
		if ( 'custom' === $item['type'] ) {
			$args['menu-item-url'] = $item['url'];
		} else {
			$args['menu-item-object'] = $item['object'];
			if ( isset( $item['object_id'] ) ) {
				$args['menu-item-object-id'] = $item['object_id'];
			}
		}
		wp_update_nav_menu_item( $menu_id, 0, $args );
	}
	$locations['primary'] = $menu_id;

	// Footer menu: about / contact / policy (drafts still link once published).
	$footer_id = wp_create_nav_menu( 'منوی پابرگ' );
	if ( ! is_wp_error( $footer_id ) ) {
		$pos = 1;
		foreach ( array( 'about', 'contact', 'policy' ) as $key ) {
			if ( ! empty( $pages[ $key ] ) ) {
				wp_update_nav_menu_item(
					$footer_id,
					0,
					array(
						'menu-item-title'     => get_the_title( $pages[ $key ] ),
						'menu-item-status'    => 'publish',
						'menu-item-position'  => $pos++,
						'menu-item-type'      => 'post_type',
						'menu-item-object'    => 'page',
						'menu-item-object-id' => $pages[ $key ],
					)
				);
			}
		}
		$locations['footer'] = $footer_id;
	}
	set_theme_mod( 'nav_menu_locations', $locations );
}

/**
 * Post-activation notice.
 */
add_action(
	'admin_notices',
	function () {
		if ( ! get_transient( 'sa_setup_done_notice' ) ) {
			return;
		}
		delete_transient( 'sa_setup_done_notice' );
		echo '<div class="notice notice-success is-dismissible"><p><strong>قالب سرزمین آریان فعال شد.</strong> ۳۱ استان و واژگان ثابت ساخته شدند، صفحه‌های خانه/وبلاگ/درباره/تماس ایجاد شدند و منوها تنظیم شدند. ادامه: <a href="' . esc_url( admin_url( 'admin.php?page=sarzaminaryan' ) ) . '">داشبورد محتوا</a> · <a href="' . esc_url( admin_url( 'customize.php?autofocus[panel]=sa_panel' ) ) . '">تنظیمات قالب</a> · <a href="' . esc_url( admin_url( 'options-general.php' ) ) . '">زبان/منطقه زمانی (fa_IR, Asia/Tehran)</a></p></div>';
	}
);

/**
 * v2.33.0 — تعمیر/ساخت خودکار برگهٔ «ترین‌های سرزمین آریان».
 *
 * مثل `sa_dashboard_repair()`: در هر ارتقای قالب، برگه را پیدا می‌کند (اول با
 * اسلاگ، بعد با شناسهٔ ثبت‌شده) و اگر نبود می‌سازد؛ بعد قالب و وضعیت انتشار را
 * برمی‌گرداند. این تابع باعث می‌شود صفحه روی سایتِ از قبل نصب‌شده هم ظاهر شود،
 * نه فقط روی نصب تازه.
 *
 * @return void
 */
function sa_tarin_ha_repair() {
	$ids  = (array) get_option( 'sa_default_pages', array() );
	$page = get_page_by_path( 'tarin-ha' );
	$id   = 0;

	if ( $page && 'page' === $page->post_type ) {
		$id = (int) $page->ID;
	} elseif ( ! empty( $ids['tarin-ha'] ) ) {
		$known = get_post( (int) $ids['tarin-ha'] );
		if ( $known && 'page' === $known->post_type ) {
			$id = (int) $known->ID;
		}
	}

	if ( ! $id ) {
		$new = wp_insert_post(
			array(
				'post_type'    => 'page',
				'post_title'   => 'ترین‌های سرزمین آریان',
				'post_name'    => 'tarin-ha',
				'post_status'  => 'publish',
				'post_content' => '',
			)
		);
		if ( $new && ! is_wp_error( $new ) ) {
			$id = (int) $new;
		}
	}

	if ( ! $id ) {
		return;
	}

	$ids['tarin-ha'] = $id;
	update_option( 'sa_default_pages', $ids, false );
	update_post_meta( $id, '_wp_page_template', 'template-tarin-ha.php' );

	if ( 'publish' !== get_post_status( $id ) ) {
		wp_update_post(
			array(
				'ID'          => $id,
				'post_status' => 'publish',
			)
		);
	}
}

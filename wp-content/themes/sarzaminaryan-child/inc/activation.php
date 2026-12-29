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
		sa_rankings_repair();
		sa_sports_repair();
		sa_gate_policy_migrate();
		sa_seo_cleanup_v240();
		sa_topics_remove_unused(); // v2.51.1: دستهٔ بدون مقاله ساخته یا نگه داشته نمی‌شود.
		sa_topics_file_existing_rankings(); // v2.55.27: مقالات RNK قبلی زیر «۱۰۰ رنکینگ» فایل می‌شوند.
		update_option( 'sa_child_version', SA_CHILD_VERSION, false );
		update_option( 'sa_flush_rewrite', 1, false );
		// v2.22.77: خروجی قالب عوض شده؛ کش صفحه‌های LiteSpeed پاک شود تا بازدیدکننده و گوگل نسخهٔ تازه را ببینند (API رسمی افزونه).
		do_action( 'litespeed_purge_all', 'sarzaminaryan-child ' . SA_CHILD_VERSION );
	}
	// v2.55.27: فایل‌کردن مقالات RNK موجود در «۱۰۰ رنکینگ» — مستقل از گیت نسخه.
	// v2.55.28: گارد تازهٔ مستقل (`sa_100rankings_filed_25528`) — روی سایت GP
	// هوک `sa_maybe_upgrade` عمداً برداشته می‌شود (gp-bridge)، پس پل GP همین
	// گارد را با همین کلید اجرا می‌کند؛ کلید قدیمیِ 25527 روی GP هرگز ست نشد.
	if ( ! get_option( 'sa_100rankings_filed_25528' ) ) {
		sa_topics_file_existing_rankings();
		update_option( 'sa_100rankings_filed_25528', 1, false );
	}
	// v2.55.4: تضمین یک‌بارهٔ ساخت/اتصال برگه‌های ورزش — مستقل از گیت نسخه؛
	// روی سایت زنده (بازرسی جاب 03) معلوم شد تعمیر هرگز اجرا نشده است.
	if ( ! get_option( 'sa_sports_repair_done_2554' ) ) {
		sa_sports_repair();
		update_option( 'sa_sports_repair_done_2554', 1, false );
	}
	// v2.55.5: بذر متای سئوی هاب و استان‌های ورزش (فقط وقتی خالی است).
	if ( ! get_option( 'sa_sports_repair_done_2555' ) ) {
		sa_sports_repair();
		update_option( 'sa_sports_repair_done_2555', 1, false );
	}
	// v2.55.6: فرزندی‌شدن سخت‌گیرانهٔ برگه‌های استانی (بازبینی جاب 08:
	// /sports/tehran/ پس از نصب 2.55.5 هنوز 301 بود).
	if ( ! get_option( 'sa_sports_repair_done_2556' ) ) {
		sa_sports_repair();
		update_option( 'sa_sports_repair_done_2556', 1, false );
	}
	// v2.55.13: ادغام اصلاحات ورزش 2.55.12 (کوتاه‌شدن متا + ارقام فارسی + ریدایرکت امن /sports/<استان>/).
	if ( ! get_option( 'sa_sports_repair_done_25513' ) ) {
		sa_sports_repair();
		update_option( 'sa_sports_repair_done_25513', 1, false );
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
 * Create About / Contact / Home / Dashboard pages once (drafts for editable text, published for structure).
 *
 * v2.40.0: «blog» (حذف‌شده توسط مالک) و «policy» (پیش‌نویس تکراری جایگزین‌شده با editorial-policy)
 * دیگر به‌صورت خودکار ساخته نمی‌شوند.
 */
function sa_create_default_pages() {
	$pages = array(
		'home'      => array( 'title' => 'خانه', 'status' => 'publish', 'content' => '' ),
		'dashboard' => array( 'title' => 'داشبورد جامع گردشگری ایران', 'status' => 'publish', 'content' => '' ),
		'tarin-ha'  => array( 'title' => 'ترین‌های سرزمین آریان', 'status' => 'publish', 'content' => '' ),
		'about'     => array( 'title' => 'درباره ما', 'status' => 'draft', 'content' => "<!-- wp:paragraph -->\n<p>سرزمین آریان دانشنامه‌ی سفر ایران است. این متن را با معرفی واقعی تیم، هدف سایت و سیاست تحریریه جایگزین کنید (برای E-E-A-T مهم است).</p>\n<!-- /wp:paragraph -->" ),
		'contact'   => array( 'title' => 'تماس با ما', 'status' => 'draft', 'content' => "<!-- wp:paragraph -->\n<p>برای ارتباط با تحریریهٔ سرزمین آریان، ثبت اصلاحات جغرافیایی، ارسال روایت و عکس محلی یا پیشنهاد همکاری، از فرم زیر یا نشانی ایمیل رسمی سایت استفاده کنید.</p>\n<!-- /wp:paragraph -->" ),
		'privacy'   => array( 'title' => 'حریم خصوصی', 'status' => 'draft', 'content' => "<!-- wp:paragraph -->\n<p>سیاست حفظ حریم خصوصی سایت (کوکی‌ها، آمار، اطلاعات تماس) را اینجا بنویسید.</p>\n<!-- /wp:paragraph -->" ),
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

	if ( ! empty( $ids['home'] ) && 'page' !== get_option( 'show_on_front' ) ) {
		update_option( 'show_on_front', 'page' );
		update_option( 'page_on_front', $ids['home'] );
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
	$page = get_page_by_path( 'iran-map' );
	if ( ! $page || 'page' !== $page->post_type ) {
		$page = get_page_by_path( 'dashboard' );
	}
	$id = 0;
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
				'post_title'   => 'نقشهٔ تعاملی ایران',
				'post_name'    => 'iran-map',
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
	$dash_clean_excerpt = 'اطلس و نقشهٔ تعاملی ۳۱ استان و ۴۸۳ شهرستان ایران؛ مقایسهٔ جمعیت، مساحت، تراکم، مرزهای بین‌المللی و جاذبه‌های شاخص گردشگری.';
	$dash_post          = get_post( $id );
	$dash_needs_clean   = false;
	if ( $dash_post && isset( $dash_post->post_content ) && function_exists( 'sa_is_css_leak_text' ) && sa_is_css_leak_text( (string) $dash_post->post_content ) ) {
		$dash_needs_clean = true;
	}
	if ( $dash_post && isset( $dash_post->post_excerpt ) && ( '' === trim( (string) $dash_post->post_excerpt ) || ( function_exists( 'sa_is_css_leak_text' ) && sa_is_css_leak_text( (string) $dash_post->post_excerpt ) ) ) ) {
		$dash_needs_clean = true;
	}
	if ( 'publish' !== get_post_status( $id ) || $dash_needs_clean ) {
		$dash_update = array(
			'ID'          => $id,
			'post_status' => 'publish',
		);
		if ( $dash_needs_clean ) {
			$dash_update['post_content'] = 'اطلس و داشبورد تحلیلی ۳۱ استان و ۴۸۳ شهرستان ایران در سرزمین آریان؛ نقشهٔ تعاملی مرزهای استانی و شهرستانی، جمعیت رسمی سرشماری، مساحت، تراکم نسبی، استان‌های مرزی و جاذبه‌های شاخص گردشگری.';
			$dash_update['post_excerpt'] = $dash_clean_excerpt;
		}
		wp_update_post( $dash_update );
	}
	// داشبورد نباید برگهٔ نوشته‌ها باشد؛ وگرنه /dashboard فهرست مقالات نشان می‌دهد.
	if ( (int) get_option( 'page_for_posts' ) === $id ) {
		update_option( 'page_for_posts', ! empty( $ids['blog'] ) ? (int) $ids['blog'] : 0 );
	}
}

/**
 * The rankings page (v2.50.0): a draft page with the league-table template assigned.
 *
 * It is created as a draft on purpose — publishing new content is the owner's call (rule 12) — and
 * a page that already exists is never re-published, renamed or re-templated here.
 *
 * @return void
 */
function sa_rankings_repair() {
	$ids  = (array) get_option( 'sa_default_pages', array() );
	$page = get_page_by_path( 'rankings' );
	$id   = 0;

	if ( $page && 'page' === $page->post_type ) {
		$id = (int) $page->ID;
	} elseif ( ! empty( $ids['rankings'] ) ) {
		$known = get_post( (int) $ids['rankings'] );
		if ( $known && 'page' === $known->post_type ) {
			$id = (int) $known->ID;
		}
	}

	$created = false;
	if ( ! $id ) {
		$new = wp_insert_post(
			array(
				'post_type'    => 'page',
				'post_title'   => 'رتبه‌بندی شهرستان‌ها و استان‌های ایران',
				'post_name'    => 'rankings',
				'post_status'  => 'draft',
				'post_content' => '',
			)
		);
		if ( $new && ! is_wp_error( $new ) ) {
			$id      = (int) $new;
			$created = true;
		}
	}

	if ( ! $id ) {
		return;
	}

	$ids['rankings'] = $id;
	update_option( 'sa_default_pages', $ids, false );

	// v2.50.1: only the page the theme creates itself gets the template. A page the owner
	// already has (their own design, builder or template) is left exactly as it is; the
	// league table is added to its content by `sa_rankings_page_content()` instead.
	if ( $created ) {
		update_post_meta( $id, '_wp_page_template', 'template-rankings.php' );
	}

	// v2.53.0: draft child pages for every hub section (one page per section,
	// `/rankings/<slug>/`). Publishing stays the owner's call — the wp-agent
	// job `20261224-rankings-hub-sections-2.53.0.json` publishes them with
	// `owner_approved_publish`. Existing pages are never renamed, moved or
	// re-published here. Methodology keeps its dedicated job/filter.
	if ( function_exists( 'sa_rankings_sections' ) ) {
		$order = 0;
		foreach ( sa_rankings_sections() as $section ) {
			if ( 'methodology' === $section['key'] ) {
				continue;
			}
			$order++;
			if ( get_page_by_path( 'rankings/' . $section['slug'] ) ) {
				continue;
			}
			wp_insert_post(
				array(
					'post_type'    => 'page',
					'post_title'   => $section['title'],
					'post_name'    => $section['slug'],
					'post_parent'  => $id,
					'menu_order'   => $order,
					'post_status'  => 'draft',
					'post_excerpt' => $section['desc'],
					'post_content' => '[sa_rankings_section slug="' . $section['slug'] . '"]',
				)
			);
		}
	}
}

/**
 * Sports hub (v2.55.0): draft hub page + one draft child page per province.
 *
 * Publishing stays the owner's call — the wp-agent job
 * `20261223-02-sports-publish.json` publishes them with
 * `owner_approved_publish`. Existing pages are never renamed, moved or
 * re-published here.
 */
function sa_sports_repair() {
	$ids  = (array) get_option( 'sa_default_pages', array() );
	$page = get_page_by_path( 'sports' );
	$id   = 0;

	if ( $page && 'page' === $page->post_type ) {
		$id = (int) $page->ID;
	} elseif ( ! empty( $ids['sports'] ) ) {
		$known = get_post( (int) $ids['sports'] );
		if ( $known && 'page' === $known->post_type ) {
			$id = (int) $known->ID;
		}
	}

	if ( ! $id ) {
		$new = wp_insert_post(
			array(
				'post_type'    => 'page',
				'post_title'   => 'ورزش ایران — باشگاه‌ها و ورزشکاران استان‌ها',
				'post_name'    => 'sports',
				'post_status'  => 'draft',
				'post_content' => '[sa_sports]',
			)
		);
		if ( $new && ! is_wp_error( $new ) ) {
			$id = (int) $new;
		}
	}

	if ( ! $id ) {
		return;
	}

	$ids['sports'] = $id;
	update_option( 'sa_default_pages', $ids, false );

		if ( function_exists( 'sa_sports_provinces' ) ) {
		$order = 0;
		foreach ( sa_sports_provinces() as $province ) {
			$order++;
			// v2.55.6 (hardened adoption): live check after the 2.55.5 install
			// showed /sports/<slug>/ still 301 — the old path-only lookups
			// missed the published top-level pages. Collect every page with
			// this slug (any parent/status) and settle it deterministically:
			// a published child under the hub wins; otherwise a published
			// orphan carrying the shortcode is adopted (and competing draft
			// children the repair itself created earlier are trashed).
			$same_slug = get_posts(
				array(
					'post_type'      => 'page',
					'post_name'      => $province['slug'],
					'post_status'    => 'any',
					'posts_per_page' => -1,
					'no_found_rows'  => true,
				)
			);
			$settled = false;
			foreach ( (array) $same_slug as $candidate ) {
				if ( sa_sports_post_is_published( $candidate ) && (int) $candidate->post_parent === $id ) {
					$settled = true;
					break;
				}
			}
			if ( ! $settled ) {
				foreach ( (array) $same_slug as $candidate ) {
					$is_sports_page = false !== strpos( (string) $candidate->post_content, '[sa_sports province="' );
					if ( ! $is_sports_page ) {
						continue;
					}
					if ( ! $settled && sa_sports_post_is_published( $candidate ) && 0 === (int) $candidate->post_parent ) {
						wp_update_post( array( 'ID' => (int) $candidate->ID, 'post_parent' => $id ) );
						$settled = true;
					} elseif ( 'draft' === $candidate->post_status && (int) $candidate->post_parent === $id ) {
						// Competing repair-made draft child — park it in the
						// trash so the adopted page alone owns the slug path.
						wp_trash_post( (int) $candidate->ID );
					}
				}
			}
			if ( $settled ) {
				continue;
			}
			$child = get_page_by_path( 'sports/' . $province['slug'] );
			if ( $child && 'page' === $child->post_type ) {
				continue;
			}
			wp_insert_post(
				array(
					'post_type'    => 'page',
					'post_title'   => 'ورزش ' . $province['name'],
					'post_name'    => $province['slug'],
					'post_parent'  => $id,
					'menu_order'   => $order,
					'post_status'  => 'draft',
					'post_excerpt' => $province['clubs'] . ' باشگاه · ' . $province['born'] . ' فوتبالیست متولد استان · ' . $province['athletes'] . ' ورزشکار جهانی',
					'post_content' => '[sa_sports province="' . $province['slug'] . '"]',
				)
			);
		}
	}

	// v2.55.5: متای سئوی هاب و هر استان فقط وقتی خالی است بذر شود؛
	// ویرایش مالک در پیشخوان هرگز بازنویسی نمی‌شود.
	if ( function_exists( 'sa_sports_seed_seo_meta' ) ) {
		sa_sports_seed_seo_meta( $id );
		foreach ( sa_sports_provinces() as $province ) {
			$child = get_page_by_path( 'sports/' . $province['slug'] );
			if ( $child && 'page' === $child->post_type ) {
				sa_sports_seed_seo_meta( (int) $child->ID );
			}
		}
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
	$guide_url = function_exists( 'sa_guide_url' ) ? sa_guide_url() : home_url( '/travel-guide/' );
	$items[]   = array( 'title' => 'آموزش سفر', 'url' => $guide_url, 'type' => 'custom' );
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

/**
 * v2.40.0 — پاک‌سازی یک‌باره و ایمن دیتابیس بر اساس ممیزی فنی سرچ‌کنسول (۲۰۲۶-۱۲-۰۳).
 *
 * کاملاً idempotent (با فلگ گزینهٔ `sa_seo_cleanup_v240_done`) و بدون دست‌زدن به هیچ
 * مقالهٔ شهرستان یا برگهٔ `/dashboard/`:
 *   1. ترمیم تاریخ‌های خراب `post_modified_gmt = '0000-00-00 00:00:00'` روی نوشته‌های
 *      منتشرشده (رفع خطای `-0001-11-30` در ۱۷ جاذبهٔ تهران در سایت‌مپ).
 *   2. حذف کامل برگهٔ `/blog/` (حذف‌شده توسط مالک) و پاک‌کردن اتصال `page_for_posts`.
 *   3. حذف پیش‌نویس منقضی `policy` در صورت انتشار `editorial-policy`.
 *   4. ادغام تاکسونومی تکراری `natural` در `attraction_type` به داخل `nature` و حذف `natural`.
 *   5. حذف دسته‌های خالیِ قدیمی وبلاگ (`tourism-news`، `culture`، `travel-tips`، `travel-guide`)
 *      فقط وقتی تعداد نوشته‌شان صفر است.
 *
 * @return void
 */
function sa_seo_cleanup_v240() {
	if ( get_option( 'sa_seo_cleanup_v240_done' ) ) {
		return;
	}

	global $wpdb;

	// 1. Repair zero `post_modified_gmt` / `post_modified` on published posts (fixes -0001-11-30 in XML sitemaps).
	if ( isset( $wpdb ) && is_object( $wpdb ) && ! empty( $wpdb->posts ) && method_exists( $wpdb, 'prepare' ) && method_exists( $wpdb, 'query' ) ) {
		$now_gmt = function_exists( 'current_time' ) ? current_time( 'mysql', true ) : gmdate( 'Y-m-d H:i:s' );
		$now_loc = function_exists( 'current_time' ) ? current_time( 'mysql', false ) : gmdate( 'Y-m-d H:i:s' );
		// phpcs:ignore WordPress.DB.DirectDatabaseQuery.DirectQuery, WordPress.DB.DirectDatabaseQuery.NoCaching
		$wpdb->query(
			$wpdb->prepare(
				"UPDATE {$wpdb->posts}
				 SET post_modified_gmt = CASE
						WHEN post_date_gmt IS NOT NULL AND post_date_gmt != '0000-00-00 00:00:00' THEN post_date_gmt
						ELSE %s
					 END,
					 post_modified = CASE
						WHEN post_modified IS NOT NULL AND post_modified != '0000-00-00 00:00:00' THEN post_modified
						WHEN post_date IS NOT NULL AND post_date != '0000-00-00 00:00:00' THEN post_date
						ELSE %s
					 END
				 WHERE post_status = 'publish'
				   AND ( post_modified_gmt = '0000-00-00 00:00:00' OR post_modified_gmt IS NULL OR post_modified = '0000-00-00 00:00:00' )",
				$now_gmt,
				$now_loc
			)
		);
	}

	// 2. Remove deleted `/blog/` page & detach `page_for_posts`.
	$ids     = (array) get_option( 'sa_default_pages', array() );
	$blog_id = ! empty( $ids['blog'] ) ? (int) $ids['blog'] : 0;
	if ( function_exists( 'get_page_by_path' ) ) {
		$blog_page = get_page_by_path( 'blog', OBJECT, 'page' );
		if ( $blog_page && isset( $blog_page->ID ) ) {
			$blog_id = (int) $blog_page->ID;
		}
	}
	$pfp = (int) get_option( 'page_for_posts', 0 );
	if ( $pfp > 0 && ( $pfp === $blog_id || ( function_exists( 'get_post' ) && ( $pfp_post = get_post( $pfp ) ) && 'blog' === $pfp_post->post_name ) ) ) {
		update_option( 'page_for_posts', 0 );
	}
	if ( $blog_id > 0 && function_exists( 'wp_trash_post' ) && function_exists( 'get_post_status' ) && 'trash' !== get_post_status( $blog_id ) ) {
		wp_trash_post( $blog_id );
	}
	unset( $ids['blog'] );

	// 3. Trash obsolete draft `/policy/` stub if canonical `/editorial-policy/` is live.
	if ( function_exists( 'get_page_by_path' ) ) {
		$canonical_policy = get_page_by_path( 'editorial-policy', OBJECT, 'page' );
		$draft_policy     = get_page_by_path( 'policy', OBJECT, 'page' );
		if ( $canonical_policy && 'publish' === $canonical_policy->post_status
			&& $draft_policy && 'publish' !== $draft_policy->post_status && 'trash' !== $draft_policy->post_status
			&& function_exists( 'wp_trash_post' ) ) {
			wp_trash_post( (int) $draft_policy->ID );
		}
	}
	unset( $ids['policy'] );
	update_option( 'sa_default_pages', $ids, false );

	// 4. Merge duplicate `natural` → `nature` in `attraction_type` and delete `natural`.
	if ( function_exists( 'get_term_by' ) && function_exists( 'get_objects_in_term' ) && function_exists( 'wp_set_object_terms' ) && function_exists( 'wp_delete_term' ) ) {
		$natural = get_term_by( 'slug', 'natural', 'attraction_type' );
		$nature  = get_term_by( 'slug', 'nature', 'attraction_type' );
		if ( $natural && ! is_wp_error( $natural ) && $nature && ! is_wp_error( $nature ) && (int) $natural->term_id !== (int) $nature->term_id ) {
			$objs = get_objects_in_term( (int) $natural->term_id, 'attraction_type' );
			if ( is_array( $objs ) ) {
				foreach ( $objs as $oid ) {
					wp_set_object_terms( (int) $oid, (int) $nature->term_id, 'attraction_type', true );
				}
			}
			wp_delete_term( (int) $natural->term_id, 'attraction_type' );
		}
	}

	// 5. Delete unused empty legacy blog categories (ONLY when count === 0).
	if ( function_exists( 'get_term_by' ) && function_exists( 'wp_delete_term' ) ) {
		foreach ( array( 'tourism-news', 'culture', 'travel-tips', 'travel-guide' ) as $legacy_cat ) {
			$term = get_term_by( 'slug', $legacy_cat, 'category' );
			if ( $term && ! is_wp_error( $term ) && 0 === (int) $term->count ) {
				wp_delete_term( (int) $term->term_id, 'category' );
			}
		}
	}

	update_option( 'sa_seo_cleanup_v240_done', '2.40.0', false );
}

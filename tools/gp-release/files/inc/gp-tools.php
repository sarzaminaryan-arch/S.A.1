<?php
/** Daily editorial controls for the GeneratePress distribution. */
defined( 'ABSPATH' ) || exit;

function sa_gp_health_types() {
	return array_unique( array_merge( sa_entity_types(), array( 'guide' ) ) );
}

function sa_gp_summary() {
	$theme = wp_get_theme();
	$repo  = 'https://github.com/sarzaminaryan-arch/S.A.1';
	?>
	<p><strong><?php echo esc_html( $theme->get( 'Name' ) ); ?></strong> · نسخه <bdi><?php echo esc_html( $theme->get( 'Version' ) ); ?></bdi>
	· والد <bdi><?php echo esc_html( get_template() . ' ' . wp_get_theme( get_template() )->get( 'Version' ) ); ?></bdi></p>
	<p><a href="<?php echo esc_url( $repo ); ?>">مخزن GitHub</a> · <a href="<?php echo esc_url( $repo . '/tree/main/tools/gp-release' ); ?>">کد و راهنمای نسخه</a> · <a href="<?php echo esc_url( $repo . '/commits/main/' ); ?>">تغییرات</a></p>
	<p>اتصال فقط از طریق پیوند است. به‌روزرسانی دستی با بستهٔ <bdi>sa-gp-child</bdi>، نه بستهٔ قدیمی.</p>
	<p><a class="button" href="<?php echo esc_url( admin_url( 'admin.php?page=sarzaminaryan' ) ); ?>">مدیریت مقاله و سئو</a>
	<?php if ( current_user_can( 'manage_options' ) ) : ?>
		<a class="button button-primary" href="<?php echo esc_url( admin_url( 'admin.php?page=sa-article-zip' ) ); ?>">ورود مقاله با ZIP</a>
		<?php if ( class_exists( 'SA_GP_Delta' ) && SA_GP_Delta::allowed() ) : ?>
			<a class="button" href="<?php echo esc_url( admin_url( 'admin.php?page=sa-gp-delta' ) ); ?>">به‌روزرسانی پوسته</a>
		<?php endif; ?>
	<?php endif; ?></p>
	<?php
}
add_action( 'wp_dashboard_setup', function () {
	if ( current_user_can( 'edit_posts' ) ) {
		wp_add_dashboard_widget( 'sa_gp_status', 'سرزمین آریان | قالب و مخزن', 'sa_gp_summary' );
	}
} );

function sa_gp_seo_panel() {
	?>
	<h2>سئو و ایندکس</h2>
	<p>نمایش به موتورهای جست‌وجو در وردپرس: <strong><?php echo get_option( 'blog_public' ) ? 'مجاز' : 'غیرفعال'; ?></strong>
	· <?php echo sa_seo_plugin_active() ? 'افزونهٔ سئو شناسایی شد؛ خروجی نهایی را بررسی کنید.' : 'سئوی داخلی قالب'; ?></p>
	<p>خروجی قالب: <?php
	$hooks = array( 'sa_seo_head' => 'متادیتا و نشانی اصلی', 'sa_schema_output' => 'دادهٔ ساختاریافته', 'sa_seo_robots' => 'دستورهای خزش' );
	foreach ( $hooks as $callback => $label ) {
		$hook = 'sa_seo_robots' === $callback ? 'wp_robots' : 'wp_head';
		echo esc_html( $label . ( false !== has_filter( $hook, $callback ) ? ' (ثبت‌شده) ' : ' (ثبت نشده) ' ) );
	}
	?> — ثبت تابع به معنی تأیید گوگل نیست.</p>
	<p>در ویرایش هر مقاله: عنوان و توضیح سئو، نشانی اصلی، منع ایندکس، اشتراک‌گذاری، پرسش‌ها و منابع.</p>
	<p><a class="button" href="<?php echo esc_url( admin_url( 'admin.php?page=sa-content-health' ) ); ?>">سلامت متن و ارجاع‌ها</a>
	<a class="button" href="<?php echo esc_url( home_url( '/robots.txt' ) ); ?>">robots.txt</a>
	<a class="button" href="<?php echo esc_url( get_sitemap_url( 'index' ) ); ?>">نقشهٔ سایت وردپرس</a>
	<a class="button" href="https://search.google.com/search-console">Search Console</a></p>
	<?php if ( current_user_can( 'manage_options' ) ) : ?>
	<details><summary>نگهداری و ابزارهای قدیمی</summary><ul>
		<?php foreach ( array( 'sa-guide-migrate' => 'مهاجرت و بازگشت راهنماها', 'sa-county-coverage' => 'پوشش شهرستان‌ها', 'sa-ready-articles' => 'آرشیو آمادهٔ دیدنی‌ها' ) as $slug => $label ) : ?>
			<li><a href="<?php echo esc_url( admin_url( 'admin.php?page=' . $slug ) ); ?>"><?php echo esc_html( $label ); ?></a></li>
		<?php endforeach; ?>
		<?php if ( class_exists( 'SA_County_Importer_Plugin' ) ) : ?>
		<li><a href="<?php echo esc_url( admin_url( 'tools.php?page=sa-city-importer' ) ); ?>">صف افزونهٔ قدیمی شهرستان (برای پیگیری قبلی)</a></li>
		<?php endif; ?>
		<li><a href="<?php echo esc_url( admin_url( 'edit.php?page=sa-ready-guides' ) ); ?>">آرشیو راهنماهای آماده</a></li>
	</ul></details>
	<?php endif;
}

add_action( 'admin_menu', function () {
	foreach ( array( 'sa-ready-articles', 'sa-guide-migrate', 'sa-county-coverage' ) as $slug ) {
		remove_submenu_page( 'sarzaminaryan', $slug );
	}
	remove_submenu_page( 'tools.php', 'sa-city-importer' );
	remove_submenu_page( 'edit.php?post_type=attraction', 'sa-ready-articles' );
	remove_submenu_page( 'edit.php', 'sa-ready-guides' );
	remove_submenu_page( 'edit.php?post_type=guide', 'sa-ready-guides' );
	add_submenu_page( 'sarzaminaryan', 'به‌روزرسانی مقاله', 'ورود مقاله (ZIP)', 'manage_options', 'sa-article-zip', 'sa_gp_zip_screen' );
}, 100 );
add_action( 'admin_head', function () {
	echo '<style>.wrap:is(.sa-media,.sa-health,.sa-dash){overflow-x:auto;overflow-wrap:anywhere}.wrap:is(.sa-media,.sa-health,.sa-dash) .widefat{min-width:38rem}</style>';
} );
add_action( 'wp_enqueue_scripts', function () {
	if ( is_page() ) {
		$post = get_queried_object();
		if ( is_page( array( 'contact', 'contact-us', 'tamaskhodmai' ) ) || false !== mb_strpos( get_the_title( $post ), 'تماس' ) || has_shortcode( $post->post_content, 'sa_contact_form' ) ) {
			wp_enqueue_style( 'cc-style', SA_CHILD_URI . 'assets/css/city-contrib.css', array(), SA_CHILD_VERSION );
		}
	}
}, 100 );

<?php
/** GeneratePress bridge for an existing Sarzamin Aryan installation. */
if ( ! defined( 'ABSPATH' ) ) { exit; }

// Do not re-seed terms/menus/pages or run the legacy content migrations on a theme switch.
remove_action( 'after_switch_theme', 'sa_after_switch_theme' );
remove_action( 'init', 'sa_maybe_run_setup', 99 );
remove_action( 'init', 'sa_maybe_upgrade', 100 );
remove_action( 'admin_init', 'sa_dashboard_ensure_page', 30 );

// v2.55.28 (owner report: 30 published RNK articles invisible under «۱۰۰ رنکینگ»):
// sa_maybe_upgrade is removed above on purpose, but that also removed the
// v2.55.27 retro-filing pass on the live GP site — the «۱۰۰ رنکینگ» term was
// never created, so sa_topic_url('100-rankings') stayed '' and the home/hub
// links fell back to the decorative /rankings/#sa-100-rankings anchor.
// Re-run ONLY that idempotent pass here, latched by sa_100rankings_filed_25528
// (the same key inc/activation.php uses on the legacy child).
function sa_gp_file_existing_rankings_25528() {
    if ( get_option( 'sa_100rankings_filed_25528' ) ) { return; }
    if ( ! function_exists( 'sa_topics_file_existing_rankings' ) ) { return; }
    sa_topics_file_existing_rankings();
    update_option( 'sa_100rankings_filed_25528', 1, false );
}
add_action( 'init', 'sa_gp_file_existing_rankings_25528', 100 );

/** Read only the previous theme's presentation settings, never operational credentials. */
function sa_gp_previous_mods() {
    $old = (array) get_option( 'theme_mods_sarzaminaryan-child', array() );
    $keys = explode( ' ', 'custom_logo nav_menu_locations sa_autolink sa_contact_email sa_default_og_image sa_education_category sa_education_nav_label sa_fa_digits sa_fa_digits_content sa_footer_about sa_footer_copyright sa_footer_credit sa_gate_mode sa_hide_missing_images sa_home_description sa_home_slogan sa_hero_text sa_search_placeholder sa_stat1_num sa_stat1_label sa_stat2_num sa_stat2_suffix sa_stat2_label sa_stat3_label sa_jalali sa_missing_image_label sa_og_cards sa_sec_city_title sa_sec_prov_title sa_show_attraction_image sa_show_county_image sa_show_featured_images sa_show_province_image sa_show_toc sa_toc_min' );
    foreach ( array_keys( $old ) as $key ) {
        if ( 0 === strpos( $key, 'sa_social_' ) ) { $keys[] = $key; }
    }
    return array_intersect_key( $old, array_flip( $keys ) );
}

// Only fill missing keys in the new stylesheet's own theme mods, once. No post or template assignment changes.
function sa_gp_inherit_settings() {
    if ( 'sa-gp-child' !== get_stylesheet() || get_theme_mod( 'sa_gp_initialized' ) ) { return; }
    $mods = (array) get_theme_mods();
    $old = sa_gp_previous_mods();
    if ( ! $old ) { return; }
    $menus = (array) ( $mods['nav_menu_locations'] ?? array() );
    $mods['nav_menu_locations'] = array_filter( $menus ) + (array) ( $old['nav_menu_locations'] ?? array() );
    $mods['sa_gp_initialized'] = 1;
    update_option( 'theme_mods_sa-gp-child', $mods + $old );
}
add_action( 'after_switch_theme', 'sa_gp_inherit_settings', 25 );

// Preserve legacy Additional CSS for display until the new stylesheet has its own CSS post.
function sa_gp_legacy_css( $css, $sheet ) {
    if ( 'sa-gp-child' === $sheet && '' === trim( $css ) && ! wp_get_custom_css_post( $sheet ) ) {
        return wp_get_custom_css( 'sarzaminaryan-child' );
    }
    return $css;
}
add_filter( 'wp_get_custom_css', 'sa_gp_legacy_css', 9, 2 );

// The child already renders its own complete HTML, menu, typography and responsive layout.
function sa_gp_layout() {
    remove_action( 'wp_head', 'generate_add_viewport', 1 );
    remove_action( 'wp', 'generate_smart_content_width' );
    remove_action( 'widgets_init', 'generate_widgets_init' );
    remove_filter( 'body_class', 'generate_body_classes' );
    remove_filter( "excerpt_more", "generate_excerpt_more" );
    remove_filter( "the_content_more_link", "generate_content_more" );
    remove_filter( "get_the_archive_title", "generate_filter_the_archive_title" );
    remove_filter( "nav_menu_item_title", "generate_dropdown_icon_to_menu_link" );
    remove_filter( "nav_menu_link_attributes", "generate_set_menu_item_link_attributes" );
    remove_filter( "wp_nav_menu_items", "generate_menu_search_icon" );
    remove_action( 'wp_enqueue_scripts', 'generate_scripts' );
    remove_action( 'wp_enqueue_scripts', 'generate_enqueue_dynamic_css', 50 );
    remove_action( 'wp_enqueue_scripts', 'generate_enqueue_google_fonts', 0 );
    remove_action( 'wp_footer', 'generate_do_search_modal' );
    remove_action( 'wp_footer', 'generate_clone_sidebar_navigation' );
    remove_action( 'wp_footer', 'generate_do_a11y_scripts' );
    if ( is_callable( array( 'GeneratePress_Typography', 'get_instance' ) ) ) {
        remove_action( 'wp_enqueue_scripts', array( GeneratePress_Typography::get_instance(), 'enqueue_google_fonts' ) );
    }
    set_post_thumbnail_size( 1200, 675, true );
    add_image_size( 'sarzaminaryan-card', 600, 338, true );
    add_theme_support( 'wp-block-styles' );
    add_editor_style( array( 'assets/css/fonts.css', 'assets/css/editor-style.css' ) );
}
add_action( 'after_setup_theme', 'sa_gp_layout', 15 );
function sa_gp_sidebar() {
    register_sidebar( array( 'id'=>'sidebar-1', 'name'=>'ستون کناری', 'before_widget'=>'<section id="%1$s" class="widget %2$s">', 'after_widget'=>'</section>', 'before_title'=>'<h2 class="widget-title">', 'after_title'=>'</h2>' ) );
}
add_action( 'widgets_init', 'sa_gp_sidebar' );
function sa_gp_body_classes( $classes ) {
    if ( ! is_singular() ) { $classes[] = 'hfeed'; }
    if ( ! is_active_sidebar( 'sidebar-1' ) ) { $classes[] = 'no-sidebar'; }
    return array_unique( $classes );
}
add_filter( 'body_class', 'sa_gp_body_classes', 12 );
function sa_gp_assets() {
    $uri = SA_CHILD_URI . 'assets/';
    wp_enqueue_style( 'sarzaminaryan-fonts', $uri . 'css/fonts.css', array(), SA_CHILD_VERSION );
    wp_enqueue_style( 'sarzaminaryan-main', $uri . 'css/main.css', array( 'sarzaminaryan-fonts' ), SA_CHILD_VERSION );
    wp_style_add_data( 'sarzaminaryan-main', 'rtl', true );
    wp_enqueue_style( 'sarzaminaryan-style', get_stylesheet_uri(), array( 'sarzaminaryan-main' ), SA_CHILD_VERSION );
    wp_enqueue_script( 'sarzaminaryan-main', $uri . 'js/main.js', array(), SA_CHILD_VERSION, array( 'in_footer'=>true, 'strategy'=>'defer' ) );
    if ( is_singular() && comments_open() && get_option( 'thread_comments' ) ) { wp_enqueue_script( 'comment-reply' ); }
}
add_action( 'wp_enqueue_scripts', 'sa_gp_assets', 10 );
function sa_gp_regular_font() {
    if ( file_exists( SA_CHILD_DIR . 'assets/fonts/fa/Vazirmatn-Variable.woff2' ) ) {
        return; // فاز ۴: قلم متغیر را functions.php (sa_child_preload_bold_font) preload می‌کند.
    }
    printf( '<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>' . "\n", esc_url( SA_CHILD_URI . 'assets/fonts/fa/Vazirmatn-Regular.woff2' ) );
}
add_action( 'wp_head', 'sa_gp_regular_font', 1 );

/** Legacy articles have absolute image URLs. Relocate only bundled assets at render time. */
function sa_gp_article_assets( $html ) {
    if ( false === strpos( $html, '/sarzaminaryan-child/assets/' ) ) { return $html; }
    $from = array(
        'https://sarzaminaryan.ir/wp-content/themes/sarzaminaryan-child/assets/',
        trailingslashit( get_theme_root_uri( 'sarzaminaryan-child' ) ) . 'sarzaminaryan-child/assets/',
    );
    return str_replace( $from, esc_url_raw( SA_CHILD_URI . 'assets/' ), $html );
}
add_filter( 'the_content', 'sa_gp_article_assets', 8 );

// Cards read the first image directly from raw post_content, bypassing the_content.
function sa_gp_card_assets( $url, $original, $context ) {
    if ( 'display' !== $context || 0 !== strpos( $url, 'https://sarzaminaryan.ir/wp-content/themes/sarzaminaryan-child/assets/' ) ) {
        return $url;
    }
    return esc_url( SA_CHILD_URI . 'assets/' ) . substr( $url, strlen( 'https://sarzaminaryan.ir/wp-content/themes/sarzaminaryan-child/assets/' ) );
}
add_filter( 'clean_url', 'sa_gp_card_assets', 10, 3 );

require_once __DIR__ . '/visit-guide.php';
require_once __DIR__ . '/visit-ratings.php';

// No updater hooks, file checks or network calls on public requests.
if ( is_admin() && ! wp_doing_ajax() ) {
	require_once __DIR__ . '/gp-delta.php';
}

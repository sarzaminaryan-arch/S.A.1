<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Admin settings class.
 */
class WP_PE_Admin_Settings {

	/**
	 * Get tabs.
	 *
	 * @return array<string, string>
	 */
	public static function get_tabs(): array {
		return array(
			'posts'    => __( 'نوشته‌ها', 'wp-persian-extractor' ),
			'pages'    => __( 'برگه‌ها', 'wp-persian-extractor' ),
			'postmeta' => __( 'فیلدهای سفارشی', 'wp-persian-extractor' ),
			'users'    => __( 'کاربران', 'wp-persian-extractor' ),
			'comments' => __( 'دیدگاه‌ها', 'wp-persian-extractor' ),
			'links'    => __( 'لینک‌ها', 'wp-persian-extractor' ),
			'seo'      => __( 'سئو', 'wp-persian-extractor' ),
		);
	}

	/**
	 * Get active tab.
	 *
	 * @return string
	 */
	public static function get_active_tab(): string {
		$tabs = self::get_tabs();
		$tab  = 'posts';

		if ( isset( $_GET['tab'] ) && is_string( $_GET['tab'] ) ) {
			$tab = sanitize_text_field( wp_unslash( $_GET['tab'] ) );
		}

		if ( ! isset( $tabs[ $tab ] ) ) {
			$tab = 'posts';
		}

		return $tab;
	}

	/**
	 * Register settings with Settings API.
	 */
	public static function register_settings(): void {
		register_setting(
			'wp_pe_settings_group',
			'wp_pe_settings',
			array(
				'sanitize_callback' => array( __CLASS__, 'sanitize_settings' ),
				'default'           => array(),
			)
		);
	}

	/**
	 * Sanitize settings: only save active tab.
	 *
	 * @param mixed $input Raw input.
	 * @return array
	 */
	public static function sanitize_settings( $input ): array {
		$current = get_option( 'wp_pe_settings', array() );
		if ( ! is_array( $current ) ) {
			$current = array();
		}

		if ( ! is_array( $input ) ) {
			return $current;
		}

		$active_tab = 'posts';
		if ( isset( $input['active_tab'] ) && is_string( $input['active_tab'] ) ) {
			$active_tab = sanitize_text_field( wp_unslash( $input['active_tab'] ) );
		}

		$tabs = self::get_tabs();
		if ( ! isset( $tabs[ $active_tab ] ) ) {
			$active_tab = 'posts';
		}

		$tab_data = array();
		if ( isset( $input[ $active_tab ] ) && is_array( $input[ $active_tab ] ) ) {
			foreach ( $input[ $active_tab ] as $key => $value ) {
				$safe_key = sanitize_key( $key );
				if ( is_array( $value ) ) {
					$unslashed = wp_unslash( $value );
					$tab_data[ $safe_key ] = array_map( 'sanitize_text_field', $unslashed );
				} elseif ( is_string( $value ) ) {
					$tab_data[ $safe_key ] = sanitize_text_field( wp_unslash( $value ) );
				} else {
					$tab_data[ $safe_key ] = sanitize_text_field( (string) $value );
				}
			}
		}

		$current[ $active_tab ] = $tab_data;

		return $current;
	}

	/**
	 * Render settings page.
	 */
	public static function render_page(): void {
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_die( esc_html__( 'شما مجوز دسترسی به این صفحه را ندارید.', 'wp-persian-extractor' ) );
		}

		$tabs       = self::get_tabs();
		$active_tab = self::get_active_tab();
		$settings   = get_option( 'wp_pe_settings', array() );

		if ( ! is_array( $settings ) ) {
			$settings = array();
		}

		include WP_PE_PATH . 'admin/views/settings-page.php';
	}

	/**
	 * Enqueue admin assets.
	 *
	 * @param string $hook_suffix Hook suffix.
	 */
	public static function enqueue_assets( $hook_suffix ): void {
		if ( 'toplevel_page_wp-persian-extractor' !== $hook_suffix ) {
			return;
		}

		wp_enqueue_style(
			'wp-pe-admin',
			WP_PE_URL . 'admin/css/admin.css',
			array(),
			WP_PE_VERSION
		);

		wp_enqueue_script(
			'wp-pe-admin',
			WP_PE_URL . 'assets/js/admin.js',
			array(),
			WP_PE_VERSION,
			true
		);
	}

	/**
	 * Add RTL classes to the plugin admin page body only.
	 *
	 * @param string $classes Body classes.
	 * @return string
	 */
	public static function add_body_class( $classes ): string {
		$classes = is_string( $classes ) ? $classes : '';
		$screen  = get_current_screen();

		if ( ! $screen || 'toplevel_page_wp-persian-extractor' !== $screen->id ) {
			return $classes;
		}

		return trim( $classes . ' rtl wp-pe-rtl' );
	}
}

<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Admin settings and export form data.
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

	public static function get_active_tab(): string {
		$tabs = self::get_tabs();
		$tab  = 'posts';

		if ( isset( $_GET['tab'] ) && is_string( $_GET['tab'] ) ) {
			$tab = sanitize_key( wp_unslash( $_GET['tab'] ) );
		}
		return isset( $tabs[ $tab ] ) ? $tab : 'posts';
	}

	public static function register_settings(): void {
		register_setting(
			'wp_pe_settings_group',
			'wp_pe_settings',
			array(
				'sanitize_callback' => array( __CLASS__, 'sanitize_settings' ),
				'default'           => array( 'csv_delimiter' => ',' ),
			)
		);
	}

	/**
	 * Sanitize the global delimiter and, when submitted, only the active tab.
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

		if ( ! isset( $current['csv_delimiter'] ) ) {
			$current['csv_delimiter'] = ',';
		}
		if ( isset( $input['csv_delimiter'] ) && is_scalar( $input['csv_delimiter'] ) ) {
			$current['csv_delimiter'] = ';' === wp_unslash( (string) $input['csv_delimiter'] ) ? ';' : ',';
		}

		$active_tab = 'posts';
		if ( isset( $input['active_tab'] ) && is_string( $input['active_tab'] ) ) {
			$active_tab = sanitize_key( wp_unslash( $input['active_tab'] ) );
		}
		$tabs = self::get_tabs();
		if ( ! isset( $tabs[ $active_tab ] ) ) {
			$active_tab = 'posts';
		}

		if ( isset( $input[ $active_tab ] ) && is_array( $input[ $active_tab ] ) ) {
			$current[ $active_tab ] = self::sanitize_array( $input[ $active_tab ] );
			if ( isset( $current[ $active_tab ]['fields'] ) && is_array( $current[ $active_tab ]['fields'] ) ) {
				$fields = array();
				foreach ( $current[ $active_tab ]['fields'] as $field ) {
					if ( is_scalar( $field ) ) {
						$field = sanitize_key( (string) $field );
						if ( '' !== $field ) {
							$fields[] = $field;
						}
					}
				}
				$current[ $active_tab ]['fields'] = array_values( array_unique( $fields ) );
			}
		}

		return $current;
	}

	/**
	 * Recursively sanitize keys and scalar values without array-to-string notices.
	 *
	 * @return array<string, mixed>
	 */
	private static function sanitize_array( array $input ): array {
		$clean = array();
		foreach ( $input as $key => $value ) {
			if ( ! is_scalar( $key ) ) {
				continue;
			}
			$key = sanitize_key( wp_unslash( (string) $key ) );
			if ( '' === $key ) {
				continue;
			}
			if ( is_array( $value ) ) {
				$clean[ $key ] = self::sanitize_array( $value );
			} elseif ( is_scalar( $value ) ) {
				$clean[ $key ] = sanitize_text_field( wp_unslash( (string) $value ) );
			}
		}
		return $clean;
	}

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

		$manager       = WP_PE_Plugin::instance()->get_extract_manager();
		$all_fields    = $manager->get_all_fields();
		$field_labels  = method_exists( $manager, 'get_field_labels' ) ? $manager->get_field_labels() : array();
		$active_fields = isset( $all_fields[ $active_tab ] ) && is_array( $all_fields[ $active_tab ] ) ? $all_fields[ $active_tab ] : array();
		$tab_settings  = isset( $settings[ $active_tab ] ) && is_array( $settings[ $active_tab ] ) ? $settings[ $active_tab ] : array();
		$selected_fields = isset( $tab_settings['fields'] ) && is_array( $tab_settings['fields'] ) ? $tab_settings['fields'] : array();
		$filters         = isset( $tab_settings['filters'] ) && is_array( $tab_settings['filters'] ) ? $tab_settings['filters'] : array();
		$csv_delimiter   = isset( $settings['csv_delimiter'] ) && ';' === $settings['csv_delimiter'] ? ';' : ',';

		$analysis_preview        = null;
		$analysis_error          = '';
		$analysis_selected_types = array_keys( $tabs );
		if ( isset( $_GET['preview'] ) && is_scalar( $_GET['preview'] ) && '1' === sanitize_key( wp_unslash( (string) $_GET['preview'] ) ) ) {
			check_admin_referer( 'wp_pe_preview_result', 'preview_nonce' );
			$user_id = function_exists( 'get_current_user_id' ) ? (int) get_current_user_id() : 0;
			$preview = $user_id > 0 ? get_transient( 'wp_pe_analysis_preview_' . $user_id ) : false;
			if ( is_array( $preview ) && isset( $preview['summary'] ) && is_array( $preview['summary'] ) ) {
				$analysis_preview = $preview;
				$preview_tab      = isset( $preview['active_tab'] ) && is_scalar( $preview['active_tab'] ) ? sanitize_key( (string) $preview['active_tab'] ) : '';
				if ( $preview_tab === $active_tab ) {
					if ( isset( $preview['fields'] ) && is_array( $preview['fields'] ) ) {
						$selected_fields = array();
						foreach ( $preview['fields'] as $field ) {
							if ( is_scalar( $field ) ) {
								$field = sanitize_key( (string) $field );
								if ( '' !== $field ) {
									$selected_fields[] = $field;
								}
							}
						}
					}
					if ( isset( $preview['filters'] ) && is_array( $preview['filters'] ) ) {
						$filters = self::sanitize_array( $preview['filters'] );
					}
				}
				if ( isset( $preview['types'] ) && is_array( $preview['types'] ) ) {
					$preview_types = array();
					foreach ( $preview['types'] as $type ) {
						if ( is_scalar( $type ) ) {
							$type = sanitize_key( (string) $type );
							if ( isset( $tabs[ $type ] ) ) {
								$preview_types[] = $type;
							}
						}
					}
					$analysis_selected_types = array_values( array_unique( $preview_types ) );
				}
			} else {
				$analysis_error = __( 'پیش‌نمایش تحلیل منقضی شده یا یافت نشد. لطفاً دوباره «پیش‌نمایش تحلیل» را بزنید.', 'wp-persian-extractor' );
			}
		}

		$exporter_warning = class_exists( 'WP_PE_Exporter_Helper' ) ? WP_PE_Exporter_Helper::consume_warning() : '';
		include WP_PE_PATH . 'admin/views/settings-page.php';
	}

	/**
	 * Enqueue admin assets only on the plugin screen.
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

<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Main plugin class.
 */
class WP_PE_Plugin {

	/**
	 * Singleton instance.
	 *
	 * @var WP_PE_Plugin|null
	 */
	private static ?WP_PE_Plugin $instance = null;

	/**
	 * Get singleton instance.
	 *
	 * @return WP_PE_Plugin
	 */
	public static function instance(): WP_PE_Plugin {
		if ( null === self::$instance ) {
			self::$instance = new self();
		}
		return self::$instance;
	}

	/**
	 * Constructor.
	 */
	private function __construct() {
		$this->load_dependencies();
		$this->init_hooks();
	}

	/**
	 * Load dependencies.
	 */
	private function load_dependencies(): void {
		require_once WP_PE_PATH . 'includes/class-admin-settings.php';
	}

	/**
	 * Init hooks.
	 */
	private function init_hooks(): void {
		add_action( 'admin_menu', array( $this, 'add_admin_menu' ) );
		add_action( 'admin_init', array( 'WP_PE_Admin_Settings', 'register_settings' ) );
		add_action( 'admin_enqueue_scripts', array( 'WP_PE_Admin_Settings', 'enqueue_assets' ) );
		add_filter( 'admin_body_class', array( 'WP_PE_Admin_Settings', 'add_body_class' ) );
	}

	/**
	 * Add admin menu.
	 */
	public function add_admin_menu(): void {
		add_menu_page(
			__( 'استخراج داده‌های سایت', 'wp-persian-extractor' ),
			__( 'استخراج داده‌های سایت', 'wp-persian-extractor' ),
			'manage_options',
			'wp-persian-extractor',
			array( 'WP_PE_Admin_Settings', 'render_page' ),
			'dashicons-database',
			30
		);
	}

	/**
	 * Plugin activation: create logs table.
	 */
	public static function activate(): void {
		global $wpdb;

		require_once ABSPATH . 'wp-admin/includes/upgrade.php';

		$table_name      = $wpdb->prefix . 'wp_pe_logs';
		$charset_collate = $wpdb->get_charset_collate();

		$sql = "CREATE TABLE {$table_name} (
			id BIGINT(20) UNSIGNED NOT NULL AUTO_INCREMENT,
			user_id BIGINT(20) UNSIGNED NOT NULL DEFAULT 0,
			action VARCHAR(100) NOT NULL DEFAULT '',
			payload LONGTEXT NULL,
			created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
			PRIMARY KEY  (id),
			KEY user_id (user_id),
			KEY action (action),
			KEY created_at (created_at)
		) {$charset_collate};";

		dbDelta( $sql );
	}
}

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

	private WP_PE_Extract_Manager $extract_manager;
	private WP_PE_Export_Handler $export_handler;
	private WP_PE_Rest_Auth $rest_auth;
	private WP_PE_Rest_Controller $rest_controller;

	/**
	 * Get singleton instance.
	 */
	public static function instance(): WP_PE_Plugin {
		if ( null === self::$instance ) {
			self::$instance = new self();
		}
		return self::$instance;
	}

	private function __construct() {
		$this->load_dependencies();
		$this->extract_manager = new WP_PE_Extract_Manager();
		$this->export_handler  = new WP_PE_Export_Handler( $this->extract_manager );
		$this->rest_auth       = new WP_PE_Rest_Auth( $this->extract_manager );
		$this->rest_controller = new WP_PE_Rest_Controller( $this->extract_manager, $this->export_handler, $this->rest_auth );
		$this->init_hooks();
	}

	/**
	 * Load dependencies and discover extractor/exporter classes.
	 */
	private function load_dependencies(): void {
		require_once WP_PE_PATH . 'includes/extractors/interface-extractor.php';

		$extractor_files = glob( WP_PE_PATH . 'includes/extractors/class-*.php' );
		if ( is_array( $extractor_files ) ) {
			sort( $extractor_files );
			foreach ( $extractor_files as $extractor_file ) {
				require_once $extractor_file;
			}
		}
		require_once WP_PE_PATH . 'includes/class-extract-manager.php';

		require_once WP_PE_PATH . 'includes/exporters/interface-exporter.php';
		$exporter_files = glob( WP_PE_PATH . 'includes/exporters/class-*.php' );
		if ( is_array( $exporter_files ) ) {
			sort( $exporter_files );
			foreach ( $exporter_files as $exporter_file ) {
				require_once $exporter_file;
			}
		}

		require_once WP_PE_PATH . 'includes/class-analyzer.php';
		require_once WP_PE_PATH . 'includes/class-export-handler.php';
		require_once WP_PE_PATH . 'includes/rest/class-rest-auth.php';
		require_once WP_PE_PATH . 'includes/rest/class-rest-controller.php';
		require_once WP_PE_PATH . 'includes/class-admin-settings.php';
	}

	private function init_hooks(): void {
		add_action( 'admin_menu', array( $this, 'add_admin_menu' ) );
		add_action( 'admin_init', array( 'WP_PE_Admin_Settings', 'register_settings' ) );
		add_action( 'admin_enqueue_scripts', array( 'WP_PE_Admin_Settings', 'enqueue_assets' ) );
		add_action( 'admin_post_wp_pe_export', array( $this->export_handler, 'handle_admin_export' ) );
		add_action( 'rest_api_init', array( $this->rest_controller, 'register_routes' ) );
		add_filter( 'rest_post_dispatch', array( $this->rest_controller, 'log_request' ), 10, 3 );
		add_filter( 'rest_pre_serve_request', array( $this->rest_controller, 'serve_binary' ), 10, 4 );
		add_filter( 'admin_body_class', array( 'WP_PE_Admin_Settings', 'add_body_class' ) );
	}

	public function get_extract_manager(): WP_PE_Extract_Manager {
		return $this->extract_manager;
	}

	public function get_export_handler(): WP_PE_Export_Handler {
		return $this->export_handler;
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

<?php
/**
 * Plugin Name:       WP Persian Extractor
 * Plugin URI:        https://sarzaminaryan.ir
 * Description:       استخراج داده‌های سایت وردپرسی فارسی با انتخاب نوع داده و فیلدها، تحلیل آماری و خروجی CSV، JSON، XLSX و PDF.
 * Version:           0.1.0
 * Requires at least: 6.4
 * Tested up to:      6.7
 * Requires PHP:      8.1
 * Author:            Sarzamin Aryan
 * Author URI:        https://sarzaminaryan.ir
 * License:           GPL-2.0-or-later
 * License URI:       https://www.gnu.org/licenses/gpl-2.0.html
 * Text Domain:       wp-persian-extractor
 * Domain Path:       /languages
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'WP_PE_VERSION', '0.1.0' );
define( 'WP_PE_PATH', plugin_dir_path( __FILE__ ) );
define( 'WP_PE_URL', plugin_dir_url( __FILE__ ) );

require_once WP_PE_PATH . 'includes/class-plugin.php';

register_activation_hook( __FILE__, array( 'WP_PE_Plugin', 'activate' ) );

add_action( 'init', 'wp_pe_load_textdomain' );

/**
 * Load plugin text domain.
 */
function wp_pe_load_textdomain() {
	load_plugin_textdomain(
		'wp-persian-extractor',
		false,
		dirname( plugin_basename( __FILE__ ) ) . '/languages'
	);
}

add_action(
	'plugins_loaded',
	function () {
		WP_PE_Plugin::instance();
	}
);

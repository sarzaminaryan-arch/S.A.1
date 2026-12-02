<?php
/**
 * حذف افزونه: فقط گزینه‌های خود افزونه (پشتیبان‌ها، گزارش‌ها و وضعیت) پاک می‌شود.
 * هیچ نوشته‌ای دست نمی‌خورد؛ پس از حذف، بازگردانی پشتیبان‌ها دیگر ممکن نیست.
 *
 * @package SA_Refs_Tables_Fix
 */

if ( ! defined( 'WP_UNINSTALL_PLUGIN' ) ) {
	exit;
}

global $wpdb;

foreach ( array( 'sa_rt_report_last', 'sa_rt_rollback_last' ) as $opt ) {
	delete_option( $opt );
}
$names = $wpdb->get_col( // phpcs:ignore WordPress.DB.DirectDatabaseQuery.DirectQuery, WordPress.DB.DirectDatabaseQuery.NoCaching -- پاک‌سازی گزینه‌های خودِ افزونه هنگام حذف.
	"SELECT option_name FROM {$wpdb->options} WHERE option_name LIKE 'sa\\_rt\\_backup\\_%' OR option_name LIKE 'sa\\_rt\\_report\\_%'"
);
foreach ( (array) $names as $name ) {
	delete_option( $name );
}

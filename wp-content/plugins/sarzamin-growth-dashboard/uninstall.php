<?php
/**
 * حذف داده‌های افزونه هنگام حذف کامل از پیشخوان.
 *
 * @package Sarzamin_Growth_Report
 */

if (!defined('WP_UNINSTALL_PLUGIN')) {
    exit;
}

delete_option('sa_gr_snapshot');
delete_option('sa_gr_snapshot_meta');
delete_option('sa_gr_options');

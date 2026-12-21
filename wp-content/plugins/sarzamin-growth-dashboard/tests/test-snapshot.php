<?php
/**
 * تست مستقل اسکیما/تنظیمات/ذخیرهٔ اسنپ‌شات (بدون وردپرس):
 *   php wp-content/plugins/sarzamin-growth-dashboard/tests/test-snapshot.php
 *
 * خروجی مورد انتظار: ALL TESTS PASSED
 *
 * @package Sarzamin_Growth_Report
 */

error_reporting(E_ALL);

if (!defined('ABSPATH')) {
    define('ABSPATH', dirname(__DIR__) . '/');
}
if (!defined('DAY_IN_SECONDS')) {
    define('DAY_IN_SECONDS', 86400);
}

$GLOBALS['__sa_gr_options'] = [];
$GLOBALS['__sa_gr_transients'] = [];

function sa_gr_t_assert($condition, $message) {
    if (!$condition) {
        echo "FAIL: {$message}\n";
        exit(1);
    }
    echo "ok - {$message}\n";
}

// --- استاب‌های حداقلی وردپرس (فقط برای بارگذاری افزونه؛ رفتار شبکه/نمایشی تست نمی‌شود) ---
function add_action(...$args) { return true; }
function add_filter(...$args) { return true; }
function add_submenu_page(...$args) { return true; }
function add_options_page(...$args) { return true; }
function register_setting(...$args) { return true; }
function current_user_can($cap) { return 'manage_options' === $cap; }
function get_current_user_id() { return 1; }
function plugin_basename($file) { return basename(dirname($file)) . '/' . basename($file); }
function plugin_dir_path($file) { return dirname($file) . '/'; }
function plugin_dir_url($file) { return 'https://example.test/wp-content/plugins/' . basename(dirname($file)) . '/'; }
function admin_url($path = '') { return 'https://example.test/wp-admin/' . $path; }
function get_option($key) { return isset($GLOBALS['__sa_gr_options'][$key]) ? $GLOBALS['__sa_gr_options'][$key] : false; }
function update_option($key, $value, $autoload = null) { $GLOBALS['__sa_gr_options'][$key] = $value; return true; }
function delete_option($key) { unset($GLOBALS['__sa_gr_options'][$key]); return true; }
function set_transient($key, $value, $ttl = 0) { $GLOBALS['__sa_gr_transients'][$key] = $value; return true; }
function get_transient($key) { return isset($GLOBALS['__sa_gr_transients'][$key]) ? $GLOBALS['__sa_gr_transients'][$key] : false; }
function delete_transient($key) { unset($GLOBALS['__sa_gr_transients'][$key]); return true; }
function esc_url_raw($url) { return is_string($url) ? trim($url) : ''; }
function esc_url($url) { return is_string($url) ? trim($url) : ''; }
function esc_attr($text) { return htmlspecialchars((string) $text, ENT_QUOTES, 'UTF-8'); }
function esc_html($text) { return htmlspecialchars((string) $text, ENT_QUOTES, 'UTF-8'); }
function wp_unslash($value) { return is_string($value) ? stripslashes($value) : $value; }
function wp_json_encode($data, $flags = 0) { return json_encode($data, $flags); }
function absint($maybeint) { return abs((int) $maybeint); }
function sanitize_text_field($str) { return is_string($str) ? trim($str) : ''; }
function sanitize_file_name($filename) { return preg_replace('/[^A-Za-z0-9._-]/', '_', (string) $filename); }

require_once dirname(__DIR__) . '/sarzamin-growth-dashboard.php';

$cls = 'Sarzamin_Growth_Report_Dashboard';
$validate = new ReflectionMethod($cls, 'validate_snapshot');
$validate->setAccessible(true);
$report_data = new ReflectionMethod($cls, 'report_data');
$report_data->setAccessible(true);
$sanitize = new ReflectionMethod($cls, 'sanitize_options');
$sanitize->setAccessible(true);
$store = new ReflectionMethod($cls, 'store_snapshot');
$store->setAccessible(true);

// ۱) baseline همراه: اسکیما و دامنه درست و از مسیر فایل خوانده می‌شود.
$bundled_path = dirname(__DIR__) . '/data/snapshot.json';
sa_gr_t_assert(is_readable($bundled_path), 'data/snapshot.json exists');
$bundled = json_decode((string) file_get_contents($bundled_path), true);
sa_gr_t_assert(is_array($bundled), 'bundled snapshot is valid JSON');
list($valid, $reason) = $validate->invoke(null, $bundled);
sa_gr_t_assert(true === $valid, 'bundled snapshot passes validate_snapshot (' . $reason . ')');

$data = $report_data->invoke(null);
sa_gr_t_assert(is_array($data) && !empty($data['summary']), 'report_data returns bundled summary');
sa_gr_t_assert(isset($data['_snapshot']['source']) && 'bundled' === $data['_snapshot']['source'], 'default source is bundled');
sa_gr_t_assert(isset($data['pages']) && 7 === count($data['pages']), 'bundled pages count is 7');

// ۲) رد دامنهٔ اشتباه و دادهٔ رازدار.
$bad_domain = $bundled;
$bad_domain['domain'] = 'evil.example';
list($valid, $reason) = $validate->invoke(null, $bad_domain);
sa_gr_t_assert(false === $valid && 'domain' === $reason, 'wrong domain rejected');

$bad_secret = $bundled;
$bad_secret['note'] = "-----BEGIN PRIVATE KEY-----\nabc\n-----END PRIVATE KEY-----";
list($valid, $reason) = $validate->invoke(null, $bad_secret);
sa_gr_t_assert(false === $valid && 'secret_shaped' === $reason, 'secret-shaped snapshot rejected');

$bad_schema = $bundled;
$bad_schema['schema'] = 99;
list($valid, $reason) = $validate->invoke(null, $bad_schema);
sa_gr_t_assert(false === $valid && 'schema' === $reason, 'unknown schema rejected');

// ۳) sanitize تنظیمات: فقط فید همین مخزن و کهنگی بین ۱ تا ۹۰.
$clean = $sanitize->invoke(null, ['feed_url' => 'https://evil.example/feed', 'stale_days' => 999]);
sa_gr_t_assert(false !== strpos($clean['feed_url'], 'api.github.com/repos/sarzaminaryan-arch/S.A.1/'), 'foreign feed URL reset to default');
sa_gr_t_assert(90 === (int) $clean['stale_days'], 'stale_days clamped to 90');

$clean2 = $sanitize->invoke(null, ['feed_url' => 'https://api.github.com/repos/sarzaminaryan-arch/S.A.1/releases/tags/growth-data-latest', 'stale_days' => 5]);
sa_gr_t_assert(5 === (int) $clean2['stale_days'], 'valid stale_days kept');

// ۴) ذخیرهٔ اسنپ‌شات تازه منابع را عوض می‌کند؛ حذف برمی‌گرداند به bundled.
$mini = [
    'schema'       => 1,
    'domain'       => 'sarzaminaryan.ir',
    'generated_at' => '2026-12-21',
    'summary'      => [['label' => 'تست', 'display' => '۱', 'note' => '', 'tone' => 'teal']],
    'pages'        => [['name' => 'تست', 'path' => '/city/test/', 'clicks' => 1, 'impressions' => 2, 'ctr' => 50.0, 'position' => 1.0]],
];
$store->invoke(null, $mini, 'github', 'https://example.test/snapshot.json');
list($valid, $reason) = $validate->invoke(null, get_option('sa_gr_snapshot'));
sa_gr_t_assert(true === $valid, 'stored snapshot is valid');
$data2 = $report_data->invoke(null);
sa_gr_t_assert('github' === $data2['_snapshot']['source'], 'stored snapshot wins over bundled');
sa_gr_t_assert(0 === (int) $data2['_snapshot']['age_days'], 'fresh snapshot age is 0 days today');

delete_option('sa_gr_snapshot');
delete_option('sa_gr_snapshot_meta');
$data3 = $report_data->invoke(null);
sa_gr_t_assert('bundled' === $data3['_snapshot']['source'], 'reset falls back to bundled');

echo "ALL TESTS PASSED\n";

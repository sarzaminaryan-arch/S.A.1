<?php
/**
 * Plugin Name: Sarzamin Aryan Growth Report
 * Description: گزارش فقط‌خواندنی و مدیر-فقطِ عملکرد جست‌وجو (GSC/GA4/Bing) بر پایهٔ اسنپ‌شات تجمیعی؛ داده از گیت‌هاب یا فایل JSON به‌روز می‌شود.
 * Version: 1.1.0
 * Requires at least: 6.0
 * Requires PHP: 7.4
 * Text Domain: sarzamin-growth-report
 *
 * v1.1.0 (2026-12-21): داده از رشتهٔ ثابت داخل PHP به data/snapshot.json +
 * گزینهٔ وردپرس منتقل شد؛ صفحهٔ تنظیمات، دکمهٔ «دریافت آخرین داده از
 * گیت‌هاب» (ریلیز growth-data-latest مخزن S.A.1، بدون هیچ secret در سایت)،
 * ایمپورت دستی JSON و هشدار کهنگی داده اضافه شد. کلیدهای API هرگز در
 * وردپرس ذخیره نمی‌شوند؛ آن‌ها فقط GitHub Actions Secrets هستند.
 */

defined('ABSPATH') || exit;

if (is_readable(__DIR__ . '/includes/class-sa-github-plugin-updater.php')) {
    require_once __DIR__ . '/includes/class-sa-github-plugin-updater.php';
}

final class Sarzamin_Growth_Report_Dashboard {
    private const VERSION = '1.1.0';
    private const WIDGET_ID = 'sarzamin_growth_report_widget';
    private const PAGE_SLUG = 'sarzamin-growth-report';
    private const SETTINGS_SLUG = 'sa-growth-report-settings';
    private const OPTION_SNAPSHOT = 'sa_gr_snapshot';
    private const OPTION_META = 'sa_gr_snapshot_meta';
    private const OPTION_SETTINGS = 'sa_gr_options';
    private const OPTION_GROUP = 'sa_gr_group';
    private const FEED_DEFAULT_URL = 'https://api.github.com/repos/sarzaminaryan-arch/S.A.1/releases/tags/growth-data-latest';
    private const ASSET_NAME = 'snapshot.json';
    private const MAX_SNAPSHOT_BYTES = 2097152; // 2 MB

    public static function boot(): void {
        add_action('wp_dashboard_setup', [__CLASS__, 'register_dashboard_widget']);
        add_action('admin_menu', [__CLASS__, 'register_pages']);
        add_action('admin_enqueue_scripts', [__CLASS__, 'enqueue_assets']);
        add_action('admin_init', [__CLASS__, 'register_settings']);
        add_action('admin_post_sa_gr_refresh', [__CLASS__, 'handle_refresh']);
        add_action('admin_post_sa_gr_import', [__CLASS__, 'handle_import']);
        add_action('admin_post_sa_gr_reset', [__CLASS__, 'handle_reset']);
        add_action('admin_notices', [__CLASS__, 'render_notice']);
        add_filter(
            'plugin_action_links_' . plugin_basename(__FILE__),
            [__CLASS__, 'plugin_action_links']
        );

        if (class_exists('SA_GitHub_Plugin_Updater')) {
            SA_GitHub_Plugin_Updater::register([
                'plugin_file' => plugin_basename(__FILE__),
                'slug'        => 'sarzamin-growth-dashboard',
                'tag_prefix'  => 'growth-dashboard-v',
                'version'     => self::VERSION,
                'name'        => 'گزارش رشد سرزمین آریان',
            ]);
        }
    }

    private static function can_view(): bool {
        return current_user_can('manage_options');
    }

    private static function default_settings(): array {
        return [
            'feed_url'   => self::FEED_DEFAULT_URL,
            'stale_days' => 10,
        ];
    }

    private static function settings(): array {
        $saved = get_option(self::OPTION_SETTINGS);
        $settings = self::default_settings();
        if (is_array($saved)) {
            $settings = array_merge($settings, $saved);
        }
        return $settings;
    }

    public static function plugin_action_links(array $links): array {
        if (!self::can_view()) {
            return $links;
        }
        $settings_url = admin_url('options-general.php?page=' . self::SETTINGS_SLUG);
        array_unshift($links, '<a href="' . esc_url($settings_url) . '">تنظیمات</a>');
        return $links;
    }

    public static function register_settings(): void {
        register_setting(
            self::OPTION_GROUP,
            self::OPTION_SETTINGS,
            [
                'type'              => 'array',
                'sanitize_callback' => [__CLASS__, 'sanitize_options'],
                'default'           => self::default_settings(),
            ]
        );
    }

    public static function sanitize_options($input): array {
        $settings = self::default_settings();
        if (!is_array($input)) {
            return $settings;
        }

        if (isset($input['feed_url'])) {
            $url = esc_url_raw(wp_unslash($input['feed_url']));
            // قفل امنیتی: فقط ریلیز دادهٔ همین مخزن عمومی پذیرفته می‌شود؛
            // آدرس دلخواه یعنی سطح حملهٔ SSRF و نشت دادهٔ نامعتبر.
            if ('' !== $url
                && 0 === strpos($url, 'https://api.github.com/repos/sarzaminaryan-arch/S.A.1/')
            ) {
                $settings['feed_url'] = $url;
            }
        }

        if (isset($input['stale_days'])) {
            $days = absint($input['stale_days']);
            if ($days < 1) {
                $days = 1;
            }
            if ($days > 90) {
                $days = 90;
            }
            $settings['stale_days'] = $days;
        }

        return $settings;
    }

    public static function register_dashboard_widget(): void {
        if (!self::can_view()) {
            return;
        }

        wp_add_dashboard_widget(
            self::WIDGET_ID,
            'گزارش تصویری رشد و عملکرد سرزمین آریان',
            [__CLASS__, 'render_dashboard_widget'],
            null,
            null,
            'normal',
            'high'
        );
    }

    public static function register_pages(): void {
        if (!self::can_view()) {
            return;
        }

        add_submenu_page(
            'index.php',
            'گزارش تصویری رشد سایت',
            'گزارش رشد سایت',
            'manage_options',
            self::PAGE_SLUG,
            [__CLASS__, 'render_report_page']
        );

        add_options_page(
            'تنظیمات گزارش رشد سرزمین آریان',
            'گزارش رشد آریان',
            'manage_options',
            self::SETTINGS_SLUG,
            [__CLASS__, 'render_settings_page']
        );
    }

    public static function enqueue_assets(string $hook_suffix): void {
        if (!self::can_view()) {
            return;
        }

        $allowed_hooks = [
            'index.php',
            'dashboard_page_' . self::PAGE_SLUG,
        ];
        if (!in_array($hook_suffix, $allowed_hooks, true)) {
            return;
        }

        $base_url = plugin_dir_url(__FILE__);
        wp_enqueue_style(
            'sarzamin-growth-report-dashboard',
            $base_url . 'assets/dashboard.css',
            [],
            self::VERSION
        );
        wp_enqueue_script(
            'sarzamin-growth-report-dashboard',
            $base_url . 'assets/dashboard.js',
            [],
            self::VERSION,
            true
        );

        $data = self::report_data();
        if ([] === $data) {
            return;
        }
        $data['report_url'] = admin_url('index.php?page=' . self::PAGE_SLUG);
        $json = wp_json_encode(
            $data,
            JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT
        );
        if (is_string($json)) {
            wp_add_inline_script(
                'sarzamin-growth-report-dashboard',
                'window.SA_GROWTH_REPORT = ' . $json . ';',
                'before'
            );
        }
    }

    public static function render_dashboard_widget(): void {
        if (!self::can_view()) {
            return;
        }
        self::render_mount('summary');
    }

    public static function render_report_page(): void {
        if (!self::can_view()) {
            return;
        }

        echo '<div class="wrap sa-growth-admin-page" dir="rtl">';
        echo '<h1>گزارش تصویری رشد و عملکرد سایت</h1>';
        self::render_status_line();
        self::render_mount('full');
        echo '</div>';
    }

    private static function render_mount(string $view): void {
        printf(
            '<div class="sa-growth-dashboard-root" dir="rtl" data-view="%s"><p>گزارش تصویری در حال بارگذاری است… اگر این پیام باقی ماند، JavaScript پیشخوان را فعال کنید.</p></div>',
            esc_attr($view)
        );
    }

    /** خط وضعیت سمت سرور: حتی بدون JavaScript معلوم است داده مال کی و کی است. */
    private static function render_status_line(): void {
        $status = self::snapshot_status();
        if ([] === $status) {
            echo '<p class="sa-gr-status-line is-error">داده‌ای یافت نشد؛ از تنظیمات افزونه فایل snapshot.json وارد کنید یا «دریافت از گیت‌هاب» را بزنید.</p>';
            return;
        }
        $parts = [];
        $parts[] = 'منبع داده: ' . $status['source_label'];
        if ('' !== $status['generated_at']) {
            $parts[] = 'تاریخ تولید داده: ' . $status['generated_at'];
        }
        if (null !== $status['age_days']) {
            $parts[] = 'سن داده: ' . $status['age_days'] . ' روز';
        }
        $class = $status['stale'] ? 'is-stale' : 'is-fresh';
        if ($status['stale']) {
            $parts[] = 'داده کهنه است؛ از تنظیمات به‌روزرسانی کنید.';
        }
        printf(
            '<p class="sa-gr-status-line %s">%s</p>',
            esc_attr($class),
            esc_html(implode(' · ', $parts))
        );
    }

    /**
     * @return array{source:string,source_label:string,fetched_at:string,generated_at:string,age_days:?int,stale:bool,is_bundled:bool}
     */
    private static function snapshot_status(): array {
        $stored = get_option(self::OPTION_SNAPSHOT);
        $meta = get_option(self::OPTION_META);
        $data = null;
        $source = 'bundled';
        if (is_array($stored) && self::validate_snapshot($stored)[0]) {
            $data = $stored;
            $source = is_array($meta) && isset($meta['source']) ? (string) $meta['source'] : 'import';
        } else {
            $data = self::bundled_data();
            if (null === $data) {
                return [];
            }
        }

        $generated_at = isset($data['generated_at']) ? (string) $data['generated_at'] : '';
        $age_days = null;
        $ts = '' !== $generated_at ? strtotime($generated_at) : false;
        if (false !== $ts) {
            $age_days = (int) floor((time() - $ts) / DAY_IN_SECONDS);
            if ($age_days < 0) {
                $age_days = 0;
            }
        }

        $settings = self::settings();
        $stale_days = isset($settings['stale_days']) ? (int) $settings['stale_days'] : 10;

        $labels = [
            'bundled' => 'همراه افزونه (baseline بسته‌شده)',
            'github'  => 'گیت‌هاب (آخرین اجرای collector)',
            'import'  => 'ایمپورت دستی مدیر',
        ];

        return [
            'source'       => $source,
            'source_label' => isset($labels[$source]) ? $labels[$source] : $source,
            'fetched_at'   => is_array($meta) && isset($meta['fetched_at']) ? (string) $meta['fetched_at'] : '',
            'generated_at' => $generated_at,
            'age_days'     => $age_days,
            'stale'        => null !== $age_days && $age_days > $stale_days,
            'is_bundled'   => 'bundled' === $source,
        ];
    }

    private static function bundled_data(): ?array {
        $path = plugin_dir_path(__FILE__) . 'data/snapshot.json';
        if (!is_readable($path)) {
            return null;
        }
        $raw = file_get_contents($path); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_get_contents_file_get_contents
        if (false === $raw || '' === trim($raw)) {
            return null;
        }
        $data = json_decode($raw, true);
        if (!is_array($data) || !self::validate_snapshot($data)[0]) {
            return null;
        }
        return $data;
    }

    /**
     * اعتبارسنجی اسکیمای اسنپ‌شات قبل از ذخیره/نمایش.
     * برمی‌گرداند: [bool معتبر?, کد دلیل] — کدها latn و بدون مقدار حساس‌اند.
     */
    private static function validate_snapshot(array $data): array {
        if (!isset($data['schema']) || 1 !== (int) $data['schema']) {
            return [false, 'schema'];
        }
        if (isset($data['domain']) && '' !== (string) $data['domain']) {
            $domain = strtolower(trim((string) $data['domain']));
            if ('sarzaminaryan.ir' !== $domain && false === strpos($domain, 'sarzaminaryan.ir')) {
                return [false, 'domain'];
            }
        }
        if (empty($data['generated_at']) || false === strtotime((string) $data['generated_at'])) {
            return [false, 'generated_at'];
        }
        $has_content = (isset($data['summary']) && is_array($data['summary']) && [] !== $data['summary'])
            || (isset($data['pages']) && is_array($data['pages']))
            || (isset($data['city_pages']) && is_array($data['city_pages']));
        if (!$has_content) {
            return [false, 'empty'];
        }
        // گارد نشت راز: اسنپ‌شات عمومی هرگز نباید شکل credential داشته باشد.
        $encoded = wp_json_encode($data);
        if (is_string($encoded)
            && (false !== stripos($encoded, 'BEGIN PRIVATE KEY')
                || false !== stripos($encoded, 'client_email')
                || false !== stripos($encoded, 'apikey=')
                || false !== stripos($encoded, 'private_key'))
        ) {
            return [false, 'secret_shaped'];
        }
        return [true, 'ok'];
    }

    private static function store_snapshot(array $data, string $source, string $source_url): void {
        update_option(self::OPTION_SNAPSHOT, $data, false);
        update_option(
            self::OPTION_META,
            [
                'source'       => $source,
                'source_url'   => $source_url,
                'fetched_at'   => gmdate('c'),
                'generated_at' => isset($data['generated_at']) ? (string) $data['generated_at'] : '',
            ],
            false
        );
    }

    private static function report_data(): array {
        $status = self::snapshot_status();
        if ([] === $status) {
            return [];
        }
        $stored = get_option(self::OPTION_SNAPSHOT);
        $data = null;
        if (is_array($stored) && self::validate_snapshot($stored)[0]) {
            $data = $stored;
        } else {
            $data = self::bundled_data();
        }
        if (!is_array($data)) {
            return [];
        }
        $data['_snapshot'] = $status;
        return $data;
    }

    private static function set_notice(string $type, string $message): void {
        set_transient(
            'sa_gr_notice_' . get_current_user_id(),
            ['type' => $type, 'message' => $message],
            180
        );
    }

    private static function redirect_settings(): void {
        wp_safe_redirect(admin_url('options-general.php?page=' . self::SETTINGS_SLUG));
        exit;
    }

    public static function render_notice(): void {
        if (!self::can_view()) {
            return;
        }
        $page = isset($_GET['page']) ? sanitize_text_field(wp_unslash($_GET['page'])) : ''; // phpcs:ignore WordPress.Security.NonceVerification.Recommended
        if (self::PAGE_SLUG !== $page && self::SETTINGS_SLUG !== $page) {
            return;
        }
        $key = 'sa_gr_notice_' . get_current_user_id();
        $notice = get_transient($key);
        if (!is_array($notice) || empty($notice['message'])) {
            return;
        }
        delete_transient($key);
        $class = isset($notice['type']) && 'error' === $notice['type'] ? 'error' : 'success';
        printf(
            '<div class="notice notice-%s is-dismissible"><p>%s</p></div>',
            esc_attr($class),
            esc_html((string) $notice['message'])
        );
    }

    public static function handle_refresh(): void {
        if (!self::can_view()) {
            wp_die(esc_html__('دسترسی کافی ندارید.', 'sarzamin-growth-report'));
        }
        check_admin_referer('sa_gr_refresh');

        $settings = self::settings();
        $feed_url = $settings['feed_url'];

        $release = wp_remote_get(
            $feed_url,
            [
                'timeout' => 20,
                'headers' => [
                    'Accept'     => 'application/vnd.github+json',
                    'User-Agent' => 'SA-Growth-Report/' . self::VERSION,
                ],
            ]
        );
        if (is_wp_error($release) || 200 !== (int) wp_remote_retrieve_response_code($release)) {
            self::set_notice('error', 'دریافت فهرست ریلیز از گیت‌هاب ناموفق بود (کد ' . (is_wp_error($release) ? '—' : (int) wp_remote_retrieve_response_code($release)) . '). دادهٔ قبلی دست نخورده ماند؛ وجود ریلیز growth-data-latest و اجرای موفق ورک‌فلوی Collect را بررسی کنید.');
            self::redirect_settings();
        }

        $release_data = json_decode((string) wp_remote_retrieve_body($release), true);
        $asset_url = '';
        if (is_array($release_data) && !empty($release_data['assets']) && is_array($release_data['assets'])) {
            foreach ($release_data['assets'] as $asset) {
                if (isset($asset['name'], $asset['browser_download_url']) && self::ASSET_NAME === $asset['name']) {
                    $asset_url = (string) $asset['browser_download_url'];
                    break;
                }
            }
        }
        if ('' === $asset_url) {
            self::set_notice('error', 'در ریلیز growth-data-latest فایل snapshot.json یافت نشد؛ هنوز اجرای موفقی منتشر نشده است. ابتدا در گیت‌هاب ورک‌فلوی Collect search and analytics reports را یک‌بار دستی اجرا کنید.');
            self::redirect_settings();
        }

        $file = wp_remote_get(
            $asset_url,
            [
                'timeout' => 30,
                'headers' => ['User-Agent' => 'SA-Growth-Report/' . self::VERSION],
            ]
        );
        if (is_wp_error($file) || 200 !== (int) wp_remote_retrieve_response_code($file)) {
            self::set_notice('error', 'دانلود snapshot.json از گیت‌هاب ناموفق بود؛ دادهٔ قبلی دست نخورده ماند.');
            self::redirect_settings();
        }

        $body = (string) wp_remote_retrieve_body($file);
        if (strlen($body) > self::MAX_SNAPSHOT_BYTES) {
            self::set_notice('error', 'حجم snapshot.json بیش از سقف مجاز (۲ مگابایت) است؛ رد شد.');
            self::redirect_settings();
        }

        $data = json_decode($body, true);
        if (!is_array($data)) {
            self::set_notice('error', 'پاسخ گیت‌هاب JSON معتبر نبود؛ رد شد و دادهٔ قبلی حفظ شد.');
            self::redirect_settings();
        }

        list($valid, $reason) = self::validate_snapshot($data);
        if (!$valid) {
            self::set_notice('error', 'snapshot.json رد شد (دلیل: ' . $reason . '). دادهٔ قبلی حفظ شد.');
            self::redirect_settings();
        }

        self::store_snapshot($data, 'github', $asset_url);
        self::set_notice(
            'success',
            'دادهٔ تازه از گیت‌هاب دریافت شد. تاریخ تولید داده: '
            . (isset($data['generated_at']) ? (string) $data['generated_at'] : '—')
            . ' — داشبورد گزارش رشد را بازبینی کنید.'
        );
        self::redirect_settings();
    }

    public static function handle_import(): void {
        if (!self::can_view()) {
            wp_die(esc_html__('دسترسی کافی ندارید.', 'sarzamin-growth-report'));
        }
        check_admin_referer('sa_gr_import');

        $files = isset($_FILES['sa_gr_snapshot_file']) ? $_FILES['sa_gr_snapshot_file'] : null; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotSanitized
        if (!is_array($files) || !isset($files['tmp_name'], $files['error'])
            || UPLOAD_ERR_OK !== (int) $files['error']
            || !is_uploaded_file($files['tmp_name'])
        ) {
            self::set_notice('error', 'فایل انتخاب‌شده آپلود نشد (خطای سرور یا سقف آپلود). دوباره تلاش کنید.');
            self::redirect_settings();
        }
        if ((int) $files['size'] > self::MAX_SNAPSHOT_BYTES) {
            self::set_notice('error', 'حجم فایل بیش از سقف مجاز (۲ مگابایت) است؛ رد شد.');
            self::redirect_settings();
        }

        $raw = file_get_contents($files['tmp_name']); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_get_contents_file_get_contents
        if (false === $raw) {
            self::set_notice('error', 'خواندن فایل آپلودشده ناموفق بود.');
            self::redirect_settings();
        }
        $raw = ltrim($raw, "\xEF\xBB\xBF");
        $data = json_decode($raw, true);
        if (!is_array($data)) {
            self::set_notice('error', 'فایل، JSON معتبر نیست؛ رد شد.');
            self::redirect_settings();
        }

        list($valid, $reason) = self::validate_snapshot($data);
        if (!$valid) {
            self::set_notice('error', 'فایل رد شد (دلیل: ' . $reason . '). دادهٔ قبلی حفظ شد.');
            self::redirect_settings();
        }

        self::store_snapshot($data, 'import', '');
        $name = isset($files['name']) ? sanitize_file_name(wp_unslash((string) $files['name'])) : '';
        self::set_notice('success', 'ایمپورت انجام شد' . ('' !== $name ? ' (' . $name . ')' : '') . '. تاریخ تولید داده: ' . (isset($data['generated_at']) ? (string) $data['generated_at'] : '—'));
        self::redirect_settings();
    }

    public static function handle_reset(): void {
        if (!self::can_view()) {
            wp_die(esc_html__('دسترسی کافی ندارید.', 'sarzamin-growth-report'));
        }
        check_admin_referer('sa_gr_reset');

        delete_option(self::OPTION_SNAPSHOT);
        delete_option(self::OPTION_META);
        self::set_notice('success', 'دادهٔ ذخیره‌شده حذف شد؛ داشبورد اکنون از baseline همراه افزونه نمایش می‌دهد.');
        self::redirect_settings();
    }

    public static function render_settings_page(): void {
        if (!self::can_view()) {
            return;
        }

        $settings = self::settings();
        $status = self::snapshot_status();
        $data = self::report_data();
        $pages_count = 0;
        $recs_count = 0;
        if (is_array($data)) {
            if (isset($data['pages']) && is_array($data['pages'])) {
                $pages_count = count($data['pages']);
            } elseif (isset($data['city_pages']) && is_array($data['city_pages'])) {
                $pages_count = count($data['city_pages']);
            }
            if (isset($data['recommendations']) && is_array($data['recommendations'])) {
                $recs_count = count($data['recommendations']);
            }
        }

        echo '<div class="wrap" dir="rtl">';
        echo '<h1>تنظیمات گزارش رشد سرزمین آریان</h1>';

        // وضعیت دادهٔ جاری
        echo '<div class="card" style="max-width:860px">';
        echo '<h2 style="margin-top:0">دادهٔ نمایشی فعلی</h2>';
        if ([] === $status) {
            echo '<p>هیچ داده‌ای یافت نشد.</p>';
        } else {
            echo '<table class="widefat striped" style="margin-bottom:12px"><tbody>';
            echo '<tr><th style="width:190px">منبع</th><td>' . esc_html($status['source_label']) . '</td></tr>';
            echo '<tr><th>تاریخ تولید داده</th><td>' . esc_html('' !== $status['generated_at'] ? $status['generated_at'] : '—') . '</td></tr>';
            echo '<tr><th>آخرین دریافت روی سایت</th><td>' . esc_html('' !== $status['fetched_at'] ? $status['fetched_at'] : '— (همراه بسته)') . '</td></tr>';
            echo '<tr><th>سن داده</th><td>' . esc_html(null !== $status['age_days'] ? $status['age_days'] . ' روز' : '—') . ($status['stale'] ? ' <strong style="color:#b32d2e">کهنه</strong>' : '') . '</td></tr>';
            echo '<tr><th>ردیف صفحات / راهکار</th><td>' . esc_html($pages_count . ' صفحه · ' . $recs_count . ' راهکار') . '</td></tr>';
            echo '</tbody></table>';
        }
        echo '<p><a class="button" href="' . esc_url(admin_url('index.php?page=' . self::PAGE_SLUG)) . '">مشاهدهٔ داشبورد گزارش رشد</a></p>';
        echo '</div>';

        // فرم تنظیمات (feed + آستانهٔ کهنگی)
        echo '<form method="post" action="options.php">';
        settings_fields(self::OPTION_GROUP);
        echo '<h2>منبع داده و تازگی</h2>';
        echo '<table class="form-table"><tbody>';
        echo '<tr><th scope="row"><label for="sa-gr-feed-url">نشانی فید ریلیز گیت‌هاب</label></th><td>';
        echo '<input id="sa-gr-feed-url" name="' . esc_attr(self::OPTION_SETTINGS) . '[feed_url]" type="url" dir="ltr" class="regular-text" value="' . esc_url($settings['feed_url']) . '">';
        echo '<p class="description">فقط ریلیز <code>growth-data-latest</code> همین مخزن پذیرفته می‌شود. فایل <code>snapshot.json</code> آن با دکمهٔ پایین دریافت می‌شود. هیچ کلید API یا secret در این سایت ذخیره نمی‌شود؛ کلیدها فقط در GitHub Actions Secrets هستند.</p></td></tr>';
        echo '<tr><th scope="row"><label for="sa-gr-stale-days">آستانهٔ کهنگی داده (روز)</label></th><td>';
        echo '<input id="sa-gr-stale-days" name="' . esc_attr(self::OPTION_SETTINGS) . '[stale_days]" type="number" min="1" max="90" class="small-text" value="' . esc_attr((string) $settings['stale_days']) . '">';
        echo '<p class="description">اگر تاریخ تولید داده از این مقدار گذشت، در داشبورد هشدار «کهنه» نمایش داده می‌شود.</p></td></tr>';
        echo '</tbody></table>';
        submit_button('ذخیرهٔ تنظیمات');
        echo '</form>';

        // دریافت از گیت‌هاب
        echo '<div class="card" style="max-width:860px">';
        echo '<h2 style="margin-top:0">به‌روزرسانی داده</h2>';
        echo '<form method="post" action="' . esc_url(admin_url('admin-post.php')) . '" style="margin-bottom:18px">';
        wp_nonce_field('sa_gr_refresh');
        echo '<input type="hidden" name="action" value="sa_gr_refresh">';
        echo '<p>آخرین <code>snapshot.json</code> منتشرشده توسط ورک‌فلوی گیت‌هاب (Collect search and analytics reports) را می‌گیرد، اعتبارسنجی می‌کند و جایگزین دادهٔ نمایشی می‌کند. در صورت خطا، دادهٔ قبلی حفظ می‌شود.</p>';
        submit_button('دریافت آخرین داده از گیت‌هاب', 'primary', '', false);
        echo '</form>';

        // ایمپورت دستی
        echo '<form method="post" action="' . esc_url(admin_url('admin-post.php')) . '" enctype="multipart/form-data" style="margin-bottom:18px">';
        wp_nonce_field('sa_gr_import');
        echo '<input type="hidden" name="action" value="sa_gr_import">';
        echo '<p><label for="sa-gr-import-file"><strong>ایمپورت دستی snapshot.json</strong> (مسیر جایگزین وقتی دریافت از گیت‌هاب روی هاست ممکن نیست):</label></p>';
        echo '<p><input id="sa-gr-import-file" type="file" name="sa_gr_snapshot_file" accept=".json,application/json" required> ';
        submit_button('ایمپورت فایل', 'secondary', '', false);
        echo '</p></form>';

        // بازگشت به baseline همراه
        echo '<form method="post" action="' . esc_url(admin_url('admin-post.php')) . '">';
        wp_nonce_field('sa_gr_reset');
        echo '<input type="hidden" name="action" value="sa_gr_reset">';
        echo '<p>دادهٔ دریافت/ایمپورت‌شده را حذف می‌کند و نمایش به baseline همراه افزونه برمی‌گردد.</p>';
        submit_button('بازگشت به دادهٔ همراه افزونه', 'delete', '', false);
        echo '</form>';
        echo '</div>';

        echo '<p class="description" style="max-width:860px">چرخهٔ داده: ورک‌فلوی گیت‌هاب با Secrets فقط‌خواندنی، APIهای GSC/GA4/Bing را می‌خواند و اسنپ‌شات تجمیعی (بدون عبارت‌های جست‌وجوی کاربران و بدون هیچ کلید) را در ریلیز <code>growth-data-latest</code> منتشر می‌کند. این افزونه فقط نمایش می‌دهد و هیچ تغییری در سایت، محتوا یا ایندکس ایجاد نمی‌کند.</p>';

        echo '</div>';
    }
}

Sarzamin_Growth_Report_Dashboard::boot();

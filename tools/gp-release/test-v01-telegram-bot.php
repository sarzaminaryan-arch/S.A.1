<?php
/**
 * آزمون رگرسیون آفلاین V01 روی `inc/telegram-bot.php` ساخته‌شده در `sa-gp-child`.
 *
 * بررسی می‌کند که:
 *   1. `sa_tgbot_sanitize()` هیچ فراخوانی تودرتوی `update_option()` ندارد (عمق = ۱).
 *   2. هر سه حالتِ خالی، نامعتبر و معتبر بدون ورود مجدد، تغییر کلید معتبر یا ارسال HTTP پایان می‌یابند.
 *   3. در درج اولیه با پاک‌سازی دوبارهٔ وردپرس (تیکت هستهٔ #21989)، `sa_tgbot_secret()` دقیقاً
 *      مقدار ذخیره‌شده را برمی‌گرداند.
 *   4. `sa_tgbot_webhook()` کلید خالی (حتی هنگام شکست نوشتن گزینه) و کلید اشتباه را با 403 رد می‌کند.
 *
 * اجرا:
 *   php tools/gp-release/test-v01-telegram-bot.php <path-to-built-telegram-bot.php>
 */

if ( 'cli' !== PHP_SAPI ) {
	fwrite( STDERR, "CLI only.\n" );
	exit( 1 );
}

$target = $argv[1] ?? '';
if ( '' === $target || ! is_file( $target ) ) {
	fwrite( STDERR, "Usage: php test-v01-telegram-bot.php <path-to-built-telegram-bot.php>\n" );
	exit( 1 );
}

define( 'ABSPATH', dirname( $target ) . '/' );

$sa_test_options                   = array();
$sa_test_sanitizers                = array();
$sa_test_update_depth              = 0;
$sa_test_max_depth                 = 0;
$sa_test_sanitize_calls            = 0;
$sa_test_http_calls                = 0;
$sa_test_simulate_double_sanitize  = true;
$sa_test_fail_writes               = false;

class WP_Error {
	public $code;
	public $message;
	public $data;

	public function __construct( $code = '', $message = '', $data = array() ) {
		$this->code    = $code;
		$this->message = $message;
		$this->data    = $data;
	}

	public function get_error_code() {
		return $this->code;
	}

	public function get_error_data() {
		return $this->data;
	}
}

class SA_Test_Request {
	private $params;

	public function __construct( array $params ) {
		$this->params = $params;
	}

	public function get_param( $key ) {
		return array_key_exists( $key, $this->params ) ? $this->params[ $key ] : null;
	}

	public function get_json_params() {
		return array();
	}

	public function get_body() {
		return '';
	}
}

function add_action( $hook, $callback, $priority = 10, $accepted_args = 1 ) {}

function register_setting( $group, $option_name, $args = array() ) {
	global $sa_test_sanitizers;
	$sa_test_sanitizers[ $option_name ] = isset( $args['sanitize_callback'] ) ? $args['sanitize_callback'] : null;
}

function get_option( $option, $default = false ) {
	global $sa_test_options;
	return array_key_exists( $option, $sa_test_options ) ? $sa_test_options[ $option ] : $default;
}

function update_option( $option, $value, $autoload = null ) {
	global $sa_test_options, $sa_test_sanitizers, $sa_test_update_depth, $sa_test_max_depth;
	global $sa_test_sanitize_calls, $sa_test_simulate_double_sanitize, $sa_test_fail_writes;

	$sa_test_update_depth++;
	if ( $sa_test_update_depth > $sa_test_max_depth ) {
		$sa_test_max_depth = $sa_test_update_depth;
	}
	if ( $sa_test_update_depth > 3 ) {
		$sa_test_update_depth--;
		throw new RuntimeException( 'V01 regression: recursive update_option() depth > 3' );
	}

	try {
		$is_new = ! array_key_exists( $option, $sa_test_options );
		$cb     = isset( $sa_test_sanitizers[ $option ] ) ? $sa_test_sanitizers[ $option ] : null;
		if ( null !== $cb ) {
			$sa_test_sanitize_calls++;
			$value = call_user_func( $cb, $value );
			if ( $is_new && $sa_test_simulate_double_sanitize ) {
				// شبیه‌سازی پاک‌سازی دوبارهٔ update_option -> add_option در درج نخست وردپرس (#21989).
				$sa_test_sanitize_calls++;
				$value = call_user_func( $cb, $value );
			}
		}
		if ( $sa_test_fail_writes ) {
			return false;
		}
		$sa_test_options[ $option ] = $value;
		return true;
	} finally {
		$sa_test_update_depth--;
	}
}

function wp_parse_args( $args, $defaults = array() ) {
	return array_merge( (array) $defaults, is_array( $args ) ? $args : array() );
}

function wp_unslash( $value ) {
	return is_string( $value ) ? stripslashes( $value ) : $value;
}

function sanitize_text_field( $str ) {
	return trim( strip_tags( (string) $str ) );
}

function sanitize_textarea_field( $str ) {
	return trim( strip_tags( (string) $str ) );
}

function rest_url( $path = '' ) {
	return 'https://example.test/wp-json/' . ltrim( (string) $path, '/' );
}

function wp_remote_post( $url, $args = array() ) {
	global $sa_test_http_calls;
	$sa_test_http_calls++;
	throw new RuntimeException( 'Unexpected outbound HTTP call: ' . $url );
}

function wp_generate_password( $length = 12, $special_chars = true, $extra_special_chars = false ) {
	return substr( bin2hex( random_bytes( max( 8, (int) ceil( $length / 2 ) ) ) ), 0, $length );
}

function sa_social_settings() {
	return array( 'telegram_token' => '' );
}

require $target;

function sa_assert( $cond, $msg ) {
	if ( ! $cond ) {
		fwrite( STDERR, "FAIL: {$msg}\n" );
		exit( 1 );
	}
}

function sa_reset_state( array $options = array() ) {
	global $sa_test_options, $sa_test_update_depth, $sa_test_max_depth;
	global $sa_test_sanitize_calls, $sa_test_fail_writes;
	$sa_test_options        = $options;
	$sa_test_update_depth   = 0;
	$sa_test_max_depth      = 0;
	$sa_test_sanitize_calls = 0;
	$sa_test_fail_writes    = false;
}

sa_tgbot_register_settings();

// ۱) حالت خالی: ذخیرهٔ نخستین تنظیمات بدون کلید قبلی و بدون بازگشت تودرتو.
sa_reset_state();
update_option( 'sa_telegram_bot', array( 'enable' => 1, 'secret' => str_repeat( 'a', 32 ) ), false );
$s1 = get_option( 'sa_telegram_bot' );
sa_assert( 1 === $sa_test_max_depth, "case 1 max depth expected 1, got {$sa_test_max_depth}" );
sa_assert( isset( $s1['secret'] ) && preg_match( '/^[0-9a-f]{32}$/D', $s1['secret'] ), 'case 1 generated secret must be 32-char hex' );
sa_assert( $s1['secret'] !== str_repeat( 'a', 32 ), 'case 1 must ignore caller-supplied secret' );

// ۲) حالت خالی از طریق sa_tgbot_secret() همراه با شبیه‌سازی double-sanitize وردپرس.
sa_reset_state();
$returned = sa_tgbot_secret();
$stored   = get_option( 'sa_telegram_bot' );
sa_assert( 1 === $sa_test_max_depth, "case 2 max depth expected 1, got {$sa_test_max_depth}" );
sa_assert( preg_match( '/^[0-9a-f]{32}$/D', $returned ) === 1, 'case 2 returned secret must be valid hex' );
sa_assert( $returned === $stored['secret'], 'case 2 sa_tgbot_secret() must return the persisted value after double-sanitize' );

// ۳) حالت نامعتبر: کلید کوتاه/خراب جایگزین می‌شود، بدون ورود مجدد.
foreach ( array( '', 'short', 'bad!@#chars$%^123456', "valid1234567890123456\n" ) as $bad ) {
	sa_reset_state( array( 'sa_telegram_bot' => array( 'secret' => $bad ) ) );
	$before = $sa_test_max_depth;
	$clean  = sa_tgbot_sanitize( array( 'enable' => 0 ) );
	sa_assert( 0 === $sa_test_max_depth && 0 === $before, 'case 3 sanitize alone must perform zero update_option writes' );
	if ( "valid1234567890123456\n" === $bad ) {
		sa_assert( 'valid1234567890123456' === $clean['secret'], 'case 3 trailing newline trimmed to valid secret' );
	} else {
		sa_assert( preg_match( '/^[0-9a-f]{32}$/D', $clean['secret'] ) === 1, 'case 3 invalid secret must be replaced' );
	}
}

// ۴) حالت معتبر: کلید معتبر حفظ می‌شود و ورودی مهاجم آن را عوض نمی‌کند.
$valid = 'AbCdEf0123456789_valid-secret_99';
sa_reset_state( array( 'sa_telegram_bot' => array( 'enable' => 0, 'secret' => $valid ) ) );
update_option( 'sa_telegram_bot', array( 'enable' => 1, 'secret' => str_repeat( 'z', 32 ) ), false );
sa_assert( 1 === $sa_test_max_depth, "case 4 max depth expected 1, got {$sa_test_max_depth}" );
sa_assert( $valid === get_option( 'sa_telegram_bot' )['secret'], 'case 4 valid secret must be preserved' );

// ۵) وب‌هوک: رد کلید اشتباه، رد کلید خالی هنگام شکست نوشتن گزینه، و عبور به 503 وقتی کلید درست و ربات خاموش است.
sa_reset_state( array( 'sa_telegram_bot' => array( 'enable' => 0, 'secret' => $valid ) ) );
$r_wrong = sa_tgbot_webhook( new SA_Test_Request( array( 'secret' => 'wrong' ) ) );
sa_assert( $r_wrong instanceof WP_Error && 403 === ( $r_wrong->get_error_data()['status'] ?? 0 ), 'case 5a wrong secret must return 403' );

$r_ok_disabled = sa_tgbot_webhook( new SA_Test_Request( array( 'secret' => $valid ) ) );
sa_assert( $r_ok_disabled instanceof WP_Error && 503 === ( $r_ok_disabled->get_error_data()['status'] ?? 0 ), 'case 5b valid secret with disabled bot must return 503' );

sa_reset_state();
$sa_test_fail_writes = true;
$r_empty = sa_tgbot_webhook( new SA_Test_Request( array( 'secret' => '' ) ) );
sa_assert( $r_empty instanceof WP_Error && 403 === ( $r_empty->get_error_data()['status'] ?? 0 ), 'case 5c empty secret when write fails must return 403' );

// ۶) هیچ درخواست HTTP واقعی نباید ارسال شده باشد.
sa_assert( 0 === $sa_test_http_calls, 'no outbound HTTP call allowed' );

echo "✓ V01 telegram-bot regression tests passed (empty, double-sanitize, invalid, valid, webhook, 0 HTTP calls)\n";

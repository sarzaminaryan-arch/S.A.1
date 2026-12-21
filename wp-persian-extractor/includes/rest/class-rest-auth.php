<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Authentication, input validation, and export rate limiting for the REST API.
 */
class WP_PE_Rest_Auth {

	private const EXPORT_LIMIT  = 10;
	private const EXPORT_WINDOW = 60;
	private const FILTER_DEPTH  = 5;

	private WP_PE_Extract_Manager $manager;

	public function __construct( WP_PE_Extract_Manager $manager ) {
		$this->manager = $manager;
	}

	/**
	 * Require an administrator. WordPress core verifies Application Passwords
	 * before this callback; dashboard cookie requests must also carry wp_rest nonce.
	 *
	 * @param WP_REST_Request $request REST request.
	 * @return true|WP_Error
	 */
	public function permission_callback( $request ) {
		$user_id = (int) get_current_user_id();
		if ( $user_id <= 0 ) {
			if ( $this->is_basic_auth_request( $request ) ) {
				return new WP_Error(
					'rest_invalid_application_password',
					__( 'Application Password نامعتبر است یا احراز هویت انجام نشد.', 'wp-persian-extractor' ),
					array( 'status' => 401 )
				);
			}

			return new WP_Error(
				'rest_not_logged_in',
				__( 'برای استفاده از این API ابتدا وارد وردپرس شوید.', 'wp-persian-extractor' ),
				array( 'status' => 401 )
			);
		}

		if ( ! $this->is_basic_auth_request( $request ) && ! $this->has_valid_dashboard_nonce( $request ) ) {
			return new WP_Error(
				'rest_cookie_invalid_nonce',
				__( 'nonce پیشخوان معتبر نیست. هدر X-WP-Nonce را ارسال کنید.', 'wp-persian-extractor' ),
				array( 'status' => 403 )
			);
		}

		if ( ! current_user_can( 'manage_options' ) ) {
			return new WP_Error(
				'rest_forbidden',
				__( 'شما مجوز استفاده از این API را ندارید.', 'wp-persian-extractor' ),
				array( 'status' => 403 )
			);
		}

		return true;
	}

	/**
	 * Validate a non-empty list of selections and every field against its type.
	 *
	 * @param mixed           $value   Raw value.
	 * @param WP_REST_Request $request REST request.
	 * @param string          $param   Parameter name.
	 * @return true|WP_Error
	 */
	public function validate_selections( $value, $request = null, $param = 'selections' ) {
		if ( ! is_array( $value ) || empty( $value ) || ! array_is_list( $value ) ) {
			return $this->invalid_param( __( 'selections باید یک آرایهٔ غیرخالی از انتخاب‌ها باشد.', 'wp-persian-extractor' ), $param );
		}

		$all_fields = $this->manager->get_all_fields();
		$seen       = array();
		foreach ( $value as $selection ) {
			if ( ! is_array( $selection ) || ! isset( $selection['type'] ) || ! is_scalar( $selection['type'] ) ) {
				return $this->invalid_param( __( 'هر انتخاب باید یک type معتبر داشته باشد.', 'wp-persian-extractor' ), $param );
			}

			$type = $this->normalize_type( (string) $selection['type'] );
			if ( '' === $type || ! isset( $all_fields[ $type ] ) || ! is_array( $all_fields[ $type ] ) ) {
				return $this->invalid_param( __( 'نوع دادهٔ انتخاب‌شده معتبر نیست.', 'wp-persian-extractor' ), $param );
			}
			if ( isset( $seen[ $type ] ) ) {
				return $this->invalid_param( __( 'هر نوع داده فقط یک‌بار می‌تواند انتخاب شود.', 'wp-persian-extractor' ), $param );
			}
			$seen[ $type ] = true;

			$fields = isset( $selection['fields'] ) ? $selection['fields'] : array();
			if ( ! is_array( $fields ) || ! array_is_list( $fields ) ) {
				return $this->invalid_param( __( 'fields هر نوع داده باید یک آرایه باشد.', 'wp-persian-extractor' ), $param );
			}
			$available = array_map( 'sanitize_key', $all_fields[ $type ] );
			foreach ( $fields as $field ) {
				if ( ! is_scalar( $field ) ) {
					return $this->invalid_param( __( 'نام فیلد باید متنی باشد.', 'wp-persian-extractor' ), $param );
				}
				$field = sanitize_key( wp_unslash( (string) $field ) );
				if ( '' === $field || ! in_array( $field, $available, true ) ) {
					return $this->invalid_param( __( 'یکی از فیلدها برای نوع دادهٔ انتخاب‌شده مجاز نیست.', 'wp-persian-extractor' ), $param );
				}
			}

			if ( array_key_exists( 'filters', $selection ) ) {
				$valid = $this->validate_filters( $selection['filters'], $request, 'filters' );
				if ( is_wp_error( $valid ) ) {
					return $valid;
				}
			}
		}

		return true;
	}

	/**
	 * Sanitize selections. Invalid input returns an empty list so a caller can
	 * fail closed instead of accidentally selecting every field.
	 *
	 * @param mixed  $value   Raw value.
	 * @param object $request REST request.
	 * @param string $param   Parameter name.
	 * @return array<int, array<string, mixed>>
	 */
	public function sanitize_selections( $value, $request = null, $param = 'selections' ): array {
		if ( ! is_array( $value ) || empty( $value ) || ! array_is_list( $value ) ) {
			return array();
		}

		$all_fields = $this->manager->get_all_fields();
		$clean      = array();
		$seen       = array();
		foreach ( $value as $selection ) {
			if ( ! is_array( $selection ) || ! isset( $selection['type'] ) || ! is_scalar( $selection['type'] ) ) {
				return array();
			}
			$type = $this->normalize_type( (string) $selection['type'] );
			if ( '' === $type || ! isset( $all_fields[ $type ] ) || isset( $seen[ $type ] ) ) {
				return array();
			}
			$seen[ $type ] = true;

			$raw_fields = isset( $selection['fields'] ) ? $selection['fields'] : array();
			if ( ! is_array( $raw_fields ) || ! array_is_list( $raw_fields ) ) {
				return array();
			}
			$available = array_map( 'sanitize_key', $all_fields[ $type ] );
			$fields    = array();
			foreach ( $raw_fields as $field ) {
				if ( ! is_scalar( $field ) ) {
					return array();
				}
				$field = sanitize_key( wp_unslash( (string) $field ) );
				if ( '' === $field || ! in_array( $field, $available, true ) ) {
					return array();
				}
				$fields[] = $field;
			}

			$item = array(
				'type'   => $type,
				'fields' => array_values( array_unique( $fields ) ),
			);
			if ( array_key_exists( 'filters', $selection ) ) {
				if ( ! is_array( $selection['filters'] ) ) {
					return array();
				}
				$item['filters'] = $this->sanitize_filters( $selection['filters'], $request, 'filters' );
			}
			$clean[] = $item;
		}

		return $clean;
	}

	/**
	 * Validate a recursive filter array without objects, resources, or deep nesting.
	 *
	 * @param mixed  $value   Raw value.
	 * @param object $request REST request.
	 * @param string $param   Parameter name.
	 * @return true|WP_Error
	 */
	public function validate_filters( $value, $request = null, $param = 'filters' ) {
		if ( ! is_array( $value ) ) {
			return $this->invalid_param( __( 'filters باید یک آرایه باشد.', 'wp-persian-extractor' ), $param );
		}
		return $this->validate_filter_array( $value, 0, $param );
	}

	/**
	 * Recursively sanitize filter keys and scalar values.
	 *
	 * @param mixed  $value   Raw value.
	 * @param object $request REST request.
	 * @param string $param   Parameter name.
	 * @return array
	 */
	public function sanitize_filters( $value, $request = null, $param = 'filters' ): array {
		if ( ! is_array( $value ) ) {
			return array();
		}
		return $this->sanitize_filter_array( $value, 0 );
	}

	/**
	 * Validate the export format allowlist.
	 *
	 * @param mixed  $value   Raw value.
	 * @param object $request REST request.
	 * @param string $param   Parameter name.
	 * @return true|WP_Error
	 */
	public function validate_format( $value, $request = null, $param = 'format' ) {
		// Do not normalize before validation: the public enum is case-sensitive.
		if ( ! is_string( $value ) || ! in_array( $value, array( 'csv', 'json', 'xlsx', 'pdf' ), true ) ) {
			return $this->invalid_param( __( 'format فقط می‌تواند csv، json، xlsx یا pdf باشد.', 'wp-persian-extractor' ), $param );
		}
		return true;
	}

	public function sanitize_format( $value, $request = null, $param = 'format' ): string {
		return is_scalar( $value ) ? sanitize_key( wp_unslash( (string) $value ) ) : '';
	}

	/**
	 * Consume one export attempt from the current user's fixed one-minute window.
	 *
	 * @return true|WP_Error
	 */
	public function check_export_rate_limit() {
		$user_id = (int) get_current_user_id();
		if ( $user_id <= 0 ) {
			return new WP_Error(
				'rest_not_logged_in',
				__( 'برای صادرات داده ابتدا وارد وردپرس شوید.', 'wp-persian-extractor' ),
				array( 'status' => 401 )
			);
		}

		$key  = 'wp_pe_export_rate_' . $user_id;
		$now  = time();
		$state = get_transient( $key );
		if ( ! is_array( $state ) || ! isset( $state['window_started'], $state['count'] ) || ! is_numeric( $state['window_started'] ) || ! is_numeric( $state['count'] ) ) {
			$state = array(
				'window_started' => $now,
				'count'          => 0,
			);
		}

		$window_started = (int) $state['window_started'];
		$elapsed        = max( 0, $now - $window_started );
		if ( $elapsed >= self::EXPORT_WINDOW ) {
			$window_started = $now;
			$elapsed        = 0;
			$state['count'] = 0;
		}

		$count = max( 0, (int) $state['count'] );
		if ( $count >= self::EXPORT_LIMIT ) {
			$retry = max( 1, self::EXPORT_WINDOW - $elapsed );
			return new WP_Error(
				'rest_export_rate_limited',
				__( 'حداکثر ۱۰ درخواست export در دقیقه مجاز است. لطفاً کمی بعد دوباره تلاش کنید.', 'wp-persian-extractor' ),
				array(
					'status'      => 429,
					'retry_after' => $retry,
				)
			);
		}

		$state = array(
			'window_started' => $window_started,
			'count'          => $count + 1,
		);
		if ( ! set_transient( $key, $state, max( 1, self::EXPORT_WINDOW - $elapsed ) ) ) {
			return new WP_Error(
				'rest_rate_limit_storage',
				__( 'ذخیرهٔ محدودیت نرخ ممکن نشد؛ برای ایمنی، درخواست متوقف شد.', 'wp-persian-extractor' ),
				array( 'status' => 500 )
			);
		}

		return true;
	}

	private function validate_filter_array( array $value, int $depth, string $param ) {
		if ( $depth > self::FILTER_DEPTH ) {
			return $this->invalid_param( __( 'عمق آرایهٔ filters بیش از حد مجاز است.', 'wp-persian-extractor' ), $param );
		}
		foreach ( $value as $key => $item ) {
			if ( ! is_scalar( $key ) || '' === sanitize_key( wp_unslash( (string) $key ) ) ) {
				return $this->invalid_param( __( 'کلید filters معتبر نیست.', 'wp-persian-extractor' ), $param );
			}
			if ( is_array( $item ) ) {
				$valid = $this->validate_filter_array( $item, $depth + 1, $param );
				if ( is_wp_error( $valid ) ) {
					return $valid;
				}
			} elseif ( ! is_scalar( $item ) ) {
				return $this->invalid_param( __( 'مقدار filters باید متنی، عددی، بولی یا آرایه باشد.', 'wp-persian-extractor' ), $param );
			}
		}
		return true;
	}

	private function sanitize_filter_array( array $value, int $depth ): array {
		if ( $depth > self::FILTER_DEPTH ) {
			return array();
		}
		$clean = array();
		foreach ( $value as $key => $item ) {
			if ( ! is_scalar( $key ) ) {
				continue;
			}
			$key = sanitize_key( wp_unslash( (string) $key ) );
			if ( '' === $key ) {
				continue;
			}
			if ( is_array( $item ) ) {
				$clean[ $key ] = $this->sanitize_filter_array( $item, $depth + 1 );
			} elseif ( is_scalar( $item ) ) {
				$clean[ $key ] = sanitize_text_field( wp_unslash( (string) $item ) );
			}
		}
		return $clean;
	}

	private function normalize_type( string $type ): string {
		$type = sanitize_key( wp_unslash( $type ) );
		return 'meta' === $type ? 'postmeta' : $type;
	}

	private function invalid_param( string $message, string $param ): WP_Error {
		return new WP_Error(
			'rest_invalid_param',
			$message,
			array(
				'status' => 400,
				'param'  => sanitize_key( $param ),
			)
		);
	}

	private function is_basic_auth_request( $request ): bool {
		$authorization = is_object( $request ) && method_exists( $request, 'get_header' )
			? $request->get_header( 'authorization' )
			: '';
		if ( is_string( $authorization ) && 0 === stripos( trim( $authorization ), 'basic ' ) ) {
			return true;
		}
		return isset( $_SERVER['PHP_AUTH_USER'], $_SERVER['PHP_AUTH_PW'] );
	}

	private function has_valid_dashboard_nonce( $request ): bool {
		$nonce = is_object( $request ) && method_exists( $request, 'get_header' )
			? $request->get_header( 'X-WP-Nonce' )
			: ( isset( $_SERVER['HTTP_X_WP_NONCE'] ) ? $_SERVER['HTTP_X_WP_NONCE'] : '' );
		if ( ! is_scalar( $nonce ) || '' === trim( (string) $nonce ) ) {
			return false;
		}
		$nonce = sanitize_text_field( wp_unslash( (string) $nonce ) );
		return (bool) wp_verify_nonce( $nonce, 'wp_rest' );
	}
}

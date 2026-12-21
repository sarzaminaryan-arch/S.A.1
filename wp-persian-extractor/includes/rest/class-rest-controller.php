<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * REST routes for analysis, field discovery, and exports.
 *
 * Binary responses are kept out of WordPress' JSON encoder. The core server
 * sends their headers first and then this class emits the original bytes from
 * rest_pre_serve_request.
 */
class WP_PE_Rest_Controller {

	public const NAMESPACE = 'wp-persian-extractor/v1';
	private const LOG_LIMIT = 1000;

	private WP_PE_Extract_Manager $manager;
	private WP_PE_Export_Handler $export_handler;
	private WP_PE_Rest_Auth $auth;

	/** @var array<int, array{content: string}> */
	private array $binary_responses = array();

	public function __construct( WP_PE_Extract_Manager $manager, WP_PE_Export_Handler $export_handler, WP_PE_Rest_Auth $auth ) {
		$this->manager        = $manager;
		$this->export_handler = $export_handler;
		$this->auth           = $auth;
	}

	/**
	 * Register all three routes and their argument-level validation/sanitization.
	 */
	public function register_routes(): void {
		$permission = array( $this->auth, 'permission_callback' );
		$selection_args = array(
			'selections' => array(
				'required'          => true,
				'validate_callback' => array( $this->auth, 'validate_selections' ),
				'sanitize_callback' => array( $this->auth, 'sanitize_selections' ),
			),
			'filters'    => array(
				'required'          => false,
				'default'           => array(),
				'validate_callback' => array( $this->auth, 'validate_filters' ),
				'sanitize_callback' => array( $this->auth, 'sanitize_filters' ),
			),
		);

		register_rest_route(
			self::NAMESPACE,
			'/analyze',
			array(
				'methods'             => 'POST',
				'callback'            => array( $this, 'analyze_request' ),
				'permission_callback' => $permission,
				'args'                => $selection_args,
			)
		);

		$export_args = $selection_args;
		$export_args['format'] = array(
			'required'          => true,
			'validate_callback' => array( $this->auth, 'validate_format' ),
			'sanitize_callback' => array( $this->auth, 'sanitize_format' ),
		);
		register_rest_route(
			self::NAMESPACE,
			'/export',
			array(
				'methods'             => 'POST',
				'callback'            => array( $this, 'export_request' ),
				'permission_callback' => $permission,
				'args'                => $export_args,
			)
		);

		register_rest_route(
			self::NAMESPACE,
			'/fields',
			array(
				'methods'             => 'GET',
				'callback'            => array( $this, 'fields_request' ),
				'permission_callback' => $permission,
				'args'                => array(),
			)
		);
	}

	/**
	 * Return analyzer output and the same metadata used by exporters.
	 *
	 * @return WP_REST_Response|WP_Error
	 */
	public function analyze_request( $request ) {
		try {
			$selections = $request->get_param( 'selections' );
			$filters    = $request->get_param( 'filters' );
			$prepared   = $this->export_handler->prepare_export(
				is_array( $selections ) ? $selections : array(),
				array(),
				is_array( $filters ) ? $filters : array()
			);

			return new WP_REST_Response(
				array(
					'summary' => $prepared['summary'],
					'meta'    => $prepared['meta'],
				),
				200
			);
		} catch ( InvalidArgumentException $e ) {
			return $this->client_error( 'rest_invalid_selection', $e->getMessage() );
		} catch ( Throwable $e ) {
			return $this->server_error( 'analyze', $e );
		}
	}

	/**
	 * Export through the existing handler/exporters. JSON is a REST JSON response;
	 * CSV, XLSX, and PDF are streamed as attachments without HTML escaping.
	 *
	 * @return WP_REST_Response|WP_Error
	 */
	public function export_request( $request ) {
		$rate_limit = $this->auth->check_export_rate_limit();
		if ( is_wp_error( $rate_limit ) ) {
			return $rate_limit;
		}

		try {
			$selections = $request->get_param( 'selections' );
			$filters    = $request->get_param( 'filters' );
			$format     = $request->get_param( 'format' );
			$result     = $this->export_handler->handle_export(
				is_array( $selections ) ? $selections : array(),
				array(),
				is_array( $filters ) ? $filters : array(),
				is_scalar( $format ) ? (string) $format : ''
			);

			if ( 'json' === $format ) {
				$document = json_decode( $result['content'] );
				if ( JSON_ERROR_NONE !== json_last_error() || ( ! is_object( $document ) && ! is_array( $document ) ) ) {
					throw new RuntimeException( __( 'پاسخ JSON خروجی‌ساز معتبر نیست.', 'wp-persian-extractor' ) );
				}
				return new WP_REST_Response(
					$document,
					200,
					array(
						'Content-Type'           => 'application/json; charset=UTF-8',
						'X-Content-Type-Options' => 'nosniff',
					)
				);
			}

			if ( headers_sent() ) {
				throw new RuntimeException( __( 'هدرهای HTTP پیش از پاسخ REST ارسال شده‌اند.', 'wp-persian-extractor' ) );
			}
			$headers = $this->export_handler->get_download_headers( $result['content'], $result['filename'], $result['mime'] );
			if ( function_exists( 'wp_get_nocache_headers' ) ) {
				$headers = array_merge( wp_get_nocache_headers(), $headers );
			}
			$response = new WP_REST_Response( null, 200, $headers );
			$this->binary_responses[ spl_object_id( $response ) ] = array( 'content' => $result['content'] );
			return $response;
		} catch ( InvalidArgumentException $e ) {
			return $this->client_error( 'rest_invalid_export', $e->getMessage() );
		} catch ( Throwable $e ) {
			return $this->server_error( 'export', $e );
		}
	}

	/**
	 * Return every registered type, its complete field list, and labels.
	 */
	public function fields_request( $request ): WP_REST_Response {
		$fields = $this->manager->get_all_fields();
		$labels = method_exists( $this->manager, 'get_field_labels' ) ? $this->manager->get_field_labels() : array();
		$types  = class_exists( 'WP_PE_Exporter_Helper' ) ? WP_PE_Exporter_Helper::get_type_labels() : array();

		return new WP_REST_Response(
			array(
				'fields' => $fields,
				'labels' => $labels,
				'types'  => $types,
			),
			200
		);
	}

	/**
	 * Emit a previously registered binary response after core sent its headers.
	 *
	 * @param bool             $served   Whether another handler already served it.
	 * @param WP_HTTP_Response $response REST response.
	 * @param WP_REST_Request  $request  REST request.
	 * @param WP_REST_Server   $server   REST server.
	 * @return bool
	 */
	public function serve_binary( $served, $response, $request, $server ): bool {
		if ( $served || ! is_object( $response ) ) {
			return (bool) $served;
		}
		$key = spl_object_id( $response );
		if ( ! isset( $this->binary_responses[ $key ] ) ) {
			return (bool) $served;
		}

		$content = $this->binary_responses[ $key ]['content'];
		unset( $this->binary_responses[ $key ] );
		echo $content; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- Byte-intact export.
		return true;
	}

	/**
	 * Audit every matched plugin route, including validation/permission failures.
	 * No Authorization header, nonce, exported rows, or binary content is logged.
	 *
	 * @param WP_HTTP_Response $response REST response.
	 * @param WP_REST_Server   $server   REST server.
	 * @param WP_REST_Request  $request  REST request.
	 * @return WP_HTTP_Response
	 */
	public function log_request( $response, $server, $request ) {
		$route = is_object( $request ) && method_exists( $request, 'get_route' ) ? $request->get_route() : '';
		$route = is_string( $route ) ? rtrim( $route, '/' ) : '';
		if ( ! preg_match( '~^/wp-persian-extractor/v1/(analyze|export|fields)$~', $route, $matches ) ) {
			return $response;
		}

		$action = 'rest_' . $matches[1];
		$status = is_object( $response ) && method_exists( $response, 'get_status' ) ? (int) $response->get_status() : 500;
		$data   = is_object( $response ) && method_exists( $response, 'get_data' ) ? $response->get_data() : null;
		if ( 429 === $status && is_array( $data ) && isset( $data['data']['retry_after'] ) && is_numeric( $data['data']['retry_after'] ) && is_object( $response ) ) {
			$response->header( 'Retry-After', (string) max( 1, (int) $data['data']['retry_after'] ) );
		}

		$params = array();
		if ( is_object( $request ) && method_exists( $request, 'get_params' ) ) {
			$all_params = $request->get_params();
			if ( is_array( $all_params ) ) {
				foreach ( array( 'selections', 'filters', 'format' ) as $key ) {
					if ( array_key_exists( $key, $all_params ) ) {
						$params[ $key ] = $all_params[ $key ];
					}
				}
			}
		}

		$payload = array(
			'route'   => $route,
			'method'  => is_object( $request ) && method_exists( $request, 'get_method' ) ? $request->get_method() : '',
			'status'  => $status,
			'success' => $status < 400,
			'params'  => $params,
		);
		if ( $status >= 400 ) {
			$payload['error'] = array(
				'code'    => is_array( $data ) && isset( $data['code'] ) && is_scalar( $data['code'] ) ? sanitize_key( (string) $data['code'] ) : 'rest_error',
				'message' => is_array( $data ) && isset( $data['message'] ) && is_scalar( $data['message'] ) ? sanitize_text_field( (string) $data['message'] ) : '',
			);
		}

		try {
			global $wpdb;
			if ( ! isset( $wpdb ) || ! is_object( $wpdb ) || ! method_exists( $wpdb, 'insert' ) ) {
				throw new RuntimeException( 'WordPress database object is unavailable.' );
			}
			$prefix = isset( $wpdb->prefix ) && is_string( $wpdb->prefix ) ? $wpdb->prefix : 'wp_';
			$table  = $prefix . 'wp_pe_logs';
			$inserted = $wpdb->insert(
				$table,
				array(
					'user_id'    => (int) get_current_user_id(),
					'action'     => $action,
					'payload'    => $this->shorten_json( $payload ),
					'created_at' => function_exists( 'current_time' ) ? current_time( 'mysql', true ) : gmdate( 'Y-m-d H:i:s' ),
				),
				array( '%d', '%s', '%s', '%s' )
			);
			if ( false === $inserted ) {
				throw new RuntimeException( 'Could not write the REST audit log.' );
			}
		} catch ( Throwable $e ) {
			error_log( 'WP Persian Extractor REST audit log failed: ' . $e->getMessage() );
			if ( $status < 400 ) {
				if ( is_object( $response ) ) {
					unset( $this->binary_responses[ spl_object_id( $response ) ] );
				}
				$error = new WP_Error(
					'rest_audit_log_failed',
					__( 'ثبت لاگ درخواست ممکن نشد؛ پاسخ برای ایمنی متوقف شد.', 'wp-persian-extractor' ),
					array( 'status' => 500 )
				);
				return function_exists( 'rest_convert_error_to_response' ) ? rest_convert_error_to_response( $error ) : new WP_REST_Response( array( 'code' => 'rest_audit_log_failed', 'message' => $error->get_error_message() ), 500 );
			}
		}

		return $response;
	}

	/**
	 * Encode and, when necessary, shorten a payload to valid JSON of at most
	 * 1,000 characters. The fallback also works without mbstring.
	 */
	private function shorten_json( array $payload ): string {
		$flags = JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_INVALID_UTF8_SUBSTITUTE;
		$json  = wp_json_encode( $payload, $flags );
		if ( ! is_string( $json ) ) {
			return '{"error":"json_encoding_failed"}';
		}
		if ( $this->text_length( $json ) <= self::LOG_LIMIT ) {
			return $json;
		}

		$prefix_length = 900;
		while ( $prefix_length > 0 ) {
			$prefix = $this->text_substr( $json, 0, $prefix_length );
			$short  = wp_json_encode( array( 'truncated' => true, 'prefix' => $prefix ), $flags );
			if ( is_string( $short ) && $this->text_length( $short ) <= self::LOG_LIMIT ) {
				return $short;
			}
			$overflow = is_string( $short ) ? $this->text_length( $short ) - self::LOG_LIMIT : $prefix_length;
			$prefix_length = max( 0, $prefix_length - max( 1, $overflow ) );
		}

		return '{"truncated":true}';
	}

	private function text_length( string $value ): int {
		return function_exists( 'mb_strlen' ) ? mb_strlen( $value, 'UTF-8' ) : strlen( $value );
	}

	private function text_substr( string $value, int $start, int $length ): string {
		return function_exists( 'mb_substr' ) ? mb_substr( $value, $start, $length, 'UTF-8' ) : substr( $value, $start, $length );
	}

	private function client_error( string $code, string $message ): WP_Error {
		return new WP_Error( $code, sanitize_text_field( $message ), array( 'status' => 400 ) );
	}

	private function server_error( string $action, Throwable $e ): WP_Error {
		error_log( sprintf( 'WP Persian Extractor REST %s failed (%s): %s', $action, get_class( $e ), $e->getMessage() ) );
		return new WP_Error(
			'rest_server_error',
			__( 'خطای داخلی هنگام پردازش درخواست رخ داد. لطفاً لاگ سرور را بررسی کنید.', 'wp-persian-extractor' ),
			array( 'status' => 500 )
		);
	}
}

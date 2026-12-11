<?php
/**
 * Plugin Name:       استخراج لایهای متادیتای محتوا — سرزمین آریان
 * Plugin URI:        https://github.com/sarzaminaryan-arch/S.A.1
 * Description:       نسخهٔ ۰٫۱ فقطخواندنی: وضعیت و export لایهای شناسنامه/سئو/اوجی/کانونیکال مقالات زنده، ویژهٔ جریان «استخراج ← ویرایش در Google Sheets ← جایگزاری امن». هیچ نوشتنی، هیچ جدول و هیچ مسیر عمومی بینام و نشان ندارد.
 * Version:           0.1.0
 * Requires at least: 6.4
 * Requires PHP:      7.4
 * Author:            سرزمین آریان
 * License:           GPL v2 or later
 * Text Domain:       sa-content-metadata
 *
 * @package SA_Content_Metadata
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'SA_CM_VERSION', '0.1.0' );
define( 'SA_CM_NAMESPACE', 'sa-meta/v1' );

/**
 * پل فقطخواندنی لایهها.
 *
 * منبع واحد سئو در این سایت قالب است (sa_seo_*)؛ کلیدهای rank_math_*
 * فقط برای گزارش/مقایسه خوانده میشوند و هرگز نوشته نمیشوند.
 */
final class SA_Content_Metadata {

	/** @var array<string,string[]> لایه => کلیدهای postmeta. */
	const LAYERS = array(
		'L0' => array(),
		'L1' => array(),
		'L2' => array( 'sa_seo_title', 'rank_math_title' ),
		'L3' => array( 'sa_seo_description', 'rank_math_description' ),
		'L4' => array( 'sa_og_title', 'sa_og_description', 'sa_focus_keyword' ),
		'L5' => array( 'rank_math_canonical_url', 'rank_math_robots' ),
	);

	/** @var string[] نوعهای محتوای عمومی سایت. */
	const POST_TYPES = array( 'city', 'province', 'attraction', 'post', 'page', 'guide' );

	/** شروع: فقط ثبت مسیرها روی rest_api_init. */
	public static function init() {
		add_action( 'rest_api_init', array( __CLASS__, 'register_routes' ) );
	}

	/** @param string $layer شناسهٔ لایه (بی‌توجه به بزرگی/کوچکی حرف). @return bool */
	public static function valid_layer( $layer ) {
		return is_string( $layer ) && array_key_exists( strtoupper( $layer ), self::LAYERS );
	}

	/** @param string $layer شناسهٔ خام. @return string شناسهٔ بزرگ‌حرف (L0..L5). */
	public static function normalize_layer( $layer ) {
		$layer = strtoupper( (string) $layer );
		return in_array( $layer, array_keys( self::LAYERS ), true ) ? $layer : '';
	}

	/** ثبت دو مسیر فقطخواندنی. */
	public static function register_routes() {
		register_rest_route(
			SA_CM_NAMESPACE,
			'/status',
			array(
				'methods'             => WP_REST_Server::READABLE,
				'callback'            => array( __CLASS__, 'status' ),
				'permission_callback' => function () {
					return current_user_can( 'edit_posts' );
				},
			)
		);

		register_rest_route(
			SA_CM_NAMESPACE,
			'/export',
			array(
				'methods'             => WP_REST_Server::READABLE,
				'callback'            => array( __CLASS__, 'export' ),
				'permission_callback' => function () {
					return current_user_can( 'edit_posts' );
				},
				'args'                => array(
					'layer'     => array(
						'required'          => true,
						'sanitize_callback' => array( __CLASS__, 'normalize_layer' ),
						'validate_callback' => array( __CLASS__, 'valid_layer' ),
					),
					'post_type' => array(
						'default'           => '',
						'sanitize_callback' => 'sanitize_key',
					),
					'page'      => array(
						'default'           => 1,
						'sanitize_callback' => 'absint',
					),
					'per_page'  => array(
						'default'           => 100,
						'sanitize_callback' => array( __CLASS__, 'clamp_per_page' ),
					),
				),
			)
		);
	}

	/** @param mixed $v مقدار خام. @return int همیشه ۱..۱۰۰. */
	public static function clamp_per_page( $v ) {
		return min( 100, max( 1, absint( $v ) ) );
	}

	/** @return WP_REST_Response */
	public static function status() {
		$counts = array();
		foreach ( self::POST_TYPES as $type ) {
			if ( ! post_type_exists( $type ) ) {
				continue;
			}
			$c              = wp_count_posts( $type );
			$counts[ $type ] = isset( $c->publish ) ? (int) $c->publish : 0;
		}

		return rest_ensure_response(
			array(
				'plugin'           => 'sa-content-metadata',
				'version'          => SA_CM_VERSION,
				'seo_source'       => 'theme:sa_*',
				'generated_at'     => gmdate( 'c' ),
				'layers'           => array_keys( self::LAYERS ),
				'post_types'       => $counts,
				'write_endpoints'  => 'not implemented in 0.1.0 — read-only',
				'owner_approval'   => 'required before any future /apply',
			)
		);
	}

	/**
	 * خروجی یک صفحه از یک لایه.
	 *
	 * @param WP_REST_Request $request درخواست.
	 * @return WP_REST_Response|WP_Error
	 */
	public static function export( $request ) {
		$layer = (string) $request->get_param( 'layer' );
		if ( ! self::valid_layer( $layer ) ) {
			return new WP_Error( 'sa_cm_bad_layer', 'لایهٔ نامعتبر است.', array( 'status' => 400 ) );
		}

		$type_filter = (string) $request->get_param( 'post_type' );
		$types       = $type_filter ? array( $type_filter ) : self::POST_TYPES;
		$types       = array_values( array_filter( $types, 'post_type_exists' ) );
		if ( empty( $types ) ) {
			return new WP_Error( 'sa_cm_no_type', 'هیچ نوع محتوای معتبری یافت نشد.', array( 'status' => 400 ) );
		}

		$page = max( 1, absint( $request->get_param( 'page' ) ) );
		$per  = self::clamp_per_page( $request->get_param( 'per_page' ) );
		if ( $per < 1 ) {
			$per = 100;
		}

		$query = new WP_Query(
			array(
				'post_type'              => $types,
				'post_status'            => 'publish',
				'posts_per_page'         => $per,
				'paged'                  => $page,
				'orderby'                => 'ID',
				'order'                  => 'ASC',
				'no_found_rows'          => false,
				'update_post_meta_cache' => true,
			)
		);

		$fields = self::LAYERS[ $layer ];
		$rows   = array();
		foreach ( $query->posts as $post ) {
			$row = array(
				'wp_id'         => (int) $post->ID,
				'post_type'     => (string) $post->post_type,
				'slug'          => (string) $post->post_name,
				'title'         => (string) $post->post_title,
				'permalink'     => (string) get_permalink( $post ),
				'date_modified' => (string) $post->post_modified_gmt,
				'layer'         => $layer,
			);

			$hash_src = (string) $post->ID . '|' . (string) $post->post_modified_gmt . '|' . $layer;
			foreach ( $fields as $key ) {
				$value          = get_post_meta( $post->ID, $key, true );
				$row[ $key ]    = is_scalar( $value ) ? (string) $value : '';
				$hash_src      .= '|' . $key . '=' . $row[ $key ];
			}

			if ( 'L0' === $layer || 'L1' === $layer ) {
				$row['content_hash'] = hash( 'sha256', (string) $post->post_content );
				$hash_src           .= '|' . $row['content_hash'];
				if ( 'L1' === $layer ) {
					preg_match_all( '/<h1[^>]*>(.*?)<\/h1>/is', (string) $post->post_content, $matches );
					$row['h1_count'] = count( $matches[0] );
					$row['h1']       = isset( $matches[1][0] ) ? trim( wp_strip_all_tags( $matches[1][0] ) ) : '';
				}
			}

			$row['base_hash'] = substr( hash( 'sha256', $hash_src ), 0, 16 );
			$rows[]           = $row;
		}

		$response = rest_ensure_response(
			array(
				'layer'       => $layer,
				'page'        => $page,
				'per_page'    => $per,
				'total'       => (int) $query->found_posts,
				'total_pages' => (int) $query->max_num_pages,
				'rows'        => $rows,
			)
		);
		$response->header( 'X-WP-Total', (string) (int) $query->found_posts );
		$response->header( 'X-WP-TotalPages', (string) (int) $query->max_num_pages );
		$response->header( 'X-SA-Layer', $layer );
		return $response;
	}
}

SA_Content_Metadata::init();

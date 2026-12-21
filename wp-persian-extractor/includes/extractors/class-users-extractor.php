<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Extract users with WP_User_Query.
 */
class WP_PE_Users_Extractor implements WP_PE_Extractor_Interface {

	/**
	 * Get selectable field names.
	 *
	 * @return array<int, string>
	 */
	public function get_fields(): array {
		return array( 'user_id', 'user_login', 'display_name', 'user_email', 'roles', 'registered_at' );
	}

	/**
	 * Extract users. Supports role and search filters.
	 *
	 * @param array $filters User filters.
	 * @return array<int, array<string, mixed>>
	 */
	public function extract( array $filters ): array {
		$args = array(
			'count_total' => false,
			'fields'      => 'all',
			'orderby'     => 'ID',
			'order'       => 'ASC',
		);

		$role = $this->key_filter( $filters, 'role' );
		if ( '' !== $role ) {
			$args['role'] = $role;
		}

		$search = $this->text_filter( $filters, 'search' );
		if ( '' !== $search ) {
			$args['search']         = '*' . $search . '*';
			$args['search_columns'] = array( 'user_login', 'user_email', 'display_name' );
		}

		$query = new WP_User_Query( $args );
		$users = $query->get_results();
		$rows  = array();

		if ( ! is_array( $users ) ) {
			return $rows;
		}

		foreach ( $users as $user ) {
			if ( ! $user instanceof WP_User ) {
				continue;
			}

			$roles = is_array( $user->roles ) ? $user->roles : array();
			$rows[] = array(
				'user_id'       => (int) $user->ID,
				'user_login'    => (string) $user->user_login,
				'display_name'  => (string) $user->display_name,
				'user_email'    => (string) $user->user_email,
				'roles'         => array_values( array_map( 'strval', $roles ) ),
				'registered_at' => (string) $user->user_registered,
			);
		}

		return $rows;
	}

	/**
	 * Read a text filter.
	 *
	 * @param array  $filters Query filters.
	 * @param string $key     Filter key.
	 * @return string
	 */
	private function text_filter( array $filters, string $key ): string {
		if ( ! isset( $filters[ $key ] ) || ! is_scalar( $filters[ $key ] ) ) {
			return '';
		}

		return sanitize_text_field( wp_unslash( (string) $filters[ $key ] ) );
	}

	/**
	 * Read a key filter.
	 *
	 * @param array  $filters Query filters.
	 * @param string $key     Filter key.
	 * @return string
	 */
	private function key_filter( array $filters, string $key ): string {
		if ( ! isset( $filters[ $key ] ) || ! is_scalar( $filters[ $key ] ) ) {
			return '';
		}

		return sanitize_key( wp_unslash( (string) $filters[ $key ] ) );
	}
}

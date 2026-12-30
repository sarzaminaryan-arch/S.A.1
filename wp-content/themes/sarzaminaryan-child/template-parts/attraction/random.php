<?php
/**
 * «چهار دیدنی دیگر» — four random attractions at the end of every article.
 *
 * Owner order (v2.30.0): after every article, show four other attractions picked
 * at random. The block is deliberately topic-free: the point is discovery, so a
 * visitor who lands on a mountain article can still be pulled into a bazaar.
 *
 * Pool order (each step widens, never repeats):
 *   1. the same county  (meta `sa_city_id`)
 *   2. the same province (meta `sa_province_id`)
 *   3. the whole country
 * Each step is `orderby => rand`, and ids already picked — plus the ids the page
 * already shows (`$args['exclude']`) — are excluded, so the reader never sees the
 * same card twice and the block cannot come back empty while the site has four
 * other published attractions.
 *
 * Mobile layout is CSS (`≤ 40rem`: small thumb beside the title, four rows), the
 * markup stays one list.
 *
 * @package Sarzaminaryan_Child
 * @since   2.30.0
 *
 * @param array $args Optional. {
 *     @type int   $count   How many cards (default 4).
 *     @type int[] $exclude IDs already on the page.
 * }
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

// `set_query_var( 'args', … )` wins over a local $args, so support both.
$sa_ran_args_in = isset( $args ) && is_array( $args ) ? $args : array();
$sa_ran_count   = isset( $sa_ran_args_in['count'] ) ? max( 1, (int) $sa_ran_args_in['count'] ) : 4;
$sa_ran_exclude = isset( $sa_ran_args_in['exclude'] ) ? array_filter( array_map( 'absint', (array) $sa_ran_args_in['exclude'] ) ) : array();
$sa_ran_current = (int) get_the_ID();

if ( $sa_ran_current ) {
	$sa_ran_exclude[] = $sa_ran_current;
}

$sa_ran_base = array(
	'post_type'           => 'attraction',
	'post_status'         => 'publish',
	'posts_per_page'      => $sa_ran_count,
	'orderby'             => 'rand',
	'no_found_rows'       => true,
	'ignore_sticky_posts' => true,
	'fields'              => 'ids',
);

/* Narrowest pool first: the attraction's own county, then its province, then Iran. */
$sa_ran_pools = array();

if ( $sa_ran_current && 'attraction' === get_post_type( $sa_ran_current ) ) {
	$sa_ran_city_id     = (int) get_post_meta( $sa_ran_current, 'sa_city_id', true );
	$sa_ran_province_id = (int) get_post_meta( $sa_ran_current, 'sa_province_id', true );

	if ( $sa_ran_city_id ) {
		$sa_ran_pools[] = array(
			'meta_query' => array( // phpcs:ignore WordPress.DB.SlowDBQuery.slow_db_query_meta_query -- one indexed key, bounded by the county.
				array(
					'key'   => 'sa_city_id',
					'value' => $sa_ran_city_id,
				),
			),
		);
	}

	if ( $sa_ran_province_id ) {
		$sa_ran_pools[] = array(
			'meta_query' => array( // phpcs:ignore WordPress.DB.SlowDBQuery.slow_db_query_meta_query -- one indexed key.
				array(
					'key'   => 'sa_province_id',
					'value' => $sa_ran_province_id,
				),
			),
		);
	}
}

$sa_ran_pools[] = array(); // The whole country.

$sa_ran_ids = array();

foreach ( $sa_ran_pools as $sa_ran_pool ) {
	if ( count( $sa_ran_ids ) >= $sa_ran_count ) {
		break;
	}

	$sa_ran_args                = array_merge( $sa_ran_base, $sa_ran_pool );
	$sa_ran_args['posts_per_page'] = $sa_ran_count - count( $sa_ran_ids );
	$sa_ran_args['post__not_in']   = array_values( array_unique( array_merge( $sa_ran_exclude, $sa_ran_ids ) ) );

	foreach ( (array) get_posts( $sa_ran_args ) as $sa_ran_found ) {
		$sa_ran_ids[] = (int) $sa_ran_found;
	}
}

if ( empty( $sa_ran_ids ) ) {
	return;
}

/*
 * The pool used `fields => ids` (cheap), so hydrate only the chosen four and
 * prime their meta cache in one query for the permalinks and the county labels.
 */
$sa_ran_posts = get_posts(
	array(
		'post_type'           => 'attraction',
		'post_status'         => 'publish',
		'post__in'            => $sa_ran_ids,
		'orderby'             => 'post__in',
		'posts_per_page'      => count( $sa_ran_ids ),
		'no_found_rows'       => true,
		'ignore_sticky_posts' => true,
		'update_post_meta_cache' => true,
	)
);

if ( empty( $sa_ran_posts ) ) {
	return;
}

$sa_ran_badge = function_exists( 'sa_type_badge' ) ? sa_type_badge( 'attraction' ) : 'دیدنی';
?>
<section id="sa-random-attractions" class="sa-rand" aria-labelledby="sa-rand-heading">
	<div class="sa-rand__head">
		<span class="sa-rand__eyebrow">ادامهٔ گشت در سرزمین آریان</span>
		<h2 id="sa-rand-heading" class="sa-rand__title">چهار دیدنی دیگر برای دیدن</h2>
	</div>

	<ul class="sa-rand__list" role="list">
		<?php foreach ( $sa_ran_posts as $sa_ran_post ) : ?>
			<?php
			if ( ! $sa_ran_post instanceof WP_Post ) {
				continue;
			}
			$sa_ran_link  = get_permalink( $sa_ran_post );
			$sa_ran_title = get_the_title( $sa_ran_post );
			$sa_ran_thumb = function_exists( 'sa_2026_cover' )
				? (string) sa_2026_cover( $sa_ran_post->ID, 'medium' )
				: (string) get_the_post_thumbnail_url( $sa_ran_post->ID, 'medium' );
			$sa_ran_where = '';
			if ( function_exists( 'sa_get_parent' ) ) {
				$sa_ran_city_post = sa_get_parent( $sa_ran_post->ID, 'city' );
				if ( $sa_ran_city_post instanceof WP_Post ) {
					$sa_ran_where = function_exists( 'sa_county_name' ) ? sa_county_name( $sa_ran_city_post ) : get_the_title( $sa_ran_city_post );
				}
			}
			?>
			<li class="sa-rand__item">
				<a class="sa-rand__link" href="<?php echo esc_url( $sa_ran_link ); ?>">
					<span class="sa-rand__thumb">
						<img
							src="<?php echo esc_url( $sa_ran_thumb ); ?>"
							alt="<?php echo esc_attr( $sa_ran_title ); ?>"
							width="160"
							height="120"
							loading="lazy"
							decoding="async">
					</span>
					<span class="sa-rand__body">
						<span class="sa-rand__name"><?php echo esc_html( $sa_ran_title ); ?></span>
						<?php if ( '' !== $sa_ran_where ) : ?>
							<span class="sa-rand__where"><?php echo esc_html( $sa_ran_where ); ?></span>
						<?php endif; ?>
					</span>
					<span class="sa-rand__badge" aria-hidden="true"><?php echo esc_html( $sa_ran_badge ); ?></span>
				</a>
			</li>
		<?php endforeach; ?>
	</ul>
</section>

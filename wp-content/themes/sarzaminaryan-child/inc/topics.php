<?php
/**
 * دسته‌های مقاله: رتبه‌بندی، ورزش و فوتبال ایران (v2.51.0).
 *
 * The tree lives in data/topics.php (generated from data-model.yaml). This file creates the
 * terms, answers «which topic is this page about?» for the templates, and keeps an empty
 * category out of the menus and out of the index until its first article is published.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * The topic tree, keyed by category slug (parents before children).
 *
 * @since 2.51.0
 * @return array<string,array<string,mixed>>
 */
function sa_topics_data() {
	static $data = null;
	if ( null === $data ) {
		$data = (array) include SA_CHILD_DIR . 'data/topics.php';
	}

	return $data;
}

/**
 * Create the missing topic categories. An existing term is never renamed, moved or rewritten.
 *
 * @since 2.51.0
 * @return int Number of terms created.
 */
function sa_topics_seed() {
	if ( ! taxonomy_exists( 'category' ) ) {
		return 0;
	}

	$created = 0;
	foreach ( sa_topics_data() as $slug => $topic ) {
		if ( term_exists( $slug, 'category' ) ) {
			continue;
		}
		$args = array(
			'slug'        => $slug,
			'description' => $topic['description'],
		);
		if ( '' !== $topic['parent'] ) {
			$parent = get_term_by( 'slug', $topic['parent'], 'category' );
			if ( ! $parent ) {
				continue; // The next upgrade retries; a child is never created at the top level.
			}
			$args['parent'] = (int) $parent->term_id;
		}
		$term = wp_insert_term( $topic['name'], 'category', $args );
		if ( ! is_wp_error( $term ) ) {
			$created++;
		}
	}

	return $created;
}

/**
 * Slugs of a topic and its children.
 *
 * @since 2.51.0
 * @param string $slug Topic slug.
 * @return array<int,string>
 */
function sa_topic_family( $slug ) {
	$family = array();
	foreach ( sa_topics_data() as $key => $topic ) {
		if ( $key === $slug || $topic['parent'] === $slug ) {
			$family[] = $key;
		}
	}

	return $family;
}

/**
 * Whether a topic, or one of its children, has a published article.
 *
 * @since 2.51.0
 * @param string $slug Topic slug.
 * @return bool
 */
function sa_topic_has_posts( $slug ) {
	foreach ( sa_topic_family( $slug ) as $key ) {
		$term = get_term_by( 'slug', $key, 'category' );
		if ( $term && (int) $term->count > 0 ) {
			return true;
		}
	}

	return false;
}

/**
 * Archive URL of a topic, or '' while the term does not exist.
 *
 * @since 2.51.0
 * @param string $slug Topic slug.
 * @return string
 */
function sa_topic_url( $slug ) {
	$term = get_term_by( 'slug', $slug, 'category' );
	if ( ! $term ) {
		return '';
	}
	$link = get_term_link( $term );

	return is_wp_error( $link ) ? '' : (string) $link;
}

/**
 * Topic slug of a post: a child category wins over its parent; '' for any other post.
 *
 * @since 2.51.0
 * @param int $post_id Post ID.
 * @return string
 */
function sa_topic_of_post( $post_id ) {
	$found = '';
	$data  = sa_topics_data();
	foreach ( (array) get_the_category( (int) $post_id ) as $term ) {
		if ( ! is_object( $term ) || ! isset( $data[ $term->slug ] ) ) {
			continue;
		}
		if ( '' !== $data[ $term->slug ]['parent'] ) {
			return (string) $term->slug;
		}
		$found = (string) $term->slug;
	}

	return $found;
}

/**
 * Topic slug of the current request (category archive or article), or ''.
 *
 * @since 2.51.0
 * @return string
 */
function sa_topic_current() {
	if ( is_category() ) {
		$term = get_queried_object();
		$slug = is_object( $term ) && isset( $term->slug ) ? (string) $term->slug : '';

		return isset( sa_topics_data()[ $slug ] ) ? $slug : '';
	}
	if ( is_singular( 'post' ) ) {
		return sa_topic_of_post( (int) get_queried_object_id() );
	}

	return '';
}

/**
 * Site section of the current request: `rankings`, `sport` or ''.
 *
 * @since 2.51.0
 * @return string
 */
function sa_topic_section() {
	$slug = sa_topic_current();

	return '' === $slug ? '' : (string) sa_topics_data()[ $slug ]['section'];
}

/**
 * Breadcrumb trail of a topic (parent first).
 *
 * @since 2.51.0
 * @param string $slug Topic slug.
 * @return array<int,array{name:string,url:string}>
 */
function sa_topic_trail( $slug ) {
	$data = sa_topics_data();
	if ( ! isset( $data[ $slug ] ) ) {
		return array();
	}

	$trail = array();
	foreach ( array_filter( array( $data[ $slug ]['parent'], $slug ) ) as $key ) {
		$trail[] = array(
			'name' => $data[ $key ]['name'],
			'url'  => sa_topic_url( $key ),
		);
	}

	return $trail;
}

/**
 * Live ranking tables that belong to a topic.
 *
 * @since 2.51.0
 * @param string $slug Topic slug.
 * @return array<int,array{label:string,url:string}>
 */
function sa_topic_indicator_links( $slug ) {
	$data = sa_topics_data();
	$base = function_exists( 'sa_rankings_page_url' ) ? sa_rankings_page_url() : '';
	if ( '' === $base || ! isset( $data[ $slug ] ) || ! sa_rankings_enabled() ) {
		return array();
	}

	$links = array();
	foreach ( $data[ $slug ]['indicators'] as $key ) {
		$indicator = sa_rankings_indicator( $key );
		if ( ! $indicator ) {
			continue;
		}
		$links[] = array(
			'label' => (string) $indicator['label'],
			'url'   => sa_rankings_url( $base, array( 'level' => 'province', 'indicator' => $key ) ) . '#sa-rank-table',
		);
	}

	return $links;
}

/**
 * Menu entry of a top-level topic, or an empty array while it has no article.
 *
 * @since 2.51.0
 * @param string $slug Top-level topic slug.
 * @return array{label:string,sub:string,url:string,key:string,active:bool}|array{}
 */
function sa_topic_nav_item( $slug ) {
	$data = sa_topics_data();
	if ( ! isset( $data[ $slug ] ) || ! sa_topic_has_posts( $slug ) ) {
		return array();
	}
	$url = sa_topic_url( $slug );
	if ( '' === $url ) {
		return array();
	}

	return array(
		'label'  => $data[ $slug ]['nav'],
		'sub'    => 'فوتبال، باشگاه‌ها و قهرمانان به تفکیک استان و شهر',
		'url'    => $url,
		'key'    => $data[ $slug ]['section'],
		'active' => $data[ $slug ]['section'] === sa_topic_section(),
	);
}

/**
 * Add the sport section to the owner's own WordPress header menu, once it has an article.
 *
 * @since 2.51.0
 * @param string $items Menu HTML.
 * @param object $args  `wp_nav_menu()` arguments.
 * @return string
 */
function sa_topics_menu_item( $items, $args ) {
	$location = ( is_object( $args ) && isset( $args->theme_location ) ) ? (string) $args->theme_location : '';
	$entry    = 'primary' === $location ? sa_topic_nav_item( 'sport-iran' ) : array();
	if ( ! $entry || false !== strpos( (string) $items, $entry['url'] ) ) {
		return $items;
	}

	return $items . sprintf( '<li class="menu-item sa-2026-nav-sport"><a href="%s">%s</a></li>', esc_url( $entry['url'] ), esc_html( $entry['label'] ) );
}
add_filter( 'wp_nav_menu_items', 'sa_topics_menu_item', 21, 2 );

/**
 * A topic without a published article is `noindex, follow`; the first article lifts it.
 *
 * Runs after sa_seo_robots() (20).
 *
 * @since 2.51.0
 * @param array $robots Robots directives.
 * @return array
 */
function sa_topics_robots( $robots ) {
	$slug = is_category() ? sa_topic_current() : '';
	if ( '' === $slug || sa_topic_has_posts( $slug ) ) {
		return $robots;
	}
	unset( $robots['index'], $robots['max-image-preview'], $robots['max-snippet'], $robots['max-video-preview'] );
	$robots['noindex'] = true;
	$robots['follow']  = true;

	return $robots;
}
add_filter( 'wp_robots', 'sa_topics_robots', 25 );

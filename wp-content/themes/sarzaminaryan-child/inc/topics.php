<?php
/**
 * دسته‌های مقاله: رتبه‌بندی، ورزش و فوتبال ایران (v2.51.0).
 *
 * data/topics.php (generated from data-model.yaml and topics.csv) is only the plan. A category
 * is created at the moment its first planned article is published, never before (v2.51.1).
 * This file also answers «which topic is this page about?» for the templates.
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
 * Category of a planned article, by the slug of the article ('' for any other post).
 *
 * @since 2.51.1
 * @param string $post_name Post slug.
 * @return string
 */
function sa_topic_planned_for( $post_name ) {
	foreach ( sa_topics_data() as $slug => $topic ) {
		if ( in_array( (string) $post_name, $topic['articles'], true ) ) {
			return (string) $slug;
		}
	}

	return '';
}

/**
 * Term ID of a planned category; creates it, and its parent first, when it does not exist.
 *
 * An existing term is never renamed, moved or rewritten.
 *
 * @since 2.51.1
 * @param string $slug Topic slug.
 * @return int 0 on failure.
 */
function sa_topic_term_id( $slug ) {
	$data = sa_topics_data();
	if ( ! isset( $data[ $slug ] ) ) {
		return 0;
	}
	$term = get_term_by( 'slug', $slug, 'category' );
	if ( $term ) {
		return (int) $term->term_id;
	}

	$args = array(
		'slug'        => $slug,
		'description' => $data[ $slug ]['description'],
	);
	if ( '' !== $data[ $slug ]['parent'] ) {
		$args['parent'] = sa_topic_term_id( $data[ $slug ]['parent'] );
		if ( ! $args['parent'] ) {
			return 0; // A child is never created at the top level.
		}
	}
	$term = wp_insert_term( $data[ $slug ]['name'], 'category', $args );

	return is_wp_error( $term ) ? 0 : (int) $term['term_id'];
}

/**
 * File a planned article in its category when it is published for the first time
 * (RNK articles: on every publish save, v2.55.28).
 *
 * A category chosen by the owner wins — except RNK articles, which always belong
 * to «۱۰۰ رنکینگ». `wp_after_insert_post` runs after the editor and the
 * REST API have saved their own terms.
 *
 * @since 2.51.1
 * @param int          $post_id Post ID.
 * @param WP_Post      $post    Post.
 * @param bool         $update  Whether an existing post was updated.
 * @param WP_Post|null $before  Post before the update.
 * @return void
 */
function sa_topics_file_article( $post_id, $post, $update, $before ) {
	if ( 'post' !== $post->post_type || 'publish' !== $post->post_status ) {
		return;
	}
	$slug = sa_topic_planned_for( $post->post_name );
	if ( '' === $slug ) {
		return;
	}
	$is_100 = '100-rankings' === $slug;
	// v2.55.28 (owner report): RNK articles must be re-filed on EVERY publish
	// save, not only at first publish. The 30 already-published RNK articles
	// (publish → publish edits, and the article-ZIP update path which sets a
	// transitional category before its final wp_update_post) were missed by
	// the first-publish-only gate. Other topics keep the owner-wins rule.
	if ( ! $is_100 && $before && 'publish' === $before->post_status ) {
		return;
	}
	if ( ! $is_100 && '' !== sa_topic_of_post( $post_id ) ) {
		return; // An owner-chosen category wins for every topic except «۱۰۰ رنکینگ».
	}
	$term_id = sa_topic_term_id( $slug );
	if ( $term_id ) {
		$data = sa_topics_data();
		$keep = array();
		foreach ( array_map( 'intval', wp_get_post_categories( $post_id ) ) as $cat_id ) {
			if ( (int) get_option( 'default_category' ) === $cat_id ) {
				continue;
			}
			$term = get_term( $cat_id, 'category' );
			if ( $term && ! is_wp_error( $term ) && isset( $data[ $term->slug ] ) ) {
				continue; // Drop transitional planned topics; the slug's planned topic wins.
			}
			$keep[] = $cat_id;
		}
		$new_cats = array_values( array_unique( array_merge( $keep, array( $term_id ) ) ) );
		$old_cats = array_map( 'intval', wp_get_post_categories( $post_id ) );
		$sorted_new = $new_cats;
		$sorted_old = $old_cats;
		sort( $sorted_new );
		sort( $sorted_old );
		if ( $sorted_new !== $sorted_old ) {
			wp_set_post_categories( $post_id, $new_cats );
		}
	}
}
add_action( 'wp_after_insert_post', 'sa_topics_file_article', 10, 4 );

/**
 * v2.55.27 (owner order): file already-imported RNK articles in «۱۰۰ رنکینگ».
 *
 * Articles imported before model 1.6 were filed under transitional
 * subcategories (or the default category) by their import packages, because
 * filing only ran at first publish. This one-time pass re-files every
 * existing post whose slug is planned under 100-rankings, creating the
 * parent and child first when needed. Non-topic categories are kept;
 * transitional planned topics are dropped.
 *
 * @return int Number of posts re-filed.
 */
function sa_topics_file_existing_rankings() {
	$data    = sa_topics_data();
	$planned = isset( $data['100-rankings']['articles'] ) ? (array) $data['100-rankings']['articles'] : array();
	$filed   = 0;
	$term_id = 0;
	if ( ! $planned ) {
		update_option( 'sa_100rankings_filed_25527', 0, false );
		return 0;
	}
	// v2.55.28: one query for every planned RNK slug (was 100 queries), so the
	// pass is cheap enough to run from the GP bridge as well as the legacy
	// upgrade path. The pass itself stays idempotent.
	$planned_set = array_flip( $planned );
	$posts       = get_posts(
		array(
			'post_name__in'    => $planned,
			'post_type'        => 'post',
			'post_status'      => array( 'publish', 'draft', 'pending', 'private' ),
			'posts_per_page'   => -1,
			'no_found_rows'    => true,
			'suppress_filters' => true,
		)
	);
	foreach ( (array) $posts as $post ) {
		if ( ! $post || ! isset( $post->ID, $post->post_name ) || ! isset( $planned_set[ $post->post_name ] ) ) {
			continue;
		}
		if ( ! $term_id ) {
			$term_id = sa_topic_term_id( '100-rankings' );
		}
		if ( ! $term_id ) {
			break;
		}
		$keep    = array();
		$dropped = false;
		foreach ( array_map( 'intval', wp_get_post_categories( $post->ID ) ) as $cat_id ) {
			$term = get_term( $cat_id, 'category' );
			if ( $term && ! is_wp_error( $term ) && '100-rankings' !== $term->slug && isset( $data[ $term->slug ] ) ) {
				$dropped = true;
				continue;
			}
			$keep[] = $cat_id;
		}
		if ( in_array( $term_id, $keep, true ) && ! $dropped ) {
			continue; // Already filed only under «۱۰۰ رنکینگ».
		}
		$keep[] = $term_id;
		wp_set_post_categories( $post->ID, array_values( array_unique( $keep ) ) );
		++$filed;
	}
	update_option( 'sa_100rankings_filed_25527', $filed, false );
	return $filed;
}

/**
 * Remove the planned categories that version 2.51.0 created without an article.
 *
 * A term that any post uses, in any status, is kept.
 *
 * @since 2.51.1
 * @return int Number of terms removed.
 */
function sa_topics_remove_unused() {
	$removed = 0;
	foreach ( array_reverse( array_merge( array_keys( sa_topics_data() ), array( 'housing-living' ) ) ) as $slug ) {
		$term = get_term_by( 'slug', $slug, 'category' );
		if ( ! $term || get_objects_in_term( (int) $term->term_id, 'category' ) || get_term_children( (int) $term->term_id, 'category' ) ) {
			continue;
		}
		if ( true === wp_delete_term( (int) $term->term_id, 'category' ) ) {
			$removed++;
		}
	}

	return $removed;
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
	if ( ! isset( $data[ $slug ] ) ) {
		return array();
	}
	$hub = sa_topic_hub_url( $slug );
	// ورزش (v2.55.4، دستور مالک): هاب ورزش برگهٔ مستقل است، نه بایگانی دسته؛
	// وقتی برگهٔ هاب منتشر شده، آیتم فهرست با همان ساخته می‌شود حتی اگر هنوز
	// مقاله‌ای در دستهٔ موضوع ثبت نشده باشد.
	$has_posts = sa_topic_has_posts( $slug ) || ( '' !== $hub );
	if ( ! $has_posts ) {
		return array();
	}
	$url = '' !== $hub ? $hub : sa_topic_url( $slug );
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
 * Published standalone hub-page URL for a topic, when one exists.
 *
 * v2.55.4: «ورزش و فوتبال» has a real page hub (/sports/) instead of a
 * category archive; other topics keep returning '' and behave as before.
 *
 * @since 2.55.4
 * @param string $slug Topic slug.
 * @return string
 */
function sa_topic_hub_url( $slug ) {
	if ( 'sport-iran' !== $slug || ! function_exists( 'get_page_by_path' ) ) {
		return '';
	}
	$page = get_page_by_path( 'sports' );
	if ( $page && isset( $page->post_status ) && 'publish' === $page->post_status && function_exists( 'get_permalink' ) ) {
		return (string) get_permalink( $page );
	}
	return '';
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

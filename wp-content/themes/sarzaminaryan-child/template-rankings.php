<?php
/**
 * Template Name: رتبه‌بندی شهرستان‌ها و استان‌های ایران
 * Template Post Type: page
 *
 * The rankings dashboard: a filterable league table of Iran's provinces and counties on the
 * 1395 census indicators (population, age structure, economic activity, literacy).
 *
 * Every view is a plain URL (`?level=…&indicator=…&province=…&q=…&dir=…&rank_page=…&county=…`,
 * `?c1=…&c2=…&c3=…&cdir=…`), so the page works without JavaScript (every form has a submit
 * button) and each filtered view can be linked. The scripts it relies on are the site's own
 * `assets/js/sa-2026.js`, which auto-submits the selects marked `data-sa-auto-submit`, and
 * `assets/js/rankings.js`, which submits a county picker as soon as a county is chosen and
 * lists matching counties under the competition fields as the visitor types. Filtered views
 * are marked `noindex,follow` in `inc/rankings.php`; the clean URL stays indexable.
 *
 * v2.50.3: after the league table come the competition block (two or three counties side by
 * side), the directory that links every province and county page, and the definitions.
 *
 * @package Sarzaminaryan_Child
 * @since   2.50.0
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

if ( ! function_exists( 'sa_rankings_enabled' ) || ! sa_rankings_enabled() ) {
	get_header();
	?>
	<main id="primary" class="sa-rank-page" dir="rtl" tabindex="-1">
		<p>این صفحه در حال حاضر غیرفعال است.</p>
	</main>
	<?php
	get_footer();
	return;
}

get_header();

while ( have_posts() ) :
	the_post();

	$sa_rank_args  = sa_rankings_request_args();
	$sa_rank_title = get_the_title();
	if ( ! $sa_rank_title ) {
		$sa_rank_title = 'رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران';
	}
	// v2.50.6: show the broad multi-indicator Persian title when the page still carries
	// the legacy English `Rankings` post_title (owner directive 2026-12-17).
	if ( 'rankings' === strtolower( trim( (string) $sa_rank_title ) ) ) {
		$sa_rank_title = 'رتبه‌بندی و مقایسهٔ شهرها و استان‌های ایران';
	}

	$sa_lfs_key = function_exists( 'sa_rankings_lfs_indicator_key' ) ? sa_rankings_lfs_indicator_key() : '';
	$sa_lfs_sel = ( '' !== $sa_lfs_key && function_exists( 'sa_rankings_lfs_resolve' ) ) ? sa_rankings_lfs_resolve() : array( 'slug' => '', 'matches' => array(), 'typed' => '', 'via' => '' );

	// v2.50.8: when the visitor asks for a specific level/indicator/county/comparison view,
	// put the requested table and comparison first and keep the LFS spotlight below it.
	// On the clean URL (or `?lfs=` only), avoid printing the 31-province table twice.
	$sa_has_table_filter = false;
	foreach ( array( 'level', 'indicator', 'province', 'county', 'q', 'c1', 'c2', 'c3', 'rank_page', 'dir' ) as $sa_param ) {
		if ( isset( $_GET[ $sa_param ] ) && is_scalar( $_GET[ $sa_param ] ) && '' !== trim( (string) wp_unslash( $_GET[ $sa_param ] ) ) ) { // phpcs:ignore WordPress.Security.NonceVerification.Recommended
			$sa_has_table_filter = true;
			break;
		}
	}

	// Landing on the clean URL opens the page's own topic — the province unemployment
	// ranking — while any explicit ?level=/indicator= link keeps the old behaviour.
	if ( '' !== $sa_lfs_key && ! isset( $_GET['level'] ) && ! isset( $_GET['indicator'] ) ) { // phpcs:ignore WordPress.Security.NonceVerification.Recommended
		$sa_rank_args['level']     = 'province';
		$sa_rank_args['indicator'] = $sa_lfs_key;
		$sa_rank_args['direction'] = 'asc';
	}
	$sa_show_rows       = ( '' === $sa_lfs_key || $sa_lfs_key !== $sa_rank_args['indicator'] || 'desc' === $sa_rank_args['direction'] );
	// v2.50.10 (Phase 4): on filtered views of other indicators (e.g. population_density),
	// keep a single choropleth map and compact payload instead of duplicating the full LFS
	// unemployment spotlight below; show a concise link card back to it instead.
	$sa_skip_lfs_below  = $sa_has_table_filter && $sa_show_rows && $sa_lfs_key !== $sa_rank_args['indicator'] && '' === $sa_lfs_sel['slug'] && '' === $sa_lfs_sel['typed'];
	$sa_lfs_html        = ( '' !== $sa_lfs_key && ! $sa_skip_lfs_below ) ? sa_rankings_lfs_sections_html( $sa_lfs_sel ) : '';
	if ( '' === $sa_lfs_html && ! $sa_skip_lfs_below ) {
		$sa_show_rows = true;
	}
	?>

	<main id="primary" class="sa-rank-page" dir="rtl" tabindex="-1">

		<nav class="sa-rank-page__crumb" aria-label="مسیر صفحه">
			<a href="<?php echo esc_url( home_url( '/' ) ); ?>">خانه</a>
			<span aria-hidden="true">/</span>
			<span aria-current="page"><?php echo esc_html( $sa_rank_title ); ?></span>
		</nav>

		<header class="sa-rank-page__head sa-rank-page__head--hero">
			<div class="sa-rank-page__head-row">
				<div class="sa-rank-page__head-copy">
					<span class="sa-rank-page__eyebrow"><i class="sa-rank-pulse" aria-hidden="true"></i> مرجع رسمی رتبه‌بندی و مقایسه · سرزمین آریان</span>
					<h1 class="sa-rank-page__title"><?php echo esc_html( $sa_rank_title ); ?></h1>
				</div>
				<?php
				if ( function_exists( 'sa_share_render_button' ) ) {
					sa_share_render_button(
						array(
							'url'   => get_permalink(),
							'title' => $sa_rank_title,
						)
					);
				}
				?>
			</div>
		</header>

		<?php
		// v2.55.14: Strict Light Hub Mode — prevent mega-page leak on ANY
		// province/county lookup (`?lfs=lorestan`, `?county=…`, `?q=…`, etc.).
		// Only the focused lookup result is shown, followed immediately by the
		// clean 9-card suggestion grid and related hubs strip. All offloaded
		// child sections (especially the 483-county directory) stay closed
		// unless `?sa_legacy=1` is explicitly supplied.
		$sa_force_legacy   = isset( $_GET['sa_legacy'] ) && '1' === (string) wp_unslash( $_GET['sa_legacy'] ); // phpcs:ignore WordPress.Security.NonceVerification.Recommended
		$sa_has_compare    = false;
		foreach ( array( 'c1', 'c2', 'c3' ) as $sa_cp ) {
			if ( isset( $_GET[ $sa_cp ] ) && is_scalar( $_GET[ $sa_cp ] ) && '' !== trim( (string) wp_unslash( $_GET[ $sa_cp ] ) ) ) { // phpcs:ignore WordPress.Security.NonceVerification.Recommended
				$sa_has_compare = true;
				break;
			}
		}
		$sa_has_lfs_lookup = '' !== $sa_lfs_sel['slug'] || '' !== $sa_lfs_sel['typed'];
		$sa_has_any_filter = $sa_has_table_filter || $sa_has_lfs_lookup;
		$sa_offload        = static function ( $key ) use ( $sa_has_any_filter ) {
			return function_exists( 'sa_rankings_section_offloaded' ) && sa_rankings_section_offloaded( $key, $sa_has_any_filter );
		};

		if ( ! $sa_has_any_filter ) {
			if ( function_exists( 'sa_rankings_hub_cards_html' ) ) {
				echo sa_rankings_hub_cards_html( true ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
			if ( '' !== $sa_lfs_html && ! $sa_offload( 'unemployment' ) ) {
				echo $sa_lfs_html; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
			if ( ! $sa_offload( 'indicators' ) ) {
				echo sa_rankings_table_html( array_merge( $sa_rank_args, array( 'base_url' => get_permalink(), 'jump' => true, 'show_table' => $sa_show_rows ) ) ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
			if ( ! $sa_offload( 'compare' ) ) {
				echo sa_rankings_compare_html( $sa_rank_args, get_permalink() ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
		} elseif ( ! $sa_force_legacy ) {
			// Focused single-intent lookup: render ONLY what the user searched for!
			if ( $sa_has_lfs_lookup && '' !== $sa_lfs_key && function_exists( 'sa_rankings_lfs_sections_html' ) ) {
				echo sa_rankings_lfs_sections_html( $sa_lfs_sel, true ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
			if ( $sa_has_compare ) {
				echo sa_rankings_compare_html( $sa_rank_args, get_permalink() ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
			if ( $sa_has_table_filter && ! $sa_has_compare ) {
				echo sa_rankings_table_html( array_merge( $sa_rank_args, array( 'base_url' => get_permalink(), 'jump' => false, 'show_table' => true ) ) ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
			// Right after the focused result: suggest the 9 dedicated child hubs instead of leaking full sections.
			if ( function_exists( 'sa_rankings_hub_cards_html' ) ) {
				echo sa_rankings_hub_cards_html(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
		} else {
			if ( function_exists( 'sa_rankings_section_hub_html' ) ) {
				echo sa_rankings_section_hub_html( $sa_rank_args, get_permalink() ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
			if ( function_exists( 'sa_rankings_explore_html' ) ) {
				echo sa_rankings_explore_html( $sa_rank_args, get_permalink() ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
			if ( '' !== $sa_lfs_html && ! $sa_has_table_filter ) {
				echo $sa_lfs_html; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
			echo sa_rankings_table_html( array_merge( $sa_rank_args, array( 'base_url' => get_permalink(), 'jump' => true, 'show_table' => $sa_show_rows ) ) ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			echo sa_rankings_compare_html( $sa_rank_args, get_permalink() ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			if ( '' !== $sa_lfs_html && $sa_has_table_filter ) {
				echo $sa_lfs_html; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
		}

		if ( function_exists( 'sa_rankings_global_unesco_html' ) && ! $sa_offload( 'unesco' ) ) {
			echo sa_rankings_global_unesco_html( get_permalink() ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
		}
		if ( function_exists( 'sa_rankings_destination_finder_html' ) && ! $sa_offload( 'finder' ) ) {
			echo sa_rankings_destination_finder_html( get_permalink() ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
		}
		if ( function_exists( 'sa_rankings_seasonal_html' ) && ! $sa_offload( 'seasonal' ) ) {
			echo sa_rankings_seasonal_html(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
		}
		if ( function_exists( 'sa_rankings_quiz_html' ) && ! $sa_offload( 'quiz' ) ) {
			echo sa_rankings_quiz_html(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
		}
		if ( ! $sa_offload( 'directory' ) ) {
			echo sa_rankings_directory_html(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
		}
		if ( ! $sa_offload( 'methodology' ) ) {
			echo sa_rankings_methodology_html(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
		}
		if ( function_exists( 'sa_rankings_related_hubs_html' ) ) {
			echo sa_rankings_related_hubs_html(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
		}
		?>

	</main>

	<?php
endwhile;

get_footer();

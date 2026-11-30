<?php
/**
 * Single template for the "travel_route" entity → generic entity layout.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

get_header();
?>
<main id="primary" class="site-main sa-main--entity" tabindex="-1">
	<?php
	while ( have_posts() ) {
		the_post();
		get_template_part( 'template-parts/entity/single', 'travel_route' );
	}
	?>
</main>
<?php
get_footer();

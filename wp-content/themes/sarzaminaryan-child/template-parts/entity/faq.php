<?php
/**
 * Optional, visible FAQ accordion (native <details>); FAQPage schema syncs with visible items.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}
$sa_faq = function_exists( 'sa_get_valid_faq' ) ? sa_get_valid_faq( get_the_ID() ) : sa_get_faq( get_the_ID() );
if ( ! $sa_faq ) {
	return;
}
// v2.18.17 — اگر قالبی این بخش را پیش از بدنه اعلام نکرده باشد، اینجا اعلام می‌شود.
sa_toc_register( 'سوالات متداول', 'faq', 900 );
?>
<section class="sa-faq-section" id="faq">
	<h2>سوالات متداول</h2>
	<?php foreach ( $sa_faq as $sa_i => $sa_row ) : ?>
		<details class="sa-faq-item" <?php echo 0 === $sa_i ? 'open' : ''; ?>>
			<summary><?php echo esc_html( $sa_row['q'] ); ?></summary>
			<?php
			// v2.55.45: FAQ meta bypasses the_content; use the same published-guide
			// URL resolver as the body, without modifying any stored answer.
			$sa_answer = wp_kses_post( wpautop( sa_digits( $sa_row['a'] ) ) );
			if ( function_exists( 'sa_guide_canonicalize_body_links' ) ) {
				$sa_answer = sa_guide_canonicalize_body_links( $sa_answer );
			}
			?>
			<div class="sa-faq-item__answer"><?php echo sa_render_markers( $sa_answer ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?></div>
		</details>
	<?php endforeach; ?>
</section>

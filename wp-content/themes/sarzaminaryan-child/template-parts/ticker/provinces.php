<?php
/**
 * Province ticker — Iran's 31 provinces sliding right-to-left above the header.
 *
 * Markup contract (locked by tests/test-province-ticker.php):
 *   .province-ticker[role=marquee][aria-label]
 *     .province-ticker__track  (ltr, width:max-content, animated -50%)
 *       .province-ticker__item ×31   (rtl)
 *       .province-ticker__item ×31   (aria-hidden="true", the seamless copy)
 *
 * RTL note: the track is `direction: ltr` so `translateX` keeps its sign, and
 * each item is `direction: rtl` so the Persian text reads correctly. Animating
 * 0 → -50% moves the list leftwards; the second copy slides in from the right
 * edge exactly as the first one leaves, so the loop has no jump and no gap.
 *
 * The list is repeated **again** when a single copy is narrower than a very
 * wide viewport (optional `$args['copies']`), because the -50% loop requires the
 * animated half to be at least as wide as the screen. With 31 Persian names one
 * copy is ≈ 2 400 px, which already covers 2560 px ultrawides; the guard keeps
 * the contract true on narrower name sets in future.
 *
 * @package Sarzaminaryan_Child
 * @since   2.28.0
 *
 * @param array $args Optional. 'copies' => int (default 2).
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

$sa_ticker_copies = isset( $args['copies'] ) ? max( 2, (int) $args['copies'] ) : 2;
$sa_ticker_names  = function_exists( 'sa_province_names' ) ? sa_province_names() : array();

if ( empty( $sa_ticker_names ) ) {
	return;
}
?>
<div class="province-ticker" role="marquee" aria-label="<?php esc_attr_e( 'استان‌های ایران', 'sarzaminaryan-child' ); ?>">
	<div class="province-ticker__track">
		<?php for ( $sa_copy = 0; $sa_copy < $sa_ticker_copies; $sa_copy++ ) : ?>
			<?php
			// Everything after the first copy is decoration for the eye only:
			// screen readers get the 31 names exactly once.
			$sa_hidden = $sa_copy > 0;
			?>
			<ul class="province-ticker__list" role="list"<?php echo $sa_hidden ? ' aria-hidden="true"' : ''; ?>>
				<?php foreach ( $sa_ticker_names as $sa_name ) : ?>
					<li class="province-ticker__item"><span><?php echo esc_html( $sa_name ); ?></span></li>
				<?php endforeach; ?>
			</ul>
		<?php endfor; ?>
	</div>
</div>

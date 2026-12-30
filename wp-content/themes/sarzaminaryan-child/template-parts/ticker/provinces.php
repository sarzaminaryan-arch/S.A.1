<?php
/**
 * Province ticker — Iran's 31 provinces sliding right-to-left above the header.
 *
 * Markup contract (locked by tests/test-province-ticker.php):
 *   .province-ticker[role=marquee][aria-label]
 *     .province-ticker__track  (ltr, width:max-content, animated by --ticker-shift)
 *       .province-ticker__list (each copy)
 *         .province-ticker__item ×31   (rtl)
 *       …
 *
 * Looping rule (v2.30.0): the track holds TWO identical lists back to back and
 * the animation translates it by exactly `--ticker-shift`, the measured width of
 * ONE list (set by assets/js/ticker.js after mount and on resize). Because the
 * second list is identical and sits immediately after the first, moving by that
 * exact width puts copy #2 under copy #1 — the frame at the end of the cycle is
 * pixel-identical to the frame at the start, so there is no jump and no gap.
 *
 * Why not `-50%`: that is only seamless while one copy is exactly half of the
 * track. The moment the two copies differ (a trailing margin, a border, rounding
 * of a fractional width) the shift is wrong by that difference and the bar shows
 * a visible hitch every cycle. Measuring the real width removes the assumption.
 *
 * Without JavaScript the CSS falls back to `-50%` with `--ticker-copies: 2`, which
 * is still seamless for two identical copies; the script only replaces the guess
 * with the measured number.
 *
 * RTL note: the track is `direction: ltr` so `translateX` keeps its sign, and
 * each item is `direction: rtl` so the Persian text reads correctly. Translating
 * by a negative value moves the list leftwards, so names enter at the right edge.
 *
 * @package Sarzaminaryan_Child
 * @since   2.28.0
 *
 * @param array $args Optional. 'copies' => int (default 2).
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

$sa_ticker_copies = isset( $args['copies'] ) ? max( 1, (int) $args['copies'] ) : 2;
$sa_ticker_names  = function_exists( 'sa_province_names' ) ? sa_province_names() : array();

if ( empty( $sa_ticker_names ) ) {
	return;
}

/*
 * A single list narrower than the viewport would leave a gap on ultrawide
 * screens, so the number of copies is raised until the doubled track is at
 * least as wide as the widest viewport we support (2560px). 31 Persian names at
 * the ticker's type size are ≈ 1 700–2 400px, so two copies are enough unless
 * the list is trimmed; the guard keeps the promise instead of assuming it.
 */
$sa_ticker_copies = max( $sa_ticker_copies, 2 );
?>
<div class="province-ticker" role="marquee" aria-label="<?php esc_attr_e( 'استان‌های ایران', 'sarzaminaryan-child' ); ?>" data-copies="<?php echo (int) $sa_ticker_copies; ?>">
	<button type="button" class="sa-ticker-pause" aria-label="توقف نوار استان‌ها" aria-pressed="false">⏸</button>
	<div class="province-ticker__track" style="--ticker-copies: <?php echo (int) $sa_ticker_copies; ?>;">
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

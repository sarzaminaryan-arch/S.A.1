<?php
/**
 * Card for any post type (expects query var sa_card_post or global post).
 *
 * v2.11.24: «دیدنی» (attraction) cards are minimal text tiles — no featured
 * image and no diagram art. The whole box is the link to the entity page.
 *
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}
$sa_post = get_query_var( 'sa_card_post' );
$sa_post = $sa_post instanceof WP_Post ? $sa_post : get_post();
if ( ! $sa_post ) {
	return;
}
$sa_type = $sa_post->post_type;

if ( 'attraction' === $sa_type ) {
	$sa_english = trim( (string) get_post_meta( $sa_post->ID, 'sa_english_name', true ) );
	$sa_name    = get_the_title( $sa_post );
	$sa_alt     = '';
	// «تالاب ازگن (قارون)» → main name + smaller second name underneath.
	if ( preg_match( '/^(.+?)\s*[\(\（](.+?)[\)\）]\s*$/u', $sa_name, $sa_m ) ) {
		$sa_name = trim( $sa_m[1] );
		$sa_alt  = trim( $sa_m[2] );
	}
	// Vivid per-tile accent for the English line only. A static counter walks the
	// palette with a coprime step, so neighbouring boxes never repeat a color and
	// the same page always looks the same.
	$sa_tile_i  = isset( $GLOBALS['sa_tile_accent_i'] ) ? (int) $GLOBALS['sa_tile_accent_i'] : 0;
	$sa_palette = array( '#d83420', '#f03f2b', '#ff6b4a' );
	$sa_accent = $sa_palette[ ( $sa_tile_i * 5 + 1 ) % count( $sa_palette ) ];
	$GLOBALS['sa_tile_accent_i'] = $sa_tile_i + 1;
	$sa_city    = function_exists( 'sa_get_parent' ) ? sa_get_parent( $sa_post->ID, 'city' ) : null;
	$sa_prov    = function_exists( 'sa_get_parent' ) ? sa_get_parent( $sa_post->ID, 'province' ) : null;
	$sa_place   = array();
	if ( $sa_city ) {
		$sa_city_name = function_exists( 'sa_county_name' ) ? sa_county_name( $sa_city ) : get_the_title( $sa_city );
		$sa_place[]   = 'شهرستان ' . $sa_city_name;
	}
	if ( $sa_prov ) {
		$sa_place[] = 'استان ' . sa_province_name_for_post( $sa_prov );
	}
	?>
	<article class="sa-card sa-card--attraction sa-tile">
		<a class="sa-tile__link" href="<?php echo esc_url( get_permalink( $sa_post ) ); ?>" style="--sa-tile-accent:<?php echo esc_attr( $sa_accent ); ?>">
			<span class="sa-tile__badge"><?php echo esc_html( sa_entity_label( 'attraction' ) ); ?></span>
			<span class="sa-tile__title"><?php echo esc_html( $sa_name ); ?></span>
			<?php if ( $sa_alt ) : ?>
				<span class="sa-tile__alt"><?php echo esc_html( $sa_alt ); ?></span>
			<?php endif; ?>
			<?php if ( $sa_english ) : ?>
				<span class="sa-tile__english" dir="ltr" lang="en"><?php echo esc_html( $sa_english ); ?></span>
			<?php endif; ?>
			<?php if ( $sa_place ) : ?>
				<span class="sa-tile__place"><?php echo esc_html( implode( ' · ', $sa_place ) ); ?></span>
			<?php endif; ?>
		</a>
	</article>
	<?php
	set_query_var( 'sa_card_post', null );
	return;
}

$sa_display_title = 'city' === $sa_type && function_exists( 'sa_county_name' ) ? sa_county_name( $sa_post, true ) : get_the_title( $sa_post );
$sa_meta          = sa_card_meta( $sa_post->ID );
$sa_card_url      = get_permalink( $sa_post );
if ( 'page' === $sa_type && isset( $sa_post->post_name ) && 'dashboard' === $sa_post->post_name && function_exists( 'sa_dashboard_nav_url' ) ) {
	$sa_dash_nav = sa_dashboard_nav_url();
	if ( '' !== $sa_dash_nav ) {
		$sa_card_url = $sa_dash_nav;
	}
}

/*
 * v2.16.0 — کارتِ متنی (درخواست مالک): تا وقتی تصویر شاخصی برای نمایش نیست
 * (کلید «نمایش تصویر شاخص» خاموش است یا فایل تصویر گم شده) کادرِ تصویر به‌کل
 * از کارت حذف می‌شود؛ «مقالات مرتبط» و فهرست‌های مقاله بدون تصویر شاخص و با
 * فضای بیشتر برای عنوان و چکیدهٔ بلند نشان داده می‌شوند. رنگ تأکید کارت از
 * همان پالت نوارها می‌آید و در هاور و کلیک دیده می‌شود.
 */
/*
 * v2.30.0 (دستور مالک): برای «دیدنی»ها اول عکس واقعی می‌آید و کارتِ تصویری
 * (diagram) فقط جای‌گزین می‌شود. پیش از این همیشه diagram برنده بود و عکس
 * شاخص هیچ‌وقت روی کارت‌ها دیده نمی‌شد.
 */
$sa_card_photo = function_exists( 'sa_featured_image_available' ) && sa_featured_image_available( $sa_post->ID, 'card' );
$sa_has_media  = $sa_card_photo
	|| ( 'attraction' === $sa_type && function_exists( 'sa_attraction_diagram_markup' ) );

$sa_card_i      = isset( $GLOBALS['sa_card_accent_i'] ) ? (int) $GLOBALS['sa_card_accent_i'] : 0;
$sa_card_colors = function_exists( 'sa_bar_colors' ) ? (array) sa_bar_colors() : array( '#2a4262' );
if ( ! $sa_card_colors ) {
	$sa_card_colors = array( '#2a4262' );
}
$sa_card_accent              = $sa_card_colors[ ( $sa_card_i * 3 + 2 ) % count( $sa_card_colors ) ];
$GLOBALS['sa_card_accent_i'] = $sa_card_i + 1;
?>
<article class="sa-card sa-card--<?php echo esc_attr( $sa_type ); ?><?php echo $sa_has_media ? '' : ' sa-card--textonly'; ?>"<?php echo $sa_has_media ? '' : ' style="--c:' . esc_attr( $sa_card_accent ) . '"'; ?>>
	<?php if ( $sa_has_media ) : ?>
	<a class="sa-card__media" href="<?php echo esc_url( $sa_card_url ); ?>" tabindex="-1" aria-hidden="true">
		<?php if ( $sa_card_photo ) : ?>
			<?php echo get_the_post_thumbnail( $sa_post, 'sarzaminaryan-card', array( 'loading' => 'lazy' ) ); ?>
		<?php elseif ( 'attraction' === $sa_type && function_exists( 'sa_attraction_diagram_markup' ) ) : ?>
			<?php echo sa_attraction_diagram_markup( $sa_post->ID, 'card' ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?>
		<?php else : ?>
			<span class="sa-card__placeholder"><?php echo esc_html( mb_substr( $sa_display_title, 0, 1 ) ); ?></span>
		<?php endif; ?>
		<span class="sa-card__badge"><?php echo esc_html( sa_type_badge( $sa_type ) ); ?></span>
	</a>
	<?php endif; ?>
	<div class="sa-card__body">
		<?php if ( ! $sa_has_media ) : ?>
			<span class="sa-card__chip"><?php echo esc_html( sa_type_badge( $sa_type ) ); ?></span>
		<?php endif; ?>
		<h3 class="sa-card__title"><a href="<?php echo esc_url( $sa_card_url ); ?>"><?php echo esc_html( $sa_display_title ); ?></a></h3>
		<?php if ( $sa_meta ) : ?>
			<p class="sa-card__meta"><?php echo esc_html( $sa_meta ); ?></p>
		<?php endif; ?>
		<p class="sa-card__excerpt"><?php echo esc_html( sa_summary( $sa_post, $sa_has_media ? 18 : 26 ) ); // v2.16.0: کارت متنی چکیدهٔ بلندتری دارد. ?></p>
	</div>
</article>
<?php
set_query_var( 'sa_card_post', null );

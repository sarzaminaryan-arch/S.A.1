<?php
/**
 * Single blog post (educational guides, e.g. «آموزش‌های ضروری کمپینگ و بقا»).
 *
 * Order: header (category chips, title, byline) → featured image → lead (excerpt)
 * → body → FAQ accordion (sa_faq meta, no FAQPage JSON-LD) → sources (sa_sources)
 * → related guides from the same category.
 *
 * @since 2.13.0
 * @package Sarzaminaryan_Child
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}
$sa_id      = get_the_ID();
$sa_cats    = get_the_category( $sa_id );
$sa_tags    = get_the_tags( $sa_id );
$sa_byline  = trim( (string) get_post_meta( $sa_id, 'sa_byline', true ) );
$sa_risk    = trim( (string) get_post_meta( $sa_id, 'sa_risk_level', true ) );

$sa_hub_url = function_exists( 'sa_guide_url' ) ? sa_guide_url() : home_url( '/travel-guide/' );
$sa_hub_name = 'مهارت‌های طبیعت‌گردی و سفر';
$sa_hub_all  = 'همهٔ مهارت‌های طبیعت و سفر';
// v2.51.0: a ranking or sport article points back to its own category, not to the guides.
$sa_topic = function_exists( 'sa_topic_of_post' ) ? sa_topic_of_post( $sa_id ) : '';
if ( '' !== $sa_topic && '' !== sa_topic_url( $sa_topic ) ) {
	$sa_hub_url  = sa_topic_url( $sa_topic );
	$sa_hub_name = sa_topics_data()[ $sa_topic ]['name'];
	$sa_hub_all  = 'همهٔ مقاله‌های ' . $sa_hub_name;
}
$sa_minutes = function_exists( 'sa_guide_reading_time' ) ? sa_guide_reading_time( $sa_id ) : 0;
?>
<article id="post-<?php the_ID(); ?>" <?php post_class( 'sa-article sa-guide sa-guide--2026' ); ?>>
	<nav aria-label="مسیر صفحه" class="sa-guide-crumb">
		<ol>
			<li><a href="<?php echo esc_url( home_url( '/' ) ); ?>">خانه</a></li>
			<li aria-hidden="true">/</li>
			<li><a href="<?php echo esc_url( $sa_hub_url ); ?>"><?php echo esc_html( $sa_hub_name ); ?></a></li>
			<li aria-hidden="true">/</li>
			<li aria-current="page"><?php the_title(); ?></li>
		</ol>
		<a class="sa-guide-crumb__back" href="<?php echo esc_url( $sa_hub_url ); ?>"><?php echo esc_html( $sa_hub_all ); ?> ←</a>
	</nav>

	<header class="entry-header sa-guide-hero sa-3d-hero grid-pattern">
		<?php if ( $sa_cats && ! is_wp_error( $sa_cats ) ) : ?>
			<p class="sa-article__cats">
				<?php foreach ( $sa_cats as $sa_cat ) : ?>
					<?php if ( 'uncategorized' !== $sa_cat->slug ) : ?>
						<a class="sa-chip" href="<?php echo esc_url( get_category_link( $sa_cat ) ); ?>"><?php echo esc_html( $sa_cat->name ); ?></a>
					<?php endif; ?>
				<?php endforeach; ?>
			</p>
		<?php endif; ?>
		<h1 class="entry-title"><?php the_title(); ?></h1>
		<p class="sa-article__byline">
			<?php if ( '' !== $sa_byline ) : ?>
				<span class="sa-article__author">نویسنده: <?php echo esc_html( $sa_byline ); ?></span>
			<?php endif; ?>
			<span class="sa-article__date">آخرین به‌روزرسانی: <time datetime="<?php echo esc_attr( get_the_modified_date( DATE_W3C ) ); ?>"><?php echo esc_html( function_exists( 'sa_jalali_date' ) ? sa_digits( sa_jalali_date( 'j F Y', get_post_modified_time( 'U' ) ) ) : sa_digits( get_the_modified_date() ) ); // v2.52.2: named Jalali month. ?></time></span>
			<?php if ( $sa_minutes > 0 ) : ?>
				<span class="sa-article__reading"><?php echo esc_html( sa_digits( (string) $sa_minutes ) . ' دقیقه مطالعه' ); ?></span>
			<?php endif; ?>
			<?php if ( '' !== $sa_risk ) : ?>
				<span class="sa-article__risk">سطح ریسک: <?php echo esc_html( $sa_risk ); ?></span>
			<?php endif; ?>
			<?php /* 2.46.4: «روش تهیهٔ مقالات» به دستور مالک از کادر سرآغاز حذف شد؛ برگه سر جایش است. */ ?>
			<?php
			if ( function_exists( 'sa_share_render_button' ) ) {
				sa_share_render_button();
			}
			?>
		</p>
	</header>

	<?php /* v2.15.0: تصویر شاخص تا روشن‌کردن کلید «نمایش تصویر شاخص» و بازگشت فایل‌ها نمایش داده نمی‌شود. */ ?>
	<?php if ( function_exists( 'sa_featured_image_available' ) && sa_featured_image_available( $sa_id, 'guide' ) ) : ?>
		<figure class="post-thumbnail"><?php the_post_thumbnail( 'sa-guide-cover', array( 'loading' => 'eager', 'fetchpriority' => 'high' ) ); ?></figure>
	<?php endif; ?>

	<div class="sa-entity__layout sa-guide__layout">
		<?php if ( has_excerpt() ) : ?>
			<p class="sa-entity__lead"><?php echo esc_html( get_the_excerpt() ); ?></p>
		<?php endif; ?>

		<?php
		// v2.18.17 — «سوالات متداول» و «منابع» این مقاله در فهرست مطالب بیایند.
		sa_toc_register_tail( $sa_id );
		?>

		<div class="entry-content">
			<?php
			the_content();
			wp_link_pages( array( 'before' => '<div class="page-links">صفحه‌ها:', 'after' => '</div>' ) );
			?>
		</div>

		<?php get_template_part( 'template-parts/entity/faq' ); ?>

		<?php sa_guide_sources_section( $sa_id ); ?>

		<?php if ( $sa_tags && ! is_wp_error( $sa_tags ) ) : ?>
			<p class="sa-article__tags">
				<span class="sa-article__tags-label">برچسب‌ها:</span>
				<?php foreach ( $sa_tags as $sa_tag ) : ?>
					<a class="sa-chip sa-chip--soft" href="<?php echo esc_url( get_tag_link( $sa_tag ) ); ?>"><?php echo esc_html( $sa_tag->name ); ?></a>
				<?php endforeach; ?>
			</p>
		<?php endif; ?>

		<?php sa_guide_related( $sa_id ); ?>
	</div>

	<?php sa_comments_2026_render(); ?>
</article>

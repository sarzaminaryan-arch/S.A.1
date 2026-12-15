<?php defined( 'ABSPATH' ) || exit; ?>
<?php require __DIR__ . "/trip-art.php"; ?>
<section class="sa-trip" id="pulse" aria-labelledby="pulse-title">
 <div class="trip-brand">سرزمین آریان　/　نبض سفر</div>
 <h2 id="pulse-title">ارزیابی سرزمین آریان</h2>
 <p>در دو کارت سختی مسیر و خطر، عدد بالاتر یعنی باید بیشتر احتیاط کنید.</p>
 <form class="trip-form" data-endpoint="<?php echo esc_url( $endpoint ); ?>" data-poi="<?php echo (int) $id; ?>" method="post">
 <div class="trip-grid">
 <?php foreach ( sa_trip_axes() as $key => $name ) :
	if ( empty( $report['scores'][ $key ] ) ) { continue; }
	$row = $report['scores'][ $key ];
	$n = min( 5, max( 0, (float) $row[0] ) );
	$warn = in_array( $key, array( 'risk', 'effort' ), true ); ?>
 <div class="trip-tile t-<?php echo $key; ?>">
 <div class="trip-top"><div><h3><?php echo esc_html( $name ); ?></h3></div>
 <svg viewBox="0 0 90 74" aria-hidden="true"><use href="#trip-<?php echo $key; ?>"/></svg></div>
 <div class="trip-line"><b><?php echo sa_trip_number( round( $n * 20, 1 ) ); ?>٪</b><div class="trip-track" aria-hidden="true"><i style="width:<?php echo (int) round( $n * 20 ); ?>%"></i></div></div>
 <p><?php echo esc_html( $row[1] ); ?></p>
 <?php if ( isset( $totals[ $key ] ) ) : $t = $totals[ $key ]; ?>
 <strong>مسافرهای اینجا: <?php echo sa_trip_number( round( 20 * $t['sum'] / $t['count'], 1 ) ) . '٪ · ' . sa_trip_number( $t['count'] ); ?> رأی</strong>
 <?php endif; ?>
 <?php if ( $open ) : ?><fieldset><legend>نظر شما دربارهٔ <?php echo esc_html( $name ); ?>؟</legend><div class="trip-choices">
 <?php for ( $j = 1; $j <= 5; ++$j ) : ?><label><input type="radio" name="<?php echo $key; ?>" value="<?php echo $j; ?>"><span><?php echo sa_trip_number( $j ); ?></span></label><?php endfor; ?>
 </div><div class="trip-scale"><span>کم</span><button type="button" hidden>حذف رأی</button><span><?php echo $warn ? ( 'risk' === $key ? 'پرخطر' : 'سخت' ) : 'زیاد'; ?></span></div></fieldset><?php endif; ?>
 </div><?php endforeach; ?>
 </div>
 <?php if ( $open ) : ?><div class="trip-note"><label for="trip-message">شما که رفتید، چی دیدید؟</label>
 <p>بدون ثبت‌نام، به هر موردی که تجربه کردید رأی بدید یا فقط بنویسید. نقد منصفانه، حتی منفی، پذیرفته می‌شه.</p>
 <textarea id="trip-message" rows="3" maxlength="850" placeholder="چه فصلی رفتید؟ مسیر و امکانات چطور بود؟"></textarea>
 <input type="text" name="website" hidden tabindex="-1" autocomplete="off">
 <small><?php echo $demo ? 'نمونهٔ آزمایشی؛ رأی و متن فقط در همین مرورگر می‌مونن و عمومی نمی‌شن.' : 'نظر و نمره بعد از بررسی منتشر می‌شن. توهین، هرزنامه و اطلاعات شخصی منتشر نمی‌شن.'; ?></small>
 <button type="submit" disabled><?php echo $demo ? 'امتحان ثبت نظر' : 'ارسال نظر و امتیاز'; ?></button>
 <output aria-live="polite"></output><noscript>برای ارسال امتیاز جاوااسکریپت را فعال کنید.</noscript></div><?php endif; ?>
 </form>
 <small class="trip-credits">منابع:
 <?php foreach ( array_slice( $report['sources'], 0, 4 ) as $i => $source ) : ?>
 <?php echo $i ? ' · ' : ''; ?><a href="<?php echo esc_url( $source[1] ); ?>" target="_blank" rel="noopener noreferrer"><?php echo esc_html( explode( '؛', $source[0] )[0] ); ?></a>
 <?php endforeach; ?></small>
</section>

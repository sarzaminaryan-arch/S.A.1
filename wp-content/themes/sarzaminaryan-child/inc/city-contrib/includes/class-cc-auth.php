<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

class CC_Auth { public static function init(){add_action('wp_footer',array(__CLASS__, 'modal'));} public static function logged(){return is_user_logged_in();} public static function modal(){if(is_user_logged_in())return; ?><div class="cc-auth" hidden data-cc-auth><div class="cc-auth__box"><button type="button" data-cc-auth-close>×</button><h2>ورود سریع</h2><p data-cc-auth-message>شماره موبایل خود را وارد کنید.</p><form data-cc-phone><input name="phone" inputmode="tel" pattern="09[0-9]{9}" placeholder="۰۹۱۲۳۴۵۶۷۸۹" required><button>دریافت کد</button></form><form data-cc-code hidden><input name="code" inputmode="numeric" maxlength="5" placeholder="کد پنج‌رقمی" required><button>ورود</button></form></div></div><?php }}

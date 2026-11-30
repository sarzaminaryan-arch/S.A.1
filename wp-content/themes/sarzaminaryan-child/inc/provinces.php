<?php
/**
 * Iran's 31 provinces — the single source of truth for the site.
 *
 * Order is the owner's order (alphabetical in Persian), and it is the order the
 * province ticker at the top of the site renders. Nothing else in the theme
 * should re-declare this list: templates, the ticker and any future index must
 * read it from here.
 *
 * Names are plain Persian strings with ZWNJ where the language needs it
 * («چهارمحال و بختیاری», «کهگیلویه و بویراحمد», «سیستان و بلوچستان», «آذربایجان شرقی»).
 *
 * @package Sarzaminaryan_Child
 * @since   2.28.0
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * The 31 provinces of Iran, in the owner-approved order.
 *
 * @return string[]
 */
function sa_province_names() {
	return array(
		'آذربایجان شرقی',
		'آذربایجان غربی',
		'اردبیل',
		'اصفهان',
		'البرز',
		'ایلام',
		'بوشهر',
		'تهران',
		'چهارمحال و بختیاری',
		'خراسان جنوبی',
		'خراسان رضوی',
		'خراسان شمالی',
		'خوزستان',
		'زنجان',
		'سمنان',
		'سیستان و بلوچستان',
		'فارس',
		'قزوین',
		'قم',
		'کردستان',
		'کرمان',
		'کرمانشاه',
		'کهگیلویه و بویراحمد',
		'گلستان',
		'گیلان',
		'لرستان',
		'مازندران',
		'مرکزی',
		'هرمزگان',
		'همدان',
		'یزد',
	);
}

/*!
 * Rankings — progressive enhancement for the county pickers (`inc/rankings.php`).
 *
 * The pickers are plain GET forms and work without this file; it only submits a picker as
 * soon as a county is chosen, so the visitor does not have to press the button.
 *
 * @package Sarzaminaryan_Child
 * @since   2.50.2
 */
( function () {
	'use strict';

	/**
	 * The search key of a name: spaces, ZWNJ and Arabic letter variants are ignored.
	 *
	 * @param {string} text Name.
	 * @return {string} Key.
	 */
	function normalize( text ) {
		return String( text )
			.replace( /[\s\u200c\u200f\u200e]+/g, '' )
			.replace( /[يى]/g, 'ی' )
			.replace( /ك/g, 'ک' )
			.replace( /[أإآ]/g, 'ا' )
			.replace( /ة/g, 'ه' )
			.replace( /ؤ/g, 'و' )
			.replace( /ۀ/g, 'ه' );
	}

	/**
	 * Submit a picker once.
	 *
	 * @param {HTMLFormElement} form Picker form.
	 * @return {void}
	 */
	function submit( form ) {
		if ( form.getAttribute( 'data-sa-rank-busy' ) ) {
			return;
		}
		form.setAttribute( 'data-sa-rank-busy', '1' );
		if ( typeof form.requestSubmit === 'function' ) {
			form.requestSubmit();
		} else {
			form.submit();
		}
	}

	/**
	 * Wire every picker on the page.
	 *
	 * @return {void}
	 */
	function init() {
		var forms = document.querySelectorAll( '.sa-rank__finder-form' );

		Array.prototype.forEach.call( forms, function ( form ) {
			var select = form.querySelector( 'select[name="county"]' );
			var search = form.querySelector( 'input[name="county"]' );

			if ( select ) {
				select.addEventListener( 'change', function () {
					submit( form );
				} );
			}

			if ( search ) {
				var list = document.getElementById( search.getAttribute( 'list' ) );
				var values = [];
				if ( list ) {
					Array.prototype.forEach.call( list.options, function ( option ) {
						values.push( normalize( option.value ) );
					} );
				}

				// Enter submits once (the browser's implicit submission is cancelled).
				search.addEventListener( 'keydown', function ( event ) {
					if ( 'Enter' === event.key ) {
						event.preventDefault();
						submit( form );
					}
				} );

				// A suggestion was picked, or a whole name typed: go without the button.
				search.addEventListener( 'change', function () {
					var typed = normalize( search.value );
					if ( '' !== typed && -1 !== values.indexOf( typed ) ) {
						submit( form );
					}
				} );
			}
		} );
	}

	if ( 'loading' === document.readyState ) {
		document.addEventListener( 'DOMContentLoaded', init );
	} else {
		init();
	}
} )();

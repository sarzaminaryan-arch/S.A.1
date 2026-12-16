/*!
 * Rankings — progressive enhancement for the county pickers (`inc/rankings.php`).
 *
 * The pickers are plain GET forms and work without this file; it only
 *   1. submits a picker as soon as a county is chosen, so the visitor does not have to press
 *      the button;
 *   2. lists the counties that match what is typed under each competition field and submits
 *      the comparison as soon as two counties are picked.
 *
 * @package Sarzaminaryan_Child
 * @since   2.50.2
 */
( function () {
	'use strict';

	var MAX_SUGGESTIONS = 8;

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

	/**
	 * Wire the competition fields: a live list of matching counties under each field.
	 *
	 * The server prints a `<datalist>` for every field, so the form works without this file.
	 * Once this runs the native list is detached and replaced by a list that is the same on
	 * every browser and shows the province beside each name.
	 *
	 * @return {void}
	 */
	function initCompare() {
		var fields = document.querySelectorAll( '[data-sa-rank-compare]' );
		if ( ! fields.length ) {
			return;
		}

		var items = [];
		var seen = {};
		var first = fields[ 0 ];
		var data = document.getElementById( first.getAttribute( 'list' ) );
		if ( data ) {
			Array.prototype.forEach.call( data.options, function ( option ) {
				var name = option.value;
				var key = normalize( name );
				if ( '' === key || seen[ key ] ) {
					return;
				}
				seen[ key ] = true;
				items.push( { name: name, province: option.getAttribute( 'label' ) || '', key: key } );
			} );
		}

		var exact = function ( text ) {
			var key = normalize( text );
			for ( var i = 0; i < items.length; i++ ) {
				if ( items[ i ].key === key ) {
					return items[ i ];
				}
			}
			return null;
		};

		// Two different counties filled in: the comparison can go without the button.
		var maybeSubmit = function ( form, onlyWhenExactlyTwo ) {
			var filled = [];
			var count = 0;
			Array.prototype.forEach.call( form.querySelectorAll( '[data-sa-rank-compare]' ), function ( field ) {
				var item = exact( field.value );
				if ( ! item || -1 !== filled.indexOf( item.key ) ) {
					return;
				}
				filled.push( item.key );
				count++;
			} );
			if ( count >= 2 && ( ! onlyWhenExactlyTwo || 2 === count ) ) {
				submit( form );
			}
		};

		Array.prototype.forEach.call( fields, function ( field ) {
			var form = field.form;
			var list = document.createElement( 'ul' );
			var active = -1;
			var shown = [];
			var id = 'sa-rank-suggest-' + Math.random().toString( 36 ).slice( 2, 9 );

			list.className = 'sa-rank__cmp-suggest';
			list.id = id;
			list.setAttribute( 'role', 'listbox' );
			list.hidden = true;
			field.parentNode.appendChild( list );

			// The custom list replaces the native one.
			field.removeAttribute( 'list' );
			field.setAttribute( 'aria-autocomplete', 'list' );
			field.setAttribute( 'aria-expanded', 'false' );
			field.setAttribute( 'aria-controls', id );

			var close = function () {
				list.hidden = true;
				active = -1;
				shown = [];
				field.setAttribute( 'aria-expanded', 'false' );
				field.removeAttribute( 'aria-activedescendant' );
			};

			var highlight = function ( index ) {
				var options = list.children;
				Array.prototype.forEach.call( options, function ( option, i ) {
					var on = i === index;
					option.classList.toggle( 'is-active', on );
					option.setAttribute( 'aria-selected', on ? 'true' : 'false' );
					if ( on ) {
						field.setAttribute( 'aria-activedescendant', option.id );
						if ( typeof option.scrollIntoView === 'function' ) {
							option.scrollIntoView( { block: 'nearest' } );
						}
					}
				} );
				active = index;
			};

			var pick = function ( item ) {
				field.value = item.name;
				close();
				if ( form ) {
					maybeSubmit( form, false );
				}
			};

			var open = function () {
				var typed = normalize( field.value );
				shown = [];
				if ( '' !== typed && ! exact( field.value ) ) {
					for ( var i = 0; i < items.length && shown.length < MAX_SUGGESTIONS; i++ ) {
						if ( -1 !== items[ i ].key.indexOf( typed ) ) {
							shown.push( items[ i ] );
						}
					}
				}
				if ( ! shown.length ) {
					close();
					return;
				}

				list.textContent = '';
				shown.forEach( function ( item, index ) {
					var option = document.createElement( 'li' );
					var name = document.createElement( 'strong' );
					var province = document.createElement( 'span' );

					option.id = id + '-' + index;
					option.setAttribute( 'role', 'option' );
					option.setAttribute( 'aria-selected', 'false' );
					name.textContent = item.name;
					province.textContent = item.province;
					option.appendChild( name );
					option.appendChild( province );
					option.addEventListener( 'mousedown', function ( event ) {
						// Before the field loses focus.
						event.preventDefault();
						pick( item );
					} );
					list.appendChild( option );
				} );

				list.hidden = false;
				field.setAttribute( 'aria-expanded', 'true' );
				highlight( -1 );
			};

			field.addEventListener( 'input', open );
			field.addEventListener( 'focus', open );
			field.addEventListener( 'blur', close );

			field.addEventListener( 'keydown', function ( event ) {
				if ( list.hidden || ! shown.length ) {
					return;
				}
				if ( 'ArrowDown' === event.key ) {
					event.preventDefault();
					highlight( active + 1 >= shown.length ? 0 : active + 1 );
				} else if ( 'ArrowUp' === event.key ) {
					event.preventDefault();
					highlight( active <= 0 ? shown.length - 1 : active - 1 );
				} else if ( 'Enter' === event.key && active >= 0 ) {
					event.preventDefault();
					pick( shown[ active ] );
				} else if ( 'Escape' === event.key || 'Tab' === event.key ) {
					close();
				}
			} );

			// A whole name typed without touching the list: go when it is the second one.
			field.addEventListener( 'change', function () {
				if ( form && exact( field.value ) ) {
					maybeSubmit( form, true );
				}
			} );
		} );
	}

	function boot() {
		init();
		initCompare();
	}

	if ( 'loading' === document.readyState ) {
		document.addEventListener( 'DOMContentLoaded', boot );
	} else {
		boot();
	}
} )();

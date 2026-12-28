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
			.replace( /ۀ/g, 'ه' )
			// v2.50.4: kashida (ـ) and Arabic harakat never separate two spellings of one name.
			.replace( /[\u0640\u064b-\u0652\u0670]+/g, '' );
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

	/* -----------------------------------------------------------------------
	 * v2.50.4 — نرخ بیکاری استان‌ها: تکمیل خودکار نام استان/شهر، کارت بی‌درنگ
	 * (بدون رفرش)، انتخاب از نقشه و بازخورد ناشناس. بدون این فایل همهٔ این‌ها
	 * با فرم GET و لینک‌های سروری کار می‌کنند؛ اینجا فقط سرعت اضافه می‌شود.
	 * -------------------------------------------------------------------- */

	var lfsData = null;

	/**
	 * Format a number with Persian digits and the Persian decimal separator («۱۰٫۶»).
	 *
	 * @param {number} value Number.
	 * @param {number} decimals Digits after the separator.
	 * @return {string} Persian-formatted number.
	 */
	function faNumber( value, decimals ) {
		var text = Number( value ).toFixed( undefined === decimals ? 1 : decimals );
		return text
			.replace( '.', '\u066b' )
			.replace( /\d/g, function ( d ) { return '\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9'[ Number( d ) ]; } );
	}

	/**
	 * The card's HTML for one province — mirrors sa_rankings_lfs_card_html().
	 *
	 * @param {string} slug Province slug.
	 * @return {string} HTML.
	 */
	function lfsCardHtml( slug ) {
		var p = lfsData.provinces[ slug ];
		if ( ! p ) {
			return '';
		}
		var name = p[ 0 ],
			rank = p[ 1 ],
			value = p[ 2 ],
			better = p[ 3 ],
			url = p[ 4 ],
			total = Object.keys( lfsData.provinces ).length,
			key;
		var peers = [];
		for ( key in lfsData.provinces ) {
			if ( key !== slug && lfsData.provinces[ key ][ 2 ] === value ) {
				peers.push( lfsData.provinces[ key ][ 0 ] );
			}
		}
		var betterSentence = better > 0
			? 'وضعش از ' + faNumber( better, 0 ) + ' استان دیگر بهتر است.'
			: 'از هیچ استان دیگری بهتر نیست — آخرین رتبهٔ فهرست است.';
		var peerSentence = peers.length ? ' با ' + peers.join( '، ' ) + ' هم‌رتبه است.' : '';
		var national = lfsData.national ? '<div><dt>رقم کشوری</dt><dd>' + faNumber( lfsData.national, 1 ) + '٪</dd></div>' : '';
		var links = '';
		if ( url ) {
			links += '<a class="sa-lfs__card-link" href="' + url + '">صفحهٔ استان ' + name + '</a>';
		}
		if ( lfsData.csv ) {
			// v2.55.11: mirror the server card (sa_rankings_lfs_card_html) —
			// the dynamic CSV download is nofollow.
			links += '<a class="sa-lfs__card-link" href="' + lfsData.csv + '" download rel="nofollow">دانلود جدول کامل (CSV)</a>';
		}
		links += '<a class="sa-lfs__card-link sa-lfs__card-link--clear" href="' + lfsData.page + '#sa-lfs-hero-title">جست‌وجوی دیگر</a>';

		return '<section id="sa-lfs-card" class="sa-lfs__card is-selected" data-sa-lfs-card data-province="' + slug + '">' +
			'<p class="sa-lfs__card-kicker">رتبهٔ استان شما · ' + lfsData.period + '</p>' +
			'<h2 class="sa-lfs__card-title">استان ' + name + ': رتبهٔ ' + faNumber( rank, 0 ) + ' از ' + faNumber( total, 0 ) + '</h2>' +
			'<p class="sa-lfs__card-sentence">نرخ بیکاری ' + name + ' ' + faNumber( value, 1 ) + '٪ است؛ ' + betterSentence + peerSentence + '</p>' +
			'<dl class="sa-lfs__card-facts">' +
				'<div><dt>رتبه</dt><dd>' + faNumber( rank, 0 ) + ' از ' + faNumber( total, 0 ) + '</dd></div>' +
				'<div><dt>نرخ بیکاری استان</dt><dd>' + faNumber( value, 1 ) + '٪</dd></div>' +
				national +
				'<div><dt>دوره</dt><dd>' + lfsData.period + '</dd></div>' +
			'</dl>' +
			'<p class="sa-lfs__card-links">' + links + '</p>' +
			'</section>';
	}

	/**
	 * Show the card for a province without reloading, highlight it on map/list,
	 * and keep the URL shareable.
	 *
	 * @param {string} slug Province slug.
	 * @return {void}
	 */
	function lfsSelect( slug ) {
		if ( ! lfsData || ! lfsData.provinces[ slug ] ) {
			return;
		}
		var html = lfsCardHtml( slug );
		if ( ! html ) {
			return;
		}
		var existing = document.getElementById( 'sa-lfs-card' ) ||
			document.querySelector( '.sa-lfs__message' );
		if ( existing ) {
			existing.outerHTML = html;
		} else {
			// v2.50.5: keep the search hero intact when inserting the first card.
			var hero = document.querySelector( '.sa-lfs__hero' );
			if ( hero ) {
				hero.insertAdjacentHTML( 'afterend', html );
			}
		}
		var nodes = document.querySelectorAll( '.sa-lfs__p[data-province], .sa-lfs__row[data-province]' ),
			i;
		for ( i = 0; i < nodes.length; i++ ) {
			if ( nodes[ i ].getAttribute( 'data-province' ) === slug ) {
				nodes[ i ].classList.add( 'is-selected' );
			} else {
				nodes[ i ].classList.remove( 'is-selected' );
			}
		}
		var card = document.getElementById( 'sa-lfs-card' );
		if ( card ) {
			card.scrollIntoView( { block: 'nearest' } );
		}
		if ( window.history && window.history.replaceState && lfsData.page ) {
			window.history.replaceState( null, '', lfsData.page + '?lfs=' + encodeURIComponent( slug ) + '#sa-lfs-card' );
		}
		var input = document.querySelector( '[data-sa-lfs-search]' );
		if ( input && lfsData.provinces[ slug ] ) {
			input.value = lfsData.provinces[ slug ][ 0 ];
		}
	}

	/**
	 * Boot the hero search: instant suggestions from the embedded name index.
	 *
	 * @return {void}
	 */
	function initLfsSearch() {
		var input = document.querySelector( '[data-sa-lfs-search]' ),
			list = document.querySelector( '[data-sa-lfs-suggest]' );
		if ( ! input || ! list || ! lfsData ) {
			return;
		}
		var shown = [],
			active = -1;

		function close() {
			list.hidden = true;
			input.setAttribute( 'aria-expanded', 'false' );
			shown = [];
			active = -1;
		}

		function pick( slug ) {
			close();
			lfsSelect( slug );
		}

		function render( matches ) {
			shown = matches;
			active = -1;
			list.innerHTML = '';
			if ( ! matches.length ) {
				close();
				return;
			}
			matches.forEach( function ( match ) {
				var li = document.createElement( 'li' ),
					button = document.createElement( 'button' );
				button.type = 'button';
				button.textContent = match.name;
				button.addEventListener( 'click', function () {
					pick( match.slug );
				} );
				li.appendChild( button );
				list.appendChild( li );
			} );
			list.hidden = false;
			input.setAttribute( 'aria-expanded', 'true' );
		}

		function search() {
			var query = normalize( input.value );
			if ( ! query ) {
				close();
				return;
			}
			var starts = [],
				contains = [];
			lfsData.places.forEach( function ( place ) {
				var name = normalize( place[ 0 ] );
				if ( 0 === name.indexOf( query ) ) {
					starts.push( { slug: place[ 1 ], name: place[ 0 ] } );
				} else if ( -1 !== name.indexOf( query ) ) {
					contains.push( { slug: place[ 1 ], name: place[ 0 ] } );
				}
			} );
			var matches = starts.concat( contains ).slice( 0, 8 );
			render( matches );
		}

		input.addEventListener( 'input', search );
		input.addEventListener( 'focus', function () {
			if ( input.value && normalize( input.value ) ) {
				search();
			}
		} );
		input.addEventListener( 'blur', function () {
			window.setTimeout( close, 150 );
		} );
		input.addEventListener( 'keydown', function ( event ) {
			if ( list.hidden || ! shown.length ) {
				if ( 'Escape' === event.key ) {
					close();
				}
				return;
			}
			var buttons = list.querySelectorAll( 'button' );
			if ( 'ArrowDown' === event.key ) {
				event.preventDefault();
				active = active + 1 >= shown.length ? 0 : active + 1;
			} else if ( 'ArrowUp' === event.key ) {
				event.preventDefault();
				active = active <= 0 ? shown.length - 1 : active - 1;
			} else if ( 'Enter' === event.key && active >= 0 ) {
				event.preventDefault();
				pick( shown[ active ].slug );
				return;
			} else if ( 'Escape' === event.key || 'Tab' === event.key ) {
				close();
				return;
			} else {
				return;
			}
			for ( var i = 0; i < buttons.length; i++ ) {
				buttons[ i ].classList.toggle( 'is-active', i === active );
			}
		} );
	}

	/**
	 * Map and list are clickable everywhere (mouse and keyboard).
	 *
	 * @return {void}
	 */
	function initLfsPicks() {
		var nodes = document.querySelectorAll( '.sa-lfs__p[data-province]' ),
			i;
		for ( i = 0; i < nodes.length; i++ ) {
			( function ( node ) {
				var slug = node.getAttribute( 'data-province' );
				node.addEventListener( 'click', function () {
					lfsSelect( slug );
				} );
				node.addEventListener( 'keydown', function ( event ) {
					if ( 'Enter' === event.key || ' ' === event.key ) {
						event.preventDefault();
						lfsSelect( slug );
					}
				} );
			} )( nodes[ i ] );
		}
		var rows = document.querySelectorAll( '.sa-lfs__row[data-province]' );
		for ( i = 0; i < rows.length; i++ ) {
			( function ( row ) {
				row.addEventListener( 'click', function ( event ) {
					if ( event.target.closest( 'a' ) ) {
						return;
					}
					lfsSelect( row.getAttribute( 'data-province' ) );
				} );
			} )( rows[ i ] );
		}
	}

	/**
	 * Feedback: two votes and an optional report — sent to admin-ajax, no identity.
	 *
	 * @return {void}
	 */
	function initLfsFeedback() {
		var section = document.querySelector( '[data-sa-lfs-feedback]' );
		if ( ! section ) {
			return;
		}
		var nonceEl = document.getElementById( 'sa-lfs-nonce' ),
			nonce = '';
		try {
			nonce = nonceEl ? ( JSON.parse( nonceEl.textContent ).nonce || '' ) : '';
		} catch ( err ) {
			nonce = '';
		}
		var status = section.querySelector( '[data-sa-lfs-status]' ),
			form = section.querySelector( '[data-sa-lfs-report-form]' ),
			ajax = ( lfsData && lfsData.ajax ) || '/wp-admin/admin-ajax.php';

		function showStatus( text ) {
			if ( status ) {
				status.textContent = text;
				status.hidden = false;
			}
		}

		function post( action, fields, done ) {
			var body = new FormData();
			body.append( 'action', action );
			body.append( 'nonce', nonce );
			Object.keys( fields ).forEach( function ( key ) {
				body.append( key, fields[ key ] );
			} );
			fetch( ajax, { method: 'POST', credentials: 'same-origin', body: body } )
				.then( function ( response ) { return response.json(); } )
				.then( function ( result ) { done( !!( result && result.success ) ); } )
				.catch( function () { done( false ); } );
		}

		var votes = section.querySelectorAll( '[data-sa-lfs-vote]' );
		for ( var i = 0; i < votes.length; i++ ) {
			votes[ i ].addEventListener( 'click', function () {
				var vote = this.getAttribute( 'data-sa-lfs-vote' );
				post( 'sa_lfs_vote', { vote: vote }, function ( ok ) {
					showStatus( ok ? 'ممنون از بازخورد شما.' : 'ارسال نشد؛ بعداً دوباره تلاش کنید.' );
				} );
			} );
		}
		var open = section.querySelector( '[data-sa-lfs-report-open]' ),
			cancel = section.querySelector( '[data-sa-lfs-report-cancel]' );
		if ( open && form ) {
			open.addEventListener( 'click', function () {
				form.hidden = false;
				var textarea = form.querySelector( '[data-sa-lfs-report-text]' );
				if ( textarea ) {
					textarea.focus();
				}
			} );
		}
		if ( cancel && form ) {
			cancel.addEventListener( 'click', function () {
				form.hidden = true;
			} );
		}
		if ( form ) {
			form.addEventListener( 'submit', function ( event ) {
				event.preventDefault();
				var textarea = form.querySelector( '[data-sa-lfs-report-text]' ),
					msg = textarea ? textarea.value.trim() : '';
				if ( ! msg ) {
					showStatus( 'متنی بنویسید تا ارسال شود.' );
					return;
				}
				post( 'sa_lfs_report', { msg: msg.slice( 0, 500 ) }, function ( ok ) {
					showStatus( ok ? 'گزارش شما ثبت شد؛ ممنون.' : 'ارسال نشد؛ بعداً دوباره تلاش کنید.' );
					if ( ok ) {
						form.hidden = true;
						if ( textarea ) {
							textarea.value = '';
						}
					}
				} );
			} );
		}
	}

	function initLfs() {
		var dataEl = document.getElementById( 'sa-lfs-data' );
		if ( ! dataEl ) {
			return;
		}
		try {
			lfsData = JSON.parse( dataEl.textContent );
		} catch ( err ) {
			lfsData = null;
		}
		if ( ! lfsData || ! lfsData.provinces ) {
			return;
		}
		initLfsSearch();
		initLfsPicks();
		initLfsFeedback();
	}

	/**
	 * Floating RTL hover/focus tooltip and row-jump click handler for both the generic
	 * choropleth map (`.sa-rank__map-frame`) and the LFS map (`.sa-lfs__map-frame`).
	 *
	 * Uses `textContent` only (no HTML interpolation) and honours `prefers-reduced-motion`.
	 *
	 * @return {void}
	 */
	function initMapTooltips() {
		var frames = document.querySelectorAll( '[data-sa-map-frame], .sa-lfs__map-frame' );
		if ( ! frames.length ) {
			return;
		}
		var reduced = window.matchMedia && window.matchMedia( '(prefers-reduced-motion: reduce)' ).matches;

		Array.prototype.forEach.call( frames, function ( frame ) {
			var tip = frame.querySelector( '[data-sa-map-tip]' );
			if ( ! tip ) {
				tip = document.createElement( 'div' );
				tip.className = 'sa-rank__map-tip';
				tip.setAttribute( 'role', 'tooltip' );
				tip.hidden = true;
				frame.appendChild( tip );
			}
			var shapes = frame.querySelectorAll( '.sa-rank__map-p, .sa-lfs__p' );

			function hide() {
				tip.hidden = true;
			}

			function place( clientX, clientY ) {
				var rect = frame.getBoundingClientRect();
				var tipW = tip.offsetWidth || 160;
				var tipH = tip.offsetHeight || 44;
				var x = clientX - rect.left + 12;
				var y = clientY - rect.top - tipH - 12;
				if ( x + tipW > rect.width - 8 ) {
					x = Math.max( 8, clientX - rect.left - tipW - 12 );
				}
				if ( y < 8 ) {
					y = Math.min( rect.height - tipH - 8, clientY - rect.top + 14 );
				}
				tip.style.left = Math.round( Math.max( 8, x ) ) + 'px';
				tip.style.top = Math.round( Math.max( 8, y ) ) + 'px';
			}

			function showFor( shape, event ) {
				var text = shape.getAttribute( 'aria-label' );
				var name = shape.getAttribute( 'data-name' );
				var val = shape.getAttribute( 'data-value' );
				var rank = shape.getAttribute( 'data-rank' );
				var total = shape.getAttribute( 'data-total' );
				var score = shape.getAttribute( 'data-score' );
				if ( name && val ) {
					var parts = [ 'استان ' + name + ': ' + val ];
					if ( rank && total ) {
						parts.push( 'رتبهٔ ' + rank + ' از ' + total );
					}
					if ( score ) {
						parts.push( 'امتیاز ' + score + ' از ۱۰۰' );
					}
					tip.textContent = parts.join( ' · ' );
				} else if ( text ) {
					tip.textContent = text;
				} else {
					return;
				}
				tip.hidden = false;
				if ( event && typeof event.clientX === 'number' && ( event.clientX || event.clientY ) ) {
					place( event.clientX, event.clientY );
				} else {
					var box = shape.getBoundingClientRect();
					place( box.left + box.width / 2, box.top + box.height / 2 );
				}
			}

			function jump( shape ) {
				var href = shape.getAttribute( 'data-href' );
				if ( ! href || '#' !== href.charAt( 0 ) ) {
					return;
				}
				var target = document.querySelector( href );
				if ( ! target ) {
					return;
				}
				var prev = frame.querySelectorAll( '.sa-rank__map-p.is-selected' );
				for ( var k = 0; k < prev.length; k++ ) {
					prev[ k ].classList.remove( 'is-selected' );
				}
				shape.classList.add( 'is-selected' );
				var prevRows = document.querySelectorAll( '.sa-rank__table tr.is-current' );
				for ( var r = 0; r < prevRows.length; r++ ) {
					prevRows[ r ].classList.remove( 'is-current' );
				}
				target.classList.add( 'is-current' );
				target.scrollIntoView( { behavior: reduced ? 'auto' : 'smooth', block: 'center' } );
			}

			Array.prototype.forEach.call( shapes, function ( shape ) {
				shape.addEventListener( 'pointerenter', function ( event ) {
					if ( 'touch' !== event.pointerType ) {
						showFor( shape, event );
					}
				} );
				shape.addEventListener( 'pointermove', function ( event ) {
					if ( ! tip.hidden && 'touch' !== event.pointerType ) {
						place( event.clientX, event.clientY );
					}
				} );
				shape.addEventListener( 'pointerleave', hide );
				shape.addEventListener( 'focus', function () { showFor( shape, null ); } );
				shape.addEventListener( 'blur', hide );
				if ( shape.classList.contains( 'sa-rank__map-p' ) ) {
					shape.addEventListener( 'click', function () {
						hide();
						jump( shape );
					} );
					shape.addEventListener( 'keydown', function ( event ) {
						if ( 'Enter' === event.key || ' ' === event.key ) {
							event.preventDefault();
							hide();
							jump( shape );
						} else if ( 'Escape' === event.key ) {
							hide();
						}
					} );
				}
			} );
			frame.addEventListener( 'pointerleave', hide );
		} );
	}

	/**
	 * Convert ASCII digits and dot to Persian digits and decimal mark.
	 *
	 * @param {string|number} val Input value.
	 * @return {string}
	 */
	function toFa( val ) {
		var map = [ '۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹' ];
		return String( val )
			.replace( '.', '٫' )
			.replace( /[0-9]/g, function ( d ) { return map[ Number( d ) ]; } );
	}

	/**
	 * Interactive SIS v1 weight slider sandbox (v2.50.13, Phase 7).
	 *
	 * Recomputes `sum(w_i * c_i) / sum(w_i)` strictly from the precomputed Python
	 * cluster scores embedded in `.sa-rank-sis__data`, using `method=min` tie ranks.
	 * Uses only DOM nodes + `textContent` and stores custom weights in `#w=...`.
	 *
	 * @return {void}
	 */
	function initSisSliders() {
		var builders = document.querySelectorAll( '[data-sa-sis-builder]' );
		if ( ! builders.length ) {
			return;
		}
		Array.prototype.forEach.call( builders, function ( box ) {
			var script = box.querySelector( '.sa-rank-sis__data' );
			var live = box.querySelector( '[data-sa-sis-live]' );
			var badge = box.querySelector( '[data-sa-sis-status]' );
			var hint = box.querySelector( '[data-sa-sis-hint]' );
			var resetBtn = box.querySelector( '[data-sa-sis-reset]' );
			var copyBtn = box.querySelector( '[data-sa-sis-copy]' );
			if ( ! script || ! live ) {
				return;
			}
			var payload;
			try {
				payload = JSON.parse( script.textContent || '{}' );
			} catch ( e ) {
				return;
			}
			if ( ! payload || ! Array.isArray( payload.rows ) || ! payload.rows.length ) {
				return;
			}
			var ranges = Array.prototype.slice.call( box.querySelectorAll( '[data-sa-sis-range]' ) );
			var outputs = Array.prototype.slice.call( box.querySelectorAll( '[data-sa-sis-out]' ) );
			var tableWrap = box.parentNode ? box.parentNode.querySelector( '.sa-rank__scroll' ) : null;
			var pager = box.parentNode ? box.parentNode.querySelector( '.sa-rank__pager' ) : null;
			var isCounty = 'county' === payload.level;
			var maxShown = isCounty ? 50 : payload.rows.length;

			function currentWeights() {
				return ranges.map( function ( r ) {
					return r.disabled ? 0 : Math.max( 0, Math.min( 50, Number( r.value ) || 0 ) );
				} );
			}

			function isDefault( weights ) {
				for ( var i = 0; i < ranges.length; i++ ) {
					if ( Number( ranges[ i ].getAttribute( 'data-default' ) || 0 ) !== weights[ i ] ) {
						return false;
					}
				}
				return true;
			}

			function syncLabels( weights ) {
				var activeSum = 0;
				var i;
				for ( i = 0; i < weights.length; i++ ) {
					activeSum += weights[ i ];
				}
				for ( i = 0; i < outputs.length; i++ ) {
					if ( ranges[ i ] && ranges[ i ].disabled ) {
						outputs[ i ].textContent = 'موجود در استان';
						continue;
					}
					var pct = activeSum > 0 ? Math.round( ( weights[ i ] / activeSum ) * 100 ) : 0;
					outputs[ i ].textContent = toFa( weights[ i ] ) + ' (' + toFa( pct ) + '٪ مؤثر)';
				}
				return activeSum;
			}

			function clearNode( el ) {
				while ( el.firstChild ) {
					el.removeChild( el.firstChild );
				}
			}

			function render( updateHash ) {
				var weights = currentWeights();
				var activeSum = syncLabels( weights );
				var custom = ! isDefault( weights );

				if ( badge ) {
					badge.textContent = custom ? 'وزن سفارشی فعال' : 'وزن‌های رسمی پیش‌فرض';
					badge.setAttribute( 'data-sa-sis-status', custom ? 'custom' : 'default' );
				}

				if ( updateHash && window.history && typeof window.history.replaceState === 'function' ) {
					var cleanUrl = window.location.pathname + window.location.search;
					var nextHash = custom ? '#w=' + weights.join( ',' ) : '';
					window.history.replaceState( null, '', cleanUrl + nextHash );
				}

				if ( ! custom ) {
					live.hidden = true;
					clearNode( live );
					if ( tableWrap ) {
						tableWrap.hidden = false;
					}
					if ( pager ) {
						pager.hidden = false;
					}
					if ( hint ) {
						hint.textContent = '';
					}
					return;
				}

				if ( activeSum <= 0 ) {
					clearNode( live );
					var msg = document.createElement( 'p' );
					msg.className = 'sa-rank-sis__empty';
					msg.textContent = 'حداقل به یک خوشه وزن بیشتر از صفر بدهید تا رتبه‌بندی محاسبه شود.';
					live.appendChild( msg );
					live.hidden = false;
					if ( tableWrap ) {
						tableWrap.hidden = true;
					}
					if ( pager ) {
						pager.hidden = true;
					}
					return;
				}

				var scored = [];
				var i, j, row, num, den, score;
				for ( i = 0; i < payload.rows.length; i++ ) {
					row = payload.rows[ i ];
					num = 0;
					den = 0;
					for ( j = 0; j < weights.length; j++ ) {
						if ( weights[ j ] > 0 && null !== row.c[ j ] && typeof row.c[ j ] === 'number' ) {
							num += weights[ j ] * row.c[ j ];
							den += weights[ j ];
						}
					}
					if ( den > 0 ) {
						score = Math.round( ( num / den ) * 100 ) / 100;
						scored.push( { row: row, score: score } );
					}
				}
				scored.sort( function ( a, b ) {
					if ( b.score !== a.score ) {
						return b.score - a.score;
					}
					return a.row.s < b.row.s ? -1 : ( a.row.s > b.row.s ? 1 : 0 );
				} );

				var prevScore = null;
				var rank = 0;
				clearNode( live );

				var note = document.createElement( 'p' );
				note.className = 'sa-rank-sis__summary';
				note.textContent = isCounty && scored.length > maxShown
					? 'نمایش ' + toFa( maxShown ) + ' شهرستان برتر از ' + toFa( scored.length ) + ' شهرستان با وزن‌های دلخواه شما (رتبه‌بندی با روش تساوی min):'
					: 'رتبه‌بندی زندهٔ ' + toFa( scored.length ) + ( isCounty ? ' شهرستان' : ' استان' ) + ' با وزن‌های دلخواه شما (روش تساوی min):';
				live.appendChild( note );

				var wrap = document.createElement( 'div' );
				wrap.className = 'sa-rank__scroll';
				var table = document.createElement( 'table' );
				table.className = 'sa-rank__table sa-rank__table--sis-live';
				var thead = document.createElement( 'thead' );
				var htr = document.createElement( 'tr' );
				var cols = isCounty
					? [ 'رتبه', 'نام', 'استان', 'امتیاز دلخواه (از ۱۰۰)' ]
					: [ 'رتبه', 'نام', 'امتیاز دلخواه (از ۱۰۰)' ];
				cols.forEach( function ( label, idx ) {
					var th = document.createElement( 'th' );
					th.setAttribute( 'scope', 'col' );
					if ( 0 === idx ) {
						th.className = 'sa-rank__col-rank';
					} else if ( idx === cols.length - 1 ) {
						th.className = 'sa-rank__col-value';
					}
					th.textContent = label;
					htr.appendChild( th );
				} );
				thead.appendChild( htr );
				table.appendChild( thead );

				var tbody = document.createElement( 'tbody' );
				var limit = Math.min( scored.length, maxShown );
				for ( i = 0; i < limit; i++ ) {
					var item = scored[ i ];
					if ( null === prevScore || item.score !== prevScore ) {
						rank = i + 1;
						prevScore = item.score;
					}
					var tr = document.createElement( 'tr' );
					var tdR = document.createElement( 'td' );
					tdR.className = 'sa-rank__col-rank';
					tdR.textContent = toFa( rank );
					tr.appendChild( tdR );

					var thN = document.createElement( 'th' );
					thN.setAttribute( 'scope', 'row' );
					if ( item.row.u ) {
						var a = document.createElement( 'a' );
						a.setAttribute( 'href', item.row.u );
						a.textContent = item.row.n;
						thN.appendChild( a );
					} else {
						thN.textContent = item.row.n;
					}
					tr.appendChild( thN );

					if ( isCounty ) {
						var tdP = document.createElement( 'td' );
						tdP.setAttribute( 'data-label', 'استان' );
						tdP.textContent = item.row.p || '';
						tr.appendChild( tdP );
					}

					var tdV = document.createElement( 'td' );
					tdV.className = 'sa-rank__col-value';
					tdV.setAttribute( 'data-label', 'امتیاز دلخواه' );
					tdV.textContent = toFa( item.score.toFixed( 1 ) ) + ' امتیاز';
					tr.appendChild( tdV );
					tbody.appendChild( tr );
				}
				table.appendChild( tbody );
				wrap.appendChild( table );
				live.appendChild( wrap );
				live.hidden = false;
				if ( tableWrap ) {
					tableWrap.hidden = true;
				}
				if ( pager ) {
					pager.hidden = true;
				}
			}

			// Restore custom weights from `#w=...` when shared via URL hash.
			var match = /^#w=([0-9,]+)$/.exec( window.location.hash || '' );
			if ( match ) {
				var parts = match[ 1 ].split( ',' );
				if ( parts.length === ranges.length ) {
					parts.forEach( function ( p, idx ) {
						if ( ! ranges[ idx ].disabled ) {
							var n = Math.max( 0, Math.min( 50, Number( p ) || 0 ) );
							ranges[ idx ].value = String( n );
						}
					} );
				}
			}

			ranges.forEach( function ( r ) {
				r.addEventListener( 'input', function () { render( true ); } );
				r.addEventListener( 'change', function () { render( true ); } );
			} );

			if ( resetBtn ) {
				resetBtn.addEventListener( 'click', function () {
					ranges.forEach( function ( r ) {
						if ( ! r.disabled ) {
							r.value = r.getAttribute( 'data-default' ) || '0';
						}
					} );
					render( true );
				} );
			}

			if ( copyBtn ) {
				copyBtn.addEventListener( 'click', function () {
					var weights = currentWeights();
					var url = window.location.origin + window.location.pathname + window.location.search + '#w=' + weights.join( ',' );
					if ( navigator.clipboard && typeof navigator.clipboard.writeText === 'function' ) {
						navigator.clipboard.writeText( url ).then( function () {
							if ( hint ) {
								hint.textContent = 'پیوند وزن‌ها کپی شد.';
							}
						} );
					} else if ( hint ) {
						hint.textContent = url;
					}
				} );
			}

			render( false );
		} );
	}

	function initMethodActions() {
		document.querySelectorAll( '[data-sa-copy-cite]' ).forEach( function ( btn ) {
			var box = btn.closest( '.sa-rank-method__cite' );
			var status = box ? box.querySelector( '[data-sa-cite-status]' ) : null;
			btn.addEventListener( 'click', function () {
				var text = btn.getAttribute( 'data-cite-text' ) || '';
				if ( ! text ) {
					return;
				}
				var done = function () {
					if ( status ) {
						status.textContent = 'متن استناد کپی شد.';
						window.setTimeout( function () {
							status.textContent = '';
						}, 3000 );
					}
				};
				if ( navigator.clipboard && typeof navigator.clipboard.writeText === 'function' ) {
					navigator.clipboard.writeText( text ).then( done ).catch( function () {} );
				}
			} );
		} );

		document.querySelectorAll( '[data-sa-rank-print]' ).forEach( function ( btn ) {
			btn.addEventListener( 'click', function () {
				if ( typeof window.print === 'function' ) {
					window.print();
				}
			} );
		} );
	}

	function initCountyMaps() {
		var frames = document.querySelectorAll( '[data-sa-cmap-frame]' );
		if ( ! frames.length ) {
			return;
		}
		var NATIONAL_VB = '-12.4 20.7 997.1 777.0';
		var loaderPromise = null;

		function loadShapes( src ) {
			if ( window.SA_COUNTY_SHAPES ) {
				return Promise.resolve( window.SA_COUNTY_SHAPES );
			}
			if ( loaderPromise ) {
				return loaderPromise;
			}
			loaderPromise = new Promise( function ( resolve, reject ) {
				var existing = document.querySelector( 'script[data-sa-cmap-lib]' );
				if ( existing ) {
					existing.addEventListener( 'load', function () {
						resolve( window.SA_COUNTY_SHAPES || null );
					} );
					existing.addEventListener( 'error', reject );
					return;
				}
				var sc = document.createElement( 'script' );
				sc.src = src;
				sc.async = true;
				sc.setAttribute( 'data-sa-cmap-lib', '1' );
				sc.onload = function () {
					resolve( window.SA_COUNTY_SHAPES || null );
				};
				sc.onerror = reject;
				document.head.appendChild( sc );
			} );
			return loaderPromise;
		}

		function renderFrame( frame ) {
			if ( frame.getAttribute( 'data-sa-cmap-ready' ) ) {
				return;
			}
			frame.setAttribute( 'data-sa-cmap-ready', 'loading' );
			var src = frame.getAttribute( 'data-sa-cmap-src' ) || '';
			var svg = frame.querySelector( '[data-sa-cmap-svg]' );
			var dataEl = frame.querySelector( '[data-sa-cmap-data]' );
			var statusEl = frame.querySelector( '[data-sa-cmap-status]' );
			var tip = frame.querySelector( '[data-sa-map-tip]' );
			if ( ! src || ! svg || ! dataEl ) {
				return;
			}
			var cfg = null;
			try {
				cfg = JSON.parse( dataEl.textContent || '{}' );
			} catch ( err ) {
				if ( statusEl ) {
					statusEl.textContent = 'خطا در خواندن دادهٔ نقشه.';
				}
				return;
			}
			var rows = ( cfg && cfg.rows ) || {};
			var totalFa = ( cfg && cfg.total ) || '';
			var activeProv = ( cfg && cfg.province ) || '';
			var highlight = ( cfg && cfg.highlight ) || '';

			loadShapes( src ).then( function ( shapes ) {
				if ( ! shapes ) {
					if ( statusEl ) {
						statusEl.textContent = 'مرزهای نقشه بارگذاری نشد.';
					}
					return;
				}
				var frag = document.createDocumentFragment();
				var provKeys = Object.keys( shapes );
				for ( var i = 0; i < provKeys.length; i++ ) {
					var pSlug = provKeys[ i ];
					var pObj = shapes[ pSlug ];
					if ( ! pObj || ! Array.isArray( pObj.counties ) ) {
						continue;
					}
					var dimmed = activeProv && pSlug !== activeProv;
					for ( var j = 0; j < pObj.counties.length; j++ ) {
						var c = pObj.counties[ j ];
						if ( ! c || ! c.path ) {
							continue;
						}
						var rec = rows[ c.slug ] || null;
						var bucket = ( rec && rec.b >= 1 && rec.b <= 5 ) ? rec.b : 0;
						var path = document.createElementNS( svg.namespaceURI, 'path' );
						path.setAttribute( 'd', c.path );
						var cls = 'sa-rank__map-c sa-rank__map-b' + bucket;
						if ( dimmed ) {
							cls += ' is-dimmed';
						}
						if ( highlight && c.slug === highlight ) {
							cls += ' is-selected';
						}
						path.setAttribute( 'class', cls );
						path.setAttribute( 'data-slug', c.slug );
						path.setAttribute( 'data-name', c.fa || c.slug );
						path.setAttribute( 'data-prov', pObj.fa || pSlug );
						if ( rec ) {
							path.setAttribute( 'data-val', rec.v || '' );
							path.setAttribute( 'data-rank', rec.r || '' );
							if ( rec.s ) {
								path.setAttribute( 'data-score', rec.s );
							}
							if ( rec.u ) {
								path.setAttribute( 'data-url', rec.u );
							}
							path.setAttribute( 'tabindex', '0' );
							path.setAttribute( 'role', 'button' );
							path.setAttribute( 'aria-label', 'شهرستان ' + ( c.fa || c.slug ) + ' (' + ( pObj.fa || pSlug ) + ') — ' + ( rec.v || '' ) + '، رتبهٔ ' + ( rec.r || '' ) + ' از ' + totalFa );
						} else {
							path.setAttribute( 'aria-label', 'شهرستان ' + ( c.fa || c.slug ) + ' (' + ( pObj.fa || pSlug ) + ') — بدون دادهٔ سرشماری ۱۳۹۵' );
						}
						frag.appendChild( path );
					}
				}
				svg.appendChild( frag );

				if ( activeProv && shapes[ activeProv ] && shapes[ activeProv ].viewBox ) {
					svg.setAttribute( 'viewBox', shapes[ activeProv ].viewBox );
				} else {
					svg.setAttribute( 'viewBox', NATIONAL_VB );
				}

				var section = frame.closest( '.sa-rank__map--county' );
				var resetBtn = section ? section.querySelector( '[data-sa-cmap-reset]' ) : null;
				if ( resetBtn ) {
					resetBtn.addEventListener( 'click', function () {
						svg.setAttribute( 'viewBox', NATIONAL_VB );
						var dims = svg.querySelectorAll( '.sa-rank__map-c.is-dimmed' );
						for ( var k = 0; k < dims.length; k++ ) {
							dims[ k ].classList.remove( 'is-dimmed' );
						}
						resetBtn.hidden = true;
					} );
				}

				function placeTip( cx, cy ) {
					if ( ! tip ) {
						return;
					}
					var rect = frame.getBoundingClientRect();
					var tw = tip.offsetWidth || 180;
					var th = tip.offsetHeight || 44;
					var x = cx - rect.left + 12;
					var y = cy - rect.top - th - 12;
					if ( x + tw > rect.width - 8 ) {
						x = Math.max( 8, cx - rect.left - tw - 12 );
					}
					if ( y < 8 ) {
						y = Math.min( rect.height - th - 8, cy - rect.top + 14 );
					}
					tip.style.left = Math.round( Math.max( 8, x ) ) + 'px';
					tip.style.top = Math.round( Math.max( 8, y ) ) + 'px';
				}

				function showTip( target, ev ) {
					if ( ! tip || ! target || ! target.classList || ! target.classList.contains( 'sa-rank__map-c' ) ) {
						return;
					}
					var name = target.getAttribute( 'data-name' ) || '';
					var prov = target.getAttribute( 'data-prov' ) || '';
					var val = target.getAttribute( 'data-val' ) || '';
					var rank = target.getAttribute( 'data-rank' ) || '';
					var score = target.getAttribute( 'data-score' ) || '';
					var parts = [ 'شهرستان ' + name + ' (' + prov + ')' ];
					if ( val ) {
						parts.push( val );
						if ( rank && totalFa ) {
							parts.push( 'رتبهٔ ' + rank + ' از ' + totalFa );
						}
						if ( score ) {
							parts.push( 'امتیاز ' + score + ' از ۱۰۰' );
						}
					} else {
						parts.push( 'بدون دادهٔ سرشماری ۱۳۹۵' );
					}
					tip.textContent = parts.join( ' · ' );
					tip.hidden = false;
					if ( ev && typeof ev.clientX === 'number' && ( ev.clientX || ev.clientY ) ) {
						placeTip( ev.clientX, ev.clientY );
					} else {
						var b = target.getBoundingClientRect();
						placeTip( b.left + b.width / 2, b.top + b.height / 2 );
					}
				}

				svg.addEventListener( 'mousemove', function ( ev ) {
					showTip( ev.target, ev );
				} );
				svg.addEventListener( 'mouseleave', function () {
					if ( tip ) {
						tip.hidden = true;
					}
				} );
				svg.addEventListener( 'focusin', function ( ev ) {
					showTip( ev.target, ev );
				} );
				svg.addEventListener( 'focusout', function () {
					if ( tip ) {
						tip.hidden = true;
					}
				} );

				function activate( target ) {
					if ( ! target || ! target.classList || ! target.classList.contains( 'sa-rank__map-c' ) ) {
						return;
					}
					var slug = target.getAttribute( 'data-slug' ) || '';
					var row = slug ? document.getElementById( 'sa-rank-row-' + slug ) : null;
					if ( row ) {
						row.scrollIntoView( { behavior: 'smooth', block: 'center' } );
						row.classList.add( 'is-current' );
						return;
					}
					var url = target.getAttribute( 'data-url' ) || '';
					if ( url ) {
						window.location.href = url;
					}
				}

				svg.addEventListener( 'click', function ( ev ) {
					activate( ev.target );
				} );
				svg.addEventListener( 'keydown', function ( ev ) {
					if ( 'Enter' === ev.key || ' ' === ev.key ) {
						ev.preventDefault();
						activate( ev.target );
					}
				} );

				if ( statusEl ) {
					statusEl.hidden = true;
				}
				frame.setAttribute( 'data-sa-cmap-ready', '1' );
			} ).catch( function () {
				if ( statusEl ) {
					statusEl.textContent = 'امکان بارگذاری نقشهٔ شهرستان‌ها فراهم نشد؛ فهرست کامل در جدول زیر در دسترس است.';
				}
			} );
		}

		if ( typeof window.IntersectionObserver === 'function' ) {
			var io = new window.IntersectionObserver( function ( entries ) {
				for ( var i = 0; i < entries.length; i++ ) {
					if ( entries[ i ].isIntersecting ) {
						io.unobserve( entries[ i ].target );
						renderFrame( entries[ i ].target );
					}
				}
			}, { rootMargin: '240px 0px' } );
			Array.prototype.forEach.call( frames, function ( f ) {
				io.observe( f );
			} );
		} else {
			Array.prototype.forEach.call( frames, renderFrame );
		}
	}

	function initPhase9Tabs() {
		var groups = document.querySelectorAll( '[data-sa-tab-group]' );
		if ( ! groups.length ) {
			return;
		}
		Array.prototype.forEach.call( groups, function ( group ) {
			var tabs = group.querySelectorAll( '[data-sa-tab]' );
			var panels = group.querySelectorAll( '[data-sa-panel]' );
			function activate( key ) {
				Array.prototype.forEach.call( tabs, function ( btn ) {
					var on = btn.getAttribute( 'data-sa-tab' ) === key;
					btn.classList.toggle( 'is-active', on );
					btn.setAttribute( 'aria-selected', on ? 'true' : 'false' );
				} );
				Array.prototype.forEach.call( panels, function ( pnl ) {
					var on = pnl.getAttribute( 'data-sa-panel' ) === key;
					if ( on ) {
						pnl.removeAttribute( 'hidden' );
					} else {
						pnl.setAttribute( 'hidden', 'hidden' );
					}
				} );
			}
			Array.prototype.forEach.call( tabs, function ( btn ) {
				btn.addEventListener( 'click', function () {
					activate( btn.getAttribute( 'data-sa-tab' ) || '' );
				} );
			} );
		} );
	}

	function initDestinationFinder() {
		var root = document.querySelector( '[data-sa-finder]' );
		var dataEl = document.getElementById( 'sa-finder-data' );
		if ( ! root || ! dataEl ) {
			return;
		}
		var items;
		try {
			items = JSON.parse( dataEl.textContent || '[]' );
		} catch ( e ) {
			return;
		}
		if ( ! Array.isArray( items ) ) {
			return;
		}
		var form = root.querySelector( '[data-sa-finder-form]' );
		var grid = root.querySelector( '[data-sa-finder-grid]' );
		var countEl = root.querySelector( '[data-sa-finder-count]' );
		var moreBtn = root.querySelector( '[data-sa-finder-more]' );
		var resetBtn = root.querySelector( '[data-sa-finder-reset]' );
		if ( ! form || ! grid ) {
			return;
		}
		var cityBase = root.getAttribute( 'data-city-base' ) || '/city/';
		var provBase = root.getAttribute( 'data-prov-base' ) || '/province/';
		var seMap = { sp: 'بهار', su: 'تابستان', au: 'پاییز', wi: 'زمستان' };
		var clMap = {
			caspian: 'معتدل خزری',
			cold_mountain: 'سرد کوهستانی',
			mild_mountain: 'معتدل کوهستانی',
			semiarid: 'نیمه‌خشک',
			arid: 'خشک و کویری',
			humid_south: 'گرم و شرجی'
		};
		var hMap = {
			wh: 'میراث جهانی',
			gp: 'ژئوپارک جهانی',
			cc: 'شهر خلاق',
			btv: 'روستای جهانی'
		};
		var faDigits = [ '۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹' ];
		function toFaNum( n ) {
			return String( n ).replace( /\B(?=(\d{3})+(?!\d))/g, '٬' ).replace( /\d/g, function ( d ) {
				return faDigits[ Number( d ) ];
			} );
		}
		function el( tag, cls, text ) {
			var node = document.createElement( tag );
			if ( cls ) {
				node.className = cls;
			}
			if ( text !== undefined && text !== null ) {
				node.textContent = String( text );
			}
			return node;
		}
		function valOf( key ) {
			var sel = form.querySelector( '[data-sa-f="' + key + '"]' );
			return sel ? String( sel.value || '' ) : '';
		}
		function honorCount( it ) {
			if ( ! it.h ) {
				return 0;
			}
			return String( it.h ).split( ',' ).filter( function ( t ) {
				return t && t !== 'br';
			} ).length;
		}

		var limit = 12;
		function render() {
			var se = valOf( 'se' );
			var cl = valOf( 'cl' );
			var band = valOf( 'b' );
			var honor = valOf( 'h' );
			var dist = Number( valOf( 'dt' ) || 0 );
			var sort = valOf( 'sort' ) || 'seasonal';

			var list = items.filter( function ( it ) {
				if ( se && ( ',' + ( it.se || '' ) + ',' ).indexOf( ',' + se + ',' ) === -1 ) {
					return false;
				}
				if ( cl && it.cl !== cl ) {
					return false;
				}
				if ( band && it.b !== band ) {
					return false;
				}
				if ( honor && ( ',' + ( it.h || '' ) + ',' ).indexOf( ',' + honor + ',' ) === -1 ) {
					return false;
				}
				if ( dist > 0 && ( it.dt === null || it.dt === undefined || Number( it.dt ) > dist ) ) {
					return false;
				}
				return true;
			} );

			if ( sort === 'near' ) {
				list.sort( function ( a, b ) {
					return ( a.dt === null ? 999999 : a.dt ) - ( b.dt === null ? 999999 : b.dt );
				} );
			} else if ( sort === 'honors' ) {
				list.sort( function ( a, b ) {
					return ( honorCount( b ) - honorCount( a ) ) || ( ( b.ac || 0 ) - ( a.ac || 0 ) );
				} );
			} else if ( sort === 'pop_desc' ) {
				list.sort( function ( a, b ) {
					return ( b.pop || 0 ) - ( a.pop || 0 );
				} );
			} else if ( sort === 'pop_asc' ) {
				list.sort( function ( a, b ) {
					return ( a.pop === null ? 999999999 : a.pop ) - ( b.pop === null ? 999999999 : b.pop );
				} );
			}

			var shown = list.slice( 0, limit );
			while ( grid.firstChild ) {
				grid.removeChild( grid.firstChild );
			}
			if ( countEl ) {
				while ( countEl.firstChild ) {
					countEl.removeChild( countEl.firstChild );
				}
				countEl.appendChild( document.createTextNode( 'نمایش ' ) );
				countEl.appendChild( el( 'strong', '', toFaNum( shown.length ) ) );
				countEl.appendChild( document.createTextNode( ' از ' ) );
				countEl.appendChild( el( 'strong', '', toFaNum( list.length ) ) );
				countEl.appendChild( document.createTextNode( ' شهرستان منطبق' ) );
			}
			if ( ! shown.length ) {
				grid.appendChild( el( 'p', 'sa-finder-empty', 'شهرستانی با این ترکیب فیلتر پیدا نشد. یکی از محدودیت‌ها را بردارید.' ) );
			} else {
				var frag = document.createDocumentFragment();
				shown.forEach( function ( it ) {
					var card = el( 'article', 'sa-finder-card' );
					var top = el( 'div', 'sa-finder-card__top' );
					var h3 = el( 'h3', 'sa-finder-card__title' );
					var a = el( 'a', '', it.n );
					a.setAttribute( 'href', it.u ? String( it.u ) : ( cityBase + encodeURIComponent( it.s ) + '/' ) );
					h3.appendChild( a );
					top.appendChild( h3 );
					var pa = el( 'a', 'sa-finder-card__prov', it.pn );
					pa.setAttribute( 'href', provBase + encodeURIComponent( it.p ) + '/' );
					top.appendChild( pa );
					card.appendChild( top );

					var meta = el( 'div', 'sa-finder-card__meta' );
					if ( clMap[ it.cl ] ) {
						meta.appendChild( el( 'span', '', clMap[ it.cl ] ) );
					}
					if ( it.dt !== null && it.dt !== undefined ) {
						meta.appendChild( el( 'span', '', 0 === Number( it.dt ) ? 'پایتخت' : ( toFaNum( it.dt ) + ' کم تا تهران' ) ) );
					}
					if ( it.se ) {
						var sLbls = String( it.se ).split( ',' ).map( function ( k ) { return seMap[ k ] || ''; } ).filter( Boolean );
						if ( sLbls.length ) {
							meta.appendChild( el( 'span', '', sLbls.join( '، ' ) ) );
						}
					}
					card.appendChild( meta );

					if ( it.h ) {
						var badges = el( 'div', 'sa-finder-card__badges' );
						var added = 0;
						String( it.h ).split( ',' ).forEach( function ( k ) {
							if ( hMap[ k ] ) {
								badges.appendChild( el( 'span', 'sa-p9-pill', hMap[ k ] ) );
								added += 1;
							}
						} );
						if ( added > 0 ) {
							card.appendChild( badges );
						}
					}
					frag.appendChild( card );
				} );
				grid.appendChild( frag );
			}
			if ( moreBtn ) {
				if ( list.length > limit ) {
					moreBtn.removeAttribute( 'hidden' );
				} else {
					moreBtn.setAttribute( 'hidden', 'hidden' );
				}
			}
		}

		form.addEventListener( 'submit', function ( ev ) {
			ev.preventDefault();
			limit = 12;
			render();
		} );
		form.addEventListener( 'change', function () {
			limit = 12;
			render();
		} );
		if ( moreBtn ) {
			moreBtn.addEventListener( 'click', function () {
				limit += 24;
				render();
			} );
		}
		if ( resetBtn ) {
			resetBtn.addEventListener( 'click', function () {
				Array.prototype.forEach.call( form.querySelectorAll( 'select' ), function ( sel ) {
					sel.value = sel.getAttribute( 'data-sa-f' ) === 'dt' ? '0' : ( sel.getAttribute( 'data-sa-f' ) === 'sort' ? 'seasonal' : '' );
				} );
				limit = 12;
				render();
			} );
		}
	}

	function initRankingsQuiz() {
		var root = document.getElementById( 'sa-rank-quiz' );
		var dataEl = document.getElementById( 'sa-quiz-data' );
		if ( ! root || ! dataEl ) {
			return;
		}
		var items = [];
		try {
			items = JSON.parse( dataEl.textContent || '[]' );
		} catch ( err ) {
			return;
		}
		if ( ! Array.isArray( items ) || ! items.length ) {
			return;
		}

		var total = items.length;
		var start = parseInt( root.getAttribute( 'data-sa-quiz-start' ) || '0', 10 );
		if ( isNaN( start ) || start < 0 ) {
			start = 0;
		}
		var order = [];
		var i;
		for ( i = 0; i < total; i++ ) {
			order.push( ( start + i ) % total );
		}

		var pos = 0;
		var answered = 0;
		var correct = 0;
		var locked = false;

		var progressEl = root.querySelector( '[data-sa-quiz-progress]' );
		var scoreEl = root.querySelector( '[data-sa-quiz-score]' );
		var catEl = root.querySelector( '[data-sa-quiz-cat]' );
		var promptEl = root.querySelector( '[data-sa-quiz-prompt]' );
		var optionsEl = root.querySelector( '[data-sa-quiz-options]' );
		var feedbackEl = root.querySelector( '[data-sa-quiz-feedback]' );
		var verdictEl = root.querySelector( '[data-sa-quiz-verdict]' );
		var explainEl = root.querySelector( '[data-sa-quiz-explain]' );
		var sourceEl = root.querySelector( '[data-sa-quiz-source]' );
		var linkEl = root.querySelector( '[data-sa-quiz-link]' );
		var nextBtn = root.querySelector( '[data-sa-quiz-next]' );

		function faInt( n ) {
			return toFa( String( n ) );
		}

		function updateScore() {
			if ( progressEl ) {
				progressEl.textContent = 'سؤال ' + faInt( pos + 1 ) + ' از ' + faInt( total );
			}
			if ( scoreEl ) {
				scoreEl.textContent = 'امتیاز: ' + faInt( correct ) + ' از ' + faInt( answered );
			}
		}

		function renderQuestion() {
			var q = items[ order[ pos ] ];
			locked = false;
			updateScore();
			if ( catEl ) {
				catEl.textContent = q.c || '';
			}
			if ( promptEl ) {
				promptEl.textContent = q.p || '';
			}
			if ( feedbackEl ) {
				feedbackEl.hidden = true;
				feedbackEl.classList.remove( 'is-correct', 'is-wrong' );
			}
			if ( optionsEl ) {
				while ( optionsEl.firstChild ) {
					optionsEl.removeChild( optionsEl.firstChild );
				}
				var opts = Array.isArray( q.o ) ? q.o : [];
				opts.forEach( function ( label, idx ) {
					var btn = document.createElement( 'button' );
					btn.type = 'button';
					btn.className = 'sa-quiz__opt';
					btn.setAttribute( 'data-sa-quiz-opt', String( idx ) );
					var num = document.createElement( 'span' );
					num.className = 'sa-quiz__opt-num';
					num.textContent = faInt( idx + 1 );
					var txt = document.createElement( 'span' );
					txt.className = 'sa-quiz__opt-txt';
					txt.textContent = String( label );
					btn.appendChild( num );
					btn.appendChild( txt );
					optionsEl.appendChild( btn );
				} );
			}
			if ( nextBtn ) {
				nextBtn.textContent = ( pos + 1 >= total ) ? 'شروع دوباره از ابتدا' : 'سؤال بعدی ←';
			}
		}

		if ( optionsEl ) {
			optionsEl.addEventListener( 'click', function ( ev ) {
				if ( locked ) {
					return;
				}
				var btn = ev.target && ev.target.closest ? ev.target.closest( '[data-sa-quiz-opt]' ) : null;
				if ( ! btn ) {
					return;
				}
				var chosen = parseInt( btn.getAttribute( 'data-sa-quiz-opt' ) || '-1', 10 );
				var q = items[ order[ pos ] ];
				var rightIdx = parseInt( q.a, 10 );
				var isOk = ( chosen === rightIdx );
				locked = true;
				answered += 1;
				if ( isOk ) {
					correct += 1;
				}
				updateScore();

				var allBtns = optionsEl.querySelectorAll( '[data-sa-quiz-opt]' );
				Array.prototype.forEach.call( allBtns, function ( b, bIdx ) {
					b.disabled = true;
					if ( bIdx === rightIdx ) {
						b.classList.add( 'is-right' );
					} else if ( bIdx === chosen && ! isOk ) {
						b.classList.add( 'is-wrong' );
					}
				} );

				if ( verdictEl ) {
					verdictEl.textContent = isOk ? 'درست بود!' : 'پاسخ درست: ' + ( q.o && q.o[ rightIdx ] ? q.o[ rightIdx ] : '' );
				}
				if ( explainEl ) {
					explainEl.textContent = q.e || '';
				}
				if ( sourceEl ) {
					sourceEl.textContent = q.s ? ( 'منبع: ' + q.s ) : '';
				}
				if ( linkEl ) {
					var rel = ( typeof q.u === 'string' && q.u.charAt( 0 ) === '/' ) ? q.u : '/rankings/';
					linkEl.setAttribute( 'href', rel );
					// v2.55.11: keep the server-rendered rel rule in sync as
					// the href swaps per question — parametric → nofollow,
					// clean /rankings/ → followable.
					if ( rel.indexOf( '?' ) !== -1 ) {
						linkEl.setAttribute( 'rel', 'nofollow' );
					} else {
						linkEl.removeAttribute( 'rel' );
					}
				}
				if ( feedbackEl ) {
					feedbackEl.classList.remove( 'is-correct', 'is-wrong' );
					feedbackEl.classList.add( isOk ? 'is-correct' : 'is-wrong' );
					feedbackEl.hidden = false;
				}
			} );
		}

		if ( nextBtn ) {
			nextBtn.addEventListener( 'click', function () {
				if ( pos + 1 >= total ) {
					pos = 0;
					answered = 0;
					correct = 0;
				} else {
					pos += 1;
				}
				renderQuestion();
			} );
		}

		root.classList.add( 'is-ready' );
		renderQuestion();
	}

	function boot() {
		init();
		initCompare();
		initLfs();
		initMapTooltips();
		initCountyMaps();
		initSisSliders();
		initMethodActions();
		initPhase9Tabs();
		initDestinationFinder();
		initRankingsQuiz();
	}

	if ( 'loading' === document.readyState ) {
		document.addEventListener( 'DOMContentLoaded', boot );
	} else {
		boot();
	}
} )();

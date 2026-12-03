/**
 * ترین‌های سرزمین آریان — جست‌وجوی آنی فارسی و فیلترهای ترکیبی بدون وابستگی خارجی.
 *
 * ویژگی‌ها:
 *   • نرمال‌سازی کامل حروف فارسی/عربی (ي/ى ← ی، ك ← ک، ة ← ه، أ/إ/آ ← ا، نیم‌فاصله، ارقام)
 *   • جست‌وجوی هم‌زمان در نام، استان، شهرستان، زادگاه، حوزه و متن دستاورد با debounce 180ms
 *   • فیلتر ترکیبی: دوره زمانی + حوزه فعالیت + استان + جست‌وجو
 *   • پنهان‌سازی خودکار تیترهای خالی شهرستان و استان + شمارندهٔ زنده و حالت خالی
 *
 * @package Sarzaminaryan_Child
 * @since   2.43.0
 */
( function () {
	'use strict';

	var root = document.querySelector( '.sa-tarin-wrap' );
	if ( ! root ) {
		return;
	}

	var searchInput = document.getElementById( 'sa-tarin-search' );
	var clearBtn    = document.getElementById( 'sa-tarin-search-clear' );
	var statusEl    = document.getElementById( 'sa-tarin-status' );
	var emptyEl     = document.getElementById( 'sa-tarin-empty' );
	var resetInline = document.getElementById( 'sa-tarin-reset-inline' );
	var resetEmpty  = document.getElementById( 'sa-tarin-reset-empty' );

	var eraChips   = Array.prototype.slice.call( root.querySelectorAll( '.sa-tarin-chip[data-era]' ) );
	var fieldChips = Array.prototype.slice.call( root.querySelectorAll( '.sa-tarin-chip[data-field]' ) );
	var provChips  = Array.prototype.slice.call( root.querySelectorAll( '.sa-tarin-chip[data-prov]' ) );
	var provNodes  = Array.prototype.slice.call( root.querySelectorAll( '.sa-tarin-prov' ) );

	if ( ! provNodes.length ) {
		return;
	}

	var FA_DIGITS = [ '۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹' ];
	var REDUCED_MOTION = window.matchMedia && window.matchMedia( '(prefers-reduced-motion: reduce)' ).matches;

	/**
	 * تبدیل ارقام انگلیسی به فارسی.
	 *
	 * @param {number|string} value
	 * @return {string}
	 */
	function toFaNum( value ) {
		return String( value ).replace( /\d/g, function ( d ) {
			return FA_DIGITS[ Number( d ) ];
		} );
	}

	/**
	 * نرمال‌سازی متن فارسی و عربی برای جست‌وجوی دقیق با هر صفحه‌کلید.
	 *
	 * @param {string} str
	 * @return {string}
	 */
	function normalizeFa( str ) {
		if ( ! str ) {
			return '';
		}
		return String( str )
			.replace( /[\u064A\u0649\u06CC]/g, 'ی' )
			.replace( /[\u0643\u06A9]/g, 'ک' )
			.replace( /\u0629/g, 'ه' )
			.replace( /[\u0622\u0623\u0625]/g, 'ا' )
			.replace( /[\u064B-\u065F\u0670\u0640]/g, '' )
			.replace( /[۰-۹]/g, function ( d ) {
				return String( d.charCodeAt( 0 ) - 1776 );
			} )
			.replace( /[٠-٩]/g, function ( d ) {
				return String( d.charCodeAt( 0 ) - 1632 );
			} )
			.replace( /\u200C/g, ' ' )
			.replace( /[،؛؟!«»"()\-—–/]+/g, ' ' )
			.replace( /\s+/g, ' ' )
			.trim()
			.toLowerCase();
	}

	/**
	 * پیمایش اولیه و نمایه‌سازی ساختار DOM برای فیلتر سریع بدون بازخوانی مکرر.
	 */
	var totalPeople = 0;
	var provIndex = provNodes.map( function ( provEl ) {
		var provName    = provEl.getAttribute( 'data-prov' ) || '';
		var provCountEl = provEl.querySelector( '.sa-tarin-prov__count' );
		var countyEls   = Array.prototype.slice.call( provEl.querySelectorAll( '.sa-tarin-county' ) );

		var counties = countyEls.map( function ( countyEl ) {
			var cardEls = Array.prototype.slice.call( countyEl.querySelectorAll( '.sa-person-card' ) );
			var cards = cardEls.map( function ( cardEl ) {
				totalPeople += 1;
				var rawSearch = cardEl.getAttribute( 'data-search' ) || cardEl.textContent || '';
				var norm      = normalizeFa( rawSearch );
				return {
					el: cardEl,
					era: cardEl.getAttribute( 'data-era' ) || '',
					field: cardEl.getAttribute( 'data-field' ) || '',
					haystack: norm,
					compact: norm.replace( / /g, '' )
				};
			} );

			return {
				el: countyEl,
				cards: cards
			};
		} );

		return {
			el: provEl,
			name: provName,
			countEl: provCountEl,
			counties: counties
		};
	} );

	var state = {
		query: '',
		era: 'all',
		field: 'all',
		prov: 'all'
	};

	function setPressed( group, activeChip ) {
		group.forEach( function ( chip ) {
			chip.setAttribute( 'aria-pressed', String( chip === activeChip ) );
		} );
	}

	function centerChip( chip ) {
		if ( ! chip || typeof chip.scrollIntoView !== 'function' ) {
			return;
		}
		var parent = chip.parentElement;
		if ( ! parent || parent.scrollWidth <= parent.clientWidth + 2 ) {
			return;
		}
		chip.scrollIntoView( {
			behavior: REDUCED_MOTION ? 'auto' : 'smooth',
			inline: 'center',
			block: 'nearest'
		} );
	}

	function applyFilters() {
		var normQuery = normalizeFa( state.query );
		var terms     = normQuery ? normQuery.split( ' ' ) : [];
		var hasFilter = Boolean( normQuery || state.era !== 'all' || state.field !== 'all' || state.prov !== 'all' );
		var totalShown = 0;

		provIndex.forEach( function ( provItem ) {
			var okProv    = ( state.prov === 'all' || provItem.name === state.prov );
			var provShown = 0;

			if ( okProv ) {
				provItem.counties.forEach( function ( countyItem ) {
					var countyShown = 0;

					countyItem.cards.forEach( function ( card ) {
						var okEra   = ( state.era === 'all' || card.era === state.era );
						var okField = ( state.field === 'all' || card.field === state.field );
						var okQuery = true;

						if ( okEra && okField && terms.length ) {
							for ( var i = 0; i < terms.length; i++ ) {
								if ( card.haystack.indexOf( terms[ i ] ) === -1 && card.compact.indexOf( terms[ i ] ) === -1 ) {
									okQuery = false;
									break;
								}
							}
						}

						var visible = okEra && okField && okQuery;
						card.el.hidden = ! visible;
						if ( visible ) {
							countyShown += 1;
						}
					} );

					countyItem.el.hidden = ( countyShown === 0 );
					provShown += countyShown;
				} );
			}

			provItem.el.hidden = ( provShown === 0 );
			if ( provItem.countEl && provShown > 0 ) {
				provItem.countEl.textContent = toFaNum( provShown ) + ' چهره';
			}
			totalShown += provShown;
		} );

		if ( statusEl ) {
			if ( totalShown === 0 ) {
				statusEl.textContent = 'نتیجه‌ای یافت نشد';
			} else if ( hasFilter ) {
				statusEl.innerHTML = 'نمایش <strong>' + toFaNum( totalShown ) + '</strong> چهره از ' + toFaNum( totalPeople ) + ' چهره';
			} else {
				statusEl.innerHTML = 'نمایش <strong>' + toFaNum( totalShown ) + '</strong> چهره';
			}
		}

		if ( emptyEl ) {
			emptyEl.hidden = ( totalShown > 0 );
		}

		if ( resetInline ) {
			resetInline.hidden = ! hasFilter;
		}

		if ( clearBtn && searchInput ) {
			clearBtn.hidden = ( searchInput.value.length === 0 );
		}
	}

	function resetAllFilters( focusSearch ) {
		state.query = '';
		state.era   = 'all';
		state.field = 'all';
		state.prov  = 'all';

		if ( searchInput ) {
			searchInput.value = '';
		}
		if ( eraChips.length ) {
			setPressed( eraChips, eraChips[ 0 ] );
		}
		if ( fieldChips.length ) {
			setPressed( fieldChips, fieldChips[ 0 ] );
		}
		if ( provChips.length ) {
			setPressed( provChips, provChips[ 0 ] );
		}

		applyFilters();

		if ( focusSearch && searchInput ) {
			searchInput.focus();
		}
	}

	/* --- جست‌وجوی آنی با debounce 180ms --- */
	var searchTimer = null;
	if ( searchInput ) {
		searchInput.addEventListener( 'input', function () {
			if ( clearBtn ) {
				clearBtn.hidden = ( searchInput.value.length === 0 );
			}
			window.clearTimeout( searchTimer );
			searchTimer = window.setTimeout( function () {
				state.query = searchInput.value;
				applyFilters();
			}, 180 );
		} );

		searchInput.addEventListener( 'keydown', function ( evt ) {
			if ( evt.key === 'Escape' && searchInput.value.length > 0 ) {
				evt.preventDefault();
				window.clearTimeout( searchTimer );
				searchInput.value = '';
				state.query = '';
				applyFilters();
			}
		} );
	}

	if ( clearBtn && searchInput ) {
		clearBtn.addEventListener( 'click', function () {
			window.clearTimeout( searchTimer );
			searchInput.value = '';
			state.query = '';
			applyFilters();
			searchInput.focus();
		} );
	}

	/* --- چیپ‌های دوره زمانی --- */
	eraChips.forEach( function ( chip ) {
		chip.addEventListener( 'click', function () {
			setPressed( eraChips, chip );
			state.era = chip.getAttribute( 'data-era' ) || 'all';
			applyFilters();
		} );
	} );

	/* --- چیپ‌های حوزه فعالیت --- */
	fieldChips.forEach( function ( chip ) {
		chip.addEventListener( 'click', function () {
			setPressed( fieldChips, chip );
			state.field = chip.getAttribute( 'data-field' ) || 'all';
			centerChip( chip );
			applyFilters();
		} );
	} );

	/* --- چیپ‌های استان --- */
	provChips.forEach( function ( chip ) {
		chip.addEventListener( 'click', function () {
			setPressed( provChips, chip );
			state.prov = chip.getAttribute( 'data-prov' ) || 'all';
			centerChip( chip );
			applyFilters();
		} );
	} );

	/* --- دکمه‌های پاک کردن همه فیلترها --- */
	if ( resetInline ) {
		resetInline.addEventListener( 'click', function () {
			resetAllFilters( false );
		} );
	}
	if ( resetEmpty ) {
		resetEmpty.addEventListener( 'click', function () {
			resetAllFilters( true );
		} );
	}
} )();

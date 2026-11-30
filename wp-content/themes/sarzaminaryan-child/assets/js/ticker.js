/**
 * Province ticker — measured seamless loop (v2.30.0).
 *
 * The bar animates with CSS only; this file replaces the stylesheet's `-50%`
 * guess with the real width of one list, so the loop is exact:
 *
 *   • `--ticker-shift` = width of list #1. Copy #2 is identical and follows it
 *     immediately, so shifting by exactly that width makes the last frame of the
 *     cycle identical to the first — no jump, no gap, at any viewport width.
 *   • Nothing is injected into the DOM (no clone, no spacer): the markup already
 *     carries the copies, so screen readers and no-JS visitors see the same bar.
 *   • The animation is paused while the bar is off-screen (`IntersectionObserver`)
 *     and while the tab is hidden, which costs no frames and no battery.
 *   • One ResizeObserver on the first list handles width changes; the shift is
 *     only written when it actually changed, so there is no layout thrash.
 *   • Returns immediately under `prefers-reduced-motion: reduce` — the CSS keeps
 *     the static, scrollable version and this file touches nothing.
 *
 * @package Sarzaminaryan_Child
 * @since   2.30.0
 */
( function () {
	'use strict';

	if ( window.matchMedia && window.matchMedia( '(prefers-reduced-motion: reduce)' ).matches ) {
		return;
	}

	var bar = document.querySelector( '.province-ticker' );
	if ( ! bar ) {
		return;
	}

	var track = bar.querySelector( '.province-ticker__track' );
	var first = track && track.querySelector( '.province-ticker__list' );
	if ( ! track || ! first ) {
		return;
	}

	var lastShift = -1;
	var observer = null;

	function applyShift() {
		var width = first.getBoundingClientRect().width;
		if ( ! width ) {
			return;
		}
		/* Round down to a whole pixel: the browser paints the same box either way,
		   and a stable integer cannot oscillate between two values on resize. */
		var shift = Math.max( 1, Math.floor( width ) );
		if ( shift === lastShift ) {
			return;
		}
		lastShift = shift;
		track.style.setProperty( '--ticker-shift', shift + 'px' );
		bar.setAttribute( 'data-ticker-loop', 'measured' );
	}

	function setRunning( running ) {
		track.style.animationPlayState = running ? 'running' : 'paused';
	}

	function start() {
		if ( ! lastShift || lastShift < 0 ) {
			return;
		}
		if ( document.hidden ) {
			return;
		}
		setRunning( true );
	}

	function stop() {
		setRunning( false );
	}

	var ready = false;

	function boot() {
		if ( ready ) {
			return;
		}
		ready = true;
		applyShift();

		if ( typeof ResizeObserver === 'function' ) {
			new ResizeObserver( function () {
				applyShift();
			} ).observe( first );
		}

		if ( typeof IntersectionObserver === 'function' ) {
			observer = new IntersectionObserver( function ( entries ) {
				entries.forEach( function ( entry ) {
					if ( entry.isIntersecting ) {
						start();
					} else {
						stop();
					}
				} );
			}, { threshold: 0 } );
			observer.observe( bar );
		}

		document.addEventListener( 'visibilitychange', function () {
			if ( document.hidden ) {
				stop();
			} else {
				start();
			}
		} );
	}

	if ( document.readyState === 'loading' ) {
		document.addEventListener( 'DOMContentLoaded', boot, { once: true } );
	} else {
		boot();
	}
}() );

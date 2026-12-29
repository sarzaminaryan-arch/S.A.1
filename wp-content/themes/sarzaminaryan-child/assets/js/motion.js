/**
 * Motion — the small, dependency-free half of the 2026 visual polish.
 *
 * Everything here is progressive: with the file absent, with JS off, or with
 * `prefers-reduced-motion: reduce`, the site is complete and readable. The
 * stylesheet only hides `.sa-reveal` elements *after* this file marks
 * <html class="sa-motion-ready">, so nothing can get stuck invisible.
 *
 * 1. Scroll reveal      — IntersectionObserver, one pass, then unobserved.
 * 2. Reading progress   — scaleX on a fixed bar, RTL-safe (from the right).
 * 3. Back to top        — appears after 2 screens, 44×44, labelled in Persian.
 * 4. Header shadow      — class toggle, rAF-throttled, passive scroll.
 *
 * No libraries, no layout reads inside scroll handlers, no width/height/top
 * animation: only transform and opacity.
 *
 * @package Sarzaminaryan_Child
 * @since   2.28.0
 */
( function () {
	'use strict';

	var reduce = window.matchMedia( '(prefers-reduced-motion: reduce)' );
	var doc = document;
	var root = doc.documentElement;

	if ( reduce.matches ) {
		return; // honour the user's choice: nothing to do at all
	}

	var raf = window.requestAnimationFrame || function ( fn ) {
		return window.setTimeout( fn, 16 );
	};

	function ready( fn ) {
		if ( doc.readyState !== 'loading' ) {
			fn();
			return;
		}
		doc.addEventListener( 'DOMContentLoaded', fn, { once: true } );
	}

	/* ---------------------------------------------------------------- *
	 * 1) Scroll reveal
	 * ---------------------------------------------------------------- */
	function initReveal() {
		var items = doc.querySelectorAll( '.sa-reveal' );
		if ( ! items.length ) {
			return;
		}

		// Browsers with scroll-driven animations do the whole thing in CSS.
		var cssDriven = window.CSS && CSS.supports && CSS.supports( 'animation-timeline', 'view()' );
		if ( cssDriven ) {
			return;
		}

		if ( ! ( 'IntersectionObserver' in window ) ) {
			return; // content stays visible; no class is ever added
		}

		// Only now is it safe to hide the not-yet-visible items.
		root.classList.add( 'sa-reveal-ready' );

		var observer = new IntersectionObserver( function ( entries ) {
			entries.forEach( function ( entry ) {
				if ( ! entry.isIntersecting ) {
					return;
				}
				entry.target.classList.add( 'sa-reveal--in' );
				observer.unobserve( entry.target );
			} );
		}, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 } );

		items.forEach( function ( item ) {
			observer.observe( item );
		} );

		// Anything already on screen at load must never wait for a scroll.
		raf( function () {
			items.forEach( function ( item ) {
				var box = item.getBoundingClientRect();
				if ( box.top < window.innerHeight && box.bottom > 0 ) {
					item.classList.add( 'sa-reveal--in' );
					observer.unobserve( item );
				}
			} );
		} );
	}

	/* ---------------------------------------------------------------- *
	 * 2) Reading progress (single posts and guides)
	 * ---------------------------------------------------------------- */
	function initReadingProgress() {
		var article = doc.querySelector( '.sa-2026-prose, .sa-entity__layout .entry-content, .sa-main--post .entry-content' );
		if ( ! article ) {
			return;
		}

		var host = doc.createElement( 'div' );
		var bar = doc.createElement( 'span' );
		host.className = 'sa-reading-progress';
		host.setAttribute( 'aria-hidden', 'true' );
		bar.className = 'sa-reading-progress__bar';
		host.appendChild( bar );
		doc.body.appendChild( host );

		root.classList.add( 'sa-motion-ready' );

		var ticking = false;

		function paint() {
			ticking = false;
			var box = article.getBoundingClientRect();
			var viewport = window.innerHeight;
			var total = box.height - viewport;
			var progress = total <= 0 ? 1 : ( -box.top ) / total;
			progress = Math.min( 1, Math.max( 0, progress ) );
			bar.style.transform = 'scaleX(' + progress.toFixed( 4 ) + ')';
		}

		function onScroll() {
			if ( ticking ) {
				return;
			}
			ticking = true;
			raf( paint );
		}

		window.addEventListener( 'scroll', onScroll, { passive: true } );
		window.addEventListener( 'resize', onScroll, { passive: true } );
		paint();
	}

	/* ---------------------------------------------------------------- *
	 * 3) Back to top
	 * ---------------------------------------------------------------- */
	function initToTop() {
		var button = doc.createElement( 'button' );
		button.type = 'button';
		button.className = 'sa-to-top';
		button.setAttribute( 'aria-label', 'بازگشت به بالای صفحه' );
		button.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 19V5"/><path d="m5 12 7-7 7 7"/></svg>';
		doc.body.appendChild( button );

		var ticking = false;
		var footerVisible = false;

		function toggle() {
			ticking = false;
			if ( window.pageYOffset > window.innerHeight * 2 && ! footerVisible ) {
				button.classList.add( 'is-visible' );
			} else {
				button.classList.remove( 'is-visible' );
			}
		}

		/* v2.55.34: دکمه هنگام دیده‌شدن فوتر ناپدید می‌شود تا روی لینک‌ها/محتوای
		   پایانی ننشیند (تداخل گزارش‌شده در بازبینی RNK-010). */
		var footer = doc.querySelector( 'footer.site-footer, .site-footer' );
		if ( footer && 'IntersectionObserver' in window ) {
			new IntersectionObserver( function ( entries ) {
				footerVisible = !! ( entries[0] && entries[0].isIntersecting );
				toggle();
			} ).observe( footer );
		}

		button.addEventListener( 'click', function () {
			var smooth = ! reduce.matches;
			window.scrollTo( { top: 0, behavior: smooth ? 'smooth' : 'auto' } );
			var main = doc.getElementById( 'primary' );
			if ( main ) {
				main.focus( { preventScroll: true } );
			}
		} );

		window.addEventListener( 'scroll', function () {
			if ( ticking ) {
				return;
			}
			ticking = true;
			raf( toggle );
		}, { passive: true } );

		toggle();
	}

	/* ---------------------------------------------------------------- *
	 * 4) Header shadow on scroll
	 * ---------------------------------------------------------------- */
	function initHeaderShadow() {
		var header = doc.querySelector( '.sa-site-header' );
		if ( ! header ) {
			return;
		}

		var ticking = false;

		function toggle() {
			ticking = false;
			header.classList.toggle( 'is-scrolled', window.pageYOffset > 8 );
		}

		window.addEventListener( 'scroll', function () {
			if ( ticking ) {
				return;
			}
			ticking = true;
			raf( toggle );
		}, { passive: true } );

		toggle();
	}

	/* ---------------------------------------------------------------- *
	 * Boot: mark the document first so the CSS may hide reveal items.
	 * ---------------------------------------------------------------- */
	ready( function () {
		root.classList.add( 'sa-motion-ready' );
		initReveal();
		initReadingProgress();
		initToTop();
		initHeaderShadow();
	} );
}() );

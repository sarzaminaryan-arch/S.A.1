( function () {
	'use strict';

	function initShare() {
		var dialog = document.getElementById( 'sa-share-dialog' );
		var trigger = document.querySelector( '[data-sa-share-open]' );
		if ( ! dialog || ! trigger ) {
			return;
		}

		var panel = dialog.querySelector( '.sa-share-modal__panel' );
		var nativeBtn = dialog.querySelector( '[data-sa-share-native]' );
		var copyBtn = dialog.querySelector( '[data-sa-share-copy]' );
		var copyInput = document.getElementById( 'sa-share-copy-input' );
		var statusEl = dialog.querySelector( '[data-sa-share-status]' );
		var closeEls = dialog.querySelectorAll( '[data-sa-share-close]' );
		var timer = null;

		function setStatus( msg ) {
			if ( ! statusEl ) {
				return;
			}
			statusEl.textContent = msg;
			if ( timer ) {
				window.clearTimeout( timer );
			}
			if ( msg ) {
				timer = window.setTimeout( function () {
					statusEl.textContent = '';
				}, 3200 );
			}
		}

		function currentPayload() {
			return {
				url: trigger.getAttribute( 'data-share-url' ) || window.location.href,
				title: trigger.getAttribute( 'data-share-title' ) || document.title,
				text: trigger.getAttribute( 'data-share-text' ) || document.title
			};
		}

		if ( nativeBtn && typeof navigator !== 'undefined' && typeof navigator.share === 'function' ) {
			nativeBtn.hidden = false;
			nativeBtn.addEventListener( 'click', function () {
				var p = currentPayload();
				navigator.share( { title: p.title, text: p.text, url: p.url } ).then( function () {
					closeDialog();
				} ).catch( function () {
					// User cancelled native share sheet; keep modal open.
				} );
			} );
		}

		function openDialog() {
			dialog.hidden = false;
			trigger.setAttribute( 'aria-expanded', 'true' );
			document.documentElement.style.overflow = 'hidden';
			if ( panel && typeof panel.focus === 'function' ) {
				panel.focus();
			}
		}

		function closeDialog() {
			if ( dialog.hidden ) {
				return;
			}
			dialog.hidden = true;
			trigger.setAttribute( 'aria-expanded', 'false' );
			document.documentElement.style.overflow = '';
			setStatus( '' );
			if ( typeof trigger.focus === 'function' ) {
				trigger.focus();
			}
		}

		trigger.addEventListener( 'click', openDialog );
		closeEls.forEach( function ( el ) {
			el.addEventListener( 'click', closeDialog );
		} );

		document.addEventListener( 'keydown', function ( ev ) {
			if ( 'Escape' === ev.key && ! dialog.hidden ) {
				closeDialog();
			}
		} );

		if ( copyBtn ) {
			copyBtn.addEventListener( 'click', function () {
				var p = currentPayload();
				var textToCopy = p.url;
				if ( navigator.clipboard && typeof navigator.clipboard.writeText === 'function' ) {
					navigator.clipboard.writeText( textToCopy ).then( function () {
						setStatus( 'پیوند با موفقیت کپی شد.' );
					} ).catch( function () {
						fallbackCopy();
					} );
				} else {
					fallbackCopy();
				}
			} );
		}

		function fallbackCopy() {
			if ( ! copyInput ) {
				return;
			}
			copyInput.focus();
			copyInput.select();
			try {
				document.execCommand( 'copy' );
				setStatus( 'پیوند با موفقیت کپی شد.' );
			} catch ( err ) {
				setStatus( 'لطفاً نشانی بالا را به‌صورت دستی کپی کنید.' );
			}
		}
	}

	if ( 'loading' === document.readyState ) {
		document.addEventListener( 'DOMContentLoaded', initShare );
	} else {
		initShare();
	}
} )();

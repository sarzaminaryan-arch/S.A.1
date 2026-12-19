/* Front page 2.49.0 — count-up stats (easeOutCubic, Persian digits) + mobile menu toggle. No jQuery. */
(function () {
	'use strict';
	var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
	var FA = '۰۱۲۳۴۵۶۷۸۹';
	function fa(n) {
		return String(n).replace(/\d/g, function (d) { return FA[d]; }).replace(/\B(?=(\d{3})+(?!\d))/g, '');
	}
	function format(n) {
		var s = Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '٬');
		return s.replace(/\d/g, function (d) { return FA[d]; });
	}

	/* count-up */
	var nodes = document.querySelectorAll('.sa-fp .sa-fp-stat__n[data-n]');
	if (nodes.length && !reduce && 'IntersectionObserver' in window) {
		var run = function (el) {
			var target = parseInt(el.getAttribute('data-n'), 10) || 0;
			var start = null, dur = 1400;
			function step(ts) {
				if (start === null) { start = ts; }
				var p = Math.min(1, (ts - start) / dur);
				var e = 1 - Math.pow(1 - p, 3);
				el.textContent = format(target * e);
				if (p < 1) { requestAnimationFrame(step); }
			}
			requestAnimationFrame(step);
		};
		var io = new IntersectionObserver(function (entries) {
			entries.forEach(function (en) {
				if (en.isIntersecting) { run(en.target); io.unobserve(en.target); }
			});
		}, { threshold: 0.4 });
		nodes.forEach(function (el) { el.textContent = fa(0); io.observe(el); });
	}

	/* mobile menu */
	var btn = document.querySelector('[data-sa-home-menu]');
	var nav = btn && document.getElementById(btn.getAttribute('aria-controls'));
	if (btn && nav) {
		btn.addEventListener('click', function () {
			var open = nav.classList.toggle('is-open');
			btn.setAttribute('aria-expanded', open ? 'true' : 'false');
		});
		/* کلیک بیرون ستونِ باز، منو را می‌بندد (دکمهٔ همبرگری و خود ستون استثنا هستند). */
		document.addEventListener('click', function (e) {
			if (!nav.classList.contains('is-open')) { return; }
			if (nav.contains(e.target) || btn.contains(e.target)) { return; }
			nav.classList.remove('is-open');
			btn.setAttribute('aria-expanded', 'false');
		});
		document.addEventListener('keydown', function (e) {
			if (e.key === 'Escape' && nav.classList.contains('is-open')) {
				nav.classList.remove('is-open');
				btn.setAttribute('aria-expanded', 'false');
				btn.focus();
			}
		});
	}
})();

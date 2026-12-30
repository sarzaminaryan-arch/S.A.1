/* sa-main.js — Sarzamin Aryan child theme (v2.56.0). بدون وابستگی.
 * ۱) دکمهٔ توقف نوار متحرک استان‌ها
 * ۲) انتخاب استان در موبایل (ترین‌ها) هم‌گام با چیپ‌ها
 * ۳) «نمایش بیشتر» در ترین‌ها: ۲۰ کارت اول
 */
(function () {
	'use strict';

	/* ۱) توقف/ادامهٔ نوار استان‌ها */
	document.querySelectorAll('.province-ticker').forEach(function (ticker) {
		var btn = ticker.querySelector('.sa-ticker-pause');
		if (!btn) { return; }
		btn.addEventListener('click', function () {
			var paused = ticker.classList.toggle('is-paused');
			btn.setAttribute('aria-pressed', paused ? 'true' : 'false');
			btn.textContent = paused ? '▶' : '⏸';
			btn.setAttribute('aria-label', paused ? 'ادامهٔ نوار استان‌ها' : 'توقف نوار استان‌ها');
		});
	});

	/* ۲) فهرست کشویی استان‌ها در موبایل */
	var select = document.querySelector('.sa-tarin-prov-select');
	if (select) {
		select.addEventListener('change', function () {
			var val = select.value;
			var chip = document.querySelector('.sa-tarin-chip--prov[data-prov="' + (window.CSS && CSS.escape ? CSS.escape(val) : val) + '"]');
			if (val === '__all__') {
				var reset = document.getElementById('sa-tarin-reset-inline');
				if (reset && !reset.hidden) { reset.click(); }
				return;
			}
			if (chip) { chip.click(); }
		});
	}

	/* ۳) ۲۰ کارت اول و دکمهٔ «نمایش بیشتر» */
	var list = document.getElementById('sa-tarin-list');
	if (list) {
		var PAGE = 20;
		var shown = PAGE;
		var more = document.createElement('button');
		more.type = 'button';
		more.className = 'sa-tarin-more';
		more.textContent = 'نمایش بیشتر';
		more.hidden = true;

		function apply() {
			var cards = Array.prototype.filter.call(list.querySelectorAll('.sa-tarin-card'), function (c) {
				return !c.hidden && c.offsetParent !== null;
			});
			cards.forEach(function (c, i) { c.hidden = i >= shown; });
			list.querySelectorAll('.sa-tarin-county').forEach(function (box) {
				var any = Array.prototype.some.call(box.querySelectorAll('.sa-tarin-card'), function (c) { return !c.hidden; });
				box.hidden = !any;
			});
			list.querySelectorAll('.sa-tarin-prov').forEach(function (sec) {
				var any = Array.prototype.some.call(sec.querySelectorAll('.sa-tarin-card'), function (c) { return !c.hidden; });
				sec.hidden = !any;
			});
			more.hidden = cards.length <= shown;
		}

		/* ابتدا هیچ کارتی پنهان نیست؛ بعد از فیلترها دوباره اعمال می‌شود. */
		var raf = 0;
		function schedule() {
			window.cancelAnimationFrame(raf);
			raf = window.requestAnimationFrame(apply);
		}
		more.addEventListener('click', function () { shown += PAGE; apply(); });
		list.parentNode.insertBefore(more, list.nextSibling);
		var search = document.getElementById('sa-tarin-search');
		if (search) { search.addEventListener('input', function () { shown = PAGE; setTimeout(schedule, 50); }); }
		list.addEventListener('click', function (e) {
			if (e.target.closest('.sa-tarin-chip, .sa-tarin-reset-btn')) { shown = PAGE; setTimeout(schedule, 50); }
		});
		window.addEventListener('load', schedule);
		schedule();
	}
})();

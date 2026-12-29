/*!
 * sa-table-fit.js — قانون نهایی جدول‌ها (v2.55.31، درس: docs/TABLES-STANDARD.md)
 *
 * هیچ کلمه/عدد/جمله‌ای در خانه‌ها نشکند، هیچ جدول اسکرول افقی نگیرد و در موبایل
 * عین دسکتاپ دیده شود (فقط کوچک‌تر): این اسکریپت عرض طبیعی هر ستون را در فونت
 * پایه اندازه می‌گیرد، عرض ستون‌ها را با <colgroup> درصدی تثبیت می‌کند و اگر
 * جدول در قاب جا نشد، فونت خانه‌ها (و در صورت نیاز سرستون‌ها) را خودکار کوچک
 * می‌کند تا کامل‌ترین کلمه هم در ستونش جا بگیرد — شکستن کلمه آخرین راه‌حل است
 * (کلاس sa-tablefit-overflow) و فقط وقتی رخ می‌دهد که حتی کف فونت هم کافی نباشد.
 */
(function () {
	'use strict';

	var FLOOR = 8; /* px — کف مطلق اندازهٔ فونت */
	var doc = document;

	function px(n) { return Math.round(n * 10) / 10; }

	function fitTable(table) {
		var allCells = table.querySelectorAll('th, td');
		if (!allCells.length) { return; }

		var container = table.parentElement;
		if (!container) { return; }
		var containerW = container.clientWidth;
		if (!containerW) { return; } /* پنهان است؛ در resize دوباره تلاش می‌شود */

		var rows = table.rows;
		var colCount = 0, simple = false, r, c, cell;
		for (r = 0; r < rows.length; r++) {
			if (rows[r].cells.length > colCount) { colCount = rows[r].cells.length; }
			for (c = 0; c < rows[r].cells.length; c++) {
				cell = rows[r].cells[c];
				if (cell.colSpan !== 1 || cell.rowSpan !== 1) { simple = true; }
			}
		}
		if (!colCount) { return; }

		/* پاک‌کردن فیت قبلی */
		table.classList.remove('sa-tablefit-overflow');
		Array.prototype.forEach.call(allCells, function (cl) {
			cl.style.removeProperty('font-size');
			cl.style.removeProperty('white-space');
		});
		var prev = table.querySelector('colgroup[data-sa-fit]');
		if (prev) { prev.remove(); }
		table.style.removeProperty('table-layout');
		table.style.removeProperty('width');

		var baseFont = parseFloat(getComputedStyle(table).fontSize) || 14;

		/* گذر اندازه‌گیری: فونت پایه + nowrap + چیدمان خودکار */
		table.style.setProperty('table-layout', 'auto', 'important');
		table.style.setProperty('width', 'auto', 'important');
		Array.prototype.forEach.call(allCells, function (cl) {
			cl.style.setProperty('font-size', baseFont + 'px', 'important');
			cl.style.setProperty('white-space', 'nowrap', 'important');
		});

		var colNatural = [];
		var i, j;
		for (i = 0; i < colCount; i++) { colNatural[i] = 0; }
		for (r = 0; r < rows.length; r++) {
			for (c = 0; c < rows[r].cells.length; c++) {
				cell = rows[r].cells[c];
				var w = cell.getBoundingClientRect().width;
				if (w > colNatural[c]) { colNatural[c] = w; }
			}
		}
		var total = 0;
		for (i = 0; i < colCount; i++) { total += colNatural[i]; }
		if (!total) { return; }

		/* برگرداندن شکست خط عادی؛ از اینجا به بعد CSS قانون حاکم است */
		Array.prototype.forEach.call(allCells, function (cl) {
			cl.style.removeProperty('white-space');
		});

		var scale = containerW / total;
		var font = scale >= 1 ? baseFont : Math.max(FLOOR, baseFont * scale);

		/* تثبیت عرض ستون‌ها با سهم طبیعی (در حالت ساده: بدون colgroup) */
		table.style.setProperty('table-layout', 'fixed', 'important');
		table.style.setProperty('width', '100%', 'important');
		if (!simple) {
			/* سقفِ میانه‌محور (v2.55.40): ستونِ متنِ بلند (مثل فهرست استان‌ها در یک
			   خانه) با پهنای تک‌خطی‌اش نباید عرض ستون‌های عددی کوتاه را ببلعد و
			   آن‌ها را به شکستن عدد وادار کند؛ سهم هر ستون حداکثر ۳× میانهٔ
			   پهنای طبیعی ستون‌هاست و فضای آزاد بین همه تقسیم می‌شود. در جدول‌های
			   یکنواخت (همهٔ ستون‌ها نزدیک هم) این سقف اصلاً عمل نمی‌کند. */
			var sortedNat = colNatural.slice().sort(function (a, b) { return a - b; });
			var midI = Math.floor(sortedNat.length / 2);
			var medianNat = sortedNat.length % 2 ? sortedNat[midI] : (sortedNat[midI - 1] + sortedNat[midI]) / 2;
			var capNat = medianNat * 3;
			var effNat = [], effTotal = 0;
			for (i = 0; i < colCount; i++) {
				effNat[i] = Math.min(colNatural[i], capNat);
				effTotal += effNat[i];
			}
			var group = doc.createElement('colgroup');
			group.setAttribute('data-sa-fit', '1');
			for (i = 0; i < colCount; i++) {
				var col = doc.createElement('col');
				col.style.width = px(effNat[i] / effTotal * 100) + '%';
				group.appendChild(col);
			}
			table.insertBefore(group, table.firstChild);
		}

		/* فونت یکدست جدول */
		Array.prototype.forEach.call(allCells, function (cl) {
			cl.style.setProperty('font-size', px(font) + 'px', 'important');
		});

		/* قانون سرستون: ستونِ عددیِ کوتاه ⇒ سرستون بلندتر از حدود هفت نویسه
		   نمی‌ماند؛ اگر لازم شد کوچک می‌شود و می‌تواند دوخطه شود. */
		var headCells = [];
		var thead = table.tHead;
		if (thead && thead.rows.length) {
			headCells = Array.prototype.slice.call(thead.rows[0].cells);
		}
		var bodyRows = table.tBodies.length ? table.tBodies[0].rows : rows;
		for (i = 0; i < headCells.length && i < colCount; i++) {
			var head = headCells[i];
			var headText = (head.textContent || '').trim();
			if (!headText) { continue; }
			var allShort = true, hasBody = false;
			for (j = 0; j < bodyRows.length; j++) {
				var bc = bodyRows[j].cells[i];
				if (!bc) { continue; }
				hasBody = true;
				if ((bc.textContent || '').trim().length > 5) { allShort = false; break; }
			}
			if (hasBody && allShort && headText.length > 7) {
				var hf = font;
				head.style.setProperty('white-space', 'nowrap', 'important');
				while (hf > FLOOR && head.scrollWidth > head.clientWidth + 1) {
					hf = Math.max(FLOOR, hf * 0.9);
					head.style.setProperty('font-size', px(hf) + 'px', 'important');
				}
				head.style.removeProperty('white-space');
			}
		}

		/* راستی‌آزمایی: هیچ کلمه‌ای نباید از ستونش بیرون بزند؛ اگر زد، فونت همان
		   ستون (یا فقط سرستون) یک پله کوچک‌تر — تا کف مجاز. */
		var stillOverflow = false;
		for (var pass = 0; pass < 4; pass++) {
			var changed = false;
			for (r = 0; r < rows.length; r++) {
				for (c = 0; c < rows[r].cells.length; c++) {
					cell = rows[r].cells[c];
					if (cell.scrollWidth > cell.clientWidth + 1) {
						var isHeadCell = !!thead && thead.contains(cell);
						var cur = parseFloat(cell.style.fontSize) || font;
						if (cur > FLOOR) {
							var next = Math.max(FLOOR, cur * 0.9);
							cell.style.setProperty('font-size', px(next) + 'px', 'important');
							changed = true;
						} else {
							stillOverflow = true;
						}
						/* سرریز ستون بدنه، سرستون همان ستون را هم سمت پایین می‌کشد */
						if (!isHeadCell && headCells[c]) {
							var hcur = parseFloat(headCells[c].style.fontSize) || font;
							if (hcur > FLOOR) {
								headCells[c].style.setProperty('font-size', px(Math.max(FLOOR, hcur * 0.9)) + 'px', 'important');
								changed = true;
							}
						}
					}
				}
			}
			if (!changed) { break; }
		}

		/* آخرین راه‌حلِ شکستن کلمه فقط وقتی کف فونت هم جا نمی‌دهد */
		if (stillOverflow) { table.classList.add('sa-tablefit-overflow'); }
	}

	function fitAll() {
		var tables = doc.querySelectorAll('.entry-content table, .sa-2026-prose table');
		Array.prototype.forEach.call(tables, fitTable);
	}

	var resizeTimer = null;
	function schedule() {
		if (resizeTimer) { clearTimeout(resizeTimer); }
		resizeTimer = setTimeout(fitAll, 150);
	}

	if (doc.readyState === 'loading') {
		doc.addEventListener('DOMContentLoaded', fitAll);
	} else {
		fitAll();
	}
	if (doc.fonts && doc.fonts.ready) { doc.fonts.ready.then(fitAll); }
	window.addEventListener('load', fitAll);
	window.addEventListener('resize', schedule);
	window.addEventListener('orientationchange', schedule);
})();

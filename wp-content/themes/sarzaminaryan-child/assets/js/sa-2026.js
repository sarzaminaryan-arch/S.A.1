/**
 * Sarzamin Aryan — 2026 design refresh interactions.
 *
 * Vanilla JS, no dependencies. Covers:
 *   • mobile navigation toggle
 *   • header search button (top-left corner) with its drop-down bar
 *   • "ثبت تجربه" dialog (header CTA, page CTAs, footer)
 *   • instant search of the home hero (provinces / counties / attractions)
 *   • county search + empty state on province pages
 *   • attraction category tabs on county pages
 *   • scroll-spy for the sticky jump bars
 *   • "ذخیره در برنامه سفر" bookmark on attraction pages
 */
(function () {
	'use strict';

	document.addEventListener('DOMContentLoaded', function () {
		initNav();
		initAccordions();
		initHeaderSearch();
		initExperienceModal();
		initHomeSearch();
		initCountySearch();
		initHubDirectory();
		initAttractionTabs();
		initAutoSubmit();
		initScrollSpy();
		initBookmark();
	});

	function $(selector, scope) {
		return (scope || document).querySelector(selector);
	}

	function $$(selector, scope) {
		return Array.prototype.slice.call((scope || document).querySelectorAll(selector));
	}

	/** Persian search normalisation (ی/ك/‌) so "كرمان" finds "کرمان". */
	function normalize(value) {
		return (value || '')
			.replace(/[\u064A\u0649]/g, 'ی')
			.replace(/\u0643/g, 'ک')
			.replace(/[\u200C\u200F\u200E]/g, ' ')
			.replace(/\s+/g, ' ')
			.trim()
			.toLowerCase();
	}

	/* ------------------------------------------------------------------ */
	/* Mobile frosted-glass navigation (v2.46.0)                           */
	/* ------------------------------------------------------------------ */
	function initNav() {
		var toggle = $('[data-sa-toggle-nav]');
		var panel = $('#sa-mobile-nav');
		if (!toggle || !panel) {
			return;
		}

		var closeTimer = null;

		function setOpen(open) {
			if (closeTimer) {
				window.clearTimeout(closeTimer);
				closeTimer = null;
			}
			toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
			toggle.classList.toggle('is-open', open);
			panel.setAttribute('aria-hidden', open ? 'false' : 'true');

			if (open) {
				panel.hidden = false;
				panel.classList.remove('hidden');
				document.documentElement.classList.add('sa-mobile-nav-open');
				window.requestAnimationFrame(function () {
					panel.classList.add('is-open');
				});
			} else {
				panel.classList.remove('is-open');
				document.documentElement.classList.remove('sa-mobile-nav-open');
				closeTimer = window.setTimeout(function () {
					if (!panel.classList.contains('is-open')) {
						panel.hidden = true;
					}
				}, 240);
			}
		}

		toggle.addEventListener('click', function () {
			setOpen(toggle.getAttribute('aria-expanded') !== 'true');
		});

		$$('[data-sa-close-nav]', panel).forEach(function (closer) {
			closer.addEventListener('click', function () {
				setOpen(false);
				toggle.focus();
			});
		});

		$$('a[href], [data-sa-open-experience]', panel).forEach(function (item) {
			item.addEventListener('click', function () {
				setOpen(false);
			});
		});

		document.addEventListener('keydown', function (event) {
			if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
				setOpen(false);
				toggle.focus();
			}
		});

		window.addEventListener('resize', function () {
			if (window.innerWidth >= 1024 && toggle.getAttribute('aria-expanded') === 'true') {
				setOpen(false);
			}
		});
	}

	/* ------------------------------------------------------------------ */
	/* Nav accordions (v2.54.0 — rankings only)                            */
	/* Closed by default; a tap/click opens the panel. Single-open:        */
	/* opening one accordion closes the others.                            */
	/* ------------------------------------------------------------------ */
	function initAccordions() {
		var buttons = $$('[data-sa-accordion]');
		if (!buttons.length) {
			return;
		}

		function setAccordion(button, open) {
			var panelId = button.getAttribute('aria-controls');
			var panel = panelId ? document.getElementById(panelId) : null;
			if (!panel) {
				return;
			}
			button.setAttribute('aria-expanded', open ? 'true' : 'false');
			panel.hidden = !open;
			button.classList.toggle('is-open', open);
		}

		buttons.forEach(function (button) {
			button.addEventListener('click', function () {
				var willOpen = button.getAttribute('aria-expanded') !== 'true';
				buttons.forEach(function (other) {
					if (other !== button) {
						setAccordion(other, false);
					}
				});
				setAccordion(button, willOpen);
			});

			var panelId = button.getAttribute('aria-controls');
			var panel = panelId ? document.getElementById(panelId) : null;
			if (panel) {
				$$('a[href]', panel).forEach(function (link) {
					link.addEventListener('click', function () {
						setAccordion(button, false);
					});
				});
			}
		});

		document.addEventListener('keydown', function (event) {
			if (event.key === 'Escape') {
				buttons.forEach(function (button) {
					setAccordion(button, false);
				});
			}
		});
	}

	/* ------------------------------------------------------------------ */
	/* Header search (top-left corner)                                     */
	/* ------------------------------------------------------------------ */
	function initHeaderSearch() {
		var toggle = $('[data-sa-hsearch-toggle]');
		var panel = $('[data-sa-hsearch-panel]');
		if (!toggle || !panel) {
			return;
		}

		var input = $('[data-sa-hsearch-input]', panel);

		function setOpen(open) {
			panel.classList.toggle('hidden', !open);
			toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
			if (open && input) {
				input.focus();
				input.select();
			}
		}

		toggle.addEventListener('click', function () {
			setOpen(panel.classList.contains('hidden'));
		});

		document.addEventListener('keydown', function (event) {
			if (event.key === 'Escape' && !panel.classList.contains('hidden')) {
				setOpen(false);
				toggle.focus();
				return;
			}
			// «/» opens the field, the way every editorial site does it.
			if (event.key !== '/' || event.ctrlKey || event.metaKey || event.altKey) {
				return;
			}
			var active = document.activeElement;
			var tag = active && active.tagName ? active.tagName.toLowerCase() : '';
			if (tag === 'input' || tag === 'textarea' || tag === 'select' || (active && active.isContentEditable)) {
				return;
			}
			event.preventDefault();
			setOpen(true);
		});
	}

	/* ------------------------------------------------------------------ */
	/* Experience dialog + crawl-free /city-contrib/ navigation (v2.40.0)  */
	/* ------------------------------------------------------------------ */
	function initExperienceModal() {
		// Navigate to /city-contrib/ via button without emitting crawlable <a href="...?city=..."> links.
		$$('[data-sa-contrib-go]').forEach(function (button) {
			button.addEventListener('click', function (event) {
				event.preventDefault();
				var targetUrl = button.getAttribute('data-sa-contrib-go');
				var placeName = button.getAttribute('data-sa-contrib-place') || '';
				try {
					if (placeName) {
						window.sessionStorage.setItem('sa_exp_place', placeName);
					} else {
						window.sessionStorage.removeItem('sa_exp_place');
					}
				} catch (err) {
					// Private mode / storage disabled.
				}
				if (targetUrl) {
					window.location.assign(targetUrl);
				}
			});
		});

		// Pre-fill the place field on /city-contrib/ from sessionStorage (zero ?city= URLs).
		var placeInput = $('#sa_exp_place');
		if (placeInput && !placeInput.value) {
			try {
				var savedPlace = window.sessionStorage.getItem('sa_exp_place');
				if (savedPlace) {
					placeInput.value = savedPlace;
					window.sessionStorage.removeItem('sa_exp_place');
				}
			} catch (err) {
				// Ignore storage restrictions.
			}
		}

		var modal = $('[data-sa-experience-modal]');
		if (!modal) {
			return;
		}

		function open(event) {
			if (event) {
				event.preventDefault();
			}
			modal.classList.remove('hidden');
			modal.classList.add('flex');
			document.documentElement.style.overflow = 'hidden';
			var focusable = $('[data-sa-close-experience]', modal);
			if (focusable) {
				focusable.focus();
			}
		}

		function close() {
			modal.classList.add('hidden');
			modal.classList.remove('flex');
			document.documentElement.style.overflow = '';
		}

		$$('[data-sa-open-experience]').forEach(function (trigger) {
			trigger.addEventListener('click', open);
		});
		$$('[data-sa-close-experience]', modal).forEach(function (button) {
			button.addEventListener('click', close);
		});
		modal.addEventListener('click', function (event) {
			if (event.target === modal) {
				close();
			}
		});
		document.addEventListener('keydown', function (event) {
			if (event.key === 'Escape' && !modal.classList.contains('hidden')) {
				close();
			}
		});
	}

	/* ------------------------------------------------------------------ */
	/* Home instant search (v2.32.0: dropdown under the hero field)         */
	/* ------------------------------------------------------------------ */
	/*
	 * Malek 2026-11-30: «فیلتر سریع» and the always-open suggestion panel below
	 * the hero search box were deleted. The index now feeds a compact dropdown
	 * that only appears while the field is focused or has text, so the top of
	 * the page ends right under the search field. Same index, same links, same
	 * keyboard behaviour (Esc closes, ↓/↑ move, Enter follows the highlight).
	 */
	function initHomeSearch() {
		var form = $('[data-sa-search-form]');
		var input = $('[data-sa-search-input]');
		var indexNode = $('#sa-search-index');
		if (!form || !input || !indexNode) {
			return;
		}

		var index;
		try {
			index = JSON.parse(indexNode.textContent || '[]');
		} catch (error) {
			index = [];
		}

		var MAX = 6;
		var list = document.createElement('div');
		list.className = 'sa-hsearch';
		list.setAttribute('role', 'listbox');
		list.id = 'sa-hsearch-list';
		list.hidden = true;
		form.appendChild(list);
		input.setAttribute('autocomplete', 'off');
		input.setAttribute('role', 'combobox');
		input.setAttribute('aria-autocomplete', 'list');
		input.setAttribute('aria-controls', 'sa-hsearch-list');
		input.setAttribute('aria-expanded', 'false');

		var rows = [];
		var active = -1;

		function matches() {
			var query = normalize(input.value);
			return index
				.filter(function (item) {
					return query === '' || normalize(item.title).indexOf(query) !== -1;
				})
				.slice(0, MAX);
		}

		function setActive(next) {
			if (rows.length === 0) {
				return;
			}
			active = (next + rows.length) % rows.length;
			rows.forEach(function (row, position) {
				var isActive = position === active;
				row.classList.toggle('is-active', isActive);
				row.setAttribute('aria-selected', isActive ? 'true' : 'false');
			});
		}

		function close() {
			list.hidden = true;
			input.setAttribute('aria-expanded', 'false');
			input.removeAttribute('aria-activedescendant');
			active = -1;
		}

		function render() {
			/* DOM is built with createElement + textContent: no user string is ever
			   parsed as HTML. */
			list.textContent = '';
			rows = [];
			active = -1;

			var found = matches();
			if (!found.length) {
				var empty = document.createElement('p');
				empty.className = 'sa-hsearch__empty';
				empty.textContent = 'نتیجه‌ای پیدا نشد؛ عبارت دیگری را امتحان کنید.';
				list.appendChild(empty);
				list.hidden = false;
				input.setAttribute('aria-expanded', 'true');
				return;
			}

			found.forEach(function (item, position) {
				var row = document.createElement('a');
				row.href = item.url;
				row.className = 'sa-hsearch__row';
				row.id = 'sa-hsearch-row-' + position;
				row.setAttribute('role', 'option');
				row.setAttribute('aria-selected', 'false');
				var title = document.createElement('span');
				title.className = 'sa-hsearch__title';
				title.textContent = item.title;
				row.appendChild(title);
				list.appendChild(row);
				rows.push(row);
			});

			list.hidden = false;
			input.setAttribute('aria-expanded', 'true');
		}

		input.addEventListener('focus', render);
		input.addEventListener('input', render);

		input.addEventListener('keydown', function (event) {
			if (event.key === 'Escape') {
				close();
				return;
			}
			if (event.key === 'Enter' && active >= 0 && rows[active]) {
				event.preventDefault();
				window.location.href = rows[active].href;
				return;
			}
			if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
				if (list.hidden) {
					render();
				}
				event.preventDefault();
				setActive(active + (event.key === 'ArrowDown' ? 1 : -1));
				if (rows[active]) {
					input.setAttribute('aria-activedescendant', rows[active].id);
				}
			}
		});

		list.addEventListener('mousedown', function (event) {
			/* Keep the field focused while a row is being clicked. */
			if (event.target.closest('a')) {
				event.preventDefault();
				window.location.href = event.target.closest('a').href;
			}
		});

		document.addEventListener('click', function (event) {
			if (!form.contains(event.target)) {
				close();
			}
		});

		input.addEventListener('blur', function () {
			/* Let a click on a row land before the dropdown disappears. */
			window.setTimeout(function () {
				if (!form.contains(document.activeElement)) {
					close();
				}
			}, 120);
		});
	}

	/* ------------------------------------------------------------------ */
	/* Province page: filter the county grid                               */
	/* ------------------------------------------------------------------ */
	function initCountySearch() {
		var input = $('[data-sa-county-search]');
		var grid = $('#counties-grid');
		var empty = $('#empty-state');
		var visible = $('#visible-count');
		if (!input || !grid) {
			return;
		}

		var cards = $$('[data-sa-county-card]', grid);

		function filter() {
			var query = normalize(input.value);
			var shown = 0;
			cards.forEach(function (card) {
				var haystack = normalize(card.getAttribute('data-sa-county-name') + ' ' + card.textContent);
				var match = query === '' || haystack.indexOf(query) !== -1;
				card.classList.toggle('hidden', !match);
				if (match) {
					shown++;
				}
			});
			if (empty) {
				empty.classList.toggle('hidden', shown !== 0);
			}
			if (visible) {
				visible.textContent = shown.toLocaleString('fa-IR');
			}
		}

		input.addEventListener('input', filter);

		$$('[data-sa-reset-counties]').forEach(function (button) {
			button.addEventListener('click', function () {
				input.value = '';
				filter();
				input.focus();
			});
		});
	}

	/* ------------------------------------------------------------------ */
	/* Province & County 2026 hubs: instant search + region/province tabs  */
	/* ------------------------------------------------------------------ */
	function initHubDirectory() {
		$$('[data-sa-hub-root]').forEach(function (root) {
			var input = $('[data-sa-hub-search]', root);
			var select = $('[data-sa-hub-province]', root);
			var pills = $$('[data-sa-hub-region]', root);
			var items = $$('[data-sa-hub-item]', root);
			var groups = $$('[data-sa-hub-group]', root);
			var empty = $('[data-sa-hub-empty]', root);
			var countNode = $('[data-sa-hub-count]', root);
			if (!items.length) {
				return;
			}

			var activeRegion = 'all';

			function applyFilter() {
				var query = input ? normalize(input.value) : '';
				var activeProv = select ? (select.value || '') : '';
				var shown = 0;

				items.forEach(function (item) {
					var text = normalize((item.getAttribute('data-sa-hub-keywords') || '') + ' ' + item.textContent);
					var region = item.getAttribute('data-sa-item-region') || '';
					var prov = item.getAttribute('data-sa-item-province') || '';

					var matchQuery = query === '' || text.indexOf(query) !== -1;
					// v2.55.6: region tokens are space-separated (a sports
					// province can carry several league tokens at once);
					// single-token values still match exactly as before.
					var matchRegion = activeRegion === 'all' || (' ' + region + ' ').indexOf(' ' + activeRegion + ' ') !== -1;
					var matchProv = activeProv === '' || prov === activeProv;
					var visible = matchQuery && matchRegion && matchProv;

					item.classList.toggle('hidden', !visible);
					if (visible) {
						shown++;
					}
				});

				groups.forEach(function (group) {
					var visibleInGroup = $$('[data-sa-hub-item]:not(.hidden)', group).length;
					group.classList.toggle('hidden', visibleInGroup === 0);
					var gCount = $('[data-sa-group-count]', group);
					if (gCount) {
						gCount.textContent = visibleInGroup.toLocaleString('fa-IR');
					}
				});

				if (empty) {
					empty.classList.toggle('hidden', shown !== 0);
				}
				if (countNode) {
					countNode.textContent = shown.toLocaleString('fa-IR');
				}
			}

			if (input) {
				input.addEventListener('input', applyFilter);
			}
			if (select) {
				select.addEventListener('change', applyFilter);
			}
			pills.forEach(function (pill) {
				pill.addEventListener('click', function () {
					activeRegion = pill.getAttribute('data-sa-hub-region') || 'all';
					pills.forEach(function (other) {
						var on = other === pill;
						other.classList.toggle('is-active', on);
						other.setAttribute('aria-pressed', on ? 'true' : 'false');
					});
					applyFilter();
				});
			});
			$$('[data-sa-hub-reset]', root).forEach(function (btn) {
				btn.addEventListener('click', function () {
					if (input) {
						input.value = '';
					}
					if (select) {
						select.value = '';
					}
					activeRegion = 'all';
					pills.forEach(function (other) {
						var on = (other.getAttribute('data-sa-hub-region') || 'all') === 'all';
						other.classList.toggle('is-active', on);
						other.setAttribute('aria-pressed', on ? 'true' : 'false');
					});
					applyFilter();
					if (input) {
						input.focus();
					}
				});
			});
		});
	}

	/* ------------------------------------------------------------------ */
	/* County page: attraction category tabs                               */
	/* ------------------------------------------------------------------ */
	function initAttractionTabs() {
		var tabs = $$('[data-sa-attr-filter]');
		var cards = $$('[data-sa-attr-card]');
		if (!tabs.length || !cards.length) {
			return;
		}

		tabs.forEach(function (tab) {
			tab.addEventListener('click', function () {
				var category = tab.getAttribute('data-sa-attr-filter');
				tabs.forEach(function (other) {
					other.classList.remove('is-active', 'bg-petrol', 'text-white', 'font-bold');
					other.classList.add('bg-surface', 'text-slate-700', 'font-semibold', 'border', 'border-line');
				});
				tab.classList.add('is-active', 'bg-petrol', 'text-white', 'font-bold');
				tab.classList.remove('bg-surface', 'text-slate-700', 'font-semibold', 'border', 'border-line');

				cards.forEach(function (card) {
					var cardCategory = card.getAttribute('data-sa-attr-card');
					card.classList.toggle('hidden', category !== 'all' && cardCategory !== category);
				});
			});
		});
	}

	/* ------------------------------------------------------------------ */
	/* Filter selects that submit their GET form on change                 */
	/* ------------------------------------------------------------------ */
	function initAutoSubmit() {
		$$('[data-sa-auto-submit]').forEach(function (field) {
			field.addEventListener('change', function () {
				var form = field.form;
				if (!form) {
					return;
				}
				// Keep the free-text query when a select changes.
				if (typeof form.requestSubmit === 'function') {
					form.requestSubmit();
				} else {
					form.submit();
				}
			});
		});
	}

	/* ------------------------------------------------------------------ */
	/* Sticky jump bar scroll-spy                                          */
	/* ------------------------------------------------------------------ */
	function initScrollSpy() {
		var links = $$('.jump-link');
		if (!links.length || !('IntersectionObserver' in window)) {
			return;
		}

		var map = {};
		var sections = [];
		links.forEach(function (link) {
			var id = (link.getAttribute('href') || '').replace('#', '');
			var section = id ? document.getElementById(id) : null;
			if (section) {
				map[id] = link;
				sections.push(section);
			}
		});
		if (!sections.length) {
			return;
		}

		var observer = new IntersectionObserver(
			function (entries) {
				entries.forEach(function (entry) {
					if (!entry.isIntersecting) {
						return;
					}
					links.forEach(function (link) {
						link.classList.remove('is-active', 'bg-petrol', 'bg-brand-forest', 'text-white');
						link.classList.add('bg-surface', 'text-slate-700');
					});
					var active = map[entry.target.id];
					if (active) {
						active.classList.add('is-active', 'text-white');
						active.classList.remove('bg-surface', 'text-slate-700');
					}
				});
			},
			{ rootMargin: '-140px 0px -60% 0px', threshold: 0 }
		);

		sections.forEach(function (section) {
			observer.observe(section);
		});
	}

	/* ------------------------------------------------------------------ */
	/* Attraction bookmark (localStorage, no server round-trip)            */
	/* ------------------------------------------------------------------ */
	function initBookmark() {
		var button = $('[data-sa-bookmark]');
		if (!button || !window.localStorage) {
			return;
		}

		var key = 'sa-trip-plan';
		var id = window.location.pathname;
		var label = $('[data-sa-bookmark-label]', button);

		function read() {
			try {
				return JSON.parse(window.localStorage.getItem(key) || '[]');
			} catch (error) {
				return [];
			}
		}

		function paint(saved) {
			button.setAttribute('aria-pressed', saved ? 'true' : 'false');
			button.classList.toggle('bg-brand-forestSoft', saved);
			if (label) {
				label.textContent = saved ? 'در برنامه سفر ذخیره شد' : 'ذخیره در برنامه سفر';
			}
		}

		paint(read().indexOf(id) !== -1);

		button.addEventListener('click', function () {
			var list = read();
			var position = list.indexOf(id);
			if (position === -1) {
				list.push(id);
			} else {
				list.splice(position, 1);
			}
			try {
				window.localStorage.setItem(key, JSON.stringify(list.slice(-60)));
			} catch (error) {
				// Storage full / disabled: keep the visual state only.
			}
			paint(position === -1);
		});
	}
})();

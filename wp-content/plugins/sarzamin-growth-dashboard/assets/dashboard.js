(function () {
  'use strict';

  function escapeHtml(value) {
    return String(value == null ? '' : value).replace(/[&<>"']/g, function (char) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char];
    });
  }

  function number(value, digits) {
    var options = { maximumFractionDigits: digits == null ? 0 : digits };
    try {
      return new Intl.NumberFormat('fa-IR', options).format(value);
    } catch (error) {
      return Number(value).toLocaleString();
    }
  }

  function signedPercent(value, digits) {
    var formatted = number(Math.abs(value), digits == null ? 1 : digits) + '٪';
    if (value > 0) return '+' + formatted;
    if (value < 0) return '−' + formatted;
    return formatted;
  }

  function signedNumber(value, digits) {
    var formatted = number(Math.abs(value), digits == null ? 2 : digits);
    if (value > 0) return '+' + formatted;
    if (value < 0) return '−' + formatted;
    return formatted;
  }

  function barWidth(value, max) {
    if (!max || !value) return 0;
    return Math.max(0.5, Math.min(100, (value / max) * 100));
  }

  function makeKpi(item) {
    return '<article class="sa-growth-kpi sa-growth-tone-' + escapeHtml(item.tone) + '">' +
      '<span class="sa-growth-kpi-label">' + escapeHtml(item.label) + '</span>' +
      '<strong class="sa-growth-kpi-value">' + escapeHtml(item.display) + '</strong>' +
      '<span class="sa-growth-kpi-note">' + escapeHtml(item.note) + '</span>' +
      '</article>';
  }

  function makeMetricBars(beforeLabel, afterLabel, beforeValue, afterValue, suffix, change, type) {
    var max = Math.max(beforeValue, afterValue, 1);
    var changeClass = change < 0 ? 'is-negative' : (change > 0 ? 'is-positive' : 'is-neutral');
    var beforeText = number(beforeValue) + (suffix || '');
    var afterText = number(afterValue) + (suffix || '');
    return '<div class="sa-growth-metric-chart ' + escapeHtml(type || '') + '">' +
      '<div class="sa-growth-metric-head"><h4>' + escapeHtml(type === 'impressions' ? 'نمایش' : 'کلیک') + '</h4>' +
      '<span class="sa-growth-change ' + changeClass + '">' + signedPercent(change, 1) + '</span></div>' +
      '<div class="sa-growth-bar-row"><span class="sa-growth-bar-label">' + escapeHtml(beforeLabel) + '</span>' +
      '<div class="sa-growth-bar-track"><span class="sa-growth-bar-fill sa-growth-bar-before" style="width:' + barWidth(beforeValue, max) + '%"></span></div>' +
      '<strong class="sa-growth-bar-value">' + beforeText + '</strong></div>' +
      '<div class="sa-growth-bar-row"><span class="sa-growth-bar-label">' + escapeHtml(afterLabel) + '</span>' +
      '<div class="sa-growth-bar-track"><span class="sa-growth-bar-fill sa-growth-bar-after" style="width:' + barWidth(afterValue, max) + '%"></span></div>' +
      '<strong class="sa-growth-bar-value">' + afterText + '</strong></div>' +
      '</div>';
  }

  function renderHero(report, summary) {
    return '<header class="sa-growth-hero' + (summary ? ' is-compact' : '') + '">' +
      '<div class="sa-growth-hero-copy">' +
      '<div class="sa-growth-eyebrow"><span class="sa-growth-live-dot"></span>' + escapeHtml(report.snapshot_label || 'گزارش نهایی · فقط‌خواندنی') + '</div>' +
      '<h2>' + escapeHtml(report.title) + '</h2>' +
      '<p>تصویر روشن از عملکرد جست‌وجو، فرصت صفحات و وضعیت کیفیت اندازه‌گیری؛ بدون فرض‌سازی دربارهٔ دادهٔ ناقص.</p>' +
      '</div>' +
      '<div class="sa-growth-hero-meta"><span>تاریخ گزارش</span><strong>' + escapeHtml(report.report_date) + '</strong>' +
      (report._snapshot && report._snapshot.generated_at ? '<span>تاریخ تولید داده</span><strong>' + escapeHtml(report._snapshot.generated_at) + '</strong>' : '') +
      (report.gsc_period ? '<span>بازهٔ اصلی GSC</span><strong>' + escapeHtml(report.gsc_period) + '</strong>' : '') + '</div>' +
      '</header>';
  }

  function renderSummaryKpis(items) {
    return '<section class="sa-growth-kpi-grid" aria-label="شاخص‌های کلیدی">' + items.map(makeKpi).join('') + '</section>';
  }

  function renderComparison(report) {
    if (!report.comparison || !report.comparison.before || !report.comparison.after) return '';
    var c = report.comparison;
    var before = c.before;
    var after = c.after;
    return '<section class="sa-growth-section" aria-labelledby="sa-growth-comparison-title">' +
      '<div class="sa-growth-section-heading"><div><span class="sa-growth-section-kicker">روند و تغییر</span>' +
      '<h3 id="sa-growth-comparison-title">' + escapeHtml(c.title) + '</h3>' +
      '<p>' + escapeHtml(c.description) + '</p></div><span class="sa-growth-period-chip">مقایسهٔ دو دورهٔ مساوی</span></div>' +
      '<div class="sa-growth-two-charts">' +
      makeMetricBars(before.label, after.label, before.clicks, after.clicks, '', c.click_change, 'clicks') +
      makeMetricBars(before.label, after.label, before.impressions, after.impressions, '', c.impression_change, 'impressions') +
      '</div>' +
      '<div class="sa-growth-comparison-foot">' +
      '<div class="sa-growth-mini-stat"><span>CTR</span><strong>' + number(before.ctr, 3) + '٪ <i>←</i> ' + number(after.ctr, 3) + '٪</strong><small>بالارفتن CTR در زمان افت، به‌تنهایی نشانهٔ بهبود نیست.</small></div>' +
      '<div class="sa-growth-mini-stat"><span>رتبهٔ میانگینِ تقریبی و وزن‌دار</span><strong>' + number(before.position, 2) + ' <i>←</i> ' + number(after.position, 2) + '</strong><small>افزایش عدد رتبه یعنی جایگاه بدتر شده است.</small></div>' +
      '<div class="sa-growth-mini-stat sa-growth-warning-stat"><span>علت افت</span><strong>نامشخص</strong><small>برای علت‌یابی، دادهٔ تازهٔ صفحه × عبارت × تاریخ لازم است.</small></div>' +
      '</div></section>';
  }

  function renderRecovery(report) {
    if (!report.recovery) return '';
    var r = report.recovery;
    var clickClass = r.click_change >= 0 ? 'is-positive' : 'is-negative';
    var impressionClass = r.impression_change >= 0 ? 'is-positive' : 'is-negative';
    var maxClicks = Math.max(r.clicks_before, r.clicks_after);
    var maxImpressions = Math.max(r.impressions_before, r.impressions_after);
    return '<section class="sa-growth-card sa-growth-recovery-card">' +
      '<div class="sa-growth-card-heading"><div><span class="sa-growth-section-kicker">نشانهٔ کوتاه‌مدت</span><h3>' + escapeHtml(r.title) + '</h3></div>' +
      '<span class="sa-growth-period-chip">' + escapeHtml(r.period) + '</span></div>' +
      '<div class="sa-growth-recovery-metrics">' +
      '<div class="sa-growth-recovery-metric"><span>کلیک</span><strong>' + number(r.clicks_before) + ' <i>←</i> ' + number(r.clicks_after) + '</strong><b class="' + clickClass + '">' + signedPercent(r.click_change, 1) + '</b>' +
      '<div class="sa-growth-spark-bars"><i style="height:' + barWidth(r.clicks_before, maxClicks) + '%"></i><i style="height:' + barWidth(r.clicks_after, maxClicks) + '%"></i></div></div>' +
      '<div class="sa-growth-recovery-metric"><span>نمایش</span><strong>' + number(r.impressions_before) + ' <i>←</i> ' + number(r.impressions_after) + '</strong><b class="' + impressionClass + '">' + signedPercent(r.impression_change, 1) + '</b>' +
      '<div class="sa-growth-spark-bars"><i style="height:' + barWidth(r.impressions_before, maxImpressions) + '%"></i><i style="height:' + barWidth(r.impressions_after, maxImpressions) + '%"></i></div></div>' +
      '<div class="sa-growth-recovery-metric"><span>رتبهٔ تقریبی</span><strong>' + number(r.position_before, 2) + ' <i>←</i> ' + number(r.position_after, 2) + '</strong><b class="' + ((r.position_before - r.position_after) >= 0 ? 'is-positive' : 'is-negative') + '">' + ((r.position_before - r.position_after) >= 0 ? 'بهبود ' : 'افت ') + number(Math.abs(r.position_before - r.position_after), 2) + ' پله</b>' +
      '<small>عدد کمتر بهتر است</small></div>' +
      '</div><p class="sa-growth-card-note">' + escapeHtml(r.note) + '</p></section>';
  }

  function renderDistribution(items, total, label) {
    var max = Math.max.apply(null, items.map(function (item) { return item.clicks; })) || 1;
    return '<div class="sa-growth-distribution" aria-label="' + escapeHtml(label) + '">' + items.map(function (item) {
      return '<div class="sa-growth-distribution-row"><div class="sa-growth-distribution-label"><span>' + escapeHtml(item.name) + '</span><strong>' + number(item.clicks) + ' <small>کلیک</small></strong></div>' +
        '<div class="sa-growth-bar-track"><span class="sa-growth-bar-fill sa-growth-bar-audience" style="width:' + barWidth(item.clicks, max) + '%"></span></div>' +
        '<span class="sa-growth-distribution-percent">' + number(total ? (item.clicks / total) * 100 : 0, 1) + '٪</span></div>';
    }).join('') + '</div>';
  }

  function renderAudience(report) {
    if (!report.audience || !report.audience.devices || !report.audience.devices.length) return '';
    var a = report.audience;
    return '<section class="sa-growth-section" aria-labelledby="sa-growth-audience-title">' +
      '<div class="sa-growth-section-heading"><div><span class="sa-growth-section-kicker">مخاطب جست‌وجو</span><h3 id="sa-growth-audience-title">کلیک‌ها بیشتر از موبایل و داخل ایران آمده‌اند</h3>' +
      '<p>' + escapeHtml(a.period) + ' · ' + escapeHtml(a.note) + '</p></div></div>' +
      '<div class="sa-growth-audience-grid"><article class="sa-growth-card"><div class="sa-growth-card-heading"><h4>دستگاه</h4><span>مجموع ' + number(a.total_clicks) + ' کلیک</span></div>' +
      renderDistribution(a.devices, a.total_clicks, 'تقسیم کلیک بر اساس دستگاه') + '</article>' +
      '<article class="sa-growth-card"><div class="sa-growth-card-heading"><h4>کشور</h4><span>از گزارش Web</span></div>' +
      renderDistribution(a.countries, a.total_clicks, 'تقسیم کلیک بر اساس کشور') + '</article></div></section>';
  }

  function renderCityPages(report) {
    var pages = report.pages || report.city_pages;
    if (!pages || !pages.length) return '';
    var max = Math.max.apply(null, pages.map(function (page) { return page.impressions; })) || 1;
    return '<section class="sa-growth-section" aria-labelledby="sa-growth-city-title">' +
      '<div class="sa-growth-section-heading"><div><span class="sa-growth-section-kicker">فرصت‌های صفحه</span><h3 id="sa-growth-city-title">' + escapeHtml(report.pages_title || 'صفحات برتر برای بازبینی نیت و CTR') + '</h3>' +
      '<p>' + escapeHtml(report.pages_note || 'این‌ها سرنخ برای بررسی‌اند، نه تأیید ویرایش عنوان یا محتوا.') + '</p></div><span class="sa-growth-period-chip">مرتب‌شده بر پایهٔ نمایش</span></div>' +
      '<div class="sa-growth-table-wrap"><table class="sa-growth-table"><thead><tr><th scope="col">صفحه</th><th scope="col">نمایش نسبی</th><th scope="col">کلیک</th><th scope="col">CTR</th><th scope="col">رتبه</th></tr></thead><tbody>' +
      pages.map(function (page) {
        return '<tr><th scope="row"><span class="sa-growth-page-name">' + escapeHtml(page.name) + '</span><code>' + escapeHtml(page.path) + '</code></th>' +
          '<td><div class="sa-growth-impression-cell"><span class="sa-growth-inline-track"><i style="width:' + barWidth(page.impressions, max) + '%"></i></span><strong>' + number(page.impressions) + '</strong></div></td>' +
          '<td>' + number(page.clicks) + '</td><td><span class="sa-growth-ctr-pill">' + number(page.ctr, 2) + '٪</span></td><td>' + number(page.position, 2) + '</td></tr>';
      }).join('') +
      '</tbody></table></div><div class="sa-growth-insight"><strong>پیشنهاد:</strong> ابتدا query×page و SERP موبایل را بررسی کنید. نمایش زیاد و CTR پایین به‌تنهایی ثابت نمی‌کند عنوان نامناسب است.</div></section>';
  }

  function renderIndexing(report) {
    if (!report.indexing || !report.indexing.length) return '';
    return '<section class="sa-growth-section" aria-labelledby="sa-growth-indexing-title">' +
      '<div class="sa-growth-section-heading"><div><span class="sa-growth-section-kicker">سلامت ایندکس و فنی</span><h3 id="sa-growth-indexing-title">مواردی برای اعتبارسنجی، نه خطاهای قطعی امروز</h3>' +
      '<p>هر عدد به تاریخ و وضعیت خودش مقید است؛ شمارهای هم‌پوشان را با هم جمع نکنید.</p></div></div>' +
      '<div class="sa-growth-index-grid">' + report.indexing.map(function (item, index) {
        var cls = index === 4 ? 'is-historical' : (index === 0 || index === 1 ? 'is-warning' : 'is-neutral');
        return '<article class="sa-growth-index-card ' + cls + '"><div class="sa-growth-index-top"><span class="sa-growth-index-count">' + number(item.count) + '</span><span class="sa-growth-index-state">' + escapeHtml(item.state) + '</span></div>' +
          '<h4>' + escapeHtml(item.label) + '</h4><span class="sa-growth-date-tag">' + escapeHtml(item.date) + '</span><p>' + escapeHtml(item.note) + '</p></article>';
      }).join('') + '</div>' +
      (report.canonical_note ? '<div class="sa-growth-insight"><strong>Canonical:</strong> ' + escapeHtml(report.canonical_note) + '</div>' : '') + '</section>';
  }

  function renderSitemap(report) {
    if (!report.sitemap || !report.sitemap.length) return '';
    var items = report.sitemap;
    var total = report.sitemap_total;
    return '<article class="sa-growth-card sa-growth-sitemap-card"><div class="sa-growth-card-heading"><div><span class="sa-growth-section-kicker">ساختار قابل‌مشاهده</span><h3>ترکیب URLهای sitemap</h3></div><strong class="sa-growth-total-chip">' + number(total) + ' URL</strong></div>' +
      '<div class="sa-growth-sitemap-bars">' + items.map(function (item) {
        var share = total ? (item.count / total) * 100 : 0;
        return '<div class="sa-growth-sitemap-row"><div><span>' + escapeHtml(item.name) + '</span><strong>' + number(item.count) + '</strong></div>' +
          '<div class="sa-growth-bar-track"><span class="sa-growth-bar-fill sa-growth-bar-sitemap" style="width:' + barWidth(item.count, total) + '%"></span></div>' +
          '<small>' + number(share, 1) + '٪</small></div>';
      }).join('') + '</div><p class="sa-growth-card-note">' + escapeHtml(report.sitemap_note) + '</p></article>';
  }

  function renderGa4(report) {
    var g = report.ga4;
    if (!g) return '';
    var totalsBlock = '';
    if (g.totals) {
      var t = g.totals;
      totalsBlock = '<div class="sa-growth-email-evidence"><div class="sa-growth-email-title"><span>جمع بازهٔ گزارش (از ردیف‌های landing page)</span>' + (g.attributed ? '<span class="sa-growth-unverified" style="background:#e6f4ea;color:#137333">انتساب تأییدشده با hostname</span>' : '<span class="sa-growth-unverified">انتساب هنوز تأیید نشده</span>') + '</div>' +
        '<div class="sa-growth-email-metrics"><div><strong>' + number(t.sessions || 0) + '</strong><span>نشست</span></div><div><strong>' + number(t.total_users || 0) + '</strong><span>کاربر (جمع ردیف‌ها)</span></div><div><strong>' + number(t.page_views || 0) + '</strong><span>بازدید صفحه</span></div><div><strong>' + number(t.key_events || 0) + '</strong><span>رویداد کلیدی</span></div></div>' +
        (g.hostname_top ? '<p>hostname برتر: <code>' + escapeHtml(String(g.hostname_top)) + '</code></p>' : '') + '</div>';
    }
    return '<article class="sa-growth-card sa-growth-ga-card"><div class="sa-growth-card-heading"><div><span class="sa-growth-section-kicker">کیفیت اندازه‌گیری</span><h3>' + escapeHtml(g.attributed ? 'GA4: دادهٔ واقعی با انتساب hostname' : 'GA4 نیازمند تأیید انتساب است') + '</h3></div><span class="sa-growth-status-pill is-warning">' + escapeHtml(g.run_status) + '</span></div>' +
      (g.meaning ? '<div class="sa-growth-ga-callout"><strong>صفر ردیف ≠ صفر بازدید</strong><p>' + escapeHtml(g.meaning) + '</p>' + (g.run_window ? '<small>پنجرهٔ اجرا: ' + escapeHtml(g.run_window) + '</small>' : '') + '</div>' : '') +
      totalsBlock +
      (g.email_active_users != null ? '<div class="sa-growth-email-evidence"><div class="sa-growth-email-title"><span>شاهد ایمیل GA · ' + escapeHtml(g.email_period) + '</span><span class="sa-growth-unverified">انتساب تأییدنشده</span></div>' +
      '<div class="sa-growth-email-metrics"><div><strong>' + number(g.email_active_users) + '</strong><span>کاربر فعال</span></div><div><strong>' + number(g.email_new_users) + '</strong><span>کاربر جدید</span></div><div><strong>' + number(g.email_engagement_seconds) + ' ثانیه</strong><span>تعامل میانگین</span></div><div><strong>' + number(g.email_events) + '</strong><span>رویداد</span></div></div>' +
      '<p>' + escapeHtml(g.attribution || '') + '</p></div>' : '') +
      (g.next_step ? '<div class="sa-growth-next-step"><strong>گام بعد:</strong> ' + escapeHtml(g.next_step) + '</div>' : '') + '</article>';
  }

  function renderCollector(report) {
    if (!report.collector) return '';
    var c = report.collector;
    return '<article class="sa-growth-card sa-growth-collector-card"><div class="sa-growth-card-heading"><div><span class="sa-growth-section-kicker">وضعیت جمع‌آوری</span><h3>آخرین اجرای ثبت‌شده</h3></div><span class="sa-growth-period-chip">' + escapeHtml(c.run) + '</span></div>' +
      '<div class="sa-growth-collector-status"><div><span>Search Console</span><strong>' + escapeHtml(c.gsc) + '</strong></div><div><span>Bing</span><strong>' + escapeHtml(c.bing) + '</strong></div></div>' +
      '<p class="sa-growth-card-note">' + escapeHtml(c.artifact) + '</p><p class="sa-growth-card-note">این شمارها تعداد ردیف/فایل‌اند؛ معیار رشد بازدید نیستند.</p></article>';
  }

  function renderDataQuality(report) {
    var inner = renderGa4(report) + renderCollector(report) + renderBing(report);
    if (!inner) return '';
    return '<section class="sa-growth-section" aria-labelledby="sa-growth-data-title">' +
      '<div class="sa-growth-section-heading"><div><span class="sa-growth-section-kicker">پوشش داده</span><h3 id="sa-growth-data-title">چه چیزهایی را می‌دانیم و چه چیزهایی هنوز نامعلوم است؟</h3></div></div>' +
      '<div class="sa-growth-data-grid">' + inner + '</div></section>';
  }

  function renderPriorities(report) {
    var items = report.priorities;
    if ((!items || !items.length) && report.recommendations) items = report.recommendations.slice(0, 4);
    if (!items || !items.length) return '';
    return '<section class="sa-growth-section" aria-labelledby="sa-growth-priorities-title">' +
      '<div class="sa-growth-section-heading"><div><span class="sa-growth-section-kicker">اقدام پیشنهادی</span><h3 id="sa-growth-priorities-title">اولویت‌های بعدی</h3><p>اولویت‌ها برای تشخیص و بازبینی‌اند؛ اجرای تغییر سایت نیازمند تأیید مالک است.</p></div></div>' +
      '<div class="sa-growth-priority-grid">' + items.map(function (item) {
        return '<article class="sa-growth-priority-card"><span class="sa-growth-priority-level">' + escapeHtml(item.level) + '</span><div><h4>' + escapeHtml(item.title) + '</h4><p>' + escapeHtml(item.text) + '</p></div></article>';
      }).join('') + '</div></section>';
  }

  function renderRoadmap(report) {
    if (!report.roadmap || !report.roadmap.length) return '';
    return '<section class="sa-growth-section" aria-labelledby="sa-growth-roadmap-title">' +
      '<div class="sa-growth-section-heading"><div><span class="sa-growth-section-kicker">برنامهٔ ۳۰روزه</span><h3 id="sa-growth-roadmap-title">از تشخیص تا تصمیم قابل‌اندازه‌گیری</h3></div>' + (report.roadmap_period ? '<span class="sa-growth-period-chip">' + escapeHtml(report.roadmap_period) + '</span>' : '') + '</div>' +
      '<div class="sa-growth-roadmap">' + report.roadmap.map(function (item, index) {
        return '<article class="sa-growth-roadmap-step"><div class="sa-growth-roadmap-marker"><span>' + number(index + 1) + '</span></div><div class="sa-growth-roadmap-body"><span class="sa-growth-roadmap-days">روزهای ' + escapeHtml(item.days) + '</span><h4>' + escapeHtml(item.title) + '</h4><p>' + escapeHtml(item.text) + '</p></div></article>';
      }).join('') + '</div></section>';
  }

  function renderFooter(report) {
    return '<footer class="sa-growth-footer"><div><strong>حریم داده و اجرا</strong><p>' + escapeHtml(report.safety) + '</p></div><details><summary>منابع و محدودیت‌ها</summary><p>' + escapeHtml(report.sources) + '</p></details><span>نسخهٔ گزارش: ' + escapeHtml(report.report_date) + '</span></footer>';
  }

  function renderFreshness(report, summaryOnly) {
    var s = report._snapshot;
    if (!s) return '';
    var sources = report.sources || {};
    var chips = '';
    ['gsc', 'ga4', 'bing', 'public'].forEach(function (key) {
      var src = sources[key];
      if (!src || !src.status) return;
      var cls = src.status === 'ok' ? 'is-ok' : (src.status === 'ok_zero_rows' ? 'is-warn' : 'is-bad');
      chips += '<span class="sa-growth-source-chip ' + cls + '">' + escapeHtml(key.toUpperCase()) + ': ' + escapeHtml(src.status) + '</span>';
    });
    if (summaryOnly && !s.stale) return '';
    if (!s.stale && !chips) return '';
    var staleText = s.stale ? '<strong>داده کهنه است</strong><p>تاریخ تولید داده: ' + escapeHtml(s.generated_at || '—') + ' · سن داده: ' + number(s.age_days || 0) + ' روز. از «تنظیمات ← گزارش رشد آریان»، دکمهٔ «دریافت آخرین داده از گیت‌هاب» را بزنید.</p>' : '';
    return '<div class="sa-growth-freshness' + (s.stale ? ' is-stale' : '') + '">' + staleText + (chips ? '<div class="sa-growth-source-chips">' + chips + '</div>' : '') + '</div>';
  }

  function renderRecommendations(report) {
    var items = report.recommendations;
    if (!items || !items.length) return '';
    return '<section class="sa-growth-section" aria-labelledby="sa-growth-rec-title">' +
      '<div class="sa-growth-section-heading"><div><span class="sa-growth-section-kicker">راهکارهای تحلیلی</span><h3 id="sa-growth-rec-title">راهکارها بر پایهٔ شاهد همین snapshot</h3><p>هر راهکار با عددِ خودش آمده است؛ اجرای هر تغییر سایت همچنان نیازمند تأیید مالک است.</p></div></div>' +
      '<div class="sa-growth-priority-grid">' + items.map(function (item) {
        var evidence = '';
        if (item.evidence && Object.keys(item.evidence).length) {
          evidence = '<ul class="sa-growth-rec-evidence">' + Object.keys(item.evidence).map(function (k) {
            return '<li><span>' + escapeHtml(k) + '</span><strong>' + escapeHtml(item.evidence[k]) + '</strong></li>';
          }).join('') + '</ul>';
        }
        var urls = '';
        if (item.urls && item.urls.length) {
          urls = '<p class="sa-growth-rec-urls"><code>' + item.urls.map(function (u) { return escapeHtml(u); }).join('</code> · <code>') + '</code></p>';
        }
        return '<article class="sa-growth-priority-card"><span class="sa-growth-priority-level">' + escapeHtml(item.level || 'P2') + '</span><div><h4>' + escapeHtml(item.title) + '</h4><p>' + escapeHtml(item.text) + '</p>' + evidence + urls + '</div></article>';
      }).join('') + '</div></section>';
  }

  function renderBing(report) {
    var b = report.bing;
    if (!b) return '';
    var t = b.totals;
    var inner = '<article class="sa-growth-card"><div class="sa-growth-card-heading"><div><span class="sa-growth-section-kicker">بینگ — Bing Webmaster</span><h3>دادهٔ بینگ</h3></div><span class="sa-growth-status-pill' + (t ? '' : ' is-warning') + '">' + escapeHtml(b.status || '') + '</span></div>';
    if (t) {
      inner += '<div class="sa-growth-email-metrics"><div><strong>' + number(t.clicks || 0) + '</strong><span>کلیک (جمع صفحات)</span></div><div><strong>' + number(t.impressions || 0) + '</strong><span>نمایش (جمع صفحات)</span></div><div><strong>' + number(t.pages_with_data || 0) + '</strong><span>صفحهٔ دارای داده</span></div></div>';
    }
    if (b.note) inner += '<p class="sa-growth-card-note">' + escapeHtml(b.note) + '</p>';
    inner += '</article>';
    return inner;
  }

  function renderSummary(report) {
    var url = report.report_url || window.SA_GROWTH_REPORT_URL || '#';
    return '<div class="sa-growth-dashboard sa-growth-summary-view">' + renderHero(report, true) +
      renderFreshness(report, true) +
      renderSummaryKpis(report.summary) + renderComparison(report) +
      '<div class="sa-growth-summary-bottom"><div class="sa-growth-summary-caveat"><span class="sa-growth-alert-mark">!</span><div><strong>مهم: افت ثبت شده، علت هنوز نامشخص است</strong><p>' + escapeHtml(report.coverage_note) + ' GA4 نیز تا زمان تأیید property و hostname، مبنای ترافیک قطعی نیست.</p></div></div>' +
      '<a class="sa-growth-primary-link" href="' + escapeHtml(url) + '">مشاهدهٔ همهٔ نمودارها و تحلیل‌ها <span aria-hidden="true">←</span></a></div>' +
      '</div>';
  }

  function renderFull(report) {
    return '<div class="sa-growth-dashboard sa-growth-full-view">' + renderHero(report, false) +
      renderFreshness(report, false) +
      renderSummaryKpis(report.summary) +
      '<div class="sa-growth-analysis-grid">' + renderComparison(report) + renderRecovery(report) + '</div>' +
      renderAudience(report) + renderCityPages(report) +
      '<section class="sa-growth-section" aria-label="وضعیت فنی و sitemap"><div class="sa-growth-technical-grid">' + renderIndexing(report) + renderSitemap(report) + '</div></section>' +
      renderDataQuality(report) + renderPriorities(report) + renderRecommendations(report) + renderRoadmap(report) + renderFooter(report) +
      '</div>';
  }

  function boot() {
    var report = window.SA_GROWTH_REPORT;
    var roots = document.querySelectorAll('.sa-growth-dashboard-root[data-view]');
    if (!report || !Object.keys(report).length) {
      roots.forEach(function (root) {
        root.innerHTML = '<p>دادهٔ گزارش در دسترس نیست؛ از تنظیمات افزونه («گزارش رشد آریان» در تنظیمات وردپرس) داده را به‌روز کنید.</p>';
      });
      return;
    }
    roots.forEach(function (root) {
      try {
        var view = root.getAttribute('data-view');
        root.innerHTML = view === 'summary' ? renderSummary(report) : renderFull(report);
      } catch (error) {
        root.innerHTML = '<p>نمایش تصویری گزارش ناموفق بود. دادهٔ خام سمت سرور سالم است؛ صفحه را تازه‌سازی کنید یا با پشتیبانی در میان بگذارید.</p>';
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
}());

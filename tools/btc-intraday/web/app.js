/* تحلیل درون‌روزی BTCUSDT — منطق نمودار و پنل تحلیل (Lightweight Charts v5) */
"use strict";

const LWC = window.LightweightCharts;

const TIME_FRAMES = [
  ["5m", "۵ دقیقه"],
  ["15m", "۱۵ دقیقه"],
  ["30m", "۳۰ دقیقه"],
  ["1h", "۱ ساعت"],
  ["4h", "۴ ساعت"],
  ["1d", "روزانه"],
  ["3m", "۳ دقیقه"],
  ["1m", "۱ دقیقه"],
];

const RANGES = [
  ["6h", "۶ ساعت"],
  ["12h", "۱۲ ساعت"],
  ["1d", "۱ روز"],
  ["3d", "۳ روز"],
  ["7d", "۷ روز"],
  ["14d", "۱۴ روز"],
  ["30d", "۳۰ روز"],
  ["90d", "۹۰ روز"],
  ["365d", "۱ سال"],
];

const state = {
  tf: "15m",
  range: "3d",
  custom: null, // {start, end}
  tz: "UTC",
  layers: { ema: true, vwap: true, bb: false, levels: true, rsi: true, macd: true },
  data: null,
  chart: null,
  series: {},
  priceLines: [],
};

/* ------------------------------------------------------------------ utilities */
const $ = (id) => document.getElementById(id);

function el(tag, cls, text) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined && text !== null) node.textContent = text;
  return node;
}

function fmt(n, nd = 2) {
  if (n === null || n === undefined || Number.isNaN(n)) return "—";
  return Number(n).toLocaleString("en-US", { minimumFractionDigits: nd, maximumFractionDigits: nd });
}

const FA_DIGITS = ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹"];
function faNum(s) {
  return String(s).replace(/[0-9]/g, (d) => FA_DIGITS[+d]);
}

function timeFmt(sec, withDate = true) {
  const d = new Date(sec * 1000);
  const parts = new Intl.DateTimeFormat("en-GB", {
    timeZone: state.tz,
    year: "numeric", month: "2-digit", day: "2-digit",
    hour: "2-digit", minute: "2-digit", hourCycle: "h23",
  }).formatToParts(d);
  const g = (t) => (parts.find((x) => x.type === t) || {}).value || "00";
  const hm = `${g("hour")}:${g("minute")}`;
  return withDate ? `${g("year")}-${g("month")}-${g("day")} ${hm}` : hm;
}

function tfLabel(tf) {
  const hit = TIME_FRAMES.find(([k]) => k === tf);
  return hit ? hit[1] : tf;
}

function toInputValue(iso) {
  if (!iso) return "";
  return iso.replace("Z", "").slice(0, 16);
}

/* ------------------------------------------------------------------ چارت */
function chartOptions() {
  return {
    layout: {
      background: { type: "solid", color: "#0b0e11" },
      textColor: "#8b9bab",
      fontFamily: '"Vazirmatn", Tahoma, system-ui, sans-serif',
      panes: { separatorColor: "#22303d", separatorHoverColor: "#2f4254", enableResize: true },
      attributionLogo: false,
    },
    grid: {
      vertLines: { color: "rgba(34,48,61,.45)" },
      horzLines: { color: "rgba(34,48,61,.45)" },
    },
    rightPriceScale: { borderColor: "#22303d", scaleMargins: { top: 0.08, bottom: 0.06 } },
    timeScale: {
      borderColor: "#22303d",
      timeVisible: true,
      secondsVisible: false,
      rightOffset: 4,
      barSpacing: 8,
      tickMarkFormatter: (time) => timeFmt(time, true),
    },
    localization: { timeFormatter: (time) => timeFmt(time, true), locale: "en-GB" },
    crosshair: { mode: LWC.CrosshairMode ? LWC.CrosshairMode.Normal : 0 },
    autoSize: true,
  };
}

function destroyChart() {
  if (state.chart) {
    state.chart.remove();
    state.chart = null;
    state.series = {};
    state.priceLines = [];
  }
}

function buildChart(payload) {
  destroyChart();
  const host = $("chart");
  const chart = LWC.createChart(host, chartOptions());
  state.chart = chart;

  const c = payload.candles;
  const candles = c.t.map((t, i) => ({ time: t, open: c.o[i], high: c.h[i], low: c.l[i], close: c.c[i] }));
  const volumes = c.t.map((t, i) => ({
    time: t,
    value: c.v[i],
    color: c.c[i] >= c.o[i] ? "rgba(38,166,154,.45)" : "rgba(239,83,80,.45)",
  }));

  const candleSeries = chart.addSeries(LWC.CandlestickSeries, {
    upColor: "#26a69a",
    downColor: "#ef5350",
    borderUpColor: "#26a69a",
    borderDownColor: "#ef5350",
    wickUpColor: "#26a69a",
    wickDownColor: "#ef5350",
    priceFormat: { type: "price", precision: 2, minMove: 0.01 },
  }, 0);
  candleSeries.setData(candles);
  state.series.candles = candleSeries;

  // حجم در پنل جداگانه
  const volPaneIndex = 1;
  const volSeries = chart.addSeries(LWC.HistogramSeries, {
    priceFormat: { type: "volume" },
    priceScaleId: "",
    lastValueVisible: false,
    priceLineVisible: false,
  }, volPaneIndex);
  volSeries.priceScale().applyOptions({ scaleMargins: { top: 0.15, bottom: 0 } });
  volSeries.setData(volumes);
  state.series.volume = volSeries;

  // میانگین‌ها، VWAP و بولینگر
  const line = (key, color, width, style) => {
    const s = chart.addSeries(LWC.LineSeries, {
      color,
      lineWidth: width,
      lineStyle: style || 0,
      priceLineVisible: false,
      lastValueVisible: false,
      crosshairMarkerVisible: false,
    }, 0);
    const arr = payload.series[key];
    if (arr) {
      s.setData(c.t.map((t, i) => (arr[i] === null || arr[i] === undefined ? null : { time: t, value: arr[i] })).filter(Boolean));
    }
    return s;
  };
  if (state.layers.ema) {
    if (payload.series.ema20) state.series.ema20 = line("ema20", "#f5c542", 1);
    if (payload.series.ema50) state.series.ema50 = line("ema50", "#4c8dff", 1);
    if (payload.series.ema200) state.series.ema200 = line("ema200", "#c77dff", 2);
  }
  if (state.layers.vwap) state.series.vwap = line("vwap", "#26c6da", 1, 2);
  if (state.layers.bb) {
    state.series.bbUp = line("bb_up", "rgba(139,155,171,.8)", 1, 3);
    state.series.bbLo = line("bb_lo", "rgba(139,155,171,.8)", 1, 3);
  }

  // RSI
  let nextPane = 2;
  if (state.layers.rsi && payload.series.rsi) {
    const rsiPane = nextPane++;
    const rsi = chart.addSeries(LWC.LineSeries, {
      color: "#e0aaff",
      lineWidth: 1,
      priceLineVisible: false,
      lastValueVisible: true,
      priceFormat: { type: "price", precision: 1, minMove: 0.1 },
    }, rsiPane);
    rsi.setData(
      c.t.map((t, i) => (payload.series.rsi[i] === null ? null : { time: t, value: payload.series.rsi[i] })).filter(Boolean)
    );
    [30, 50, 70].forEach((lvl) =>
      rsi.createPriceLine({ price: lvl, color: lvl === 50 ? "#2f4254" : "rgba(240,180,41,.5)", lineWidth: 1, lineStyle: 2, axisLabelVisible: false, title: "" })
    );
    state.series.rsi = rsi;
    rsi.priceScale().applyOptions({ scaleMargins: { top: 0.15, bottom: 0.15 } });
  }

  // MACD
  if (state.layers.macd && payload.series.macd) {
    const macdPane = nextPane++;
    const hist = chart.addSeries(LWC.HistogramSeries, {
      priceLineVisible: false,
      lastValueVisible: false,
      priceFormat: { type: "price", precision: 0, minMove: 1 },
    }, macdPane);
    hist.setData(
      c.t.map((t, i) => {
        const v = payload.series.macd_hist[i];
        if (v === null || v === undefined) return null;
        return { time: t, value: v, color: v >= 0 ? "rgba(38,166,154,.6)" : "rgba(239,83,80,.6)" };
      }).filter(Boolean)
    );
    const macdLine = chart.addSeries(LWC.LineSeries, { color: "#4c8dff", lineWidth: 1, priceLineVisible: false, lastValueVisible: false, priceFormat: { type: "price", precision: 0, minMove: 1 } }, macdPane);
    macdLine.setData(
      c.t.map((t, i) => (payload.series.macd[i] === null ? null : { time: t, value: payload.series.macd[i] })).filter(Boolean)
    );
    const sigLine = chart.addSeries(LWC.LineSeries, { color: "#f5c542", lineWidth: 1, priceLineVisible: false, lastValueVisible: false, priceFormat: { type: "price", precision: 0, minMove: 1 } }, macdPane);
    sigLine.setData(
      c.t.map((t, i) => (payload.series.macd_signal[i] === null ? null : { time: t, value: payload.series.macd_signal[i] })).filter(Boolean)
    );
    state.series.macd = macdLine;
    state.series.macdSignal = sigLine;
  }

  // سطوح کلیدی
  if (state.layers.levels) {
    const a = payload.analysis;
    const add = (price, color, title, style) => {
      if (!price) return;
      const pl = candleSeries.createPriceLine({
        price,
        color,
        lineWidth: 1,
        lineStyle: style === undefined ? 2 : style,
        axisLabelVisible: true,
        title,
      });
      state.priceLines.push(pl);
    };
    [...(a.levels.resistance || [])].reverse().forEach((it, i) => add(it.price, "rgba(239,83,80,.75)", i === 0 ? "R نزدیک" : "R", 2));
    [...(a.levels.support || [])].forEach((it, i) => add(it.price, "rgba(38,166,154,.75)", i === 0 ? "S نزدیک" : "S", 2));
    add(a.levels.poc, "rgba(240,180,41,.7)", "POC", 3);
    add(a.levels.vwap, "rgba(38,198,218,.7)", "VWAP", 1);
  }

  // ارتفاع پنل‌ها
  try {
    const panes = chart.panes();
    if (panes.length > 1) {
      const total = host.clientHeight || 600;
      panes.forEach((p, i) => {
        if (i === 0) p.setHeight(Math.max(220, total - 90 * (panes.length - 1)));
        else p.setHeight(90);
      });
    }
  } catch (e) { /* نسخه‌های قدیمی‌تر API پنل ندارند */ }

  chart.timeScale().fitContent();
  renderLegend(payload);
}

/* ------------------------------------------------------------------ پنل تحلیل */
function renderPanel(payload) {
  const a = payload.analysis;
  const inner = $("panelInner");
  inner.textContent = "";
  const m = payload.meta;

  if (a.error) {
    inner.appendChild(el("h2", null, "دادهٔ کافی نیست"));
    inner.appendChild(el("p", "headline", `${a.error} — ${a.detail || ""}`));
    return;
  }

  const tfFa = tfLabel(a.meta.tf);
  inner.appendChild(el("h2", null, "خلاصه"));
  inner.appendChild(el("p", "headline", a.narrative.headline));

  const bias = el("div", "bias");
  bias.appendChild(el("span", "score", faNum((a.bias.score > 0 ? "+" : "") + Math.round(a.bias.score))));
  const bar = el("div", "bias-bar");
  const marker = el("i");
  marker.style.left = `${(a.bias.score + 100) / 2}%`;
  bar.appendChild(marker);
  bias.appendChild(bar);
  bias.appendChild(el("span", "label", a.bias.label));
  inner.appendChild(bias);
  inner.appendChild(el("p", "muted", `آخرین کندل: ${timeFmt(Date.parse(m.data_cutoff) / 1000)} · محاسبه در ${faNum(m.computed_in_seconds)} ثانیه · ${faNum(m.bars)} کندل`));

  inner.appendChild(el("h2", null, "نقاط کلیدی"));
  const facts = el("ul", "facts");
  a.narrative.bullets.forEach((b) => facts.appendChild(el("li", null, b)));
  inner.appendChild(facts);

  inner.appendChild(el("h2", null, "سناریوها و مدیریت ریسک"));
  const scen = el("ol", "scen");
  a.narrative.scenarios.forEach((s) => scen.appendChild(el("li", null, s)));
  inner.appendChild(scen);

  inner.appendChild(el("h2", null, "امتیازدهی عوامل"));
  const t1 = el("table");
  const head = el("tr");
  ["عامل", "امتیاز", "وزن", "توضیح"].forEach((h, i) => head.appendChild(el("th", i ? "num" : null, h)));
  t1.appendChild(head);
  a.bias.factors.forEach((f) => {
    const tr = el("tr", f.score > 0 ? "pos" : f.score < 0 ? "neg" : null);
    tr.appendChild(el("td", null, f.factor));
    tr.appendChild(el("td", "num", faNum((f.score > 0 ? "+" : "") + f.score.toFixed(2))));
    tr.appendChild(el("td", "num", faNum(f.weight.toFixed(1))));
    tr.appendChild(el("td", null, f.note));
    t1.appendChild(tr);
  });
  inner.appendChild(t1);
  inner.appendChild(el("p", "muted", "امتیاز = میانگین وزنی عوامل در بازهٔ −۱ تا +۱، مقیاس‌شده به ۱۰۰. فرمول شفاف است: هیچ ورودی پنهانی وجود ندارد."));

  inner.appendChild(el("h2", null, "سطوح کلیدی"));
  const t2 = el("table");
  const h2 = el("tr");
  ["نوع", "سطح", "فاصله از قیمت"].forEach((h, i) => h2.appendChild(el("th", i === 1 || i === 2 ? "num" : null, h)));
  t2.appendChild(h2);
  const price = a.price.last;
  const row = (label, level) => {
    if (level === undefined || level === null) return;
    const tr = el("tr");
    tr.appendChild(el("td", null, label));
    tr.appendChild(el("td", "num", fmt(level)));
    tr.appendChild(el("td", "num", faNum((((level - price) / price) * 100).toFixed(2)) + "٪"));
    t2.appendChild(tr);
  };
  (a.levels.resistance || []).forEach((it, i) => row(i === 0 ? "مقاومت نزدیک" : `مقاومت ${i + 1}`, it.price));
  (a.levels.support || []).forEach((it, i) => row(i === 0 ? "حمایت نزدیک" : `حمایت ${i + 1}`, it.price));
  row("VWAP بُرش", a.levels.vwap);
  row("POC حجم", a.levels.poc);
  row("ناحیهٔ ارزش (کف)", a.levels.value_area[0]);
  row("ناحیهٔ ارزش (سقف)", a.levels.value_area[1]);
  Object.entries(a.levels.fib).forEach(([k, v]) => row(`فیبوناچی ${k}`, v));
  Object.entries(a.levels.pivots || {}).forEach(([k, v]) => row(`پیوت ${k}`, v));
  inner.appendChild(t2);

  inner.appendChild(el("h2", null, "رفتار سشن‌ها (UTC)"));
  const t3 = el("table");
  const h3 = el("tr");
  ["سشن", "ساعت", "میانگین حرکت", "سهم حجم", "روز مثبت"].forEach((h, i) => h3.appendChild(el("th", i > 1 ? "num" : null, h)));
  t3.appendChild(h3);
  a.sessions.forEach((s) => {
    const tr = el("tr");
    tr.appendChild(el("td", null, s.session));
    tr.appendChild(el("td", null, faNum(s.utc)));
    tr.appendChild(el("td", "num", faNum(s.avg_move_pct.toFixed(2)) + "٪"));
    tr.appendChild(el("td", "num", faNum(Math.round(s.vol_share_pct)) + "٪"));
    tr.appendChild(el("td", "num", faNum(Math.round(s.win_rate_pct)) + "٪"));
    t3.appendChild(tr);
  });
  inner.appendChild(t3);

  inner.appendChild(el("h2", null, "سنجه‌های خام"));
  const t4 = el("table");
  const raw = [
    ["قیمت آخر", fmt(a.price.last), ""],
    ["تغییر برش", faNum(a.price.change_pct.toFixed(2)) + "٪", ""],
    ["دامنه", `${fmt(a.price.low)} – ${fmt(a.price.high)}`, ""],
    ["EMA20 / 50 / 200", `${fmt(a.trend.ema20, 0)} / ${fmt(a.trend.ema50, 0)} / ${fmt(a.trend.ema200, 0)}`, ""],
    ["ADX", faNum(a.trend.adx ?? "—"), ""],
    ["RSI(14)", faNum(a.momentum.rsi ?? "—"), ""],
    ["MACD / سیگنال", `${fmt(a.momentum.macd, 1)} / ${fmt(a.momentum.macd_signal, 1)}`, ""],
    ["ATR", `${fmt(a.volatility.atr)} (${faNum(a.volatility.atr_pct.toFixed(2))}٪)`, ""],
    ["نوسان سالانه", faNum(Math.round(a.volatility.annualized_vol_pct)) + "٪", ""],
    ["حجم نسبت به میانگین", faNum(a.volume.ratio.toFixed(2)) + "×", ""],
    ["سهم خریدار تیکر", faNum(a.volume.taker_buy_window_pct.toFixed(1)) + "٪", ""],
  ];
  raw.forEach(([k, v]) => {
    const tr = el("tr");
    tr.appendChild(el("td", null, k));
    tr.appendChild(el("td", "num", v));
    t4.appendChild(tr);
  });
  inner.appendChild(t4);

  inner.appendChild(el("h2", null, "هشدارها"));
  const warn = el("ul", "warnings");
  a.narrative.warnings.forEach((w) => warn.appendChild(el("li", null, w)));
  inner.appendChild(warn);
}

function renderLegend(payload) {
  const a = payload.analysis;
  const box = $("legend");
  box.textContent = "";
  if (a.error) return;
  const items = [
    state.layers.ema ? ["EMA20", "#f5c542"] : null,
    state.layers.ema ? ["EMA50", "#4c8dff"] : null,
    state.layers.ema ? ["EMA200", "#c77dff"] : null,
    state.layers.vwap ? ["VWAP", "#26c6da"] : null,
    state.layers.bb ? ["بولینگر", "#8b9bab"] : null,
    ["حجم", "#6b7f92"],
  ].filter(Boolean);
  items.forEach(([label, color]) => {
    const s = el("span", null, label);
    s.style.color = color;
    box.appendChild(s);
  });
}

function renderHead(payload) {
  const a = payload.analysis;
  const priceBox = $("priceBox");
  priceBox.textContent = "";
  if (a.error) {
    priceBox.textContent = "—";
    return;
  }
  const chg = a.price.change_pct;
  priceBox.appendChild(document.createTextNode(fmt(a.price.last) + " USDT"));
  const span = el("span", "chg " + (chg >= 0 ? "up" : "down"), faNum((chg > 0 ? "+" : "") + chg.toFixed(2)) + "٪");
  priceBox.appendChild(span);

  const m = payload.meta;
  const metaBox = $("metaBox");
  metaBox.textContent = "";
  const pieces = [
    `بُرش: ${timeFmt(Date.parse(m.requested_start) / 1000)} → ${timeFmt(Date.parse(m.requested_end) / 1000)}`,
    `${faNum(m.bars)} کندل`,
    `تایم‌فریم ${tfLabel(m.tf)}`,
    m.truncated ? `فقط ${faNum(m.max_bars)} کندل آخر` : null,
  ].filter(Boolean);
  metaBox.textContent = pieces.join(" · ");
  $("startInput").value = toInputValue(m.requested_start);
  $("endInput").value = toInputValue(m.requested_end);
}

/* ------------------------------------------------------------------ شبکه */
async function load() {
  const q = new URLSearchParams();
  q.set("tf", state.tf);
  if (state.custom) {
    q.set("start", state.custom.start);
    q.set("end", state.custom.end);
  } else {
    q.set("last", state.range);
  }
  $("loader").classList.remove("hidden");
  $("errorBox").classList.add("hidden");
  try {
    const res = await fetch(`/api/slice?${q.toString()}`);
    const payload = await res.json();
    if (!res.ok || payload.error) throw new Error(payload.error || `خطای ${res.status}`);
    state.data = payload;
    buildChart(payload);
    renderPanel(payload);
    renderHead(payload);
    syncUrl();
  } catch (err) {
    const box = $("errorBox");
    box.textContent = `خطا: ${err.message}`;
    box.classList.remove("hidden");
    destroyChart();
  } finally {
    $("loader").classList.add("hidden");
  }
}

function syncUrl() {
  const q = new URLSearchParams();
  q.set("tf", state.tf);
  if (state.custom) {
    q.set("start", state.custom.start);
    q.set("end", state.custom.end);
  } else {
    q.set("last", state.range);
  }
  q.set("tz", state.tz);
  history.replaceState(null, "", `?${q.toString()}`);
  localStorage.setItem("btc-intraday-state", JSON.stringify({ tf: state.tf, range: state.range, custom: state.custom, tz: state.tz, layers: state.layers }));
}

function readUrl() {
  const q = new URLSearchParams(location.search);
  if (q.get("tf")) state.tf = q.get("tf");
  if (q.get("tz")) state.tz = q.get("tz");
  const start = q.get("start");
  const end = q.get("end");
  if (start && end) state.custom = { start, end };
  else if (q.get("last")) state.range = q.get("last");
  else {
    try {
      const saved = JSON.parse(localStorage.getItem("btc-intraday-state") || "null");
      if (saved) {
        if (saved.tf) state.tf = saved.tf;
        if (saved.range) state.range = saved.range;
        if (saved.custom) state.custom = saved.custom;
        if (saved.tz) state.tz = saved.tz;
        if (saved.layers) Object.assign(state.layers, saved.layers);
      }
    } catch (e) { /* نادیده */ }
  }
}

/* ------------------------------------------------------------------ UI */
function buildChips() {
  const tfBox = $("tfChips");
  tfBox.textContent = "";
  TIME_FRAMES.forEach(([key, label]) => {
    const b = el("button", "chip" + (state.tf === key ? " active" : ""), label);
    b.dataset.tf = key;
    b.onclick = () => {
      state.tf = key;
      state.custom = null;
      buildChips();
      load();
    };
    tfBox.appendChild(b);
  });

  const rBox = $("rangeChips");
  rBox.textContent = "";
  RANGES.forEach(([key, label]) => {
    const b = el("button", "chip" + (state.range === key && !state.custom ? " active" : ""), label);
    b.onclick = () => {
      state.range = key;
      state.custom = null;
      buildChips();
      load();
    };
    rBox.appendChild(b);
  });
}

function wire() {
  $("applyBtn").onclick = () => {
    const s = $("startInput").value;
    const e = $("endInput").value;
    if (!s || !e) return;
    state.custom = { start: s.replace("T", " "), end: e.replace("T", " ") };
    buildChips();
    load();
  };
  $("tzSelect").onchange = (ev) => {
    state.tz = ev.target.value;
    if (state.data) {
      buildChart(state.data);
      renderHead(state.data);
    }
    syncUrl();
  };
  if (![...$("tzSelect").options].some((o) => o.value === state.tz)) state.tz = "UTC";
  $("tzSelect").value = state.tz;
  $("refreshBtn").onclick = () => load();
  $("reportBtn").onclick = async () => {
    const q = new URLSearchParams();
    q.set("tf", state.tf);
    if (state.custom) {
      q.set("start", state.custom.start);
      q.set("end", state.custom.end);
    } else q.set("last", state.range);
    const res = await fetch(`/api/report?${q.toString()}`);
    const text = await res.text();
    const blob = new Blob([text], { type: "text/markdown;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `btc-${state.tf}-${state.range}.md`;
    a.click();
    URL.revokeObjectURL(a.href);
    try {
      await navigator.clipboard.writeText(text);
      $("reportBtn").textContent = "کپی شد ✓";
      setTimeout(() => ($("reportBtn").textContent = "گزارش"), 1600);
    } catch (e) { /* clipboard ممکن نیست */ }
  };

  const toggleMap = {
    tEma: "ema",
    tVwap: "vwap",
    tBb: "bb",
    tLevels: "levels",
    tRsi: "rsi",
    tMacd: "macd",
  };
  Object.entries(toggleMap).forEach(([id, key]) => {
    const box = $(id);
    box.checked = !!state.layers[key];
    box.onchange = () => {
      state.layers[key] = box.checked;
      syncUrl();
      if (state.data) buildChart(state.data);
    };
  });
}

async function boot() {
  if (!LWC || !LWC.createChart || !LWC.CandlestickSeries) {
    const box = $("errorBox");
    box.textContent = "کتابخانهٔ نمودار بارگذاری نشد (vendor/lightweight-charts). فایل vendor را بررسی کنید.";
    box.classList.remove("hidden");
    return;
  }
  readUrl();
  buildChips();
  wire();
  try {
    const meta = await (await fetch("/api/meta")).json();
    const cov = meta.coverage;
    $("coverageTag").textContent = `داده: ${timeFmt(Date.parse(cov.first) / 1000)} → ${timeFmt(Date.parse(cov.last) / 1000)} · ${faNum(meta.bars_stored.toLocaleString("en-US"))} کندل ۱-دقیقه`;
  } catch (e) {
    $("coverageTag").textContent = "دادهٔ محلی خوانده نشد";
  }
  load();
  window.addEventListener("resize", () => {
    // autoSize خودکار است؛ فقط ارتفاع پنل‌ها را بازتنظیم می‌کنیم
    if (state.data && state.chart) {
      try {
        const panes = state.chart.panes();
        const total = $("chart").clientHeight || 600;
        panes.forEach((p, i) => {
          if (i === 0) p.setHeight(Math.max(220, total - 90 * (panes.length - 1)));
          else p.setHeight(90);
        });
      } catch (e) { /* نادیده */ }
    }
  });
}

boot();

#!/usr/bin/env node
/**
 * RNK featured images — v2 minimal graphic system (owner order, 2026-12-29).
 *
 * One separate 1200×675 (16:9, the site's standard featured size) image per
 * RNK article: a single simple chart graphic related to the topic, at most
 * three written data labels, nothing table-like — built to stay legible as a
 * thumbnail. The same file serves as the in-article infographic
 * (article packages embed it via {{INFOGRAPHIC_URL}} and set it featured).
 *
 * Data comes from the existing infographic batch JSONs (pilot/batch2/batch4…):
 *   node tools/infographics/render_rnk_featured.mjs --ids=RNK-001,RNK-002
 * Requires Sharp at /tmp/sh/node_modules/sharp and Vazirmatn under
 * /tmp/sa-fonts (FONTCONFIG_FILE=/tmp/sa-fonts/fonts.conf), same as the
 * other renderers in this directory.
 */
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

process.env.FONTCONFIG_FILE = process.env.FONTCONFIG_FILE || "/tmp/sa-fonts/fonts.conf";
const require = createRequire(import.meta.url);
const sharp = require("/tmp/sh/node_modules/sharp");

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const INFO = path.join(ROOT, "tools/infographics");
const OUT = path.join(ROOT, "deliverables/rnk-featured-samples");
fs.mkdirSync(OUT, { recursive: true });

const FA_DIGITS = ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹"];
function fa(val) {
  return String(val).replaceAll(",", "٬").replace(/\.(?=\d)/g, "٫").replace(/\d/g, (d) => FA_DIGITS[Number(d)]);
}
function esc(s) {
  return String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}
// Same verified librsvg/Pango anchoring as render_pilot.mjs:
// visual "end" (right-aligned) = svg start, visual "start" (left-aligned) = svg end.
function rtlText(x, y, text, { size = 24, weight = 700, color = "#16233F", anchor = "end", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  const svgAnchor = anchor === "end" ? "start" : anchor === "start" ? "end" : "middle";
  return `<text x="${x}" y="${y}" font-family="Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${svgAnchor}" direction="rtl" unicode-bidi="isolate">${esc(text)}</text>`;
}
function ltrText(x, y, text, { size = 22, weight = 700, color = "#16233F", anchor = "start", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  return `<text x="${x}" y="${y}" font-family="Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${anchor}" direction="ltr" unicode-bidi="isolate">${esc(text)}</text>`;
}

// Population cluster palette (samples 001–005). One accent + one warm
// highlight, warm-white ground — legible at thumbnail size on any card.
const P = {
  bg: "#FBFAF5",
  ink: "#16233F",
  muted: "#5D6B82",
  line: "#E2DED0",
  accent: "#1D4ED8",
  accentSoft: ["#1D4ED8", "#3D6BE0", "#6489EC", "#8EA9F2", "#B4C6F6"],
  warm: "#F59E0B",
  warmDark: "#B45309",
  orange: "#EA580C",
  orangeSoft: "#FFEDD5",
  blueSoft: "#DBEAFE",
};
const SHORT_TITLE = {
  "RNK-001": "۱۰ شهرستان پرجمعیت ایران",
  "RNK-002": "۱۰ شهرستان کم‌جمعیت ایران",
  "RNK-003": "پرجمعیت‌ترین و کم‌جمعیت‌ترین استان‌ها",
  "RNK-004": "شلوغ‌ترین و خلوت‌ترین استان‌های ایران",
  "RNK-005": "پُرشهرستان‌ترین استان‌های ایران",
};

function loadArticles() {
  const map = new Map();
  for (const fn of ["pilot-data.json", "batch2-data.json", "batch3-data.json", "batch4-data.json", "batch5-data.json", "batch6-data.json", "batch7-data.json"]) {
    const p = path.join(INFO, fn);
    if (!fs.existsSync(p)) continue;
    const d = JSON.parse(fs.readFileSync(p, "utf8"));
    for (const a of d.articles || []) if (!map.has(a.id)) map.set(a.id, a);
  }
  return map;
}

function header(art) {
  const badge = "۱۰۰ رنکینگ · جمعیت و مقیاس";
  return `
  <rect x="798" y="38" width="346" height="46" rx="23" fill="${P.accent}"/>
  ${rtlText(971, 71, badge, { size: 25, color: "#FFFFFF", anchor: "middle" })}
  ${ltrText(56, 72, art.id, { size: 24, color: P.muted })}
  ${rtlText(1144, 172, SHORT_TITLE[art.id] || art.title, { size: 60, color: P.ink })}
  <rect x="1004" y="192" width="140" height="9" rx="4.5" fill="${P.warm}"/>`;
}
function footer(art) {
  const source = (art.source || "").replace(/km²/g, "کیلومترمربع").replace(/km2/g, "کیلومترمربع");
  return `
  <line x1="56" y1="608" x2="1144" y2="608" stroke="${P.line}" stroke-width="2"/>
  ${rtlText(1144, 644, source, { size: 20, weight: 400, color: P.muted })}
  ${ltrText(56, 644, "sarzaminaryan.ir", { size: 20, color: P.accent })}`;
}
function trimNum(display) {
  return String(display).replace(/\.0$/, "");
}
function ground(y = 520) {
  return `<rect x="56" y="${y}" width="1088" height="7" rx="3.5" fill="${P.ink}" fill-opacity="0.85"/>`;
}
function gapPill(cx, cy, big, small) {
  return `<circle cx="${cx}" cy="${cy}" r="68" fill="${P.warm}"/>
  ${rtlText(cx, cy - 4, big, { size: 34, color: "#FFFFFF", anchor: "middle" })}
  ${rtlText(cx, cy + 30, small, { size: 20, color: "#FFFFFF", anchor: "middle" })}`;
}

// RNK-001 — skyline bars: the five most populous counties as buildings.
function chart001(a) {
  const items = a.items.slice(0, 5);
  const max = items[0].value, baseline = 520, maxH = 252, w = 118, gap = 40;
  let s = ground(baseline);
  items.forEach((it, i) => {
    const h = Math.max(54, Math.round((it.value / max) * maxH));
    const x = 1144 - w - i * (w + gap);
    const y = baseline - h;
    let win = "";
    for (let wy = y + 20; wy < baseline - 16; wy += 30)
      for (let wx = x + 16; wx < x + w - 18; wx += 34)
        win += `<rect x="${wx}" y="${wy}" width="15" height="15" rx="3" fill="#FFFFFF" fill-opacity="0.38"/>`;
    s += `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10" fill="${P.accentSoft[i]}"/>${win}`;
    const short = it.value >= 1e6 ? `${fa((it.value / 1e6).toFixed(1).replace(/\.0$/, ""))} میلیون` : fa(it.display);
    s += rtlText(x + w / 2, y - 18, short, { size: 27, color: i === 0 ? P.accent : P.ink, anchor: "middle" });
    s += rtlText(x + w / 2, baseline + 44, it.name, { size: 33, anchor: "middle" });
  });
  return s;
}

// RNK-002 — sparse tiny houses on an empty ground: emptiness is the chart.
function chart002(a) {
  const items = a.items.slice(0, 5);
  const baseline = 500;
  let s = ground(baseline);
  // a few faint sky dots — near-emptiness, kept very quiet
  for (const [x, y, r] of [[180, 300, 5], [330, 262, 4], [520, 330, 5], [690, 285, 4], [430, 405, 4]])
    s += `<circle cx="${x}" cy="${y}" r="${r}" fill="${P.accent}" fill-opacity="0.16"/>`;
  const hero = items[0];
  s += rtlText(1144, 318, `${hero.name}؛ فقط ${fa(hero.display)} نفر`, { size: 42, color: P.ink });
  s += rtlText(1144, 362, "کم‌جمعیت‌ترین شهرستان کشور", { size: 27, weight: 400, color: P.muted });
  const xs = [1020, 800, 580, 360, 150];
  items.forEach((it, i) => {
    const x = xs[i], big = i === 0;
    const hw = big ? 46 : 32, hh = big ? 34 : 24;
    const col = big ? P.warmDark : P.muted;
    if (big) s += `<circle cx="${x}" cy="${baseline - hh / 2}" r="40" fill="none" stroke="${P.warm}" stroke-width="4" stroke-dasharray="7 7"/>`;
    s += `<path d="M${x - hw / 2 - 5},${baseline - hh} L${x},${baseline - hh - 16} L${x + hw / 2 + 5},${baseline - hh} Z" fill="${col}"/>`;
    s += `<rect x="${x - hw / 2}" y="${baseline - hh}" width="${hw}" height="${hh}" fill="${col}"/>`;
    s += rtlText(x, baseline + 40, it.name, { size: 29, anchor: "middle" });
    s += rtlText(x, baseline + 72, `${fa(it.display)} نفر`, { size: 22, weight: 400, color: P.muted, anchor: "middle" });
  });
  return s;
}

// RNK-003 — two giant bars: Tehran vs Ilam (23×), the sliver IS the story.
function chart003(a) {
  const t = a.top_items[0], b = a.bottom_items[0];
  const baseline = 520;
  let s = ground(baseline);
  // Tehran (right in RTL)
  s += `<rect x="776" y="272" width="308" height="${baseline - 272}" rx="14" fill="${P.accent}"/>`;
  s += rtlText(930, 250, `${fa("13.3")} میلیون نفر`, { size: 34, color: P.accent, anchor: "middle" });
  s += rtlText(930, baseline + 48, t.name, { size: 40, anchor: "middle" });
  // Ilam sliver (left)
  s += `<rect x="116" y="${baseline - 14}" width="308" height="14" rx="7" fill="${P.orange}"/>`;
  s += rtlText(270, 430, b.name, { size: 36, anchor: "middle" });
  s += rtlText(270, 472, `${fa("580")} هزار نفر`, { size: 27, color: P.orange, anchor: "middle" });
  s += gapPill(600, 368, "۲۳ برابر", "اختلاف");
  return s;
}

// RNK-004 — density as dot fields: two 1-km² tiles, crowded vs empty.
function chart004(a) {
  const t = a.top_items[0], b = a.bottom_items[0];
  const size = 252, y0 = 240;
  let s = "";
  const dots = (x, y, cols, rows, color) => {
    let d = "";
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++)
      d += `<circle cx="${x + 26 + c * ((size - 52) / (cols - 1))}" cy="${y + 26 + r * ((size - 52) / (rows - 1))}" r="8.5" fill="${color}"/>`;
    return d;
  };
  s += `<rect x="1144" y="${y0}" width="0" height="0" fill="none"/>`;
  // dense tile (right)
  s += `<rect x="${1144 - size}" y="${y0}" width="${size}" height="${size}" rx="18" fill="${P.blueSoft}" stroke="${P.accent}" stroke-width="3"/>`;
  s += dots(1144 - size, y0, 10, 9, P.accent);
  s += rtlText(1144 - size / 2, y0 + size + 52, `${t.name} · ${fa(trimNum(t.display))}`, { size: 36, anchor: "middle" });
  // sparse tile (left)
  s += `<rect x="56" y="${y0}" width="${size}" height="${size}" rx="18" fill="${P.orangeSoft}" stroke="${P.orange}" stroke-width="3"/>`;
  for (const [dx, dy] of [[52, 48], [150, 84], [96, 150], [205, 180], [60, 210], [185, 40]])
    s += `<circle cx="${56 + dx}" cy="${y0 + dy}" r="8.5" fill="${P.orange}"/>`;
  s += rtlText(56 + size / 2, y0 + size + 52, `${b.name} · ${fa(b.display)}`, { size: 36, anchor: "middle" });
  s += gapPill(600, y0 + size / 2, "۱۹۰ برابر", "تراکم");
  s += rtlText(600, y0 - 20, "نفر در کیلومترمربع", { size: 24, weight: 400, color: P.muted, anchor: "middle" });
  return s;
}

// RNK-005 — pictogram: one square = one county, stacked per province.
function chart005(a) {
  const items = a.items.slice(0, 3);
  const baseline = 512, sq = 32, gap = 7, cols = 6;
  const gw = cols * sq + (cols - 1) * gap;
  const totalW = items.length * gw + (items.length - 1) * 150;
  let right = 1144;
  let s = ground(baseline);
  items.forEach((it, i) => {
    const rows = Math.ceil(it.value / cols);
    const h = rows * (sq + gap) - gap;
    const x0 = right - gw;
    for (let n = 0; n < it.value; n++) {
      const c = n % cols, r = Math.floor(n / cols);
      const x = x0 + c * (sq + gap);
      const y = baseline - h + r * (sq + gap);
      s += `<rect x="${x}" y="${y}" width="${sq}" height="${sq}" rx="7" fill="${P.accentSoft[i]}"/>`;
    }
    s += rtlText(x0 + gw / 2, baseline + 42, it.name, { size: 32, anchor: "middle" });
    s += rtlText(x0 + gw / 2, baseline + 76, `${fa(it.value)} شهرستان`, { size: 24, weight: 400, color: i === 0 ? P.accent : P.muted, anchor: "middle" });
    right = x0 - 150;
  });
  return s;
}

const CHARTS = { "RNK-001": chart001, "RNK-002": chart002, "RNK-003": chart003, "RNK-004": chart004, "RNK-005": chart005 };

function svgFor(art) {
  const chart = CHARTS[art.id];
  if (!chart) throw new Error(`No featured chart for ${art.id} yet`);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  <rect width="1200" height="675" fill="${P.bg}"/>
  <circle cx="1120" cy="60" r="190" fill="${P.accent}" fill-opacity="0.05"/>
  <circle cx="70" cy="620" r="170" fill="${P.warm}" fill-opacity="0.05"/>
  ${header(art)}
  ${chart(art)}
  ${footer(art)}
  </svg>`;
}

async function main() {
  const arg = process.argv.find((v) => v.startsWith("--ids="));
  const ids = arg ? arg.slice("--ids=".length).split(",").filter(Boolean) : ["RNK-001", "RNK-002", "RNK-003", "RNK-004", "RNK-005"];
  const articles = loadArticles();
  const pngs = [];
  for (const id of ids) {
    const art = articles.get(id);
    if (!art) throw new Error(`Article ${id} not found in infographic batch JSONs`);
    const svg = svgFor(art);
    const png = await sharp(Buffer.from(svg)).png().toBuffer();
    fs.writeFileSync(path.join(OUT, `${id}-cover.png`), png);
    const webp = await sharp(png).webp({ quality: 90 }).toBuffer();
    fs.writeFileSync(path.join(OUT, `${id}-cover.webp`), webp);
    pngs.push({ id, png });
    console.log(id, "webp", webp.length, "png", png.length);
  }
  // Contact sheet: full samples (600px cells) + specs tile + 300px thumbnail strip.
  const cellW = 600, cellH = 338, gap = 14, pad = 20;
  const sheetW = pad * 2 + cellW * 2 + gap;
  const sheetH = pad * 2 + cellH * 3 + gap * 2 + 230;
  const comps = [];
  for (let i = 0; i < pngs.length; i++) {
    const resized = await sharp(pngs[i].png).resize(cellW, cellH).png().toBuffer();
    comps.push({ input: resized, left: pad + (i % 2) * (cellW + gap), top: pad + Math.floor(i / 2) * (cellH + gap) });
  }
  const specTile = `<svg xmlns="http://www.w3.org/2000/svg" width="${cellW}" height="${cellH}">
    <rect width="${cellW}" height="${cellH}" fill="${P.ink}"/>
    ${rtlText(cellW - 36, 84, "تصویر شاخص RNK — نمونه‌های ۱ تا ۵", { size: 33, color: "#FFFFFF" })}
    ${rtlText(cellW - 36, 136, "ساده و مینیمال · یک نمودار گرافیکی مرتبط با موضوع", { size: 24, weight: 400, color: "#CBD5E1" })}
    ${rtlText(cellW - 36, 176, "سایز استاندارد: ۱۲۰۰×۶۷۵ · WebP", { size: 24, weight: 400, color: "#CBD5E1" })}
    ${rtlText(cellW - 36, 214, "مناسب تصویر شاخص و متن مقاله", { size: 24, weight: 400, color: "#CBD5E1" })}
    ${rtlText(cellW - 36, 254, "خوانا در بندانگشتی · حداکثر ۳ برچسب داده", { size: 24, weight: 400, color: "#CBD5E1" })}
    ${rtlText(cellW - 36, 302, "پس از تأیید: تکمیل برای هر ۱۰۰ مقاله", { size: 24, color: P.warm })}
  </svg>`;
  comps.push({ input: Buffer.from(specTile), left: pad + cellW + gap, top: pad + 2 * (cellH + gap) });
  // thumbnail strip: each cover shrunk to ~236px wide (smaller than the
  // site's cards) — the legibility stress-test the owner asked for.
  const thumbW = 236, thumbH = 133;
  const thumbY = pad + 3 * (cellH + gap) - gap + 22;
  for (let i = 0; i < pngs.length; i++) {
    const t = await sharp(pngs[i].png).resize(thumbW, thumbH).png().toBuffer();
    const step = (sheetW - pad * 2 - 5 * thumbW) / 4;
    comps.push({ input: t, left: Math.round(pad + i * (thumbW + step)), top: thumbY + 36 });
  }
  const sheet = await sharp({ create: { width: sheetW, height: sheetH, channels: 4, background: "#E8E4D8" } })
    .composite(comps).png().toBuffer();
  fs.writeFileSync(path.join(OUT, "contact-sheet.png"), sheet);
  console.log("contact-sheet.png", sheet.length);
}

main().catch((e) => { console.error(e); process.exit(1); });

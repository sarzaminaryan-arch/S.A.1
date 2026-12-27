#!/usr/bin/env node
/**
 * Sarzamin Aryan — Reusable Production Vector Infographic Engine
 * Usage: node tools/infographics/render_batch.mjs <data.json> <out-subdir>
 * Renders 4 sizes per article: featured (1200×675), instagram (1080×1350), shorts (1080×1920), serp_thumb (600×450)
 *
 * Verified HarfBuzz/Pango/librsvg 2.63 rules:
 *  - SVG 2 RTL anchor flip: visual "end" -> "start", visual "start" -> "end"
 *  - Pure numbers/units/percentages rendered via ltrNum() with direction="ltr"
 *  - Inline prose percentages converted via pctWord() ("درصد")
 *  - Persian digits via fa() on all badges/notes/titles/numbers
 */

import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const sharp = require("/tmp/sh/node_modules/sharp");

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const DATA_FILE = path.resolve(ROOT, process.argv[2] || "tools/infographics/batch3-data.json");
const OUT_NAME = process.argv[3] || "batch-3";
const DATA = JSON.parse(fs.readFileSync(DATA_FILE, "utf8"));
const OUT_DIR = path.join(ROOT, "deliverables/ranking-infographics", OUT_NAME);
const PREVIEW_DIR = `/tmp/sa-info-${OUT_NAME}-previews`;

fs.mkdirSync(OUT_DIR, { recursive: true });
fs.mkdirSync(PREVIEW_DIR, { recursive: true });
process.env.FONTCONFIG_FILE = "/tmp/sa-fonts/fonts.conf";

const FA_DIGITS = ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹"];
function fa(val) {
  return String(val)
    .replaceAll("-", "−")
    .replaceAll(",", "٬")
    .replace(/\.(?=\d)/g, "٫")
    .replace(/\d/g, (d) => FA_DIGITS[Number(d)]);
}
function pctWord(s) {
  return fa(s).replace(/[%٪]/g, " درصد");
}
function esc(s) {
  return String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}
function hasArabic(s) {
  // Match Persian/Arabic LETTERS only — NOT Persian digits (U+06F0–U+06F9) or decimal separator (U+066B)!
  return /[\u0621-\u064A\u0671-\u06D3\u06EE-\u06EF\u06FA-\u06FF]/.test(String(s));
}
function hexToRgb(hex) {
  const h = hex.replace("#", "");
  return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
}
function lum(hex) {
  const [r, g, b] = hexToRgb(hex).map((v) => {
    const s = v / 255;
    return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
function contrastRatio(a, b) {
  const la = lum(a), lb = lum(b);
  return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
}

function rtlText(x, y, text, { size = 24, weight = 700, color = "#fff", font = "Vazirmatn", anchor = "end", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  const svgAnchor = anchor === "end" ? "start" : anchor === "start" ? "end" : "middle";
  return `<text x="${x}" y="${y}" font-family="${font}, Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${svgAnchor}" direction="rtl" unicode-bidi="isolate">${esc(text)}</text>`;
}
function ltrNum(x, y, text, { size = 22, weight = 700, color = "#fff", font = "Vazirmatn", anchor = "start", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  const s = String(text);
  // librsvg 2.63 ignores direction="ltr" for AN digits next to "−" / "°C"; emit two <text> nodes if negative
  if (s.startsWith("−") && anchor === "start") {
    const rest = s.slice(1);
    const dx = Math.round(size * 0.58);
    return `<text x="${x}" y="${y}" font-family="${font}, Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="start">−</text><text x="${x + dx}" y="${y}" font-family="${font}, Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="start" direction="ltr" unicode-bidi="isolate">${esc(rest)}</text>`;
  }
  return `<text x="${x}" y="${y}" font-family="${font}, Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${anchor}" direction="ltr" unicode-bidi="isolate">${esc(s)}</text>`;
}
function smartVal(x, y, val, opts) {
  const txt = fa(val);
  return hasArabic(txt) ? rtlText(x, y, txt, opts) : ltrNum(x, y, txt, { ...opts, font: "Vazirmatn" });
}
function rankTxt(it) {
  return it.tied ? `=${fa(it.rank)}` : fa(it.rank);
}

const ICONS = {
  city: (c) => `<path d="M3 21h18M5 21V7l6-3v17M11 21V11h8v10M8 10h.01M8 14h.01M14 14h.01M14 17h.01" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  scale: (c) => `<path d="M12 3v18M5 7h14M5 7l-3 7h6l-3-7ZM19 7l-3 7h6l-3-7ZM8 21h8" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  map: (c) => `<path d="M9 18 3 21V6l6-3 6 3 6-3v15l-6 3-6-3ZM9 3v15M15 6v15" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  trend: (c) => `<path d="m22 7-8.5 8.5-5-5L2 17M16 7h6v6" stroke="${c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  users: (c) => `<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75" stroke="${c}" stroke-width="2" stroke-linecap="round" fill="none"/>`,
  drop: (c) => `<path d="M12 2.7 5.6 11a7 7 0 1 0 12.8 0L12 2.7Z" stroke="${c}" stroke-width="2" fill="${c}" fill-opacity="0.22"/>`,
  snow: (c) => `<path d="M12 2v20M2 12h20M4.93 4.93l14.14 14.14M19.07 4.93 4.93 19.07" stroke="${c}" stroke-width="2" stroke-linecap="round"/>`,
  flame: (c) => `<path d="M12 22c4 0 7-3 7-7 0-3-2-5-3-7-.5 2-2 3-3 3 0-4-2-7-4-9 0 4-4 6-4 13 0 4 3 7 7 7Z" stroke="${c}" stroke-width="2" fill="${c}" fill-opacity="0.22"/>`,
  briefcase: (c) => `<rect x="3" y="7" width="18" height="13" rx="2" stroke="${c}" stroke-width="2" fill="none"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" stroke="${c}" stroke-width="2" fill="none"/>`,
  mountain: (c) => `<path d="m8 3 4 8 5-5 5 15H2L8 3Z" stroke="${c}" stroke-width="2" stroke-linejoin="round" fill="${c}" fill-opacity="0.18"/>`,
  trophy: (c) => `<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18M4 22h16M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22M18 2H6v7a6 6 0 0 0 12 0V2Z" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
};
function icon(name, x, y, size, color) {
  return `<g transform="translate(${x},${y}) scale(${(size / 24).toFixed(3)})">${(ICONS[name] || ICONS.trophy)(color)}</g>`;
}

const logoLightPath = path.join(ROOT, "wp-content/themes/sarzaminaryan-child/assets/img/logo-light-480.webp");
const logoDarkPath = path.join(ROOT, "wp-content/themes/sarzaminaryan-child/assets/img/logo-dark-600.webp");
async function loadLogos() {
  const light = await sharp(logoLightPath).resize({ height: 52 }).png().toBuffer();
  const dark = await sharp(logoDarkPath).resize({ height: 52 }).png().toBuffer();
  const lm = await sharp(light).metadata();
  const dm = await sharp(dark).metadata();
  return {
    light: { w: lm.width, h: lm.height, b64: light.toString("base64") },
    dark: { w: dm.width, h: dm.height, b64: dark.toString("base64") },
  };
}

function bg(p, id, idx) {
  const shapes = [
    `<circle cx="110" cy="100" r="240" fill="${p.accent}" fill-opacity="0.06"/><circle cx="1080" cy="590" r="250" fill="${p.accent2}" fill-opacity="0.06"/>`,
    `<path d="M0,0 L220,0 L0,220 Z" fill="${p.accent}" fill-opacity="0.05"/><circle cx="1060" cy="560" r="240" fill="${p.accent2}" fill-opacity="0.06"/>`,
    `<rect x="-80" y="340" width="380" height="380" rx="90" transform="rotate(24 110 530)" fill="${p.accent}" fill-opacity="0.06"/><circle cx="1050" cy="120" r="220" fill="${p.accent2}" fill-opacity="0.05"/>`,
    `<circle cx="600" cy="-140" r="340" fill="${p.accent}" fill-opacity="0.05"/><circle cx="600" cy="820" r="300" fill="${p.accent2}" fill-opacity="0.05"/>`,
  ][idx % 4];
  return `<defs><linearGradient id="bg_${id}" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="${p.bg1}"/><stop offset="100%" stop-color="${p.bg2}"/></linearGradient></defs><rect width="1200" height="675" fill="url(#bg_${id})"/>${shapes}`;
}

function header(W, p, a, titleSize = 34) {
  const f = a.font || "Vazirmatn";
  const bStr = fa(a.badge);
  const bw = Math.min(440, bStr.length * 9.5 + 48);
  return `
  <rect x="${W - 44 - bw}" y="30" width="${bw}" height="30" rx="15" fill="${p.accent}" fill-opacity="0.14" stroke="${p.accent}" stroke-opacity="0.45"/>
  ${rtlText(W - 44 - bw / 2, 50, bStr, { size: 13, weight: 700, color: p.accent, anchor: "middle" })}
  ${icon(a.icon, 44, 32, 30, p.accent)}
  ${rtlText(W - 44, 110, a.title, { size: titleSize, weight: 700, color: p.text, font: f, anchor: "end" })}
  ${rtlText(W - 44, 143, a.subtitle, { size: 16.5, weight: 400, color: p.muted, anchor: "end" })}`;
}

function footer(W, H, p, logo, sourceText, compact = false) {
  const pad = compact ? 22 : 44;
  const footY = H - (compact ? 20 : 28);
  const logoH = compact ? 24 : 34;
  const logoW = Math.round((logo.w / logo.h) * logoH);
  const lineY = H - (compact ? 46 : 60);
  return `
  <line x1="${pad}" y1="${lineY}" x2="${W - pad}" y2="${lineY}" stroke="${p.stroke}" stroke-width="1" stroke-opacity="0.8"/>
  <image x="${pad}" y="${footY - logoH + 6}" width="${logoW}" height="${logoH}" href="data:image/png;base64,${logo.b64}"/>
  <text x="${pad + logoW + 10}" y="${footY}" font-family="Vazirmatn, sans-serif" font-size="${compact ? 11 : 13}" font-weight="700" fill="${p.muted}" text-anchor="start">sarzaminaryan.ir</text>
  ${compact ? rtlText(W - pad, footY, "سرزمین آریان", { size: 12, weight: 700, color: p.muted, anchor: "end" }) : rtlText(W - pad, footY, fa(sourceText), { size: 12.5, weight: 400, color: p.muted, anchor: "end" })}`;
}

/* Archetype 1: hero_bars */
function arch_hero_bars(a, logo, idx) {
  const p = a.palette, f = a.font;
  const maxAbs = Math.max(...a.items.map((x) => Math.abs(x.value)));
  const rowStep = Math.floor(404 / a.items.length);
  const rowH = Math.min(42, rowStep - 6);
  let rows = "";
  a.items.forEach((it, i) => {
    const y = 178 + i * rowStep;
    const bw = Math.round(Math.max(0.12, Math.abs(it.value) / maxAbs) * 410);
    const isTop = i === 0;
    rows += `
    <rect x="328" y="${y}" width="828" height="${rowH}" rx="11" fill="${p.card}" stroke="${isTop ? p.accent : p.stroke}" stroke-width="${isTop ? 2 : 1}"/>
    <rect x="${428 + (410 - bw)}" y="${y + Math.round(rowH / 2) - 6}" width="${bw}" height="12" rx="6" fill="${isTop ? p.accent : p.accent2}" fill-opacity="${isTop ? 1 : 0.85 - i * 0.04}"/>
    <circle cx="1132" cy="${y + rowH / 2}" r="13" fill="${isTop ? p.accent : p.bg2}" stroke="${isTop ? p.accent : p.stroke}"/>
    ${ltrNum(1132, y + rowH / 2 + 5, rankTxt(it), { size: 12, weight: 700, color: isTop ? (a.theme === "dark" ? p.bg1 : "#fff") : p.text, anchor: "middle" })}
    ${rtlText(1108, y + rowH / 2 + 5, it.name, { size: a.items.length <= 8 ? 19 : 16, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${it.sub ? rtlText(976, y + rowH / 2 + 5, it.sub, { size: 11.5, weight: 400, color: p.muted, anchor: "end" }) : ""}
    ${smartVal(346, y + rowH / 2 + 6, it.display, { size: 16, weight: 700, color: isTop ? p.accent : p.text, anchor: "start" })}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bg(p, a.id, idx)}${header(1200, p, a, 35)}
  <rect x="44" y="178" width="256" height="400" rx="22" fill="${p.card}" stroke="${p.accent}" stroke-width="2"/>
  ${icon(a.icon, 144, 214, 56, p.accent)}
  ${rtlText(172, 304, a.hero_label, { size: 14, weight: 700, color: p.accent, anchor: "middle" })}
  ${rtlText(172, 356, a.hero_name, { size: a.hero_name.length > 9 ? 26 : 34, weight: 700, color: p.text, font: f, anchor: "middle" })}
  ${smartVal(172, 418, a.hero_value, { size: 36, weight: 700, color: p.accent2, anchor: "middle" })}
  ${rtlText(172, 452, a.hero_unit, { size: 13.5, weight: 400, color: p.muted, anchor: "middle" })}
  ${rows}${footer(1200, 675, p, logo, a.source)}</svg>`;
}

/* Archetype 2: split_versus */
function arch_split_versus(a, logo, idx) {
  const p = a.palette, f = a.font;
  const maxAll = Math.max(...[...a.top_items, ...a.bottom_items].map((x) => Math.abs(x.value)));
  const renderCol = (items, xBase, colColor, isRight) => items.map((it, i) => {
    const y = 248 + i * 62;
    const bw = Math.round(Math.max(0.06, Math.abs(it.value) / maxAll) * 200);
    return `
    <circle cx="${xBase + 494}" cy="${y + 20}" r="14" fill="${colColor}" fill-opacity="0.14" stroke="${colColor}"/>
    ${ltrNum(xBase + 494, y + 25, rankTxt(it), { size: 12.5, weight: 700, color: colColor, anchor: "middle" })}
    ${rtlText(xBase + 468, y + 26, it.name, { size: it.name.length > 14 ? 15.5 : 18, weight: 700, color: p.text, font: f, anchor: "end" })}
    <rect x="${xBase + 22 + (200 - bw)}" y="${y + 12}" width="${Math.max(12, bw)}" height="14" rx="7" fill="${colColor}"/>
    ${smartVal(xBase + 222, y + 46, it.display, { size: 14, weight: 700, color: colColor, anchor: "end" })}`;
  }).join("");
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bg(p, a.id, idx)}${header(1200, p, a, 33)}
  <rect x="622" y="176" width="534" height="384" rx="22" fill="${p.card}" stroke="${p.stroke}" stroke-width="1.4"/>
  <rect x="622" y="176" width="534" height="48" rx="22" fill="${p.accent}" fill-opacity="0.12"/>
  ${rtlText(1130, 207, a.left_label, { size: 18, weight: 700, color: p.accent, font: f, anchor: "end" })}
  ${renderCol(a.top_items, 622, p.accent, true)}
  <rect x="44" y="176" width="534" height="384" rx="22" fill="${p.card}" stroke="${p.stroke}" stroke-width="1.4"/>
  <rect x="44" y="176" width="534" height="48" rx="22" fill="${p.accent2}" fill-opacity="0.12"/>
  ${rtlText(552, 207, a.right_label, { size: 18, weight: 700, color: p.accent2, font: f, anchor: "end" })}
  ${renderCol(a.bottom_items, 44, p.accent2, false)}
  <rect x="270" y="568" width="660" height="34" rx="17" fill="${p.accent}" fill-opacity="0.14" stroke="${p.accent}" stroke-opacity="0.45"/>
  ${rtlText(600, 590, pctWord(a.gap_note), { size: 13.5, weight: 700, color: a.theme === "dark" ? p.accent : p.text, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source)}</svg>`;
}

/* Archetype 3: pill_grid (2×5 card matrix) */
function arch_pill_grid(a, logo, idx) {
  const p = a.palette, f = a.font;
  const maxAbs = Math.max(...a.items.map((x) => Math.abs(x.value)));
  let cards = "";
  a.items.forEach((it, i) => {
    const col = i < 5 ? 1 : 0;
    const row = i % 5;
    const x = col === 1 ? 614 : 44;
    const y = 178 + row * 76;
    const bw = Math.round(Math.max(0.14, Math.abs(it.value) / maxAbs) * 498);
    const isTop = i === 0;
    cards += `
    <rect x="${x}" y="${y}" width="542" height="64" rx="16" fill="${p.card}" stroke="${isTop ? p.accent : p.stroke}" stroke-width="${isTop ? 2 : 1.2}"/>
    <rect x="${x + 22 + (498 - bw)}" y="${y + 50}" width="${bw}" height="5" rx="2.5" fill="${isTop ? p.accent : p.accent2}" fill-opacity="0.9"/>
    <circle cx="${x + 506}" cy="${y + 27}" r="16" fill="${isTop ? p.accent : p.bg2}" stroke="${isTop ? p.accent : p.stroke}"/>
    ${ltrNum(x + 506, y + 33, rankTxt(it), { size: 13, weight: 700, color: isTop ? (a.theme === "dark" ? p.bg1 : "#fff") : p.text, anchor: "middle" })}
    ${rtlText(x + 478, y + 28, it.name, { size: 19, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${it.sub ? rtlText(x + 478, y + 44, it.sub, { size: 11.5, weight: 400, color: p.muted, anchor: "end" }) : ""}
    ${smartVal(x + 22, y + 33, it.display, { size: 20, weight: 700, color: isTop ? p.accent : p.text, anchor: "start" })}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bg(p, a.id, idx)}${header(1200, p, a, 34)}${cards}
  <rect x="260" y="564" width="680" height="34" rx="17" fill="${p.accent}" fill-opacity="0.14" stroke="${p.accent}" stroke-opacity="0.45"/>
  ${rtlText(600, 586, pctWord(a.gap_note), { size: 13.5, weight: 700, color: a.theme === "dark" ? p.accent : p.text, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source)}</svg>`;
}

/* Archetype 4: stepped_bars */
function arch_stepped_bars(a, logo, idx) {
  const p = a.palette, f = a.font;
  const n = a.items.length;
  const step = Math.floor(380 / n);
  const bh = Math.min(38, step - 6);
  let rows = "";
  a.items.forEach((it, i) => {
    const y = 178 + i * step;
    const barW = Math.round(920 - i * (430 / Math.max(1, n - 1)));
    const x = 1156 - barW;
    const isTop = i === 0;
    rows += `
    <rect x="${x}" y="${y}" width="${barW}" height="${bh}" rx="12" fill="${p.card}" stroke="${isTop ? p.accent : p.stroke}" stroke-width="${isTop ? 2 : 1.1}"/>
    <rect x="${x}" y="${y}" width="8" height="${bh}" rx="4" fill="${isTop ? p.accent : p.accent2}"/>
    <circle cx="1132" cy="${y + bh / 2}" r="12" fill="${isTop ? p.accent : p.bg2}" stroke="${p.accent}" stroke-opacity="0.5"/>
    ${ltrNum(1132, y + bh / 2 + 5, rankTxt(it), { size: 12, weight: 700, color: isTop ? (a.theme === "dark" ? p.bg1 : "#fff") : p.text, anchor: "middle" })}
    ${rtlText(1108, y + bh / 2 + 5, it.name, { size: 17.5, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${it.sub ? rtlText(960, y + bh / 2 + 5, it.sub, { size: 11.5, weight: 400, color: p.muted, anchor: "end" }) : ""}
    ${smartVal(x + 22, y + bh / 2 + 6, it.display, { size: 16.5, weight: 700, color: isTop ? p.accent : p.accent2, anchor: "start" })}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bg(p, a.id, idx)}${header(1200, p, a, 32)}${rows}
  <rect x="240" y="566" width="720" height="32" rx="16" fill="${p.accent2}" fill-opacity="0.14" stroke="${p.accent2}" stroke-opacity="0.45"/>
  ${rtlText(600, 587, pctWord(a.gap_note), { size: 13.5, weight: 700, color: a.theme === "dark" ? p.accent2 : p.text, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source)}</svg>`;
}

/* Archetype 5: podium_list (Top 3 Olympic podium on right + rest stacked on left) */
function arch_podium_list(a, logo, idx) {
  const p = a.palette, f = a.font;
  const [r1, r2, r3, ...rest] = a.items;
  const pod = `
  <rect x="598" y="328" width="160" height="224" rx="18" fill="${p.card}" stroke="${p.accent2}" stroke-width="1.6"/>
  <circle cx="678" cy="318" r="22" fill="${p.accent2}"/>
  ${ltrNum(678, 325, rankTxt(r2), { size: 17, weight: 700, color: a.theme === "dark" ? p.bg1 : "#fff", anchor: "middle" })}
  ${rtlText(678, 382, r2.name, { size: 22, weight: 700, color: p.text, font: f, anchor: "middle" })}
  ${r2.sub ? rtlText(678, 408, r2.sub, { size: 12, weight: 400, color: p.muted, anchor: "middle" }) : ""}
  ${smartVal(678, 476, r2.display, { size: 28, weight: 700, color: p.accent2, anchor: "middle" })}

  <rect x="774" y="254" width="196" height="298" rx="22" fill="${p.accent}" fill-opacity="0.16" stroke="${p.accent}" stroke-width="2.5"/>
  <circle cx="872" cy="242" r="28" fill="${p.accent}"/>
  ${icon("trophy", 856, 226, 32, a.theme === "dark" ? p.bg1 : "#fff")}
  ${rtlText(872, 316, r1.name, { size: r1.name.length > 9 ? 25 : 32, weight: 700, color: p.text, font: f, anchor: "middle" })}
  ${r1.sub ? rtlText(872, 346, r1.sub, { size: 13, weight: 400, color: p.muted, anchor: "middle" }) : ""}
  ${smartVal(872, 430, r1.display, { size: 36, weight: 700, color: p.accent, anchor: "middle" })}

  <rect x="986" y="364" width="166" height="188" rx="18" fill="${p.card}" stroke="${p.stroke}" stroke-width="1.6"/>
  <circle cx="1069" cy="354" r="21" fill="${p.text}"/>
  ${ltrNum(1069, 361, rankTxt(r3), { size: 16, weight: 700, color: a.theme === "dark" ? p.bg1 : "#fff", anchor: "middle" })}
  ${rtlText(1069, 414, r3.name, { size: 21, weight: 700, color: p.text, font: f, anchor: "middle" })}
  ${r3.sub ? rtlText(1069, 440, r3.sub, { size: 12, weight: 400, color: p.muted, anchor: "middle" }) : ""}
  ${smartVal(1069, 498, r3.display, { size: 25, weight: 700, color: p.text, anchor: "middle" })}`;

  const step = Math.floor(330 / Math.max(1, rest.length));
  const rh = Math.min(68, step - 8);
  const cards = rest.map((it, i) => {
    const y = 222 + i * step;
    return `
    <rect x="44" y="${y}" width="516" height="${rh}" rx="14" fill="${p.card}" stroke="${p.stroke}" stroke-width="1.2"/>
    <circle cx="526" cy="${y + rh / 2}" r="15" fill="${p.bg2}" stroke="${p.accent}" stroke-opacity="0.5"/>
    ${ltrNum(526, y + rh / 2 + 5, rankTxt(it), { size: 13, weight: 700, color: p.accent, anchor: "middle" })}
    ${rtlText(498, y + rh / 2 + 5, it.name, { size: 17.5, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${it.sub ? rtlText(338, y + rh / 2 + 5, it.sub, { size: 12, weight: 400, color: p.muted, anchor: "end" }) : ""}
    ${smartVal(68, y + rh / 2 + 6, it.display, { size: 18, weight: 700, color: p.accent, anchor: "start" })}`;
  }).join("");

  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bg(p, a.id, idx)}${header(1200, p, a, 34)}${cards}${pod}
  <rect x="280" y="566" width="640" height="32" rx="16" fill="${p.accent}" fill-opacity="0.14" stroke="${p.accent}" stroke-opacity="0.4"/>
  ${rtlText(600, 587, pctWord(a.gap_note), { size: 13.5, weight: 700, color: a.theme === "dark" ? p.accent : p.text, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source)}</svg>`;
}

/* Archetype 6: vertical_cols (Sea-level hanging bars for negative values!) */
function arch_vertical_cols(a, logo, idx) {
  const p = a.palette, f = a.font;
  const maxAbs = Math.max(...a.items.map((x) => Math.abs(x.value)));
  const seaY = 264;
  const maxDepth = 230;
  let cols = "";
  a.items.forEach((it, i) => {
    const x = 1094 - i * 102;
    const h = Math.round((Math.abs(it.value) / maxAbs) * maxDepth);
    const isTop = i < 2;
    cols += `
    <rect x="${x - 28}" y="${seaY}" width="56" height="${h}" rx="8" fill="${isTop ? p.accent : p.accent2}" fill-opacity="${isTop ? 0.92 : 0.72}"/>
    ${ltrNum(x, seaY + h + 22, fa(it.display), { size: 13.5, weight: 700, color: isTop ? p.accent : p.accent2, anchor: "middle" })}
    ${rtlText(x, seaY - 34, it.name, { size: 12.5, weight: 700, color: p.text, font: f, anchor: "middle" })}
    ${it.sub ? rtlText(x, seaY - 16, it.sub, { size: 10.5, weight: 400, color: p.muted, anchor: "middle" }) : ""}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bg(p, a.id, idx)}${header(1200, p, a, 35)}
  <rect x="44" y="182" width="1112" height="372" rx="22" fill="${p.card}" stroke="${p.stroke}"/>
  <line x1="74" y1="${seaY}" x2="1126" y2="${seaY}" stroke="${p.accent}" stroke-width="2.5" stroke-dasharray="8,6"/>
  ${rtlText(76, seaY - 60, "سطح دریا (۰ متر)", { size: 12.5, weight: 700, color: p.accent, anchor: "start" })}
  ${cols}
  <rect x="240" y="566" width="720" height="32" rx="16" fill="${p.accent}" fill-opacity="0.14" stroke="${p.accent}" stroke-opacity="0.45"/>
  ${rtlText(600, 587, pctWord(a.gap_note), { size: 13.5, weight: 700, color: p.accent, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source)}</svg>`;
}

const ARCHETYPES = {
  hero_bars: arch_hero_bars,
  split_versus: arch_split_versus,
  pill_grid: arch_pill_grid,
  stepped_bars: arch_stepped_bars,
  podium_list: arch_podium_list,
  vertical_cols: arch_vertical_cols,
};

function svgVertical(a, logo, W, H) {
  const p = a.palette, f = a.font || "Vazirmatn";
  const isShorts = H > 1600;
  const pad = 64;
  const yStart = isShorts ? 386 : 288;
  const list = a.items
    ? a.items.slice(0, isShorts ? 10 : 8)
    : [...a.top_items.map((x) => ({ ...x, grp: "top" })), ...a.bottom_items.map((x) => ({ ...x, grp: "bot" }))];
  const rowSpace = Math.floor((H - yStart - 175) / list.length);
  const rowH = Math.min(isShorts ? 108 : 92, rowSpace - 12);
  const maxAbs = Math.max(...list.map((x) => Math.abs(x.value)));

  const body = list.map((it, i) => {
    const y = yStart + i * rowSpace;
    const isAlt = it.grp === "bot" || it.value < 0;
    const col = isAlt ? p.accent2 : p.accent;
    const barMax = W - pad * 2 - 48;
    const bw = Math.round(Math.max(0.1, Math.abs(it.value) / maxAbs) * barMax);
    const isHero = i === 0;
    const rk = rankTxt(it);
    return `
    <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="${rowH}" rx="20" fill="${p.card}" stroke="${isHero ? col : p.stroke}" stroke-width="${isHero ? 2.5 : 1.2}"/>
    <rect x="${pad + 24 + (barMax - bw)}" y="${y + rowH - 16}" width="${bw}" height="7" rx="3.5" fill="${col}" fill-opacity="0.9"/>
    <circle cx="${W - pad - 44}" cy="${y + rowH / 2 - 4}" r="22" fill="${col}" fill-opacity="${isHero ? 1 : 0.16}"/>
    ${ltrNum(W - pad - 44, y + rowH / 2 + 3, rk, { size: rk.length > 2 ? 13 : 19, weight: 700, color: isHero ? (a.theme === "dark" ? p.bg1 : "#fff") : col, anchor: "middle" })}
    ${rtlText(W - pad - 82, it.sub ? y + rowH / 2 - 12 : y + rowH / 2 + 4, it.name, { size: isShorts ? 29 : 24, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${it.sub ? rtlText(W - pad - 82, y + rowH / 2 + 13, it.sub, { size: 15, weight: 400, color: p.muted, anchor: "end" }) : ""}
    ${smartVal(pad + 28, y + rowH / 2 + 5, it.display, { size: isShorts ? 29 : 24, weight: 700, color: col, anchor: "start" })}`;
  }).join("");

  const bStr = fa(a.badge);
  const bw = Math.min(560, bStr.length * 12.5 + 56);
  const footY = H - 56, logoH = 44, logoW = Math.round((logo.w / logo.h) * logoH);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs><linearGradient id="vb_${a.id}_${H}" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="${p.bg1}"/><stop offset="100%" stop-color="${p.bg2}"/></linearGradient></defs>
  <rect width="${W}" height="${H}" fill="url(#vb_${a.id}_${H})"/>
  <rect x="${W - pad - bw}" y="${isShorts ? 108 : 66}" width="${bw}" height="44" rx="22" fill="${p.accent}" fill-opacity="0.18" stroke="${p.accent}" stroke-opacity="0.5"/>
  ${rtlText(W - pad - bw / 2, isShorts ? 137 : 95, bStr, { size: 18, weight: 700, color: p.accent, anchor: "middle" })}
  ${rtlText(W - pad, isShorts ? 232 : 174, a.title, { size: isShorts ? 48 : 40, weight: 700, color: p.text, font: f, anchor: "end" })}
  ${rtlText(W - pad, isShorts ? 290 : 226, a.subtitle, { size: isShorts ? 24 : 20, weight: 400, color: p.muted, anchor: "end" })}
  <line x1="${pad}" y1="${yStart - 22}" x2="${W - pad}" y2="${yStart - 22}" stroke="${p.accent}" stroke-opacity="0.5" stroke-width="2"/>
  ${body}
  <line x1="${pad}" y1="${H - 118}" x2="${W - pad}" y2="${H - 118}" stroke="${p.stroke}" stroke-width="1.5"/>
  <image x="${pad}" y="${footY - logoH + 8}" width="${logoW}" height="${logoH}" href="data:image/png;base64,${logo.b64}"/>
  <text x="${pad + logoW + 14}" y="${footY}" font-family="Vazirmatn, sans-serif" font-size="20" font-weight="700" fill="${p.muted}" text-anchor="start">sarzaminaryan.ir</text>
  ${rtlText(W - pad, footY, isShorts ? "سرزمین آریان | ذخیره کن" : fa(a.source).replace("منبع: ", ""), { size: 15.5, weight: 700, color: p.muted, anchor: "end" })}</svg>`;
}

function svgThumb(a, logo) {
  const p = a.palette, f = a.font || "Vazirmatn";
  const top3 = (a.items || a.top_items).slice(0, 3);
  const maxAbs = Math.max(...top3.map((x) => Math.abs(x.value)));
  const rows = top3.map((it, i) => {
    const y = 186 + i * 58;
    const bw = Math.round(Math.max(0.12, Math.abs(it.value) / maxAbs) * 190);
    return `
    <rect x="30" y="${y}" width="540" height="46" rx="12" fill="${p.card}" stroke="${i === 0 ? p.accent : p.stroke}" stroke-width="${i === 0 ? 2 : 1}"/>
    <rect x="${44 + (190 - bw)}" y="${y + 18}" width="${bw}" height="10" rx="5" fill="${i === 0 ? p.accent : p.accent2}"/>
    ${rtlText(550, y + 30, `${rankTxt(it)}. ${it.name}`, { size: 17.5, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${smartVal(250, y + 30, it.display, { size: 16.5, weight: 700, color: i === 0 ? p.accent : p.text, anchor: "start" })}`;
  }).join("");
  const bStr = fa(a.badge);
  const bw = Math.min(300, bStr.length * 7.8 + 30);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="450" viewBox="0 0 600 450">
  <defs><linearGradient id="tb_${a.id}" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="${p.bg1}"/><stop offset="100%" stop-color="${p.bg2}"/></linearGradient></defs>
  <rect width="600" height="450" fill="url(#tb_${a.id})"/>
  <rect x="${570 - bw}" y="26" width="${bw}" height="28" rx="14" fill="${p.accent}" fill-opacity="0.2"/>
  ${rtlText(570 - bw / 2, 45, bStr, { size: 11.5, weight: 700, color: p.accent, anchor: "middle" })}
  ${rtlText(570, 108, a.title, { size: 24, weight: 700, color: p.text, font: f, anchor: "end" })}
  ${rtlText(570, 144, a.subtitle, { size: 13.5, weight: 400, color: p.muted, anchor: "end" })}
  ${rows}${footer(600, 450, p, logo, "", true)}</svg>`;
}

async function main() {
  const logos = await loadLogos();
  const manifest = [];
  for (let i = 0; i < DATA.articles.length; i++) {
    const a = DATA.articles[i];
    const logo = a.theme === "dark" ? logos.light : logos.dark;
    const c1 = contrastRatio(a.palette.text, a.palette.card);
    const c2 = contrastRatio(a.palette.muted, a.palette.bg1);
    const sub = path.join(OUT_DIR, a.id);
    fs.mkdirSync(sub, { recursive: true });
    const featFn = ARCHETYPES[a.layout];
    const jobs = [
      { key: "featured", w: 1200, h: 675, svg: featFn(a, logo, i) },
      { key: "instagram", w: 1080, h: 1350, svg: svgVertical(a, logo, 1080, 1350) },
      { key: "shorts", w: 1080, h: 1920, svg: svgVertical(a, logo, 1080, 1920) },
      { key: "serp_thumb", w: 600, h: 450, svg: svgThumb(a, logo) },
    ];
    const files = {};
    for (const j of jobs) {
      const outPath = path.join(sub, `${a.id}-${j.key}-${j.w}x${j.h}.webp`);
      await sharp(Buffer.from(j.svg), { density: 96 }).resize(j.w, j.h).webp({ quality: 86, effort: 5 }).toFile(outPath);
      files[j.key] = { path: path.relative(ROOT, outPath), width: j.w, height: j.h, bytes: fs.statSync(outPath).size };
      if (j.key === "featured") await sharp(outPath).png().toFile(path.join(PREVIEW_DIR, `${a.id}-featured.png`));
    }
    manifest.push({
      id: a.id, layout: a.layout, theme: a.theme, font: a.font, data_file: a.data_file,
      contrast_text_card: Number(c1.toFixed(2)), contrast_muted_bg: Number(c2.toFixed(2)),
      logo_variant: a.theme === "dark" ? "light" : "dark", files,
    });
    console.log(`Rendered ${a.id} (${a.layout}, ${a.theme}, WCAG=${c1.toFixed(2)}/${c2.toFixed(2)})`);
  }
  fs.writeFileSync(path.join(OUT_DIR, "manifest.json"), JSON.stringify({ schema: "sa-infographic-manifest/1", batch: OUT_NAME, count: manifest.length, items: manifest }, null, 2));
  console.log(`\nDone: ${manifest.length * 4} WebPs written to ${OUT_DIR}`);
}
main().catch((e) => { console.error(e); process.exit(1); });

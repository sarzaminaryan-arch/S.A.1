#!/usr/bin/env node
/**
 * Sarzamin Aryan — Batch 2 Vector Infographic Engine (10 distinct designs × 4 sizes = 40 WebPs)
 * Sharp 0.35.6 (librsvg 2.63 + Pango 1.58 + HarfBuzz 15.2 + FriBidi 1.0)
 *
 * All RTL, bidi, anchor, font, logo, and contrast rules verified in Batch 1 Pilot.
 */

import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const sharp = require("/tmp/sh/node_modules/sharp");

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const DATA = JSON.parse(fs.readFileSync(path.join(ROOT, "tools/infographics/batch2-data.json"), "utf8"));
const OUT_DIR = path.join(ROOT, "deliverables/ranking-infographics/batch-2");
const PREVIEW_DIR = "/tmp/sa-info-batch2-previews";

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

// Verified SVG 2 + librsvg 2.63 RTL anchor helper:
// visual "end" (right-aligned at x) -> text-anchor="start" in direction="rtl"
// visual "start" (left-aligned at x) -> text-anchor="end"   in direction="rtl"
function rtlText(x, y, text, { size = 24, weight = 700, color = "#fff", font = "Vazirmatn", anchor = "end", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  const svgAnchor = anchor === "end" ? "start" : anchor === "start" ? "end" : "middle";
  return `<text x="${x}" y="${y}" font-family="${font}, Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${svgAnchor}" direction="rtl" unicode-bidi="isolate">${esc(text)}</text>`;
}
function ltrNum(x, y, text, { size = 22, weight = 700, color = "#fff", font = "Vazirmatn", anchor = "start", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  return `<text x="${x}" y="${y}" font-family="${font}, Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${anchor}" direction="ltr" unicode-bidi="isolate">${esc(text)}</text>`;
}

const ICONS = {
  city: (c) => `<path d="M3 21h18M5 21V7l6-3v17M11 21V11h8v10M8 10h.01M8 14h.01M14 14h.01M14 17h.01" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  scale: (c) => `<path d="M12 3v18M5 7h14M5 7l-3 7h6l-3-7ZM19 7l-3 7h6l-3-7ZM8 21h8" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  map: (c) => `<path d="M9 18 3 21V6l6-3 6 3 6-3v15l-6 3-6-3ZM9 3v15M15 6v15" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  trend: (c) => `<path d="m22 7-8.5 8.5-5-5L2 17M16 7h6v6" stroke="${c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  users: (c) => `<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75" stroke="${c}" stroke-width="2" stroke-linecap="round" fill="none"/>`,
  drop: (c) => `<path d="M12 2.7 5.6 11a7 7 0 1 0 12.8 0L12 2.7Z" stroke="${c}" stroke-width="2" fill="${c}" fill-opacity="0.22"/>`,
  sun: (c) => `<circle cx="12" cy="12" r="4" stroke="${c}" stroke-width="2" fill="${c}" fill-opacity="0.25"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41" stroke="${c}" stroke-width="2" stroke-linecap="round"/>`,
  mountain: (c) => `<path d="m8 3 4 8 5-5 5 15H2L8 3Z" stroke="${c}" stroke-width="2" stroke-linejoin="round" fill="${c}" fill-opacity="0.18"/>`,
  trophy: (c) => `<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18M4 22h16M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22M18 2H6v7a6 6 0 0 0 12 0V2Z" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
};
function icon(name, x, y, size, color) {
  const fn = ICONS[name] || ICONS.city;
  return `<g transform="translate(${x},${y}) scale(${(size / 24).toFixed(3)})">${fn(color)}</g>`;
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

function bgBase(p, id, variant = 0) {
  const shapes = [
    `<circle cx="120" cy="110" r="240" fill="${p.accent}" fill-opacity="0.06"/><circle cx="1090" cy="590" r="260" fill="${p.accent2}" fill-opacity="0.06"/>`,
    `<path d="M0,0 L210,0 L0,210 Z" fill="${p.accent}" fill-opacity="0.05"/><circle cx="1060" cy="560" r="240" fill="${p.accent2}" fill-opacity="0.06"/>`,
    `<rect x="-80" y="340" width="380" height="380" rx="90" transform="rotate(25 110 530)" fill="${p.accent}" fill-opacity="0.06"/><circle cx="1050" cy="120" r="220" fill="${p.accent2}" fill-opacity="0.05"/>`,
    `<circle cx="600" cy="-140" r="340" fill="${p.accent}" fill-opacity="0.05"/><circle cx="600" cy="820" r="320" fill="${p.accent2}" fill-opacity="0.05"/>`,
  ][variant % 4];
  return `
  <defs>
    <linearGradient id="bg_${id}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${p.bg1}"/>
      <stop offset="100%" stop-color="${p.bg2}"/>
    </linearGradient>
    <linearGradient id="g_${id}" x1="100%" y1="0%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="${p.accent}"/>
      <stop offset="100%" stop-color="${p.accent2}"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="675" fill="url(#bg_${id})"/>
  ${shapes}`;
}

function header(W, p, a, { titleSize = 35, subSize = 17 } = {}) {
  const f = a.font || "Vazirmatn";
  const badgeStr = fa(a.badge);
  const bw = Math.min(430, badgeStr.length * 9.5 + 48);
  return `
  <rect x="${W - 44 - bw}" y="32" width="${bw}" height="30" rx="15" fill="${p.accent}" fill-opacity="0.14" stroke="${p.accent}" stroke-opacity="0.45" stroke-width="1"/>
  ${rtlText(W - 44 - bw / 2, 52, badgeStr, { size: 13, weight: 700, color: p.accent, font: "Vazirmatn", anchor: "middle" })}
  ${icon(a.icon, 44, 34, 30, p.accent)}
  ${rtlText(W - 44, 112, a.title, { size: titleSize, weight: 700, color: p.text, font: f, anchor: "end" })}
  ${rtlText(W - 44, 144, a.subtitle, { size: subSize, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "end" })}`;
}

function footer(W, H, p, logo, sourceText, { compact = false } = {}) {
  const pad = compact ? 22 : 44;
  const footY = H - (compact ? 20 : 28);
  const logoH = compact ? 24 : 34;
  const logoW = Math.round((logo.w / logo.h) * logoH);
  const lineY = H - (compact ? 46 : 60);
  return `
  <line x1="${pad}" y1="${lineY}" x2="${W - pad}" y2="${lineY}" stroke="${p.stroke}" stroke-width="1" stroke-opacity="0.8"/>
  <image x="${pad}" y="${footY - logoH + 6}" width="${logoW}" height="${logoH}" href="data:image/png;base64,${logo.b64}"/>
  <text x="${pad + logoW + 10}" y="${footY}" font-family="Vazirmatn, sans-serif" font-size="${compact ? 11 : 13}" font-weight="700" fill="${p.muted}" text-anchor="start">sarzaminaryan.ir</text>
  ${compact ? rtlText(W - pad, footY, "سرزمین آریان", { size: 12, weight: 700, color: p.muted, anchor: "end" }) : rtlText(W - pad, footY, sourceText, { size: 13, weight: 400, color: p.muted, anchor: "end" })}`;
}

/* ===== 1. RNK-002: Compact 2-Column County Pills + Hero Card ===== */
function feat_RNK002(a, logo) {
  const p = a.palette;
  const maxV = a.items[a.items.length - 1].value;
  let cards = "";
  a.items.forEach((it, i) => {
    const col = i < 5 ? 1 : 0; // right column = 0..4, left = 5..9
    const row = i % 5;
    const x = col === 1 ? 746 : 330;
    const y = 178 + row * 82;
    const barW = Math.round((it.value / maxV) * 356);
    const isMin = i === 0;
    cards += `
    <rect x="${x}" y="${y}" width="400" height="70" rx="16" fill="${p.card}" stroke="${isMin ? p.accent : p.stroke}" stroke-width="${isMin ? 2 : 1.2}"/>
    <rect x="${x + 22 + (356 - barW)}" y="${y + 56}" width="${Math.max(26, barW)}" height="5" rx="2.5" fill="${isMin ? p.accent : p.accent2}" fill-opacity="0.9"/>
    <circle cx="${x + 362}" cy="${y + 28}" r="16" fill="${isMin ? p.accent : p.bg2}" stroke="${isMin ? p.accent : p.stroke}"/>
    ${ltrNum(x + 362, y + 34, fa(it.rank), { size: 11, weight: 700, color: isMin ? p.bg1 : p.text, anchor: "middle" })}
    ${rtlText(x + 338, y + 29, it.name, { size: 20, weight: 700, color: p.text, anchor: "end" })}
    ${rtlText(x + 338, y + 48, it.sub, { size: 12, weight: 400, color: p.muted, anchor: "end" })}
    ${ltrNum(x + 22, y + 34, fa(it.display), { size: 20, weight: 700, color: isMin ? p.accent : p.text, anchor: "start" })}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgBase(p, a.id, 0)}
  ${header(1200, p, a)}
  <rect x="44" y="178" width="256" height="398" rx="22" fill="${p.card}" stroke="${p.accent}" stroke-opacity="0.55" stroke-width="1.8"/>
  ${icon("city", 144, 214, 56, p.accent)}
  ${rtlText(172, 304, a.hero_label, { size: 14, weight: 700, color: p.accent, anchor: "middle" })}
  ${rtlText(172, 354, a.hero_name, { size: 38, weight: 700, color: p.text, anchor: "middle" })}
  ${ltrNum(172, 412, fa(a.hero_value), { size: 38, weight: 700, color: p.accent2, anchor: "middle" })}
  ${rtlText(172, 444, a.hero_unit, { size: 17, weight: 400, color: p.muted, anchor: "middle" })}
  <line x1="84" y1="474" x2="260" y2="474" stroke="${p.stroke}"/>
  ${rtlText(172, 514, fa(a.hero_note), { size: 14, weight: 700, color: p.muted, anchor: "middle" })}
  ${cards}
  ${footer(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===== 2. RNK-003: Dual Share Columns ===== */
function feat_RNK003(a, logo) {
  const p = a.palette;
  const f = a.font;
  const maxTop = a.top_items[0].value;
  let right = "", left = "";
  a.top_items.forEach((it, i) => {
    const y = 248 + i * 62;
    const bw = Math.round((it.value / maxTop) * 235);
    right += `
    <circle cx="1116" cy="${y + 20}" r="14" fill="${p.accent}" fill-opacity="0.14" stroke="${p.accent}"/>
    ${ltrNum(1116, y + 25, fa(it.rank), { size: 13, weight: 700, color: p.accent, anchor: "middle" })}
    ${rtlText(1090, y + 26, it.name, { size: 20, weight: 700, color: p.text, font: f, anchor: "end" })}
    <rect x="${648 + (235 - bw)}" y="${y + 12}" width="${Math.max(18, bw)}" height="14" rx="7" fill="${p.accent}"/>
    ${rtlText(883, y + 46, pctWord(it.extra), { size: 12, weight: 400, color: p.muted, anchor: "end" })}
    ${ltrNum(648, y + 46, fa(it.display), { size: 14, weight: 700, color: p.accent, anchor: "start" })}`;
  });
  const maxBot = a.bottom_items[a.bottom_items.length - 1].value;
  a.bottom_items.forEach((it, i) => {
    const y = 248 + i * 62;
    const bw = Math.round((it.value / maxBot) * 200);
    left += `
    <circle cx="534" cy="${y + 20}" r="14" fill="${p.accent2}" fill-opacity="0.14" stroke="${p.accent2}"/>
    ${ltrNum(534, y + 25, fa(it.rank), { size: 13, weight: 700, color: p.accent2, anchor: "middle" })}
    ${rtlText(508, y + 26, it.name, { size: 18, weight: 700, color: p.text, font: f, anchor: "end" })}
    <rect x="${66 + (200 - bw)}" y="${y + 12}" width="${Math.max(24, bw)}" height="14" rx="7" fill="${p.accent2}"/>
    ${rtlText(266, y + 46, pctWord(it.extra), { size: 12, weight: 400, color: p.muted, anchor: "end" })}
    ${ltrNum(66, y + 46, fa(it.display), { size: 14, weight: 700, color: p.accent2, anchor: "start" })}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgBase(p, a.id, 1)}
  ${header(1200, p, a, { titleSize: 33 })}
  <rect x="622" y="176" width="534" height="384" rx="22" fill="${p.card}" stroke="${p.stroke}" stroke-width="1.4"/>
  <rect x="622" y="176" width="534" height="50" rx="22" fill="${p.accent}" fill-opacity="0.1"/>
  ${rtlText(1130, 208, a.left_label, { size: 18, weight: 700, color: p.accent, font: f, anchor: "end" })}
  ${right}
  <rect x="44" y="176" width="534" height="384" rx="22" fill="${p.card}" stroke="${p.stroke}" stroke-width="1.4"/>
  <rect x="44" y="176" width="534" height="50" rx="22" fill="${p.accent2}" fill-opacity="0.1"/>
  ${rtlText(552, 208, a.right_label, { size: 18, weight: 700, color: p.accent2, font: f, anchor: "end" })}
  ${left}
  <rect x="360" y="568" width="480" height="34" rx="17" fill="${p.text}"/>
  ${rtlText(600, 590, fa(a.gap_note), { size: 14, weight: 700, color: "#ffffff", anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===== 3. RNK-006: True Proportional Area Squares! ===== */
function feat_RNK006(a, logo) {
  const p = a.palette;
  const maxSq = 88;
  const maxA = a.top_items[0].value;
  let tops = "", bots = "";
  a.top_items.forEach((it, i) => {
    const s = Math.max(24, Math.round(Math.sqrt(it.value / maxA) * maxSq));
    const cx = 1094 - i * 104;
    const cy = 328;
    tops += `
    <rect x="${cx - s / 2}" y="${cy - s / 2}" width="${s}" height="${s}" rx="12" fill="${p.accent}" fill-opacity="${0.92 - i * 0.14}" stroke="${p.text}" stroke-opacity="0.25"/>
    ${rtlText(cx, 414, it.name, { size: i === 0 ? 15 : 14, weight: 700, color: p.text, anchor: "middle" })}
    ${ltrNum(cx, 438, fa(it.display), { size: 14, weight: 700, color: p.accent, anchor: "middle" })}
    ${rtlText(cx, 456, "کیلومترمربع", { size: 11, weight: 400, color: p.muted, anchor: "middle" })}`;
  });
  a.bottom_items.forEach((it, i) => {
    const s = Math.max(18, Math.round(Math.sqrt(it.value / maxA) * maxSq));
    const cx = 508 - i * 100;
    const cy = 326;
    bots += `
    <rect x="${cx - s / 2}" y="${cy - s / 2}" width="${s}" height="${s}" rx="7" fill="${p.accent2}" fill-opacity="${0.95 - i * 0.12}" stroke="${p.text}" stroke-opacity="0.25"/>
    ${rtlText(cx, 414, it.name, { size: 13, weight: 700, color: p.text, anchor: "middle" })}
    ${ltrNum(cx, 438, fa(it.display), { size: 14, weight: 700, color: p.accent2, anchor: "middle" })}
    ${rtlText(cx, 456, "کیلومترمربع", { size: 11, weight: 400, color: p.muted, anchor: "middle" })}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgBase(p, a.id, 2)}
  ${header(1200, p, a, { titleSize: 34 })}
  <rect x="614" y="182" width="542" height="330" rx="22" fill="${p.card}" stroke="${p.accent}" stroke-opacity="0.35"/>
  ${rtlText(1130, 222, a.left_label, { size: 20, weight: 700, color: p.accent, anchor: "end" })}
  ${rtlText(1130, 246, "مربع‌ها به مقیاس واقعی مساحت رسم شده‌اند", { size: 12, weight: 400, color: p.muted, anchor: "end" })}
  ${tops}
  <rect x="44" y="182" width="542" height="330" rx="22" fill="${p.card}" stroke="${p.accent2}" stroke-opacity="0.35"/>
  ${rtlText(560, 222, a.right_label, { size: 20, weight: 700, color: p.accent2, anchor: "end" })}
  ${rtlText(560, 246, "در همان مقیاس واقعی نسبت به سیستان و بلوچستان", { size: 12, weight: 400, color: p.muted, anchor: "end" })}
  ${bots}
  <rect x="330" y="540" width="540" height="40" rx="20" fill="${p.accent}" fill-opacity="0.14" stroke="${p.accent}" stroke-opacity="0.5"/>
  ${rtlText(600, 566, fa(a.gap_note), { size: 16, weight: 700, color: p.accent, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===== 4. RNK-007: Diverging Growth Bars (Positive vs Negative!) ===== */
function feat_RNK007(a, logo) {
  const p = a.palette;
  const cx = 600;
  const scale = 98; // px per 1%
  let rows = "";
  const all = [...a.top_items, ...a.bottom_items];
  all.forEach((it, i) => {
    const y = 204 + i * 35;
    const val = it.value;
    const bw = Math.max(8, Math.round(Math.abs(val) * scale));
    const isPos = i < 5;
    const isNeg = val < 0;
    const col = isNeg ? p.accent2 : isPos ? p.accent : "#64748b";
    if (isPos) {
      rows += `
      <rect x="${cx}" y="${y}" width="${bw}" height="24" rx="6" fill="${col}"/>
      ${ltrNum(cx + bw + 12, y + 18, fa(it.display), { size: 15, weight: 700, color: col, anchor: "start" })}
      ${rtlText(1136, y + 18, `${fa(it.rank)}. ${it.name}`, { size: 17, weight: 700, color: p.text, anchor: "end" })}`;
    } else {
      const bx = isNeg ? cx - bw : cx;
      rows += `
      <rect x="${bx}" y="${y}" width="${bw}" height="24" rx="6" fill="${col}"/>
      ${ltrNum(isNeg ? bx - 12 : cx + bw + 12, y + 18, fa(it.display), { size: 15, weight: 700, color: col, anchor: isNeg ? "end" : "start" })}
      ${rtlText(64, y + 18, `${fa(it.rank)}. ${it.name}`, { size: 17, weight: 700, color: p.text, anchor: "start" })}`;
    }
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgBase(p, a.id, 3)}
  ${header(1200, p, a, { titleSize: 34 })}
  <rect x="44" y="176" width="1112" height="390" rx="22" fill="${p.card}" stroke="${p.stroke}" stroke-width="1.5"/>
  <line x1="${cx}" y1="192" x2="${cx}" y2="548" stroke="${p.text}" stroke-width="2" stroke-opacity="0.5"/>
  ${rtlText(cx + 12, 558, "رشد مثبت (+)", { size: 12, weight: 700, color: p.accent, anchor: "start" })}
  ${rtlText(cx - 12, 558, "رشد منفی (−)", { size: 12, weight: 700, color: p.accent2, anchor: "end" })}
  <line x1="64" y1="378" x2="1136" y2="378" stroke="${p.stroke}" stroke-dasharray="6,6"/>
  ${rows}
  <rect x="330" y="574" width="540" height="30" rx="15" fill="${p.accent2}" fill-opacity="0.12" stroke="${p.accent2}" stroke-opacity="0.4"/>
  ${rtlText(600, 594, a.gap_note, { size: 13, weight: 700, color: p.accent2, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===== 5. RNK-008: Stepped Pyramid (Household Size) ===== */
function feat_RNK008(a, logo) {
  const p = a.palette;
  const f = a.font;
  const minV = 3.2, maxV = 4.05;
  let steps = "";
  a.items.forEach((it, i) => {
    const y = 180 + i * 47;
    const pct = (it.value - minV) / (maxV - minV);
    const barW = Math.round(280 + pct * 620);
    const x = 1156 - barW;
    const isTop = i === 0;
    steps += `
    <rect x="${x}" y="${y}" width="${barW}" height="38" rx="12" fill="${p.card}" stroke="${isTop ? p.accent : p.stroke}" stroke-width="${isTop ? 2 : 1.1}"/>
    <rect x="${x}" y="${y}" width="8" height="38" rx="4" fill="${isTop ? p.accent : p.accent2}"/>
    <circle cx="1132" cy="${y + 19}" r="12" fill="${isTop ? p.accent : p.bg2}" stroke="${p.accent}" stroke-opacity="0.5"/>
    ${ltrNum(1132, y + 24, fa(it.rank), { size: 13, weight: 700, color: isTop ? p.bg1 : p.text, font: "Vazirmatn", anchor: "middle" })}
    ${rtlText(1108, y + 25, it.name, { size: 19, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${ltrNum(x + 22, y + 26, `${fa(it.display)} نفر`, { size: 18, weight: 700, color: isTop ? p.accent : p.accent2, font: "Vazirmatn", anchor: "start" })}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgBase(p, a.id, 0)}
  ${header(1200, p, a, { titleSize: 36 })}
  ${steps}
  <rect x="44" y="564" width="460" height="34" rx="17" fill="${p.accent2}" fill-opacity="0.14" stroke="${p.accent2}" stroke-opacity="0.5"/>
  ${rtlText(274, 586, fa(a.gap_note), { size: 14, weight: 700, color: p.accent2, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===== 6. RNK-052: Vertical Rainfall Columns ===== */
function feat_RNK052(a, logo) {
  const p = a.palette;
  const maxV = 1050;
  const baseLine = 496;
  const maxH = 224;
  let cols = "";
  const all = [...a.top_items, ...a.bottom_items];
  all.forEach((it, i) => {
    const isWet = i < 5;
    const x = isWet ? 1052 - i * 106 : 494 - (i - 5) * 100;
    const h = Math.max(16, Math.round((it.value / maxV) * maxH));
    const col = isWet ? p.accent : p.accent2;
    cols += `
    <rect x="${x - 28}" y="${baseLine - h}" width="56" height="${h}" rx="10" fill="${col}" fill-opacity="${isWet ? 0.9 - i * 0.08 : 0.9}"/>
    ${ltrNum(x, baseLine - h - 10, fa(it.display), { size: 14, weight: 700, color: col, anchor: "middle" })}
    ${rtlText(x, baseLine + 24, it.name.replace(" و ", " و\n").split("\n")[0], { size: 13, weight: 700, color: p.text, anchor: "middle" })}
    ${it.name.includes(" و ") ? rtlText(x, baseLine + 40, it.name.split(" و ")[1], { size: 11, weight: 700, color: p.muted, anchor: "middle" }) : ""}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgBase(p, a.id, 1)}
  ${header(1200, p, a, { titleSize: 34 })}
  <rect x="44" y="180" width="1112" height="370" rx="22" fill="${p.card}" stroke="${p.stroke}"/>
  ${rtlText(1126, 214, `${a.left_label} (میلی‌متر)`, { size: 16, weight: 700, color: p.accent, anchor: "end" })}
  ${rtlText(74, 214, `${a.right_label} (میلی‌متر)`, { size: 16, weight: 700, color: p.accent2, anchor: "start" })}
  <line x1="600" y1="200" x2="600" y2="520" stroke="${p.stroke}" stroke-dasharray="6,6"/>
  <line x1="74" y1="${baseLine}" x2="1126" y2="${baseLine}" stroke="${p.stroke}" stroke-width="2"/>
  ${cols}
  <rect x="380" y="564" width="440" height="34" rx="17" fill="${p.accent}" fill-opacity="0.14" stroke="${p.accent}" stroke-opacity="0.45"/>
  ${rtlText(600, 586, fa(a.gap_note), { size: 15, weight: 700, color: p.accent, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===== 7. RNK-053: Sunburst Hero + Solar Index Bars ===== */
function feat_RNK053(a, logo) {
  const p = a.palette;
  const maxV = a.items[0].value;
  let rows = "";
  a.items.forEach((it, i) => {
    const y = 186 + i * 48;
    const bw = Math.round(((it.value - 5.2) / (maxV - 5.2)) * 450 + 90);
    const isTop = i === 0;
    rows += `
    <rect x="364" y="${y}" width="792" height="40" rx="12" fill="${p.card}" stroke="${isTop ? p.accent : p.stroke}" stroke-width="${isTop ? 2 : 1}"/>
    <rect x="${452 + (460 - Math.min(460, bw))}" y="${y + 13}" width="${Math.min(460, bw)}" height="14" rx="7" fill="${isTop ? p.accent : "#ea580c"}" fill-opacity="${isTop ? 1 : 0.78 - i * 0.06}"/>
    ${ltrNum(1130, y + 26, fa(it.rank), { size: 15, weight: 700, color: isTop ? p.accent : p.muted, anchor: "middle" })}
    ${rtlText(1108, y + 26, it.name, { size: 18, weight: 700, color: p.text, anchor: "end" })}
    ${ltrNum(382, y + 26, fa(it.display), { size: 18, weight: 700, color: isTop ? p.accent : p.text, anchor: "start" })}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgBase(p, a.id, 2)}
  ${header(1200, p, a, { titleSize: 36 })}
  <rect x="44" y="186" width="292" height="378" rx="22" fill="${p.card}" stroke="${p.accent}" stroke-width="2"/>
  <circle cx="190" cy="276" r="56" fill="${p.accent}" fill-opacity="0.14"/>
  <circle cx="190" cy="276" r="36" fill="${p.accent}" fill-opacity="0.28"/>
  ${icon("sun", 162, 248, 56, p.accent)}
  ${rtlText(190, 368, a.hero_label, { size: 14, weight: 700, color: p.accent, anchor: "middle" })}
  ${rtlText(190, 412, a.hero_name, { size: 28, weight: 700, color: p.text, anchor: "middle" })}
  ${ltrNum(190, 464, fa(a.hero_value), { size: 42, weight: 700, color: p.accent, anchor: "middle" })}
  ${ltrNum(190, 492, a.hero_unit, { size: 16, weight: 700, color: p.muted, anchor: "middle" })}
  ${rtlText(190, 536, fa(a.hero_note), { size: 13, weight: 700, color: p.accent2, anchor: "middle" })}
  ${rows}
  ${footer(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===== 8. RNK-054: Semi-Circle Arc Gauges + Duel Lists ===== */
function arcPath(cx, cy, r, pct) {
  const angle = Math.PI * (1 - pct);
  const x = cx + r * Math.cos(angle);
  const y = cy - r * Math.sin(angle);
  return `M ${cx - r} ${cy} A ${r} ${r} 0 0 1 ${x.toFixed(1)} ${y.toFixed(1)}`;
}
function feat_RNK054(a, logo) {
  const p = a.palette;
  const gTop = a.top_items[0], gBot = a.bottom_items[0];
  let right = "", left = "";
  a.top_items.forEach((it, i) => {
    const y = 374 + i * 38;
    right += `
    ${rtlText(1126, y, `${fa(it.rank)}. ${it.name}`, { size: 18, weight: 700, color: p.text, anchor: "end" })}
    ${ltrNum(648, y, fa(it.display), { size: 18, weight: 700, color: p.accent, anchor: "start" })}
    <line x1="648" y1="${y + 10}" x2="1126" y2="${y + 10}" stroke="${p.stroke}" stroke-opacity="0.6"/>`;
  });
  a.bottom_items.forEach((it, i) => {
    const y = 374 + i * 38;
    left += `
    ${rtlText(552, y, `${fa(it.rank)}. ${it.name}`, { size: 18, weight: 700, color: p.text, anchor: "end" })}
    ${ltrNum(74, y, fa(it.display), { size: 18, weight: 700, color: p.accent2, anchor: "start" })}
    <line x1="74" y1="${y + 10}" x2="552" y2="${y + 10}" stroke="${p.stroke}" stroke-opacity="0.6"/>`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgBase(p, a.id, 3)}
  ${header(1200, p, a, { titleSize: 34 })}
  <rect x="622" y="176" width="534" height="384" rx="22" fill="${p.card}" stroke="${p.stroke}"/>
  ${rtlText(889, 212, a.left_label, { size: 18, weight: 700, color: p.accent, anchor: "middle" })}
  <path d="M 801 312 A 88 88 0 0 1 977 312" fill="none" stroke="${p.stroke}" stroke-width="18" stroke-linecap="round"/>
  <path d="${arcPath(889, 312, 88, gTop.value / 100)}" fill="none" stroke="${p.accent}" stroke-width="18" stroke-linecap="round"/>
  ${ltrNum(889, 304, fa(gTop.display), { size: 30, weight: 700, color: p.accent, anchor: "middle" })}
  ${rtlText(889, 334, gTop.name, { size: 18, weight: 700, color: p.text, anchor: "middle" })}
  ${right}

  <rect x="44" y="176" width="534" height="384" rx="22" fill="${p.card}" stroke="${p.stroke}"/>
  ${rtlText(311, 212, a.right_label, { size: 18, weight: 700, color: p.accent2, anchor: "middle" })}
  <path d="M 223 312 A 88 88 0 0 1 399 312" fill="none" stroke="${p.stroke}" stroke-width="18" stroke-linecap="round"/>
  <path d="${arcPath(311, 312, 88, gBot.value / 100)}" fill="none" stroke="${p.accent2}" stroke-width="18" stroke-linecap="round"/>
  ${ltrNum(311, 304, fa(gBot.display), { size: 30, weight: 700, color: p.accent2, anchor: "middle" })}
  ${rtlText(311, 334, gBot.name, { size: 18, weight: 700, color: p.text, anchor: "middle" })}
  ${left}

  <rect x="330" y="568" width="540" height="34" rx="17" fill="${p.text}"/>
  ${rtlText(600, 590, fa(a.gap_note), { size: 14, weight: 700, color: "#ffffff", anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===== 9. RNK-061: Mountain Skyline Silhouette! ===== */
function feat_RNK061(a, logo) {
  const p = a.palette;
  const f = a.font;
  const base = 516;
  const xStep = 104;
  const startX = 1102;
  const pts = [`${startX + 46},${base}`];
  let labels = "";
  a.items.forEach((it, i) => {
    const cx = startX - i * xStep;
    const h = Math.round(((it.value - 1900) / 700) * 230 + 60);
    const py = base - h;
    pts.push(`${cx},${py}`);
    const stagger = i % 2 === 0 ? 0 : -26;
    labels += `
    <line x1="${cx}" y1="${py}" x2="${cx}" y2="${py - 28 + stagger}" stroke="${i === 0 ? p.accent2 : p.accent}" stroke-width="1.5" stroke-dasharray="3,3"/>
    <circle cx="${cx}" cy="${py}" r="${i === 0 ? 7 : 5}" fill="${i === 0 ? p.accent2 : p.accent}"/>
    ${ltrNum(cx, py - 34 + stagger, fa(it.display), { size: 14, weight: 700, color: i === 0 ? p.accent2 : p.accent, font: "Vazirmatn", anchor: "middle" })}
    ${rtlText(cx, base + 22, it.name, { size: it.name.length > 12 ? 10.5 : 12, weight: 700, color: p.text, font: f, anchor: "middle" })}
    ${rtlText(cx, base + 39, it.sub, { size: 10, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "middle" })}`;
  });
  pts.push(`${startX - 9 * xStep - 46},${base}`);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgBase(p, a.id, 0)}
  ${header(1200, p, a, { titleSize: 36 })}
  <defs>
    <linearGradient id="mtn_${a.id}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="${p.accent}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="${p.accent}" stop-opacity="0.1"/>
    </linearGradient>
  </defs>
  <rect x="44" y="182" width="1112" height="384" rx="22" fill="${p.card}" stroke="${p.stroke}"/>
  <polygon points="${pts.join(" ")}" fill="url(#mtn_${a.id})" stroke="${p.accent}" stroke-width="2.5" stroke-linejoin="round"/>
  <line x1="68" y1="${base}" x2="1132" y2="${base}" stroke="${p.stroke}" stroke-width="2"/>
  ${labels}
  <rect x="310" y="572" width="580" height="32" rx="16" fill="${p.accent2}" fill-opacity="0.14" stroke="${p.accent2}" stroke-opacity="0.45"/>
  ${rtlText(600, 593, a.gap_note, { size: 14, weight: 700, color: p.accent2, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===== 10. RNK-071: World Honors Medal Matrix (ties properly shown as ۳=) ===== */
function feat_RNK071(a, logo) {
  const p = a.palette;
  const top2 = a.items.slice(0, 2);
  const rest = a.items.slice(2);
  let chips = "";
  rest.forEach((it, i) => {
    const col = i % 2 === 0 ? 1 : 0;
    const row = Math.floor(i / 2);
    const x = col === 1 ? 454 : 44;
    const y = 200 + row * 90;
    const rLabel = it.tied ? `=${fa(it.rank)}` : fa(it.rank);
    chips += `
    <rect x="${x}" y="${y}" width="388" height="74" rx="16" fill="${p.card}" stroke="${p.stroke}" stroke-width="1.4"/>
    <circle cx="${x + 344}" cy="${y + 37}" r="20" fill="${p.accent2}" fill-opacity="0.16" stroke="${p.accent2}" stroke-opacity="0.5"/>
    ${ltrNum(x + 344, y + 43, rLabel, { size: 16, weight: 700, color: p.accent2, anchor: "middle" })}
    ${rtlText(x + 312, y + 44, it.name, { size: 21, weight: 700, color: p.text, anchor: "end" })}
    ${rtlText(x + 22, y + 44, fa(it.display), { size: 20, weight: 700, color: p.accent, anchor: "start" })}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgBase(p, a.id, 2)}
  ${header(1200, p, a, { titleSize: 34 })}
  <!-- #1 Gold Showcase -->
  <rect x="872" y="200" width="284" height="170" rx="22" fill="${p.accent}" fill-opacity="0.15" stroke="${p.accent}" stroke-width="2.5"/>
  ${icon("trophy", 994, 218, 40, p.accent)}
  ${rtlText(1014, 294, top2[0].name, { size: 32, weight: 700, color: p.text, anchor: "middle" })}
  ${rtlText(1014, 342, `رتبه ۱  |  ${fa(top2[0].display)}`, { size: 22, weight: 700, color: p.accent, anchor: "middle" })}

  <!-- #2 Silver Showcase -->
  <rect x="872" y="388" width="284" height="156" rx="22" fill="${p.card}" stroke="${p.accent2}" stroke-width="1.8"/>
  ${rtlText(1014, 444, top2[1].name, { size: 30, weight: 700, color: p.text, anchor: "middle" })}
  ${rtlText(1014, 492, `رتبه ۲  |  ${fa(top2[1].display)}`, { size: 20, weight: 700, color: p.accent2, anchor: "middle" })}

  ${chips}
  <rect x="330" y="566" width="540" height="32" rx="16" fill="${p.accent}" fill-opacity="0.12" stroke="${p.accent}" stroke-opacity="0.4"/>
  ${rtlText(600, 587, a.gap_note, { size: 14, weight: 700, color: p.accent, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===== Vertical (Instagram 1080×1350 & Shorts 1080×1920) ===== */
function svgVertical(a, logo, W, H) {
  const p = a.palette;
  const f = a.font || "Vazirmatn";
  const isShorts = H > 1600;
  const pad = 64;
  const titleSize = isShorts ? 52 : 44;
  const subSize = isShorts ? 25 : 21;
  const yStart = isShorts ? 390 : 292;
  const list = a.items
    ? a.items.slice(0, isShorts ? 10 : 8)
    : [...a.top_items.map((x) => ({ ...x, grp: "top" })), ...a.bottom_items.map((x) => ({ ...x, grp: "bot" }))];
  const rowSpace = Math.floor((H - yStart - 175) / list.length);
  const rowH = Math.min(isShorts ? 110 : 94, rowSpace - 12);
  const maxAbs = Math.max(...list.map((x) => Math.abs(x.value)));

  let body = "";
  list.forEach((it, i) => {
    const y = yStart + i * rowSpace;
    const isAlt = it.grp === "bot" || it.value < 0;
    const col = isAlt ? p.accent2 : p.accent;
    const barMax = W - pad * 2 - 48;
    const barW = Math.round(Math.max(0.1, Math.abs(it.value) / maxAbs) * barMax);
    const isHero = i === 0;
    const rk = it.tied ? `=${fa(it.rank)}` : fa(it.rank);
    body += `
    <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="${rowH}" rx="20" fill="${p.card}" stroke="${isHero ? col : p.stroke}" stroke-width="${isHero ? 2.5 : 1.2}"/>
    <rect x="${pad + 24 + (barMax - barW)}" y="${y + rowH - 16}" width="${barW}" height="7" rx="3.5" fill="${col}" fill-opacity="0.9"/>
    <circle cx="${W - pad - 44}" cy="${y + rowH / 2 - 4}" r="22" fill="${col}" fill-opacity="${isHero ? 1 : 0.16}"/>
    ${ltrNum(W - pad - 44, y + rowH / 2 + 3, rk, { size: rk.length > 2 ? 13 : 19, weight: 700, color: isHero ? (a.theme === "dark" ? p.bg1 : "#ffffff") : col, anchor: "middle" })}
    ${rtlText(W - pad - 82, it.sub ? y + rowH / 2 - 12 : y + rowH / 2 + 4, it.name, { size: isShorts ? 30 : 25, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${it.sub ? rtlText(W - pad - 82, y + rowH / 2 + 13, it.sub, { size: 15, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "end" }) : ""}
    ${/[؀-ۿ]/.test(it.display) ? rtlText(pad + 28, y + rowH / 2 + 5, fa(it.display), { size: isShorts ? 28 : 24, weight: 700, color: col, anchor: "start" }) : ltrNum(pad + 28, y + rowH / 2 + 5, fa(it.display), { size: isShorts ? 30 : 25, weight: 700, color: col, font: "Vazirmatn", anchor: "start" })}`;
  });

  const badgeW = Math.min(540, fa(a.badge).length * 12.5 + 56);
  const footY = H - 56;
  const logoH = 44;
  const logoW = Math.round((logo.w / logo.h) * logoH);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs><linearGradient id="vb_${a.id}_${H}" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="${p.bg1}"/><stop offset="100%" stop-color="${p.bg2}"/></linearGradient></defs>
  <rect width="${W}" height="${H}" fill="url(#vb_${a.id}_${H})"/>
  <rect x="${W - pad - badgeW}" y="${isShorts ? 110 : 66}" width="${badgeW}" height="44" rx="22" fill="${p.accent}" fill-opacity="0.18" stroke="${p.accent}" stroke-opacity="0.5"/>
  ${rtlText(W - pad - badgeW / 2, isShorts ? 139 : 95, fa(a.badge), { size: 19, weight: 700, color: p.accent, anchor: "middle" })}
  ${rtlText(W - pad, isShorts ? 236 : 176, a.title, { size: titleSize, weight: 700, color: p.text, font: f, anchor: "end" })}
  ${rtlText(W - pad, isShorts ? 294 : 228, a.subtitle, { size: subSize, weight: 400, color: p.muted, anchor: "end" })}
  <line x1="${pad}" y1="${yStart - 24}" x2="${W - pad}" y2="${yStart - 24}" stroke="${p.accent}" stroke-opacity="0.5" stroke-width="2"/>
  ${body}
  <line x1="${pad}" y1="${H - 118}" x2="${W - pad}" y2="${H - 118}" stroke="${p.stroke}" stroke-width="1.5"/>
  <image x="${pad}" y="${footY - logoH + 8}" width="${logoW}" height="${logoH}" href="data:image/png;base64,${logo.b64}"/>
  <text x="${pad + logoW + 14}" y="${footY}" font-family="Vazirmatn, sans-serif" font-size="20" font-weight="700" fill="${p.muted}" text-anchor="start">sarzaminaryan.ir</text>
  ${rtlText(W - pad, footY, isShorts ? "سرزمین آریان · ذخیره کن" : a.source.replace("منبع: ", ""), { size: 16, weight: 700, color: p.muted, anchor: "end" })}
  </svg>`;
}

/* ===== SERP Thumbnail (600×450, 4:3) ===== */
function svgThumb(a, logo) {
  const p = a.palette;
  const f = a.font || "Vazirmatn";
  const top3 = (a.items || a.top_items).slice(0, 3);
  const maxAbs = Math.max(...top3.map((x) => Math.abs(x.value)));
  let rows = "";
  top3.forEach((it, i) => {
    const y = 186 + i * 58;
    const bw = Math.round(Math.max(0.12, Math.abs(it.value) / maxAbs) * 190);
    rows += `
    <rect x="30" y="${y}" width="540" height="46" rx="12" fill="${p.card}" stroke="${i === 0 ? p.accent : p.stroke}" stroke-width="${i === 0 ? 2 : 1}"/>
    <rect x="${44 + (190 - bw)}" y="${y + 18}" width="${bw}" height="10" rx="5" fill="${i === 0 ? p.accent : p.accent2}"/>
    ${rtlText(550, y + 30, `${fa(it.rank)}. ${it.name}`, { size: 18, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${/[؀-ۿ]/.test(it.display) ? rtlText(250, y + 30, fa(it.display), { size: 16, weight: 700, color: i === 0 ? p.accent : p.text, anchor: "start" }) : ltrNum(250, y + 30, fa(it.display), { size: 17, weight: 700, color: i === 0 ? p.accent : p.text, font: "Vazirmatn", anchor: "start" })}`;
  });
  const bw = Math.min(290, fa(a.badge).length * 7.8 + 30);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="450" viewBox="0 0 600 450">
  <defs><linearGradient id="tb_${a.id}" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="${p.bg1}"/><stop offset="100%" stop-color="${p.bg2}"/></linearGradient></defs>
  <rect width="600" height="450" fill="url(#tb_${a.id})"/>
  <rect x="${570 - bw}" y="26" width="${bw}" height="28" rx="14" fill="${p.accent}" fill-opacity="0.2"/>
  ${rtlText(570 - bw / 2, 45, fa(a.badge), { size: 11.5, weight: 700, color: p.accent, anchor: "middle" })}
  ${rtlText(570, 108, a.title, { size: 25, weight: 700, color: p.text, font: f, anchor: "end" })}
  ${rtlText(570, 144, a.subtitle, { size: 14, weight: 400, color: p.muted, anchor: "end" })}
  ${rows}
  ${footer(600, 450, p, logo, "", { compact: true })}
  </svg>`;
}

const RENDERERS = {
  "RNK-002": feat_RNK002,
  "RNK-003": feat_RNK003,
  "RNK-006": feat_RNK006,
  "RNK-007": feat_RNK007,
  "RNK-008": feat_RNK008,
  "RNK-052": feat_RNK052,
  "RNK-053": feat_RNK053,
  "RNK-054": feat_RNK054,
  "RNK-061": feat_RNK061,
  "RNK-071": feat_RNK071,
};

async function main() {
  const logos = await loadLogos();
  const manifest = [];
  for (const a of DATA.articles) {
    const logo = a.theme === "dark" ? logos.light : logos.dark;
    const c1 = contrastRatio(a.palette.text, a.palette.card);
    const c2 = contrastRatio(a.palette.muted, a.palette.bg1);
    const sub = path.join(OUT_DIR, a.id);
    fs.mkdirSync(sub, { recursive: true });
    const jobs = [
      { key: "featured", w: 1200, h: 675, svg: RENDERERS[a.id](a, logo) },
      { key: "instagram", w: 1080, h: 1350, svg: svgVertical(a, logo, 1080, 1350) },
      { key: "shorts", w: 1080, h: 1920, svg: svgVertical(a, logo, 1080, 1920) },
      { key: "serp_thumb", w: 600, h: 450, svg: svgThumb(a, logo) },
    ];
    const files = {};
    for (const j of jobs) {
      const outPath = path.join(sub, `${a.id}-${j.key}-${j.w}x${j.h}.webp`);
      await sharp(Buffer.from(j.svg), { density: 192 }).resize(j.w, j.h, { kernel: "lanczos3" }).webp({ quality: 92, effort: 5 }).toFile(outPath);
      files[j.key] = { path: path.relative(ROOT, outPath), width: j.w, height: j.h, bytes: fs.statSync(outPath).size };
      if (j.key === "featured") {
        await sharp(outPath).png().toFile(path.join(PREVIEW_DIR, `${a.id}-featured.png`));
      }
    }
    manifest.push({
      id: a.id, layout: a.layout, theme: a.theme, font: a.font, data_file: a.data_file,
      contrast_text_card: Number(c1.toFixed(2)), contrast_muted_bg: Number(c2.toFixed(2)),
      logo_variant: a.theme === "dark" ? "light" : "dark", files,
    });
    console.log(`Rendered ${a.id} (${a.layout}, WCAG=${c1.toFixed(2)}/${c2.toFixed(2)})`);
  }
  fs.writeFileSync(path.join(OUT_DIR, "manifest.json"), JSON.stringify({ schema: "sa-infographic-manifest/1", batch: "batch-2", count: manifest.length, items: manifest }, null, 2));
  console.log(`\nDone: ${manifest.length * 4} WebPs written to ${OUT_DIR}`);
}
main().catch((e) => { console.error(e); process.exit(1); });

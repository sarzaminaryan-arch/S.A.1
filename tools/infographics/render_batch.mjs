#!/usr/bin/env node
/**
 * Sarzamin Aryan — Reusable Production Vector Infographic Engine (v2: Glossy 3D Glassmorphism)
 * Usage: node tools/infographics/render_batch.mjs <data.json> <out-subdir> [--flat]
 * Default from Batch 4+: Glossy 3D Glassmorphism (frosted cards, specular rims, depth shadows, 3D orbs & glossy bars).
 * Renders 4 sizes per article: featured (1200×675), instagram (1080×1350), shorts (1080×1920), serp_thumb (600×450)
 *
 * Verified HarfBuzz/Pango/librsvg 2.63 rules:
 *  - SVG 2 RTL anchor flip: visual "end" -> "start", visual "start" -> "end"
 *  - hasArabic() matches Persian/Arabic LETTERS only — NOT Persian digits (U+06F0–U+06F9)
 *  - Leading minus split into two <text> nodes so visual order is ALWAYS [−][number][unit]
 *  - Inline prose percentages converted via pctWord() ("درصد")
 *  - Persian digits via fa() on all badges/notes/titles/numbers
 */

import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const sharp = require("/tmp/sh/node_modules/sharp");

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const DATA_FILE = path.resolve(ROOT, process.argv[2] || "tools/infographics/batch4-data.json");
const OUT_NAME = process.argv[3] || "batch-4";
const GLASS = !process.argv.includes("--flat");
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
  sun: (c) => `<circle cx="12" cy="12" r="4" stroke="${c}" stroke-width="2" fill="${c}" fill-opacity="0.28"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41" stroke="${c}" stroke-width="2" stroke-linecap="round"/>`,
  heart: (c) => `<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z" stroke="${c}" stroke-width="2" fill="${c}" fill-opacity="0.25"/>`,
  shield: (c) => `<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z" stroke="${c}" stroke-width="2" fill="${c}" fill-opacity="0.22"/>`,
  leaf: (c) => `<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10ZM2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12" stroke="${c}" stroke-width="2" stroke-linecap="round" fill="${c}" fill-opacity="0.2"/>`,
  money: (c) => `<circle cx="12" cy="12" r="9" stroke="${c}" stroke-width="2" fill="${c}" fill-opacity="0.18"/><path d="M14.5 9.5c-.5-.8-1.4-1.2-2.5-1.2-1.6 0-2.7.8-2.7 1.9 0 2.4 5.4 1.3 5.4 3.8 0 1.2-1.1 2-2.7 2-1.3 0-2.3-.5-2.8-1.3M12 6.8v10.4" stroke="${c}" stroke-width="1.9" stroke-linecap="round" fill="none"/>`,
  trophy: (c) => `<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18M4 22h16M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22M18 2H6v7a6 6 0 0 0 12 0V2Z" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  star: (c) => `<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" stroke="${c}" stroke-width="2" fill="${c}" fill-opacity="0.25"/>`,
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

/* ============ GLOSSY 3D GLASSMORPHISM PRIMITIVES ============ */
function buildDefs(id, p, isDark, W = 1200, H = 675) {
  const rimStart = isDark ? "rgba(255,255,255,0.42)" : "rgba(255,255,255,0.98)";
  const rimMid = isDark ? "rgba(255,255,255,0.08)" : "rgba(255,255,255,0.45)";
  const glassTop = isDark ? "rgba(255,255,255,0.12)" : "rgba(255,255,255,0.92)";
  const glassBot = isDark ? "rgba(255,255,255,0.03)" : "rgba(255,255,255,0.68)";
  return `<defs>
    <linearGradient id="bg_${id}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${p.bg1}"/>
      <stop offset="52%" stop-color="${p.bg2}"/>
      <stop offset="100%" stop-color="${p.bg1}"/>
    </linearGradient>
    <radialGradient id="orbA_${id}" cx="35%" cy="32%" r="65%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="${isDark ? 0.36 : 0.72}"/>
      <stop offset="35%" stop-color="${p.accent}" stop-opacity="${isDark ? 0.48 : 0.32}"/>
      <stop offset="100%" stop-color="${p.accent}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="orbB_${id}" cx="38%" cy="30%" r="65%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="${isDark ? 0.28 : 0.65}"/>
      <stop offset="40%" stop-color="${p.accent2}" stop-opacity="${isDark ? 0.42 : 0.26}"/>
      <stop offset="100%" stop-color="${p.accent2}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="glFill_${id}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${glassTop}"/>
      <stop offset="100%" stop-color="${glassBot}"/>
    </linearGradient>
    <linearGradient id="glRim_${id}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${rimStart}"/>
      <stop offset="45%" stop-color="${rimMid}"/>
      <stop offset="100%" stop-color="${p.accent}" stop-opacity="${isDark ? 0.38 : 0.32}"/>
    </linearGradient>
    <linearGradient id="glSweep_${id}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="${isDark ? 0.20 : 0.55}"/>
      <stop offset="48%" stop-color="#ffffff" stop-opacity="${isDark ? 0.04 : 0.14}"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="barGloss_${id}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.58"/>
      <stop offset="45%" stop-color="#ffffff" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.22"/>
    </linearGradient>
    <filter id="shd_${id}" x="-10%" y="-12%" width="124%" height="136%">
      <feDropShadow dx="0" dy="9" stdDeviation="10" flood-color="${isDark ? "#000000" : "#1e293b"}" flood-opacity="${isDark ? 0.42 : 0.14}"/>
    </filter>
    <filter id="shdSm_${id}" x="-10%" y="-18%" width="122%" height="150%">
      <feDropShadow dx="0" dy="4" stdDeviation="4.5" flood-color="${isDark ? "#000000" : "#0f172a"}" flood-opacity="${isDark ? 0.34 : 0.10}"/>
    </filter>
    <filter id="glow_${id}" x="-35%" y="-35%" width="170%" height="170%">
      <feGaussianBlur stdDeviation="24"/>
    </filter>
    <linearGradient id="beam_${id}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="${isDark ? 0.08 : 0.35}"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>`;
}

function glassBg(id, p, isDark, W = 1200, H = 675, idx = 0) {
  const ox1 = [170, 180, 230, 220][idx % 4];
  const oy1 = [130, 500, 520, 150][idx % 4];
  const ox2 = [1030, 960, 980, 940][idx % 4];
  const oy2 = [540, 520, 500, 510][idx % 4];
  const sc = W / 1200;
  // Soft perspective 3D floor grid for depth
  let grid = "";
  const baseLine = H - Math.round(70 * sc);
  for (let i = -5; i <= 5; i++) {
    const xTop = W / 2 + i * 110 * sc;
    const xBot = W / 2 + i * 240 * sc;
    grid += `<line x1="${xTop}" y1="${H * 0.56}" x2="${xBot}" y2="${H}" stroke="${isDark ? "#ffffff" : p.accent}" stroke-opacity="${isDark ? 0.035 : 0.045}" stroke-width="1"/>`;
  }
  for (let j = 0; j < 4; j++) {
    const gy = Math.round(H * 0.56 + ((baseLine - H * 0.56) * (j * j)) / 9);
    grid += `<line x1="0" y1="${gy}" x2="${W}" y2="${gy}" stroke="${isDark ? "#ffffff" : p.accent}" stroke-opacity="${isDark ? 0.03 : 0.04}" stroke-width="1"/>`;
  }
  return `
  <rect width="${W}" height="${H}" fill="url(#bg_${id})"/>
  <!-- 3D ambient glossy orbs -->
  <circle cx="${Math.round(ox1 * sc)}" cy="${Math.round(oy1 * (H / 675))}" r="${Math.round(215 * sc)}" fill="url(#orbA_${id})" filter="url(#glow_${id})"/>
  <circle cx="${Math.round(ox2 * sc)}" cy="${Math.round(oy2 * (H / 675))}" r="${Math.round(245 * sc)}" fill="url(#orbB_${id})" filter="url(#glow_${id})"/>
  <!-- Solid subtle 3D floating glass bubbles -->
  <circle cx="${Math.round(ox1 * sc)}" cy="${Math.round(oy1 * (H / 675))}" r="${Math.round(92 * sc)}" fill="url(#orbA_${id})" fill-opacity="0.55" stroke="#ffffff" stroke-opacity="${isDark ? 0.16 : 0.55}" stroke-width="1.2"/>
  <circle cx="${Math.round(ox2 * sc)}" cy="${Math.round(oy2 * (H / 675))}" r="${Math.round(118 * sc)}" fill="url(#orbB_${id})" fill-opacity="0.5" stroke="#ffffff" stroke-opacity="${isDark ? 0.14 : 0.45}" stroke-width="1.2"/>
  <!-- 3D perspective grid horizon -->
  <g>${grid}</g>
  <!-- Diagonal glass sheen reflection sweep -->
  <polygon points="0,0 ${Math.round(W * 0.46)},0 ${Math.round(W * 0.18)},${H} 0,${H}" fill="url(#beam_${id})"/>
  <ellipse cx="${Math.round(W * 0.5)}" cy="${-Math.round(H * 0.16)}" rx="${Math.round(W * 0.58)}" ry="${Math.round(H * 0.30)}" fill="#ffffff" fill-opacity="${isDark ? 0.045 : 0.30}"/>`;
}

function glassCard(id, x, y, w, h, rx, p, isDark, { accentBorder = false, strong = false, small = false } = {}) {
  const fill = isDark ? (accentBorder ? `url(#glFill_${id})` : p.card) : `url(#glFill_${id})`;
  const stroke = accentBorder ? p.accent : `url(#glRim_${id})`;
  const sw = accentBorder ? 2.1 : 1.35;
  const fAttr = small ? `filter="url(#shdSm_${id})"` : `filter="url(#shd_${id})"`;
  const sheenH = Math.max(8, Math.round(h * 0.44));
  const rimInset = Math.min(rx, 14);
  return `
  <g ${fAttr}>
    <rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" fill-opacity="${isDark ? (strong ? 0.90 : 0.80) : 0.88}" stroke="${stroke}" stroke-width="${sw}"/>
    <rect x="${x + 1.5}" y="${y + 1.5}" width="${w - 3}" height="${sheenH}" rx="${Math.max(4, rx - 1.5)}" fill="url(#glSweep_${id})"/>
    <line x1="${x + rimInset}" y1="${y + 1.5}" x2="${x + w - rimInset}" y2="${y + 1.5}" stroke="#ffffff" stroke-opacity="${isDark ? 0.34 : 0.85}" stroke-width="1.2"/>
  </g>`;
}

function glossyBar(id, x, y, w, h, rx, color, opacity = 1) {
  const bw = Math.max(rx * 2, w);
  return `
  <rect x="${x}" y="${y}" width="${bw}" height="${h}" rx="${rx}" fill="${color}" fill-opacity="${opacity}"/>
  <rect x="${x}" y="${y}" width="${bw}" height="${h}" rx="${rx}" fill="url(#barGloss_${id})"/>`;
}

function sphereBadge(id, cx, cy, r, fill, stroke, txt, txtColor, fontSize = 12.5, isAccent = false) {
  return `
  <circle cx="${cx}" cy="${cy}" r="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${isAccent ? 1.5 : 1}"/>
  <ellipse cx="${cx - r * 0.22}" cy="${cy - r * 0.34}" rx="${r * 0.55}" ry="${r * 0.28}" fill="#ffffff" fill-opacity="${isAccent ? 0.36 : 0.22}"/>
  ${ltrNum(cx, cy + Math.round(fontSize * 0.38), txt, { size: fontSize, weight: 700, color: txtColor, anchor: "middle" })}`;
}

function header(id, W, p, a, isDark, titleSize = 34) {
  const f = a.font || "Vazirmatn";
  const bStr = fa(a.badge);
  const bw = Math.min(440, bStr.length * 9.5 + 52);
  const bx = W - 44 - bw;
  return `
  ${glassCard(id, bx, 28, bw, 32, 16, p, isDark, { accentBorder: true, strong: true, small: true })}
  ${rtlText(bx + bw / 2, 49, bStr, { size: 13, weight: 700, color: isDark ? p.text : p.text, anchor: "middle" })}
  <g filter="url(#shdSm_${id})">
    <rect x="44" y="26" width="46" height="46" rx="14" fill="url(#glFill_${id})" stroke="url(#glRim_${id})" stroke-width="1.3"/>
    ${icon(a.icon, 53, 35, 28, p.accent)}
  </g>
  ${rtlText(W - 44, 110, a.title, { size: titleSize, weight: 700, color: p.text, font: f, anchor: "end" })}
  ${rtlText(W - 44, 143, a.subtitle, { size: 16.5, weight: 400, color: p.muted, anchor: "end" })}`;
}

function footer(W, H, p, logo, sourceText, isDark, compact = false) {
  const pad = compact ? 22 : 44;
  const footY = H - (compact ? 20 : 28);
  const logoH = compact ? 24 : 34;
  const logoW = Math.round((logo.w / logo.h) * logoH);
  const lineY = H - (compact ? 46 : 60);
  return `
  <line x1="${pad}" y1="${lineY}" x2="${W - pad}" y2="${lineY}" stroke="${isDark ? "#ffffff" : p.stroke}" stroke-width="1" stroke-opacity="${isDark ? 0.16 : 0.7}"/>
  <image x="${pad}" y="${footY - logoH + 6}" width="${logoW}" height="${logoH}" href="data:image/png;base64,${logo.b64}"/>
  <text x="${pad + logoW + 10}" y="${footY}" font-family="Vazirmatn, sans-serif" font-size="${compact ? 11 : 13}" font-weight="700" fill="${p.muted}" text-anchor="start">sarzaminaryan.ir</text>
  ${compact ? rtlText(W - pad, footY, "سرزمین آریان", { size: 12, weight: 700, color: p.muted, anchor: "end" }) : rtlText(W - pad, footY, fa(sourceText), { size: 12.5, weight: 400, color: p.muted, anchor: "end" })}`;
}

/* ============ 6 GLOSSY 3D FEATURED ARCHETYPES ============ */
function arch_hero_bars(a, logo, idx) {
  const p = a.palette, f = a.font, id = a.id, isDark = a.theme === "dark";
  const maxAbs = Math.max(...a.items.map((x) => Math.abs(x.value)));
  const rowStep = Math.floor(402 / a.items.length);
  const rowH = Math.min(44, rowStep - 6);
  let rows = "";
  a.items.forEach((it, i) => {
    const y = 178 + i * rowStep;
    const bw = Math.round(Math.max(0.11, Math.abs(it.value) / maxAbs) * 390);
    const isTop = i === 0;
    rows += `
    ${glassCard(id, 326, y, 830, rowH, 12, p, isDark, { accentBorder: isTop, small: true })}
    ${glossyBar(id, 444 + (390 - bw), y + Math.round(rowH / 2) - 6, bw, 12, 6, isTop ? p.accent : p.accent2, isTop ? 1 : 0.88 - i * 0.04)}
    ${sphereBadge(id, 1132, y + rowH / 2, 13, isTop ? p.accent : p.bg2, isTop ? "#ffffff" : p.stroke, rankTxt(it), isTop ? (isDark ? p.bg1 : "#fff") : p.text, 11.5, isTop)}
    ${rtlText(1108, y + rowH / 2 + 5, it.name, { size: a.items.length <= 8 ? 18.5 : 15.5, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${it.sub ? rtlText(958, y + rowH / 2 + 5, fa(it.sub), { size: 11.5, weight: 400, color: p.muted, anchor: "end" }) : ""}
    ${smartVal(344, y + rowH / 2 + 6, it.display, { size: 15.5, weight: 700, color: isTop ? p.accent : p.text, anchor: "start" })}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${buildDefs(id, p, isDark)}${glassBg(id, p, isDark, 1200, 675, idx)}${header(id, 1200, p, a, isDark, 33)}
  ${glassCard(id, 44, 178, 256, 398, 24, p, isDark, { accentBorder: true, strong: true })}
  <circle cx="172" cy="246" r="38" fill="${p.accent}" fill-opacity="0.18" stroke="#ffffff" stroke-opacity="${isDark ? 0.3 : 0.8}" stroke-width="1.4"/>
  ${icon(a.icon, 150, 224, 44, p.accent)}
  ${rtlText(172, 314, a.hero_label, { size: 14, weight: 700, color: p.accent, anchor: "middle" })}
  ${rtlText(172, 366, a.hero_name, { size: a.hero_name.length > 9 ? 25 : 32, weight: 700, color: p.text, font: f, anchor: "middle" })}
  ${smartVal(172, 430, a.hero_value, { size: a.hero_value.length > 8 ? 28 : 35, weight: 700, color: p.accent2, anchor: "middle" })}
  ${rtlText(172, 466, a.hero_unit, { size: 13.5, weight: 400, color: p.muted, anchor: "middle" })}
  ${rows}${footer(1200, 675, p, logo, a.source, isDark)}</svg>`;
}

function arch_split_versus(a, logo, idx) {
  const p = a.palette, f = a.font, id = a.id, isDark = a.theme === "dark";
  const maxAll = Math.max(...[...a.top_items, ...a.bottom_items].map((x) => Math.abs(x.value)));
  const renderCol = (items, xBase, colColor) => items.map((it, i) => {
    const y = 246 + i * 62;
    const bw = Math.round(Math.max(0.08, Math.abs(it.value) / maxAll) * 190);
    return `
    ${sphereBadge(id, xBase + 494, y + 19, 15.5, colColor, "#ffffff", rankTxt(it), isDark ? p.bg1 : "#fff", 14, true)}
    ${rtlText(xBase + 466, y + 26, it.name, { size: it.name.length > 14 ? 17 : 19.5, weight: 700, color: isDark ? "#f8fafc" : p.text, font: f, anchor: "end" })}
    ${glossyBar(id, xBase + 24 + (190 - bw), y + 9, bw, 15, 7.5, colColor, 0.96)}
    ${smartVal(xBase + 214, y + 48, it.display, { size: 17.5, weight: 700, color: isDark ? "#f8fafc" : p.text, anchor: "end" })}`;
  }).join("");
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${buildDefs(id, p, isDark)}${glassBg(id, p, isDark, 1200, 675, idx)}${header(id, 1200, p, a, isDark, 32)}
  ${glassCard(id, 622, 176, 534, 380, 24, p, isDark, { strong: true })}
  <rect x="624" y="178" width="530" height="48" rx="22" fill="${p.accent}" fill-opacity="0.16"/>
  ${rtlText(1128, 209, a.left_label, { size: 17.5, weight: 700, color: isDark ? p.accent : p.text, font: f, anchor: "end" })}
  ${renderCol(a.top_items, 622, p.accent)}
  ${glassCard(id, 44, 176, 534, 380, 24, p, isDark, { strong: true })}
  <rect x="46" y="178" width="530" height="48" rx="22" fill="${p.accent2}" fill-opacity="0.16"/>
  ${rtlText(550, 209, a.right_label, { size: 17.5, weight: 700, color: isDark ? p.accent2 : p.text, font: f, anchor: "end" })}
  ${renderCol(a.bottom_items, 44, p.accent2)}
  ${glassCard(id, 240, 566, 720, 34, 17, p, isDark, { accentBorder: true, small: true })}
  ${rtlText(600, 588, pctWord(a.gap_note), { size: 13.5, weight: 700, color: isDark ? p.accent : p.text, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source, isDark)}</svg>`;
}

function arch_pill_grid(a, logo, idx) {
  const p = a.palette, f = a.font, id = a.id, isDark = a.theme === "dark";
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
    ${glassCard(id, x, y, 542, 64, 16, p, isDark, { accentBorder: isTop, small: true })}
    ${glossyBar(id, x + 22 + (498 - bw), y + 49, bw, 6, 3, isTop ? p.accent : p.accent2, 0.94)}
    ${sphereBadge(id, x + 506, y + 27, 16, isTop ? p.accent : p.bg2, isTop ? "#ffffff" : p.stroke, rankTxt(it), isTop ? (isDark ? p.bg1 : "#fff") : p.text, 12.5, isTop)}
    ${rtlText(x + 478, y + (it.sub ? 26 : 33), it.name, { size: 18.5, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${it.sub ? rtlText(x + 478, y + 43, it.sub, { size: 11.5, weight: 400, color: p.muted, anchor: "end" }) : ""}
    ${smartVal(x + 22, y + 33, it.display, { size: 19, weight: 700, color: isTop ? p.accent : p.text, anchor: "start" })}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${buildDefs(id, p, isDark)}${glassBg(id, p, isDark, 1200, 675, idx)}${header(id, 1200, p, a, isDark, 33)}${cards}
  ${glassCard(id, 240, 564, 720, 34, 17, p, isDark, { accentBorder: true, small: true })}
  ${rtlText(600, 586, pctWord(a.gap_note), { size: 13.5, weight: 700, color: isDark ? p.accent : p.text, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source, isDark)}</svg>`;
}

function arch_stepped_bars(a, logo, idx) {
  const p = a.palette, f = a.font, id = a.id, isDark = a.theme === "dark";
  const n = a.items.length;
  const step = Math.floor(380 / n);
  const bh = Math.min(39, step - 6);
  let rows = "";
  a.items.forEach((it, i) => {
    const y = 178 + i * step;
    const barW = Math.round(940 - i * (420 / Math.max(1, n - 1)));
    const x = 1156 - barW;
    const isTop = i === 0;
    rows += `
    ${glassCard(id, x, y, barW, bh, 12, p, isDark, { accentBorder: isTop, small: true })}
    ${glossyBar(id, x, y, 10, bh, 5, isTop ? p.accent : p.accent2, 1)}
    ${sphereBadge(id, 1132, y + bh / 2, 12, isTop ? p.accent : p.bg2, isTop ? "#ffffff" : p.accent, rankTxt(it), isTop ? (isDark ? p.bg1 : "#fff") : p.text, 11.5, isTop)}
    ${rtlText(1108, y + bh / 2 + 5, it.name, { size: 17, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${it.sub ? rtlText(958, y + bh / 2 + 5, fa(it.sub), { size: 11.5, weight: 400, color: p.muted, anchor: "end" }) : ""}
    ${smartVal(x + 24, y + bh / 2 + 6, it.display, { size: 16, weight: 700, color: isTop ? p.accent : p.accent2, anchor: "start" })}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${buildDefs(id, p, isDark)}${glassBg(id, p, isDark, 1200, 675, idx)}${header(id, 1200, p, a, isDark, 32)}${rows}
  ${glassCard(id, 220, 566, 760, 32, 16, p, isDark, { accentBorder: true, small: true })}
  ${rtlText(600, 587, pctWord(a.gap_note), { size: 13.5, weight: 700, color: isDark ? p.accent2 : p.text, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source, isDark)}</svg>`;
}

function arch_podium_list(a, logo, idx) {
  const p = a.palette, f = a.font, id = a.id, isDark = a.theme === "dark";
  const [r1, r2, r3, ...rest] = a.items;
  const pod = `
  ${glassCard(id, 598, 326, 160, 224, 20, p, isDark, { strong: true })}
  ${sphereBadge(id, 678, 316, 22, p.accent2, "#ffffff", rankTxt(r2), isDark ? p.bg1 : "#fff", 16, true)}
  ${rtlText(678, 382, r2.name, { size: r2.name.length > 10 ? 18 : 22, weight: 700, color: p.text, font: f, anchor: "middle" })}
  ${r2.sub ? rtlText(678, 408, r2.sub, { size: 12, weight: 400, color: p.muted, anchor: "middle" }) : ""}
  ${smartVal(678, 476, r2.display, { size: 25, weight: 700, color: p.accent2, anchor: "middle" })}

  ${glassCard(id, 774, 250, 196, 300, 24, p, isDark, { accentBorder: true, strong: true })}
  <circle cx="872" cy="240" r="28" fill="${p.accent}" stroke="#ffffff" stroke-width="2"/>
  ${icon("trophy", 856, 224, 32, isDark ? p.bg1 : "#fff")}
  ${rtlText(872, 316, r1.name, { size: r1.name.length > 10 ? 22 : 29, weight: 700, color: p.text, font: f, anchor: "middle" })}
  ${r1.sub ? rtlText(872, 346, r1.sub, { size: 13, weight: 400, color: p.muted, anchor: "middle" }) : ""}
  ${smartVal(872, 430, r1.display, { size: 31, weight: 700, color: p.accent, anchor: "middle" })}

  ${glassCard(id, 986, 362, 166, 188, 20, p, isDark, { strong: true })}
  ${sphereBadge(id, 1069, 352, 21, p.text, "#ffffff", rankTxt(r3), isDark ? p.bg1 : "#fff", 15, true)}
  ${rtlText(1069, 414, r3.name, { size: r3.name.length > 10 ? 17 : 20, weight: 700, color: p.text, font: f, anchor: "middle" })}
  ${r3.sub ? rtlText(1069, 440, r3.sub, { size: 12, weight: 400, color: p.muted, anchor: "middle" }) : ""}
  ${smartVal(1069, 498, r3.display, { size: 22, weight: 700, color: p.text, anchor: "middle" })}`;

  const step = Math.floor(332 / Math.max(1, rest.length));
  const rh = Math.min(64, step - 8);
  const cards = rest.map((it, i) => {
    const y = 218 + i * step;
    return `
    ${glassCard(id, 44, y, 516, rh, 14, p, isDark, { small: true })}
    ${sphereBadge(id, 526, y + rh / 2, 14, p.bg2, p.accent, rankTxt(it), p.accent, 12)}
    ${rtlText(498, y + rh / 2 + 5, it.name, { size: 17, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${it.sub ? rtlText(334, y + rh / 2 + 5, it.sub, { size: 11.5, weight: 400, color: p.muted, anchor: "end" }) : ""}
    ${smartVal(68, y + rh / 2 + 6, it.display, { size: 17, weight: 700, color: p.accent, anchor: "start" })}`;
  }).join("");

  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${buildDefs(id, p, isDark)}${glassBg(id, p, isDark, 1200, 675, idx)}${header(id, 1200, p, a, isDark, 33)}${cards}${pod}
  ${glassCard(id, 260, 566, 680, 32, 16, p, isDark, { accentBorder: true, small: true })}
  ${rtlText(600, 587, pctWord(a.gap_note), { size: 13.5, weight: 700, color: isDark ? p.accent : p.text, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source, isDark)}</svg>`;
}

function arch_vertical_cols(a, logo, idx) {
  const p = a.palette, f = a.font, id = a.id, isDark = a.theme === "dark";
  const maxAbs = Math.max(...a.items.map((x) => Math.abs(x.value)));
  const minVal = Math.min(...a.items.map((x) => x.value));
  const baseLineY = 486;
  const maxH = 212;
  let cols = "";
  const count = a.items.length;
  const stepX = Math.floor(1010 / count);
  a.items.forEach((it, i) => {
    const x = 1102 - i * stepX;
    const h = Math.round(Math.max(0.14, (Math.abs(it.value) - Math.max(0, minVal * 0.4)) / (maxAbs - Math.max(0, minVal * 0.4))) * maxH);
    const isTop = i < 2;
    cols += `
    ${glossyBar(id, x - 30, baseLineY - h, 60, h, 10, isTop ? p.accent : p.accent2, isTop ? 0.96 : 0.80)}
    ${smartVal(x, baseLineY - h - 12, it.display, { size: 13, weight: 700, color: isTop ? p.accent : p.text, anchor: "middle" })}
    ${rtlText(x, baseLineY + 24, it.name, { size: it.name.length > 10 ? 11.5 : 13, weight: 700, color: p.text, font: f, anchor: "middle" })}
    ${it.sub ? rtlText(x, baseLineY + 42, it.sub, { size: 10.5, weight: 400, color: p.muted, anchor: "middle" }) : ""}`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${buildDefs(id, p, isDark)}${glassBg(id, p, isDark, 1200, 675, idx)}${header(id, 1200, p, a, isDark, 33)}
  ${glassCard(id, 44, 180, 1112, 372, 24, p, isDark, { strong: true })}
  <line x1="78" y1="${baseLineY}" x2="1122" y2="${baseLineY}" stroke="${isDark ? "#ffffff" : p.stroke}" stroke-opacity="0.3" stroke-width="1.5"/>
  ${cols}
  ${glassCard(id, 240, 566, 720, 32, 16, p, isDark, { accentBorder: true, small: true })}
  ${rtlText(600, 587, pctWord(a.gap_note), { size: 13.5, weight: 700, color: isDark ? p.accent : p.text, anchor: "middle" })}
  ${footer(1200, 675, p, logo, a.source, isDark)}</svg>`;
}

const ARCHETYPES = {
  hero_bars: arch_hero_bars,
  split_versus: arch_split_versus,
  pill_grid: arch_pill_grid,
  stepped_bars: arch_stepped_bars,
  podium_list: arch_podium_list,
  vertical_cols: arch_vertical_cols,
};

function svgVertical(a, logo, W, H, idx) {
  const p = a.palette, f = a.font || "Vazirmatn", id = `${a.id}_${H}`, isDark = a.theme === "dark";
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
    ${glassCard(id, pad, y, W - pad * 2, rowH, 20, p, isDark, { accentBorder: isHero, small: true })}
    ${glossyBar(id, pad + 24 + (barMax - bw), y + rowH - 17, bw, 8, 4, col, 0.94)}
    ${sphereBadge(id, W - pad - 44, y + rowH / 2 - 4, 22, isHero ? col : p.bg2, isHero ? "#ffffff" : col, rk, isHero ? (isDark ? p.bg1 : "#fff") : col, rk.length > 2 ? 13 : 18, isHero)}
    ${rtlText(W - pad - 82, it.sub ? y + rowH / 2 - 12 : y + rowH / 2 + 4, it.name, { size: isShorts ? 29 : 24, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${it.sub ? rtlText(W - pad - 82, y + rowH / 2 + 13, fa(it.sub), { size: 15, weight: 400, color: p.muted, anchor: "end" }) : ""}
    ${smartVal(pad + 28, y + rowH / 2 + 5, it.display, { size: isShorts ? 27 : 23, weight: 700, color: col, anchor: "start" })}`;
  }).join("");

  const bStr = fa(a.badge);
  const bw = Math.min(580, bStr.length * 12.5 + 56);
  const footY = H - 56, logoH = 44, logoW = Math.round((logo.w / logo.h) * logoH);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  ${buildDefs(id, p, isDark, W, H)}${glassBg(id, p, isDark, W, H, idx)}
  ${glassCard(id, W - pad - bw, isShorts ? 106 : 64, bw, 46, 23, p, isDark, { accentBorder: true, small: true })}
  ${rtlText(W - pad - bw / 2, isShorts ? 136 : 94, bStr, { size: 18, weight: 700, color: isDark ? p.accent : p.text, anchor: "middle" })}
  ${rtlText(W - pad, isShorts ? 232 : 174, a.title, { size: isShorts ? 46 : 38, weight: 700, color: p.text, font: f, anchor: "end" })}
  ${rtlText(W - pad, isShorts ? 290 : 226, a.subtitle, { size: isShorts ? 23 : 19.5, weight: 400, color: p.muted, anchor: "end" })}
  <line x1="${pad}" y1="${yStart - 22}" x2="${W - pad}" y2="${yStart - 22}" stroke="${p.accent}" stroke-opacity="0.45" stroke-width="2"/>
  ${body}
  <line x1="${pad}" y1="${H - 118}" x2="${W - pad}" y2="${H - 118}" stroke="${isDark ? "#ffffff" : p.stroke}" stroke-opacity="${isDark ? 0.2 : 0.7}" stroke-width="1.5"/>
  <image x="${pad}" y="${footY - logoH + 8}" width="${logoW}" height="${logoH}" href="data:image/png;base64,${logo.b64}"/>
  <text x="${pad + logoW + 14}" y="${footY}" font-family="Vazirmatn, sans-serif" font-size="20" font-weight="700" fill="${p.muted}" text-anchor="start">sarzaminaryan.ir</text>
  ${rtlText(W - pad, footY, isShorts ? "سرزمین آریان | ذخیره کن" : fa(a.source).replace("منبع: ", ""), { size: 15.5, weight: 700, color: p.muted, anchor: "end" })}</svg>`;
}

function svgThumb(a, logo, idx) {
  const p = a.palette, f = a.font || "Vazirmatn", id = `${a.id}_tb`, isDark = a.theme === "dark";
  const top3 = (a.items || a.top_items).slice(0, 3);
  const maxAbs = Math.max(...top3.map((x) => Math.abs(x.value)));
  const rows = top3.map((it, i) => {
    const y = 186 + i * 58;
    const bw = Math.round(Math.max(0.12, Math.abs(it.value) / maxAbs) * 185);
    return `
    ${glassCard(id, 30, y, 540, 46, 13, p, isDark, { accentBorder: i === 0, small: true })}
    ${glossyBar(id, 44 + (185 - bw), y + 18, bw, 10, 5, i === 0 ? p.accent : p.accent2, 0.96)}
    ${rtlText(550, y + 30, `${rankTxt(it)}. ${it.name}`, { size: 17, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${smartVal(246, y + 30, it.display, { size: 16, weight: 700, color: i === 0 ? p.accent : p.text, anchor: "start" })}`;
  }).join("");
  const bStr = fa(a.badge);
  const bw = Math.min(310, bStr.length * 7.8 + 32);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="450" viewBox="0 0 600 450">
  ${buildDefs(id, p, isDark, 600, 450)}${glassBg(id, p, isDark, 600, 450, idx)}
  ${glassCard(id, 570 - bw, 24, bw, 28, 14, p, isDark, { accentBorder: true, small: true })}
  ${rtlText(570 - bw / 2, 43, bStr, { size: 11.5, weight: 700, color: isDark ? p.accent : p.text, anchor: "middle" })}
  ${rtlText(570, 108, a.title, { size: 22.5, weight: 700, color: p.text, font: f, anchor: "end" })}
  ${rtlText(570, 144, a.subtitle, { size: 13.5, weight: 400, color: p.muted, anchor: "end" })}
  ${rows}${footer(600, 450, p, logo, "", isDark, true)}</svg>`;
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
      { key: "instagram", w: 1080, h: 1350, svg: svgVertical(a, logo, 1080, 1350, i) },
      { key: "shorts", w: 1080, h: 1920, svg: svgVertical(a, logo, 1080, 1920, i) },
      { key: "serp_thumb", w: 600, h: 450, svg: svgThumb(a, logo, i) },
    ];
    const files = {};
    for (const j of jobs) {
      const outPath = path.join(sub, `${a.id}-${j.key}-${j.w}x${j.h}.webp`);
      await sharp(Buffer.from(j.svg), { density: 192 }).resize(j.w, j.h, { kernel: "lanczos3" }).webp({ quality: 92, effort: 5 }).toFile(outPath);
      files[j.key] = { path: path.relative(ROOT, outPath), width: j.w, height: j.h, bytes: fs.statSync(outPath).size };
      if (j.key === "featured") await sharp(outPath).png().toFile(path.join(PREVIEW_DIR, `${a.id}-featured.png`));
      if (j.key === "instagram" && i < 2) await sharp(outPath).png().toFile(path.join(PREVIEW_DIR, `${a.id}-instagram.png`));
    }
    manifest.push({
      id: a.id, layout: a.layout, theme: a.theme, font: a.font, style: GLASS ? "glass3d" : "flat", data_file: a.data_file,
      contrast_text_card: Number(c1.toFixed(2)), contrast_muted_bg: Number(c2.toFixed(2)),
      logo_variant: a.theme === "dark" ? "light" : "dark", files,
    });
    console.log(`Rendered ${a.id} (${a.layout}, ${a.theme}, glass3d=${GLASS}, WCAG=${c1.toFixed(2)}/${c2.toFixed(2)})`);
  }
  fs.writeFileSync(path.join(OUT_DIR, "manifest.json"), JSON.stringify({ schema: "sa-infographic-manifest/2", batch: OUT_NAME, style: GLASS ? "glass3d" : "flat", count: manifest.length, items: manifest }, null, 2));
  console.log(`\nDone: ${manifest.length * 4} WebPs written to ${OUT_DIR}`);
}
main().catch((e) => { console.error(e); process.exit(1); });

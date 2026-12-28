#!/usr/bin/env node
/**
 * Sarzamin Aryan — Studio-Grade Vector Infographic Engine (Pilot Batch: 5 distinct designs × 4 sizes)
 * Uses Sharp 0.35.6 (librsvg 2.63 + Pango 1.58 + HarfBuzz 15.2 + FriBidi 1.0) for flawless Persian RTL shaping.
 *
 * Output sizes:
 *   - featured   : 1200×675  (16:9 — WordPress hero, Google Discover, OG-safe)
 *   - instagram  : 1080×1350 (4:5  — Instagram feed portrait)
 *   - shorts     : 1080×1920 (9:16 — YouTube Shorts / Reels vertical)
 *   - serp_thumb : 600×450   (4:3  — Google Search / article start thumbnail)
 */

import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const sharp = require("/tmp/sh/node_modules/sharp");

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const DATA = JSON.parse(fs.readFileSync(path.join(ROOT, "tools/infographics/pilot-data.json"), "utf8"));
const OUT_DIR = path.join(ROOT, "deliverables/ranking-infographics/pilot-batch-1");
const PREVIEW_DIR = "/tmp/sa-info-previews";

fs.mkdirSync(OUT_DIR, { recursive: true });
fs.mkdirSync(PREVIEW_DIR, { recursive: true });

// Ensure fontconfig points to our bundled Vazirmatn + Yekan fonts
process.env.FONTCONFIG_FILE = "/tmp/sa-fonts/fonts.conf";

const FA_DIGITS = ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹"];
function fa(val) {
  return String(val)
    .replaceAll(",", "٬")
    .replace(/\.(?=\d)/g, "٫")
    .replace(/\d/g, (d) => FA_DIGITS[Number(d)]);
}

function pctWord(s) {
  return fa(s).replace(/[%٪]/g, " درصد");
}

function esc(s) {
  return String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function hexToRgb(hex) {
  const h = hex.replace("#", "");
  return [
    parseInt(h.slice(0, 2), 16),
    parseInt(h.slice(2, 4), 16),
    parseInt(h.slice(4, 6), 16),
  ];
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

// Preload official Sarzamin Aryan logo as crisp PNG buffers
const logoLightPath = path.join(ROOT, "wp-content/themes/sarzaminaryan-child/assets/img/logo-light-480.webp");
const logoDarkPath = path.join(ROOT, "wp-content/themes/sarzaminaryan-child/assets/img/logo-dark-600.webp");

async function loadLogos() {
  const light = await sharp(logoLightPath).resize({ height: 52 }).png().toBuffer();
  const dark = await sharp(logoDarkPath).resize({ height: 52 }).png().toBuffer();
  const lMeta = await sharp(light).metadata();
  const dMeta = await sharp(dark).metadata();
  return {
    light: { data: light, w: lMeta.width, h: lMeta.height, b64: light.toString("base64") },
    dark: { data: dark, w: dMeta.width, h: dMeta.height, b64: dark.toString("base64") },
  };
}

// Minimal crisp vector icons (drawn in 24×24 viewBox)
const ICONS = {
  city: (c) => `<path d="M3 21h18M5 21V7l6-3v17M11 21V11h8v10M8 10h.01M8 14h.01M14 14h.01M14 17h.01" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  trophy: (c) => `<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18M4 22h16M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22M18 2H6v7a6 6 0 0 0 12 0V2Z" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  scale: (c) => `<path d="M12 3v18M5 7h14M5 7l-3 7h6l-3-7ZM19 7l-3 7h6l-3-7ZM8 21h8" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  flame: (c) => `<path d="M12 22c4 0 7-3 7-7 0-3-2-5-3-7-.5 2-2 3-3 3 0-4-2-7-4-9 0 4-4 6-4 13 0 4 3 7 7 7Z" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="${c}" fill-opacity="0.22"/>`,
  snow: (c) => `<path d="M12 2v20M2 12h20M4.93 4.93l14.14 14.14M19.07 4.93 4.93 19.07" stroke="${c}" stroke-width="2" stroke-linecap="round" fill="none"/>`,
  briefcase: (c) => `<rect x="3" y="7" width="18" height="13" rx="2" stroke="${c}" stroke-width="2" fill="none"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" stroke="${c}" stroke-width="2" fill="none"/>`,
  chart: (c) => `<path d="M4 20V10M10 20V4M16 20v-7M22 20H2" stroke="${c}" stroke-width="2.2" stroke-linecap="round" fill="none"/>`,
};

function icon(name, x, y, size, color) {
  return `<g transform="translate(${x},${y}) scale(${(size / 24).toFixed(3)})">${ICONS[name](color)}</g>`;
}

// Helper for crisp RTL Persian text with librsvg 2.63 / Pango 1.58
// NOTE (verified visually): in SVG 2 + librsvg with direction="rtl",
//   text-anchor="start" aligns the RIGHT edge to x (draws leftward),
//   text-anchor="end"   aligns the LEFT  edge to x (draws rightward)!
// Callers pass visual intent: "end" = right-aligned at x, "start" = left-aligned at x, "middle" = centered.
function rtlText(x, y, text, { size = 24, weight = 700, color = "#fff", font = "Vazirmatn", anchor = "end", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  const svgAnchor = anchor === "end" ? "start" : anchor === "start" ? "end" : "middle";
  return `<text x="${x}" y="${y}" font-family="${font}, Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${svgAnchor}" direction="rtl" unicode-bidi="isolate">${esc(text)}</text>`;
}

// Helper for pure LTR numeric/unit strings (e.g. "51.0%", "27.9°C", "8,737,510") so signs/units never flip
function ltrNum(x, y, text, { size = 22, weight = 700, color = "#fff", font = "Vazirmatn", anchor = "start", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  return `<text x="${x}" y="${y}" font-family="${font}, Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${anchor}" direction="ltr" unicode-bidi="isolate">${esc(text)}</text>`;
}

// Shared decorative subtle geometric background texture
function bgDefs(p, id, styleVariant) {
  let deco = "";
  if (styleVariant === 0) {
    deco = `<circle cx="110" cy="90" r="240" fill="${p.accent}" fill-opacity="0.06"/><circle cx="1080" cy="600" r="260" fill="${p.accent2}" fill-opacity="0.06"/>`;
  } else if (styleVariant === 1) {
    deco = `<path d="M0,0 L180,0 L0,180 Z" fill="${p.accent}" fill-opacity="0.05"/><path d="M1200,675 L1000,675 L1200,480 Z" fill="${p.accent2}" fill-opacity="0.05"/>`;
  } else if (styleVariant === 2) {
    deco = `<circle cx="140" cy="560" r="220" fill="${p.accent}" fill-opacity="0.07"/><rect x="860" y="-60" width="380" height="380" rx="80" transform="rotate(20 1050 130)" fill="${p.accent2}" fill-opacity="0.05"/>`;
  } else if (styleVariant === 3) {
    deco = `<circle cx="600" cy="-120" r="320" fill="${p.accent2}" fill-opacity="0.05"/><circle cx="600" cy="790" r="280" fill="${p.accent}" fill-opacity="0.04"/>`;
  } else {
    deco = `<circle cx="120" cy="340" r="260" fill="${p.accent2}" fill-opacity="0.08"/><circle cx="1080" cy="340" r="260" fill="${p.accent}" fill-opacity="0.08"/>`;
  }
  return `
  <defs>
    <linearGradient id="bg_${id}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${p.bg1}"/>
      <stop offset="100%" stop-color="${p.bg2}"/>
    </linearGradient>
    <linearGradient id="bar_${id}" x1="100%" y1="0%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="${p.accent}"/>
      <stop offset="100%" stop-color="${p.accent2}"/>
    </linearGradient>
    <linearGradient id="hot_${id}" x1="100%" y1="0%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#f97316"/>
      <stop offset="100%" stop-color="#ef4444"/>
    </linearGradient>
    <linearGradient id="cold_${id}" x1="100%" y1="0%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#0284c7"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="675" fill="url(#bg_${id})"/>
  ${deco}`;
}

// Brand footer strip (mandatory subtle logo + site name in corner of EVERY image)
function brandFooter(W, H, p, logoObj, sourceText, { compact = false } = {}) {
  const pad = compact ? 22 : 42;
  const footY = H - (compact ? 22 : 34);
  const logoH = compact ? 24 : 34;
  const logoW = Math.round((logoObj.w / logoObj.h) * logoH);
  const lineY = H - (compact ? 48 : 66);
  const txtSize = compact ? 11 : 14;
  const brandSize = compact ? 11 : 13;

  return `
  <line x1="${pad}" y1="${lineY}" x2="${W - pad}" y2="${lineY}" stroke="${p.stroke}" stroke-width="1" stroke-opacity="0.7"/>
  <image x="${pad}" y="${footY - logoH + 6}" width="${logoW}" height="${logoH}" href="data:image/png;base64,${logoObj.b64}" opacity="0.95"/>
  <text x="${pad + logoW + 10}" y="${footY}" font-family="Vazirmatn, sans-serif" font-size="${brandSize}" font-weight="700" fill="${p.muted}" text-anchor="start" opacity="0.92">sarzaminaryan.ir</text>
  ${compact ? rtlText(W - pad, footY, "سرزمین آریان", { size: 12, weight: 700, color: p.muted, font: "Vazirmatn", anchor: "end", opacity: 0.9 }) : rtlText(W - pad, footY, sourceText, { size: txtSize, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "end", opacity: 0.9 })}`;
}

// Header block
function headerBlock(W, p, article, { pad = 44, yTop = 36, titleSize = 38, subSize = 18, badgeH = 30, iconName = "chart" } = {}) {
  const f = article.font || "Vazirmatn";
  const badgeText = article.badge;
  const badgeW = Math.min(360, badgeText.length * 9.8 + 44);
  const bx = W - pad - badgeW;
  return `
  <rect x="${bx}" y="${yTop}" width="${badgeW}" height="${badgeH}" rx="${badgeH / 2}" fill="${p.accent}" fill-opacity="0.16" stroke="${p.accent}" stroke-opacity="0.45" stroke-width="1"/>
  ${rtlText(W - pad - 16, yTop + badgeH - 9, badgeText, { size: 14, weight: 700, color: p.accent, font: f, anchor: "end" })}
  ${icon(iconName, pad, yTop + 4, 28, p.accent)}
  ${rtlText(W - pad, yTop + badgeH + titleSize + 10, article.title, { size: titleSize, weight: 700, color: p.text, font: f, anchor: "end" })}
  ${rtlText(W - pad, yTop + badgeH + titleSize + subSize + 22, article.subtitle, { size: subSize, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "end" })}`;
}

/* ===========================
 * LAYOUT A: RNK-001 (Horizontal Gradient Bars + Hero Card) — 1200×675 base
 * =========================== */
function svgFeatured_RNK001(a, logo) {
  const p = a.palette;
  const maxV = a.items[0].value;
  let rowsSvg = "";
  const startY = 176;
  const rowH = 42;
  a.items.forEach((it, i) => {
    const y = startY + i * rowH;
    const pct = Math.max(0.08, it.value / maxV);
    const barMaxW = 470;
    const barW = Math.round(barMaxW * pct);
    const isTop = i === 0;
    rowsSvg += `
    <rect x="${392 + (barMaxW - barW)}" y="${y + 4}" width="${barW}" height="28" rx="7" fill="${isTop ? `url(#bar_${a.id})` : p.accent2}" fill-opacity="${isTop ? 1 : 0.78 - i * 0.045}"/>
    <circle cx="1136" cy="${y + 18}" r="13" fill="${isTop ? p.accent : p.card}" stroke="${isTop ? p.accent : p.stroke}" stroke-width="1.2"/>
    ${rtlText(1136, y + 23, fa(it.rank), { size: 13, weight: 700, color: isTop ? "#111633" : p.text, anchor: "middle" })}
    ${rtlText(1110, y + 24, it.name, { size: isTop ? 20 : 18, weight: 700, color: p.text, anchor: "end" })}
    ${rtlText(978, y + 23, it.sub, { size: 12, weight: 400, color: p.muted, anchor: "end" })}
    <text x="378" y="${y + 24}" font-family="Vazirmatn, sans-serif" font-size="16" font-weight="700" fill="${isTop ? p.accent : p.text}" text-anchor="end">${fa(it.display)}</text>`;
  });

  // Left hero spotlight panel
  const hero = `
  <rect x="44" y="176" width="234" height="412" rx="22" fill="${p.card}" stroke="${p.accent}" stroke-opacity="0.45" stroke-width="1.5"/>
  ${icon("city", 133, 212, 56, p.accent)}
  ${rtlText(161, 304, a.hero_label, { size: 15, weight: 700, color: p.accent, anchor: "middle" })}
  ${rtlText(161, 356, a.hero_name, { size: 40, weight: 700, color: p.text, anchor: "middle" })}
  ${rtlText(161, 412, a.hero_value, { size: 32, weight: 700, color: p.accent2, anchor: "middle" })}
  ${rtlText(161, 444, "نفر", { size: 17, weight: 400, color: p.muted, anchor: "middle" })}
  <line x1="78" y1="472" x2="244" y2="472" stroke="${p.stroke}" stroke-width="1"/>
  ${rtlText(161, 506, "سهم از کل کشور:", { size: 14, weight: 400, color: p.muted, anchor: "middle" })}
  ${rtlText(161, 540, "۱۰٫۹ درصد جمعیت ایران", { size: 19, weight: 700, color: p.accent, anchor: "middle" })}
  ${rtlText(161, 568, "(سرشماری ۱۳۹۵)", { size: 12, weight: 400, color: p.muted, anchor: "middle" })}`;

  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgDefs(p, a.id, 0)}
  ${headerBlock(1200, p, a, { titleSize: 38, subSize: 18, iconName: "city" })}
  ${hero}
  ${rowsSvg}
  ${brandFooter(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===========================
 * LAYOUT B: RNK-004 (Split Versus — Top 5 vs Bottom 5) — 1200×675
 * =========================== */
function svgFeatured_RNK004(a, logo) {
  const p = a.palette;
  const cardTop = 180, cardH = 382, cardW = 510;
  let rightRows = "", leftRows = "";

  a.top_items.forEach((it, i) => {
    const y = cardTop + 74 + i * 58;
    const barW = Math.round((it.value / a.top_items[0].value) * 200);
    rightRows += `
    <circle cx="1116" cy="${y + 18}" r="14" fill="${p.accent}" fill-opacity="0.14" stroke="${p.accent}" stroke-width="1"/>
    ${rtlText(1116, y + 23, fa(it.rank), { size: 13, weight: 700, color: p.accent, anchor: "middle" })}
    ${rtlText(1090, y + 25, it.name, { size: 20, weight: 700, color: p.text, anchor: "end" })}
    <rect x="${676 + (200 - barW)}" y="${y + 10}" width="${Math.max(12, barW)}" height="16" rx="8" fill="${p.accent}"/>
    ${rtlText(676 + 200, y + 46, `${fa(it.display)} نفر/km²`, { size: 12, weight: 700, color: p.accent, anchor: "end" })}`;
  });

  a.bottom_items.forEach((it, i) => {
    const y = cardTop + 74 + i * 58;
    const barW = Math.round((it.value / a.bottom_items[a.bottom_items.length - 1].value) * 165);
    leftRows += `
    <circle cx="520" cy="${y + 18}" r="14" fill="${p.accent2}" fill-opacity="0.14" stroke="${p.accent2}" stroke-width="1"/>
    ${rtlText(520, y + 23, fa(it.rank), { size: 13, weight: 700, color: p.accent2, anchor: "middle" })}
    ${rtlText(496, y + 24, it.name, { size: 18, weight: 700, color: p.text, anchor: "end" })}
    <rect x="${70 + (165 - barW)}" y="${y + 10}" width="${Math.max(12, barW)}" height="16" rx="8" fill="${p.accent2}"/>
    ${rtlText(70 + 165, y + 46, `${fa(it.display)} نفر/km²`, { size: 12, weight: 700, color: p.accent2, anchor: "end" })}`;
  });

  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgDefs(p, a.id, 1)}
  ${headerBlock(1200, p, a, { titleSize: 36, subSize: 17, iconName: "scale" })}
  <rect x="646" y="${cardTop}" width="${cardW}" height="${cardH}" rx="22" fill="${p.card}" stroke="${p.stroke}" stroke-width="1.5"/>
  <rect x="646" y="${cardTop}" width="${cardW}" height="52" rx="22" fill="${p.accent}" fill-opacity="0.12"/>
  ${rtlText(1130, cardTop + 34, a.left_label, { size: 18, weight: 700, color: p.accent, anchor: "end" })}
  ${rightRows}

  <rect x="44" y="${cardTop}" width="${cardW}" height="${cardH}" rx="22" fill="${p.card}" stroke="${p.stroke}" stroke-width="1.5"/>
  <rect x="44" y="${cardTop}" width="${cardW}" height="52" rx="22" fill="${p.accent2}" fill-opacity="0.12"/>
  ${rtlText(528, cardTop + 34, a.right_label, { size: 18, weight: 700, color: p.accent2, anchor: "end" })}
  ${leftRows}

  <circle cx="600" cy="368" r="28" fill="${p.card}" stroke="${p.accent}" stroke-width="2.5"/>
  ${icon("scale", 585, 353, 30, p.text)}

  <rect x="240" y="566" width="720" height="36" rx="18" fill="${p.card}" stroke="${p.stroke}" stroke-width="1"/>
  ${rtlText(600, 590, `میانگین ایران: ۴۹٫۱ نفر در کیلومترمربع  |  ${a.gap_note}`, { size: 14, weight: 700, color: p.text, anchor: "middle" })}
  ${brandFooter(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===========================
 * LAYOUT C: RNK-021 (Olympic Podium Top 3 + Ranked Cards 4–7) — 1200×675
 * =========================== */
function svgFeatured_RNK021(a, logo) {
  const p = a.palette;
  const f = a.font;
  const [r1, r2, r3, ...rest] = a.items;

  // Podium on right side (center x = 840)
  const pod = `
  <!-- #2 Silver (Left of podium) -->
  <rect x="598" y="346" width="154" height="232" rx="18" fill="${p.card}" stroke="${p.accent2}" stroke-opacity="0.55" stroke-width="1.5"/>
  <circle cx="675" cy="336" r="24" fill="#cbd5e1"/>
  ${rtlText(675, 344, fa(2), { size: 22, weight: 700, color: "#0b242a", font: f, anchor: "middle" })}
  ${rtlText(675, 398, r2.name, { size: 24, weight: 700, color: p.text, font: f, anchor: "middle" })}
  ${rtlText(675, 426, r2.sub, { size: 13, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "middle" })}
  ${ltrNum(675, 488, fa(r2.display), { size: 34, weight: 700, color: p.accent2, font: "Vazirmatn", anchor: "middle" })}
  ${rtlText(675, 520, "سهم ۳ دهک بالا", { size: 12, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "middle" })}
  ${rtlText(675, 552, pctWord(r2.extra), { size: 13, weight: 700, color: p.text, font: "Vazirmatn", anchor: "middle" })}

  <!-- #1 Gold (Center tallest) -->
  <rect x="768" y="266" width="194" height="312" rx="22" fill="${p.accent}" fill-opacity="0.16" stroke="${p.accent}" stroke-width="2.5"/>
  <circle cx="865" cy="254" r="30" fill="${p.accent}"/>
  ${icon("trophy", 849, 238, 32, "#0b242a")}
  ${rtlText(865, 326, r1.name, { size: 36, weight: 700, color: p.text, font: f, anchor: "middle" })}
  ${rtlText(865, 358, r1.sub, { size: 14, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "middle" })}
  ${ltrNum(865, 434, fa(r1.display), { size: 46, weight: 700, color: p.accent, font: "Vazirmatn", anchor: "middle" })}
  ${rtlText(865, 470, "خانوار در ۳ دهک بالا", { size: 14, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "middle" })}
  <line x1="808" y1="498" x2="922" y2="498" stroke="${p.accent}" stroke-opacity="0.4" stroke-width="1"/>
  ${rtlText(865, 536, pctWord(r1.extra), { size: 15, weight: 700, color: p.text, font: "Vazirmatn", anchor: "middle" })}

  <!-- #3 Bronze (Right of podium) -->
  <rect x="978" y="382" width="154" height="196" rx="18" fill="${p.card}" stroke="#d97706" stroke-opacity="0.65" stroke-width="1.5"/>
  <circle cx="1055" cy="372" r="22" fill="#f59e0b" fill-opacity="0.85"/>
  ${rtlText(1055, 380, fa(3), { size: 20, weight: 700, color: "#0b242a", font: f, anchor: "middle" })}
  ${rtlText(1055, 430, r3.name, { size: 24, weight: 700, color: p.text, font: f, anchor: "middle" })}
  ${rtlText(1055, 456, r3.sub, { size: 13, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "middle" })}
  ${ltrNum(1055, 512, fa(r3.display), { size: 32, weight: 700, color: p.accent, font: "Vazirmatn", anchor: "middle" })}
  ${rtlText(1055, 548, pctWord(r3.extra), { size: 13, weight: 700, color: p.text, font: "Vazirmatn", anchor: "middle" })}`;

  // Ranks 4–7 stacked pills on left side
  let cards = "";
  rest.forEach((it, i) => {
    const y = 266 + i * 80;
    const barW = Math.round((it.value / r1.value) * 380);
    cards += `
    <rect x="44" y="${y}" width="504" height="66" rx="16" fill="${p.card}" stroke="${p.stroke}" stroke-width="1.2"/>
    <rect x="${58 + (380 - barW)}" y="${y + 50}" width="${barW}" height="6" rx="3" fill="${p.accent2}" fill-opacity="0.85"/>
    <circle cx="512" cy="${y + 31}" r="16" fill="${p.bg2}" stroke="${p.accent}" stroke-opacity="0.6" stroke-width="1.2"/>
    ${rtlText(512, y + 37, fa(it.rank), { size: 15, weight: 700, color: p.accent, font: f, anchor: "middle" })}
    ${rtlText(482, y + 34, it.name, { size: 23, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${rtlText(340, y + 32, it.sub, { size: 13, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "end" })}
    ${ltrNum(68, y + 36, fa(it.display), { size: 24, weight: 700, color: p.accent, font: "Vazirmatn", anchor: "start" })}`;
  });

  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgDefs(p, a.id, 2)}
  ${headerBlock(1200, p, a, { titleSize: 38, subSize: 18, iconName: "trophy" })}
  ${rtlText(548, 240, "رتبه‌های ۴ تا ۷ کشور", { size: 16, weight: 700, color: p.accent2, font: "Vazirmatn", anchor: "end" })}
  ${cards}
  ${pod}
  ${brandFooter(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===========================
 * LAYOUT D: RNK-033 (Diverging Butterfly / Lollipop Chart vs National Average) — 1200×675
 * =========================== */
function svgFeatured_RNK033(a, logo) {
  const p = a.palette;
  const cx = 600;
  const maxVal = 13.0;
  const span = 235;

  let rows = "";
  const startY = 252;
  const gapY = 62;
  a.top_items.forEach((h, i) => {
    const l = a.bottom_items[i];
    const y = startY + i * gapY;
    const rw = Math.round((h.value / maxVal) * span);
    const lw = Math.round((l.value / maxVal) * span);

    // Right side = HIGHEST unemployment (crimson)
    rows += `
    <line x1="${cx}" y1="${y}" x2="${cx + rw}" y2="${y}" stroke="${p.accent}" stroke-width="10" stroke-linecap="round"/>
    <circle cx="${cx + rw}" cy="${y}" r="11" fill="${p.accent}"/>
    ${ltrNum(cx + rw + 18, y + 6, fa(h.display), { size: 19, weight: 700, color: p.accent, anchor: "start" })}
    ${rtlText(1134, y + 6, `${h.name}`, { size: 19, weight: 700, color: p.text, anchor: "end" })}
    ${rtlText(1134, y + 25, `رتبه ${fa(h.rank)}`, { size: 12, weight: 400, color: p.muted, anchor: "end" })}

    <!-- Left side = LOWEST unemployment (sapphire) -->
    <line x1="${cx}" y1="${y}" x2="${cx - lw}" y2="${y}" stroke="${p.accent2}" stroke-width="10" stroke-linecap="round"/>
    <circle cx="${cx - lw}" cy="${y}" r="11" fill="${p.accent2}"/>
    ${ltrNum(cx - lw - 18, y + 6, fa(l.display), { size: 19, weight: 700, color: p.accent2, anchor: "end" })}
    ${rtlText(68, y + 6, `${l.name}`, { size: 19, weight: 700, color: p.text, anchor: "start" })}
    ${rtlText(68, y + 25, `رتبه ${fa(l.rank)}`, { size: 12, weight: 400, color: p.muted, anchor: "start" })}`;
  });

  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgDefs(p, a.id, 3)}
  ${headerBlock(1200, p, a, { titleSize: 36, subSize: 17, iconName: "briefcase" })}
  <rect x="44" y="176" width="1112" height="398" rx="22" fill="${p.card}" stroke="${p.stroke}" stroke-width="1.5"/>
  <rect x="640" y="188" width="490" height="32" rx="16" fill="${p.accent}" fill-opacity="0.1"/>
  ${rtlText(885, 210, `${a.left_label} (▲ بیشتر)`, { size: 15, weight: 700, color: p.accent, anchor: "middle" })}
  <rect x="70" y="188" width="490" height="32" rx="16" fill="${p.accent2}" fill-opacity="0.1"/>
  ${rtlText(315, 210, `${a.right_label} (▼ کمتر)`, { size: 15, weight: 700, color: p.accent2, anchor: "middle" })}
  <line x1="${cx}" y1="220" x2="${cx}" y2="546" stroke="${p.stroke}" stroke-width="2" stroke-dasharray="6,6"/>
  ${rows}
  <rect x="435" y="556" width="330" height="32" rx="16" fill="${p.text}"/>
  ${rtlText(600, 577, pctWord(a.national_avg), { size: 14, weight: 700, color: "#ffffff", anchor: "middle" })}
  ${brandFooter(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===========================
 * LAYOUT E: RNK-051 (Thermal Spectrum / Dual Thermometer Matrix) — 1200×675
 * =========================== */
function svgFeatured_RNK051(a, logo) {
  const p = a.palette;
  let hotRows = "", coldRows = "";

  a.hot_items.forEach((it, i) => {
    const y = 248 + i * 64;
    const barW = Math.round((it.value / 30) * 494);
    hotRows += `
    <rect x="626" y="${y}" width="530" height="52" rx="14" fill="${p.card}" stroke="#f97316" stroke-opacity="0.35" stroke-width="1"/>
    <rect x="644" y="${y + 38}" width="${Math.max(40, barW)}" height="6" rx="3" fill="url(#hot_${a.id})"/>
    ${rtlText(1136, y + 29, `${fa(it.rank)}. ${it.name}`, { size: 20, weight: 700, color: p.text, anchor: "end" })}
    ${ltrNum(644, y + 28, fa(it.display), { size: 21, weight: 700, color: p.accent, anchor: "start" })}`;
  });

  a.cold_items.forEach((it, i) => {
    const y = 248 + i * 64;
    const barW = Math.round(((15 - it.value) / 10) * 494);
    coldRows += `
    <rect x="44" y="${y}" width="530" height="52" rx="14" fill="${p.card}" stroke="#38bdf8" stroke-opacity="0.35" stroke-width="1"/>
    <rect x="62" y="${y + 38}" width="${Math.max(40, barW)}" height="6" rx="3" fill="url(#cold_${a.id})"/>
    ${rtlText(554, y + 29, `${fa(it.rank)}. ${it.name}`, { size: 20, weight: 700, color: p.text, anchor: "end" })}
    ${ltrNum(62, y + 28, fa(it.display), { size: 21, weight: 700, color: p.accent2, anchor: "start" })}`;
  });

  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  ${bgDefs(p, a.id, 4)}
  ${headerBlock(1200, p, a, { titleSize: 36, subSize: 17, iconName: "flame" })}
  <rect x="626" y="184" width="530" height="48" rx="14" fill="#f97316" fill-opacity="0.16" stroke="#f97316" stroke-opacity="0.5"/>
  ${icon("flame", 1116, 194, 28, p.accent)}
  ${rtlText(1106, 215, a.hot_label, { size: 20, weight: 700, color: p.accent, anchor: "end" })}

  <rect x="44" y="184" width="530" height="48" rx="14" fill="#38bdf8" fill-opacity="0.16" stroke="#38bdf8" stroke-opacity="0.5"/>
  ${icon("snow", 534, 194, 28, p.accent2)}
  ${rtlText(524, 215, a.cold_label, { size: 20, weight: 700, color: p.accent2, anchor: "end" })}

  ${hotRows}
  ${coldRows}

  <rect x="260" y="568" width="680" height="32" rx="16" fill="${p.card}" stroke="${p.stroke}" stroke-width="1"/>
  ${rtlText(600, 589, fa(a.gap_note), { size: 14, weight: 700, color: p.text, anchor: "middle" })}
  ${brandFooter(1200, 675, p, logo, a.source)}
  </svg>`;
}

/* ===========================
 * VERTICAL / PORTRAIT ADAPTATION (Instagram 1080×1350 & Shorts 1080×1920)
 * Purpose-built native vertical layouts (NOT blindly stretched!)
 * =========================== */
function svgVertical(a, logo, W, H) {
  const p = a.palette;
  const f = a.font || "Vazirmatn";
  const isShorts = H > 1600;
  const pad = 64;
  const titleSize = isShorts ? 58 : 48;
  const subSize = isShorts ? 28 : 23;
  const yStart = isShorts ? 420 : 310;

  let body = "";
  const list = a.items
    ? a.items.slice(0, isShorts ? 10 : 7)
    : a.top_items
      ? [...a.top_items.map((x) => ({ ...x, grp: "top" })), ...a.bottom_items.map((x) => ({ ...x, grp: "bot" }))]
      : [...a.hot_items.map((x) => ({ ...x, grp: "hot" })), ...a.cold_items.map((x) => ({ ...x, grp: "cold" }))];

  const rowSpace = Math.floor((H - yStart - 190) / list.length);
  const rowH = Math.min(isShorts ? 112 : 98, rowSpace - 14);
  const maxVal = Math.max(...list.map((x) => Math.abs(x.value)));

  list.forEach((it, i) => {
    const y = yStart + i * rowSpace;
    const isAlt = it.grp === "bot" || it.grp === "cold";
    const col = isAlt ? p.accent2 : p.accent;
    const barMax = W - pad * 2 - 48;
    const pct = Math.max(0.12, Math.abs(it.value) / maxVal);
    const barW = Math.round(barMax * pct);
    const isHero = i === 0;

    body += `
    <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="${rowH}" rx="20" fill="${p.card}" stroke="${isHero ? col : p.stroke}" stroke-width="${isHero ? 2.5 : 1.2}"/>
    <rect x="${pad + 24 + (barMax - barW)}" y="${y + rowH - 18}" width="${barW}" height="8" rx="4" fill="${col}" fill-opacity="0.9"/>
    <circle cx="${W - pad - 44}" cy="${y + rowH / 2 - 4}" r="22" fill="${col}" fill-opacity="${isHero ? 1 : 0.16}"/>
    ${rtlText(W - pad - 44, y + rowH / 2 + 4, fa(it.rank), { size: 20, weight: 700, color: isHero ? (a.theme === "dark" ? "#0f172a" : "#ffffff") : col, font: f, anchor: "middle" })}
    ${rtlText(W - pad - 82, it.sub ? y + rowH / 2 - 12 : y + rowH / 2 + 4, it.name, { size: isShorts ? 32 : 28, weight: 700, color: p.text, font: f, anchor: "end" })}
    ${it.sub ? rtlText(W - pad - 82, y + rowH / 2 + 14, it.sub, { size: 16, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "end" }) : ""}
    ${ltrNum(pad + 30, y + rowH / 2 + 6, fa(it.display), { size: isShorts ? 32 : 28, weight: 700, color: col, font: "Vazirmatn", anchor: "start" })}`;
  });

  const badgeW = Math.min(480, a.badge.length * 13 + 56);
  const footY = H - 56;
  const logoH = 44;
  const logoW = Math.round((logo.w / logo.h) * logoH);

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs>
    <linearGradient id="vbg_${a.id}_${H}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${p.bg1}"/>
      <stop offset="100%" stop-color="${p.bg2}"/>
    </linearGradient>
  </defs>
  <rect width="${W}" height="${H}" fill="url(#vbg_${a.id}_${H})"/>
  <circle cx="140" cy="180" r="280" fill="${p.accent}" fill-opacity="0.07"/>
  <circle cx="${W - 100}" cy="${H - 220}" r="320" fill="${p.accent2}" fill-opacity="0.07"/>

  <rect x="${W - pad - badgeW}" y="${isShorts ? 120 : 72}" width="${badgeW}" height="46" rx="23" fill="${p.accent}" fill-opacity="0.18" stroke="${p.accent}" stroke-opacity="0.5"/>
  ${rtlText(W - pad - badgeW / 2, isShorts ? 151 : 103, a.badge, { size: 20, weight: 700, color: p.accent, font: f, anchor: "middle" })}

  ${rtlText(W - pad, isShorts ? 250 : 185, a.title, { size: titleSize, weight: 700, color: p.text, font: f, anchor: "end" })}
  ${rtlText(W - pad, isShorts ? 316 : 240, a.subtitle, { size: subSize, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "end" })}

  <line x1="${pad}" y1="${yStart - 28}" x2="${W - pad}" y2="${yStart - 28}" stroke="${p.accent}" stroke-opacity="0.5" stroke-width="2"/>
  ${body}

  <line x1="${pad}" y1="${H - 118}" x2="${W - pad}" y2="${H - 118}" stroke="${p.stroke}" stroke-width="1.5"/>
  <image x="${pad}" y="${footY - logoH + 8}" width="${logoW}" height="${logoH}" href="data:image/png;base64,${logo.b64}"/>
  <text x="${pad + logoW + 14}" y="${footY}" font-family="Vazirmatn, sans-serif" font-size="20" font-weight="700" fill="${p.muted}" text-anchor="start">sarzaminaryan.ir</text>
  ${rtlText(W - pad, footY, isShorts ? "سرزمین آریان · ذخیره کن" : a.source.replace("منبع: ", ""), { size: 17, weight: 700, color: p.muted, font: "Vazirmatn", anchor: "end" })}
  </svg>`;
}

/* ===========================
 * COMPACT SERP / ARTICLE-START THUMBNAIL (600×450, 4:3)
 * Ultra-readable even at 120px on mobile Google Search!
 * =========================== */
function svgSerpThumb(a, logo) {
  const p = a.palette;
  const f = a.font || "Vazirmatn";
  const top3 = a.items
    ? a.items.slice(0, 3)
    : a.top_items
      ? a.top_items.slice(0, 3)
      : a.hot_items.slice(0, 3);
  let rows = "";
  top3.forEach((it, i) => {
    const y = 186 + i * 58;
    const barW = Math.round((it.value / top3[0].value) * 210);
    rows += `
    <rect x="30" y="${y}" width="540" height="46" rx="12" fill="${p.card}" stroke="${i === 0 ? p.accent : p.stroke}" stroke-width="${i === 0 ? 2 : 1}"/>
    <rect x="${44 + (210 - barW)}" y="${y + 18}" width="${Math.max(18, barW)}" height="10" rx="5" fill="${i === 0 ? p.accent : p.accent2}"/>
    ${rtlText(550, y + 30, `${fa(it.rank)}. ${it.name}`, { size: 20, weight: 700, color: p.text, font: f, anchor: "end" })}
    <text x="272" y="${y + 30}" font-family="${f}, Vazirmatn, sans-serif" font-size="18" font-weight="700" fill="${i === 0 ? p.accent : p.text}" text-anchor="start" direction="ltr">${fa(it.display)}</text>`;
  });

  const badgeW = Math.min(260, a.badge.length * 8.2 + 30);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="450" viewBox="0 0 600 450">
  <defs>
    <linearGradient id="tbg_${a.id}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${p.bg1}"/>
      <stop offset="100%" stop-color="${p.bg2}"/>
    </linearGradient>
  </defs>
  <rect width="600" height="450" fill="url(#tbg_${a.id})"/>
  <rect x="${570 - badgeW}" y="26" width="${badgeW}" height="30" rx="15" fill="${p.accent}" fill-opacity="0.2"/>
  ${rtlText(570 - badgeW / 2, 46, a.badge, { size: 12, weight: 700, color: p.accent, font: f, anchor: "middle" })}
  ${rtlText(570, 108, a.title, { size: 28, weight: 700, color: p.text, font: f, anchor: "end" })}
  ${rtlText(570, 146, a.subtitle, { size: 15, weight: 400, color: p.muted, font: "Vazirmatn", anchor: "end" })}
  ${rows}
  ${brandFooter(600, 450, p, logo, "", { compact: true })}
  </svg>`;
}

const FEATURED_RENDERERS = {
  "RNK-001": svgFeatured_RNK001,
  "RNK-004": svgFeatured_RNK004,
  "RNK-021": svgFeatured_RNK021,
  "RNK-033": svgFeatured_RNK033,
  "RNK-051": svgFeatured_RNK051,
};

async function main() {
  const logos = await loadLogos();
  const manifest = [];

  for (const a of DATA.articles) {
    const logo = a.theme === "dark" ? logos.light : logos.dark;
    const textContrast = contrastRatio(a.palette.text, a.palette.card);
    const mutedContrast = contrastRatio(a.palette.muted, a.palette.bg1);
    const outSub = path.join(OUT_DIR, a.id);
    fs.mkdirSync(outSub, { recursive: true });

    const jobs = [
      { key: "featured", w: 1200, h: 675, svg: FEATURED_RENDERERS[a.id](a, logo), q: 86 },
      { key: "instagram", w: 1080, h: 1350, svg: svgVertical(a, logo, 1080, 1350), q: 86 },
      { key: "shorts", w: 1080, h: 1920, svg: svgVertical(a, logo, 1080, 1920), q: 86 },
      { key: "serp_thumb", w: 600, h: 450, svg: svgSerpThumb(a, logo), q: 86 },
    ];

    const files = {};
    for (const j of jobs) {
      const buf = Buffer.from(j.svg);
      const outPath = path.join(outSub, `${a.id}-${j.key}-${j.w}x${j.h}.webp`);
      await sharp(buf, { density: 192 })
        .resize(j.w, j.h, { kernel: "lanczos3" })
        .webp({ quality: Math.max(j.q, 90), effort: 5 })
        .toFile(outPath);

      const stat = fs.statSync(outPath);
      files[j.key] = { path: path.relative(ROOT, outPath), width: j.w, height: j.h, bytes: stat.size };

      // Save PNG previews in /tmp for instant visual inspection via read_file
      if (j.key === "featured" || (a.id === "RNK-021" && j.key === "instagram") || (a.id === "RNK-051" && j.key === "shorts") || (a.id === "RNK-001" && j.key === "serp_thumb")) {
        await sharp(outPath).png().toFile(path.join(PREVIEW_DIR, `${a.id}-${j.key}.png`));
      }
    }

    manifest.push({
      id: a.id,
      layout: a.layout,
      theme: a.theme,
      font: a.font,
      data_file: a.data_file,
      contrast_text_card: Number(textContrast.toFixed(2)),
      contrast_muted_bg: Number(mutedContrast.toFixed(2)),
      logo_variant: a.theme === "dark" ? "light" : "dark",
      files,
    });
    console.log(`Rendered ${a.id} (${a.layout}, contrast=${textContrast.toFixed(2)}/${mutedContrast.toFixed(2)})`);
  }

  fs.writeFileSync(path.join(OUT_DIR, "manifest.json"), JSON.stringify({ schema: "sa-infographic-manifest/1", batch: "pilot-1", count: manifest.length, items: manifest }, null, 2));
  console.log(`\nDone: ${manifest.length * 4} WebPs written to ${OUT_DIR}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});

#!/usr/bin/env node
/**
 * Sarzamin Aryan — Game of Thrones House-Banner Battle Sample (VS-04: Lorestan vs Kermanshah)
 * SINGLE SAMPLE ONLY (per owner request: "یک نمونه رو بساز فقط، و ارائه کن، تایید شد ادامه بده")
 *   1) poster: Two woven medieval heraldic banners hanging from forged iron crossbars on a stormy ember battlefield,
 *              each province name in BOLD Persian + English with equal scale & high contrast, house sigil watermarks,
 *              crossed blades, fire-vs-ice war lighting, metallic center VS emblem.
 *   2) stats:  7-row comparison infographic — PURE BOLD NUMBERS ONLY (ZERO unit words like کم/باب/اثر/رشته next to numbers),
 *              each row's winning value clearly marked in EMERALD GREEN (#34d399) + crisp green check + green bar,
 *              ZERO overall score/tally at top or bottom, ZERO winner crown on either province, ZERO CTA!
 */
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const sharp = require("/tmp/sh/node_modules/sharp");

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const OUT_DIR = path.join(ROOT, "deliverables/ranking-infographics/versus-got-sample");
const PREVIEW_DIR = "/tmp/sa-info-versus-got-sample";

fs.mkdirSync(OUT_DIR, { recursive: true });
fs.mkdirSync(PREVIEW_DIR, { recursive: true });
process.env.FONTCONFIG_FILE = "/tmp/sa-fonts/fonts.conf";

const FA = ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹"];
function fa(v) {
  return String(v)
    .replaceAll("-", "−")
    .replaceAll(",", "٬")
    .replace(/\.(?=\d)/g, "٫")
    .replace(/\d/g, (d) => FA[Number(d)]);
}
function esc(s) {
  return String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}
function rtlText(x, y, text, { size = 22, weight = 700, color = "#fff", anchor = "end", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  const sa = anchor === "end" ? "start" : anchor === "start" ? "end" : "middle";
  return `<text x="${x}" y="${y}" font-family="Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${sa}" direction="rtl" unicode-bidi="isolate">${esc(text)}</text>`;
}
function ltrText(x, y, text, { size = 22, weight = 800, color = "#fff", anchor = "middle", opacity = 1, ls = 0 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  const lsp = ls ? ` letter-spacing="${ls}"` : "";
  return `<text x="${x}" y="${y}" font-family="Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${anchor}" direction="ltr" unicode-bidi="isolate"${lsp}>${esc(text)}</text>`;
}

const ICONS = {
  star: (c) => `<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" stroke="${c}" stroke-width="2" fill="${c}" fill-opacity="0.22"/>`,
  road: (c) => `<path d="M6 21 9 3M18 21 15 3M12 5v2M12 11v2M12 17v2" stroke="${c}" stroke-width="2.2" stroke-linecap="round" fill="none"/>`,
  grad: (c) => `<path d="M22 10 12 5 2 10l10 5 10-5ZM6 12v5c3 3 9 3 12 0v-5" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  heart: (c) => `<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z" stroke="${c}" stroke-width="2" fill="${c}" fill-opacity="0.22"/>`,
  book: (c) => `<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2Z" stroke="${c}" stroke-width="2" stroke-linejoin="round" fill="none"/>`,
  trophy: (c) => `<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18M4 22h16M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22M18 2H6v7a6 6 0 0 0 12 0V2Z" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  chart: (c) => `<path d="M3 20h18M7 16v-5M12 16V7M17 16v-8" stroke="${c}" stroke-width="2.2" stroke-linecap="round" fill="none"/>`,
};
function icon(name, x, y, size, color) {
  return `<g transform="translate(${x},${y}) scale(${(size / 24).toFixed(3)})">${(ICONS[name] || ICONS.star)(color)}</g>`;
}
function centeredIconLabel(cx, cy, iconName, label, iconSize, fontSize, color, weight = 700) {
  const estW = [...label].reduce((acc, ch) => {
    if (ch === " ") return acc + fontSize * 0.28;
    if (ch === "‌") return acc;
    if ("()۰۱۲۳۴۵۶۷۸۹٪#".includes(ch)) return acc + fontSize * 0.48;
    if ("آادذرزژو".includes(ch)) return acc + fontSize * 0.40;
    return acc + fontSize * 0.51;
  }, 0);
  const gap = 8;
  const totalW = iconSize + gap + estW;
  const iconX = cx + totalW / 2 - iconSize;
  const textRightX = iconX - gap;
  return `${icon(iconName, iconX, cy - iconSize / 2, iconSize, color)}${rtlText(textRightX, cy + Math.round(fontSize * 0.34), label, { size: fontSize, weight, color, anchor: "end" })}`;
}
function checkDot(cx, cy, r) {
  return `<circle cx="${cx}" cy="${cy}" r="${r}" fill="#10b981"/>
  <path d="M${cx - r * 0.42} ${cy + r * 0.04} L${cx - r * 0.12} ${cy + r * 0.34} L${cx + r * 0.44} ${cy - r * 0.28}" stroke="#052e16" stroke-width="${Math.max(2, r * 0.24).toFixed(1)}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
}

// VS-04 Sample Data — PURE NUMBERS ONLY (units moved into center labels, ZERO overall tally!)
const SAMPLE = {
  id: "VS-04",
  badge: "دوئل استانی سرزمین آریان",
  source: "منابع: مرکز آمار، نظام پزشکی، سازمان راهداری، نهاد کتابخانه‌ها، یونسکو و ایران‌ژئو",
  provA: { fa: "لرستان", en: "LORESTAN", banner1: "#b91c1c", banner2: "#5b0b0b", trim: "#f5c451", glow: "#ff5a36", sigil: "falak" },
  provB: { fa: "کرمانشاه", en: "KERMANSHAH", banner1: "#1d4ed8", banner2: "#0d1f54", trim: "#d6e4f0", glow: "#38bdf8", sigil: "taq" },
  metrics: [
    { key: "heritage",  icon: "star",   label: "میراث و آثار جهانی",          a: 3,     aStr: "3",      b: 4,     bStr: "4" },
    { key: "roads",     icon: "road",   label: "آزادراه و بزرگراه (کیلومتر)", a: 788,   aStr: "788",    b: 452,   bStr: "452" },
    { key: "education", icon: "grad",   label: "نرخ سواد (درصد)",             a: 94.9,  aStr: "94.9",   b: 96.8,  bStr: "96.8" },
    { key: "health",    icon: "heart",  label: "پزشک (در ۱۰ هزار نفر)",       a: 12.6,  aStr: "12.6",   b: 16.2,  bStr: "16.2" },
    { key: "library",   icon: "book",   label: "کتابخانه عمومی",              a: 60,    aStr: "60",     b: 108,   bStr: "108" },
    { key: "sports",    icon: "trophy", label: "تنوع رشته‌های ورزشی",         a: 16,    aStr: "16",     b: 15,    bStr: "15" },
    { key: "hdi",       icon: "chart",  label: "شاخص توسعه انسانی",           a: 0.781, aStr: "0.781",  b: 0.796, bStr: "0.796" },
  ],
};

/* ============ HERALDIC HOUSE SIGILS (subtle engraved crest inside each banner) ============ */
function sigilCrest(kind, cx, cy, s, color) {
  if (kind === "falak") {
    // Falak-ol-Aflak fortress crest emblem
    return `<g transform="translate(${cx - s * 0.5},${cy - s * 0.42}) scale(${(s / 120).toFixed(3)})" stroke="${color}" fill="${color}" fill-opacity="0.16" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round">
      <path d="M18 82 V38 H30 V48 H44 V30 H58 V42 H74 V26 H88 V42 H102 V30 V82 Z"/>
      <path d="M40 82 V58 A10 10 0 0 1 60 58 V82 M72 82 V60 A9 9 0 0 1 90 60 V82" fill="none"/>
      <path d="M10 92 Q60 106 110 92" fill="none" stroke-width="2.5"/>
    </g>`;
  }
  // Taq-e Bostan grand Sassanian arch crest emblem
  return `<g transform="translate(${cx - s * 0.5},${cy - s * 0.42}) scale(${(s / 120).toFixed(3)})" stroke="${color}" fill="${color}" fill-opacity="0.16" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round">
    <rect x="20" y="24" width="80" height="62" rx="3"/>
    <path d="M36 86 V54 A24 26 0 0 1 84 54 V86" fill="none" stroke-width="3.8"/>
    <path d="M46 86 V57 A14 15 0 0 1 74 57 V86" fill="none" stroke-width="2"/>
    <path d="M48 34 Q60 26 72 34" fill="none" stroke-width="2.5"/>
    <path d="M10 92 Q60 106 110 92" fill="none" stroke-width="2.5"/>
  </g>`;
}

/* ============ GAME OF THRONES MEDIEVAL SWALLOWTAIL BANNER ============ */
function houseBanner(cx, topY, bw, bh, p, id, fontScale = 1) {
  const half = bw / 2;
  const xL = cx - half, xR = cx + half;
  const tipY = topY + bh;
  const shoulderY = tipY - bh * 0.22;
  const rodY = topY;
  const rodOver = Math.round(bw * 0.14);

  // Subtle vertical cloth fold sheen + stitched border inset
  const inset = Math.max(8, Math.round(bw * 0.065));
  const bannerPath = `M${xL} ${rodY + 8} H${xR} V${shoulderY} L${cx} ${tipY} L${xL} ${shoulderY} Z`;
  const innerPath = `M${xL + inset} ${rodY + 8 + inset} H${xR - inset} V${shoulderY - inset * 0.4} L${cx} ${tipY - inset * 1.4} L${xL + inset} ${shoulderY - inset * 0.4} Z`;

  // Bold Persian + English names — crisp high-contrast cream/white!
  const faSize = Math.round((p.fa.length > 7 ? 42 : 52) * fontScale);
  const enSize = Math.round((p.en.length > 8 ? 20 : 24) * fontScale);
  const sigilY = topY + Math.round(bh * 0.24);
  const faY = topY + Math.round(bh * 0.56);
  const divY = faY + Math.round(16 * fontScale);
  const enY = divY + Math.round(30 * fontScale);

  const rodH = Math.max(8, Math.round(bw * 0.036));
  const rodW = bw + rodOver * 2;
  return `
  <g filter="url(#banSh_${id})">
    <!-- Forged medieval iron crossbar rod (rect so librsvg always renders gradient/fill cleanly) -->
    <rect x="${xL - rodOver}" y="${rodY - Math.round(rodH / 2)}" width="${rodW}" height="${rodH}" rx="${Math.round(rodH / 2)}" fill="url(#iron_${id})" stroke="#94a3b8" stroke-width="1"/>
    <line x1="${xL - rodOver + 8}" y1="${rodY - Math.round(rodH * 0.22)}" x2="${xR + rodOver - 8}" y2="${rodY - Math.round(rodH * 0.22)}" stroke="#e2e8f0" stroke-width="1" stroke-opacity="0.48"/>
    <!-- Iron finial spear caps connected seamlessly to the rod -->
    <polygon points="${xL - rodOver - 14},${rodY} ${xL - rodOver + 4},${rodY - Math.round(rodH * 0.85)} ${xL - rodOver + 4},${rodY + Math.round(rodH * 0.85)}" fill="${p.trim}" stroke="#0b0f17" stroke-width="0.9"/>
    <polygon points="${xR + rodOver + 14},${rodY} ${xR + rodOver - 4},${rodY - Math.round(rodH * 0.85)} ${xR + rodOver - 4},${rodY + Math.round(rodH * 0.85)}" fill="${p.trim}" stroke="#0b0f17" stroke-width="0.9"/>
    <!-- Main woven heraldic banner cloth -->
    <path d="${bannerPath}" fill="url(#bGrad_${id})" stroke="${p.trim}" stroke-width="${Math.max(3, Math.round(bw * 0.014))}" stroke-linejoin="round"/>
    <!-- Cloth fold lighting overlay (left highlight, center soft ridge, right shadow) -->
    <path d="${bannerPath}" fill="url(#fold_${id})" opacity="0.55"/>
    <!-- Woven fabric horizontal linen weave texture -->
    <path d="${bannerPath}" fill="url(#weave_${id})" opacity="0.48"/>
    <!-- Inner stitched gold/silver trim border -->
    <path d="${innerPath}" fill="none" stroke="${p.trim}" stroke-width="1.6" stroke-dasharray="7 5" opacity="0.82"/>
    <!-- Top brass studs / rivets anchoring cloth to the iron rod -->
    ${[0.14, 0.38, 0.62, 0.86].map((f) => `<rect x="${Math.round(xL + bw * f) - 4}" y="${rodY - Math.round(rodH * 0.65)}" width="8" height="${Math.round(rodH * 1.45)}" rx="2" fill="${p.trim}" stroke="#0b0f17" stroke-width="0.9"/>`).join("")}
    <!-- Heraldic crest watermark inside upper banner -->
    ${sigilCrest(p.sigil, cx, sigilY, Math.round(bw * 0.38), p.trim)}
    <!-- Crisp ornamental hairline above & below province name -->
    <line x1="${cx - bw * 0.32}" y1="${faY - faSize * 0.92}" x2="${cx + bw * 0.32}" y2="${faY - faSize * 0.92}" stroke="${p.trim}" stroke-width="1.4" opacity="0.72"/>
    <!-- Province Name: BOLD PERSIAN (with dark shadow for rock-solid legibility) -->
    <g filter="url(#txtSh_${id})">
      ${rtlText(cx, faY, p.fa, { size: faSize, weight: 900, color: "#fff8eb", anchor: "middle" })}
      <line x1="${cx - bw * 0.24}" y1="${divY}" x2="${cx + bw * 0.24}" y2="${divY}" stroke="${p.trim}" stroke-width="1.8" opacity="0.9"/>
      <polygon points="${cx},${divY - 5} ${cx + 5},${divY} ${cx},${divY + 5} ${cx - 5},${divY}" fill="${p.trim}"/>
      ${ltrText(cx, enY, p.en, { size: enSize, weight: 800, color: "#ffffff", anchor: "middle", ls: 3.2 })}
    </g>
    <!-- Small bottom ornamental tassel diamond -->
    <circle cx="${cx}" cy="${tipY - Math.round(bh * 0.14)}" r="${Math.max(4, Math.round(bw * 0.016))}" fill="${p.trim}" opacity="0.9"/>
  </g>`;
}

/* ============ CROSSED MEDIEVAL BATTLE BLADES (behind center VS) ============ */
function crossedBlades(cx, cy, len, id) {
  return `
  <g opacity="0.62" stroke="#cbd5e1" stroke-linecap="round" stroke-linejoin="round">
    <!-- Sword 1: top-left to bottom-right -->
    <g transform="translate(${cx},${cy}) rotate(-42)">
      <path d="M-5 ${-len * 0.25} L0 ${-len} L5 ${-len * 0.25} L4 ${len * 0.42} L-4 ${len * 0.42} Z" fill="#94a3b8" stroke="#f1f5f9" stroke-width="1.1"/>
      <line x1="0" y1="${-len * 0.85}" x2="0" y2="${len * 0.35}" stroke="#0f172a" stroke-width="1.4" opacity="0.5"/>
      <rect x="-18" y="${len * 0.42}" width="36" height="6" rx="2" fill="#f5c451" stroke="#78350f" stroke-width="1"/>
      <rect x="-4" y="${len * 0.48}" width="8" height="22" rx="2" fill="#1e293b" stroke="#94a3b8" stroke-width="1"/>
      <circle cx="0" cy="${len * 0.48 + 25}" r="6" fill="#f5c451" stroke="#78350f" stroke-width="1"/>
    </g>
    <!-- Sword 2: top-right to bottom-left -->
    <g transform="translate(${cx},${cy}) rotate(42)">
      <path d="M-5 ${-len * 0.25} L0 ${-len} L5 ${-len * 0.25} L4 ${len * 0.42} L-4 ${len * 0.42} Z" fill="#94a3b8" stroke="#f1f5f9" stroke-width="1.1"/>
      <line x1="0" y1="${-len * 0.85}" x2="0" y2="${len * 0.35}" stroke="#0f172a" stroke-width="1.4" opacity="0.5"/>
      <rect x="-18" y="${len * 0.42}" width="36" height="6" rx="2" fill="#f5c451" stroke="#78350f" stroke-width="1"/>
      <rect x="-4" y="${len * 0.48}" width="8" height="22" rx="2" fill="#1e293b" stroke="#94a3b8" stroke-width="1"/>
      <circle cx="0" cy="${len * 0.48 + 25}" r="6" fill="#f5c451" stroke="#78350f" stroke-width="1"/>
    </g>
  </g>`;
}

function battleDefs(id, W, H, pA, pB, isPoster) {
  const cx = W / 2;
  const embers = [];
  for (let i = 0; i < (isPoster ? 48 : 22); i++) {
    const px = ((i * 211 + 59) % (W - 40)) + 20;
    const py = ((i * 149 + 37) % (H - 40)) + 20;
    const r = (i % 5 === 0) ? 2.8 : (i % 3 === 0) ? 1.8 : 1.1;
    const col = px >= cx ? "#ff7a3d" : "#7dd3fc";
    embers.push(`<circle cx="${px}" cy="${py}" r="${r}" fill="${col}" fill-opacity="${((i % 4 + 2) * 0.12).toFixed(2)}"/>`);
  }
  return `<defs>
    <radialGradient id="fire_${id}" cx="82%" cy="38%" r="62%">
      <stop offset="0%" stop-color="${pA.glow}" stop-opacity="${isPoster ? 0.42 : 0.24}"/>
      <stop offset="55%" stop-color="#7f1d1d" stop-opacity="${isPoster ? 0.22 : 0.10}"/>
      <stop offset="100%" stop-color="#05070d" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="ice_${id}" cx="18%" cy="38%" r="62%">
      <stop offset="0%" stop-color="${pB.glow}" stop-opacity="${isPoster ? 0.40 : 0.22}"/>
      <stop offset="55%" stop-color="#1e3a8a" stop-opacity="${isPoster ? 0.22 : 0.10}"/>
      <stop offset="100%" stop-color="#05070d" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="bGrad_A_${id}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="${pA.banner1}"/>
      <stop offset="68%" stop-color="#7f1d1d"/>
      <stop offset="100%" stop-color="${pA.banner2}"/>
    </linearGradient>
    <linearGradient id="bGrad_B_${id}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="${pB.banner1}"/>
      <stop offset="68%" stop-color="#1e3a8a"/>
      <stop offset="100%" stop-color="${pB.banner2}"/>
    </linearGradient>
    <linearGradient id="fold_A_${id}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.35"/>
      <stop offset="22%" stop-color="#ffffff" stop-opacity="0.14"/>
      <stop offset="50%" stop-color="#000000" stop-opacity="0.16"/>
      <stop offset="76%" stop-color="#ffffff" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.40"/>
    </linearGradient>
    <linearGradient id="fold_B_${id}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.35"/>
      <stop offset="22%" stop-color="#ffffff" stop-opacity="0.14"/>
      <stop offset="50%" stop-color="#000000" stop-opacity="0.16"/>
      <stop offset="76%" stop-color="#ffffff" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.40"/>
    </linearGradient>
    <linearGradient id="iron_A_${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#94a3b8"/><stop offset="50%" stop-color="#334155"/><stop offset="100%" stop-color="#0f172a"/></linearGradient>
    <linearGradient id="iron_B_${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#94a3b8"/><stop offset="50%" stop-color="#334155"/><stop offset="100%" stop-color="#0f172a"/></linearGradient>
    <pattern id="weave_A_${id}" width="6" height="6" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="6" y2="0" stroke="#000000" stroke-width="0.9" stroke-opacity="0.18"/>
      <line x1="0" y1="0" x2="0" y2="6" stroke="#ffffff" stroke-width="0.7" stroke-opacity="0.06"/>
    </pattern>
    <pattern id="weave_B_${id}" width="6" height="6" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="6" y2="0" stroke="#000000" stroke-width="0.9" stroke-opacity="0.18"/>
      <line x1="0" y1="0" x2="0" y2="6" stroke="#ffffff" stroke-width="0.7" stroke-opacity="0.06"/>
    </pattern>
    <pattern id="chain_${id}" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M20 0 L40 20 L20 40 L0 20 Z" fill="none" stroke="#ffffff" stroke-width="0.6" stroke-opacity="0.05"/>
    </pattern>
    <filter id="grain_${id}" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="2" stitchTiles="stitch" result="n"/>
      <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.06 0" in="n"/>
    </filter>
    <filter id="banSh_A_${id}" x="-15%" y="-10%" width="130%" height="130%">
      <feDropShadow dx="0" dy="14" stdDeviation="12" flood-color="#000000" flood-opacity="0.72"/>
    </filter>
    <filter id="banSh_B_${id}" x="-15%" y="-10%" width="130%" height="130%">
      <feDropShadow dx="0" dy="14" stdDeviation="12" flood-color="#000000" flood-opacity="0.72"/>
    </filter>
    <filter id="txtSh_A_${id}" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000000" flood-opacity="0.78"/>
    </filter>
    <filter id="txtSh_B_${id}" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000000" flood-opacity="0.78"/>
    </filter>
    <filter id="sh_${id}" x="-6%" y="-10%" width="112%" height="130%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#000000" flood-opacity="0.52"/>
    </filter>
    <filter id="vsGlow_${id}" x="-45%" y="-45%" width="190%" height="190%">
      <feGaussianBlur stdDeviation="8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <linearGradient id="vsMetal_${id}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#fff8eb"/>
      <stop offset="100%" stop-color="#ff5a36"/>
    </linearGradient>
    <radialGradient id="vig_${id}" cx="50%" cy="50%" r="74%">
      <stop offset="52%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="100%" stop-color="#020308" stop-opacity="0.72"/>
    </radialGradient>
  </defs>
  <rect width="${W}" height="${H}" fill="#07090f"/>
  <rect width="${W}" height="${H}" fill="url(#fire_${id})"/>
  <rect width="${W}" height="${H}" fill="url(#ice_${id})"/>
  <rect width="${W}" height="${H}" fill="url(#chain_${id})"/>
  <rect width="${W}" height="${H}" filter="url(#grain_${id})"/>
  <rect width="${W}" height="${H}" fill="url(#vig_${id})"/>
  ${embers.join("")}`;
}

function vsEmblem(cx, cy, r, id) {
  const outer = [
    [cx, cy - r * 1.18], [cx + r * 0.96, cy - r * 0.62], [cx + r * 0.96, cy + r * 0.62],
    [cx, cy + r * 1.18], [cx - r * 0.96, cy + r * 0.62], [cx - r * 0.96, cy - r * 0.62],
  ].map((p) => p.join(",")).join(" ");
  const inner = [
    [cx, cy - r * 0.96], [cx + r * 0.78, cy - r * 0.48], [cx + r * 0.78, cy + r * 0.48],
    [cx, cy + r * 0.96], [cx - r * 0.78, cy + r * 0.48], [cx - r * 0.78, cy - r * 0.48],
  ].map((p) => p.join(",")).join(" ");
  return `
  <polygon points="${outer}" fill="#090c14" stroke="url(#vsMetal_${id})" stroke-width="4.2" filter="url(#vsGlow_${id})"/>
  <polygon points="${inner}" fill="#121826" stroke="#f5c451" stroke-width="1.2" stroke-opacity="0.5"/>
  <text x="${cx}" y="${cy + Math.round(r * 0.30)}" font-family="Vazirmatn, sans-serif" font-size="${Math.round(r * 0.85)}" font-weight="900" fill="url(#vsMetal_${id})" text-anchor="middle" letter-spacing="1.5">VS</text>`;
}

function footer(W, H, pad, logo, rightText, compact = false) {
  const footY = H - (compact ? 16 : 20);
  const lh = compact ? 22 : 28;
  const lw = Math.round((logo.w / logo.h) * lh);
  return `
  <line x1="${pad}" y1="${H - (compact ? 42 : 48)}" x2="${W - pad}" y2="${H - (compact ? 42 : 48)}" stroke="#ffffff" stroke-width="1" stroke-opacity="0.16"/>
  <image x="${pad}" y="${footY - lh + 5}" width="${lw}" height="${lh}" href="data:image/png;base64,${logo.b64}"/>
  <text x="${pad + lw + 10}" y="${footY}" font-family="Vazirmatn, sans-serif" font-size="${compact ? 11 : 12.5}" font-weight="700" fill="#cbd5e1" text-anchor="start">sarzaminaryan.ir</text>
  ${rtlText(W - pad, footY, fa(rightText), { size: compact ? 11 : 11.5, weight: 500, color: "#cbd5e1", anchor: "end" })}`;
}

/* ============ IMAGE 1: GAME OF THRONES BATTLE BANNERS POSTER ============ */
function renderPoster(logo, W, H, tag) {
  const id = `VS04_p_${tag}`;
  const cx = W / 2, cy = H / 2;
  const isLand = W > H, isShorts = H > 1600, isThumb = W === 600;
  const pad = isThumb ? 22 : 46;
  const pA = SAMPLE.provA, pB = SAMPLE.provB;

  const badgeW = isThumb ? 210 : isShorts ? 390 : 330;
  const badgeH = isThumb ? 28 : 42;
  const badgeY = isThumb ? 16 : isShorts ? 84 : isLand ? 28 : 46;
  const pill = `
    <rect x="${cx - badgeW / 2}" y="${badgeY}" width="${badgeW}" height="${badgeH}" rx="${badgeH / 2}" fill="#0a0e18" fill-opacity="0.86" stroke="#f5c451" stroke-opacity="0.52" stroke-width="1.4"/>
    ${rtlText(cx, badgeY + Math.round(badgeH * 0.67), SAMPLE.badge, { size: isThumb ? 12.5 : isShorts ? 20 : 16, weight: 800, color: "#fef3c7", anchor: "middle" })}`;

  let body = "";
  if (isLand) {
    const bw = isThumb ? 182 : 330;
    const bh = isThumb ? 280 : 480;
    const topY = isThumb ? 68 : 98;
    const offX = isThumb ? 166 : 338;
    const bladeLen = isThumb ? 115 : 225;
    const fSc = isThumb ? 0.56 : 1.04;
    body = `
      ${crossedBlades(cx, cy + (isThumb ? 6 : 16), bladeLen, id)}
      ${houseBanner(cx + offX, topY, bw, bh, pA, `A_${id}`, fSc)}
      ${houseBanner(cx - offX, topY, bw, bh, pB, `B_${id}`, fSc)}
      ${vsEmblem(cx, cy + (isThumb ? 4 : 8), isThumb ? 34 : 58, id)}`;
  } else {
    // Vertical (Instagram 1080×1350 & Shorts 1080×1920): TWO proud side-by-side medieval banners with crisp VS battle gap!
    const bw = isShorts ? 360 : 352;
    const bh = isShorts ? 920 : 730;
    const topY = isShorts ? 375 : 220;
    const offX = isShorts ? 276 : 272;
    const fSc = isShorts ? 1.18 : 1.10;
    body = `
      ${crossedBlades(cx, topY + bh * 0.48, isShorts ? 320 : 265, id)}
      ${houseBanner(cx + offX, topY, bw, bh, pA, `A_${id}`, fSc)}
      ${houseBanner(cx - offX, topY, bw, bh, pB, `B_${id}`, fSc)}
      ${vsEmblem(cx, topY + bh * 0.56, isShorts ? 60 : 54, id)}`;
  }

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  ${battleDefs(id, W, H, pA, pB, true)}${pill}${body}${footer(W, H, pad, logo, isThumb ? "سرزمین آریان" : "مقایسه رسمی در ۷ شاخص", isThumb)}</svg>`;
}

/* ============ IMAGE 2: UNIT-FREE PURE-NUMBER 7-INDICATOR STATS (GREEN ROW WINNER, ZERO OVERALL SCORE!) ============ */
function renderStats(logo, W, H, tag) {
  const id = `VS04_s_${tag}`;
  const cx = W / 2;
  const isLand = W > H, isShorts = H > 1600, isThumb = W === 600;
  const pad = isThumb ? 22 : 44;
  const pA = SAMPLE.provA, pB = SAMPLE.provB;

  const winGreen = "#34d399";
  const winBar = "#10b981";
  const loseBar = "#334155";
  const loseText = "#cbd5e1";
  const cardBg = "#0c111d";
  const cardStroke = "#334155";

  if (isLand && !isThumb) {
    const head = `
    <rect x="${pad}" y="22" width="${W - pad * 2}" height="96" rx="20" fill="${cardBg}" fill-opacity="0.9" stroke="${cardStroke}" stroke-width="1.6" filter="url(#sh_${id})"/>
    ${rtlText(cx + 300, 66, pA.fa, { size: 34, weight: 900, color: "#fff8eb", anchor: "middle" })}
    ${ltrText(cx + 300, 96, pA.en, { size: 13.5, weight: 700, color: "#94a3b8", anchor: "middle", ls: 2.4 })}
    ${rtlText(cx - 300, 66, pB.fa, { size: 34, weight: 900, color: "#fff8eb", anchor: "middle" })}
    ${ltrText(cx - 300, 96, pB.en, { size: 13.5, weight: 700, color: "#94a3b8", anchor: "middle", ls: 2.4 })}
    ${vsEmblem(cx, 70, 32, id)}`;

    const centerW = 290, barMax = 240, rowH = 54, step = 64, startY = 142;
    const rows = SAMPLE.metrics.map((mt, i) => {
      const y = startY + i * step, midY = y + rowH / 2;
      const winA = mt.a > mt.b, winB = mt.b > mt.a;
      const maxV = Math.max(mt.a, mt.b);
      const wA = Math.max(20, Math.round((mt.a / maxV) * barMax));
      const wB = Math.max(20, Math.round((mt.b / maxV) * barMax));
      return `
      <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="${rowH}" rx="13" fill="${cardBg}" fill-opacity="0.88" stroke="${cardStroke}" stroke-width="1.3" filter="url(#sh_${id})"/>
      ${winA ? `<rect x="${W - pad - 7}" y="${y + 7}" width="7" height="${rowH - 14}" rx="3.5" fill="${winBar}"/>` : ""}
      ${winB ? `<rect x="${pad}" y="${y + 7}" width="7" height="${rowH - 14}" rx="3.5" fill="${winBar}"/>` : ""}
      <rect x="${cx - centerW / 2}" y="${y + 5}" width="${centerW}" height="${rowH - 10}" rx="9" fill="#131c2e" stroke="#475569" stroke-width="1"/>
      ${centeredIconLabel(cx, midY, mt.icon, mt.label, 21, 15.5, "#f8fafc", 800)}
      <rect x="${cx + centerW / 2 + 6}" y="${midY - 8}" width="${wA}" height="16" rx="8" fill="${winA ? winBar : loseBar}" opacity="${winA ? 1 : 0.72}"/>
      <rect x="${cx - centerW / 2 - 6 - wB}" y="${midY - 8}" width="${wB}" height="16" rx="8" fill="${winB ? winBar : loseBar}" opacity="${winB ? 1 : 0.72}"/>
      ${ltrText(W - pad - 54, midY + 8, fa(mt.aStr), { size: winA ? 25 : 21, weight: winA ? 900 : 700, color: winA ? winGreen : loseText, anchor: "end" })}
      ${winA ? checkDot(W - pad - 30, midY, 12) : ""}
      ${ltrText(pad + 54, midY + 8, fa(mt.bStr), { size: winB ? 25 : 21, weight: winB ? 900 : 700, color: winB ? winGreen : loseText, anchor: "start" })}
      ${winB ? checkDot(pad + 30, midY, 12) : ""}`;
    }).join("");

    return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
    ${battleDefs(id, W, H, pA, pB, false)}${head}${rows}${footer(W, H, pad, logo, SAMPLE.source)}</svg>`;
  }

  if (isThumb) {
    const head = `
    <rect x="${pad}" y="18" width="${W - pad * 2}" height="74" rx="16" fill="${cardBg}" fill-opacity="0.9" stroke="${cardStroke}" stroke-width="1.4"/>
    ${rtlText(cx + 150, 56, pA.fa, { size: 22, weight: 900, color: "#fff8eb", anchor: "middle" })}
    ${ltrText(cx + 150, 76, pA.en, { size: 10.5, weight: 700, color: "#94a3b8", anchor: "middle", ls: 1.5 })}
    ${rtlText(cx - 150, 56, pB.fa, { size: 22, weight: 900, color: "#fff8eb", anchor: "middle" })}
    ${ltrText(cx - 150, 76, pB.en, { size: 10.5, weight: 700, color: "#94a3b8", anchor: "middle", ls: 1.5 })}
    ${vsEmblem(cx, 55, 22, id)}`;

    const rows = SAMPLE.metrics.slice(0, 5).map((mt, i) => {
      const y = 108 + i * 56, midY = y + 23;
      const winA = mt.a > mt.b, winB = mt.b > mt.a;
      return `
      <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="46" rx="10" fill="${cardBg}" fill-opacity="0.9" stroke="${cardStroke}" stroke-width="1.1"/>
      ${winA ? `<rect x="${W - pad - 6}" y="${y + 6}" width="6" height="34" rx="3" fill="${winBar}"/>` : ""}
      ${winB ? `<rect x="${pad}" y="${y + 6}" width="6" height="34" rx="3" fill="${winBar}"/>` : ""}
      ${rtlText(cx, midY + 5, mt.label, { size: 13.5, weight: 700, color: "#f8fafc", anchor: "middle" })}
      ${ltrText(W - pad - 34, midY + 7, fa(mt.aStr), { size: 20, weight: 900, color: winA ? winGreen : loseText, anchor: "end" })}
      ${ltrText(pad + 34, midY + 7, fa(mt.bStr), { size: 20, weight: 900, color: winB ? winGreen : loseText, anchor: "start" })}
      ${winA ? checkDot(W - pad - 19, midY, 8) : ""}
      ${winB ? checkDot(pad + 19, midY, 8) : ""}`;
    }).join("");

    return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
    ${battleDefs(id, W, H, pA, pB, false)}${head}${rows}${footer(W, H, pad, logo, "سرزمین آریان", true)}</svg>`;
  }

  // Vertical: Instagram (1080×1350) & Shorts (1080×1920)
  const badgeY = isShorts ? 72 : 36;
  const headY = isShorts ? 186 : 112;
  const headH = isShorts ? 168 : 138;
  const rowsTop = headY + headH + (isShorts ? 54 : 36);
  const availH = H - rowsTop - (isShorts ? 130 : 88);
  const step = Math.floor(availH / SAMPLE.metrics.length);
  const rowH = Math.min(isShorts ? 166 : 122, step - 14);
  const barMax = 415;

  const head = `
  <rect x="${cx - 190}" y="${badgeY}" width="380" height="40" rx="20" fill="${cardBg}" fill-opacity="0.88" stroke="#f5c451" stroke-opacity="0.52" stroke-width="1.4"/>
  ${rtlText(cx, badgeY + 26, SAMPLE.badge, { size: 16, weight: 800, color: "#fef3c7", anchor: "middle" })}

  <rect x="${pad}" y="${headY}" width="${W - pad * 2}" height="${headH}" rx="26" fill="${cardBg}" fill-opacity="0.9" stroke="${cardStroke}" stroke-width="1.8" filter="url(#sh_${id})"/>
  ${rtlText(cx + 265, headY + Math.round(headH * 0.48), pA.fa, { size: isShorts ? 48 : 40, weight: 900, color: "#fff8eb", anchor: "middle" })}
  ${ltrText(cx + 265, headY + Math.round(headH * 0.78), pA.en, { size: isShorts ? 18 : 15.5, weight: 700, color: "#94a3b8", anchor: "middle", ls: 2.8 })}
  ${rtlText(cx - 265, headY + Math.round(headH * 0.48), pB.fa, { size: isShorts ? 48 : 40, weight: 900, color: "#fff8eb", anchor: "middle" })}
  ${ltrText(cx - 265, headY + Math.round(headH * 0.78), pB.en, { size: isShorts ? 18 : 15.5, weight: 700, color: "#94a3b8", anchor: "middle", ls: 2.8 })}
  ${vsEmblem(cx, headY + headH / 2, isShorts ? 46 : 40, id)}`;

  const rows = SAMPLE.metrics.map((mt, i) => {
    const y = rowsTop + i * step;
    const winA = mt.a > mt.b, winB = mt.b > mt.a;
    const maxV = Math.max(mt.a, mt.b);
    const wA = Math.max(24, Math.round((mt.a / maxV) * barMax));
    const wB = Math.max(24, Math.round((mt.b / maxV) * barMax));
    const barY = y + rowH - (isShorts ? 38 : 30);
    return `
    <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="${rowH}" rx="18" fill="${cardBg}" fill-opacity="0.88" stroke="${cardStroke}" stroke-width="1.4" filter="url(#sh_${id})"/>
    ${winA ? `<rect x="${W - pad - 8}" y="${y + 10}" width="8" height="${rowH - 20}" rx="4" fill="${winBar}"/>` : ""}
    ${winB ? `<rect x="${pad}" y="${y + 10}" width="8" height="${rowH - 20}" rx="4" fill="${winBar}"/>` : ""}
    ${centeredIconLabel(cx, y + (isShorts ? 50 : 40), mt.icon, mt.label, 25, isShorts ? 24 : 21, "#f8fafc", 800)}
    ${winA ? checkDot(W - pad - 38, y + (isShorts ? 50 : 40), 15) : ""}
    ${ltrText(W - pad - (winA ? 66 : 32), y + (isShorts ? 62 : 52), fa(mt.aStr), { size: winA ? (isShorts ? 42 : 36) : (isShorts ? 34 : 30), weight: winA ? 900 : 700, color: winA ? winGreen : loseText, anchor: "end" })}
    ${winB ? checkDot(pad + 38, y + (isShorts ? 50 : 40), 15) : ""}
    ${ltrText(pad + (winB ? 66 : 32), y + (isShorts ? 62 : 52), fa(mt.bStr), { size: winB ? (isShorts ? 42 : 36) : (isShorts ? 34 : 30), weight: winB ? 900 : 700, color: winB ? winGreen : loseText, anchor: "start" })}
    <line x1="${cx}" y1="${barY - 6}" x2="${cx}" y2="${barY + 20}" stroke="#ffffff" stroke-width="1.8" stroke-opacity="0.4"/>
    <rect x="${cx + 6}" y="${barY}" width="${wA}" height="15" rx="7.5" fill="${winA ? winBar : loseBar}" opacity="${winA ? 1 : 0.72}"/>
    <rect x="${cx - 6 - wB}" y="${barY}" width="${wB}" height="15" rx="7.5" fill="${winB ? winBar : loseBar}" opacity="${winB ? 1 : 0.72}"/>`;
  }).join("");

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  ${battleDefs(id, W, H, pA, pB, false)}${head}${rows}${footer(W, H, pad, logo, SAMPLE.source)}</svg>`;
}

async function main() {
  const lightRaw = await sharp(path.join(ROOT, "wp-content/themes/sarzaminaryan-child/assets/img/logo-light-480.webp")).resize({ height: 48 }).png().toBuffer();
  const lm = await sharp(lightRaw).metadata();
  const logo = { w: lm.width, h: lm.height, b64: lightRaw.toString("base64") };

  const SIZES = [
    { key: "featured", w: 1200, h: 675 },
    { key: "instagram", w: 1080, h: 1350 },
    { key: "shorts", w: 1080, h: 1920 },
    { key: "serp_thumb", w: 600, h: 450 },
  ];

  const BUDGETS = { featured: 140 * 1024, instagram: 160 * 1024, shorts: 190 * 1024, serp_thumb: 55 * 1024 };
  const files = { poster: {}, stats: {} };
  for (const kind of ["poster", "stats"]) {
    for (const s of SIZES) {
      const svg = kind === "poster" ? renderPoster(logo, s.w, s.h, s.key) : renderStats(logo, s.w, s.h, s.key);
      const outPath = path.join(OUT_DIR, `VS-04-${kind}-${s.key}-${s.w}x${s.h}.webp`);
      await sharp(Buffer.from(svg), { density: 96 }).resize(s.w, s.h).webp({ quality: 84, effort: 5 }).toFile(outPath);
      const bytes = fs.statSync(outPath).size;
      files[kind][s.key] = { path: path.relative(ROOT, outPath), width: s.w, height: s.h, bytes, ok: bytes <= BUDGETS[s.key] };
      await sharp(outPath).png().toFile(path.join(PREVIEW_DIR, `VS-04-${kind}-${s.key}.png`));
      console.log(`VS-04 ${kind} ${s.key} (${s.w}x${s.h}): ${(bytes / 1024).toFixed(1)} KB ${bytes <= BUDGETS[s.key] ? "OK" : "OVER"}`);
    }
  }
  fs.writeFileSync(path.join(OUT_DIR, "manifest.json"), JSON.stringify({ id: "VS-04", style: "got_house_banners_sample", files }, null, 2));
}

main().catch((e) => { console.error(e); process.exit(1); });

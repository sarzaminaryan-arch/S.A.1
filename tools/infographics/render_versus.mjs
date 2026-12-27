#!/usr/bin/env node
/**
 * Sarzamin Aryan — Bold Minimal Head-to-Head Provincial Rivalry Renderer (VS Series)
 * Outputs 4 WebPs per matchup: featured (1200x675), instagram (1080x1350), shorts (1080x1920), serp_thumb (600x450)
 * Design: Ultra-clean minimal high-contrast scoreboard, bold Vazirmatn typography, crisp opposing tug-of-war bars,
 * unmistakable win/loss lines & checkmark badges, centered VS divider, and audience-verdict CTA.
 */
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const sharp = require("/tmp/sh/node_modules/sharp");

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const DATA = JSON.parse(fs.readFileSync(path.join(ROOT, "tools/infographics/versus-data.json"), "utf8"));
const OUT_DIR = path.join(ROOT, "deliverables/ranking-infographics/versus-batch-1");
const PREVIEW_DIR = "/tmp/sa-info-versus-batch-1-previews";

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
function hasArabic(s) {
  return /[\u0621-\u064A\u0671-\u06D3\u06EE-\u06EF\u06FA-\u06FF]/.test(String(s));
}
function hexRgb(h) {
  const c = h.replace("#", "");
  return [parseInt(c.slice(0, 2), 16), parseInt(c.slice(2, 4), 16), parseInt(c.slice(4, 6), 16)];
}
function lum(h) {
  const [r, g, b] = hexRgb(h).map((v) => {
    const s = v / 255;
    return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
function cr(a, b) {
  const la = lum(a), lb = lum(b);
  return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
}

// SVG 2 RTL anchor flip for librsvg 2.63
function rtlText(x, y, text, { size = 22, weight = 700, color = "#fff", anchor = "end", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  const sa = anchor === "end" ? "start" : anchor === "start" ? "end" : "middle";
  return `<text x="${x}" y="${y}" font-family="Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${sa}" direction="rtl" unicode-bidi="isolate">${esc(text)}</text>`;
}
function ltrNum(x, y, text, { size = 22, weight = 800, color = "#fff", anchor = "middle", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  return `<text x="${x}" y="${y}" font-family="Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${anchor}" direction="ltr" unicode-bidi="isolate">${esc(text)}</text>`;
}
function valText(x, y, raw, opts) {
  const t = fa(raw);
  return hasArabic(t) ? rtlText(x, y, t, opts) : ltrNum(x, y, t, opts);
}

const ICONS = {
  landmark: (c) => `<path d="M3 21h18M4 18h16M6 18v-7M10 18v-7M14 18v-7M18 18v-7M12 3 3 9h18L12 3Z" stroke="${c}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  star: (c) => `<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" stroke="${c}" stroke-width="2" fill="${c}" fill-opacity="0.22"/>`,
  road: (c) => `<path d="M6 21 9 3M18 21 15 3M12 5v2M12 11v2M12 17v2" stroke="${c}" stroke-width="2.2" stroke-linecap="round" fill="none"/>`,
  grad: (c) => `<path d="M22 10 12 5 2 10l10 5 10-5ZM6 12v5c3 3 9 3 12 0v-5" stroke="${c}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  heart: (c) => `<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z" stroke="${c}" stroke-width="2.1" fill="${c}" fill-opacity="0.22"/>`,
  book: (c) => `<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2Z" stroke="${c}" stroke-width="2.1" stroke-linejoin="round" fill="none"/>`,
  trophy: (c) => `<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18M4 22h16M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22M18 2H6v7a6 6 0 0 0 12 0V2Z" stroke="${c}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
};
function icon(name, x, y, size, color) {
  return `<g transform="translate(${x},${y}) scale(${(size / 24).toFixed(3)})">${(ICONS[name] || ICONS.star)(color)}</g>`;
}

function checkCircle(cx, cy, r, bg, fg) {
  return `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${bg}"/>
  <path d="M${cx - r * 0.42} ${cy + r * 0.02} L${cx - r * 0.12} ${cy + r * 0.34} L${cx + r * 0.44} ${cy - r * 0.3}" stroke="${fg}" stroke-width="${Math.max(2, r * 0.22).toFixed(1)}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
}
function loseDash(cx, cy, r, stroke, fg) {
  return `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${stroke}" stroke-width="1.6"/>
  <line x1="${cx - r * 0.38}" y1="${cy}" x2="${cx + r * 0.38}" y2="${cy}" stroke="${fg}" stroke-width="2" stroke-linecap="round"/>`;
}

function paletteOf(m) {
  if (m.theme === "light") {
    return {
      isDark: false,
      bg: "#f8fafc",
      bgSideA: m.prov_a.color,
      bgSideB: m.prov_b.color,
      panel: "#ffffff",
      rowBg: "#ffffff",
      rowStroke: "#cbd5e1",
      text: "#0f172a",
      muted: "#475569",
      loseBar: "#cbd5e1",
      loseText: "#64748b",
      centerBg: "#f1f5f9",
      divider: "#94a3b8",
      scoreFgA: "#ffffff",
      scoreFgB: "#ffffff",
    };
  }
  return {
    isDark: true,
    bg: "#090f1d",
    bgSideA: m.prov_a.color,
    bgSideB: m.prov_b.color,
    panel: "#111827",
    rowBg: "#121b2e",
    rowStroke: "#263554",
    text: "#f8fafc",
    muted: "#b8c7e0",
    loseBar: "#334155",
    loseText: "#8ca0bd",
    centerBg: "#0d1526",
    divider: "#3b4f75",
    scoreFgA: "#0b1120",
    scoreFgB: "#0b1120",
  };
}

function defsBlock(id, W, H, m, P) {
  const cA = m.prov_a.color, cB = m.prov_b.color;
  return `<defs>
    <linearGradient id="bgA_${id}" x1="1" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="${cA}" stop-opacity="${P.isDark ? 0.22 : 0.14}"/>
      <stop offset="100%" stop-color="${P.bg}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="bgB_${id}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="${cB}" stop-opacity="${P.isDark ? 0.22 : 0.14}"/>
      <stop offset="100%" stop-color="${P.bg}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="barA_${id}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="${cA}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="${cA}" stop-opacity="1"/>
    </linearGradient>
    <linearGradient id="barB_${id}" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0%" stop-color="${cB}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="${cB}" stop-opacity="1"/>
    </linearGradient>
    <filter id="sh_${id}" x="-5%" y="-10%" width="110%" height="130%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#000000" flood-opacity="${P.isDark ? 0.35 : 0.08}"/>
    </filter>
  </defs>
  <rect width="${W}" height="${H}" fill="${P.bg}"/>
  <rect x="${W / 2}" y="0" width="${W / 2}" height="${H}" fill="url(#bgA_${id})"/>
  <rect x="0" y="0" width="${W / 2}" height="${H}" fill="url(#bgB_${id})"/>
  <line x1="${W / 2}" y1="0" x2="${W / 2}" y2="${H}" stroke="${P.divider}" stroke-width="2" stroke-opacity="${P.isDark ? 0.35 : 0.4}" stroke-dasharray="6 8"/>`;
}

function vsBadge(cx, cy, r, P, cA, cB) {
  return `
  <circle cx="${cx}" cy="${cy}" r="${r + 5}" fill="${P.bg}" stroke="${cA}" stroke-width="3" stroke-dasharray="999" stroke-dashoffset="0" opacity="0.9"/>
  <path d="M${cx} ${cy - r - 5} A${r + 5} ${r + 5} 0 0 0 ${cx} ${cy + r + 5}" fill="none" stroke="${cB}" stroke-width="3.2"/>
  <circle cx="${cx}" cy="${cy}" r="${r}" fill="${P.isDark ? "#0f172a" : "#0f172a"}"/>
  <text x="${cx}" y="${cy + Math.round(r * 0.30)}" font-family="Vazirmatn, sans-serif" font-size="${Math.round(r * 0.78)}" font-weight="900" fill="#ffffff" text-anchor="middle" letter-spacing="1">VS</text>`;
}

function buildLogoFooter(W, H, pad, logo, m, P, compact = false) {
  const footY = H - (compact ? 18 : 22);
  const lh = compact ? 22 : 30;
  const lw = Math.round((logo.w / logo.h) * lh);
  return `
  <line x1="${pad}" y1="${H - (compact ? 44 : 52)}" x2="${W - pad}" y2="${H - (compact ? 44 : 52)}" stroke="${P.divider}" stroke-width="1" stroke-opacity="0.45"/>
  <image x="${pad}" y="${footY - lh + 5}" width="${lw}" height="${lh}" href="data:image/png;base64,${logo.b64}"/>
  <text x="${pad + lw + 10}" y="${footY}" font-family="Vazirmatn, sans-serif" font-size="${compact ? 11 : 13}" font-weight="700" fill="${P.muted}" text-anchor="start">sarzaminaryan.ir</text>
  ${compact ? rtlText(W - pad, footY, "سرزمین آریان", { size: 12, weight: 700, color: P.muted, anchor: "end" }) : rtlText(W - pad, footY, fa(m.source), { size: 11.5, weight: 500, color: P.muted, anchor: "end" })}`;
}

function centeredIconLabel(cx, cy, iconName, label, iconSize, fontSize, color, weight = 800) {
  // Approximate rendered Vazirmatn bold width for Persian text so icon+label sits dead-center on cx
  const estW = [...label].reduce((acc, ch) => {
    if (ch === " ") return acc + fontSize * 0.28;
    if ("‌".includes(ch)) return acc;
    if ("()۰۱۲۳۴۵۶۷۸۹٪".includes(ch)) return acc + fontSize * 0.50;
    if ("آادذرزژو".includes(ch)) return acc + fontSize * 0.40;
    return acc + fontSize * 0.52;
  }, 0);
  const gap = 8;
  const totalW = iconSize + gap + estW;
  const rightEdge = cx + totalW / 2;
  const iconX = rightEdge - iconSize;
  const textRightX = iconX - gap;
  return `${icon(iconName, iconX, cy - iconSize / 2, iconSize, color)}${rtlText(textRightX, cy + Math.round(fontSize * 0.34), label, { size: fontSize, weight, color, anchor: "end" })}`;
}

/* ============ FEATURED 1200×675 ============ */
function renderFeatured(m, logo) {
  const W = 1200, H = 675, pad = 42, cx = W / 2, id = `${m.id}_f`;
  const P = paletteOf(m), cA = m.prov_a.color, cB = m.prov_b.color;

  // Scoreboard top bar (y=22..136)
  const header = `
  <rect x="${pad}" y="22" width="${W - pad * 2}" height="114" rx="22" fill="${P.panel}" stroke="${P.rowStroke}" stroke-width="1.6" filter="url(#sh_${id})"/>
  <path d="M${cx + 1} 22 H${W - pad - 22} A22 22 0 0 1 ${W - pad} 44 V114 A22 22 0 0 1 ${W - pad - 22} 136 H${cx + 1} Z" fill="${cA}" fill-opacity="${P.isDark ? 0.14 : 0.09}"/>
  <path d="M${pad + 22} 22 H${cx - 1} V136 H${pad + 22} A22 22 0 0 1 ${pad} 114 V44 A22 22 0 0 1 ${pad + 22} 22 Z" fill="${cB}" fill-opacity="${P.isDark ? 0.14 : 0.09}"/>
  <rect x="${W - pad - 9}" y="38" width="6" height="82" rx="3" fill="${cA}" opacity="0.96"/>
  <rect x="${pad + 3}" y="38" width="6" height="82" rx="3" fill="${cB}" opacity="0.96"/>

  <!-- Province A (Right) -->
  ${rtlText(W - pad - 34, 68, `استان ${m.prov_a.name}`, { size: m.prov_a.name.length > 9 ? 28 : 34, weight: 900, color: P.text, anchor: "end" })}
  ${rtlText(W - pad - 34, 102, "مقایسه رسمی در ۷ شاخص کلیدی", { size: 14, weight: 600, color: cA, anchor: "end" })}
  <rect x="${cx + 58}" y="40" width="84" height="78" rx="18" fill="${cA}"/>
  ${ltrNum(cx + 100, 96, fa(m.prov_a.score), { size: 48, weight: 900, color: P.scoreFgA, anchor: "middle" })}

  <!-- Province B (Left) -->
  ${rtlText(pad + 34, 68, `استان ${m.prov_b.name}`, { size: m.prov_b.name.length > 9 ? 28 : 34, weight: 900, color: P.text, anchor: "start" })}
  ${rtlText(pad + 34, 102, "مقایسه رسمی در ۷ شاخص کلیدی", { size: 14, weight: 600, color: cB, anchor: "start" })}
  <rect x="${cx - 142}" y="40" width="84" height="78" rx="18" fill="${cB}"/>
  ${ltrNum(cx - 100, 96, fa(m.prov_b.score), { size: 48, weight: 900, color: P.scoreFgB, anchor: "middle" })}

  ${vsBadge(cx, 79, 29, P, cA, cB)}`;

  // 7 crisp tug-of-war rows (y=152..558 -> step 57, height 49)
  const centerW = 240, barMax = 258, rowH = 49, step = 57, startY = 154;
  let rows = "";
  m.metrics.forEach((mt, i) => {
    const y = startY + i * step;
    const midY = y + rowH / 2;
    const maxV = Math.max(mt.a_val, mt.b_val, 0.001);
    const wA = Math.max(22, Math.round((mt.a_val / maxV) * barMax));
    const wB = Math.max(22, Math.round((mt.b_val / maxV) * barMax));
    const winA = mt.winner === "a", winB = mt.winner === "b";

    const barAX = cx + centerW / 2 + 4;
    const barBX = cx - centerW / 2 - 4 - wB;

    rows += `
    <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="${rowH}" rx="12" fill="${P.rowBg}" stroke="${P.rowStroke}" stroke-width="1.3" filter="url(#sh_${id})"/>
    <!-- Highlight winning half line -->
    ${winA ? `<rect x="${W - pad - 7}" y="${y + 5}" width="7" height="${rowH - 10}" rx="3.5" fill="${cA}"/>` : ""}
    ${winB ? `<rect x="${pad}" y="${y + 5}" width="7" height="${rowH - 10}" rx="3.5" fill="${cB}"/>` : ""}
    ${winA ? `<rect x="${cx + centerW / 2}" y="${y + 1}" width="${W - pad - (cx + centerW / 2)}" height="${rowH - 2}" rx="11" fill="${cA}" fill-opacity="${P.isDark ? 0.08 : 0.07}"/>` : ""}
    ${winB ? `<rect x="${pad}" y="${y + 1}" width="${cx - centerW / 2 - pad}" height="${rowH - 2}" rx="11" fill="${cB}" fill-opacity="${P.isDark ? 0.08 : 0.07}"/>` : ""}

    <!-- Center label pill -->
    <rect x="${cx - centerW / 2}" y="${y + 4}" width="${centerW}" height="${rowH - 8}" rx="9" fill="${P.centerBg}" stroke="${P.rowStroke}" stroke-width="1"/>
    ${centeredIconLabel(cx, midY, mt.icon, mt.label, 21, 15.5, P.text, 800)}

    <!-- Bar A (extends right from center) -->
    <rect x="${barAX}" y="${midY - 9}" width="${wA}" height="18" rx="9" fill="${winA ? `url(#barA_${id})` : P.loseBar}" opacity="${winA ? 1 : 0.72}"/>
    <!-- Bar B (extends left from center) -->
    <rect x="${barBX}" y="${midY - 9}" width="${wB}" height="18" rx="9" fill="${winB ? `url(#barB_${id})` : P.loseBar}" opacity="${winB ? 1 : 0.72}"/>

    <!-- Value A + Win/Lose marker (far right) -->
    ${valText(W - pad - 60, midY + 6, mt.a_display, { size: winA ? 20 : 17, weight: winA ? 900 : 600, color: winA ? (P.isDark ? cA : "#b45309") : P.loseText, anchor: "end" })}
    ${winA ? checkCircle(W - pad - 34, midY, 13, cA, P.scoreFgA) : loseDash(W - pad - 34, midY, 11, P.loseBar, P.loseText)}

    <!-- Value B + Win/Lose marker (far left) -->
    ${valText(pad + 60, midY + 6, mt.b_display, { size: winB ? 20 : 17, weight: winB ? 900 : 600, color: winB ? (P.isDark ? cB : "#0f766e") : P.loseText, anchor: "start" })}
    ${winB ? checkCircle(pad + 34, midY, 13, cB, P.scoreFgB) : loseDash(pad + 34, midY, 11, P.loseBar, P.loseText)}`;
  });

  // Bottom CTA bar
  const ctaY = 564;
  const cta = `
  <rect x="${pad + 140}" y="${ctaY}" width="${W - pad * 2 - 280}" height="42" rx="21" fill="${P.isDark ? "#0f172a" : "#0f172a"}"/>
  <rect x="${pad + 140}" y="${ctaY}" width="${W - pad * 2 - 280}" height="42" rx="21" fill="none" stroke="${cA}" stroke-width="2" stroke-opacity="0.7"/>
  ${rtlText(cx, ctaY + 27, m.cta, { size: 17.5, weight: 800, color: "#fbbf24", anchor: "middle" })}`;

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  ${defsBlock(id, W, H, m, P)}${header}${rows}${cta}${buildLogoFooter(W, H, pad, logo, m, P)}</svg>`;
}

/* ============ VERTICAL (INSTAGRAM 1080×1350 & SHORTS 1080×1920) ============ */
function renderVertical(m, logo, W, H) {
  const isShorts = H > 1600;
  const pad = 46, cx = W / 2, id = `${m.id}_${isShorts ? "sh" : "ig"}`;
  const P = paletteOf(m), cA = m.prov_a.color, cB = m.prov_b.color;

  const badgeY = isShorts ? 66 : 36;
  const titleY = isShorts ? 168 : 118;
  const subY = isShorts ? 214 : 158;
  const scoreY = isShorts ? 256 : 186;
  const scoreH = isShorts ? 190 : 156;
  const rowsTop = scoreY + scoreH + (isShorts ? 46 : 32);
  const availH = H - rowsTop - (isShorts ? 225 : 172);
  const step = Math.floor(availH / m.metrics.length);
  const rowH = Math.min(isShorts ? 132 : 98, step - 12);

  const badgeW = 410;
  const head = `
  <rect x="${cx - badgeW / 2}" y="${badgeY}" width="${badgeW}" height="40" rx="20" fill="${P.panel}" stroke="${P.rowStroke}" stroke-width="1.5"/>
  ${rtlText(cx, badgeY + 26, fa(m.badge), { size: 15.5, weight: 800, color: P.text, anchor: "middle" })}
  ${rtlText(cx, titleY, m.title, { size: isShorts ? 42 : 36, weight: 900, color: P.text, anchor: "middle" })}
  ${rtlText(cx, subY, m.subtitle, { size: isShorts ? 21 : 18.5, weight: 500, color: P.muted, anchor: "middle" })}

  <rect x="${pad}" y="${scoreY}" width="${W - pad * 2}" height="${scoreH}" rx="28" fill="${P.panel}" stroke="${P.rowStroke}" stroke-width="2" filter="url(#sh_${id})"/>
  <path d="M${cx + 1} ${scoreY} H${W - pad - 28} A28 28 0 0 1 ${W - pad} ${scoreY + 28} V${scoreY + scoreH - 28} A28 28 0 0 1 ${W - pad - 28} ${scoreY + scoreH} H${cx + 1} Z" fill="${cA}" fill-opacity="${P.isDark ? 0.14 : 0.09}"/>
  <path d="M${pad + 28} ${scoreY} H${cx - 1} V${scoreY + scoreH} H${pad + 28} A28 28 0 0 1 ${pad} ${scoreY + scoreH - 28} V${scoreY + 28} A28 28 0 0 1 ${pad + 28} ${scoreY} Z" fill="${cB}" fill-opacity="${P.isDark ? 0.14 : 0.09}"/>

  ${rtlText(cx + 250, scoreY + Math.round(scoreH * 0.38), `استان ${m.prov_a.name}`, { size: m.prov_a.name.length > 9 ? 26 : 33, weight: 900, color: P.text, anchor: "middle" })}
  <rect x="${cx + 195}" y="${scoreY + Math.round(scoreH * 0.50)}" width="110" height="62" rx="16" fill="${cA}"/>
  ${ltrNum(cx + 250, scoreY + Math.round(scoreH * 0.50) + 46, fa(m.prov_a.score), { size: 42, weight: 900, color: P.scoreFgA, anchor: "middle" })}

  ${rtlText(cx - 250, scoreY + Math.round(scoreH * 0.38), `استان ${m.prov_b.name}`, { size: m.prov_b.name.length > 9 ? 26 : 33, weight: 900, color: P.text, anchor: "middle" })}
  <rect x="${cx - 305}" y="${scoreY + Math.round(scoreH * 0.50)}" width="110" height="62" rx="16" fill="${cB}"/>
  ${ltrNum(cx - 250, scoreY + Math.round(scoreH * 0.50) + 46, fa(m.prov_b.score), { size: 42, weight: 900, color: P.scoreFgB, anchor: "middle" })}

  ${vsBadge(cx, scoreY + scoreH / 2, isShorts ? 42 : 36, P, cA, cB)}`;

  let rows = "";
  const barMax = 408;
  m.metrics.forEach((mt, i) => {
    const y = rowsTop + i * step;
    const maxV = Math.max(mt.a_val, mt.b_val, 0.001);
    const wA = Math.max(28, Math.round((mt.a_val / maxV) * barMax));
    const wB = Math.max(28, Math.round((mt.b_val / maxV) * barMax));
    const winA = mt.winner === "a", winB = mt.winner === "b";
    const barY = y + rowH - (isShorts ? 32 : 26);

    rows += `
    <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="${rowH}" rx="18" fill="${P.rowBg}" stroke="${P.rowStroke}" stroke-width="1.5" filter="url(#sh_${id})"/>
    ${winA ? `<rect x="${W - pad - 8}" y="${y + 8}" width="8" height="${rowH - 16}" rx="4" fill="${cA}"/>` : ""}
    ${winB ? `<rect x="${pad}" y="${y + 8}" width="8" height="${rowH - 16}" rx="4" fill="${cB}"/>` : ""}

    <!-- Top line of row: Value B | Icon + Label | Value A -->
    ${centeredIconLabel(cx, y + (isShorts ? 39 : 30), mt.icon, mt.label, 25, isShorts ? 24 : 21, P.text, 800)}

    ${winA ? checkCircle(W - pad - 38, y + (isShorts ? 40 : 31), 15, cA, P.scoreFgA) : loseDash(W - pad - 38, y + (isShorts ? 40 : 31), 13, P.loseBar, P.loseText)}
    ${valText(W - pad - 66, y + (isShorts ? 49 : 39), mt.a_display, { size: isShorts ? 29 : 25, weight: winA ? 900 : 600, color: winA ? (P.isDark ? cA : "#b45309") : P.loseText, anchor: "end" })}

    ${winB ? checkCircle(pad + 38, y + (isShorts ? 40 : 31), 15, cB, P.scoreFgB) : loseDash(pad + 38, y + (isShorts ? 40 : 31), 13, P.loseBar, P.loseText)}
    ${valText(pad + 66, y + (isShorts ? 49 : 39), mt.b_display, { size: isShorts ? 29 : 25, weight: winB ? 900 : 600, color: winB ? (P.isDark ? cB : "#0f766e") : P.loseText, anchor: "start" })}

    <!-- Bottom tug-of-war bars -->
    <line x1="${cx}" y1="${barY - 6}" x2="${cx}" y2="${barY + 20}" stroke="${P.divider}" stroke-width="2"/>
    <rect x="${cx + 6}" y="${barY}" width="${wA}" height="14" rx="7" fill="${winA ? `url(#barA_${id})` : P.loseBar}" opacity="${winA ? 1 : 0.7}"/>
    <rect x="${cx - 6 - wB}" y="${barY}" width="${wB}" height="14" rx="7" fill="${winB ? `url(#barB_${id})` : P.loseBar}" opacity="${winB ? 1 : 0.7}"/>`;
  });

  const ctaY = H - (isShorts ? 168 : 132);
  const cta = `
  <rect x="${pad}" y="${ctaY}" width="${W - pad * 2}" height="${isShorts ? 68 : 56}" rx="34" fill="#0f172a" stroke="${cA}" stroke-width="2.2"/>
  ${rtlText(cx, ctaY + (isShorts ? 42 : 36), m.cta, { size: isShorts ? 25 : 22, weight: 900, color: "#fbbf24", anchor: "middle" })}
  ${m.note ? rtlText(cx, ctaY - 14, fa(m.note), { size: isShorts ? 16.5 : 14.5, weight: 500, color: P.muted, anchor: "middle" }) : ""}`;

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  ${defsBlock(id, W, H, m, P)}${head}${rows}${cta}${buildLogoFooter(W, H, pad, logo, m, P)}</svg>`;
}

/* ============ SERP THUMB 600×450 ============ */
function renderThumb(m, logo) {
  const W = 600, H = 450, pad = 22, cx = W / 2, id = `${m.id}_tb`;
  const P = paletteOf(m), cA = m.prov_a.color, cB = m.prov_b.color;
  const top4 = m.metrics.slice(0, 4);

  const head = `
  <rect x="${pad}" y="18" width="${W - pad * 2}" height="90" rx="18" fill="${P.panel}" stroke="${P.rowStroke}" stroke-width="1.5"/>
  ${rtlText(W - pad - 18, 56, m.prov_a.name, { size: m.prov_a.name.length > 9 ? 19 : 23, weight: 900, color: P.text, anchor: "end" })}
  ${ltrNum(cx + 58, 76, fa(m.prov_a.score), { size: 38, weight: 900, color: cA, anchor: "middle" })}
  ${rtlText(pad + 18, 56, m.prov_b.name, { size: m.prov_b.name.length > 9 ? 19 : 23, weight: 900, color: P.text, anchor: "start" })}
  ${ltrNum(cx - 58, 76, fa(m.prov_b.score), { size: 38, weight: 900, color: cB, anchor: "middle" })}
  ${vsBadge(cx, 63, 21, P, cA, cB)}`;

  const rows = top4.map((mt, i) => {
    const y = 128 + i * 58, midY = y + 23;
    const winA = mt.winner === "a", winB = mt.winner === "b";
    return `
    <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="46" rx="10" fill="${P.rowBg}" stroke="${P.rowStroke}" stroke-width="1.2"/>
    ${winA ? `<rect x="${W - pad - 6}" y="${y + 5}" width="6" height="36" rx="3" fill="${cA}"/>` : ""}
    ${winB ? `<rect x="${pad}" y="${y + 5}" width="6" height="36" rx="3" fill="${cB}"/>` : ""}
    ${rtlText(cx, midY + 6, mt.label, { size: 14, weight: 800, color: P.text, anchor: "middle" })}
    ${valText(W - pad - 38, midY + 6, mt.a_display, { size: 16, weight: winA ? 900 : 500, color: winA ? (P.isDark ? cA : "#b45309") : P.loseText, anchor: "end" })}
    ${valText(pad + 38, midY + 6, mt.b_display, { size: 16, weight: winB ? 900 : 500, color: winB ? (P.isDark ? cB : "#0f766e") : P.loseText, anchor: "start" })}
    ${winA ? checkCircle(W - pad - 21, midY, 9, cA, P.scoreFgA) : ""}
    ${winB ? checkCircle(pad + 21, midY, 9, cB, P.scoreFgB) : ""}`;
  }).join("");

  const cta = `
  <rect x="${pad + 80}" y="366" width="${W - pad * 2 - 160}" height="32" rx="16" fill="#0f172a"/>
  ${rtlText(cx, 387, "برنده اصلی را شما انتخاب کنید!", { size: 13.5, weight: 800, color: "#fbbf24", anchor: "middle" })}`;

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  ${defsBlock(id, W, H, m, P)}${head}${rows}${cta}${buildLogoFooter(W, H, pad, logo, m, P, true)}</svg>`;
}

async function main() {
  const lightRaw = await sharp(path.join(ROOT, "wp-content/themes/sarzaminaryan-child/assets/img/logo-light-480.webp")).resize({ height: 48 }).png().toBuffer();
  const darkRaw = await sharp(path.join(ROOT, "wp-content/themes/sarzaminaryan-child/assets/img/logo-dark-600.webp")).resize({ height: 48 }).png().toBuffer();
  const lm = await sharp(lightRaw).metadata();
  const dm = await sharp(darkRaw).metadata();
  const logos = {
    light: { w: lm.width, h: lm.height, b64: lightRaw.toString("base64") },
    dark: { w: dm.width, h: dm.height, b64: darkRaw.toString("base64") },
  };

  const manifest = [];
  for (const m of DATA.matchups) {
    const P = paletteOf(m);
    const logo = P.isDark ? logos.light : logos.dark;
    const c1 = cr(P.text, P.rowBg);
    const c2 = cr(P.muted, P.bg);
    const sub = path.join(OUT_DIR, m.id);
    fs.mkdirSync(sub, { recursive: true });

    const jobs = [
      { key: "featured", w: 1200, h: 675, svg: renderFeatured(m, logo) },
      { key: "instagram", w: 1080, h: 1350, svg: renderVertical(m, logo, 1080, 1350) },
      { key: "shorts", w: 1080, h: 1920, svg: renderVertical(m, logo, 1080, 1920) },
      { key: "serp_thumb", w: 600, h: 450, svg: renderThumb(m, logo) },
    ];
    const files = {};
    for (const j of jobs) {
      const outPath = path.join(sub, `${m.id}-${j.key}-${j.w}x${j.h}.webp`);
      await sharp(Buffer.from(j.svg), { density: 96 }).resize(j.w, j.h).webp({ quality: 86, effort: 5 }).toFile(outPath);
      files[j.key] = { path: path.relative(ROOT, outPath), width: j.w, height: j.h, bytes: fs.statSync(outPath).size };
      if (j.key === "featured" || j.key === "instagram" || j.key === "shorts" || j.key === "serp_thumb") {
        await sharp(outPath).png().toFile(path.join(PREVIEW_DIR, `${m.id}-${j.key}.png`));
      }
    }
    manifest.push({
      id: m.id, layout: "versus_duel", theme: m.theme, font: "Vazirmatn", style: "versus_minimal_bold",
      data_file: m.data_file, contrast_text_card: Number(c1.toFixed(2)), contrast_muted_bg: Number(c2.toFixed(2)),
      logo_variant: P.isDark ? "light" : "dark", files,
    });
    console.log(`Rendered ${m.id} (${m.prov_a.name} ${m.prov_a.score} — ${m.prov_b.score} ${m.prov_b.name}, WCAG=${c1.toFixed(2)}/${c2.toFixed(2)})`);
  }
  fs.writeFileSync(path.join(OUT_DIR, "manifest.json"), JSON.stringify({ schema: "sa-infographic-manifest/2", batch: "versus-batch-1", style: "versus_minimal_bold", count: manifest.length, items: manifest }, null, 2));
  console.log(`\nDone: ${manifest.length * 4} WebPs written to ${OUT_DIR}`);
}

main().catch((e) => { console.error(e); process.exit(1); });

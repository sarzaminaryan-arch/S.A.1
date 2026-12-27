#!/usr/bin/env node
/**
 * Sarzamin Aryan — Animated Provincial Duel Reel Renderer (GoT v3 -> MP4)
 * Produces a 15-second (360f @ 24fps) H.264 MP4 optimized for Instagram Reels / Shorts:
 *   Scene 1 (0.0s - 6.6s):
 *     - Dark atmospheric war-room with rising ember sparks
 *     - Two waving, fluttering GoT battle-torn house banners (phase-lagged cloth wave + sweeping light folds)
 *     - RTL/LTR typewriter clip-wipe reveals (keeps 100% connected Persian HarfBuzz shaping!) with glowing cursor
 *     - Crossed steel swords clash inward + radial spark flash igniting hexagonal VS emblem
 *   Transition (6.0s - 6.8s):
 *     - Smooth zoom/fade cross-transition into the 7-indicator battle stats board
 *   Scene 2 (6.5s - 15.0s):
 *     - Sequential reveal of all 7 metrics (~0.68s cadence):
 *       RTL label wipe -> growing center bars -> smooth counting Persian bold numerals ->
 *       emerald (#34d399) row victory highlight + spring-overshoot checkmark pop-in
 *     - Clean hold (12.2s - 15.0s) with living embers & breathing VS glow (NO score tally, NO crown, NO CTA)
 *
 * Usage:
 *   node tools/infographics/render_versus_v3_anim.mjs \
 *     --data=tools/infographics/versus-v3-batch11-data.json \
 *     --id=VS-33 \
 *     --format=shorts \
 *     --out=deliverables/ranking-infographics/versus-anim-pilot/VS-33-reel-1080x1920.mp4 \
 *     --tmp=/tmp/sa-anim-vs33
 */
import fs from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const sharp = require("/tmp/sh/node_modules/sharp");

const args = Object.fromEntries(process.argv.slice(2).map((a) => {
  const m = a.match(/^--([^=]+)=(.*)$/);
  return m ? [m[1], m[2]] : [a.replace(/^--/, ""), true];
}));

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const DATA_PATH = path.resolve(ROOT, args.data || "tools/infographics/versus-v3-batch11-data.json");
const DUEL_ID = args.id || "VS-33";
const FORMAT = args.format || "shorts"; // shorts (1080x1920) | instagram (1080x1350) | featured (1200x675)
const OUT_MP4 = path.resolve(ROOT, args.out || `deliverables/ranking-infographics/versus-anim-pilot/${DUEL_ID}-reel-1080x1920.mp4`);
const TMP_DIR = args.tmp || `/tmp/sa-anim-${DUEL_ID.toLowerCase()}`;
const FPS = Number(args.fps || 24);
const DURATION = Number(args.duration || 15.0);
const TOTAL_FRAMES = Math.round(FPS * DURATION);
const FFMPEG_BIN = args.ffmpeg || "/tmp/pyff/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2";

// Scale factor for preview speed (1 = full 1080x1920, 0.5 = fast check)
const RENDER_SCALE = Number(args.scale || 1);

const FMT = {
  shorts:    { w: 1080, h: 1920 },
  instagram: { w: 1080, h: 1350 },
  featured:  { w: 1200, h: 675 },
}[FORMAT];
if (!FMT) throw new Error(`Unknown format: ${FORMAT}`);
const W = FMT.w;
const H = FMT.h;
const RW = Math.round(W * RENDER_SCALE);
const RH = Math.round(H * RENDER_SCALE);

fs.mkdirSync(path.dirname(OUT_MP4), { recursive: true });
fs.mkdirSync(TMP_DIR, { recursive: true });
process.env.FONTCONFIG_FILE = "/tmp/sa-fonts/fonts.conf";

// Extract helper functions + all 31 province sigils cleanly from render_versus_v3.mjs
const v3Src = fs.readFileSync(path.join(ROOT, "tools/infographics/render_versus_v3.mjs"), "utf-8");
const sigStart = v3Src.indexOf("function sigilCrest(");
const sigEnd = v3Src.indexOf("function gotBannerShapes(");
if (sigStart === -1 || sigEnd === -1) throw new Error("Failed to extract sigilCrest from render_versus_v3.mjs");
const sigSlice = v3Src.slice(sigStart, sigEnd);
const sigBody = sigSlice.slice(0, sigSlice.lastIndexOf("}") + 1);
const sigilCrest = new Function("return (" + sigBody + ")")();

// ---- Helpers ----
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
function clamp(x, a = 0, b = 1) { return Math.max(a, Math.min(b, x)); }
function prog(t, t0, t1) { return clamp((t - t0) / Math.max(0.0001, t1 - t0)); }
function easeOutCubic(x) { return 1 - Math.pow(1 - x, 3); }
function easeOutBack(x) {
  const c1 = 1.70158, c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
}
function easeInOutQuad(x) { return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; }

function rtlText(x, y, text, { size = 22, weight = 700, color = "#fff", anchor = "end", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity.toFixed(3)}"` : "";
  const sa = anchor === "end" ? "start" : anchor === "start" ? "end" : "middle";
  return `<text x="${x}" y="${y}" font-family="Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${sa}" direction="rtl" unicode-bidi="isolate">${esc(text)}</text>`;
}
function ltrText(x, y, text, { size = 22, weight = 800, color = "#fff", anchor = "middle", opacity = 1, ls = 0, family = "Vazirmatn, sans-serif" } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity.toFixed(3)}"` : "";
  const lsp = ls ? ` letter-spacing="${ls}"` : "";
  return `<text x="${x}" y="${y}" font-family="${family}" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${anchor}" direction="ltr" unicode-bidi="isolate"${lsp}>${esc(text)}</text>`;
}
function warEnText(x, y, text, { size = 24, color = "#fff", strokeColor = null, ls = 2.6, opacity = 1 } = {}) {
  const clean = String(text).replace(/\s+/g, " ").trim();
  const stk = strokeColor ? ` stroke="${strokeColor}" stroke-width="${Math.max(0.6, size * 0.032).toFixed(2)}" paint-order="stroke"` : "";
  const op = opacity < 1 ? ` fill-opacity="${opacity.toFixed(3)}"` : "";
  return `<text x="${x}" y="${y}" font-family="Cinzel, DejaVu Serif, serif" font-size="${size}" font-weight="900" fill="${color}"${op}${stk} text-anchor="middle" direction="ltr" unicode-bidi="isolate" letter-spacing="${ls}">${esc(clean)}</text>`;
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
function checkDot(cx, cy, r, scale = 1) {
  if (scale <= 0.01) return "";
  return `<g transform="translate(${cx},${cy}) scale(${scale.toFixed(3)})">
    <circle cx="0" cy="0" r="${r}" fill="#10b981"/>
    <path d="M${-r * 0.42} ${r * 0.04} L${-r * 0.12} ${r * 0.34} L${r * 0.44} ${-r * 0.28}" stroke="#052e16" stroke-width="${Math.max(2, r * 0.24).toFixed(1)}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
  </g>`;
}

// Typewriter clip-wipe preserving 100% cursive Persian shaping!
function typeWipe(id, dir, x0, x1, y0, y1, p, cursorColor = "#fef08a") {
  // p in [0..1]
  const w = x1 - x0;
  const visW = Math.max(0, w * p);
  const rx = dir === "rtl" ? (x1 - visW) : x0;
  const curX = dir === "rtl" ? rx : (x0 + visW);
  const showCursor = p > 0.02 && p < 0.99;
  return {
    clipDef: `<clipPath id="${id}"><rect x="${rx.toFixed(1)}" y="${y0.toFixed(1)}" width="${visW.toFixed(1)}" height="${(y1 - y0).toFixed(1)}"/></clipPath>`,
    cursor: showCursor ? `<rect x="${(curX - 2).toFixed(1)}" y="${(y0 + (y1 - y0) * 0.14).toFixed(1)}" width="4" height="${((y1 - y0) * 0.72).toFixed(1)}" rx="2" fill="${cursorColor}" fill-opacity="0.95"/>` : "",
  };
}

// Format animated numeric value preserving exact decimal places / thousands separators
function fmtCount(mt, p) {
  const targetStr = String(mt.aStr).includes(".") || String(mt.bStr).includes(".");
  const sampleStr = String(mt.key === "hdi" ? "0.000" : targetStr ? "0.0" : "0");
  const cur = mt.val * p;
  if (mt.key === "hdi") return fa(cur.toFixed(3));
  if (mt.key === "education" || mt.key === "health") return fa(cur.toFixed(1));
  const rounded = Math.round(cur);
  return fa(rounded.toLocaleString("en-US"));
}

// ---- Cloth-wave battle banner geometry ----
function wavingBannerPaths(xL, yTop, bw, bh, t, phase, amp) {
  // Horizontal wave displacement anchored at yTop (v=0) and rippling downward!
  const dx = (v) => amp * Math.pow(Math.max(0, v) / 100, 1.32) * Math.sin(t * 2.5 - v * 0.068 + phase);
  const dy = (v, u) => (amp * 0.18) * (v / 100) * Math.cos(t * 2.5 - v * 0.062 + phase + u * 0.025);
  const pt = (u, v) => `${(xL + (u / 100) * bw + dx(v)).toFixed(1)} ${(yTop + (v / 100) * bh + dy(v, u)).toFixed(1)}`;

  // Sample straight-ish side edges with smooth cloth curve (10 steps down each side)
  const rightSide = [];
  for (let v = 0; v <= 88; v += 8.8) rightSide.push(`L${pt(100, v)}`);
  const leftSide = [];
  for (let v = 88; v >= 0; v -= 8.8) leftSide.push(`L${pt(0, v)}`);

  const bottomPts = [
    [95, 91], [92, 87], [86, 93], [81, 89], [74, 95], [68, 92], [60, 97], [54, 95],
    [50, 100],
    [46, 95], [40, 97], [32, 92], [26, 95], [19, 89], [14, 93], [8, 87], [5, 91], [0, 88],
  ].map(([u, v]) => `L${pt(u, v)}`).join(" ");
  const outer = `M${pt(0, 0)} H${(xL + bw).toFixed(1)} ${rightSide.join(" ")} ${bottomPts} ${leftSide.join(" ")} Z`;

  // Inner colored cloth with organic flame bottom tongues rippling with wind!
  const inRight = [];
  for (let v = 6.2; v <= 58; v += 10.36) inRight.push(`L${pt(93.5, v)}`);
  const inLeft = [];
  for (let v = 58; v >= 6.2; v -= 10.36) inLeft.push(`L${pt(6.5, v)}`);

  const inner = `M${pt(6.5, 6.2)} L${pt(93.5, 6.2)} ${inRight.join(" ")} ` +
    `C${pt(91, 61)} ${pt(86, 61)} ${pt(88.5, 65)} ` +
    `C${pt(90, 67.5)} ${pt(84, 67.5)} ${pt(84.5, 71)} ` +
    `C${pt(85, 74)} ${pt(78, 73)} ${pt(77.5, 77)} ` +
    `C${pt(77, 80.5)} ${pt(70, 77.5)} ${pt(68.5, 82)} ` +
    `C${pt(67, 86)} ${pt(60, 82)} ${pt(58.5, 87)} ` +
    `C${pt(57, 90)} ${pt(53, 89)} ${pt(50, 93)} ` +
    `C${pt(47, 89)} ${pt(43, 90)} ${pt(41.5, 86.5)} ` +
    `C${pt(40, 82)} ${pt(33, 85.5)} ${pt(31.5, 81.5)} ` +
    `C${pt(30, 77.5)} ${pt(23, 80)} ${pt(22, 76.5)} ` +
    `C${pt(21, 73)} ${pt(15, 74)} ${pt(15.5, 70.5)} ` +
    `C${pt(16, 67)} ${pt(10, 67.5)} ${pt(11.5, 64.5)} ` +
    `C${pt(14, 61)} ${pt(9, 61)} ${pt(6.5, 58)} ${inLeft.join(" ")} Z`;

  const flecks = `M${pt(34, 80)} Q${pt(36, 75.5)} ${pt(39, 77.5)} Q${pt(36.5, 79.5)} ${pt(34, 80)} Z ` +
                 `M${pt(66, 79)} Q${pt(64, 74.5)} ${pt(61, 77)} Q${pt(63.5, 79)} ${pt(66, 79)} Z`;
  const trimPath = `M${pt(9.5, 57)} L${pt(9.5, 32)} L${pt(9.5, 9)} L${pt(90.5, 9)} L${pt(90.5, 32)} L${pt(90.5, 57)}`;

  return { outer, inner, flecks, trimPath, dxSigil: dx(24), dxText: dx(48), dxEn: dx(55) };
}

// Rising ambient embers (deterministic)
const EMBERS = Array.from({ length: 54 }, (_, i) => ({
  baseX: ((i * 211 + 59) % (W - 40)) + 20,
  baseY: ((i * 173 + 37) % H),
  speed: 38 + (i % 7) * 14,
  swayAmp: 8 + (i % 5) * 6,
  swayFreq: 0.9 + (i % 4) * 0.45,
  r: (i % 6 === 0) ? 3.2 : (i % 3 === 0) ? 2.1 : 1.3,
  side: ((i * 211 + 59) % (W - 40)) + 20 >= W / 2 ? "A" : "B",
  op: 0.25 + (i % 5) * 0.14,
}));

function embersSvg(t, m, count = 54, alphaMult = 1) {
  let s = "";
  for (let i = 0; i < count; i++) {
    const e = EMBERS[i];
    const py = ((e.baseY - t * e.speed) % H + H) % H;
    const px = e.baseX + Math.sin(t * e.swayFreq + i) * e.swayAmp;
    const edgeFade = Math.min(py / 120, (H - py) / 140, 1);
    const col = e.side === "A" ? m.glowA : m.glowB;
    s += `<circle cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="${e.r}" fill="${col}" fill-opacity="${(e.op * edgeFade * alphaMult).toFixed(2)}"/>`;
  }
  return s;
}

function vsEmblemSvg(cx, cy, r, id, scale = 1, glowOp = 1) {
  if (scale <= 0.01) return "";
  const outer = [
    [0, -r * 1.18], [r * 0.96, -r * 0.62], [r * 0.96, r * 0.62],
    [0, r * 1.18], [-r * 0.96, r * 0.62], [-r * 0.96, -r * 0.62],
  ].map((p) => p.join(",")).join(" ");
  const inner = [
    [0, -r * 0.96], [r * 0.78, -r * 0.48], [r * 0.78, r * 0.48],
    [0, r * 0.96], [-r * 0.78, r * 0.48], [-r * 0.78, -r * 0.48],
  ].map((p) => p.join(",")).join(" ");
  return `<g transform="translate(${cx},${cy}) scale(${scale.toFixed(3)})" opacity="${clamp(glowOp).toFixed(3)}">
    <polygon points="${outer}" fill="#090c14" stroke="url(#vsMetal_${id})" stroke-width="4.2" filter="url(#vsGlow_${id})"/>
    <polygon points="${inner}" fill="#121826" stroke="#f5c451" stroke-width="1.2" stroke-opacity="0.55"/>
    <text x="0" y="${Math.round(r * 0.30)}" font-family="Cinzel, DejaVu Serif, serif" font-size="${Math.round(r * 0.84)}" font-weight="900" fill="url(#vsMetal_${id})" text-anchor="middle" letter-spacing="1.5">VS</text>
  </g>`;
}

function footerSvg(pad, logo, rightText, op = 1) {
  const footY = H - 22;
  const lh = 28;
  const lw = Math.round((logo.w / logo.h) * lh);
  return `<g opacity="${op.toFixed(3)}">
    <line x1="${pad}" y1="${H - 52}" x2="${W - pad}" y2="${H - 52}" stroke="#ffffff" stroke-width="1" stroke-opacity="0.16"/>
    <image x="${pad}" y="${footY - lh + 5}" width="${lw}" height="${lh}" href="data:image/png;base64,${logo.b64}"/>
    <text x="${pad + lw + 10}" y="${footY}" font-family="Vazirmatn, sans-serif" font-size="13" font-weight="700" fill="#cbd5e1" text-anchor="start">sarzaminaryan.ir</text>
    ${rtlText(W - pad, footY, fa(rightText), { size: 12, weight: 500, color: "#cbd5e1", anchor: "end" })}
  </g>`;
}

function commonDefs(id, m, t, isPoster) {
  const pA = m.provA, pB = m.provB;
  // Animated specular light wave rippling horizontally across the waving cloth!
  const sA = 0.5 + 0.5 * Math.sin(t * 2.5 + 0.2);
  const sB = 0.5 + 0.5 * Math.sin(t * 2.5 + 2.1);
  const f1A = (0.12 + 0.24 * sA).toFixed(3);
  const f2A = (0.42 + 0.18 * Math.sin(t * 2.5 + 1.4)).toFixed(3);
  const f3A = (0.72 + 0.16 * sA).toFixed(3);
  const f1B = (0.14 + 0.22 * sB).toFixed(3);
  const f2B = (0.44 + 0.18 * Math.sin(t * 2.5 + 3.2)).toFixed(3);
  const f3B = (0.74 + 0.16 * sB).toFixed(3);

  return `<defs>
    <radialGradient id="gA_${id}" cx="82%" cy="38%" r="62%">
      <stop offset="0%" stop-color="${m.glowA}" stop-opacity="${(isPoster ? 0.36 + 0.08 * Math.sin(t * 1.8) : 0.22).toFixed(3)}"/>
      <stop offset="58%" stop-color="${pA.b2}" stop-opacity="${isPoster ? 0.22 : 0.10}"/>
      <stop offset="100%" stop-color="#05070d" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="gB_${id}" cx="18%" cy="38%" r="62%">
      <stop offset="0%" stop-color="${m.glowB}" stop-opacity="${(isPoster ? 0.34 + 0.08 * Math.cos(t * 1.6) : 0.20).toFixed(3)}"/>
      <stop offset="58%" stop-color="${pB.b2}" stop-opacity="${isPoster ? 0.20 : 0.09}"/>
      <stop offset="100%" stop-color="#05070d" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="bGrad_A_${id}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="${pA.b1}"/>
      <stop offset="100%" stop-color="${pA.b2}"/>
    </linearGradient>
    <linearGradient id="bGrad_B_${id}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="${pB.b1}"/>
      <stop offset="100%" stop-color="${pB.b2}"/>
    </linearGradient>
    <linearGradient id="fold_A_${id}" x1="0" y1="0" x2="1" y2="0.18">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.34"/>
      <stop offset="${f1A}" stop-color="#ffffff" stop-opacity="0.22"/>
      <stop offset="${f2A}" stop-color="#000000" stop-opacity="0.16"/>
      <stop offset="${f3A}" stop-color="#ffffff" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.36"/>
    </linearGradient>
    <linearGradient id="fold_B_${id}" x1="0" y1="0" x2="1" y2="0.18">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.34"/>
      <stop offset="${f1B}" stop-color="#ffffff" stop-opacity="0.22"/>
      <stop offset="${f2B}" stop-color="#000000" stop-opacity="0.16"/>
      <stop offset="${f3B}" stop-color="#ffffff" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.36"/>
    </linearGradient>
    <pattern id="weave_${id}" width="8" height="8" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="8" y2="0" stroke="#000000" stroke-width="0.9" stroke-opacity="0.13"/>
      <line x1="0" y1="0" x2="0" y2="8" stroke="#ffffff" stroke-width="0.7" stroke-opacity="0.04"/>
    </pattern>
    <pattern id="chain_${id}" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M20 0 L40 20 L20 40 L0 20 Z" fill="none" stroke="#ffffff" stroke-width="0.6" stroke-opacity="0.05"/>
    </pattern>
    <linearGradient id="vsMetal_${id}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="${m.glowB}"/>
      <stop offset="50%" stop-color="#fff8eb"/>
      <stop offset="100%" stop-color="${m.glowA}"/>
    </linearGradient>
    <filter id="vsGlow_${id}" x="-45%" y="-45%" width="190%" height="190%">
      <feGaussianBlur stdDeviation="8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="banSh_${id}" x="-18%" y="-10%" width="136%" height="130%">
      <feDropShadow dx="0" dy="14" stdDeviation="12" flood-color="#000000" flood-opacity="0.74"/>
    </filter>
    <filter id="txtSh_${id}" x="-12%" y="-12%" width="124%" height="124%">
      <feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000000" flood-opacity="0.82"/>
    </filter>
    <radialGradient id="vig_${id}" cx="50%" cy="50%" r="74%">
      <stop offset="52%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="100%" stop-color="#020308" stop-opacity="0.74"/>
    </radialGradient>
  </defs>`;
}

function renderBannerAnim(cx, topY, bw, bh, p, sideId, id, t, phase, dropP, textP, enP, sigilP) {
  const xL = cx - bw / 2;
  const amp = FORMAT === "featured" ? 13 : 20;
  const dropY = -120 * (1 - easeOutCubic(dropP));
  const shapes = wavingBannerPaths(xL, topY, bw, bh, t, phase, amp);
  const clipBan = `cban_${sideId}_${id}`;

  const fSc = FORMAT === "shorts" ? 1.15 : FORMAT === "instagram" ? 1.08 : 1.04;
  const faSize = Math.round((p.fa.length > 14 ? 30 : p.fa.length > 8 ? 42 : 52) * fSc);
  const enLines = String(p.en).split("\n");
  const maxEnLen = Math.max(...enLines.map((s) => s.length));
  const enSize = Math.round((enLines.length > 1 ? (maxEnLen > 10 ? 19 : 22) : maxEnLen > 9 ? 23 : maxEnLen > 7 ? 26 : 29) * fSc);
  const sigilY = topY + Math.round(bh * 0.24);
  const faY = topY + Math.round(bh * 0.49);
  const divY = faY + Math.round(16 * fSc);
  const enY = divY + Math.round((enLines.length > 1 ? 26 : 33) * fSc);

  const barH = Math.max(10, Math.round(bh * 0.036));
  const grommetR = Math.max(3.5, Math.round(bw * 0.015));

  // Estimate actual rendered text widths so the glowing typewriter cursor hugs the final letter tightly!
  const estFaW = Math.min(bw * 0.86, Math.max(bw * 0.28, [...p.fa].reduce((a, c) => a + (c === " " ? faSize * 0.30 : c === "‌" ? 0 : "آادذرزژو".includes(c) ? faSize * 0.43 : faSize * 0.56), 0) + 28));
  const longestEn = enLines.reduce((a, b) => (a.length >= b.length ? a : b), "");
  const estEnW = Math.min(bw * 0.88, Math.max(bw * 0.32, longestEn.length * (enSize * 0.82 + 1.8 * fSc) + 24));

  // Typewriter clip wipes (Persian RTL + English LTR!) hugging the real word bounds
  const wFa = typeWipe(`wf_${sideId}_${id}`, "rtl", cx - estFaW / 2, cx + estFaW / 2, faY - faSize * 1.15, faY + faSize * 0.42, easeOutCubic(textP), p.accent);
  const wEn = typeWipe(`we_${sideId}_${id}`, "ltr", cx - estEnW / 2, cx + estEnW / 2, enY - enSize * 1.1, enY + enLines.length * enSize * 1.15, easeOutCubic(enP), p.ink);

  const enBlock = enLines.map((ln, idx) =>
    warEnText(cx, enY + idx * Math.round(enSize * 1.15), ln, { size: enSize, color: p.ink, strokeColor: p.textShadow ? "#000000" : null, ls: Math.max(1.0, +(1.8 * fSc).toFixed(1)) })
  ).join("");

  const divScale = easeOutCubic(prog(textP, 0.35, 1.0));
  const divHalf = bw * 0.28 * divScale;

  return `
  <defs>
    <clipPath id="${clipBan}"><path d="${shapes.inner}"/></clipPath>
    ${wFa.clipDef}
    ${wEn.clipDef}
  </defs>
  <g transform="translate(0,${dropY.toFixed(1)})" opacity="${easeOutCubic(dropP).toFixed(3)}" filter="url(#banSh_${id})">
    <path d="${shapes.outer}" fill="#05070a" stroke="${p.accent}" stroke-width="1.6" stroke-opacity="0.45" stroke-linejoin="round"/>
    <g clip-path="url(#${clipBan})">
      <rect x="${xL - 30}" y="${topY}" width="${bw + 60}" height="${bh + 10}" fill="url(#bGrad_${sideId}_${id})"/>
      <rect x="${xL - 30}" y="${topY}" width="${bw + 60}" height="${bh + 10}" fill="url(#fold_${sideId}_${id})" opacity="0.68"/>
      <rect x="${xL - 30}" y="${topY}" width="${bw + 60}" height="${bh + 10}" fill="url(#weave_${id})" opacity="0.55"/>
      <path d="${shapes.trimPath}" fill="none" stroke="${p.accent}" stroke-width="1.6" stroke-opacity="0.50"/>
    </g>
    <path d="${shapes.flecks}" fill="#05070a"/>
    <rect x="${xL - 6}" y="${topY - Math.round(barH * 0.28)}" width="${bw + 12}" height="${barH}" rx="4" fill="#090b10" stroke="#334155" stroke-width="1.2"/>
    <circle cx="${xL + Math.round(bw * 0.07)}" cy="${topY + Math.round(barH * 0.22)}" r="${grommetR}" fill="#0a0d14" stroke="#cbd5e1" stroke-width="1.8"/>
    <circle cx="${xL + Math.round(bw * 0.93)}" cy="${topY + Math.round(barH * 0.22)}" r="${grommetR}" fill="#0a0d14" stroke="#cbd5e1" stroke-width="1.8"/>
    <circle cx="${cx}" cy="${topY + Math.round(barH * 0.22)}" r="${Math.max(2.5, grommetR * 0.7)}" fill="${p.accent}" opacity="0.9"/>

    <!-- Heraldic crest rides the cloth wave gently -->
    <g transform="translate(${shapes.dxSigil.toFixed(1)},0) scale(1)" opacity="${easeOutCubic(sigilP).toFixed(3)}">
      ${sigilCrest(p.sigil, cx, sigilY, Math.round(bw * 0.42), p.accent, p.b1)}
    </g>

    <!-- Province name Persian RTL typewriter + English Cinzel Black LTR typewriter -->
    <g transform="translate(${shapes.dxText.toFixed(1)},0)" ${p.textShadow ? `filter="url(#txtSh_${id})"` : ""}>
      <g clip-path="url(#wf_${sideId}_${id})">
        ${rtlText(cx, faY, p.fa, { size: faSize, weight: 900, color: p.ink, anchor: "middle" })}
      </g>
      ${wFa.cursor}
      ${divScale > 0.02 ? `<line x1="${(cx - divHalf).toFixed(1)}" y1="${divY}" x2="${(cx + divHalf).toFixed(1)}" y2="${divY}" stroke="${p.accent}" stroke-width="2.6" opacity="0.94"/>
      <polygon points="${cx},${divY - 6} ${cx + 6},${divY} ${cx},${divY + 6} ${cx - 6},${divY}" fill="${p.accent}"/>` : ""}
    </g>
    <g transform="translate(${shapes.dxEn.toFixed(1)},0)" ${p.textShadow ? `filter="url(#txtSh_${id})"` : ""}>
      <g clip-path="url(#we_${sideId}_${id})">
        ${enBlock}
      </g>
      ${wEn.cursor}
    </g>
  </g>`;
}

function renderBladesAnim(cx, cy, len, clashP) {
  const e = easeOutCubic(clashP);
  const spread = (1 - e) * 260;
  const op = clamp(clashP * 1.4) * 0.78;
  return `
  <g opacity="${op.toFixed(3)}" stroke="#e2e8f0" stroke-linecap="round" stroke-linejoin="round">
    <g transform="translate(${(cx + spread).toFixed(1)},${(cy - spread * 0.4).toFixed(1)}) rotate(${(-42 - (1 - e) * 26).toFixed(1)})">
      <path d="M-5.5 ${-len * 0.25} L0 ${-len} L5.5 ${-len * 0.25} L4.5 ${len * 0.42} L-4.5 ${len * 0.42} Z" fill="#94a3b8" stroke="#f8fafc" stroke-width="1.2"/>
      <line x1="0" y1="${-len * 0.85}" x2="0" y2="${len * 0.35}" stroke="#0f172a" stroke-width="1.5" opacity="0.55"/>
      <rect x="-19" y="${len * 0.42}" width="38" height="6.5" rx="2" fill="#f5c451" stroke="#78350f" stroke-width="1"/>
      <rect x="-4.5" y="${len * 0.48}" width="9" height="24" rx="2" fill="#1e293b" stroke="#cbd5e1" stroke-width="1"/>
      <circle cx="0" cy="${len * 0.48 + 27}" r="6.5" fill="#f5c451" stroke="#78350f" stroke-width="1"/>
    </g>
    <g transform="translate(${(cx - spread).toFixed(1)},${(cy - spread * 0.4).toFixed(1)}) rotate(${(42 + (1 - e) * 26).toFixed(1)})">
      <path d="M-5.5 ${-len * 0.25} L0 ${-len} L5.5 ${-len * 0.25} L4.5 ${len * 0.42} L-4.5 ${len * 0.42} Z" fill="#94a3b8" stroke="#f8fafc" stroke-width="1.2"/>
      <line x1="0" y1="${-len * 0.85}" x2="0" y2="${len * 0.35}" stroke="#0f172a" stroke-width="1.5" opacity="0.55"/>
      <rect x="-19" y="${len * 0.42}" width="38" height="6.5" rx="2" fill="#f5c451" stroke="#78350f" stroke-width="1"/>
      <rect x="-4.5" y="${len * 0.48}" width="9" height="24" rx="2" fill="#1e293b" stroke="#cbd5e1" stroke-width="1"/>
      <circle cx="0" cy="${len * 0.48 + 27}" r="6.5" fill="#f5c451" stroke="#78350f" stroke-width="1"/>
    </g>
  </g>`;
}

// ---- Scene 1: Waving GoT Banners + Typewriter ----
function scenePoster(m, logo, t, id) {
  const cx = W / 2;
  const isShorts = FORMAT === "shorts";
  const isLand = W > H;
  const pad = 46;

  // Timeline (seconds)
  const badgeP = prog(t, 0.2, 1.0);
  const banAP = prog(t, 0.45, 1.45);
  const banBP = prog(t, 0.65, 1.65);
  const sigilP = prog(t, 1.25, 2.15);
  const faAP = prog(t, 1.55, 2.45);
  const faBP = prog(t, 1.85, 2.75);
  const enAP = prog(t, 2.25, 3.05);
  const enBP = prog(t, 2.55, 3.35);
  const bladeP = prog(t, 2.95, 3.55);
  const vsRaw = prog(t, 3.35, 3.95);
  const vsPulse = t > 3.95 ? 1 + 0.045 * Math.sin((t - 3.95) * 4.2) : easeOutBack(vsRaw);
  const flashP = t >= 3.35 && t <= 4.05 ? (1 - prog(t, 3.35, 4.05)) : 0;

  const badgeW = isShorts ? 420 : 360;
  const badgeH = 44;
  const badgeY = isShorts ? 92 : isLand ? 28 : 48;
  const wBadge = typeWipe(`wb_${id}`, "rtl", cx - badgeW / 2 + 16, cx + badgeW / 2 - 16, badgeY, badgeY + badgeH, easeOutCubic(badgeP), "#f5c451");

  const pill = `<defs>${wBadge.clipDef}</defs>
    <g opacity="${Math.min(1, badgeP * 2.5).toFixed(3)}">
      <rect x="${cx - badgeW / 2}" y="${badgeY}" width="${badgeW}" height="${badgeH}" rx="${badgeH / 2}" fill="#0a0e18" fill-opacity="0.90" stroke="#f5c451" stroke-opacity="0.60" stroke-width="1.6"/>
      <g clip-path="url(#wb_${id})">
        ${rtlText(cx, badgeY + 30, m.badge, { size: isShorts ? 20 : 16, weight: 800, color: "#fef3c7", anchor: "middle" })}
      </g>
      ${wBadge.cursor}
    </g>`;

  const bw = isLand ? 338 : isShorts ? 364 : 356;
  const bh = isLand ? 505 : isShorts ? 1020 : 790;
  const topY = isLand ? 90 : isShorts ? 340 : 196;
  const offX = isLand ? 344 : isShorts ? 278 : 272;
  const bladeLen = isLand ? 225 : isShorts ? 330 : 270;
  const vsCy = isLand ? H / 2 + 6 : topY + bh * 0.47;

  // Dramatic sword-clash flash
  const flash = flashP > 0.01
    ? `<circle cx="${cx}" cy="${vsCy}" r="${(40 + (1 - flashP) * 280).toFixed(1)}" fill="#fef08a" fill-opacity="${(flashP * 0.36).toFixed(3)}"/>`
    : "";

  return `
  ${pill}
  ${renderBladesAnim(cx, isLand ? H / 2 + 12 : topY + bh * 0.44, bladeLen, bladeP)}
  ${renderBannerAnim(cx + offX, topY, bw, bh, m.provA, "A", id, t, 0.2, banAP, faAP, enAP, sigilP)}
  ${renderBannerAnim(cx - offX, topY, bw, bh, m.provB, "B", id, t, 1.9, banBP, faBP, enBP, sigilP)}
  ${flash}
  ${vsEmblemSvg(cx, vsCy, isShorts ? 60 : 54, id, vsRaw > 0.01 ? vsPulse : 0, vsRaw * 2.5)}
  ${footerSvg(pad, logo, "مقایسه رسمی در ۷ شاخص", easeOutCubic(prog(t, 0.5, 1.3)))}`;
}

// ---- Scene 2: Animated 7-Stat Reveal & Counting Persian Numbers ----
function sceneStats(m, logo, t, id) {
  const cx = W / 2;
  const pad = 44;
  const isShorts = FORMAT === "shorts";
  const isLand = W > H;
  const pA = m.provA, pB = m.provB;
  const st = t - 6.3; // local Scene 2 clock!

  const winGreen = "#34d399";
  const winBar = "#10b981";
  const loseBar = "#334155";
  const loseText = "#cbd5e1";
  const cardBg = "#0c111d";
  const cardStroke = "#334155";

  const headP = easeOutCubic(prog(st, 0.05, 0.65));
  const headSlide = -40 * (1 - headP);

  if (isLand) {
    // Minimal clean landscape stats fallback
    const head = `<g transform="translate(0,${headSlide.toFixed(1)})" opacity="${headP.toFixed(3)}">
      <rect x="${pad}" y="22" width="${W - pad * 2}" height="96" rx="20" fill="${cardBg}" fill-opacity="0.92" stroke="${cardStroke}" stroke-width="1.6"/>
      ${rtlText(cx + 300, 64, pA.fa, { size: 34, weight: 900, color: "#fff8eb", anchor: "middle" })}
      ${warEnText(cx + 300, 96, pA.en, { size: 15.5, color: "#cbd5e1", ls: 2.4 })}
      ${rtlText(cx - 300, 64, pB.fa, { size: 34, weight: 900, color: "#fff8eb", anchor: "middle" })}
      ${warEnText(cx - 300, 96, pB.en, { size: 15.5, color: "#cbd5e1", ls: 2.4 })}
      ${vsEmblemSvg(cx, 70, 32, id, 1, 1)}
    </g>`;
    return head + footerSvg(pad, logo, m.source, headP);
  }

  const badgeY = isShorts ? 72 : 36;
  const headY = isShorts ? 186 : 112;
  const headH = isShorts ? 168 : 138;
  const rowsTop = headY + headH + (isShorts ? 54 : 36);
  const availH = H - rowsTop - (isShorts ? 130 : 88);
  const step = Math.floor(availH / m.metrics.length);
  const rowH = Math.min(isShorts ? 166 : 122, step - 14);
  const barMax = 415;

  const headFaA = [...pA.fa].length >= 17 ? (isShorts ? 38 : 32) : [...pA.fa].length >= 15 ? (isShorts ? 42 : 36) : (isShorts ? 48 : 40);
  const headFaB = [...pB.fa].length >= 17 ? (isShorts ? 38 : 32) : [...pB.fa].length >= 15 ? (isShorts ? 42 : 36) : (isShorts ? 48 : 40);
  const headEnA = pA.en.length >= 18 ? (isShorts ? 16.5 : 15) : (isShorts ? 20 : 17.5);
  const headEnB = pB.en.length >= 18 ? (isShorts ? 16.5 : 15) : (isShorts ? 20 : 17.5);

  const head = `<g transform="translate(0,${headSlide.toFixed(1)})" opacity="${headP.toFixed(3)}">
    <rect x="${cx - 190}" y="${badgeY}" width="380" height="40" rx="20" fill="${cardBg}" fill-opacity="0.88" stroke="#f5c451" stroke-opacity="0.52" stroke-width="1.4"/>
    ${rtlText(cx, badgeY + 26, m.badge, { size: 16, weight: 800, color: "#fef3c7", anchor: "middle" })}
    <rect x="${pad}" y="${headY}" width="${W - pad * 2}" height="${headH}" rx="26" fill="${cardBg}" fill-opacity="0.92" stroke="${cardStroke}" stroke-width="1.8"/>
    ${rtlText(cx + 265, headY + Math.round(headH * 0.46), pA.fa, { size: headFaA, weight: 900, color: "#fff8eb", anchor: "middle" })}
    ${warEnText(cx + 265, headY + Math.round(headH * 0.80), pA.en, { size: headEnA, color: "#cbd5e1", ls: pA.en.length >= 18 ? 1.8 : 2.6 })}
    ${rtlText(cx - 265, headY + Math.round(headH * 0.46), pB.fa, { size: headFaB, weight: 900, color: "#fff8eb", anchor: "middle" })}
    ${warEnText(cx - 265, headY + Math.round(headH * 0.80), pB.en, { size: headEnB, color: "#cbd5e1", ls: pB.en.length >= 18 ? 1.8 : 2.6 })}
    ${vsEmblemSvg(cx, headY + headH / 2, isShorts ? 46 : 40, id, 1 + 0.03 * Math.sin(t * 3.5), 1)}
  </g>`;

  let defs = "";
  let rows = "";
  m.metrics.forEach((mt, i) => {
    const t0 = 0.55 + i * 0.72; // 7 rows finish filling at ~5.5s local (= 11.8s total!)
    const rowIn = easeOutCubic(prog(st, t0, t0 + 0.35));
    if (rowIn <= 0.01) return;

    const labelP = easeOutCubic(prog(st, t0 + 0.08, t0 + 0.42));
    const fillP = easeOutCubic(prog(st, t0 + 0.22, t0 + 0.76));
    const winP = prog(st, t0 + 0.70, t0 + 0.98);
    const checkSc = winP > 0.01 ? easeOutBack(winP) : 0;

    const y = rowsTop + i * step + (1 - rowIn) * 26;
    const winA = mt.a > mt.b, winB = mt.b > mt.a, tie = mt.a === mt.b;
    const maxV = Math.max(mt.a, mt.b) || 1;
    const wA = Math.round(Math.max(24, Math.round((mt.a / maxV) * barMax)) * fillP);
    const wB = Math.round(Math.max(24, Math.round((mt.b / maxV) * barMax)) * fillP);
    const barY = y + rowH - (isShorts ? 38 : 30);

  // Estimate label width so the center stat cursor stays tight on the Persian title
    const estLblW = Math.min(500, Math.max(180, [...mt.label].reduce((a, c) => a + (c === " " ? 7 : c === "‌" ? 0 : 14), 0) + 46));
    const wLbl = typeWipe(`wl_${i}_${id}`, "rtl", cx - estLblW / 2, cx + estLblW / 2, y + 18, y + (isShorts ? 84 : 68), labelP, "#f5c451");
    defs += wLbl.clipDef;

    const aNumStr = fillP >= 0.99 ? fa(mt.aStr) : fmtCount({ key: mt.key, aStr: mt.aStr, bStr: mt.bStr, val: mt.a }, fillP);
    const bNumStr = fillP >= 0.99 ? fa(mt.bStr) : fmtCount({ key: mt.key, aStr: mt.aStr, bStr: mt.bStr, val: mt.b }, fillP);

    const aColor = winA && winP > 0.05 ? winGreen : tie ? "#e2e8f0" : loseText;
    const bColor = winB && winP > 0.05 ? winGreen : tie ? "#e2e8f0" : loseText;
    const aBarCol = winA && winP > 0.05 ? winBar : tie ? "#64748b" : loseBar;
    const bBarCol = winB && winP > 0.05 ? winBar : tie ? "#64748b" : loseBar;
    const aSize = winA && winP > 0.05 ? (isShorts ? 42 : 36) : (isShorts ? 34 : 30);
    const bSize = winB && winP > 0.05 ? (isShorts ? 42 : 36) : (isShorts ? 34 : 30);

    rows += `<g opacity="${rowIn.toFixed(3)}">
      <rect x="${pad}" y="${y.toFixed(1)}" width="${W - pad * 2}" height="${rowH}" rx="18" fill="${cardBg}" fill-opacity="0.90" stroke="${(winA || winB) && winP > 0.2 ? "#10b981" : cardStroke}" stroke-opacity="${(winA || winB) && winP > 0.2 ? (0.45 + 0.15 * winP).toFixed(2) : "1"}" stroke-width="1.4"/>
      ${winA && winP > 0.02 ? `<rect x="${W - pad - 8}" y="${(y + 10).toFixed(1)}" width="8" height="${rowH - 20}" rx="4" fill="${winBar}" opacity="${winP.toFixed(3)}"/>` : ""}
      ${winB && winP > 0.02 ? `<rect x="${pad}" y="${(y + 10).toFixed(1)}" width="8" height="${rowH - 20}" rx="4" fill="${winBar}" opacity="${winP.toFixed(3)}"/>` : ""}
      <g clip-path="url(#wl_${i}_${id})">
        ${centeredIconLabel(cx, y + (isShorts ? 50 : 40), mt.icon, mt.label, 25, isShorts ? 24 : 21, "#f8fafc", 800)}
      </g>
      ${wLbl.cursor}
      ${winA ? checkDot(W - pad - 38, y + (isShorts ? 50 : 40), 15, checkSc) : ""}
      ${ltrText(W - pad - (winA && winP > 0.05 ? 66 : 32), y + (isShorts ? 62 : 52), fillP > 0.02 ? aNumStr : "", { size: aSize, weight: winA && winP > 0.05 ? 900 : 700, color: aColor, anchor: "end" })}
      ${winB ? checkDot(pad + 38, y + (isShorts ? 50 : 40), 15, checkSc) : ""}
      ${ltrText(pad + (winB && winP > 0.05 ? 66 : 32), y + (isShorts ? 62 : 52), fillP > 0.02 ? bNumStr : "", { size: bSize, weight: winB && winP > 0.05 ? 900 : 700, color: bColor, anchor: "start" })}
      ${tie && fillP > 0.8 ? `<rect x="${cx - 34}" y="${(barY - 26).toFixed(1)}" width="68" height="20" rx="10" fill="#1e293b" stroke="#64748b" stroke-width="1"/>${rtlText(cx, barY - 12, "تساوی", { size: 11.5, weight: 700, color: "#cbd5e1", anchor: "middle" })}` : ""}
      <line x1="${cx}" y1="${(barY - 6).toFixed(1)}" x2="${cx}" y2="${(barY + 20).toFixed(1)}" stroke="#ffffff" stroke-width="1.8" stroke-opacity="0.4"/>
      ${wA > 2 ? `<rect x="${cx + 6}" y="${barY.toFixed(1)}" width="${wA}" height="15" rx="7.5" fill="${aBarCol}" opacity="${winA && winP > 0.05 ? 1 : 0.74}"/>` : ""}
      ${wB > 2 ? `<rect x="${cx - 6 - wB}" y="${barY.toFixed(1)}" width="${wB}" height="15" rx="7.5" fill="${bBarCol}" opacity="${winB && winP > 0.05 ? 1 : 0.74}"/>` : ""}
    </g>`;
  });

  return `<defs>${defs}</defs>${head}${rows}${footerSvg(pad, logo, m.source, headP)}`;
}

function buildFrameSvg(m, logo, frameIdx) {
  const t = frameIdx / FPS;
  const id = `f${frameIdx}`;
  const isPosterPhase = t < 6.85;
  const isStatsPhase = t >= 6.15;

  // Smooth crossfade / subtle zoom transition between 6.15s and 6.85s
  const tr = easeInOutQuad(prog(t, 6.15, 6.85));
  const pOp = isStatsPhase ? 1 - tr : 1;
  const sOp = isPosterPhase ? tr : 1;
  const pScale = 1 + tr * 0.06;

  let body = "";
  if (pOp > 0.005) {
    body += `<g transform="translate(${W / 2},${H / 2}) scale(${pScale.toFixed(4)}) translate(${-W / 2},${-H / 2})" opacity="${pOp.toFixed(3)}">${scenePoster(m, logo, t, id)}</g>`;
  }
  if (sOp > 0.005) {
    body += `<g opacity="${sOp.toFixed(3)}">${sceneStats(m, logo, t, id)}</g>`;
  }

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
    ${commonDefs(id, m, t, pOp > 0.5)}
    <rect width="${W}" height="${H}" fill="#07090f"/>
    <rect width="${W}" height="${H}" fill="url(#gA_${id})"/>
    <rect width="${W}" height="${H}" fill="url(#gB_${id})"/>
    <rect width="${W}" height="${H}" fill="url(#chain_${id})"/>
    <rect width="${W}" height="${H}" fill="url(#vig_${id})"/>
    ${embersSvg(t, m, 48, pOp > 0.5 ? 1.0 : 0.45)}
    ${body}
  </svg>`;
}

async function main() {
  const data = JSON.parse(fs.readFileSync(DATA_PATH, "utf-8"));
  const m = data.matchups.find((x) => x.id === DUEL_ID);
  if (!m) throw new Error(`Duel ${DUEL_ID} not found in ${DATA_PATH}`);

  const lightRaw = await sharp(path.join(ROOT, "wp-content/themes/sarzaminaryan-child/assets/img/logo-light-480.webp"))
    .resize({ height: 48 }).png().toBuffer();
  const lm = await sharp(lightRaw).metadata();
  const logo = { w: lm.width, h: lm.height, b64: lightRaw.toString("base64") };

  console.log(`Rendering ${m.id} (${m.provA.fa} vs ${m.provB.fa}) -> ${RW}x${RH} @ ${FPS}fps, ${DURATION}s (${TOTAL_FRAMES} frames)...`);
  const tStart = Date.now();

  // Start FFmpeg reading raw RGBA frames from stdin!
  const ff = spawn(FFMPEG_BIN, [
    "-y",
    "-f", "rawvideo",
    "-vcodec", "rawvideo",
    "-pix_fmt", "rgba",
    "-s", `${RW}x${RH}`,
    "-r", String(FPS),
    "-i", "-",
    "-c:v", "libx264",
    "-preset", "medium",
    "-crf", "20",
    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
    OUT_MP4,
  ], { stdio: ["pipe", "ignore", "pipe"] });

  let ffErr = "";
  ff.stderr.on("data", (d) => { ffErr += d.toString(); });

  const KEYFRAMES = new Set([
    Math.round(FPS * 2.2),  // mid banner typewriter
    Math.round(FPS * 4.2),  // waving banners + VS blades lit
    Math.round(FPS * 9.0),  // mid stats counting
    Math.round(FPS * 13.5), // final completed stats
  ]);

  const BATCH = 6;
  for (let i = 0; i < TOTAL_FRAMES; i += BATCH) {
    const end = Math.min(TOTAL_FRAMES, i + BATCH);
    const idxs = [];
    for (let j = i; j < end; j++) idxs.push(j);
    const bufs = await Promise.all(idxs.map(async (idx) => {
      const svg = buildFrameSvg(m, logo, idx);
      const raw = await sharp(Buffer.from(svg), { density: 96 })
        .resize(RW, RH)
        .ensureAlpha()
        .raw()
        .toBuffer();
      if (KEYFRAMES.has(idx)) {
        await sharp(raw, { raw: { width: RW, height: RH, channels: 4 } })
          .png()
          .toFile(path.join(TMP_DIR, `kf-${String(idx).padStart(4, "0")}.png`));
      }
      return raw;
    }));
    for (const buf of bufs) {
      if (!ff.stdin.write(buf)) {
        await new Promise((res) => ff.stdin.once("drain", res));
      }
    }
    if (end % 60 === 0 || end === TOTAL_FRAMES) {
      console.log(`  frames ${end}/${TOTAL_FRAMES} (${((Date.now() - tStart) / 1000).toFixed(1)}s)`);
    }
  }
  ff.stdin.end();
  const code = await new Promise((res) => ff.on("close", res));
  if (code !== 0) {
    console.error(ffErr.slice(-2000));
    throw new Error(`ffmpeg exited with code ${code}`);
  }
  const sz = fs.statSync(OUT_MP4).size;
  console.log(`DONE: ${OUT_MP4} -> ${(sz / 1024 / 1024).toFixed(2)} MB in ${((Date.now() - tStart) / 1000).toFixed(1)}s`);
}

main().catch((e) => { console.error(e); process.exit(1); });

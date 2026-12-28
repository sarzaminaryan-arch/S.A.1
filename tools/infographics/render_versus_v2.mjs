#!/usr/bin/env node
/**
 * Sarzamin Aryan — Rich Textured Dual-Color Provincial Rivalry Renderer (v2)
 * Per duel: 2 DISTINCT images × 4 standard WebP sizes = 8 WebPs per duel (24 WebPs for 3 duels!)
 *   1) poster: Exciting graphic VS cover with delicate custom landmark line-art, textured grain/mesh, spotlights & sparks
 *   2) stats:  Impartial 7-indicator comparison infographic — EQUAL format/size/text color for both provinces,
 *              distinctive contrasting VS badge, ZERO overall winner score, ZERO winner checkmarks, ZERO winner CTA!
 */
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const sharp = require("/tmp/sh/node_modules/sharp");

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const DATA = JSON.parse(fs.readFileSync(path.join(ROOT, "tools/infographics/versus-v2-data.json"), "utf8"));
const OUT_DIR = path.join(ROOT, "deliverables/ranking-infographics/versus-batch-2");
const PREVIEW_DIR = "/tmp/sa-info-versus-batch-2-previews";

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

// librsvg 2.63 RTL anchor fix
function rtlText(x, y, text, { size = 22, weight = 700, color = "#fff", anchor = "end", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  const sa = anchor === "end" ? "start" : anchor === "start" ? "end" : "middle";
  return `<text x="${x}" y="${y}" font-family="Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${sa}" direction="rtl" unicode-bidi="isolate">${esc(text)}</text>`;
}
function ltrText(x, y, text, { size = 22, weight = 800, color = "#fff", anchor = "middle", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  return `<text x="${x}" y="${y}" font-family="Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${anchor}" direction="ltr" unicode-bidi="isolate">${esc(text)}</text>`;
}
function valText(x, y, raw, opts) {
  const t = fa(raw);
  return hasArabic(t) ? rtlText(x, y, t, opts) : ltrText(x, y, t, opts);
}

const ICONS = {
  landmark: (c) => `<path d="M3 21h18M4 18h16M6 18v-7M10 18v-7M14 18v-7M18 18v-7M12 3 3 9h18L12 3Z" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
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
    if ("()۰۱۲۳۴۵۶۷۸۹٪#".includes(ch)) return acc + fontSize * 0.50;
    if ("آادذرزژو".includes(ch)) return acc + fontSize * 0.40;
    return acc + fontSize * 0.52;
  }, 0);
  const gap = 8;
  const totalW = iconSize + gap + estW;
  const iconX = cx + totalW / 2 - iconSize;
  const textRightX = iconX - gap;
  return `${icon(iconName, iconX, cy - iconSize / 2, iconSize, color)}${rtlText(textRightX, cy + Math.round(fontSize * 0.34), label, { size: fontSize, weight, color, anchor: "end" })}`;
}

/* ============ DELICATE CUSTOM PROVINCIAL LANDMARK LINE-ART (viewBox 0 0 360 240) ============ */
const MOTIFS = {
  // Lorestan: Falak-ol-Aflak castle battlements on ridge + Bisheh cascading waterfall
  falak_bisheh: (c) => `
    <g stroke="${c}" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <!-- Zagros mountain ridges -->
      <path d="M0 198 L65 135 L118 168 L185 112 L255 156 L310 120 L360 175" stroke-width="1.8" opacity="0.55"/>
      <path d="M0 220 L80 170 L165 198 L240 162 L360 212" stroke-width="1.3" opacity="0.35"/>
      <!-- Falak-ol-Aflak Fortress silhouette -->
      <path d="M98 158 V96 H112 V108 H126 V88 H142 V102 H168 V82 H188 V100 H212 V88 H228 V108 H242 V96 H256 V158" stroke-width="2.4" fill="${c}" fill-opacity="0.08"/>
      <path d="M116 158 V126 A10 10 0 0 1 136 126 V158 M168 158 V120 A12 12 0 0 1 192 120 V158 M222 158 V128 A9 9 0 0 1 240 128 V158" stroke-width="1.8" opacity="0.85"/>
      <rect x="174" y="64" width="8" height="18" stroke-width="1.6"/>
      <path d="M138 112h8M152 112h8M198 112h8M212 112h8" stroke-width="2"/>
      <!-- Bisheh Waterfall cascades -->
      <path d="M40 162 C44 180 42 198 40 222 M54 158 C60 178 56 202 58 228 M68 166 C72 184 70 202 74 224" stroke-width="2.1" opacity="0.78"/>
      <path d="M22 224 Q55 212 92 226 Q116 234 136 226" stroke-width="1.6" opacity="0.6"/>
      <!-- Stylized Zagros oak trees (layered organic crown) -->
      <path d="M294 218 V192 M274 192 C270 176 286 164 294 166 C302 164 318 176 314 192 Z" stroke-width="1.6" fill="${c}" fill-opacity="0.06" opacity="0.72"/>
      <path d="M326 220 V199 M313 199 C310 186 321 178 326 180 C331 178 342 186 339 199 Z" stroke-width="1.4" fill="${c}" fill-opacity="0.05" opacity="0.58"/>
    </g>`,

  // Kermanshah: Taq-e Bostan grand Sassanian rock arch + Bisotun cliff inscription lines
  taq_bistoon: (c) => `
    <g stroke="${c}" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <!-- Bisotun dramatic stepped cliff face -->
      <path d="M0 190 L48 112 L96 118 L112 72 L245 72 L262 118 L312 130 L360 195" stroke-width="2" opacity="0.6"/>
      <path d="M24 148 L78 148 M28 160 L72 160 M32 172 L66 172" stroke-width="1.5" opacity="0.55"/>
      <!-- Bisotun carved tablet frame -->
      <rect x="266" y="132" width="52" height="36" rx="3" stroke-width="1.7" fill="${c}" fill-opacity="0.06"/>
      <path d="M274 142 H310 M274 150 H306 M274 158 H298" stroke-width="1.3" opacity="0.75"/>
      <!-- Taq-e Bostan grand double arch -->
      <rect x="116" y="88" width="128" height="126" rx="3" stroke-width="2.4" fill="${c}" fill-opacity="0.08"/>
      <path d="M136 214 V152 A44 48 0 0 1 224 152 V214" stroke-width="2.6"/>
      <path d="M148 214 V156 A32 34 0 0 1 212 156 V214" stroke-width="1.6" opacity="0.8"/>
      <!-- Winged Nike / crown crescent decorative relief motif above arch -->
      <path d="M168 100 Q180 90 192 100 M152 106 Q164 114 176 106 M184 106 Q196 114 208 106" stroke-width="1.7" opacity="0.85"/>
      <!-- Inner carved figure arches -->
      <path d="M164 214 V178 Q180 166 196 178 V214" stroke-width="1.5" opacity="0.7"/>
      <!-- Reflection pool ripples -->
      <path d="M70 222 H290 M105 232 H255" stroke-width="1.5" opacity="0.5"/>
    </g>`,

  // East Azerbaijan: El-Goli lakeside octagonal pavilion + Maqbaratoshoara soaring arches + Sahand
  elgoli_sahand: (c) => `
    <g stroke="${c}" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <!-- Sahand peak -->
      <path d="M0 196 L95 110 L155 152 L222 100 L295 158 L360 190" stroke-width="1.8" opacity="0.5"/>
      <!-- El-Goli pavilion -->
      <path d="M72 190 V132 H166 V190" stroke-width="2.3" fill="${c}" fill-opacity="0.08"/>
      <path d="M62 132 L119 98 L176 132 Z" stroke-width="2.2" fill="${c}" fill-opacity="0.06"/>
      <path d="M88 190 V156 A12 12 0 0 1 112 156 V190 M126 190 V156 A12 12 0 0 1 150 156 V190" stroke-width="1.6"/>
      <path d="M18 190 H214 M42 204 H196 M68 218 H172" stroke-width="1.4" opacity="0.5"/>
      <!-- Maqbaratoshoara soaring monument -->
      <path d="M230 198 C236 142 260 94 282 54 C304 94 328 142 334 198" stroke-width="2.4" fill="${c}" fill-opacity="0.07"/>
      <path d="M248 198 C254 156 268 122 282 94 C296 122 310 156 316 198" stroke-width="1.5" opacity="0.8"/>
      <path d="M262 198 L282 132 L302 198" stroke-width="1.4" opacity="0.7"/>
      <line x1="212" y1="198" x2="352" y2="198" stroke-width="1.8"/>
    </g>`,

  // West Azerbaijan: Lake Urmia island horizon + St. Thaddeus conical dome + border peaks
  urmia_church: (c) => `
    <g stroke="${c}" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <path d="M0 186 L68 134 L132 162 L205 128 L278 164 L360 120" stroke-width="1.7" opacity="0.45"/>
      <!-- Qara Kelisa (St. Thaddeus) striped conical dome -->
      <path d="M132 192 V136 L180 62 L228 136 V192 Z" stroke-width="2.3" fill="${c}" fill-opacity="0.08"/>
      <path d="M148 136 L180 86 L212 136" stroke-width="1.5" opacity="0.8"/>
      <path d="M140 162 H220 M154 192 V168 A26 18 0 0 1 206 168 V192" stroke-width="1.5"/>
      <path d="M180 42 V62 M172 50 H188" stroke-width="2"/>
      <!-- Flanking chapels -->
      <path d="M90 192 V154 L112 128 L132 154" stroke-width="1.7" opacity="0.78"/>
      <path d="M228 192 V154 L250 128 L270 154 V192" stroke-width="1.7" opacity="0.78"/>
      <!-- Lake Urmia waves & salt horizon -->
      <path d="M18 206 Q62 196 106 206 T194 206 T282 206 T352 206" stroke-width="1.8" opacity="0.72"/>
      <path d="M40 220 Q95 212 150 220 T260 220 T338 220" stroke-width="1.4" opacity="0.48"/>
    </g>`,

  // Gilan: Masouleh stepped village houses with pitched wooden roofs & windows + tea terraces
  masouleh_tea: (c) => `
    <g stroke="${c}" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <!-- Misty Alborz slopes -->
      <path d="M0 168 Q85 96 175 138 T360 112" stroke-width="1.6" opacity="0.45"/>
      <!-- Masouleh stepped village houses with wooden eaves & balcony lines -->
      <g fill="${c}" fill-opacity="0.08" stroke-width="1.8">
        <path d="M58 192 V158 L92 146 L126 158 V192 Z"/>
        <path d="M126 192 V150 L158 138 L190 150 V192 Z"/>
        <path d="M190 192 V160 L224 148 L258 160 V192 Z"/>
        <path d="M88 150 V120 L122 108 L156 120 V150 Z"/>
        <path d="M156 144 V114 L188 102 L220 114 V144 Z"/>
        <path d="M124 112 V86 L154 74 L184 86 V112 Z"/>
      </g>
      <path d="M74 166h12v14H74zM98 166h12v14H98zM142 158h12v14h-12zM164 158h12v14h-12zM206 168h12v12h-12zM230 168h12v12h-12zM106 126h10v12h-10zM128 126h10v12h-10zM172 120h10v12h-10zM194 120h10v12h-10zM144 90h10v10h-10zM160 90h10v10h-10z" stroke-width="1.3" opacity="0.82"/>
      <!-- Tea plantation terrace arcs -->
      <path d="M12 204 Q90 188 180 202 T348 196" stroke-width="1.6" opacity="0.72"/>
      <path d="M24 218 Q104 205 184 218 T340 212" stroke-width="1.4" opacity="0.55"/>
      <path d="M44 232 Q122 222 202 232 T326 226" stroke-width="1.2" opacity="0.4"/>
    </g>`,

  // Golestan: Towering Gonbad-e Qabus brick spire + layered Hyrcanian forest hills
  gonbad_hyrcanian: (c) => `
    <g stroke="${c}" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <!-- Rolling Turkmen steppe & Hyrcanian forest hills -->
      <path d="M0 198 Q95 162 180 186 T360 170" stroke-width="1.5" opacity="0.45"/>
      <path d="M16 214 Q42 172 70 186 Q96 156 128 188 L146 214" stroke-width="1.6" fill="${c}" fill-opacity="0.06" opacity="0.65"/>
      <path d="M214 214 L232 186 Q262 154 290 182 Q318 164 344 214" stroke-width="1.6" fill="${c}" fill-opacity="0.06" opacity="0.65"/>
      <!-- Gonbad-e Qabus iconic decagonal tower -->
      <path d="M148 214 L158 76 L180 34 L202 76 L212 214 Z" stroke-width="2.4" fill="${c}" fill-opacity="0.09"/>
      <path d="M158 76 H202 M162 96 H198 M160 192 H200" stroke-width="1.7"/>
      <line x1="168" y1="80" x2="164" y2="214" stroke-width="1.3" opacity="0.75"/>
      <line x1="180" y1="76" x2="180" y2="214" stroke-width="1.5" opacity="0.8"/>
      <line x1="192" y1="80" x2="196" y2="214" stroke-width="1.3" opacity="0.75"/>
      <path d="M170 214 V186 A10 12 0 0 1 190 186 V214" stroke-width="1.8"/>
      <line x1="16" y1="214" x2="344" y2="214" stroke-width="1.6" opacity="0.65"/>
    </g>`,
};

/* ============ TEXTURED DUAL-COLOR ARENA DEFS & BACKGROUND ============ */
function arenaDefsAndBg(id, W, H, m, isPoster) {
  const cA = m.glow_a, cB = m.glow_b;
  const cx = W / 2;
  // Deterministic spark particles for dramatic depth
  const sparks = [];
  for (let i = 0; i < (isPoster ? 34 : 18); i++) {
    const px = ((i * 197 + 73) % (W - 60)) + 30;
    const py = ((i * 131 + 41) % (H - 60)) + 30;
    const r = (i % 4 === 0) ? 2.4 : (i % 2 === 0) ? 1.5 : 1.0;
    const col = px >= cx ? cA : cB;
    sparks.push(`<circle cx="${px}" cy="${py}" r="${r}" fill="${col}" fill-opacity="${((i % 5 + 2) * 0.1).toFixed(2)}"/>`);
  }

  // Diagonal light beams radiating down from both top corners
  const beamOp = isPoster ? 0.14 : 0.08;
  return `<defs>
    <!-- Dual atmospheric radial clash -->
    <radialGradient id="atmA_${id}" cx="88%" cy="32%" r="65%">
      <stop offset="0%" stop-color="${cA}" stop-opacity="${isPoster ? 0.44 : 0.28}"/>
      <stop offset="55%" stop-color="${cA}" stop-opacity="${isPoster ? 0.12 : 0.07}"/>
      <stop offset="100%" stop-color="#060913" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="atmB_${id}" cx="12%" cy="32%" r="65%">
      <stop offset="0%" stop-color="${cB}" stop-opacity="${isPoster ? 0.44 : 0.28}"/>
      <stop offset="55%" stop-color="${cB}" stop-opacity="${isPoster ? 0.12 : 0.07}"/>
      <stop offset="100%" stop-color="#060913" stop-opacity="0"/>
    </radialGradient>
    <!-- Center hot collision glow -->
    <radialGradient id="core_${id}" cx="50%" cy="${isPoster ? 48 : 16}%" r="${isPoster ? 38 : 26}%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="${isPoster ? 0.16 : 0.08}"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <!-- Textured diamond lattice pattern -->
    <pattern id="lat_${id}" width="36" height="36" patternUnits="userSpaceOnUse">
      <path d="M18 0 L36 18 L18 36 L0 18 Z" fill="none" stroke="#ffffff" stroke-width="0.65" stroke-opacity="0.065"/>
      <circle cx="18" cy="18" r="1" fill="#ffffff" fill-opacity="0.08"/>
    </pattern>
    <!-- Subtle diagonal hatch grain -->
    <pattern id="diag_${id}" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">
      <line x1="0" y1="0" x2="0" y2="12" stroke="#ffffff" stroke-width="0.8" stroke-opacity="0.032"/>
    </pattern>
    <!-- Authentic SVG tactile film grain -->
    <filter id="grain_${id}" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.72" numOctaves="2" stitchTiles="stitch" result="n"/>
      <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.055 0" in="n"/>
    </filter>
    <!-- Strong metallic/glow filters -->
    <filter id="glowA_${id}" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="sh_${id}" x="-6%" y="-10%" width="112%" height="130%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#000000" flood-opacity="0.5"/>
    </filter>
    <!-- Dual-color VS ring gradient -->
    <linearGradient id="vsGrad_${id}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="${cB}"/>
      <stop offset="50%" stop-color="#ffffff"/>
      <stop offset="100%" stop-color="${cA}"/>
    </linearGradient>
    <!-- Equal-vibrancy opposing bars -->
    <linearGradient id="barA_${id}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="${cA}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="${cA}" stop-opacity="0.98"/>
    </linearGradient>
    <linearGradient id="barB_${id}" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0%" stop-color="${cB}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="${cB}" stop-opacity="0.98"/>
    </linearGradient>
    <!-- Vignette -->
    <radialGradient id="vig_${id}" cx="50%" cy="50%" r="72%">
      <stop offset="58%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="100%" stop-color="#02040a" stop-opacity="0.62"/>
    </radialGradient>
  </defs>
  <!-- Base dark slate canvas -->
  <rect width="${W}" height="${H}" fill="#070c18"/>
  <!-- Opposing atmospheric glows -->
  <rect width="${W}" height="${H}" fill="url(#atmA_${id})"/>
  <rect width="${W}" height="${H}" fill="url(#atmB_${id})"/>
  <!-- Diagonal spotlights -->
  <polygon points="${W},0 ${W - 220},0 ${cx - 40},${H} ${cx + 260},${H}" fill="${cA}" fill-opacity="${beamOp}"/>
  <polygon points="0,0 220,0 ${cx + 40},${H} ${cx - 260},${H}" fill="${cB}" fill-opacity="${beamOp}"/>
  <!-- Textured diamond lattice + diagonal grain -->
  <rect width="${W}" height="${H}" fill="url(#lat_${id})"/>
  <rect width="${W}" height="${H}" fill="url(#diag_${id})"/>
  <!-- Subtle fractal noise grain overlay -->
  <rect width="${W}" height="${H}" filter="url(#grain_${id})"/>
  <!-- Soft center collision bloom -->
  <rect width="${W}" height="${H}" fill="url(#core_${id})"/>
  <!-- Top & bottom cinematic vignette -->
  <rect width="${W}" height="${H}" fill="url(#vig_${id})"/>
  <!-- Subtle drifting sparks -->
  ${sparks.join("")}`;
}

/* ============ EXPLOSIVE DISTINCTIVE VS EMBLEM (contrasts strongly against neutral identical provinces!) ============ */
function vsShield(cx, cy, r, id, cA, cB, slant = false) {
  const s = r;
  // Octagonal / faceted combat shield badge — sharply distinct from rounded province boxes!
  const outer = [
    [cx, cy - s * 1.18], [cx + s * 0.96, cy - s * 0.62], [cx + s * 0.96, cy + s * 0.62],
    [cx, cy + s * 1.18], [cx - s * 0.96, cy + s * 0.62], [cx - s * 0.96, cy - s * 0.62],
  ].map((p) => p.join(",")).join(" ");
  const inner = [
    [cx, cy - s * 0.98], [cx + s * 0.8, cy - s * 0.5], [cx + s * 0.8, cy + s * 0.5],
    [cx, cy + s * 0.98], [cx - s * 0.8, cy + s * 0.5], [cx - s * 0.8, cy - s * 0.5],
  ].map((p) => p.join(",")).join(" ");
  return `
  <!-- Horizontal spark energy streaks -->
  <line x1="${cx - s * 2.1}" y1="${cy}" x2="${cx - s * 0.9}" y2="${cy}" stroke="${cB}" stroke-width="2.6" opacity="0.85"/>
  <line x1="${cx + s * 0.9}" y1="${cy}" x2="${cx + s * 2.1}" y2="${cy}" stroke="${cA}" stroke-width="2.6" opacity="0.85"/>
  ${slant ? `<line x1="${cx - s * 0.55}" y1="${cy + s * 1.85}" x2="${cx + s * 0.55}" y2="${cy - s * 1.85}" stroke="url(#vsGrad_${id})" stroke-width="3.2" opacity="0.9"/>` : ""}
  <polygon points="${outer}" fill="#070c18" stroke="url(#vsGrad_${id})" stroke-width="4" filter="url(#glowA_${id})"/>
  <polygon points="${inner}" fill="#0d1426" stroke="#ffffff" stroke-width="1" stroke-opacity="0.28"/>
  <text x="${cx}" y="${cy + Math.round(s * 0.31)}" font-family="Vazirmatn, sans-serif" font-size="${Math.round(s * 0.86)}" font-weight="900" fill="url(#vsGrad_${id})" text-anchor="middle" letter-spacing="1.5">VS</text>`;
}

function logoFooter(W, H, pad, logo, textRight, compact = false) {
  const footY = H - (compact ? 16 : 20);
  const lh = compact ? 22 : 28;
  const lw = Math.round((logo.w / logo.h) * lh);
  return `
  <line x1="${pad}" y1="${H - (compact ? 42 : 48)}" x2="${W - pad}" y2="${H - (compact ? 42 : 48)}" stroke="#ffffff" stroke-width="1" stroke-opacity="0.16"/>
  <image x="${pad}" y="${footY - lh + 5}" width="${lw}" height="${lh}" href="data:image/png;base64,${logo.b64}"/>
  <text x="${pad + lw + 10}" y="${footY}" font-family="Vazirmatn, sans-serif" font-size="${compact ? 11 : 12.5}" font-weight="700" fill="#cbd5e1" text-anchor="start">sarzaminaryan.ir</text>
  ${rtlText(W - pad, footY, fa(textRight), { size: compact ? 11 : 11.5, weight: 500, color: "#cbd5e1", anchor: "end" })}`;
}

/* ============ IMAGE 1: GRAPHIC RIVALRY POSTER (NO numbers, pure excitement!) ============ */
function renderPoster(m, logo, W, H, tag) {
  const id = `${m.id}_p_${tag}`;
  const cx = W / 2, cy = H / 2;
  const isLand = W > H;
  const isShorts = H > 1600;
  const isThumb = W === 600;
  const pad = isThumb ? 22 : isLand ? 48 : 50;
  const cA = m.glow_a, cB = m.glow_b;

  // Dramatic diagonal split seam across center
  const slash = isLand
    ? `<line x1="${cx + 42}" y1="0" x2="${cx - 42}" y2="${H}" stroke="url(#vsGrad_${id})" stroke-width="${isThumb ? 2.5 : 3.5}" opacity="0.72"/>
       <line x1="${cx + 42}" y1="0" x2="${cx - 42}" y2="${H}" stroke="#ffffff" stroke-width="1" opacity="0.55"/>`
    : `<line x1="0" y1="${cy + 64}" x2="${W}" y2="${cy - 64}" stroke="url(#vsGrad_${id})" stroke-width="3.5" opacity="0.72"/>
       <line x1="0" y1="${cy + 64}" x2="${W}" y2="${cy - 64}" stroke="#ffffff" stroke-width="1" opacity="0.55"/>`;

  // Delicate background landmark illustrations — cleanly seated BELOW text, softly tinted!
  let art = "";
  if (isLand) {
    const sc = isThumb ? 0.64 : 1.12;
    const baseY = H - 240 * sc - (isThumb ? 44 : 58);
    art = `
    <g transform="translate(${W - 360 * sc - (isThumb ? 12 : 64)},${baseY}) scale(${sc})" opacity="${isThumb ? 0.34 : 0.42}">${MOTIFS[m.prov_a.motifs](cA)}</g>
    <g transform="translate(${isThumb ? 12 : 64},${baseY}) scale(${sc})" opacity="${isThumb ? 0.34 : 0.42}">${MOTIFS[m.prov_b.motifs](cB)}</g>`;
  } else {
    const sc = isShorts ? 1.85 : 1.55;
    art = `
    <g transform="translate(${cx - 180 * sc},${isShorts ? 150 : 95}) scale(${sc})" opacity="0.28">${MOTIFS[m.prov_a.motifs](cA)}</g>
    <g transform="translate(${cx - 180 * sc},${isShorts ? H - 560 : H - 455}) scale(${sc})" opacity="0.28">${MOTIFS[m.prov_b.motifs](cB)}</g>`;
  }

  // Symmetric concentric geometric arcs behind VS
  const ringR = isThumb ? 96 : isLand ? 185 : isShorts ? 280 : 230;
  const rings = `
    <circle cx="${cx}" cy="${cy - (isLand ? 18 : 0)}" r="${ringR}" fill="none" stroke="#ffffff" stroke-width="1" stroke-opacity="0.12" stroke-dasharray="10 10"/>
    <circle cx="${cx}" cy="${cy - (isLand ? 18 : 0)}" r="${Math.round(ringR * 0.74)}" fill="none" stroke="#ffffff" stroke-width="1" stroke-opacity="0.10"/>`;

  // EQUAL province nameplates (SAME format, SAME size, SAME neutral crisp white text!)
  const badgeH = isThumb ? 28 : 42;
  const badgeW = isThumb ? 210 : isShorts ? 380 : 320;
  const badgeY = isThumb ? 18 : isShorts ? 78 : isLand ? 34 : 48;
  const topPill = `
    <rect x="${cx - badgeW / 2}" y="${badgeY}" width="${badgeW}" height="${badgeH}" rx="${badgeH / 2}" fill="#0b1222" fill-opacity="0.82" stroke="#ffffff" stroke-opacity="0.32" stroke-width="1.3"/>
    ${rtlText(cx, badgeY + Math.round(badgeH * 0.67), m.badge, { size: isThumb ? 12.5 : isShorts ? 20 : 16, weight: 800, color: "#f8fafc", anchor: "middle" })}`;

  let plates = "";
  const nameSize = (n) => {
    const base = isThumb ? 34 : isLand ? 62 : isShorts ? 84 : 74;
    return n.length > 10 ? Math.round(base * 0.74) : n.length > 7 ? Math.round(base * 0.88) : base;
  };
  if (isLand) {
    const rightX = cx + (isThumb ? 158 : 325);
    const leftX = cx - (isThumb ? 158 : 325);
    const labelY = cy - (isThumb ? 62 : 148);
    const nameY = cy - (isThumb ? 16 : 74);
    const motY = cy - (isThumb ? 0 : 28);
    plates = `
      ${rtlText(rightX, labelY, "استان", { size: isThumb ? 16 : 24, weight: 600, color: "#e2e8f0", anchor: "middle", opacity: 0.92 })}
      ${rtlText(rightX, nameY, m.prov_a.name, { size: nameSize(m.prov_a.name), weight: 900, color: "#ffffff", anchor: "middle" })}
      ${!isThumb ? rtlText(rightX, motY, m.prov_a.landmarks, { size: 17, weight: 600, color: "#e2e8f0", anchor: "middle", opacity: 0.88 }) : ""}

      ${rtlText(leftX, labelY, "استان", { size: isThumb ? 16 : 24, weight: 600, color: "#e2e8f0", anchor: "middle", opacity: 0.92 })}
      ${rtlText(leftX, nameY, m.prov_b.name, { size: nameSize(m.prov_b.name), weight: 900, color: "#ffffff", anchor: "middle" })}
      ${!isThumb ? rtlText(leftX, motY, m.prov_b.landmarks, { size: 17, weight: 600, color: "#e2e8f0", anchor: "middle", opacity: 0.88 }) : ""}
      ${vsShield(cx, cy - (isThumb ? 14 : 18), isThumb ? 34 : 58, id, cA, cB, false)}`;
  } else {
    const topY = isShorts ? 530 : 385;
    const botY = isShorts ? H - 460 : H - 350;
    plates = `
      ${rtlText(cx, topY - (isShorts ? 78 : 64), "استان", { size: isShorts ? 32 : 28, weight: 600, color: "#e2e8f0", anchor: "middle", opacity: 0.92 })}
      ${rtlText(cx, topY, m.prov_a.name, { size: nameSize(m.prov_a.name), weight: 900, color: "#ffffff", anchor: "middle" })}
      ${rtlText(cx, topY + (isShorts ? 54 : 46), m.prov_a.landmarks, { size: isShorts ? 24 : 21, weight: 600, color: "#e2e8f0", anchor: "middle", opacity: 0.9 })}

      ${rtlText(cx, botY - (isShorts ? 78 : 64), "استان", { size: isShorts ? 32 : 28, weight: 600, color: "#e2e8f0", anchor: "middle", opacity: 0.92 })}
      ${rtlText(cx, botY, m.prov_b.name, { size: nameSize(m.prov_b.name), weight: 900, color: "#ffffff", anchor: "middle" })}
      ${rtlText(cx, botY + (isShorts ? 54 : 46), m.prov_b.landmarks, { size: isShorts ? 24 : 21, weight: 600, color: "#e2e8f0", anchor: "middle", opacity: 0.9 })}
      ${vsShield(cx, cy, isShorts ? 76 : 62, id, cA, cB, false)}`;
  }

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  ${arenaDefsAndBg(id, W, H, m, true)}${rings}${art}${slash}${topPill}${plates}${logoFooter(W, H, pad, logo, isThumb ? "سرزمین آریان" : "مقایسه رسمی در ۷ شاخص کلیدی", isThumb)}</svg>`;
}

/* ============ IMAGE 2: IMPARTIAL 7-INDICATOR COMPARISON INFOGRAPHIC (NO overall score, NO checkmarks, NO winner CTA!) ============ */
function renderStats(m, logo, W, H, tag) {
  const id = `${m.id}_s_${tag}`;
  const cx = W / 2;
  const isLand = W > H;
  const isShorts = H > 1600;
  const isThumb = W === 600;
  const pad = isThumb ? 22 : 44;
  const cA = m.glow_a, cB = m.glow_b;

  // Whisper-subtle landmark texture in background
  const waterArt = isLand
    ? `<g transform="translate(${W - 390},${H - 280}) scale(1.05)" opacity="0.16">${MOTIFS[m.prov_a.motifs]("#ffffff")}</g>
       <g transform="translate(10,${H - 280}) scale(1.05)" opacity="0.16">${MOTIFS[m.prov_b.motifs]("#ffffff")}</g>`
    : `<g transform="translate(${cx - 280},260) scale(1.55)" opacity="0.13">${MOTIFS[m.prov_a.motifs]("#ffffff")}</g>
       <g transform="translate(${cx - 280},${H - 580}) scale(1.55)" opacity="0.13">${MOTIFS[m.prov_b.motifs]("#ffffff")}</g>`;

  // Neutral symmetric card palette — IDENTICAL box, font, size, text color for BOTH provinces!
  const cardBg = "#0c1324";
  const cardStroke = "#3b4c6e";
  const txtWhite = "#f8fafc";

  if (isLand && !isThumb) {
    // 1200×675 Featured Stats
    const head = `
    <rect x="${pad}" y="24" width="${W - pad * 2}" height="102" rx="20" fill="${cardBg}" fill-opacity="0.88" stroke="${cardStroke}" stroke-width="1.6" filter="url(#sh_${id})"/>
    ${rtlText(cx + 295, 72, `استان ${m.prov_a.name}`, { size: m.prov_a.name.length > 10 ? 28 : 34, weight: 900, color: txtWhite, anchor: "middle" })}
    ${rtlText(cx + 295, 102, "مقایسه رسمی در ۷ شاخص", { size: 13.5, weight: 500, color: "#cbd5e1", anchor: "middle" })}
    ${rtlText(cx - 295, 72, `استان ${m.prov_b.name}`, { size: m.prov_b.name.length > 10 ? 28 : 34, weight: 900, color: txtWhite, anchor: "middle" })}
    ${rtlText(cx - 295, 102, "مقایسه رسمی در ۷ شاخص", { size: 13.5, weight: 500, color: "#cbd5e1", anchor: "middle" })}
    ${vsShield(cx, 75, 32, id, cA, cB, false)}`;

    const centerW = 246, barMax = 246, rowH = 52, step = 62, startY = 148;
    const rows = m.metrics.map((mt, i) => {
      const y = startY + i * step, midY = y + rowH / 2;
      const maxV = Math.max(mt.a_val, mt.b_val, 0.001);
      const wA = Math.max(20, Math.round((mt.a_val / maxV) * barMax));
      const wB = Math.max(20, Math.round((mt.b_val / maxV) * barMax));
      return `
      <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="${rowH}" rx="13" fill="${cardBg}" fill-opacity="0.86" stroke="${cardStroke}" stroke-width="1.3" filter="url(#sh_${id})"/>
      <rect x="${cx - centerW / 2}" y="${y + 5}" width="${centerW}" height="${rowH - 10}" rx="9" fill="#131e36" stroke="#47597d" stroke-width="1"/>
      ${centeredIconLabel(cx, midY, mt.icon, mt.label, 21, 15.5, txtWhite, 800)}
      <rect x="${cx + centerW / 2 + 6}" y="${midY - 8}" width="${wA}" height="16" rx="8" fill="url(#barA_${id})"/>
      <rect x="${cx - centerW / 2 - 6 - wB}" y="${midY - 8}" width="${wB}" height="16" rx="8" fill="url(#barB_${id})"/>
      ${valText(W - pad - 24, midY + 6, mt.a_display, { size: 19, weight: 800, color: txtWhite, anchor: "end" })}
      ${valText(pad + 24, midY + 6, mt.b_display, { size: 19, weight: 800, color: txtWhite, anchor: "start" })}`;
    }).join("");

    return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
    ${arenaDefsAndBg(id, W, H, m, false)}${waterArt}${head}${rows}${logoFooter(W, H, pad, logo, m.source)}</svg>`;
  }

  if (isThumb) {
    // 600×450 SERP Thumb Stats (top 5 crisp indicators, identical styling)
    const head = `
    <rect x="${pad}" y="18" width="${W - pad * 2}" height="74" rx="16" fill="${cardBg}" fill-opacity="0.9" stroke="${cardStroke}" stroke-width="1.4"/>
    ${rtlText(cx + 150, 62, m.prov_a.name, { size: m.prov_a.name.length > 10 ? 19 : 23, weight: 900, color: txtWhite, anchor: "middle" })}
    ${rtlText(cx - 150, 62, m.prov_b.name, { size: m.prov_b.name.length > 10 ? 19 : 23, weight: 900, color: txtWhite, anchor: "middle" })}
    ${vsShield(cx, 55, 22, id, cA, cB, false)}`;

    const rows = m.metrics.slice(0, 5).map((mt, i) => {
      const y = 108 + i * 56, midY = y + 23;
      const maxV = Math.max(mt.a_val, mt.b_val, 0.001);
      const wA = Math.max(14, Math.round((mt.a_val / maxV) * 86));
      const wB = Math.max(14, Math.round((mt.b_val / maxV) * 86));
      return `
      <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="46" rx="10" fill="${cardBg}" fill-opacity="0.88" stroke="${cardStroke}" stroke-width="1.1"/>
      ${rtlText(cx, midY + 5, mt.label, { size: 13.5, weight: 700, color: txtWhite, anchor: "middle" })}
      ${valText(W - pad - 14, midY + 5, mt.a_display, { size: 15, weight: 800, color: txtWhite, anchor: "end" })}
      ${valText(pad + 14, midY + 5, mt.b_display, { size: 15, weight: 800, color: txtWhite, anchor: "start" })}
      <rect x="${cx + 88}" y="${midY + 13}" width="${wA}" height="4" rx="2" fill="url(#barA_${id})"/>
      <rect x="${cx - 88 - wB}" y="${midY + 13}" width="${wB}" height="4" rx="2" fill="url(#barB_${id})"/>`;
    }).join("");

    return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
    ${arenaDefsAndBg(id, W, H, m, false)}${waterArt}${head}${rows}${logoFooter(W, H, pad, logo, "سرزمین آریان", true)}</svg>`;
  }

  // Vertical: Instagram (1080×1350) & Shorts (1080×1920)
  const badgeY = isShorts ? 72 : 38;
  const titleY = isShorts ? 182 : 124;
  const subY = isShorts ? 228 : 164;
  const headY = isShorts ? 276 : 196;
  const headH = isShorts ? 148 : 122;
  const rowsTop = headY + headH + (isShorts ? 52 : 36);
  const availH = H - rowsTop - (isShorts ? 120 : 84);
  const step = Math.floor(availH / m.metrics.length);
  const rowH = Math.min(isShorts ? 156 : 112, step - 14);
  const barMax = 415;

  const head = `
  <rect x="${cx - 190}" y="${badgeY}" width="380" height="40" rx="20" fill="${cardBg}" fill-opacity="0.88" stroke="${cardStroke}" stroke-width="1.4"/>
  ${rtlText(cx, badgeY + 26, m.badge, { size: 16, weight: 800, color: txtWhite, anchor: "middle" })}
  ${rtlText(cx, titleY, "مقایسه رسمی ۷ شاخص کلیدی", { size: isShorts ? 42 : 35, weight: 900, color: txtWhite, anchor: "middle" })}
  ${rtlText(cx, subY, m.subtitle, { size: isShorts ? 22 : 19, weight: 500, color: "#cbd5e1", anchor: "middle" })}

  <rect x="${pad}" y="${headY}" width="${W - pad * 2}" height="${headH}" rx="26" fill="${cardBg}" fill-opacity="0.88" stroke="${cardStroke}" stroke-width="1.8" filter="url(#sh_${id})"/>
  ${rtlText(cx + 265, headY + Math.round(headH * 0.59), `استان ${m.prov_a.name}`, { size: m.prov_a.name.length > 10 ? 28 : 36, weight: 900, color: txtWhite, anchor: "middle" })}
  ${rtlText(cx - 265, headY + Math.round(headH * 0.59), `استان ${m.prov_b.name}`, { size: m.prov_b.name.length > 10 ? 28 : 36, weight: 900, color: txtWhite, anchor: "middle" })}
  ${vsShield(cx, headY + headH / 2, isShorts ? 44 : 38, id, cA, cB, false)}`;

  const rows = m.metrics.map((mt, i) => {
    const y = rowsTop + i * step;
    const maxV = Math.max(mt.a_val, mt.b_val, 0.001);
    const wA = Math.max(24, Math.round((mt.a_val / maxV) * barMax));
    const wB = Math.max(24, Math.round((mt.b_val / maxV) * barMax));
    const barY = y + rowH - (isShorts ? 36 : 28);
    return `
    <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="${rowH}" rx="18" fill="${cardBg}" fill-opacity="0.86" stroke="${cardStroke}" stroke-width="1.4" filter="url(#sh_${id})"/>
    ${centeredIconLabel(cx, y + (isShorts ? 46 : 36), mt.icon, mt.label, 25, isShorts ? 25 : 22, txtWhite, 800)}
    ${valText(W - pad - 30, y + (isShorts ? 56 : 45), mt.a_display, { size: isShorts ? 30 : 26, weight: 900, color: txtWhite, anchor: "end" })}
    ${valText(pad + 30, y + (isShorts ? 56 : 45), mt.b_display, { size: isShorts ? 30 : 26, weight: 900, color: txtWhite, anchor: "start" })}
    <line x1="${cx}" y1="${barY - 6}" x2="${cx}" y2="${barY + 20}" stroke="#ffffff" stroke-width="1.8" stroke-opacity="0.45"/>
    <rect x="${cx + 6}" y="${barY}" width="${wA}" height="14" rx="7" fill="url(#barA_${id})"/>
    <rect x="${cx - 6 - wB}" y="${barY}" width="${wB}" height="14" rx="7" fill="url(#barB_${id})"/>`;
  }).join("");

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  ${arenaDefsAndBg(id, W, H, m, false)}${waterArt}${head}${rows}${logoFooter(W, H, pad, logo, m.source)}</svg>`;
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

  const manifest = [];
  for (const m of DATA.matchups) {
    const sub = path.join(OUT_DIR, m.id);
    fs.mkdirSync(sub, { recursive: true });
    const c1 = cr("#f8fafc", "#0c1324");
    const c2 = cr("#cbd5e1", "#070c18");
    const files = {};

    for (const kind of ["poster", "stats"]) {
      files[kind] = {};
      for (const s of SIZES) {
        const svg = kind === "poster"
          ? renderPoster(m, logo, s.w, s.h, s.key)
          : renderStats(m, logo, s.w, s.h, s.key);
        const outPath = path.join(sub, `${m.id}-${kind}-${s.key}-${s.w}x${s.h}.webp`);
        await sharp(Buffer.from(svg), { density: 96 }).resize(s.w, s.h).webp({ quality: 84, effort: 5 }).toFile(outPath);
        files[kind][s.key] = { path: path.relative(ROOT, outPath), width: s.w, height: s.h, bytes: fs.statSync(outPath).size };
        if (s.key === "featured" || s.key === "instagram" || s.key === "shorts" || s.key === "serp_thumb") {
          await sharp(outPath).png().toFile(path.join(PREVIEW_DIR, `${m.id}-${kind}-${s.key}.png`));
        }
      }
    }
    manifest.push({
      id: m.id, style: "versus_textured_dual_v2", font: "Vazirmatn",
      data_file: m.data_file, contrast_text_card: Number(c1.toFixed(2)), contrast_muted_bg: Number(c2.toFixed(2)),
      glow_a: m.glow_a, glow_b: m.glow_b, files,
    });
    console.log(`Rendered ${m.id} (${m.prov_a.name} vs ${m.prov_b.name}: 8 WebPs, WCAG=${c1.toFixed(2)}/${c2.toFixed(2)})`);
  }
  fs.writeFileSync(path.join(OUT_DIR, "manifest.json"), JSON.stringify({ schema: "sa-infographic-manifest/2", batch: "versus-batch-2", style: "versus_textured_dual_v2", count: manifest.length, images_total: manifest.length * 8, items: manifest }, null, 2));
  console.log(`\nDone: ${manifest.length * 8} WebPs written to ${OUT_DIR}`);
}

main().catch((e) => { console.error(e); process.exit(1); });

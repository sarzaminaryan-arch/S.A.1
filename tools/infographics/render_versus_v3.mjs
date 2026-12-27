#!/usr/bin/env node
/**
 * Sarzamin Aryan — Provincial Duels v3 (Game of Thrones Battle-Torn House Banners)
 * Matches owner-approved reference sheet (`images (1) (2).jpeg`):
 *   - Rectangular banner with thick matte-black side borders & solid black top sleeve rod
 *   - Iconic jagged burnt-black flame/tattered battle-worn bottom edge sweeping up lower corners
 *   - Authentic House color palettes (Tyrell green, Martell orange, Baratheon gold, Arryn blue, Lannister crimson, Stark white)
 *   - Heavy medieval war-banner English font (Cinzel-Black 900) + bold equal-weight Persian (Vazirmatn-Bold 900)
 *   - Custom heraldic landmark crest inside each banner + crossed blades + glowing hexagonal VS emblem
 *   - Stats slide: PURE BOLD NUMBERS ONLY (units in center label), emerald green (#34d399) row winner + check,
 *     neutral tie indicator when equal, ZERO overall score/tally, ZERO winner badge, ZERO CTA.
 */
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const sharp = require("/tmp/sh/node_modules/sharp");

const args = Object.fromEntries(process.argv.slice(2).map((a) => {
  const m = a.match(/^--([^=]+)=(.*)$/);
  return m ? [m[1], m[2]] : [a.replace(/^--/, ""), true];
}));
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const DATA_PATH = args.data ? path.resolve(ROOT, args.data) : path.join(ROOT, "tools/infographics/versus-v3-batch3-data.json");
const OUT_DIR = args.out ? path.resolve(ROOT, args.out) : path.join(ROOT, "deliverables/ranking-infographics/versus-batch-3");
const PREVIEW_DIR = args.tmp || "/tmp/sa-info-versus-batch-3";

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
function ltrText(x, y, text, { size = 22, weight = 800, color = "#fff", anchor = "middle", opacity = 1, ls = 0, family = "Vazirmatn, sans-serif" } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  const lsp = ls ? ` letter-spacing="${ls}"` : "";
  return `<text x="${x}" y="${y}" font-family="${family}" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${anchor}" direction="ltr" unicode-bidi="isolate"${lsp}>${esc(text)}</text>`;
}
function warEnText(x, y, text, { size = 24, color = "#fff", strokeColor = null, ls = 2.6 } = {}) {
  const clean = String(text).replace(/\s+/g, " ").trim();
  const stk = strokeColor ? ` stroke="${strokeColor}" stroke-width="${Math.max(0.6, size * 0.032).toFixed(2)}" paint-order="stroke"` : "";
  return `<text x="${x}" y="${y}" font-family="Cinzel, DejaVu Serif, serif" font-size="${size}" font-weight="900" fill="${color}"${stk} text-anchor="middle" direction="ltr" unicode-bidi="isolate" letter-spacing="${ls}">${esc(clean)}</text>`;
}

const ICONS = {
  landmark: (c) => `<path d="M3 21h18M4 18h16M6 18V9M10 18V9M14 18V9M18 18V9M12 3 3 8h18L12 3Z" stroke="${c}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" fill="none"/>`,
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

/* ============ HERALDIC LANDMARK CRESTS (bold medieval woodcut style!) ============ */
function sigilCrest(kind, cx, cy, s, color, ink) {
  const sc = (s / 120).toFixed(3);
  const wrap = (inner) => `<g transform="translate(${cx - s * 0.5},${cy - s * 0.45}) scale(${sc})" fill="${color}" stroke="${color}" stroke-linejoin="round" stroke-linecap="round">${inner}</g>`;
  if (kind === "damavand") {
    // Snow-capped Damavand peak + heraldic sun ring + Caspian waves
    return wrap(`
      <circle cx="60" cy="48" r="40" fill="none" stroke-width="3.2" stroke-dasharray="6 4" opacity="0.55"/>
      <path d="M12 84 L46 28 L60 20 L74 28 L108 84 Z" fill-opacity="0.92" stroke-width="2.5"/>
      <path d="M46 28 L60 20 L74 28 L68 42 L60 36 L52 42 Z" fill="${ink}" stroke="none" opacity="0.88"/>
      <path d="M10 92 Q25 84 40 92 T70 92 T100 92 T112 92" fill="none" stroke-width="4"/>
      <path d="M18 102 Q34 95 50 102 T82 102 T104 102" fill="none" stroke-width="3" opacity="0.72"/>
    `);
  }
  if (kind === "ziggurat") {
    // Chogha Zanbil stepped Elamite ziggurat + blazing Martell-inspired sun rays
    return wrap(`
      <circle cx="60" cy="30" r="14" stroke="none"/>
      <path d="M60 4 L64 15 L56 15 Z M82 14 L76 24 L71 19 Z M38 14 L49 19 L44 24 Z M88 30 L77 34 L77 26 Z M32 30 L43 26 L43 34 Z" stroke="none"/>
      <rect x="14" y="76" width="92" height="16" rx="1"/>
      <rect x="24" y="61" width="72" height="15" rx="1"/>
      <rect x="35" y="48" width="50" height="13" rx="1"/>
      <rect x="46" y="38" width="28" height="10" rx="1"/>
      <path d="M52 92 V74 H68 V92 Z" fill="${ink}" stroke="none"/>
      <path d="M12 99 Q60 107 108 99" fill="none" stroke-width="3.5"/>
    `);
  }
  if (kind === "dhow") {
    // Persian Gulf iconic lateen dhow sail ship + crown waves
    return wrap(`
      <path d="M56 14 L56 76" fill="none" stroke-width="4.5"/>
      <path d="M56 16 L102 68 Q74 66 56 70 Z" stroke-width="2"/>
      <path d="M52 24 L24 66 Q40 62 52 68 Z" fill-opacity="0.88" stroke-width="2"/>
      <path d="M16 74 H104 L92 90 H28 Z" stroke-width="2"/>
      <path d="M10 98 Q26 90 42 98 T74 98 T110 98" fill="none" stroke-width="4"/>
      <path d="M20 106 Q40 100 60 106 T100 106" fill="none" stroke-width="2.5" opacity="0.72"/>
    `);
  }
  if (kind === "hormoz") {
    // Hormoz circular citadel + arched gate + wing/wave crest (Arryn royal homage)
    return wrap(`
      <circle cx="60" cy="54" r="42" fill="none" stroke-width="4.5"/>
      <path d="M28 74 V42 H38 V50 H49 V36 H71 V50 H82 V42 H92 V74 Z" stroke-width="2"/>
      <path d="M50 74 V56 A10 10 0 0 1 70 56 V74 Z" fill="${ink}" stroke="none"/>
      <path d="M22 82 Q41 75 60 82 T98 82" fill="none" stroke-width="3.8"/>
      <path d="M32 90 Q46 85 60 90 T88 90" fill="none" stroke-width="2.8" opacity="0.8"/>
    `);
  }
  if (kind === "avicenna") {
    // Hamedan Avicenna conical ribbed tower (Lannister regal gold crest)
    return wrap(`
      <polygon points="60,8 48,54 72,54" stroke-width="2"/>
      <line x1="60" y1="8" x2="60" y2="54" stroke="${ink}" stroke-width="1.8" opacity="0.7"/>
      <path d="M36 54 H84 L80 86 H40 Z" stroke-width="2"/>
      <line x1="48" y1="54" x2="48" y2="86" stroke="${ink}" stroke-width="2"/>
      <line x1="60" y1="54" x2="60" y2="86" stroke="${ink}" stroke-width="2"/>
      <line x1="72" y1="54" x2="72" y2="86" stroke="${ink}" stroke-width="2"/>
      <rect x="24" y="84" width="72" height="10" rx="1"/>
      <path d="M16 101 Q60 108 104 101" fill="none" stroke-width="3"/>
    `);
  }
  if (kind === "semnan") {
    // Bastam historical tower / Persian caravanserai portal + Silk Road desert star
    return wrap(`
      <path d="M22 92 V42 L60 16 L98 42 V92 Z" stroke-width="2.5"/>
      <path d="M40 92 V56 Q40 34 60 28 Q80 34 80 56 V92 Z" fill="${ink}" stroke="none"/>
      <path d="M60 44 L64 56 L76 56 L66 63 L70 75 L60 67 L50 75 L54 63 L44 56 L56 56 Z" stroke="none"/>
      <path d="M12 97 Q60 106 108 97" fill="none" stroke-width="3.5"/>
    `);
  }
  if (kind === "alborz") {
    // Alborz sharp snow ridge + iconic Karaj/Amir Kabir arch dam silhouette
    return wrap(`
      <path d="M10 66 L36 22 L54 46 L72 16 L90 44 L110 66 Z" stroke-width="2.2"/>
      <path d="M72 16 L80 34 L72 29 L64 36 Z" fill="${ink}" stroke="none" opacity="0.85"/>
      <path d="M18 68 Q60 98 102 68 L102 92 Q60 108 18 92 Z" fill-opacity="0.92" stroke-width="2"/>
      <path d="M26 78 Q60 100 94 78" fill="none" stroke="${ink}" stroke-width="2.5" opacity="0.8"/>
    `);
  }
  if (kind === "markazi") {
    // Arak historical arched dome + sunburst industrial heritage ring
    return wrap(`
      <circle cx="60" cy="48" r="36" fill="none" stroke-width="3.5" stroke-dasharray="10 6"/>
      <path d="M36 86 V54 Q36 30 60 22 Q84 30 84 54 V86 Z" stroke-width="2.2"/>
      <path d="M48 86 V62 A12 12 0 0 1 72 62 V86 Z" fill="${ink}" stroke="none"/>
      <rect x="20" y="86" width="80" height="8" rx="1"/>
      <path d="M16 101 Q60 108 104 101" fill="none" stroke-width="3"/>
    `);
  }
  if (kind === "zanjan") {
    // Soltaniyeh iconic turquoise egg dome + twin flanking minarets
    return wrap(`
      <rect x="20" y="34" width="10" height="58" rx="2"/>
      <rect x="90" y="34" width="10" height="58" rx="2"/>
      <circle cx="25" cy="30" r="4" stroke="none"/>
      <circle cx="95" cy="30" r="4" stroke="none"/>
      <path d="M34 62 Q34 18 60 12 Q86 18 86 62 Z" stroke-width="2.2"/>
      <path d="M44 62 Q44 30 60 24 Q76 30 76 62 Z" fill="${ink}" stroke="none" opacity="0.35"/>
      <rect x="30" y="62" width="60" height="30" rx="2"/>
      <path d="M48 92 V74 A12 12 0 0 1 72 74 V92 Z" fill="${ink}" stroke="none"/>
      <path d="M12 98 Q60 106 108 98" fill="none" stroke-width="3.2"/>
    `);
  }
  if (kind === "sistan") {
    // Shahr-e Sukhteh solar disk + desert fortress portal (Martell desert homage)
    return wrap(`
      <circle cx="60" cy="34" r="18" fill="none" stroke-width="3.5"/>
      <circle cx="60" cy="34" r="8" stroke="none"/>
      <path d="M60 6 V14 M60 54 V62 M32 34 H40 M80 34 H88 M40 14 L46 20 M80 14 L74 20 M40 54 L46 48 M80 54 L74 48" stroke-width="3"/>
      <path d="M18 92 V64 H32 V72 H46 V60 H74 V72 H88 V64 H102 V92 Z" stroke-width="2"/>
      <path d="M50 92 V76 A10 10 0 0 1 70 76 V92 Z" fill="${ink}" stroke="none"/>
      <path d="M10 99 Q60 106 110 99" fill="none" stroke-width="3.2"/>
    `);
  }
  if (kind === "ilam") {
    // Zagros oak branch/crown + Vali Castle arch
    return wrap(`
      <path d="M60 14 C78 24 88 42 78 58 C72 68 64 66 60 60 C56 66 48 68 42 58 C32 42 42 24 60 14 Z" stroke-width="2.2"/>
      <path d="M60 22 V62" fill="none" stroke="${ink}" stroke-width="2.6"/>
      <path d="M24 92 V68 H96 V92 Z" stroke-width="2"/>
      <path d="M46 92 V76 A14 14 0 0 1 74 76 V92 Z" fill="${ink}" stroke="none"/>
      <path d="M14 99 Q60 107 106 99" fill="none" stroke-width="3.2"/>
    `);
  }
  if (kind === "tehran") {
    // Azadi Tower iconic inverted-Y sweeping arch silhouette
    return wrap(`
      <path d="M14 92 Q42 86 46 22 H74 Q78 86 106 92 Z" stroke-width="2"/>
      <path d="M40 92 V68 A20 22 0 0 1 80 68 V92 Z" fill="${ink}" stroke="none"/>
      <path d="M52 52 Q60 36 68 52 L64 60 H56 Z" fill="${ink}" stroke="none" opacity="0.85"/>
      <rect x="46" y="14" width="28" height="8" rx="1"/>
      <path d="M10 98 Q60 106 110 98" fill="none" stroke-width="3.2"/>
    `);
  }
  if (kind === "isfahan") {
    // Naqsh-e Jahan / Sheikh Lotfollah dome + Si-o-se-pol triple bridge arches
    return wrap(`
      <path d="M36 56 Q36 16 60 10 Q84 16 84 56 Z" stroke-width="2.2"/>
      <path d="M46 56 Q46 28 60 22 Q74 28 74 56 Z" fill="${ink}" stroke="none" opacity="0.32"/>
      <rect x="14" y="56" width="92" height="34" rx="2"/>
      <path d="M22 90 V74 A10 10 0 0 1 42 74 V90 Z M50 90 V70 A10 12 0 0 1 70 70 V90 Z M78 90 V74 A10 10 0 0 1 98 74 V90 Z" fill="${ink}" stroke="none"/>
      <path d="M10 97 Q35 92 60 97 T110 97" fill="none" stroke-width="3.2"/>
    `);
  }
  if (kind === "fars") {
    // Persepolis Achaemenid column capital + crown sunburst
    return wrap(`
      <circle cx="60" cy="24" r="10" stroke="none"/>
      <path d="M16 40 Q32 22 48 34 L60 44 L72 34 Q88 22 104 40 L86 52 H34 Z" stroke-width="2.2"/>
      <rect x="44" y="52" width="32" height="36" rx="1"/>
      <line x1="52" y1="52" x2="52" y2="88" stroke="${ink}" stroke-width="2"/>
      <line x1="60" y1="52" x2="60" y2="88" stroke="${ink}" stroke-width="2"/>
      <line x1="68" y1="52" x2="68" y2="88" stroke="${ink}" stroke-width="2"/>
      <rect x="28" y="88" width="64" height="8" rx="1"/>
      <path d="M12 102 Q60 108 108 102" fill="none" stroke-width="3.2"/>
    `);
  }
  if (kind === "yazd") {
    // Iconic Yazd Badgir (windcatcher tower) + desert sun arc
    return wrap(`
      <path d="M22 40 A42 42 0 0 1 98 40" fill="none" stroke-width="3.2" stroke-dasharray="6 5" opacity="0.65"/>
      <rect x="38" y="22" width="44" height="58" rx="2"/>
      <line x1="47" y1="28" x2="47" y2="60" stroke="${ink}" stroke-width="3.4"/>
      <line x1="56" y1="28" x2="56" y2="60" stroke="${ink}" stroke-width="3.4"/>
      <line x1="64" y1="28" x2="64" y2="60" stroke="${ink}" stroke-width="3.4"/>
      <line x1="73" y1="28" x2="73" y2="60" stroke="${ink}" stroke-width="3.4"/>
      <path d="M18 80 H102 V92 H18 Z" stroke-width="2"/>
      <path d="M50 92 V74 A10 10 0 0 1 70 74 V92 Z" fill="${ink}" stroke="none"/>
      <path d="M12 99 Q60 106 108 99" fill="none" stroke-width="3"/>
    `);
  }
  if (kind === "razavi") {
    // Iconic Mashhad Golden Dome + twin tall minarets + iwan arch
    return wrap(`
      <rect x="18" y="20" width="9" height="72" rx="2"/>
      <rect x="93" y="20" width="9" height="72" rx="2"/>
      <circle cx="22.5" cy="15" r="4.5" stroke="none"/>
      <circle cx="97.5" cy="15" r="4.5" stroke="none"/>
      <path d="M35 58 Q35 20 60 12 Q85 20 85 58 Z" stroke-width="2.2"/>
      <path d="M46 58 Q46 32 60 25 Q74 32 74 58 Z" fill="${ink}" stroke="none" opacity="0.28"/>
      <rect x="30" y="58" width="60" height="34" rx="2"/>
      <path d="M48 92 V70 A12 12 0 0 1 72 70 V92 Z" fill="${ink}" stroke="none"/>
      <path d="M12 98 Q60 106 108 98" fill="none" stroke-width="3.2"/>
    `);
  }
  if (kind === "kerman") {
    // Arg-e Bam stepped adobe citadel + crenelated fortress walls
    return wrap(`
      <rect x="44" y="20" width="32" height="22" rx="1"/>
      <path d="M44 20 H50 V15 H55 V20 H65 V15 H70 V20 H76" stroke-width="2.2"/>
      <rect x="28" y="42" width="64" height="24" rx="1"/>
      <path d="M28 42 H34 V36 H40 V42 H80 V36 H86 V42 H92" stroke-width="2.2"/>
      <rect x="14" y="66" width="92" height="26" rx="1"/>
      <path d="M48 92 V72 A12 12 0 0 1 72 72 V92 Z" fill="${ink}" stroke="none"/>
      <path d="M54 42 V58 M66 42 V58" stroke="${ink}" stroke-width="3"/>
      <path d="M10 99 Q60 106 110 99" fill="none" stroke-width="3.2"/>
    `);
  }
  if (kind === "east_az") {
    // Arg-e Alishah monumental arched brick portal + Mount Sahand crest
    return wrap(`
      <path d="M12 88 L36 32 L54 54 L66 42 L90 88 Z" fill="none" stroke-width="2.2" opacity="0.4"/>
      <rect x="24" y="26" width="72" height="66" rx="2"/>
      <path d="M40 92 V56 A20 22 0 0 1 80 56 V92 Z" fill="${ink}" stroke="none"/>
      <rect x="20" y="20" width="80" height="8" rx="1"/>
      <path d="M12 98 Q60 106 108 98" fill="none" stroke-width="3.2"/>
    `);
  }
  if (kind === "gilan") {
    // Stepped Masuleh mountain village rooftops + Caspian wave & pine
    return wrap(`
      <polygon points="60,12 48,34 72,34" stroke-width="2"/>
      <rect x="24" y="42" width="72" height="16" rx="1"/>
      <rect x="36" y="46" width="10" height="8" fill="${ink}" stroke="none"/>
      <rect x="55" y="46" width="10" height="8" fill="${ink}" stroke="none"/>
      <rect x="74" y="46" width="10" height="8" fill="${ink}" stroke="none"/>
      <rect x="16" y="60" width="88" height="22" rx="1"/>
      <rect x="26" y="66" width="12" height="10" fill="${ink}" stroke="none"/>
      <rect x="54" y="66" width="12" height="10" fill="${ink}" stroke="none"/>
      <rect x="82" y="66" width="12" height="10" fill="${ink}" stroke="none"/>
      <path d="M10 92 Q25 84 40 92 T70 92 T110 92" fill="none" stroke-width="3.4"/>
      <path d="M14 102 Q34 96 60 102 T106 102" fill="none" stroke-width="2.4" opacity="0.7"/>
    `);
  }
  if (kind === "lorestan") {
    // Falak-ol-Aflak hilltop castle with twin round towers & Zagros ridge
    return wrap(`
      <path d="M12 94 L30 68 L90 68 L108 94 Z" stroke-width="2" opacity="0.55"/>
      <rect x="24" y="24" width="18" height="48" rx="2"/>
      <rect x="78" y="24" width="18" height="48" rx="2"/>
      <path d="M24 24 H30 V18 H36 V24 H42 M78 24 H84 V18 H90 V24 H96" stroke-width="2"/>
      <rect x="42" y="34" width="36" height="38" rx="1"/>
      <path d="M52 72 V54 A8 8 0 0 1 68 54 V72 Z" fill="${ink}" stroke="none"/>
      <path d="M12 98 Q60 106 108 98" fill="none" stroke-width="3.2"/>
    `);
  }
  if (kind === "west_az") {
    // Qareh Kelisa (St. Thaddeus) faceted conical dome + Lake Urmia wave
    return wrap(`
      <polygon points="60,10 38,44 82,44" stroke-width="2.2"/>
      <line x1="60" y1="10" x2="50" y2="44" stroke="${ink}" stroke-width="1.8"/>
      <line x1="60" y1="10" x2="60" y2="44" stroke="${ink}" stroke-width="1.8"/>
      <line x1="60" y1="10" x2="70" y2="44" stroke="${ink}" stroke-width="1.8"/>
      <rect x="38" y="44" width="44" height="14" rx="1"/>
      <rect x="24" y="58" width="72" height="26" rx="1"/>
      <path d="M50 84 V66 A10 10 0 0 1 70 66 V84 Z" fill="${ink}" stroke="none"/>
      <path d="M12 94 Q32 87 60 94 T108 94" fill="none" stroke-width="3.4"/>
      <path d="M18 103 Q42 97 66 103 T102 103" fill="none" stroke-width="2.4" opacity="0.65"/>
    `);
  }
  if (kind === "golestan") {
    // Gonbad-e Qabus iconic towering fluted brick spire + Turkmen desert sun
    return wrap(`
      <polygon points="60,10 42,30 78,30" stroke-width="2.2"/>
      <rect x="44" y="30" width="32" height="60" rx="1"/>
      <line x1="51" y1="30" x2="51" y2="90" stroke="${ink}" stroke-width="2"/>
      <line x1="60" y1="30" x2="60" y2="90" stroke="${ink}" stroke-width="2"/>
      <line x1="69" y1="30" x2="69" y2="90" stroke="${ink}" stroke-width="2"/>
      <path d="M54 90 V76 A6 6 0 0 1 66 76 V90 Z" fill="${ink}" stroke="none"/>
      <path d="M22 90 H98 V96 H22 Z" stroke-width="2"/>
      <path d="M12 102 Q60 108 108 102" fill="none" stroke-width="3"/>
    `);
  }
  if (kind === "south_kh") {
    // Birjand Citadel / Akbariyeh Pavilion + saffron desert sun rays
    return wrap(`
      <path d="M22 36 A38 38 0 0 1 98 36" fill="none" stroke-width="2.6" stroke-dasharray="5 5" opacity="0.6"/>
      <polygon points="60,16 32,42 88,42" stroke-width="2"/>
      <rect x="24" y="42" width="72" height="44" rx="2"/>
      <path d="M36 86 V62 A8 8 0 0 1 52 62 V86 Z M68 86 V62 A8 8 0 0 1 84 62 V86 Z" fill="${ink}" stroke="none"/>
      <rect x="16" y="86" width="88" height="8" rx="1"/>
      <path d="M12 102 Q60 108 108 102" fill="none" stroke-width="3.2"/>
    `);
  }
  if (kind === "qazvin") {
    // Chehel Sotun Qazvin Pavilion + Alamut mountain peak crest
    return wrap(`
      <path d="M10 88 L38 22 L60 50 L82 26 L110 88 Z" fill="none" stroke-width="2.4" opacity="0.38"/>
      <rect x="26" y="34" width="68" height="10" rx="1"/>
      <rect x="30" y="44" width="60" height="42" rx="1"/>
      <path d="M40 86 V58 A6 6 0 0 1 52 58 V86 Z M68 86 V58 A6 6 0 0 1 80 58 V86 Z" fill="${ink}" stroke="none"/>
      <rect x="22" y="86" width="76" height="8" rx="1"/>
      <path d="M12 101 Q60 107 108 101" fill="none" stroke-width="3"/>
    `);
  }
  if (kind === "chb") {
    // Pol-e Zaman Khan twin river arches + towering Zard Kuh Zagros snowpeak
    return wrap(`
      <path d="M14 66 L42 18 L60 40 L78 16 L106 66 Z" stroke-width="2.2" opacity="0.45"/>
      <rect x="14" y="62" width="92" height="24" rx="2"/>
      <path d="M24 86 V72 A12 12 0 0 1 48 72 V86 Z M72 86 V72 A12 12 0 0 1 96 72 V86 Z" fill="${ink}" stroke="none"/>
      <path d="M10 94 Q32 87 60 94 T110 94" fill="none" stroke-width="3.2"/>
      <path d="M18 103 Q44 97 68 103 T102 103" fill="none" stroke-width="2.2" opacity="0.68"/>
    `);
  }
  if (kind === "kba") {
    // Mount Dena jagged peaks + cascading Yasuj waterfall
    return wrap(`
      <path d="M12 76 L34 22 L52 50 L68 16 L88 46 L108 76 Z" stroke-width="2.4"/>
      <path d="M56 50 Q60 72 52 94" fill="none" stroke="${ink}" stroke-width="4.5" opacity="0.88"/>
      <path d="M64 46 Q68 70 68 94" fill="none" stroke="${ink}" stroke-width="4.5" opacity="0.88"/>
      <path d="M14 96 Q38 89 60 96 T106 96" fill="none" stroke-width="3.2"/>
      <path d="M22 104 Q52 98 98 104" fill="none" stroke-width="2.2" opacity="0.65"/>
    `);
  }
  if (kind === "qom") {
    // Iconic Qom Golden Shrine dome + twin slender minarets + arched iwan
    return wrap(`
      <rect x="20" y="18" width="8" height="72" rx="2"/>
      <rect x="92" y="18" width="8" height="72" rx="2"/>
      <circle cx="24" cy="13" r="4" stroke="none"/>
      <circle cx="96" cy="13" r="4" stroke="none"/>
      <path d="M36 56 Q36 22 60 12 Q84 22 84 56 Z" stroke-width="2.2"/>
      <rect x="30" y="56" width="60" height="34" rx="2"/>
      <path d="M46 90 V68 A14 14 0 0 1 74 68 V90 Z" fill="${ink}" stroke="none"/>
      <path d="M12 98 Q60 106 108 98" fill="none" stroke-width="3.2"/>
    `);
  }
  if (kind === "north_kh") {
    // Mofakham Mirror House octagonal pavilion + Aladagh rolling mountains
    return wrap(`
      <path d="M10 88 L36 38 L60 56 L84 34 L110 88 Z" fill="none" stroke-width="2" opacity="0.36"/>
      <polygon points="60,16 32,36 88,36" stroke-width="2.2"/>
      <rect x="26" y="36" width="68" height="50" rx="2"/>
      <path d="M38 86 V54 A7 7 0 0 1 52 54 V86 Z M68 86 V54 A7 7 0 0 1 82 54 V86 Z" fill="${ink}" stroke="none"/>
      <rect x="20" y="86" width="80" height="7" rx="1"/>
      <path d="M12 101 Q60 107 108 101" fill="none" stroke-width="3"/>
    `);
  }
  if (kind === "kurdistan") {
    // Khosrowabad Mansion / Abidar peaks + twin cypress archway
    return wrap(`
      <path d="M12 80 L40 24 L62 52 L84 20 L108 80 Z" fill="none" stroke-width="2.4" opacity="0.4"/>
      <rect x="24" y="38" width="72" height="48" rx="2"/>
      <path d="M38 38 Q60 14 82 38 Z" stroke-width="2.2"/>
      <path d="M46 86 V58 A14 14 0 0 1 74 58 V86 Z" fill="${ink}" stroke="none"/>
      <path d="M14 94 H106" stroke-width="3"/>
      <path d="M18 102 Q60 108 102 102" fill="none" stroke-width="2.6"/>
    `);
  }
  if (kind === "kermanshah") {
    // Taq-e Bostan monumental carved rock arch + Mount Bisotun cliff silhouette
    return wrap(`
      <path d="M10 92 L24 28 L46 16 H74 L96 28 L110 92 Z" stroke-width="2.2" opacity="0.45"/>
      <rect x="24" y="28" width="72" height="64" rx="2"/>
      <path d="M38 92 V56 A22 24 0 0 1 82 56 V92 Z" fill="${ink}" stroke="none"/>
      <path d="M38 56 Q60 28 82 56" fill="none" stroke="${ink}" stroke-width="2.6" opacity="0.5"/>
      <circle cx="60" cy="40" r="4" fill="${ink}" stroke="none"/>
      <path d="M12 98 Q60 106 108 98" fill="none" stroke-width="3.2"/>
    `);
  }
  // sabalan: Twin snowy volcanic peak + Sheikh Safi turquoise dome silhouette
  return wrap(`
    <path d="M10 86 L34 38 L52 54 L60 22 L72 52 L88 36 L110 86 Z" stroke-width="2.5"/>
    <path d="M60 22 L66 42 L60 37 L55 43 Z" fill="${ink}" stroke="none" opacity="0.85"/>
    <path d="M44 86 V70 A16 18 0 0 1 76 70 V86 Z" fill="${ink}" stroke="${color}" stroke-width="2.5"/>
    <path d="M53 86 V75 A7 7 0 0 1 67 75 V86 Z" fill="${color}" stroke="none"/>
    <path d="M14 95 Q60 104 106 95" fill="none" stroke-width="3.5"/>
  `);
}

/* ============ GAME OF THRONES BATTLE-TORN BANNER (EXACT REFERENCE SHAPE!) ============ */
// Normalized 0..100 x 0..100 coordinates for the iconic flame-ripped black bottom border sweeping up the sides!
function gotBannerShapes(xL, yTop, bw, bh) {
  const sx = (u) => +(xL + (u / 100) * bw).toFixed(1);
  const sy = (v) => +(yTop + (v / 100) * bh).toFixed(1);

  // Outer silhouette (straight rectangular sides + dramatic jagged burnt-flame center point!)
  const outer = `M${sx(0)} ${sy(0)} H${sx(100)} V${sy(88)} ` +
    `L${sx(95)} ${sy(91)} L${sx(92)} ${sy(87)} L${sx(86)} ${sy(93)} L${sx(81)} ${sy(89)} ` +
    `L${sx(74)} ${sy(95)} L${sx(68)} ${sy(92)} L${sx(60)} ${sy(97)} L${sx(54)} ${sy(95)} ` +
    `L${sx(50)} ${sy(100)} L${sx(46)} ${sy(95)} L${sx(40)} ${sy(97)} L${sx(32)} ${sy(92)} ` +
    `L${sx(26)} ${sy(95)} L${sx(19)} ${sy(89)} L${sx(14)} ${sy(93)} L${sx(8)} ${sy(87)} L${sx(5)} ${sy(91)} L${sx(0)} ${sy(88)} Z`;

  // Smooth organic battle-flame tongues sweeping up from bottom & lower corners (zero floating geometric triangles!)
  const inner = `M${sx(6.5)} ${sy(6.2)} H${sx(93.5)} V${sy(58)} ` +
    // Right flame sweep (organic curving S-waves inspired by the GoT reference banners)
    `C${sx(91)} ${sy(61)} ${sx(86)} ${sy(61)} ${sx(88.5)} ${sy(65)} ` +
    `C${sx(90)} ${sy(67.5)} ${sx(84)} ${sy(67.5)} ${sx(84.5)} ${sy(71)} ` +
    `C${sx(85)} ${sy(74)} ${sx(78)} ${sy(73)} ${sx(77.5)} ${sy(77)} ` +
    `C${sx(77)} ${sy(80.5)} ${sx(70)} ${sy(77.5)} ${sx(68.5)} ${sy(82)} ` +
    `C${sx(67)} ${sy(86)} ${sx(60)} ${sy(82)} ${sx(58.5)} ${sy(87)} ` +
    `C${sx(57)} ${sy(90)} ${sx(53)} ${sy(89)} ${sx(50)} ${sy(93)} ` +
    // Left flame sweep (balanced organic curve with slight natural asymmetry)
    `C${sx(47)} ${sy(89)} ${sx(43)} ${sy(90)} ${sx(41.5)} ${sy(86.5)} ` +
    `C${sx(40)} ${sy(82)} ${sx(33)} ${sy(85.5)} ${sx(31.5)} ${sy(81.5)} ` +
    `C${sx(30)} ${sy(77.5)} ${sx(23)} ${sy(80)} ${sx(22)} ${sy(76.5)} ` +
    `C${sx(21)} ${sy(73)} ${sx(15)} ${sy(74)} ${sx(15.5)} ${sy(70.5)} ` +
    `C${sx(16)} ${sy(67)} ${sx(10)} ${sy(67.5)} ${sx(11.5)} ${sy(64.5)} ` +
    `C${sx(14)} ${sy(61)} ${sx(9)} ${sy(61)} ${sx(6.5)} ${sy(58)} Z`;

  // Subtle curved scorch wisps strictly inside the lower 25% flame zone (never near text!)
  const flecks = [
    `M${sx(34)} ${sy(80)} Q${sx(36)} ${sy(75.5)} ${sx(39)} ${sy(77.5)} Q${sx(36.5)} ${sy(79.5)} ${sx(34)} ${sy(80)} Z`,
    `M${sx(66)} ${sy(79)} Q${sx(64)} ${sy(74.5)} ${sx(61)} ${sy(77)} Q${sx(63.5)} ${sy(79)} ${sx(66)} ${sy(79)} Z`,
  ];

  // Open-bottom inner accent border (top + sides fading smoothly above the flames — NO horizontal cut line!)
  const trimPath = `M${sx(9.5)} ${sy(57)} V${sy(9)} H${sx(90.5)} V${sy(57)}`;

  return { outer, inner, flecks: flecks.join(" "), licks: "", trimPath };
}

function houseBanner(cx, topY, bw, bh, p, id, fontScale = 1) {
  const xL = cx - bw / 2;
  const shapes = gotBannerShapes(xL, topY, bw, bh);
  const clipId = `clip_${id}`;

  // Typography placement INSIDE the clean upper 62% colored cloth zone!
  const faSize = Math.round((p.fa.length > 14 ? 30 : p.fa.length > 8 ? 42 : 52) * fontScale);
  const enLines = String(p.en).split("\n");
  const maxEnLen = Math.max(...enLines.map((s) => s.length));
  const enSize = Math.round((enLines.length > 1 ? (maxEnLen > 10 ? 19 : 22) : maxEnLen > 9 ? 23 : maxEnLen > 7 ? 26 : 29) * fontScale);
  const sigilY = topY + Math.round(bh * 0.24);
  const faY = topY + Math.round(bh * 0.49);
  const divY = faY + Math.round(16 * fontScale);
  const enY = divY + Math.round((enLines.length > 1 ? 26 : 33) * fontScale);
  const enBlock = enLines.map((ln, idx) =>
    warEnText(cx, enY + idx * Math.round(enSize * 1.15), ln, { size: enSize, color: p.ink, strokeColor: p.textShadow ? "#000000" : null, ls: Math.max(1.0, +(1.8 * fontScale).toFixed(1)) })
  ).join("");

  const barH = Math.max(10, Math.round(bh * 0.036));
  const grommetR = Math.max(3.5, Math.round(bw * 0.015));

  return `
  <defs>
    <clipPath id="${clipId}"><path d="${shapes.inner}"/></clipPath>
  </defs>
  <g filter="url(#banSh_${id})">
    <!-- Subtle outer rim halo separating black border from dark battlefield -->
    <path d="${shapes.outer}" fill="#05070a" stroke="${p.accent}" stroke-width="1.4" stroke-opacity="0.38" stroke-linejoin="round"/>
    <!-- Colored medieval house banner interior clipped inside the burnt-flame border -->
    <g clip-path="url(#${clipId})">
      <rect x="${xL}" y="${topY}" width="${bw}" height="${bh}" fill="url(#bGrad_${id})"/>
      <rect x="${xL}" y="${topY}" width="${bw}" height="${bh}" fill="url(#fold_${id})" opacity="0.52"/>
      <rect x="${xL}" y="${topY}" width="${bw}" height="${bh}" fill="url(#weave_${id})" opacity="0.55"/>
      <!-- Subtle open-bottom accent trim fading seamlessly above the burnt flames -->
      <path d="${shapes.trimPath}" fill="none" stroke="${p.accent}" stroke-width="1.5" stroke-opacity="0.46"/>
    </g>
    <!-- Curved flame wisps tucked strictly in lower flame zone -->
    <path d="${shapes.flecks}" fill="#05070a"/>
    <!-- Solid matte-black top rod sleeve & brass/silver grommets (exact GoT merch look!) -->
    <rect x="${xL - 6}" y="${topY - Math.round(barH * 0.28)}" width="${bw + 12}" height="${barH}" rx="4" fill="#090b10" stroke="#334155" stroke-width="1.2"/>
    <circle cx="${xL + Math.round(bw * 0.07)}" cy="${topY + Math.round(barH * 0.22)}" r="${grommetR}" fill="#0a0d14" stroke="#cbd5e1" stroke-width="1.8"/>
    <circle cx="${xL + Math.round(bw * 0.93)}" cy="${topY + Math.round(barH * 0.22)}" r="${grommetR}" fill="#0a0d14" stroke="#cbd5e1" stroke-width="1.8"/>
    <circle cx="${cx}" cy="${topY + Math.round(barH * 0.22)}" r="${Math.max(2.5, grommetR * 0.7)}" fill="${p.accent}" opacity="0.85"/>
    <!-- Heraldic crest watermark inside upper field -->
    ${sigilCrest(p.sigil, cx, sigilY, Math.round(bw * 0.42), p.accent, p.b1)}
    <!-- Province Name: BOLD PERSIAN + HEAVY WAR-BANNER CINZEL BLACK ENGLISH -->
    <g ${p.textShadow ? `filter="url(#txtSh_${id})"` : ""}>
      ${rtlText(cx, faY, p.fa, { size: faSize, weight: 900, color: p.ink, anchor: "middle" })}
      <line x1="${cx - bw * 0.28}" y1="${divY}" x2="${cx + bw * 0.28}" y2="${divY}" stroke="${p.accent}" stroke-width="2.4" opacity="0.92"/>
      <polygon points="${cx},${divY - 6} ${cx + 6},${divY} ${cx},${divY + 6} ${cx - 6},${divY}" fill="${p.accent}"/>
      ${enBlock}
    </g>
  </g>`;
}

function crossedBlades(cx, cy, len) {
  return `
  <g opacity="0.68" stroke="#e2e8f0" stroke-linecap="round" stroke-linejoin="round">
    <g transform="translate(${cx},${cy}) rotate(-42)">
      <path d="M-5.5 ${-len * 0.25} L0 ${-len} L5.5 ${-len * 0.25} L4.5 ${len * 0.42} L-4.5 ${len * 0.42} Z" fill="#94a3b8" stroke="#f8fafc" stroke-width="1.2"/>
      <line x1="0" y1="${-len * 0.85}" x2="0" y2="${len * 0.35}" stroke="#0f172a" stroke-width="1.5" opacity="0.55"/>
      <rect x="-19" y="${len * 0.42}" width="38" height="6.5" rx="2" fill="#f5c451" stroke="#78350f" stroke-width="1"/>
      <rect x="-4.5" y="${len * 0.48}" width="9" height="24" rx="2" fill="#1e293b" stroke="#cbd5e1" stroke-width="1"/>
      <circle cx="0" cy="${len * 0.48 + 27}" r="6.5" fill="#f5c451" stroke="#78350f" stroke-width="1"/>
    </g>
    <g transform="translate(${cx},${cy}) rotate(42)">
      <path d="M-5.5 ${-len * 0.25} L0 ${-len} L5.5 ${-len * 0.25} L4.5 ${len * 0.42} L-4.5 ${len * 0.42} Z" fill="#94a3b8" stroke="#f8fafc" stroke-width="1.2"/>
      <line x1="0" y1="${-len * 0.85}" x2="0" y2="${len * 0.35}" stroke="#0f172a" stroke-width="1.5" opacity="0.55"/>
      <rect x="-19" y="${len * 0.42}" width="38" height="6.5" rx="2" fill="#f5c451" stroke="#78350f" stroke-width="1"/>
      <rect x="-4.5" y="${len * 0.48}" width="9" height="24" rx="2" fill="#1e293b" stroke="#cbd5e1" stroke-width="1"/>
      <circle cx="0" cy="${len * 0.48 + 27}" r="6.5" fill="#f5c451" stroke="#78350f" stroke-width="1"/>
    </g>
  </g>`;
}

function battleDefs(id, W, H, m, isPoster) {
  const pA = m.provA, pB = m.provB;
  const cx = W / 2;
  const embers = [];
  for (let i = 0; i < (isPoster ? 52 : 24); i++) {
    const px = ((i * 211 + 59) % (W - 40)) + 20;
    const py = ((i * 149 + 37) % (H - 40)) + 20;
    const r = (i % 5 === 0) ? 2.8 : (i % 3 === 0) ? 1.8 : 1.1;
    const col = px >= cx ? m.glowA : m.glowB;
    embers.push(`<circle cx="${px}" cy="${py}" r="${r}" fill="${col}" fill-opacity="${((i % 4 + 2) * 0.13).toFixed(2)}"/>`);
  }
  return `<defs>
    <radialGradient id="gA_${id}" cx="82%" cy="38%" r="62%">
      <stop offset="0%" stop-color="${m.glowA}" stop-opacity="${isPoster ? 0.38 : 0.22}"/>
      <stop offset="58%" stop-color="${pA.b2}" stop-opacity="${isPoster ? 0.22 : 0.10}"/>
      <stop offset="100%" stop-color="#05070d" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="gB_${id}" cx="18%" cy="38%" r="62%">
      <stop offset="0%" stop-color="${m.glowB}" stop-opacity="${isPoster ? 0.36 : 0.20}"/>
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
    <linearGradient id="fold_A_${id}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.28"/>
      <stop offset="22%" stop-color="#ffffff" stop-opacity="0.16"/>
      <stop offset="52%" stop-color="#000000" stop-opacity="0.10"/>
      <stop offset="78%" stop-color="#ffffff" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.32"/>
    </linearGradient>
    <linearGradient id="fold_B_${id}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.28"/>
      <stop offset="22%" stop-color="#ffffff" stop-opacity="0.16"/>
      <stop offset="52%" stop-color="#000000" stop-opacity="0.10"/>
      <stop offset="78%" stop-color="#ffffff" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.32"/>
    </linearGradient>
    <pattern id="weave_A_${id}" width="6" height="6" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="6" y2="0" stroke="#000000" stroke-width="0.9" stroke-opacity="0.14"/>
      <line x1="0" y1="0" x2="0" y2="6" stroke="#ffffff" stroke-width="0.7" stroke-opacity="0.05"/>
    </pattern>
    <pattern id="weave_B_${id}" width="6" height="6" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="6" y2="0" stroke="#000000" stroke-width="0.9" stroke-opacity="0.14"/>
      <line x1="0" y1="0" x2="0" y2="6" stroke="#ffffff" stroke-width="0.7" stroke-opacity="0.05"/>
    </pattern>
    <pattern id="chain_${id}" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M20 0 L40 20 L20 40 L0 20 Z" fill="none" stroke="#ffffff" stroke-width="0.6" stroke-opacity="0.05"/>
    </pattern>
    <filter id="grain_${id}" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="2" stitchTiles="stitch" result="n"/>
      <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.06 0" in="n"/>
    </filter>
    <filter id="banSh_A_${id}" x="-15%" y="-10%" width="130%" height="130%">
      <feDropShadow dx="0" dy="14" stdDeviation="12" flood-color="#000000" flood-opacity="0.76"/>
    </filter>
    <filter id="banSh_B_${id}" x="-15%" y="-10%" width="130%" height="130%">
      <feDropShadow dx="0" dy="14" stdDeviation="12" flood-color="#000000" flood-opacity="0.76"/>
    </filter>
    <filter id="txtSh_A_${id}" x="-12%" y="-12%" width="124%" height="124%">
      <feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000000" flood-opacity="0.82"/>
    </filter>
    <filter id="txtSh_B_${id}" x="-12%" y="-12%" width="124%" height="124%">
      <feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000000" flood-opacity="0.82"/>
    </filter>
    <filter id="sh_${id}" x="-6%" y="-10%" width="112%" height="130%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#000000" flood-opacity="0.52"/>
    </filter>
    <filter id="vsGlow_${id}" x="-45%" y="-45%" width="190%" height="190%">
      <feGaussianBlur stdDeviation="8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <linearGradient id="vsMetal_${id}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="${m.glowB}"/>
      <stop offset="50%" stop-color="#fff8eb"/>
      <stop offset="100%" stop-color="${m.glowA}"/>
    </linearGradient>
    <radialGradient id="vig_${id}" cx="50%" cy="50%" r="74%">
      <stop offset="52%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="100%" stop-color="#020308" stop-opacity="0.74"/>
    </radialGradient>
  </defs>
  <rect width="${W}" height="${H}" fill="#07090f"/>
  <rect width="${W}" height="${H}" fill="url(#gA_${id})"/>
  <rect width="${W}" height="${H}" fill="url(#gB_${id})"/>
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
  <text x="${cx}" y="${cy + Math.round(r * 0.30)}" font-family="Cinzel, DejaVu Serif, serif" font-size="${Math.round(r * 0.84)}" font-weight="900" fill="url(#vsMetal_${id})" text-anchor="middle" letter-spacing="1.5">VS</text>`;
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

function renderPoster(m, logo, W, H, tag) {
  const id = `${m.id}_p_${tag}`;
  const cx = W / 2, cy = H / 2;
  const isLand = W > H, isShorts = H > 1600, isThumb = W === 600;
  const pad = isThumb ? 22 : 46;

  const badgeW = isThumb ? 210 : isShorts ? 390 : 330;
  const badgeH = isThumb ? 28 : 42;
  const badgeY = isThumb ? 16 : isShorts ? 84 : isLand ? 28 : 46;
  const pill = `
    <rect x="${cx - badgeW / 2}" y="${badgeY}" width="${badgeW}" height="${badgeH}" rx="${badgeH / 2}" fill="#0a0e18" fill-opacity="0.88" stroke="#f5c451" stroke-opacity="0.54" stroke-width="1.4"/>
    ${rtlText(cx, badgeY + Math.round(badgeH * 0.67), m.badge, { size: isThumb ? 12.5 : isShorts ? 20 : 16, weight: 800, color: "#fef3c7", anchor: "middle" })}`;

  let body = "";
  if (isLand) {
    const bw = isThumb ? 184 : 338;
    const bh = isThumb ? 310 : 505;
    const topY = isThumb ? 62 : 90;
    const offX = isThumb ? 172 : 344;
    const bladeLen = isThumb ? 115 : 225;
    const fSc = isThumb ? 0.56 : 1.04;
    body = `
      ${crossedBlades(cx, cy + (isThumb ? 6 : 12), bladeLen)}
      ${houseBanner(cx + offX, topY, bw, bh, m.provA, `A_${id}`, fSc)}
      ${houseBanner(cx - offX, topY, bw, bh, m.provB, `B_${id}`, fSc)}
      ${vsEmblem(cx, cy + (isThumb ? 2 : 6), isThumb ? 34 : 58, id)}`;
  } else {
    const bw = isShorts ? 364 : 356;
    const bh = isShorts ? 1020 : 790;
    const topY = isShorts ? 340 : 196;
    const offX = isShorts ? 278 : 272;
    const fSc = isShorts ? 1.15 : 1.08;
    body = `
      ${crossedBlades(cx, topY + bh * 0.44, isShorts ? 330 : 270)}
      ${houseBanner(cx + offX, topY, bw, bh, m.provA, `A_${id}`, fSc)}
      ${houseBanner(cx - offX, topY, bw, bh, m.provB, `B_${id}`, fSc)}
      ${vsEmblem(cx, topY + bh * 0.47, isShorts ? 60 : 54, id)}`;
  }

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  ${battleDefs(id, W, H, m, true)}${pill}${body}${footer(W, H, pad, logo, isThumb ? "سرزمین آریان" : "مقایسه رسمی در ۷ شاخص", isThumb)}</svg>`;
}

function renderStats(m, logo, W, H, tag) {
  const id = `${m.id}_s_${tag}`;
  const cx = W / 2;
  const isLand = W > H, isShorts = H > 1600, isThumb = W === 600;
  const pad = isThumb ? 22 : 44;
  const pA = m.provA, pB = m.provB;

  const winGreen = "#34d399";
  const winBar = "#10b981";
  const loseBar = "#334155";
  const loseText = "#cbd5e1";
  const cardBg = "#0c111d";
  const cardStroke = "#334155";

  if (isLand && !isThumb) {
    const head = `
    <rect x="${pad}" y="22" width="${W - pad * 2}" height="96" rx="20" fill="${cardBg}" fill-opacity="0.9" stroke="${cardStroke}" stroke-width="1.6" filter="url(#sh_${id})"/>
    ${rtlText(cx + 300, 64, pA.fa, { size: 34, weight: 900, color: "#fff8eb", anchor: "middle" })}
    ${warEnText(cx + 300, 96, pA.en, { size: 15.5, color: "#cbd5e1", ls: 2.4 })}
    ${rtlText(cx - 300, 64, pB.fa, { size: 34, weight: 900, color: "#fff8eb", anchor: "middle" })}
    ${warEnText(cx - 300, 96, pB.en, { size: 15.5, color: "#cbd5e1", ls: 2.4 })}
    ${vsEmblem(cx, 70, 32, id)}`;

    const centerW = 290, barMax = 240, rowH = 54, step = 64, startY = 142;
    const rows = m.metrics.map((mt, i) => {
      const y = startY + i * step, midY = y + rowH / 2;
      const winA = mt.a > mt.b, winB = mt.b > mt.a, tie = mt.a === mt.b;
      const maxV = Math.max(mt.a, mt.b) || 1;
      const wA = Math.max(20, Math.round((mt.a / maxV) * barMax));
      const wB = Math.max(20, Math.round((mt.b / maxV) * barMax));
      return `
      <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="${rowH}" rx="13" fill="${cardBg}" fill-opacity="0.88" stroke="${cardStroke}" stroke-width="1.3" filter="url(#sh_${id})"/>
      ${winA ? `<rect x="${W - pad - 7}" y="${y + 7}" width="7" height="${rowH - 14}" rx="3.5" fill="${winBar}"/>` : ""}
      ${winB ? `<rect x="${pad}" y="${y + 7}" width="7" height="${rowH - 14}" rx="3.5" fill="${winBar}"/>` : ""}
      <rect x="${cx - centerW / 2}" y="${y + 5}" width="${centerW}" height="${rowH - 10}" rx="9" fill="#131c2e" stroke="#475569" stroke-width="1"/>
      ${centeredIconLabel(cx, midY, mt.icon, mt.label, 21, 15.5, "#f8fafc", 800)}
      <rect x="${cx + centerW / 2 + 6}" y="${midY - 8}" width="${wA}" height="16" rx="8" fill="${winA ? winBar : tie ? "#64748b" : loseBar}" opacity="${winA ? 1 : 0.72}"/>
      <rect x="${cx - centerW / 2 - 6 - wB}" y="${midY - 8}" width="${wB}" height="16" rx="8" fill="${winB ? winBar : tie ? "#64748b" : loseBar}" opacity="${winB ? 1 : 0.72}"/>
      ${ltrText(W - pad - 54, midY + 8, fa(mt.aStr), { size: winA ? 25 : 21, weight: winA ? 900 : 700, color: winA ? winGreen : tie ? "#e2e8f0" : loseText, anchor: "end" })}
      ${winA ? checkDot(W - pad - 30, midY, 12) : ""}
      ${ltrText(pad + 54, midY + 8, fa(mt.bStr), { size: winB ? 25 : 21, weight: winB ? 900 : 700, color: winB ? winGreen : tie ? "#e2e8f0" : loseText, anchor: "start" })}
      ${winB ? checkDot(pad + 30, midY, 12) : ""}`;
    }).join("");

    return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
    ${battleDefs(id, W, H, m, false)}${head}${rows}${footer(W, H, pad, logo, m.source)}</svg>`;
  }

  if (isThumb) {
    const head = `
    <rect x="${pad}" y="18" width="${W - pad * 2}" height="74" rx="16" fill="${cardBg}" fill-opacity="0.9" stroke="${cardStroke}" stroke-width="1.4"/>
    ${rtlText(cx + 150, 54, pA.fa, { size: 22, weight: 900, color: "#fff8eb", anchor: "middle" })}
    ${warEnText(cx + 150, 76, pA.en, { size: 11, color: "#cbd5e1", ls: 1.4 })}
    ${rtlText(cx - 150, 54, pB.fa, { size: 22, weight: 900, color: "#fff8eb", anchor: "middle" })}
    ${warEnText(cx - 150, 76, pB.en, { size: 11, color: "#cbd5e1", ls: 1.4 })}
    ${vsEmblem(cx, 55, 22, id)}`;

    const rows = m.metrics.slice(0, 5).map((mt, i) => {
      const y = 108 + i * 56, midY = y + 23;
      const winA = mt.a > mt.b, winB = mt.b > mt.a, tie = mt.a === mt.b;
      return `
      <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="46" rx="10" fill="${cardBg}" fill-opacity="0.9" stroke="${cardStroke}" stroke-width="1.1"/>
      ${winA ? `<rect x="${W - pad - 6}" y="${y + 6}" width="6" height="34" rx="3" fill="${winBar}"/>` : ""}
      ${winB ? `<rect x="${pad}" y="${y + 6}" width="6" height="34" rx="3" fill="${winBar}"/>` : ""}
      ${rtlText(cx, midY + 5, mt.label, { size: 13.5, weight: 700, color: "#f8fafc", anchor: "middle" })}
      ${ltrText(W - pad - 34, midY + 7, fa(mt.aStr), { size: 20, weight: 900, color: winA ? winGreen : tie ? "#e2e8f0" : loseText, anchor: "end" })}
      ${ltrText(pad + 34, midY + 7, fa(mt.bStr), { size: 20, weight: 900, color: winB ? winGreen : tie ? "#e2e8f0" : loseText, anchor: "start" })}
      ${winA ? checkDot(W - pad - 19, midY, 8) : ""}
      ${winB ? checkDot(pad + 19, midY, 8) : ""}`;
    }).join("");

    return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
    ${battleDefs(id, W, H, m, false)}${head}${rows}${footer(W, H, pad, logo, "سرزمین آریان", true)}</svg>`;
  }

  // Vertical: Instagram (1080×1350) & Shorts (1080×1920)
  const badgeY = isShorts ? 72 : 36;
  const headY = isShorts ? 186 : 112;
  const headH = isShorts ? 168 : 138;
  const rowsTop = headY + headH + (isShorts ? 54 : 36);
  const availH = H - rowsTop - (isShorts ? 130 : 88);
  const step = Math.floor(availH / m.metrics.length);
  const rowH = Math.min(isShorts ? 166 : 122, step - 14);
  const barMax = 415;

  const head = `
  <rect x="${cx - 190}" y="${badgeY}" width="380" height="40" rx="20" fill="${cardBg}" fill-opacity="0.88" stroke="#f5c451" stroke-opacity="0.52" stroke-width="1.4"/>
  ${rtlText(cx, badgeY + 26, m.badge, { size: 16, weight: 800, color: "#fef3c7", anchor: "middle" })}

  <rect x="${pad}" y="${headY}" width="${W - pad * 2}" height="${headH}" rx="26" fill="${cardBg}" fill-opacity="0.9" stroke="${cardStroke}" stroke-width="1.8" filter="url(#sh_${id})"/>
  ${rtlText(cx + 265, headY + Math.round(headH * 0.46), pA.fa, { size: isShorts ? 48 : 40, weight: 900, color: "#fff8eb", anchor: "middle" })}
  ${warEnText(cx + 265, headY + Math.round(headH * 0.80), pA.en, { size: isShorts ? 20 : 17.5, color: "#cbd5e1", ls: 2.6 })}
  ${rtlText(cx - 265, headY + Math.round(headH * 0.46), pB.fa, { size: isShorts ? 48 : 40, weight: 900, color: "#fff8eb", anchor: "middle" })}
  ${warEnText(cx - 265, headY + Math.round(headH * 0.80), pB.en, { size: isShorts ? 20 : 17.5, color: "#cbd5e1", ls: 2.6 })}
  ${vsEmblem(cx, headY + headH / 2, isShorts ? 46 : 40, id)}`;

  const rows = m.metrics.map((mt, i) => {
    const y = rowsTop + i * step;
    const winA = mt.a > mt.b, winB = mt.b > mt.a, tie = mt.a === mt.b;
    const maxV = Math.max(mt.a, mt.b) || 1;
    const wA = Math.max(24, Math.round((mt.a / maxV) * barMax));
    const wB = Math.max(24, Math.round((mt.b / maxV) * barMax));
    const barY = y + rowH - (isShorts ? 38 : 30);
    return `
    <rect x="${pad}" y="${y}" width="${W - pad * 2}" height="${rowH}" rx="18" fill="${cardBg}" fill-opacity="0.88" stroke="${cardStroke}" stroke-width="1.4" filter="url(#sh_${id})"/>
    ${winA ? `<rect x="${W - pad - 8}" y="${y + 10}" width="8" height="${rowH - 20}" rx="4" fill="${winBar}"/>` : ""}
    ${winB ? `<rect x="${pad}" y="${y + 10}" width="8" height="${rowH - 20}" rx="4" fill="${winBar}"/>` : ""}
    ${centeredIconLabel(cx, y + (isShorts ? 50 : 40), mt.icon, mt.label, 25, isShorts ? 24 : 21, "#f8fafc", 800)}
    ${winA ? checkDot(W - pad - 38, y + (isShorts ? 50 : 40), 15) : ""}
    ${ltrText(W - pad - (winA ? 66 : 32), y + (isShorts ? 62 : 52), fa(mt.aStr), { size: winA ? (isShorts ? 42 : 36) : (isShorts ? 34 : 30), weight: winA ? 900 : 700, color: winA ? winGreen : tie ? "#e2e8f0" : loseText, anchor: "end" })}
    ${winB ? checkDot(pad + 38, y + (isShorts ? 50 : 40), 15) : ""}
    ${ltrText(pad + (winB ? 66 : 32), y + (isShorts ? 62 : 52), fa(mt.bStr), { size: winB ? (isShorts ? 42 : 36) : (isShorts ? 34 : 30), weight: winB ? 900 : 700, color: winB ? winGreen : tie ? "#e2e8f0" : loseText, anchor: "start" })}
    ${tie ? `<rect x="${cx - 34}" y="${barY - 26}" width="68" height="20" rx="10" fill="#1e293b" stroke="#64748b" stroke-width="1"/>${rtlText(cx, barY - 12, "تساوی", { size: 11.5, weight: 700, color: "#cbd5e1", anchor: "middle" })}` : ""}
    <line x1="${cx}" y1="${barY - 6}" x2="${cx}" y2="${barY + 20}" stroke="#ffffff" stroke-width="1.8" stroke-opacity="0.4"/>
    <rect x="${cx + 6}" y="${barY}" width="${wA}" height="15" rx="7.5" fill="${winA ? winBar : tie ? "#64748b" : loseBar}" opacity="${winA ? 1 : 0.72}"/>
    <rect x="${cx - 6 - wB}" y="${barY}" width="${wB}" height="15" rx="7.5" fill="${winB ? winBar : tie ? "#64748b" : loseBar}" opacity="${winB ? 1 : 0.72}"/>`;
  }).join("");

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  ${battleDefs(id, W, H, m, false)}${head}${rows}${footer(W, H, pad, logo, m.source)}</svg>`;
}

async function main() {
  const data = JSON.parse(fs.readFileSync(DATA_PATH, "utf-8"));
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

  const manifest = { series: data.series, batch: data.batch, style: "got_battle_torn_banners_v3", count: 0, budget_fails: [], items: [] };

  for (const m of data.matchups) {
    const files = { poster: {}, stats: {} };
    for (const kind of ["poster", "stats"]) {
      for (const s of SIZES) {
        const svg = kind === "poster" ? renderPoster(m, logo, s.w, s.h, s.key) : renderStats(m, logo, s.w, s.h, s.key);
        const outPath = path.join(OUT_DIR, `${m.id}-${kind}-${s.key}-${s.w}x${s.h}.webp`);
        await sharp(Buffer.from(svg), { density: 96 }).resize(s.w, s.h).webp({ quality: 84, effort: 5 }).toFile(outPath);
        const bytes = fs.statSync(outPath).size;
        const ok = bytes <= BUDGETS[s.key];
        if (!ok) manifest.budget_fails.push(`${m.id}-${kind}-${s.key}`);
        files[kind][s.key] = { path: path.relative(ROOT, outPath), width: s.w, height: s.h, bytes, ok };
        if (s.key !== "serp_thumb" || kind === "poster") {
          await sharp(outPath).png().toFile(path.join(PREVIEW_DIR, `${m.id}-${kind}-${s.key}.png`));
        }
        manifest.count++;
        console.log(`${m.id} ${kind} ${s.key} (${s.w}x${s.h}): ${(bytes / 1024).toFixed(1)} KB ${ok ? "OK" : "OVER"}`);
      }
    }
    manifest.items.push({ id: m.id, provA: m.provA.fa, provB: m.provB.fa, houseA: m.provA.house, houseB: m.provB.house, files });
  }

  fs.writeFileSync(path.join(OUT_DIR, "manifest.json"), JSON.stringify(manifest, null, 2));
  console.log(`\nDONE: ${manifest.count} WebPs rendered, budget_fails=${JSON.stringify(manifest.budget_fails)}`);
}

main().catch((e) => { console.error(e); process.exit(1); });

#!/usr/bin/env node
/**
 * Generate crisp v3 shareable county ranking cards (1080×1080 WebP).
 *
 * Design:
 * - Deep navy high-contrast background, white & amber typography.
 * - ZERO neon glow, ZERO red anywhere in the palette.
 * - Real 31-province Iran SVG vector silhouette from data/rankings-map.php
 *   with the county's province highlighted in clean amber.
 * - Phosphor-green radar grid double-layer ring gauge for SIS national rank.
 * - Large bottom cards: county rank within its province (sky-blue double ring)
 *   and national population rank (emerald-green double ring).
 * - Proportional ring fill strictly by rank (no percentage text inside rings).
 *
 * Usage:
 *   FONTCONFIG_FILE=/tmp/sa-fc.conf node tools/county-cards/generate.mjs
 *   (optional: --limit=10 or --slugs=gorgan,shiraz,tabriz,farahan)
 */

import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const sharpPath = fs.existsSync('/tmp/sh/node_modules/sharp')
  ? '/tmp/sh/node_modules/sharp'
  : 'sharp';
const sharp = require(sharpPath);

const ROOT = process.cwd();
const THEME_DIR = path.join(ROOT, 'wp-content/themes/sarzaminaryan-child');
const DATA_DIR = path.join(THEME_DIR, 'data');
const OUT_DIR = path.join(THEME_DIR, 'assets/img/county-cards');
const MANIFEST_PATH = path.join(DATA_DIR, 'county-cards-manifest.php');

// CLI flags
const args = Object.fromEntries(
  process.argv.slice(2).map((a) => {
    const [k, v = 'true'] = a.replace(/^--/, '').split('=');
    return [k, v];
  })
);
const filterSlugs = args.slugs ? new Set(args.slugs.split(',').map((s) => s.trim())) : null;
const limitCount = args.limit ? parseInt(args.limit, 10) : 0;
const webpQuality = args.quality ? parseInt(args.quality, 10) : 76;

const faNum = (v) => String(v).replace(/\d/g, (d) => '۰۱۲۳۴۵۶۷۸۹'[d]);
const faComma = (n) => faNum(Number(n).toLocaleString('en-US')).replace(/,/g, '٬');
const escXml = (s) =>
  String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');

// 1) Parse real 31-province SVG paths
const mapPhp = fs.readFileSync(path.join(DATA_DIR, 'rankings-map.php'), 'utf8');
const mapPaths = {};
for (const m of mapPhp.matchAll(/'([a-z0-9-]+)'\s*=>\s*'(M[^']+)'/g)) {
  mapPaths[m[1]] = m[2];
}
if (Object.keys(mapPaths).length < 31) {
  throw new Error(`Expected 31 province paths in rankings-map.php, got ${Object.keys(mapPaths).length}`);
}

// 2) Parse Persian province names & capital cities
const provPhp = fs.readFileSync(path.join(DATA_DIR, 'provinces.php'), 'utf8');
const provinces = {};
for (const m of provPhp.matchAll(
  /'slug'\s*=>\s*'([a-z0-9-]+)',\s*'name'\s*=>\s*'([^']+)',\s*'en'\s*=>\s*'[^']+',\s*'center'\s*=>\s*'([^']+)'/g
)) {
  provinces[m[1]] = { name: m[2], center: m[3] };
}

// 3) Parse optional real license plates
const platePhp = fs.readFileSync(path.join(DATA_DIR, 'county-plates.php'), 'utf8');
const plates = {};
for (const m of platePhp.matchAll(/^\s*'([a-z0-9-]+)'\s*=>\s*'([^']+)'/gm)) {
  plates[m[1]] = m[2];
}

// 4) Parse counties strictly from `counties` section of data/rankings.php
const rkPhp = fs.readFileSync(path.join(DATA_DIR, 'rankings.php'), 'utf8');
const rcStart = rkPhp.indexOf("'counties'");
if (rcStart === -1) throw new Error('Could not find counties section in rankings.php');
const rcSec = rkPhp.slice(rcStart);
const counties = {};
for (const m of rcSec.matchAll(
  /'([a-z0-9-]+)'\s*=>\s*array\(\s*'name'\s*=>\s*'([^']+)',\s*'province'\s*=>\s*'([^']+)',([^)]+)\)/g
)) {
  const [, slug, name, prov, body] = m;
  if (!provinces[prov]) continue;
  const popMatch = body.match(/'population'\s*=>\s*(\d+)/);
  if (!popMatch) continue;
  counties[slug] = {
    slug,
    name,
    prov,
    pop: parseInt(popMatch[1], 10),
  };
}

// 5) Parse SIS scores strictly from `counties` section of data/rankings-irangeo.php
const igPhp = fs.readFileSync(path.join(DATA_DIR, 'rankings-irangeo.php'), 'utf8');
const igStart = igPhp.indexOf("'counties' => array(");
const igEnd = igPhp.indexOf("'ranks' => array(", igStart);
if (igStart === -1 || igEnd === -1) throw new Error('Could not parse counties SIS section in rankings-irangeo.php');
const igSec = igPhp.slice(igStart, igEnd);
const sisScores = {};
for (const m of igSec.matchAll(/^\t\t'([a-z0-9-]+)'\s*=>\s*array\(([\s\S]*?)\n\t\t\),/gm)) {
  const [, slug, body] = m;
  const sm = body.match(/'sis'\s*=>\s*([0-9.]+)/);
  if (sm && counties[slug]) {
    sisScores[slug] = parseFloat(sm[1]);
  }
}

// Compute exact national & provincial ranks (deterministic tie-break by pop desc, slug asc)
const eligibleSlugs = Object.keys(sisScores);
const natSisSorted = [...eligibleSlugs].sort(
  (a, b) => sisScores[b] - sisScores[a] || counties[b].pop - counties[a].pop || a.localeCompare(b)
);
const natPopSorted = [...eligibleSlugs].sort(
  (a, b) => counties[b].pop - counties[a].pop || sisScores[b] - sisScores[a] || a.localeCompare(b)
);
const natSisRank = Object.fromEntries(natSisSorted.map((s, i) => [s, i + 1]));
const natPopRank = Object.fromEntries(natPopSorted.map((s, i) => [s, i + 1]));

const byProv = {};
for (const s of eligibleSlugs) {
  const p = counties[s].prov;
  (byProv[p] ||= []).push(s);
}
const provSisRank = {};
const provCounts = {};
for (const [p, list] of Object.entries(byProv)) {
  list.sort((a, b) => sisScores[b] - sisScores[a] || counties[b].pop - counties[a].pop || a.localeCompare(b));
  provCounts[p] = list.length;
  list.forEach((s, i) => {
    provSisRank[s] = i + 1;
  });
}

const natTotal = eligibleSlugs.length;

function mapGroup(highlightSlug, x, y, width) {
  const height = Math.round(width * (1276 / 1404));
  const items = Object.entries(mapPaths)
    .map(([slug, d]) => {
      const isHi = slug === highlightSlug;
      return isHi
        ? `<path d="${d}" fill="#fbbf24" stroke="#ffffff" stroke-width="6.5" stroke-linejoin="round"/>`
        : `<path d="${d}" fill="#102a4d" stroke="#2d5582" stroke-width="3" stroke-linejoin="round"/>`;
    })
    .join('');
  return `<svg x="${x}" y="${y}" width="${width}" height="${height}" viewBox="0 0 1404 1276" xmlns="http://www.w3.org/2000/svg">${items}</svg>`;
}

function doubleRingGauge(cx, cy, r, fillW, rank, total, fillColor, lineColor, withRadar = false) {
  const pct = Math.max(0.035, Math.min(1, (total - rank + 1) / total));
  const rOuter = r + fillW / 2 + 5;
  const rInner = r - fillW / 2 - 5;
  const circ = 2 * Math.PI * r;
  const dash = (pct * circ).toFixed(2);
  const gap = circ.toFixed(2);

  let radar = '';
  if (withRadar) {
    const r1 = Math.round(rInner * 0.34);
    const r2 = Math.round(rInner * 0.67);
    const d45 = Math.round(rInner * Math.SQRT1_2);
    radar = `
      <circle cx="${cx}" cy="${cy}" r="${rInner - 2}" fill="#071929"/>
      <circle cx="${cx}" cy="${cy}" r="${r2}" fill="none" stroke="#4ade80" stroke-width="1" stroke-opacity="0.22"/>
      <circle cx="${cx}" cy="${cy}" r="${r1}" fill="none" stroke="#4ade80" stroke-width="1" stroke-opacity="0.22"/>
      <line x1="${cx - rInner + 2}" y1="${cy}" x2="${cx + rInner - 2}" y2="${cy}" stroke="#4ade80" stroke-width="1" stroke-opacity="0.18"/>
      <line x1="${cx}" y1="${cy - rInner + 2}" x2="${cx}" y2="${cy + rInner - 2}" stroke="#4ade80" stroke-width="1" stroke-opacity="0.18"/>
      <line x1="${cx - d45}" y1="${cy - d45}" x2="${cx + d45}" y2="${cy + d45}" stroke="#4ade80" stroke-width="1" stroke-opacity="0.12"/>
      <line x1="${cx + d45}" y1="${cy - d45}" x2="${cx - d45}" y2="${cy + d45}" stroke="#4ade80" stroke-width="1" stroke-opacity="0.12"/>
      <path d="M ${cx} ${cy} L ${cx} ${cy - rInner + 3} A ${rInner - 3} ${rInner - 3} 0 0 1 ${cx + Math.round((rInner - 3) * 0.58)} ${cy - Math.round((rInner - 3) * 0.81)} Z" fill="#4ade80" fill-opacity="0.09"/>
    `;
  } else {
    radar = `<circle cx="${cx}" cy="${cy}" r="${rInner - 1}" fill="#081a33"/>`;
  }

  const arcEl =
    pct >= 0.999
      ? `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${fillColor}" stroke-width="${fillW}"/>`
      : `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${fillColor}" stroke-width="${fillW}"
           stroke-linecap="round" stroke-dasharray="${dash} ${gap}"
           transform="rotate(-90 ${cx} ${cy})"/>`;

  return `
    ${radar}
    <circle cx="${cx}" cy="${cy}" r="${rOuter}" fill="none" stroke="${lineColor}" stroke-width="1.6" stroke-opacity="0.55"/>
    <circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="${fillW}"/>
    <circle cx="${cx}" cy="${cy}" r="${rInner}" fill="none" stroke="${lineColor}" stroke-width="1.6" stroke-opacity="0.45"/>
    ${arcEl}
  `;
}

function subtleCornerRadar(cx, cy) {
  return `
    <g opacity="0.08">
      <circle cx="${cx}" cy="${cy}" r="140" fill="none" stroke="#4ade80" stroke-width="1.2"/>
      <circle cx="${cx}" cy="${cy}" r="220" fill="none" stroke="#4ade80" stroke-width="1.2"/>
      <circle cx="${cx}" cy="${cy}" r="300" fill="none" stroke="#4ade80" stroke-width="1.2"/>
      <line x1="${cx - 320}" y1="${cy}" x2="${cx + 320}" y2="${cy}" stroke="#4ade80" stroke-width="1"/>
      <line x1="${cx}" y1="${cy - 320}" x2="${cx}" y2="${cy + 320}" stroke="#4ade80" stroke-width="1"/>
    </g>
  `;
}

function titleFontSize(displayTitle) {
  const len = displayTitle.length;
  if (len <= 14) return 72;
  if (len <= 18) return 64;
  if (len <= 22) return 56;
  return 48;
}

function buildSvg(slug) {
  const c = counties[slug];
  const p = provinces[c.prov];
  const sis = sisScores[slug];
  const sRank = natSisRank[slug];
  const pRank = natPopRank[slug];
  const prRank = provSisRank[slug];
  const prTotal = provCounts[c.prov];
  const plate = plates[slug] ? `پلاک ${plates[slug]}` : '';

  const displayTitle = c.name.startsWith('شهرستان') ? c.name : `شهرستان ${c.name}`;
  const isCapital = c.name === p.center;
  const sub = isCapital ? `مرکز استان ${p.name}` : `شهرستان در استان ${p.name}`;
  const sisScoreFa = faNum(sis.toFixed(1)).replace('.', '٫');
  const popFa = faComma(c.pop);
  const tSize = titleFontSize(displayTitle);

  const plateW = Math.min(540, Math.max(206, Math.round(plate.length * 11.2 + 56)));
  const plateFont = plate.length > 26 ? 16 : 19;
  const platePill = plate
    ? `<rect x="56" y="54" width="${plateW}" height="44" rx="22" fill="#0d2444" stroke="#fbbf24" stroke-width="1.5"/>
       <text x="${56 + plateW / 2}" y="${plate.length > 26 ? 82 : 84}" font-family="Vazirmatn" font-size="${plateFont}" font-weight="700" fill="#fde68a" text-anchor="middle" direction="rtl">${escXml(plate)}</text>`
    : '';

  const sisFontSize = sRank >= 100 ? 78 : 90;
  const smallFontSize = (r) => (r >= 100 ? 44 : 52);

  return `<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="1080" viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#051022"/>
      <stop offset="100%" stop-color="#0b1f3b"/>
    </linearGradient>
    <clipPath id="cardClip"><rect x="0" y="0" width="1080" height="1080"/></clipPath>
  </defs>
  <rect width="1080" height="1080" fill="url(#bg)"/>
  <g clip-path="url(#cardClip)">${subtleCornerRadar(760, 440)}</g>
  <rect x="0" y="0" width="1080" height="10" fill="#fbbf24"/>
  <rect x="24" y="26" width="1032" height="1028" rx="28" fill="none" stroke="rgba(148,197,255,0.22)" stroke-width="1.8"/>

  <rect x="806" y="54" width="218" height="44" rx="22" fill="#0d2444" stroke="#fbbf24" stroke-width="1.6"/>
  <text x="915" y="84" font-family="Vazirmatn" font-size="21" font-weight="700" fill="#fbbf24" text-anchor="middle" direction="rtl">سرزمین آریان</text>
  ${platePill}

  <text x="1024" y="176" font-family="Vazirmatn" font-size="${tSize}" font-weight="700" fill="#ffffff" text-anchor="start" direction="rtl">${escXml(displayTitle)}</text>
  <text x="1024" y="224" font-family="Vazirmatn" font-size="27" font-weight="700" fill="#fbbf24" text-anchor="start" direction="rtl">${escXml(sub)}</text>

  <rect x="56" y="256" width="420" height="428" rx="26" fill="#091c36" stroke="#244a75" stroke-width="1.8"/>
  ${mapGroup(c.prov, 70, 286, 392)}
  <text x="266" y="662" font-family="Vazirmatn" font-size="21" font-weight="700" fill="#fbbf24" text-anchor="middle" direction="rtl">استان ${escXml(p.name)} روی نقشهٔ ایران</text>

  <rect x="500" y="256" width="524" height="428" rx="26" fill="#091c36" stroke="#22c55e" stroke-width="2"/>
  <text x="762" y="302" font-family="Vazirmatn" font-size="22" font-weight="700" fill="#fde68a" text-anchor="middle" direction="rtl">رتبهٔ ترکیبی همه‌جانبه در ایران (شاخص SIS)</text>

  ${doubleRingGauge(762, 464, 118, 16, sRank, natTotal, '#4ade80', '#4ade80', true)}
  <text x="762" y="422" font-family="Vazirmatn" font-size="19" font-weight="700" fill="#fbbf24" text-anchor="middle" direction="rtl">رتبهٔ نهایی</text>
  <text x="762" y="492" font-family="Vazirmatn" font-size="${sisFontSize}" font-weight="700" fill="#4ade80" text-anchor="middle">${faNum(sRank)}</text>
  <text x="762" y="528" font-family="Vazirmatn" font-size="18" font-weight="700" fill="#ffffff" text-anchor="middle" direction="rtl">از ${faNum(natTotal)} شهرستان</text>

  <text x="762" y="622" font-family="Vazirmatn" font-size="20" font-weight="700" fill="#ffffff" text-anchor="middle" direction="rtl">رتبهٔ نهایی شهرستان در بین کل شهرستان‌های ایران</text>
  <text x="762" y="656" font-family="Vazirmatn" font-size="22" font-weight="700" fill="#fbbf24" text-anchor="middle" direction="rtl">امتیاز ترکیبی: ${sisScoreFa} از ۱۰۰</text>

  <rect x="554" y="712" width="470" height="252" rx="26" fill="#091c36" stroke="#22c55e" stroke-width="1.8"/>
  ${doubleRingGauge(662, 838, 74, 13, pRank, natTotal, '#22c55e', '#4ade80', false)}
  <text x="662" y="854" font-family="Vazirmatn" font-size="${smallFontSize(pRank)}" font-weight="700" fill="#4ade80" text-anchor="middle">${faNum(pRank)}</text>
  <text x="996" y="778" font-family="Vazirmatn" font-size="24" font-weight="700" fill="#fbbf24" text-anchor="start" direction="rtl">رتبهٔ جمعیت</text>
  <text x="996" y="810" font-family="Vazirmatn" font-size="20" font-weight="700" fill="#cbd5e1" text-anchor="start" direction="rtl">در کل کشور</text>
  <text x="996" y="868" font-family="Vazirmatn" font-size="${popFa.length > 8 ? 33 : 38}" font-weight="700" fill="#ffffff" text-anchor="start" direction="rtl">${popFa} نفر</text>
  <text x="996" y="910" font-family="Vazirmatn" font-size="20" font-weight="700" fill="#4ade80" text-anchor="start" direction="rtl">از ${faNum(natTotal)} شهرستان</text>

  <rect x="56" y="712" width="470" height="252" rx="26" fill="#091c36" stroke="#38bdf8" stroke-width="1.8"/>
  ${doubleRingGauge(164, 838, 74, 13, prRank, prTotal, '#38bdf8', '#38bdf8', false)}
  <text x="164" y="854" font-family="Vazirmatn" font-size="${smallFontSize(prRank)}" font-weight="700" fill="#38bdf8" text-anchor="middle">${faNum(prRank)}</text>
  <text x="498" y="778" font-family="Vazirmatn" font-size="24" font-weight="700" fill="#fbbf24" text-anchor="start" direction="rtl">رتبه در استان</text>
  <text x="498" y="812" font-family="Vazirmatn" font-size="${p.name.length > 14 ? 19 : 22}" font-weight="700" fill="#cbd5e1" text-anchor="start" direction="rtl">استان ${escXml(p.name)}</text>
  <text x="498" y="868" font-family="Vazirmatn" font-size="38" font-weight="700" fill="#ffffff" text-anchor="start" direction="rtl">رتبهٔ ${faNum(prRank)}</text>
  <text x="498" y="910" font-family="Vazirmatn" font-size="20" font-weight="700" fill="#38bdf8" text-anchor="start" direction="rtl">از ${faNum(prTotal)} شهرستان استان</text>

  <line x1="56" y1="990" x2="1024" y2="990" stroke="rgba(148,197,255,0.22)" stroke-width="1.4"/>
  <text x="1024" y="1028" font-family="Vazirmatn" font-size="20" font-weight="700" fill="#fde68a" text-anchor="start" direction="rtl">منبع: داده‌های رسمی مرکز آمار ایران · دانشنامهٔ سرزمین آریان</text>
  <text x="56" y="1028" font-family="Vazirmatn" font-size="23" font-weight="700" fill="#fbbf24" text-anchor="start" direction="ltr">sarzaminaryan.ir</text>
</svg>`;
}

function phpEscape(s) {
  return String(s).replace(/\\/g, '\\\\').replace(/'/g, "\\'");
}

async function main() {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  let targets = [...natSisSorted];
  if (filterSlugs) targets = targets.filter((s) => filterSlugs.has(s));
  if (limitCount > 0) targets = targets.slice(0, limitCount);

  let totalBytes = 0;
  const start = Date.now();
  const CONCURRENCY = 6;
  let idx = 0;
  let done = 0;

  async function worker() {
    while (idx < targets.length) {
      const slug = targets[idx++];
      const svg = buildSvg(slug);
      const outPath = path.join(OUT_DIR, `${slug}.webp`);
      const info = await sharp(Buffer.from(svg))
        .webp({ quality: webpQuality, effort: 5 })
        .toFile(outPath);
      totalBytes += info.size;
      done++;
      if (done % 100 === 0 || done === targets.length) {
        console.log(`Generated ${done}/${targets.length} cards (${(totalBytes / 1048576).toFixed(2)} MB)`);
      }
    }
  }

  await Promise.all(Array.from({ length: CONCURRENCY }, () => worker()));

  // Write PHP manifest strictly for ALL generated slugs currently on disk
  if (!filterSlugs && !limitCount) {
    const lines = [
      '<?php',
      '/**',
      ' * مانیفست کارت‌های راداری رتبه‌بندی شهرستان‌ها (۱۰۸۰×۱۰۸۰ WebP).',
      ' * تولیدشده با `tools/county-cards/generate.mjs` — دستی ویرایش نشود.',
      ' *',
      ' * @package Sarzaminaryan_Child',
      ' */',
      '',
      "if ( ! defined( 'ABSPATH' ) ) {",
      '\texit;',
      '}',
      '',
      'return array(',
    ];
    for (const s of natSisSorted) {
      const c = counties[s];
      const p = provinces[c.prov];
      const score = sisScores[s].toFixed(2);
      lines.push(
        `\t'${s}' => array( 'name' => '${phpEscape(c.name)}', 'province' => '${c.prov}', 'province_name' => '${phpEscape(p.name)}', 'sis_rank' => ${natSisRank[s]}, 'sis_score' => ${score}, 'sis_total' => ${natTotal}, 'prov_rank' => ${provSisRank[s]}, 'prov_total' => ${provCounts[c.prov]}, 'pop_rank' => ${natPopRank[s]}, 'population' => ${c.pop} ),`
      );
    }
    lines.push(');', '');
    fs.writeFileSync(MANIFEST_PATH, lines.join('\n'), 'utf8');
    console.log(`Wrote manifest: ${MANIFEST_PATH} (${natSisSorted.length} counties)`);
  }

  const sec = ((Date.now() - start) / 1000).toFixed(1);
  console.log(`DONE in ${sec}s · avg ${(totalBytes / targets.length / 1024).toFixed(1)} KB/card`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});

#!/usr/bin/env node
/**
 * Render animated Reels/YouTube Shorts (1080x1920, 24fps, H.264 + AAC) typing videos
 * from the 100 ranking articles JSON data (pilot + batch2..batch7) with synced
 * procedural laptop keyboard typing audio.
 *
 * Usage:
 *   node tools/infographics/render_ranking_anim.mjs \
 *     --data=tools/infographics/pilot-data.json \
 *     --id=RNK-001 \
 *     --out=deliverables/ranking-anim-pilot/RNK-001-reels-shorts-1080x1920.mp4 \
 *     --tmp=/tmp/sa-rnk-anim-001 \
 *     [--item-pause=1.0] [--section-pause=1.5]
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";

process.env.FONTCONFIG_FILE = "/tmp/sa-fonts/fonts.conf";
const require = createRequire(import.meta.url);
const sharp = require("/tmp/sh/node_modules/sharp");

const ROOT = process.cwd();
const FFMPEG = "/tmp/pyff/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2";
const SYNTH = path.join(ROOT, "tools/infographics/synth_laptop_typing.py");

// CLI args
const args = Object.fromEntries(
  process.argv.slice(2).map((a) => {
    const m = a.match(/^--([^=]+)=(.*)$/);
    return m ? [m[1], m[2]] : [a.replace(/^--/, ""), true];
  })
);
const DATA_PATH = path.resolve(ROOT, args.data || "tools/infographics/pilot-data.json");
const ARTICLE_ID = args.id || "RNK-001";
const OUT_PATH = path.resolve(ROOT, args.out || `deliverables/ranking-anim-pilot/${ARTICLE_ID}-reels-shorts-1080x1920.mp4`);
const TMP_DIR = args.tmp || `/tmp/sa-rnk-anim-${ARTICLE_ID.toLowerCase()}`;
const ITEM_PAUSE = Number(args["item-pause"] ?? 1.25);
const SECTION_PAUSE = Number(args["section-pause"] ?? 1.75);
const FPS = Number(args.fps || 24);
const W = 1080;
const H = 1920;

const FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹";
const fa = (s) => String(s ?? "").replace(/\d/g, (d) => FA_DIGITS[+d]).replace(/,/g, "٬");
const esc = (s) =>
  String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");

const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
const prog = (t, t0, t1) => clamp01((t - t0) / Math.max(0.001, t1 - t0));
const easeOutCubic = (x) => 1 - Math.pow(1 - clamp01(x), 3);

function charUnits(ch) {
  if (ch === " ") return 0.30;
  if (ch === "\u200c") return 0.0;
  if ("اآإأدذرزژو٫٬،.:;!·".includes(ch)) return 0.36;
  if ("۱۲۳۴۵۶۷۸۹۰0123456789".includes(ch)) return 0.55;
  return 0.52;
}

function estTextWidth(text, size) {
  const units = [...String(text ?? "")].reduce((acc, ch) => acc + charUnits(ch), 0);
  return Math.max(size * 1.4, Math.ceil(units * size * 1.05 + size * 0.55));
}

function rtlText(x, y, text, { size = 30, weight = 700, color = "#f8fafc", anchor = "end", op = 1 } = {}) {
  const sa = anchor === "right" ? "start" : anchor === "left" ? "end" : "middle";
  const oAttr = op < 0.999 ? ` opacity="${op.toFixed(3)}"` : "";
  return `<text x="${x}" y="${y}" font-family="Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${oAttr} text-anchor="${sa}" direction="rtl" unicode-bidi="isolate">${esc(text)}</text>`;
}

function ltrText(x, y, text, { size = 24, weight = 700, color = "#f8fafc", anchor = "start", op = 1 } = {}) {
  const oAttr = op < 0.999 ? ` opacity="${op.toFixed(3)}"` : "";
  return `<text x="${x}" y="${y}" font-family="Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${oAttr} text-anchor="${anchor}" direction="ltr" unicode-bidi="isolate">${esc(text)}</text>`;
}

/**
 * RTL typewriter wipe clipPath + blinking vertical cursor tightly hugging revealed end.
 * Since SVG clipPath is strictly horizontal, Persian shaping stays 100% intact!
 */
function rtlTypeWipe(id, rightX, widthPx, yTop, yBot, p, cursorColor, showCursor) {
  const clamped = clamp01(p);
  if (clamped >= 0.995) {
    // Once finished typing, drop clipPath completely so glyphs can NEVER clip
    return { clipDef: "", clipAttr: "", cursor: "" };
  }
  const w = Math.max(0, widthPx * clamped);
  const xStart = rightX - w;
  const clipDef = `<clipPath id="${id}"><rect x="${xStart.toFixed(1)}" y="${yTop}" width="${(w + 4).toFixed(1)}" height="${yBot - yTop}"/></clipPath>`;
  let cursor = "";
  if (showCursor && clamped > 0.01) {
    const h = (yBot - yTop) * 0.68;
    const cy = yTop + (yBot - yTop - h) * 0.5;
    cursor = `<rect x="${(xStart - 2.5).toFixed(1)}" y="${cy.toFixed(1)}" width="4" height="${h.toFixed(1)}" rx="2" fill="${cursorColor}"/>`;
  }
  return { clipDef, clipAttr: ` clip-path="url(#${id})"`, cursor };
}

function centerRtlTypeWipe(id, cx, widthPx, yTop, yBot, p, cursorColor, showCursor) {
  return rtlTypeWipe(id, cx + widthPx / 2, widthPx, yTop, yBot, p, cursorColor, showCursor);
}

function formatLiveCounter(displayStr, p) {
  const s = String(displayStr ?? "");
  if (p >= 0.995) return fa(s);
  // Extract first numeric token (supports optional +/-, commas & decimals)
  const m = s.match(/^([^0-9+-]*[+-]?)([0-9][0-9,]*(?:\.[0-9]+)?)(.*)$/);
  if (!m) return fa(s);
  const [, pre, numRaw, post] = m;
  const clean = numRaw.replace(/,/g, "");
  const target = parseFloat(clean);
  if (!Number.isFinite(target)) return fa(s);
  const decMatch = clean.match(/\.([0-9]+)$/);
  const dec = decMatch ? decMatch[1].length : 0;
  const cur = target * easeOutCubic(p);
  const formatted =
    dec > 0
      ? cur.toFixed(dec)
      : Math.round(cur)
          .toString()
          .replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  return fa(`${pre}${formatted}${post}`);
}

function normalizeRows(article) {
  if (Array.isArray(article.items) && article.items.length > 0) {
    return {
      mode: "list",
      rows: article.items.slice(0, 10).map((it, idx) => ({
        ...it,
        rankLabel: fa(it.rank ?? idx + 1) + (it.tied ? "=" : ""),
        sectionHeader: null,
        tone: idx === 0 ? "gold" : idx === 1 ? "silver" : idx === 2 ? "bronze" : "normal",
      })),
    };
  }
  if (Array.isArray(article.hot_items) && article.hot_items.length > 0) {
    const hot = article.hot_items.slice(0, 5).map((it, idx) => ({
      ...it,
      rankLabel: fa(it.rank ?? idx + 1) + (it.tied ? "=" : ""),
      sectionHeader: idx === 0 ? (article.hot_label || "گرم‌ترین") : null,
      tone: "hot",
    }));
    const cold = (article.cold_items || []).slice(0, 5).map((it, idx) => ({
      ...it,
      rankLabel: fa(it.rank ?? idx + 1) + (it.tied ? "=" : ""),
      sectionHeader: idx === 0 ? (article.cold_label || "سردترین") : null,
      tone: "cold",
    }));
    return { mode: "split", rows: [...hot, ...cold] };
  }
  const top = (article.top_items || []).slice(0, 5).map((it, idx) => ({
    ...it,
    rankLabel: fa(it.rank ?? idx + 1) + (it.tied ? "=" : ""),
    sectionHeader: idx === 0 ? (article.left_label || "بیشترین") : null,
    tone: "top",
  }));
  const bot = (article.bottom_items || []).slice(0, 5).map((it, idx) => ({
    ...it,
    rankLabel: fa(it.rank ?? idx + 1) + (it.tied ? "=" : ""),
    sectionHeader: idx === 0 ? (article.right_label || "کمترین") : null,
    tone: "bottom",
  }));
  return { mode: "split", rows: [...top, ...bot] };
}

function buildTimeline(article, { mode, rows }) {
  let cursorT = 0.35; // gentle ambient lead-in
  const events = [];

  const pushBlock = (key, text, typeDur, pauseAfter, enter = true) => {
    const start = +cursorT.toFixed(3);
    const end = +(cursorT + typeDur).toFixed(3);
    events.push({ key, text, chars: [...String(text ?? "")].length, start, end, pauseAfter, enter });
    cursorT = end + pauseAfter;
    return { start, end };
  };

  const badge = article.badge ? pushBlock("badge", article.badge, 0.70, ITEM_PAUSE, true) : null;
  const titleText = String(article.title ?? "");
  const titleDur = Math.max(0.95, Math.min(1.45, [...titleText].length * 0.044));
  const title = pushBlock("title", titleText, titleDur, ITEM_PAUSE, true);

  const subText = String(article.subtitle ?? "");
  const subDur = subText ? Math.max(0.85, Math.min(1.35, [...subText].length * 0.036)) : 0;
  const subtitle = subText ? pushBlock("subtitle", subText, subDur, SECTION_PAUSE, true) : null;

  const rowTimings = [];
  rows.forEach((r, i) => {
    // Extra subtle breathing space when entering bottom half of split rankings
    if (mode === "split" && i === 5) cursorT += 0.6;
    const isLast = i === rows.length - 1;
    const labelSample = `${r.name}${r.sub ? " " + r.sub : ""}`;
    const typeDur = Math.max(0.78, Math.min(1.08, [...labelSample].length * 0.048 + 0.30));
    const timing = pushBlock(`row_${i}`, labelSample, typeDur, isLast ? SECTION_PAUSE : ITEM_PAUSE, true);
    rowTimings.push(timing);
  });

  // Clean final hold after last pause already baked in; add +0.8s visual cushion
  const totalDuration = +(cursorT + 0.8).toFixed(3);

  return {
    duration: totalDuration,
    badge,
    title,
    subtitle,
    rows: rowTimings,
    events,
  };
}

function buildFrameSvg(article, norm, tl, logo, frameIdx) {
  const t = frameIdx / FPS;
  const isLight = article.theme === "light";
  const pal = article.palette || {};
  const bg1 = pal.bg1 || (isLight ? "#f8fafc" : "#0b1120");
  const bg2 = pal.bg2 || (isLight ? "#e2e8f0" : "#1e293b");
  const card = pal.card || (isLight ? "#ffffff" : "#151e34");
  const textCol = pal.text || (isLight ? "#0f172a" : "#f8fafc");
  const muted = pal.muted || (isLight ? "#475569" : "#cbd5e1");
  const accent = pal.accent || "#fbbf24";
  const accent2 = pal.accent2 || "#38bdf8";
  const barBg = pal.bar_bg || (isLight ? "#e2e8f0" : "#273252");
  const stroke = pal.stroke || (isLight ? "#cbd5e1" : "#334155");

  const pad = 54;
  const cx = W / 2;
  const cardW = W - pad * 2;
  const blink = Math.floor(t * 2.5) % 2 === 0;

  let defs = `
    <linearGradient id="bgGrad" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0%" stop-color="${bg1}"/>
      <stop offset="100%" stop-color="${bg2}"/>
    </linearGradient>
    <radialGradient id="topGlow" cx="50%" cy="14%" r="55%">
      <stop offset="0%" stop-color="${accent}" stop-opacity="${isLight ? 0.14 : 0.18}"/>
      <stop offset="100%" stop-color="${accent}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="botGlow" cx="22%" cy="86%" r="50%">
      <stop offset="0%" stop-color="${accent2}" stop-opacity="${isLight ? 0.10 : 0.14}"/>
      <stop offset="100%" stop-color="${accent2}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="barAccent" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0%" stop-color="${accent}"/>
      <stop offset="100%" stop-color="${accent2}"/>
    </linearGradient>
    <linearGradient id="barAccentBot" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0%" stop-color="#f43f5e"/>
      <stop offset="100%" stop-color="#fb923c"/>
    </linearGradient>
    <linearGradient id="barAccentCold" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#0284c7"/>
    </linearGradient>
  `;

  // Subtle geometric dot-grid + gentle breathing ambient orbs
  const orbShift = Math.sin(t * 0.55) * 18;
  let body = `
    <rect width="${W}" height="${H}" fill="url(#bgGrad)"/>
    <g opacity="${isLight ? 0.25 : 0.18}">
      <circle cx="${(cx + orbShift).toFixed(1)}" cy="280" r="360" fill="url(#topGlow)"/>
      <circle cx="${(240 - orbShift).toFixed(1)}" cy="1600" r="340" fill="url(#botGlow)"/>
    </g>
    <g opacity="${isLight ? 0.08 : 0.07}">
      ${Array.from({ length: 9 }, (_, gx) => `<line x1="${gx * 135}" y1="0" x2="${gx * 135}" y2="${H}" stroke="${stroke}" stroke-width="1"/>`).join("")}
      ${Array.from({ length: 15 }, (_, gy) => `<line x1="0" y1="${gy * 135}" x2="${W}" y2="${gy * 135}" stroke="${stroke}" stroke-width="1"/>`).join("")}
    </g>`;

  // ---- Header: Badge ----
  let headerSvg = "";
  if (tl.badge && article.badge) {
    const bp = prog(t, tl.badge.start, tl.badge.end);
    const bOp = Math.min(1, bp * 3);
    const badgeText = fa(article.badge);
    const bSize = 21;
    const bw = Math.min(cardW - 40, Math.max(320, estTextWidth(badgeText, bSize) + 56));
    const bx = cx - bw / 2;
    const by = 112;
    const bh = 48;
    const active = t >= tl.badge.start && t <= tl.badge.end;
    const wipe = centerRtlTypeWipe("clip_badge", cx, estTextWidth(badgeText, bSize), by + 4, by + bh - 4, easeOutCubic(bp), accent, active || (t > tl.badge.end && t < tl.title.start && blink));
    defs += wipe.clipDef;
    headerSvg += `<g opacity="${bOp.toFixed(3)}">
      <rect x="${bx.toFixed(1)}" y="${by}" width="${bw.toFixed(1)}" height="${bh}" rx="24" fill="${card}" fill-opacity="${isLight ? 0.92 : 0.85}" stroke="${accent}" stroke-opacity="${active ? 0.95 : 0.55}" stroke-width="${active ? 2.4 : 1.5}"/>
      <g${wipe.clipAttr}>
        ${rtlText(cx, by + 31, badgeText, { size: bSize, weight: 800, color: isLight ? textCol : accent, anchor: "middle" })}
      </g>
      ${wipe.cursor}
    </g>`;
  }

  // ---- Header: Main Title ----
  {
    const tp = prog(t, tl.title.start, tl.title.end);
    if (tp > 0.001) {
      const titleStr = String(article.title ?? "");
      const tLen = [...titleStr].length;
      const tSize = tLen > 34 ? 44 : tLen > 27 ? 50 : 58;
      const tY = 250;
      const active = t >= tl.title.start && t <= tl.title.end;
      const tw = Math.min(cardW, estTextWidth(titleStr, tSize) + 20);
      const wipe = centerRtlTypeWipe("clip_title", cx, tw, tY - tSize - 10, tY + 26, easeOutCubic(tp), accent, active);
      defs += wipe.clipDef;
      headerSvg += `<g>
        <g${wipe.clipAttr}>
          ${rtlText(cx, tY, titleStr, { size: tSize, weight: 900, color: textCol, anchor: "middle" })}
        </g>
        ${wipe.cursor}
      </g>`;
    }
  }

  // ---- Header: Subtitle ----
  if (tl.subtitle && article.subtitle) {
    const sp = prog(t, tl.subtitle.start, tl.subtitle.end);
    if (sp > 0.001) {
      const subStr = String(article.subtitle);
      const sSize = [...subStr].length > 52 ? 22 : [...subStr].length > 42 ? 25 : 27;
      const sY = 314;
      const active = t >= tl.subtitle.start && t <= tl.subtitle.end;
      const sw = Math.min(cardW - 10, estTextWidth(subStr, sSize) + 24);
      const wipe = centerRtlTypeWipe("clip_sub", cx, sw, sY - sSize - 6, sY + 18, easeOutCubic(sp), accent2, active);
      defs += wipe.clipDef;
      headerSvg += `<g>
        <g${wipe.clipAttr}>
          ${rtlText(cx, sY, subStr, { size: sSize, weight: 600, color: muted, anchor: "middle" })}
        </g>
        ${wipe.cursor}
      </g>`;
    }
  }

  // Subtle decorative divider line after header completes
  const divP = tl.subtitle ? prog(t, tl.subtitle.end, tl.subtitle.end + 0.5) : prog(t, tl.title.end, tl.title.end + 0.5);
  if (divP > 0.01) {
    const dw = cardW * 0.58 * easeOutCubic(divP);
    headerSvg += `<line x1="${(cx - dw / 2).toFixed(1)}" y1="354" x2="${(cx + dw / 2).toFixed(1)}" y2="354" stroke="url(#barAccent)" stroke-width="3" stroke-linecap="round" opacity="0.8"/>`;
  }

  // ---- Optional Hero Strip (top #1 callout) ----
  let listStartY = 392;
  const hasHero = norm.mode === "list" && article.hero_name && article.hero_value;
  if (hasHero) {
    const hp = prog(t, (tl.subtitle ? tl.subtitle.end : tl.title.end) + 0.12, (tl.subtitle ? tl.subtitle.end : tl.title.end) + 0.65);
    if (hp > 0.01) {
      const hy = 380;
      const hh = 82;
      const hEase = easeOutCubic(hp);
      headerSvg += `<g opacity="${hEase.toFixed(3)}" transform="translate(0,${((1 - hEase) * 14).toFixed(1)})">
        <rect x="${pad}" y="${hy}" width="${cardW}" height="${hh}" rx="18" fill="${card}" fill-opacity="${isLight ? 0.96 : 0.88}" stroke="${accent}" stroke-opacity="0.65" stroke-width="1.8"/>
        ${rtlText(W - pad - 24, hy + 50, `${article.hero_label || "رتبه ۱"} · ${article.hero_name}`, { size: 26, weight: 800, color: accent, anchor: "right" })}
        ${rtlText(pad + 24, hy + 50, `${fa(article.hero_value)} ${article.unit || article.hero_unit || ""}`.trim(), { size: 25, weight: 800, color: textCol, anchor: "left" })}
      </g>`;
    }
    listStartY = 486;
  } else if (norm.mode === "split") {
    listStartY = 420;
  }

  // ---- Ranking Rows (up to 10 cards) ----
  const maxVal = Math.max(...norm.rows.map((r) => Math.abs(Number(r.value) || 0)), 0.001);
  const splitGapPx = norm.mode === "split" ? 64 : 0;
  const availH = 1756 - listStartY - splitGapPx;
  const stepY = Math.floor(availH / Math.max(1, norm.rows.length));
  const rowH = Math.min(126, stepY - 12);

  let rowsSvg = "";
  norm.rows.forEach((r, i) => {
    const rt = tl.rows[i];
    if (!rt || t < rt.start - 0.05) return;

    const p = prog(t, rt.start, rt.end);
    const e = easeOutCubic(p);
    const active = t >= rt.start && t <= rt.end;
    const isBottom = r.tone === "bottom";
    const isCold = r.tone === "cold";
    const splitGap = norm.mode === "split" && i >= 5 ? splitGapPx : 0;
    const ry = listStartY + i * stepY + splitGap + (1 - e) * 14;

    // Optional section label for split rankings
    if (r.sectionHeader) {
      rowsSvg += rtlText(W - pad - 6, ry - 18, r.sectionHeader, {
        size: 23,
        weight: 800,
        color: isBottom ? (isLight ? "#be123c" : "#fb7185") : isCold ? "#38bdf8" : (isLight ? textCol : accent),
        anchor: "right",
        op: Math.min(1, p * 2.5),
      });
    }

    const rankBadgeCol =
      r.tone === "gold"
        ? "#fbbf24"
        : r.tone === "silver"
        ? "#cbd5e1"
        : r.tone === "bronze"
        ? "#d97706"
        : isBottom
        ? "#f43f5e"
        : isCold
        ? "#0ea5e9"
        : r.tone === "hot"
        ? "#fb923c"
        : accent2;
    const rankInk = r.tone === "gold" || r.tone === "silver" ? "#0f172a" : "#f8fafc";
    const cardBorder = active ? (isCold ? "#38bdf8" : accent) : i === 0 && !isBottom && !isCold ? accent : stroke;
    const cardBorderOp = active ? 0.95 : i === 0 ? 0.65 : isLight ? 0.85 : 0.7;
    const cardBorderW = active ? 2.8 : i === 0 ? 2.0 : 1.4;

    // RTL card inner coordinates
    const rankCx = W - pad - 50;
    const nameRightX = W - pad - 96;
    const valLeftX = pad + 24;
    const barRightX = nameRightX;
    const barLeftX = pad + 24;
    const barMaxW = barRightX - barLeftX;
    const barY = ry + rowH - 22;
    const barH = 10;
    const rawFrac = Math.max(0.06, Math.abs(Number(r.value) || 0) / maxVal);
    const barW = Math.round(barMaxW * rawFrac * e);

    // Tight RTL typewriter wipe on name + sub/extra (single <text> with <tspan> for native Persian kerning!)
    const nameSize = [...String(r.name)].length > 18 ? 27 : 31;
    const subTxt = r.sub ? fa(r.sub) : r.extra ? fa(r.extra) : "";
    const subStr = subTxt ? ` · ${subTxt}` : "";
    const estFullW = Math.min(560, estTextWidth(r.name, nameSize) + (subTxt ? estTextWidth(` · ${subTxt}`, 21) : 0) + 18);
    const wipe = rtlTypeWipe(`clip_r_${i}`, nameRightX, estFullW, ry + 10, ry + rowH - 28, e, active ? accent : accent2, active);
    defs += wipe.clipDef;

    // Display value + live counter
    const rawDisp = r.display ?? r.value ?? "";
    const liveVal = formatLiveCounter(rawDisp, p);
    const unitStr = r.unit ? ` ${r.unit}` : "";
    const valSize = liveVal.length > 10 ? 23 : 27;
    const valCol = isBottom ? (isLight ? "#be123c" : "#fb7185") : isCold ? "#38bdf8" : active || i === 0 ? (isLight ? textCol : accent) : textCol;

    const nameWithSub = subStr
      ? `<text x="${nameRightX}" y="${ry + 48}" font-family="Vazirmatn, sans-serif" text-anchor="start" direction="rtl" unicode-bidi="isolate"><tspan font-size="${nameSize}" font-weight="800" fill="${textCol}">${esc(r.name)}</tspan><tspan font-size="21" font-weight="600" fill="${muted}" fill-opacity="0.88">${esc(subStr)}</tspan></text>`
      : rtlText(nameRightX, ry + 48, r.name, { size: nameSize, weight: 800, color: textCol, anchor: "right" });

    rowsSvg += `<g opacity="${Math.min(1, p * 3.8).toFixed(3)}">
      <rect x="${pad}" y="${ry.toFixed(1)}" width="${cardW}" height="${rowH}" rx="18" fill="${card}" fill-opacity="${isLight ? 0.96 : 0.90}" stroke="${cardBorder}" stroke-opacity="${cardBorderOp}" stroke-width="${cardBorderW}"/>
      ${active ? `<rect x="${W - pad - 7}" y="${(ry + 12).toFixed(1)}" width="5" height="${rowH - 24}" rx="2.5" fill="${accent}"/>` : ""}
      <circle cx="${rankCx}" cy="${(ry + rowH * 0.44).toFixed(1)}" r="26" fill="${rankBadgeCol}" fill-opacity="${r.tone === "normal" ? 0.22 : 0.95}" stroke="${rankBadgeCol}" stroke-width="1.6"/>
      ${rtlText(rankCx, ry + rowH * 0.44 + 9, r.rankLabel, { size: 22, weight: 900, color: r.tone === "normal" ? (isLight ? textCol : accent2) : rankInk, anchor: "middle" })}
      <g${wipe.clipAttr}>
        ${nameWithSub}
      </g>
      ${wipe.cursor}
      ${rtlText(valLeftX, ry + 48, `${liveVal}${unitStr}`, { size: valSize, weight: 800, color: valCol, anchor: "left" })}
      <rect x="${barLeftX}" y="${barY.toFixed(1)}" width="${barMaxW}" height="${barH}" rx="5" fill="${barBg}"/>
      <rect x="${(barRightX - barW).toFixed(1)}" y="${barY.toFixed(1)}" width="${barW}" height="${barH}" rx="5" fill="${isBottom ? "url(#barAccentBot)" : isCold ? "url(#barAccentCold)" : "url(#barAccent)"}"/>
    </g>`;
  });

  // ---- Brand Footer ----
  const footY = H - 102;
  const lh = 34;
  const lw = Math.round((logo.w / logo.h) * lh);
  const srcShort = String(article.source || "سرزمین آریان · sarzaminaryan.ir").replace(/^منبع:\s*/, "");
  const srcShow = srcShort.length > 56 ? srcShort.slice(0, 55) + "…" : srcShort;
  const footerSvg = `<g opacity="${easeOutCubic(prog(t, 0.25, 0.9)).toFixed(3)}">
    <line x1="${pad}" y1="${footY - 26}" x2="${W - pad}" y2="${footY - 26}" stroke="${stroke}" stroke-opacity="0.5" stroke-width="1"/>
    <image x="${pad}" y="${footY - 12}" width="${lw}" height="${lh}" href="data:image/png;base64,${logo.b64}"/>
    ${ltrText(pad + lw + 12, footY + 13, "sarzaminaryan.ir", { size: 19, weight: 700, color: muted, anchor: "start" })}
    ${rtlText(W - pad, footY + 13, srcShow, { size: 17, weight: 600, color: muted, anchor: "right", op: 0.85 })}
  </g>`;

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
    <defs>${defs}</defs>
    ${body}
    ${headerSvg}
    ${rowsSvg}
    ${footerSvg}
  </svg>`;
}

async function main() {
  const data = JSON.parse(fs.readFileSync(DATA_PATH, "utf-8"));
  const article = (data.articles || []).find((a) => a.id === ARTICLE_ID);
  if (!article) {
    throw new Error(`Article ${ARTICLE_ID} not found in ${DATA_PATH}`);
  }

  const norm = normalizeRows(article);
  const tl = buildTimeline(article, norm);
  const totalFrames = Math.ceil(tl.duration * FPS);

  fs.mkdirSync(TMP_DIR, { recursive: true });
  fs.mkdirSync(path.dirname(OUT_PATH), { recursive: true });
  const framesDir = path.join(TMP_DIR, "frames");
  fs.rmSync(framesDir, { recursive: true, force: true });
  fs.mkdirSync(framesDir, { recursive: true });

  // Load matching logo (dark logo on light theme, light logo on dark theme)
  const logoPath = path.join(
    ROOT,
    article.theme === "light"
      ? "wp-content/themes/sarzaminaryan-child/assets/img/logo-dark-600.webp"
      : "wp-content/themes/sarzaminaryan-child/assets/img/logo-light-480.webp"
  );
  const logoBuf = await sharp(logoPath).png().toBuffer();
  const lm = await sharp(logoBuf).metadata();
  const logo = { w: lm.width, h: lm.height, b64: logoBuf.toString("base64") };

  // Emit typing cues + synthesize laptop keyboard WAV
  const cuesPath = path.join(TMP_DIR, "cues.json");
  const wavPath = path.join(TMP_DIR, "typing.wav");
  const seed = Number(String(ARTICLE_ID).replace(/\D+/g, "")) || 42;
  fs.writeFileSync(
    cuesPath,
    JSON.stringify({ id: ARTICLE_ID, duration: tl.duration, seed, events: tl.events }, null, 2),
    "utf-8"
  );
  execFileSync("python3", [SYNTH, "--cues", cuesPath, "--out", wavPath], { stdio: "inherit" });

  // Inspection keyframes
  const kfTitle = Math.min(totalFrames - 1, Math.round((tl.title.start + (tl.title.end - tl.title.start) * 0.65) * FPS));
  const kfSub = Math.min(totalFrames - 1, Math.round((tl.subtitle ? tl.subtitle.end + 0.3 : tl.title.end + 0.3) * FPS));
  const midIdx = Math.min(tl.rows.length - 1, Math.floor(tl.rows.length / 2));
  const kfMid = Math.min(totalFrames - 1, Math.round((tl.rows[midIdx].start + (tl.rows[midIdx].end - tl.rows[midIdx].start) * 0.65) * FPS));
  const kfFinal = totalFrames - 2;
  const kfSet = new Map([
    [kfTitle, "kf-01-title.png"],
    [kfSub, "kf-02-header.png"],
    [kfMid, "kf-03-mid.png"],
    [kfFinal, "kf-04-final.png"],
  ]);

  console.log(`Rendering ${ARTICLE_ID} (${article.title}) -> ${W}x${H} @ ${FPS}fps, ${tl.duration.toFixed(2)}s (${totalFrames} frames)...`);
  const tStart = Date.now();
  for (let i = 0; i < totalFrames; i++) {
    const svg = buildFrameSvg(article, norm, tl, logo, i);
    const outFrame = path.join(framesDir, `f-${String(i).padStart(4, "0")}.png`);
    await sharp(Buffer.from(svg), { density: 72 }).png({ compressionLevel: 3 }).toFile(outFrame);
    if (kfSet.has(i)) {
      fs.copyFileSync(outFrame, path.join(TMP_DIR, kfSet.get(i)));
    }
    if ((i + 1) % 60 === 0 || i + 1 === totalFrames) {
      console.log(`  frames ${i + 1}/${totalFrames} (${((Date.now() - tStart) / 1000).toFixed(1)}s)`);
    }
  }

  // Mux PNG sequence + synced laptop typing WAV -> H.264 + AAC MP4
  execFileSync(
    FFMPEG,
    [
      "-y",
      "-loglevel", "error",
      "-framerate", String(FPS),
      "-i", path.join(framesDir, "f-%04d.png"),
      "-i", wavPath,
      "-c:v", "libx264",
      "-preset", "medium",
      "-crf", "20",
      "-pix_fmt", "yuv420p",
      "-c:a", "aac",
      "-b:a", "128k",
      "-ar", "48000",
      "-shortest",
      "-movflags", "+faststart",
      OUT_PATH,
    ],
    { stdio: "inherit" }
  );

  // Clean raw PNG frames to keep /tmp tidy
  fs.rmSync(framesDir, { recursive: true, force: true });

  const sz = fs.statSync(OUT_PATH).size;
  console.log(`DONE: ${OUT_PATH} -> ${(sz / (1024 * 1024)).toFixed(2)} MB | ${tl.duration.toFixed(2)}s | ${((Date.now() - tStart) / 1000).toFixed(1)}s`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});

#!/usr/bin/env node
/**
 * RNK featured images — v2 minimal graphic system (owner order, 2026-12-29).
 *
 * One separate 1200×675 (16:9, the site's standard featured size) image per
 * RNK article: a single simple chart graphic related to the topic, at most
 * three written data labels, nothing table-like — built to stay legible as a
 * thumbnail.
 *
 * v2 safe zone (owner report 2026-12-29): archive cards display the featured
 * image with object-fit:cover center-crop, which ate the left/right edges of
 * the v1 layout (titles cut on category pages). All content now lives inside
 * a horizontal safe zone (x 170..1030 of 1200, center 600) so center-crops up
 * to 4:3 never touch text. The same file is the featured image; the OLD
 * article infographic rides the package's serp slot into the article body
 * (see build_rnk_packages.py).
 *
 * Data comes from the existing infographic batch JSONs (pilot/batch2/batch4…):
 *   node tools/infographics/render_rnk_featured.mjs --ids=RNK-001,RNK-002 --out=deliverables/rnk-featured-030
 * Requires Sharp at /tmp/sh/node_modules/sharp and Vazirmatn under
 * /tmp/sa-fonts (FONTCONFIG_FILE=/tmp/sa-fonts/fonts.conf), same as the
 * other renderers in this directory.
 */
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

process.env.FONTCONFIG_FILE = process.env.FONTCONFIG_FILE || "/tmp/sa-fonts/fonts.conf";
const require = createRequire(import.meta.url);
const sharp = require("/tmp/sh/node_modules/sharp");

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const INFO = path.join(ROOT, "tools/infographics");

// Safe zone: all glyphs/layout stay within x ∈ [L, R]; center unchanged.
const L = 170, R = 1030, CX = 600;

const FA_DIGITS = ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹"];
function fa(val) {
  return String(val)
    .replaceAll(",", "٬")
    .replace(/%/g, "٪")
    .replace(/\.(?=\d)/g, "٫")
    .replace(/\d/g, (d) => FA_DIGITS[Number(d)]);
}
function esc(s) {
  return String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}
function trimNum(display) {
  return String(display).replace(/\.0$/, "");
}
// Same verified librsvg/Pango anchoring as render_pilot.mjs:
// visual "end" (right-aligned) = svg start, visual "start" (left-aligned) = svg end.
function rtlText(x, y, text, { size = 24, weight = 700, color = P.ink, anchor = "end", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  const svgAnchor = anchor === "end" ? "start" : anchor === "start" ? "end" : "middle";
  return `<text x="${x}" y="${y}" font-family="Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${svgAnchor}" direction="rtl" unicode-bidi="isolate">${esc(text)}</text>`;
}
function ltrText(x, y, text, { size = 22, weight = 700, color = P.ink, anchor = "start", opacity = 1 } = {}) {
  const op = opacity < 1 ? ` fill-opacity="${opacity}"` : "";
  return `<text x="${x}" y="${y}" font-family="Vazirmatn, sans-serif" font-size="${size}" font-weight="${weight}" fill="${color}"${op} text-anchor="${anchor}" direction="ltr" unicode-bidi="isolate">${esc(text)}</text>`;
}

// Cluster palettes — one accent family per topic cluster, warm highlight shared.
const BASE_P = {
  bg: "#FBFAF5",
  ink: "#16233F",
  muted: "#5D6B82",
  line: "#E2DED0",
  warm: "#F59E0B",
  warmDark: "#B45309",
  orange: "#EA580C",
  orangeSoft: "#FFEDD5",
  blueSoft: "#DBEAFE",
};
const CLUSTER_PALETTES = {
  "جمعیت و مقیاس": { accent: "#1D4ED8", accentSoft: ["#1D4ED8", "#3D6BE0", "#6489EC", "#8EA9F2", "#B4C6F6"], soft: "#DBEAFE" },
  "سن و نیروی انسانی": { accent: "#0F766E", accentSoft: ["#0F766E", "#2A9D8F", "#57B8A5", "#8FD0C2", "#BFE3DB"], soft: "#CCFBF1" },
  "ثروت، فقر و اقتصاد": { accent: "#15803D", accentSoft: ["#15803D", "#389E5B", "#63BC83", "#93D3AC", "#C2E6D2"], soft: "#DCFCE7" },
  "بازار کار و بیکاری": { accent: "#6D28D9", accentSoft: ["#6D28D9", "#7C4AE0", "#9370EA", "#AE97F2", "#C9BDF8"], soft: "#EDE9FE" },
  "آموزش، سواد و فرهنگ": { accent: "#C2410C", accentSoft: ["#C2410C", "#D15A24", "#DE7740", "#EAA06E", "#F4C6A3"], soft: "#FFEDD5" },
  "اقلیم و آب‌وهوا": { accent: "#0284C7", accentSoft: ["#0284C7", "#2799D4", "#4FAEE0", "#7DC3EC", "#AEDBF5"], soft: "#E0F2FE" },
  "جغرافیا، مرز و فاصله": { accent: "#854D0E", accentSoft: ["#854D0E", "#9A6A2B", "#AE884B", "#C2A470", "#D6C29E"], soft: "#FEF3C7" },
  "سلامت، درمان و امنیت": { accent: "#059669", accentSoft: ["#059669", "#1FA97E", "#41B694", "#6CC7AB", "#97D8C4"], soft: "#D1FAE5" },
  "گردشگری، یونسکو و اصالت": { accent: "#DB2777", accentSoft: ["#DB2777", "#E24A8A", "#E971A3", "#F09DC1", "#F7C5DB"], soft: "#FCE7F3" },
  "ورزش، SIS و نبردها": { accent: "#DC2626", accentSoft: ["#DC2626", "#E0443A", "#E9675F", "#F08F89", "#F6BBB7"], soft: "#FEE2E2" },
};
let P = { ...BASE_P, ...CLUSTER_PALETTES["جمعیت و مقیاس"] };

const SHORT_TITLE = {
  "RNK-001": "۱۰ شهرستان پرجمعیت ایران",
  "RNK-002": "۱۰ شهرستان کم‌جمعیت ایران",
  "RNK-003": "پرجمعیت‌ترین و کم‌جمعیت‌ترین استان‌ها",
  "RNK-004": "شلوغ‌ترین و خلوت‌ترین استان‌های ایران",
  "RNK-005": "پُرشهرستان‌ترین استان‌های ایران",
  "RNK-006": "پهن‌آورترین و کوچک‌ترین استان‌های ایران",
  "RNK-007": "سریع‌ترین و کندترین رشد جمعیت استان‌ها",
  "RNK-008": "بزرگ‌ترین خانواده‌های ایران",
  "RNK-009": "شهری‌ترین و روستایی‌ترین شهرستان‌ها",
  "RNK-010": "بیشترین و کم‌ترین نسبت جنسی در ایران",
  "RNK-011": "جوان‌ترین شهرستان‌های ایران",
  "RNK-012": "۱۰ شهرستان پیر ایران",
  "RNK-013": "سالمندترین و جوان‌ترین استان‌های ایران",
  "RNK-014": "۱۰ شهرستان با بیشترین جمعیت فعال",
  "RNK-015": "بالاترین بار تکفل در شهرستان‌های ایران",
  "RNK-016": "کودک‌دارترین و سالمندترین استان‌ها",
  "RNK-017": "پیشرو در مشارکت اقتصادی زنان",
  "RNK-018": "نزدیک‌ترین شهرستان‌ها به تهران",
  "RNK-019": "سهم ۱۰ استان پرجمعیت از جمعیت کشور",
  "RNK-020": "شهرستان‌های متعادل در توسعه",
  "RNK-021": "۷ شهرستان ثروتمند ایران",
  "RNK-022": "بیشترین تمرکز دهک‌های کم‌درآمد",
  "RNK-023": "ثروتمندترین استان‌های ایران بدون نفت",
  "RNK-024": "بزرگ‌ترین شکاف نفتی اقتصاد استان‌ها",
  "RNK-025": "بیشترین سهم دهک ثروتمند در شهرستان‌ها",
  "RNK-026": "بیشترین شکاف فقر روستایی و شهری",
  "RNK-027": "استان‌ها در توسعهٔ انسانی",
  "RNK-028": "پرتورم‌ترین و کم‌تورم‌ترین استان‌های ایران",
  "RNK-029": "بیشترین سهم سه دهک بالای درآمدی",
  "RNK-030": "سپردهٔ بانکی ۱۰ استان برتر ایران",
  "RNK-031": "پربیکارترین شهرستان‌های ایران",
  "RNK-032": "کم‌بیکارترین شهرستان‌های ایران",
  "RNK-033": "بیکارترین و پرکارترین استان‌ها",
  "RNK-034": "فعال‌ترین شهرستان‌های ایران",
  "RNK-035": "کمترین مشارکت اقتصادی زنان در شهرستان‌ها",
  "RNK-036": "۱۰ شهرستان با بیشترین بیکاری زنان",
  "RNK-037": "بالاترین بیکاری مردان در شهرستان‌ها",
  "RNK-038": "بالاترین بیکاری فارغ‌التحصیلان در شهرستان‌ها",
  "RNK-039": "بهترین شهرها برای اشتغال فارغ‌التحصیلان",
  "RNK-040": "بالاترین و پایین‌ترین نرخ بیکاری استان‌ها",
  "RNK-041": "تحصیل‌کرده‌ترین شهرستان‌های ایران",
  "RNK-042": "کمترین سهم تحصیلات دانشگاهی در شهرستان‌ها",
  "RNK-043": "باسوادترین شهرستان‌های ایران",
  "RNK-044": "پایین‌ترین نرخ باسوادی در شهرستان‌ها",
  "RNK-045": "باسوادترین زنان شهرستان‌های ایران",
  "RNK-046": "باسوادترین استان‌های ایران",
  "RNK-047": "۶ شهر خلاق ایران در یونسکو",
  "RNK-048": "سرانهٔ کتابخانهٔ عمومی در استان‌ها",
  "RNK-049": "۱۰ استان برتر کنکور ایران",
  "RNK-050": "پرافتخارترین استان‌های ایران در یونسکو",
  "RNK-051": "گرم‌ترین و سردترین استان‌های ایران",
  "RNK-052": "پربارش‌ترین و کم‌بارش‌ترین استان",
  "RNK-053": "آفتابی‌ترین استان‌های ایران",
  "RNK-054": "مرطوب‌ترین و خشک‌ترین استان‌ها",
  "RNK-055": "سردترین زمستان‌های استان‌های ایران",
  "RNK-056": "داغ‌ترین تابستان‌های ایران",
  "RNK-057": "چهارفصل‌ترین استان‌های ایران",
  "RNK-058": "خوش‌آب‌وهواترین استان‌های ایران",
  "RNK-059": "برترین استان‌ها برای انرژی خورشیدی",
  "RNK-060": "پرطرفدارترین مقاصد سفر ایران",
  "RNK-061": "مرتفع‌ترین شهرستان‌های ایران",
  "RNK-062": "کم‌ارتفاع‌ترین شهرستان‌های ایران",
  "RNK-063": "دورترین شهرستان‌ها از تهران",
  "RNK-064": "دورترین شهرهای بزرگ ایران از تهران",
  "RNK-065": "دورترین شهرستان از مرکز استان",
  "RNK-066": "پرهمسایه‌ترین استان‌های ایران",
  "RNK-067": "کم‌همسایه‌ترین استان‌های ایران",
  "RNK-068": "شمالی‌ترین و جنوبی‌ترین شهرستان‌های ایران",
  "RNK-069": "بلندترین و پست‌ترین مراکز استان",
  "RNK-070": "بیشترین کد پلاک خودرو در استان‌ها",
  "RNK-071": "۱۰ استان پرافتخار جهانی ایران",
  "RNK-072": "۷ استان صدرنشین میراث جهانی یونسکو",
  "RNK-073": "میزبانان ذخیره‌گاه‌های زیست‌کره در ایران",
  "RNK-074": "۳ ژئوپارک جهانی ایران در یونسکو",
  "RNK-075": "روستاهای جهانی گردشگری در ایران",
  "RNK-076": "۱۰ شهرستان کهن و اصیل ایران",
  "RNK-077": "برترین استان‌ها در جاذبه‌های طبیعی",
  "RNK-078": "برترین استان‌ها در آثار تاریخی ثبت‌شده",
  "RNK-079": "جایگاه ایران در میراث جهانی یونسکو",
  "RNK-080": "استان‌های دارای بیشترین شهر گردشگرپذیر",
  "RNK-081": "۹ قطب بزرگ پزشکی ایران",
  "RNK-082": "۱۰ استان با بیشترین تعداد پزشک",
  "RNK-083": "بیشترین و کمترین سرانهٔ پزشک در ایران",
  "RNK-084": "۷ شهر امن ایران",
  "RNK-085": "بیشترین مراجعهٔ نزاع به پزشکی قانونی",
  "RNK-086": "آلوده‌ترین و پاک‌ترین شهرهای ایران",
  "RNK-087": "پرتلفات‌ترین استان‌ها در تصادفات جاده‌ای",
  "RNK-088": "زلزله‌خیزترین استان‌های ایران",
  "RNK-089": "رکوردداران فرونشست زمین در ایران",
  "RNK-090": "امید به زندگی در استان‌های ایران",
  "RNK-091": "ورزشی‌ترین استان‌های ایران",
  "RNK-092": "بزرگ‌ترین قطب‌های باشگاهی فوتبال ایران",
  "RNK-093": "پرافتخارترین شهرستان‌های ورزشی ایران",
  "RNK-094": "فوتبال‌خیزترین شهرستان‌های ایران",
  "RNK-095": "۱۰ شهرستان صدرنشین شاخص SIS",
  "RNK-096": "ضعیف‌ترین شهرستان‌ها در شاخص SIS",
  "RNK-097": "برترین و ضعیف‌ترین استان‌ها در شاخص SIS",
  "RNK-098": "برترین استان‌های گردشگری و فرهنگی ایران",
  "RNK-099": "برترین استان‌های همه‌جانبهٔ ایران",
  "RNK-100": "بهترین استان ایران برای زندگی",
};
const UNIT_LINE = {
  "RNK-007": "درصد رشد سالانهٔ جمعیت",
  "RNK-008": "نفر در خانوار",
  "RNK-009": "درصد جمعیت شهری",
  "RNK-010": "مرد به ازای هر ۱۰۰ زن",
  "RNK-011": "میانهٔ سن (سال)",
  "RNK-012": "سالمند به ازای هر ۱۰۰ کودک",
  "RNK-013": "شاخص سالمندی استان‌ها",
  "RNK-014": "درصد جمعیت در سن کار",
  "RNK-015": "وابسته به ازای هر ۱۰۰ نفر فعال",
  "RNK-017": "درصد مشارکت اقتصادی زنان",
  "RNK-018": "کیلومتر از تهران",
  "RNK-023": "میلیون تومان · سرانهٔ درآمد",
  "RNK-024": "میلیون تومان · سرانهٔ تولید ناخالص",
  "RNK-025": "درصد خانوارهای دهک دهم",
  "RNK-026": "امتیاز شکاف روستایی ـ شهری",
  "RNK-027": "امتیاز توسعهٔ انسانی (HDI)",
  "RNK-028": "درصد تورم سالانه",
  "RNK-029": "درصد خانوارهای سه دهک بالا",
  "RNK-030": "هزار میلیارد تومان (همت) سپرده",
  "RNK-033": "درصد نرخ بیکاری · تابستان ۱۴۰۵",
  "RNK-040": "درصد نرخ بیکاری · تابستان ۱۴۰۵",
  "RNK-051": "درجهٔ سلسیوس · میانگین سالانه",
  "RNK-052": "میلی‌متر · بارش سالانه",
  "RNK-053": "کیلووات‌ساعت بر مترمربع در روز",
  "RNK-054": "درصد رطوبت نسبی",
  "RNK-057": "درجهٔ سلسیوس · اختلاف تابستان و زمستان",
  "RNK-059": "کیلووات‌ساعت بر مترمربع در روز",
  "RNK-062": "متر زیر سطح دریا",
  "RNK-068": "عرض جغرافیایی",
  "RNK-069": "متر · ارتفاع مرکز استان",
  "RNK-083": "پزشک به ازای هر ۱۰ هزار نفر",
  "RNK-088": "تعداد زمین‌لرزهٔ ثبت‌شده",
  "RNK-090": "سال · امید به زندگی",
  "RNK-097": "امتیاز شاخص ترکیبی SIS",
  "RNK-100": "امتیاز شاخص ترکیبی SIS",
};

function loadArticles() {
  const map = new Map();
  for (const fn of ["pilot-data.json", "batch2-data.json", "batch3-data.json", "batch4-data.json", "batch5-data.json", "batch6-data.json", "batch7-data.json", "extra-data.json"]) {
    const p = path.join(INFO, fn);
    if (!fs.existsSync(p)) continue;
    const d = JSON.parse(fs.readFileSync(p, "utf8"));
    for (const a of d.articles || []) if (!map.has(a.id)) map.set(a.id, a);
  }
  return map;
}
function loadClusters() {
  const map = new Map();
  const p = path.join(ROOT, "content-catalog/ranking-articles/topics-100.json");
  if (fs.existsSync(p)) for (const t of JSON.parse(fs.readFileSync(p, "utf8")).topics || []) map.set(t.id, t.cluster);
  return map;
}
const CLUSTERS = loadClusters();

function header(art) {
  const cluster = CLUSTERS.get(art.id) || "جمعیت و مقیاس";
  const badge = `۱۰۰ رنکینگ · ${cluster}`;
  const bw = Math.round(74 + badge.length * 12.5);
  const title = SHORT_TITLE[art.id] || art.title;
  const titleSize = title.length > 38 ? 46 : title.length > 33 ? 52 : title.length > 28 ? 56 : 60;
  const unit = UNIT_LINE[art.id] ? rtlText(R, 228, UNIT_LINE[art.id], { size: 24, weight: 400, color: P.muted }) : "";
  return `
  <rect x="${R - bw}" y="38" width="${bw}" height="46" rx="23" fill="${P.accent}"/>
  ${rtlText(R - bw / 2, 71, badge, { size: 25, color: "#FFFFFF", anchor: "middle" })}
  ${ltrText(L, 72, art.id, { size: 24, color: P.muted })}
  ${rtlText(R, 172, title, { size: titleSize, color: P.ink })}
  <rect x="${R - 140}" y="192" width="140" height="9" rx="4.5" fill="${P.warm}"/>${unit}`;
}
function footer(art) {
  const source = (art.source || "").replace(/km²/g, "کیلومترمربع").replace(/km2/g, "کیلومترمربع");
  return `
  <line x1="${L}" y1="608" x2="${R}" y2="608" stroke="${P.line}" stroke-width="2"/>
  ${rtlText(R, 644, source, { size: 20, weight: 400, color: P.muted })}
  ${ltrText(L, 644, "sarzaminaryan.ir", { size: 20, color: P.accent })}`;
}
function ground(y = 520) {
  return `<rect x="${L}" y="${y}" width="${R - L}" height="7" rx="3.5" fill="${P.ink}" fill-opacity="0.85"/>`;
}
function gapPill(cx, cy, big, small) {
  return `<circle cx="${cx}" cy="${cy}" r="68" fill="${P.warm}"/>
  ${rtlText(cx, cy - 4, big, { size: 34, color: "#FFFFFF", anchor: "middle" })}
  ${rtlText(cx, cy + 30, small, { size: 20, color: "#FFFFFF", anchor: "middle" })}`;
}
function fmtDisplay(it) {
  return fa(trimNum(String(it.display ?? it.value)));
}
function nameSize(name, base = 32) {
  return name.length > 14 ? Math.min(base, 24) : name.length > 10 ? Math.min(base, 28) : base;
}

// ---------- generic charts ----------

// Vertical bars, rank 1 at the right (RTL). scale: linear | sqrt.
function vBars(items, { n = 5, fmt = fmtDisplay, scale = "linear", minH = 54, windows = false } = {}) {
  const list = items.slice(0, n);
  const max = Math.max(...list.map((x) => x.value));
  const baseline = 520, maxH = 248;
  const w = n <= 3 ? 196 : 132, gap = n <= 3 ? 92 : 50;
  let s = ground(baseline);
  list.forEach((it, i) => {
    const ratio = scale === "sqrt" ? Math.sqrt(it.value / max) : it.value / max;
    const h = Math.max(minH, Math.round(ratio * maxH));
    const x = R - w - i * (w + gap);
    const y = baseline - h;
    let win = "";
    if (windows) {
      for (let wy = y + 20; wy < baseline - 16; wy += 30)
        for (let wx = x + 16; wx < x + w - 18; wx += 34)
          win += `<rect x="${wx}" y="${wy}" width="15" height="15" rx="3" fill="#FFFFFF" fill-opacity="0.38"/>`;
    }
    s += `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10" fill="${P.accentSoft[i % P.accentSoft.length]}"/>${win}`;
    const label = fmt(it);
    s += rtlText(x + w / 2, y - 18, label, { size: label.length > 9 ? 23 : 27, color: i === 0 ? P.accent : P.ink, anchor: "middle" });
    s += rtlText(x + w / 2, baseline + 44, it.name, { size: nameSize(it.name, 33), anchor: "middle" });
  });
  return s;
}

// Horizontal bars growing leftward from the right part of the safe zone (RTL).
function hBars(items, { n = 5, fmt = fmtDisplay } = {}) {
  const list = items.slice(0, n);
  const max = Math.max(...list.map((x) => x.value));
  const trackRight = 772, maxLen = 500, rowY0 = 272, step = 56;
  let s = `<line x1="${trackRight}" y1="252" x2="${trackRight}" y2="${252 + n * step}" stroke="${P.line}" stroke-width="2"/>`;
  list.forEach((it, i) => {
    const len = Math.max(26, Math.round((it.value / max) * maxLen));
    const y = rowY0 + i * step;
    s += rtlText(R, y + 6, it.name, { size: nameSize(it.name, 30) });
    s += `<rect x="${trackRight - len}" y="${y - 16}" width="${len}" height="26" rx="13" fill="${P.accentSoft[i % P.accentSoft.length]}"/>`;
    s += rtlText(trackRight - len - 16, y + 6, fmt(it), { size: 25, color: i === 0 ? P.accent : P.ink, anchor: "end" });
  });
  return s;
}

// Podium for the top 3 (rank 1 at right, tallest).
function podium(items, { fmt = fmtDisplay } = {}) {
  const list = items.slice(0, 3);
  const heights = [262, 202, 158];
  const w = 224, gap = 86, baseline = 520;
  let s = ground(baseline);
  list.forEach((it, i) => {
    const h = heights[i];
    const x = R - w - i * (w + gap);
    const y = baseline - h;
    s += `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="12" fill="${P.accentSoft[i]}"/>`;
    s += rtlText(x + w / 2, y + 62, fa(i + 1), { size: 52, color: "#FFFFFF", anchor: "middle" });
    s += rtlText(x + w / 2, y - 20, fmt(it), { size: 29, color: i === 0 ? P.accent : P.ink, anchor: "middle" });
    s += rtlText(x + w / 2, baseline + 46, it.name, { size: nameSize(it.name, 33), anchor: "middle" });
  });
  return s;
}

// Two extremes as vertical bars (linear; the tiny bar is the story when the ratio is huge).
function versusBars(top, bot, { topFmt, botFmt, pillBig, pillSmall, insideTop = false }) {
  const baseline = 520;
  const hTop = 248;
  const hBot = Math.max(12, Math.round(hTop * (bot.value / top.value)));
  const topX = R - 308, botX = L;
  let s = ground(baseline);
  s += `<rect x="${topX}" y="${baseline - hTop}" width="308" height="${hTop}" rx="14" fill="${P.accent}"/>`;
  s += insideTop ? rtlText(topX + 154, baseline - hTop + 44, topFmt(top), { size: 33, color: "#FFFFFF", anchor: "middle" }) : rtlText(topX + 154, baseline - hTop - 22, topFmt(top), { size: 33, color: P.accent, anchor: "middle" });
  s += rtlText(topX + 154, baseline + 48, top.name, { size: 34, anchor: "middle" });
  s += `<rect x="${botX}" y="${baseline - hBot}" width="308" height="${hBot}" rx="7" fill="${P.orange}"/>`;
  const labelY = Math.min(baseline - hBot - 66, baseline - 92);
  s += rtlText(botX + 154, labelY, bot.name, { size: 32, anchor: "middle" });
  s += rtlText(botX + 154, labelY + 40, botFmt(bot), { size: 25, color: P.orange, anchor: "middle" });
  if (pillBig) s += gapPill(CX, 368, pillBig, pillSmall);
  return s;
}
function ratioPill(top, bot, small) {
  const r = top.value / bot.value;
  const big = `${fa(r >= 10 ? Math.round(r) : trimNum(r.toFixed(1)))} برابر`;
  return { pillBig: big, pillSmall: small };
}

// ---------- RNK-001..005 (approved samples, safe-zone layout) ----------

// RNK-001 — skyline bars: the five most populous counties as buildings.
function chart001(a) {
  return vBars(a.items, { windows: true, fmt: (it) => (it.value >= 1e6 ? `${fa((it.value / 1e6).toFixed(1).replace(/\.0$/, ""))} میلیون` : fmtDisplay(it)) });
}

// RNK-002 — sparse tiny houses on an empty ground: emptiness is the chart.
function chart002(a) {
  const items = a.items.slice(0, 5);
  const baseline = 500;
  let s = ground(baseline);
  for (const [x, y, r] of [[260, 320, 5], [420, 275, 4], [620, 345, 5], [790, 295, 4], [520, 415, 4]])
    s += `<circle cx="${x}" cy="${y}" r="${r}" fill="${P.accent}" fill-opacity="0.16"/>`;
  const hero = items[0];
  s += rtlText(R, 318, `${hero.name}؛ فقط ${fa(hero.display)} نفر`, { size: 42, color: P.ink });
  s += rtlText(R, 362, "کم‌جمعیت‌ترین شهرستان کشور", { size: 27, weight: 400, color: P.muted });
  const xs = [950, 765, 580, 395, 240];
  items.forEach((it, i) => {
    const x = xs[i], big = i === 0;
    const hw = big ? 46 : 32, hh = big ? 34 : 24;
    const col = big ? P.warmDark : P.muted;
    if (big) s += `<circle cx="${x}" cy="${baseline - hh / 2}" r="40" fill="none" stroke="${P.warm}" stroke-width="4" stroke-dasharray="7 7"/>`;
    s += `<path d="M${x - hw / 2 - 5},${baseline - hh} L${x},${baseline - hh - 16} L${x + hw / 2 + 5},${baseline - hh} Z" fill="${col}"/>`;
    s += `<rect x="${x - hw / 2}" y="${baseline - hh}" width="${hw}" height="${hh}" fill="${col}"/>`;
    s += rtlText(x, baseline + 40, it.name, { size: 29, anchor: "middle" });
    s += rtlText(x, baseline + 72, `${fa(it.display)} نفر`, { size: 22, weight: 400, color: P.muted, anchor: "middle" });
  });
  return s;
}

// RNK-003 — two giant bars: Tehran vs Ilam (23×), the sliver IS the story.
function chart003(a) {
  return versusBars(a.top_items[0], a.bottom_items[0], {
    topFmt: () => `${fa("13.3")} میلیون نفر`,
    botFmt: () => `${fa("580")} هزار نفر`,
    pillBig: "۲۳ برابر",
    pillSmall: "اختلاف",
  });
}

// RNK-004 — density as dot fields: two 1-km² tiles, crowded vs empty.
function chart004(a) {
  const t = a.top_items[0], b = a.bottom_items[0];
  const size = 252, y0 = 240;
  let s = "";
  const dots = (x, y, cols, rows, color) => {
    let d = "";
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++)
      d += `<circle cx="${x + 26 + c * ((size - 52) / (cols - 1))}" cy="${y + 26 + r * ((size - 52) / (rows - 1))}" r="8.5" fill="${color}"/>`;
    return d;
  };
  s += `<rect x="${R - size}" y="${y0}" width="${size}" height="${size}" rx="18" fill="${P.soft}" stroke="${P.accent}" stroke-width="3"/>`;
  s += dots(R - size, y0, 10, 9, P.accent);
  s += rtlText(R - size / 2, y0 + size + 52, `${t.name} · ${fa(trimNum(t.display))}`, { size: 36, anchor: "middle" });
  s += `<rect x="${L}" y="${y0}" width="${size}" height="${size}" rx="18" fill="${P.orangeSoft}" stroke="${P.orange}" stroke-width="3"/>`;
  for (const [dx, dy] of [[52, 48], [150, 84], [96, 150], [205, 180], [60, 210], [185, 40]])
    s += `<circle cx="${L + dx}" cy="${y0 + dy}" r="8.5" fill="${P.orange}"/>`;
  s += rtlText(L + size / 2, y0 + size + 52, `${b.name} · ${fa(trimNum(b.display))}`, { size: 36, anchor: "middle" });
  s += gapPill(CX, y0 + size / 2, "۱۹۰ برابر", "تراکم");
  s += rtlText(CX, y0 - 20, "نفر در کیلومترمربع", { size: 24, weight: 400, color: P.muted, anchor: "middle" });
  return s;
}

// RNK-005 — pictogram: one square = one county, stacked per province.
function chart005(a) {
  const items = a.items.slice(0, 3);
  const baseline = 512, sq = 32, gap = 7, cols = 6;
  const gw = cols * sq + (cols - 1) * gap;
  const between = 89;
  let right = R;
  let s = ground(baseline);
  items.forEach((it, i) => {
    const rows = Math.ceil(it.value / cols);
    const h = rows * (sq + gap) - gap;
    const x0 = right - gw;
    for (let n = 0; n < it.value; n++) {
      const c = n % cols, r = Math.floor(n / cols);
      const x = x0 + c * (sq + gap);
      const y = baseline - h + r * (sq + gap);
      s += `<rect x="${x}" y="${y}" width="${sq}" height="${sq}" rx="7" fill="${P.accentSoft[i]}"/>`;
    }
    s += rtlText(x0 + gw / 2, baseline + 42, it.name, { size: 32, anchor: "middle" });
    s += rtlText(x0 + gw / 2, baseline + 76, `${fa(it.value)} شهرستان`, { size: 24, weight: 400, color: i === 0 ? P.accent : P.muted, anchor: "middle" });
    right = x0 - between;
  });
  return s;
}

// ---------- RNK-006..030 ----------

// RNK-006 — area as squares (side ∝ √area): Sistan vs Alborz, 35×.
function chart006(a) {
  const t = a.top_items[0], b = a.bottom_items[0];
  const baseline = 520;
  const big = 280, small = Math.max(44, Math.round(big * Math.sqrt(b.value / t.value)));
  let s = ground(baseline);
  s += `<rect x="${R - big}" y="${baseline - big}" width="${big}" height="${big}" rx="16" fill="${P.soft}" stroke="${P.accent}" stroke-width="3"/>`;
  s += rtlText(R - big / 2, baseline - big / 2 + 12, `${fa(trimNum(t.display))} کیلومترمربع`, { size: 33, color: P.accent, anchor: "middle" });
  s += rtlText(R - big / 2, baseline + 46, t.name, { size: 29, anchor: "middle" });
  const sx = 250;
  s += `<rect x="${sx}" y="${baseline - small}" width="${small}" height="${small}" rx="9" fill="${P.orange}"/>`;
  s += rtlText(sx + small / 2, baseline - small - 58, b.name, { size: 30, anchor: "middle" });
  s += rtlText(sx + small / 2, baseline - small - 20, `${fa(trimNum(b.display))} کیلومترمربع`, { size: 23, color: P.orange, anchor: "middle" });
  s += gapPill(CX, 372, "۳۵ برابر", "مساحت");
  return s;
}

// RNK-007 — diverging growth: positive bars right of the axis, negative left.
function chart007(a) {
  const negs = [...(a.bottom_items || []).filter((x) => x.value < 0)].reverse();
  const rows = [...a.top_items.slice(0, 3), ...negs];
  const axisX = 420, maxW = 360, y0 = 292, step = 42;
  let s = `<line x1="${axisX}" y1="262" x2="${axisX}" y2="${262 + rows.length * step + 8}" stroke="${P.ink}" stroke-width="3" stroke-opacity="0.7"/>`;
  s += rtlText(axisX + 300, 252, "رشد جمعیت", { size: 22, weight: 400, color: P.muted, anchor: "middle" });
  s += rtlText(axisX - 180, 252, "کاهش", { size: 22, weight: 400, color: P.orange, anchor: "middle" });
  rows.forEach((it, i) => {
    const y = y0 + i * step;
    const len = Math.max(10, Math.round((Math.abs(it.value) / 2.53) * maxW));
    const pos = it.value >= 0;
    const bx = pos ? axisX : axisX - len;
    s += `<rect x="${bx}" y="${y - 17}" width="${len}" height="24" rx="12" fill="${pos ? P.accentSoft[0] : P.orange}"/>`;
    s += rtlText(R, y + 3, it.name, { size: nameSize(it.name, 28) });
    if (pos) s += rtlText(axisX + len + 16, y + 3, fmtDisplay(it), { size: 24, color: P.accent, anchor: "start" });
    else s += rtlText(axisX - len - 16, y + 3, fmtDisplay(it), { size: 24, color: P.orange, anchor: "end" });
  });
  return s;
}

// RNK-009 — urban share as proportion tracks: Tehran 99.5% vs Khodaafrin 5.8%.
function chart009(a) {
  const t = a.top_items[0], b = a.bottom_items[0];
  const trackX = L, trackW = R - L;
  let s = "";
  const row = (it, y, caption, inside) => {
    const segW = Math.max(10, Math.round((it.value / 100) * trackW));
    let r = rtlText(R, y - 18, caption, { size: 25, weight: 400, color: P.muted });
    r += `<rect x="${trackX}" y="${y}" width="${trackW}" height="54" rx="27" fill="#E8E4D8"/>`;
    r += `<rect x="${trackX + trackW - segW}" y="${y}" width="${segW}" height="54" rx="27" fill="${P.accent}"/>`;
    if (inside) r += rtlText(R - 36, y + 38, `${it.name} · ${fmtDisplay(it)} شهری`, { size: 29, color: "#FFFFFF" });
    else {
      r += rtlText(trackX + trackW - segW - 22, y + 38, `${it.name} · ${fmtDisplay(it)} شهری`, { size: 29, color: P.ink });
    }
    return r;
  };
  s += row(t, 296, "شهری‌ترین شهرستان", true);
  s += row(b, 428, "روستایی‌ترین شهرستان", false);
  return s;
}

// RNK-010 — sex-ratio pictogram: Abu Musa men dots vs women dots (per 10).
function chart010(a) {
  const t = a.top_items[0], b = a.bottom_items[0];
  const men = Math.min(42, Math.round(t.value / 10));
  let s = "";
  const dotRow = (count, xRight, y, r, gapD, color) => {
    let d = "";
    for (let i = 0; i < count; i++) d += `<circle cx="${xRight - r - i * gapD}" cy="${y}" r="${r}" fill="${color}"/>`;
    return d;
  };
  s += rtlText(R, 292, `${t.name} · ${fa(trimNum(t.display))} مرد به ازای هر ۱۰۰ زن`, { size: 32, color: P.accent });
  let y = 330;
  for (let i = 0; i < men; i++) {
    const col = i % 14, rowI = Math.floor(i / 14);
    s += `<circle cx="${R - 14 - col * 36}" cy="${y + rowI * 36}" r="12" fill="${P.accent}"/>`;
  }
  y = 330 + Math.ceil(men / 14) * 36 + 34;
  s += dotRow(10, R, y, 12, 36, P.orange);
  s += rtlText(R, y + 52, `به ازای هر ۱۰۰ زن در ${t.name}`, { size: 25, weight: 400, color: P.muted });
  s += rtlText(R, 572, `${b.name}: تقریباً برابر (${fa(trimNum(b.display))} مرد)`, { size: 26, weight: 400, color: P.ink });
  return s;
}

// RNK-018 — route from Tehran: pins along a dashed road, distances along it.
function chart018(a) {
  const items = a.items.slice(0, 3);
  const y = 420, x0 = R - 90, maxKm = 36.8;
  const px = (v) => Math.round(x0 - 150 - Math.sqrt(v / maxKm) * 540);
  const lastX = px(items[items.length - 1].value);
  let s = `<line x1="${x0}" y1="${y}" x2="${lastX - 28}" y2="${y}" stroke="${P.muted}" stroke-width="4" stroke-dasharray="12 10" stroke-linecap="round"/>`;
  const pin = (x, cy, color, r = 13) => `<circle cx="${x}" cy="${cy}" r="${r}" fill="${color}"/><circle cx="${x}" cy="${cy}" r="${r + 7}" fill="none" stroke="${color}" stroke-width="3" stroke-opacity="0.45"/>`;
  s += pin(x0, y, P.accent, 17);
  s += rtlText(x0, y - 42, "تهران", { size: 34, color: P.accent, anchor: "middle" });
  items.forEach((it, i) => {
    const x = px(it.value);
    const above = i % 2 === 0;
    s += pin(x, y, P.warmDark, 11);
    if (above) {
      s += rtlText(x, y - 62, it.name, { size: 29, anchor: "middle" });
      s += rtlText(x, y - 28, fmtDisplay(it), { size: 23, weight: 400, color: P.muted, anchor: "middle" });
    } else {
      s += rtlText(x, y + 52, it.name, { size: 29, anchor: "middle" });
      s += rtlText(x, y + 84, fmtDisplay(it), { size: 23, weight: 400, color: P.muted, anchor: "middle" });
    }
  });
  return s;
}

// RNK-019 — donut: the top-10 provinces hold 63.5% of the population.
function chart019(a) {
  const c = 817.0, filled = 0.635 * c;
  let s = "";
  s += `<circle cx="335" cy="395" r="130" fill="none" stroke="#E3E0D5" stroke-width="46"/>`;
  s += `<circle cx="335" cy="395" r="130" fill="none" stroke="${P.accent}" stroke-width="46" stroke-dasharray="${filled} ${c}" transform="rotate(-90 335 395)" stroke-linecap="round"/>`;
  s += rtlText(335, 392, "۶۳٫۵٪", { size: 56, anchor: "middle" });
  s += rtlText(335, 434, "جمعیت کشور", { size: 26, weight: 400, color: P.muted, anchor: "middle" });
  s += rtlText(R, 336, "۱۰ استان پرجمعیت", { size: 38 });
  s += rtlText(R, 390, "حدود دوسوم جمعیت ایران", { size: 30, weight: 400, color: P.muted });
  s += rtlText(R, 452, "بزرگ‌ترین سهم: تهران ۱۶٫۶٪", { size: 29, color: P.accent });
  return s;
}

const hi = (arr) => arr.reduce((m, x) => (x.value > m.value ? x : m), arr[0]);
const lo = (arr) => arr.reduce((m, x) => (x.value < m.value ? x : m), arr[0]);
const degFmt = (it) => fmtDisplay(it).replace("°C", " درجه");
const meterFmt = (it) => fmtDisplay(it).replace(/m$/, " متر");
const cmFmt = (it) => fmtDisplay(it).replace(/cm$/, " سانتی‌متر");
const northFmt = (it) => fmtDisplay(it).replace("°N", " شمالی");
// All-negative series (cold months, below-sea elevations): bar length by depth/coldness.
function signedBars(a, fmt) {
  return vBars(a.items.map((it) => ({ ...it, value: Math.abs(it.value) })), { fmt });
}
// Ranked rows without proportional encoding (mixed-unit series like RNK-074).
function listRows(items) {
  let s = "";
  items.forEach((it, i) => {
    const y = 292 + i * 52;
    s += rtlText(R, y, it.name, { size: 27 });
    s += ltrText(L, y, fa(String(it.display ?? it.value)), { size: 27, color: P.accent });
    if (i < items.length - 1) s += `<line x1="${L}" y1="${y + 16}" x2="${R}" y2="${y + 16}" stroke="${P.line}" stroke-width="1.5"/>`;
  });
  return s;
}

// RNK-084 — the article itself states no official per-city crime table is published;
// honest header-only cover (shield + note), no fabricated ranking.
function chart084() {
  let s = "";
  s += `<path d="M600 288 L712 330 V424 C712 496 600 540 600 540 C600 540 488 496 488 424 V330 Z" fill="${P.soft}" stroke="${P.accent}" stroke-width="10" stroke-linejoin="round"/>`;
  s += rtlText(CX, 462, "؟", { size: 120, color: P.accent, anchor: "middle" });
  s += rtlText(CX, 592, "بدون جدول رسمی نرخ جرم، رتبه‌بندی شهرها ممکن نیست", { size: 26, color: P.muted, anchor: "middle" });
  return s;
}

const CHARTS = {
  "RNK-001": chart001,
  "RNK-002": chart002,
  "RNK-003": chart003,
  "RNK-004": chart004,
  "RNK-005": chart005,
  "RNK-006": chart006,
  "RNK-007": chart007,
  "RNK-008": (a) => hBars(a.items),
  "RNK-009": chart009,
  "RNK-010": chart010,
  "RNK-011": (a) => hBars(a.items),
  "RNK-012": (a) => vBars(a.items),
  "RNK-013": (a) => versusBars(a.top_items[0], a.bottom_items[0], { topFmt: fmtDisplay, botFmt: fmtDisplay, insideTop: true, ...ratioPill(a.top_items[0], a.bottom_items[0], "سالمندی") }),
  "RNK-014": (a) => vBars(a.items),
  "RNK-015": (a) => vBars(a.items),
  "RNK-016": (a) => versusBars(a.top_items[0], a.bottom_items[0], {
    topFmt: (it) => `${fmtDisplay(it)} کودک`,
    botFmt: (it) => `${fmtDisplay(it)} سالمند`,
    pillBig: null, pillSmall: "",
  }),
  "RNK-017": (a) => podium(a.items),
  "RNK-018": chart018,
  "RNK-019": chart019,
  "RNK-020": (a) => vBars(a.items),
  "RNK-021": (a) => podium(a.items),
  "RNK-022": (a) => vBars(a.items),
  "RNK-023": (a) => vBars(a.items),
  "RNK-024": (a) => vBars(a.items),
  "RNK-025": (a) => hBars(a.items),
  "RNK-026": (a) => vBars(a.items),
  "RNK-027": (a) => versusBars(a.top_items[0], a.bottom_items[0], { insideTop: true, topFmt: fmtDisplay, botFmt: fmtDisplay, pillBig: "۰٫۱۵", pillSmall: "فاصله" }),
  "RNK-028": (a) => versusBars(a.top_items[0], a.bottom_items[0], { topFmt: fmtDisplay, botFmt: fmtDisplay, insideTop: true, ...ratioPill(a.top_items[0], a.bottom_items[0], "تورم") }),
  "RNK-029": (a) => vBars(a.items),
  "RNK-030": (a) => vBars(a.items, { scale: "sqrt", fmt: (it) => `${fmtDisplay(it)} همت` }),
  "RNK-031": (a) => vBars(a.items),
  "RNK-032": (a) => vBars(a.items),
  "RNK-034": (a) => vBars(a.items),
  "RNK-035": (a) => vBars(a.items),
  "RNK-036": (a) => vBars(a.items),
  "RNK-037": (a) => vBars(a.items),
  "RNK-038": (a) => vBars(a.items),
  "RNK-039": (a) => vBars(a.items),
  "RNK-041": (a) => vBars(a.items),
  "RNK-042": (a) => vBars(a.items),
  "RNK-043": (a) => vBars(a.items),
  "RNK-044": (a) => vBars(a.items),
  "RNK-045": (a) => vBars(a.items),
  "RNK-046": (a) => vBars(a.items),
  "RNK-047": (a) => listRows(a.items),
  "RNK-048": (a) => vBars(a.items),
  "RNK-049": (a) => vBars(a.items),
  "RNK-050": (a) => vBars(a.items),
  "RNK-053": (a) => vBars(a.items),
  "RNK-059": (a) => vBars(a.items),
  "RNK-060": (a) => vBars(a.items),
  "RNK-063": (a) => vBars(a.items),
  "RNK-064": (a) => vBars(a.items),
  "RNK-065": (a) => vBars(a.items),
  "RNK-066": (a) => vBars(a.items),
  "RNK-067": (a) => vBars(a.items),
  "RNK-070": (a) => vBars(a.items),
  "RNK-071": (a) => vBars(a.items),
  "RNK-072": (a) => vBars(a.items),
  "RNK-073": (a) => vBars(a.items),
  "RNK-075": (a) => vBars(a.items),
  "RNK-076": (a) => vBars(a.items),
  "RNK-077": (a) => vBars(a.items),
  "RNK-078": (a) => vBars(a.items),
  "RNK-079": (a) => vBars(a.items),
  "RNK-080": (a) => vBars(a.items),
  "RNK-081": (a) => vBars(a.items),
  "RNK-082": (a) => vBars(a.items),
  "RNK-086": (a) => vBars(a.items),
  "RNK-087": (a) => vBars(a.items),
  "RNK-091": (a) => vBars(a.items),
  "RNK-092": (a) => vBars(a.items),
  "RNK-093": (a) => vBars(a.items),
  "RNK-094": (a) => vBars(a.items),
  "RNK-095": (a) => vBars(a.items),
  "RNK-096": (a) => vBars(a.items),
  "RNK-098": (a) => vBars(a.items),
  "RNK-099": (a) => vBars(a.items),
  "RNK-033": (a) => versusBars(hi(a.top_items), lo(a.bottom_items), { topFmt: fmtDisplay, botFmt: fmtDisplay, insideTop: true, ...ratioPill(hi(a.top_items), lo(a.bottom_items), "بیکاری") }),
  "RNK-040": (a) => versusBars(hi(a.top_items), lo(a.bottom_items), { topFmt: fmtDisplay, botFmt: fmtDisplay, insideTop: true, ...ratioPill(hi(a.top_items), lo(a.bottom_items), "بیکاری") }),
  "RNK-052": (a) => versusBars(hi(a.top_items), lo(a.bottom_items), { topFmt: fmtDisplay, botFmt: fmtDisplay, insideTop: true, ...ratioPill(hi(a.top_items), lo(a.bottom_items), "بارش") }),
  "RNK-054": (a) => versusBars(hi(a.top_items), lo(a.bottom_items), { topFmt: fmtDisplay, botFmt: fmtDisplay, insideTop: true, ...ratioPill(hi(a.top_items), lo(a.bottom_items), "رطوبت") }),
  "RNK-083": (a) => versusBars(hi(a.top_items), lo(a.bottom_items), { topFmt: fmtDisplay, botFmt: fmtDisplay, insideTop: true, ...ratioPill(hi(a.top_items), lo(a.bottom_items), "پزشک") }),
  "RNK-085": (a) => versusBars(hi(a.top_items), lo(a.bottom_items), { topFmt: fmtDisplay, botFmt: fmtDisplay, ...ratioPill(hi(a.top_items), lo(a.bottom_items), "نزاع") }),
  "RNK-088": (a) => versusBars(hi(a.top_items), lo(a.bottom_items), { topFmt: fmtDisplay, botFmt: fmtDisplay, insideTop: true, ...ratioPill(hi(a.top_items), lo(a.bottom_items), "زلزله") }),
  "RNK-090": (a) => versusBars(hi(a.top_items), lo(a.bottom_items), { topFmt: fmtDisplay, botFmt: fmtDisplay, insideTop: true, ...ratioPill(hi(a.top_items), lo(a.bottom_items), "عمر") }),
  "RNK-097": (a) => versusBars(hi(a.top_items), lo(a.bottom_items), { topFmt: fmtDisplay, botFmt: fmtDisplay, insideTop: true, ...ratioPill(hi(a.top_items), lo(a.bottom_items), "امتیاز") }),
  "RNK-100": (a) => versusBars(hi(a.top_items), lo(a.bottom_items), { topFmt: fmtDisplay, botFmt: fmtDisplay, insideTop: true, ...ratioPill(hi(a.top_items), lo(a.bottom_items), "امتیاز") }),
  "RNK-069": (a) => versusBars(hi(a.top_items), lo(a.bottom_items), { topFmt: meterFmt, botFmt: meterFmt, insideTop: true, ...ratioPill(hi(a.top_items), lo(a.bottom_items), "ارتفاع") }),
  "RNK-051": (a) => versusBars(a.hot_items[0], a.cold_items[0], { insideTop: true, topFmt: degFmt, botFmt: degFmt, pillBig: null, pillSmall: "" }),
  "RNK-055": (a) => signedBars(a, degFmt),
  "RNK-056": (a) => vBars(a.items, { fmt: degFmt }),
  "RNK-057": (a) => versusBars(hi(a.top_items), lo(a.bottom_items), { insideTop: true, topFmt: degFmt, botFmt: degFmt, pillBig: null, pillSmall: "" }),
  "RNK-058": (a) => vBars(a.items, { fmt: degFmt }),
  "RNK-061": (a) => vBars(a.items, { fmt: meterFmt }),
  "RNK-062": (a) => signedBars(a, (it) => `${fa(String(Math.abs(it.value)))} متر`),
  "RNK-068": (a) => versusBars(hi(a.top_items), lo(a.bottom_items), { insideTop: true, topFmt: northFmt, botFmt: northFmt, pillBig: null, pillSmall: "" }),
  "RNK-074": (a) => listRows(a.items),
  "RNK-089": (a) => vBars(a.items, { fmt: cmFmt }),
  "RNK-084": (a) => chart084(a),
};

function svgFor(art) {
  const chart = CHARTS[art.id];
  if (!chart) throw new Error(`No featured chart for ${art.id} yet`);
  const cluster = CLUSTERS.get(art.id) || "جمعیت و مقیاس";
  P = { ...BASE_P, ...(CLUSTER_PALETTES[cluster] || CLUSTER_PALETTES["جمعیت و مقیاس"]), soft: (CLUSTER_PALETTES[cluster] || {}).soft || BASE_P.blueSoft };
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  <rect width="1200" height="675" fill="${P.bg}"/>
  <circle cx="1120" cy="60" r="190" fill="${P.accent}" fill-opacity="0.05"/>
  <circle cx="70" cy="620" r="170" fill="${P.warm}" fill-opacity="0.05"/>
  ${header(art)}
  ${chart(art)}
  ${footer(art)}
  </svg>`;
}

async function main() {
  const arg = process.argv.find((v) => v.startsWith("--ids="));
  const outArg = process.argv.find((v) => v.startsWith("--out="));
  const OUT = outArg ? path.resolve(ROOT, outArg.slice("--out=".length)) : path.join(ROOT, "deliverables/rnk-featured-samples");
  fs.mkdirSync(OUT, { recursive: true });
  const ids = arg ? arg.slice("--ids=".length).split(",").filter(Boolean) : ["RNK-001", "RNK-002", "RNK-003", "RNK-004", "RNK-005"];
  const articles = loadArticles();
  const pngs = [];
  for (const id of ids) {
    const art = articles.get(id);
    if (!art) throw new Error(`Article ${id} not found in infographic batch JSONs`);
    const svg = svgFor(art);
    const png = await sharp(Buffer.from(svg)).png().toBuffer();
    fs.writeFileSync(path.join(OUT, `${id}-cover.png`), png);
    const webp = await sharp(png).webp({ quality: 90 }).toBuffer();
    fs.writeFileSync(path.join(OUT, `${id}-cover.webp`), webp);
    pngs.push({ id, png });
    console.log(id, "webp", webp.length, "png", png.length);
  }
  // Contact sheet: samples at 600px cells (+specs tile) + thumbnail strip of the first five.
  const cellW = 600, cellH = 338, gap = 14, pad = 20;
  const sheetW = pad * 2 + cellW * 2 + gap;
  const rows = Math.ceil((pngs.length + 1) / 2);
  const sheetH = pad * 2 + rows * (cellH + gap) - gap + 230;
  const comps = [];
  for (let i = 0; i < pngs.length; i++) {
    const resized = await sharp(pngs[i].png).resize(cellW, cellH).png().toBuffer();
    comps.push({ input: resized, left: pad + (i % 2) * (cellW + gap), top: pad + Math.floor(i / 2) * (cellH + gap) });
  }
  const specTile = `<svg xmlns="http://www.w3.org/2000/svg" width="${cellW}" height="${cellH}">
    <rect width="${cellW}" height="${cellH}" fill="${P.ink}"/>
    ${rtlText(cellW - 36, 84, "تصویر شاخص RNK", { size: 33, color: "#FFFFFF" })}
    ${rtlText(cellW - 36, 136, "ساده و مینیمال · یک نمودار گرافیکی مرتبط با موضوع", { size: 24, weight: 400, color: "#CBD5E1" })}
    ${rtlText(cellW - 36, 176, "سایز استاندارد: ۱۲۰۰×۶۷۵ · WebP", { size: 24, weight: 400, color: "#CBD5E1" })}
    ${rtlText(cellW - 36, 214, "همین تصویر، تصویر شاخص است؛ تصویر قدیمی داخل متن", { size: 24, weight: 400, color: "#CBD5E1" })}
    ${rtlText(cellW - 36, 254, "حاشیهٔ امن: بدون برش در کارت‌های آرشیو", { size: 24, weight: 400, color: "#CBD5E1" })}
    ${rtlText(cellW - 36, 302, "خوانا در بندانگشتی · حداکثر ۳ برچسب داده", { size: 24, color: P.warm })}
  </svg>`;
  const specIdx = pngs.length;
  comps.push({ input: Buffer.from(specTile), left: pad + (specIdx % 2) * (cellW + gap), top: pad + Math.floor(specIdx / 2) * (cellH + gap) });
  const thumbW = 236, thumbH = 133;
  const thumbY = pad + rows * (cellH + gap) - gap + 22;
  for (let i = 0; i < Math.min(5, pngs.length); i++) {
    const t = await sharp(pngs[i].png).resize(thumbW, thumbH).png().toBuffer();
    const step = (sheetW - pad * 2 - 5 * thumbW) / 4;
    comps.push({ input: t, left: Math.round(pad + i * (thumbW + step)), top: thumbY + 36 });
  }
  const sheet = await sharp({ create: { width: sheetW, height: sheetH, channels: 4, background: "#E8E4D8" } })
    .composite(comps).png().toBuffer();
  fs.writeFileSync(path.join(OUT, "contact-sheet.png"), sheet);
  console.log("contact-sheet.png", sheet.length);
}

main().catch((e) => { console.error(e); process.exit(1); });

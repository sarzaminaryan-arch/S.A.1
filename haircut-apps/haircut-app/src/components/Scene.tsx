// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
// Original vector scenes (web mirror of lib/widgets/scene_painter.dart).
// Colour code: red = cutting line, blue = hand movement, green = guide lines.

import { useEffect, useRef, useState } from "react";
import { fa, LRI, PDI } from "../lib/persian";

export const C_CUT = "#e53935";
export const C_MOVE = "#1e88e5";
export const C_GUIDE = "#43a047";
const HAIR = "#6d4c41";
const HAIR_LIGHT = "#8d6e63";
const SKIN = "#f3d9c8";
const STROKE = "#5d4037";

const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ease = (x: number) => x * x * (3 - 2 * x);
const rad = (d: number) => (d * Math.PI) / 180;

export function angleAt(t: number, angles: number[]): number {
  let arr = angles.length ? [...angles] : [0, 45];
  if (arr[0] !== 0) arr = [0, ...arr];
  if (arr.length === 1) arr = [0, 45];
  const pos = clamp(t) * (arr.length - 1);
  const i = Math.min(arr.length - 2, Math.floor(pos));
  const f = ease(pos - i);
  return arr[i] + (arr[i + 1] - arr[i]) * f;
}

function arcPath(cx: number, cy: number, r: number, a0: number, a1: number) {
  // angles in degrees, clockwise from +x in screen space
  const x0 = cx + r * Math.cos(rad(a0));
  const y0 = cy + r * Math.sin(rad(a0));
  const x1 = cx + r * Math.cos(rad(a1));
  const y1 = cy + r * Math.sin(rad(a1));
  const large = Math.abs(a1 - a0) > 180 ? 1 : 0;
  const sweep = a1 >= a0 ? 1 : 0;
  return `M ${x0} ${y0} A ${r} ${r} 0 ${large} ${sweep} ${x1} ${y1}`;
}

function Defs() {
  return (
    <defs>
      <marker id="arrowBlue" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0 0 L10 5 L0 10 z" fill={C_MOVE} />
      </marker>
      <marker id="arrowRed" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0 0 L10 5 L0 10 z" fill={C_CUT} />
      </marker>
    </defs>
  );
}

function Scissors({ x, y, rot = 0, open = 20, scale = 1 }: { x: number; y: number; rot?: number; open?: number; scale?: number }) {
  const blade = (sign: number) => (
    <g transform={`rotate(${sign * (open / 2)})`}>
      <path d="M0 0 L84 -2.5 L84 0 Z" fill="#cfd8dc" stroke="#546e7a" strokeWidth="1.5" strokeLinejoin="round" />
      <line x1="0" y1="0" x2="-14" y2={sign * 5} stroke="#546e7a" strokeWidth="4" strokeLinecap="round" />
      <ellipse cx="-24" cy={sign * 9} rx="11" ry="8" fill="none" stroke="#546e7a" strokeWidth="3.5" />
    </g>
  );
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${scale})`}>
      {blade(-1)}
      {blade(1)}
      <circle r="3.5" fill="#37474f" />
    </g>
  );
}

function Label({ x, y, text, size = 13, fill = "#455a64", anchor = "middle", weight = 400 }: { x: number; y: number; text: string; size?: number; fill?: string; anchor?: "middle" | "start" | "end"; weight?: number }) {
  return (
    <text x={x} y={y} fontSize={size} fill={fill} textAnchor={anchor} fontWeight={weight} style={{ fontFamily: "Vazirmatn, Tahoma, sans-serif" }}>
      {text}
    </text>
  );
}

/* ---------------- individual scenes ---------------- */

function ToolsScene({ t }: { t: number }) {
  const open = 10 + 24 * Math.abs(Math.sin(t * Math.PI * 4));
  return (
    <g>
      <Scissors x={150} y={120} rot={-8} open={open} scale={1.15} />
      <line x1="245" y1="112" x2="285" y2="108" stroke={C_CUT} strokeWidth="3" strokeDasharray="6 5" />
      <path d="M118 80 q-26 8 -4 34" fill="none" stroke={C_MOVE} strokeWidth="3" markerEnd="url(#arrowBlue)" />
      <Label x={150} y={180} text="قیچی کوتاهی" fill={C_CUT} weight={700} />
      {/* comb */}
      <g transform="translate(240 190)">
        <rect x="0" y="0" width="120" height="22" rx="6" fill="#ffcc80" stroke="#8d6e63" strokeWidth="2" />
        {Array.from({ length: 16 }).map((_, i) => (
          <line key={i} x1={6 + i * 7.2} y1="22" x2={6 + i * 7.2} y2={36 - (i > 7 ? 5 : 0)} stroke="#8d6e63" strokeWidth="2.5" strokeLinecap="round" />
        ))}
      </g>
      <Label x={300} y={242} text="شانه" weight={700} />
      {/* clip */}
      <g transform={`translate(70 ${196 + Math.sin(t * 6.28) * 3})`}>
        <path d="M0 0 h70 a8 8 0 0 1 0 16 h-70 a8 8 0 0 1 0 -16 z" fill="#b39ddb" stroke="#5e35b1" strokeWidth="2" />
        <line x1="8" y1="8" x2="62" y2="8" stroke="#5e35b1" strokeWidth="2" />
      </g>
      <Label x={105} y={242} text="گیره" weight={700} />
      <Label x={200} y={30} text="ابزار را با نوک رو به پایین جابه‌جا کنید" size={12} />
    </g>
  );
}

function SectioningScene({ t }: { t: number }) {
  const p1 = clamp(t * 3);
  const p2 = clamp(t * 3 - 1);
  const show = clamp((t - 0.62) * 4);
  const ang = -90 + 360 * clamp((t - 0.7) / 0.3) * 0.25;
  return (
    <g>
      <ellipse cx="102" cy="150" rx="11" ry="20" fill={SKIN} stroke={STROKE} strokeWidth="2" />
      <ellipse cx="298" cy="150" rx="11" ry="20" fill={SKIN} stroke={STROKE} strokeWidth="2" />
      <circle cx="200" cy="150" r="96" fill={HAIR_LIGHT} stroke={STROKE} strokeWidth="2.5" />
      <path d="M188 56 L200 36 L212 56 z" fill={SKIN} stroke={STROKE} strokeWidth="2" />
      <line x1="200" y1="54" x2="200" y2={54 + 192 * p1} stroke={C_GUIDE} strokeWidth="4" strokeLinecap="round" strokeDasharray="10 6" />
      <line x1="104" y1="150" x2={104 + 192 * p2} y2="150" stroke={C_GUIDE} strokeWidth="4" strokeLinecap="round" strokeDasharray="10 6" />
      {[
        [158, 108, "۱"],
        [242, 108, "۲"],
        [158, 200, "۳"],
        [242, 200, "۴"],
      ].map(([x, y, n]) => (
        <g key={String(n)} opacity={show}>
          <circle cx={x as number} cy={(y as number) - 5} r="15" fill="#fff" stroke={C_GUIDE} strokeWidth="2.5" />
          <Label x={x as number} y={y as number} text={String(n)} size={16} fill="#2e7d32" weight={700} />
        </g>
      ))}
      <path d={arcPath(200, 150, 62, -90, ang)} fill="none" stroke={C_MOVE} strokeWidth="4" markerEnd="url(#arrowBlue)" opacity={clamp((t - 0.7) * 6)} />
      <Label x={200} y={26} text="جلو" size={12} />
      <Label x={200} y={278} text="پشت سر" size={12} />
    </g>
  );
}

function AngleScene({ t, angles }: { t: number; angles: number[] }) {
  const th = angleAt(t, angles);
  const cx = 200;
  const cy = 165;
  const R = 52;
  const ex = cx + R * Math.cos(rad(th));
  const ey = cy - R * Math.sin(rad(th));
  const open = 8 + 14 * Math.abs(Math.sin(t * 40));
  const dx = Math.cos(rad(th));
  const dy = -Math.sin(rad(th));
  return (
    <g>
      <rect x="186" y="40" width="28" height="230" rx="14" fill={HAIR} opacity="0.85" />
      <line x1="40" y1={cy} x2="360" y2={cy} stroke={C_GUIDE} strokeWidth="3" strokeDasharray="8 6" />
      <Label x={352} y={cy + 20} text="خط افق" size={12} fill="#2e7d32" anchor="end" />
      <line x1={cx - dx * 130} y1={cy - dy * 130} x2={cx + dx * 130} y2={cy + dy * 130} stroke={C_CUT} strokeWidth="3.5" strokeDasharray="9 6" />
      <path d={arcPath(cx, cy, R, 0, -th)} fill="none" stroke="#546e7a" strokeWidth="2.5" />
      <path d={arcPath(cx, cy, 78, -th - 6 > -170 ? -th - 6 : -170, -th - 40)} fill="none" stroke={C_MOVE} strokeWidth="3.5" markerEnd="url(#arrowBlue)" opacity="0.9" />
      <Scissors x={cx} y={cy} rot={-th} open={open} scale={0.95} />
      <circle cx={ex} cy={ey} r="3" fill="#546e7a" />
      <rect x="236" y="46" width="108" height="42" rx="12" fill="#fff" stroke={C_CUT} strokeWidth="2" />
      <Label x={290} y={75} text={`${fa(Math.round(th))}°`} size={24} fill={C_CUT} weight={700} />
    </g>
  );
}

function ElevationScene({ t, angles }: { t: number; angles: number[] }) {
  const e = angleAt(t, angles.length ? angles : [0, 90]);
  const rx = 188;
  const ry = 120;
  const L = 120;
  const dirx = Math.sin(rad(e));
  const diry = Math.cos(rad(e));
  const ex = rx + L * dirx;
  const ey = ry + L * diry;
  const px = -diry;
  const py = dirx;
  return (
    <g>
      <circle cx="120" cy="125" r="68" fill={HAIR} stroke={STROKE} strokeWidth="2" />
      <ellipse cx="108" cy="135" rx="50" ry="56" fill={SKIN} stroke={STROKE} strokeWidth="2" />
      <path d="M62 130 l-14 8 l14 8" fill={SKIN} stroke={STROKE} strokeWidth="2" />
      <rect x="132" y="185" width="30" height="60" rx="10" fill={SKIN} stroke={STROKE} strokeWidth="2" />
      <line x1={rx} y1={ry} x2={rx} y2={ry + L} stroke={C_GUIDE} strokeWidth="2.5" strokeDasharray="6 5" />
      <line x1={rx} y1={ry} x2={ex} y2={ey} stroke={HAIR} strokeWidth="9" strokeLinecap="round" />
      <path d={arcPath(rx, ry, 62, 90 - e, 90)} fill="none" stroke={C_MOVE} strokeWidth="3.5" markerStart="url(#arrowBlue)" />
      <circle cx={rx + L * 0.55 * dirx} cy={ry + L * 0.55 * diry} r="11" fill="#ffccbc" stroke="#d84315" strokeWidth="2" />
      <line x1={ex - px * 26} y1={ey - py * 26} x2={ex + px * 26} y2={ey + py * 26} stroke={C_CUT} strokeWidth="3.5" strokeDasharray="7 5" />
      <rect x="262" y="40" width="108" height="42" rx="12" fill="#fff" stroke={C_MOVE} strokeWidth="2" />
      <Label x={316} y={69} text={`${fa(Math.round(e))}°`} size={24} fill={C_MOVE} weight={700} />
      <Label x={316} y={100} text="بالابردن مو" size={12} />
    </g>
  );
}

function OverDirectionScene({ t }: { t: number }) {
  const k = ease(clamp(t * 1.4));
  const roots = [80, 105, 130, 155, 180];
  return (
    <g>
      <circle cx="110" cy="130" r="68" fill={HAIR} stroke={STROKE} strokeWidth="2" />
      <ellipse cx="98" cy="140" rx="48" ry="54" fill={SKIN} stroke={STROKE} strokeWidth="2" />
      {roots.map((y, i) => {
        const tx = 180 + (240 - 30 * i * 0.2) * 0 + 130;
        const ty = 140 + (i - 2) * 6;
        const x = 178 + (tx - 178) * k;
        const yy = y + (ty - y) * k;
        return <line key={i} x1={178} y1={y} x2={x} y2={yy} stroke={HAIR} strokeWidth="7" strokeLinecap="round" />;
      })}
      <line x1="312" y1="95" x2="312" y2="190" stroke={C_CUT} strokeWidth="3.5" strokeDasharray="7 5" />
      <path d="M200 215 H300" stroke={C_MOVE} strokeWidth="4" fill="none" markerEnd="url(#arrowBlue)" />
      <Label x={250} y={240} text="جهت کشش مو" size={12} fill={C_MOVE} />
      <Label x={312} y={84} text="خط برش" size={12} fill={C_CUT} />
    </g>
  );
}

const PROFILE: Record<string, { pts: [number, number][]; label: string }> = {
  profile_onelength: { pts: [[196, 220], [150, 220], [112, 220]], label: "یک‌طول" },
  profile_layered: { pts: [[196, 228], [172, 196], [150, 214], [128, 186], [108, 200]], label: "لایه‌بندی" },
  profile_graduated: { pts: [[196, 214], [160, 198], [124, 172]], label: "پلکانی" },
  profile_bob: { pts: [[196, 168], [150, 182], [104, 196]], label: "باب" },
};

function pointOn(pts: [number, number][], u: number) {
  const segs = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
  const total = segs.reduce((a, b) => a + b, 0);
  let d = clamp(u) * total;
  for (let i = 0; i < segs.length; i++) {
    if (d <= segs[i] || i === segs.length - 1) {
      const f = segs[i] ? clamp(d / segs[i]) : 0;
      const [x0, y0] = pts[i];
      const [x1, y1] = pts[i + 1];
      return { x: x0 + (x1 - x0) * f, y: y0 + (y1 - y0) * f, ang: (Math.atan2(y1 - y0, x1 - x0) * 180) / Math.PI };
    }
    d -= segs[i];
  }
  return { x: pts[0][0], y: pts[0][1], ang: 180 };
}

function ProfileScene({ t, scene }: { t: number; scene: string }) {
  const def = PROFILE[scene] ?? PROFILE.profile_onelength;
  const pts = def.pts;
  const pos = pointOn(pts, ease(t));
  const poly = pts.map(([x, y]) => `L ${x} ${y}`).join(" ");
  const cutPath = "M " + pts.map(([x, y]) => `${x} ${y}`).join(" L ");
  const drawn = pts.filter((_, i) => i / (pts.length - 1) <= ease(t) + 0.0001);
  return (
    <g>
      <path d={`M 66 120 C 66 40 186 38 198 118 ${poly} L 98 ${pts[pts.length - 1][1] - 10} Z`} fill={HAIR} stroke={STROKE} strokeWidth="2" />
      <ellipse cx="116" cy="130" rx="50" ry="58" fill={SKIN} stroke={STROKE} strokeWidth="2" />
      <path d="M68 128 l-14 9 l14 8" fill={SKIN} stroke={STROKE} strokeWidth="2" />
      <rect x="128" y="182" width="30" height="40" rx="10" fill={SKIN} stroke={STROKE} strokeWidth="2" />
      <path d={cutPath} fill="none" stroke={C_CUT} strokeWidth="3.5" strokeDasharray="7 5" opacity="0.45" />
      {drawn.length > 1 && <path d={"M " + drawn.map(([x, y]) => `${x} ${y}`).join(" L ")} fill="none" stroke={C_CUT} strokeWidth="3.5" />}
      <Scissors x={pos.x} y={pos.y} rot={pos.ang + 180 > 180 ? pos.ang - 180 : pos.ang + 180} open={10 + 18 * Math.abs(Math.sin(t * 50))} scale={0.6} />
      <path d="M232 100 V160" stroke={C_MOVE} strokeWidth="3.5" fill="none" markerEnd="url(#arrowBlue)" />
      <line x1="214" y1="70" x2="214" y2={pts[0][1]} stroke={C_GUIDE} strokeWidth="2" strokeDasharray="5 5" />
      <Label x={300} y={56} text={def.label} size={15} weight={700} />
    </g>
  );
}

function GrowthScene({ t }: { t: number }) {
  const segs = [
    { a0: -90, a1: 162, color: "#43a047", fa: "رشد", en: "Anagen" },
    { a0: 162, a1: 198, color: "#fb8c00", fa: "گذار", en: "Catagen" },
    { a0: 198, a1: 270, color: "#90a4ae", fa: "استراحت", en: "Telogen" },
  ];
  const cur = -90 + 360 * t;
  const active = segs.find((s) => cur >= s.a0 && cur < s.a1) ?? segs[2];
  const mx = 200 + 84 * Math.cos(rad(cur));
  const my = 150 + 84 * Math.sin(rad(cur));
  return (
    <g>
      {segs.map((s) => (
        <path key={s.en} d={arcPath(200, 150, 84, s.a0 + 1, s.a1 - 1)} fill="none" stroke={s.color} strokeWidth={s === active ? 30 : 22} strokeLinecap="butt" opacity={s === active ? 1 : 0.55} />
      ))}
      <circle cx={mx} cy={my} r="9" fill="#fff" stroke={C_MOVE} strokeWidth="3.5" />
      <Label x={200} y={146} text={active.fa} size={20} weight={700} fill="#37474f" />
      <Label x={200} y={170} text={`${LRI}${active.en}${PDI}`} size={13} />
      <Label x={332} y={44} text="رشد" size={12} fill="#2e7d32" weight={700} />
      <Label x={66} y={262} text="استراحت" size={12} fill="#607d8b" weight={700} />
      <Label x={66} y={44} text="گذار" size={12} fill="#ef6c00" weight={700} />
      <Label x={200} y={284} text="نمای ساده‌شده؛ زمان‌ها در افراد متفاوت است" size={11} />
    </g>
  );
}

function StructureScene({ t }: { t: number }) {
  const layer = Math.floor(clamp(t, 0, 0.999) * 3);
  const layers = [
    { r: 88, label: "کوتیکول مو", sub: "Cuticle", color: "#a1887f" },
    { r: 66, label: "قشر مو", sub: "Cortex", color: "#c8a58f" },
    { r: 24, label: "مغز مو", sub: "Medulla", color: "#efd9c8" },
  ];
  return (
    <g>
      <circle cx="140" cy="150" r="88" fill="#a1887f" stroke={layer === 0 ? C_MOVE : STROKE} strokeWidth={layer === 0 ? 6 : 2} />
      <circle cx="140" cy="150" r="76" fill="#fff" opacity="0.25" />
      <circle cx="140" cy="150" r="66" fill="#c8a58f" stroke={layer === 1 ? C_MOVE : STROKE} strokeWidth={layer === 1 ? 6 : 2} />
      <circle cx="140" cy="150" r="24" fill="#efd9c8" stroke={layer === 2 ? C_MOVE : STROKE} strokeWidth={layer === 2 ? 6 : 2} />
      {layers.map((l, i) => {
        const y = 80 + i * 70;
        return (
          <g key={l.sub} opacity={i === layer ? 1 : 0.55}>
            <line x1="236" y1={y} x2={140 + l.r * 0.7 * Math.cos(rad(-30 + i * 10))} y2={150 - l.r * 0.5 * (i === 2 ? 0.2 : 0.6) * (i === 0 ? 1 : 0.6)} stroke={C_GUIDE} strokeWidth="2" />
            <Label x={246} y={y + 4} text={l.label} size={14} anchor="start" weight={700} fill="#37474f" />
            <Label x={246} y={y + 22} text={`${LRI}${l.sub}${PDI}`} size={11} anchor="start" />
          </g>
        );
      })}
      <Label x={140} y={272} text="برش عرضی ساده‌شده ساقه مو" size={12} />
    </g>
  );
}

function WashScene({ t }: { t: number }) {
  const drops = Array.from({ length: 12 }).map((_, i) => {
    const p = (t * 3 + i / 12) % 1;
    return { x: 90 + ((i * 53) % 220), y: 20 + p * 210, o: 1 - p * 0.5 };
  });
  const mx = 200 + 14 * Math.cos(t * Math.PI * 8);
  const my = 96 + 10 * Math.sin(t * Math.PI * 8);
  return (
    <g>
      <path d="M90 190 A110 110 0 0 1 310 190 Z" fill={SKIN} stroke={STROKE} strokeWidth="2.5" />
      {Array.from({ length: 15 }).map((_, i) => {
        const a = 180 + (i * 180) / 14;
        const x = 200 + 110 * Math.cos(rad(a));
        const y = 190 + 110 * Math.sin(rad(a));
        return <line key={i} x1={x} y1={y} x2={x + (x - 200) * 0.18} y2={y + 70} stroke={HAIR} strokeWidth="4" strokeLinecap="round" />;
      })}
      {drops.map((d, i) => (
        <path key={i} d={`M${d.x} ${d.y} q-5 8 0 12 q5 -4 0 -12z`} fill={C_MOVE} opacity={d.o} />
      ))}
      <circle cx={mx} cy={my} r="10" fill="#ffccbc" stroke="#d84315" strokeWidth="2" />
      <path d="M170 74 q30 -26 60 0" fill="none" stroke={C_MOVE} strokeWidth="3" markerEnd="url(#arrowBlue)" />
      <Label x={200} y={276} text="ماساژ با نوک انگشت و آب ولرم" size={12} />
    </g>
  );
}

function DryerScene({ t }: { t: number }) {
  const a = 18 * (1 - ease(clamp(t * 1.2)));
  const by = 70 + 150 * ease(t);
  return (
    <g>
      <g transform="translate(34 110) rotate(8)">
        <rect x="0" y="0" width="70" height="42" rx="14" fill="#f48fb1" stroke="#ad1457" strokeWidth="2" />
        <rect x="70" y="10" width="34" height="22" rx="4" fill="#ce93d8" stroke="#6a1b9a" strokeWidth="2" />
        <rect x="14" y="40" width="20" height="46" rx="8" fill="#f48fb1" stroke="#ad1457" strokeWidth="2" />
      </g>
      {[0, 1, 2].map((i) => (
        <line key={i} x1="150" y1={128 + i * 14} x2="262" y2={118 + i * 22} stroke={C_MOVE} strokeWidth="3.5" strokeLinecap="round" strokeDasharray="14 10" strokeDashoffset={-t * 240} markerEnd="url(#arrowBlue)" />
      ))}
      <path d={`M300 40 C ${300 + a} 110, ${300 - a} 180, 300 260`} fill="none" stroke={HAIR} strokeWidth="14" strokeLinecap="round" />
      <g transform={`translate(300 ${by})`}>
        <circle r="17" fill="#ffe0b2" stroke="#8d6e63" strokeWidth="2.5" />
        {Array.from({ length: 10 }).map((_, i) => (
          <line key={i} x1="0" y1="0" x2={17 * Math.cos(rad(i * 36))} y2={17 * Math.sin(rad(i * 36))} stroke="#8d6e63" strokeWidth="1.5" />
        ))}
      </g>
      <path d="M338 70 V240" stroke={C_MOVE} strokeWidth="3.5" fill="none" markerEnd="url(#arrowBlue)" />
      <Label x={200} y={282} text="جهت هوا: از ریشه به سمت انتها" size={12} />
    </g>
  );
}

function HeatScene({ t }: { t: number }) {
  const pulse = 1 + 0.12 * Math.sin(t * Math.PI * 8);
  const py = 150 - 6 * Math.sin(t * Math.PI * 4);
  return (
    <g>
      <g transform="translate(28 112)">
        <rect x="0" y="0" width="60" height="36" rx="12" fill="#f48fb1" stroke="#ad1457" strokeWidth="2" />
        <rect x="60" y="8" width="26" height="20" rx="4" fill="#ce93d8" stroke="#6a1b9a" strokeWidth="2" />
      </g>
      {[0, 1, 2].map((i) => (
        <path key={i} d={`M120 ${122 + i * 12} q 14 -8 28 0 t 28 0`} fill="none" stroke="#fb8c00" strokeWidth="3" opacity={0.4 + 0.6 * ((t * 3 + i * 0.3) % 1)} />
      ))}
      <line x1="116" y1="190" x2="234" y2="190" stroke={C_GUIDE} strokeWidth="3" markerStart="url(#arrowBlue)" markerEnd="url(#arrowBlue)" />
      <Label x={175} y={212} text="حدود ۱۵ سانتی‌متر" size={13} fill="#2e7d32" weight={700} />
      <path d="M250 50 C 262 110, 238 180, 250 250" fill="none" stroke={HAIR} strokeWidth="14" strokeLinecap="round" />
      {/* thermometer-like gauge */}
      <rect x="320" y="50" width="26" height="190" rx="13" fill="#eceff1" stroke="#90a4ae" strokeWidth="2" />
      <rect x="320" y="50" width="26" height="63" rx="13" fill="#ef5350" opacity="0.8" />
      <rect x="320" y="113" width="26" height="64" fill="#ffca28" opacity="0.9" />
      <rect x="320" y="177" width="26" height="63" rx="13" fill="#66bb6a" opacity="0.85" />
      <g transform={`translate(0 ${py - 150 + 20})`}>
        <circle cx="333" cy="145" r={9 * pulse} fill="#fff" stroke={C_MOVE} strokeWidth="3.5" />
      </g>
      <Label x={308} y={86} text="بالا" size={11} anchor="end" />
      <Label x={308} y={150} text="متوسط" size={11} anchor="end" weight={700} />
      <Label x={308} y={214} text="پایین" size={11} anchor="end" />
    </g>
  );
}

function PlateScene({ t }: { t: number }) {
  const items = [
    { fa: "پروتئین", color: "#ef9a9a" },
    { fa: "آهن", color: "#ce93d8" },
    { fa: "روی", color: "#90caf9" },
    { fa: "آب و سبزیجات", color: "#a5d6a7" },
  ];
  const active = Math.floor(clamp(t, 0, 0.999) * 4);
  return (
    <g>
      <circle cx="200" cy="150" r="108" fill="#fafafa" stroke="#b0bec5" strokeWidth="3" />
      {items.map((it, i) => {
        const a0 = -90 + i * 90 + 2;
        const a1 = a0 + 86;
        const mid = rad((a0 + a1) / 2);
        const off = i === active ? 8 : 0;
        const ox = off * Math.cos(mid);
        const oy = off * Math.sin(mid);
        const x0 = 200 + 92 * Math.cos(rad(a0));
        const y0 = 150 + 92 * Math.sin(rad(a0));
        const x1 = 200 + 92 * Math.cos(rad(a1));
        const y1 = 150 + 92 * Math.sin(rad(a1));
        return (
          <g key={it.fa} transform={`translate(${ox} ${oy})`}>
            <path d={`M200 150 L${x0} ${y0} A92 92 0 0 1 ${x1} ${y1} Z`} fill={it.color} stroke="#fff" strokeWidth="3" />
            <Label x={200 + 56 * Math.cos(mid)} y={154 + 56 * Math.sin(mid)} text={it.fa} size={12} fill="#37474f" weight={700} />
          </g>
        );
      })}
      <Label x={200} y={284} text="تنوع غذایی؛ نمای آموزشی ساده" size={12} />
    </g>
  );
}

export function SceneSvg({ scene, angles, t }: { scene: string; angles: number[]; t: number }) {
  let body;
  if (scene === "tools") body = <ToolsScene t={t} />;
  else if (scene === "sectioning") body = <SectioningScene t={t} />;
  else if (scene === "angle") body = <AngleScene t={t} angles={angles} />;
  else if (scene === "elevation") body = <ElevationScene t={t} angles={angles} />;
  else if (scene === "overdirection") body = <OverDirectionScene t={t} />;
  else if (scene.startsWith("profile_")) body = <ProfileScene t={t} scene={scene} />;
  else if (scene === "growth") body = <GrowthScene t={t} />;
  else if (scene === "structure") body = <StructureScene t={t} />;
  else if (scene === "wash") body = <WashScene t={t} />;
  else if (scene === "dryer") body = <DryerScene t={t} />;
  else if (scene === "heat") body = <HeatScene t={t} />;
  else if (scene === "plate") body = <PlateScene t={t} />;
  else body = <ToolsScene t={t} />;
  return (
    <svg viewBox="0 0 400 300" className="h-full w-full" role="img" aria-label="تصویر آموزشی">
      <Defs />
      {body}
    </svg>
  );
}

export function Legend() {
  const items = [
    { c: C_CUT, l: "خط برش" },
    { c: C_MOVE, l: "جهت حرکت دست" },
    { c: C_GUIDE, l: "خطوط راهنما" },
  ];
  return (
    <div className="flex flex-wrap items-center justify-center gap-x-4 gap-y-1 text-xs text-slate-600 dark:text-slate-300" aria-label="راهنمای رنگ‌ها">
      {items.map((i) => (
        <span key={i.l} className="inline-flex items-center gap-1.5">
          <span className="inline-block h-1.5 w-5 rounded-full" style={{ background: i.c }} />
          {i.l}
        </span>
      ))}
    </div>
  );
}

export function SceneThumb({ scene, angles }: { scene: string; angles: number[] }) {
  return (
    <div className="h-full w-full bg-white dark:bg-slate-100">
      <SceneSvg scene={scene} angles={angles} t={0.6} />
    </div>
  );
}

const SPEEDS = [0.5, 1, 2];

export function ScenePlayer({ scene, angles, duration = 8 }: { scene: string; angles: number[]; duration?: number }) {
  const [t, setT] = useState(0);
  const [playing, setPlaying] = useState(true);
  const [speed, setSpeed] = useState(1);
  const [loop, setLoop] = useState(true);
  const tRef = useRef(0);
  const sceneKey = scene + angles.join(",");

  useEffect(() => {
    tRef.current = 0;
    setT(0);
    setPlaying(true);
  }, [sceneKey]);

  useEffect(() => {
    if (!playing) return;
    let raf = 0;
    let last = performance.now();
    const tick = (now: number) => {
      const dt = (now - last) / 1000;
      last = now;
      let n = tRef.current + (dt * speed) / duration;
      if (n >= 1) {
        if (loop) n = n % 1;
        else {
          n = 1;
          setPlaying(false);
        }
      }
      tRef.current = n;
      setT(n);
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [playing, speed, loop, duration]);

  const seek = (v: number) => {
    const n = clamp(v);
    tRef.current = n;
    setT(n);
  };

  const btn =
    "inline-flex h-12 min-w-12 items-center justify-center rounded-2xl bg-white px-3 text-lg text-slate-700 shadow-sm ring-1 ring-slate-200 transition hover:bg-rose-50 active:scale-95 dark:bg-slate-800 dark:text-slate-100 dark:ring-slate-700 dark:hover:bg-slate-700";

  return (
    <div className="space-y-3">
      <div className="aspect-[4/3] w-full overflow-hidden rounded-3xl bg-gradient-to-b from-white to-rose-50 shadow-inner ring-1 ring-rose-100 dark:from-slate-100 dark:to-slate-200 dark:ring-slate-600">
        <SceneSvg scene={scene} angles={angles} t={t} />
      </div>
      <Legend />
      <div className="flex items-center gap-2" dir="ltr">
        <input
          type="range"
          min={0}
          max={1000}
          value={Math.round(t * 1000)}
          onChange={(e) => {
            setPlaying(false);
            seek(Number(e.target.value) / 1000);
          }}
          aria-label="موقعیت انیمیشن"
          className="h-12 w-full accent-rose-600"
        />
      </div>
      <div className="flex flex-wrap items-center justify-center gap-2" dir="ltr">
        <button className={btn} onClick={() => seek(0)} aria-label="بازگشت به ابتدا">⏮</button>
        <button className={btn} onClick={() => { setPlaying(false); seek(t - 0.05); }} aria-label="فریم قبل">⏪</button>
        <button className={btn + " !bg-rose-600 !text-white"} onClick={() => { if (t >= 1) seek(0); setPlaying((p) => !p); }} aria-label={playing ? "توقف" : "پخش"}>
          {playing ? "⏸" : "▶"}
        </button>
        <button className={btn} onClick={() => { setPlaying(false); seek(t + 0.05); }} aria-label="فریم بعد">⏩</button>
        <button className={btn + (loop ? " !ring-2 !ring-rose-500" : "")} onClick={() => setLoop((l) => !l)} aria-label="تکرار" aria-pressed={loop}>🔁</button>
        <button className={btn + " text-sm font-bold"} onClick={() => setSpeed((s) => SPEEDS[(SPEEDS.indexOf(s) + 1) % SPEEDS.length])} aria-label="تغییر سرعت">
          {speed}×
        </button>
      </div>
    </div>
  );
}

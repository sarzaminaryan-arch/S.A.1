// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
// Interactive protractor (web mirror of lib/presentation/angle_tool).

import { useRef, useState } from "react";
import { fa } from "../lib/persian";
import { C_CUT, C_GUIDE, C_MOVE } from "./Scene";

export const SNAP_ANGLES = [0, 45, 90, 135];

/** Touch point -> angle in degrees (0..180) measured from the +x axis, counter-clockwise. */
export function pointToAngle(dx: number, dyUp: number): number {
  if (dyUp < 0) return dx >= 0 ? 0 : 180;
  const a = (Math.atan2(dyUp, dx) * 180) / Math.PI;
  return Math.min(180, Math.max(0, a));
}

export function snapAngle(angle: number, threshold: number): number {
  for (const s of SNAP_ANGLES) {
    if (Math.abs(angle - s) <= threshold) return s;
  }
  return angle;
}

const HINTS: Record<number, string> = {
  0: "خط برش افقی و صاف؛ مناسب مدل یک‌طول. قیچی را موازی خط افق نگه دارید.",
  45: "مورب ملایم؛ زاویه‌ای که همیشه برای شروع توصیه می‌کنم.",
  90: "برش عمودی؛ برای لایه‌بندی و ظریف‌کاری مناسب است.",
  135: "مورب تند؛ کم‌کم و با دقت پیش بروید.",
};

const rad = (d: number) => (d * Math.PI) / 180;

export function AngleTool({ snap }: { snap: number }) {
  const ref = useRef<SVGSVGElement>(null);
  const [raw, setRaw] = useState(45);
  const [drag, setDrag] = useState(false);
  const cx = 200;
  const cy = 235;
  const angle = snapAngle(raw, snap);
  const snapped = SNAP_ANGLES.includes(angle);

  const update = (e: React.PointerEvent) => {
    const el = ref.current;
    if (!el) return;
    const r = el.getBoundingClientRect();
    const x = ((e.clientX - r.left) / r.width) * 400;
    const y = ((e.clientY - r.top) / r.height) * 300;
    setRaw(pointToAngle(x - cx, cy - y));
  };

  const dx = Math.cos(rad(angle));
  const dy = -Math.sin(rad(angle));
  const len = 150;
  const arc = `M ${cx + 56} ${cy} A 56 56 0 0 0 ${cx + 56 * dx} ${cy + 56 * dy}`;
  const hint = HINTS[angle] ?? "زاویه آزاد؛ برای تمرین، انگشت را به نزدیک‌ترین زاویه استاندارد نزدیک کنید.";

  return (
    <div className="space-y-4">
      <div className="overflow-hidden rounded-3xl bg-gradient-to-b from-white to-rose-50 ring-1 ring-rose-100 dark:from-slate-100 dark:to-slate-200 dark:ring-slate-600">
        <svg
          ref={ref}
          viewBox="0 0 400 300"
          className="aspect-[4/3] w-full touch-none select-none"
          onPointerDown={(e) => {
            (e.target as Element).setPointerCapture?.(e.pointerId);
            setDrag(true);
            update(e);
          }}
          onPointerMove={(e) => drag && update(e)}
          onPointerUp={() => setDrag(false)}
          onPointerCancel={() => setDrag(false)}
          role="slider"
          aria-label="زاویه قیچی"
          aria-valuemin={0}
          aria-valuemax={180}
          aria-valuenow={Math.round(angle)}
        >
          <defs>
            <marker id="atArrow" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto">
              <path d="M0 0 L10 5 L0 10 z" fill={C_MOVE} />
            </marker>
          </defs>
          {/* hair lock */}
          <rect x="188" y="20" width="24" height="270" rx="12" fill="#6d4c41" opacity="0.85" />
          {/* baseline + ticks */}
          <line x1="40" y1={cy} x2="360" y2={cy} stroke={C_GUIDE} strokeWidth="3" strokeDasharray="8 6" />
          {SNAP_ANGLES.map((s) => (
            <g key={s}>
              <line x1={cx + 150 * Math.cos(rad(s))} y1={cy - 150 * Math.sin(rad(s))} x2={cx + 166 * Math.cos(rad(s))} y2={cy - 166 * Math.sin(rad(s))} stroke={C_GUIDE} strokeWidth="3" />
              <text x={cx + 184 * Math.cos(rad(s))} y={cy - 184 * Math.sin(rad(s)) + 4} fontSize="12" textAnchor="middle" fill="#2e7d32" fontWeight="700">
                {fa(s)}°
              </text>
            </g>
          ))}
          {/* cut line */}
          <line x1={cx - dx * len} y1={cy - dy * len} x2={cx + dx * len} y2={cy + dy * len} stroke={C_CUT} strokeWidth="4" strokeDasharray="10 6" />
          {/* arc */}
          <path d={arc} fill="none" stroke="#546e7a" strokeWidth="3" markerEnd="url(#atArrow)" />
          {/* scissors */}
          <g transform={`translate(${cx} ${cy}) rotate(${-angle})`}>
            <g transform="rotate(-10)">
              <path d="M0 0 L100 -3 L100 0 Z" fill="#cfd8dc" stroke="#546e7a" strokeWidth="1.5" />
              <ellipse cx="-24" cy="-8" rx="11" ry="8" fill="none" stroke="#546e7a" strokeWidth="3.5" />
            </g>
            <g transform="rotate(10)">
              <path d="M0 0 L100 -3 L100 0 Z" fill="#cfd8dc" stroke="#546e7a" strokeWidth="1.5" />
              <ellipse cx="-24" cy="8" rx="11" ry="8" fill="none" stroke="#546e7a" strokeWidth="3.5" />
            </g>
            <circle r="4" fill="#37474f" />
          </g>
          {/* grab handle */}
          <circle cx={cx + dx * 128} cy={cy + dy * 128} r="14" fill={snapped ? C_GUIDE : C_MOVE} stroke="#fff" strokeWidth="3" />
          {/* value */}
          <rect x="16" y="16" width="112" height="48" rx="14" fill="#fff" stroke={snapped ? C_GUIDE : C_CUT} strokeWidth="2.5" />
          <text x="72" y="49" fontSize="26" fontWeight="700" textAnchor="middle" fill={snapped ? "#2e7d32" : C_CUT}>
            {fa(Math.round(angle))}°
          </text>
        </svg>
      </div>

      <p className="rounded-2xl bg-rose-50 p-4 text-sm leading-7 text-rose-900 dark:bg-slate-800 dark:text-rose-100">
        {snapped ? "🎯 " : "↔ "}
        {hint}
      </p>

      <div className="grid grid-cols-4 gap-2">
        {SNAP_ANGLES.map((s) => (
          <button
            key={s}
            onClick={() => setRaw(s)}
            className={
              "min-h-12 rounded-2xl text-sm font-bold ring-1 transition active:scale-95 " +
              (Math.round(angle) === s
                ? "bg-rose-600 text-white ring-rose-600"
                : "bg-white text-slate-700 ring-slate-200 dark:bg-slate-800 dark:text-slate-100 dark:ring-slate-700")
            }
          >
            {fa(s)}°
          </button>
        ))}
      </div>
    </div>
  );
}

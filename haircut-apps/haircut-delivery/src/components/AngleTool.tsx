import { useCallback, useRef, useState } from "react";
import { degreesFa } from "../utils/fa";

const SNAP = 8;
const STANDARD = [0, 45, 90, 135];

function nearest(angle: number) {
  return STANDARD.reduce((best, c) =>
    Math.abs(angle - c) < Math.abs(angle - best) ? c : best
  );
}

/**
 * زاویه‌سنج تعاملی — همان هستهٔ اپ:
 * کشیدن عقربه، تبدیل لمس با atan2، Snap به ۰/۴۵/۹۰/۱۳۵ و خط برش قرمز.
 */
export default function AngleTool() {
  const svgRef = useRef<SVGSVGElement | null>(null);
  const [angle, setAngle] = useState(45);
  const [snapped, setSnapped] = useState(true);
  const [dragging, setDragging] = useState(false);

  const update = useCallback((clientX: number, clientY: number) => {
    const el = svgRef.current;
    if (!el) return;
    const rect = el.getBoundingClientRect();
    const cx = rect.left + rect.width / 2;
    const cy = rect.top + rect.height / 2;
    let deg = (Math.atan2(clientY - cy, clientX - cx) * 180) / Math.PI;
    if (deg < 0) deg += 360;
    const n = nearest(deg);
    const isSnap = Math.abs(deg - n) <= SNAP;
    setSnapped(isSnap);
    setAngle(isSnap ? n : deg);
  }, []);

  const onPointerDown = (e: React.PointerEvent) => {
    (e.target as Element).setPointerCapture?.(e.pointerId);
    setDragging(true);
    update(e.clientX, e.clientY);
  };
  const onPointerMove = (e: React.PointerEvent) => {
    if (!dragging) return;
    update(e.clientX, e.clientY);
  };
  const stop = () => setDragging(false);

  const rad = (angle * Math.PI) / 180;
  const R = 118;
  const cx = 160;
  const cy = 160;

  return (
    <div className="relative overflow-hidden rounded-[26px] border border-[#1b1a1726] bg-[#f7f3ea] shadow-[0_24px_60px_-32px_rgba(27,26,23,.55)]">
      <div className="flex items-center justify-between border-b border-[#1b1a1714] px-5 py-3">
        <span className="text-[13px] font-semibold tracking-tight">
          زاویه‌سنج قیچی
        </span>
        <span className="mono text-[11px] text-[#8a8375]">Angle Snap · 0/45/90/135</span>
      </div>

      <div className="grid grid-cols-1 gap-3 p-4 sm:grid-cols-[minmax(0,1fr)_150px]">
        <svg
          ref={svgRef}
          viewBox="0 0 320 320"
          className="w-full touch-none select-none"
          onPointerDown={onPointerDown}
          onPointerMove={onPointerMove}
          onPointerUp={stop}
          onPointerCancel={stop}
          role="slider"
          aria-label="زاویهٔ قیچی"
          aria-valuenow={Math.round(angle)}
          aria-valuemin={0}
          aria-valuemax={360}
          tabIndex={0}
          onKeyDown={(e) => {
            if (e.key === "ArrowRight") setAngle((a) => (a + 5) % 360);
            if (e.key === "ArrowLeft") setAngle((a) => (a + 355) % 360);
          }}
        >
          <rect width="320" height="320" fill="#f7f3ea" />

          {/* خطوط راهنما — سبز */}
          <g stroke="#2f7a5b" strokeWidth="1.2" opacity="0.75">
            <line x1="20" y1={cy} x2="300" y2={cy} />
            <line x1={cx} y1="20" x2={cx} y2="300" />
            <circle cx={cx} cy={cy} r={R} fill="none" strokeDasharray="3 7" />
          </g>

          {/* دستهٔ مو */}
          <g stroke="#1b1a17" strokeWidth="7" strokeLinecap="round" fill="none">
            {[-3, -2, -1, 0, 1, 2, 3].map((i) => (
              <path
                key={i}
                d={`M ${cx + i * 16} 44 Q ${cx + i * 18} ${cy} ${cx + i * 20} 276`}
                strokeWidth={i % 2 === 0 ? 6.5 : 5}
              />
            ))}
          </g>

          {/* تیک زوایای استاندارد */}
          {STANDARD.map((s) => {
            const t = (s * Math.PI) / 180;
            const on = snapped && Math.abs(angle - s) < 0.5;
            return (
              <line
                key={s}
                x1={cx + Math.cos(t) * (R - 11)}
                y1={cy + Math.sin(t) * (R - 11)}
                x2={cx + Math.cos(t) * (R + 11)}
                y2={cy + Math.sin(t) * (R + 11)}
                stroke={on ? "#2f7a5b" : "#8a8375"}
                strokeWidth={on ? 4 : 2}
              />
            );
          })}

          {/* خط برش — قرمز */}
          <line
            x1={cx - Math.cos(rad) * 150}
            y1={cy - Math.sin(rad) * 150}
            x2={cx + Math.cos(rad) * 150}
            y2={cy + Math.sin(rad) * 150}
            stroke="#c43d2e"
            strokeWidth={snapped ? 4.5 : 3}
            strokeLinecap="round"
          />

          {/* جهت حرکت دست — آبی */}
          <g stroke="#2b5fa8" strokeWidth="3" strokeLinecap="round">
            <line
              x1={cx + Math.cos(rad + Math.PI / 2) * 46}
              y1={cy + Math.sin(rad + Math.PI / 2) * 46}
              x2={cx + Math.cos(rad + Math.PI / 2) * 128}
              y2={cy + Math.sin(rad + Math.PI / 2) * 128}
            />
          </g>

          {/* قیچی */}
          <g
            transform={`translate(${cx + Math.cos(rad) * 96} ${
              cy + Math.sin(rad) * 96
            }) rotate(${angle})`}
            stroke="#5b6068"
            strokeWidth="5"
            strokeLinecap="round"
            fill="none"
          >
            <line x1="0" y1="0" x2="-56" y2="-13" />
            <line x1="0" y1="0" x2="-56" y2="13" />
            <circle cx="15" cy="-15" r="11" stroke="#1b1a17" strokeWidth="4" />
            <circle cx="15" cy="15" r="11" stroke="#1b1a17" strokeWidth="4" />
          </g>

          <circle cx={cx} cy={cy} r={snapped ? 7 : 5} fill="#c43d2e" />

          {/* نشانگر عقربه */}
          <circle
            cx={cx + Math.cos(rad) * R}
            cy={cy + Math.sin(rad) * R}
            r="9"
            fill={snapped ? "#2f7a5b" : "#1b1a17"}
            stroke="#f7f3ea"
            strokeWidth="3"
          />
        </svg>

        <div className="flex flex-col justify-between gap-3">
          <div className="rounded-2xl bg-[#141a22] px-4 py-4 text-white">
            <div className="text-[11px] text-white/60">زاویهٔ فعلی</div>
            <div className="text-[44px] font-extrabold leading-none">
              {degreesFa(angle)}
              <span className="mr-1 text-base font-normal text-white/70">درجه</span>
            </div>
            <div
              className={`mt-2 inline-block rounded-full px-2 py-1 text-[11px] ${
                snapped ? "bg-[#2f7a5b]" : "bg-white/15"
              }`}
            >
              {snapped ? "قفل روی زاویهٔ استاندارد" : "در حال تنظیم دستی"}
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            {STANDARD.map((s) => (
              <button
                key={s}
                type="button"
                onClick={() => {
                  setAngle(s);
                  setSnapped(true);
                }}
                className={`min-h-[48px] flex-1 rounded-xl border px-3 text-[13px] font-semibold transition ${
                  Math.round(angle) === s
                    ? "border-[#2f7a5b] bg-[#2f7a5b] text-white"
                    : "border-[#1b1a1726] bg-white/70 text-[#1b1a17] hover:bg-white"
                }`}
              >
                {degreesFa(s)}°
              </button>
            ))}
          </div>
        </div>
      </div>

      <p className="border-t border-[#1b1a1714] px-5 py-3 text-[13px] leading-7 text-[#1b1a17cc]">
        عقربه را بکشید تا زاویهٔ قیچی روی مو تغییر کند؛ روی ۰، ۴۵، ۹۰ و ۱۳۵ درجه
        می‌نشیند. قیچی را با زاویهٔ انتخابی نسبت به خط افق نگه دارید؛ این زاویه را همیشه
        توصیه می‌کنم.
      </p>
    </div>
  );
}

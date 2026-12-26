import { useEffect, useRef, useState } from "react";
import { cn } from "@/utils/cn";

type H = "untested" | "testing" | "ok" | "slow" | "dead" | "invalid";

type Row = {
  id: number;
  name: string;
  sub: string;
  /** وضعیت نهایی و مرحله‌ای که در آن مشخص می‌شود */
  final: H;
  stage: 0 | 1 | 2;
  delay?: number;
  reason?: string;
};

const ROWS: Row[] = [
  { id: 1, name: "🇩🇪 Reality-Frankfurt", sub: "VLESS · reality · tcp · de1.example.net:443", final: "ok", stage: 2, delay: 182 },
  { id: 2, name: "🇱🇻 FAKE-FREE-NODE", sub: "Trojan · tls · tcp · 127.0.0.1:1080", final: "invalid", stage: 0, reason: "آی‌پی محلی/ساختگی (127.0.0.1)" },
  { id: 3, name: "🇳🇱 Reality-Amsterdam", sub: "VLESS · reality · tcp · nl2.example.org:443", final: "ok", stage: 2, delay: 236 },
  { id: 4, name: "🇺🇸 vmess-ws-old", sub: "VMess · tls · ws · us9.example.com:8443", final: "dead", stage: 1, reason: "تایم‌اوت؛ سرور پاسخ نمی‌دهد" },
  { id: 5, name: "🇫🇮 CDN-WS-TLS", sub: "VLESS · tls · ws · cdn.example.xyz:443", final: "slow", stage: 2, delay: 2410 },
  { id: 6, name: "🏴 uuid-bogus", sub: "VLESS · tls · grpc · sub.example.io:443", final: "invalid", stage: 0, reason: "UUID نامعتبر یا ساختگی" },
  { id: 7, name: "🇹🇷 Trojan-Istanbul", sub: "Trojan · tls · tcp · tr1.example.com:443", final: "dead", stage: 2, reason: "پورت باز است ولی ترافیک عبور نمی‌دهد" },
  { id: 8, name: "🇫🇷 Reality-Paris", sub: "VLESS · reality · tcp · fr3.example.net:443", final: "invalid", stage: 0, reason: "Reality: کلید عمومی (pbk) ناقص است" },
  { id: 9, name: "🇬🇧 poisoned-dns", sub: "VLESS · tls · ws · uk4.example.dev:443", final: "dead", stage: 1, reason: "دامنه به آی‌پی محلی resolve شد (DNS مسموم)" },
  { id: 10, name: "🇸🇪 Shadowsocks-Stockholm", sub: "Shadowsocks · none · tcp · se2.example.net:8388", final: "ok", stage: 2, delay: 410 },
];

const rank = (h: H) => ({ ok: 0, slow: 1, testing: 2, untested: 3, dead: 4, invalid: 5 })[h];

function Led({ h }: { h: H }) {
  if (h === "dead" || h === "invalid")
    return (
      <span className="flex h-[22px] w-[22px] shrink-0 items-center justify-center rounded-full bg-bad/20 text-[11px] font-bold text-bad">
        ✕
      </span>
    );
  const color =
    h === "ok" ? "#39ffb0" : h === "slow" ? "#ffc857" : h === "testing" ? "#8fe9ff" : "#8a93a8";
  return (
    <span
      className={cn("h-3 w-3 shrink-0 rounded-full", h === "testing" && "pulse-fast")}
      style={{ background: color, boxShadow: `0 0 12px 3px ${color}88, inset 0 1px 1px #fff9` }}
    />
  );
}

export default function PhoneDemo() {
  const [state, setState] = useState<Record<number, { h: H; reason?: string; delay?: number }>>(() =>
    Object.fromEntries(ROWS.map((r) => [r.id, { h: "untested" as H }])),
  );
  const [phase, setPhase] = useState("آماده — «اسکن و تست» را بزنید");
  const [progress, setProgress] = useState(0);
  const [scanning, setScanning] = useState(false);
  const [conn, setConn] = useState<"idle" | "connecting" | "connected" | "error">("idle");
  const [selected, setSelected] = useState<number | null>(null);
  const timers = useRef<number[]>([]);

  const later = (fn: () => void, ms: number) => {
    timers.current.push(window.setTimeout(fn, ms));
  };
  useEffect(() => () => timers.current.forEach(clearTimeout), []);

  const set = (id: number, v: { h: H; reason?: string; delay?: number }) =>
    setState((s) => ({ ...s, [id]: v }));

  const scan = () => {
    if (scanning) return;
    timers.current.forEach(clearTimeout);
    timers.current = [];
    setConn("idle");
    setSelected(null);
    setScanning(true);
    setProgress(0.03);
    setState(Object.fromEntries(ROWS.map((r) => [r.id, { h: "testing" as H }])));
    setPhase("مرحله ۰ — بررسی ساختار کانفیگ‌ها…");

    later(() => {
      ROWS.filter((r) => r.stage === 0).forEach((r) => set(r.id, { h: "invalid", reason: r.reason }));
      setProgress(0.25);
      setPhase("مرحله ۱ — تست اتصال شبکه (DNS + TCP)…");
    }, 1100);

    later(() => {
      ROWS.filter((r) => r.stage === 1).forEach((r) => set(r.id, { h: "dead", reason: r.reason }));
      setProgress(0.5);
      setPhase("مرحله ۲ — تست واقعی با هسته Xray…");
    }, 2300);

    const deep = ROWS.filter((r) => r.stage === 2);
    deep.forEach((r, i) => {
      later(() => {
        set(r.id, { h: r.final, reason: r.reason, delay: r.delay });
        setProgress(0.5 + (0.5 * (i + 1)) / deep.length);
      }, 2900 + i * 650);
    });

    later(() => {
      setScanning(false);
      setProgress(1);
      const good = ROWS.filter((r) => r.final === "ok" || r.final === "slow").length;
      setPhase(`پایان تست — ${good} سالم ✓   ${ROWS.length - good} خراب ✕`);
      setSelected(1);
    }, 2900 + deep.length * 650 + 300);
  };

  const toggle = () => {
    if (conn === "connected" || conn === "connecting") {
      setConn("idle");
      return;
    }
    const hasGood = ROWS.some((r) => state[r.id].h === "ok");
    if (!hasGood) {
      setPhase("ابتدا «اسکن و تست» را بزنید");
      return;
    }
    setConn("connecting");
    later(() => setConn("connected"), 1300);
  };

  const rows = [...ROWS].sort((a, b) => {
    const d = rank(state[a.id].h) - rank(state[b.id].h);
    if (d) return d;
    return (state[a.id].delay ?? 1e9) - (state[b.id].delay ?? 1e9);
  });
  const good = ROWS.filter((r) => state[r.id].h === "ok" || state[r.id].h === "slow").length;
  const bad = ROWS.filter((r) => state[r.id].h === "dead" || state[r.id].h === "invalid").length;
  const other = ROWS.length - good - bad;
  const active = ROWS.find((r) => r.id === selected);

  const orbColor =
    conn === "connected" ? "#39ffb0" : conn === "connecting" ? "#ffc857" : conn === "error" ? "#ff3b52" : "#8fe9ff";

  return (
    <div className="relative mx-auto w-[330px] max-w-full">
      {/* قاب گوشی */}
      <div className="rounded-[46px] border border-white/15 bg-gradient-to-b from-white/15 to-white/[0.03] p-[9px] shadow-[0_40px_100px_-20px_rgba(143,233,255,0.25),0_0_0_1px_rgba(0,0,0,0.8)]">
        <div className="relative h-[660px] overflow-hidden rounded-[38px] bg-[#030305]">
          {/* پس‌زمینه کریستالی داخل اپ */}
          <div
            className="pointer-events-none absolute inset-0"
            style={{
              background:
                "radial-gradient(120% 60% at 10% 0%, rgba(143,233,255,.2), transparent 60%), radial-gradient(90% 50% at 100% 40%, rgba(182,156,255,.16), transparent 60%), radial-gradient(80% 40% at 20% 100%, rgba(143,233,255,.09), transparent 60%)",
            }}
          />
          <div className="facet left-0 top-[8%] h-[160px] w-[260px]" style={{ clipPath: "polygon(0 30%,100% 0,60% 100%)" }} />
          <div className="facet bottom-[10%] right-0 h-[200px] w-[240px]" style={{ clipPath: "polygon(100% 0,0 80%,100% 100%)" }} />

          <div className="relative flex h-full flex-col gap-3 overflow-y-auto px-3.5 pb-5 pt-6" dir="rtl">
            {/* هدر */}
            <div className="flex items-center justify-between">
              <div>
                <div className="text-crystal text-[26px] font-extrabold leading-none tracking-wide">PamisVPN</div>
                <div className="mt-1 text-[10.5px] text-lo">کریستال سیاه · کانفیگ سالم، خودکار</div>
              </div>
              <div className="glass rounded-xl px-2.5 py-1 text-[10px] text-ice">Xray v25</div>
            </div>

            {/* کارت اتصال */}
            <div className="glass flex flex-col items-center rounded-3xl px-3 py-4">
              <button
                onClick={toggle}
                aria-label="اتصال"
                className="relative flex h-[168px] w-[168px] items-center justify-center"
              >
                <span
                  className={cn("absolute inset-0 rounded-full", conn === "connecting" ? "pulse-fast" : "pulse-glow")}
                  style={{ background: `radial-gradient(circle, ${orbColor}66 0%, transparent 68%)` }}
                />
                <span
                  className="relative flex h-[108px] w-[108px] items-center justify-center rounded-full"
                  style={{
                    background: "radial-gradient(circle at 36% 26%, #3a3d4b 0%, #0b0c11 52%, #020203 100%)",
                    boxShadow: `0 0 0 2.5px ${orbColor}, 0 0 28px 2px ${orbColor}77, inset 0 -8px 18px rgba(0,0,0,.8)`,
                  }}
                >
                  <span className="absolute left-[14%] top-[5%] h-[42%] w-[72%] rounded-[50%] bg-gradient-to-b from-white/40 to-transparent" />
                  <svg viewBox="0 0 24 24" className="relative h-10 w-10" fill="none" stroke={orbColor} strokeWidth="2.4" strokeLinecap="round">
                    <path d="M12 3v8" />
                    <path d="M6.3 6.6a8 8 0 1 0 11.4 0" />
                  </svg>
                </span>
              </button>
              <div
                className="mt-1 text-[13px] font-semibold"
                style={{ color: conn === "idle" ? "#8a93a8" : orbColor }}
              >
                {conn === "connected"
                  ? "متصل شدید"
                  : conn === "connecting"
                    ? "در حال اتصال…"
                    : "متصل نیستید — برای اتصال هوشمند لمس کنید"}
              </div>
              {(conn === "connected" || conn === "connecting") && active && (
                <div className="mt-1 text-center text-[11.5px] text-white/90">
                  {active.name}
                  {conn === "connected" && <div className="text-[10.5px] text-lo">تأخیر واقعی: {active.delay} ms</div>}
                </div>
              )}
            </div>

            {/* آمار */}
            <div className="grid grid-cols-3 gap-2">
              {[
                { l: "سالم", n: good, c: "#39ffb0" },
                { l: "خراب", n: bad, c: "#ff3b52" },
                { l: "نامشخص", n: other, c: "#8a93a8" },
              ].map((s) => (
                <div key={s.l} className="glass rounded-2xl py-2 text-center" style={{ borderColor: s.c + "66" }}>
                  <div className="text-[21px] font-bold leading-tight" style={{ color: s.c }}>
                    {s.n}
                  </div>
                  <div className="text-[10px] text-lo">{s.l}</div>
                </div>
              ))}
            </div>

            {/* اسکن */}
            <div className="glass rounded-3xl p-3">
              <div className="text-[11.5px] text-white/90">{phase}</div>
              {scanning && (
                <div className="mt-2 h-1 overflow-hidden rounded-full bg-white/10">
                  <div className="h-full rounded-full bg-ice transition-all duration-500" style={{ width: `${progress * 100}%` }} />
                </div>
              )}
              <div className="mt-3 flex gap-2">
                <button
                  onClick={scan}
                  disabled={scanning}
                  className="glass btn-shine flex-1 rounded-2xl border-ice/60 py-2 text-[12px] font-semibold text-white disabled:opacity-50"
                >
                  🔍 اسکن و تست
                </button>
                <div className="glass flex-1 rounded-2xl border-violet/50 py-2 text-center text-[12px] font-semibold text-white/90">
                  ➕ از کلیپ‌بورد
                </div>
              </div>
            </div>

            {/* لیست */}
            <div className="flex flex-col gap-2">
              {rows.map((r) => {
                const s = state[r.id];
                const isBad = s.h === "dead" || s.h === "invalid";
                return (
                  <button
                    key={r.id}
                    onClick={() => !isBad && setSelected(r.id)}
                    className={cn(
                      "glass flex items-center gap-2.5 rounded-[20px] px-3 py-2.5 text-start transition-all duration-500",
                      isBad && "glass-bad",
                      selected === r.id && !isBad && "glass-sel",
                    )}
                  >
                    <Led h={s.h} />
                    <span className="min-w-0 flex-1">
                      <span className={cn("block truncate text-[12.5px] font-semibold", isBad ? "text-bad" : "text-white")}>
                        {r.name}
                      </span>
                      <span className="block truncate text-[9.5px] text-lo" dir="ltr" style={{ textAlign: "right" }}>
                        {r.sub}
                      </span>
                      {isBad && s.reason && <span className="block text-[10.5px] leading-snug text-bad">{s.reason}</span>}
                    </span>
                    <span className="shrink-0 text-[12px] font-bold" style={{ color: s.h === "slow" ? "#ffc857" : "#39ffb0" }}>
                      {(s.h === "ok" || s.h === "slow") && `${s.delay} ms`}
                      {s.h === "testing" && <span className="text-[10px] font-normal text-ice">تست…</span>}
                      {s.h === "untested" && <span className="text-lo">—</span>}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      </div>
      <p className="mt-3 text-center text-[11px] text-lo">پیش‌نمایش تعاملی با داده‌های نمونه — در اپ واقعی تست‌ها روی گوشی شما اجرا می‌شود</p>
    </div>
  );
}

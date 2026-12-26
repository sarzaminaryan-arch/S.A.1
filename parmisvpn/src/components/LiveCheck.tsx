import { useState } from "react";
import { cn } from "@/utils/cn";
import {
  LIVE_SOURCES,
  decodeSubscription,
  fetchFirst,
  parseLink,
  validate,
  type Parsed,
} from "@/lib/validate";

type Result = {
  source: string;
  lines: number;
  parsed: number;
  bad: { p: Parsed; why: string }[];
  good: Parsed[];
  reasons: [string, number][];
};

export default function LiveCheck() {
  const [idx, setIdx] = useState(0);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");
  const [res, setRes] = useState<Result | null>(null);

  const run = async () => {
    setLoading(true);
    setErr("");
    setRes(null);
    try {
      const src = LIVE_SOURCES[idx];
      const body = await fetchFirst(src.urls);
      const text = decodeSubscription(body);
      const lines = text.split(/\r?\n/).map((l) => l.trim()).filter((l) => l && !l.startsWith("#"));
      const sample = lines.slice(0, 2500);
      const bad: { p: Parsed; why: string }[] = [];
      const good: Parsed[] = [];
      const reasons = new Map<string, number>();
      let parsed = 0;
      for (const l of sample) {
        const p = parseLink(l);
        if (!p) continue;
        parsed++;
        const why = validate(p);
        if (why) {
          bad.push({ p, why });
          const key = why.replace(/\(.*\)/, "").trim();
          reasons.set(key, (reasons.get(key) ?? 0) + 1);
        } else good.push(p);
      }
      setRes({
        source: src.name,
        lines: sample.length,
        parsed,
        bad,
        good,
        reasons: [...reasons.entries()].sort((a, b) => b[1] - a[1]).slice(0, 6),
      });
    } catch {
      setErr("دریافت از GitHub ناموفق بود (شاید اینترنت شما به GitHub دسترسی ندارد). دوباره امتحان کنید یا منبع دیگری انتخاب کنید.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="glass rounded-[28px] p-5 sm:p-7">
      <div className="flex flex-wrap items-center gap-3">
        <select
          value={idx}
          onChange={(e) => setIdx(Number(e.target.value))}
          className="glass rounded-xl bg-transparent px-3 py-2 text-sm text-white outline-none"
        >
          {LIVE_SOURCES.map((s, i) => (
            <option key={s.name} value={i} className="bg-[#0b0c11]">
              {s.name}
            </option>
          ))}
        </select>
        <button
          onClick={run}
          disabled={loading}
          className="glass btn-shine rounded-xl border-ice/60 px-5 py-2 text-sm font-semibold text-white disabled:opacity-50"
        >
          {loading ? "در حال دریافت…" : "⚡ دریافت زنده و اعتبارسنجی"}
        </button>
        <span className="text-xs text-lo">داده واقعی از GitHub؛ فقط «مرحله ۰ ساختاری» در مرورگر قابل اجراست.</span>
      </div>

      {err && <p className="mt-4 rounded-xl border border-bad/40 bg-bad/10 p-3 text-sm text-bad">{err}</p>}

      {res && (
        <div className="mt-6 space-y-5">
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            {[
              { l: "خط بررسی‌شده", n: res.lines, c: "#f2f6ff" },
              { l: "قابل پارس", n: res.parsed, c: "#8fe9ff" },
              { l: "ساختار سالم", n: res.good.length, c: "#39ffb0" },
              { l: "قرمز (ساختگی/ناقص)", n: res.bad.length, c: "#ff3b52" },
            ].map((s) => (
              <div key={s.l} className="glass rounded-2xl p-4 text-center">
                <div className="text-3xl font-bold" style={{ color: s.c }}>
                  {s.n}
                </div>
                <div className="mt-1 text-xs text-lo">{s.l}</div>
              </div>
            ))}
          </div>

          {res.reasons.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {res.reasons.map(([r, n]) => (
                <span key={r} className="rounded-full border border-bad/40 bg-bad/10 px-3 py-1 text-xs text-bad">
                  {r} · {n}
                </span>
              ))}
            </div>
          )}

          <div className="grid gap-4 lg:grid-cols-2">
            <div>
              <h4 className="mb-2 text-sm font-semibold text-bad">✕ نمونه کانفیگ‌های قرمز</h4>
              <div className="space-y-2">
                {res.bad.slice(0, 6).map(({ p, why }, i) => (
                  <Item key={i} p={p} bad why={why} />
                ))}
                {res.bad.length === 0 && <p className="text-xs text-lo">در این نمونه ساختار همه کانفیگ‌ها سالم بود.</p>}
              </div>
            </div>
            <div>
              <h4 className="mb-2 text-sm font-semibold text-ok">● ساختار سالم — کاندیدای تست شبکه و Xray در اپ</h4>
              <div className="space-y-2">
                {res.good.slice(0, 6).map((p, i) => (
                  <Item key={i} p={p} />
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function Item({ p, bad, why }: { p: Parsed; bad?: boolean; why?: string }) {
  return (
    <div className={cn("glass rounded-2xl px-3.5 py-2.5", bad ? "glass-bad" : "glass-ok")}>
      <div className="flex items-center gap-2">
        <span className={cn("text-xs font-bold", bad ? "text-bad" : "text-ok")}>{bad ? "✕" : "●"}</span>
        <span className="truncate text-sm font-medium">{p.name || `${p.host}:${p.port}`}</span>
      </div>
      <div className="mt-0.5 truncate text-[11px] text-lo" dir="ltr" style={{ textAlign: "right" }}>
        {p.proto.toUpperCase()} · {p.security} · {p.network} · {p.host}:{p.port}
      </div>
      {why && <div className="mt-1 text-xs text-bad">{why}</div>}
    </div>
  );
}

import { useMemo, useState } from "react";
import type { FileEntry } from "../data/types";
import { filesBySection, fileStats } from "../data";
import { toFa } from "../utils/fa";

export default function FileExplorer({
  files,
}: {
  files: FileEntry[];
}) {
  const [active, setActive] = useState(files[0]?.path ?? "");
  const [query, setQuery] = useState("");
  const [copied, setCopied] = useState(false);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return files;
    return files.filter((f) => f.path.toLowerCase().includes(q));
  }, [files, query]);

  const current = files.find((f) => f.path === active) ?? filtered[0] ?? files[0];
  const lines = current ? current.content.split("\n") : [];

  const copy = async () => {
    if (!current) return;
    try {
      await navigator.clipboard.writeText(current.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 1600);
    } catch {
      setCopied(false);
    }
  };

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-[300px_minmax(0,1fr)]">
      {/* ریل درخت فایل‌ها — در RTL سمت راست قرار می‌گیرد */}
      <aside className="lg:sticky lg:top-24 lg:self-start">
        <label className="mb-3 flex min-h-[48px] items-center gap-2 rounded-xl border border-[#1b1a1726] bg-white/70 px-3">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8a8375" strokeWidth="2">
            <circle cx="11" cy="11" r="7" />
            <path d="m20 20-3.5-3.5" />
          </svg>
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="جست‌وجو در مسیر فایل‌ها…"
            className="w-full bg-transparent py-3 text-[13px] outline-none placeholder:text-[#8a8375]"
          />
        </label>

        <div className="scroll-thin max-h-[62vh] overflow-y-auto rounded-2xl border border-[#1b1a171f] bg-white/60 p-2">
          {filesBySection.map((section) => {
            const items = section.files.filter((f) =>
              filtered.some((x) => x.path === f.path)
            );
            if (items.length === 0) return null;
            return (
              <div key={section.label} className="mb-3">
                <div className="px-2 pb-1 pt-2 text-[11px] font-bold text-[#8a8375]">
                  {section.label}
                </div>
                {items.map((f) => {
                  const isActive = current?.path === f.path;
                  return (
                    <button
                      key={f.path}
                      type="button"
                      onClick={() => setActive(f.path)}
                      className={`mono block w-full rounded-lg px-2 py-2 text-right text-[11.5px] leading-5 transition ${
                        isActive
                          ? "bg-[#141a22] text-[#f4efe6]"
                          : "text-[#1b1a17b3] hover:bg-[#1b1a170d]"
                      }`}
                      dir="ltr"
                    >
                      {f.path}
                    </button>
                  );
                })}
              </div>
            );
          })}
          {filtered.length === 0 && (
            <p className="px-3 py-6 text-center text-[13px] text-[#8a8375]">
              فایلی با این مسیر پیدا نشد.
            </p>
          )}
        </div>
      </aside>

      {/* پنل کد */}
      <section className="min-w-0 overflow-hidden rounded-2xl border border-[#1b1a1726] bg-[#141a22] shadow-[0_30px_70px_-45px_rgba(20,26,34,.9)]">
        <header className="flex flex-wrap items-center justify-between gap-3 border-b border-white/10 px-4 py-3">
          <div className="min-w-0">
            <div className="mono truncate text-[12.5px] text-[#f4efe6]" dir="ltr">
              {current?.path}
            </div>
            <div className="mt-1 text-[11px] text-white/45">
              {toFa(lines.length)} سطر · {toFa(current?.content.length ?? 0)} نویسه ·{" "}
              {current?.lang}
            </div>
          </div>
          <button
            type="button"
            onClick={copy}
            className="mono min-h-[40px] rounded-lg border border-white/20 px-3 text-[12px] text-white/85 transition hover:bg-white/10"
          >
            {copied ? "copied ✓" : "copy"}
          </button>
        </header>

        <div className="scroll-thin max-h-[66vh] overflow-auto px-3 py-4" dir="ltr">
          <pre className="mono text-[12.2px] leading-[1.85] text-[#d9d4c8]">
            {lines.map((line, i) => (
              <div key={i} className="code-line flex gap-4" style={{ animationDelay: `${Math.min(i, 18) * 12}ms` }}>
                <span className="w-8 shrink-0 select-none text-right text-white/25">
                  {i + 1}
                </span>
                <span className="whitespace-pre-wrap break-words">{line || " "}</span>
              </div>
            ))}
          </pre>
        </div>

        <footer className="flex flex-wrap items-center justify-between gap-2 border-t border-white/10 px-4 py-3 text-[11.5px] text-white/50">
          <span>
            {toFa(fileStats.total)} فایل در بسته · {toFa(fileStats.lines)} سطر کل
          </span>
          <span className="mono" dir="ltr">
            WomenHaircut_Project.zip
          </span>
        </footer>
      </section>
    </div>
  );
}

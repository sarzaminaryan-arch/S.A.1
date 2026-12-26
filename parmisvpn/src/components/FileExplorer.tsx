import { useMemo, useState } from "react";
import { cn } from "@/utils/cn";
import { projectFiles } from "@/lib/project";

const icon = (p: string) =>
  p.endsWith(".kt") ? "🟣" : p.endsWith(".kts") ? "🐘" : p.endsWith(".xml") ? "🧩" : p.endsWith(".yml") ? "⚙️" : p.endsWith(".md") ? "📘" : p.endsWith(".json") ? "🗂️" : "📄";

export default function FileExplorer() {
  const [sel, setSel] = useState("AGENT_TASK.md");
  const [q, setQ] = useState("");
  const files = useMemo(() => projectFiles.filter((f) => f.path.toLowerCase().includes(q.toLowerCase())), [q]);
  const cur = projectFiles.find((f) => f.path === sel) ?? projectFiles[0];

  return (
    <div className="glass overflow-hidden rounded-[28px]">
      <div className="grid lg:grid-cols-[320px_1fr]">
        <div className="border-b border-white/10 p-3 lg:border-b-0 lg:border-l">
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="جستجوی فایل…"
            className="mb-2 w-full rounded-xl border border-white/10 bg-black/40 px-3 py-2 text-sm outline-none placeholder:text-lo focus:border-ice/60"
          />
          <div className="max-h-[420px] space-y-0.5 overflow-y-auto pe-1" dir="ltr">
            {files.map((f) => (
              <button
                key={f.path}
                onClick={() => setSel(f.path)}
                className={cn(
                  "flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-left text-[12px] transition-colors",
                  f.path === cur.path ? "bg-ice/15 text-ice" : "text-white/70 hover:bg-white/5",
                )}
              >
                <span>{icon(f.path)}</span>
                <span className="truncate font-mono">{f.path}</span>
              </button>
            ))}
          </div>
        </div>
        <div className="min-w-0">
          <div className="flex items-center justify-between border-b border-white/10 px-4 py-2.5 text-xs text-lo" dir="ltr">
            <span className="truncate font-mono text-ice">{cur.path}</span>
            <span>{cur.content.split("\n").length} lines</span>
          </div>
          <pre className="max-h-[420px] overflow-auto p-4 text-[12px] leading-relaxed text-white/85" dir="ltr">
            <code>{cur.content}</code>
          </pre>
        </div>
      </div>
    </div>
  );
}

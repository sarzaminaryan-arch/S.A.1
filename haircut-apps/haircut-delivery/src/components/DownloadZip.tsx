import { useState } from "react";
import JSZip from "jszip";
import { projectFiles } from "../data";

type State = "idle" | "working" | "done" | "error";

export default function DownloadZip({ compact = false }: { compact?: boolean }) {
  const [state, setState] = useState<State>("idle");

  const build = async () => {
    setState("working");
    try {
      const zip = new JSZip();
      for (const file of projectFiles) {
        zip.file(file.path, file.content);
      }
      zip.file(
        "MANIFEST.txt",
        [
          "WomenHaircut — کوتاهی مو بانوان",
          "Application ID: com.laxpartem.womenhaircut",
          "Developer: mohamadrezalak · supervised by laxpartem",
          "Produced at the request of Ms. Hassanpour (خانم حسن پور)",
          "",
          ...projectFiles.map((f) => f.path),
        ].join("\n")
      );
      const blob = await zip.generateAsync({
        type: "blob",
        compression: "DEFLATE",
        compressionOptions: { level: 6 },
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "WomenHaircut_Project.zip";
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 4000);
      setState("done");
      setTimeout(() => setState("idle"), 2600);
    } catch {
      setState("error");
      setTimeout(() => setState("idle"), 3200);
    }
  };

  const label =
    state === "working"
      ? "در حال ساخت بسته…"
      : state === "done"
      ? "بسته ساخته شد ✓"
      : state === "error"
      ? "خطا؛ دوباره تلاش کنید"
      : "دانلود WomenHaircut_Project.zip";

  return (
    <button
      type="button"
      onClick={build}
      disabled={state === "working"}
      className={[
        "group inline-flex min-h-[52px] items-center justify-center gap-3 rounded-full px-6 text-[14px] font-bold transition",
        compact ? "bg-[#c43d2e] text-white" : "bg-[#c43d2e] text-white",
        state === "working" ? "opacity-70" : "hover:bg-[#a93225]",
        "shadow-[0_14px_30px_-16px_rgba(196,61,46,.9)] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2b5fa8]",
      ].join(" ")}
      aria-label={label}
    >
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
        <path d="M12 3v12" />
        <path d="m7 11 5 5 5-5" />
        <path d="M4 21h16" />
      </svg>
      {label}
      <span className="mono text-[11px] font-normal opacity-70" dir="ltr">
        {projectFiles.length} files
      </span>
    </button>
  );
}

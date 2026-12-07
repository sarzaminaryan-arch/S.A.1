// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import { SceneThumb } from "../components/Scene";
import { allSteps, branches, MEDICAL_DISCLAIMER } from "../lib/content";
import { fa } from "../lib/persian";
import type { Nav, Tab } from "../lib/nav";
import { branchPercent, type ProgressApi } from "../lib/store";
import { ProgressBar } from "./BranchPage";

const BRANCH_TAB: Record<string, Tab> = { cutting: "cutting", hygiene: "hygiene", styling: "ac", health: "ac" };
const BRANCH_ICON: Record<string, string> = { cutting: "✂️", hygiene: "🧼", styling: "💇‍♀️", health: "🌿" };

export function Home({ nav, progress, goAc }: { nav: Nav; progress: ProgressApi; goAc: (sub: "styling" | "health") => void }) {
  const lastId = progress.lastStep ?? allSteps.find((s) => !progress.completed.includes(s.step.id))?.step.id ?? allSteps[0].step.id;
  const last = allSteps.find((s) => s.step.id === lastId)!;
  const total = allSteps.length;
  const done = progress.completed.length;

  const openBranch = (id: string) => {
    if (id === "styling" || id === "health") goAc(id);
    else nav.openTab(BRANCH_TAB[id]);
  };

  return (
    <div className="space-y-6 p-4 pb-8">
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-rose-600 via-pink-600 to-fuchsia-700 p-6 text-white shadow-lg">
        <div className="absolute -start-6 -top-6 h-32 w-32 rounded-full bg-white/10" aria-hidden />
        <div className="absolute -bottom-10 end-4 h-28 w-28 rounded-full bg-white/10" aria-hidden />
        <h1 className="relative text-2xl font-bold">سلام هنرجوی عزیز 👋</h1>
        <p className="relative mt-2 text-sm leading-7 opacity-95">بیایید قدم‌به‌قدم کوتاهی، بهداشت و آرایش مو را با تصویر و انیمیشن مرور کنیم.</p>
        <div className="relative mt-4 flex items-center gap-3">
          <div className="flex-1">
            <div className="h-2 overflow-hidden rounded-full bg-white/30">
              <div className="h-full rounded-full bg-white" style={{ width: `${(done / total) * 100}%` }} />
            </div>
          </div>
          <span className="text-xs font-bold">{fa(done)} از {fa(total)} مرحله</span>
        </div>
      </section>

      <section>
        <h2 className="mb-2 text-base font-bold text-slate-800 dark:text-slate-100">ادامه یادگیری</h2>
        <button
          onClick={() => nav.push({ name: "step", id: last.step.id })}
          className="flex min-h-[96px] w-full items-center gap-3 rounded-3xl bg-white p-3 text-start shadow-sm ring-1 ring-slate-200 transition active:scale-[0.99] dark:bg-slate-800 dark:ring-slate-700"
        >
          <div className="h-20 w-28 shrink-0 overflow-hidden rounded-2xl ring-1 ring-slate-100">
            <SceneThumb scene={last.step.media.scene} angles={last.step.angles} />
          </div>
          <div className="min-w-0 flex-1">
            <p className="text-xs text-slate-500 dark:text-slate-400">{last.branch.title}</p>
            <p className="truncate text-base font-bold text-slate-800 dark:text-white">{last.step.title}</p>
            <p className="mt-1 text-xs text-rose-600">ادامه ‹</p>
          </div>
        </button>
      </section>

      <section>
        <h2 className="mb-2 text-base font-bold text-slate-800 dark:text-slate-100">دسترسی سریع به شاخه‌ها</h2>
        <div className="grid grid-cols-2 gap-3">
          {branches.map((b) => (
            <button
              key={b.id}
              onClick={() => openBranch(b.id)}
              className="flex min-h-[132px] flex-col justify-between rounded-3xl bg-white p-4 text-start shadow-sm ring-1 ring-slate-200 transition active:scale-[0.98] dark:bg-slate-800 dark:ring-slate-700"
            >
              <span className="flex h-11 w-11 items-center justify-center rounded-2xl text-2xl" style={{ background: b.accent + "22" }}>
                {BRANCH_ICON[b.id]}
              </span>
              <span>
                <span className="block text-[15px] font-bold text-slate-800 dark:text-white">{b.title}</span>
                <span className="mb-2 mt-0.5 block text-[11px] leading-5 text-slate-500 dark:text-slate-400">{b.subtitle}</span>
                <ProgressBar value={branchPercent(b.id, progress.completed)} color={b.accent} />
              </span>
            </button>
          ))}
        </div>
      </section>

      <section className="grid grid-cols-2 gap-3">
        <button onClick={() => nav.push({ name: "angle" })} className="flex min-h-14 items-center justify-center gap-2 rounded-2xl bg-white text-sm font-bold text-slate-700 ring-1 ring-slate-200 active:scale-95 dark:bg-slate-800 dark:text-slate-100 dark:ring-slate-700">
          📐 زاویه‌سنج
        </button>
        <button onClick={() => nav.push({ name: "glossary" })} className="flex min-h-14 items-center justify-center gap-2 rounded-2xl bg-white text-sm font-bold text-slate-700 ring-1 ring-slate-200 active:scale-95 dark:bg-slate-800 dark:text-slate-100 dark:ring-slate-700">
          📖 واژه‌نامه
        </button>
      </section>

      <p className="rounded-2xl bg-slate-100 p-3 text-center text-[11px] leading-6 text-slate-500 dark:bg-slate-800 dark:text-slate-400">{MEDICAL_DISCLAIMER}</p>
    </div>
  );
}

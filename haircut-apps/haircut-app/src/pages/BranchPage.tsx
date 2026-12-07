// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import { SceneThumb } from "../components/Scene";
import { KeyPointsCard } from "../components/KeyPointsCard";
import { branchById, STATUS_LABEL, MEDICAL_DISCLAIMER } from "../lib/content";
import { fa } from "../lib/persian";
import { type Nav, useDisplayGroups } from "../lib/nav";
import { branchPercent, type ProgressApi } from "../lib/store";

export function ProgressBar({ value, color }: { value: number; color: string }) {
  return (
    <div className="h-2 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700" role="progressbar" aria-valuenow={value} aria-valuemin={0} aria-valuemax={100}>
      <div className="h-full rounded-full transition-all" style={{ width: `${value}%`, background: color }} />
    </div>
  );
}

export function BranchPage({ id, nav, progress }: { id: string; nav: Nav; progress: ProgressApi }) {
  const branch = branchById(id);
  const groups: Record<string, string[]> = {};
  branch.subcategories.forEach((s) => (groups[s.id] = s.section_summary));
  groups.__branch = branch.section_summary;
  const disp = useDisplayGroups(groups, id);
  const pct = branchPercent(id, progress.completed);
  const isHealth = id === "health";
  let counter = 0;

  return (
    <div className="space-y-6 p-4 pb-8">
      <header className="rounded-3xl p-5 text-white shadow-md" style={{ background: `linear-gradient(135deg, ${branch.accent}, ${branch.accent}bb)` }}>
        <h1 className="text-xl font-bold">{branch.title}</h1>
        <p className="mt-1 text-sm opacity-90">{branch.subtitle}</p>
        <div className="mt-4 flex items-center gap-3">
          <div className="flex-1">
            <div className="h-2 overflow-hidden rounded-full bg-white/30">
              <div className="h-full rounded-full bg-white" style={{ width: `${pct}%` }} />
            </div>
          </div>
          <span className="text-sm font-bold">{fa(pct)}٪</span>
        </div>
      </header>

      {isHealth && (
        <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-4 text-sm leading-7 text-emerald-900 dark:border-emerald-900 dark:bg-emerald-950 dark:text-emerald-100" role="note">
          ⚕️ {MEDICAL_DISCLAIMER}
        </div>
      )}

      {branch.subcategories.map((sub) => (
        <section key={sub.id} className="space-y-3">
          <div>
            <h2 className="text-lg font-bold text-slate-800 dark:text-slate-100">{sub.title}</h2>
            <p className="text-sm text-slate-500 dark:text-slate-400">{sub.description}</p>
          </div>
          <div className="space-y-3">
            {sub.steps.map((step) => {
              counter += 1;
              const done = progress.completed.includes(step.id);
              return (
                <button
                  key={step.id}
                  onClick={() => nav.push({ name: "step", id: step.id })}
                  className="flex min-h-[88px] w-full items-stretch gap-3 overflow-hidden rounded-2xl bg-white p-2 text-start shadow-sm ring-1 ring-slate-200 transition active:scale-[0.99] dark:bg-slate-800 dark:ring-slate-700"
                >
                  <div className="h-20 w-24 shrink-0 overflow-hidden rounded-xl ring-1 ring-slate-100">
                    <SceneThumb scene={step.media.scene} angles={step.angles} />
                  </div>
                  <div className="flex min-w-0 flex-1 flex-col justify-center gap-1">
                    <div className="flex items-center gap-2">
                      <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-xs font-bold text-white" style={{ background: branch.accent }}>
                        {fa(counter)}
                      </span>
                      <span className="truncate text-[15px] font-bold text-slate-800 dark:text-slate-100">{step.title}</span>
                    </div>
                    <div className="flex flex-wrap items-center gap-1.5 text-[11px] text-slate-500 dark:text-slate-400">
                      <span className="rounded-full bg-slate-100 px-2 py-0.5 dark:bg-slate-700">{step.level}</span>
                      <span>⏱ {fa(Math.round(step.duration_sec / 60))} دقیقه</span>
                      {step.status !== "ready" && (
                        <span className="rounded-full bg-amber-100 px-2 py-0.5 text-amber-800">{STATUS_LABEL[step.status]}</span>
                      )}
                      {progress.favorites.includes(step.id) && <span>❤️</span>}
                    </div>
                  </div>
                  <div className="flex w-8 items-center justify-center text-lg" aria-label={done ? "تکمیل‌شده" : "تکمیل‌نشده"}>
                    {done ? "✅" : "◻️"}
                  </div>
                </button>
              );
            })}
          </div>
          <KeyPointsCard
            points={disp[sub.id]}
            reviewed={progress.reviewed.includes("sub:" + sub.id)}
            onReview={() => progress.markReviewed("sub:" + sub.id)}
            accent={branch.accent}
            health={isHealth}
          />
        </section>
      ))}

      <KeyPointsCard
        points={disp.__branch}
        reviewed={progress.reviewed.includes("branch:" + id)}
        onReview={() => progress.markReviewed("branch:" + id)}
        accent={branch.accent}
        health={isHealth}
      />
    </div>
  );
}

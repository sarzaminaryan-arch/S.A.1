// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import { allSteps, branches } from "../lib/content";
import { fa } from "../lib/persian";
import type { Nav } from "../lib/nav";
import { branchPercent, computeBadges, DAILY_TASKS, type ProgressApi } from "../lib/store";
import { ProgressBar } from "./BranchPage";

export function ProgressPage({ nav, progress }: { nav: Nav; progress: ProgressApi }) {
  const badges = computeBadges(progress.completed);
  const favs = allSteps.filter((s) => progress.favorites.includes(s.step.id));
  const dailyPct = Math.round((progress.todayDone.length / DAILY_TASKS.length) * 100);

  return (
    <div className="space-y-6 p-4 pb-8">
      <h1 className="text-xl font-bold text-slate-900 dark:text-white">پیشرفت من</h1>

      <section className="space-y-4 rounded-3xl bg-white p-5 shadow-sm ring-1 ring-slate-200 dark:bg-slate-800 dark:ring-slate-700">
        <h2 className="text-base font-bold text-slate-800 dark:text-white">درصد تکمیل هر شاخه</h2>
        {branches.map((b) => {
          const p = branchPercent(b.id, progress.completed);
          return (
            <div key={b.id}>
              <div className="mb-1 flex justify-between text-sm text-slate-700 dark:text-slate-200">
                <span>{b.title}</span>
                <span className="font-bold">{fa(p)}٪</span>
              </div>
              <ProgressBar value={p} color={b.accent} />
            </div>
          );
        })}
        <p className="text-xs leading-6 text-slate-500 dark:text-slate-400">هر مرحله پس از فشردن «مرور کردم» در کارت نکات کلیدی تکمیل می‌شود.</p>
      </section>

      <section>
        <h2 className="mb-2 text-base font-bold text-slate-800 dark:text-white">نشان‌ها</h2>
        <div className="grid grid-cols-3 gap-3">
          {badges.map((b) => (
            <div
              key={b.id}
              className={"flex min-h-[112px] flex-col items-center justify-center gap-1 rounded-2xl p-2 text-center ring-1 " + (b.earned ? "bg-amber-50 ring-amber-200 dark:bg-amber-950 dark:ring-amber-800" : "bg-slate-100 opacity-60 ring-slate-200 grayscale dark:bg-slate-800 dark:ring-slate-700")}
            >
              <span className="text-3xl" aria-hidden>{b.icon}</span>
              <span className="text-[12px] font-bold text-slate-800 dark:text-slate-100">{b.title}</span>
              <span className="text-[10px] leading-4 text-slate-500 dark:text-slate-400">{b.desc}</span>
            </div>
          ))}
        </div>
      </section>

      <section className="rounded-3xl bg-white p-5 shadow-sm ring-1 ring-slate-200 dark:bg-slate-800 dark:ring-slate-700">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-base font-bold text-slate-800 dark:text-white">چک‌لیست روزانه مراقبت</h2>
          <span className="text-xs font-bold text-emerald-700 dark:text-emerald-300">{fa(dailyPct)}٪</span>
        </div>
        <ul className="space-y-1">
          {DAILY_TASKS.map((t) => {
            const on = progress.todayDone.includes(t.id);
            return (
              <li key={t.id}>
                <button
                  onClick={() => progress.toggleDaily(t.id)}
                  role="checkbox"
                  aria-checked={on}
                  className="flex min-h-12 w-full items-center gap-3 rounded-xl px-2 text-start text-sm text-slate-700 hover:bg-slate-50 dark:text-slate-200 dark:hover:bg-slate-700"
                >
                  <span className={"flex h-6 w-6 items-center justify-center rounded-lg border-2 text-xs " + (on ? "border-emerald-600 bg-emerald-600 text-white" : "border-slate-300")}>{on ? "✓" : ""}</span>
                  <span className={on ? "line-through opacity-60" : ""}>{t.label}</span>
                </button>
              </li>
            );
          })}
        </ul>
      </section>

      <section>
        <h2 className="mb-2 text-base font-bold text-slate-800 dark:text-white">علاقه‌مندی‌ها</h2>
        {favs.length === 0 ? (
          <p className="rounded-2xl bg-slate-100 p-4 text-sm text-slate-500 dark:bg-slate-800 dark:text-slate-400">هنوز مرحله‌ای به علاقه‌مندی‌ها اضافه نشده است.</p>
        ) : (
          <div className="space-y-2">
            {favs.map((f) => (
              <button key={f.step.id} onClick={() => nav.push({ name: "step", id: f.step.id })} className="flex min-h-12 w-full items-center justify-between rounded-2xl bg-white px-4 text-sm font-bold text-slate-700 ring-1 ring-slate-200 dark:bg-slate-800 dark:text-slate-100 dark:ring-slate-700">
                <span>❤️ {f.step.title}</span>
                <span className="text-xs font-normal text-slate-500">{f.branch.title}</span>
              </button>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import { ScenePlayer } from "../components/Scene";
import { KeyPointsCard } from "../components/KeyPointsCard";
import { branchSteps, findStep, glossaryMap, MEDICAL_DISCLAIMER, sourceById, STATUS_LABEL } from "../lib/content";
import { fa } from "../lib/persian";
import { type Nav, useDisplayGroups } from "../lib/nav";
import type { ProgressApi } from "../lib/store";

export function StepDetail({ id, nav, progress }: { id: string; nav: Nav; progress: ProgressApi }) {
  const flat = findStep(id)!;
  const { step, branch, sub } = flat;
  const list = branchSteps(branch.id);
  const idx = list.findIndex((s) => s.step.id === id);
  const prev = list[idx - 1];
  const next = list[idx + 1];
  const fav = progress.favorites.includes(id);
  const isHealth = branch.id === "health";

  const disp = useDisplayGroups({ text: [step.text_raw], kp: step.key_points }, id);
  const terms = step.terms.map((t) => glossaryMap.get(t)).filter(Boolean);

  const btn =
    "inline-flex min-h-12 flex-1 items-center justify-center gap-1 rounded-2xl px-3 text-sm font-bold ring-1 transition active:scale-95 disabled:opacity-40";

  return (
    <div className="space-y-5 p-4 pb-8">
      <div>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          {branch.title} › {sub.title} › مرحله {fa(idx + 1)} از {fa(list.length)}
        </p>
        <h1 className="mt-1 text-xl font-bold text-slate-900 dark:text-white">{step.title}</h1>
        <div className="mt-2 flex flex-wrap gap-2 text-xs">
          <span className="rounded-full bg-rose-100 px-2.5 py-1 text-rose-800">{step.level}</span>
          <span className="rounded-full bg-slate-200 px-2.5 py-1 text-slate-700">⏱ {fa(Math.round(step.duration_sec / 60))} دقیقه</span>
          {step.status !== "ready" && (
            <span className="rounded-full bg-amber-100 px-2.5 py-1 text-amber-800">{STATUS_LABEL[step.status]}</span>
          )}
        </div>
      </div>

      {step.status !== "ready" && (
        <div className="rounded-2xl border border-amber-200 bg-amber-50 p-3 text-xs leading-6 text-amber-900" role="note">
          این مرحله هنوز در انتظار بازبینی متخصص است و ممکن است تغییر کند.
        </div>
      )}

      <ScenePlayer scene={step.media.scene} angles={step.angles} duration={8} />

      {step.angles.length > 0 && (
        <button
          onClick={() => nav.push({ name: "angle" })}
          className="flex min-h-12 w-full items-center justify-center gap-2 rounded-2xl bg-white text-sm font-bold text-rose-700 ring-1 ring-rose-200 transition active:scale-[0.98] dark:bg-slate-800 dark:text-rose-300 dark:ring-slate-700"
        >
          📐 تمرین با زاویه‌سنج
        </button>
      )}

      <article className="rounded-3xl bg-white p-5 shadow-sm ring-1 ring-slate-200 dark:bg-slate-800 dark:ring-slate-700">
        <p className="text-[15px] leading-8 text-slate-700 dark:text-slate-200">{disp.text[0]}</p>
      </article>

      {isHealth && (
        <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-3 text-xs leading-6 text-emerald-900 dark:border-emerald-900 dark:bg-emerald-950 dark:text-emerald-100" role="note">
          ⚕️ {MEDICAL_DISCLAIMER}
        </div>
      )}

      {terms.length > 0 && (
        <div className="rounded-3xl bg-white p-4 ring-1 ring-slate-200 dark:bg-slate-800 dark:ring-slate-700">
          <h3 className="mb-2 text-sm font-bold text-slate-700 dark:text-slate-100">اصطلاحات این مرحله</h3>
          <dl className="space-y-2">
            {terms.map((t) => (
              <div key={t!.id} className="text-sm leading-7 text-slate-600 dark:text-slate-300">
                <dt className="inline font-bold text-slate-800 dark:text-white">
                  {fa(t!.fa)} (<span dir="ltr">{t!.en}</span>)
                </dt>
                <dd className="inline"> — {fa(t!.definition_fa)}</dd>
              </div>
            ))}
          </dl>
        </div>
      )}

      <KeyPointsCard
        points={disp.kp}
        reviewed={progress.completed.includes(id)}
        onReview={() => {
          progress.markComplete(id);
          progress.markReviewed("step:" + id);
        }}
        footer={isHealth ? undefined : "قدم‌به‌قدم پیش بروید؛ مسیر درست است."}
        accent={branch.accent}
        health={isHealth}
      />

      <div className="flex gap-2">
        <button className={btn + " bg-white text-slate-700 ring-slate-200 dark:bg-slate-800 dark:text-slate-100 dark:ring-slate-700"} disabled={!next} onClick={() => next && nav.replace({ name: "step", id: next.step.id })}>
          ‹ مرحله بعد
        </button>
        <button
          className={btn + (fav ? " bg-rose-600 text-white ring-rose-600" : " bg-white text-rose-700 ring-rose-200 dark:bg-slate-800 dark:text-rose-300 dark:ring-slate-700")}
          onClick={() => progress.toggleFavorite(id)}
          aria-pressed={fav}
        >
          {fav ? "❤️ علاقه‌مندی" : "🤍 علاقه‌مندی"}
        </button>
        <button className={btn + " bg-white text-slate-700 ring-slate-200 dark:bg-slate-800 dark:text-slate-100 dark:ring-slate-700"} disabled={!prev} onClick={() => prev && nav.replace({ name: "step", id: prev.step.id })}>
          مرحله قبل ›
        </button>
      </div>

      <div className="rounded-2xl bg-slate-100 p-4 text-xs leading-6 text-slate-600 dark:bg-slate-800 dark:text-slate-300">
        <h4 className="mb-1 font-bold">منابع این مرحله</h4>
        <ul className="list-inside list-disc">
          {step.sources.map((s) => {
            const src = sourceById(s.id);
            return (
              <li key={s.id}>
                <span dir="ltr">{src?.title}</span>
                {s.edition ? ` — ${fa(s.edition)}` : ""}
              </li>
            );
          })}
        </ul>
      </div>
    </div>
  );
}

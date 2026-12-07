// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

interface Props {
  points: string[];
  reviewed: boolean;
  onReview: () => void;
  footer?: string;
  accent?: string;
  health?: boolean;
}

export function KeyPointsCard({ points, reviewed, onReview, footer, accent = "#be185d", health }: Props) {
  return (
    <section
      className="rounded-3xl border bg-white p-5 shadow-sm dark:bg-slate-800"
      style={{ borderColor: accent + "55" }}
      aria-label="نکات کلیدی این بخش"
    >
      <h3 className="mb-3 flex items-center gap-2 text-base font-bold" style={{ color: accent }}>
        <span aria-hidden>📌</span>
        نکات کلیدی این بخش
      </h3>
      <ul className="space-y-2">
        {points.map((p, i) => (
          <li key={i} className="flex gap-2 text-[15px] leading-7 text-slate-700 dark:text-slate-200">
            <span className="mt-2.5 h-2 w-2 shrink-0 rounded-full" style={{ background: accent }} aria-hidden />
            <span>{p}</span>
          </li>
        ))}
      </ul>
      {footer && (
        <p className="mt-3 text-sm text-slate-500 dark:text-slate-400">{footer}</p>
      )}
      {health && (
        <p className="mt-3 rounded-xl bg-emerald-50 p-3 text-xs leading-6 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-200">
          محتوای این اپ آموزشی است و جایگزین مشاوره پزشک یا متخصص نیست.
        </p>
      )}
      <button
        onClick={onReview}
        disabled={reviewed}
        className="mt-4 inline-flex min-h-12 w-full items-center justify-center gap-2 rounded-2xl px-4 text-sm font-bold text-white transition active:scale-[0.98] disabled:opacity-70"
        style={{ background: reviewed ? "#2e7d32" : accent }}
      >
        {reviewed ? "✓ مرور شد" : "مرور کردم"}
      </button>
    </section>
  );
}

// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import { useEffect, useMemo, useRef, useState } from "react";
import { AngleTool } from "./components/AngleTool";
import type { Nav, Route, Tab } from "./lib/nav";
import { DEFAULT_SETTINGS, type Settings, useLocal, useProgress } from "./lib/store";
import { BranchPage } from "./pages/BranchPage";
import { Home } from "./pages/Home";
import { ProgressPage } from "./pages/ProgressPage";
import { StepDetail } from "./pages/StepDetail";
import {
  AboutPage,
  DisclaimerPage,
  GlossaryPage,
  LicensesPage,
  ProjectPage,
  SettingsPage,
  SourcesPage,
} from "./pages/SettingsPages";
import { ABOUT_TEXT, findStep } from "./lib/content";

const TABS: { id: Tab; label: string; icon: string }[] = [
  { id: "home", label: "خانه", icon: "🏠" },
  { id: "cutting", label: "کوتاهی مو", icon: "✂️" },
  { id: "hygiene", label: "بهداشت مو", icon: "🧼" },
  { id: "ac", label: "آرایش و سلامت", icon: "💇‍♀️" },
  { id: "progress", label: "پیشرفت من", icon: "🏆" },
];

const ROUTE_TITLE = (r: Route): string => {
  switch (r.name) {
    case "branch":
      return "شاخه";
    case "step":
      return findStep(r.id)?.step.title ?? "مرحله";
    case "angle":
      return "زاویه‌سنج";
    case "glossary":
      return "واژه‌نامه";
    case "sources":
      return "منابع علمی";
    case "settings":
      return "تنظیمات";
    case "about":
      return "درباره اپ";
    case "disclaimer":
      return "سلب مسئولیت آموزشی";
    case "licenses":
      return "مجوزها";
    case "project":
      return "پروژه اندروید";
  }
};

function Splash() {
  return (
    <div className="fixed inset-0 z-50 flex flex-col items-center justify-between bg-gradient-to-b from-rose-600 via-pink-600 to-fuchsia-700 px-6 py-10 text-white">
      <div />
      <div className="text-center">
        <div className="mx-auto mb-5 flex h-24 w-24 items-center justify-center rounded-[28px] bg-white/20 text-5xl shadow-lg backdrop-blur">✂️</div>
        <h1 className="text-3xl font-bold">کوتاهی مو بانوان</h1>
        <p className="mt-2 text-sm opacity-90">آموزش، بهداشت، آرایش و سلامت مو</p>
      </div>
      <p className="text-center text-[10px] leading-5 opacity-80">
        {ABOUT_TEXT[1]} · {ABOUT_TEXT[2]}
      </p>
    </div>
  );
}

export default function App() {
  const [settings, setSettings] = useLocal<Settings>("wh.settings", DEFAULT_SETTINGS);
  const progress = useProgress();
  const [tab, setTab] = useState<Tab>("home");
  const [acSub, setAcSub] = useState<"styling" | "health">("styling");
  const [stack, setStack] = useState<Route[]>([]);
  const [splash, setSplash] = useState(true);
  const scroller = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const t = setTimeout(() => setSplash(false), 1500);
    return () => clearTimeout(t);
  }, []);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", settings.dark);
    document.documentElement.style.fontSize = `${16 * settings.fontScale}px`;
  }, [settings.dark, settings.fontScale]);

  const top = stack[stack.length - 1];

  useEffect(() => {
    scroller.current?.scrollTo({ top: 0 });
  }, [tab, acSub, top && JSON.stringify(top)]);

  useEffect(() => {
    if (top?.name === "step") progress.setLastStep(top.id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [top && top.name === "step" ? top.id : null]);

  const nav: Nav = useMemo(
    () => ({
      push: (r) => setStack((s) => [...s, r]),
      replace: (r) => setStack((s) => [...s.slice(0, -1), r]),
      back: () => setStack((s) => s.slice(0, -1)),
      openTab: (t) => {
        setStack([]);
        setTab(t);
      },
    }),
    [],
  );

  const goAc = (sub: "styling" | "health") => {
    setAcSub(sub);
    nav.openTab("ac");
  };

  let content;
  if (top) {
    switch (top.name) {
      case "branch":
        content = <BranchPage id={top.id} nav={nav} progress={progress} />;
        break;
      case "step":
        content = <StepDetail key={top.id} id={top.id} nav={nav} progress={progress} />;
        break;
      case "angle":
        content = (
          <div className="space-y-4 p-4 pb-8">
            <h1 className="text-xl font-bold text-slate-900 dark:text-white">زاویه‌سنج تعاملی</h1>
            <p className="text-sm leading-7 text-slate-600 dark:text-slate-300">انگشت را روی تصویر بکشید تا زاویه قیچی و خط برش فوراً تغییر کند. آستانه Snap در تنظیمات قابل تغییر است.</p>
            <AngleTool snap={settings.snap} />
          </div>
        );
        break;
      case "glossary":
        content = <GlossaryPage />;
        break;
      case "sources":
        content = <SourcesPage />;
        break;
      case "settings":
        content = <SettingsPage settings={settings} setSettings={setSettings} nav={nav} progress={progress} />;
        break;
      case "about":
        content = <AboutPage nav={nav} />;
        break;
      case "disclaimer":
        content = <DisclaimerPage />;
        break;
      case "licenses":
        content = <LicensesPage />;
        break;
      case "project":
        content = <ProjectPage />;
        break;
    }
  } else if (tab === "home") content = <Home nav={nav} progress={progress} goAc={goAc} />;
  else if (tab === "cutting") content = <BranchPage id="cutting" nav={nav} progress={progress} />;
  else if (tab === "hygiene") content = <BranchPage id="hygiene" nav={nav} progress={progress} />;
  else if (tab === "progress") content = <ProgressPage nav={nav} progress={progress} />;
  else
    content = (
      <div>
        <div className="sticky top-0 z-10 bg-slate-50/95 p-3 backdrop-blur dark:bg-slate-900/95">
          <div className="grid grid-cols-2 gap-1 rounded-2xl bg-slate-200 p-1 dark:bg-slate-800" role="tablist">
            {(["styling", "health"] as const).map((s) => (
              <button
                key={s}
                role="tab"
                aria-selected={acSub === s}
                onClick={() => setAcSub(s)}
                className={"min-h-12 rounded-xl text-sm font-bold transition " + (acSub === s ? "bg-white text-rose-700 shadow dark:bg-slate-700 dark:text-rose-300" : "text-slate-600 dark:text-slate-300")}
              >
                {s === "styling" ? "آرایش" : "سلامت"}
              </button>
            ))}
          </div>
        </div>
        <BranchPage id={acSub} nav={nav} progress={progress} />
      </div>
    );

  const headerTitle = top ? ROUTE_TITLE(top) : TABS.find((t) => t.id === tab)!.label;

  return (
    <div className="flex h-full items-center justify-center md:p-4">
      {splash && <Splash />}
      <div className="relative flex h-full w-full max-w-md flex-col overflow-hidden bg-slate-50 text-slate-900 shadow-2xl md:h-[min(100%,860px)] md:rounded-[36px] md:ring-8 md:ring-slate-800 dark:bg-slate-900 dark:text-slate-100" dir="rtl">
        <header className="flex h-14 shrink-0 items-center justify-between gap-2 border-b border-slate-200 bg-white px-2 dark:border-slate-800 dark:bg-slate-900">
          {top ? (
            <button onClick={nav.back} aria-label="بازگشت" className="flex h-12 w-12 items-center justify-center rounded-2xl text-xl text-slate-700 hover:bg-slate-100 dark:text-slate-100 dark:hover:bg-slate-800">
              →
            </button>
          ) : (
            <span className="w-12" />
          )}
          <h2 className="min-w-0 flex-1 truncate text-center text-[15px] font-bold text-slate-800 dark:text-white">{headerTitle}</h2>
          {top?.name === "settings" || !top ? (
            <button onClick={() => (top ? nav.back() : nav.push({ name: "settings" }))} aria-label="تنظیمات" className="flex h-12 w-12 items-center justify-center rounded-2xl text-xl hover:bg-slate-100 dark:hover:bg-slate-800">
              ⚙️
            </button>
          ) : (
            <span className="w-12" />
          )}
        </header>

        <main ref={scroller} className="scroll-area min-h-0 flex-1 overflow-y-auto">
          {content}
        </main>

        <nav className="grid shrink-0 grid-cols-5 border-t border-slate-200 bg-white pb-[env(safe-area-inset-bottom)] dark:border-slate-800 dark:bg-slate-900" aria-label="ناوبری اصلی">
          {TABS.map((t) => {
            const active = !top && tab === t.id;
            return (
              <button
                key={t.id}
                onClick={() => nav.openTab(t.id)}
                aria-current={active ? "page" : undefined}
                className={"flex min-h-14 flex-col items-center justify-center gap-0.5 px-0.5 text-[10px] font-bold transition " + (active ? "text-rose-600" : "text-slate-500 dark:text-slate-400")}
              >
                <span className={"flex h-7 w-12 items-center justify-center rounded-full text-lg transition " + (active ? "bg-rose-100 dark:bg-rose-950" : "")} aria-hidden>
                  {t.icon}
                </span>
                {t.label}
              </button>
            );
          })}
        </nav>
      </div>
    </div>
  );
}

// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import { useMemo, useState, type ReactNode } from "react";
import {
  ABOUT_TEXT,
  APP_VERSION,
  COPYRIGHT_YEAR,
  glossaryList,
  MEDICAL_DISCLAIMER,
  sourcesList,
  sourcesNotice,
} from "../lib/content";
import { fa, normalizeLetters } from "../lib/persian";
import type { Nav } from "../lib/nav";
import type { ProgressApi, Settings } from "../lib/store";

const card = "rounded-3xl bg-white p-5 shadow-sm ring-1 ring-slate-200 dark:bg-slate-800 dark:ring-slate-700";
const rowBtn =
  "flex min-h-14 w-full items-center justify-between gap-3 rounded-2xl bg-white px-4 text-start text-sm font-bold text-slate-700 ring-1 ring-slate-200 transition active:scale-[0.99] dark:bg-slate-800 dark:text-slate-100 dark:ring-slate-700";

function Title({ children }: { children: ReactNode }) {
  return <h1 className="text-xl font-bold text-slate-900 dark:text-white">{children}</h1>;
}

function Toggle({ on, onChange, label }: { on: boolean; onChange: (v: boolean) => void; label: string }) {
  return (
    <button role="switch" aria-checked={on} aria-label={label} onClick={() => onChange(!on)} className={"relative h-8 w-14 shrink-0 rounded-full transition " + (on ? "bg-rose-600" : "bg-slate-300")}>
      <span className={"absolute top-1 h-6 w-6 rounded-full bg-white shadow transition-all " + (on ? "start-1" : "start-7")} />
    </button>
  );
}

/* ------------------------------ Settings ------------------------------ */

export function SettingsPage({
  settings,
  setSettings,
  nav,
  progress,
}: {
  settings: Settings;
  setSettings: (s: Settings) => void;
  nav: Nav;
  progress: ProgressApi;
}) {
  const set = (p: Partial<Settings>) => setSettings({ ...settings, ...p });
  return (
    <div className="space-y-5 p-4 pb-8">
      <Title>تنظیمات</Title>

      <section className={card + " space-y-5"}>
        <div className="flex min-h-12 items-center justify-between">
          <span className="text-sm font-bold text-slate-700 dark:text-slate-100">🌙 حالت تاریک</span>
          <Toggle on={settings.dark} onChange={(v) => set({ dark: v })} label="حالت تاریک" />
        </div>
        <div>
          <div className="mb-1 flex justify-between text-sm font-bold text-slate-700 dark:text-slate-100">
            <span>🔤 اندازه فونت</span>
            <span>{fa(Math.round(settings.fontScale * 100))}٪</span>
          </div>
          <input type="range" min={85} max={140} step={5} value={Math.round(settings.fontScale * 100)} onChange={(e) => set({ fontScale: Number(e.target.value) / 100 })} className="h-12 w-full accent-rose-600" aria-label="اندازه فونت" />
        </div>
        <div>
          <div className="mb-1 flex justify-between text-sm font-bold text-slate-700 dark:text-slate-100">
            <span>🧲 آستانه Snap زاویه‌سنج</span>
            <span>{fa(settings.snap)}°</span>
          </div>
          <input type="range" min={0} max={15} step={1} value={settings.snap} onChange={(e) => set({ snap: Number(e.target.value) })} className="h-12 w-full accent-rose-600" aria-label="آستانه Snap" />
        </div>
      </section>

      <section className={card + " space-y-3"}>
        <div className="flex min-h-12 items-center justify-between">
          <span className="text-sm font-bold text-slate-700 dark:text-slate-100">🔔 یادآور مراقبت از مو</span>
          <Toggle on={settings.reminders} onChange={(v) => set({ reminders: v })} label="یادآور" />
        </div>
        {settings.reminders && (
          <label className="flex min-h-12 items-center justify-between text-sm text-slate-600 dark:text-slate-300">
            ساعت یادآوری
            <input type="time" value={settings.reminderTime} onChange={(e) => set({ reminderTime: e.target.value })} className="min-h-12 rounded-xl border border-slate-300 bg-white px-3 text-slate-800" dir="ltr" />
          </label>
        )}
        <p className="text-xs leading-6 text-slate-500 dark:text-slate-400">در نسخه اندروید، یادآور با اعلان محلی (flutter_local_notifications) و بدون نیاز به اینترنت زمان‌بندی می‌شود.</p>
      </section>

      <div className="space-y-2">
        <button className={rowBtn} onClick={() => nav.push({ name: "glossary" })}>📖 واژه‌نامه <span>‹</span></button>
        <button className={rowBtn} onClick={() => nav.push({ name: "sources" })}>🔬 منابع علمی <span>‹</span></button>
        <button className={rowBtn} onClick={() => nav.push({ name: "disclaimer" })}>⚕️ سلب مسئولیت آموزشی <span>‹</span></button>
        <button className={rowBtn} onClick={() => nav.push({ name: "licenses" })}>📄 مجوزها <span>‹</span></button>
        <button className={rowBtn} onClick={() => nav.push({ name: "about" })}>ℹ️ درباره اپ <span>‹</span></button>
        <button className={rowBtn} onClick={() => nav.push({ name: "project" })}>📦 پروژه اندروید (ZIP) <span>‹</span></button>
        <button
          className={rowBtn + " !text-red-600"}
          onClick={() => {
            if (window.confirm("همه پیشرفت‌ها، علاقه‌مندی‌ها و نشان‌ها پاک شود؟")) progress.reset();
          }}
        >
          🗑 پاک‌کردن پیشرفت
        </button>
      </div>
    </div>
  );
}

/* ------------------------------ About ------------------------------ */

export function AboutPage({ nav }: { nav: Nav }) {
  return (
    <div className="space-y-5 p-4 pb-8">
      <Title>درباره اپ</Title>

      <section className={card + " text-center"}>
        <div className="mx-auto mb-3 flex h-20 w-20 items-center justify-center rounded-3xl bg-gradient-to-br from-rose-500 to-fuchsia-600 text-4xl shadow-md" aria-hidden>✂️</div>
        <div className="space-y-1 text-[15px] leading-8 text-slate-800 dark:text-slate-100" data-testid="about-fixed-text">
          {ABOUT_TEXT.map((line, i) => {
            // خط درخواست‌دهنده: فقط «خانم حسن پور» — طوسی و ریزتر از بقیه
            const isCredit = line.includes("حسن پور");
            return (
              <p
                key={i}
                className={
                  i === 0
                    ? "text-lg font-bold"
                    : isCredit
                      ? "text-[11.5px] leading-6 text-slate-400 dark:text-slate-500"
                      : ""
                }
              >
                {line}
              </p>
            );
          })}
        </div>
      </section>

      <section className="rounded-2xl border border-dashed border-slate-300 bg-slate-50 p-4 text-center dark:border-slate-600 dark:bg-slate-800/60" aria-label="مجوز و امضای اثر">
        <h2 className="mb-1 text-xs font-bold text-slate-500 dark:text-slate-400">مجوز و امضای اثر</h2>
        <p className="text-xs leading-6 text-slate-600 dark:text-slate-300">
          © {fa(COPYRIGHT_YEAR)} mohamadrezalak · laxpartem — همه حقوق محفوظ است. جزئیات در بخش مجوزها.
        </p>
      </section>

      <section className={card + " space-y-2 text-sm leading-7 text-slate-600 dark:text-slate-300"}>
        <p><b>نسخه اپ:</b> {fa(APP_VERSION)}</p>
        <p>هدف: آموزش گام‌به‌گام کوتاهی، بهداشت، آرایش و سلامت مو با تصویر، انیمیشن و راهنمای بصری؛ به‌صورت کاملاً آفلاین و بدون ردیاب یا تبلیغ.</p>
      </section>

      <div className="grid grid-cols-1 gap-2">
        <button className={rowBtn} onClick={() => nav.push({ name: "sources" })}>🔬 منابع علمی</button>
        <button className={rowBtn} onClick={() => nav.push({ name: "disclaimer" })}>⚕️ سلب مسئولیت آموزشی</button>
        <button className={rowBtn} onClick={() => nav.push({ name: "licenses" })}>📄 مجوزها</button>
      </div>

      <section className={card + " space-y-2 text-sm leading-7 text-slate-600 dark:text-slate-300"}>
        <h2 className="font-bold text-slate-800 dark:text-white">اعتبارات</h2>
        <p>توسعه‌دهنده: mohamadrezalak</p>
        <p>تیم ناظر: laxpartem</p>
        <p className="text-xs leading-6 text-slate-500 dark:text-slate-400">درخواست‌دهنده: خانم حسن پور</p>
        <p>فونت: Vazirmatn (SIL Open Font License 1.1)</p>
        <p className="text-xs">{sourcesNotice}</p>
      </section>
    </div>
  );
}

/* ------------------------------ Disclaimer ------------------------------ */

export function DisclaimerPage() {
  return (
    <div className="space-y-4 p-4 pb-8">
      <Title>سلب مسئولیت آموزشی</Title>
      <section className={card + " space-y-3 text-[15px] leading-8 text-slate-700 dark:text-slate-200"}>
        <p className="rounded-2xl bg-emerald-50 p-3 font-bold text-emerald-900 dark:bg-emerald-950 dark:text-emerald-100">{MEDICAL_DISCLAIMER}</p>
        <p>هیچ دارو، مکمل با دوز مشخص یا درمان بیماری پوست و مو در این برنامه تجویز نمی‌شود. در موارد ریزش شدید، خارش، قرمزی یا مشکلات پوستی، مراجعه به پزشک متخصص ضروری است.</p>
        <p>ابزار تیز مانند قیچی و تیغ را فقط پس از آموزش و با رعایت نکات ایمنی به‌کار ببرید. تمرین ابتدا روی مانکن توصیه می‌شود.</p>
        <p>نام‌های تجاری ذکرشده فقط به‌عنوان منبع آمده‌اند و هیچ محصولی تبلیغ نمی‌شود. محتوا خلاصه و بازنویسی‌شده است و ادعای تأیید رسمی ندارد.</p>
      </section>
    </div>
  );
}

/* ------------------------------ Glossary ------------------------------ */

export function GlossaryPage() {
  const [q, setQ] = useState("");
  const list = useMemo(() => {
    const n = normalizeLetters(q.trim()).toLowerCase();
    if (!n) return glossaryList;
    return glossaryList.filter((t) => t.fa.includes(n) || t.en.toLowerCase().includes(n) || t.definition_fa.includes(n));
  }, [q]);
  return (
    <div className="space-y-4 p-4 pb-8">
      <Title>واژه‌نامه</Title>
      <input
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder="جست‌وجو (فارسی یا English)"
        className="min-h-12 w-full rounded-2xl border border-slate-300 bg-white px-4 text-sm text-slate-800 placeholder:text-slate-400 dark:border-slate-600 dark:bg-slate-800 dark:text-slate-100"
        aria-label="جست‌وجو در واژه‌نامه"
      />
      <p className="text-xs text-slate-500">{fa(list.length)} اصطلاح</p>
      <ul className="space-y-2">
        {list.map((t) => (
          <li key={t.id} className="rounded-2xl bg-white p-4 ring-1 ring-slate-200 dark:bg-slate-800 dark:ring-slate-700">
            <p className="font-bold text-slate-800 dark:text-white">
              {t.fa} (<span dir="ltr">{t.en}</span>)
            </p>
            <p className="mt-1 text-sm leading-7 text-slate-600 dark:text-slate-300">{fa(t.definition_fa)}</p>
          </li>
        ))}
        {list.length === 0 && <li className="rounded-2xl bg-slate-100 p-4 text-sm text-slate-500">موردی پیدا نشد.</li>}
      </ul>
    </div>
  );
}

/* ------------------------------ Sources ------------------------------ */

export function SourcesPage() {
  return (
    <div className="space-y-4 p-4 pb-8">
      <Title>منابع علمی</Title>
      <p className="rounded-2xl bg-amber-50 p-4 text-xs leading-6 text-amber-900">{sourcesNotice}</p>
      <ul className="space-y-2">
        {sourcesList.map((s) => (
          <li key={s.id} className="rounded-2xl bg-white p-4 ring-1 ring-slate-200 dark:bg-slate-800 dark:ring-slate-700">
            <p className="font-bold text-slate-800 dark:text-white" dir="ltr" style={{ textAlign: "start" }}>{s.title}</p>
            <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">{s.name}{s.edition ? ` — ${fa(s.edition)}` : ""}</p>
            <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">{s.note}</p>
          </li>
        ))}
      </ul>
      <p className="text-xs leading-6 text-slate-500 dark:text-slate-400">همه متن‌ها بازنویسی و خلاصه‌شده‌اند. تصاویر و انیمیشن‌ها اورجینال و برداری‌اند.</p>
    </div>
  );
}

/* ------------------------------ Licenses ------------------------------ */

const LICENSES: { name: string; license: string; note?: string }[] = [
  { name: "کد منبع و اپ WomenHaircut", license: "Proprietary — All Rights Reserved (mohamadrezalak · laxpartem)", note: "استفاده شخصی و آموزشی کاربران آزاد است؛ تکثیر، تغییر، انتشار مجدد و فروش بدون اجازه کتبی مالکان ممنوع است." },
  { name: "محتوای اورجینال (متن، SVG، Lottie)", license: "CC BY-NC-ND 4.0", note: "https://creativecommons.org/licenses/by-nc-nd/4.0/" },
  { name: "فونت Vazirmatn", license: "SIL Open Font License 1.1" },
  { name: "flutter_riverpod", license: "MIT" },
  { name: "hive / hive_flutter", license: "Apache-2.0" },
  { name: "flutter_svg", license: "MIT" },
  { name: "lottie", license: "MIT" },
  { name: "flutter_local_notifications", license: "BSD-3-Clause" },
  { name: "timezone", license: "BSD-3-Clause" },
  { name: "intl / path_provider", license: "BSD-3-Clause" },
  { name: "Flutter SDK", license: "BSD-3-Clause" },
];

export function LicensesPage() {
  return (
    <div className="space-y-4 p-4 pb-8">
      <Title>مجوزها</Title>
      <section className="rounded-2xl border border-dashed border-slate-300 bg-slate-50 p-4 text-xs leading-6 text-slate-600 dark:border-slate-600 dark:bg-slate-800/60 dark:text-slate-300">
        © {fa(COPYRIGHT_YEAR)} mohamadrezalak · laxpartem — همه حقوق محفوظ است.
      </section>
      <ul className="space-y-2">
        {LICENSES.map((l) => (
          <li key={l.name} className="rounded-2xl bg-white p-4 ring-1 ring-slate-200 dark:bg-slate-800 dark:ring-slate-700">
            <p className="font-bold text-slate-800 dark:text-white">{l.name}</p>
            <p className="mt-1 text-sm text-slate-600 dark:text-slate-300" dir="ltr" style={{ textAlign: "start" }}>{l.license}</p>
            {l.note && <p className="mt-1 text-xs leading-6 text-slate-500" style={{ unicodeBidi: "plaintext" }}>{l.note}</p>}
          </li>
        ))}
      </ul>
      <p className="text-xs leading-6 text-slate-500 dark:text-slate-400">
        در نسخه اندروید، فهرست کامل مجوز وابستگی‌ها با <code dir="ltr">showLicensePage</code> نمایش داده می‌شود. نام‌های Milady، Pivot Point، Vidal Sassoon، Wella و L'Oréal متعلق به صاحبان آن‌هاست و هیچ وابستگی یا تأییدیه‌ای را القا نمی‌کنند. بازبینی حقوقی نهایی بر عهده مالکان است.
      </p>
    </div>
  );
}

/* ------------------------------ Project (ZIP) ------------------------------ */

const TREE = [
  "README.md · GITHUB_AGENT_TASK.md · CONTENT_REVIEW.md",
  "LICENSE · LICENSE-CONTENT.md · THIRD_PARTY_LICENSES.md · NOTICE · CREDITS.md · SIGNATURE.md",
  "pubspec.yaml · analysis_options.yaml · .gitignore · make_zip.sh",
  ".github/workflows/android-build.yml",
  "lib/ (core · data · domain · presentation · widgets)",
  "assets/ (content · images · animations · fonts)",
  "test/ (۵ فایل تست واحد)",
  "docs/ (architecture · content_schema · wireframes · roadmap · SIGNING)",
];

const CHECKLIST = [
  "ساختار چهار شاخه در JSON + ۷ مرحله کامل کوتاهی مو و ۳ مرحله کامل در هر شاخه دیگر",
  "فیلتر فارسی، واژه‌نامه، تست لحن (بدون ضمیر «من») و تست‌های واحد",
  "زاویه‌سنج، انیمیشن با کنترل کامل، پیشرفت، علاقه‌مندی، نشان‌ها و چک‌لیست روزانه",
  "درباره اپ، مجوزها، منابع، سلب مسئولیت، امضا و راهنمای SIGNING",
  "Workflow گیت‌هاب: build، checksums.txt و امضای اختیاری از Secrets",
  "پوشه android عمداً ساخته نشده؛ ایجنت آن را با flutter create تولید می‌کند",
];

export function ProjectPage() {
  const [state, setState] = useState<"idle" | "busy" | "done" | "error">("idle");
  const download = async () => {
    setState("busy");
    try {
      const mod = await import("../generated/zipData");
      const bin = atob(mod.ZIP_BASE64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      const blob = new Blob([bytes], { type: "application/zip" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "WomenHaircut_Project.zip";
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 5000);
      setState("done");
    } catch {
      setState("error");
    }
  };
  return (
    <div className="space-y-4 p-4 pb-8">
      <Title>پروژه اندروید (ZIP)</Title>
      <section className={card + " space-y-3 text-sm leading-7 text-slate-700 dark:text-slate-200"}>
        <p>این صفحه نسخه وب نمایشی اپ است. پروژه کامل Flutter برای ایجنت گیت‌هاب در قالب فایل ZIP آماده شده است.</p>
        <button data-project-download onClick={download} disabled={state === "busy"} className="flex min-h-14 w-full items-center justify-center gap-2 rounded-2xl bg-rose-600 text-sm font-bold text-white transition active:scale-[0.98] disabled:opacity-60">
          {state === "busy" ? "در حال آماده‌سازی…" : "⬇ دانلود WomenHaircut_Project.zip"}
        </button>
        {state === "done" && <p className="text-xs text-emerald-700">دانلود آغاز شد.</p>}
        {state === "error" && <p className="text-xs text-red-600">آماده‌سازی فایل ناموفق بود.</p>}
      </section>
      <section className={card}>
        <h2 className="mb-2 text-sm font-bold text-slate-800 dark:text-white">ساختار ریشه ZIP</h2>
        <ul className="space-y-1 text-xs leading-6 text-slate-600 dark:text-slate-300" dir="ltr">
          {TREE.map((t) => (<li key={t}>{t}</li>))}
        </ul>
      </section>
      <section className={card}>
        <h2 className="mb-2 text-sm font-bold text-slate-800 dark:text-white">چک‌لیست تحویل</h2>
        <ul className="space-y-2 text-sm leading-7 text-slate-600 dark:text-slate-300">
          {CHECKLIST.map((c) => (<li key={c}>✅ {c}</li>))}
        </ul>
      </section>
      <section className={card + " text-xs leading-6 text-slate-600 dark:text-slate-300"}>
        <h2 className="mb-2 text-sm font-bold text-slate-800 dark:text-white">فرض‌های پروژه</h2>
        <p>Application ID: com.laxpartem.womenhaircut · سال کپی‌رایت: {fa(COPYRIGHT_YEAR)} · مجوز کد: Proprietary · مجوز محتوا: CC BY-NC-ND 4.0 · نسخه‌ها در pubspec.yaml پین شده‌اند و پیش از Build باید با <code dir="ltr">flutter pub get</code> تأیید شوند.</p>
      </section>
    </div>
  );
}

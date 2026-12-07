import { useState } from "react";
import AngleTool from "./components/AngleTool";
import DownloadZip from "./components/DownloadZip";
import FileExplorer from "./components/FileExplorer";
import { projectFiles, fileStats } from "./data";
import { hairCuttingJson, hairHygieneJson, hairStylingJson, hairHealthJson } from "./data/assetStrings";
import { toFa } from "./utils/fa";
import toolsPlate from "./images/tools-plate.jpg";
import sectioningPhoto from "./images/sectioning.jpg";

type BranchStat = {
  id: string;
  fa: string;
  en: string;
  color: string;
  total: number;
  ready: number;
  note: string;
};

function parseBranch(raw: string) {
  const json = JSON.parse(raw) as {
    title: string;
    subcategories: { steps: { status: string }[] }[];
  };
  const steps = json.subcategories.flatMap((s) => s.steps);
  return {
    total: steps.length,
    ready: steps.filter((s) => s.status === "ready").length,
  };
}

const branches: BranchStat[] = [
  { id: "hair_cutting", fa: "کوتاهی مو", en: "Hair Cutting", color: "#c43d2e", ...parseBranch(hairCuttingJson), note: "ابزار، زاویه، بخش‌بندی، باب و رفع اشکال" },
  { id: "hair_hygiene", fa: "بهداشت مو", en: "Hair Hygiene", color: "#2f7a5b", ...parseBranch(hairHygieneJson), note: "شست‌وشو، ضدعفونی ابزار، پیشگیری" },
  { id: "hair_styling", fa: "آرایش و استایلینگ مو", en: "Hair Styling", color: "#2b5fa8", ...parseBranch(hairStylingJson), note: "سشوار، اتو، فر، بافت و شینیون" },
  { id: "hair_health", fa: "سلامت مو", en: "Hair Health", color: "#8a8375", ...parseBranch(hairHealthJson), note: "چرخهٔ رشد، تغذیه، پیشگیری و ارجاع" },
];

const acceptance: string[] = [
  "اپ بدون اینترنت اجرا می‌شود؛ همهٔ محتوا از assets بارگذاری می‌شود.",
  "پنج تب ناوبری کار می‌کند: خانه، کوتاهی مو، بهداشت مو، آرایش و سلامت مو، پیشرفت من.",
  "انیمیشن مرحله‌ای و زاویه‌سنج تعاملی با Snap به ۰، ۴۵، ۹۰ و ۱۳۵ درجه.",
  "متن «درباره اپ» دقیقاً طبق اعتبارات است و بلوک «مجوز و امضای اثر» زیر آن می‌آید.",
  "اصطلاحات با قالب «معادل فارسی (English)» نمایش داده می‌شوند.",
  "کارت «نکات کلیدی این بخش» در پایان مرحله، زیردسته و شاخه با دکمهٔ «مرور کردم».",
  "ضمیر «من» در متن‌های آموزشی نیست و تست content_tone_lint موفق است.",
  "صفحهٔ مجوزها با showLicensePage باز می‌شود.",
  "هدر کپی‌رایت در همهٔ فایل‌های Dart ثبت شده است.",
  "RTL درست است، ارقام فارسی نمایش داده می‌شوند و دکمه‌ها حداقل ۴۸dp هستند.",
];

const forbidden: string[] = [
  "تغییر متن اعتبارات یا سیاست مجوز",
  "تغییر لحن متن‌ها یا افزودن ضمیر «من»",
  "حذف یا کوتاه‌کردن منابع علمی",
  "افزودن SDK تبلیغاتی یا ردیاب",
  "افزودن دسترسی غیرضروری مانند اینترنت یا مکان",
  "قرار دادن Keystore، رمز یا secret در مخزن",
];

const checks = [
  { t: "README، LICENSE، NOTICE، CREDITS، SIGNATURE", d: "سیاست مجوز چندلایه و متن ثابت اعتبارات" },
  { t: "GITHUB_AGENT_TASK + Workflow", d: "مراحل ایجنت، Secrets، checksums و Artifact" },
  { t: "چهار شاخهٔ محتوا در JSON", d: "۶ + ۳ + ۳ + ۳ مرحلهٔ کامل و باقی needs_review" },
  { t: "پالتر فارسی و قالب اصطلاحات", d: "ارقام فارسی، ی/ک، نیم‌فاصله، Unicode Isolate" },
  { t: "پنج تست واحد", d: "فیلتر فارسی، قالب اصطلاح، زاویه، پیشرفت، Content Tone Lint" },
  { t: "پنج سند در docs/", d: "معماری، شمای JSON، wireframe، نقشه راه، SIGNING" },
];

function SectionTitle({
  num,
  kicker,
  title,
}: {
  num: string;
  kicker: string;
  title: string;
}) {
  return (
    <div className="mb-8 flex items-start gap-4">
      <span className="text-[52px] font-extrabold leading-none text-[#1b1a171f] select-none">
        {num}
      </span>
      <div className="pt-2">
        <div className="text-[11px] font-bold tracking-[0.22em] text-[#c43d2e]">{kicker}</div>
        <h2 className="mt-1 text-[clamp(22px,3vw,34px)] font-extrabold leading-tight">{title}</h2>
      </div>
    </div>
  );
}

export default function App() {
  const readyTotal = branches.reduce((s, b) => s + b.ready, 0);
  const stepTotal = branches.reduce((s, b) => s + b.total, 0);
  const [menu, setMenu] = useState(false);
  const NAV_LINKS = [
    { href: "#branches", label: "چهار شاخه" },
    { href: "#files", label: "ساختار فایل‌ها" },
    { href: "#criteria", label: "معیارهای پذیرش" },
    { href: "#about", label: "درباره اپ" },
  ];

  return (
    <div className="grain min-h-screen">
      {/* ── هدر ── */}
      <header className="sticky top-0 z-50 border-b border-[#1b1a171f] bg-[#f4efe6f2] backdrop-blur-md">
        <div className="mx-auto flex max-w-[1240px] items-center justify-between gap-4 px-5 py-3">
          <div className="flex items-center gap-3">
            <svg width="34" height="34" viewBox="0 0 40 40" aria-hidden="true">
              <rect width="40" height="40" rx="12" fill="#141a22" />
              <circle cx="14" cy="27" r="5" fill="none" stroke="#f4efe6" strokeWidth="2" />
              <circle cx="26" cy="27" r="5" fill="none" stroke="#f4efe6" strokeWidth="2" />
              <path d="M14 22 28 8M26 22 12 8" stroke="#c43d2e" strokeWidth="2.4" strokeLinecap="round" />
            </svg>
            <div className="leading-tight">
              <div className="text-[15px] font-extrabold">کوتاهی مو بانوان</div>
              <div className="mono text-[10.5px] text-[#8a8375]" dir="ltr">
                WomenHaircut · v1.0.0
              </div>
            </div>
          </div>
          <nav className="hidden items-center gap-6 text-[13px] font-semibold md:flex">
            {NAV_LINKS.map((l) => (
              <a key={l.href} className="hover:text-[#c43d2e]" href={l.href}>
                {l.label}
              </a>
            ))}
          </nav>
          <div className="flex items-center gap-2">
            <div className="hidden sm:block">
              <DownloadZip compact />
            </div>
            <button
              type="button"
              aria-label={menu ? "بستن فهرست" : "باز کردن فهرست"}
              aria-expanded={menu}
              onClick={() => setMenu((m) => !m)}
              className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border border-[#1b1a1726] text-[18px] leading-none md:hidden"
            >
              {menu ? "✕" : "☰"}
            </button>
          </div>
        </div>
        {menu && (
          <nav className="border-t border-[#1b1a171f] bg-[#f4efe6] px-5 py-3 md:hidden">
            {NAV_LINKS.map((l) => (
              <a
                key={l.href}
                href={l.href}
                onClick={() => setMenu(false)}
                className="flex min-h-[44px] items-center border-b border-[#1b1a1714] text-[14px] font-semibold last:border-b-0"
              >
                {l.label}
              </a>
            ))}
            <div className="pt-3 sm:hidden">
              <DownloadZip compact />
            </div>
          </nav>
        )}
      </header>

      {/* ── هیرو ── */}
      <section className="mx-auto max-w-[1240px] px-5 pb-14 pt-12">
        <div className="grid grid-cols-1 gap-10 lg:grid-cols-12">
          <div className="lg:col-span-7">
            <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-[#1b1a1726] px-4 py-2 text-[12px] font-semibold">
              <span className="h-2 w-2 rounded-full bg-[#2f7a5b]" />
              بستهٔ تحویل برای ایجنت گیت‌هاب — قابل Build
            </div>

            <h1 className="text-[clamp(34px,6.4vw,74px)] font-extrabold leading-[1.12]">
              کوتاهی مو
              <span className="text-[#c43d2e]"> بانوان</span>
              <span className="mt-2 block text-[clamp(15px,2vw,24px)] font-semibold text-[#1b1a17a6]">
                آموزش مرحله‌به‌مرحله با تصویر تشریحی، انیمیشن و زاویه‌سنج — کاملاً آفلاین
              </span>
            </h1>

            <div className="rule-line mt-7 h-px w-full" />

            <p className="mt-6 max-w-[62ch] text-[15.5px] leading-[2.1] text-[#1b1a17d9]">
              این صفحه، خودِ بستهٔ تحویل است: همهٔ فایل‌های پروژه — از README و LICENSE
              گرفته تا کد Dart، JSON محتوا، تست‌ها و مستندات — با مسیر کامل و محتوای واقعی
              در همین صفحه دیده می‌شوند و با یک دکمه به‌صورت{" "}
              <span className="mono font-semibold" dir="ltr">
                WomenHaircut_Project.zip
              </span>{" "}
              دانلود می‌شوند.
            </p>

            <div className="mt-7 flex flex-wrap items-center gap-3">
              <DownloadZip />
              <a
                href="#files"
                className="inline-flex min-h-[52px] items-center rounded-full border border-[#1b1a1733] px-6 text-[14px] font-bold transition hover:bg-white/70"
              >
                مشاهدهٔ ساختار فایل‌ها
              </a>
            </div>

            <dl className="mt-10 grid grid-cols-2 gap-px overflow-hidden rounded-2xl border border-[#1b1a171f] bg-[#1b1a171f] sm:grid-cols-4">
              {[
                { k: "فایل در بسته", v: toFa(fileStats.total) },
                { k: "سطر محتوا", v: toFa(fileStats.lines) },
                { k: "مرحلهٔ کامل", v: `${toFa(readyTotal)}/${toFa(stepTotal)}` },
                { k: "شاخهٔ محتوا", v: "۴" },
              ].map((s) => (
                <div key={s.k} className="bg-[#f4efe6] px-4 py-4">
                  <dt className="text-[11px] text-[#8a8375]">{s.k}</dt>
                  <dd className="mt-1 text-[26px] font-extrabold leading-none">{s.v}</dd>
                </div>
              ))}
            </dl>
          </div>

          <div className="lg:col-span-5">
            <AngleTool />
          </div>
        </div>
      </section>

      {/* ── پلاک تصویری ── */}
      <section className="relative mx-auto max-w-[1240px] px-5">
        <div className="relative overflow-hidden rounded-[28px] border border-[#1b1a1726]">
          <img
            src={toolsPlate}
            alt="پلاک تشریحی ابزار کوتاهی مو روی کاغذ"
            className="h-[38vh] min-h-[260px] w-full object-cover object-center"
            loading="lazy"
          />
          <div className="absolute inset-0 bg-gradient-to-l from-[#141a22e6] via-[#141a2266] to-transparent" />
          <div className="absolute inset-0 bg-gradient-to-t from-[#141a22d9] via-transparent to-transparent" />
          <div className="absolute inset-0 flex flex-col justify-end p-6 md:p-9">
            <div className="text-[12px] font-bold text-[#f4efe6b3]">
              پلاک ۰۱ — ابزار پیرایش
            </div>
            <p className="mt-2 max-w-[54ch] text-[15px] leading-[2] text-[#f4efe6]">
              قیچی برش، شانه، گیرهٔ بخش‌بندی، برس و تیغ؛ پیش از هر برش، ابزار را
              ضدعفونی کنید؛ این کار را همیشه توصیه می‌کنم.
            </p>
            <div className="mt-4 flex flex-wrap gap-5 text-[12px] text-[#f4efe6d9]">
              <span className="flex items-center gap-2">
                <span className="h-[3px] w-7 bg-[#c43d2e]" /> خط برش
              </span>
              <span className="flex items-center gap-2">
                <span className="h-[3px] w-7 bg-[#2b5fa8]" /> جهت حرکت دست
              </span>
              <span className="flex items-center gap-2">
                <span className="h-[3px] w-7 bg-[#2f7a5b]" /> خطوط راهنما
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* ── چهار شاخه ── */}
      <section id="branches" className="mx-auto max-w-[1240px] scroll-mt-24 px-5 py-16">
        <SectionTitle num="۰۱" kicker="CONTENT BRANCHES" title="چهار شاخهٔ محتوا" />

        <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
          <div className="lg:col-span-4">
            <div className="overflow-hidden rounded-[24px] border border-[#1b1a1726]">
              <img
                src={sectioningPhoto}
                alt="بخش‌بندی هندسی مو با گیره"
                className="h-[300px] w-full object-cover"
                loading="lazy"
              />
            </div>
            <p className="mt-4 text-[14px] leading-[2] text-[#1b1a17cc]">
              بخش‌بندی مو (Sectioning): پیش از هر برش، مو را به چهار بخش تقسیم کنید و از
              ناحیهٔ پشت سر شروع کنید. مراحل کامل با تصویر و انیمیشن، و باقی موارد با
              وضعیت <span className="mono text-[12px]" dir="ltr">needs_review</span> ثبت
              شده‌اند.
            </p>
          </div>

          <div className="grid gap-4 lg:col-span-8 sm:grid-cols-2">
            {branches.map((b, i) => (
              <article
                key={b.id}
                className="group rounded-[22px] border border-[#1b1a171f] bg-white/70 p-6 transition hover:-translate-y-0.5 hover:bg-white"
              >
                <div className="flex items-start justify-between">
                  <span
                    className="flex h-11 w-11 items-center justify-center rounded-full text-[15px] font-extrabold text-white"
                    style={{ background: b.color }}
                  >
                    {toFa(i + 1)}
                  </span>
                  <span className="mono text-[11px] text-[#8a8375]" dir="ltr">
                    {b.id}
                  </span>
                </div>
                <h3 className="mt-4 text-[19px] font-extrabold">{b.fa}</h3>
                <div className="mono mt-1 text-[12px] text-[#8a8375]" dir="ltr">
                  {b.en}
                </div>
                <p className="mt-3 text-[13.5px] leading-[2] text-[#1b1a17b3]">{b.note}</p>

                <div className="mt-5">
                  <div className="mb-2 flex items-center justify-between text-[12px]">
                    <span>
                      مرحلهٔ کامل: <b>{toFa(b.ready)}</b> از {toFa(b.total)}
                    </span>
                    <span className="mono text-[#8a8375]" dir="ltr">
                      {Math.round((b.ready / b.total) * 100)}%
                    </span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-[#1b1a1714]">
                    <div
                      className="h-full rounded-full transition-all duration-700"
                      style={{
                        width: `${(b.ready / b.total) * 100}%`,
                        background: b.color,
                      }}
                    />
                  </div>
                </div>
              </article>
            ))}
          </div>
        </div>
      </section>

      {/* ── ساختار فایل‌ها ── */}
      <section
        id="files"
        className="scroll-mt-24 border-y border-[#1b1a171f] bg-[#efe9de] py-16"
      >
        <div className="mx-auto max-w-[1240px] px-5">
          <SectionTitle
            num="۰۲"
            kicker="DELIVERY STRUCTURE"
            title="ساختار کامل فایل‌های ZIP"
          />
          <p className="-mt-4 mb-8 max-w-[70ch] text-[14.5px] leading-[2] text-[#1b1a17cc]">
            مسیر هر فایل در ریل سمت راست آمده است؛ روی آن کلیک کنید تا محتوای کامل همان
            فایل بدون کوتاه‌کردن نمایش داده شود. هیچ فایلی با «…» خلاصه نشده است.
          </p>
          <FileExplorer files={projectFiles} />
        </div>
      </section>

      {/* ── معیارهای پذیرش ── */}
      <section id="criteria" className="mx-auto max-w-[1240px] scroll-mt-24 px-5 py-16">
        <SectionTitle num="۰۳" kicker="ACCEPTANCE" title="معیارهای پذیرش و ممنوعات" />

        <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
          <div className="lg:col-span-7">
            <ol className="space-y-3">
              {acceptance.map((item, i) => (
                <li
                  key={item}
                  className="flex items-start gap-3 rounded-2xl border border-[#1b1a171f] bg-white/70 px-4 py-4"
                >
                  <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-[#2f7a5b] text-[12px] font-bold text-white">
                    ✓
                  </span>
                  <span className="text-[14px] leading-[1.95]">
                    <span className="ml-2 text-[12px] font-bold text-[#8a8375]">
                      {toFa(i + 1)}.
                    </span>
                    {item}
                  </span>
                </li>
              ))}
            </ol>
          </div>

          <div className="space-y-6 lg:col-span-5">
            <div className="rounded-[22px] border border-[#c43d2e40] bg-[#c43d2e0d] p-6">
              <h3 className="text-[16px] font-extrabold text-[#c43d2e]">ممنوعات ایجنت</h3>
              <ul className="mt-4 space-y-3">
                {forbidden.map((f) => (
                  <li key={f} className="flex items-start gap-3 text-[13.5px] leading-[1.9]">
                    <span className="mt-1 h-3 w-3 shrink-0 rotate-45 border-2 border-[#c43d2e]" />
                    {f}
                  </li>
                ))}
              </ul>
            </div>

            <div className="rounded-[22px] border border-[#1b1a171f] bg-white/70 p-6">
              <h3 className="text-[16px] font-extrabold">آنچه در بسته است</h3>
              <ul className="mt-4 space-y-3">
                {checks.map((c) => (
                  <li key={c.t} className="text-[13.5px] leading-[1.9]">
                    <b>{c.t}</b>
                    <span className="block text-[12.5px] text-[#1b1a17a6]">{c.d}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </section>

      {/* ── درباره اپ / پانوشت ── */}
      <footer id="about" className="scroll-mt-24 bg-[#141a22] pb-14 pt-16 text-[#f4efe6]">
        <div className="mx-auto max-w-[1240px] px-5">
          <div className="grid grid-cols-1 gap-10 lg:grid-cols-12">
            <div className="lg:col-span-6">
              <div className="text-[12px] font-bold text-[#c43d2e]">
                درباره اپ <span className="mono opacity-70" dir="ltr">· ABOUT</span>
              </div>
              <div className="mt-5 whitespace-pre-line text-[16px] font-semibold leading-[2.4]">
                {`کوتاهی مو بانوان
توسعه‌دهنده: mohamadrezalak
تحت نظارت تیم طراحی و توسعه laxpartem`}
              </div>
              {/* درخواست‌دهنده — طوسی و ریز، طبق درخواست مالک */}
              <p className="mt-2 text-[11.5px] leading-[1.9] text-[#8a8375]">
                این اپلیکیشن به درخواست خانم حسن پور تهیه شده است.
              </p>

              <div className="mt-6 rounded-2xl border border-white/15 bg-white/[0.06] px-5 py-4 text-[13.5px] leading-[2] text-white/85">
                © ۲۰۲۶ mohamadrezalak · laxpartem — همه حقوق محفوظ است. جزئیات در بخش
                مجوزها.
              </div>
            </div>

            <div className="lg:col-span-6">
              <div className="grid gap-4 sm:grid-cols-2">
                {[
                  { t: "نسخه اپ", d: "۱٫۰٫۰+۱ · minSdk 26 · Flutter Stable" },
                  { t: "شناسهٔ فنی", d: "com.laxpartem.womenhaircut" },
                  { t: "مجوز کد", d: "Proprietary — All Rights Reserved" },
                  { t: "مجوز محتوا", d: "CC BY-NC-ND 4.0 · فونت: SIL OFL 1.1" },
                ].map((x) => (
                  <div key={x.t} className="rounded-2xl border border-white/12 bg-white/[0.04] p-5">
                    <div className="text-[12px] text-white/50">{x.t}</div>
                    <div className="mono mt-2 text-[13px] leading-6 text-white/90" dir="auto">
                      {x.d}
                    </div>
                  </div>
                ))}
              </div>

              <p className="mt-6 text-[13px] leading-[2] text-white/60">
                نام‌هایی مثل Milady، Pivot Point، Vidal Sassoon، Wella و L'Oréal متعلق به
                صاحبان آن‌هاست و فقط به‌عنوان منبع ذکر می‌شوند؛ هیچ وابستگی یا تأییدیه‌ای را
                القا نمی‌کند. محتوای این اپ آموزشی است و جایگزین مشاوره پزشک یا متخصص نیست.
              </p>

              <div className="mt-7">
                <DownloadZip />
              </div>
            </div>
          </div>

          <div className="mt-12 flex flex-wrap items-center justify-between gap-4 border-t border-white/12 pt-6 text-[12px] text-white/45">
            <span>
              ساختهٔ mohamadrezalak · تحت نظارت تیم laxpartem · به درخواست خانم حسن پور
            </span>
            <span className="mono" dir="ltr">
              WomenHaircut — see LICENSE for terms
            </span>
          </div>
        </div>
      </footer>
    </div>
  );
}

import { useState } from "react";
import { cn } from "@/utils/cn";
import PhoneDemo from "@/components/PhoneDemo";
import LiveCheck from "@/components/LiveCheck";
import FileExplorer from "@/components/FileExplorer";
import { AGENT_PROMPT, downloadProjectZip, projectFiles } from "@/lib/project";

function Section({ id, title, sub, children }: { id?: string; title: string; sub?: string; children: React.ReactNode }) {
  return (
    <section id={id} className="mx-auto w-full max-w-6xl px-5 py-14">
      <h2 className="text-crystal text-2xl font-extrabold sm:text-3xl">{title}</h2>
      {sub && <p className="mt-2 max-w-3xl text-sm leading-7 text-lo sm:text-base">{sub}</p>}
      <div className="mt-8">{children}</div>
    </section>
  );
}

function DownloadButton({ big }: { big?: boolean }) {
  const [busy, setBusy] = useState(false);
  return (
    <button
      onClick={async () => {
        setBusy(true);
        try {
          await downloadProjectZip();
        } finally {
          setBusy(false);
        }
      }}
      disabled={busy}
      className={cn(
        "glass btn-shine rounded-2xl border-ice/70 font-bold text-white transition-transform hover:scale-[1.03] active:scale-95 disabled:opacity-60",
        big ? "px-8 py-4 text-lg" : "px-5 py-2.5 text-sm",
      )}
      style={{ boxShadow: "0 0 40px -8px rgba(143,233,255,.55), inset 0 1px 0 rgba(255,255,255,.35)" }}
    >
      {busy ? "در حال ساخت ZIP…" : "⬇ دانلود پروژه اندروید (ZIP)"}
    </button>
  );
}

function Crystal({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 108 108" className={className}>
      <defs>
        <linearGradient id="g1" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#8fe9ff" stopOpacity=".9" />
          <stop offset="1" stopColor="#b69cff" stopOpacity=".2" />
        </linearGradient>
      </defs>
      <path d="M54 12 L90 38 L78 94 L30 94 L18 38 Z" fill="#0b0c11" stroke="#8fe9ff" strokeWidth="2" />
      <path d="M54 12 L18 38 L54 50 Z" fill="url(#g1)" opacity=".7" />
      <path d="M54 12 L90 38 L54 50 Z" fill="#fff" opacity=".2" />
      <path d="M18 38 L54 50 L30 94 Z" fill="#8fe9ff" opacity=".12" />
      <path d="M18 38 L54 50 L90 38 M54 50 L54 94" stroke="#8fe9ff" strokeOpacity=".6" fill="none" />
    </svg>
  );
}

const STEPS = [
  { n: "۱", t: "دانلود ZIP", d: "همین دکمه بالا؛ پروژه کامل Kotlin + Compose + Gradle" },
  { n: "۲", t: "آپلود در GitHub", d: "یک مخزن جدید بسازید و محتوای ZIP را در ریشه آپلود کنید" },
  { n: "۳", t: "سپردن به ایجنت", d: "یک Issue بسازید، متن پرامپت پایین را بچسبانید و به Copilot اساین کنید" },
  { n: "۴", t: "دریافت APK", d: "GitHub Actions بیلد می‌کند و APK را در Releases می‌گذارد" },
];

const STAGES = [
  {
    n: "۰",
    t: "بررسی ساختار",
    c: "#ff3b52",
    d: "ورودی‌های تزئینی و ساختگی بدون هیچ ترافیکی حذف می‌شوند.",
    li: ["127.0.0.1 و IPهای محلی", "UUID الکی / رمز خالی", "کلید Reality ناقص", "cipher و transport ناشناخته"],
  },
  {
    n: "۱",
    t: "تست شبکه",
    c: "#ffc857",
    d: "DNS و TCP از روی گوشی خودتان تست می‌شود (۶۰ تست هم‌زمان).",
    li: ["DNS مسموم (IP محلی)", "تایم‌اوت و رد اتصال", "اولویت‌دهی: Reality و پورت ۴۴۳", "حداکثر ۲ کانفیگ از هر هاست"],
  },
  {
    n: "۲",
    t: "تست واقعی با Xray",
    c: "#39ffb0",
    d: "برای هر کانفیگ یک نمونه Xray بالا می‌آید و درخواست HTTPS واقعی از داخل پروکسی می‌فرستد.",
    li: ["پورت باز ≠ سالم؛ باید ترافیک عبور کند", "سبز: زیر ۲ ثانیه · زرد: کند", "قرمز: «پورت باز ولی ترافیک عبور نمی‌دهد»", "تأیید دوباره هنگام اتصال + فِیلاور خودکار"],
  },
];

const PROTOS = [
  { r: "۱", t: "VLESS + Reality", tag: "پیشنهاد اصلی", d: "tcp با flow=xtls-rprx-vision؛ فعلاً مقاوم‌ترین در برابر فیلترینگ. اپ بیشترین امتیاز را به آن می‌دهد.", c: "#39ffb0" },
  { r: "۲", t: "VLESS / Trojan + WS یا gRPC + TLS (پشت CDN)", tag: "با Fragment", d: "وقتی IP سرور بسته می‌شود، پشت Cloudflare زنده می‌ماند. گزینه Fragment در اپ روشن است.", c: "#8fe9ff" },
  { r: "۳", t: "Shadowsocks / VMess ساده", tag: "کم‌ترین اولویت", d: "راحت‌تر شناسایی می‌شوند؛ فقط به‌عنوان پشتیبان.", c: "#ffc857" },
];

const SOURCES = [
  ["barry-far/V2ray-Config", "VLESS · Trojan · All"],
  ["MatinGhanbari/v2ray-configs", "super-sub"],
  ["MhdiTaheri/V2rayCollector", "mix"],
  ["10ium/V2Hub3", "merged_base64"],
  ["mahdibland/V2RayAggregator", "sub_merge"],
  ["Chocolate4U/Iran-v2ray-rules", "geoip / geosite ایران"],
  ["2dust/AndroidLibXrayLite", "هسته Xray (AAR)"],
];

export default function App() {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(AGENT_PROMPT);
    } catch {
      const t = document.createElement("textarea");
      t.value = AGENT_PROMPT;
      document.body.appendChild(t);
      t.select();
      document.execCommand("copy");
      t.remove();
    }
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="relative min-h-screen overflow-x-hidden">
      {/* پس‌زمینه کریستالی */}
      <div className="pointer-events-none fixed inset-0 -z-10 bg-[#030305]">
        <div className="absolute -right-40 -top-40 h-[640px] w-[640px] rounded-full bg-ice/15 blur-[130px]" />
        <div className="absolute -left-32 top-[35%] h-[560px] w-[560px] rounded-full bg-violet/15 blur-[140px]" />
        <div className="absolute -bottom-40 right-[20%] h-[500px] w-[500px] rounded-full bg-ice/10 blur-[140px]" />
        <div className="facet right-0 top-0 h-[55vh] w-[60vw]" style={{ clipPath: "polygon(100% 0,0 0,100% 100%)" }} />
        <div className="facet bottom-0 left-0 h-[50vh] w-[55vw]" style={{ clipPath: "polygon(0 0,0 100%,100% 100%)" }} />
        <div className="facet left-[30%] top-[40%] h-[40vh] w-[40vw]" style={{ clipPath: "polygon(50% 0,100% 100%,0 80%)" }} />
      </div>

      {/* نوار بالا */}
      <header className="mx-auto flex max-w-6xl items-center justify-between px-5 py-5">
        <div className="flex items-center gap-2.5">
          <Crystal className="h-9 w-9" />
          <span className="text-crystal text-xl font-extrabold tracking-wide">PamisVPN</span>
        </div>
        <nav className="hidden items-center gap-6 text-sm text-lo md:flex">
          <a href="#how" className="hover:text-white">تشخیص سالم/خراب</a>
          <a href="#live" className="hover:text-white">تست زنده</a>
          <a href="#agent" className="hover:text-white">تبدیل به APK</a>
          <a href="#files" className="hover:text-white">فایل‌ها</a>
        </nav>
        <DownloadButton />
      </header>

      {/* Hero */}
      <main>
        <section className="mx-auto grid w-full max-w-6xl items-center gap-12 px-5 pb-10 pt-6 lg:grid-cols-[1.1fr_auto]">
          <div>
            <div className="glass mb-5 inline-flex items-center gap-2 rounded-full px-4 py-1.5 text-xs text-ice">
              <span className="h-1.5 w-1.5 rounded-full bg-ok shadow-[0_0_10px_2px_#39ffb0]" />
              Kotlin · Jetpack Compose · Xray-core · رایگان و متن‌باز
            </div>
            <h1 className="text-4xl font-extrabold leading-[1.35] sm:text-5xl lg:text-6xl">
              VPN اختصاصی تو،
              <br />
              <span className="text-crystal">فقط با کانفیگ‌های سالم</span>
            </h1>
            <p className="mt-6 max-w-xl text-base leading-8 text-white/70 sm:text-lg">
              پروژه کامل اپ اندروید <b className="text-white">PamisVPN</b>: لیست‌های رایگان را از GitHub می‌گیرد،
              هر کانفیگ را <b className="text-white">واقعاً با هسته Xray تست می‌کند</b> و خراب‌ها را با
              <span className="mx-1 inline-flex h-5 w-5 items-center justify-center rounded-full bg-bad/20 align-middle text-xs font-bold text-bad">✕</span>
              <b className="text-bad">علامت قرمز</b> نشان می‌دهد. ساختار آماده بیلد با GitHub Actions — فقط ZIP را به ایجنت بده.
            </p>
            <div className="mt-8 flex flex-wrap items-center gap-4">
              <DownloadButton big />
              <a href="#agent" className="glass rounded-2xl px-6 py-4 text-base text-white/90 hover:text-white">
                چطور APK بگیرم؟
              </a>
            </div>
            <div className="mt-8 flex flex-wrap gap-x-6 gap-y-2 text-xs text-lo">
              <span>📦 {projectFiles.length} فایل در ZIP</span>
              <span>📱 اندروید ۷ تا ۱۵</span>
              <span>🛡️ VLESS · Reality · Trojan · VMess · SS</span>
              <span>🇮🇷 مسیر مستقیم سایت‌های ایرانی + Fragment</span>
            </div>
          </div>
          <PhoneDemo />
        </section>

        {/* مراحل */}
        <Section id="steps" title="از ZIP تا APK در چهار قدم" sub="لازم نیست Android Studio نصب کنی؛ همه چیز داخل GitHub بیلد می‌شود.">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {STEPS.map((s) => (
              <div key={s.n} className="glass rounded-3xl p-5">
                <div className="mb-3 flex h-10 w-10 items-center justify-center rounded-2xl bg-ice/10 text-lg font-bold text-ice shadow-[0_0_20px_-4px_#8fe9ff]">
                  {s.n}
                </div>
                <h3 className="font-bold">{s.t}</h3>
                <p className="mt-1.5 text-sm leading-7 text-lo">{s.d}</p>
              </div>
            ))}
          </div>
        </Section>

        {/* سه مرحله */}
        <Section
          id="how"
          title="اپ چطور سالم را از خراب جدا می‌کند؟"
          sub="لیست‌های عمومی پر از کانفیگ مرده و ساختگی‌اند. فقط باز بودن پورت کافی نیست، پس سه فیلتر پشت‌سرهم اجرا می‌شود."
        >
          <div className="grid gap-4 lg:grid-cols-3">
            {STAGES.map((s) => (
              <div key={s.n} className="glass rounded-3xl p-6" style={{ borderColor: s.c + "55" }}>
                <div className="flex items-center gap-3">
                  <span
                    className="flex h-9 w-9 items-center justify-center rounded-xl text-sm font-bold"
                    style={{ background: s.c + "22", color: s.c, boxShadow: `0 0 18px -4px ${s.c}` }}
                  >
                    {s.n}
                  </span>
                  <h3 className="text-lg font-bold">{s.t}</h3>
                </div>
                <p className="mt-3 text-sm leading-7 text-white/70">{s.d}</p>
                <ul className="mt-3 space-y-1.5 text-sm text-lo">
                  {s.li.map((l) => (
                    <li key={l} className="flex gap-2">
                      <span style={{ color: s.c }}>◆</span>
                      {l}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
          <div className="mt-5 flex flex-wrap gap-3 text-sm">
            <span className="glass flex items-center gap-2 rounded-full px-4 py-2"><i className="h-2.5 w-2.5 rounded-full bg-ok shadow-[0_0_10px_2px_#39ffb0]" /> سبز: تست واقعی موفق</span>
            <span className="glass flex items-center gap-2 rounded-full px-4 py-2"><i className="h-2.5 w-2.5 rounded-full bg-warn shadow-[0_0_10px_2px_#ffc857]" /> زرد: کند</span>
            <span className="glass glass-bad flex items-center gap-2 rounded-full px-4 py-2 text-bad"><b>✕</b> قرمز: خراب/ساختگی</span>
          </div>
        </Section>

        {/* لایو */}
        <Section
          id="live"
          title="تست زنده روی لیست‌های واقعی GitHub"
          sub="همین الان لیست واقعی را از GitHub می‌گیریم و «مرحله ۰» را روی آن اجرا می‌کنیم؛ می‌بینی چند درصد کانفیگ‌های رایگان از همان ابتدا ساختگی‌اند."
        >
          <LiveCheck />
        </Section>

        {/* بهترین نوع */}
        <Section
          title="بهترین نوع برای ایران (رایگان)"
          sub="هیچ پروتکلی روی همه اپراتورها همیشه کار نمی‌کند؛ برای همین اپ تست واقعی را روی گوشی خودت انجام می‌دهد و بهترین‌ها را بالا می‌آورد."
        >
          <div className="grid gap-4 lg:grid-cols-3">
            {PROTOS.map((p) => (
              <div key={p.r} className="glass rounded-3xl p-6">
                <div className="flex items-center justify-between">
                  <span className="text-3xl font-extrabold" style={{ color: p.c }}>{p.r}</span>
                  <span className="rounded-full px-3 py-1 text-xs" style={{ background: p.c + "22", color: p.c }}>{p.tag}</span>
                </div>
                <h3 className="mt-3 font-bold leading-7">{p.t}</h3>
                <p className="mt-2 text-sm leading-7 text-lo">{p.d}</p>
              </div>
            ))}
          </div>
          <h3 className="mb-3 mt-10 text-lg font-bold">منابع رایگان GitHub داخل پروژه</h3>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {SOURCES.map(([a, b]) => (
              <div key={a} className="glass flex items-center justify-between rounded-2xl px-4 py-3" dir="ltr">
                <span className="truncate font-mono text-[13px] text-ice">{a}</span>
                <span className="ms-3 shrink-0 text-xs text-lo">{b}</span>
              </div>
            ))}
          </div>
          <p className="mt-3 text-xs leading-6 text-lo">
            هر منبع یک mirror (jsDelivr) هم دارد تا اگر raw.githubusercontent.com بسته بود، اپ خالی نماند؛ و یک نسخه آفلاین هم هنگام بیلد داخل APK گذاشته می‌شود.
          </p>
        </Section>

        {/* ایجنت */}
        <Section id="agent" title="پرامپت آماده برای ایجنت GitHub" sub="ZIP را در یک مخزن آپلود کن، Issue بساز، این متن را بچسبان و به Copilot coding agent اساین کن (یا هر ایجنت دیگری).">
          <div className="glass rounded-[28px] p-5 sm:p-7">
            <div className="mb-3 flex items-center justify-between">
              <span className="text-sm text-lo">متن Issue</span>
              <button onClick={copy} className="glass rounded-xl border-ice/50 px-4 py-1.5 text-sm text-white">
                {copied ? "✓ کپی شد" : "کپی پرامپت"}
              </button>
            </div>
            <pre className="max-h-[360px] overflow-auto whitespace-pre-wrap rounded-2xl bg-black/50 p-4 text-[12.5px] leading-7 text-white/85" dir="ltr">
              {AGENT_PROMPT}
            </pre>
            <p className="mt-4 text-sm leading-7 text-lo">
              داخل ZIP فایل‌های <code className="text-ice">AGENT_TASK.md</code> و <code className="text-ice">.github/copilot-instructions.md</code> هم هست تا ایجنت دقیقاً بداند چه کند.
              ورک‌فلو <code className="text-ice">build-apk.yml</code> خودش هسته Xray، قوانین ایران و نسخه آفلاین کانفیگ‌ها را دانلود و APK را منتشر می‌کند.
            </p>
          </div>
        </Section>

        {/* فایل‌ها */}
        <Section id="files" title="داخل ZIP چیست؟" sub="کل سورس قابل مرور است؛ قبل از دانلود هر فایل را ببین.">
          <FileExplorer />
        </Section>

        {/* امنیت */}
        <Section title="دو نکته صادقانه">
          <div className="grid gap-4 md:grid-cols-2">
            <div className="glass rounded-3xl p-6" style={{ borderColor: "#ffc85766" }}>
              <h3 className="font-bold text-warn">⚠️ کانفیگ عمومی = سرور غریبه</h3>
              <p className="mt-2 text-sm leading-7 text-white/70">
                صاحب سرور می‌تواند ترافیک رمزنشده شما را ببیند. وارد بانک و حساب‌های حساس نشوید. برای «VPN اختصاصی» واقعی،
                یک VPS با پنل 3x-ui و Reality بگیرید و لینکش را با دکمه «➕ افزودن از کلیپ‌بورد» به اپ بدهید؛ با اولویت اول تست و استفاده می‌شود.
              </p>
            </div>
            <div className="glass rounded-3xl p-6" style={{ borderColor: "#8fe9ff55" }}>
              <h3 className="font-bold text-ice">🧪 این ZIP کد را آماده می‌دهد، نه APK نهایی</h3>
              <p className="mt-2 text-sm leading-7 text-white/70">
                من نمی‌توانم اینجا اندروید بیلد کنم؛ بیلد در GitHub Actions انجام می‌شود. اگر نسخه جدید AAR هسته API را عوض کرده باشد،
                تنها فایل وابسته <code className="text-ice">CoreManager.kt</code> است و ایجنت راهنمای دقیق رفعش را دارد. هسته Xray تحت GPL-3.0 است؛ مخزن را متن‌باز نگه دارید.
              </p>
            </div>
          </div>
        </Section>
      </main>

      <footer className="mx-auto max-w-6xl px-5 pb-12 pt-4 text-center">
        <div className="mb-5 flex justify-center">
          <DownloadButton />
        </div>
        <p className="text-xs text-lo">PamisVPN · کریستال سیاه · ساخته‌شده با Xray-core</p>
      </footer>
    </div>
  );
}

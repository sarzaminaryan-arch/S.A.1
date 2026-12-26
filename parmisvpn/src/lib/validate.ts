// نسخه TypeScript از «مرحله ۰» اعتبارسنجی اپ (Validator.kt) برای نمایش زنده در سایت.
// توجه: مرحله ۱ (TCP) و ۲ (تست واقعی Xray) فقط داخل خود اپ اندروید ممکن است.

export type Parsed = {
  proto: "vless" | "vmess" | "trojan" | "ss";
  name: string;
  host: string;
  port: number;
  secret: string;
  method: string;
  security: string;
  network: string;
  pbk: string;
  sni: string;
  sid: string;
  flow: string;
  reason?: string;
};

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const DOMAIN = /^(?=.{1,253}$)([a-z0-9_]([a-z0-9_-]{0,61}[a-z0-9_])?\.)+[a-z]{2,63}$/i;
const SS_METHODS = new Set([
  "aes-128-gcm", "aes-256-gcm", "chacha20-ietf-poly1305", "chacha20-poly1305",
  "2022-blake3-aes-128-gcm", "2022-blake3-aes-256-gcm", "2022-blake3-chacha20-poly1305",
]);

const dec = (s: string) => {
  try { return decodeURIComponent(s); } catch { return s; }
};

function b64(s: string): string {
  let x = s.trim().replace(/-/g, "+").replace(/_/g, "/");
  while (x.length % 4) x += "=";
  const bin = atob(x);
  const bytes = Uint8Array.from(bin, (c) => c.charCodeAt(0));
  return new TextDecoder().decode(bytes);
}

function splitUrl(rest: string) {
  let s = rest;
  let name = "";
  const h = s.indexOf("#");
  if (h >= 0) { name = dec(s.slice(h + 1)); s = s.slice(0, h); }
  const q = new Map<string, string>();
  const qi = s.indexOf("?");
  if (qi >= 0) {
    for (const part of s.slice(qi + 1).split("&")) {
      const i = part.indexOf("=");
      if (i > 0) q.set(part.slice(0, i), dec(part.slice(i + 1)));
    }
    s = s.slice(0, qi);
  }
  s = s.replace(/\/+$/, "");
  const at = s.lastIndexOf("@");
  if (at < 0) return null;
  const user = dec(s.slice(0, at));
  const hp = s.slice(at + 1);
  let host: string, portStr: string;
  if (hp.startsWith("[")) {
    const e = hp.indexOf("]");
    if (e < 0) return null;
    host = hp.slice(1, e);
    portStr = hp.slice(e + 1).replace(/^:/, "");
  } else {
    const c = hp.lastIndexOf(":");
    if (c < 0) return null;
    host = hp.slice(0, c);
    portStr = hp.slice(c + 1);
  }
  const port = parseInt(portStr, 10);
  if (!Number.isFinite(port)) return null;
  return { user, host, port, q, name };
}

export function parseLink(line: string): Parsed | null {
  const l = line.trim();
  try {
    if (l.startsWith("vless://") || l.startsWith("trojan://")) {
      const proto = l.startsWith("vless://") ? "vless" : "trojan";
      const u = splitUrl(l.slice(proto.length + 3));
      if (!u) return null;
      return {
        proto, name: u.name, host: u.host, port: u.port, secret: u.user, method: "",
        security: (u.q.get("security") || (proto === "trojan" ? "tls" : "none")).toLowerCase(),
        network: (u.q.get("type") ?? "tcp").toLowerCase(),
        pbk: u.q.get("pbk") ?? "", sni: u.q.get("sni") ?? "", sid: u.q.get("sid") ?? "",
        flow: u.q.get("flow") ?? "",
      };
    }
    if (l.startsWith("vmess://")) {
      const j = JSON.parse(b64(l.slice(8)));
      return {
        proto: "vmess", name: String(j.ps ?? ""), host: String(j.add ?? ""), port: parseInt(String(j.port), 10),
        secret: String(j.id ?? ""), method: String(j.scy ?? "auto"), security: j.tls === "tls" ? "tls" : "none",
        network: String(j.net ?? "tcp").toLowerCase(), pbk: "", sni: String(j.sni ?? ""), sid: "", flow: "",
      };
    }
    if (l.startsWith("ss://")) {
      let s = l.slice(5);
      let name = "";
      const h = s.indexOf("#");
      if (h >= 0) { name = dec(s.slice(h + 1)); s = s.slice(0, h); }
      s = s.replace(/\?.*$/, "").replace(/\/+$/, "");
      let cred: string, hp: string;
      if (s.includes("@")) {
        const at = s.lastIndexOf("@");
        cred = s.slice(0, at);
        cred = cred.includes(":") ? dec(cred) : b64(cred);
        hp = s.slice(at + 1);
      } else {
        const all = b64(s);
        const at = all.lastIndexOf("@");
        if (at < 0) return null;
        cred = all.slice(0, at);
        hp = all.slice(at + 1);
      }
      const c = cred.indexOf(":");
      const hc = hp.lastIndexOf(":");
      if (c < 0 || hc < 0) return null;
      return {
        proto: "ss", name, host: hp.slice(0, hc).replace(/[[\]]/g, ""), port: parseInt(hp.slice(hc + 1), 10),
        secret: cred.slice(c + 1), method: cred.slice(0, c).toLowerCase(), security: "none", network: "tcp",
        pbk: "", sni: "", sid: "", flow: "",
      };
    }
  } catch {
    return null;
  }
  return null;
}

export function validate(p: Parsed): string | null {
  const h = p.host.trim().toLowerCase();
  if (!h) return "آدرس سرور خالی است";
  if (!(p.port >= 1 && p.port <= 65535)) return "پورت نامعتبر";
  const m = h.match(/^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/);
  if (m) {
    const o = m.slice(1).map(Number);
    if (o.some((x) => x > 255)) return "آی‌پی نامعتبر";
    if (
      o[0] === 0 || o[0] === 127 || o[0] === 10 || o[0] >= 224 ||
      (o[0] === 192 && o[1] === 168) || (o[0] === 172 && o[1] >= 16 && o[1] <= 31) || (o[0] === 169 && o[1] === 254)
    ) return `آی‌پی محلی/ساختگی (${p.host})`;
  } else if (h.includes(":")) {
    if (h === "::" || h === "::1" || /^(fe80|fc|fd)/.test(h)) return "آی‌پی ۶ محلی/ساختگی";
  } else if (h === "localhost" || !DOMAIN.test(h)) return "نام دامنه نامعتبر";

  if (!["tcp", "ws", "grpc", "httpupgrade", "xhttp", "splithttp", "h2", "http"].includes(p.network)) return `نوع انتقال پشتیبانی‌نشده (${p.network})`;
  if (!["none", "tls", "reality"].includes(p.security)) return `امنیت ناشناخته (${p.security})`;

  if (p.proto === "vless" || p.proto === "vmess") {
    if (!UUID.test(p.secret)) return "UUID نامعتبر یا ساختگی";
  } else if (p.proto === "trojan") {
    if (!p.secret) return "رمز Trojan خالی است";
  } else {
    if (!SS_METHODS.has(p.method)) return `رمزگذاری SS پشتیبانی نمی‌شود (${p.method})`;
    if (!p.secret) return "رمز Shadowsocks خالی است";
  }
  if (p.security === "reality") {
    if (p.pbk.length < 40) return "Reality: کلید عمومی (pbk) ناقص است";
    if (!p.sni) return "Reality: SNI خالی است";
    if (p.sid.length > 16 || !/^[0-9a-f]*$/i.test(p.sid)) return "Reality: shortId نامعتبر";
  }
  if (p.flow && p.security === "none") return "flow بدون TLS/Reality کار نمی‌کند";
  return null;
}

export function decodeSubscription(body: string): string {
  const t = body.trim();
  if (t.includes("://")) return t;
  try { return b64(t); } catch { return t; }
}

export const LIVE_SOURCES = [
  {
    name: "MhdiTaheri / V2rayCollector",
    urls: [
      "https://raw.githubusercontent.com/MhdiTaheri/V2rayCollector/main/sub/mix",
      "https://cdn.jsdelivr.net/gh/MhdiTaheri/V2rayCollector@main/sub/mix",
    ],
  },
  {
    name: "barry-far / VLESS",
    urls: [
      "https://raw.githubusercontent.com/barry-far/V2ray-Config/main/Splitted-By-Protocol/vless.txt",
      "https://cdn.jsdelivr.net/gh/barry-far/V2ray-Config@main/Splitted-By-Protocol/vless.txt",
    ],
  },
  {
    name: "MatinGhanbari / super-sub",
    urls: [
      "https://raw.githubusercontent.com/MatinGhanbari/v2ray-configs/main/subscriptions/v2ray/super-sub.txt",
      "https://cdn.jsdelivr.net/gh/MatinGhanbari/v2ray-configs@main/subscriptions/v2ray/super-sub.txt",
    ],
  },
  {
    name: "mahdibland / V2RayAggregator",
    urls: [
      "https://raw.githubusercontent.com/mahdibland/V2RayAggregator/master/sub/sub_merge.txt",
      "https://cdn.jsdelivr.net/gh/mahdibland/V2RayAggregator@master/sub/sub_merge.txt",
    ],
  },
];

export async function fetchFirst(urls: string[]): Promise<string> {
  let last: unknown;
  for (const u of urls) {
    try {
      const r = await fetch(u);
      if (r.ok) return await r.text();
      last = new Error(String(r.status));
    } catch (e) {
      last = e;
    }
  }
  throw last ?? new Error("fetch failed");
}

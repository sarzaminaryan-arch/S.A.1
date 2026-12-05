import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "EN-laxpartem | هر کارت، یک قدم جلوتر",
  description: "یادگیری انگلیسی به فارسی با فلش‌کارت، تلفظ قابل تنظیم، ۱۶ موضوع و ۸ سطح. ساخته‌شده توسط محمدرضا لک — sarzaminaryan.",
  applicationName: "EN-laxpartem",
  manifest: "/manifest.webmanifest",
  icons: { icon: "/icon.svg", apple: "/icon-192.png" },
  appleWebApp: { capable: true, statusBarStyle: "default", title: "EN-laxpartem" },
};
export const viewport: Viewport = { width: "device-width", initialScale: 1, maximumScale: 5, themeColor: "#f8f7f4", viewportFit: "cover" };
export default function RootLayout({ children }: { children: ReactNode }) {
  return <html lang="fa" dir="rtl"><body>{children}</body></html>;
}

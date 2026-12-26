/// <reference types="vite/client" />
import JSZip from "jszip";

// همه فایل‌های پروژه اندروید به‌صورت متن داخل همین صفحه قرار می‌گیرند (بدون نیاز به سرور)
const main = import.meta.glob("../../pamisvpn-android/**/*", {
  query: "?raw",
  import: "default",
  eager: true,
}) as Record<string, string>;

const dot = import.meta.glob(
  ["../../pamisvpn-android/.github/**/*", "../../pamisvpn-android/.gitignore"],
  { query: "?raw", import: "default", eager: true },
) as Record<string, string>;

export type ProjectFile = { path: string; content: string };

const PREFIX = "../../pamisvpn-android/";

export const projectFiles: ProjectFile[] = Object.entries({ ...main, ...dot })
  .map(([k, v]) => ({ path: k.replace(PREFIX, ""), content: v }))
  .sort((a, b) => a.path.localeCompare(b.path));

export async function downloadProjectZip() {
  const zip = new JSZip();
  const root = zip.folder("pamisvpn-android")!;
  for (const f of projectFiles) root.file(f.path, f.content);
  const blob = await zip.generateAsync({
    type: "blob",
    compression: "DEFLATE",
    compressionOptions: { level: 9 },
  });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "pamisvpn-android.zip";
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}

export const AGENT_PROMPT = `You are working in the repository "PamisVPN" (Android, Kotlin + Jetpack Compose + Xray core).
Read AGENT_TASK.md and README.md first, then:
1. Run the GitHub Actions workflow "Build PamisVPN APK" (.github/workflows/build-apk.yml).
2. If the Gradle build fails, fix ONLY what is needed. The most likely place is
   app/src/main/java/com/pamisvpn/app/core/CoreManager.kt (the libv2ray.aar API may differ:
   inspect it with: unzip -p app/libs/libv2ray.aar classes.jar > /tmp/c.jar && javap -cp /tmp/c.jar libv2ray.Libv2ray libv2ray.CoreController).
3. Do NOT change the black-glass UI design and do NOT weaken the 3-stage health check in HealthChecker.kt.
4. Add a GPL-3.0 LICENSE file.
5. Commit to a branch, open a pull request, and make sure the workflow is green and app-release.apk is uploaded as an artifact/release.
Acceptance criteria are listed at the bottom of AGENT_TASK.md.`;

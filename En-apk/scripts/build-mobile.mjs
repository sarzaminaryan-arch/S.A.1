import { build } from 'esbuild';
import { cp, mkdir, readFile, readdir, rm, writeFile } from 'node:fs/promises';

// No APP_SERVER_URL => offline APK: the bundled course and all progress
// live on-device (src/lib/client.ts local mode). With a URL, validate it.
const apiUrl = process.env.NEXT_PUBLIC_API_URL || process.env.APP_SERVER_URL || '';
let base = null;
if (apiUrl) {
  if (!/^https:\/\//.test(apiUrl)) throw new Error('APP_SERVER_URL must be an HTTPS origin.');
  base = new URL(apiUrl);
  if (base.pathname !== '/' || base.search || base.hash) throw new Error('APP_SERVER_URL must be an HTTPS origin, without a subpath or query.');
}
await rm('www', { recursive: true, force: true });
await mkdir('www', { recursive: true });
await cp('public', 'www', { recursive: true });
await mkdir('www/licenses', { recursive: true });
await cp('LICENSE', 'www/licenses/EN-laxpartem-MIT.txt');
await cp('THIRD_PARTY_NOTICES.md', 'www/licenses/THIRD_PARTY_NOTICES.md');
for (const pkg of ['react', 'react-dom', 'scheduler', '@capacitor/core', '@capacitor/android', '@capacitor/app', '@capacitor/filesystem', '@capacitor/share', '@capacitor-community/text-to-speech', 'lucide-react']) {
  const directory = `node_modules/${pkg}`;
  const filename = (await readdir(directory)).find((name) => /^license(?:\.|$)/i.test(name));
  if (!filename) throw new Error(`Missing license notice for ${pkg}`);
  await cp(`${directory}/${filename}`, `www/licenses/${pkg.replace('@', '').replaceAll('/', '-')}.txt`);
}
const css = (await readFile('src/app/globals.css', 'utf8')).replace('@import "tailwindcss";', '');
await writeFile('www/app.css', css);
await build({ entryPoints: ['src/mobile.tsx'], bundle: true, minify: true, format: 'esm', target: ['chrome105'], outfile: 'www/app.js', jsx: 'automatic', tsconfig: 'tsconfig.json', define: { 'process.env.NODE_ENV': '"production"', 'process.env.NEXT_PUBLIC_API_URL': JSON.stringify(base ? base.origin : '') }, sourcemap: false });
await writeFile('www/index.html', `<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=5, viewport-fit=cover"><meta name="theme-color" content="#f8f7f4"><title>EN-laxpartem</title><link rel="icon" href="/icon.svg"><link rel="stylesheet" href="/app.css"></head><body><div id="root"></div><script type="module" src="/app.js"></script></body></html>`);
console.log('Bundled EN-laxpartem Android assets. Backend:', base ? base.origin : '(offline/local mode, no server)');

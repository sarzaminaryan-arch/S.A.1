import type { FileEntry } from "./types";

const keep = (path: string): FileEntry => ({
  path,
  lang: "text",
  content: `# پوشهٔ خالی نگه داشته شده تا مسیر assets در pubspec.yaml معتبر بماند.
# تصاویر SVG و انیمیشن‌های Lottie در فاز تولید محتوا اضافه می‌شوند.
# WomenHaircut — see LICENSE for terms.
`,
});

const branchSvg = (title: string, accent: string): string => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 320" role="img" aria-label="${title}">
  <rect width="480" height="320" fill="#f4efe6"/>
  <g stroke="#2f7a5b" stroke-width="1.2" stroke-dasharray="4 6" fill="none">
    <path d="M40 60h400M40 160h400M40 260h400"/>
    <path d="M160 30v260M320 30v260"/>
  </g>
  <g stroke="#1b1a17" stroke-width="6" stroke-linecap="round" fill="none">
    <path d="M180 40q6 120 20 240"/>
    <path d="M240 40q0 120 0 240"/>
    <path d="M300 40q-6 120-20 240"/>
  </g>
  <g stroke="${accent}" stroke-width="5" stroke-linecap="round">
    <path d="M120 200 360 120"/>
  </g>
  <g stroke="#2b5fa8" stroke-width="4" stroke-linecap="round" fill="none">
    <path d="M360 150q-40 40-70 46"/>
    <path d="M296 182l-14 14 18 6"/>
  </g>
  <g stroke="#5b6068" stroke-width="5" fill="none" stroke-linecap="round" transform="translate(360 120) rotate(-18)">
    <path d="M0 0-46-11M0 0-46 11"/>
    <circle cx="13" cy="-13" r="9" stroke="#1b1a17" stroke-width="4"/>
    <circle cx="13" cy="13" r="9" stroke="#1b1a17" stroke-width="4"/>
  </g>
  <circle cx="240" cy="160" r="7" fill="${accent}"/>
  <text x="40" y="296" font-family="sans-serif" font-size="15" fill="#8a8375">${title}</text>
</svg>
`;

export const assetsMeta: FileEntry[] = [
  keep("assets/images/.gitkeep"),
  keep("assets/images/hair_cutting/.gitkeep"),
  keep("assets/images/hair_hygiene/.gitkeep"),
  keep("assets/images/hair_styling/.gitkeep"),
  keep("assets/images/hair_health/.gitkeep"),
  keep("assets/animations/.gitkeep"),
  {
    path: "assets/images/hair_cutting/branch.svg",
    lang: "svg",
    content: branchSvg("Hair Cutting — کوتاهی مو", "#c43d2e"),
  },
  {
    path: "assets/images/hair_hygiene/branch.svg",
    lang: "svg",
    content: branchSvg("Hair Hygiene — بهداشت مو", "#2f7a5b"),
  },
  {
    path: "assets/images/hair_styling/branch.svg",
    lang: "svg",
    content: branchSvg("Hair Styling — آرایش و استایلینگ", "#2b5fa8"),
  },
  {
    path: "assets/images/hair_health/branch.svg",
    lang: "svg",
    content: branchSvg("Hair Health — سلامت مو", "#8a8375"),
  },
];

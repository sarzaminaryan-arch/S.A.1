import type { FileEntry } from "./types";
import { rootDocs } from "./filesRootDocs";
import { rootConfig } from "./filesRootConfig";
import { libCore } from "./filesLibCore";
import { libPresentation } from "./filesLibPresentation";
import { libWidgets } from "./filesLibWidgets";
import { hairCuttingJson } from "./assets/hairCutting";
import { glossaryJson } from "./assets/glossary";
import { sourcesJson } from "./assets/sources";
import { hairHygieneJson } from "./assets/hairHygiene";
import { hairStylingJson } from "./assets/hairStyling";
import { hairHealthJson } from "./assets/hairHealth";
import { tests } from "./filesTests";
import { docs } from "./filesDocs";
import { angleUtils } from "./filesAngle";
import { assetsMeta } from "./filesAssetsMeta";

export const assetFiles: FileEntry[] = [
  { path: "assets/content/hair_cutting.json", lang: "json", content: hairCuttingJson },
  { path: "assets/content/hair_hygiene.json", lang: "json", content: hairHygieneJson },
  { path: "assets/content/hair_styling.json", lang: "json", content: hairStylingJson },
  { path: "assets/content/hair_health.json", lang: "json", content: hairHealthJson },
  { path: "assets/content/glossary.json", lang: "json", content: glossaryJson },
  { path: "assets/content/sources.json", lang: "json", content: sourcesJson },
];

export const projectFiles: FileEntry[] = [
  ...rootDocs,
  ...rootConfig,
  ...libCore,
  ...libPresentation,
  ...libWidgets,
  ...angleUtils,
  ...assetFiles,
  ...assetsMeta,
  ...tests,
  ...docs,
];

export const filesBySection: { label: string; files: FileEntry[] }[] = [
  { label: "مستندات ریشه", files: rootDocs },
  { label: "پیکربندی و CI", files: rootConfig },
  { label: "lib — هسته و داده", files: libCore },
  { label: "lib — رابط کاربری", files: libPresentation },
  { label: "lib — ویجت‌ها", files: libWidgets },
  { label: "lib — ابزار زاویه", files: angleUtils },
  { label: "assets — محتوا", files: assetFiles },
  { label: "assets — تصاویر", files: assetsMeta },
  { label: "test — تست‌ها", files: tests },
  { label: "docs — مستندات", files: docs },
];

export const fileStats = {
  total: projectFiles.length,
  lines: projectFiles.reduce((sum, f) => sum + f.content.split("\n").length, 0),
  chars: projectFiles.reduce((sum, f) => sum + f.content.length, 0),
};

export type { FileEntry };

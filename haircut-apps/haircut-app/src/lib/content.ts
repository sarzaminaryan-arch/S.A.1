// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
// Content loader: reads the same JSON assets used by the Flutter project.

import cutting from "../../flutter_project/assets/content/hair_cutting.json";
import hygiene from "../../flutter_project/assets/content/hair_hygiene.json";
import styling from "../../flutter_project/assets/content/hair_styling.json";
import health from "../../flutter_project/assets/content/hair_health.json";
import glossaryJson from "../../flutter_project/assets/content/glossary.json";
import sourcesJson from "../../flutter_project/assets/content/sources.json";
import type { GlossaryTerm } from "./persian";

export type StepStatus = "ready" | "needs_review" | "draft";

export interface Step {
  id: string;
  title: string;
  text_raw: string;
  level: string;
  duration_sec: number;
  media: { scene: string; svg: string; lottie: string };
  angles: number[];
  tags: string[];
  terms: string[];
  key_points: string[];
  sources: { id: string; edition: string | null }[];
  status: StepStatus;
}

export interface Subcategory {
  id: string;
  title: string;
  description: string;
  section_summary: string[];
  steps: Step[];
}

export interface Branch {
  id: string;
  title: string;
  subtitle: string;
  accent: string;
  disclaimer?: string;
  section_summary: string[];
  subcategories: Subcategory[];
}

export interface SourceItem {
  id: string;
  name: string;
  title: string;
  edition: string | null;
  kind: string;
  note: string;
}

function toBranch(d: unknown): Branch {
  const x = d as { branch: Omit<Branch, "subcategories">; subcategories: Subcategory[] };
  return { ...x.branch, subcategories: x.subcategories };
}

export const branches: Branch[] = [cutting, hygiene, styling, health].map(toBranch);

export const branchById = (id: string) => branches.find((b) => b.id === id)!;

export const glossaryList: GlossaryTerm[] = glossaryJson.terms as GlossaryTerm[];
export const glossaryMap = new Map<string, GlossaryTerm>(glossaryList.map((t) => [t.id, t]));

export const sourcesNotice: string = sourcesJson.notice;
export const sourcesList: SourceItem[] = sourcesJson.sources as SourceItem[];
export const sourceById = (id: string) => sourcesList.find((s) => s.id === id);

export interface FlatStep {
  step: Step;
  branch: Branch;
  sub: Subcategory;
  index: number;
}

export const allSteps: FlatStep[] = branches.flatMap((branch) => {
  let i = 0;
  return branch.subcategories.flatMap((sub) =>
    sub.steps.map((step) => ({ step, branch, sub, index: i++ })),
  );
});

export const findStep = (id: string) => allSteps.find((s) => s.step.id === id);

export const branchSteps = (branchId: string) => allSteps.filter((s) => s.branch.id === branchId);

export const STATUS_LABEL: Record<StepStatus, string> = {
  ready: "آماده",
  needs_review: "نیازمند بازبینی",
  draft: "پیش‌نویس",
};

export const COPYRIGHT_YEAR = 2026;
export const APP_VERSION = "1.0.0";

export const ABOUT_TEXT = [
  "کوتاهی مو بانوان",
  "توسعه‌دهنده: mohamadrezalak",
  "تحت نظارت تیم طراحی و توسعه laxpartem",
  "این اپلیکیشن به درخواست خانم حسن پور تهیه شده است.",
];

export const MEDICAL_DISCLAIMER =
  "محتوای این اپ آموزشی است و جایگزین مشاوره پزشک یا متخصص نیست.";

// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
// Persian text filter (web mirror of lib/core/persian_text_filter.dart)

export const LRI = "\u2066";
export const PDI = "\u2069";
export const ZWNJ = "\u200c";

export interface GlossaryTerm {
  id: string;
  fa: string;
  en: string;
  definition_fa: string;
}

/** Tracks which glossary terms were already shown in the current page. */
export class TermTracker {
  private seen = new Set<string>();
  firstUse(id: string): boolean {
    if (this.seen.has(id)) return false;
    this.seen.add(id);
    return true;
  }
  reset() {
    this.seen.clear();
  }
}

const FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹";

export function toPersianDigits(input: string): string {
  return input
    .replace(/[0-9]/g, (d) => FA_DIGITS[Number(d)])
    .replace(/[\u0660-\u0669]/g, (d) => FA_DIGITS[d.charCodeAt(0) - 0x0660]);
}

export function normalizeLetters(input: string): string {
  return input.replace(/\u064A/g, "\u06CC").replace(/\u0643/g, "\u06A9");
}

export function applyHalfSpaces(input: string): string {
  let out = input;
  // prefix «می» / «نمی» + verb
  out = out.replace(/(^|[\s(«])(ن?می)[ \u00a0]+(?=[\u0600-\u06FF])/g, `$1$2${ZWNJ}`);
  // plural / superlative suffixes
  out = out.replace(
    /([\u0600-\u06FF])[ \u00a0]+(ها|های|ترین)(?=[\s.،؛:!؟)»]|$)/g,
    `$1${ZWNJ}$2`,
  );
  return out;
}

/** Replaces {{term:id}} with «فارسی (English)» on first use, otherwise only Persian. */
export function applyTerms(
  raw: string,
  glossary: Map<string, GlossaryTerm>,
  tracker: TermTracker,
): string {
  return raw.replace(/\{\{term:([a-z0-9_]+)\}\}/g, (_m, id: string) => {
    const t = glossary.get(id);
    if (!t) return "";
    return tracker.firstUse(id) ? `${t.fa} (${LRI}${t.en}${PDI})` : t.fa;
  });
}

export function toDisplay(
  raw: string,
  glossary: Map<string, GlossaryTerm>,
  tracker: TermTracker,
): string {
  let out = applyTerms(raw, glossary, tracker);
  out = normalizeLetters(out);
  out = applyHalfSpaces(out);
  out = toPersianDigits(out);
  return out;
}

/** Display for plain UI strings (no terms). */
export function fa(input: string | number): string {
  return toPersianDigits(applyHalfSpaces(normalizeLetters(String(input))));
}

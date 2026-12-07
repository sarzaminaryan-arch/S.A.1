// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import { useMemo } from "react";
import { glossaryMap } from "./content";
import { TermTracker, toDisplay } from "./persian";

export type Route =
  | { name: "branch"; id: string }
  | { name: "step"; id: string }
  | { name: "angle" }
  | { name: "glossary" }
  | { name: "sources" }
  | { name: "settings" }
  | { name: "about" }
  | { name: "disclaimer" }
  | { name: "licenses" }
  | { name: "project" };

export type Tab = "home" | "cutting" | "hygiene" | "ac" | "progress";

export interface Nav {
  push: (r: Route) => void;
  replace: (r: Route) => void;
  back: () => void;
  openTab: (t: Tab) => void;
}

/**
 * Converts several groups of raw strings in one pass so a glossary term is shown
 * in full («فارسی (English)») only on its first use in the page.
 */
export function useDisplayGroups(groups: Record<string, string[]>, key: string): Record<string, string[]> {
  return useMemo(() => {
    const tracker = new TermTracker();
    const out: Record<string, string[]> = {};
    for (const k of Object.keys(groups)) {
      out[k] = groups[k].map((s) => toDisplay(s, glossaryMap, tracker));
    }
    return out;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);
}

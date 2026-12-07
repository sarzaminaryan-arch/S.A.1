// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
// Local persistence (web mirror of the Hive repositories). Works fully offline.

import { useCallback, useEffect, useState } from "react";
import { allSteps, branches } from "./content";

function read<T>(key: string, initial: T): T {
  try {
    const v = localStorage.getItem(key);
    return v ? (JSON.parse(v) as T) : initial;
  } catch {
    return initial;
  }
}

export function useLocal<T>(key: string, initial: T) {
  const [value, setValue] = useState<T>(() => read(key, initial));
  useEffect(() => {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      /* storage unavailable */
    }
  }, [key, value]);
  return [value, setValue] as const;
}

export interface Settings {
  dark: boolean;
  fontScale: number;
  snap: number;
  reminders: boolean;
  reminderTime: string;
}

export const DEFAULT_SETTINGS: Settings = {
  dark: false,
  fontScale: 1,
  snap: 6,
  reminders: false,
  reminderTime: "20:00",
};

export const DAILY_TASKS = [
  { id: "wash", label: "شست‌وشوی ملایم یا مراقبت متناسب با برنامه" },
  { id: "comb", label: "شانه‌کردن آرام از انتهای مو" },
  { id: "heat", label: "کاهش یا پرهیز از ابزار داغ" },
  { id: "water", label: "نوشیدن آب کافی" },
  { id: "sleep", label: "خواب منظم" },
  { id: "tools", label: "تمیزکردن ابزار استفاده‌شده" },
];

export const todayKey = () => new Date().toISOString().slice(0, 10);

export interface Badge {
  id: string;
  title: string;
  desc: string;
  icon: string;
  earned: boolean;
}

export function computeBadges(completed: string[]): Badge[] {
  const done = new Set(completed);
  const list: Badge[] = [
    { id: "first", title: "اولین قدم", desc: "تکمیل نخستین مرحله", icon: "🌱", earned: done.size >= 1 },
    { id: "five", title: "پیگیر", desc: "تکمیل ۵ مرحله", icon: "✂️", earned: done.size >= 5 },
    { id: "ten", title: "هنرجوی ثابت‌قدم", desc: "تکمیل ۱۰ مرحله", icon: "🏅", earned: done.size >= 10 },
  ];
  for (const b of branches) {
    const ids = allSteps.filter((s) => s.branch.id === b.id).map((s) => s.step.id);
    list.push({
      id: `branch_${b.id}`,
      title: `شاخه ${b.title}`,
      desc: "تکمیل همه مراحل این شاخه",
      icon: "⭐",
      earned: ids.length > 0 && ids.every((i) => done.has(i)),
    });
  }
  return list;
}

export function useProgress() {
  const [completed, setCompleted] = useLocal<string[]>("wh.completed", []);
  const [favorites, setFavorites] = useLocal<string[]>("wh.favorites", []);
  const [reviewed, setReviewed] = useLocal<string[]>("wh.reviewed", []);
  const [lastStep, setLastStep] = useLocal<string | null>("wh.last", null);
  const [daily, setDaily] = useLocal<{ date: string; done: string[] }>("wh.daily", {
    date: todayKey(),
    done: [],
  });

  const today = daily.date === todayKey() ? daily.done : [];

  const toggle = useCallback(
    (list: string[], id: string) => (list.includes(id) ? list.filter((x) => x !== id) : [...list, id]),
    [],
  );

  return {
    completed,
    favorites,
    reviewed,
    lastStep,
    todayDone: today,
    markComplete: (id: string) => setCompleted((c) => (c.includes(id) ? c : [...c, id])),
    markReviewed: (key: string) => setReviewed((c) => (c.includes(key) ? c : [...c, key])),
    toggleFavorite: (id: string) => setFavorites((f) => toggle(f, id)),
    setLastStep,
    toggleDaily: (id: string) =>
      setDaily({ date: todayKey(), done: toggle(today, id) }),
    reset: () => {
      setCompleted([]);
      setFavorites([]);
      setReviewed([]);
      setLastStep(null);
      setDaily({ date: todayKey(), done: [] });
    },
  };
}

export type ProgressApi = ReturnType<typeof useProgress>;

export function branchPercent(branchId: string, completed: string[]): number {
  const steps = allSteps.filter((s) => s.branch.id === branchId);
  if (!steps.length) return 0;
  const n = steps.filter((s) => completed.includes(s.step.id)).length;
  return Math.round((n / steps.length) * 100);
}

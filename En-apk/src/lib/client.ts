"use client";
import { Capacitor } from "@capacitor/core";
import { allCourseCards, courseCardCounts, courseDeck, LEVELS, TOPICS, type CourseCard } from "./course";
import type { LearningState, Profile, QuizResult, QuizSession, QuizSummary, Review } from "./types";

const BASE = process.env.NEXT_PUBLIC_API_URL || "";
export const isNative = () => Capacitor.isNativePlatform();
/** Offline APK build: native app bundled without a server URL runs fully
 *  locally — cards come from the bundled course, progress/imports/quizzes
 *  are stored on-device (see localApi below). Web builds keep using the API. */
export const isLocalMode = () => isNative() && !BASE;
export class ApiError extends Error { constructor(message: string, public status = 0) { super(message); } }
export async function api<T>(query = "", body?: unknown): Promise<T> {
  if (isLocalMode()) return localApi<T>(query, body);
  const headers: Record<string, string> = {};
  if (body) headers["Content-Type"] = "application/json";
  if (isNative()) {
    headers["X-Native-App"] = "1";
    const token = localStorage.getItem("enlax-native-session");
    if (token) headers.Authorization = `Bearer ${token}`;
  }
  let res: Response;
  try { res = await fetch(`${BASE}/api/learning${query}`, { method: body ? "POST" : "GET", headers, credentials: "include", body: body ? JSON.stringify(body) : undefined }); }
  catch { throw new ApiError("اینترنت قطع است؛ تغییرات شما برای همگام‌سازی نگه داشته می‌شود."); }
  const data = await res.json();
  if (!res.ok) throw new ApiError(data.error || "درخواست انجام نشد.", res.status);
  if (data.sessionToken && isNative()) localStorage.setItem("enlax-native-session", data.sessionToken);
  return data as T;
}
export const EMPTY_STATE: LearningState = {
  profile: { name: "زبان‌آموز", dailyGoal: 10, speechRate: 0.85, accent: "en-US" },
  reviews: [], unlocked: Object.fromEntries(TOPICS.map((t) => [t.id, 1])), counts: courseCardCounts(), attempts: [], today: 0, streak: 0,
};
export function saveLocal(key: string, value: unknown) { try { localStorage.setItem(`enlax-${key}`, JSON.stringify(value)); } catch { /* Storage may be unavailable in private mode. */ } }
export function loadLocal<T>(key: string): T | null { try { const value = localStorage.getItem(`enlax-${key}`); return value ? JSON.parse(value) as T : null; } catch { return null; } }
export async function loadDeck(topic: string, level: number) {
  try { const result = await api<{ cards: CourseCard[] }>(`?topic=${encodeURIComponent(topic)}&level=${level}`); saveLocal(`deck-${topic}-${level}`, result.cards); return result.cards; }
  catch (error) { if (error instanceof ApiError && error.status) throw error; const cached = loadLocal<CourseCard[]>(`deck-${topic}-${level}`); if (cached) return cached; throw new ApiError("این دسته هنوز برای مطالعهٔ آفلاین ذخیره نشده است. یک‌بار با اینترنت آن را باز کنید."); }
}
export async function speak(text: string, rate: number, accent: string, onEnd?: () => void) {
  if (isNative()) {
    const { TextToSpeech } = await import("@capacitor-community/text-to-speech");
    try { await TextToSpeech.stop(); await TextToSpeech.speak({ text, lang: accent, rate, pitch: 1, volume: 1, category: "playback" }); } finally { onEnd?.(); }
    return;
  }
  if (!("speechSynthesis" in window)) { onEnd?.(); throw new ApiError("تلفظ صوتی در این مرورگر در دسترس نیست. نسخهٔ اندروید یا مرورگر Chrome را امتحان کنید."); }
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = accent; utterance.rate = rate;
  const voice = window.speechSynthesis.getVoices().find((v) => v.lang === accent);
  if (voice) utterance.voice = voice;
  utterance.onend = () => onEnd?.();
  utterance.onerror = () => onEnd?.();
  window.speechSynthesis.speak(utterance);
}
export function stopSpeaking() {
  if (isNative()) { void import("@capacitor-community/text-to-speech").then(({ TextToSpeech }) => TextToSpeech.stop()).catch(() => {}); }
  else if (typeof window !== "undefined" && "speechSynthesis" in window) window.speechSynthesis.cancel();
}
export async function downloadText(name: string, content: string, mime: string) {
  if (isNative()) {
    const [{ Filesystem, Directory, Encoding }, { Share }] = await Promise.all([import("@capacitor/filesystem"), import("@capacitor/share")]);
    const file = await Filesystem.writeFile({ path: name.replace(/[^a-zA-Z0-9_.-]/g, "_"), data: content, directory: Directory.Cache, encoding: Encoding.UTF8 });
    await Share.share({ title: name, files: [file.uri], dialogTitle: "ذخیره یا اشتراک‌گذاری فایل" });
    return;
  }
  const url = URL.createObjectURL(new Blob([content], { type: mime }));
  const link = document.createElement("a"); link.href = url; link.download = name; link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
}
export async function downloadJson(name: string, data: unknown) {
  await downloadText(name, JSON.stringify(data, null, 2), "application/json;charset=utf-8");
}
export type PendingAction = { action: "review" | "bookmark"; cardId: string; topic: string; level: number; learned?: boolean; bookmarked?: boolean; time: string };
export function optimistic(state: LearningState, action: PendingAction): LearningState {
  const previous = state.reviews.find((r) => r.cardId === action.cardId);
  const review = previous ?? { cardId: action.cardId, topic: action.topic, level: action.level, learned: false, bookmarked: false, reviewedAt: null };
  const next = { ...review, ...(action.action === "review" ? { learned: !!action.learned, reviewedAt: action.time } : { bookmarked: !!action.bookmarked }) };
  return { ...state, reviews: [...state.reviews.filter((r) => r.cardId !== action.cardId), next], today: state.today + (action.action === "review" && (!previous?.reviewedAt || new Date(previous.reviewedAt).toDateString() !== new Date().toDateString()) ? 1 : 0) };
}
export function parseCsv(text: string): Record<string, string>[] {
  const rows: string[][] = []; let row: string[] = [], field = "", quoted = false;
  const input = text.replace(/^\uFEFF/, "");
  for (let i = 0; i < input.length; i++) {
    const c = input[i];
    if (c === '"') { if (quoted && input[i + 1] === '"') { field += '"'; i++; } else quoted = !quoted; }
    else if (c === "," && !quoted) { row.push(field); field = ""; }
    else if ((c === "\n" || c === "\r") && !quoted) { if (c === "\r" && input[i + 1] === "\n") i++; row.push(field); if (row.some((v) => v.trim())) rows.push(row); row = []; field = ""; }
    else field += c;
  }
  if (quoted) throw new Error("علامت نقل‌قول در فایل CSV بسته نشده است.");
  row.push(field); if (row.some((v) => v.trim())) rows.push(row);
  const headers = rows.shift()?.map((h) => h.trim().toLowerCase()) ?? [];
  if (!["topic", "level", "english", "persian"].every((h) => headers.includes(h))) throw new Error("ستون‌های topic، level، english و persian در فایل لازم هستند.");
  return rows.map((r) => Object.fromEntries(headers.map((h, i) => [h, r[i] ?? ""])));
}

/* ================= Offline (local) mode =================
   Used only when the Android app was built without APP_SERVER_URL.
   Mirrors src/app/api/learning/route.ts semantics on-device:
   bundled course cards are the default deck, imports replace a
   topic/level deck (overrides), reviews/quizzes persist locally. */
type StoredLocalQuiz = {
  id: string; topic: string; level: number; qualified: boolean;
  questions: { cardId: string; english: string; options: string[]; correctIndex: number }[];
  answers: number[] | null; score: number | null; completedAt: string | null;
};
type LocalDb = {
  profile: Profile; reviews: Review[]; attempts: QuizSummary[];
  quizzes: Record<string, StoredLocalQuiz>; overrides: Record<string, CourseCard[]>;
};
function loadDb(): LocalDb {
  return loadLocal<LocalDb>("local-db") ?? {
    profile: { ...EMPTY_STATE.profile }, reviews: [], attempts: [], quizzes: {}, overrides: {},
  };
}
function saveDb(db: LocalDb) { saveLocal("local-db", db); }
function effectiveDeck(db: LocalDb, topic: string, level: number): CourseCard[] {
  return db.overrides[`${topic}-${level}`] ?? courseDeck(topic, level);
}
function allEffectiveCards(db: LocalDb): CourseCard[] {
  return TOPICS.flatMap((t) => LEVELS.flatMap((l) => effectiveDeck(db, t.id, l.value)));
}
function shuffled<T>(array: T[]): T[] {
  const copy = [...array];
  for (let i = copy.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [copy[i], copy[j]] = [copy[j], copy[i]]; }
  return copy;
}
function checkLocalDeck(topic: unknown, level: unknown): asserts topic is string {
  if (typeof topic !== "string" || !TOPICS.some((t) => t.id === topic) || typeof level !== "number" || !Number.isInteger(level) || level < 1 || level > LEVELS.length) {
    throw new ApiError("موضوع یا سطح انتخاب‌شده معتبر نیست.", 400);
  }
}
function localDayKey(date: Date) {
  return new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Tehran", year: "numeric", month: "2-digit", day: "2-digit" }).format(date);
}
function computeLocalState(db: LocalDb): LearningState {
  const cards = allEffectiveCards(db);
  const byId = new Map(cards.map((c) => [c.id, c]));
  const reviews = db.reviews.filter((r) => byId.has(r.cardId)).map((r) => { const c = byId.get(r.cardId)!; return { ...r, topic: c.topic, level: c.level }; });
  const unlocked: Record<string, number> = Object.fromEntries(TOPICS.map((t) => [t.id, 1]));
  for (const a of db.attempts) if (a.qualified && (a.score ?? 0) >= 80) unlocked[a.topic] = Math.max(unlocked[a.topic] ?? 1, Math.min(LEVELS.length, a.level + 1));
  const counts: Record<string, number> = {};
  for (const c of cards) counts[`${c.topic}-${c.level}`] = (counts[`${c.topic}-${c.level}`] ?? 0) + 1;
  const todayKey = localDayKey(new Date());
  const dates = new Set(reviews.filter((r) => r.reviewedAt).map((r) => localDayKey(new Date(r.reviewedAt!))));
  let streak = 0;
  const cursor = new Date(`${todayKey}T12:00:00Z`);
  if (!dates.has(todayKey)) cursor.setUTCDate(cursor.getUTCDate() - 1);
  while (dates.has(cursor.toISOString().slice(0, 10))) { streak++; cursor.setUTCDate(cursor.getUTCDate() - 1); }
  return {
    profile: db.profile, reviews, unlocked, counts,
    attempts: db.attempts.filter((a) => a.completedAt).sort((a, b) => new Date(b.completedAt!).getTime() - new Date(a.completedAt!).getTime()),
    today: reviews.filter((r) => r.reviewedAt && localDayKey(new Date(r.reviewedAt)) === todayKey).length,
    streak,
  };
}
function localApi<T>(query = "", body?: unknown): T {
  const db = loadDb();
  const params = new URLSearchParams(query.startsWith("?") ? query.slice(1) : query);
  if (!body) {
    if (params.get("export") === "all") return { app: "EN-laxpartem", exportedAt: new Date().toISOString(), cards: allEffectiveCards(db), progress: computeLocalState(db) } as T;
    if (params.get("view") === "bookmarks") {
      const ids = new Set(db.reviews.filter((r) => r.bookmarked).map((r) => r.cardId));
      return { cards: allEffectiveCards(db).filter((c) => ids.has(c.id)) } as T;
    }
    if (params.has("topic")) {
      const topic = params.get("topic"); const level = Number(params.get("level"));
      checkLocalDeck(topic, level);
      if ((computeLocalState(db).unlocked[topic] ?? 1) < level) throw new ApiError("ابتدا آزمون سطح قبلی همین موضوع را با موفقیت بگذرانید.", 403);
      return { cards: effectiveDeck(db, topic, level), unlocked: true } as T;
    }
    return computeLocalState(db) as T;
  }
  const b = body as Record<string, any>;
  if (b.action === "settings") {
    const { name, dailyGoal, speechRate, accent } = b;
    if (typeof name !== "string" || !name.trim() || name.trim().length > 40 || !Number.isInteger(dailyGoal) || dailyGoal < 5 || dailyGoal > 100 || typeof speechRate !== "number" || speechRate < 0.5 || speechRate > 1.5 || !["en-US", "en-GB"].includes(accent)) throw new ApiError("تنظیمات واردشده معتبر نیست.", 400);
    db.profile = { name: name.trim(), dailyGoal, speechRate, accent };
    saveDb(db);
    return computeLocalState(db) as T;
  }
  if (b.action === "review" || b.action === "bookmark") {
    if (typeof b.cardId !== "string") throw new ApiError("کارت معتبر نیست.", 400);
    const card = allEffectiveCards(db).find((c) => c.id === b.cardId);
    if (!card) throw new ApiError("کارت پیدا نشد.", 404);
    if (card.level > (computeLocalState(db).unlocked[card.topic] ?? 1)) throw new ApiError("این مرحله هنوز باز نشده است.", 403);
    const prev = db.reviews.find((r) => r.cardId === card.id);
    const base: Review = prev ?? { cardId: card.id, topic: card.topic, level: card.level, learned: false, bookmarked: false, reviewedAt: null };
    const next: Review = b.action === "review"
      ? (typeof b.learned !== "boolean" ? (() => { throw new ApiError("وضعیت کارت معتبر نیست.", 400); })() : { ...base, learned: b.learned, reviewedAt: new Date().toISOString() })
      : { ...base, bookmarked: !!b.bookmarked };
    db.reviews = [...db.reviews.filter((r) => r.cardId !== card.id), next];
    saveDb(db);
    return computeLocalState(db) as T;
  }
  if (b.action === "startQuiz") {
    const { topic, level } = b;
    checkLocalDeck(topic, level);
    if (level > (computeLocalState(db).unlocked[topic] ?? 1)) throw new ApiError("ابتدا مرحلهٔ قبلی را کامل کنید.", 403);
    const deck = effectiveDeck(db, topic, level);
    if (deck.length < 20) throw new ApiError("برای آزمون حداقل ۲۰ کارت لازم است.", 400);
    const learned = new Set(db.reviews.filter((r) => r.learned).map((r) => r.cardId));
    const qualified = deck.filter((c) => learned.has(c.id)).length >= Math.ceil(deck.length * 0.8);
    const questions = shuffled(deck).slice(0, 20).map((card) => {
      const alternatives = [...new Set(shuffled(deck.filter((c) => c.persian !== card.persian)).map((c) => c.persian))].slice(0, 3);
      const options = shuffled([card.persian, ...alternatives]);
      return { cardId: card.id, english: card.english, options, correctIndex: options.indexOf(card.persian) };
    });
    const id = typeof crypto !== "undefined" && "randomUUID" in crypto ? crypto.randomUUID() : `local-${Date.now()}`;
    db.quizzes[id] = { id, topic, level, qualified, questions, answers: null, score: null, completedAt: null };
    saveDb(db);
    const session: QuizSession = { id, topic, level, qualified, questions: questions.map(({ correctIndex: _ci, ...q }) => q) };
    return session as T;
  }
  if (b.action === "submitQuiz") {
    if (typeof b.quizId !== "string" || !Array.isArray(b.answers) || b.answers.length !== 20 || !b.answers.every((a: unknown) => Number.isInteger(a) && (a as number) >= 0 && (a as number) <= 3)) throw new ApiError("به هر ۲۰ سؤال پاسخ بدهید.", 400);
    const stored = db.quizzes[b.quizId];
    if (!stored) throw new ApiError("آزمون پیدا نشد.", 404);
    const answers: number[] = stored.answers ?? b.answers;
    const correct = stored.questions.filter((q, i) => q.correctIndex === answers[i]).length;
    const score = correct * 5;
    if (!stored.completedAt) {
      stored.answers = answers; stored.score = score; stored.completedAt = new Date().toISOString();
      db.attempts.push({ id: stored.id, topic: stored.topic, level: stored.level, score, qualified: stored.qualified, completedAt: stored.completedAt });
      saveDb(db);
    }
    const result: QuizResult = { score, correct, passed: score >= 80, unlocked: stored.qualified && score >= 80 && stored.level < LEVELS.length, qualified: stored.qualified, correctAnswers: stored.questions.map((q) => q.correctIndex) };
    return result as T;
  }
  if (b.action === "import") {
    const cards: unknown = b.cards;
    const cap = allCourseCards().length;
    if (!Array.isArray(cards) || cards.length < 20 || cards.length > cap) throw new ApiError(`فایل باید بین ۲۰ تا ${cap} جمله داشته باشد.`, 400);
    const groups = new Map<string, { topic: string; level: number; cards: { english: string; persian: string }[] }>();
    for (const card of cards as Record<string, any>[]) {
      if (!card || typeof card !== "object") throw new ApiError("یکی از ردیف‌ها معتبر نیست.", 400);
      checkLocalDeck(card.topic, card.level);
      if (typeof card.english !== "string" || typeof card.persian !== "string" || !/[a-zA-Z]/.test(card.english) || !/[\u0600-\u06ff]/.test(card.persian) || card.english.length > 600 || card.persian.length > 800) throw new ApiError("هر ردیف باید جملهٔ انگلیسی و ترجمهٔ فارسی معتبر داشته باشد.", 400);
      const key = `${card.topic}-${card.level}`;
      if (!groups.has(key)) groups.set(key, { topic: card.topic, level: card.level, cards: [] });
      groups.get(key)!.cards.push({ english: card.english.trim(), persian: card.persian.trim() });
    }
    for (const group of groups.values()) {
      const unique = new Set(group.cards.map((c) => c.english.toLowerCase()));
      if (group.cards.length < 20 || unique.size !== group.cards.length) throw new ApiError(`موضوع «${TOPICS.find((t) => t.id === group.topic)?.title}»، سطح ${group.level} باید دست‌کم ۲۰ جملهٔ غیرتکراری داشته باشد.`, 400);
    }
    for (const group of groups.values()) {
      const prevIds = new Set(effectiveDeck(db, group.topic, group.level).map((c) => c.id));
      db.reviews = db.reviews.filter((r) => !prevIds.has(r.cardId));
      db.attempts = db.attempts.filter((a) => !(a.topic === group.topic && a.level >= group.level));
      for (const [qid, q] of Object.entries(db.quizzes)) if (q.topic === group.topic && q.level >= group.level) delete db.quizzes[qid];
      db.overrides[`${group.topic}-${group.level}`] = group.cards.map((c, i) => ({ id: `imported-${group.topic}-${group.level}-${i + 1}`, topic: group.topic, level: group.level, english: c.english, persian: c.persian, position: i + 1, sample: false }));
    }
    saveDb(db);
    return { imported: cards.length, state: computeLocalState(db) } as T;
  }
  if (b.action === "reset" && b.confirm === "RESET") {
    db.reviews = []; db.attempts = []; db.quizzes = {};
    saveDb(db);
    return computeLocalState(db) as T;
  }
  throw new ApiError("عملیات درخواست‌شده معتبر نیست.", 400);
}

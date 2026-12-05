import { NextRequest, NextResponse } from "next/server";
import { randomInt, randomUUID } from "node:crypto";
import { and, eq, gte, inArray, isNull } from "drizzle-orm";
import { db } from "@/db";
import { flashcards, learners, quizzes, reviews, type StoredQuestion } from "@/db/schema";
import { ensureContent, getAllCards, getDeck, getState } from "@/lib/learning-server";
import { COURSE_CARD_COUNT, LEVELS, TOPICS } from "@/lib/course";

export const dynamic = "force-dynamic";
const mobileOrigins = ["https://localhost", "capacitor://localhost", "http://localhost"];
class RequestError extends Error { constructor(message: string, public status = 400) { super(message); } }
function shuffled<T>(array: T[]): T[] { const copy = [...array]; for (let i = copy.length - 1; i > 0; i--) { const j = randomInt(i + 1); [copy[i], copy[j]] = [copy[j], copy[i]]; } return copy; }
function checkDeck(topic: unknown, level: unknown): asserts topic is string {
  if (typeof topic !== "string" || !TOPICS.some((t) => t.id === topic) || typeof level !== "number" || !Number.isInteger(level) || level < 1 || level > LEVELS.length) throw new RequestError("موضوع یا سطح انتخاب‌شده معتبر نیست.");
}
async function identity(req: NextRequest) {
  const bearer = req.headers.get("authorization")?.replace(/^Bearer /, "");
  const token = bearer || req.cookies.get("enlax-session")?.value;
  if (token && /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(token)) {
    const [learner] = await db.select().from(learners).where(eq(learners.id, token));
    if (learner) return learner.id;
  }
  if (bearer) throw new RequestError("نشست معتبر نیست. برنامه را دوباره باز کنید.", 401);
  const [learner] = await db.insert(learners).values({}).returning();
  return learner.id;
}
function response(req: NextRequest, body: unknown, id?: string, status = 200) {
  const res = NextResponse.json(body, { status });
  res.headers.set("Cache-Control", "no-store");
  const origin = req.headers.get("origin");
  if (origin && mobileOrigins.includes(origin)) { res.headers.set("Access-Control-Allow-Origin", origin); res.headers.set("Access-Control-Allow-Credentials", "true"); res.headers.set("Vary", "Origin"); }
  if (id) res.cookies.set("enlax-session", id, { httpOnly: true, secure: process.env.NODE_ENV === "production", sameSite: "lax", maxAge: 60 * 60 * 24 * 365, path: "/" });
  return res;
}
function fail(req: NextRequest, error: unknown) {
  if (error instanceof RequestError) return response(req, { error: error.message }, undefined, error.status);
  console.error("Learning API:", error);
  return response(req, { error: "اتصال به سرور برقرار نشد. لطفاً دوباره تلاش کنید." }, undefined, 500);
}
export async function OPTIONS(req: NextRequest) {
  const res = response(req, { ok: true });
  res.headers.set("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
  res.headers.set("Access-Control-Allow-Headers", "Content-Type, Authorization, X-Native-App");
  return res;
}
export async function GET(req: NextRequest) {
  try {
    await ensureContent();
    const id = await identity(req);
    const params = req.nextUrl.searchParams;
    if (params.get("export") === "all") return response(req, { app: "EN-laxpartem", exportedAt: new Date().toISOString(), cards: await getAllCards(id), progress: await getState(id) }, id);
    if (params.get("view") === "bookmarks") {
      const state = await getState(id);
      const ids = new Set(state.reviews.filter((r) => r.bookmarked).map((r) => r.cardId));
      return response(req, { cards: (await getAllCards(id)).filter((c) => ids.has(c.id)) }, id);
    }
    if (params.has("topic")) {
      const topic = params.get("topic"); const level = Number(params.get("level")); checkDeck(topic, level);
      const state = await getState(id);
      if ((state.unlocked[topic] ?? 1) < level) throw new RequestError("ابتدا آزمون سطح قبلی همین موضوع را با موفقیت بگذرانید.", 403);
      return response(req, { cards: await getDeck(id, topic, level), unlocked: true }, id);
    }
    const state = await getState(id);
    return response(req, { ...state, ...(req.headers.get("x-native-app") === "1" ? { sessionToken: id } : {}) }, id);
  } catch (error) { return fail(req, error); }
}
export async function POST(req: NextRequest) {
  try {
    const origin = req.headers.get("origin");
    if (origin && !mobileOrigins.includes(origin) && new URL(origin).host !== req.headers.get("host") && new URL(origin).host !== req.headers.get("x-forwarded-host") && origin !== req.nextUrl.origin) throw new RequestError("درخواست مجاز نیست.", 403);
    const raw = await req.text();
    if (raw.length > 4_000_000) throw new RequestError("حجم فایل بیشتر از حد مجاز است.", 413);
    let body;
    try { body = JSON.parse(raw); } catch { throw new RequestError("ساختار اطلاعات معتبر نیست."); }
    if (!body || typeof body !== "object") throw new RequestError("اطلاعات معتبر نیست.");
    await ensureContent(); const id = await identity(req);
    if (body.action === "settings") {
      const { name, dailyGoal, speechRate, accent } = body;
      if (typeof name !== "string" || !name.trim() || name.trim().length > 40 || !Number.isInteger(dailyGoal) || dailyGoal < 5 || dailyGoal > 100 || typeof speechRate !== "number" || speechRate < 0.5 || speechRate > 1.5 || !["en-US", "en-GB"].includes(accent)) throw new RequestError("تنظیمات واردشده معتبر نیست.");
      await db.update(learners).set({ name: name.trim(), dailyGoal, speechRate, accent }).where(eq(learners.id, id));
      return response(req, await getState(id), id);
    }
    if (body.action === "review" || body.action === "bookmark") {
      if (typeof body.cardId !== "string") throw new RequestError("کارت معتبر نیست.");
      const [card] = await db.select().from(flashcards).where(eq(flashcards.id, body.cardId));
      if (!card || (card.ownerId && card.ownerId !== id)) throw new RequestError("کارت پیدا نشد.", 404);
      const state = await getState(id);
      if (card.level > (state.unlocked[card.topic] ?? 1)) throw new RequestError("این مرحله هنوز باز نشده است.", 403);
      if (!(await getDeck(id, card.topic, card.level)).some((c) => c.id === card.id)) throw new RequestError("این کارت جایگزین شده است.");
      if (body.action === "review") {
        if (typeof body.learned !== "boolean") throw new RequestError("وضعیت کارت معتبر نیست.");
        await db.insert(reviews).values({ learnerId: id, cardId: card.id, learned: body.learned, reviewedAt: new Date() }).onConflictDoUpdate({ target: [reviews.learnerId, reviews.cardId], set: { learned: body.learned, reviewedAt: new Date() } });
      } else {
        if (typeof body.bookmarked !== "boolean") throw new RequestError("وضعیت نشانک معتبر نیست.");
        await db.insert(reviews).values({ learnerId: id, cardId: card.id, bookmarked: body.bookmarked }).onConflictDoUpdate({ target: [reviews.learnerId, reviews.cardId], set: { bookmarked: body.bookmarked } });
      }
      return response(req, await getState(id), id);
    }
    if (body.action === "startQuiz") {
      const { topic, level } = body; checkDeck(topic, level);
      const state = await getState(id);
      if (level > state.unlocked[topic]) throw new RequestError("ابتدا مرحلهٔ قبلی را کامل کنید.", 403);
      const cards = await getDeck(id, topic, level);
      if (cards.length < 20) throw new RequestError("برای آزمون حداقل ۲۰ کارت لازم است.");
      const learned = new Set(state.reviews.filter((r) => r.learned).map((r) => r.cardId));
      const qualified = cards.filter((c) => learned.has(c.id)).length >= Math.ceil(cards.length * 0.8);
      const questions: StoredQuestion[] = shuffled(cards).slice(0, 20).map((card) => {
        const alternatives = [...new Set(shuffled(cards.filter((c) => c.persian !== card.persian)).map((c) => c.persian))].slice(0, 3);
        const options = shuffled([card.persian, ...alternatives]);
        return { cardId: card.id, english: card.english, options, correctIndex: options.indexOf(card.persian) };
      });
      const [quiz] = await db.insert(quizzes).values({ learnerId: id, topic, level, questions, qualified }).returning();
      return response(req, { id: quiz.id, topic, level, qualified, questions: questions.map(({ correctIndex: _correct, ...q }) => q) }, id);
    }
    if (body.action === "submitQuiz") {
      if (typeof body.quizId !== "string" || !/^[0-9a-f-]{36}$/i.test(body.quizId) || !Array.isArray(body.answers) || body.answers.length !== 20 || !body.answers.every((a: unknown) => Number.isInteger(a) && Number(a) >= 0 && Number(a) <= 3)) throw new RequestError("به هر ۲۰ سؤال پاسخ بدهید.");
      const result = await db.transaction(async (tx) => {
        const [quiz] = await tx.select().from(quizzes).where(and(eq(quizzes.id, body.quizId), eq(quizzes.learnerId, id))).for("update");
        if (!quiz) throw new RequestError("آزمون پیدا نشد.", 404);
        const answers: number[] = quiz.answers ?? body.answers;
        const correct = quiz.questions.filter((q, i) => q.correctIndex === answers[i]).length;
        const score = correct * 5;
        if (!quiz.completedAt) await tx.update(quizzes).set({ answers, score, completedAt: new Date() }).where(and(eq(quizzes.id, quiz.id), isNull(quizzes.completedAt)));
        return { score, correct, passed: score >= 80, qualified: quiz.qualified, unlocked: quiz.qualified && score >= 80 && quiz.level < LEVELS.length, correctAnswers: quiz.questions.map((q) => q.correctIndex) };
      });
      return response(req, result, id);
    }
    if (body.action === "import") {
      const cards = Array.isArray(body.cards) ? body.cards : null;
      if (!cards || cards.length < 20 || cards.length > COURSE_CARD_COUNT) throw new RequestError(`فایل باید بین ۲۰ تا ${COURSE_CARD_COUNT} جمله داشته باشد.`);
      const groups = new Map<string, { topic: string; level: number; cards: { english: string; persian: string }[] }>();
      for (const card of cards) {
        if (!card || typeof card !== "object") throw new RequestError("یکی از ردیف‌ها معتبر نیست.");
        checkDeck(card.topic, card.level);
        if (typeof card.english !== "string" || typeof card.persian !== "string" || !/[a-zA-Z]/.test(card.english) || !/[\u0600-\u06ff]/.test(card.persian) || card.english.length > 600 || card.persian.length > 800) throw new RequestError("هر ردیف باید جملهٔ انگلیسی و ترجمهٔ فارسی معتبر داشته باشد.");
        const key = `${card.topic}-${card.level}`;
        if (!groups.has(key)) groups.set(key, { topic: card.topic, level: card.level, cards: [] });
        groups.get(key)!.cards.push({ english: card.english.trim(), persian: card.persian.trim() });
      }
      for (const group of groups.values()) {
        const uniqueEnglish = new Set(group.cards.map((card) => card.english.toLowerCase()));
        if (group.cards.length < 20 || uniqueEnglish.size !== group.cards.length) {
          throw new RequestError(`موضوع «${TOPICS.find((t) => t.id === group.topic)?.title}»، سطح ${group.level} باید دست‌کم ۲۰ جملهٔ غیرتکراری داشته باشد.`);
        }
      }
      await db.transaction(async (tx) => {
        for (const group of groups.values()) {
          const previous = await getDeck(id, group.topic, group.level);
          if (previous.length) await tx.delete(reviews).where(and(eq(reviews.learnerId, id), inArray(reviews.cardId, previous.map((c) => c.id))));
          await tx.delete(quizzes).where(and(eq(quizzes.learnerId, id), eq(quizzes.topic, group.topic), gte(quizzes.level, group.level)));
          await tx.delete(flashcards).where(and(eq(flashcards.ownerId, id), eq(flashcards.topic, group.topic), eq(flashcards.level, group.level)));
          await tx.insert(flashcards).values(group.cards.map((c, i) => ({ ...c, id: randomUUID(), ownerId: id, topic: group.topic, level: group.level, position: i + 1, sample: false })));
        }
      });
      return response(req, { imported: cards.length, state: await getState(id) }, id);
    }
    if (body.action === "reset" && body.confirm === "RESET") {
      await db.transaction(async (tx) => { await tx.delete(reviews).where(eq(reviews.learnerId, id)); await tx.delete(quizzes).where(eq(quizzes.learnerId, id)); });
      return response(req, await getState(id), id);
    }
    throw new RequestError("عملیات درخواست‌شده معتبر نیست.");
  } catch (error) { return fail(req, error); }
}

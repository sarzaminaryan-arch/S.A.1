import { db } from "@/db";
import { flashcards, learners, quizzes, reviews } from "@/db/schema";
import { and, asc, eq, isNull, or } from "drizzle-orm";
import { allCourseCards, TOPICS, type CourseCard } from "./course";
import type { LearningState } from "./types";

let seeding: Promise<void> | undefined;
export async function ensureContent() {
  if (!seeding) seeding = (async () => {
    // A changed bundled-course sentinel triggers a one-time replacement of the
    // old generated sample deck. Learner-specific imported cards are preserved.
    const sentinel = allCourseCards()[0]?.id;
    if (!sentinel) throw new Error("The bundled course contains no cards.");
    const existing = await db.select({ id: flashcards.id }).from(flashcards).where(eq(flashcards.id, sentinel)).limit(1);
    if (existing.length) return;
    const cards = allCourseCards();
    await db.transaction(async (tx) => {
      await tx.delete(flashcards).where(isNull(flashcards.ownerId));
      await tx.delete(quizzes);
      for (let i = 0; i < cards.length; i += 300) {
        await tx.insert(flashcards).values(cards.slice(i, i + 300)).onConflictDoNothing();
      }
    });
  })().catch((error) => { seeding = undefined; throw error; });
  await seeding;
}
export async function getDeck(learnerId: string, topic: string, level: number): Promise<CourseCard[]> {
  const cards = await db.select().from(flashcards).where(and(eq(flashcards.topic, topic), eq(flashcards.level, level), or(isNull(flashcards.ownerId), eq(flashcards.ownerId, learnerId)))).orderBy(asc(flashcards.position));
  const personal = cards.filter((card) => card.ownerId === learnerId);
  return (personal.length ? personal : cards).map(({ ownerId: _owner, ...card }) => card);
}
export async function getAllCards(learnerId: string): Promise<CourseCard[]> {
  const cards = await db.select().from(flashcards).where(or(isNull(flashcards.ownerId), eq(flashcards.ownerId, learnerId)));
  const personalKeys = new Set(cards.filter((c) => c.ownerId === learnerId).map((c) => `${c.topic}-${c.level}`));
  return cards.filter((c) => c.ownerId === learnerId || !personalKeys.has(`${c.topic}-${c.level}`)).map(({ ownerId: _owner, ...card }) => card);
}
function dayKey(date: Date) { return new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Tehran", year: "numeric", month: "2-digit", day: "2-digit" }).format(date); }
export async function getState(learnerId: string): Promise<LearningState> {
  const [[profile], learnerReviews, attempts, cards] = await Promise.all([
    db.select().from(learners).where(eq(learners.id, learnerId)),
    db.select().from(reviews).where(eq(reviews.learnerId, learnerId)),
    db.select({ id: quizzes.id, topic: quizzes.topic, level: quizzes.level, score: quizzes.score, qualified: quizzes.qualified, completedAt: quizzes.completedAt }).from(quizzes).where(eq(quizzes.learnerId, learnerId)),
    getAllCards(learnerId),
  ]);
  const effectiveIds = new Set(cards.map((c) => c.id));
  const effectiveReviews = learnerReviews.filter((r) => effectiveIds.has(r.cardId));
  const unlocked: Record<string, number> = Object.fromEntries(TOPICS.map((t) => [t.id, 1]));
  for (const attempt of attempts) if (attempt.qualified && (attempt.score ?? 0) >= 80) unlocked[attempt.topic] = Math.max(unlocked[attempt.topic], Math.min(8, attempt.level + 1));
  const counts: Record<string, number> = {};
  for (const card of cards) counts[`${card.topic}-${card.level}`] = (counts[`${card.topic}-${card.level}`] ?? 0) + 1;
  const todayKey = dayKey(new Date());
  const dates = new Set(effectiveReviews.filter((r) => r.reviewedAt).map((r) => dayKey(r.reviewedAt!)));
  let streak = 0;
  const cursor = new Date(`${todayKey}T12:00:00Z`);
  if (!dates.has(todayKey)) cursor.setUTCDate(cursor.getUTCDate() - 1);
  while (dates.has(cursor.toISOString().slice(0, 10))) { streak++; cursor.setUTCDate(cursor.getUTCDate() - 1); }
  return {
    profile: { name: profile.name, dailyGoal: profile.dailyGoal, speechRate: profile.speechRate, accent: profile.accent },
    reviews: effectiveReviews.map(({ learnerId: _id, reviewedAt, ...review }) => { const card = cards.find((c) => c.id === review.cardId)!; return { ...review, topic: card.topic, level: card.level, reviewedAt: reviewedAt?.toISOString() ?? null }; }),
    unlocked, counts,
    attempts: attempts.filter((a) => a.completedAt).sort((a, b) => b.completedAt!.getTime() - a.completedAt!.getTime()).map((a) => ({ ...a, completedAt: a.completedAt?.toISOString() ?? null })),
    today: effectiveReviews.filter((r) => r.reviewedAt && dayKey(r.reviewedAt) === todayKey).length,
    streak,
  };
}

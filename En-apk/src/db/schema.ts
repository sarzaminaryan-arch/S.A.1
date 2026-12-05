import { boolean, index, integer, jsonb, pgTable, primaryKey, real, text, timestamp, uuid } from "drizzle-orm/pg-core";

export const learners = pgTable("learners", {
  id: uuid("id").primaryKey().defaultRandom(),
  name: text("name").notNull().default("زبان‌آموز"),
  dailyGoal: integer("daily_goal").notNull().default(10),
  speechRate: real("speech_rate").notNull().default(0.85),
  accent: text("accent").notNull().default("en-US"),
  createdAt: timestamp("created_at", { withTimezone: true }).notNull().defaultNow(),
});
export const flashcards = pgTable("flashcards", {
  id: text("id").primaryKey(),
  ownerId: uuid("owner_id").references(() => learners.id, { onDelete: "cascade" }),
  topic: text("topic").notNull(),
  level: integer("level").notNull(),
  english: text("english").notNull(),
  persian: text("persian").notNull(),
  position: integer("position").notNull(),
  sample: boolean("sample").notNull().default(true),
}, (t) => [index("flashcards_deck_idx").on(t.topic, t.level, t.ownerId)]);
export const reviews = pgTable("reviews", {
  learnerId: uuid("learner_id").notNull().references(() => learners.id, { onDelete: "cascade" }),
  cardId: text("card_id").notNull().references(() => flashcards.id, { onDelete: "cascade" }),
  learned: boolean("learned").notNull().default(false),
  bookmarked: boolean("bookmarked").notNull().default(false),
  reviewedAt: timestamp("reviewed_at", { withTimezone: true }),
}, (t) => [primaryKey({ columns: [t.learnerId, t.cardId] })]);
export type StoredQuestion = { cardId: string; english: string; options: string[]; correctIndex: number };
export const quizzes = pgTable("quizzes", {
  id: uuid("id").primaryKey().defaultRandom(),
  learnerId: uuid("learner_id").notNull().references(() => learners.id, { onDelete: "cascade" }),
  topic: text("topic").notNull(),
  level: integer("level").notNull(),
  questions: jsonb("questions").$type<StoredQuestion[]>().notNull(),
  answers: jsonb("answers").$type<number[]>(),
  score: integer("score"),
  qualified: boolean("qualified").notNull().default(false),
  createdAt: timestamp("created_at", { withTimezone: true }).notNull().defaultNow(),
  completedAt: timestamp("completed_at", { withTimezone: true }),
}, (t) => [index("quizzes_learner_idx").on(t.learnerId)]);

import type { CourseCard } from "./course";
export type Profile = { name: string; dailyGoal: number; speechRate: number; accent: string };
export type Review = { cardId: string; topic: string; level: number; learned: boolean; bookmarked: boolean; reviewedAt: string | null };
export type QuizSummary = { id: string; topic: string; level: number; score: number | null; qualified: boolean; completedAt: string | null };
export type LearningState = {
  profile: Profile;
  reviews: Review[];
  unlocked: Record<string, number>;
  counts: Record<string, number>;
  attempts: QuizSummary[];
  today: number;
  streak: number;
  sessionToken?: string;
};
export type QuizQuestion = { cardId: string; english: string; options: string[] };
export type QuizSession = { id: string; topic: string; level: number; questions: QuizQuestion[]; qualified: boolean };
export type QuizResult = { score: number; correct: number; passed: boolean; unlocked: boolean; qualified: boolean; correctAnswers: number[] };
export type DeckResponse = { cards: CourseCard[]; unlocked: boolean };

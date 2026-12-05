import assert from 'node:assert/strict';
const base = process.env.TEST_BASE_URL || 'http://localhost:3000';
function session() {
  let cookie = '';
  return async (body, query = '', expected = 200) => {
    const res = await fetch(`${base}/api/learning${query}`, { method: body ? 'POST' : 'GET', headers: { ...(body ? { 'Content-Type': 'application/json' } : {}), ...(cookie ? { Cookie: cookie } : {}) }, body: body ? JSON.stringify(body) : undefined });
    const setCookie = res.headers.get('set-cookie'); if (setCookie) cookie = setCookie.split(';')[0];
    const json = await res.json(); assert.equal(res.status, expected, JSON.stringify(json)); return json;
  };
}
const call = session(); const other = session();
let state = await call();
assert.equal(Object.keys(state.unlocked).length, 16);
assert(Object.values(state.unlocked).every((level) => level === 1));
assert.equal(Object.values(state.counts).reduce((a, b) => a + b, 0), 3880);
await call(undefined, '?topic=greetings&level=2', 403);
const { cards } = await call(undefined, '?topic=greetings&level=1'); assert.equal(cards.length, 30);
const dictionary = new Map(cards.map((c) => [c.id, c.persian]));
function answersFor(quiz, correctCount) { return quiz.questions.map((q, i) => { const correct = q.options.indexOf(dictionary.get(q.cardId)); assert(correct >= 0); return i < correctCount ? correct : (correct + 1) % 4; }); }
let quiz = await call({ action: 'startQuiz', topic: 'greetings', level: 1 });
assert.equal(quiz.qualified, false); assert.equal(quiz.questions.length, 20); assert.equal(new Set(quiz.questions.map((q) => q.cardId)).size, 20); assert(!('correctIndex' in quiz.questions[0]));
let result = await call({ action: 'submitQuiz', quizId: quiz.id, answers: answersFor(quiz, 20) }); assert.equal(result.score, 100); assert.equal(result.unlocked, false);
assert.equal((await call()).unlocked.greetings, 1);
for (const card of cards.slice(0, 24)) await call({ action: 'review', cardId: card.id, learned: true });
quiz = await call({ action: 'startQuiz', topic: 'greetings', level: 1 }); assert.equal(quiz.qualified, true);
result = await call({ action: 'submitQuiz', quizId: quiz.id, answers: answersFor(quiz, 15) }); assert.equal(result.score, 75); assert.equal(result.unlocked, false);
quiz = await call({ action: 'startQuiz', topic: 'greetings', level: 1 });
result = await call({ action: 'submitQuiz', quizId: quiz.id, answers: answersFor(quiz, 16) }); assert.equal(result.score, 80); assert.equal(result.unlocked, true);
const retry = await call({ action: 'submitQuiz', quizId: quiz.id, answers: answersFor(quiz, 0) }); assert.equal(retry.score, 80, 'A submitted quiz must be immutable');
state = await call(); assert.equal(state.unlocked.greetings, 2); assert.equal(state.unlocked.help, 1);
await call(undefined, '?topic=greetings&level=2');
await call({ action: 'bookmark', cardId: cards[0].id, bookmarked: true }); assert.equal((await call(undefined, '?view=bookmarks')).cards.length, 1);
await call({ action: 'settings', name: 'زبان‌آموز آزمایشی', dailyGoal: 15, speechRate: 0.75, accent: 'en-GB' }); assert.equal((await call()).profile.speechRate, 0.75);
await call({ action: 'import', cards: [cards[0]] }, '', 400);
const personal = Array.from({ length: 30 }, (_, i) => ({ topic: 'greetings', level: 1, english: `This is my original sentence number ${i + 1}.`, persian: `این جملهٔ اختصاصی شمارهٔ ${i + 1} من است.` }));
const imported = await call({ action: 'import', cards: personal }); assert.equal(imported.imported, 30);
state = await call(); assert.equal(state.unlocked.greetings, 1, 'Replacing content must invalidate progression');
assert.equal((await call(undefined, '?topic=greetings&level=1')).cards[0].sample, false);
const otherState = await other(); assert.equal(otherState.reviews.length, 0); assert.equal(otherState.unlocked.greetings, 1);
assert.equal((await other(undefined, '?topic=greetings&level=1')).cards[0].english, cards[0].english, 'Imported content must not affect another learner');
await call({ action: 'reset', confirm: 'RESET' }); assert.equal((await call()).reviews.length, 0);
console.log('PASS: 16 topics, 3,880 cards, locked levels, private sessions, randomized quizzes, practice mode, 75% rejection, 80% unlock, immutable grading, bookmarks, settings, validated imports, content isolation, and reset.');

import bundledCourse from "./bundled-course.json";

export type Topic = {
  id: string;
  title: string;
  english: string;
  description: string;
  icon: string;
  color: string;
};

type BundledCard = {
  id: string;
  english: string;
  persian: string;
  topic_id: string;
};

type BundledCourse = {
  topics: { id: string; title_fa: string; title_en: string }[];
  parts: { index: number; cards: BundledCard[] }[];
};

const course = bundledCourse as BundledCourse;
const topicPresentation: Record<string, { description: string; icon: string; color: string }> = {
  greetings: { description: "سلام کن و گفت‌وگوهای تازه را شروع کن.", icon: "messages", color: "peach" },
  help: { description: "درخواست کن، راهنمایی بخواه و مؤدبانه پاسخ بده.", icon: "messages", color: "blue" },
  opinions: { description: "دربارهٔ دیدگاه‌ها و ترجیح‌هایت صحبت کن.", icon: "heart", color: "purple" },
  routine: { description: "کارهای روزانه را با جمله‌های طبیعی بیان کن.", icon: "sun", color: "sand" },
  feelings: { description: "احساسات و حال‌وهوایت را دقیق‌تر بیان کن.", icon: "health", color: "pink" },
  family: { description: "دربارهٔ خانواده، دوستان و رابطه‌ها حرف بزن.", icon: "users", color: "peach" },
  shopping: { description: "خرید، پوشاک، قیمت و انتخاب‌ها را تمرین کن.", icon: "shopping", color: "purple" },
  restaurant: { description: "در کافه و رستوران راحت‌تر سفارش بده.", icon: "food", color: "green" },
  entertainment: { description: "از فیلم، موسیقی و سرگرمی‌هایت بگو.", icon: "film", color: "pink" },
  weather: { description: "دربارهٔ هوا و تغییرهای روزانه صحبت کن.", icon: "sun", color: "blue" },
  transport: { description: "مسیرها، رفت‌وآمد و حمل‌ونقل را یاد بگیر.", icon: "bus", color: "green" },
  work: { description: "در محیط کار و جلسه روشن و حرفه‌ای صحبت کن.", icon: "work", color: "sand" },
  education: { description: "دربارهٔ کلاس، مطالعه و یادگیری حرف بزن.", icon: "education", color: "blue" },
  technology: { description: "فناوری و ارتباطات دیجیتال را توصیف کن.", icon: "tech", color: "purple" },
  planning: { description: "قرارها، زمان و برنامه‌های آینده را هماهنگ کن.", icon: "sun", color: "peach" },
  environment: { description: "دربارهٔ محیط‌زیست، آب‌وهوا و طبیعت گفت‌وگو کن.", icon: "leaf", color: "green" },
};

export const TOPICS: Topic[] = course.topics.map((topic) => ({
  ...topicPresentation[topic.id],
  id: topic.id,
  title: topic.title_fa,
  english: topic.title_en,
  description: topicPresentation[topic.id]?.description ?? topic.title_fa,
  icon: topicPresentation[topic.id]?.icon ?? "messages",
  color: topicPresentation[topic.id]?.color ?? "green",
}));

export const LEVELS = [
  { value: 1, code: "A1", title: "مبتدی", label: "سطح اول" },
  { value: 2, code: "A2", title: "پایه", label: "سطح دوم" },
  { value: 3, code: "B1", title: "متوسط", label: "سطح سوم" },
  { value: 4, code: "B2", title: "فوق متوسط", label: "سطح چهارم" },
  { value: 5, code: "C1", title: "پیشرفته", label: "سطح پنجم" },
  { value: 6, code: "C2", title: "تسلط", label: "سطح ششم" },
  { value: 7, code: "SLANG", title: "زبان محاوره", label: "اصطلاحات" },
  { value: 8, code: "INTIMATE", title: "گفت‌وگوی صمیمانه", label: "صمیمی" },
] as const;

export type CourseCard = {
  id: string;
  topic: string;
  level: number;
  english: string;
  persian: string;
  position: number;
  sample: boolean;
};

const positions = new Map<string, number>();
const COURSE_CARDS: CourseCard[] = course.parts.flatMap((part) =>
  part.cards.map((card) => {
    const key = `${card.topic_id}-${part.index}`;
    const position = (positions.get(key) ?? 0) + 1;
    positions.set(key, position);
    return {
      id: card.id,
      topic: card.topic_id,
      level: part.index,
      english: card.english,
      persian: card.persian,
      position,
      sample: false,
    };
  })
);

export const COURSE_CARD_COUNT = COURSE_CARDS.length;

export function courseDeck(topicId: string, level: number): CourseCard[] {
  return COURSE_CARDS.filter((card) => card.topic === topicId && card.level === level);
}

export function allCourseCards(): CourseCard[] {
  return COURSE_CARDS;
}

export function cardCount(topicId: string, level: number): number {
  return COURSE_CARDS.reduce(
    (total, card) => total + Number(card.topic === topicId && card.level === level),
    0
  );
}

export function courseCardCounts(): Record<string, number> {
  return Object.fromEntries(
    TOPICS.flatMap((topic) => LEVELS.map((level) => [
      `${topic.id}-${level.value}`,
      cardCount(topic.id, level.value),
    ]))
  );
}

export const faNumber = (n: number) => new Intl.NumberFormat("fa-IR").format(n);

import type { LandingMode } from "@/lib/env";

// Where each call to action goes: the waitlist form before launch, the demo after.
export const CTA_HREF: Record<LandingMode, string> = {
  waitlist: "#waitlist",
  live: "/demo",
};

export const SECTION_IDS = {
  top: "top",
  features: "features",
  how: "how",
  pricing: "pricing",
  faq: "faq",
  waitlist: "waitlist",
} as const;

// Plan 10.3. The price is in minor units (cents) so it is never a float.
export const PRO_PLAN = {
  priceMinor: 1999,
  currency: "USD",
  storageMb: 10,
  monthlyQuestions: 2000,
  demoQuestionsPerDay: 10,
  fileFormats: 7,
} as const;

// Sample data for La Terraza, the fictional demo restaurant.
export const SAMPLE_QUESTIONS_PER_DAY = [22, 25, 20, 31, 37, 27, 23, 31, 37, 35, 40, 34, 45, 46] as const;
export const SAMPLE_STATS = {
  answeredWithSource: 412,
  notInDocuments: 41,
  questionsThisMonth: 453,
  topTopicShare: 38,
  topTopicCount: 172,
  documentsInUse: 7,
} as const;

// The laptop mockup draws the app at this size and scales it to fit.
export const APP_SCREEN = { width: 1280, height: 800 } as const;

export const FAQ_ITEMS = ["notInDocs", "files", "privacy", "website", "cost", "data"] as const;

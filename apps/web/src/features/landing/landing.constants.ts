import type { LandingMode } from "@/lib/env";

export const SECTION_IDS = {
  top: "top",
  features: "features",
  how: "how",
  pricing: "pricing",
  faq: "faq",
  waitlist: "waitlist",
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

// The waitlist's questions about cost and data give way to the demo's once
// the landing goes live, when the waitlist form is gone.
export const FAQ_ITEMS = {
  waitlist: ["notInDocs", "files", "privacy", "website", "cost", "data"],
  live: ["notInDocs", "files", "privacy", "website", "demoCost", "demoData"],
  pro: ["notInDocs", "files", "privacy", "website", "pay", "cancel", "demoCost", "demoData"],
} as const satisfies Record<LandingMode, readonly string[]>;

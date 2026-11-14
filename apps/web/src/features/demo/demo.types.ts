import type { components } from "@/lib/api/schema";
import type { DEMO_BUSINESS_SLUGS } from "./demo.constants";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type DemoOverview = components["schemas"]["DemoOut"];
export type DemoQuota = components["schemas"]["DailyQuotaOut"];
export type DemoAnswer = components["schemas"]["DemoAnswerOut"];

export type DemoBusinessSlug = (typeof DEMO_BUSINESS_SLUGS)[number];

// What the chat shows of a demo business: its texts, in the page's language.
export type DemoBusiness = {
  slug: DemoBusinessSlug;
  name: string;
  initials: string;
  // Under the chat's title: what it answers from.
  description: string;
  greeting: string;
  welcome: string;
  // The language its documents, and so its passages, are written in.
  documentsLanguage: string;
  suggestions: string[];
};

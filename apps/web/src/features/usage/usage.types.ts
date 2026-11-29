import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type Usage = components["schemas"]["UsageOut"];
export type MonthlyQuestions = components["schemas"]["MonthlyQuestionsOut"];
export type DayCount = components["schemas"]["DayCountOut"];
export type LimitLevel = components["schemas"]["LimitLevel"];

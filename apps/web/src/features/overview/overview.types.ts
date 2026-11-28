import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type Overview = components["schemas"]["OverviewOut"];
export type MonthlyQuestions = components["schemas"]["MonthlyQuestionsOut"];
export type DayCount = components["schemas"]["DayCountOut"];
export type Checklist = components["schemas"]["ChecklistOut"];
export type ResultCounts = components["schemas"]["ResultCountsOut"];
export type UncoveredGroup = components["schemas"]["GroupSummaryOut"];
export type LatestQuestion = components["schemas"]["LatestQuestionOut"];

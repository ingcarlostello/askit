import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type GroupList = components["schemas"]["GroupListOut"];
export type GroupSummary = components["schemas"]["GroupSummaryOut"];
export type OpenCounts = components["schemas"]["OpenCountsOut"];
export type HourCounts = components["schemas"]["HourCountsOut"];
export type HourCount = components["schemas"]["HourCountOut"];
// "Not in your documents" or "Off topic".
export type UncoveredList = components["schemas"]["RefusalKind"];
export type GroupStatus = components["schemas"]["GroupStatus"];
export type ResolvedBy = components["schemas"]["ResolvedBy"];
export type UncoveredChannel = components["schemas"]["UncoveredChannel"];

// The period's length in days, as the URL carries it.
export type Period = "7" | "30" | "90";

// What the section shows, from the URL (rules, 11): a list, its groups in a
// status, and the period they're counted over.
export type UncoveredView = { list: UncoveredList; status: GroupStatus; period: Period };

// A day of the period in the owner's time zone ("2026-11-27"), with its
// questions.
export type DayCount = { key: string; count: number };

// What a row says under its question (design 2h).
export type RowNote =
  | { kind: "askedAgain" }
  | { kind: "thresholdOnly" }
  | { kind: "resolved"; by: ResolvedBy; hits: number }
  | { kind: "dismissed"; on: Date };

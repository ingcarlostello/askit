import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type GroupList = components["schemas"]["GroupListOut"];
export type GroupSummary = components["schemas"]["GroupSummaryOut"];
export type OpenCounts = components["schemas"]["OpenCountsOut"];
export type HourCounts = components["schemas"]["HourCountsOut"];
export type HourCount = components["schemas"]["HourCountOut"];
export type Group = components["schemas"]["GroupOut"];
export type Faq = components["schemas"]["FaqOut"];
export type Wording = components["schemas"]["WordingOut"];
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

// What the detail of an open group says above its wordings (design 2h).
export type DetailNote =
  | { kind: "askedAgain"; after: ResolvedBy; on: Date }
  | { kind: "thresholdOnly"; canMove: boolean };

// What the owner does with a group besides answering it: dismiss, restore,
// mark as covered, reopen, or move to the other list.
export type StateChange = components["schemas"]["StateRequest"];

// Why an action on a group didn't happen: a key under uncovered.detail.errors.
// "changed": it no longer applies to the group as it is now; "gone": the group
// isn't there anymore.
export type GroupActionError = "changed" | "gone" | "signedOut" | "failed";

// "Answer it" (design 2h): its fields, their messages, and how saving went.
export type AnswerField = "question" | "answer";
export type AnswerFieldError =
  | "questionRequired"
  | "questionTooLong"
  | "questionInvalid"
  | "answerRequired"
  | "answerTooLong";
export type AnswerError =
  | { kind: GroupActionError }
  // The FAQ doesn't fit: what the documents use and the limit, in bytes.
  | { kind: "noRoom"; usedBytes: number; limitBytes: number };
export type AnswerState =
  | { status: "idle" }
  | { status: "saved" }
  | {
      status: "error";
      fieldErrors: Partial<Record<AnswerField, AnswerFieldError>>;
      formError?: AnswerError;
      // What the owner typed, so the form doesn't empty itself on error.
      values: { question: string; answer: string };
    };

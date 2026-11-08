import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type ConversationSummary = components["schemas"]["ConversationSummaryOut"];
export type ConversationChannel = components["schemas"]["ConversationChannel"];
export type AnswerFilter = components["schemas"]["AnswerFilter"];

// The list's filters, from the URL: none set lists every conversation.
export type ConversationFilters = { channel?: ConversationChannel; answer?: AnswerFilter };

// The conversations of one day in the owner's time zone, newest first.
export type DayGroup = {
  // Today and yesterday by name; older days by their date.
  day: "today" | "yesterday" | "earlier";
  // A moment of that day, to write its date.
  date: Date;
  // From another year: its date also says the year.
  isPastYear: boolean;
  conversations: ConversationSummary[];
};

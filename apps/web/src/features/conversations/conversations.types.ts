import type { components } from "@/lib/api/schema";
import type { DayName } from "@/utils/day.utils";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type ConversationSummary = components["schemas"]["ConversationSummaryOut"];
// A page of the list, with the cursor of the next one.
export type ConversationPage = components["schemas"]["ConversationListOut"];
export type Conversation = components["schemas"]["ConversationOut"];
export type Message = components["schemas"]["MessageOut"];
export type Citation = components["schemas"]["CitationOut"];
// Where a refused question went in Uncovered questions.
export type UncoveredNote = components["schemas"]["UncoveredNoteOut"];
export type ConversationChannel = components["schemas"]["ConversationChannel"];
export type AnswerFilter = components["schemas"]["AnswerFilter"];
// A language a question was answered in.
export type Language = components["schemas"]["Locale"];

// The list's filters, from the URL: none set lists every conversation.
export type ConversationFilters = { channel?: ConversationChannel; answer?: AnswerFilter };

// Which page of the list the URL shows: its filters and, past the first page,
// the cursor the page starts after.
export type ConversationListQuery = ConversationFilters & { before?: string };

// The conversations of one day in the owner's time zone, newest first.
export type DayGroup = {
  // Today and yesterday by name; older days by their date.
  day: DayName;
  // A moment of that day, to write its date.
  date: Date;
  // From another year: its date also says the year.
  isPastYear: boolean;
  conversations: ConversationSummary[];
};

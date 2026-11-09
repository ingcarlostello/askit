import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type TestAnswer = components["schemas"]["TestAnswerOut"];
export type Passage = components["schemas"]["PassageOut"];
export type PassageLocation = Passage["location"];
export type CallUsage = components["schemas"]["CallUsageOut"];
// With documents only, or also without them, side by side (design 2b).
export type AnswerMode = components["schemas"]["AnswerMode"];

// Why a question got no answer: a key under testBot.errors.
export type AskError = "signedOut" | "conversationLost" | "network" | "failed";

// One question of the test chat, asked in one mode, and what became of it.
type AskedQuestion = { id: string; question: string; mode: AnswerMode };

export type ChatTurn =
  | (AskedQuestion & { status: "pending" })
  | (AskedQuestion & { status: "answered"; answer: TestAnswer })
  | (AskedQuestion & { status: "failed"; error: AskError });

// What the sources panel shows: the passages of one answered question, with
// one of them open, or none ("See passages found").
export type SourcesSelection = { turnId: string; open: number | null };

// The panel's content, read from the question it shows.
export type SourcesView = {
  question: string;
  answerable: boolean;
  // Also answered without documents, which used none of these passages.
  isCompared: boolean;
  passages: Passage[];
  open: number | null;
};

export type ChatState = {
  // The stored conversation the next question continues; none before the
  // first answer, or after "New chat".
  conversationId: string | null;
  turns: ChatTurn[];
  // Nothing until a source is clicked, and again when the sheet is closed.
  sources: SourcesSelection | null;
};

import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type TestAnswer = components["schemas"]["TestAnswerOut"];
export type Passage = components["schemas"]["PassageOut"];
export type PassageLocation = Passage["location"];

// Why a question got no answer: a key under testBot.errors.
export type AskError = "signedOut" | "conversationLost" | "network" | "failed";

// One question of the test chat and what became of it.
export type ChatTurn =
  | { id: string; question: string; status: "pending" }
  | { id: string; question: string; status: "answered"; answer: TestAnswer }
  | { id: string; question: string; status: "failed"; error: AskError };

// What the sources panel shows: the passages of one answered question, with
// one of them open, or none ("See passages found").
export type SourcesSelection = { turnId: string; open: number | null };

// The panel's content, read from the question it shows.
export type SourcesView = {
  question: string;
  answerable: boolean;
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

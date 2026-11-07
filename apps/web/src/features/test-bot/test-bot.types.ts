import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type TestAnswer = components["schemas"]["TestAnswerOut"];
export type Passage = components["schemas"]["PassageOut"];
export type PassageLocation = Passage["location"];

// Why a question got no answer: a key under testBot.errors.
export type AskError = "signedOut" | "conversationLost" | "failed";

// One question of the test chat and what became of it.
export type ChatTurn =
  | { id: string; question: string; status: "pending" }
  | { id: string; question: string; status: "answered"; answer: TestAnswer }
  | { id: string; question: string; status: "failed"; error: AskError };

export type ChatState = {
  // The stored conversation the next question continues; none before the
  // first answer, or after "New chat".
  conversationId: string | null;
  turns: ChatTurn[];
};

import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type AnswerMode = components["schemas"]["AnswerMode"];
type RefusalKind = components["schemas"]["RefusalKind"];

// A passage the search found, as every chat gets it. Only Test my bot's
// passages have their relevance; the demo's don't (design 2c).
export type ChatPassage = components["schemas"]["DemoPassageOut"] & { relevance?: number };
export type PassageLocation = ChatPassage["location"];

// What every chat's answer has: Test my bot's and the demo's.
export type ChatAnswer = {
  conversation_id: string;
  answerable: boolean;
  refusal_kind: RefusalKind | null;
  answer: string;
  passages: ChatPassage[];
  // Test my bot only: the same question answered without documents.
  without_documents?: unknown;
};

// The questions left today, in the demo or Test my bot (plan, 10.3).
export type ChatQuota = components["schemas"]["DailyQuotaOut"];

// The messages namespace of a chat's texts: the same keys under each.
export type ChatNamespace = "testBot" | "demo" | "link";

// Values a chat's texts may use: the business's name, in the demo's texts
// and in Test my bot's off-topic hint.
export type ChatTextValues = Record<string, string>;

// Why a visitor's chat stops answering mid-chat: the link or the widget did
// (plan, 8.2), or in a widget, its session expired or its site left the list
// (8.3f2). The question shows as unanswered, and a card says why.
export type ClosingError = "unavailable" | "sessionExpired" | "siteNotAllowed";

// Why a question got no answer: a key under <namespace>.errors. The demo and
// Test my bot have a daily limit; the demo and the visitors' chats, a per-IP
// backup and the spam guard, whose question shows as not sent instead of as
// an error. Only the visitors' chats close (ClosingError).
export type AskError =
  | "signedOut"
  | "conversationLost"
  | "network"
  | "failed"
  | "limitReached"
  | "rateLimited"
  | "spamBlocked"
  | ClosingError;

// A question the spam guard turned away (plan, 10.3): not sent, not counted,
// and no more questions until `pausedUntil`, the API's UTC time.
export type SpamBlocked = { ok: false; error: "spamBlocked"; pausedUntil: string };

// One question of a chat, asked in one mode (the demo always asks with
// documents), and what became of it.
type AskedQuestion = { id: string; question: string; mode: AnswerMode };

export type ChatTurn<A extends ChatAnswer = ChatAnswer> =
  | (AskedQuestion & { status: "pending" })
  | (AskedQuestion & { status: "answered"; answer: A })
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
  passages: ChatPassage[];
  open: number | null;
};

export type ChatState<A extends ChatAnswer = ChatAnswer> = {
  // The stored conversation the next question continues; none before the
  // first answer, or after "New chat".
  conversationId: string | null;
  turns: ChatTurn<A>[];
  // Nothing until a source is clicked, and again when the sheet is closed.
  sources: SourcesSelection | null;
};

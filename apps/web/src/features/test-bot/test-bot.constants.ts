import type { AnswerMode } from "@/components/chat/chat.types";

// The API's answer modes, to check a question's; `satisfies` keeps them its own.
export const ANSWER_MODES = ["documents", "side_by_side"] as const satisfies readonly AnswerMode[];

// After the documents change, the API writes the suggested questions again
// with a model call (and one retry) before answering. They arrive after the
// chat, so waiting longer holds nothing up.
export const SUGGESTIONS_TIMEOUT_MS = 30_000;

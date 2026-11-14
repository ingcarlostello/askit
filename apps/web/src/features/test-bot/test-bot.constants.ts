import type { AnswerMode } from "@/components/chat/chat.types";

// The API's answer modes, to check a question's; `satisfies` keeps them its own.
export const ANSWER_MODES = ["documents", "side_by_side"] as const satisfies readonly AnswerMode[];

// An answer takes a search and a model call, with one retry if the model's
// reply is invalid (and twice that side by side): far longer than the API
// client's usual 10 seconds. The API stops at 50 and gives the question back,
// so a question the web gives up on never counts.
export const ANSWER_TIMEOUT_MS = 60_000;

// After the documents change, the API writes the suggested questions again
// with a model call (and one retry) before answering. They arrive after the
// chat, so waiting longer holds nothing up.
export const SUGGESTIONS_TIMEOUT_MS = 30_000;

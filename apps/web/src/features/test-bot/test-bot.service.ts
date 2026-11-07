import "server-only";
import { apiGet, apiPostAsOwner, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import { ANSWER_TIMEOUT_MS } from "./test-bot.constants";
import { askErrorKey } from "./test-bot.helpers";
import type { AskQuestionInput } from "./test-bot.schemas";
import type { AskError, TestAnswer } from "./test-bot.types";

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

// How many documents the assistant can answer with: only ready ones have
// passages. The session is checked again here, next to the data (ADR 0004).
export async function countReadyDocuments(): Promise<Result<number, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  const result = await apiGet("/documents", token);
  if (!result.ok) return result;
  return { ok: true, value: result.value.documents.filter(({ status }) => status === "ready").length };
}

// The owner's question, asked the way a customer would. The API answers from
// the business's documents and stores it in its test conversation.
export async function askTestQuestion(input: AskQuestionInput): Promise<Result<TestAnswer, AskError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: "signedOut" };
  const result = await apiPostAsOwner(
    "/chat/test",
    {
      question: input.question,
      locale: input.locale,
      conversation_id: input.conversationId,
      mode: "documents",
    },
    token,
    { timeoutMs: ANSWER_TIMEOUT_MS },
  );
  return result.ok ? result : { ok: false, error: askErrorKey(result.error.code) };
}

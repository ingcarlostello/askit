import "server-only";
import { hasLocale } from "next-intl";
import { ANSWER_TIMEOUT_MS } from "@/components/chat/chat.constants";
import type { AskError, ChatQuota } from "@/components/chat/chat.types";
import { routing } from "@/i18n/routing";
import { apiGet, apiPostAsOwner, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import { SUGGESTIONS_TIMEOUT_MS } from "./test-bot.constants";
import { testAskErrorKey } from "./test-bot.helpers";
import type { AskQuestionInput } from "./test-bot.schemas";
import type { TestAnswer } from "./test-bot.types";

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

// Up to four questions the owner's documents answer, in the dashboard's
// language, written by Askit (design 2b). Empty when there are none yet.
export async function listSuggestedQuestions(locale: string): Promise<Result<string[], ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  // The layout turns away any other locale: this only narrows its type.
  const language = hasLocale(routing.locales, locale) ? locale : routing.defaultLocale;
  const result = await apiGet(
    "/suggested-questions",
    token,
    { query: { locale: language } },
    { timeoutMs: SUGGESTIONS_TIMEOUT_MS },
  );
  return result.ok ? { ok: true, value: result.value.questions } : result;
}

// The test questions left today, and when they come back (plan, 10.3). Null
// if they couldn't be read: the chat still works, and the API still counts.
export async function getTestQuota(): Promise<ChatQuota | null> {
  const token = await getSessionToken();
  if (token === null) return null;
  const result = await apiGet("/chat/test/quota", token);
  return result.ok ? result.value : null;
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
      mode: input.mode,
    },
    token,
    { timeoutMs: ANSWER_TIMEOUT_MS },
  );
  return result.ok ? result : { ok: false, error: testAskErrorKey(result.error.code) };
}

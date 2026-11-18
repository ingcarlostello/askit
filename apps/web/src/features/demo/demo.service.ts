import "server-only";
import { ANSWER_TIMEOUT_MS } from "@/components/chat/chat.constants";
import { spamPauseEnd } from "@/components/chat/chat.helpers";
import type { AskError, SpamBlocked } from "@/components/chat/chat.types";
import { apiGet, apiPostAsVisitor, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import { demoAskErrorKey } from "./demo.helpers";
import type { AskDemoQuestionInput } from "./demo.schemas";
import type { DemoAnswer, DemoOverview } from "./demo.types";

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

// This environment's demo businesses, and the signed-in account's questions
// for today. The session is checked again here, next to the data (ADR 0004).
export async function getDemo(): Promise<Result<DemoOverview, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/demo", token);
}

// A visitor's question to a demo business. The API answers from that
// business's documents, counts the question against the account's day, and
// stores it in the business's demo conversations with no visitor data. Too
// many messages in a row pause the chat instead, until the API's time.
export async function askDemoQuestion(
  input: AskDemoQuestionInput,
  clientIp: string | undefined,
): Promise<Result<DemoAnswer, AskError> | SpamBlocked> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: "signedOut" };
  const result = await apiPostAsVisitor(
    "/chat/demo",
    {
      business: input.business,
      question: input.question,
      locale: input.locale,
      conversation_id: input.conversationId,
    },
    token,
    { clientIp, timeoutMs: ANSWER_TIMEOUT_MS },
  );
  if (result.ok) return result;
  const pausedUntil = spamPauseEnd(result.error);
  if (pausedUntil !== null) return { ok: false, error: "spamBlocked", pausedUntil };
  return { ok: false, error: demoAskErrorKey(result.error.code) };
}

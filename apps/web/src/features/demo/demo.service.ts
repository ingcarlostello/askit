import "server-only";
import type { AskError } from "@/components/chat/chat.types";
import { apiGet, apiPostAsVisitor, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import { ANSWER_TIMEOUT_MS } from "./demo.constants";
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
// stores it in the business's demo conversations with no visitor data.
export async function askDemoQuestion(
  input: AskDemoQuestionInput,
  clientIp: string | undefined,
): Promise<Result<DemoAnswer, AskError>> {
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
  return result.ok ? result : { ok: false, error: demoAskErrorKey(result.error.code) };
}

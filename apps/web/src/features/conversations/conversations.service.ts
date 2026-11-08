import "server-only";
import { apiGet, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import type { Conversation, ConversationFilters, ConversationSummary } from "./conversations.types";

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

// The business's most recent conversations, filtered as the URL says. The
// session is checked again here, next to the data (ADR 0004).
export async function listConversations(
  filters: ConversationFilters,
): Promise<Result<ConversationSummary[], ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  const result = await apiGet("/conversations", token, { query: filters });
  return result.ok ? { ok: true, value: result.value.conversations } : result;
}

// One conversation with its questions in order. The API answers
// CONVERSATION_NOT_FOUND for one that isn't the business's.
export async function getConversation(id: string): Promise<Result<Conversation, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/conversations/{conversation_id}", token, { params: { conversation_id: id } });
}

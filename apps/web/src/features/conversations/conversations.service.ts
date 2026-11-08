import "server-only";
import { apiGet, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import type { ConversationFilters, ConversationSummary } from "./conversations.types";

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

// The business's most recent conversations, filtered as the URL says. The
// session is checked again here, next to the data (ADR 0004).
export async function listConversations(
  filters: ConversationFilters,
): Promise<Result<ConversationSummary[], ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  const result = await apiGet("/conversations", token, filters);
  return result.ok ? { ok: true, value: result.value.conversations } : result;
}

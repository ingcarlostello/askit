import "server-only";
import { cache } from "react";
import { ANSWER_TIMEOUT_MS } from "@/components/chat/chat.constants";
import { spamPauseEnd } from "@/components/chat/chat.helpers";
import type { AskError, SpamBlocked } from "@/components/chat/chat.types";
import { apiGetAsServer, apiPostAsServer, type ApiError } from "@/lib/api/client";
import type { Result } from "@/lib/result.types";
import { linkAskErrorKey } from "./link.helpers";
import type { AskLinkQuestionInput } from "./link.schemas";
import type { LinkAnswer, LinkLocale, LinkPage } from "./link.types";

// A business's link page (design 2e), in the page's language: its name,
// greeting, suggested questions and channel. LINK_NOT_FOUND and
// CHAT_NOT_AVAILABLE come back as errors for the page to show. Read once per
// request, for the page's metadata and for the page.
export const getLink = cache(
  async (slug: string, locale: LinkLocale): Promise<Result<LinkPage, ApiError>> =>
    apiGetAsServer("/visitor/link/{slug}", { params: { slug }, query: { locale } }),
);

type Visitor = {
  // The visitor's IP, for the API's limits.
  clientIp: string | undefined;
  // The API's token for this visitor, if the page or the cookie has one.
  visitorToken: string | null;
};

// A visitor's question to a business's link. The API answers from that
// business's documents, counts it toward the business's month and stores it
// in its link chats, with no visitor data. Too many messages in a row pause
// the chat instead, until the API's time.
export async function askLinkQuestion(
  input: AskLinkQuestionInput,
  visitor: Visitor,
): Promise<Result<LinkAnswer, AskError> | SpamBlocked> {
  const result = await apiPostAsServer(
    "/visitor/link/{slug}/questions",
    {
      question: input.question,
      locale: input.locale,
      conversation_id: input.conversationId,
      visitor_token: visitor.visitorToken,
    },
    { params: { slug: input.slug }, clientIp: visitor.clientIp, timeoutMs: ANSWER_TIMEOUT_MS },
  );
  if (result.ok) return result;
  const pausedUntil = spamPauseEnd(result.error);
  if (pausedUntil !== null) return { ok: false, error: "spamBlocked", pausedUntil };
  return { ok: false, error: linkAskErrorKey(result.error.code) };
}

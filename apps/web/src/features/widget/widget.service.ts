import "server-only";
import { cache } from "react";
import { ANSWER_TIMEOUT_MS } from "@/components/chat/chat.constants";
import type { AskError, SpamBlocked } from "@/components/chat/chat.types";
import { visitorAskResult } from "@/components/visitor/visitor.helpers";
import type { VisitorAnswer, VisitorRequest } from "@/components/visitor/visitor.types";
import { apiGetAsServer, apiGetFileAsServer, apiPostAsServer, type ApiError } from "@/lib/api/client";
import type { Result } from "@/lib/result.types";
import { WIDGET_LOOKUP_TIMEOUT_MS } from "./widget.constants";
import type { AskWidgetQuestionInput } from "./widget.schemas";
import type { WidgetFrame, WidgetLocale, WidgetPage } from "./widget.types";

// The sites a widget's window may show on, for src/proxy.ts (ADR 0009): only
// while the widget answers, and with the proxy's short wait.
export async function getWidgetFrame(key: string): Promise<Result<WidgetFrame, ApiError>> {
  return apiGetAsServer(
    "/visitor/widget/{key}/frame",
    { params: { key } },
    { timeoutMs: WIDGET_LOOKUP_TIMEOUT_MS },
  );
}

// A business's logo, by its widget's key, at `version` (plan, 8.3c): the
// visitor's IP counts toward the API's per-IP limit, as on the link.
export async function getLogo(
  key: string,
  version: string | null,
  clientIp: string | undefined,
): Promise<Result<Response, ApiError>> {
  return apiGetFileAsServer(
    "/logos/{public_key}",
    { params: { public_key: key }, query: { v: version } },
    { clientIp },
  );
}

// A widget's window on `site` (design 2f): the link's page in the window's
// language, and the embed token its questions carry (8.3f). Read once per
// request, for the page's metadata and for the page.
export const getWidget = cache(
  async (key: string, locale: WidgetLocale, site: string): Promise<Result<WidgetPage, ApiError>> =>
    apiGetAsServer("/visitor/widget/{key}", { params: { key }, query: { locale, site } }),
);

// A visitor's question from a widget's window (plan, 8.3f2), in the link's
// order, with the window's embed token: the API checks it against the
// widget's current sites, and counts a refused one toward nothing. Too many
// messages in a row pause the chat instead, until the API's time.
export async function askWidgetQuestion(
  input: AskWidgetQuestionInput,
  visitor: VisitorRequest,
): Promise<Result<VisitorAnswer, AskError> | SpamBlocked> {
  const result = await apiPostAsServer(
    "/visitor/widget/{key}/questions",
    {
      question: input.question,
      locale: input.locale,
      conversation_id: input.conversationId,
      visitor_token: visitor.visitorToken,
      embed_token: input.embedToken,
    },
    { params: { key: input.key }, clientIp: visitor.clientIp, timeoutMs: ANSWER_TIMEOUT_MS },
  );
  return visitorAskResult(result);
}

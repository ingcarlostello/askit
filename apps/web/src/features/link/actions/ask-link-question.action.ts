"use server";

import { cookies, headers } from "next/headers";
import type { AskError, SpamBlocked } from "@/components/chat/chat.types";
import type { Result } from "@/lib/result.types";
import { getClientIp } from "@/utils/client-ip.utils";
import { VISITOR_COOKIE } from "../link.constants";
import { visitorCookie } from "../link.helpers";
import { askLinkQuestionSchema } from "../link.schemas";
import { askLinkQuestion } from "../link.service";
import type { LinkAnswer } from "../link.types";

// A visitor's question on a business's link. Everything comes from the
// browser, so it's checked here; the API checks the business, the spam guard
// and the limits. The one place the visitor cookie is set: the page's load
// never sets one (ADR 0008).
export async function askLinkQuestionAction(
  input: unknown,
): Promise<Result<LinkAnswer, AskError> | SpamBlocked> {
  const parsed = askLinkQuestionSchema.safeParse(input);
  if (!parsed.success) return { ok: false, error: "failed" };
  const cookieStore = await cookies();
  // The page's copy first: in the widget's frame, a browser may drop the cookie.
  const visitorToken = parsed.data.visitorToken ?? cookieStore.get(VISITOR_COOKIE)?.value ?? null;
  const result = await askLinkQuestion(parsed.data, {
    clientIp: getClientIp(await headers()),
    visitorToken,
  });
  if (result.ok) cookieStore.set(visitorCookie(result.value));
  return result;
}

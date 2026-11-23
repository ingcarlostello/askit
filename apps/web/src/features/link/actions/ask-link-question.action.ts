"use server";

import { cookies, headers } from "next/headers";
import type { AskError, SpamBlocked } from "@/components/chat/chat.types";
import { VISITOR_COOKIE } from "@/components/visitor/visitor.constants";
import { visitorCookieToSet } from "@/components/visitor/visitor.helpers";
import type { VisitorAnswer } from "@/components/visitor/visitor.types";
import type { Result } from "@/lib/result.types";
import { getClientIp } from "@/utils/client-ip.utils";
import { askLinkQuestionSchema } from "../link.schemas";
import { askLinkQuestion } from "../link.service";

// A visitor's question on a business's link, bound to the link's address by
// its page (`slug`, public, so it's checked like the rest). Everything comes
// from the browser, so it's checked here; the API checks the business, the
// spam guard and the limits. With the widget's, the one place the visitor
// cookie is set: the page's load never sets one (ADR 0008).
export async function askLinkQuestionAction(
  slug: string,
  question: unknown,
): Promise<Result<VisitorAnswer, AskError> | SpamBlocked> {
  const fields = typeof question === "object" && question !== null ? question : {};
  const parsed = askLinkQuestionSchema.safeParse({ ...fields, slug });
  if (!parsed.success) return { ok: false, error: "failed" };
  const cookieStore = await cookies();
  // The page's copy first: a browser may drop the cookie.
  const visitorToken = parsed.data.visitorToken ?? cookieStore.get(VISITOR_COOKIE)?.value ?? null;
  const result = await askLinkQuestion(parsed.data, {
    clientIp: getClientIp(await headers()),
    visitorToken,
  });
  // Only a new token: setting the cookie renders the page again (8.3k).
  const cookie = result.ok ? visitorCookieToSet(visitorToken, result.value) : null;
  if (cookie) cookieStore.set(cookie);
  return result;
}

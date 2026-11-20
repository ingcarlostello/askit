"use server";

import { cookies, headers } from "next/headers";
import type { AskError, SpamBlocked } from "@/components/chat/chat.types";
import { VISITOR_COOKIE } from "@/components/visitor/visitor.constants";
import { visitorCookie } from "@/components/visitor/visitor.helpers";
import type { VisitorAnswer } from "@/components/visitor/visitor.types";
import type { Result } from "@/lib/result.types";
import { getClientIp } from "@/utils/client-ip.utils";
import { askWidgetQuestionSchema } from "../widget.schemas";
import { askWidgetQuestion } from "../widget.service";

// A visitor's question in a business's widget (plan, 8.3f2). Everything comes
// from the browser, so it's checked here; the API checks the embed token, the
// business, the spam guard and the limits. Like the link's, it sets the
// visitor cookie, which a browser may drop inside another site's frame.
export async function askWidgetQuestionAction(
  input: unknown,
): Promise<Result<VisitorAnswer, AskError> | SpamBlocked> {
  const parsed = askWidgetQuestionSchema.safeParse(input);
  if (!parsed.success) return { ok: false, error: "failed" };
  const cookieStore = await cookies();
  // The page's copy first: a browser may drop the cookie.
  const visitorToken = parsed.data.visitorToken ?? cookieStore.get(VISITOR_COOKIE)?.value ?? null;
  const result = await askWidgetQuestion(parsed.data, {
    clientIp: getClientIp(await headers()),
    visitorToken,
  });
  if (result.ok) cookieStore.set(visitorCookie(result.value));
  return result;
}

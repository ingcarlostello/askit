"use server";

import { headers } from "next/headers";
import type { AskError, SpamBlocked } from "@/components/chat/chat.types";
import type { Result } from "@/lib/result.types";
import { getClientIp } from "@/utils/client-ip.utils";
import { askDemoQuestionSchema } from "../demo.schemas";
import { askDemoQuestion } from "../demo.service";
import type { DemoAnswer } from "../demo.types";

// A visitor's question in the demo. Everything comes from the browser, so it
// is checked here; the API checks the session, the business, the spam guard
// and the day's limit.
export async function askDemoQuestionAction(input: unknown): Promise<Result<DemoAnswer, AskError> | SpamBlocked> {
  const parsed = askDemoQuestionSchema.safeParse(input);
  if (!parsed.success) return { ok: false, error: "failed" };
  // The API's per-IP backup only sees our server unless we pass the visitor's IP on.
  return askDemoQuestion(parsed.data, getClientIp(await headers()));
}

"use server";

import type { AskError } from "@/components/chat/chat.types";
import type { Result } from "@/lib/result.types";
import { askQuestionSchema } from "../test-bot.schemas";
import { askTestQuestion } from "../test-bot.service";
import type { TestAnswer } from "../test-bot.types";

// A question in Test my bot. Everything comes from the browser, so it is
// checked here; the API only continues a conversation of the owner's business.
export async function askTestQuestionAction(input: unknown): Promise<Result<TestAnswer, AskError>> {
  const parsed = askQuestionSchema.safeParse(input);
  if (!parsed.success) return { ok: false, error: "failed" };
  return askTestQuestion(parsed.data);
}

import { z } from "zod";
import { routing } from "@/i18n/routing";
import { QUESTION_MAX_LENGTH } from "./test-bot.constants";

// The same rules as the API's TestQuestionRequest, checked before calling it.
export const askQuestionSchema = z.object({
  question: z.string().trim().min(1).max(QUESTION_MAX_LENGTH),
  // The dashboard's language: the refusal's when the question's is unknown.
  locale: z.enum(routing.locales),
  conversationId: z.uuid().nullable(),
});

export type AskQuestionInput = z.infer<typeof askQuestionSchema>;

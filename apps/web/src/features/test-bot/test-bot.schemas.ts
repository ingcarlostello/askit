import { z } from "zod";
import { QUESTION_MAX_LENGTH } from "@/components/chat/chat.constants";
import { routing } from "@/i18n/routing";
import { ANSWER_MODES } from "./test-bot.constants";

// The same rules as the API's TestQuestionRequest, checked before calling it.
export const askQuestionSchema = z.object({
  question: z.string().trim().min(1).max(QUESTION_MAX_LENGTH),
  // The dashboard's language: the refusal's when the question's is unknown.
  locale: z.enum(routing.locales),
  conversationId: z.uuid().nullable(),
  // "side_by_side" also answers without documents, to compare (design 2b).
  mode: z.enum(ANSWER_MODES),
});

export type AskQuestionInput = z.infer<typeof askQuestionSchema>;

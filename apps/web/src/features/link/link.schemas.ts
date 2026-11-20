import { z } from "zod";
import { QUESTION_MAX_LENGTH } from "@/components/chat/chat.constants";
import { VISITOR_TOKEN_MAX_LENGTH } from "@/components/visitor/visitor.constants";
import { routing } from "@/i18n/routing";
import { PUBLIC_SLUG_MAX_LENGTH, PUBLIC_SLUG_MIN_LENGTH, PUBLIC_SLUG_PATTERN } from "@/lib/site.constants";

// The same rules as the API's LinkQuestionRequest, checked before calling it.
export const askLinkQuestionSchema = z.object({
  slug: z.string().min(PUBLIC_SLUG_MIN_LENGTH).max(PUBLIC_SLUG_MAX_LENGTH).regex(PUBLIC_SLUG_PATTERN),
  question: z.string().trim().min(1).max(QUESTION_MAX_LENGTH),
  // The page's language: the refusal's when the question's is unknown.
  locale: z.enum(routing.locales),
  conversationId: z.uuid().nullable(),
  // The page's copy of the visitor token; without it, the cookie's.
  visitorToken: z.string().max(VISITOR_TOKEN_MAX_LENGTH).nullable(),
});

export type AskLinkQuestionInput = z.infer<typeof askLinkQuestionSchema>;

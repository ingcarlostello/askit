import { z } from "zod";
import { QUESTION_MAX_LENGTH } from "@/components/chat/chat.constants";
import { routing } from "@/i18n/routing";
import { DEMO_BUSINESS_SLUGS } from "./demo.constants";

// The same rules as the API's DemoQuestionRequest, checked before calling it.
export const askDemoQuestionSchema = z.object({
  business: z.enum(DEMO_BUSINESS_SLUGS),
  question: z.string().trim().min(1).max(QUESTION_MAX_LENGTH),
  // The page's language: the refusal's when the question's is unknown.
  locale: z.enum(routing.locales),
  conversationId: z.uuid().nullable(),
});

export type AskDemoQuestionInput = z.infer<typeof askDemoQuestionSchema>;

// A chat's URL: ?q= a suggested question picked on the businesses' page.
export const demoChatSearchSchema = z.object({
  q: z.string().optional().catch(undefined),
});

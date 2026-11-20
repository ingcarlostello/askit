import { z } from "zod";
import { QUESTION_MAX_LENGTH } from "@/components/chat/chat.constants";
import { VISITOR_TOKEN_MAX_LENGTH } from "@/components/visitor/visitor.constants";
import { routing } from "@/i18n/routing";
import {
  EMBED_TOKEN_MAX_LENGTH,
  LOADER_MESSAGES,
  WIDGET_KEY_PATTERN,
  WIDGET_MESSAGE_SOURCE,
} from "./widget.constants";

// The same rules as the API's WidgetQuestionRequest, checked before calling it.
export const askWidgetQuestionSchema = z.object({
  key: z.string().regex(WIDGET_KEY_PATTERN),
  question: z.string().trim().min(1).max(QUESTION_MAX_LENGTH),
  // The window's language: the refusal's when the question's is unknown.
  locale: z.enum(routing.locales),
  conversationId: z.uuid().nullable(),
  // The page's copy of the visitor token; without it, the cookie's.
  visitorToken: z.string().max(VISITOR_TOKEN_MAX_LENGTH).nullable(),
  // The window's embed token (ADR 0009), which the API checks.
  embedToken: z.string().min(1).max(EMBED_TOKEN_MAX_LENGTH),
});

export type AskWidgetQuestionInput = z.infer<typeof askWidgetQuestionSchema>;

// A message from the page around a widget's window: only its loader's.
export const loaderMessageSchema = z.object({
  source: z.literal(WIDGET_MESSAGE_SOURCE),
  type: z.enum(LOADER_MESSAGES),
});

import { z } from "zod";
import { ANSWER_FILTERS, CONVERSATION_CHANNELS } from "./conversations.constants";

// The list's filters in the URL (rules, 11), checked at the boundary: a value
// the list doesn't know is ignored, as if it weren't there.
export const conversationFiltersSchema = z.object({
  channel: z.enum(CONVERSATION_CHANNELS).optional().catch(undefined),
  answer: z.enum(ANSWER_FILTERS).optional().catch(undefined),
});

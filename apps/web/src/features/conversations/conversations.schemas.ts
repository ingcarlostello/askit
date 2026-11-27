import { z } from "zod";
import { ANSWER_FILTERS, CONVERSATION_CHANNELS, CONVERSATIONS_CURSOR_PATTERN } from "./conversations.constants";

// The list's filters in the URL (rules, 11), checked at the boundary: a value
// the list doesn't know is ignored, as if it weren't there.
export const conversationFiltersSchema = z.object({
  channel: z.enum(CONVERSATION_CHANNELS).optional().catch(undefined),
  answer: z.enum(ANSWER_FILTERS).optional().catch(undefined),
});

// The conversation open in the detail (?conversation=), apart from the
// filters: changing a filter closes it. Anything but an id is ignored.
export const chosenConversationSchema = z.uuid().optional().catch(undefined);

// The page past the first one (?before=), apart from the filters: changing a
// filter goes back to the first page. Anything but a cursor is ignored.
export const conversationsCursorSchema = z.string().regex(CONVERSATIONS_CURSOR_PATTERN).optional().catch(undefined);

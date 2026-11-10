import type { AppIconName } from "@/components/ui";
import type { AnswerFilter, ConversationChannel } from "./conversations.types";

// The API's channels and answer filters; `satisfies` keeps them its own. Only
// test chats exist until the demo (Phase 7) and the widget and link (Phase 8).
export const CONVERSATION_CHANNELS = ["test"] as const satisfies readonly ConversationChannel[];
export const ANSWER_FILTERS = ["answered", "not_documented", "off_topic"] as const satisfies readonly AnswerFilter[];

// Each filter's label under conversations.filters.answers.
export const ANSWER_FILTER_LABELS = {
  answered: "answered",
  not_documented: "notDocumented",
  off_topic: "offTopic",
} as const satisfies Record<AnswerFilter, string>;

export const CHANNEL_ICONS: Record<ConversationChannel, AppIconName> = { test: "test" };

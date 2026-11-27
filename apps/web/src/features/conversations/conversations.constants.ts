import type { AppIconName } from "@/components/ui";
import type { AnswerFilter, ConversationChannel } from "./conversations.types";

// The API's channels and answer filters; `satisfies` keeps them its own. Test
// chats, the public demo's, the public link's (8.2) and the widget's (8.3).
export const CONVERSATION_CHANNELS = [
  "test",
  "demo",
  "link",
  "widget",
] as const satisfies readonly ConversationChannel[];
export const ANSWER_FILTERS = ["answered", "not_documented", "off_topic"] as const satisfies readonly AnswerFilter[];

// Each filter's label under conversations.filters.answers.
export const ANSWER_FILTER_LABELS = {
  answered: "answered",
  not_documented: "notDocumented",
  off_topic: "offTopic",
} as const satisfies Record<AnswerFilter, string>;

// The API's cursor of a page (conversations/constants.py): a time in
// microseconds and a conversation's id.
export const CONVERSATIONS_CURSOR_PATTERN = /^[0-9]{1,17}_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

export const CHANNEL_ICONS: Record<ConversationChannel, AppIconName> = {
  test: "test",
  demo: "conversations",
  link: "link",
  widget: "website",
};

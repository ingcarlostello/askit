import type { AppIconName } from "@/components/ui";
import type { AnswerFilter, ConversationChannel } from "./conversations.types";

// The API's channels and answer filters; `satisfies` keeps them its own. Only
// test chats exist until the demo (Phase 7) and the widget and link (Phase 8);
// the two kinds of refusal come apart in Phase 6.
export const CONVERSATION_CHANNELS = ["test"] as const satisfies readonly ConversationChannel[];
export const ANSWER_FILTERS = ["answered", "refused"] as const satisfies readonly AnswerFilter[];

export const CHANNEL_ICONS: Record<ConversationChannel, AppIconName> = { test: "test" };

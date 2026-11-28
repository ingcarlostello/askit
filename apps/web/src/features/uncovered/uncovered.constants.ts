import type { AppIconName, Status } from "@/components/ui";
import type { Faq, GroupStatus, Period, UncoveredChannel, UncoveredList, UncoveredView } from "./uncovered.types";

// The API's lists, statuses and channels; `satisfies` keeps them its own. The
// channels in the order a row shows them.
export const UNCOVERED_LISTS = ["not_documented", "off_topic"] as const satisfies readonly UncoveredList[];
export const GROUP_STATUSES = ["open", "resolved", "dismissed"] as const satisfies readonly GroupStatus[];
export const UNCOVERED_CHANNELS = ["link", "widget", "demo"] as const satisfies readonly UncoveredChannel[];
// The period's choices (design 2h).
export const PERIODS = ["7", "30", "90"] as const satisfies readonly Period[];

// The section's own address shows this: the open groups not in the documents,
// over the last 30 days.
export const DEFAULT_VIEW = {
  list: "not_documented",
  status: "open",
  period: "30",
} as const satisfies UncoveredView;

// Each list's label under uncovered.lists.
export const LIST_LABELS = {
  not_documented: "notDocumented",
  off_topic: "offTopic",
} as const satisfies Record<UncoveredList, string>;

export const CHANNEL_ICONS: Record<UncoveredChannel, AppIconName> = {
  link: "link",
  widget: "website",
  demo: "conversations",
};

// The wordings a group's detail shows before "Show N more" (design 2h).
export const WORDINGS_SHOWN = 4;

// "Answer it", as the API takes it (apps/api, uncovered/constants.py): the
// question on one line, and the FAQ named after it, cut to a pasted text's
// title.
export const ANSWER_QUESTION_MAX_CHARS = 1000;
export const ANSWER_MAX_CHARS = 10_000;
export const FAQ_TITLE_PREFIX = "FAQ · ";
export const FAQ_TITLE_MAX_LENGTH = 120;

// As the API counts storage: 1 MB = 1,048,576 bytes (plan, 10.3).
export const BYTES_PER_MB = 1024 * 1024;

// The FAQ's status as Documents shows it: queued and processing share the grey
// dot, and their words.
export const FAQ_BADGES = {
  pending: "processing",
  processing: "processing",
  ready: "ready",
  error: "error",
} as const satisfies Record<Faq["status"], Status>;

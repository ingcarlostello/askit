import type { AppIconName } from "@/components/ui";
import type { GroupStatus, Period, UncoveredChannel, UncoveredList, UncoveredView } from "./uncovered.types";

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

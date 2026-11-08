import type { ConversationFilters, ConversationSummary, DayGroup } from "./conversations.types";

// A moment's calendar day in a time zone, as "2026-11-07".
function dayKey(date: Date, timeZone: string): string {
  const parts = new Intl.DateTimeFormat("en", {
    timeZone,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(date);
  const part = (type: Intl.DateTimeFormatPartTypes) => parts.find((p) => p.type === type)?.value;
  return `${part("year")}-${part("month")}-${part("day")}`;
}

// The calendar day before a day key, counted on the calendar, not in hours,
// so a day with a clock change doesn't skip one.
function dayBefore(key: string): string {
  const [year, month, day] = key.split("-").map(Number);
  return new Date(Date.UTC(year, month - 1, day - 1)).toISOString().slice(0, 10);
}

// The conversations, newest first, by the day of their last message in the
// owner's time zone (rules, 14). "now" comes in, so this stays testable.
export function groupByDay(
  conversations: ConversationSummary[],
  { timeZone, now }: { timeZone: string; now: Date },
): DayGroup[] {
  const today = dayKey(now, timeZone);
  const yesterday = dayBefore(today);
  const groups: DayGroup[] = [];
  let lastKey: string | null = null;

  for (const conversation of conversations) {
    const date = new Date(conversation.updated_at);
    const key = dayKey(date, timeZone);
    const last = groups.at(-1);
    if (last && key === lastKey) {
      last.conversations.push(conversation);
      continue;
    }
    lastKey = key;
    groups.push({
      day: key === today ? "today" : key === yesterday ? "yesterday" : "earlier",
      date,
      isPastYear: key.slice(0, 4) !== today.slice(0, 4),
      conversations: [conversation],
    });
  }
  return groups;
}

// The filters that are set, for the URL's query.
export function filtersQuery(filters: ConversationFilters): ConversationFilters {
  return Object.fromEntries(Object.entries(filters).filter(([, value]) => value !== undefined));
}

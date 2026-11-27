import type { ConversationListQuery, ConversationSummary, DayGroup, Language } from "./conversations.types";

// The owner's time zone and the current moment. "now" comes in, so the
// helpers stay testable (rules, 9).
type Clock = { timeZone: string; now: Date };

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

// How to name a moment's day in the owner's time zone (rules, 14): today,
// yesterday, or by its date, with the year when it's another one.
export function dayOf(date: Date, { timeZone, now }: Clock): Pick<DayGroup, "day" | "isPastYear"> {
  const today = dayKey(now, timeZone);
  const key = dayKey(date, timeZone);
  return {
    day: key === today ? "today" : key === dayBefore(today) ? "yesterday" : "earlier",
    isPastYear: key.slice(0, 4) !== today.slice(0, 4),
  };
}

// The conversations, newest first, by the day of their last message.
export function groupByDay(conversations: ConversationSummary[], clock: Clock): DayGroup[] {
  const groups: DayGroup[] = [];
  let lastKey: string | null = null;

  for (const conversation of conversations) {
    const date = new Date(conversation.updated_at);
    const key = dayKey(date, clock.timeZone);
    const last = groups.at(-1);
    if (last && key === lastKey) {
      last.conversations.push(conversation);
      continue;
    }
    lastKey = key;
    groups.push({ ...dayOf(date, clock), date, conversations: [conversation] });
  }
  return groups;
}

// The list's filters and page that are set, for the URL's query.
export function listQuery(query: ConversationListQuery): ConversationListQuery {
  return Object.fromEntries(Object.entries(query).filter(([, value]) => value !== undefined));
}

// The list as the query says: its filters and its page.
export function listHref(query: ConversationListQuery) {
  return { pathname: "/conversations", query: listQuery(query) };
}

// A conversation opened in the detail, keeping the list's filters and page.
export function conversationHref(query: ConversationListQuery, id: string) {
  return { pathname: "/conversations", query: { ...listQuery(query), conversation: id } };
}

// The languages a conversation's questions were answered in, each once.
export function messageLanguages(messages: { language: Language }[]): Language[] {
  return [...new Set(messages.map(({ language }) => language))];
}

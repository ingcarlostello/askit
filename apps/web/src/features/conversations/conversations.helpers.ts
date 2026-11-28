import { type Clock, dayKey, dayOf } from "@/utils/day.utils";
import type {
  ConversationListQuery,
  ConversationSummary,
  DayGroup,
  Language,
  UncoveredNote,
} from "./conversations.types";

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

// A refused question's group, open in Uncovered questions beside its own list
// and status (plan, 8.5d3), so its row shows there too.
export function uncoveredHref({ group_id, kind, status }: UncoveredNote) {
  return { pathname: "/uncovered", query: { list: kind, status, group: group_id } };
}

// The languages a conversation's questions were answered in, each once.
export function messageLanguages(messages: { language: Language }[]): Language[] {
  return [...new Set(messages.map(({ language }) => language))];
}

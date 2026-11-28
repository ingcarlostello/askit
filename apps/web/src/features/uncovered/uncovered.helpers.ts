import type { ApiError } from "@/lib/api/errors";
import { PRO_PLAN } from "@/lib/plan.constants";
import { type Clock, dayBefore, dayKey } from "@/utils/day.utils";
import { BYTES_PER_MB, DEFAULT_VIEW, FAQ_TITLE_MAX_LENGTH, FAQ_TITLE_PREFIX } from "./uncovered.constants";
import type {
  AnswerError,
  DayCount,
  DetailNote,
  Group,
  GroupActionError,
  GroupStatus,
  GroupSummary,
  HourCount,
  RowNote,
  UncoveredView,
} from "./uncovered.types";

// The view's query for the URL: only what isn't the default, so the section's
// own address stays plain.
export function viewQuery(view: UncoveredView): Partial<UncoveredView> {
  const query: Partial<UncoveredView> = {};
  if (view.list !== DEFAULT_VIEW.list) query.list = view.list;
  if (view.status !== DEFAULT_VIEW.status) query.status = view.status;
  if (view.period !== DEFAULT_VIEW.period) query.period = view.period;
  return query;
}

// The view, and with `group` that group open in the detail beside its list.
export function viewHref(view: UncoveredView, group?: string) {
  const query = viewQuery(view);
  return { pathname: "/uncovered", query: group === undefined ? query : { ...query, group } };
}

// How far a zone's clock is ahead of UTC at a moment, in milliseconds.
function zoneOffset(date: Date, timeZone: string): number {
  const parts = new Intl.DateTimeFormat("en", {
    timeZone,
    hourCycle: "h23",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  }).formatToParts(date);
  const part = (type: Intl.DateTimeFormatPartTypes) => Number(parts.find((p) => p.type === type)?.value);
  const wall = Date.UTC(part("year"), part("month") - 1, part("day"), part("hour"), part("minute"), part("second"));
  return wall - Math.floor(date.getTime() / 1000) * 1000;
}

// The first instant of a calendar day ("2026-11-07") in a time zone. The
// offset is read at UTC's midnight, then again at the result, for a clock
// change near midnight; where midnight never comes, the day starts at the
// first instant that is in it.
export function dayStart(key: string, timeZone: string): Date {
  const [year, month, day] = key.split("-").map(Number);
  const midnight = Date.UTC(year, month - 1, day);
  const first = new Date(midnight - zoneOffset(new Date(midnight), timeZone));
  const second = new Date(midnight - zoneOffset(first, timeZone));
  return dayKey(second, timeZone) === key ? second : first;
}

// When a period of `days` starts: the owner's first local day of it, today
// counted, so the list and the map count the same days (plan, 8.5b1).
export function periodStart(days: number, { timeZone, now }: Clock): Date {
  return dayStart(dayBefore(dayKey(now, timeZone), days - 1), timeZone);
}

// The period's days in the owner's time zone, oldest first and today last,
// each with its questions: the API's UTC hours added into local days. An hour
// counts on the day it starts in, exact in every zone a whole number of hours
// from UTC.
export function dailyCounts(hours: HourCount[], days: number, { timeZone, now }: Clock): DayCount[] {
  const today = dayKey(now, timeZone);
  const counts = new Map<string, number>();
  for (let back = days - 1; back >= 0; back -= 1) counts.set(dayBefore(today, back), 0);
  for (const { hour, count } of hours) {
    const key = dayKey(new Date(hour), timeZone);
    const current = counts.get(key);
    if (current !== undefined) counts.set(key, current + count);
  }
  return [...counts].map(([key, count]) => ({ key, count }));
}

// What a row of a list in `status` says under its question (design 2h): a
// refusal reopened it, or only the threshold refused it; how it was resolved;
// or when it was dismissed.
export function rowNote(group: GroupSummary, status: GroupStatus): RowNote | null {
  if (status === "dismissed") return { kind: "dismissed", on: new Date(group.status_changed_at) };
  if (status === "resolved") {
    return group.resolved_by === null ? null : { kind: "resolved", by: group.resolved_by, hits: group.hits_since_resolved };
  }
  if (group.is_asked_again) return { kind: "askedAgain" };
  return group.is_threshold_only ? { kind: "thresholdOnly" } : null;
}

// What the detail of an open group says above its wordings (design 2h), as
// its row does: when a refusal reopened it and how it had been resolved; or
// that only the threshold refused it, and whether it can go to the other list.
export function detailNote(group: Group): DetailNote | null {
  if (group.status !== "open") return null;
  if (group.is_asked_again && group.resolved_by !== null) {
    return { kind: "askedAgain", after: group.resolved_by, on: new Date(group.status_changed_at) };
  }
  return group.is_threshold_only ? { kind: "thresholdOnly", canMove: group.kind === "off_topic" } : null;
}

// The FAQ's name as the API gives it: "FAQ · " and the question, cut with an
// ellipsis to fit a pasted text's title (apps/api, uncovered/helpers.py).
export function faqTitle(question: string): string {
  const title = FAQ_TITLE_PREFIX + question.trim();
  if (title.length <= FAQ_TITLE_MAX_LENGTH) return title;
  return `${title.slice(0, FAQ_TITLE_MAX_LENGTH - 1).trimEnd()}…`;
}

// Why an action on a group didn't happen, from the API's error code. The web's
// server calls the API, so even a network error is on Askit's side: "failed".
export function groupActionError(code: string): GroupActionError {
  if (code === "UNCOVERED_GROUP_CHANGED") return "changed";
  if (code === "UNCOVERED_GROUP_NOT_FOUND") return "gone";
  if (code === "UNAUTHORIZED") return "signedOut";
  return "failed";
}

// Why "Answer it" didn't save: as any action, or the FAQ doesn't fit, with
// what the documents use and the limit when the API sends them.
export function answerError({ code, params }: ApiError): AnswerError {
  if (code !== "STORAGE_LIMIT_REACHED") return { kind: groupActionError(code) };
  const limitBytes = typeof params?.limit_bytes === "number" ? params.limit_bytes : PRO_PLAN.storageMb * BYTES_PER_MB;
  const usedBytes = typeof params?.used_bytes === "number" ? params.used_bytes : limitBytes;
  return { kind: "noRoom", usedBytes, limitBytes };
}

// Bytes in MB with one decimal, as the storage message says them.
export function megabytes(bytes: number): number {
  return Math.round((bytes / BYTES_PER_MB) * 10) / 10;
}

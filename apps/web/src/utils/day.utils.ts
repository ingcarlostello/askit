// The owner's time zone and the current moment. "now" comes in, so the
// helpers stay testable (rules, 9).
export type Clock = { timeZone: string; now: Date };

// How a moment's day is named: today and yesterday by name, older days by
// their date.
export type DayName = "today" | "yesterday" | "earlier";

// A moment's calendar day in a time zone, as "2026-11-07".
export function dayKey(date: Date, timeZone: string): string {
  const parts = new Intl.DateTimeFormat("en", {
    timeZone,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(date);
  const part = (type: Intl.DateTimeFormatPartTypes) => parts.find((p) => p.type === type)?.value;
  return `${part("year")}-${part("month")}-${part("day")}`;
}

// The calendar day `days` before a day key, counted on the calendar, not in
// hours, so a day with a clock change doesn't skip one.
export function dayBefore(key: string, days = 1): string {
  const [year, month, day] = key.split("-").map(Number);
  return new Date(Date.UTC(year, month - 1, day - days)).toISOString().slice(0, 10);
}

// How to name a moment's day in the owner's time zone (rules, 14): today,
// yesterday, or by its date, with the year when it's another one.
export function dayOf(date: Date, { timeZone, now }: Clock): { day: DayName; isPastYear: boolean } {
  const today = dayKey(now, timeZone);
  const key = dayKey(date, timeZone);
  return {
    day: key === today ? "today" : key === dayBefore(today) ? "yesterday" : "earlier",
    isPastYear: key.slice(0, 4) !== today.slice(0, 4),
  };
}

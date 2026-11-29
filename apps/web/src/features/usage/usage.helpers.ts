import { NEAR_LIMIT_PERCENT } from "./usage.constants";
import type { DayCount, LimitLevel } from "./usage.types";

// The first count at 80 % of a limit or more, as the API counts it.
export function nearThreshold(limit: number): number {
  return Math.ceil((limit * NEAR_LIMIT_PERCENT) / 100);
}

// How close a meter is to its limit (design 2i): the same rule the API uses
// for the period's questions, also for the space and Test my bot's day.
export function meterLevel(used: number, limit: number): LimitLevel | null {
  if (limit <= 0) return null;
  if (used >= limit) return "reached";
  return used >= nearThreshold(limit) ? "near" : null;
}

// A part's share of a whole; none of nothing.
export function shareOf(part: number, whole: number): number | null {
  return whole > 0 ? part / whole : null;
}

// Each day of the period as the questions so far (design 2i): today hatched,
// and the days to come empty. Days are "2026-11-28" keys, so they compare as
// text.
export function cumulativeBars(days: DayCount[], today: string) {
  let soFar = 0;
  return days.map(({ day, questions }) => {
    soFar += questions;
    return { key: day, value: soFar, isHighlighted: day === today, isPending: day > today };
  });
}

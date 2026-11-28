import { CHECKLIST_STEPS } from "./overview.constants";
import type { Checklist, DayCount, ResultCounts } from "./overview.types";

// How many setup steps are done; the checklist leaves Overview once all are
// (design 2i).
export function checklistProgress(checklist: Checklist): { done: number; total: number } {
  const done = CHECKLIST_STEPS.filter((step) => checklist[step.field]).length;
  return { done, total: CHECKLIST_STEPS.length };
}

// The share of the period's customer questions answered with a source; none
// before the first question.
export function answeredShare(results: ResultCounts): number | null {
  const total = results.answered + results.not_documented + results.off_topic;
  return total === 0 ? null : results.answered / total;
}

// Each day of the period as a bar (design 2i): today hatched, and the days
// still to come empty. Days are "2026-11-28" keys, so they compare as text.
export function periodBars(days: DayCount[], today: string) {
  return days.map(({ day, questions }) => ({
    key: day,
    value: questions,
    isHighlighted: day === today,
    isPending: day > today,
  }));
}

// The days the ticks name: the period's first, middle and last.
export function tickDays(days: DayCount[]): string[] {
  if (days.length === 0) return [];
  return [days[0].day, days[Math.floor((days.length - 1) / 2)].day, days[days.length - 1].day];
}

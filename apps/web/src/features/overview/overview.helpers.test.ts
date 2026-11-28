import { describe, expect, it } from "vitest";
import { answeredShare, checklistProgress, periodBars, tickDays } from "./overview.helpers";

const NOTHING_DONE = {
  has_ready_document: false,
  has_name_and_greeting: false,
  has_contact: false,
  has_tested: false,
  is_shared: false,
};

describe("checklistProgress", () => {
  it("counts the steps done out of five", () => {
    expect(checklistProgress(NOTHING_DONE)).toEqual({ done: 0, total: 5 });
    expect(checklistProgress({ ...NOTHING_DONE, has_ready_document: true, is_shared: true })).toEqual({
      done: 2,
      total: 5,
    });
  });
});

describe("answeredShare", () => {
  it("is the share answered with a source of the period's customer questions", () => {
    expect(answeredShare({ answered: 3, not_documented: 1, off_topic: 0 })).toBe(0.75);
  });

  it("has none before the first question", () => {
    expect(answeredShare({ answered: 0, not_documented: 0, off_topic: 0 })).toBeNull();
  });
});

describe("periodBars", () => {
  const days = [
    { day: "2026-11-27", questions: 2 },
    { day: "2026-11-28", questions: 5 },
    { day: "2026-11-29", questions: 0 },
    { day: "2026-11-30", questions: 0 },
  ];

  it("hatches today and leaves the days to come empty", () => {
    expect(periodBars(days, "2026-11-28")).toEqual([
      { key: "2026-11-27", value: 2, isHighlighted: false, isPending: false },
      { key: "2026-11-28", value: 5, isHighlighted: true, isPending: false },
      { key: "2026-11-29", value: 0, isHighlighted: false, isPending: true },
      { key: "2026-11-30", value: 0, isHighlighted: false, isPending: true },
    ]);
  });

  it("compares days across a month and a year", () => {
    const bars = periodBars([{ day: "2026-12-31", questions: 1 }, { day: "2027-01-01", questions: 0 }], "2026-12-31");
    expect(bars.map((bar) => bar.isPending)).toEqual([false, true]);
  });
});

describe("tickDays", () => {
  it("names the period's first, middle and last days", () => {
    const days = ["2026-10-31", "2026-11-01", "2026-11-02", "2026-11-03", "2026-11-04"].map((day) => ({
      day,
      questions: 0,
    }));
    expect(tickDays(days)).toEqual(["2026-10-31", "2026-11-02", "2026-11-04"]);
    expect(tickDays([])).toEqual([]);
  });
});

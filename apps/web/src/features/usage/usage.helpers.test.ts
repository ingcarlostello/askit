import { describe, expect, it } from "vitest";
import { cumulativeBars, meterLevel, nearThreshold, shareOf } from "./usage.helpers";

describe("meterLevel", () => {
  it("warns from 80 %, rounded up, and at the limit", () => {
    expect([1599, 1600, 1999, 2000].map((used) => meterLevel(used, 2000))).toEqual([
      null,
      "near",
      "near",
      "reached",
    ]);
    expect(nearThreshold(5)).toBe(4);
    expect(nearThreshold(3)).toBe(3);
  });

  it("says nothing without a limit", () => {
    expect(meterLevel(0, 0)).toBeNull();
  });
});

describe("shareOf", () => {
  it("is the part over the whole, and none of nothing", () => {
    expect(shareOf(1, 4)).toBe(0.25);
    expect(shareOf(0, 0)).toBeNull();
  });
});

describe("cumulativeBars", () => {
  it("adds the days up to today, hatches it and leaves the rest empty", () => {
    const days = [
      { day: "2026-11-27", questions: 2 },
      { day: "2026-11-28", questions: 3 },
      { day: "2026-11-29", questions: 0 },
    ];
    expect(cumulativeBars(days, "2026-11-28")).toEqual([
      { key: "2026-11-27", value: 2, isHighlighted: false, isPending: false },
      { key: "2026-11-28", value: 5, isHighlighted: true, isPending: false },
      { key: "2026-11-29", value: 5, isHighlighted: false, isPending: true },
    ]);
  });
});

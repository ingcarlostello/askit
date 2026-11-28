import { describe, expect, it } from "vitest";
import { dayBefore, dayKey, dayOf } from "./day.utils";

const BOGOTA = "America/Bogota";

describe("dayKey", () => {
  it("gives the owner's calendar day, not UTC's", () => {
    // 22:30 on 7 November in Bogota, already 8 November in UTC.
    expect(dayKey(new Date("2026-11-08T03:30:00Z"), BOGOTA)).toBe("2026-11-07");
  });
});

describe("dayBefore", () => {
  it.each([
    ["2026-11-08", 1, "2026-11-07"],
    ["2027-01-01", 1, "2026-12-31"],
    ["2026-03-01", 1, "2026-02-28"],
    ["2026-11-27", 29, "2026-10-29"],
  ])("counts back on the calendar from %s by %i", (key, days, expected) => {
    expect(dayBefore(key, days)).toBe(expected);
  });
});

describe("dayOf", () => {
  const clock = { timeZone: BOGOTA, now: new Date("2026-11-08T03:30:00Z") };

  it.each([
    ["today", "2026-11-08T01:00:00Z"],
    ["yesterday", "2026-11-07T04:00:00Z"],
    ["earlier", "2026-11-03T15:00:00Z"],
  ])("names a moment of %s", (day, moment) => {
    expect(dayOf(new Date(moment), clock)).toEqual({ day, isPastYear: false });
  });

  it("knows yesterday across a new year, and says when a day is from another year", () => {
    // 23:00 on 31 December in Bogota, seen at 00:30 on 1 January.
    const newYear = { timeZone: BOGOTA, now: new Date("2027-01-01T05:30:00Z") };

    expect(dayOf(new Date("2027-01-01T04:00:00Z"), newYear)).toEqual({ day: "yesterday", isPastYear: true });
  });
});

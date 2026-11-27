import { describe, expect, it } from "vitest";
import { dailyCounts, dayStart, periodStart, rowNote, viewHref } from "./uncovered.helpers";
import type { GroupSummary } from "./uncovered.types";

function group(changes: Partial<GroupSummary> = {}): GroupSummary {
  return {
    id: "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a",
    question: "¿Tienen parqueadero?",
    question_language: "es",
    times: 2,
    last_asked_at: "2026-11-27T00:58:00Z",
    channels: ["link"],
    languages: ["es"],
    resolved_by: null,
    is_asked_again: false,
    is_threshold_only: false,
    hits_since_resolved: 0,
    status_changed_at: "2026-11-21T15:00:00Z",
    ...changes,
  };
}

describe("viewHref", () => {
  it("leaves the default view out of the URL", () => {
    expect(viewHref({ list: "not_documented", status: "open", period: "30" })).toEqual({
      pathname: "/uncovered",
      query: {},
    });
  });

  it("keeps whatever isn't the default", () => {
    expect(viewHref({ list: "off_topic", status: "resolved", period: "7" }).query).toEqual({
      list: "off_topic",
      status: "resolved",
      period: "7",
    });
  });
});

describe("dayStart", () => {
  it.each([
    ["America/Bogota", "2026-11-21", "2026-11-21T05:00:00.000Z"],
    // Before and after New York's clocks go back on 1 November.
    ["America/New_York", "2026-10-29", "2026-10-29T04:00:00.000Z"],
    ["America/New_York", "2026-11-02", "2026-11-02T05:00:00.000Z"],
    ["Asia/Kolkata", "2026-11-21", "2026-11-20T18:30:00.000Z"],
  ])("starts a day of %s at its local midnight", (timeZone, key, instant) => {
    expect(dayStart(key, timeZone).toISOString()).toBe(instant);
  });

  it("starts a day whose midnight never comes at its first instant", () => {
    // Havana's clocks jump from 00:00 to 01:00 on 8 March 2026.
    expect(dayStart("2026-03-08", "America/Havana").toISOString()).toBe("2026-03-08T05:00:00.000Z");
  });
});

describe("periodStart", () => {
  // 22:30 on 27 November in Bogota, already 28 November in UTC.
  const clock = { timeZone: "America/Bogota", now: new Date("2026-11-28T03:30:00Z") };

  it.each([
    [7, "2026-11-21T05:00:00.000Z"],
    [30, "2026-10-29T05:00:00.000Z"],
  ])("counts %i of the owner's days, today included", (days, instant) => {
    expect(periodStart(days, clock).toISOString()).toBe(instant);
  });
});

describe("dailyCounts", () => {
  // 22:30 on 27 November in Bogota, already 28 November in UTC.
  const clock = { timeZone: "America/Bogota", now: new Date("2026-11-28T03:30:00Z") };

  it("adds the UTC hours into the owner's days, the first day first and today last", () => {
    const counts = dailyCounts(
      [
        // 00:00 on 21 November in Bogota: the period's first day.
        { hour: "2026-11-21T05:00:00Z", count: 1 },
        // 21:00 on 26 November in Bogota, already 27 in UTC.
        { hour: "2026-11-27T02:00:00Z", count: 2 },
        { hour: "2026-11-27T15:00:00Z", count: 1 },
        // 22:00 on 27 November in Bogota, already 28 in UTC.
        { hour: "2026-11-28T03:00:00Z", count: 3 },
      ],
      7,
      clock,
    );

    expect(counts).toEqual([
      { key: "2026-11-21", count: 1 },
      { key: "2026-11-22", count: 0 },
      { key: "2026-11-23", count: 0 },
      { key: "2026-11-24", count: 0 },
      { key: "2026-11-25", count: 0 },
      { key: "2026-11-26", count: 2 },
      { key: "2026-11-27", count: 4 },
    ]);
  });

  it("gives each day of the period, with none for days without questions", () => {
    const counts = dailyCounts([], 30, clock);

    expect(counts).toHaveLength(30);
    expect(counts.every(({ count }) => count === 0)).toBe(true);
    expect([counts.at(0)?.key, counts.at(-1)?.key]).toEqual(["2026-10-29", "2026-11-27"]);
  });
});

describe("rowNote", () => {
  it("says an open group was asked again before anything else", () => {
    expect(rowNote(group({ is_asked_again: true, is_threshold_only: true }), "open")).toEqual({
      kind: "askedAgain",
    });
  });

  it("says only the threshold refused an open group", () => {
    expect(rowNote(group({ is_threshold_only: true }), "open")).toEqual({ kind: "thresholdOnly" });
  });

  it("says nothing more of an open group", () => {
    expect(rowNote(group(), "open")).toBeNull();
  });

  it("says how a resolved group was resolved, with its hits", () => {
    expect(rowNote(group({ resolved_by: "faq", hits_since_resolved: 3 }), "resolved")).toEqual({
      kind: "resolved",
      by: "faq",
      hits: 3,
    });
  });

  it("says when a dismissed group was dismissed", () => {
    expect(rowNote(group(), "dismissed")).toEqual({ kind: "dismissed", on: new Date("2026-11-21T15:00:00Z") });
  });
});

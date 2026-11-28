import { describe, expect, it } from "vitest";
import {
  answerError,
  dailyCounts,
  dayStart,
  detailNote,
  faqTitle,
  groupActionError,
  megabytes,
  periodStart,
  rowNote,
  viewHref,
} from "./uncovered.helpers";
import type { Group, GroupSummary } from "./uncovered.types";

function detail(changes: Partial<Group> = {}): Group {
  return { ...group(), kind: "not_documented", status: "open", faq: null, wordings: [], ...changes };
}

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

  it("opens a group beside the view", () => {
    expect(viewHref({ list: "off_topic", status: "open", period: "30" }, "0b6f2f0e").query).toEqual({
      list: "off_topic",
      group: "0b6f2f0e",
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

describe("detailNote", () => {
  it("says when a refusal reopened a group, and how it had been resolved", () => {
    expect(detailNote(detail({ is_asked_again: true, resolved_by: "covered", is_threshold_only: true }))).toEqual({
      kind: "askedAgain",
      after: "covered",
      on: new Date("2026-11-21T15:00:00Z"),
    });
  });

  it.each([
    ["off_topic", true],
    ["not_documented", false],
  ] as const)("says only the threshold refused a group in %s, and whether it can move", (kind, canMove) => {
    expect(detailNote(detail({ kind, is_threshold_only: true }))).toEqual({ kind: "thresholdOnly", canMove });
  });

  it("says nothing more of an open group, nor of a resolved or dismissed one", () => {
    expect(detailNote(detail())).toBeNull();
    expect(detailNote(detail({ status: "resolved", resolved_by: "faq", is_threshold_only: true }))).toBeNull();
    expect(detailNote(detail({ status: "dismissed", is_threshold_only: true }))).toBeNull();
  });
});

describe("faqTitle", () => {
  it("names the FAQ after its question", () => {
    expect(faqTitle(" ¿Tienen parqueadero? ")).toBe("FAQ · ¿Tienen parqueadero?");
  });

  it("cuts a long question to a pasted text's title, as the API does", () => {
    const title = faqTitle(`¿${"a".repeat(130)}?`);

    expect(title).toHaveLength(120);
    expect(title.endsWith("a…")).toBe(true);
  });
});

describe("groupActionError", () => {
  it.each([
    ["UNCOVERED_GROUP_CHANGED", "changed"],
    ["UNCOVERED_GROUP_NOT_FOUND", "gone"],
    ["UNAUTHORIZED", "signedOut"],
    ["NETWORK_ERROR", "failed"],
    ["VALIDATION_ERROR", "failed"],
  ])("explains %s as %s", (code, error) => {
    expect(groupActionError(code)).toBe(error);
  });
});

describe("answerError", () => {
  it("says the FAQ doesn't fit, with what the documents use and the limit", () => {
    expect(
      answerError({ code: "STORAGE_LIMIT_REACHED", params: { used_bytes: 10_400_000, limit_bytes: 10_485_760 } }),
    ).toEqual({ kind: "noRoom", usedBytes: 10_400_000, limitBytes: 10_485_760 });
  });

  it("falls back to the plan's storage, and explains any other error as an action's", () => {
    expect(answerError({ code: "STORAGE_LIMIT_REACHED" })).toEqual({
      kind: "noRoom",
      usedBytes: 10_485_760,
      limitBytes: 10_485_760,
    });
    expect(answerError({ code: "UNCOVERED_GROUP_CHANGED" })).toEqual({ kind: "changed" });
  });
});

describe("megabytes", () => {
  it("says bytes in MB with one decimal", () => {
    expect([megabytes(10_485_760), megabytes(10_400_000), megabytes(0)]).toEqual([10, 9.9, 0]);
  });
});

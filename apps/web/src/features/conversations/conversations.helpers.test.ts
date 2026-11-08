import { describe, expect, it } from "vitest";
import { filtersQuery, groupByDay } from "./conversations.helpers";
import type { ConversationSummary } from "./conversations.types";

function conversation(id: string, updatedAt: string): ConversationSummary {
  return {
    id,
    channel: "test",
    created_at: updatedAt,
    updated_at: updatedAt,
    first_question: "¿Tienen opciones vegetarianas?",
    message_count: 1,
    answered_count: 1,
    refused_count: 0,
    languages: ["es"],
  };
}

const BOGOTA = "America/Bogota";

describe("groupByDay", () => {
  // 22:30 on 7 November in Bogota, already 8 November in UTC.
  const now = new Date("2026-11-08T03:30:00Z");

  it("groups by the owner's calendar day, not UTC's", () => {
    const groups = groupByDay(
      [
        // 20:00 on 7 November in Bogota: today there, though 8 November in UTC.
        conversation("tonight", "2026-11-08T01:00:00Z"),
        conversation("this-morning", "2026-11-07T14:00:00Z"),
        // 23:00 on 6 November in Bogota.
        conversation("last-night", "2026-11-07T04:00:00Z"),
        conversation("tuesday", "2026-11-03T15:00:00Z"),
      ],
      { timeZone: BOGOTA, now },
    );

    expect(groups.map(({ day, conversations }) => [day, conversations.map(({ id }) => id)])).toEqual([
      ["today", ["tonight", "this-morning"]],
      ["yesterday", ["last-night"]],
      ["earlier", ["tuesday"]],
    ]);
  });

  it("knows yesterday across a new year, and says when a day is from another year", () => {
    // 00:30 on 1 January in Bogota.
    const newYear = new Date("2027-01-01T05:30:00Z");

    const [group] = groupByDay([conversation("new-years-eve", "2027-01-01T04:00:00Z")], {
      timeZone: BOGOTA,
      now: newYear,
    });

    expect(group.day).toBe("yesterday");
    expect(group.isPastYear).toBe(true);
  });

  it("gives no groups for no conversations", () => {
    expect(groupByDay([], { timeZone: BOGOTA, now })).toEqual([]);
  });
});

describe("filtersQuery", () => {
  it("keeps only the filters that are set, for the URL", () => {
    expect(filtersQuery({ channel: "test", answer: undefined })).toEqual({ channel: "test" });
  });

  it("is empty without filters", () => {
    expect(filtersQuery({})).toEqual({});
  });
});

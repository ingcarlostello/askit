import { describe, expect, it } from "vitest";
import {
  conversationHref,
  groupByDay,
  listHref,
  listQuery,
  messageLanguages,
  uncoveredHref,
} from "./conversations.helpers";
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
    not_documented_count: 0,
    off_topic_count: 0,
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

const CURSOR = "1795705445123457_3f2a6c1e-8b7d-4e5f-9a0b-1c2d3e4f5a6b";

describe("conversationHref", () => {
  it("opens a conversation and keeps the list's filters", () => {
    expect(conversationHref({ answer: "off_topic" }, "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a")).toEqual({
      pathname: "/conversations",
      query: { answer: "off_topic", conversation: "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a" },
    });
  });

  it("keeps the list's page, so the list stays where it was", () => {
    expect(conversationHref({ before: CURSOR }, "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a").query).toEqual({
      before: CURSOR,
      conversation: "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a",
    });
  });
});

describe("listHref", () => {
  it("shows the list with its filters and page", () => {
    expect(listHref({ channel: "link", before: CURSOR })).toEqual({
      pathname: "/conversations",
      query: { channel: "link", before: CURSOR },
    });
  });
});

describe("messageLanguages", () => {
  it("lists each language once, in the order the questions came", () => {
    expect(messageLanguages([{ language: "es" }, { language: "en" }, { language: "es" }])).toEqual([
      "es",
      "en",
    ]);
  });
});

describe("listQuery", () => {
  it("keeps only the filters and page that are set, for the URL", () => {
    expect(listQuery({ channel: "test", answer: undefined, before: undefined })).toEqual({ channel: "test" });
  });

  it("is empty on the first page without filters", () => {
    expect(listQuery({})).toEqual({});
  });
});

describe("uncoveredHref", () => {
  it("opens a refused question's group beside its own list and status", () => {
    expect(
      uncoveredHref({ group_id: "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a", kind: "off_topic", status: "dismissed", times: 4 }),
    ).toEqual({
      pathname: "/uncovered",
      query: { list: "off_topic", status: "dismissed", group: "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a" },
    });
  });
});

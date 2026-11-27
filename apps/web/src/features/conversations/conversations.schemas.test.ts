import { describe, expect, it } from "vitest";
import {
  chosenConversationSchema,
  conversationFiltersSchema,
  conversationsCursorSchema,
} from "./conversations.schemas";

describe("conversationsCursorSchema", () => {
  it("reads the page's cursor from the URL", () => {
    const cursor = "1795705445123457_3f2a6c1e-8b7d-4e5f-9a0b-1c2d3e4f5a6b";

    expect(conversationsCursorSchema.parse(cursor)).toBe(cursor);
  });

  it.each([
    ["the first page", undefined],
    ["something that isn't a cursor", "page-2"],
    ["a time too far away", "123456789012345678_3f2a6c1e-8b7d-4e5f-9a0b-1c2d3e4f5a6b"],
    ["an id in capitals", "1795705445123457_3F2A6C1E-8B7D-4E5F-9A0B-1C2D3E4F5A6B"],
    ["a cursor given twice", ["1_3f2a6c1e-8b7d-4e5f-9a0b-1c2d3e4f5a6b", "2_3f2a6c1e-8b7d-4e5f-9a0b-1c2d3e4f5a6b"]],
  ])("ignores %s, as the first page", (_case, value) => {
    expect(conversationsCursorSchema.parse(value)).toBeUndefined();
  });
});

describe("chosenConversationSchema", () => {
  it("reads the open conversation's id from the URL", () => {
    const id = "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a";

    expect(chosenConversationSchema.parse(id)).toBe(id);
  });

  it.each([
    ["no conversation", undefined],
    ["something that isn't an id", "../documents"],
    ["an id given twice", ["0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a", "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a"]],
  ])("ignores %s", (_case, value) => {
    expect(chosenConversationSchema.parse(value)).toBeUndefined();
  });
});

describe("conversationFiltersSchema", () => {
  it("reads the channel and answer filters from the URL", () => {
    expect(conversationFiltersSchema.parse({ channel: "test", answer: "off_topic" })).toEqual({
      channel: "test",
      answer: "off_topic",
    });
  });

  it.each(["answered", "not_documented", "off_topic"])("accepts the answer filter %s", (answer) => {
    expect(conversationFiltersSchema.parse({ answer })).toEqual({ answer });
  });

  it.each(["test", "demo", "link", "widget"])("accepts the channel %s", (channel) => {
    expect(conversationFiltersSchema.parse({ channel })).toEqual({ channel });
  });

  it.each([
    ["a channel the API doesn't have", { channel: "email" }],
    ["an answer filter the API doesn't have", { answer: "refused" }],
    ["a filter given twice", { answer: ["answered", "off_topic"] }],
    ["the option for every conversation", { channel: "all", answer: "all" }],
  ])("ignores %s, as if it weren't there", (_case, params) => {
    expect(conversationFiltersSchema.parse(params)).toEqual({});
  });
});

import { describe, expect, it } from "vitest";
import { conversationFiltersSchema } from "./conversations.schemas";

describe("conversationFiltersSchema", () => {
  it("reads the channel and answer filters from the URL", () => {
    expect(conversationFiltersSchema.parse({ channel: "test", answer: "refused" })).toEqual({
      channel: "test",
      answer: "refused",
    });
  });

  it.each([
    ["a channel that doesn't exist yet", { channel: "widget" }],
    ["an answer filter the API doesn't have", { answer: "off_topic" }],
    ["a filter given twice", { answer: ["answered", "refused"] }],
    ["the option for every conversation", { channel: "all", answer: "all" }],
  ])("ignores %s, as if it weren't there", (_case, params) => {
    expect(conversationFiltersSchema.parse(params)).toEqual({});
  });
});

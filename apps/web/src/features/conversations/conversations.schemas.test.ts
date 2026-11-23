import { describe, expect, it } from "vitest";
import { chosenConversationSchema, conversationFiltersSchema } from "./conversations.schemas";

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

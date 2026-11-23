import { describe, expect, it } from "vitest";
import { askWidgetQuestionSchema, loaderMessageSchema } from "./widget.schemas";

describe("loaderMessageSchema", () => {
  it("takes the loader's one message", () => {
    expect(loaderMessageSchema.safeParse({ source: "askit", type: "open" }).success).toBe(true);
  });

  // Any other script on the host page can post to the window too.
  it.each([
    { source: "askit", type: "close" },
    { source: "other", type: "open" },
    { type: "open" },
    "open",
    null,
  ])("ignores %o", (data) => {
    expect(loaderMessageSchema.safeParse(data).success).toBe(false);
  });
});

describe("askWidgetQuestionSchema", () => {
  const QUESTION = {
    key: "pk_0123456789abcdef0123",
    question: "¿Tienen parqueadero?",
    locale: "es",
    conversationId: null,
    visitorToken: null,
    embedToken: "e1.pk_0123456789abcdef0123.aHR0cHM6Ly9sYXRlcnJhemEuY28.1763650000.signature",
  };

  it("takes a question from a window", () => {
    expect(askWidgetQuestionSchema.safeParse(QUESTION).success).toBe(true);
  });

  it.each([
    ["a key that names no widget", { key: "pk_123" }],
    ["no embed token", { embedToken: "" }],
    ["an embed token longer than the API's", { embedToken: "e".repeat(601) }],
  ])("refuses %s", (_case, change) => {
    expect(askWidgetQuestionSchema.safeParse({ ...QUESTION, ...change }).success).toBe(false);
  });
});

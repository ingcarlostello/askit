import { describe, expect, it } from "vitest";
import { askLinkQuestionSchema } from "./link.schemas";

const INPUT = {
  slug: "la-esquina",
  question: "  ¿Abren los domingos?  ",
  locale: "es",
  conversationId: null,
  visitorToken: null,
};

describe("askLinkQuestionSchema", () => {
  it("takes a visitor's question as the page sends it", () => {
    expect(askLinkQuestionSchema.parse(INPUT)).toEqual({ ...INPUT, question: "¿Abren los domingos?" });
  });

  it.each([
    ["an address out of format", { slug: "../documents" }],
    ["an empty question", { question: "   " }],
    ["a language Askit doesn't speak", { locale: "fr" }],
    ["a chat that isn't an id", { conversationId: "abc" }],
    ["a token far longer than one", { visitorToken: "v".repeat(201) }],
  ])("refuses %s", (_case, change) => {
    expect(askLinkQuestionSchema.safeParse({ ...INPUT, ...change }).success).toBe(false);
  });
});

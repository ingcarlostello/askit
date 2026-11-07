import { describe, expect, it } from "vitest";
import { askQuestionSchema } from "./test-bot.schemas";

const VALID = {
  question: "¿Tienen opciones vegetarianas?",
  locale: "es",
  conversationId: null,
  mode: "documents",
};

describe("askQuestionSchema", () => {
  it("accepts a question without the spaces around it", () => {
    const result = askQuestionSchema.safeParse({ ...VALID, question: "  ¿Abren los lunes? \n" });

    expect(result.success && result.data.question).toBe("¿Abren los lunes?");
  });

  it("continues a conversation by its id", () => {
    const conversationId = "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a";

    expect(askQuestionSchema.safeParse({ ...VALID, conversationId }).success).toBe(true);
  });

  it("asks side by side, with and without documents", () => {
    expect(askQuestionSchema.safeParse({ ...VALID, mode: "side_by_side" }).success).toBe(true);
  });

  it.each([
    ["a blank question", { ...VALID, question: "   " }],
    ["a question of 1,001 characters", { ...VALID, question: "a".repeat(1001) }],
    ["a language the app doesn't have", { ...VALID, locale: "fr" }],
    ["a conversation id that isn't one", { ...VALID, conversationId: "not-an-id" }],
    ["a mode the API doesn't have", { ...VALID, mode: "without_documents" }],
  ])("turns down %s", (_name, input) => {
    expect(askQuestionSchema.safeParse(input).success).toBe(false);
  });

  it("takes the longest question the API accepts", () => {
    expect(askQuestionSchema.safeParse({ ...VALID, question: "a".repeat(1000) }).success).toBe(true);
  });
});

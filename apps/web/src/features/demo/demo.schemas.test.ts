import { describe, expect, it } from "vitest";
import { askDemoQuestionSchema, demoChatSearchSchema, demoPageSearchSchema } from "./demo.schemas";

const VALID = {
  business: "la-terraza",
  question: "¿Tienen opciones vegetarianas?",
  locale: "es",
  conversationId: null,
};

describe("askDemoQuestionSchema", () => {
  it("accepts a question without the spaces around it", () => {
    const result = askDemoQuestionSchema.safeParse({ ...VALID, question: "  ¿Abren los lunes? \n" });

    expect(result.success && result.data.question).toBe("¿Abren los lunes?");
  });

  it("continues a conversation by its id", () => {
    const conversationId = "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a";

    expect(askDemoQuestionSchema.safeParse({ ...VALID, conversationId }).success).toBe(true);
  });

  it.each([
    ["a business the web has no texts for", { ...VALID, business: "logistica-express" }],
    ["a blank question", { ...VALID, question: "   " }],
    ["a question of 1,001 characters", { ...VALID, question: "a".repeat(1001) }],
    ["a language the app doesn't have", { ...VALID, locale: "fr" }],
    ["a conversation id that isn't one", { ...VALID, conversationId: "not-an-id" }],
  ])("turns down %s", (_name, input) => {
    expect(askDemoQuestionSchema.safeParse(input).success).toBe(false);
  });
});

describe("demoPageSearchSchema", () => {
  it("knows a visitor sent from the dashboard", () => {
    expect(demoPageSearchSchema.parse({ from: "dashboard" }).from).toBe("dashboard");
  });

  it.each([["another value", { from: "landing" }], ["a repeated one", { from: ["dashboard", "x"] }], ["none", {}]])(
    "ignores %s",
    (_name, params) => {
      expect(demoPageSearchSchema.parse(params).from).toBeUndefined();
    },
  );
});

describe("demoChatSearchSchema", () => {
  it("reads the picked question", () => {
    expect(demoChatSearchSchema.parse({ q: "¿Puedo ir con mi perro?" }).q).toBe("¿Puedo ir con mi perro?");
  });

  it("ignores a repeated one", () => {
    expect(demoChatSearchSchema.parse({ q: ["a", "b"] }).q).toBeUndefined();
  });
});

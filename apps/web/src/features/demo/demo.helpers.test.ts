import { describe, expect, it } from "vitest";
import { demoAskErrorKey, isDemoBusiness, isLowOnQuestions, quotaAfterReset } from "./demo.helpers";

describe("demoAskErrorKey", () => {
  it.each([
    ["DEMO_LIMIT_REACHED", "limitReached"],
    ["RATE_LIMITED", "rateLimited"],
    ["UNAUTHORIZED", "signedOut"],
    ["CONVERSATION_NOT_FOUND", "conversationLost"],
    ["DEMO_BUSINESS_NOT_FOUND", "failed"],
    ["NETWORK_ERROR", "failed"],
  ])("turns %s into %s", (code, key) => {
    expect(demoAskErrorKey(code)).toBe(key);
  });
});

describe("isLowOnQuestions", () => {
  it.each([
    [4, false],
    [3, true],
    [1, true],
    // None left: the limit's card, not the warning.
    [0, false],
  ])("with %d left warns: %s", (left, isLow) => {
    expect(isLowOnQuestions(left)).toBe(isLow);
  });
});

describe("quotaAfterReset", () => {
  it("gives the whole day back, until the next reset", () => {
    const atTheLimit = { questions_per_day: 10, questions_left: 0, resets_at: "2026-11-13T00:00:00Z" };

    expect(quotaAfterReset(atTheLimit)).toEqual({
      questions_per_day: 10,
      questions_left: 10,
      resets_at: "2026-11-14T00:00:00.000Z",
    });
  });

  it("crosses into the next month", () => {
    const lastDay = { questions_per_day: 10, questions_left: 3, resets_at: "2026-11-30T00:00:00Z" };

    expect(quotaAfterReset(lastDay).resets_at).toBe("2026-12-01T00:00:00.000Z");
  });
});

describe("isDemoBusiness", () => {
  it("knows the businesses it has texts for", () => {
    expect(isDemoBusiness("la-terraza")).toBe(true);
  });

  it("doesn't know any other slug", () => {
    expect(isDemoBusiness("logistica-express")).toBe(false);
  });
});

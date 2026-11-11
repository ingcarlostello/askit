import { describe, expect, it } from "vitest";
import { demoAskErrorKey, isDemoBusiness, isLowOnQuestions } from "./demo.helpers";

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

describe("isDemoBusiness", () => {
  it("knows the businesses it has texts for", () => {
    expect(isDemoBusiness("la-terraza")).toBe(true);
  });

  it("doesn't know any other slug", () => {
    expect(isDemoBusiness("logistica-express")).toBe(false);
  });
});

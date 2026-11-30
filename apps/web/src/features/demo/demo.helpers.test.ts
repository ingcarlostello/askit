import { describe, expect, it } from "vitest";
import { demoAskErrorKey, isDemoBusiness } from "./demo.helpers";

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

describe("isDemoBusiness", () => {
  it("knows the businesses it has texts for", () => {
    expect(isDemoBusiness("la-terraza")).toBe(true);
    expect(isDemoBusiness("bolt-and-byte")).toBe(true);
    expect(isDemoBusiness("logistica-express")).toBe(true);
  });

  it("doesn't know any other slug", () => {
    expect(isDemoBusiness("clinica-vida")).toBe(false);
  });
});

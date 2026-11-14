import { describe, expect, it } from "vitest";
import { formatUsdCost, testAskErrorKey } from "./test-bot.helpers";

describe("testAskErrorKey", () => {
  it.each([
    ["TEST_LIMIT_REACHED", "limitReached"],
    ["UNAUTHORIZED", "signedOut"],
    ["CONVERSATION_NOT_FOUND", "conversationLost"],
    // The demo's codes never reach Test my bot.
    ["DEMO_LIMIT_REACHED", "failed"],
    ["NETWORK_ERROR", "failed"],
  ])("turns %s into %s", (code, key) => {
    expect(testAskErrorKey(code)).toBe(key);
  });
});

describe("formatUsdCost", () => {
  // Intl separates the amount and the code with a no-break space.
  const format = (microUsd: number, locale: string) =>
    formatUsdCost(microUsd, locale).replaceAll(" ", " ");

  it.each([
    ["en", 139, "USD 0.00014"],
    ["es", 139, "0,00014 USD"],
    ["en", 1284, "USD 0.0013"],
    // Always two digits, so costs side by side compare at a glance.
    ["es", 40, "0,000040 USD"],
    ["en", 100, "USD 0.00010"],
    ["es", 2_500_000, "2,5 USD"],
    // No model call: nothing to compare, so just zero.
    ["en", 0, "USD 0"],
  ])("writes a cost in %s: %d micro-USD is %s", (locale, microUsd, expected) => {
    expect(format(microUsd, locale)).toBe(expected);
  });
});

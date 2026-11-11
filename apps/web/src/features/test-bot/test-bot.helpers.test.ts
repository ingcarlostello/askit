import { describe, expect, it } from "vitest";
import { formatUsdCost } from "./test-bot.helpers";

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

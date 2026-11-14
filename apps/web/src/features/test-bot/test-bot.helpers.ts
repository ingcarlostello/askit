import { askErrorKey } from "@/components/chat/chat.helpers";
import type { AskError } from "@/components/chat/chat.types";

const MICRO_PER_USD = 1_000_000;

// The API's error code as a key under testBot.errors: the chat's own, plus the
// day's limit (plan, 10.3).
export function testAskErrorKey(code: string): AskError {
  return code === "TEST_LIMIT_REACHED" ? "limitReached" : askErrorKey(code);
}

// An answer's cost in the user's language, from the integer micro-USD the API
// stores (rules, 14): "USD 0.00014", "0,000040 USD". Always two significant
// digits, since most answers cost a hundredth of a cent and two costs side by
// side must compare at a glance; an answer with no model call is just zero.
// The amount reaches Intl as an exact decimal string, never a binary float.
export function formatUsdCost(microUsd: number, locale: string): string {
  const dollars = Math.trunc(microUsd / MICRO_PER_USD);
  const micros = String(microUsd % MICRO_PER_USD).padStart(6, "0");
  // Safe: an integer, a dot and six digits is a decimal numeric literal.
  const amount = `${dollars}.${micros}` as Intl.StringNumericLiteral;
  const digits =
    microUsd === 0
      ? { minimumFractionDigits: 0, maximumFractionDigits: 0 }
      : { minimumSignificantDigits: 2, maximumSignificantDigits: 2 };
  return new Intl.NumberFormat(locale, {
    style: "currency",
    currency: "USD",
    currencyDisplay: "code",
    ...digits,
  }).format(amount);
}

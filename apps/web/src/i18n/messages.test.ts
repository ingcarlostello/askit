import { readFileSync } from "node:fs";
import { createTranslator, IntlErrorCode } from "next-intl";
import { describe, expect, it } from "vitest";

// Clerk formats auth.clerk itself, with its own {{placeholders}}
// (ClerkLocalizedProvider): next-intl never compiles them.
const CLERK_TEXTS = "auth.clerk.";

type Messages = { [key: string]: string | Messages };

function keysOf(messages: Messages, prefix = ""): string[] {
  return Object.entries(messages).flatMap(([key, value]) =>
    typeof value === "string" ? [`${prefix}${key}`] : keysOf(value, `${prefix}${key}.`),
  );
}

function messagesOf(locale: string): Messages {
  return JSON.parse(readFileSync(new URL(`../../messages/${locale}.json`, import.meta.url), "utf8"));
}

describe("the messages", () => {
  // In development next-intl compiles every message with "<" or "{", and one
  // that doesn't parse shows its key instead of its text; in production, any
  // message given values. Passing values here compiles every one.
  it.each(["en", "es"])("all parse as ICU in %s", (locale) => {
    const messages = messagesOf(locale);
    const invalid: string[] = [];
    let current = "";
    const t = createTranslator({
      locale,
      messages,
      onError: (error) => {
        if (error.code === IntlErrorCode.INVALID_MESSAGE) invalid.push(current);
      },
    });

    // The keys are read from the file itself, which next-intl's types can't know.
    const translate = t as unknown as (key: string, values: Record<string, never>) => string;
    for (const key of keysOf(messages).filter((key) => !key.startsWith(CLERK_TEXTS))) {
      current = key;
      translate(key, {});
    }

    expect(invalid).toEqual([]);
  });
});

import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { CONTACT_CHOICES, CONTACT_KINDS } from "./assistant.constants";

function contactMessages(locale: string): Record<string, Record<string, string>> {
  const url = new URL(`../../../messages/${locale}.json`, import.meta.url);
  return JSON.parse(readFileSync(url, "utf8")).assistant.contact.kinds;
}

describe("the contact channel's kinds", () => {
  it.each(["en", "es"])("each has its texts in %s", (locale) => {
    const kinds = contactMessages(locale);

    for (const choice of CONTACT_CHOICES) {
      expect(kinds[choice]).toHaveProperty("label");
      expect(kinds[choice]).toHaveProperty("hint");
    }
    for (const kind of CONTACT_KINDS) {
      expect(Object.keys(kinds[kind]).sort()).toEqual(["hint", "invalid", "label", "missing", "placeholder", "value"]);
    }
  });
});

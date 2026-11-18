import { describe, expect, it } from "vitest";
import { preferredLocale } from "./accept-language.utils";

const LOCALES = ["en", "es"] as const;

describe("preferredLocale", () => {
  it.each([
    ["es-CO,es;q=0.9,en;q=0.8", "es"],
    ["en-US,en;q=0.9,es;q=0.8", "en"],
    ["ES-mx", "es"],
    // The browser's first language Askit speaks.
    ["fr-FR,fr;q=0.9,es;q=0.8,en;q=0.7", "es"],
    // By quality, not by order.
    ["en;q=0.5,es;q=0.8", "es"],
    // q=0 means "not this one".
    ["es;q=0,en", "en"],
  ])("picks %s as %s", (acceptLanguage, locale) => {
    expect(preferredLocale(acceptLanguage, LOCALES, "en")).toBe(locale);
  });

  it.each([null, "", "fr-FR,de;q=0.8", "*"])("falls back without a language it knows: %s", (acceptLanguage) => {
    expect(preferredLocale(acceptLanguage, LOCALES, "en")).toBe("en");
  });
});

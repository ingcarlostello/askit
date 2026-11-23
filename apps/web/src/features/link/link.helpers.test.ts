import { describe, expect, it } from "vitest";
import { linkPagePath, linkPageState } from "./link.helpers";

const LOCALES = ["en", "es"] as const;

describe("linkPagePath", () => {
  it("serves a shared address in the browser's language", () => {
    expect(linkPagePath("/c/la-esquina", LOCALES, "es-CO,es;q=0.9")).toBe("/es/c/la-esquina");
    expect(linkPagePath("/c/la-esquina", LOCALES, "en-US")).toBe("/en/c/la-esquina");
    expect(linkPagePath("/c/la-esquina", LOCALES, null)).toBe("/en/c/la-esquina");
  });

  it("keeps the language an address names", () => {
    expect(linkPagePath("/es/c/la-esquina", LOCALES, "en-US")).toBe("/es/c/la-esquina");
    expect(linkPagePath("/en/c/la-esquina", LOCALES, "es")).toBe("/en/c/la-esquina");
  });

  it.each(["/c", "/c/", "/c/la-esquina/menu", "/fr/c/la-esquina", "/demo", "/es/demo/la-terraza", "/"])(
    "leaves every other page to Clerk and next-intl: %s",
    (pathname) => {
      expect(linkPagePath(pathname, LOCALES, "es")).toBeNull();
    },
  );
});

describe("linkPageState", () => {
  it.each([
    ["LINK_NOT_FOUND", "notFound"],
    // An address no business could have, as /c/La_Esquina.
    ["VALIDATION_ERROR", "notFound"],
    ["CHAT_NOT_AVAILABLE", "unavailable"],
    ["NETWORK_ERROR", "loadError"],
    ["INTERNAL_ERROR", "loadError"],
  ])("shows %s as %s", (code, state) => {
    expect(linkPageState(code)).toBe(state);
  });
});

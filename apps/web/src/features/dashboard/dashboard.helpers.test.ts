import { describe, expect, it } from "vitest";
import { DASHBOARD_PATHS } from "./dashboard.constants";
import { dashboardPathLocale } from "./dashboard.helpers";

const LOCALES = ["en", "es"];
const PATHS = ["/documents", "/conversations"];

describe("dashboardPathLocale", () => {
  it.each([
    ["/es/documents", "es"],
    ["/en/documents", "en"],
    ["/es/documents/", "es"],
    ["/en/conversations/0b6c", "en"],
  ])("gives the locale of the dashboard page %s", (pathname, locale) => {
    expect(dashboardPathLocale(pathname, LOCALES, PATHS)).toBe(locale);
  });

  it.each([
    ["the landing", "/es"],
    ["the root", "/"],
    ["the sign-in page", "/es/sign-in"],
    ["a legal page", "/en/terms"],
    ["a path that only starts like a section", "/es/documentsx"],
    ["a section without its locale", "/documents"],
    ["an unknown locale", "/fr/documents"],
    ["a section in the wrong place", "/es/legal/documents"],
  ])("gives null for %s", (_case, pathname) => {
    expect(dashboardPathLocale(pathname, LOCALES, PATHS)).toBeNull();
  });
});

describe("DASHBOARD_PATHS", () => {
  it("lists only the sections and tools that already have a page", () => {
    expect(DASHBOARD_PATHS).toEqual(["/documents"]);
  });
});

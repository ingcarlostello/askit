import { describe, expect, it } from "vitest";
import { DASHBOARD_PATHS } from "./dashboard.constants";
import { dashboardAccess, dashboardPathLocale, hrefForLocale, isCurrentPath, isLockedLink } from "./dashboard.helpers";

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
    expect(DASHBOARD_PATHS).toEqual([
      "/overview",
      "/documents",
      "/conversations",
      "/assistant",
      "/widget",
      "/test",
      "/uncovered",
      "/usage",
      "/billing",
      "/account",
    ]);
  });
});

describe("hrefForLocale", () => {
  it.each([
    ["/en/documents", "/documents"],
    ["/en/conversations?c=0b6c&period=7d", "/conversations?c=0b6c&period=7d"],
    ["/en/conversations/0b6c", "/conversations/0b6c"],
  ])("sends %s to the same page and query in the account's language", (path, href) => {
    expect(hrefForLocale(path, "es", LOCALES, PATHS)).toBe(href);
  });

  it.each([
    ["a page already in it", "/es/documents"],
    ["a page that isn't the dashboard's", "/en/demo"],
    ["the landing", "/en"],
    ["another site", "https://example.com/en/documents"],
    ["another site without its scheme", "//example.com/en/documents"],
  ])("leaves %s where it is", (_case, path) => {
    expect(hrefForLocale(path, "es", LOCALES, PATHS)).toBeNull();
  });

  it("never sends a page to a language the site doesn't have", () => {
    expect(hrefForLocale("/en/documents", "fr", LOCALES, PATHS)).toBeNull();
  });
});

describe("isCurrentPath", () => {
  it.each([
    ["/test", "/test", true],
    ["/conversations/0b6c", "/conversations", true],
    ["/testing", "/test", false],
    ["/documents", "/test", false],
  ])("%s is the page of %s: %s", (pathname, href, expected) => {
    expect(isCurrentPath(pathname, href)).toBe(expected);
  });
});

describe("isLockedLink", () => {
  it("locks every built page of the limited dashboard but Billing and Account", () => {
    expect(isLockedLink({ href: "/documents" }, true)).toBe(true);
    expect(isLockedLink({ href: "/billing", isOpenWhenLimited: true }, true)).toBe(false);
  });

  it("keeps a page still to come as coming soon, and locks nothing while the plan is open", () => {
    expect(isLockedLink({ href: null }, true)).toBe(false);
    expect(isLockedLink({ href: "/documents" }, false)).toBe(false);
  });
});

describe("dashboardAccess", () => {
  it("opens the dashboard to an owner", () => {
    expect(dashboardAccess({ ok: true, value: {} })).toBe("open");
  });

  it("turns away an account without access", () => {
    expect(dashboardAccess({ ok: false, error: { code: "DASHBOARD_NOT_AVAILABLE" } })).toBe("notOwner");
  });

  it("sends a payment on its way to setup", () => {
    expect(dashboardAccess({ ok: false, error: { code: "SUBSCRIPTION_PENDING" } })).toBe("pending");
  });

  it("limits the dashboard of a plan that ended or stopped paying to Billing", () => {
    expect(dashboardAccess({ ok: false, error: { code: "SUBSCRIPTION_ENDED" } })).toBe("limited");
  });

  it.each(["NETWORK_ERROR", "UNAUTHORIZED", "UNEXPECTED_ERROR"])(
    "still opens it when the check fails with %s: each page says what it couldn't load",
    (code) => {
      expect(dashboardAccess({ ok: false, error: { code } })).toBe("open");
    },
  );
});

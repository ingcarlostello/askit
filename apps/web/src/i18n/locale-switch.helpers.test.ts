import { describe, expect, it } from "vitest";
import { queryInLocale, urlInLocale } from "./locale-switch.helpers";

describe("queryInLocale", () => {
  it("keeps every parameter of the page", () => {
    const search = new URLSearchParams({ from: "dashboard", status: "ready" });

    expect(queryInLocale(search, "en")).toEqual({ from: "dashboard", status: "ready" });
  });

  it("sends sign-up back to the page asked for, in the new language", () => {
    const search = new URLSearchParams({
      redirect_url: "https://askit.site/es/demo/la-terraza",
    });

    expect(queryInLocale(search, "en")).toEqual({
      redirect_url: "https://askit.site/en/demo/la-terraza",
    });
  });

  it("returns nothing for a page without a query", () => {
    expect(queryInLocale(new URLSearchParams(), "es")).toEqual({});
  });
});

describe("urlInLocale", () => {
  it.each([
    ["https://askit.site/es/demo/la-terraza?q=1#chat", "https://askit.site/en/demo/la-terraza?q=1#chat"],
    ["https://askit.site/es", "https://askit.site/en"],
    ["/es/demo", "/en/demo"],
    ["/es/demo?from=dashboard", "/en/demo?from=dashboard"],
  ])("moves %s to English", (url, moved) => {
    expect(urlInLocale(url, "en")).toBe(moved);
  });

  it.each([
    ["https://askit.site/", "no language in the path"],
    ["https://askit.site/esto/demo", "a segment that only starts like a language"],
    ["demo/la-terraza", "a relative path"],
    ["//elsewhere.example/es/demo", "another host, without a scheme"],
    ["not a url", "something that isn't a URL"],
  ])("leaves %s as it is: %s", (url) => {
    expect(urlInLocale(url, "en")).toBe(url);
  });
});

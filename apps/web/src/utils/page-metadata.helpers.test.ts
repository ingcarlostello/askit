import { describe, expect, it } from "vitest";
import { publicPageMetadata } from "./page-metadata.helpers";

const PAGE = { path: "/privacy", title: "Privacy", description: "How", imageAlt: "Askit" };

describe("publicPageMetadata", () => {
  it("points to the page itself and to its other language", () => {
    expect(publicPageMetadata({ ...PAGE, locale: "es" }).alternates).toEqual({
      canonical: "/es/privacy",
      languages: { en: "/en/privacy", es: "/es/privacy", "x-default": "/en/privacy" },
    });
  });

  it("gives the home page its language's address", () => {
    expect(publicPageMetadata({ ...PAGE, locale: "en", path: "" }).alternates.canonical).toBe("/en");
  });

  it("names each language as Open Graph does, with the other one as an alternate", () => {
    const { openGraph } = publicPageMetadata({ ...PAGE, locale: "es" });

    expect([openGraph.locale, openGraph.alternateLocale]).toEqual(["es_CO", ["en_US"]]);
    expect([openGraph.url, openGraph.images[0].url]).toEqual(["/es/privacy", "/og-es.png"]);
  });

  it("takes English for a language it doesn't know", () => {
    expect(publicPageMetadata({ ...PAGE, locale: "fr" }).openGraph.locale).toBe("en_US");
  });
});

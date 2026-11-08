import { describe, expect, it } from "vitest";
import { locationLabel, splitAroundQuote } from "./citations.helpers";

const CONTENT = "Del huerto. Risotto de hongos y lasaña de berenjena.";

describe("splitAroundQuote", () => {
  it("splits the passage around the sentence the answer relies on", () => {
    expect(splitAroundQuote(CONTENT, "Risotto de hongos y lasaña de berenjena.")).toEqual({
      before: "Del huerto. ",
      quote: "Risotto de hongos y lasaña de berenjena.",
      after: "",
    });
  });

  it("highlights the first place the sentence appears", () => {
    expect(splitAroundQuote("Abrimos. Abrimos.", "Abrimos.")).toEqual({
      before: "",
      quote: "Abrimos.",
      after: " Abrimos.",
    });
  });

  it.each([
    ["no sentence", null],
    ["an empty sentence", ""],
    ["a sentence that isn't in the passage", "Paella valenciana."],
  ])("has nothing to highlight with %s", (_case, quote) => {
    expect(splitAroundQuote(CONTENT, quote)).toBeNull();
  });
});

describe("locationLabel", () => {
  it.each([
    [{ kind: "page", page: 2 } as const, { key: "page", values: { page: 2 } }],
    [{ kind: "slide", slide: 3 } as const, { key: "slide", values: { slide: 3 } }],
    [{ kind: "row", sheet: "Platos", row: 14 } as const, { key: "sheetRow", values: { sheet: "Platos", row: 14 } }],
    [{ kind: "row", sheet: null, row: 7 } as const, { key: "row", values: { row: 7 } }],
    [{ kind: "section", section: "Del huerto" } as const, { key: "section", values: { section: "Del huerto" } }],
  ])("names where %j is", (location, expected) => {
    expect(locationLabel(location)).toEqual(expected);
  });

  it("has nothing to add for a whole document", () => {
    expect(locationLabel({ kind: "document" })).toBeNull();
  });
});

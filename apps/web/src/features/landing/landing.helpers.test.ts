import { describe, expect, it } from "vitest";
import { ctaHref, entryMode, proHref } from "./landing.helpers";

describe("ctaHref", () => {
  it("goes to the waitlist form before launch", () => {
    expect(ctaHref("waitlist", "es")).toBe("#waitlist");
  });

  it("goes to the demo in the page's language after it, and once billing opens", () => {
    expect(ctaHref("live", "es")).toBe("/es/demo");
    expect(ctaHref("pro", "en")).toBe("/en/demo");
  });
});

describe("proHref", () => {
  it("goes to /pro in the page's language", () => {
    expect(proHref("es")).toBe("/es/pro");
  });
});

describe("entryMode", () => {
  it("keeps the live texts outside the pricing and the FAQ once billing opens", () => {
    expect(entryMode("pro")).toBe("live");
    expect(entryMode("waitlist")).toBe("waitlist");
  });
});

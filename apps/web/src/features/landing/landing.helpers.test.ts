import { describe, expect, it } from "vitest";
import { ctaHref } from "./landing.helpers";

describe("ctaHref", () => {
  it("goes to the waitlist form before launch", () => {
    expect(ctaHref("waitlist", "es")).toBe("#waitlist");
  });

  it("goes to the demo in the page's language after it", () => {
    expect(ctaHref("live", "es")).toBe("/es/demo");
  });
});

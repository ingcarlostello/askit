import { describe, expect, it } from "vitest";
import { logoPath } from "./visitor.helpers";

describe("logoPath", () => {
  it("names the logo by its widget's key, at its version", () => {
    expect(logoPath({ public_key: "pk_0123456789abcdef0123", version: "9f86d081884c7d65" })).toBe(
      "/logos/pk_0123456789abcdef0123?v=9f86d081884c7d65",
    );
  });

  it("keeps an unexpected value inside its own part of the address", () => {
    expect(logoPath({ public_key: "../x", version: "a&b=c" })).toBe("/logos/..%2Fx?v=a%26b%3Dc");
  });
});

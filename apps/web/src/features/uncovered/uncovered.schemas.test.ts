import { describe, expect, it } from "vitest";
import { uncoveredViewSchema } from "./uncovered.schemas";

describe("uncoveredViewSchema", () => {
  it("reads the view the URL names", () => {
    expect(uncoveredViewSchema.parse({ list: "off_topic", status: "dismissed", period: "90" })).toEqual({
      list: "off_topic",
      status: "dismissed",
      period: "90",
    });
  });

  it("takes the default for what's missing or unknown, even repeated", () => {
    expect(uncoveredViewSchema.parse({ list: "spam", status: ["open", "resolved"], period: "365" })).toEqual({
      list: "not_documented",
      status: "open",
      period: "30",
    });
  });
});

import { describe, expect, it } from "vitest";
import { isHexColor, readableOn } from "./color.utils";

describe("isHexColor", () => {
  it.each(["#c7f33c", "#C7F33C", "#000000"])("takes %s", (value) => {
    expect(isHexColor(value)).toBe(true);
  });

  it.each(["c7f33c", "#c7f", "#c7f33c0", "red", "#c7f33c; background:red", ""])("refuses %s", (value) => {
    expect(isHexColor(value)).toBe(false);
  });
});

describe("readableOn", () => {
  // Colors like the five the owner is offered (design 2f: lime, black,
  // terracotta, blue, green), and white.
  it.each([
    ["#c7f33c", "black"],
    ["#000000", "white"],
    ["#b5502b", "white"],
    ["#2563eb", "white"],
    ["#16a34a", "black"],
    ["#ffffff", "black"],
  ] as const)("puts the icon on %s in %s", (hex, icon) => {
    expect(readableOn(hex)).toBe(icon);
  });
});

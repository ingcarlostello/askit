import { describe, expect, it } from "vitest";
import { isHexColor, isPartialHexColor, readableOn, typedHexColor } from "./color.utils";

describe("typedHexColor", () => {
  it.each([
    ["#c7f33c", "#c7f33c"],
    ["#C7F33C", "#c7f33c"],
    ["c7f33c", "#c7f33c"],
    ["  #1D4ED8 ", "#1d4ed8"],
  ])("takes %s as %s", (text, color) => {
    expect(typedHexColor(text)).toBe(color);
  });

  it.each(["", "#c7f", "#c7f33c0", "##c7f33c", "lima", "#c7f33g"])("refuses %s", (text) => {
    expect(typedHexColor(text)).toBeNull();
  });
});

describe("isPartialHexColor", () => {
  it.each(["", "#", "#c7f", "c7f33c", "#C7F33C"])("lets %s grow into a color", (text) => {
    expect(isPartialHexColor(text)).toBe(true);
  });

  it.each(["#c7g", "lima", "#c7f33c0", "rgb(0,0,0)"])("knows %s can't become one", (text) => {
    expect(isPartialHexColor(text)).toBe(false);
  });
});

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

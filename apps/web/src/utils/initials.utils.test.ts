import { describe, expect, it } from "vitest";
import { initialsOf } from "./initials.utils";

describe("initialsOf", () => {
  it.each([
    ["La Terraza", "LT"],
    ["  el fogón ", "EF"],
    ["Restaurante y Parrilla Los Almendros del Valle", "RV"],
    ["Askit", "A"],
    ["", ""],
  ])("%j → %j", (name, initials) => {
    expect(initialsOf(name)).toBe(initials);
  });
});

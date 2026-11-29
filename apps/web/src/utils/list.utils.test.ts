import { describe, expect, it } from "vitest";
import { firstMiddleLast } from "./list.utils";

describe("firstMiddleLast", () => {
  it("takes the first, middle and last items", () => {
    expect(firstMiddleLast(["31 oct", "1 nov", "2 nov", "3 nov", "4 nov"])).toEqual(["31 oct", "2 nov", "4 nov"]);
    expect(firstMiddleLast([1, 2])).toEqual([1, 1, 2]);
  });

  it("has nothing for an empty list", () => {
    expect(firstMiddleLast([])).toEqual([]);
  });
});

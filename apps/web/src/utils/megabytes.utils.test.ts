import { describe, expect, it } from "vitest";
import { toMegabytes } from "./megabytes.utils";

const MB = 1024 * 1024;

describe("toMegabytes", () => {
  it.each([
    [0, 0],
    // A few KB still show as used space.
    [12 * 1024, 0.1],
    [3.44 * MB, 3.4],
    [10 * MB, 10],
  ])("%d bytes is %d MB", (bytes, expected) => {
    expect(toMegabytes(bytes)).toBe(expected);
  });
});

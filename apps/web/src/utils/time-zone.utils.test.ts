import { describe, expect, it } from "vitest";
import { cookieValue, isTimeZone } from "./time-zone.utils";

describe("isTimeZone", () => {
  it.each(["America/Bogota", "Europe/Madrid", "UTC"])("takes %s", (zone) => {
    expect(isTimeZone(zone)).toBe(true);
  });

  it.each(["", "Mars/Olympus", "America/Bogota; path=/"])("turns down %j", (value) => {
    expect(isTimeZone(value)).toBe(false);
  });
});

describe("cookieValue", () => {
  const cookies = "theme=dark; askit_tz=America%2FBogota; other=1";

  it("reads a cookie by its name, decoded", () => {
    expect(cookieValue(cookies, "askit_tz")).toBe("America/Bogota");
  });

  it("is null for a cookie that isn't there, even one whose name ends the same", () => {
    expect(cookieValue(cookies, "tz")).toBeNull();
  });
});

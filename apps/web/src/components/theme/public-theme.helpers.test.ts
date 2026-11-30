import { describe, expect, it } from "vitest";
import { PUBLIC_THEME_STORAGE_KEY } from "./public-theme.constants";
import { dataThemeFor, parseStoredTheme, publicThemeScript, resolveTheme } from "./public-theme.helpers";

describe("parseStoredTheme", () => {
  it("keeps light and dark", () => {
    expect(parseStoredTheme("light")).toBe("light");
    expect(parseStoredTheme("dark")).toBe("dark");
  });

  it("treats anything else as no choice", () => {
    expect(parseStoredTheme(null)).toBeNull();
    expect(parseStoredTheme("system")).toBeNull();
    expect(parseStoredTheme("DARK")).toBeNull();
  });
});

describe("resolveTheme", () => {
  it("follows the system until the visitor chooses", () => {
    expect(resolveTheme(null, true)).toBe("dark");
    expect(resolveTheme(null, false)).toBe("light");
    expect(dataThemeFor(null)).toBe("system");
  });

  it("puts the visitor's choice over the system's", () => {
    expect(resolveTheme("light", true)).toBe("light");
    expect(resolveTheme("dark", false)).toBe("dark");
    expect(dataThemeFor("dark")).toBe("dark");
  });
});

describe("publicThemeScript", () => {
  // Runs the same text the page runs inline, with a fake storage and <html>.
  function run(getItem: (key: string) => string | null): string | undefined {
    const dataset: Record<string, string> = {};
    new Function("localStorage", "document", publicThemeScript())({ getItem }, { documentElement: { dataset } });
    return dataset.theme;
  }

  it("applies the stored choice before the page paints", () => {
    expect(run((key) => (key === PUBLIC_THEME_STORAGE_KEY ? "dark" : null))).toBe("dark");
  });

  it("falls back to the system with no choice, a bad one or a blocked storage", () => {
    expect(run(() => null)).toBe("system");
    expect(run(() => "purple")).toBe("system");
    expect(
      run(() => {
        throw new Error("blocked");
      }),
    ).toBe("system");
  });
});

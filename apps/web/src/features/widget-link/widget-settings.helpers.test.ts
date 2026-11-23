import { describe, expect, it } from "vitest";
import { MAX_SITES } from "./widget-link.constants";
import { widgetSettingsSchema } from "./widget-link.schemas";
import type { WidgetSettings } from "./widget-link.types";
import {
  hasUnsavedChanges,
  isLocalUrl,
  logoFileError,
  logoSaveError,
  newSite,
  ownerGreeting,
  settingsSaveError,
  shownSite,
  siteOrigin,
  wwwTwin,
} from "./widget-settings.helpers";

// The same cases as the API's tests of allowed_origin
// (apps/api/tests/widget/test_helpers.py), so both refuse the same sites.
describe("siteOrigin", () => {
  it.each([
    ["laterraza.co", "https://laterraza.co"],
    ["www.laterraza.co", "https://www.laterraza.co"],
    ["  LaTerraza.CO  ", "https://laterraza.co"],
    ["https://laterraza.co/carta?mesa=4#arriba", "https://laterraza.co"],
    ["https://laterraza.co:443", "https://laterraza.co"],
    ["laterraza.co.", "https://laterraza.co"],
    ["tienda.mi-negocio.com.co", "https://tienda.mi-negocio.com.co"],
    ["café.example", "https://xn--caf-dma.example"],
  ])("keeps %s as %s", (typed, origin) => {
    expect(siteOrigin(typed, false)).toBe(origin);
  });

  it.each([
    "",
    "laterraza",
    "http://laterraza.co",
    "ftp://laterraza.co",
    "https://laterraza.co:8443",
    "https://dueño:clave@laterraza.co",
    "*.laterraza.co",
    "laterraza.co https://otro.example",
    "laterraza.co;",
    "-laterraza.co",
    "laterraza-.co",
    "la_terraza.co",
    "laterraza.123",
    "203.0.113.7",
    "[2001:db8::1]",
    "localhost",
    "http://localhost:5500",
    `${"a".repeat(64)}.co`,
    `${`${"a".repeat(60)}.`.repeat(5)}co`,
  ])("refuses %s", (typed) => {
    expect(siteOrigin(typed, false)).toBeNull();
  });

  it.each([
    ["http://localhost:5500", "http://localhost:5500"],
    ["http://127.0.0.1:5500/index.html", "http://127.0.0.1:5500"],
    ["localhost:5500", "http://localhost:5500"],
    ["laterraza.co", "https://laterraza.co"],
  ])("on a development machine, also keeps %s as %s", (typed, origin) => {
    expect(siteOrigin(typed, true)).toBe(origin);
  });

  it("refuses a local site with credentials even on a development machine", () => {
    expect(siteOrigin("http://dev:clave@localhost:5500", true)).toBeNull();
  });
});

describe("shownSite", () => {
  it("lists a site without https://, and a local one as it is", () => {
    expect([shownSite("https://laterraza.co"), shownSite("http://localhost:5500")]).toEqual([
      "laterraza.co",
      "http://localhost:5500",
    ]);
  });
});

describe("newSite", () => {
  const sites = ["https://laterraza.co"];

  it("gives the typed site's origin, for the end of the list", () => {
    expect(newSite(sites, "https://www.laterraza.co/carta", false)).toEqual({
      ok: true,
      value: "https://www.laterraza.co",
    });
  });

  it.each([
    ["laterraza", "invalid"],
    ["https://LaTerraza.co/carta", "duplicate"],
  ])("refuses %s as %s", (typed, error) => {
    expect(newSite(sites, typed, false)).toEqual({ ok: false, error });
  });

  it("refuses a new site once the list is full", () => {
    const full = Array.from({ length: MAX_SITES }, (_, index) => `https://sitio${index}.co`);

    expect(newSite(full, "laterraza.co", false)).toEqual({ ok: false, error: "full" });
  });
});

describe("wwwTwin", () => {
  it.each([
    ["https://laterraza.co", "https://www.laterraza.co"],
    ["https://laterraza.com.co", "https://www.laterraza.com.co"],
    ["https://mi-negocio.org.mx", "https://www.mi-negocio.org.mx"],
  ])("offers %s's twin, %s", (origin, twin) => {
    expect(wwwTwin(origin)).toBe(twin);
  });

  it.each([
    "https://www.laterraza.co",
    "https://tienda.laterraza.co",
    "https://tienda.laterraza.com.co",
    "http://localhost:5500",
    "https://localhost:5500",
  ])("offers none for %s", (origin) => {
    expect(wwwTwin(origin)).toBeNull();
  });
});

describe("hasUnsavedChanges", () => {
  const saved: WidgetSettings = {
    enabled: true,
    color: "#c7f33c",
    position: "right",
    allowed_origins: ["https://laterraza.co", "https://www.laterraza.co"],
  };

  it("has none while the form is what's saved", () => {
    expect(hasUnsavedChanges({ ...saved, allowed_origins: [...saved.allowed_origins] }, saved)).toBe(false);
  });

  it.each([
    ["the switch", { enabled: false }],
    ["the color", { color: "#262626" }],
    ["the side", { position: "left" as const }],
    ["a site removed", { allowed_origins: ["https://laterraza.co"] }],
    ["the same sites in another order", { allowed_origins: ["https://www.laterraza.co", "https://laterraza.co"] }],
  ])("has some after changing %s", (_change, changes) => {
    expect(hasUnsavedChanges({ ...saved, ...changes }, saved)).toBe(true);
  });
});

describe("settingsSaveError", () => {
  it("names the site the API turned down by its place in the list", () => {
    expect(settingsSaveError({ code: "INVALID_ORIGIN", params: { index: 2 } })).toEqual({ reason: "site", index: 2 });
  });

  it.each([
    { code: "INVALID_ORIGIN" },
    { code: "BUSINESS_NAME_REQUIRED" },
    { code: "DEMO_BUSINESS" },
    { code: "NETWORK_ERROR" },
  ])("says anything else, as %o, as a failed save", (error) => {
    expect(settingsSaveError(error)).toEqual({ reason: "save" });
  });
});

describe("isLocalUrl", () => {
  it.each([
    ["http://localhost:3000", true],
    ["http://127.0.0.1:3000", true],
    ["https://askit.site", false],
  ])("%s runs on this machine: %s", (url, isLocal) => {
    expect(isLocalUrl(url)).toBe(isLocal);
  });
});

describe("logoFileError", () => {
  const KB = 1024;

  it.each(["logo.png", "LOGO.JPG", "logo.jpeg", "logo.webp"])("takes %s up to 256 KB", (name) => {
    expect(logoFileError({ name, size: 256 * KB })).toBeNull();
  });

  it.each([
    [{ name: "logo.gif", size: KB }, "format"],
    [{ name: "logo.svg", size: KB }, "format"],
    [{ name: "logo", size: KB }, "format"],
    [{ name: "logo.png", size: 256 * KB + 1 }, "size"],
  ])("refuses %o for its %s", (file, error) => {
    expect(logoFileError(file)).toBe(error);
  });
});

describe("logoSaveError", () => {
  it.each([
    [{ code: "UNSUPPORTED_LOGO_FORMAT" }, "format"],
    [{ code: "LOGO_TOO_LARGE", params: { limit_bytes: 262144 } }, "size"],
    [{ code: "LOGO_UNREADABLE" }, "unreadable"],
    [{ code: "BUSINESS_NAME_REQUIRED" }, "save"],
    [{ code: "NETWORK_ERROR" }, "save"],
  ])("says %o as %s", (error, key) => {
    expect(logoSaveError(error)).toBe(key);
  });
});

describe("ownerGreeting", () => {
  const both = { greeting_en: "Hello from La Terraza", greeting_es: "Hola desde La Terraza" };

  it("greets in the dashboard's language", () => {
    expect([ownerGreeting(both, "en"), ownerGreeting(both, "es")]).toEqual(["Hello from La Terraza", "Hola desde La Terraza"]);
  });

  it("uses the other language when one is missing, as the widget does", () => {
    expect(ownerGreeting({ greeting_en: null, greeting_es: "Hola" }, "en")).toBe("Hola");
  });

  it("leaves the greeting to Askit without one", () => {
    expect(ownerGreeting({ greeting_en: null, greeting_es: "" }, "es")).toBeNull();
  });
});

describe("widgetSettingsSchema", () => {
  const settings = {
    enabled: true,
    color: "#C7F33C",
    position: "right",
    allowed_origins: ["https://laterraza.co"],
  };

  it("takes the form's settings", () => {
    expect(widgetSettingsSchema.safeParse(settings).success).toBe(true);
  });

  it.each([
    ["a color that isn't #rrggbb", { color: "lime" }],
    ["a side that doesn't exist", { position: "top" }],
    ["more than 20 sites", { allowed_origins: Array.from({ length: 21 }, (_, index) => `https://s${index}.co`) }],
    ["a site longer than the API takes", { allowed_origins: [`https://${"a".repeat(300)}.co`] }],
  ])("refuses %s", (_case, changes) => {
    expect(widgetSettingsSchema.safeParse({ ...settings, ...changes }).success).toBe(false);
  });
});

import { describe, expect, it } from "vitest";
import { routing } from "@/i18n/routing";
import { LOADER_LOCALES } from "./loader.constants";
import { bubbleConfig, configUrl, isSmallScreen, loaderLocale, windowMessage, windowUrl } from "./loader.helpers";

const KEY = "pk_0123456789abcdef0123";
const TEXTS = {
  open: "Abrir el chat con La Terraza",
  openUnread: "Abrir el chat con La Terraza, respuesta nueva",
  close: "Cerrar el chat",
  window: "Chat con La Terraza",
  failedTitle: "No pudimos abrir el chat",
  failedDetail: "Revisa tu conexión o vuelve a intentarlo en un momento.",
  dismiss: "Cerrar",
  retry: "Reintentar",
};
const CONFIG = { name: "La Terraza", color: "#c7f33c", position: "right", texts: TEXTS };

describe("LOADER_LOCALES", () => {
  it("are the app's languages", () => {
    expect([...LOADER_LOCALES]).toEqual([...routing.locales]);
  });
});

describe("loaderLocale", () => {
  it.each([
    [["es-CO", "es", "en"], "es"],
    [["fr-FR", "es-ES"], "es"],
    [["en-US", "es"], "en"],
    [["fr-FR", "de"], "en"],
    [[], "en"],
  ])("opens the window for %o in %s", (languages, locale) => {
    expect(loaderLocale(languages)).toBe(locale);
  });
});

describe("the loader's addresses", () => {
  it("asks askit.site how to draw the bubble, in the visitor's language", () => {
    expect(configUrl("https://askit.site", KEY, "es")).toBe(`https://askit.site/api/widget/${KEY}?locale=es`);
  });

  it("opens the window on the site around it", () => {
    expect(windowUrl("https://askit.site", "es", KEY, "https://laterraza.co")).toBe(
      `https://askit.site/es/embed/${KEY}?site=https%3A%2F%2Flaterraza.co`,
    );
  });
});

describe("bubbleConfig", () => {
  it("takes askit.site's answer", () => {
    expect(bubbleConfig(CONFIG)).toEqual(CONFIG);
  });

  it.each([
    ["no answer", null],
    ["a color that isn't #rrggbb", { ...CONFIG, color: "red" }],
    ["a side that isn't one", { ...CONFIG, position: "top" }],
    ["a missing text", { ...CONFIG, texts: { ...TEXTS, retry: undefined } }],
    ["no texts", { ...CONFIG, texts: "Abrir" }],
  ])("draws no bubble for %s", (_case, data) => {
    expect(bubbleConfig(data)).toBeNull();
  });
});

describe("windowMessage", () => {
  it.each(["ready", "close", "unread"])("reads the window's %s", (type) => {
    expect(windowMessage({ source: "askit", type })).toBe(type);
  });

  it.each([{ source: "askit", type: "open" }, { source: "other", type: "close" }, "close", null])(
    "ignores %o",
    (data) => {
      expect(windowMessage(data)).toBeNull();
    },
  );
});

describe("isSmallScreen", () => {
  it("fills a phone's screen, up to 639 px", () => {
    expect([isSmallScreen(390), isSmallScreen(639), isSmallScreen(640)]).toEqual([true, true, false]);
  });
});

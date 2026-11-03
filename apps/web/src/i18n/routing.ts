import { defineRouting } from "next-intl/routing";

export const routing = defineRouting({
  locales: ["en", "es"],
  // "/" always opens in English; Spanish is reached with the switcher or /es.
  defaultLocale: "en",
  localeDetection: false,
});

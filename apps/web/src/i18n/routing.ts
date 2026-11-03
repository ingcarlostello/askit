import { defineRouting } from "next-intl/routing";

export const routing = defineRouting({
  locales: ["en", "es"],
  // Used when the browser asks for a language we don't support.
  defaultLocale: "en",
});

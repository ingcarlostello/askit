import { defineRouting } from "next-intl/routing";

export const routing = defineRouting({
  locales: ["en", "es"],
  // "/" always opens in English; Spanish is reached with the switcher or /es.
  defaultLocale: "en",
  localeDetection: false,
  // The pages' HTML has the hreflang links; next-intl's Link header gave
  // another x-default, an address that redirects.
  alternateLinks: false,
});

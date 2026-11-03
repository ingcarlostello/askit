import type { Metadata } from "next";
import { routing } from "@/i18n/routing";

// Canonical and hreflang links for one page in every locale. A page sets its
// own so the home page's alternates from the locale layout don't leak into it.
export function legalAlternates(locale: string, path: string): Metadata["alternates"] {
  return {
    canonical: `/${locale}${path}`,
    languages: {
      ...Object.fromEntries(routing.locales.map((l) => [l, `/${l}${path}`])),
      "x-default": `/${routing.defaultLocale}${path}`,
    },
  };
}

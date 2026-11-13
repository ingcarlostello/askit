import type { MetadataRoute } from "next";
import { routing } from "@/i18n/routing";
import { env } from "@/lib/env";
import { LEGAL_PATHS } from "@/lib/site.constants";

// Public pages without the locale prefix. The design-system page is left out:
// it is marked noindex.
const PUBLIC_PATHS = ["", ...Object.values(LEGAL_PATHS)];

function pageUrl(locale: string, path: string): string {
  return new URL(`/${locale}${path}`, env.NEXT_PUBLIC_APP_URL).toString();
}

export default function sitemap(): MetadataRoute.Sitemap {
  return PUBLIC_PATHS.flatMap((path) =>
    routing.locales.map((locale) => ({
      url: pageUrl(locale, path),
      alternates: {
        languages: {
          ...Object.fromEntries(routing.locales.map((l) => [l, pageUrl(l, path)])),
          "x-default": pageUrl(routing.defaultLocale, path),
        },
      },
    })),
  );
}

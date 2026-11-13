import type { Metadata } from "next";
import { hasLocale } from "next-intl";
import { routing } from "@/i18n/routing";

type Locale = (typeof routing.locales)[number];

// Each language as Open Graph writes it (language_TERRITORY). Askit's Spanish
// is Colombia's.
const OG_LOCALES = { en: "en_US", es: "es_CO" } as const satisfies Record<Locale, string>;

type PublicPage = {
  locale: string;
  // The page's path without the language, "" for the home page.
  path: string;
  title: string;
  description: string;
  // The preview image's description (landing.metadata.ogAlt).
  imageAlt: string;
};

// The metadata of a public page, the landing or a legal page (plan, 7o): its
// title and description, its canonical address and its other language, and
// what a shared link shows. A page without it (noindex) inherits no hreflang.
// Next replaces a parent's openGraph instead of merging it, so each public
// page sets all of it.
export function publicPageMetadata({ locale, path, title, description, imageAlt }: PublicPage) {
  const known: Locale = hasLocale(routing.locales, locale) ? locale : routing.defaultLocale;
  return {
    title,
    description,
    alternates: {
      canonical: `/${known}${path}`,
      languages: {
        ...Object.fromEntries(routing.locales.map((l) => [l, `/${l}${path}`])),
        "x-default": `/${routing.defaultLocale}${path}`,
      },
    },
    openGraph: {
      title,
      description,
      url: `/${known}${path}`,
      siteName: "Askit",
      type: "website",
      locale: OG_LOCALES[known],
      alternateLocale: routing.locales.filter((l) => l !== known).map((l) => OG_LOCALES[l]),
      // Brand kit v1 (plan 1.4): public/og-es.png and public/og-en.png.
      images: [{ url: `/og-${known}.png`, width: 1200, height: 630, alt: imageAlt }],
    },
    twitter: { card: "summary_large_image" },
  } satisfies Metadata;
}

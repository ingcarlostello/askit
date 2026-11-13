"use client";

import { esES } from "@clerk/localizations";
import { ClerkProvider } from "@clerk/nextjs";
import type { ComponentProps } from "react";
import { deepMerge } from "@/utils/deep-merge.utils";

type ClerkProviderProps = ComponentProps<typeof ClerkProvider>;

type ClerkLocalizedProviderProps = Omit<ClerkProviderProps, "localization" | "appearance"> & {
  locale: string;
  // auth.clerk from messages/*.json, with Clerk's own keys.
  texts: Record<string, unknown>;
};

// Pill buttons and inputs, as in the design system; colors and font come from
// the --clerk-* variables in globals.css. Clerk's styles sit in the "clerk"
// CSS layer, below Tailwind's utilities, so these classes win.
const APPEARANCE = {
  cssLayerName: "clerk",
  elements: {
    cardBox: "rounded-xl shadow-card",
    formButtonPrimary: "rounded-full",
    formFieldInput: "rounded-full",
    socialButtonsBlockButton: "rounded-full",
    avatarBox: "size-11",
  },
};

// Clerk, with its translation put together in the browser (plan, 7n): passed
// from the server, the whole translation went into each page's HTML, twice
// with Cache Components; here it ships in a script the browser caches. English
// is Clerk's own language, so only the Spanish translation ships. Askit's texts
// go over it: the sign-in and sign-up screens in «tú», and what Clerk's Spanish
// leaves in English (plan, 7o).
export function ClerkLocalizedProvider({ locale, texts, ...props }: ClerkLocalizedProviderProps) {
  const base = locale === "es" ? esES : {};
  // as: auth.clerk mirrors Clerk's own keys, and check:i18n keeps it the same
  // in both languages.
  const localization = deepMerge(base, texts) as ClerkProviderProps["localization"];

  return <ClerkProvider {...props} appearance={APPEARANCE} localization={localization} />;
}

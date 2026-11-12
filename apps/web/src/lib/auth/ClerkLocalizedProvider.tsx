"use client";

import { esES } from "@clerk/localizations";
import { ClerkProvider } from "@clerk/nextjs";
import type { ComponentProps } from "react";

// The texts of the main sign-in and sign-up screens, from messages/*.json:
// Clerk's Spanish leaves one in English and uses "usted" where Askit says "tú".
export type ClerkTexts = {
  emailPlaceholder: string;
  passwordPlaceholder: string;
  newPasswordPlaceholder: string;
  signUpLink: string;
  // The consent box links the terms and the data policy (plan, 7j), whose URLs
  // are set in Clerk's dashboard. It keeps Clerk's own {{ … }} template.
  legalConsent?: string;
};

type ClerkLocalizedProviderProps = Omit<
  ComponentProps<typeof ClerkProvider>,
  "localization" | "appearance"
> & {
  locale: string;
  texts: ClerkTexts;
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

// Clerk, with its translation put together in the browser (plan, 7n). Passed
// from the server, the whole translation went into each page's HTML, twice
// with Cache Components; here it ships in a script the browser caches. English
// is Clerk's own language, so only the Spanish translation ships.
export function ClerkLocalizedProvider({ locale, texts, ...props }: ClerkLocalizedProviderProps) {
  return (
    <ClerkProvider {...props} appearance={APPEARANCE} localization={clerkLocalization(locale, texts)} />
  );
}

function clerkLocalization(locale: string, texts: ClerkTexts) {
  const base = locale === "es" ? esES : undefined;
  const legalConsent = base?.signUp?.legalConsent;
  return {
    ...base,
    formFieldInputPlaceholder__emailAddress: texts.emailPlaceholder,
    formFieldInputPlaceholder__password: texts.passwordPlaceholder,
    formFieldInputPlaceholder__signUpPassword: texts.newPasswordPlaceholder,
    signIn: { ...base?.signIn, start: { ...base?.signIn?.start, actionLink: texts.signUpLink } },
    signUp: {
      ...base?.signUp,
      legalConsent: {
        ...legalConsent,
        checkbox: {
          ...legalConsent?.checkbox,
          ...(texts.legalConsent !== undefined && {
            label__termsOfServiceAndPrivacyPolicy: texts.legalConsent,
          }),
        },
      },
    },
  };
}

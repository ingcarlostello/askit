import { ClerkProvider } from "@clerk/nextjs";
import { enUS, esES } from "@clerk/localizations";
import { getTranslations } from "next-intl/server";
import type { ReactNode } from "react";
import { DEMO_PATH } from "@/lib/site.constants";
import { DASHBOARD_HOME_PATH, SIGN_IN_PATH, SIGN_UP_PATH } from "./auth.constants";

// Pill buttons and inputs, as in the design system; colors and font come from
// the --clerk-* variables in globals.css. Clerk's styles sit in the "clerk"
// CSS layer, below Tailwind's utilities, so these classes win.
const appearance = {
  cssLayerName: "clerk",
  elements: {
    cardBox: "rounded-xl shadow-card",
    formButtonPrimary: "rounded-full",
    formFieldInput: "rounded-full",
    socialButtonsBlockButton: "rounded-full",
    avatarBox: "size-11",
  },
};

// Clerk's own translation, with the texts of the main sign-in and sign-up
// screens taken from messages/*.json: Clerk's Spanish leaves one in English
// and uses "usted" where Askit says "tú".
async function clerkLocalization(locale: string) {
  const t = await getTranslations({ locale, namespace: "auth.clerk" });
  const base = locale === "es" ? esES : enUS;
  const legalConsent = base.signUp?.legalConsent;
  // The sign-up box links the terms and the data processing policy (plan,
  // 7j), whose URLs are set in Clerk's dashboard. Raw, since the text keeps
  // Clerk's own {{ … }} template, which next-intl would take for its braces.
  const legalConsentLabel: unknown = t.raw("legalConsent");
  return {
    ...base,
    formFieldInputPlaceholder__emailAddress: t("emailPlaceholder"),
    formFieldInputPlaceholder__password: t("passwordPlaceholder"),
    formFieldInputPlaceholder__signUpPassword: t("newPasswordPlaceholder"),
    signIn: { ...base.signIn, start: { ...base.signIn?.start, actionLink: t("signUpLink") } },
    signUp: {
      ...base.signUp,
      legalConsent: {
        ...legalConsent,
        checkbox: {
          ...legalConsent?.checkbox,
          label__termsOfServiceAndPrivacyPolicy:
            typeof legalConsentLabel === "string"
              ? legalConsentLabel
              : legalConsent?.checkbox?.label__termsOfServiceAndPrivacyPolicy,
        },
      },
    },
  };
}

// Clerk only on the dashboard, the demo and the sign-in pages: the landing
// never loads it. Inside <body>, as Cache Components require. A new account
// is a demo visitor's, so it lands in the demo unless sign-up was given a
// page to go back to (src/proxy.ts).
export async function AuthProvider({ locale, children }: { locale: string; children: ReactNode }) {
  const prefix = `/${locale}`;

  return (
    <ClerkProvider
      localization={await clerkLocalization(locale)}
      signInUrl={prefix + SIGN_IN_PATH}
      signUpUrl={prefix + SIGN_UP_PATH}
      signInFallbackRedirectUrl={prefix + DASHBOARD_HOME_PATH}
      signUpFallbackRedirectUrl={prefix + DEMO_PATH}
      afterSignOutUrl={prefix}
      appearance={appearance}
    >
      {children}
    </ClerkProvider>
  );
}

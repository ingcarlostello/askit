import { getTranslations } from "next-intl/server";
import type { ReactNode } from "react";
import { DEMO_PATH } from "@/lib/site.constants";
import { DASHBOARD_HOME_PATH, SIGN_IN_PATH, SIGN_UP_PATH } from "./auth.constants";
import { ClerkLocalizedProvider } from "./ClerkLocalizedProvider";

// Clerk only on the dashboard, the demo and the sign-in pages: the landing
// never loads it. Inside <body>, as Cache Components require. A new account
// is a demo visitor's, so it lands in the demo unless sign-up was given a
// page to go back to (src/proxy.ts). The server sends only Askit's own texts;
// Clerk's translation is put together in the browser.
export async function AuthProvider({ locale, children }: { locale: string; children: ReactNode }) {
  const t = await getTranslations({ locale, namespace: "auth.clerk" });
  // Raw, since the text keeps Clerk's own {{ … }} template, which next-intl
  // would take for its braces.
  const legalConsent: unknown = t.raw("legalConsent");
  const prefix = `/${locale}`;

  return (
    <ClerkLocalizedProvider
      locale={locale}
      texts={{
        emailPlaceholder: t("emailPlaceholder"),
        passwordPlaceholder: t("passwordPlaceholder"),
        newPasswordPlaceholder: t("newPasswordPlaceholder"),
        signUpLink: t("signUpLink"),
        legalConsent: typeof legalConsent === "string" ? legalConsent : undefined,
      }}
      signInUrl={prefix + SIGN_IN_PATH}
      signUpUrl={prefix + SIGN_UP_PATH}
      signInFallbackRedirectUrl={prefix + DASHBOARD_HOME_PATH}
      signUpFallbackRedirectUrl={prefix + DEMO_PATH}
      afterSignOutUrl={prefix}
    >
      {children}
    </ClerkLocalizedProvider>
  );
}

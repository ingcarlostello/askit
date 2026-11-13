import { getTranslations } from "next-intl/server";
import type { ReactNode } from "react";
import { DEMO_PATH } from "@/lib/site.constants";
import { isPlainObject } from "@/utils/deep-merge.utils";
import { DASHBOARD_HOME_PATH, SIGN_IN_PATH, SIGN_UP_PATH } from "./auth.constants";
import { ClerkLocalizedProvider } from "./ClerkLocalizedProvider";

// Clerk only on the dashboard, the demo and the sign-in pages: the landing
// never loads it. Inside <body>, as Cache Components require. A new account
// is a demo visitor's, so it lands in the demo unless sign-up was given a
// page to go back to (src/proxy.ts). The server sends only Askit's own texts;
// Clerk's translation is put together in the browser.
export async function AuthProvider({ locale, children }: { locale: string; children: ReactNode }) {
  const t = await getTranslations({ locale, namespace: "auth" });
  // Raw: the texts keep Clerk's own {{ … }} templates, which next-intl would
  // take for its braces.
  const texts: unknown = t.raw("clerk");
  const prefix = `/${locale}`;

  return (
    <ClerkLocalizedProvider
      locale={locale}
      texts={isPlainObject(texts) ? texts : {}}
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

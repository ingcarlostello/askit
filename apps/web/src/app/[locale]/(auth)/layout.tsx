import type { Metadata } from "next";
import { setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { LocaleSwitcherKeepingQuery } from "@/components/LocaleSwitcher";
import { PageViews } from "@/components/PageViews";
import { ThemeToggle } from "@/components/theme/ThemeToggle";
import { PublicThemeScript } from "@/components/theme/PublicThemeScript";
import { Skeleton } from "@/components/ui";
import { CLIENT_NAMESPACES } from "@/i18n/client-namespaces.constants";
import { ClientMessages } from "@/i18n/ClientMessages";
import { Link } from "@/i18n/navigation";
import { AuthProvider } from "@/lib/auth/AuthProvider";

export const metadata: Metadata = { robots: { index: false } };

// Sign-in and sign-up: the logo, the language and theme switches and Clerk's
// card. Clerk's texts come from AuthProvider; the browser only needs the switches'.
export default async function AuthLayout({ children, params }: LayoutProps<"/[locale]">) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <AuthProvider locale={locale}>
      <ClientMessages namespaces={CLIENT_NAMESPACES.auth}>
        <PublicThemeScript />
        <div className="flex flex-1 flex-col">
          <header className="flex items-center justify-between gap-4 px-4 py-3 sm:px-8">
            <Link href="/" className="rounded-full">
              <AskitLogo title="Askit" className="h-8" />
            </Link>
            <div className="flex items-center gap-2">
              {/* It reads the URL, redirect_url included; the placeholder keeps its size. */}
              <Suspense fallback={<Skeleton className="h-12 w-27" />}>
                <LocaleSwitcherKeepingQuery />
              </Suspense>
              <ThemeToggle />
            </div>
          </header>
          <main className="flex flex-1 justify-center px-4 pt-6 pb-12 sm:items-center">
            {/* Clerk reads the URL of these catch-all routes, known only per request. */}
            <Suspense fallback={<Skeleton className="h-120 w-full max-w-100 rounded-xl" />}>
              {children}
            </Suspense>
          </main>
        </div>
        <PageViews />
      </ClientMessages>
    </AuthProvider>
  );
}

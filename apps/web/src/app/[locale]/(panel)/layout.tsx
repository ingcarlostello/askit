import type { Metadata } from "next";
import { headers } from "next/headers";
import { setRequestLocale } from "next-intl/server";
import { PageViews } from "@/components/PageViews";
import { getAccount } from "@/features/account/account.service";
import { DashboardPreferences } from "@/features/account/components/DashboardPreferences";
import { PRO_SETUP_PATH } from "@/features/billing/billing.constants";
import { getBillingStatus } from "@/features/billing/billing.service";
import { DashboardShell } from "@/features/dashboard/components/DashboardShell";
import { DASHBOARD_PATHS, NOT_OWNER_HREF, PAGE_PATH_HEADER } from "@/features/dashboard/dashboard.constants";
import { hrefForLocale } from "@/features/dashboard/dashboard.helpers";
import { getDashboardAccess } from "@/features/dashboard/dashboard.service";
import { CLIENT_NAMESPACES } from "@/i18n/client-namespaces.constants";
import { ClientMessages } from "@/i18n/ClientMessages";
import { redirect } from "@/i18n/navigation";
import { routing } from "@/i18n/routing";
import { AuthProvider } from "@/lib/auth/AuthProvider";
import { requireSignedIn } from "@/lib/auth/session";

export const metadata: Metadata = { robots: { index: false } };

// The session is read before rendering, so this segment is allowed to block
// (`instant = false` only turns off Next's instant and static-shell checks).
// Nothing of the dashboard renders without a session. A signed-out visitor
// is normally sent to sign-in with a 307 by src/proxy.ts; this check is the
// protection, and redirects in-page for any path the proxy doesn't cover
// (ADRs 0004 and 0005). Then the API says whether the dashboard is this
// account's (plans 7g and 8.4): anyone without access goes to the demo, which
// says why, and a payment on its way to "Setting up your assistant". A plan
// that ended or stopped paying gets the limited dashboard, with only Billing
// and Account open (design 2g). The account's language rules the dashboard
// (plan, 8.7b): a page in the other one goes to the same page in it before
// anything draws. Its theme and card shadow dress the dashboard (8.7c), and
// the header changes its language and theme too (v194).
export const instant = false;

export default async function DashboardLayout({ children, params }: LayoutProps<"/[locale]">) {
  const { locale } = await params;
  setRequestLocale(locale);
  await requireSignedIn(locale);
  // The plan and the account's settings are read alongside, once per request:
  // the plan for the Pro badge and each section's notice or lock (PlanGate),
  // the settings for the language here and the time zone in the pages.
  const [access, , account] = await Promise.all([getDashboardAccess(), getBillingStatus(locale), getAccount()]);
  if (access === "notOwner") {
    redirect({ href: NOT_OWNER_HREF, locale });
  }
  if (access === "pending") {
    redirect({ href: PRO_SETUP_PATH, locale });
  }
  const accountLocale = account.ok ? account.value.locale : null;
  if (accountLocale !== null && accountLocale !== locale) {
    // src/proxy.ts hands over the page's path on its load; without it, the page stays.
    const path = (await headers()).get(PAGE_PATH_HEADER);
    const href = path === null ? null : hrefForLocale(path, accountLocale, routing.locales, DASHBOARD_PATHS);
    if (href !== null) redirect({ href, locale: accountLocale });
  }
  // The account's settings (plan, 8.7 and v194), for its look and the header's
  // switchers; until it saves a language, the page's is its own. Null if they
  // couldn't be read: the dashboard is light, with no switchers.
  const preferences = account.ok
    ? { ...account.value, locale: account.value.locale ?? (locale === "es" ? "es" : "en") }
    : null;

  return (
    <AuthProvider locale={locale}>
      <ClientMessages namespaces={CLIENT_NAMESPACES.dashboard}>
        <DashboardPreferences initial={preferences}>
          <DashboardShell isLimited={access === "limited"}>{children}</DashboardShell>
        </DashboardPreferences>
        <PageViews />
      </ClientMessages>
    </AuthProvider>
  );
}

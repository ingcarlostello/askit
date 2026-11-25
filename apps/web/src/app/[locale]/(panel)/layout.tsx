import type { Metadata } from "next";
import { setRequestLocale } from "next-intl/server";
import { PageViews } from "@/components/PageViews";
import { PRO_SETUP_PATH } from "@/features/billing/billing.constants";
import { getBillingStatus } from "@/features/billing/billing.service";
import { DashboardShell } from "@/features/dashboard/components/DashboardShell";
import { NOT_OWNER_HREF } from "@/features/dashboard/dashboard.constants";
import { getDashboardAccess } from "@/features/dashboard/dashboard.service";
import { CLIENT_NAMESPACES } from "@/i18n/client-namespaces.constants";
import { ClientMessages } from "@/i18n/ClientMessages";
import { redirect } from "@/i18n/navigation";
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
// open (design 2g).
export const instant = false;

export default async function DashboardLayout({ children, params }: LayoutProps<"/[locale]">) {
  const { locale } = await params;
  setRequestLocale(locale);
  await requireSignedIn(locale);
  // The plan is read alongside, once per request, for the Pro badge and each
  // section's notice or lock (PlanGate).
  const [access] = await Promise.all([getDashboardAccess(), getBillingStatus(locale)]);
  if (access === "notOwner") {
    redirect({ href: NOT_OWNER_HREF, locale });
  }
  if (access === "pending") {
    redirect({ href: PRO_SETUP_PATH, locale });
  }

  return (
    <AuthProvider locale={locale}>
      <ClientMessages namespaces={CLIENT_NAMESPACES.dashboard}>
        <DashboardShell isLimited={access === "limited"}>{children}</DashboardShell>
        <PageViews />
      </ClientMessages>
    </AuthProvider>
  );
}

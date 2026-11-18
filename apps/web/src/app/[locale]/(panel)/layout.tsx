import type { Metadata } from "next";
import { setRequestLocale } from "next-intl/server";
import { PageViews } from "@/components/PageViews";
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
// account's (plan, 7g): anyone else goes to the demo, which says why.
export const instant = false;

export default async function DashboardLayout({ children, params }: LayoutProps<"/[locale]">) {
  const { locale } = await params;
  setRequestLocale(locale);
  await requireSignedIn(locale);
  if ((await getDashboardAccess()) === "notOwner") {
    redirect({ href: NOT_OWNER_HREF, locale });
  }

  return (
    <AuthProvider locale={locale}>
      <ClientMessages namespaces={CLIENT_NAMESPACES.dashboard}>
        <DashboardShell>{children}</DashboardShell>
        <PageViews />
      </ClientMessages>
    </AuthProvider>
  );
}

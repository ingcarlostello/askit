import type { Metadata } from "next";
import { setRequestLocale } from "next-intl/server";
import { DashboardShell } from "@/features/dashboard/components/DashboardShell";
import { AuthProvider } from "@/lib/auth/AuthProvider";
import { requireOwner } from "@/lib/auth/session";

export const metadata: Metadata = { robots: { index: false } };

// The session is read before rendering, so this segment is allowed to block
// (`instant = false` only turns off Next's instant and static-shell checks).
// Nothing of the dashboard renders without a session. A signed-out visitor
// is normally sent to sign-in with a 307 by src/proxy.ts; this check is the
// protection, and redirects in-page for any path the proxy doesn't cover
// (ADRs 0004 and 0005).
export const instant = false;

export default async function DashboardLayout({ children, params }: LayoutProps<"/[locale]">) {
  const { locale } = await params;
  setRequestLocale(locale);
  await requireOwner(locale);

  return (
    <AuthProvider locale={locale}>
      <DashboardShell>{children}</DashboardShell>
    </AuthProvider>
  );
}

import type { Metadata } from "next";
import { setRequestLocale } from "next-intl/server";
import { DashboardShell } from "@/features/dashboard/components/DashboardShell";
import { AuthProvider } from "@/lib/auth/AuthProvider";
import { requireOwner } from "@/lib/auth/session";

export const metadata: Metadata = { robots: { index: false } };

// Blocks until the session is checked, so a signed-out visitor is redirected
// before any of the dashboard is sent, instead of seeing its frame stream in
// first (ADR 0004).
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

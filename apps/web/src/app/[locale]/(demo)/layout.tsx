import type { Metadata } from "next";
import { setRequestLocale } from "next-intl/server";
import { PageViews } from "@/components/PageViews";
import { PublicThemeScript } from "@/components/theme/PublicThemeScript";
import { DemoShell } from "@/features/demo/components/DemoShell";
import { CLIENT_NAMESPACES } from "@/i18n/client-namespaces.constants";
import { ClientMessages } from "@/i18n/ClientMessages";
import { AuthProvider } from "@/lib/auth/AuthProvider";
import { requireSignedIn } from "@/lib/auth/session";

export const metadata: Metadata = { robots: { index: false } };

// The demo is for signed-up visitors (plan, Phase 7). As in the dashboard, the
// session is read before rendering, so this segment is allowed to block, and
// this check is the protection (ADRs 0004 and 0005).
export const instant = false;

export default async function DemoLayout({ children, params }: LayoutProps<"/[locale]">) {
  const { locale } = await params;
  setRequestLocale(locale);
  await requireSignedIn(locale);

  return (
    <AuthProvider locale={locale}>
      <ClientMessages namespaces={CLIENT_NAMESPACES.demo}>
        <PublicThemeScript />
        <DemoShell>{children}</DemoShell>
        <PageViews />
      </ClientMessages>
    </AuthProvider>
  );
}

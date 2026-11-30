import { setRequestLocale } from "next-intl/server";
import { PageViews } from "@/components/PageViews";
import { PublicThemeScript } from "@/components/theme/PublicThemeScript";
import { LandingFooter } from "@/features/landing/components/LandingFooter";
import { LegalHeader } from "@/features/legal/components/LegalHeader";
import { CLIENT_NAMESPACES } from "@/i18n/client-namespaces.constants";
import { ClientMessages } from "@/i18n/ClientMessages";

// Frame shared by the legal pages: logo, language and theme on top, the
// landing's footer below.
export default async function LegalLayout({ children, params }: LayoutProps<"/[locale]">) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <ClientMessages namespaces={CLIENT_NAMESPACES.legal}>
      <PublicThemeScript />
      <div className="flex-1 bg-control pr-[max(20px,env(safe-area-inset-right))] pl-[max(20px,env(safe-area-inset-left))]">
        <div className="mx-auto max-w-300">
          <LegalHeader />
          <main className="pb-16">{children}</main>
          <LandingFooter />
        </div>
      </div>
      <PageViews />
    </ClientMessages>
  );
}

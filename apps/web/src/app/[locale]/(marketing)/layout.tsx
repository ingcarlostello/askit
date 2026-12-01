import { setRequestLocale } from "next-intl/server";
import { PageViews } from "@/components/PageViews";
import { PublicThemeScript } from "@/components/theme/PublicThemeScript";
import { CLIENT_NAMESPACES } from "@/i18n/client-namespaces.constants";
import { ClientMessages } from "@/i18n/ClientMessages";
import { env } from "@/lib/env";

// The landing: in the browser, only the waitlist form, the language
// switcher and the theme toggle read messages (plan, 7i).
export default async function MarketingLayout({ children, params }: LayoutProps<"/[locale]">) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <ClientMessages namespaces={CLIENT_NAMESPACES.landing}>
      <PublicThemeScript />
      {children}
      <PageViews />
      {/* Askit's own widget, as a business pastes it: the bubble shows only
          once this site is on that business's allowed sites. */}
      {env.LANDING_WIDGET_KEY && <script src="/widget.js" data-key={env.LANDING_WIDGET_KEY} async />}
    </ClientMessages>
  );
}

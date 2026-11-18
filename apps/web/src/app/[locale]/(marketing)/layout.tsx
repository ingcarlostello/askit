import { setRequestLocale } from "next-intl/server";
import { PageViews } from "@/components/PageViews";
import { CLIENT_NAMESPACES } from "@/i18n/client-namespaces.constants";
import { ClientMessages } from "@/i18n/ClientMessages";

// The landing: in the browser, only the waitlist form and the language
// switcher read messages (plan, 7i).
export default async function MarketingLayout({ children, params }: LayoutProps<"/[locale]">) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <ClientMessages namespaces={CLIENT_NAMESPACES.landing}>
      {children}
      <PageViews />
    </ClientMessages>
  );
}

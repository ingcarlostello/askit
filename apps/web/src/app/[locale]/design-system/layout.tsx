import { setRequestLocale } from "next-intl/server";
import { PageViews } from "@/components/PageViews";
import { CLIENT_NAMESPACES } from "@/i18n/client-namespaces.constants";
import { ClientMessages } from "@/i18n/ClientMessages";

// The design system's reference page: in the browser, its demos and the
// language switcher read messages (plan, 7i).
export default async function DesignSystemLayout({
  children,
  params,
}: LayoutProps<"/[locale]/design-system">) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <ClientMessages namespaces={CLIENT_NAMESPACES.designSystem}>
      {children}
      <PageViews />
    </ClientMessages>
  );
}

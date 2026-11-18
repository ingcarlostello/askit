import { setRequestLocale } from "next-intl/server";
import { CLIENT_NAMESPACES } from "@/i18n/client-namespaces.constants";
import { ClientMessages } from "@/i18n/ClientMessages";

// A business's public link (plan, 8.2): no Clerk, no time-zone cookie and no
// Web Analytics, so its page sets no cookie of its own (ADR 0008). Only the
// question's server action sets the visitor's.
export default async function VisitorLayout({ children, params }: LayoutProps<"/[locale]">) {
  const { locale } = await params;
  setRequestLocale(locale);

  return <ClientMessages namespaces={CLIENT_NAMESPACES.visitor}>{children}</ClientMessages>;
}

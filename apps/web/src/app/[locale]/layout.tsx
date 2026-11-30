import type { Metadata, Viewport } from "next";
import { Inter } from "next/font/google";
import { notFound } from "next/navigation";
import { hasLocale } from "next-intl";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { CLIENT_NAMESPACES } from "@/i18n/client-namespaces.constants";
import { ClientMessages } from "@/i18n/ClientMessages";
import { routing } from "@/i18n/routing";
import { env } from "@/lib/env";
import "../globals.css";

// Lime / Neutral uses Inter 300/400/500 only.
const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
  weight: ["300", "400", "500"],
});

export function generateStaticParams() {
  return routing.locales.map((locale) => ({ locale }));
}

export async function generateMetadata({
  params,
}: LayoutProps<"/[locale]">): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "Metadata" });

  return {
    metadataBase: new URL(env.NEXT_PUBLIC_APP_URL),
    title: t("title"),
    description: t("description"),
    // No alternates here: every page would inherit the landing's. The public
    // pages set their own (utils/page-metadata.helpers.ts).
    // Brand kit v1 (plan 1.4). app/favicon.ico is added by Next on its own.
    icons: {
      icon: [{ url: "/favicon.svg", type: "image/svg+xml" }],
      apple: "/apple-touch-icon.png",
    },
  };
}

export const viewport: Viewport = {
  themeColor: "#e4e4e4",
};

export default async function LocaleLayout({
  children,
  params,
}: LayoutProps<"/[locale]">) {
  const { locale } = await params;
  if (!hasLocale(routing.locales, locale)) {
    notFound();
  }

  // Lets next-intl render this route statically.
  setRequestLocale(locale);

  return (
    // The public pages' inline theme script sets data-theme on <html> before
    // React hydrates it (components/theme/PublicThemeScript.tsx).
    <html
      lang={locale}
      suppressHydrationWarning
      className={`${inter.variable} h-full antialiased`}
    >
      <body className="flex min-h-full flex-col bg-canvas text-body text-fg">
        {/* Each part's layout sends its own messages; this one, the error page's. */}
        <ClientMessages namespaces={CLIENT_NAMESPACES.root}>{children}</ClientMessages>
        {/* Web Analytics comes with each part's layout: a business's link loads none (plan, 8.2). */}
      </body>
    </html>
  );
}

import type { Metadata } from "next";
import { Inter } from "next/font/google";
import { getTranslations } from "next-intl/server";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { buttonStyles, Card } from "@/components/ui";
import { routing } from "@/i18n/routing";
import "./globals.css";

// As in [locale]/layout.tsx: Lime / Neutral uses Inter 300/400/500 only.
const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
  weight: ["300", "400", "500"],
});

function notFoundTexts() {
  return Promise.all(
    routing.locales.map(async (locale) => ({
      locale,
      t: await getTranslations({ locale, namespace: "errorPages.notFound" }),
    })),
  );
}

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations({ locale: routing.defaultLocale, namespace: "errorPages.notFound" });
  return { title: t("metaTitle") };
}

// The 404 for an address no page answers (plan, 7o), rendered on the server
// with its text, even without JavaScript. Next serves it before any layout,
// so the page's language isn't known: like global-error.tsx, it says the same
// in English and Spanish, each from its own messages.
export default async function GlobalNotFound() {
  const texts = await notFoundTexts();

  return (
    <html lang={routing.defaultLocale} className={`${inter.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col bg-canvas text-body text-fg">
        <main className="flex flex-1 flex-col items-center justify-center gap-6 px-4 py-12">
          <a href={`/${routing.defaultLocale}`} className="rounded-full">
            <AskitLogo title="Askit" className="h-8" />
          </a>
          <Card className="flex w-full max-w-110 flex-col items-center gap-4 text-center">
            <div aria-hidden className="h-20 w-full rounded-md bg-hatch opacity-50" />
            {texts.map(({ locale, t }) => (
              <div key={locale} lang={locale} className="flex flex-col gap-1">
                <h1 className="text-card-title">{t("title")}</h1>
                <p className="text-body-sm text-fg-muted">{t("detail")}</p>
              </div>
            ))}
            <div className="flex flex-wrap justify-center gap-2">
              {texts.map(({ locale, t }, index) => (
                <a
                  key={locale}
                  href={`/${locale}`}
                  lang={locale}
                  className={buttonStyles({ variant: index === 0 ? "primary" : "secondary" })}
                >
                  {t("home")}
                </a>
              ))}
            </div>
          </Card>
        </main>
      </body>
    </html>
  );
}

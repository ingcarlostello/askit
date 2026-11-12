import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { use } from "react";
import { Comparison } from "@/features/landing/components/Comparison";
import { Faq } from "@/features/landing/components/Faq";
import { FeatureShowcase } from "@/features/landing/components/FeatureShowcase";
import { Hero } from "@/features/landing/components/Hero";
import { HowItWorks } from "@/features/landing/components/HowItWorks";
import { LandingFooter } from "@/features/landing/components/LandingFooter";
import { LandingHeader } from "@/features/landing/components/LandingHeader";
import { Pricing } from "@/features/landing/components/Pricing";
import { WaitlistSection } from "@/features/landing/components/WaitlistSection";
import { WhyAskit } from "@/features/landing/components/WhyAskit";
import { SECTION_IDS } from "@/features/landing/landing.constants";
import { env } from "@/lib/env";

export async function generateMetadata({ params }: PageProps<"/[locale]">): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "landing.metadata" });

  return {
    title: t("title"),
    description: t("description"),
    openGraph: {
      title: t("title"),
      description: t("description"),
      url: `/${locale}`,
      siteName: "Askit",
      locale,
      type: "website",
      // Brand kit v1 (plan 1.4): public/og-es.png and public/og-en.png.
      images: [{ url: `/og-${locale}.png`, width: 1200, height: 630, alt: t("ogAlt") }],
    },
    twitter: { card: "summary_large_image" },
  };
}

export default function LandingPage({ params }: PageProps<"/[locale]">) {
  const { locale } = use(params);
  setRequestLocale(locale);
  const mode = env.LANDING_MODE;

  return (
    <div
      id={SECTION_IDS.top}
      className="relative flex-1 overflow-clip bg-control pr-[max(20px,env(safe-area-inset-right))] pl-[max(20px,env(safe-area-inset-left))]"
    >
      <div aria-hidden className="pointer-events-none absolute -top-30 -right-65 h-200 w-250 glow-lime" />
      <div aria-hidden className="pointer-events-none absolute top-65 -left-80 h-225 w-250 glow-soft" />
      <div className="relative mx-auto max-w-300">
        <LandingHeader mode={mode} />
        <main>
          <Hero mode={mode} />
          <WhyAskit />
          <FeatureShowcase />
          <HowItWorks />
          <Comparison />
          <Pricing mode={mode} />
          <Faq mode={mode} />
          <WaitlistSection mode={mode} />
        </main>
        <LandingFooter />
      </div>
    </div>
  );
}

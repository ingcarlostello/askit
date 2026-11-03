import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { use } from "react";
import { LegalDocument } from "@/features/legal/components/LegalDocument";
import { legalAlternates } from "@/features/legal/legal.helpers";
import { LEGAL_PATHS } from "@/lib/site.constants";

export async function generateMetadata({ params }: PageProps<"/[locale]/refunds">): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "legal.refunds" });

  return {
    title: t("metaTitle"),
    description: t("metaDescription"),
    alternates: legalAlternates(locale, LEGAL_PATHS.refunds),
  };
}

export default function RefundsPage({ params }: PageProps<"/[locale]/refunds">) {
  const { locale } = use(params);
  setRequestLocale(locale);

  return <LegalDocument document="refunds" />;
}

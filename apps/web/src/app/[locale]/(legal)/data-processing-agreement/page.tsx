import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { use } from "react";
import { LegalDocument } from "@/features/legal/components/LegalDocument";
import { LEGAL_PATHS } from "@/lib/site.constants";
import { publicPageMetadata } from "@/utils/page-metadata.helpers";

export async function generateMetadata({
  params,
}: PageProps<"/[locale]/data-processing-agreement">): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "legal.agreement" });
  const preview = await getTranslations({ locale, namespace: "landing.metadata" });

  return publicPageMetadata({
    locale,
    path: LEGAL_PATHS.agreement,
    title: t("metaTitle"),
    description: t("metaDescription"),
    imageAlt: preview("ogAlt"),
  });
}

// The agreement each business accepts with the Pro plan at /pro (plan, 8.4g):
// Askit processes its customers' data on its behalf.
export default function AgreementPage({ params }: PageProps<"/[locale]/data-processing-agreement">) {
  const { locale } = use(params);
  setRequestLocale(locale);

  return <LegalDocument document="agreement" />;
}

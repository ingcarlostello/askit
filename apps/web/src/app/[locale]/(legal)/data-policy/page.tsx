import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { use } from "react";
import { LegalDocument } from "@/features/legal/components/LegalDocument";
import { LEGAL_PATHS } from "@/lib/site.constants";
import { publicPageMetadata } from "@/utils/page-metadata.helpers";

export async function generateMetadata({
  params,
}: PageProps<"/[locale]/data-policy">): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "legal.dataPolicy" });
  const preview = await getTranslations({ locale, namespace: "landing.metadata" });

  return publicPageMetadata({
    locale,
    path: LEGAL_PATHS.dataPolicy,
    title: t("metaTitle"),
    description: t("metaDescription"),
    imageAlt: preview("ogAlt"),
  });
}

export default function DataPolicyPage({ params }: PageProps<"/[locale]/data-policy">) {
  const { locale } = use(params);
  setRequestLocale(locale);

  return <LegalDocument document="dataPolicy" />;
}

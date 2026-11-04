import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";

type Props = PageProps<"/[locale]/documents">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "documents" });
  return { title: t("metaTitle") };
}

// The screen designed in 2a arrives in sub-phase 4f.
export default async function DocumentsPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("documents");

  return <h1 className="text-heading font-light sm:text-display">{t("title")}</h1>;
}

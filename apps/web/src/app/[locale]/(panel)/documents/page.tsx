import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { DocumentsOverview } from "@/features/documents/components/DocumentsOverview";
import { DocumentsSkeleton } from "@/features/documents/components/DocumentsSkeleton";

type Props = PageProps<"/[locale]/documents">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "documents" });
  return { title: t("metaTitle") };
}

// Design 2a. Adding, replacing and deleting documents arrive in sub-phase 4g.
export default async function DocumentsPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("documents");

  return (
    <div className="flex flex-col gap-3 sm:gap-7">
      <h1 className="text-heading font-light sm:text-display">{t("title")}</h1>
      <Suspense fallback={<DocumentsSkeleton />}>
        <DocumentsOverview />
      </Suspense>
    </div>
  );
}

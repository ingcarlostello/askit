import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { PlanGate } from "@/features/billing/components/PlanGate";
import { DocumentsOverview } from "@/features/documents/components/DocumentsOverview";
import { DocumentsSkeleton } from "@/features/documents/components/DocumentsSkeleton";
import { DocumentsTitle } from "@/features/documents/components/DocumentsTitle";

type Props = PageProps<"/[locale]/documents">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "documents" });
  return { title: t("metaTitle") };
}

// Design 2a. Pasting text and deleting documents arrive in sub-phase 4h.
export default async function DocumentsPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <Suspense
      fallback={
        <div className="flex flex-col gap-3 sm:gap-7">
          <DocumentsTitle />
          <DocumentsSkeleton />
        </div>
      }
    >
      <PlanGate title={<DocumentsTitle />}>
        <DocumentsOverview />
      </PlanGate>
    </Suspense>
  );
}

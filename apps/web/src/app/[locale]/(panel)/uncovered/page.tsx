import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { PlanGate } from "@/features/billing/components/PlanGate";
import { UncoveredOverview } from "@/features/uncovered/components/UncoveredOverview";
import { UncoveredSkeleton } from "@/features/uncovered/components/UncoveredSkeleton";
import { UncoveredTitle } from "@/features/uncovered/components/UncoveredTitle";

type Props = PageProps<"/[locale]/uncovered">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "uncovered" });
  return { title: t("metaTitle") };
}

// Design 2h: the questions the assistant refused, grouped, with the view in
// the URL.
export default async function UncoveredPage({ params, searchParams }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <Suspense
      fallback={
        <div className="flex flex-col gap-3 sm:gap-7">
          <UncoveredTitle />
          <UncoveredSkeleton />
        </div>
      }
    >
      <PlanGate title={<UncoveredTitle />}>
        <UncoveredOverview searchParams={searchParams} />
      </PlanGate>
    </Suspense>
  );
}

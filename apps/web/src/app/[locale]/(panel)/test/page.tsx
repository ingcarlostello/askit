import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { PlanGate } from "@/features/billing/components/PlanGate";
import { TestBotOverview } from "@/features/test-bot/components/TestBotOverview";
import { TestBotSkeleton } from "@/features/test-bot/components/TestBotSkeleton";
import { TestBotTitle } from "@/features/test-bot/components/TestBotTitle";

type Props = PageProps<"/[locale]/test">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "testBot" });
  return { title: t("metaTitle") };
}

// Design 2b. The sources panel arrives in sub-phase 5d2, side by side in 5e.
export default async function TestBotPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <Suspense
      fallback={
        <div className="flex flex-col gap-3 sm:gap-7">
          <TestBotTitle />
          <TestBotSkeleton />
        </div>
      }
    >
      <PlanGate title={<TestBotTitle />}>
        <TestBotOverview />
      </PlanGate>
    </Suspense>
  );
}

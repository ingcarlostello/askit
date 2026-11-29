import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { PlanGate } from "@/features/billing/components/PlanGate";
import { UsageHome } from "@/features/usage/components/UsageHome";
import { UsageSkeleton } from "@/features/usage/components/UsageSkeleton";
import { UsageTitle } from "@/features/usage/components/UsageTitle";

type Props = PageProps<"/[locale]/usage">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "usage" });
  return { title: t("metaTitle") };
}

// Design 2i: the plan's limits, among the tools.
export default async function UsagePage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <Suspense
      fallback={
        <div className="flex flex-col gap-3 sm:gap-7">
          <UsageTitle />
          <UsageSkeleton />
        </div>
      }
    >
      <PlanGate title={<UsageTitle />}>
        <UsageHome />
      </PlanGate>
    </Suspense>
  );
}

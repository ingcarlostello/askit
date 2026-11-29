import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { PlanGate } from "@/features/billing/components/PlanGate";
import { OverviewHome } from "@/features/overview/components/OverviewHome";
import { OverviewSkeleton } from "@/features/overview/components/OverviewSkeleton";
import { OverviewTitle } from "@/features/overview/components/OverviewTitle";

type Props = PageProps<"/[locale]/overview">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "overview" });
  return { title: t("metaTitle") };
}

// Design 2i: the dashboard's home, where signing in and the logo lead.
export default async function OverviewPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <Suspense
      fallback={
        <div className="flex flex-col gap-3 sm:gap-7">
          <OverviewTitle />
          <OverviewSkeleton />
        </div>
      }
    >
      <PlanGate title={<OverviewTitle />}>
        <OverviewHome />
      </PlanGate>
    </Suspense>
  );
}

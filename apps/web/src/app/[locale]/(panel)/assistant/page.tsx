import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { AssistantOverview } from "@/features/assistant/components/AssistantOverview";
import { AssistantSkeleton } from "@/features/assistant/components/AssistantSkeleton";
import { AssistantTitle } from "@/features/assistant/components/AssistantTitle";
import { PlanGate } from "@/features/billing/components/PlanGate";

type Props = PageProps<"/[locale]/assistant">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "assistant" });
  return { title: t("metaTitle") };
}

// Design 2d. The owner's suggested questions arrive in 8.1c.
export default async function AssistantPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <Suspense
      fallback={
        <div className="flex flex-col gap-3 sm:gap-7">
          <AssistantTitle />
          <AssistantSkeleton />
        </div>
      }
    >
      <PlanGate title={<AssistantTitle />}>
        <AssistantOverview />
      </PlanGate>
    </Suspense>
  );
}

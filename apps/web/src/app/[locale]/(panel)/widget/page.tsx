import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { PlanGate } from "@/features/billing/components/PlanGate";
import { WidgetLinkOverview } from "@/features/widget-link/components/WidgetLinkOverview";
import { WidgetLinkSkeleton } from "@/features/widget-link/components/WidgetLinkSkeleton";
import { WidgetLinkTitle } from "@/features/widget-link/components/WidgetLinkTitle";

type Props = PageProps<"/[locale]/widget">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "widgetLink" });
  return { title: t("metaTitle") };
}

// Design 2f (plan, 8.3h to 8.3i2b): the Public link card, and the widget's
// code, switch, sites and look with its preview, saved with «Guardar
// cambios».
export default async function WidgetLinkPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <Suspense
      fallback={
        <div className="flex flex-col gap-3 sm:gap-7">
          <WidgetLinkTitle />
          <WidgetLinkSkeleton />
        </div>
      }
    >
      <PlanGate title={<WidgetLinkTitle />}>
        <WidgetLinkOverview />
      </PlanGate>
    </Suspense>
  );
}

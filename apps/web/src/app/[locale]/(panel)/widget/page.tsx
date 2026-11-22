import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { WidgetLinkOverview } from "@/features/widget-link/components/WidgetLinkOverview";
import { WidgetLinkSkeleton } from "@/features/widget-link/components/WidgetLinkSkeleton";
import { WidgetLinkTitle } from "@/features/widget-link/components/WidgetLinkTitle";

type Props = PageProps<"/[locale]/widget">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "widgetLink" });
  return { title: t("metaTitle") };
}

// Design 2f (plan, 8.3h and 8.3i1): the Public link card, and the widget's
// code, switch and sites, saved with «Guardar cambios». Its look and preview
// come with 8.3i2.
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
      <WidgetLinkOverview />
    </Suspense>
  );
}

import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { Card, Skeleton } from "@/components/ui";
import { DemoBusinessesOverview } from "@/features/demo/components/DemoBusinessesOverview";
import { DemoBusinessesTitle } from "@/features/demo/components/DemoBusinessesTitle";

type Props = PageProps<"/[locale]/demo">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "demo.selector" });
  return { title: t("metaTitle") };
}

// Design 2c: the demo's businesses, and the visitor's questions for the day.
export default async function DemoPage({ params, searchParams }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("demo");

  return (
    <Suspense
      fallback={
        <div role="status" aria-label={t("loading")} className="flex flex-col gap-4 sm:gap-6">
          <DemoBusinessesTitle />
          <div className="flex flex-wrap gap-4">
            <Card className="h-130 grow-2 basis-140">
              <Skeleton className="h-full w-full rounded-lg" />
            </Card>
            <Card className="h-80 grow basis-70">
              <Skeleton className="h-full w-full rounded-lg" />
            </Card>
          </div>
        </div>
      }
    >
      <DemoBusinessesOverview searchParams={searchParams} />
    </Suspense>
  );
}

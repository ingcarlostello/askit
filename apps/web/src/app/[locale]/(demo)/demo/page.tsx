import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { Card, Skeleton } from "@/components/ui";
import { DemoBusinessesOverview } from "@/features/demo/components/DemoBusinessesOverview";
import { DemoBusinessesTitle } from "@/features/demo/components/DemoBusinessesTitle";
import { DEMO_BUSINESS_SLUGS } from "@/features/demo/demo.constants";

type Props = PageProps<"/[locale]/demo">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "demo.selector" });
  return { title: t("metaTitle") };
}

// Designs 2c and 2k: the demo's businesses, and the visitor's questions for the
// day. While they load, a card's skeleton for each business the web knows.
export default async function DemoPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("demo");

  return (
    <Suspense
      fallback={
        <div role="status" aria-label={t("loading")} className="flex flex-col gap-4 sm:gap-6">
          <DemoBusinessesTitle />
          <div className="grid gap-4 xl:grid-cols-3">
            {DEMO_BUSINESS_SLUGS.map((slug) => (
              <Card key={slug} className="h-130">
                <Skeleton className="h-full w-full rounded-lg" />
              </Card>
            ))}
          </div>
        </div>
      }
    >
      <DemoBusinessesOverview />
    </Suspense>
  );
}

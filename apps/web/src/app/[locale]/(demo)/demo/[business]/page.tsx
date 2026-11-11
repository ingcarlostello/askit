import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { DemoBusinessTitle } from "@/features/demo/components/DemoBusinessTitle";
import { DemoChatOverview } from "@/features/demo/components/DemoChatOverview";
import { DemoChatSkeleton } from "@/features/demo/components/DemoChatSkeleton";
import { isDemoBusiness } from "@/features/demo/demo.helpers";

type Props = PageProps<"/[locale]/demo/[business]">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale, business } = await params;
  if (!isDemoBusiness(business)) return {};
  const t = await getTranslations({ locale, namespace: "demo" });
  return { title: t("metaTitle", { business: t(`businesses.${business}.name`) }) };
}

// Design 2c: a demo business's chat, with the visitor's questions for the day.
export default async function DemoBusinessPage({ params }: Props) {
  const { locale, business } = await params;
  setRequestLocale(locale);
  if (!isDemoBusiness(business)) notFound();
  const t = await getTranslations("demo");

  return (
    <>
      <DemoBusinessTitle business={business} />
      <Suspense fallback={<DemoChatSkeleton />}>
        <DemoChatOverview business={business} />
      </Suspense>
      <p className="text-caption text-fg-muted">{t("footnote")}</p>
    </>
  );
}

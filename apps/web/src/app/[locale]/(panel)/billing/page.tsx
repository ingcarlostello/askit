import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { BillingOverview } from "@/features/billing/components/BillingOverview";
import { BillingSkeleton } from "@/features/billing/components/BillingSkeleton";
import { BillingTitle } from "@/features/billing/components/BillingTitle";

type Props = PageProps<"/[locale]/billing">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "billing" });
  return { title: t("metaTitle") };
}

// Design 2g: the plan, its state and its dates, and Polar's portal.
export default async function BillingPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <Suspense
      fallback={
        <div className="flex flex-col gap-3 sm:gap-7">
          <BillingTitle />
          <BillingSkeleton />
        </div>
      }
    >
      <BillingOverview />
    </Suspense>
  );
}

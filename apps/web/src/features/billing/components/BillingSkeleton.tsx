import { getTranslations } from "next-intl/server";
import { Skeleton } from "@/components/ui";
import { cx } from "@/lib/cx";
import { SIDE_CARD } from "./BillingOverview";
import { BILLING_CARD, PLAN_CARD } from "./BillingPlanCard";

// Shaped like the plan and the card beside it while they load (design 2g).
export async function BillingSkeleton() {
  const t = await getTranslations("billing");

  return (
    <div role="status" aria-label={t("loading")} className="flex flex-wrap items-start gap-4">
      <div className={cx(BILLING_CARD, PLAN_CARD)}>
        <Skeleton className="h-3.5 w-1/4" />
        <Skeleton className="h-8 w-1/5" />
        <Skeleton className="h-4.5 w-1/2" />
        <div className="grid gap-3 sm:grid-cols-2">
          <Skeleton className="h-18 rounded-lg" />
          <Skeleton className="h-18 rounded-lg" />
        </div>
        <Skeleton className="h-11 w-45" />
      </div>
      <div className={cx(BILLING_CARD, SIDE_CARD)}>
        <Skeleton className="size-11" />
        <Skeleton className="h-5 w-1/2" />
        <Skeleton className="h-10 rounded-lg" />
        <Skeleton className="h-10 rounded-lg" />
      </div>
    </div>
  );
}
